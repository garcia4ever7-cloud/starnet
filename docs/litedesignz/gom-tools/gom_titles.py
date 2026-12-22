#!/usr/bin/env python3
"""gom_titles.py — Garden of Memories opening title cards (owner's choice 2026-12-13), used by gom_build.py v7/v8.
v8 (2026-12-22): set_style() takes the theme's script colours, glow and fonts; the default is the memorial look.

Four styles, all on the intro scene (bgs/00, the cottage), inside the open garden right of the building:
  hero        portrait cropped to a soft arch with a thin gold line + gold script name written in by hand + dates
  minimal     no portrait: large gold script name written in + gold rule + dates, drifting light
  whole-soft  the WHOLE photo, never cropped, with gom_build's soft-edge feather + script name + dates
  whole-print the WHOLE photo, never cropped, on a cream mat with a gold hairline and shadow + ink script name + dates
The intro is 8.0 s (gom_build INTRO, unchanged so timing and music fitting stay the same): pieces arrive 0.4-4.8 s,
everything holds, then fades out by 7.0 s (INTRO - XFADE). Designed at 1920x1080 and scaled for any --size.
"""
import math, os, random
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

STYLES = ("hero", "minimal", "whole-soft", "whole-print")
NEEDS_PORTRAIT = ("hero", "whole-soft", "whole-print")
DW, DH = 1920, 1080
GOLD, GOLD_DARK, CREAM = (176, 128, 62), (122, 84, 40), (252, 248, 240)
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT_FONT = os.path.join(HERE, "fonts", "GreatVibes-Regular.ttf")
ITALIC_FONT, DATES_PX = "CormorantGaramond-Italic.ttf", (50, 58)
_MEMORIAL = (GOLD, GOLD_DARK, CREAM, SCRIPT_FONT, ITALIC_FONT, DATES_PX)


def set_style(gold=None, gold_dark=None, cream=None, script_font=None, italic_font=None, dates_px=None):
    """v8 themes (gom_build.set_theme): the script-name colours, glow, script font and dates font. None = memorial."""
    global GOLD, GOLD_DARK, CREAM, SCRIPT_FONT, ITALIC_FONT, DATES_PX
    m = _MEMORIAL
    GOLD = tuple(gold) if gold else m[0]
    GOLD_DARK = tuple(gold_dark) if gold_dark else m[1]
    CREAM = tuple(cream) if cream else m[2]
    SCRIPT_FONT = script_font or m[3]
    ITALIC_FONT = italic_font or m[4]
    DATES_PX = tuple(dates_px) if dates_px else m[5]


def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def _text(s, font, fill, glow=0.0):
    tmp = ImageDraw.Draw(Image.new("L", (8, 8))); bb = tmp.textbbox((0, 0), s, font=font)
    m = Image.new("L", (bb[2] - bb[0] + 60, bb[3] - bb[1] + 70), 0)
    ImageDraw.Draw(m).text((30 - bb[0], 35 - bb[1]), s, font=font, fill=255)
    lay = Image.new("RGBA", m.size, (0, 0, 0, 0))
    if glow:
        halo = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * glow))
        lay.paste(Image.new("RGBA", m.size, CREAM + (255,)), (0, 0), halo)
    if fill == "gold":
        fillimg = Image.composite(Image.new("RGBA", m.size, GOLD_DARK + (255,)), Image.new("RGBA", m.size, GOLD + (255,)),
                                  Image.linear_gradient("L").resize(m.size))
    else:
        fillimg = Image.new("RGBA", m.size, tuple(fill) + (255,))
    lay.paste(fillimg, (0, 0), m)
    return lay


def _fit_script(s, px, maxw):
    while px > 40:
        f = ImageFont.truetype(SCRIPT_FONT, px)
        if ImageDraw.Draw(Image.new("L", (8, 8))).textlength(s, font=f) <= maxw:
            return f
        px -= 6
    return ImageFont.truetype(SCRIPT_FONT, px)


