#!/usr/bin/env python3
"""LiteDesignz Garden of Memories - "HOW IT WORKS" listing image, conservatory version (2000x2000 PNG).

make_how_it_works_conservatory.py SCENE.png FRAME.png OUT.png PHOTO_X0 PHOTO_Y0 PHOTO_X1 PHOTO_Y1
SCENE = conservatory with a blank TV on the table (Higgsfield gpt_image_2_6 job 9160de90, 1024x1024, owner-approved
        0.75 credits 2026-12-08). Its screen (bezel included) is at 249,299-770,598 in scene pixels.
FRAME = a real 1920x1080 frame from a gom_build.py video (sample photo only); PHOTO_* = the sample photo's box in it,
        so the "Sample image" label sits right under it.
Text (same claims as make_how_it_works.py, Step 2 = Google Drive or Dropbox) sits on soft cream panels. Top-right
320x320 holds no text (Etsy heart/share icons). Fonts: Cormorant Garamond (OFL), Roboto (Apache 2.0)."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SCENE, FRAME, OUT = sys.argv[1:4]
PX0, PY0, PX1, PY1 = (float(v) for v in sys.argv[4:8])
S = 2000
FONTS = '/data/data/com.termux/files/home/.local/share/StarNet/workspaces/webdesigner/fonts/'
ROBOTO = '/system/fonts/Roboto-Regular.ttf'
INK, SOFT, GOLD = (74, 52, 38), (104, 82, 66), (176, 146, 104)
SAGE, SAGE_LIGHT = (128, 146, 112), (231, 237, 224)
PANEL = (252, 248, 241)
CLEAR = (S - 320, 0, S, 320)
SCREEN_SRC = (249, 299, 770, 598)       # TV incl. bezel, in scene px
BEZEL_SRC = 5


def serif(px, italic=False):
    return ImageFont.truetype(FONTS + ('CormorantGaramond-Italic.ttf' if italic else 'CormorantGaramond-Medium.ttf'), px)


def sans(px, wght=400):
    f = ImageFont.truetype(ROBOTO, px)
    f.set_variation_by_axes([wght, 100, 0])
    return f


def spaced(d, x, y, text, f, fill, track, center=True):
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x = x - total / 2 if center else x
    x0 = x
    for c, w in zip(text, widths):
        d.text((x, y), c, font=f, fill=fill)
        x += w + track
    return x0, x0 + total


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


def panel(img, box, alpha=232, radius=40):
    """soft cream panel with a faint shadow, so text stays crisp over the photo scene"""
    sh = Image.new('L', img.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([box[0] + 4, box[1] + 12, box[2] + 4, box[3] + 16], radius, fill=70)
    img.paste(Image.new('RGB', img.size, (110, 86, 66)), (0, 0), sh.filter(ImageFilter.GaussianBlur(20)))
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius, fill=alpha)
    img.paste(Image.new('RGB', img.size, PANEL), (0, 0), m)
    ImageDraw.Draw(img).rounded_rectangle(box, radius, outline=(255, 253, 248), width=3)


scene = Image.open(SCENE).convert('RGB')
k = S / scene.width
img = scene.resize((S, S), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 40, 2))
texts = []

# ---- the real slideshow frame in the TV screen (fit 16:9 inside the bezel, never stretched or cropped)
sx0, sy0, sx1, sy1 = (round(v * k) for v in SCREEN_SRC)
bz = round(BEZEL_SRC * k)
ix0, iy0, ix1, iy1 = sx0 + bz, sy0 + bz, sx1 - bz, sy1 - bz
iw, ih = ix1 - ix0, iy1 - iy0
fw = min(iw, round(ih * 16 / 9))
fh = round(fw * 9 / 16)
fx, fy = ix0 + (iw - fw) // 2, iy0 + (ih - fh) // 2
ImageDraw.Draw(img).rectangle([ix0, iy0, ix1, iy1], fill=(8, 8, 8))
fr = Image.open(FRAME).convert('RGB').resize((fw, fh), Image.LANCZOS)
img.paste(fr, (fx, fy))
sheen = Image.new('L', (fw, fh), 0)
ImageDraw.Draw(sheen).polygon([(0, 0), (int(fw * .40), 0), (int(fw * .16), fh), (0, fh)], fill=14)
img.paste(Image.new('RGB', (fw, fh), (255, 255, 255)), (fx, fy), sheen.filter(ImageFilter.GaussianBlur(36)))
d = ImageDraw.Draw(img)
fk = fw / 1920.0
f_lab = sans(26, 500)
lab = 'Sample image'
lw = d.textlength(lab, font=f_lab)
lx = fx + (PX0 + PX1) / 2 * fk - (lw + 32) / 2
ly = fy + PY1 * fk + 12
d.rounded_rectangle([lx, ly, lx + lw + 32, ly + 40], 20, fill=(255, 252, 246))
d.text((lx + 16, ly + 6), lab, font=f_lab, fill=INK)
texts.append((lx, ly, lx + lw + 32, ly + 40))
SCREEN = (fx, fy, fx + fw, fy + fh)

# ---- top panel: title, subtitle, badges
top = (160, 36, S - 160, 470)
panel(img, top)
d = ImageDraw.Draw(img)
x0, x1 = spaced(d, S / 2, 62, 'HOW IT WORKS', serif(118), INK, 12)
texts.append((x0, 62, x1, 172))
f_sub = serif(54, italic=True)
sub = 'Garden of Memories memorial slideshow'
w = d.textlength(sub, font=f_sub)
d.text((S / 2 - w / 2, 190), sub, font=f_sub, fill=SOFT)
texts.append((S / 2 - w / 2, 190, S / 2 + w / 2, 250))
f_b = sans(31, 650)
by = 280
for row in (['UP TO 60 PHOTOS', 'MUSIC INCLUDED', 'YOUR WORDS'], ['NAMES & DATES', 'HIGH DEFINITION VIDEO']):
    ws = [d.textlength(t, font=f_b) + 3 * (len(t) - 1) + 90 for t in row]
    gap = 22
    x = S / 2 - (sum(ws) + gap * (len(ws) - 1)) / 2
    for t, bw in zip(row, ws):
        d.rounded_rectangle([x, by, x + bw, by + 70], 35, fill=SAGE_LIGHT, outline=SAGE, width=3)
        d.ellipse([x + 24, by + 29, x + 36, by + 41], fill=SAGE)
        spaced(d, x + 47, by + 17, t, f_b, INK, 3, center=False)
        texts.append((x, by, x + bw, by + 70))
        x += bw + gap
    by += 86

# ---- bottom panel: 5 steps + footer
bot = (40, 1420, S - 40, 1968)
panel(img, bot)
d = ImageDraw.Draw(img)
steps = [('Order on Etsy', 'Choose this listing and check out.'),
         ('Upload your photos', 'We send a private Google Drive or Dropbox link after checkout. Up to 60 photos.'),
         ('Share your words', 'Names, dates and your own words, used exactly as written.'),
         ('We create your tribute', 'About 5 minutes, set among over 50 of our own garden scenes, with music.'),
         ('Receive your video', 'High definition MP4, ready for the service or to share with family.')]
col_w = 380
xs = (S - 5 * col_w) / 2
cy = bot[1] + 70
d.line([(xs + col_w / 2, cy), (xs + col_w * 4.5, cy)], fill=GOLD, width=3)
f_n, f_h, f_s = serif(60), sans(38, 650), sans(31, 400)
head_lines = max(len(wrap(d, h, f_h, col_w - 26)) for h, _ in steps)
bottom = 0
for i, (h, s) in enumerate(steps):
    ccx = xs + col_w * (i + 0.5)
    d.ellipse([ccx - 43, cy - 43, ccx + 43, cy + 43], fill=SAGE, outline=PANEL, width=6)
    n = str(i + 1)
    nb = d.textbbox((0, 0), n, font=f_n)
    d.text((ccx - (nb[0] + nb[2]) / 2, cy - (nb[1] + nb[3]) / 2), n, font=f_n, fill=(255, 255, 255))
    hl = wrap(d, h, f_h, col_w - 26)
    y = cy + 64 + (head_lines - len(hl)) * 23
    for ln in hl:
        lw = d.textlength(ln, font=f_h)
        d.text((ccx - lw / 2, y), ln, font=f_h, fill=INK)
        texts.append((ccx - lw / 2, y, ccx + lw / 2, y + 46))
        y += 47
    y = cy + 64 + head_lines * 47 + 10
    for ln in wrap(d, s, f_s, col_w - 30):
        lw = d.textlength(ln, font=f_s)
        d.text((ccx - lw / 2, y), ln, font=f_s, fill=SOFT)
        texts.append((ccx - lw / 2, y, ccx + lw / 2, y + 40))
        y += 41
    bottom = max(bottom, y)
f_f = serif(44, italic=True)
ft = 'LiteDesignz'
fw2 = d.textlength(ft, font=f_f)
fy2 = bot[3] - 66
d.text((S / 2 - fw2 / 2, fy2), ft, font=f_f, fill=GOLD)
texts.append((S / 2 - fw2 / 2, fy2, S / 2 + fw2 / 2, fy2 + 50))

img.save(OUT, optimize=True)
bad = [t for t in texts if t[2] > CLEAR[0] and t[1] < CLEAR[3]]
print('saved', OUT, img.size, '| steps bottom', round(bottom), 'footer top', fy2, '| icon-zone text:', bad or 'none',
      '| screen', SCREEN, 'frame', (fw, fh))
