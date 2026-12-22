#!/usr/bin/env python3
"""verify_gom.py v6 VIDEO REPORT PHOTOS_DIR BGS_DIR OUT_JSON [TEXT_FILE] [--style original|soft-edge]
 - independent check of a gom_build.py video.
v6 (2026-12-22, themes): BGS_DIR is the theme's background folder (memorial: slideshow/bgs; packs:
slideshow/themes/<theme>/bgs). The background count comes from the report (gom_build v8 'background_count'; 57 before)
and must match the folder; backgrounds are looked up by file name; the cream of the original-style frame is the
theme's glow; a missing LAYOUT.json key falls back to the builder's 0.40 edge; the last scene is checked before the closing
name card appears. Everything else as v5.
Style (v4): at every photo slot, full-resolution pixels are compared with the photo itself and with the background
behind it: on the outer 1-2 px ring of the photo, just outside it, a band just inside the feather, and the centre.
original = hard edge (ring = photo, outside = cream frame); soft-edge = the ring blends to the garden (ring nearer the
background than the photo), outside = background, while the inside band and centre are still the untouched photo.

Reads frames back out of the MP4 and identifies, by pixels alone:
  * photo slots: the picture in the photo window, compared with every input photo;
  * photo scenes and the intro: the background in the left strip (never covered by a photo), compared with every
    bgs/NN.jpg at the same motion;
  * garden-only scenes: the WHOLE frame compared with every background at the same drift - this names the background
    and proves no photo is on screen (a photo leaves a large error);
  * garden scenes with a text card: the whole frame OUTSIDE the card's box (names the background, proves no photo),
    and INSIDE the box the frame must differ from the bare background (the card is really on screen).
Text (when TEXT_FILE is given): the file is re-read here (own parser) and every word and mark of the opening, story and
closing must appear in the cards, in order, nothing added or dropped; captions must match exactly; no card may share a
moment with a photo, and every card must sit on a garden scene.
Layout (v5): photos are compared after the same plain-bar trim the report names (trim_px), and every trimmed strip
must really be plain (one flat colour, a few thin marks allowed) - so no picture was cut. Each photo's size is
recomputed here from the rule (grow below 75% of the height to 82% height / 46% width, never crop), its left edge must
clear the building edge in BGS_DIR/LAYOUT.json (+ gap) and it must sit inside the frame; and in the frame itself the
whole area left of the photo must still be the bare background (the photo is not over the building).
Checks also: length at least 5:00, each photo exactly once, each background once and as scheduled (all 57 for v3+),
the end is black, ffprobe facts. Works at any --size the builder used. (v6: "all 57" = all of the theme's backgrounds.)"""
import json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageChops, ImageOps, ImageStat

argv = sys.argv[1:]
STYLE_ARG = None
if '--style' in argv:
    i = argv.index('--style'); STYLE_ARG = argv[i + 1]; del argv[i:i + 2]
sys.argv = [sys.argv[0]] + argv

video, report_p, photos_dir, bgs_dir, out_p = sys.argv[1:6]
text_p = sys.argv[6] if len(sys.argv) > 6 else None
rep = json.load(open(report_p))
version = int(re.search(r'v(\d+)', rep['tool']).group(1)) if re.search(r'v(\d+)', rep['tool']) else 1
W, H = rep['video']['size']
ZOOM = rep['video'].get('base_zoom', 1.10)
BORDER = rep['video'].get('border_px', 18)
AW, AH = 192, 108                     # analysis size
STRIP = 52                            # left 27% of the frame: photo cards start right of 31%
GARDEN_MAX_MSE = 60.0                 # error allowed on a garden scene outside any card (a photo card gives thousands)
TEXT_MIN_MSE = 40.0                   # inside a card's box the frame must differ at least this much from the bare bg
tmp = tempfile.mkdtemp(prefix='gomv-', dir=os.path.dirname(os.path.abspath(out_p)))
NB = int((rep.get('counts') or {}).get('background_count') or 57)     # v6: the theme's background count
THEME = (rep.get('theme') or {}).get('theme', 'memorial')
_on_disk = 0
while os.path.isfile(os.path.join(bgs_dir, '%02d.jpg' % _on_disk)):
    _on_disk += 1
if _on_disk != NB:
    sys.exit('verify_gom: %s has %d backgrounds but the report says %d (wrong BGS_DIR for theme %s?)'
             % (bgs_dir, _on_disk, NB, THEME))


