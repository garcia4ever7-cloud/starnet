#!/usr/bin/env python3
"""gom_build.py v8 - LiteDesignz "Garden of Memories" photo slideshow builder (DESIGNER, StarNet), any shop theme.

LOCKED STANDARD (owner-approved 2026-12-08 after order1 v5: "It came out perfect"): v5 layout + soft-edge are the
defaults - a new order needs no extra flags. Change these defaults only with the owner's OK.

THEMES (v8, 2026-12-22, owner's request): --theme memorial|wedding|quinceanera|sweet16|engagement|graduation picks that
shop pack's backgrounds (themes/themes.json -> a folder 00.jpg = intro, 01..NN.jpg scenes + LAYOUT.json) and its text
style (themes/<theme>/style.json: fonts, ink, glow, title-script colours). Default memorial = the v7 look, frame for
frame. Layout rule, soft-edge default, timing, title cards and music handling are the same for every theme.

Usage:
  python3 gom_build.py PHOTOS_DIR OUT.mp4 [--music SONG] [--name "Name"] [--dates "1941 - 2026"] [--text FILE]
                       [--style original|soft-edge] [--theme NAME] [--bgs DIR] [--preset P] [--size WxH]

Photos
  * 1 to 60 photos from PHOTOS_DIR (jpg/jpeg/png/webp/bmp/tif), sorted by filename. 61 or more: refused.
  * Stops on duplicates: identical bytes (sha256) or a 256-bit dHash within 20 bits. Flags photos whose short side
    is under 1000 px (still used; listed in the report).

Photo style (--style, default soft-edge since 2026-12-08)
  * original: the photo with a crisp cream frame and a soft drop shadow (the look before v4, unchanged).
  * soft-edge: no frame or shadow; the photo gets an alpha mask whose outer band (6% of the photo's short side) is a
    Gaussian-blurred ramp, so the edges fade smoothly into the garden. Only that outer band fades - the middle of the
    photo (faces) is untouched. Photo size and place, captions, text cards and timing are identical in both styles.

Photo size and place (v5)
  * Plain bars baked into a photo (black letterbox, screenshot borders, flat padding with a hard edge) are trimmed
    first; the report lists every trim (trim_px). Real picture is never cut.
  * Base fit 50% x 70% of the frame. A photo shorter than 75% of the frame height grows, shape kept and never cropped,
    until it is 82% of the height or 46% of the width, whichever comes first. Bigger photos stay as they are.
  * Centred at 62% across (where the garden blurs out). bgs/LAYOUT.json gives each background's building edge; a
    photo that would touch it moves right only as far as needed (+2% gap), and stays 2% inside the right edge.
    Text cards and the name card stay centred at 56.5% as before.

Backgrounds - all of the theme's backgrounds in every video (memorial 57 = 00..56; the five packs 59 = 00..58)
  * 00.jpg is the intro; 01..NN.jpg are ALL used, once each, in order, as NN scenes after it (NBG = NN).
  * Photo scenes: P = min(N, NBG - text cards), at least 1. Photo i (0-based) sits on photo scene floor(i*P/N), so
    photos share a background when there are more photos (or text cards) than spare backgrounds.
  * Every other background is a garden-only scene (a slow sideways drift, no photo). Garden scenes are spread
    evenly between the photos; text cards sit on garden scenes only.

Customer text (--text FILE, UTF-8) - copied exactly, nothing added
  * Plain text = the story. Optional marker lines (structure, not shown): "@opening", "@story", "@closing" switch the
    section; "@caption FILENAME: text" is a one-line caption shown just under that photo's frame (never over it).
  * Story/opening/closing text is split into cards at sentence ends (and at blank-line paragraph breaks), at most
    3 lines and 40 words per card; a sentence is never cut (one sentence longer than that gets its own, longer card,
    flagged in the report). Line breaks inside a paragraph are kept.
  * Each card shows for max(6, characters/15 + 2) seconds on its own garden scene, fading in after the crossfade and
    out before the next one. Opening cards come right after the intro, closing cards right before the outro, story
    cards are spread evenly between the photos. More cards than garden scenes: a garden scene holds several in turn.
  * Look: Cormorant Garamond, warm brown on a soft cream glow, 0.8 s fades - the same look as the name card.

Timing (target = max(5:00, song length); every video runs at least the target)
  * Text cards take their reading time first. Then seconds per photo L = clamp((target - fixed - G_plain*5) / N,
    5, 14), and plain garden scenes take g = 5-6 s each to land on the target (past 6 s only when photos are already at
    14 s). If text alone runs past the target, photos and plain garden scenes drop to 5 s and the video runs longer.
  * Intro 8 s on 00; 1 s crossfade into every scene; the last scene runs 10 s more and fades to black (last 5 s).
  * Name/dates (if given) on the intro and the outro.

Output: 1920x1080 (or --size for quick tests), 30 fps, H.264 (libx264, crf 18, yuv420p), AAC 192k. Music is looped to
length with a 2 s fade in and a 5 s fade out; without --music the audio track is silent. Writes OUT.report.json
(OUT without .mp4 + .report.json) with counts, lengths, every card's exact text and the full schedule.

Exit codes: 0 ok, 2 refused (photo count), 3 refused (duplicates), 4 setup problem (backgrounds, ffmpeg, inputs, text).
Needs: Python 3 + Pillow, ffmpeg + ffprobe on PATH.
"""
import argparse, hashlib, json, os, re, subprocess, sys, time

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

VERSION = 8
FPS = 30
MAX_PHOTOS, NBG = 60, 56
INTRO, OUTRO, XFADE, PFADE, END_FADE = 8.0, 10.0, 1.0, 0.8, 5.0
TARGET, L_MIN, L_MAX = 300.0, 5.0, 14.0
G_LEN, G_MIN, G_MAX = 5.5, 5.0, 6.0
CARD_MIN_S, CHARS_PER_S, CARD_PAD_S = 6.0, 15.0, 2.0
CARD_MAX_LINES, CARD_MAX_WORDS = 3, 40
ZOOM = 1.10                               # photo scenes zoom 1.00 -> 1.10; the base image is held at 110% of the frame
DRIFT_Z, DRIFT_FX = 1.06, (0.15, 0.85)    # garden scenes: fixed 6% zoom, sideways drift across 70% of the slack
CREAM, INK = (250, 244, 234), (74, 52, 38)
DHASH_LIMIT, SMALL_PX = 20, 1000
EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tif', '.tiff'}
HERE = os.path.dirname(os.path.abspath(__file__))
# v8 themes: set_theme() points everything below at a theme; these defaults ARE memorial (the v7 look)
THEMES_FILE = os.path.join(HERE, 'themes', 'themes.json')
THEME, BGS_DIR, STYLE_INFO = 'memorial', os.path.join(HERE, 'bgs'), None
TEXT_FONT, ITALIC_FONT = 'CormorantGaramond-Medium.ttf', 'CormorantGaramond-Italic.ttf'
NAME_FONT_PX, DATES_FONT_PX = 118, 60
MEMORIAL_STYLE = dict(ink=(74, 52, 38), glow=(250, 244, 234), text_font=TEXT_FONT, italic_font=ITALIC_FONT,
                      card_px=50, caption_px=44, name_px=118, dates_px=60)   # = INK/CREAM/CARD/CAP below (v7)
