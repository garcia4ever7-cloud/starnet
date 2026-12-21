#!/usr/bin/env python3
"""LiteDesignz brand marks — shop icon + banner options in the LIVE brand, with a built-in design gate, $0 (2026-12-21).

  python3 -I scripts/litedesignz_brandmarks.py build --out DIR [--art DIR]      make every option + exports + report.json

Why: the 12-21 logo concepts (outbox/litedesignz/logo-concepts/) shipped a clipped wordmark, a wordmark colliding with a photo
and a stray blob over the tagline, in a font/colour that is not the shop's. Nothing checked the layout before a person saw it.
Here every text block is placed by code that KNOWS its box, and the gate refuses an option when:
  - a text box leaves the canvas or the safe zone (icons: the inscribed circle, because Etsy/app avatars crop round),
  - two text boxes touch, or a text box covers flower pixels (alpha > 40) on more than 2% of its area,
  - text/ground contrast is under 4.5:1 (WCAG AA), measured against the real pixels behind the text.
Brand (from the live wedding listing 4639672419 and the live sign bundle 4645616402): Great Vibes in cocoa #4A3A31,
Playfair Display, tracked Montserrat capitals, caramel #B98F62, warm ivory ground, the owner's own 8K floral layers
(W/webdesigner/workshop/hf-litedesignz-grad-signs-v2/, Higgsfield, already paid). Fonts: OFL, ~/.local/share/fonts/litedesignz.
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = os.path.expanduser("~/.local/share/StarNet/workspaces")
FONT_DIR = os.path.expanduser("~/.local/share/fonts/litedesignz")
ART = os.path.join(W, "webdesigner/workshop/hf-litedesignz-grad-signs-v2")
COCOA, TAUPE, CARAMEL, CHAMPAGNE, IVORY = (74, 58, 49), (96, 80, 70), (185, 143, 98), (226, 208, 180), (251, 246, 239)
CARAMEL_DEEP = (139, 99, 62)   # pill ground under WHITE text: 4.9:1 (the lighter brand caramel gives white text only 2.9:1)
NAME, TAGLINE = "LiteDesignz", "TREASURED MEMORIES, BEAUTIFULLY CRAFTED"   # tagline = the shop's own title line


def font(kind, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONT_DIR, {"script": "GreatVibes-Regular.ttf", "serif": "PlayfairDisplay.ttf",
                                                   "italic": "PlayfairDisplay-Italic.ttf", "sans": "Montserrat.ttf"}[kind]), int(size))
    if weight and kind != "script":
        try:
            f.set_variation_by_axes([weight])
        except Exception:  # noqa: BLE001
            pass
    return f


class Layout:
    """Draws text and remembers every box, so the gate can check what was actually placed."""
    def __init__(self, im):
        self.im, self.d, self.boxes = im, ImageDraw.Draw(im), []

    def text(self, xy, s, f, fill, anchor="mm", tracking=0, label=""):
        x, y = xy
        if tracking:
            w = sum(self.d.textlength(c, font=f) for c in s) + tracking * (len(s) - 1)
            x0 = x - w / 2
            bb = None
            for c in s:
                cb = self.d.textbbox((x0, y), c, font=f, anchor="lm")
                self.d.text((x0, y), c, font=f, fill=fill, anchor="lm")
                bb = cb if bb is None else (min(bb[0], cb[0]), min(bb[1], cb[1]), max(bb[2], cb[2]), max(bb[3], cb[3]))
                x0 += self.d.textlength(c, font=f) + tracking
        else:
            bb = self.d.textbbox((x, y), s, font=f, anchor=anchor)
            self.d.text((x, y), s, font=f, fill=fill, anchor=anchor)
        self.boxes.append({"label": label or s, "box": [round(v) for v in bb], "fill": list(fill)})
        return bb

    def fit(self, kind, s, max_w, start, weight=None, tracking=0):
        size = start
        while size > 8:
            f = font(kind, size, weight)
            w = sum(self.d.textlength(c, font=f) for c in s) + tracking * (len(s) - 1) if tracking else self.d.textlength(s, font=f)
            if w <= max_w:
                return f
            size = int(size * 0.96)
        return font(kind, size, weight)


def luminance(rgb):
    def ch(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def gate(im, boxes, art_alpha=None, safe="rect", margin=0.04):
    """-> {pass, checks:[...], score 0-100}. ground = median of the pixels around each box (the real background)."""
    w, h = im.size
    rgb = im.convert("RGB")
    checks = []
    m = margin * min(w, h)
    for b in boxes:
        x0, y0, x1, y1 = b["box"]
        inside = x0 >= m and y0 >= m and x1 <= w - m and y1 <= h - m
        if safe == "circle":
            cx, cy, r = w / 2, h / 2, min(w, h) / 2 - m
            inside = inside and all(math.hypot(px - cx, py - cy) <= r for px, py in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)])
        checks.append({"check": "inside safe zone", "text": b["label"], "ok": bool(inside)})
        pad = max(4, int((y1 - y0) * 0.25))
        ring = [rgb.getpixel((min(w - 1, max(0, x)), min(h - 1, max(0, y))))
                for x in range(int(x0), int(x1), max(1, int((x1 - x0) / 24)))
                for y in (int(y0) - pad, int(y1) + pad)]
        ground = tuple(sorted(c[i] for c in ring)[len(ring) // 2] for i in range(3)) if ring else (255, 255, 255)
        cr = contrast(tuple(b["fill"]), ground)
        checks.append({"check": "contrast >= 4.5", "text": b["label"], "ok": cr >= 4.5, "value": round(cr, 2)})
        if art_alpha is not None:
            region = art_alpha.crop((int(x0), int(y0), int(x1), int(y1)))
            hist = region.histogram()
            covered = sum(hist[41:]) / max(1, sum(hist))
            checks.append({"check": "text clear of flowers", "text": b["label"], "ok": covered <= 0.02, "value": round(covered, 3)})
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, c = boxes[i]["box"], boxes[j]["box"]
            touch = not (a[2] <= c[0] or c[2] <= a[0] or a[3] <= c[1] or c[3] <= a[1])
            checks.append({"check": "no text collision", "text": boxes[i]["label"] + " / " + boxes[j]["label"], "ok": not touch})
    ok = sum(c["ok"] for c in checks)
    return {"pass": ok == len(checks), "score": round(100 * ok / max(1, len(checks))), "checks": checks}


def art_layer(name, size, box=None, flip=False):
    """Crop a region (fractions) of an owned floral layer and fit it into `size` (RGBA)."""
    src = Image.open(os.path.join(ART, name)).convert("RGBA")
    if box:
        W0, H0 = src.size
        src = src.crop((int(box[0] * W0), int(box[1] * H0), int(box[2] * W0), int(box[3] * H0)))
    if flip:
        src = src.transpose(Image.FLIP_LEFT_RIGHT)
    src.thumbnail(size, Image.LANCZOS)
    return src


def icon_monogram_wreath(S=2000):
    """Option A: 'LD' monogram in Playfair italic inside a fine caramel ring, garden roses curving round the lower half."""
    im = Image.new("RGBA", (S, S), IVORY + (255,))
    art = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bouquet = art_layer("art-1-bottom-bouquet.png", (int(S * 1.0), int(S * 0.55)), box=(0.0, 0.55, 1.0, 1.0))
    art.alpha_composite(bouquet, ((S - bouquet.width) // 2, int(S * 0.60)))
    circle = Image.new("L", (S, S), 0); ImageDraw.Draw(circle).ellipse([S * 0.04, S * 0.04, S * 0.96, S * 0.96], fill=255)
    art.putalpha(Image.composite(art.getchannel("A"), Image.new("L", (S, S), 0), circle))
    im.alpha_composite(art)
    L = Layout(im)
    L.d.ellipse([S * 0.20, S * 0.14, S * 0.80, S * 0.74], outline=CARAMEL, width=int(S * 0.008))
    f = L.fit("italic", "LD", S * 0.40, int(S * 0.30), weight=420)
    L.text((S / 2, S * 0.415), "LD", f, COCOA, label="LD")
    L.text((S / 2, S * 0.615), "LITEDESIGNZ", font("sans", S * 0.034, 500), TAUPE, tracking=int(S * 0.012), label="LITEDESIGNZ")
    return im, L.boxes, art.getchannel("A"), "circle"


def icon_script_round(S=2000):
    """Option B: the name in cocoa script on cream, a caramel pill tagline, a spray of roses top-right and lower-left."""
    im = Image.new("RGBA", (S, S), IVORY + (255,))
    art = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    a = art_layer("art-2-diagonal-corners.png", (S, S))
    art.alpha_composite(a, ((S - a.width) // 2, (S - a.height) // 2))
    circle = Image.new("L", (S, S), 0); ImageDraw.Draw(circle).ellipse([S * 0.03, S * 0.03, S * 0.97, S * 0.97], fill=255)
    art.putalpha(Image.composite(art.getchannel("A"), Image.new("L", (S, S), 0), circle))
    im.alpha_composite(art)
    L = Layout(im)
    f = L.fit("script", NAME, S * 0.52, int(S * 0.17))
    L.text((S / 2, S * 0.48), NAME, f, COCOA, label=NAME)
    pf = font("sans", S * 0.026, 500); tr = int(S * 0.008)
    tw = sum(L.d.textlength(c, font=pf) for c in "EST. 2026") + tr * 8
    L.d.rounded_rectangle([S / 2 - tw / 2 - S * 0.03, S * 0.585, S / 2 + tw / 2 + S * 0.03, S * 0.645], radius=int(S * 0.03), fill=CARAMEL_DEEP)
    L.text((S / 2, S * 0.616), "EST. 2026", pf, (255, 255, 255), tracking=tr, label="EST. 2026")
    return im, L.boxes, art.getchannel("A"), "circle"


def icon_crest_minimal(S=2000):
    """Option C: no photo — the drawn laurel wreath from the v1 sign set around a script 'L', name below. Every drawn
    decoration goes into the art mask, so the gate checks text against it too (12-21: the first cut drew dots through
    the name and the gate could not see them)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import litedesignz_signs as G
    im = Image.new("RGBA", (S, S), IVORY + (255,))
    deco = Image.new("L", (S, S), 0)
    cx, cy, r = S / 2, S * 0.43, S * 0.23
    G.wreath(deco, cx, cy, r, S * 0.075, seed=11)
    im.paste(Image.new("RGBA", (S, S), CARAMEL + (255,)), (0, 0), deco)
    L = Layout(im)
    f = L.fit("script", "L", S * 0.22, int(S * 0.27))
    L.text((cx, cy - S * 0.01), "L", f, COCOA, label="L")
    L.text((cx, S * 0.80), "LITEDESIGNZ", font("sans", S * 0.040, 500), TAUPE, tracking=int(S * 0.014), label="LITEDESIGNZ")
    return im, L.boxes, deco, "circle"