def _rule(width):
    im = Image.new("RGBA", (width, 9), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line((0, 4, width, 4), fill=GOLD + (255,), width=2); d.ellipse((width // 2 - 4, 0, width // 2 + 4, 8), fill=GOLD + (255,))
    return im


def _pool(w, h, strength=0.62):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).ellipse((40, 40, w - 40, h - 40), fill=255)
    im = Image.new("RGBA", (w, h), CREAM + (255,)); im.putalpha(m.filter(ImageFilter.GaussianBlur(45)).point(lambda v: int(v * strength)))
    return im


def _arch(size):
    w, h = size; m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
    d.rectangle((0, w // 2, w, h), fill=255); d.ellipse((0, 0, w, w), fill=255); return m


def _fit(img, bw, bh):
    k = min(bw / img.width, bh / img.height)
    return img.resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS)


def _hero(img, crop):
    """crop = (x0, y0, x1) fractions of the photo; height follows the 4:5 arch. Default: centred, from 6% down."""
    pw, ph = 380, 475
    if crop:
        x0, y0, x1 = crop
    else:
        # head-and-shoulders guess: a 4:5 window ~60% of a portrait photo's width (45% of a landscape one), centred,
        # from 4% down. Always check the proof frame and set --portrait-crop when the face is off-centre.
        cwf = min(0.60 if img.height >= img.width else 0.45, img.height * 0.80 / img.width)
        x0, x1, y0 = (1 - cwf) / 2, (1 + cwf) / 2, 0.04
    cw = (x1 - x0) * img.width; ch = cw * ph / pw
    y0p = min(y0 * img.height, max(0, img.height - ch))
    face = img.crop((int(x0 * img.width), int(y0p), int(x0 * img.width + cw), int(y0p + ch))).resize((pw, ph), Image.LANCZOS)
    pad = 26; lay = Image.new("RGBA", (pw + 2 * pad, ph + 2 * pad), (0, 0, 0, 0))
    glow = Image.new("L", lay.size, 0); glow.paste(_arch((pw, ph)), (pad, pad))
    lay.paste(Image.new("RGBA", lay.size, (255, 248, 232, 255)), (0, 0), glow.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.35)))
    ring = _arch((pw + 12, ph + 12)); lay.paste(Image.new("RGBA", ring.size, GOLD + (255,)), (pad - 6, pad - 6), ring)
    lay.paste(face, (pad, pad), _arch((pw, ph)).filter(ImageFilter.GaussianBlur(3)))
    return lay


def _whole_soft(img, bw, bh, feather_mask):
    im = _fit(img, bw, bh); m, _ = feather_mask(im.width, im.height)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); lay.paste(im, (0, 0), m); return lay


