#!/usr/bin/env python3
"""LiteDesignz Garden of Memories - "HOW IT WORKS" Etsy listing image (2000x2000 PNG).

make_how_it_works.py [--garden BG.jpg] FRAME.png OUT.png [PHOTO_X0 Y0 X1 Y1 in frame px, to put the Sample image label under it]
FRAME = a real 1920x1080 frame pulled from a gom_build.py video (sample photos only).
Everything else is drawn here: TV, type, badges, steps. Fonts: Cormorant Garamond (OFL, workspace fonts/),
Roboto (Apache 2.0, Android system font). Top-right 320x320 is kept clear for Etsy's heart/share icons.
Only claims the slideshow really delivers (owner's list, 2026-12-08)."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

GARDEN = None                          # --garden BG.jpg: put the whole design on a cream card over a soft garden
if '--garden' in sys.argv:
    i = sys.argv.index('--garden'); GARDEN = sys.argv[i + 1]; del sys.argv[i:i + 2]
FRAME, OUT = sys.argv[1], sys.argv[2]
S = 2000
FONTS = '/data/data/com.termux/files/home/.local/share/StarNet/workspaces/webdesigner/fonts/'
ROBOTO = '/system/fonts/Roboto-Regular.ttf'

BG_TOP, BG_BOT = (252, 248, 241), (245, 237, 225)
INK = (74, 52, 38)
SOFT = (112, 90, 74)
SAGE, SAGE_LIGHT = (128, 146, 112), (231, 237, 224)
GOLD = (190, 160, 118)
CLEAR = (S - 320, 0, S, 320)          # Etsy icon zone: no text here


def serif(px, italic=False):
    return ImageFont.truetype(FONTS + ('CormorantGaramond-Italic.ttf' if italic else 'CormorantGaramond-Medium.ttf'), px)


def sans(px, wght=400):
    f = ImageFont.truetype(ROBOTO, px)
    f.set_variation_by_axes([wght, 100, 0])
    return f


def spaced(d, xy, text, f, fill, track, anchor_center=True):
    """letter-spaced text centred on xy[0] (top at xy[1])"""
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x = xy[0] - total / 2 if anchor_center else xy[0]
    boxes = []
    for c, w in zip(text, widths):
        d.text((x, xy[1]), c, font=f, fill=fill)
        x += w + track
    return (xy[0] - total / 2, xy[1], xy[0] + total / 2)


def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w in text.split():
        cand = (cur + ' ' + w).strip()
        if cur and d.textlength(cand, font=f) > maxw:
            out.append(cur)
            cur = w
        else:
            cur = cand
    out.append(cur)
    return out


img = Image.new('RGB', (S, S))
g = ImageDraw.Draw(img)
for y in range(S):                     # soft vertical warm gradient
    t = y / (S - 1)
    g.line([(0, y), (S, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)))

# faint warm glow behind the TV
glow = Image.new('L', (S, S), 0)
ImageDraw.Draw(glow).ellipse([180, 220, 1820, 1220], fill=120)
glow = glow.filter(ImageFilter.GaussianBlur(160))
img.paste(Image.new('RGB', (S, S), (255, 241, 214)), (0, 0), glow)
d = ImageDraw.Draw(img)
texts = []                             # (bbox) of every text item, to prove the icon zone stays clear

# ---- title
f_t = serif(132)
bb = spaced(d, (S / 2, 58), 'HOW IT WORKS', f_t, INK, 14)
texts.append((bb[0], 58, bb[2], 58 + 120))
f_sub = serif(60, italic=True)
sub = 'Garden of Memories memorial slideshow'
w = d.textlength(sub, font=f_sub)
d.text((S / 2 - w / 2, 205), sub, font=f_sub, fill=SOFT)
texts.append((S / 2 - w / 2, 205, S / 2 + w / 2, 270))
d.line([(S / 2 - 70, 292), (S / 2 + 70, 292)], fill=GOLD, width=3)

# ---- TV with a real slideshow frame
SW, SH = 1344, 756                     # screen 16:9
BZ = 18
tx0 = (S - SW) // 2 - BZ
ty0 = 330
tv_w, tv_h = SW + 2 * BZ, SH + 2 * BZ
sh = Image.new('L', (S, S), 0)
ImageDraw.Draw(sh).rounded_rectangle([tx0 + 10, ty0 + 30, tx0 + tv_w - 10, ty0 + tv_h + 40], 26, fill=110)
sh = sh.filter(ImageFilter.GaussianBlur(34))
img.paste(Image.new('RGB', (S, S), (120, 96, 76)), (0, 0), sh)
d = ImageDraw.Draw(img)
# stand: slim neck + base
cx = S // 2
d.rounded_rectangle([cx - 34, ty0 + tv_h - 6, cx + 34, ty0 + tv_h + 46], 6, fill=(58, 54, 52))
d.rounded_rectangle([cx - 230, ty0 + tv_h + 40, cx + 230, ty0 + tv_h + 58], 9, fill=(46, 43, 41))
d.rounded_rectangle([tx0, ty0, tx0 + tv_w, ty0 + tv_h], 22, fill=(28, 26, 25))
d.rounded_rectangle([tx0 + 3, ty0 + 3, tx0 + tv_w - 3, ty0 + tv_h - 3], 20, outline=(70, 66, 63), width=2)
fr = Image.open(FRAME).convert('RGB').resize((SW, SH), Image.LANCZOS)
img.paste(fr, (tx0 + BZ, ty0 + BZ))
# gentle screen sheen
sheen = Image.new('L', (SW, SH), 0)
ImageDraw.Draw(sheen).polygon([(0, 0), (int(SW * 0.42), 0), (int(SW * 0.18), SH), (0, SH)], fill=16)
sheen = sheen.filter(ImageFilter.GaussianBlur(40))
img.paste(Image.new('RGB', (SW, SH), (255, 255, 255)), (tx0 + BZ, ty0 + BZ), sheen)
d = ImageDraw.Draw(img)
# "Sample image" label, bottom-left of the screen (over the soft lawn, not the photo)
f_lab = sans(28, 500)
lab = 'Sample image'
lw = d.textlength(lab, font=f_lab)
# centred just under the sample photo (photo box in frame px from argv[3..6], else bottom-left)
if len(sys.argv) >= 7:
    px0, py0, px1, py1 = (float(v) for v in sys.argv[3:7])
    k = SW / 1920.0
    lx = tx0 + BZ + (px0 + px1) / 2 * k - (lw + 36) / 2
    ly = ty0 + BZ + py1 * k + 14
else:
    lx, ly = tx0 + BZ + 24, ty0 + BZ + SH - 64
d.rounded_rectangle([lx, ly, lx + lw + 36, ly + 44], 22, fill=(255, 252, 246))
d.text((lx + 18, ly + 7), lab, font=f_lab, fill=INK)
texts.append((lx, ly, lx + lw + 36, ly + 44))
SCREEN = (tx0 + BZ, ty0 + BZ, tx0 + BZ + SW, ty0 + BZ + SH)

# ---- badges (2 rows: 3 + 2)
f_b = sans(33, 650)
rows = [['UP TO 60 PHOTOS', 'MUSIC INCLUDED', 'YOUR WORDS'], ['NAMES & DATES', 'HIGH DEFINITION VIDEO']]
by = ty0 + tv_h + 104
for row in rows:
    ws = [d.textlength(t, font=f_b) + 3 * (len(t) - 1) + 96 for t in row]
    gap = 26
    x = S / 2 - (sum(ws) + gap * (len(ws) - 1)) / 2
    for t, bw in zip(row, ws):
        d.rounded_rectangle([x, by, x + bw, by + 74], 37, fill=SAGE_LIGHT, outline=SAGE, width=3)
        d.ellipse([x + 26, by + 31, x + 38, by + 43], fill=SAGE)
        spaced(d, (x + 50, by + 18), t, f_b, INK, 3, anchor_center=False)
        texts.append((x, by, x + bw, by + 74))
        x += bw + gap
    by += 92

# ---- steps (5 columns)
steps = [('Order on Etsy', 'Choose this listing and check out.'),
         ('Upload your photos', 'We send a private Google Drive or Dropbox link after checkout. Up to 60 photos.'),
         ('Share your words', 'Names, dates and your own words, used exactly as written.'),
         ('We create your tribute', 'About 5 minutes, set among over 50 of our own garden scenes, with music.'),
         ('Receive your video', 'High definition MP4, ready for the service or to share with family.')]
col_w, top = 384, by + 40
x0 = (S - 5 * col_w) / 2
cy = top + 46
d.line([(x0 + col_w / 2, cy), (x0 + col_w * 4.5, cy)], fill=GOLD, width=3)
f_n, f_h, f_s = serif(64), sans(40, 650), sans(33, 400)
head_lines = max(len(wrap(d, h, f_h, col_w - 24)) for h, _ in steps)
for i, (h, s) in enumerate(steps):
    ccx = x0 + col_w * (i + 0.5)
    d.ellipse([ccx - 46, cy - 46, ccx + 46, cy + 46], fill=SAGE, outline=(252, 248, 241), width=6)
    n = str(i + 1)
    nb = d.textbbox((0, 0), n, font=f_n)
    d.text((ccx - (nb[0] + nb[2]) / 2, cy - (nb[1] + nb[3]) / 2), n, font=f_n, fill=(255, 255, 255))
    y = cy + 70
    hl = wrap(d, h, f_h, col_w - 24)
    y += (head_lines - len(hl)) * 25          # one-line headings sit centred against two-line ones
    for ln in hl:
        lw = d.textlength(ln, font=f_h)
        d.text((ccx - lw / 2, y), ln, font=f_h, fill=INK)
        texts.append((ccx - lw / 2, y, ccx + lw / 2, y + 48))
        y += 50
    y = cy + 70 + head_lines * 50 + 12         # descriptions all start on one line
    for ln in wrap(d, s, f_s, col_w - 30):
        lw = d.textlength(ln, font=f_s)
        d.text((ccx - lw / 2, y), ln, font=f_s, fill=SOFT)
        texts.append((ccx - lw / 2, y, ccx + lw / 2, y + 42))
        y += 44
    bottom = max(bottom, y) if i else y

# footer brand
f_f = serif(46, italic=True)
ft = 'LiteDesignz'
fw = d.textlength(ft, font=f_f)
d.text((S / 2 - fw / 2, S - 96), ft, font=f_f, fill=GOLD)
texts.append((S / 2 - fw / 2, S - 96, S / 2 + fw / 2, S - 44))

if GARDEN:
    M = 84                              # garden margin around the card
    k = (S - 2 * M) / S
    card = img.resize((S - 2 * M, S - 2 * M), Image.LANCZOS)
    gb = Image.open(GARDEN).convert('RGB')
    sc = max(S / gb.width, S / gb.height)
    gb = gb.resize((round(gb.width * sc), round(gb.height * sc)), Image.LANCZOS)
    gx, gy = int((gb.width - S) * 0.85), (gb.height - S) // 2   # right part of the scene: soft flowers, no building
    gb = gb.crop((gx, gy, gx + S, gy + S)).filter(ImageFilter.GaussianBlur(10))
    gb = Image.blend(gb, Image.new('RGB', (S, S), (255, 251, 244)), 0.22)
    shadow = Image.new('L', (S, S), 0)
    ImageDraw.Draw(shadow).rounded_rectangle([M + 6, M + 18, S - M + 6, S - M + 22], 44, fill=120)
    gb.paste(Image.new('RGB', (S, S), (96, 74, 58)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(22)))
    mask = Image.new('L', card.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, card.width - 1, card.height - 1], 40, fill=255)
    gb.paste(card, (M, M), mask)
    ImageDraw.Draw(gb).rounded_rectangle([M, M, S - M - 1, S - M - 1], 40, outline=(255, 253, 248), width=4)
    img = gb
    texts = [(M + a * k, M + b * k, M + c * k, M + d * k) for a, b, c, d in texts]
    SCREEN = tuple(round(M + v * k) for v in SCREEN)
img.save(OUT, optimize=True)
bad = [t for t in texts if t[2] > CLEAR[0] and t[1] < CLEAR[3]]
print('saved', OUT, img.size, 'steps bottom', round(bottom), 'icon-zone text:', bad or 'none',
      'screen', SCREEN)