# design-size (1920x1080) text metrics; line breaks are decided at this size so every --size splits text the same way
CARD_FONT_PX, CARD_LINE_H, CARD_MAX_W = 50, 1.32, 0.78 * 1920
CAP_FONT_PX, CAP_MAX_W = 44, 0.80 * 1920
STYLES = ('original', 'soft-edge')
FEATHER_FRAC = 0.06                       # soft-edge: feather band = 6% of the displayed photo's short side
# photo size and place (v5)
PHOTO_CX_FRAC = 0.62                      # photos centre at 62% across, where the garden blurs out
GROW_BELOW_H, GROW_TO_H, GROW_TO_W = 0.75, 0.82, 0.46   # shorter than 75% of H: grow to 82% H or 46% W, first reached
RIGHT_MARGIN_FRAC = 0.02                  # the photo (and its frame) stays 2% inside the right edge
DEFAULT_BUILDING, DEFAULT_GAP = 0.40, 0.02   # used only if bgs/LAYOUT.json lacks a background
# plain bars baked into a photo (letterbox / screenshot borders): trimmed, never real picture
BAR_TOL, BAR_FRAC, BAR_EDGE, BAR_MIN, BAR_MAX, BAR_SKIP = 16, 0.97, 18, 0.01, 0.45, 0.025

W = H = 0
BOX_W = BOX_H = CX = CY = 0.0
BORDER = SHADOW_BLUR = MARGIN = 0
SHADOW_OFF = (0, 0)
SHADOW_ALPHA = 0.42
SC = 1.0


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gom_titles                          # v7 opening title cards

def set_size(w, h):
    global W, H, BOX_W, BOX_H, CX, CY, BORDER, SHADOW_BLUR, MARGIN, SHADOW_OFF, SC
    W, H, SC = w, h, w / 1920.0
    BOX_W, BOX_H = 0.50 * W, 0.70 * H
    CX, CY = 0.565 * W, 0.47 * H
    BORDER, SHADOW_BLUR, MARGIN = max(2, round(18 * SC)), max(1, round(14 * SC)), max(4, round(44 * SC))
    SHADOW_OFF = (round(6 * SC), round(10 * SC))


set_size(1920, 1080)


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def refuse(code, msg):
    log('REFUSED: ' + msg)
    sys.exit(code)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def ffprobe_duration(path, stream=None):
    cmd = ['ffprobe', '-v', 'error']
    if stream:
        cmd += ['-select_streams', stream, '-show_entries', 'stream=duration']
    else:
        cmd += ['-show_entries', 'format=duration']
    cmd += ['-of', 'default=nw=1:nk=1', path]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout.strip().split('\n')[0]
    return float(out)


def load_photo(path):
    return ImageOps.exif_transpose(Image.open(path)).convert('RGB')