def _whole_print(img, bw, bh, mat=18):
    im = _fit(img, bw - 2 * mat, bh - 2 * mat); cw, ch = im.width + 2 * mat, im.height + 2 * mat; pad = 40
    lay = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", lay.size, 0); ImageDraw.Draw(sh).rectangle((pad + 10, pad + 14, pad + cw + 10, pad + ch + 14), fill=120)
    lay.paste(Image.new("RGBA", lay.size, (40, 30, 20, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    lay.paste(Image.new("RGBA", (cw, ch), (253, 250, 243, 255)), (pad, pad))
    ImageDraw.Draw(lay).rectangle((pad + mat - 5, pad + mat - 5, pad + mat + im.width + 4, pad + mat + im.height + 4), outline=GOLD + (255,), width=2)
    lay.paste(im, (pad + mat, pad + mat)); return lay


def build(style, name, dates, portrait_img, crop, W, H, safe_left_frac, font_fn, ink, feather_mask):
    """-> dict(layers=[(rgba, x, y, t0, fade, mode)], particles=[...], bbox=(x0,y0,x1,y1)) at frame size W x H.
    font_fn(name, px) is gom_build's font loader (Cormorant ships with gom_build)."""
    if style not in STYLES:
        raise ValueError("title style must be one of " + ", ".join(STYLES))
    left = max(int(DW * (safe_left_frac + 0.02)), int(DW * 0.50)); right = int(DW * 0.95)
    cx = (left + right) // 2; maxw = right - left - 40
    dfont = font_fn(ITALIC_FONT, DATES_PX[0])
    L, parts = [], None
    if style == "minimal":
        nf = _fit_script(name, 186, maxw)
        nm = _text(name, nf, "gold", glow=0.8); y = 380
        L += [(nm, cx, y, 1.0, 2.8, "write"), (_rule(380), cx, y + nm.height + 6, 3.6, 0.8, "fade")]
        if dates:
            L.append((_text(dates, font_fn(ITALIC_FONT, DATES_PX[1]), ink, glow=0.7), cx, y + nm.height + 30, 4.0, 0.8, "fade"))
        rnd = random.Random(7)
        parts = [(rnd.randint(left, right), rnd.randint(0, DH), rnd.randint(2, 6), rnd.uniform(0.3, 1.2), rnd.uniform(0, 6)) for _ in range(40)]
    else:
        if portrait_img is None:
            raise ValueError("title style %s needs --portrait" % style)
        if style == "hero":
            ph = _hero(portrait_img, crop); nf = _fit_script(name, 168, maxw); ink_name = "gold"; pool = False
        elif style == "whole-soft":
            ph = _whole_soft(portrait_img, 600, 500, feather_mask); nf = _fit_script(name, 150, maxw); ink_name = "gold"; pool = True
        else:
            ph = _whole_print(portrait_img, 740, 480); nf = _fit_script(name, 150, maxw); ink_name = ink; pool = True
        nm = _text(name, nf, ink_name, glow=0.9 if pool else 0.0)
        block = ph.height + 10 + nm.height + (70 if dates else 0)
        y0 = max(40, min((DH - block) // 2, 900 - block))
        L.append((ph, cx, y0, 0.4, 1.2, "rise"))
        ny = y0 + ph.height + 10
        if pool:
            L.append((_pool(nm.width + 260, nm.height + 200), cx, ny - 70, 1.2, 0.8, "fade"))
        L.append((nm, cx, ny, 1.4, 2.4, "write"))
        if dates:
            L.append((_text(dates, dfont, ink, glow=0.7 if pool else 0.0), cx, ny + nm.height - 20, 3.8, 1.0, "fade"))
    # design coords -> frame size; x given as centre, store top-left
    s = W / DW
    out = []
    for img, x, y, t0, fs, mode in L:
        if s != 1:
            img = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)
        out.append((img, round(x * s - img.width / 2), round(y * s), t0, fs, mode))
    if parts:
        parts = [(p[0] * s, p[1] * s, max(1, p[2] * s), p[3], p[4]) for p in parts]
    x0 = min(o[1] for o in out); y0 = min(o[2] for o in out)
    x1 = max(o[1] + o[0].width for o in out); y1 = max(o[2] + o[0].height for o in out)
    return {"layers": out, "particles": parts, "bbox": (x0, y0, x1, y1), "style": style}


def draw(frame, title, t, t_end, H):
    """Composite the title onto an RGB frame at time t (seconds from the start); fades out over 0.8 s before t_end."""
    if t >= t_end:
        return frame
    out_a = ease((t_end - t) / 0.8)
    if out_a <= 0:
        return frame
    base = frame.convert("RGBA")
    if title["particles"]:
        d = ImageDraw.Draw(base, "RGBA")
        for (x, y, r, sp, ph) in title["particles"]:
            yy = (y - sp * t * 30 * base.width / DW) % H
            a = int((70 + 60 * math.sin(ph + t * 1.3)) * out_a * ease(t / 1.0))
            d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 246, 220, max(0, a)))
    for img, x, y, t0, fs, mode in title["layers"]:
        a = ease((t - t0) / fs)
        if a <= 0:
            continue
        lay = img.copy()
        if mode == "write":
            edge = max(8, lay.width // 14); xx = int((lay.width + edge) * a) - edge
            mask = Image.new("L", lay.size, 0); mask.paste(255, (0, 0, max(0, xx), lay.height))
            mask.paste(Image.linear_gradient("L").rotate(-90).resize((edge, lay.height)), (xx, 0))
            alpha = ImageChops.multiply(lay.getchannel("A"), mask)
            lay.putalpha(alpha.point(lambda v: int(v * out_a)) if out_a < 1 else alpha)
        else:
            k = a * out_a
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * k)))
        dy = int(26 * (1 - a) * base.width / DW) if mode == "rise" else 0
        base.alpha_composite(lay, (x, y + dy))
    return base.convert("RGB")
