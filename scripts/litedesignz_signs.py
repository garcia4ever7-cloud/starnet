#!/usr/bin/env python3
"""LiteDesignz printable sign bundle — a product spec (JSON) -> print-ready PDFs + listing images, $0, no AI (2026-12-21).

  python3 -I scripts/litedesignz_signs.py build SPEC.json --out DIR [--sizes 8x10,11x14,16x20,18x24] [--proof]

SPEC.json (what STORYWRITER/DESIGNER author; one file per product, so a wedding or memorial bundle is a new spec):
  {"slug","product_name","occasion","year","year_line":"Class of 2027","matches":"<optional line naming a matching listing>",
   "colorway":{"paper":[251,247,242],"ink":[59,54,50],"foil":"gold"|"rose"|"silver"},
   "signs":[{"id":"welcome","script":"Welcome","line":"TO THE GRADUATION PARTY","sub":"Class of 2027",
             "emblem":"wreath"|"cap"|"none"}, ...]}
Output: DIR/print/<slug>-<size>.pdf (one page per sign, 300 DPI, inside Etsy's 20 MB) + DIR/print/<slug>-print-guide.pdf
        DIR/proof/*.jpg (small renders for QC) and DIR/listing/*.jpg (cover + previews, brand kit) + DIR/product.json.
Look: ivory paper with a faint grain, a hand-set metallic foil (gradient + sheen + grain, never flat yellow), one script
headline per sign (Dancing Script, auto-fitted), tracked serif capitals, a drawn laurel wreath or mortarboard, double
foil border. Everything is drawn: no stock art, no AI images, so the listing's AI note says exactly that.
"""
import io, json, math, os, random, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import litedesignz_brand as B  # noqa: E402
import litedesignz_pack as P   # noqa: E402  (hand-written PDF writer with link support)

DPI = 300
SIZES = {"8x10": (8, 10), "11x14": (11, 14), "16x20": (16, 20), "18x24": (18, 24)}
FOILS = {   # dark, mid, light stops of a metallic ramp
    "gold": [(140, 106, 52), (201, 168, 101), (236, 214, 160)],
    "rose": [(150, 98, 88), (205, 152, 138), (240, 205, 195)],
    "silver": [(120, 122, 126), (180, 183, 188), (232, 234, 238)],
}