def trim_bars(im):
    """Plain bars on the photo's edges (black letterbox, screenshot borders, flat-colour padding) -> [l, t, r, b] px
    to drop. A bar is a run of edge lines where >= BAR_FRAC of pixels sit within BAR_TOL of the outermost line's
    colour, at least BAR_MIN of that side, at most BAR_MAX, and ending in a hard edge (the next line differs by
    BAR_EDGE on average) - so a soft sky or plain wall that fades into the picture is never cut. Conservative: the
    trim is rounded toward the bar, so no picture pixel is lost (a 1-2 px sliver of bar may stay)."""
    sc = min(1.0, 600.0 / max(im.size))
    sm = im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.BOX) if sc < 1 else im
    w, h = sm.size
    px = sm.load()
    cut = {'l': 0, 't': 0, 'r': 0, 'b': 0}

    def line(side, k, a, b):
        if side == 't':
            return [px[x, k] for x in range(a, b)]
        if side == 'b':
            return [px[x, h - 1 - k] for x in range(a, b)]
        if side == 'l':
            return [px[k, y] for y in range(a, b)]
        return [px[w - 1 - k, y] for y in range(a, b)]

    def near(p, c):
        return max(abs(p[0] - c[0]), abs(p[1] - c[1]), abs(p[2] - c[2])) <= BAR_TOL

    def side_run(side):
        horiz = side in 't b'
        dim = h if horiz else w
        a, b = (cut['l'], w - cut['r']) if horiz else (cut['t'], h - cut['b'])
        if b - a < 8:
            return 0
        def med(ln):
            return tuple(sorted(p[c] for p in ln)[len(ln) // 2] for c in range(3))

        def plain(ln):                    # one flat colour across the line (a gentle gradient bar is fine)
            m = med(ln)
            return m, sum(1 for p in ln if near(p, m)) >= BAR_FRAC * len(ln)

        top = int(BAR_MAX * dim)
        skip = max(1, int(BAR_SKIP * dim))  # thin marks inside a bar (status-bar text, home indicator) are crossed
        last, prev, n = -1, None, 0
        while n < top:
            m, ok = plain(line(side, n, a, b))
            if ok and (prev is None or near(m, prev)):
                last, prev = n, m
            elif n - last > skip:
                break
            n += 1
        n = last + 1
        if prev is None or n < max(2, BAR_MIN * dim) or n >= top:
            return 0
        ref = prev
        diff = 0.0                        # hard edge within the next 4 lines (the downscale smears it over 1-2)
        for k in range(n, min(n + 4, (h if horiz else w))):
            nxt = line(side, k, a, b)
            diff = max(diff, sum(max(abs(p[0] - ref[0]), abs(p[1] - ref[1]), abs(p[2] - ref[2])) for p in nxt) / len(nxt))
        return n if diff >= BAR_EDGE else 0

    for _ in range(2):
        for s in ('t', 'b', 'l', 'r'):
            if not cut[s]:
                cut[s] = side_run(s)
    full = {s: (max(0, int(v / sc) - 1) if v else 0) for s, v in cut.items()}
    return [full['l'], full['t'], full['r'], full['b']]


def apply_trim(im, trim):
    l, t, r, b = trim or (0, 0, 0, 0)
    return im.crop((l, t, im.width - r, im.height - b)) if any((l, t, r, b)) else im


def dhash256(im):
    px = im.convert('L').resize((17, 16), Image.LANCZOS).tobytes()
    v = 0
    for y in range(16):
        row = px[y * 17:(y + 1) * 17]
        for x in range(16):
            v = (v << 1) | (1 if row[x] > row[x + 1] else 0)
    return v


def check_photos(photo_dir):
    names = sorted(f for f in os.listdir(photo_dir)
                   if not f.startswith('.') and os.path.splitext(f)[1].lower() in EXTS
                   and os.path.isfile(os.path.join(photo_dir, f)))
    if len(names) > MAX_PHOTOS:
        refuse(2, '%d photos found in %s; the limit is %d. Remove %d and run again.'
               % (len(names), photo_dir, MAX_PHOTOS, len(names) - MAX_PHOTOS))
    if not names:
        refuse(2, 'no photos found in %s' % photo_dir)
    info = []
    for n in names:
        p = os.path.join(photo_dir, n)
        data = open(p, 'rb').read()
        try:
            im = load_photo(p)
        except Exception as e:
            refuse(4, 'cannot read photo %s (%s)' % (n, e))
        trim = trim_bars(im)
        tim = apply_trim(im, trim)
        info.append({'file': n, 'path': p, 'sha256': hashlib.sha256(data).hexdigest(), 'width': im.width,
                     'height': im.height, 'trim': trim, 'dhash': dhash256(tim), 'small': min(tim.size) < SMALL_PX})
    dups, closest = [], None
    for i in range(len(info)):
        for j in range(i + 1, len(info)):
            a, b = info[i], info[j]
            if a['sha256'] == b['sha256']:
                dups.append({'a': a['file'], 'b': b['file'], 'why': 'identical bytes (sha256)'})
                continue
            d = bin(a['dhash'] ^ b['dhash']).count('1')
            if closest is None or d < closest['bits']:
                closest = {'a': a['file'], 'b': b['file'], 'bits': d}
            if d <= DHASH_LIMIT:
                dups.append({'a': a['file'], 'b': b['file'], 'why': 'near-duplicate (dHash %d of 256 bits differ)' % d})
    if dups:
        refuse(3, '%d duplicate pair(s); remove one photo of each pair and run again:\n' % len(dups)
               + '\n'.join('  %s  ==  %s   [%s]' % (d['a'], d['b'], d['why']) for d in dups))
    return info, closest


# ---------------------------------------------------------------- text
def find_font(name):
    for d in (os.path.join(HERE, 'fonts'), os.path.join(os.path.dirname(HERE), 'fonts'),
              os.path.expanduser('~/.local/share/StarNet/workspaces/webdesigner/fonts')):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def font(name, px):
    p = find_font(name)
    return ImageFont.truetype(p, px) if p else ImageFont.load_default(px)


# ---------------------------------------------------------------- themes (v8)
def load_themes():
    if not os.path.isfile(THEMES_FILE):
        return {'memorial': {'label': 'Memorial', 'bgs': 'bgs', 'style': None}}
    return json.load(open(THEMES_FILE, encoding='utf-8'))['themes']


def count_backgrounds(d):
    """-> (n, stray): n = backgrounds 00.jpg, 01.jpg, ... with no gap; stray = numbered files after the first gap."""
    n = 0
    while os.path.isfile(os.path.join(d, '%02d.jpg' % n)):
        n += 1
    stray = sorted(f for f in (os.listdir(d) if os.path.isdir(d) else [])
                   if re.fullmatch(r'\d{2}\.jpg', f) and int(f[:2]) > n)
    return n, stray


def set_theme(name='memorial', bgs=None):
    """Point the builder (and gom_titles) at a theme: its backgrounds (NBG = count - 1, LAYOUT.json in that folder) and
    its text style. memorial = the v7 values exactly. --bgs overrides the folder, the style stays the theme's."""
    global THEME, NBG, INK, CREAM, TEXT_FONT, ITALIC_FONT, CARD_FONT_PX, CAP_FONT_PX, NAME_FONT_PX, DATES_FONT_PX
    global BGS_DIR, STYLE_INFO
    themes = load_themes()
    if name not in themes:
        refuse(4, 'unknown --theme %r (themes: %s)' % (name, ', '.join(sorted(themes))))
    th = themes[name]
    d = os.path.abspath(bgs) if bgs else os.path.join(HERE, th['bgs'])
    n, stray = count_backgrounds(d)
    if n < 3:
        refuse(4, 'backgrounds missing in %s: need 00.jpg (intro), 01.jpg, 02.jpg ... (found %d)' % (d, n))
    if stray:
        refuse(4, 'backgrounds numbered with a gap in %s: %02d.jpg is missing but %s exist' % (d, n, ', '.join(stray)))
    st, sp = {}, None
    if th.get('style'):
        sp = os.path.join(HERE, th['style'])
        if not os.path.isfile(sp):
            refuse(4, 'theme style file missing: %s' % sp)
        st = json.load(open(sp, encoding='utf-8'))
    THEME, BGS_DIR, NBG = name, d, n - 1
    m = dict(MEMORIAL_STYLE, **{k: v for k, v in st.items() if k in MEMORIAL_STYLE})
    INK, CREAM = tuple(m['ink']), tuple(m['glow'])
    TEXT_FONT, ITALIC_FONT = m['text_font'], m['italic_font']
    CARD_FONT_PX, CAP_FONT_PX, NAME_FONT_PX, DATES_FONT_PX = m['card_px'], m['caption_px'], m['name_px'], m['dates_px']
    script = st.get('script_font', 'GreatVibes-Regular.ttf')
    for f in (TEXT_FONT, ITALIC_FONT, script):
        if not find_font(f):
            refuse(4, 'font %s (theme %s) not found in %s/fonts or webdesigner/fonts' % (f, name, HERE))
    gom_titles.set_style(gold=st.get('script'), gold_dark=st.get('script_dark'), cream=st.get('title_glow'),
                         script_font=find_font(script), italic_font=ITALIC_FONT, dates_px=st.get('title_dates_px'))
    STYLE_INFO = {'theme': name, 'label': th.get('label', name), 'backgrounds_dir': d, 'background_count': n,
                  'style_file': sp, 'style_sha256': hashlib.sha256(open(sp, 'rb').read()).hexdigest() if sp else None,
                  'text_font': TEXT_FONT, 'ink': list(INK), 'glow': list(CREAM)}
    return STYLE_INFO


def parse_text(path):
    """-> sections {'opening': [paragraphs], 'story': [...], 'closing': [...]}, captions {file: text}."""
    raw = open(path, encoding='utf-8').read().replace('\r\n', '\n').replace('\r', '\n')
    if raw.startswith('﻿'):
        raw = raw[1:]
    sec = {'opening': [], 'story': [], 'closing': []}
    caps = {}
    cur, buf = 'story', []

    def flush():
        body = '\n'.join(buf)
        for par in re.split(r'\n[ \t]*\n', body):
            par = par.strip()
            if par:
                sec[cur].append(par)
        buf.clear()

    for line in raw.split('\n'):
        s = line.strip()
        if s in ('@opening', '@story', '@closing'):
            flush()
            cur = s[1:]
        elif s.startswith('@caption '):
            m = re.match(r'@caption\s+(.+?):\s(.*)$', s)
            if not m or not m.group(2).strip():
                refuse(4, 'bad caption line (use "@caption FILENAME: caption text"): %s' % s)
            caps[m.group(1).strip()] = m.group(2).strip()
        else:
            buf.append(line)
    flush()
    return sec, caps


SENT_SPLIT = re.compile(r'((?:(?<=[.!?…])|(?<=[.!?…]["\'”’)\]]))(?:[ \t]+|[ \t]*\n[ \t]*))')


def wrap(text, f, maxw):
    lines = []
    for hard in text.split('\n'):
        words, cur = hard.split(' '), ''
        for w in words:
            cand = w if not cur else cur + ' ' + w
            if cur and f.getlength(cand) > maxw:
                lines.append(cur)
                cur = w
            else:
                cur = cand
        lines.append(cur)
    return lines


def make_cards(sec):
    """Cards in reading order: opening, story, closing. Each: section, text, lines (design size), seconds, flags."""
    f = font(TEXT_FONT, CARD_FONT_PX)
    cards = []
    for name in ('opening', 'story', 'closing'):
        for par in sec[name]:
            parts = SENT_SPLIT.split(par)
            cur = ''
            for k in range(0, len(parts), 2):
                s = parts[k]
                if not s:
                    continue
                cand = (cur + parts[k - 1] + s) if cur else s
                big = len(cand.split()) > CARD_MAX_WORDS or len(wrap(cand, f, CARD_MAX_W)) > CARD_MAX_LINES
                if cur and big:
                    cards.append({'section': name, 'text': cur})
                    cur = s
                else:
                    cur = cand
            if cur:
                cards.append({'section': name, 'text': cur})
    for c in cards:
        c['lines'] = wrap(c['text'], f, CARD_MAX_W)
        c['words'] = len(c['text'].split())
        c['chars'] = len(c['text'])
        c['seconds'] = round(max(CARD_MIN_S, c['chars'] / CHARS_PER_S + CARD_PAD_S), 3)
        c['long_sentence'] = len(c['lines']) > CARD_MAX_LINES or c['words'] > CARD_MAX_WORDS
    return cards


def glow_render(lines, f, line_h, cx, cy):
    """Lines centred at (cx, cy): warm brown on a soft cream glow. -> rgb, alpha, (x, y), bbox"""
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    total = line_h * (len(lines) - 1) + (f.getbbox('Hg')[3] - f.getbbox('Hg')[1])
    y = cy - total / 2 - f.getbbox('Hg')[1]
    for ln in lines:
        d.text((cx - f.getlength(ln) / 2, y), ln, font=f, fill=255)
        y += line_h
    k = max(3, round(9 * SC)) | 1
    glow = mask.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(max(1, 16 * SC)))
    rgb = Image.new('RGB', (W, H), CREAM)
    rgb.paste(INK, (0, 0, W, H), mask)
    alpha = glow.copy()
    alpha.paste(255, (0, 0, W, H), mask)
    bb = alpha.getbbox() or (0, 0, 1, 1)
    return rgb.crop(bb), alpha.crop(bb), (bb[0], bb[1]), list(bb)


def make_name_card(name, dates):
    f1 = font(TEXT_FONT, max(8, round(NAME_FONT_PX * SC)))
    f2 = font(ITALIC_FONT, max(6, round(DATES_FONT_PX * SC)))
    lines = [(t, f) for t, f in ((name, f1), (dates, f2)) if t]
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    sizes = [d.textbbox((0, 0), t, font=f) for t, f in lines]
    gap = round(28 * SC)
    y = CY - (sum(b[3] - b[1] for b in sizes) + gap * (len(lines) - 1)) / 2
    for (t, f), b in zip(lines, sizes):
        d.text((CX - (b[2] - b[0]) / 2 - b[0], y - b[1]), t, font=f, fill=255)
        y += (b[3] - b[1]) + gap
    k = max(3, round(9 * SC)) | 1
    glow = mask.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(max(1, 16 * SC)))
    rgb = Image.new('RGB', (W, H), CREAM)
    rgb.paste(INK, (0, 0, W, H), mask)
    alpha = glow.copy()
    alpha.paste(255, (0, 0, W, H), mask)
    bb = alpha.getbbox() or (0, 0, 1, 1)
    return rgb.crop(bb), alpha.crop(bb), (bb[0], bb[1])