def banner(Wb=3360, Hb=840):
    """Etsy big banner 3360x840: roses at both ends, script name + tracked tagline in the open middle."""
    im = Image.new("RGBA", (Wb, Hb), IVORY + (255,))
    art = Image.new("RGBA", (Wb, Hb), (0, 0, 0, 0))
    left = art_layer("art-0-top-garland.png", (int(Wb * 0.30), Hb), box=(0.0, 0.0, 0.55, 0.40))
    right = art_layer("art-2-diagonal-corners.png", (int(Wb * 0.30), Hb), box=(0.55, 0.0, 1.0, 0.36))
    art.alpha_composite(left, (0, (Hb - left.height) // 2))
    art.alpha_composite(right, (Wb - right.width, (Hb - right.height) // 2))
    im.alpha_composite(art)
    L = Layout(im)
    f = L.fit("script", NAME, Wb * 0.34, int(Hb * 0.42))
    L.text((Wb / 2, Hb * 0.43), NAME, f, COCOA, label=NAME)
    L.text((Wb / 2, Hb * 0.74), TAGLINE, L.fit("sans", TAGLINE, Wb * 0.36, int(Hb * 0.048), 500, tracking=int(Hb * 0.018)),
           TAUPE, tracking=int(Hb * 0.018), label="tagline")
    return im, L.boxes, art.getchannel("A"), "rect"


def build(out, art_dir=None):
    global ART
    if art_dir:
        ART = art_dir
    os.makedirs(out, exist_ok=True)
    report = {"options": []}
    for name, fn, exports in [("icon-a-monogram-wreath", icon_monogram_wreath, [500, 1000]),
                              ("icon-b-script-roses", icon_script_round, [500, 1000]),
                              ("icon-c-minimal-crest", icon_crest_minimal, [500, 1000]),
                              ("banner-3360x840", banner, [])]:
        im, boxes, alpha, safe = fn()
        g = gate(im, boxes, alpha, safe)
        master = os.path.join(out, name + ".png")
        im.convert("RGB").save(master, optimize=True)
        files = [master]
        for px in exports:
            p = os.path.join(out, "%s-%d.png" % (name, px))
            im.convert("RGB").resize((px, px), Image.LANCZOS).save(p, optimize=True); files.append(p)
        # thumbnail legibility proof: how it looks at Etsy's 48 px avatar size, enlarged for the eye
        if exports:
            t = im.convert("RGB").resize((48, 48), Image.LANCZOS).resize((240, 240), Image.NEAREST)
            p = os.path.join(out, name + "-at-48px.png"); t.save(p); files.append(p)
        report["options"].append({"name": name, "size": list(im.size), "gate": g, "files": files})
        print("%-24s gate %s  score %3d  (%d checks)" % (name, "PASS" if g["pass"] else "FAIL", g["score"], len(g["checks"])))
        for c in g["checks"]:
            if not c["ok"]:
                print("    FAIL", c["check"], c["text"], c.get("value", ""))
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)
    sheet(report, os.path.join(out, "options-sheet.png"))
    return report


def sheet(report, path):
    icons = [o for o in report["options"] if o["name"].startswith("icon")]
    ban = [o for o in report["options"] if o["name"].startswith("banner")]
    c = Image.new("RGB", (2400, 1500), (255, 255, 255))
    d = ImageDraw.Draw(c)
    for i, o in enumerate(icons):
        im = Image.open(o["files"][0]).resize((700, 700), Image.LANCZOS)
        mask = Image.new("L", (700, 700), 0); ImageDraw.Draw(mask).ellipse([0, 0, 700, 700], fill=255)
        c.paste(im, (80 + i * 780, 60), mask)                               # shown round, the way Etsy/app avatars crop
        c.paste(Image.open(o["files"][-1]).resize((120, 120)), (80 + i * 780 + 580, 640))
        d.text((80 + i * 780, 790), o["name"] + ("  PASS" if o["gate"]["pass"] else "  FAIL"), font=font("sans", 34, 500), fill=COCOA)
    if ban:
        c.paste(Image.open(ban[0]["files"][0]).resize((2240, 560), Image.LANCZOS), (80, 880))
    c.save(path)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "build":
        out = os.path.expanduser(a[a.index("--out") + 1]) if "--out" in a else "."
        build(out, os.path.expanduser(a[a.index("--art") + 1]) if "--art" in a else None)
    else:
        print(__doc__)