def foil_texture(size, kind, seed=7):
    w, h = size
    d, m, l = [np.array(c, np.float32) for c in FOILS.get(kind, FOILS["gold"])]
    sw, sh = max(64, w // 8), max(64, h // 8)          # build small, upscale smooth: memory-safe at 18x24 (39 MP)
    y, x = np.mgrid[0:sh, 0:sw].astype(np.float32)
    t = (np.sin((x / sw * 2.2 + y / sh * 3.1) * math.pi) + 1) / 2          # broad diagonal sheen
    t = 0.65 * t + 0.35 * (np.sin(y / sh * 9.0) + 1) / 2                   # soft banding like real foil
    rgb = np.where(t[..., None] < 0.5, d + (m - d) * (t[..., None] / 0.5), m + (l - m) * ((t[..., None] - 0.5) / 0.5))
    small = Image.fromarray(rgb.clip(0, 255).astype(np.uint8))
    big = small.resize((w, h), Image.BICUBIC)
    rng = np.random.default_rng(seed)
    grain = Image.fromarray((rng.normal(0, 9, (h // 2, w // 2)) + 128).clip(0, 255).astype(np.uint8)).resize((w, h))
    return Image.blend(big, Image.merge("RGB", (grain,) * 3), 0.08)


def paper(size, rgb, seed=3):
    w, h = size
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 2.2, (h // 3, w // 3)).astype(np.float32)
    nimg = Image.fromarray((n + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1))
    base = Image.new("RGB", (w, h), tuple(rgb))
    return Image.blend(base, Image.merge("RGB", (nimg,) * 3), 0.035)


def leaf(draw, cx, cy, length, width, angle):
    """A pointed laurel leaf as a polygon (two arcs), rotated by angle (radians)."""
    pts = []
    for i in range(21):
        t = i / 20
        x = (t - 0.5) * length
        y = math.sin(t * math.pi) * width / 2
        pts.append((x, y))
    pts += [(x, -y) for x, y in reversed(pts)]
    ca, sa = math.cos(angle), math.sin(angle)
    draw.polygon([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], fill=255)


def wreath(mask, cx, cy, r, leaf_len, seed=11):
    d = ImageDraw.Draw(mask)
    rnd = random.Random(seed)
    stroke = max(2, int(leaf_len * 0.07))
    for side in (-1, 1):
        a0, a1 = math.radians(100), math.radians(255)        # from bottom up the side, open at the top
        d.arc([cx - r, cy - r, cx + r, cy + r], start=math.degrees(a0) if side < 0 else 360 - math.degrees(a1),
              end=math.degrees(a1) if side < 0 else 360 - math.degrees(a0), fill=255, width=stroke)
        n = 13
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5) / n
            ax = cx + side * -r * math.cos(a) * -1 if False else cx + r * math.cos(a) * (1 if side < 0 else -1)
            ay = cy - r * math.sin(a) * -1
            tangent = a + math.pi / 2
            for off in (-1, 1):                                # a pair of leaves on each node, angled outwards/inwards
                ang = (tangent if side < 0 else math.pi - tangent) + off * 0.55 + rnd.uniform(-0.06, 0.06)
                ll = leaf_len * (0.75 + 0.25 * math.sin(i / n * math.pi))
                lx = ax + math.cos(ang) * ll * 0.5
                ly = ay + math.sin(ang) * ll * 0.5
                leaf(d, lx, ly, ll, ll * 0.36, ang)
    # tie at the bottom: two small crossing ribbons
    d.line([(cx - leaf_len * .4, cy + r + leaf_len * .1), (cx + leaf_len * .4, cy + r - leaf_len * .1)], fill=255, width=stroke * 2)
    d.line([(cx - leaf_len * .4, cy + r - leaf_len * .1), (cx + leaf_len * .4, cy + r + leaf_len * .1)], fill=255, width=stroke * 2)


def mortarboard(mask, cx, cy, s):
    d = ImageDraw.Draw(mask)
    d.polygon([(cx, cy - s * .35), (cx + s * .62, cy - s * .05), (cx, cy + s * .25), (cx - s * .62, cy - s * .05)], fill=255)
    d.polygon([(cx - s * .34, cy + s * .08), (cx + s * .34, cy + s * .08), (cx + s * .30, cy + s * .42),
               (cx, cy + s * .52), (cx - s * .30, cy + s * .42)], fill=255)
    d.line([(cx + s * .05, cy - s * .05), (cx + s * .52, cy + s * .05), (cx + s * .52, cy + s * .48)], fill=255, width=max(2, int(s * .035)))
    d.ellipse([cx + s * .47, cy + s * .46, cx + s * .57, cy + s * .62], fill=255)


def fit_font(draw, kind, text, max_w, start):
    size = start
    while size > 20:
        f = B.font(kind, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size = int(size * 0.94)
    return B.font(kind, size)


def sprig(mask, cx, cy, half, leaf_len):
    """A short horizontal laurel sprig (divider): a stem with paired leaves growing out from the centre."""
    d = ImageDraw.Draw(mask)
    stroke = max(2, int(leaf_len * 0.08))
    d.line([(cx - half, cy), (cx + half, cy)], fill=255, width=stroke)
    for side in (-1, 1):
        for i in range(5):
            x = cx + side * (half * (0.18 + 0.82 * i / 4))
            ll = leaf_len * (1 - 0.12 * i)
            for off in (-1, 1):   # leaves rise off the stem at ~50 degrees, tips pointing outwards (not along it)
                ang = (math.pi if side < 0 else 0) + off * side * 0.9
                leaf(d, x + math.cos(ang) * ll * 0.5, cy + math.sin(ang) * ll * 0.5, ll, ll * 0.4, ang)
    d.polygon([(cx, cy - leaf_len * .3), (cx + leaf_len * .3, cy), (cx, cy + leaf_len * .3), (cx - leaf_len * .3, cy)], fill=255)


def _content(sign, spec, w, h, u, seed):
    """Draw the sign's content block from y=0 into foil and ink masks; return (foil, ink, height)."""
    foil_m = Image.new("L", (w, h), 0); ink_m = Image.new("L", (w, h), 0)
    md, kd = ImageDraw.Draw(foil_m), ImageDraw.Draw(ink_m)
    PAD = 8 * u                      # leaves and script swashes reach above their anchor; keep them inside the layer
    cx, y = w / 2, PAD
    emblem = sign.get("emblem", "none")
    if emblem == "wreath":
        r = 13 * u
        wreath(foil_m, cx, y + r, r, 6.2 * u, seed=seed + 11)
        yl = sign.get("medallion", spec.get("year", "2027"))
        f = fit_font(md, "display", yl, r * 1.25, int(9 * u))
        md.text((cx, y + r), yl, font=f, fill=255, anchor="mm")
        y += 2 * r + 7 * u
    elif emblem == "cap":
        mortarboard(foil_m, cx, y + 6 * u, 14 * u)
        y += 20 * u
    f = fit_font(md, "script", sign["script"], w * 0.80, int(19 * u))
    md.text((cx, y), sign["script"], font=f, fill=255, anchor="ma")
    y = md.textbbox((cx, y), sign["script"], font=f, anchor="ma")[3] + 4.5 * u
    lf = B.font("serif", int(3.3 * u)); track = int(0.9 * u)
    words, lines, cur = sign.get("line", "").split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if B.text_w(kd, t, lf, track) <= w * 0.76 or not cur:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    for ln in lines:
        B.center_text(kd, cx, y, ln, lf, 255, track)
        y += 3.3 * u * 1.6
    sub = sign.get("sub", spec.get("year_line"))
    y += 3 * u
    if emblem == "none":
        sprig(foil_m, cx, y + 2 * u, 15 * u, 3.4 * u); y += 7 * u
    else:
        md.line([(cx - 12 * u, y), (cx - 1.6 * u, y)], fill=255, width=max(2, int(.2 * u)))
        md.line([(cx + 1.6 * u, y), (cx + 12 * u, y)], fill=255, width=max(2, int(.2 * u)))
        md.polygon([(cx, y - .9 * u), (cx + .9 * u, y), (cx, y + .9 * u), (cx - .9 * u, y)], fill=255)
        y += 4 * u
    if sub:
        sf = B.font("display", int(5.2 * u))
        kd.text((cx, y), sub, font=sf, fill=255, anchor="ma")
        y += 5.2 * u * 1.3
    return foil_m, ink_m, y, PAD


def render_sign(sign, spec, size_px, seed=0):
    w, h = size_px
    u = w / 100.0
    cw = spec.get("colorway", {})
    ink = tuple(cw.get("ink", [59, 54, 50]))
    canvas = paper((w, h), cw.get("paper", [251, 247, 242]), seed=seed + 3)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    m1, m2 = 4.2 * u, 5.6 * u
    md.rectangle([m1, m1, w - m1, h - m1], outline=255, width=max(3, int(.45 * u)))
    md.rectangle([m2, m2, w - m2, h - m2], outline=255, width=max(2, int(.18 * u)))
    for (x, y) in [(m1, m1), (w - m1, m1), (m1, h - m1), (w - m1, h - m1)]:
        md.polygon([(x, y - 1.2 * u), (x + 1.2 * u, y), (x, y + 1.2 * u), (x - 1.2 * u, y)], fill=255)
    foil_m, ink_m, ch, pad = _content(sign, spec, w, h, u, seed)
    top = int(max(10 * u, h * 0.46 - (ch - pad) / 2)) - int(pad)   # optical centre: a little above the middle
    if top < 0:
        foil_m = foil_m.crop((0, -top, w, h)).resize((w, h)) if False else foil_m.transform((w, h), Image.AFFINE, (1, 0, 0, 0, 1, -top))
        ink_m = ink_m.transform((w, h), Image.AFFINE, (1, 0, 0, 0, 1, -top)); top = 0
    mask.paste(foil_m.crop((0, 0, w, h - top)), (0, top), foil_m.crop((0, 0, w, h - top)))
    canvas.paste(Image.new("RGB", (w, h), ink), (0, 0), Image.new("L", (w, h), 0))
    ink_shift = Image.new("L", (w, h), 0); ink_shift.paste(ink_m.crop((0, 0, w, h - top)), (0, top))
    canvas.paste(Image.new("RGB", (w, h), ink), (0, 0), ink_shift)
    if sign.get("footer"):
        ff = B.font("serif", int(2.6 * u)); cd = ImageDraw.Draw(canvas)
        B.center_text(cd, w / 2, h - 12 * u, sign["footer"].upper(), ff, ink, int(.6 * u))
    foil = foil_texture((w, h), cw.get("foil", "gold"), seed=seed + 7)
    canvas.paste(foil, (0, 0), mask.filter(ImageFilter.GaussianBlur(0.6)))
    return canvas


def jpeg_bytes(im, q):
    b = io.BytesIO(); im.save(b, "JPEG", quality=q, optimize=True, dpi=(DPI, DPI)); return b.getvalue()


def build(spec_path, out, sizes, proof_only=False):
    spec = json.load(open(spec_path))
    slug = spec["slug"]
    os.makedirs(out, exist_ok=True)
    rep = {"slug": slug, "spec": spec_path, "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "pdfs": [], "proofs": []}
    # proofs (small) for QC and listing images
    proofs = []
    for i, s in enumerate(spec["signs"]):
        im = render_sign(s, spec, (1200, 1600), seed=i)
        p = os.path.join(out, "proof", "%02d-%s.jpg" % (i + 1, s["id"]))
        B.save_jpeg(im, p, 92); proofs.append(p)
    rep["proofs"] = proofs
    print("proofs:", len(proofs))
    if proof_only:
        return rep
    for sz in sizes:
        iw, ih = SIZES[sz]
        px = (iw * DPI, ih * DPI)
        pages = []
        for q in (88, 82, 76):
            pages = []
            for i, s in enumerate(spec["signs"]):
                pages.append((jpeg_bytes(render_sign(s, spec, px, seed=i), q), px, []))
            total = sum(len(p[0]) for p in pages)
            if total < 18.5e6:
                break
        path = os.path.join(out, "print", "%s-%s.pdf" % (slug, sz))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        size = _pdf_inches(pages, path, iw, ih)
        rep["pdfs"].append({"size": sz, "path": path, "bytes": size, "pages": len(pages), "px": list(px), "jpeg_q": q})
        print("pdf %s: %d pages %dx%d px, %.1f MB (q%d)" % (sz, len(pages), px[0], px[1], size / 1e6, q))
    rep["guide"] = print_guide(spec, out, sizes)
    print("guide:", rep["guide"]["path"], "%.2f MB" % (rep["guide"]["bytes"] / 1e6))
    rep["listing"] = listing_images(spec, proofs, out, sizes)
    json.dump(rep, open(os.path.join(out, "product.json"), "w"), indent=1)
    return rep


def _pdf_inches(pages, path, iw, ih):
    """P._pdf assumes 200 dpi pages; scale its user space so the page is exactly iw x ih inches at 300 dpi."""
    data = []
    for jpg, px, links in pages:
        data.append((jpg, px, links))
    # write with P._pdf then fix the MediaBox scale: simplest is a local copy with k = 72/300
    k = 72 / DPI
    objs = []

    def add(b):
        objs.append(b); return len(objs)
    cat = add(None); pid = add(None); kids = []
    for jpg, (w, h), _ in data:
        img = add(b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceRGB /BitsPerComponent 8 "
                  b"/Filter /DCTDecode /Length %d >>\nstream\n" % (w, h, len(jpg)) + jpg + b"\nendstream")
        pw, ph = w * k, h * k
        c = b"q %.2f 0 0 %.2f 0 0 cm /Im0 Do Q" % (pw, ph)
        cs = add(b"<< /Length %d >>\nstream\n" % len(c) + c + b"\nendstream")
        kids.append(add(b"<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] /Resources << /XObject << /Im0 %d 0 R >> >> "
                        b"/Contents %d 0 R >>" % (pid, pw, ph, img, cs)))
    objs[cat - 1] = b"<< /Type /Catalog /Pages %d 0 R >>" % pid
    objs[pid - 1] = b"<< /Type /Pages /Kids [%s] /Count %d >>" % (b" ".join(b"%d 0 R" % i for i in kids), len(kids))
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"); offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out)); out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
    out += b"trailer\n<< /Size %d /Root %d 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, cat, x)
    open(path, "wb").write(out)
    return len(out)


def print_guide(spec, out, sizes, title="How to print your signs", rows=None):
    pw, ph = B.PAGE_SIZE; mx = 150
    rows = rows or [("What you have", "%d signs in %d sizes, one PDF per size (one sign per page), 300 DPI: %s inches."
             % (len(spec["signs"]), len(sizes), ", ".join(s.replace("x", " x ") for s in sizes))),
            ("At home", "8 x 10 prints on US Letter cardstock: choose Actual size (100%), best quality, matte paper. "
                        "Trim to the outer border."),
            ("At a print shop", "Upload the 16 x 20 or 18 x 24 PDF to Staples, FedEx Office, Walgreens or a local shop. "
                                "Ask for a poster or foam-board mount print. 11 x 14 fits most frames."),
            ("Choose pages", "Print only the signs you need: each page is one sign, so pick the page numbers."),
            ("Colour", "Gold is printed as a metallic-look colour, not real foil. Screens and printers differ a "
                       "little; order one proof first for a big print."),
            ("Personal use", "Print as many copies as you like for your own event. Please do not resell or share the "
                             "files."),
            ("About the design", spec.get("ai_note", "Every sign was designed and drawn by LiteDesignz. No AI image tools were used.")),
            ("Questions", "Message LiteDesignz on Etsy. We answer within a day.")]
    ov = spec.get("guide_overrides", {})          # per-product truths (e.g. no border, no gold) replace the v1 wording
    rows = [(h1, ov.get(h1, body)) for h1, body in rows]
    for bs in (38, 35, 32, 30):                   # 12-22: a longer guide (cards: 9 rows) shrinks to fit, never runs off the page
        c = B.new_canvas(B.PAGE_SIZE); d = ImageDraw.Draw(c)
        B.center_text(d, pw / 2, 150, "LITEDESIGNZ", B.font("label", 40), B.TAUPE, 12)
        B.center_text(d, pw / 2, 230, title, B.font("display", 96), B.CHARCOAL)
        B.gold_rule(d, pw / 2, 390, 170)
        y = 450
        for h1, body in rows:
            d.text((mx, y), h1, font=B.font("serif-bold", bs + 8), fill=B.CHARCOAL)
            y = B.paragraph(d, mx, y + round(bs * 1.8), body, B.font("serif", bs), B.TAUPE, pw - 2 * mx) + 34
        if y <= ph - 80:
            break
    path = os.path.join(out, "print", "%s-print-guide.pdf" % spec["slug"])
    b = io.BytesIO(); c.save(b, "JPEG", quality=88)
    size = P._pdf([(b.getvalue(), B.PAGE_SIZE, [])], path)
    return {"path": path, "bytes": size, "pages": 1, "px": list(B.PAGE_SIZE), "fits": y <= ph - 80}


def listing_images(spec, proofs, out, sizes, render=None):
    L = os.path.join(out, "listing")
    cw, ch = B.LISTING_SIZE
    ims = [Image.open(p).convert("RGB") for p in proofs]
    n = len(ims)
    res = []
    name = spec["product_name"]

    def sign_card(c, im, x, y, hgt, shadow=26):
        wid = round(hgt * im.width / im.height)
        sh = Image.new("L", c.size, 0)
        ImageDraw.Draw(sh).rectangle([x + 14, y + 22, x + wid + 14, y + hgt + 22], fill=90)
        c.paste((110, 95, 85), (0, 0), sh.filter(ImageFilter.GaussianBlur(shadow)))
        c.paste(im.resize((wid, hgt), Image.LANCZOS), (x, y))
        return wid
    # 01 cover: three signs side by side, NONE overlapping (2026-12-22: DESIGNER review — a fanned cover hid each sign's wording)
    c = Image.new("RGB", (cw, ch), (243, 233, 228)); d = ImageDraw.Draw(c)
    order = [k for k in range(min(3, n))]          # one sign per art layout (layouts rotate every 3 signs) — no repeated cover
    # size the cards FROM the width so they can never overlap (12-22: 3 x 930 px in 2400 px gave a negative gap and seams)
    gap = 90; wid = (cw - 4 * gap) // 3; hgt = round(wid * 4 / 3)
    top = 130 + max(0, (ch - 190 - 130 - hgt) // 2)
    for k, idx in enumerate(order):
        sign_card(c, ims[idx], gap + k * (wid + gap), top, hgt, shadow=22)
    band = Image.new("RGB", (cw, 190), B.IVORY); c.paste(band, (0, ch - 190)); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, ch - 160, name, B.font("display", 78), B.CHARCOAL)
    B.center_text(d, cw / 2, 60, "%d PRINTABLE SIGNS  ·  %s" % (n, "  ·  ".join(s.replace("x", "×") for s in sizes)),
                  B.font("label", 44), B.TAUPE, 6)
    if n > len(order):   # honest cover: say there is more than the three previews (QC + DESIGNER 12-22)
        more = "+ %d MORE SIGN%s IN THE SET" % (n - len(order), "" if n - len(order) == 1 else "S")
        mf = B.font("label", 36); mw = B.text_w(d, more, mf, 5)
        my = top + hgt + max(30, (ch - 190 - (top + hgt) - 60) // 2)
        d.rounded_rectangle([cw / 2 - mw / 2 - 34, my - 12, cw / 2 + mw / 2 + 34, my + 52], radius=32, fill=(139, 99, 62))
        B.center_text(d, cw / 2, my, more, mf, (255, 255, 255), 5)
    res.append((B.save_jpeg(c, os.path.join(L, "01-cover.jpg")),
                spec.get("cover_alt") or "Three printable %s signs side by side — %s — on a soft blush background." % (
                    spec["occasion"].lower(), ", ".join(spec["signs"][i]["script"] for i in order))))
    # 02 all signs
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, 50, "All %d signs in the set" % n, B.font("display", 84), B.CHARCOAL)
    B.gold_rule(d, cw / 2, 190, 160)
    cols = 3 if n <= 6 else 4
    rows_ = math.ceil(n / cols)
    hgt = int((ch - 290 - (rows_ - 1) * 50) / rows_)
    wid = round(hgt * 3 / 4); gapx = (cw - cols * wid) / (cols + 1)
    for i, im in enumerate(ims):
        row, col = divmod(i, cols)
        in_row = min(cols, n - row * cols)                      # a short last row is centred, not left-aligned (QC 12-22)
        row_gap = (cw - in_row * wid) / (in_row + 1) if in_row < cols else gapx
        x = int(row_gap + col * (wid + row_gap)); y = 250 + row * (hgt + 50)
        sign_card(c, im, x, y, hgt, shadow=16)
    res.append((B.save_jpeg(c, os.path.join(L, "02-all-signs.jpg")),
                "All %d signs in the bundle side by side: %s." % (n, ", ".join(s["script"] for s in spec["signs"]))))
    # 03 detail: one sign large + crop of the foil
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    big = (render or render_sign)(spec["signs"][0], spec, (1500, 2000), seed=0)
    sign_card(c, big.resize((1170, 1560)), 160, 120, 1560)
    # crop around the emblem/headline: find the drawn content inside the inner border (pixels that differ from paper)
    a = np.asarray(big.convert("L"), dtype=np.int16)
    inner = a[int(0.08 * a.shape[0]):int(0.92 * a.shape[0]), int(0.08 * a.shape[1]):int(0.92 * a.shape[1])]
    rows = np.where((np.abs(inner - np.median(inner)) > 25).sum(1) > 3)[0]
    top = int(0.08 * a.shape[0]) + (int(rows[0]) if len(rows) else 0)
    cw0, chh = 1000, 600
    cy0 = max(0, top - 60); cx0 = (big.width - cw0) // 2
    dc = spec.get("detail_center", (spec.get("panel_centers") or [None])[0])   # default: the first layout's panel centre
    if dc is not None:                                   # garden style: the WHOLE lettering panel with room around it (QC 12-22)
        cw0, chh = 1350, 810                             # 5:3 like the frame; a 2000 px page's panel is ~720-780 px tall
        cx0 = (big.width - cw0) // 2
        cy0 = min(max(0, int(float(dc) * big.height) - chh // 2), big.height - chh)
    crop = big.crop((cx0, cy0, cx0 + cw0, cy0 + chh)).resize((900, 540), Image.LANCZOS)
    d.rectangle([1420 - 12, 380 - 12, 2320 + 12, 920 + 12], fill=B.WHITE)
    c.paste(crop, (1420, 380))
    cap = spec.get("detail_caption", ["Drawn laurel and metallic-look gold", "Every leaf, line and letter is drawn in the "
                                     "LiteDesignz style and printed at 300 DPI so it stays crisp from 8 × 10 up to 18 × 24."])
    # fit the caption headline to its 860 px column (12-22 QC: a longer product-specific caption ran off the right edge)
    tsize = 54
    while tsize > 30 and d.textlength(cap[0], font=B.font("display", tsize)) > 860:
        tsize -= 2
    yb = B.paragraph(d, 1440, 1060, cap[0], B.font("display", tsize), B.CHARCOAL, 860, leading=1.25, align="c")
    B.paragraph(d, 1440, yb + 30, cap[1], B.font("serif", 40), B.TAUPE, 860, align="c")
    res.append((B.save_jpeg(c, os.path.join(L, "03-detail.jpg")),
                spec.get("detail_alt", "A close look at the %s sign: a drawn laurel wreath and lettering in a metallic-look gold on ivory." %
                spec["signs"][0]["script"])))
    # 04 sizes
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, 60, "%d sizes, ready to print" % len(sizes), B.font("display", 84), B.CHARCOAL)
    B.gold_rule(d, cw / 2, 200, 160)
    widths = [SIZES[z][0] for z in sizes]
    scale = min(1150 / 24, (cw - 2 * 170 - (len(sizes) - 1) * 90) / sum(widths))   # every size fits the frame
    x = int((cw - scale * sum(widths) - (len(sizes) - 1) * 90) / 2)
    for sz in sizes:
        iw, ih = SIZES[sz]
        wpx, hpx = int(iw * scale), int(ih * scale)
        sign_card(c, ims[0], x, 1550 - hpx, hpx, shadow=14)
        B.center_text(d, x + wpx / 2, 1590, sz.replace("x", " × ") + " in", B.font("serif-bold", 46), B.CHARCOAL)
        x += wpx + 90
    B.center_text(d, cw / 2, 1680, "One PDF per size · one sign per page · 300 DPI · print at home or at a print shop",
                  B.font("serif", 40), B.TAUPE)
    res.append((B.save_jpeg(c, os.path.join(L, "04-sizes.jpg")),
                "The same sign shown at %s inches to compare the print sizes in the bundle." % ", ".join(sizes)))
    # 05 how it works
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, 90, "How it works", B.font("display", 110), B.CHARCOAL)
    B.gold_rule(d, cw / 2, 260, 160)
    steps = [("Download", "Get the PDFs from your Etsy purchases page right after checkout. Nothing is shipped."),
             ("Pick a size", "Open the PDF for the size you want. Each page is one sign."),
             ("Print", "Print at home on cardstock, or upload to a print shop for posters or foam board.")]
    colw = (cw - 2 * 144) // 3
    for i, (h1, body) in enumerate(steps):
        x = 144 + i * colw + colw // 2
        d.ellipse([x - 90, 420, x + 90, 600], outline=B.GOLD, width=5)
        B.center_text(d, x, 448, str(i + 1), B.font("display", 110), B.GOLD)
        B.center_text(d, x, 660, h1, B.font("serif-bold", 58), B.CHARCOAL)
        B.paragraph(d, x - colw // 2 + 50, 760, body, B.font("serif", 42), B.TAUPE, colw - 100, align="c")
    B.center_text(d, cw / 2, 1240, "Ready to print · the wording is fixed (not an editable template)", B.font("serif-bold", 44), B.CHARCOAL)
    B.center_text(d, cw / 2, 1320, "Digital download · printing, frames and easels are not included", B.font("serif", 42), B.TAUPE)
    if spec.get("matches"):   # e.g. "Matches the LiteDesignz Graduation slideshow backgrounds" (only when a matching listing exists)
        B.center_text(d, cw / 2, 1420, spec["matches"], B.font("script", 64), B.GOLD)
    res.append((B.save_jpeg(c, os.path.join(L, "05-how-it-works.jpg")),
                "Three steps: download the PDFs from Etsy, pick a size, then print at home or at a print shop. Ready to print; the wording is fixed, not an editable template."))
    return [{"path": p, "alt_text": t} for p, t in res]




# =====================================================================================================================
# v2 "garden" style (2026-12-21) — the LiteDesignz wedding listing's language: cocoa script, Playfair serif, tracked
# Montserrat capitals, caramel pill badge, frosted cream panel, photoreal floral art layer (transparent PNG per sign).
# Fonts: OFL, ~/.local/share/fonts/litedesignz (Playfair Display, Montserrat, Great Vibes; licences beside them).
# =====================================================================================================================
FONT_DIR = os.path.expanduser("~/.local/share/fonts/litedesignz")
COCOA, TAUPE2, CARAMEL, CHAMPAGNE, IVORY2 = (74, 58, 49), (96, 80, 70), (185, 143, 98), (226, 208, 180), (251, 246, 239)
def garden_palette(spec):
    """Per-look colours for the garden style (12-22 owner rule: every listing looks different). Read from
    spec["colorway"]["garden"]; every key defaults to the v2 colours, so a spec without them renders exactly as before."""
    g = ((spec or {}).get("colorway") or {}).get("garden") or {}

    def c(k, d):
        v = g.get(k)
        return tuple(int(x) for x in v[:3]) if isinstance(v, (list, tuple)) and len(v) >= 3 else d
    return {"panel": c("panel", (252, 248, 242)), "outline": c("outline", CHAMPAGNE), "pill": c("pill", CARAMEL),
            "pill_text": c("pill_text", (255, 255, 255)), "ink": c("ink", COCOA), "ink2": c("ink2", TAUPE2),
            "rule": c("rule", CHAMPAGNE), "dot": c("dot", CARAMEL), "shadow": c("shadow", (150, 125, 105)),
            "line_ink": c("line_ink", LINE_INK)}

_gf = {}


def gfont(kind, size):
    key = (kind, int(size))
    if key not in _gf:
        name = {"script": "GreatVibes-Regular.ttf", "serif": "PlayfairDisplay.ttf", "serif-italic": "PlayfairDisplay-Italic.ttf",
                "sans": "Montserrat.ttf"}[kind]
        f = ImageFont.truetype(os.path.join(FONT_DIR, name), int(size))
        if kind == "sans":
            try:
                f.set_variation_by_axes([500])      # Montserrat Medium for tracked capitals
            except Exception:  # noqa: BLE001
                pass
        _gf[key] = f
    return _gf[key]


def _fit(draw, kind, text, max_w, start, track=0):
    size = start
    while size > 16:
        f = gfont(kind, size)
        if B.text_w(draw, text, f, track) <= max_w:
            return f
        size = int(size * 0.95)
    return gfont(kind, size)


def _art_layer(path, size):
    if not path or not os.path.exists(path):
        return None
    art = Image.open(path).convert("RGBA")
    return B.fit_cover(art, size) if art.size != size else art


SCRIPT_GAP = 0.28   # word gap in script headlines, as a fraction of the font size (12-22: Great Vibes' own space is so narrow
                    # that the "d" swash met the "W" and DESIGNER read "Kind Words" as one word; rewording cannot fix typesetting)


def _script_measure(d, text, f):
    """Each word's ink box; total width = sum of ink widths + one SCRIPT_GAP between words (gap measured ink-to-ink)."""
    words = text.split() or [text]
    boxes = [d.textbbox((0, 0), w, font=f) for w in words]
    gap = f.size * SCRIPT_GAP
    total = sum(b[2] - b[0] for b in boxes) + gap * (len(words) - 1)
    return words, boxes, gap, total, min(b[1] for b in boxes), max(b[3] for b in boxes)


def _fit_script(d, text, max_w, start):
    size = start
    while size > 16:
        f = gfont("script", size)
        if _script_measure(d, text, f)[3] <= max_w:
            return f
        size = int(size * 0.95)
    return gfont("script", size)


def _draw_script(d, cx, y_top, text, f, fill):
    """Set a script headline word by word, centred on cx, its ink top at y_top. Returns the ink height."""
    words, boxes, gap, total, top, bottom = _script_measure(d, text, f)
    x = cx - total / 2
    for w, b in zip(words, boxes):
        d.text((x - b[0], y_top - top), w, font=f, fill=fill)
        x += (b[2] - b[0]) + gap
    return bottom - top


def render_sign_garden(sign, spec, size_px, seed=0, art_path=None, watermark=None):
    w, h = size_px
    u = w / 100.0
    canvas = paper((w, h), spec.get("colorway", {}).get("paper", list(IVORY2)), seed=seed + 3).convert("RGBA")
    pal = garden_palette(spec)
    art = _art_layer(art_path, (w, h))
    if art is not None:
        canvas.alpha_composite(art)
    d = ImageDraw.Draw(canvas)
    cx = w / 2
    pw = int(w * 0.70)
    inner = pw * 0.87
    lsf = gfont("sans", 2.9 * u); track = int(0.8 * u)
    lines, cur = [], ""
    for wd in sign.get("line", "").split():
        t = (cur + " " + wd).strip()
        if B.text_w(d, t, lsf, track) <= inner or not cur:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    if len(lines) == 2:   # balance a two-line break (no one-word second line): split where the widths are closest
        ws = sign.get("line", "").split()
        lines = min(([" ".join(ws[:k]), " ".join(ws[k:])] for k in range(1, len(ws))),
                    key=lambda pr: (max(B.text_w(d, x, lsf, track) for x in pr) > inner,
                                    abs(B.text_w(d, pr[0], lsf, track) - B.text_w(d, pr[1], lsf, track))))
    sf = _fit_script(d, sign["script"], inner, int(21 * u))
    _w, _b, _g, _t, s_top, s_bot = _script_measure(d, sign["script"], sf)
    script_h = s_bot - s_top
    pill_txt = (spec.get("pill") or spec.get("year_line") or "").upper()
    pf = gfont("sans", 2.4 * u); ptrack = int(0.6 * u)
    sub = sign.get("sub_italic", spec.get("sub_italic", ""))
    subf = _fit(d, "serif-italic", sub, inner, int(5.0 * u)) if sub else gfont("serif-italic", 5.0 * u)   # never wider than the panel (DESIGNER 12-22: "Well Deserved" ran into the flowers)
    parts_h = (3.6 * u + 3.4 * u if pill_txt else 0) + script_h + 3.2 * u + len(lines) * 2.9 * u * 1.7 \
        + (2.8 * u + subf.size * 1.2 if sub else 0)
    # the panel fits its content (no empty lower half) and is centred where this sign's art leaves room
    ph = int(max(parts_h + 20 * u, h * 0.36))   # a sign-sized panel even for short wording; 10u breathing room top and bottom
    centre = float(sign.get("panel_center", spec.get("panel_center", 0.5)))
    px0 = (w - pw) // 2
    py0 = int(min(max(centre * h - ph / 2, 6 * u), h - ph - 6 * u))
    sh = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sh).rounded_rectangle([px0, py0 + int(1.2 * u), px0 + pw, py0 + ph + int(1.2 * u)], radius=int(3 * u), fill=60)
    canvas.paste(pal["shadow"], (0, 0), sh.filter(ImageFilter.GaussianBlur(2.5 * u)))
    panel = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=int(3 * u), fill=pal["panel"] + (255,))   # fully opaque: at 98% DESIGNER still saw leaves ghost through (12-22)
    canvas.alpha_composite(panel)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([px0 + int(1.4 * u), py0 + int(1.4 * u), px0 + pw - int(1.4 * u), py0 + ph - int(1.4 * u)],
                        radius=int(2.4 * u), outline=pal["outline"], width=max(2, int(0.18 * u)))
    y = py0 + (ph - parts_h) / 2 + 0.6 * u
    if pill_txt:        # caramel pill badge, white tracked capitals (the wedding listing's badge)
        tw_ = B.text_w(d, pill_txt, pf, ptrack)
        d.rounded_rectangle([cx - tw_ / 2 - 2.8 * u, y - 1.0 * u, cx + tw_ / 2 + 2.8 * u, y + 3.7 * u], radius=int(2.4 * u), fill=pal["pill"])
        B.center_text(d, cx, y - 0.05 * u, pill_txt, pf, pal["pill_text"], ptrack)
        y += 3.6 * u + 3.4 * u
    _draw_script(d, cx, y, sign["script"], sf, pal["ink"])
    y += script_h + 3.2 * u
    for ln in lines:
        B.center_text(d, cx, y, ln, lsf, pal["ink2"], track)
        y += 2.9 * u * 1.7
    if sub:
        y += 0.4 * u
        d.line([(cx - 7 * u, y), (cx - 1.2 * u, y)], fill=pal["rule"], width=max(2, int(.16 * u)))
        d.line([(cx + 1.2 * u, y), (cx + 7 * u, y)], fill=pal["rule"], width=max(2, int(.16 * u)))
        d.ellipse([cx - .5 * u, y - .5 * u, cx + .5 * u, y + .5 * u], fill=pal["dot"])
        y += 2.4 * u
        d.text((cx, y), sub, font=subf, fill=pal["ink"], anchor="ma")
    if watermark:
        B.center_text(d, cx, h - 3.2 * u, watermark.upper(), gfont("sans", 1.6 * u), (190, 60, 60), int(.3 * u))
    return canvas.convert("RGB")


def use_wedding_type():
    """Listing images in the wedding listing's type: Playfair headings, Montserrat body/labels, Great Vibes script, caramel."""
    B._FONT_DIRS.insert(0, FONT_DIR)
    B._FONTS.update({"display": ["PlayfairDisplay.ttf"], "serif": ["Montserrat.ttf"], "serif-bold": ["PlayfairDisplay.ttf"],
                     "label": ["Montserrat.ttf"], "script": ["GreatVibes-Regular.ttf"]})
    B._cache.clear()
    _orig = B.font

    def font_weighted(kind, size):   # variable fonts load at their first instance (Montserrat = Thin): set real weights
        f = _orig(kind, size)
        try:
            if "Montserrat" in (f.getname()[0] or ""):
                f.set_variation_by_axes([500 if kind == "label" else 450])
            elif "Playfair" in (f.getname()[0] or ""):
                f.set_variation_by_axes([500 if kind == "serif-bold" else 420])
        except Exception:  # noqa: BLE001
            pass
        return f
    B.font = font_weighted
    B.GOLD = CARAMEL
    B.CHARCOAL = COCOA


def build_garden(spec_path, out, sizes, arts):
    """v2: every sign on its floral layer (arts cycle across the signs), same PDFs/guide/listing images as v1."""
    spec = json.load(open(spec_path))
    slug = spec["slug"]
    os.makedirs(out, exist_ok=True)
    art_for = lambda i: arts[i % len(arts)] if arts else None
    tops = spec.get("panel_centers") or [0.5]        # one per art layout: where its open space is (fraction of height)

    def rend(s, sp, px, seed=0):
        s2 = dict(s); s2.setdefault("panel_center", tops[seed % len(arts) % len(tops)] if arts else 0.5)
        return render_sign_garden(s2, sp, px, seed=seed, art_path=art_for(seed))
    rep = {"slug": slug, "style": "garden", "spec": spec_path, "arts": arts, "pdfs": [], "proofs": []}
    for i, s in enumerate(spec["signs"]):
        p = os.path.join(out, "proof", "%02d-%s.jpg" % (i + 1, s["id"]))
        B.save_jpeg(rend(s, spec, (1200, 1600), seed=i), p, 92); rep["proofs"].append(p)
    for sz in sizes:
        iw, ih = SIZES[sz]; px = (iw * DPI, ih * DPI)
        for q in (88, 82, 76):
            pages = [(jpeg_bytes(rend(s, spec, px, seed=i), q), px, []) for i, s in enumerate(spec["signs"])]
            if sum(len(x[0]) for x in pages) < 18.5e6:
                break
        path = os.path.join(out, "print", "%s-%s.pdf" % (slug, sz))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        size = _pdf_inches(pages, path, iw, ih)
        rep["pdfs"].append({"size": sz, "path": path, "bytes": size, "pages": len(pages), "px": list(px), "jpeg_q": q})
        print("pdf %s: %d pages %dx%d px, %.1f MB (q%d)" % (sz, len(pages), px[0], px[1], size / 1e6, q))
    use_wedding_type()
    rep["guide"] = print_guide(spec, out, sizes)
    rep["listing"] = listing_images(spec, rep["proofs"], out, sizes, render=rend)
    json.dump(rep, open(os.path.join(out, "product.json"), "w"), indent=1)
    return rep


# =====================================================================================================================
# Fill-in ADVICE / WISHES CARDS (2026-12-22): the garden style on a card with writing lines, plus a matching 8 x 10 table
# sign. Formats: 5 x 7 and 4 x 6 (one card per page) and US Letter landscape with two 5 x 7 cards and corner crop marks.
# =====================================================================================================================
CARD_SIZES = {"5x7": (5, 7), "4x6": (4, 6)}
LETTER_2UP = "letter-2up"
PAGE_INCHES = {**SIZES, **CARD_SIZES, LETTER_2UP: (11, 8.5)}
# open space each art layout leaves for a big writing panel, (centre, height) as fractions of the card height, measured
# from the art's alpha channel (12-22): garland leaves 30-86 % of the height open, bouquet 4-70 %, diagonal corners 20-82 %
CARD_PANELS = [(0.585, 0.56), (0.37, 0.62), (0.51, 0.60)]
LINE_INK = (196, 174, 146)     # writing lines: dark enough to write on once printed, quiet next to the lettering


def render_card_garden(card, spec, size_px, seed=0, art_path=None, layout=None):
    """One fill-in card: floral layer, an opaque cream panel sized to that art's open space, script headline, the prompt in
    tracked capitals, an optional italic line, an ornament, then ruled (or numbered) writing lines and a sign-off line.
    The number of writing lines that fit is returned in im.info["writing_lines"] (the render gate needs 3 or more)."""
    w, h = size_px
    u = w / 100.0
    canvas = paper((w, h), spec.get("colorway", {}).get("paper", list(IVORY2)), seed=seed + 5).convert("RGBA")
    pal = garden_palette(spec)
    art = _art_layer(art_path, (w, h))
    if art is not None:
        canvas.alpha_composite(art)
    panels = [tuple(x) for x in (spec.get("card_panels") or CARD_PANELS)]   # a flower look may bring its own measured open space
    centre, frac = panels[(seed if layout is None else layout) % len(panels)]
    pw, ph = int(w * 0.80), int(h * frac)
    px0 = (w - pw) // 2
    py0 = int(min(max(centre * h - ph / 2, 3 * u), h - ph - 3 * u))
    sh = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sh).rounded_rectangle([px0, py0 + int(1.2 * u), px0 + pw, py0 + ph + int(1.2 * u)], radius=int(3 * u), fill=60)
    canvas.paste(pal["shadow"], (0, 0), sh.filter(ImageFilter.GaussianBlur(2.5 * u)))
    panel = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=int(3 * u), fill=pal["panel"] + (255,))
    canvas.alpha_composite(panel)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([px0 + int(1.4 * u), py0 + int(1.4 * u), px0 + pw - int(1.4 * u), py0 + ph - int(1.4 * u)],
                        radius=int(2.4 * u), outline=pal["outline"], width=max(2, int(0.18 * u)))
    cx = w / 2
    inner = pw * 0.84
    x0, x1 = cx - inner / 2, cx + inner / 2
    y = py0 + 6.0 * u
    sf = _fit_script(d, card["script"], inner, int(12.5 * u))
    y += _draw_script(d, cx, y, card["script"], sf, pal["ink"]) + 3.0 * u
    line = (card.get("line") or "").upper()
    ltrack = int(0.7 * u)
    lsf = _fit(d, "sans", line, inner, int(3.1 * u), track=ltrack)
    if line:
        B.center_text(d, cx, y, line, lsf, pal["ink2"], ltrack)
        y += lsf.size * 1.6
    sub = card.get("sub_italic") or ""
    if sub:
        subf = _fit(d, "serif-italic", sub, inner, int(4.2 * u))
        d.text((cx, y + 0.4 * u), sub, font=subf, fill=pal["ink"], anchor="ma")
        y += subf.size * 1.35 + 0.4 * u
    y += 1.8 * u
    d.line([(cx - 7 * u, y), (cx - 1.2 * u, y)], fill=pal["rule"], width=max(2, int(.16 * u)))
    d.line([(cx + 1.2 * u, y), (cx + 7 * u, y)], fill=pal["rule"], width=max(2, int(.16 * u)))
    d.ellipse([cx - .5 * u, y - .5 * u, cx + .5 * u, y + .5 * u], fill=pal["dot"])
    sign_off = card.get("signoff", spec.get("signoff", "With love,"))
    bottom = py0 + ph - 6.0 * u
    gap = 7.0 * u
    last = bottom - (gap if sign_off else 0)
    n = max(0, int((last - y) // gap))
    if n:
        gap = (last - y) / n           # spread the lines evenly down to the sign-off (12-22 proof: a ragged gap above it)
    numbered = str(card.get("style", "lines")).lower() == "numbered"
    nf = gfont("serif", 3.6 * u)
    lw = max(2, int(0.14 * u))
    for k in range(n):
        yy = y + (k + 1) * gap
        xa = x0
        if numbered:
            d.text((x0, yy - 0.5 * u), "%d." % (k + 1), font=nf, fill=pal["ink2"], anchor="ls")
            xa = x0 + 5.0 * u
        d.line([(xa, yy), (x1, yy)], fill=pal["line_ink"], width=lw)
    if sign_off:
        sof = gfont("serif-italic", 3.8 * u)
        d.text((x0, bottom - 0.5 * u), sign_off, font=sof, fill=pal["ink"], anchor="ls")
        d.line([(x0 + d.textlength(sign_off, font=sof) + 2.0 * u, bottom), (x1, bottom)], fill=pal["line_ink"], width=lw)
    out = canvas.convert("RGB")
    out.info["writing_lines"] = n
    return out


def letter_2up(card_img):
    """US Letter landscape (11 x 8.5 in at 300 DPI) with two copies of one 5 x 7 card and corner crop marks. Horizontal marks
    point only to the outside edges, so the two cards' marks never meet in the 1/4 in gap between them."""
    pw_, ph_ = int(11 * DPI), int(8.5 * DPI)
    page = Image.new("RGB", (pw_, ph_), (255, 255, 255))
    d = ImageDraw.Draw(page)
    cw_, ch_ = card_img.size
    mid = int(0.25 * DPI)
    xs = [(pw_ - 2 * cw_ - mid) // 2, (pw_ - 2 * cw_ - mid) // 2 + cw_ + mid]
    y = (ph_ - ch_) // 2
    ln, g = int(0.15 * DPI), int(0.05 * DPI)
    for k, x in enumerate(xs):
        page.paste(card_img, (x, y))
        for cx_, cy_ in ((x, y), (x + cw_, y), (x, y + ch_), (x + cw_, y + ch_)):
            sx = -1 if cx_ == x else 1
            sy = -1 if cy_ == y else 1
            d.line([(cx_, cy_ + sy * g), (cx_, cy_ + sy * (g + ln))], fill=(120, 120, 120), width=3)
            outward = (k == 0 and sx == -1) or (k == 1 and sx == 1)
            if outward:
                d.line([(cx_ + sx * g, cy_), (cx_ + sx * (g + ln), cy_)], fill=(120, 120, 120), width=3)
    B.center_text(d, pw_ / 2, ph_ - int(0.36 * DPI), "PRINT AT ACTUAL SIZE (100%)  ·  CUT ALONG THE MARKS: TWO 5 × 7 IN CARDS",
                  gfont("sans", 0.1 * DPI), (140, 140, 140), int(0.02 * DPI))
    return page


def card_guide_rows(spec, sizes):
    n = len(spec["signs"])
    fm = " and ".join(z.replace("x", " × ") for z in sizes if z in CARD_SIZES)
    what = "%d fill-in card designs as %s inch PDFs (one card per page)%s, plus an 8 × 10 inch table sign. All 300 DPI." % (
        n, fm, ", and a US Letter PDF with one page per design, each holding two copies of that card" if LETTER_2UP in sizes else "")
    return [("What you have", what),
            ("At home", "Print the US Letter PDF on white cardstock, landscape, at Actual size (100%), then cut along the corner "
                        "marks: each page gives two copies of one 5 × 7 card. Matte cardstock takes pen best."),
            ("At a print shop", "Upload the 5 × 7 or 4 × 6 PDF to Staples, FedEx Office, Walgreens or a local shop for card prints. "
                                "The table sign prints at 8 × 10 and fits a standard frame."),
            ("How many", "Each page is one card design: print as many copies as you have guests and mix the designs as you like."),
            ("On the day", "Set the table sign beside a basket of cards and a few pens. Guests write by hand; the printed wording "
                           "is fixed, not an editable template."),
            ("Colour", "Screens and printers differ a little; print one test page before a big batch."),
            ("Personal use", "Print as many copies as you like for your own event. Please do not resell or share the files."),
            ("About the design", spec.get("ai_note", "")),
            ("Questions", "Message LiteDesignz on Etsy. We answer within a day.")]


def _shadow_paste(c, im, x, y, hgt, shadow=22):
    wid = round(hgt * im.width / im.height)
    sh = Image.new("L", c.size, 0)
    ImageDraw.Draw(sh).rectangle([x + 14, y + 22, x + wid + 14, y + hgt + 22], fill=90)
    c.paste((110, 95, 85), (0, 0), sh.filter(ImageFilter.GaussianBlur(shadow)))
    c.paste(im.resize((wid, hgt), Image.LANCZOS), (int(x), int(y)))
    return wid


def listing_images_cards(spec, rep, out, sizes, big_card, ts):
    L = os.path.join(out, "listing")
    cw, ch = B.LISTING_SIZE
    cards = [Image.open(p).convert("RGB") for p in rep["proofs"][:-1]]
    sign = Image.open(rep["proofs"][-1]).convert("RGB")
    n = len(cards)
    name = spec["product_name"]
    occ = spec["occasion"].lower()
    fmt = "  ·  ".join([z.replace("x", "×") for z in sizes if z in CARD_SIZES] + (["LETTER 2-UP"] if LETTER_2UP in sizes else []))
    res = []
    # 01 cover: two cards and the table sign side by side, none overlapping, all bottom-aligned
    c = Image.new("RGB", (cw, ch), (243, 233, 228)); d = ImageDraw.Draw(c)
    gap = 80
    hc = min(1180, int((cw - 4 * gap) / (2 * 5 / 7 + 0.8 * 4 / 5)))      # card height; the sign stands at 80 % of it
    hs = int(hc * 0.8)
    wc, ws = round(hc * 5 / 7), round(hs * 4 / 5)
    x = (cw - (2 * wc + ws) - 2 * gap) // 2
    base = 150 + hc + max(0, (ch - 190 - 150 - hc - 70) // 2)
    shown = min(2, n)
    for k in range(shown):
        _shadow_paste(c, cards[k], x, base - hc, hc); x += wc + gap
    _shadow_paste(c, sign, x, base - hs, hs)
    band = Image.new("RGB", (cw, 190), B.IVORY); c.paste(band, (0, ch - 190)); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, ch - 160, name, B.font("display", 78), B.CHARCOAL)
    B.center_text(d, cw / 2, 60, "%d FILL-IN CARD DESIGN%s + TABLE SIGN  ·  %s" % (n, "" if n == 1 else "S", fmt),
                  B.font("label", 40), B.TAUPE, 6)
    if n > shown:
        more = "+ %d MORE CARD DESIGN%s IN THE SET" % (n - shown, "" if n - shown == 1 else "S")
        mf = B.font("label", 34); mw = B.text_w(d, more, mf, 5)
        my = base + max(24, (ch - 190 - base - 56) // 2)
        d.rounded_rectangle([cw / 2 - mw / 2 - 34, my - 12, cw / 2 + mw / 2 + 34, my + 50], radius=30, fill=(139, 99, 62))
        B.center_text(d, cw / 2, my, more, mf, (255, 255, 255), 5)
    res.append((B.save_jpeg(c, os.path.join(L, "01-cover.jpg")),
                spec.get("cover_alt") or "Two printable fill-in %s cards — %s — beside the matching table sign \"%s\", on a soft blush background." % (
                    occ, " and ".join(spec["signs"][k]["script"] for k in range(shown)), spec["table_sign"]["script"])))
    # 02 everything in the set: the card designs and the table sign, centred rows of up to 3
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, 50, "All %d card designs + the table sign" % n, B.font("display", 80), B.CHARCOAL)
    B.gold_rule(d, cw / 2, 185, 160)
    items = cards + [sign]
    cols = 3 if len(items) <= 6 else 4
    rows_ = math.ceil(len(items) / cols)
    hgt = int((ch - 290 - (rows_ - 1) * 50) / rows_)
    for row in range(rows_):
        its = items[row * cols:(row + 1) * cols]
        widths = [round(hgt * im.width / im.height) for im in its]
        g2 = (cw - sum(widths)) / (len(its) + 1)
        x = g2
        for im, wd in zip(its, widths):
            _shadow_paste(c, im, x, 250 + row * (hgt + 50), hgt, shadow=16); x += wd + g2
    res.append((B.save_jpeg(c, os.path.join(L, "02-all-designs.jpg")),
                "Every page in the set: %d fill-in card designs (%s) and the table sign \"%s\"." % (
                    n, ", ".join(x["script"] for x in spec["signs"]), spec["table_sign"]["script"])))
    # 03 detail: one card large, a close crop of its lettering and writing lines, and the caption
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    _shadow_paste(c, big_card, 170, 110, 1580)
    centre, frac = tuple((spec.get("card_panels") or CARD_PANELS)[0])
    top = int((centre - frac / 2) * big_card.height)
    cw0, chh = 1350, 810
    cx0 = (big_card.width - cw0) // 2
    cy0 = max(0, min(top - 40, big_card.height - chh))
    crop = big_card.crop((cx0, cy0, cx0 + cw0, cy0 + chh)).resize((900, 540), Image.LANCZOS)
    d.rectangle([1420 - 12, 380 - 12, 2320 + 12, 920 + 12], fill=B.WHITE)
    c.paste(crop, (1420, 380))
    cap = spec.get("detail_caption", ["Room to write", "Typeset lettering on a cream panel, real-photo-style flowers and ruled "
                                      "lines that take any pen, printed at 300 DPI."])
    tsize = 54
    while tsize > 30 and d.textlength(cap[0], font=B.font("display", tsize)) > 860:
        tsize -= 2
    yb = B.paragraph(d, 1440, 1060, cap[0], B.font("display", tsize), B.CHARCOAL, 860, leading=1.25, align="c")
    B.paragraph(d, 1440, yb + 30, cap[1], B.font("serif", 40), B.TAUPE, 860, align="c")
    res.append((B.save_jpeg(c, os.path.join(L, "03-detail.jpg")),
                spec.get("detail_alt") or "A close look at the %s card: script lettering, the prompt in capitals and ruled writing lines." %
                spec["signs"][0]["script"]))
    # 04 formats, drawn to scale: 5x7, 4x6, the US Letter 2-up sheet and the 8x10 table sign
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, 60, "Every format, ready to print", B.font("display", 84), B.CHARCOAL)
    B.gold_rule(d, cw / 2, 200, 160)
    shown_f = [(z, CARD_SIZES[z], cards[0], z.replace("x", " × ") + " in card") for z in sizes if z in CARD_SIZES]
    if LETTER_2UP in sizes:
        sheet = letter_2up(cards[0].resize((5 * DPI, 7 * DPI), Image.LANCZOS))
        shown_f.append((LETTER_2UP, (11, 8.5), sheet, "US Letter · 2 per page"))
    shown_f.append(("8x10", (8, 10), sign, "8 × 10 in table sign"))
    tot = sum(v[1][0] for v in shown_f)
    scale = min(1150 / 10.5, (cw - 2 * 150 - (len(shown_f) - 1) * 80) / tot)
    x = int((cw - scale * tot - (len(shown_f) - 1) * 80) / 2)
    maxh = int(max(v[1][1] for v in shown_f) * scale)
    base = 260 + ((1600 - 260) - (maxh + 80)) // 2 + maxh
    for z, (iw, ih), im, label in shown_f:
        wpx, hpx = int(iw * scale), int(ih * scale)
        _shadow_paste(c, im.resize((wpx, hpx), Image.LANCZOS), x, base - hpx, hpx, shadow=14)
        B.center_text(d, x + wpx / 2, base + 40, label, B.font("serif-bold", 40), B.CHARCOAL)
        x += wpx + 80
    B.center_text(d, cw / 2, 1660, "One PDF per format · 300 DPI · print at home or at a print shop", B.font("serif", 40), B.TAUPE)
    res.append((B.save_jpeg(c, os.path.join(L, "04-formats.jpg")),
                "The formats in the set drawn to scale: %s." % ", ".join(v[3] for v in shown_f)))
    # 05 how it works
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, 90, "How it works", B.font("display", 110), B.CHARCOAL)
    B.gold_rule(d, cw / 2, 260, 160)
    steps = [("Download", "Get the PDFs from your Etsy purchases page right after checkout. Nothing is shipped."),
             ("Print", "Print the cards on cardstock at home, two per US Letter page, or at a print shop."),
             ("Set out", "Put the table sign by a basket of cards and pens. Guests write their %s." % spec.get("guests_write", "advice and wishes"))]
    colw = (cw - 2 * 144) // 3
    for i, (h1, body) in enumerate(steps):
        x = 144 + i * colw + colw // 2
        d.ellipse([x - 90, 420, x + 90, 600], outline=B.GOLD, width=5)
        B.center_text(d, x, 448, str(i + 1), B.font("display", 110), B.GOLD)
        B.center_text(d, x, 660, h1, B.font("serif-bold", 58), B.CHARCOAL)
        B.paragraph(d, x - colw // 2 + 50, 760, body, B.font("serif", 42), B.TAUPE, colw - 100, align="c")
    B.center_text(d, cw / 2, 1240, "Fill-in cards: guests write by hand · the printed wording is fixed (not an editable template)",
                  B.font("serif-bold", 42), B.CHARCOAL)
    B.center_text(d, cw / 2, 1320, "Digital download · printing, pens and frames are not included", B.font("serif", 42), B.TAUPE)
    if spec.get("matches"):
        B.center_text(d, cw / 2, 1420, spec["matches"], B.font("script", 64), B.GOLD)
    res.append((B.save_jpeg(c, os.path.join(L, "05-how-it-works.jpg")),
                "Three steps: download the PDFs from Etsy, print the cards, then set them out with the table sign and pens. Guests "
                "write by hand; the printed wording is fixed, not an editable template."))
    return [{"path": p, "alt_text": t} for p, t in res]


def build_garden_cards(spec_path, out, sizes, arts):
    """Advice/wishes cards: each card design on its floral layer (layouts rotate) + the matching 8 x 10 table sign; one PDF per
    format (5x7, 4x6, letter-2up), the table-sign PDF, a print guide and 5 listing images."""
    spec = json.load(open(spec_path))
    slug = spec["slug"]
    os.makedirs(out, exist_ok=True)
    art_for = lambda i: arts[i % len(arts)] if arts else None
    tops = spec.get("panel_centers") or [0.61, 0.4, 0.52]
    cards = spec["signs"]
    ts = spec["table_sign"]

    def rend_card(cd, px, i):
        return render_card_garden(cd, spec, px, seed=i, art_path=art_for(i))

    def rend_sign(px):
        s2 = dict(ts); s2.setdefault("panel_center", tops[0]); s2["line"] = (s2.get("line") or "").upper()
        return render_sign_garden(s2, spec, px, seed=0, art_path=art_for(0))
    rep = {"slug": slug, "style": "garden-cards", "spec": spec_path, "arts": arts, "pdfs": [], "proofs": [], "writing_lines": {}}
    for i, cd in enumerate(cards):
        im = rend_card(cd, (1050, 1470), i)
        rep["writing_lines"][cd["id"]] = im.info.get("writing_lines", 0)
        p = os.path.join(out, "proof", "%02d-%s.jpg" % (i + 1, cd["id"]))
        B.save_jpeg(im, p, 92); rep["proofs"].append(p)
    p = os.path.join(out, "proof", "%02d-table-sign.jpg" % (len(cards) + 1))
    B.save_jpeg(rend_sign((1200, 1500)), p, 92); rep["proofs"].append(p)
    full = {i: rend_card(cd, (5 * DPI, 7 * DPI), i) for i, cd in enumerate(cards)}
    for sz in sizes:
        iw, ih = PAGE_INCHES[sz]
        px = (int(round(iw * DPI)), int(round(ih * DPI)))
        if sz == LETTER_2UP:
            pages = [(jpeg_bytes(letter_2up(full[i]), 86), px, []) for i in range(len(cards))]
        elif sz == "5x7":
            pages = [(jpeg_bytes(full[i], 88), px, []) for i in range(len(cards))]
        else:
            pages = [(jpeg_bytes(rend_card(cd, px, i), 88), px, []) for i, cd in enumerate(cards)]
        path = os.path.join(out, "print", "%s-%s.pdf" % (slug, sz))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        size = _pdf_inches(pages, path, iw, ih)
        lay = ("ONE PAGE PER CARD DESIGN, each page holding TWO COPIES of that design side by side with crop marks (print the pages of "
               "the designs you want, as often as you need) — so pages = designs, by design" if sz == LETTER_2UP else "one card design per page")
        rep["pdfs"].append({"size": sz, "path": path, "bytes": size, "pages": len(pages), "expect_pages": len(cards), "px": list(px),
                            "layout": lay})
        print("pdf %s: %d pages %dx%d px, %.1f MB" % (sz, len(pages), px[0], px[1], size / 1e6))
    px = (8 * DPI, 10 * DPI)
    path = os.path.join(out, "print", "%s-table-sign-8x10.pdf" % slug)
    size = _pdf_inches([(jpeg_bytes(rend_sign(px), 88), px, [])], path, 8, 10)
    rep["pdfs"].append({"size": "8x10", "path": path, "bytes": size, "pages": 1, "expect_pages": 1, "px": list(px), "role": "table-sign",
                        "layout": "the matching table sign, one page"})
    use_wedding_type()
    rep["guide"] = print_guide(spec, out, sizes, title="How to print your cards", rows=card_guide_rows(spec, sizes))
    rep["listing"] = listing_images_cards(spec, rep, out, sizes, full[0], ts)
    json.dump(rep, open(os.path.join(out, "product.json"), "w"), indent=1)
    return rep


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] != "build":
        print(__doc__); sys.exit(0)
    out = os.path.expanduser(a[a.index("--out") + 1]) if "--out" in a else "."
    sizes = (a[a.index("--sizes") + 1] if "--sizes" in a else "8x10,11x14,16x20,18x24").split(",")
    if "--style" in a and a[a.index("--style") + 1] == "cards":
        arts = [os.path.expanduser(x) for x in (a[a.index("--art") + 1].split(",") if "--art" in a else [])]
        build_garden_cards(a[1], out, (a[a.index("--sizes") + 1] if "--sizes" in a else "5x7,4x6,letter-2up").split(","), arts)
    elif "--style" in a and a[a.index("--style") + 1] == "garden":
        arts = [os.path.expanduser(x) for x in (a[a.index("--art") + 1].split(",") if "--art" in a else [])]
        build_garden(a[1], out, sizes, arts)
    else:
        build(a[1], out, sizes, proof_only="--proof" in a)