def view_box(motion, frac, bw, bh):
    if motion['kind'] == 'zoom':
        z, fx = motion['z0'] + (motion['z1'] - motion['z0']) * frac, 0.5
    else:
        z, fx = motion['z'], motion['fx0'] + (motion['fx1'] - motion['fx0']) * frac
    w, h = bw / z, bh / z
    x0, y0 = (bw - w) * fx, (bh - h) / 2
    return (x0, y0, x0 + w, y0 + h)


def probe():
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,'
                        'channels,bit_rate,nb_frames,duration', '-of', 'json', video],
                       capture_output=True, text=True).stdout
    return json.loads(o)


def frame(t):
    p = os.path.join(tmp, 'f.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t, '-i', video, '-frames:v', '1', p], check=True)
    return Image.open(p).convert('RGB')


def mse(a, b):
    return sum(v * v for v in ImageStat.Stat(ImageChops.difference(a, b)).rms) / 3


def mse_outside(a, b, box):
    d = ImageChops.difference(a, b)
    d.paste((0, 0, 0), box)
    total = a.width * a.height
    inside = max(0, box[2] - box[0]) * max(0, box[3] - box[1])
    return sum(v * v for v in ImageStat.Stat(d).rms) / 3 * total / max(1, total - inside)


TRIM = {p['file']: ((p.get('geometry') or {}).get('trim_px') or p.get('trim_px') or [0, 0, 0, 0]) for p in rep['photos']}


def load_photo(f):
    im = ImageOps.exif_transpose(Image.open(os.path.join(photos_dir, f))).convert('RGB')
    l, t, r, b = TRIM.get(f, [0, 0, 0, 0])
    return im.crop((l, t, im.width - r, im.height - b)) if any((l, t, r, b)) else im


def strip_plain(img, tol=16, pix_frac=0.85, line_frac=0.90):
    """A bar, not picture: the median colour of nearly every line (rows of a top/bottom strip, columns of a side strip)
    is the same flat colour, and most of the strip's pixels are that colour. Thin marks inside a bar (status-bar text,
    a home indicator) cannot move a line's median; real picture changes it from line to line, so it never passes."""
    horiz = img.width >= img.height
    sm = img.resize((max(1, min(img.width, 300)), max(1, min(img.height, 300))), Image.BOX)
    px = sm.load()
    n_lines, n_len = (sm.height, sm.width) if horiz else (sm.width, sm.height)

    def near(a, b):
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2])) <= tol

    lines = [[px[i, k] if horiz else px[k, i] for i in range(n_len)] for k in range(n_lines)]
    meds = [tuple(sorted(q[c] for q in ln)[len(ln) // 2] for c in range(3)) for ln in lines]
    ref = tuple(sorted(m[c] for m in meds)[len(meds) // 2] for c in range(3))
    same_lines = sum(1 for m in meds if near(m, ref)) >= line_frac * n_lines
    same_pix = sum(1 for ln in lines for q in ln if near(q, ref)) >= pix_frac * n_lines * n_len
    return same_lines and same_pix


def bar_ok(raw, side, n, tol=16, edge=18):
    """trimmed strip of n px on side is a plain bar AND meets the kept picture at a hard edge (within 16 px; the builder finds it on a 600 px copy)."""
    W0, H0 = raw.size
    box = {'l': (0, 0, n, H0), 't': (0, 0, W0, n), 'r': (W0 - n, 0, W0, H0), 'b': (0, H0 - n, W0, H0)}[side]
    strip = raw.crop(box)
    if not strip_plain(strip, tol):
        return False
    sm = strip.resize((max(1, min(strip.width, 300)), max(1, min(strip.height, 300))), Image.BOX)
    d = list(sm.getdata())
    ref = tuple(sorted(q[c] for q in d)[len(d) // 2] for c in range(3))
    best = 0.0
    for k in range(16):
        if side in 'tb':
            y = n + k if side == 't' else H0 - n - 1 - k
            if not 0 <= y < H0:
                break
            ln = raw.crop((0, y, W0, y + 1)).resize((min(W0, 300), 1), Image.BOX)
        else:
            x = n + k if side == 'l' else W0 - n - 1 - k
            if not 0 <= x < W0:
                break
            ln = raw.crop((x, 0, x + 1, H0)).resize((1, min(H0, 300)), Image.BOX)
        q = list(ln.getdata())
        best = max(best, sum(max(abs(v[0] - ref[0]), abs(v[1] - ref[1]), abs(v[2] - ref[2])) for v in q) / len(q))
    return best >= edge


photos = {f: load_photo(f) for f in sorted(os.listdir(photos_dir))}
bgsmall = {k: Image.open(os.path.join(bgs_dir, '%02d.jpg' % k)).convert('RGB')
           .resize((round(AW * ZOOM), round(AH * ZOOM)), Image.LANCZOS) for k in range(NB)}


def expected(k, motion, frac):
    b = bgsmall[k]
    return b.resize((AW, AH), Image.BILINEAR, box=view_box(motion, frac, b.width, b.height))


res = {'ffprobe': probe(), 'photos': [], 'backgrounds': [], 'text': None}
cards = (rep.get('text') or {}).get('cards') or []

for p in rep['photos']:
    t = (p['start_s'] + p['end_s']) / 2
    g = p['geometry']
    x, y = g['card_xy'][0] + BORDER, g['card_xy'][1] + BORDER
    pw, ph = g['photo_px']
    m = max(1, round(pw * 0.01))
    fr = frame(t).crop((x + m, y + m, x + pw - m, y + ph - m)).resize((48, 48))
    scores = sorted((mse(fr, im.resize((48, 48), box=(im.width * m / pw, im.height * m / ph,
                                                        im.width * (pw - m) / pw, im.height * (ph - m) / ph))), f)
                    for f, im in photos.items())
    res['photos'].append({'slot_file': p['file'], 'at_s': round(t, 2), 'seen': scores[0][1],
                          'mse': round(scores[0][0], 1),
                          'runner_up_mse': round(scores[1][0], 1) if len(scores) > 1 else None,
                          'ok': scores[0][1] == p['file']})

last_i = len(rep['backgrounds']) - 1
for i, b in enumerate(rep['backgrounds']):
    s, e = b['start_s'], b['end_s']
    row = {'slot_file': b['file'], 'type': b['type']}
    if b['type'] == 'garden-text':
        c = cards[b['cards'][0]]
        t = (c['start_s'] + c['end_s']) / 2
        bx = c['bbox']
        box = (int(bx[0] * AW / W) - 1, int(bx[1] * AH / H) - 1, int(bx[2] * AW / W + 2), int(bx[3] * AH / H + 2))
        fr = frame(t).resize((AW, AH), Image.BILINEAR)
        frac = (t - s) / (e - s)
        scores = sorted((mse_outside(fr, expected(k, b['motion'], frac), box), k) for k in range(NB))
        k0 = scores[0][1]
        inside = mse(fr.crop(box), expected(k0, b['motion'], frac).crop(box))
        row.update(at_s=round(t, 2), seen='%02d.jpg' % k0, mse=round(scores[0][0], 1),
                   runner_up_mse=round(scores[1][0], 1), text_box_mse=round(inside, 1),
                   ok='%02d.jpg' % k0 == b['file'] and scores[0][0] <= GARDEN_MAX_MSE and inside >= TEXT_MIN_MSE)
    else:
        # v6: the last scene is checked BEFORE the closing name card appears (gom_build shows it from T - OUTRO + 0.5);
        # with the card on screen a clean garden could pass or fail by luck (wedding test 12-22: mse 60.3 vs limit 60).
        outro = rep['lengths'].get('outro_s', 10.0)
        t = (s + e) / 2 if i != last_i else min((s + e) / 2, e - 6, e - outro + 0.5 - 0.6)
        t = max(t, s + 1.2)
        frac = (t - s) / (e - s)
        fr = frame(t).resize((AW, AH), Image.BILINEAR)
        if b['type'] == 'garden':
            scores = sorted((mse(fr, expected(k, b['motion'], frac)), k) for k in range(NB))
        else:
            fs = fr.crop((0, 0, STRIP, AH))
            scores = sorted((mse(fs, expected(k, b['motion'], frac).crop((0, 0, STRIP, AH))), k) for k in range(NB))
        seen = '%02d.jpg' % scores[0][1]
        row.update(at_s=round(t, 2), seen=seen, mse=round(scores[0][0], 1), runner_up_mse=round(scores[1][0], 1),
                   ok=seen == b['file'] and (b['type'] != 'garden' or scores[0][0] <= GARDEN_MAX_MSE))
    res['backgrounds'].append(row)

if text_p:
    raw = open(text_p, encoding='utf-8').read().replace('\r\n', '\n').replace('\r', '\n').lstrip('﻿')
    sec, caps, cur = {'opening': [], 'story': [], 'closing': []}, {}, 'story'
    for line in raw.split('\n'):
        st = line.strip()
        if st in ('@opening', '@story', '@closing'):
            cur = st[1:]
        elif st.startswith('@caption '):
            f, _, txt = st[len('@caption '):].partition(': ')
            caps[f.strip()] = txt.strip()
        else:
            sec[cur].append(line)
    want = ' '.join(' '.join(sec[k]) for k in ('opening', 'story', 'closing')).split()
    got = ' '.join(c['text'] for c in cards).split()
    photo_slots = [(p['start_s'], p['end_s']) for p in rep['photos']]
    overlaps = [c['index'] for c in cards if any(a < c['end_s'] and c['start_s'] < b2 for a, b2 in photo_slots)]
    btype = {b['file']: b['type'] for b in rep['backgrounds']}
    on_garden = all(btype.get(c['background']) == 'garden-text' for c in cards)
    seen_caps = {p['file']: p['caption'] for p in rep['photos'] if p.get('caption')}
    res['text'] = {'words_in_file': len(want), 'words_in_cards': len(got), 'words_exact_in_order': want == got,
                   'first_difference': next(({'at_word': i, 'file': a, 'card': b2} for i, (a, b2)
                                             in enumerate(zip(want, got)) if a != b2), None),
                   'captions_exact': caps == seen_caps, 'captions': len(caps), 'cards': len(cards),
                   'cards_overlapping_a_photo': overlaps, 'cards_on_garden_scenes_only': on_garden,
                   'card_seconds_rule_ok': all(abs(c['seconds'] - max(6, c['chars'] / 15 + 2)) < 0.01 for c in cards)}


# ---- photo style (v4)
CREAM = tuple((rep.get('theme') or {}).get('glow') or (250, 244, 234))   # v6: the theme's glow = the frame cream
style_rep = rep.get('style') or rep['video'].get('style') or 'original'
style_want = STYLE_ARG or style_rep
bgfull = {}


def bg_at(fname, t):
    seg = next(b for b in rep['backgrounds'] if b['file'] == fname)
    if fname not in bgfull:
        bgfull[fname] = Image.open(os.path.join(bgs_dir, fname)).convert('RGB').resize(
            (round(W * ZOOM), round(H * ZOOM)), Image.LANCZOS)
    b = bgfull[fname]
    frac = min(1.0, max(0.0, (t - seg['start_s']) / (seg['end_s'] - seg['start_s'])))
    return b.resize((W, H), Image.BILINEAR, box=view_box(seg['motion'], frac, b.width, b.height))


def mad(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


def ring(img, x0, y0, x1, y1, d0, d1):
    """pixels at depth d0..d1 (inclusive) inside the rectangle x0,y0..x1,y1 (exclusive), as one strip image"""
    parts = [img.crop((x0 + d0, y0 + d0, x1 - d0, y0 + d1 + 1)), img.crop((x0 + d0, y1 - d1 - 1, x1 - d0, y1 - d0)),
             img.crop((x0 + d0, y0 + d1 + 1, x0 + d1 + 1, y1 - d1 - 1)), img.crop((x1 - d1 - 1, y0 + d1 + 1, x1 - d0, y1 - d1 - 1))]
    w = sum(p.width * p.height for p in parts)
    out = Image.new('RGB', (w, 1)); k = 0
    for p in parts:
        data = list(p.getdata()); sub = Image.new('RGB', (len(data), 1)); sub.putdata(data); out.paste(sub, (k, 0)); k += len(data)
    return out


style_rows = []
for p in rep['photos']:
    t = (p['start_s'] + p['end_s']) / 2
    g = p['geometry']
    x, y = g['card_xy'][0] + BORDER, g['card_xy'][1] + BORDER
    pw, ph = g['photo_px']
    fpx = g.get('feather_px') or max(2, round(0.06 * min(pw, ph)))
    fr = frame(t)
    bg = bg_at(p['background'], t)
    ph_img = load_photo(p['file']).resize((pw, ph), Image.LANCZOS)
    exp_ph = bg.copy(); exp_ph.paste(ph_img, (x, y))           # the photo where it should be, background around it
    X1, Y1 = x + pw, y + ph
    r_fr, r_ph, r_bg = (ring(im, x, y, X1, Y1, 1, 2) for im in (fr, exp_ph, bg))
    o_fr = ring(fr, x - 5, y - 5, X1 + 5, Y1 + 5, 1, 2)       # 3-4 px OUTSIDE the photo
    o_bg = ring(bg, x - 5, y - 5, X1 + 5, Y1 + 5, 1, 2)
    i_fr, i_ph = (ring(im, x, y, X1, Y1, fpx + 2, fpx + 4) for im in (fr, exp_ph))
    cx0, cy0 = x + int(pw * 0.35), y + int(ph * 0.35)
    c_fr, c_ph = fr.crop((cx0, cy0, x + int(pw * 0.65), y + int(ph * 0.65))), exp_ph.crop((cx0, cy0, x + int(pw * 0.65), y + int(ph * 0.65)))
    row = {'photo': p['file'], 'at_s': round(t, 2), 'feather_px': fpx,
           'edge_ring_vs_photo': round(mad(r_fr, r_ph), 1), 'edge_ring_vs_background': round(mad(r_fr, r_bg), 1),
           'outside_vs_background': round(mad(o_fr, o_bg), 1),
           'outside_vs_cream': round(mad(o_fr, Image.new('RGB', o_fr.size, CREAM)), 1),
           'inside_band_vs_photo': round(mad(i_fr, i_ph), 1), 'centre_vs_photo': round(mad(c_fr, c_ph), 1)}
    if style_want == 'soft-edge':
        row['ok'] = (row['edge_ring_vs_background'] < row['edge_ring_vs_photo'] and row['edge_ring_vs_background'] < 20
                     and row['outside_vs_background'] < 12 and row['inside_band_vs_photo'] < 12 and row['centre_vs_photo'] < 12)
    else:
        row['ok'] = (row['edge_ring_vs_photo'] < row['edge_ring_vs_background'] and row['edge_ring_vs_photo'] < 12
                     and row['outside_vs_cream'] < 20 and row['inside_band_vs_photo'] < 12 and row['centre_vs_photo'] < 12)
    style_rows.append(row)
res['style'] = {'requested': style_want, 'report_says': style_rep, 'matches_report': style_want == style_rep,
                'photos_checked': len(style_rows), 'photos_ok': sum(r['ok'] for r in style_rows), 'rows': style_rows}

# ---- layout (v5)
layout_rows = []
if version >= 5:
    lay_p = os.path.join(bgs_dir, 'LAYOUT.json')
    lay = json.load(open(lay_p)) if os.path.isfile(lay_p) else {}
    gap = lay.get('gap_frac', 0.02)
    BOXW, BOXH = 0.50 * W, 0.70 * H
    for p in rep['photos']:
        g = p['geometry']
        f = p['file']
        raw = ImageOps.exif_transpose(Image.open(os.path.join(photos_dir, f))).convert('RGB')
        l, t, r, b = TRIM.get(f, [0, 0, 0, 0])
        trim_ok = all(bar_ok(raw, sd, n) for sd, n in (('l', l), ('t', t), ('r', r), ('b', b)) if n)
        w0, h0 = raw.width - l - r, raw.height - t - b
        sc = min((BOXW - 2 * BORDER) / w0, (BOXH - 2 * BORDER) / h0)
        if h0 * sc < 0.75 * H:
            sc = max(sc, min(0.82 * H / h0, 0.46 * W / w0))
        pw, ph = g['photo_px']
        fitted = '+fit' in (g.get('size_rule') or '')
        size_ok = (abs(pw - w0 * sc) <= 2 and abs(ph - h0 * sc) <= 2) or (fitted and pw < w0 * sc)
        shape_ok = abs(pw / ph - w0 / h0) <= 0.02 * (w0 / h0) + 2.0 / ph
        x0, y0 = g['card_xy']
        cw, ch = g['card_px']
        edge = (lay.get('building_right', {}).get(p['background'][:2], 0.40) + gap) * W
        clear_ok = x0 >= edge - 1
        inside_ok = x0 >= 0 and y0 >= 0 and x0 + cw <= W * 0.98 + 1 and y0 + ch <= H
        # frame: everything left of the photo (and its shadow) is the bare background
        t_mid = (p['start_s'] + p['end_s']) / 2
        cut = max(4, int((x0 - 0.03 * W) * AW / W))
        seg = next(bb for bb in rep['backgrounds'] if bb['file'] == p['background'])
        frac = (t_mid - seg['start_s']) / (seg['end_s'] - seg['start_s'])
        fr = frame(t_mid).resize((AW, AH), Image.BILINEAR).crop((0, 0, cut, AH))
        left_mse = mse(fr, expected(int(p['background'][:2]), seg['motion'], frac).crop((0, 0, cut, AH)))
        row = {'photo': f, 'background': p['background'], 'trim_px': [l, t, r, b], 'trimmed_strips_plain': trim_ok,
               'photo_px': [pw, ph], 'expected_px': [round(w0 * sc), round(h0 * sc)], 'size_ok': size_ok,
               'shape_kept': shape_ok, 'left_px': x0, 'building_clear_px': round(edge), 'clear_of_building': clear_ok,
               'inside_frame': inside_ok, 'left_of_photo_mse': round(left_mse, 1),
               'left_of_photo_is_background': left_mse <= GARDEN_MAX_MSE,
               'height_frac': round(ph / H, 3), 'width_frac': round(pw / W, 3)}
        row['ok'] = all(row[k] for k in ('trimmed_strips_plain', 'size_ok', 'shape_kept', 'clear_of_building',
                                         'inside_frame', 'left_of_photo_is_background'))
        layout_rows.append(row)
res['layout'] = {'photos_checked': len(layout_rows), 'photos_ok': sum(r['ok'] for r in layout_rows),
                 'photos_trimmed': sum(1 for r in layout_rows if any(r['trim_px'])), 'rows': layout_rows}

dur = float(res['ffprobe']['format']['duration'])
res['end_frame_mean_rgb'] = [round(v, 1) for v in ImageStat.Stat(frame(dur - 0.05)).mean]
seen_p = [r['seen'] for r in res['photos']]
seen_b = [r['seen'] for r in res['backgrounds']]
sched_b = [b['file'] for b in rep['backgrounds']]
gardens = [r for r in res['backgrounds'] if r['type'] in ('garden', 'garden-text')]
s = res['summary'] = {
    'duration_s': dur, 'duration_mmss': '%d:%06.3f' % (int(dur // 60), dur % 60), 'at_least_5_00': dur >= 300 - 0.01,
    'photos_expected': len(photos), 'photo_slots': len(seen_p), 'photo_slots_ok': sum(r['ok'] for r in res['photos']),
    'each_photo_once': sorted(seen_p) == sorted(photos),
    'background_slots': len(seen_b), 'background_slots_ok': sum(r['ok'] for r in res['backgrounds']),
    'distinct_backgrounds_seen': len(set(seen_b)),
    'each_background_at_most_once': len(set(seen_b)) == len(seen_b) and seen_b == sched_b,
    'theme': THEME, 'background_count': NB,
    'all_backgrounds_used': sorted(seen_b) == ['%02d.jpg' % k for k in range(NB)],
    'garden_scenes': len(gardens), 'garden_scenes_clean': sum(r['ok'] for r in gardens),
    'text_cards_seen_on_screen': sum(1 for r in res['backgrounds'] if r['type'] == 'garden-text' and r['ok']),
    'ends_black': max(res['end_frame_mean_rgb']) < 8,
}
s['pass'] = (s['at_least_5_00'] and s['each_photo_once'] and s['photo_slots_ok'] == s['photo_slots']
             and s['background_slots_ok'] == s['background_slots'] and s['each_background_at_most_once']
             and s['garden_scenes_clean'] == s['garden_scenes'] and s['ends_black']
             and (version < 3 or s['all_backgrounds_used']))
if NB == 57:
    s['all_57_backgrounds_used'] = s['all_backgrounds_used']        # v5 key, kept for memorial readers
s['style'] = res['style']['requested']
s['style_ok'] = res['style']['matches_report'] and res['style']['photos_ok'] == res['style']['photos_checked']
s['pass'] = s['pass'] and s['style_ok']
if version >= 5:
    s['layout_ok'] = res['layout']['photos_ok'] == res['layout']['photos_checked']
    s['photos_trimmed'] = res['layout']['photos_trimmed']
    s['smallest_photo_height_frac'] = min((r['height_frac'] for r in layout_rows), default=None)
    s['pass'] = s['pass'] and s['layout_ok']
if res['text']:
    tx = res['text']
    s['text_exact'] = tx['words_exact_in_order'] and tx['captions_exact']
    s['pass'] = (s['pass'] and s['text_exact'] and not tx['cards_overlapping_a_photo']
                 and tx['cards_on_garden_scenes_only'] and tx['card_seconds_rule_ok'])
json.dump(res, open(out_p, 'w'), indent=1, ensure_ascii=False)
for f in os.listdir(tmp):
    os.remove(os.path.join(tmp, f))
os.rmdir(tmp)
print(json.dumps(s, indent=1))
if res['text']:
    print(json.dumps(res['text'], indent=1, ensure_ascii=False))
for r in res['photos'] + res['backgrounds'] + layout_rows:
    if not r['ok']:
        print('MISMATCH', r)
