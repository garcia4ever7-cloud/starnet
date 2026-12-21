#!/usr/bin/env python3
"""LiteDesignz brand kit — the ONE place listing images and download PDFs get their look (2026-12-21).

Standards (keep in step with docs/litedesignz/BRAND.md):
  palette   ivory #FBF7F2 ground · warm white #FFFFFF cards · charcoal #3B3632 text · taupe #8C7F76 secondary text
            · antique gold #B39560 rules and numerals · blush #E9D3CC soft panels · sage #A9B59E accents
  type      display: Noto Serif Italic (titles) · body: Noto Serif Regular · labels: Roboto, tracked capitals
            · accent: Dancing Script, at most one short word or phrase per image (never body text)
  layout    generous margins (6% of width), one focal block per image, thin gold rules, soft card shadows,
            no clip-art, no stock icons, no text on the backgrounds themselves (house rule: no text in the art)
  listing   2400x1800 JPEG (4:3, Etsy crops thumbnails toward 4:3), sRGB, quality 90
  pdf pages 1700x2200 (US Letter at 200 dpi), JPEG 85, clickable link annotations
Fonts are the phone's own (/system/fonts); missing fonts fall back to PIL's default with a warning, never a crash.
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

IVORY = (251, 247, 242)
WHITE = (255, 255, 255)
CHARCOAL = (59, 54, 50)
TAUPE = (140, 127, 118)
GOLD = (179, 149, 96)
BLUSH = (233, 211, 204)
SAGE = (169, 181, 158)

LISTING_SIZE = (2400, 1800)
PAGE_SIZE = (1700, 2200)

_FONT_DIRS = ["/system/fonts", os.path.expanduser("~/.fonts"), "/data/data/com.termux/files/usr/share/fonts"]
_FONTS = {
    "display": ["NotoSerif-Italic.ttf"],
    "serif": ["NotoSerif-Regular.ttf"],
    "serif-bold": ["NotoSerif-Bold.ttf"],
    "label": ["Roboto-Medium.ttf", "Roboto-Regular.ttf", "RobotoStatic-Regular.ttf", "Roboto-VF.ttf"],
    "script": ["DancingScript-Regular.ttf"],
}
_cache = {}
WARNINGS = []


def font(kind, size):
    key = (kind, size)
    if key in _cache:
        return _cache[key]
    for name in _FONTS[kind]:
        for d in _FONT_DIRS:
            p = os.path.join(d, name)
            if os.path.exists(p):
                _cache[key] = ImageFont.truetype(p, size)
                return _cache[key]
    WARNINGS.append("font %s missing; default used" % kind)
    _cache[key] = ImageFont.load_default(size)
    return _cache[key]


def text_w(draw, s, f, tracking=0):
    return draw.textlength(s, font=f) + tracking * max(len(s) - 1, 0)


def draw_tracked(draw, xy, s, f, fill, tracking=0, anchor="l"):
    """Tracked (letter-spaced) text; anchor l|c|r on x, y is the top."""
    x, y = xy
    w = text_w(draw, s, f, tracking)
    if anchor == "c":
        x -= w / 2
    elif anchor == "r":
        x -= w
    for ch in s:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + tracking
    return w


def center_text(draw, cx, y, s, f, fill, tracking=0):
    return draw_tracked(draw, (cx, y), s, f, fill, tracking, anchor="c")


def wrap(draw, s, f, max_w):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paragraph(draw, x, y, s, f, fill, max_w, leading=1.45, align="l"):
    lh = int(f.size * leading)
    for line in wrap(draw, s, f, max_w):
        if align == "c":
            draw.text((x + max_w / 2, y), line, font=f, fill=fill, anchor="ma")
        else:
            draw.text((x, y), line, font=f, fill=fill)
        y += lh
    return y


def gold_rule(draw, cx, y, half=120, ornament=True):
    draw.line([(cx - half, y), (cx - 14, y)], fill=GOLD, width=3)
    draw.line([(cx + 14, y), (cx + half, y)], fill=GOLD, width=3)
    if ornament:   # a small diamond, drawn, not a glyph (glyph coverage differs between fonts)
        draw.polygon([(cx, y - 7), (cx + 7, y), (cx, y + 7), (cx - 7, y)], fill=GOLD)


def fit_cover(im, size):
    """Scale-and-centre-crop to exactly size (no distortion)."""
    tw, th = size
    w, h = im.size
    s = max(tw / w, th / h)
    im = im.resize((max(tw, round(w * s)), max(th, round(h * s))), Image.LANCZOS)
    w, h = im.size
    l, t = (w - tw) // 2, (h - th) // 2
    return im.crop((l, t, l + tw, t + th))


def card(canvas, im, box, border=10, shadow=18, radius=0):
    """Paste im (fitted to box) as a white-bordered card with a soft shadow."""
    x, y, w, h = box
    sh = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(sh).rectangle([x + 6, y + 10, x + w + 6, y + h + 10], fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(shadow))
    canvas.paste((120, 105, 95), (0, 0), sh)
    ImageDraw.Draw(canvas).rectangle([x - border, y - border, x + w + border, y + h + border], fill=WHITE)
    canvas.paste(fit_cover(im, (w, h)), (x, y))


def photo_placeholder(draw, box, label="your photo here", f=None):
    """Dashed frame showing the open centre where a customer's photo goes."""
    x0, y0, x1, y1 = box
    dash, gap = 26, 16
    for (ax, ay, bx, by) in [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]:
        length = abs(bx - ax) + abs(by - ay)
        n = 0
        while n < length:
            e = min(n + dash, length)
            t0, t1 = n / length, e / length
            draw.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1)],
                      fill=WHITE, width=6)
            n += dash + gap
    f = f or font("label", 44)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w = text_w(draw, label.upper(), f, 6)
    draw.rectangle([cx - w / 2 - 30, cy - 40, cx + w / 2 + 30, cy + 40], fill=(255, 255, 255, 200))
    center_text(draw, cx, cy - 26, label.upper(), f, CHARCOAL, 6)


def new_canvas(size=LISTING_SIZE, color=IVORY):
    return Image.new("RGB", size, color)


def save_jpeg(im, path, quality=90):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.convert("RGB").save(path, "JPEG", quality=quality, optimize=True, progressive=True, subsampling=0)
    return path