# ---------------------------------------------------------------- plan
def plan(N, song, card_secs):
    """-> P photo scenes, G garden scenes, G_text of them with cards, L s per photo, g s per plain garden, target."""
    C = len(card_secs)
    target = max(TARGET, song)
    P = max(1, min(N, NBG - C))
    G = NBG - P
    G_text = min(C, G)
    G_plain = G - G_text
    fixed = INTRO + OUTRO - NBG * XFADE + sum(card_secs) + 2 * XFADE * G_text
    L = clamp((target - fixed - G_plain * G_MIN) / N, L_MIN, L_MAX)
    g = 0.0
    if G_plain:
        g = max(G_MIN, (target - fixed - N * L) / G_plain)
        if L < L_MAX:
            g = min(g, G_MAX)
    return P, G, G_text, G_plain, L, g, target


def even_pick(n, m):
    """n distinct indices spread evenly over range(m) (n <= m)."""
    return [int((k + 0.5) * m / n) for k in range(n)] if n else []


def scene_order(P, G, cards):
    """56 scenes: photo scene j (int) or ('garden', [card indices]). Opening cards first, closing last, story and
    plain gardens spread evenly between the photos."""
    C = len(cards)
    if C <= G:
        n_open = sum(1 for c in cards if c['section'] == 'opening')
        n_close = sum(1 for c in cards if c['section'] == 'closing')
        story = [i for i, c in enumerate(cards) if c['section'] == 'story']
        M = G - n_open - n_close
        gaps = [0] * (P + 1)
        for k in range(M):
            gaps[min(P, int((k + 0.5) * (P + 1) / M))] += 1
        mid = []
        for j in range(P):
            mid += ['g'] * gaps[j]
            mid.append(j)
        mid += ['g'] * gaps[P]
        gpos = [i for i, x in enumerate(mid) if x == 'g']
        story_at = dict(zip([gpos[i] for i in even_pick(len(story), M)], story))
        mid = [('garden', [story_at[i]] if i in story_at else []) if x == 'g' else x for i, x in enumerate(mid)]
        return ([('garden', [i]) for i in range(n_open)] + mid
                + [('garden', [C - n_close + i]) for i in range(n_close)])
    # more cards than garden scenes: every garden scene holds cards, in reading order, as evenly as possible
    gaps = [0] * (P + 1)
    for k in range(G):
        gaps[min(P, int((k + 0.5) * (P + 1) / G))] += 1
    out, ci = [], 0
    sizes = [(C * (k + 1)) // G - (C * k) // G for k in range(G)]
    gk = 0
    for j in range(P + 1):
        for _ in range(gaps[j]):
            out.append(('garden', list(range(ci, ci + sizes[gk]))))
            ci += sizes[gk]
            gk += 1
        if j < P:
            out.append(j)
    return out


def view_box(motion, frac, bw, bh):
    """Source box inside the 110% base image for a scene's motion at fraction frac (0..1) of its time."""
    if motion['kind'] == 'zoom':
        z, fx = motion['z0'] + (motion['z1'] - motion['z0']) * frac, 0.5
    else:
        z, fx = motion['z'], motion['fx0'] + (motion['fx1'] - motion['fx0']) * frac
    w, h = bw / z, bh / z
    x0, y0 = (bw - w) * fx, (bh - h) / 2
    return (x0, y0, x0 + w, y0 + h)


def feather_mask(pw, ph):
    """Alpha for a soft-edge photo: 255 everywhere except the outer FEATHER_FRAC band of the short side, where a
    Gaussian-blurred ramp falls to ~0 at the photo's edge. The ramp never reaches further in than the band (the inner
    rectangle is forced back to 255), so the middle of the photo - where faces are - is never faded."""
    f = max(2, round(FEATHER_FRAC * min(pw, ph)))
    m = Image.new('L', (pw, ph), 0)
    h = f / 2.0                                   # step half-way into the band ...
    ImageDraw.Draw(m).rectangle([round(h), round(h), pw - 1 - round(h), ph - 1 - round(h)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(max(0.5, f / 6.0)))   # ... blurred +-3 sigma = exactly the band
    if pw > 2 * f and ph > 2 * f:
        m.paste(255, (f, f, pw - f, ph - f))
    return m, f


def photo_layout(w, h, safe_left):
    """Size and place for a w x h photo (after bar trim) -> pw, ph, card x (left edge of frame/photo), rule.
    Base fit: 50% x 70% box (as v4). If that leaves the photo shorter than GROW_BELOW_H of the frame, it grows, shape
    kept, until GROW_TO_H of the height or GROW_TO_W of the width, whichever comes first (never shrinks here).
    Centred at PHOTO_CX_FRAC across; moved right only as far as needed to clear the background's building
    (safe_left); kept RIGHT_MARGIN_FRAC inside the right edge, shrinking only if both cannot hold."""
    s = min((BOX_W - 2 * BORDER) / w, (BOX_H - 2 * BORDER) / h)
    rule = 'base'
    if h * s < GROW_BELOW_H * H:
        g = min(GROW_TO_H * H / h, GROW_TO_W * W / w)
        if g > s:
            s, rule = g, 'grown'
    right_max = W * (1 - RIGHT_MARGIN_FRAC)
    cw = w * s + 2 * BORDER
    x = PHOTO_CX_FRAC * W - cw / 2
    shift = 0.0
    if x < safe_left:
        shift, x = safe_left - x, safe_left
    if x + cw > right_max:
        x = max(safe_left, right_max - cw)
        if x + cw > right_max:
            s = (right_max - x - 2 * BORDER) / w
            rule += '+fit'
    pw, ph = max(1, round(w * s)), max(1, round(h * s))
    return pw, ph, round(x), rule, round(shift)


def make_card(path, caption, style='original', trim=None, safe_left=0.0):
    """Photo + cream border + soft shadow (original), or photo with feathered edges and no frame (soft-edge);
    + one-line caption just under where the frame sits. Geometry (photo size and place) is the same for both styles."""
    im = apply_trim(load_photo(path), trim)
    pw, ph, card_x, rule, shift = photo_layout(im.width, im.height, safe_left)
    im = im.resize((pw, ph), Image.LANCZOS)
    cw, ch = pw + 2 * BORDER, ph + 2 * BORDER
    cv_w, cv_h = cw + 2 * MARGIN, ch + 2 * MARGIN
    rgb = Image.new('RGB', (cv_w, cv_h), (0, 0, 0))
    if style == 'soft-edge':
        sh = Image.new('L', (cv_w, cv_h), 0)
        rgb.paste(im, (MARGIN + BORDER, MARGIN + BORDER))
        fm, fpx = feather_mask(pw, ph)
        sh.paste(fm, (MARGIN + BORDER, MARGIN + BORDER))
    else:
        sh = Image.new('L', (cv_w, cv_h), 0)
        ImageDraw.Draw(sh).rectangle([MARGIN + SHADOW_OFF[0], MARGIN + SHADOW_OFF[1],
                                      MARGIN + SHADOW_OFF[0] + cw - 1, MARGIN + SHADOW_OFF[1] + ch - 1],
                                     fill=int(255 * SHADOW_ALPHA))
        sh = sh.filter(ImageFilter.GaussianBlur(SHADOW_BLUR))
        card = Image.new('RGB', (cw, ch), CREAM)
        card.paste(im, (BORDER, BORDER))
        rgb.paste(card, (MARGIN, MARGIN))
        sh.paste(255, (MARGIN, MARGIN, MARGIN + cw, MARGIN + ch))
        fpx = 0
    x, y = card_x - MARGIN, round(CY - ch / 2) - MARGIN
    geo = {'photo_px': [pw, ph], 'card_px': [cw, ch], 'card_xy': [x + MARGIN, y + MARGIN], 'style': style,
           'feather_px': fpx, 'trim_px': list(trim or [0, 0, 0, 0]), 'size_rule': rule, 'shift_right_px': shift,
           'safe_left_px': round(safe_left)}
    cap = None
    if caption:
        f = font(TEXT_FONT, max(6, round(CAP_FONT_PX * SC)))
        top = y + MARGIN + ch + round(14 * SC)
        hh = f.getbbox('Hg')[3] - f.getbbox('Hg')[1]
        half = f.getlength(caption) / 2 + round(30 * SC)            # keep the whole caption on screen
        ccx = clamp(card_x + cw / 2, half, W - half)
        crgb, calpha, cxy, cbb = glow_render([caption], f, 0, ccx, top + hh / 2)
        cap = (crgb, calpha, cxy)
        geo['caption_bbox'] = cbb
    return rgb, sh, (x, y), geo, cap


def paste_faded(frame, rgb, alpha, xy, a):
    if a <= 0:
        return
    if a < 1:
        alpha = alpha.point([int(v * a + 0.5) for v in range(256)])
    frame.paste(rgb, xy, alpha)


def main():
    ap = argparse.ArgumentParser(description='LiteDesignz Garden of Memories slideshow builder')
    ap.add_argument('photos_dir')
    ap.add_argument('out')
    ap.add_argument('--music')
    ap.add_argument('--name', default='')
    ap.add_argument('--dates', default='')
    ap.add_argument('--text', help='customer text file (UTF-8): story, optional @opening/@closing/@caption lines')
    ap.add_argument('--theme', default='memorial',
                    help='shop theme (themes/themes.json): memorial (default, the v7 look), wedding, quinceanera, '
                         'sweet16, engagement, graduation')
    ap.add_argument('--bgs', default=None, help="background folder (default: the theme's)")
    ap.add_argument('--preset', default='medium', help='libx264 preset (default medium)')
    ap.add_argument('--style', choices=STYLES, default='soft-edge',
                    help='photo style: soft-edge (feathered edges, default - the approved standard) or original (crisp cream frame + shadow)')
    ap.add_argument('--size', default='1920x1080', help='frame size, e.g. 640x360 for a quick test (default 1920x1080)')
    # v7 (2026-12-13, owner): four opening title cards (gom_titles.py). Default with --name: whole-soft if --portrait
    # is given, else minimal. 'plain' = the v1-v6 name card.
    ap.add_argument('--title-style', choices=gom_titles.STYLES + ('plain',), default=None,
                    help='opening title card: hero, minimal, whole-soft, whole-print (or plain = old name card)')
    ap.add_argument('--portrait', help='photo for the opening title card (hero / whole-soft / whole-print)')
    ap.add_argument('--portrait-crop', help='hero only: x0,y0,x1 fractions of the portrait to show in the arch')
    ap.add_argument('--intro-only', action='store_true', help='render only the 8 s intro (title card proof), no report')
    a = ap.parse_args()
    t_start = time.time()
    try:
        sw, sh = (int(v) for v in a.size.lower().split('x'))
        assert sw >= 160 and sh >= 90 and sw % 2 == 0 and sh % 2 == 0
    except Exception:
        refuse(4, 'bad --size %r (use e.g. 1920x1080 or 640x360, even numbers)' % a.size)

    if not os.path.isdir(a.photos_dir):
        refuse(4, 'photo folder not found: %s' % a.photos_dir)
    theme_info = set_theme(a.theme, a.bgs)
    bg_files = [os.path.join(BGS_DIR, '%02d.jpg' % k) for k in range(NBG + 1)]
    missing = [os.path.basename(p) for p in bg_files if not os.path.isfile(p)]
    if missing:
        refuse(4, 'backgrounds missing in %s: %s' % (BGS_DIR, ', '.join(missing)))
    if a.music and not os.path.isfile(a.music):
        refuse(4, 'music file not found: %s' % a.music)
    if a.text and not os.path.isfile(a.text):
        refuse(4, 'text file not found: %s' % a.text)
    if os.path.exists(a.out):
        refuse(4, 'output already exists (never overwritten): %s' % a.out)

    layout_p = os.path.join(BGS_DIR, 'LAYOUT.json')
    layout = json.load(open(layout_p)) if os.path.isfile(layout_p) else {}
    b_right = layout.get('building_right', {})
    b_gap = layout.get('gap_frac', DEFAULT_GAP)
    if not os.path.isfile(layout_p):
        log('note: %s not found; photos keep left of %.0f%% clear on every background' % (layout_p, 100 * (DEFAULT_BUILDING + b_gap)))

    photos, closest = check_photos(a.photos_dir)
    N = len(photos)
    sec, caps, cards = {'opening': [], 'story': [], 'closing': []}, {}, []
    if a.text:
        sec, caps = parse_text(a.text)
        names = {p['file'] for p in photos}
        bad = [f for f in caps if f not in names]
        if bad:
            refuse(4, 'caption for a photo that is not in the folder: %s' % ', '.join(bad))
        fcap = font(TEXT_FONT, CAP_FONT_PX)
        long_caps = [f for f, t in caps.items() if fcap.getlength(t) > CAP_MAX_W or '\n' in t]
        if long_caps:
            refuse(4, 'caption too long for one line under: %s (shorten it, or move it into the story)'
                   % ', '.join(long_caps))
        cards = make_cards(sec)
    for p in photos:
        p['caption'] = caps.get(p['file'])

    song = ffprobe_duration(a.music) if a.music else 0.0
    P, G, G_text, G_plain, L, g, target = plan(N, song, [c['seconds'] for c in cards])
    per_scene = [0] * P
    for i in range(N):
        per_scene[(i * P) // N] += 1
    order = scene_order(P, G, cards)
    assert len(order) == NBG
    set_size(sw, sh)

    # 56 scenes after the intro, each overlapping the one before by XFADE; photo slots and card slots
    segs = [{'bg': 0, 'type': 'intro', 'start': 0.0, 'dur': INTRO, 'motion': {'kind': 'zoom', 'z0': 1.0, 'z1': ZOOM}}]
    slots, cslots = [], []
    i = drift = 0
    for k, sc in enumerate(order):
        start = segs[-1]['start'] + segs[-1]['dur'] - XFADE
        bg = k + 1
        tail = OUTRO if k == NBG - 1 else 0.0
        if isinstance(sc, tuple):
            fx = DRIFT_FX if drift % 2 == 0 else DRIFT_FX[::-1]
            drift += 1
            ci = sc[1]
            if ci:
                dur = sum(cards[c]['seconds'] for c in ci) + 2 * XFADE
                t0 = start + XFADE
                for c in ci:
                    cslots.append({'card': c, 'seg': len(segs), 'start': t0, 'end': t0 + cards[c]['seconds']})
                    t0 += cards[c]['seconds']
            else:
                dur = g
            segs.append({'bg': bg, 'type': 'garden-text' if ci else 'garden', 'start': start, 'dur': dur + tail,
                         'motion': {'kind': 'drift', 'z': DRIFT_Z, 'fx0': fx[0], 'fx1': fx[1]}, 'photos': 0,
                         'cards': ci})
        else:
            n = per_scene[sc]
            segs.append({'bg': bg, 'type': 'photo', 'start': start, 'dur': n * L + tail,
                         'motion': {'kind': 'zoom', 'z0': 1.0, 'z1': ZOOM}, 'photos': n, 'cards': []})
            for m in range(n):
                slots.append({'photo': i, 'seg': len(segs) - 1, 'start': start + m * L, 'end': start + (m + 1) * L})
                i += 1
    T = segs[-1]['start'] + segs[-1]['dur']
    assert i == N and [s['bg'] for s in segs] == list(range(NBG + 1))
    for cs in cslots:                     # no card may share any moment with a photo
        assert not any(sl['start'] < cs['end'] and cs['start'] < sl['end'] for sl in slots), 'card overlaps a photo'
    frames = int(round(T * FPS))
    log('theme %s (%d backgrounds)  photos %d on %d scenes  text cards %d on %d scenes  plain garden %d x %.2f s  '
        'L %.3f s  total %.3f s  frames %d  %dx%d' % (THEME, NBG + 1, N, P, len(cards), G_text, G_plain, g, L, T,
                                                     frames, W, H))

    name_card = make_name_card(a.name, a.dates) if (a.name or a.dates) else None
    tstyle = a.title_style or (('whole-soft' if a.portrait else 'minimal') if a.name else 'plain')
    title = None
    if tstyle != 'plain':
        if not a.name:
            refuse(2, '--title-style %s needs --name' % tstyle)
        pimg = None
        if tstyle in gom_titles.NEEDS_PORTRAIT:
            if not a.portrait or not os.path.isfile(a.portrait):
                refuse(2, '--title-style %s needs --portrait FILE (a photo of them)' % tstyle)
            pimg = load_photo(a.portrait)
        crop = None
        if a.portrait_crop:
            try:
                crop = tuple(float(v) for v in a.portrait_crop.split(','))
                assert len(crop) == 3 and 0 <= crop[0] < crop[2] <= 1 and 0 <= crop[1] < 1
            except (ValueError, AssertionError):
                refuse(2, 'bad --portrait-crop %r (use x0,y0,x1 fractions, e.g. 0.14,0.07,0.66)' % a.portrait_crop)
        title = gom_titles.build(tstyle, a.name, a.dates, pimg, crop, W, H, b_right.get('00', DEFAULT_BUILDING),
                                 font, INK, feather_mask)
        log('title card: %s  box %s' % (tstyle, title['bbox']))
    if a.intro_only:
        T, frames = INTRO, int(round(INTRO * FPS))
    fcard = font(TEXT_FONT, max(6, round(CARD_FONT_PX * SC)))
    line_h = CARD_FONT_PX * CARD_LINE_H * SC
    card_img = {}

    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', 'pipe:0']
    if a.music:
        cmd += ['-stream_loop', '-1', '-i', a.music]
        af = ('[1:a]aresample=48000,atrim=0:%.3f,asetpts=N/SR/TB,afade=t=in:st=0:d=2,afade=t=out:st=%.3f:d=5[a]'
              % (T, T - 5))
    else:
        cmd += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
        af = '[1:a]atrim=0:%.3f,asetpts=N/SR/TB[a]' % T
    tmp_out = a.out + '.part.mp4'
    # v6 (2026-12-13, owner's yes): convert RGB->YUV with the HD (BT.709) matrix and tag it, so TVs/phones show the
    # colours as made. Before, ffmpeg's default (BT.601) + no tags shifted colour as an HD player sees it (measured: avg
    # error 3.07 -> 1.53 of 255 on background 24). Layout, timing, photos and music are unchanged.
    vf = ('[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,'
          'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]')   # ffmpeg 8: frame props beat -color_* flags
    cmd += ['-filter_complex', vf + ';' + af, '-map', '[v]', '-map', '[a]',
            '-c:v', 'libx264', '-preset', a.preset, '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS),
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
            '-t', '%.3f' % T, '-movflags', '+faststart', tmp_out]
    errlog = open(a.out + '.ffmpeg.log', 'w')
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=errlog)

    bg_cache, card_cache = {}, {}
    black = Image.new('RGB', (W, H), (0, 0, 0))

    def base_of(si):
        if si not in bg_cache:
            im = Image.open(bg_files[segs[si]['bg']]).convert('RGB')
            bg_cache[si] = im.resize((round(W * ZOOM), round(H * ZOOM)), Image.LANCZOS)
        return bg_cache[si]

    def bg_frame(si, t):
        s = segs[si]
        base = base_of(si)
        box = view_box(s['motion'], clamp((t - s['start']) / s['dur'], 0, 1), base.width, base.height)
        return base.resize((W, H), Image.BILINEAR, box=box)

    try:
        for f in range(frames):
            t = f / FPS
            act = [k for k, s in enumerate(segs) if s['start'] <= t < s['start'] + s['dur']] or [len(segs) - 1]
            if len(act) == 1:
                frame = bg_frame(act[0], t)
            else:
                p, n = act[0], act[-1]
                frame = Image.blend(bg_frame(p, t), bg_frame(n, t), clamp((t - segs[n]['start']) / XFADE, 0, 1))
            for k in list(bg_cache):
                if k < act[0]:
                    del bg_cache[k]
            for sl in slots:
                if sl['start'] <= t < sl['end']:
                    pi = sl['photo']
                    if pi not in card_cache:
                        bgk = '%02d' % segs[sl['seg']]['bg']
                        safe = (b_right.get(bgk, DEFAULT_BUILDING) + b_gap) * W
                        card_cache[pi] = make_card(photos[pi]['path'], photos[pi]['caption'], a.style,
                                                   photos[pi]['trim'], safe)
                    rgb, al, xy, geo, cap = card_cache[pi]
                    photos[pi]['geometry'] = geo
                    pa = min(1.0, (t - sl['start']) / PFADE, (sl['end'] - t) / PFADE)
                    paste_faded(frame, rgb, al, xy, pa)
                    if cap:
                        paste_faded(frame, cap[0], cap[1], cap[2], pa)
            for pi in list(card_cache):
                if slots[pi]['end'] <= t:
                    del card_cache[pi]
            for cs in cslots:
                if cs['start'] <= t < cs['end']:
                    c = cs['card']
                    if c not in card_img:
                        card_img.clear()
                        card_img[c] = glow_render(cards[c]['lines'], fcard, line_h, CX, CY)
                        cards[c]['bbox'] = card_img[c][3]
                    rgb, al, xy, _ = card_img[c]
                    paste_faded(frame, rgb, al, xy, min(1.0, (t - cs['start']) / PFADE, (cs['end'] - t) / PFADE))
            if title is not None and t < INTRO - XFADE:
                frame = gom_titles.draw(frame, title, t, INTRO - XFADE, H)
            if name_card:
                ta = 0.0
                if t < INTRO - XFADE and title is None:
                    ta = min(1.0, (t - 0.5) / PFADE, (INTRO - XFADE - t) / PFADE)
                elif t >= T - OUTRO + 0.5 and not a.intro_only:
                    ta = min(1.0, (t - (T - OUTRO + 0.5)) / PFADE)
                paste_faded(frame, name_card[0], name_card[1], name_card[2], ta)
            if t > T - END_FADE and not a.intro_only:
                frame = Image.blend(frame, black, clamp((t - (T - END_FADE)) / END_FADE, 0, 1))
            proc.stdin.write(frame.tobytes())
            if f % 900 == 0 and f:
                el = time.time() - t_start
                log('  frame %d/%d  %.0f s elapsed, about %.0f s left' % (f, frames, el, el / f * (frames - f)))
        proc.stdin.close()
    except BrokenPipeError:
        pass
    rc = proc.wait()
    errlog.close()
    if rc != 0:
        log('ffmpeg failed (exit %d); see %s' % (rc, a.out + '.ffmpeg.log'))
        sys.exit(4)
    os.replace(tmp_out, a.out)
    if a.intro_only:
        log('done (intro only, %s title): %s' % (tstyle, a.out))
        return

    spare = NBG - min(N, NBG)
    if not cards:
        handling = 'no text'
    elif len(cards) <= spare:
        handling = ('%d text cards on %d of the %d backgrounds the photos did not need; %d plain garden scenes fill the '
                    'rest' % (len(cards), G_text, spare, G_plain))
    elif len(cards) <= NBG - 1:
        handling = ('%d text cards needed more than the %d spare backgrounds, so the %d photos share %d backgrounds '
                    '(up to %d per scene) and each card still has its own garden scene; the video runs longer'
                    % (len(cards), spare, N, P, max(per_scene)))
    else:
        handling = ('%d text cards exceed the %d garden scenes available, so the photos share 1 background and each '
                    'garden scene shows several cards in turn; the video runs longer' % (len(cards), NBG - 1))

    vdur, adur, fdur = ffprobe_duration(a.out, 'v:0'), ffprobe_duration(a.out, 'a:0'), ffprobe_duration(a.out)
    report = {
        'tool': 'gom_build.py v%d (LiteDesignz Garden of Memories slideshow)' % VERSION,
        'output': os.path.abspath(a.out),
        'theme': theme_info,
        'counts': {'photos': N, 'photo_scenes': P, 'garden_scenes': G, 'garden_text_scenes': G_text,
                   'garden_plain_scenes': G_plain, 'text_cards': len(cards), 'captions': len(caps),
                   'backgrounds_used': len(segs), 'background_count': NBG + 1,
                   'all_backgrounds_used': len(segs) == NBG + 1,
                   **({'all_57_backgrounds_used': len(segs) == NBG + 1} if NBG + 1 == 57 else {}),
                   'max_photos_per_scene': max(per_scene), 'small_photos_flagged': sum(1 for p in photos if p['small']),
                   'long_sentence_cards': sum(1 for c in cards if c['long_sentence'])},
        'text_handling': handling,
        'lengths': {'seconds_per_photo': round(L, 4), 'plain_garden_scene_s': round(g, 4) if G_plain else None,
                    'text_card_s_total': round(sum(c['seconds'] for c in cards), 3),
                    'intro_s': INTRO, 'outro_s': OUTRO, 'crossfade_s': XFADE, 'target_s': round(target, 3),
                    'planned_total_s': round(T, 3), 'measured_container_s': round(fdur, 3),
                    'measured_video_s': round(vdur, 3), 'measured_audio_s': round(adur, 3),
                    'measured_mmss': '%d:%06.3f' % (int(fdur // 60), fdur % 60), 'at_least_5_00': fdur >= 300 - 0.01,
                    'frames': frames, 'song_s': round(song, 3) if a.music else None},
        'formula': ('target = max(300, song); cards take max(6, chars/15 + 2) s each (+1 s clear of each crossfade); '
                    'L = clamp((target - fixed - plain*5) / N, 5, 14); plain garden scenes 5-6 s fill the rest'),
        'style': a.style,
        'video': {'size': [W, H], 'fps': FPS, 'style': a.style, 'feather_frac': FEATHER_FRAC if a.style == 'soft-edge' else 0, 'codec': 'h264 (libx264 crf 18, preset %s, BT.709 matrix+tags)' % a.preset,
                  'pix_fmt': 'yuv420p', 'audio': 'aac 192k 48 kHz stereo', 'border_px': BORDER, 'base_zoom': ZOOM,
                  'music': os.path.basename(a.music) if a.music else None,
                  'music_fades_s': {'in': 2, 'out': 5} if a.music else None},
        'text': {'name': a.name or None, 'dates': a.dates or None,
                 'file': os.path.abspath(a.text) if a.text else None,
                 'file_sha256': hashlib.sha256(open(a.text, 'rb').read()).hexdigest() if a.text else None,
                 'card_rule': 'split at sentence ends / paragraphs, at most %d lines and %d words, never mid-sentence; '
                              'max(%g, chars/%g + %g) s each' % (CARD_MAX_LINES, CARD_MAX_WORDS, CARD_MIN_S,
                                                                 CHARS_PER_S, CARD_PAD_S),
                 'captions': caps,
                 'cards': [dict(index=k, section=c['section'], text=c['text'], lines=c['lines'], words=c['words'],
                                chars=c['chars'], seconds=c['seconds'], long_sentence=c['long_sentence'],
                                bbox=c.get('bbox'), background='%02d.jpg' % segs[cs['seg']]['bg'],
                                start_s=round(cs['start'], 3), end_s=round(cs['end'], 3))
                           for k, (c, cs) in enumerate(zip(cards, sorted(cslots, key=lambda x: x['card'])))]},
        'duplicate_check': {'rule': 'sha256 equal, or dHash-256 within %d bits' % DHASH_LIMIT, 'duplicates': 0,
                            'closest_pair': closest},
        'small_photo_rule': 'short side under %d px after bar trim (flagged, still used)' % SMALL_PX,
        'layout': {'rule': ('base fit 50%% x 70%% of the frame; shorter than %d%% of the height -> grows (shape kept, '
                            'never cropped) to %d%% of the height or %d%% of the width, whichever first; centred at '
                            '%d%% across, moved right only to clear the building (bgs/LAYOUT.json + gap), %d%% inside '
                            'the right edge' % (GROW_BELOW_H * 100, GROW_TO_H * 100, GROW_TO_W * 100,
                                                PHOTO_CX_FRAC * 100, RIGHT_MARGIN_FRAC * 100)),
                   'layout_file': layout_p if os.path.isfile(layout_p) else None, 'gap_frac': b_gap,
                   'bar_trim_rule': ('edge lines >= %d%% within %d levels of the outer line, %d-%d%% of the side, '
                                     'ending in a hard edge (>= %d); rounded toward the bar'
                                     % (BAR_FRAC * 100, BAR_TOL, BAR_MIN * 100, BAR_MAX * 100, BAR_EDGE)),
                   'photos_trimmed': sum(1 for p in photos if any(p['trim'])),
                   'photos_grown': sum(1 for p in photos if (p.get('geometry') or {}).get('size_rule', '').startswith('grown')),
                   'photos_shifted_right': sum(1 for p in photos if (p.get('geometry') or {}).get('shift_right_px'))},
        'backgrounds': [{'file': '%02d.jpg' % s['bg'], 'type': s['type'], 'start_s': round(s['start'], 3),
                         'end_s': round(s['start'] + s['dur'], 3), 'photos': s.get('photos', 0),
                         'cards': s.get('cards', []), 'motion': s['motion']} for s in segs],
        'photos': [{'file': p['file'], 'width': p['width'], 'height': p['height'], 'trim_px': p['trim'], 'small': p['small'],
                    'sha256': p['sha256'], 'caption': p['caption'], 'background': '%02d.jpg' % segs[sl['seg']]['bg'],
                    'start_s': round(sl['start'], 3), 'end_s': round(sl['end'], 3),
                    'geometry': p.get('geometry')} for p, sl in zip(photos, slots)],
        'build_seconds': round(time.time() - t_start, 1),
    }
    rp = os.path.splitext(a.out)[0] + '.report.json'
    with open(rp, 'w') as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    log('done: %s  %s (%.3f s)  report %s' % (a.out, report['lengths']['measured_mmss'], fdur, rp))


if __name__ == '__main__':
    main()
