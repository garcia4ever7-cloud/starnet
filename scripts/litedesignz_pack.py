#!/usr/bin/env python3
"""LiteDesignz pack pipeline — a folder of backgrounds -> a checked Etsy draft packet, $0, no network except the
optional Outbox registration on the local sidecar (2026-12-21).

  python3 -I scripts/litedesignz_pack.py build --bgs DIR --occasion "Graduation" [--slug graduation-garden]
      [--drive-link https://drive.google.com/...] [--price 39.99] [--expect 59] [--cover PATH]
      [--market ~/.local/share/StarNet/workspaces/scout/litedesignz/market/market-YYYYMMDD.json]
      [--out DIR] [--register] [--motif "floral garden"]

Stages (each writes its result to report.json; a failed gate stops the packet from being marked READY):
  1 qc       every background: decodes, 16:9 (or croppable), >= 3840x2160 after crop, light (mean L >= 140),
             not a near-duplicate of another (dHash Hamming <= 5), count == --expect
  2 export   backgrounds/bg-NN-3840x2160.jpg (for the owner's Drive folder)
  3 previews listing images in the brand kit (scripts/litedesignz_brand.py): grid, 2 open-centre close-ups,
             how-it-works, what's-included contact sheet; alt text for each; the cover (a Higgsfield device scene) is
             the owner's/Duet's: pass --cover to put it first, otherwise the packet says it is missing
  4 pdf      the ONE download PDF (cover, your download with a clickable Drive link, how to use, licence + AI note), < 20 MB
  5 text     title (<= 140), description (AI note, digital-download line), 13 tags (<= 20 chars, de-duplicated,
             not the exact tag set of a live LiteDesignz listing), from the occasion + the market scan's top tags
  6 spec     drafts/<slug>.json in the shape scripts/etsy_draft.py reads, then its --dry-run (house rules)
  7 register (--register) Central Outbox (deliverable manifest, project litedesignz) for the packet files
READY = every gate passed AND a real Drive link AND a cover. Nothing here talks to Etsy except the read-only dry
run; creating the draft is `etsy_draft.py draft <spec>` with the owner's yes; publishing is the owner's tap.
"""
import hashlib, json, os, re, subprocess, sys, time, zlib
from PIL import Image, ImageDraw, ImageStat

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import litedesignz_brand as B  # noqa: E402

W = os.path.expanduser("~/.local/share/StarNet/workspaces")
TARGET = (3840, 2160)
AI_NOTE = ("The backgrounds were made with help from AI image tools and chosen and checked by LiteDesignz.")
SHOP = "LiteDesignz"


# ---------------------------------------------------------------- 1 qc
DUP_BITS = 40   # 16x16 dHash (256 bits). Calibrated 2026-12-21 on the 57 memorial backgrounds: distinct scenes are
                # >= 54 apart (median 82); a 2% crop is 27, +8% brightness 0. The first cut (8x8, <= 5) flagged 6 distinct
                # pairs as duplicates: every garden here is "flowers at the edges, glow in the middle" at 8x8.


def dhash(im, n=16):
    g = im.convert("L").resize((n + 1, n), Image.LANCZOS)
    px = list(g.tobytes())
    bits = 0
    for r in range(n):
        for c in range(n):
            bits = (bits << 1) | (px[r * (n + 1) + c] > px[r * (n + 1) + c + 1])
    return bits


def qc(bgs_dir, expect):
    files = sorted(f for f in os.listdir(bgs_dir) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
    rows, problems, hashes = [], [], []
    for f in files:
        p = os.path.join(bgs_dir, f)
        row = {"file": f}
        try:
            im = Image.open(p); im.load()
        except Exception as e:  # noqa: BLE001
            row["error"] = "unreadable: %s" % e; problems.append(f + " unreadable"); rows.append(row); continue
        w, h = im.size
        row["size"] = [w, h]
        ratio = w / h
        row["aspect_ok"] = abs(ratio - 16 / 9) < 0.02
        cw, ch = (w, round(w * 9 / 16)) if ratio < 16 / 9 else (round(h * 16 / 9), h)
        row["crop_size"] = [cw, ch]
        if cw < TARGET[0] * 0.98 or ch < TARGET[1] * 0.98:
            problems.append("%s too small (%dx%d after 16:9 crop; need %dx%d)" % (f, cw, ch, *TARGET))
        lum = ImageStat.Stat(im.convert("L").resize((256, 144))).mean[0]
        row["mean_luminance"] = round(lum, 1)
        if lum < 140:
            problems.append("%s is dark (mean L %.0f < 140; house rule: light colours)" % (f, lum))
        small = im.convert("RGB").resize((480, 270), Image.LANCZOS)
        hv, hm = dhash(small), dhash(small.transpose(Image.FLIP_LEFT_RIGHT))
        row["dhash"] = "%064x" % hv
        hashes.append((f, hv, hm))
        rows.append(row)
    dups = []
    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            d = min(bin(hashes[i][1] ^ hashes[j][1]).count("1"), bin(hashes[i][2] ^ hashes[j][1]).count("1"))
            if d <= DUP_BITS:   # the min also catches a mirrored copy
                dups.append([hashes[i][0], hashes[j][0], d])
    for a, b, d in dups:
        problems.append("near-duplicate: %s ~ %s (dHash distance %d)" % (a, b, d))
    if expect and len(files) != expect:
        problems.append("count %d, expected %d" % (len(files), expect))
    return {"count": len(files), "rows": rows, "near_duplicates": dups, "problems": problems,
            "pass": not problems, "not_checked": ["text in the art (needs a vision check: QC_EDITOR)",
                                                  "real flowers / no AI look (vision check)", "5 flower kinds"]}


# ---------------------------------------------------------------- 2 export
def export(bgs_dir, files, out):
    od = os.path.join(out, "backgrounds")
    os.makedirs(od, exist_ok=True)
    paths = []
    for i, f in enumerate(files, 1):
        im = Image.open(os.path.join(bgs_dir, f)).convert("RGB")
        dst = os.path.join(od, "bg-%02d-3840x2160.jpg" % i)
        if not os.path.exists(dst):
            B.fit_cover(im, TARGET).save(dst, "JPEG", quality=93, optimize=True, subsampling=0)
        paths.append(dst)
    return paths


# ---------------------------------------------------------------- 3 previews
def previews(bgs, occ, motif, out):
    L = os.path.join(out, "listing")
    thumbs = [Image.open(p).convert("RGB").resize((960, 540), Image.LANCZOS) for p in bgs]
    n = len(bgs)
    res = []
    cw, ch = B.LISTING_SIZE
    mx = int(cw * 0.06)

    # 01 grid
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, 70, SHOP.upper(), B.font("label", 34), B.TAUPE, 10)
    B.center_text(d, cw / 2, 130, "%s Slideshow Backgrounds" % occ, B.font("display", 104), B.CHARCOAL)
    B.gold_rule(d, cw / 2, 290, 200)
    B.center_text(d, cw / 2, 320, "%d %s backgrounds  ·  3840 × 2160  ·  instant PDF download" % (n, motif),
                  B.font("serif", 44), B.TAUPE)
    gx, gy, gap = mx, 430, 34
    tw = (cw - 2 * mx - 2 * gap) // 3; th = round(tw * 9 / 16)
    pick = [thumbs[round(i * (n - 1) / 8)] for i in range(9)] if n >= 9 else (thumbs * 9)[:9]
    for k, t in enumerate(pick):
        B.card(c, t, (gx + (k % 3) * (tw + gap), gy + (k // 3) * (th + gap), tw, th), border=8, shadow=14)
    res.append((B.save_jpeg(c, os.path.join(L, "01-grid.jpg")),
                "Nine of the %d light %s %s slideshow backgrounds in a grid on an ivory page, under the title "
                "%s Slideshow Backgrounds." % (n, motif, occ.lower(), occ)))

    # 02/03 close-ups with the open centre
    for k, idx in enumerate([n // 3, (2 * n) // 3][: max(1, min(2, n))], 2):
        c = B.new_canvas(); d = ImageDraw.Draw(c)
        bw = cw - 2 * mx; bh = round(bw * 9 / 16); by = (ch - bh) // 2 + 40
        big = Image.open(bgs[idx]).convert("RGB")
        B.card(c, big, (mx, by, bw, bh), border=12, shadow=20)
        d = ImageDraw.Draw(c, "RGBA")
        pw, ph = int(bw * 0.34), int(bh * 0.42)
        B.photo_placeholder(d, (mx + (bw - pw) // 2, by + (bh - ph) // 2, mx + (bw + pw) // 2, by + (bh + ph) // 2))
        B.center_text(d, cw / 2, 60, "A calm open centre for your photo", B.font("display", 72), B.CHARCOAL)
        B.center_text(d, cw / 2, by + bh + 40, "Background %d of %d  ·  shown at 16:9, the shape of a TV and a laptop"
                      % (idx + 1, n), B.font("serif", 38), B.TAUPE)
        res.append((B.save_jpeg(c, os.path.join(L, "%02d-closeup.jpg" % k)),
                    "One light %s background shown large, with a dashed frame in its open centre marking where a "
                    "photo goes." % motif))

    # 04 how it works
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, 90, "How it works", B.font("display", 110), B.CHARCOAL)
    B.gold_rule(d, cw / 2, 260, 160)
    steps = [("Download", "Buy and download one small PDF from Etsy. Nothing is shipped."),
             ("Open the link", "Tap the Google Drive link inside the PDF and save all %d backgrounds." % n),
             ("Make your slideshow", "Add them in Canva, CapCut, PowerPoint, Keynote or Premiere with your photos, "
                                     "music and words.")]
    colw = (cw - 2 * mx) // 3
    for i, (h1, body) in enumerate(steps):
        x = mx + i * colw + colw // 2
        d.ellipse([x - 90, 420, x + 90, 600], outline=B.GOLD, width=5)
        B.center_text(d, x, 448, str(i + 1), B.font("display", 110), B.GOLD)
        B.center_text(d, x, 660, h1, B.font("serif-bold", 58), B.CHARCOAL)
        B.paragraph(d, x - colw // 2 + 50, 760, body, B.font("serif", 42), B.TAUPE, colw - 100, align="c")
    strip_y, sw = 1260, (cw - 2 * mx - 4 * 24) // 5
    for i in range(5):
        B.card(c, thumbs[(i * 7) % n], (mx + i * (sw + 24), strip_y, sw, round(sw * 9 / 16)), border=6, shadow=10)
    B.center_text(d, cw / 2, 1620, "Digital download  ·  music, photos and text are not included", B.font("serif", 40),
                  B.TAUPE)
    res.append((B.save_jpeg(c, os.path.join(L, "04-how-it-works.jpg")),
                "Three steps: download the PDF from Etsy, open its Google Drive link to save the %d backgrounds, "
                "then add them to Canva, CapCut, PowerPoint, Keynote or Premiere." % n))

    # 05 what's included: every background
    c = B.new_canvas(); d = ImageDraw.Draw(c)
    B.center_text(d, cw / 2, 60, "Every background in the set", B.font("display", 84), B.CHARCOAL)
    B.center_text(d, cw / 2, 190, "%d backgrounds, 3840 × 2160 pixels each" % n, B.font("serif", 44), B.TAUPE)
    cols = 8 if n > 40 else 6
    gap = 14; tw = (cw - 2 * mx - (cols - 1) * gap) // cols; th = round(tw * 9 / 16)
    for i, t in enumerate(thumbs):
        x = mx + (i % cols) * (tw + gap); y = 300 + (i // cols) * (th + gap)
        if y + th > ch - 40:
            break
        c.paste(t.resize((tw, th), Image.LANCZOS), (x, y))
    res.append((B.save_jpeg(c, os.path.join(L, "05-whats-included.jpg")),
                "A contact sheet of all %d %s backgrounds in the set, small, in rows." % (n, motif)))
    return res


# ---------------------------------------------------------------- 4 pdf (hand-written, clickable link)
def _pdf(pages, out_path):
    """pages: [(jpeg_bytes, (w, h), [ (x0,y0,x1,y1,url) in pixel coords, top-left origin ])]. 72 dpi user space =
    pixels * 72/200 (Letter at 200 dpi)."""
    k = 72 / 200.0
    objs = []

    def add(b):
        objs.append(b); return len(objs)
    cat = add(None); pages_id = add(None); kids = []
    for jpg, (w, h), links in pages:
        img = add(b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceRGB "
                  b"/BitsPerComponent 8 /Filter /DCTDecode /Length %d >>\nstream\n" % (w, h, len(jpg)) + jpg +
                  b"\nendstream")
        pw, ph = w * k, h * k
        content = b"q %.2f 0 0 %.2f 0 0 cm /Im0 Do Q" % (pw, ph)
        cs = add(b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream")
        annots = []
        for (x0, y0, x1, y1, url) in links:
            u = url.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)").encode()
            annots.append(add(b"<< /Type /Annot /Subtype /Link /Border [0 0 0] /Rect [%.2f %.2f %.2f %.2f] "
                              b"/A << /S /URI /URI (%s) >> >>" % (x0 * k, ph - y1 * k, x1 * k, ph - y0 * k, u)))
        ann = (b" /Annots [" + b" ".join(b"%d 0 R" % a for a in annots) + b"]") if annots else b""
        kids.append(add(b"<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] /Resources << /XObject << /Im0 %d 0 R"
                        b" >> >> /Contents %d 0 R%s >>" % (pages_id, pw, ph, img, cs, ann)))
    objs[cat - 1] = b"<< /Type /Catalog /Pages %d 0 R >>" % pages_id
    objs[pages_id - 1] = b"<< /Type /Pages /Kids [%s] /Count %d >>" % (b" ".join(b"%d 0 R" % i for i in kids), len(kids))
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"); offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out)); out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
    out += b"trailer\n<< /Size %d /Root %d 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, cat, x)
    open(out_path, "wb").write(out)
    return len(out)


def build_pdf(bgs, occ, motif, drive, out, slug):
    import io
    pw, ph = B.PAGE_SIZE; mx = 150
    thumbs = [Image.open(p).convert("RGB") for p in bgs[:6]]
    pages = []

    def page_bytes(c):
        b = io.BytesIO(); c.save(b, "JPEG", quality=85, optimize=True); return b.getvalue()
    # p1 cover
    c = B.new_canvas(B.PAGE_SIZE); d = ImageDraw.Draw(c)
    B.center_text(d, pw / 2, 170, SHOP.upper(), B.font("label", 40), B.TAUPE, 12)
    B.center_text(d, pw / 2, 260, occ, B.font("display", 150), B.CHARCOAL)
    B.center_text(d, pw / 2, 450, "Slideshow Backgrounds", B.font("serif", 72), B.CHARCOAL)
    B.gold_rule(d, pw / 2, 600, 180)
    B.center_text(d, pw / 2, 640, "%d %s backgrounds  ·  3840 × 2160" % (len(bgs), motif), B.font("serif", 44), B.TAUPE)
    bw = pw - 2 * mx
    B.card(c, thumbs[0], (mx, 800, bw, round(bw * 9 / 16)), border=12, shadow=18)
    sw = (bw - 2 * 30) // 3
    for i in range(3):
        B.card(c, thumbs[(i + 1) % len(thumbs)], (mx + i * (sw + 30), 1650, sw, round(sw * 9 / 16)), border=8, shadow=12)
    B.center_text(d, pw / 2, 2030, "Thank you for choosing LiteDesignz", B.font("script", 64), B.GOLD)
    pages.append((page_bytes(c), B.PAGE_SIZE, []))
    # p2 your download
    c = B.new_canvas(B.PAGE_SIZE); d = ImageDraw.Draw(c)
    B.center_text(d, pw / 2, 160, "Your download", B.font("display", 120), B.CHARCOAL)
    B.gold_rule(d, pw / 2, 340, 160)
    y = B.paragraph(d, mx, 420, "All %d backgrounds are waiting for you in one Google Drive folder. Tap the button "
                    "below (or type the link into your browser) to open it." % len(bgs), B.font("serif", 46),
                    B.CHARCOAL, pw - 2 * mx, align="c")
    bx0, by0, bx1, by1 = mx + 150, y + 60, pw - mx - 150, y + 220
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=80, fill=B.GOLD)
    B.center_text(d, pw / 2, by0 + 50, "OPEN THE BACKGROUNDS", B.font("label", 52), B.WHITE, 6)
    link_txt = drive if drive else "DRIVE LINK PENDING — the owner adds it before this PDF is used"
    y = B.paragraph(d, mx, by1 + 50, link_txt, B.font("serif", 34), B.TAUPE, pw - 2 * mx, align="c")
    links = [(bx0, by0, bx1, by1, drive)] if drive else []
    y += 60
    for h1, body in [("On a phone", "Open the link, tap the three dots, then Download. On an iPhone, save to Files; "
                                     "on Android they go to Downloads."),
                     ("On a computer", "Open the link, then Download all at the top right. Unzip the folder Google "
                                       "makes (Google zips a multi-file download; Etsy never sends a ZIP)."),
                     ("Keep them safe", "Save a copy to your own computer or cloud. The link is for your own use.")]:
        d.text((mx, y), h1, font=B.font("serif-bold", 50), fill=B.CHARCOAL)
        y = B.paragraph(d, mx, y + 75, body, B.font("serif", 42), B.TAUPE, pw - 2 * mx) + 50
    pages.append((page_bytes(c), B.PAGE_SIZE, links))
    # p3 how to use
    c = B.new_canvas(B.PAGE_SIZE); d = ImageDraw.Draw(c)
    B.center_text(d, pw / 2, 160, "Make your slideshow", B.font("display", 110), B.CHARCOAL)
    B.gold_rule(d, pw / 2, 330, 160)
    y = 420
    for h1, body in [("Canva", "Create a design: Video (1920 × 1080) or Presentation. Upload the backgrounds, drag one "
                               "onto each page, add your photo in the open centre, then add music and download MP4."),
                     ("CapCut", "Start a new project at 16:9, import the backgrounds, put each under a photo, set "
                                "about 5 seconds per slide, add music and export."),
                     ("PowerPoint or Keynote", "Choose a 16:9 slide size, set a background as Format Background > "
                                               "Picture, add your photo and words, then export as a video."),
                     ("Premiere or Final Cut", "Make a 3840 × 2160 or 1920 × 1080 sequence, place a background on "
                                               "the lower track and your photo above it.")]:
        d.text((mx, y), h1, font=B.font("serif-bold", 52), fill=B.CHARCOAL)
        y = B.paragraph(d, mx, y + 78, body, B.font("serif", 42), B.TAUPE, pw - 2 * mx) + 55
    pages.append((page_bytes(c), B.PAGE_SIZE, []))
    # p4 licence + AI note
    c = B.new_canvas(B.PAGE_SIZE); d = ImageDraw.Draw(c)
    B.center_text(d, pw / 2, 160, "Good to know", B.font("display", 110), B.CHARCOAL)
    B.gold_rule(d, pw / 2, 330, 160)
    y = 420
    for h1, body in [("Personal use", "Use the backgrounds for your own celebrations and the slideshows you show at "
                                      "them, including sharing the finished video with family and friends. Please do "
                                      "not resell or share the background files themselves."),
                     ("About the art", AI_NOTE),
                     ("What is included", "%d %s backgrounds (3840 × 2160 JPEG) through the Drive link. Music, photos "
                                          "and text are not included. This is a digital download; nothing is shipped."
                      % (len(bgs), motif)),
                     ("Questions", "Message LiteDesignz on Etsy. We answer within a day.")]:
        d.text((mx, y), h1, font=B.font("serif-bold", 52), fill=B.CHARCOAL)
        y = B.paragraph(d, mx, y + 78, body, B.font("serif", 42), B.TAUPE, pw - 2 * mx) + 55
    B.center_text(d, pw / 2, 2030, "With love, LiteDesignz", B.font("script", 60), B.GOLD)
    pages.append((page_bytes(c), B.PAGE_SIZE, []))
    path = os.path.join(out, "download", "LiteDesignz-%s.pdf" % slug)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    size = _pdf(pages, path)
    return {"path": path, "bytes": size, "pages": len(pages), "clickable_link": bool(drive), "under_20mb": size < 20e6}


# ---------------------------------------------------------------- 5 text
OCCASION_TAGS = {
    "graduation": ["graduation slideshow", "grad slideshow", "class of 2027", "graduation party", "senior slideshow",
                   "graduation video", "grad party decor"],
    "wedding": ["wedding slideshow", "wedding video", "reception slideshow"],
    "memorial": ["memorial slideshow", "celebration of life", "funeral slideshow"],
    "quinceanera": ["quinceanera", "quince slideshow", "xv anos"],
    "sweet 16": ["sweet 16 slideshow", "sweet sixteen"],
    "anniversary": ["anniversary slideshow", "anniversary video"],
    "baby": ["baby slideshow", "baby shower video"],
}
COMMON_TAGS = ["slideshow template", "video background", "floral background", "garden backdrop",
               "canva slideshow", "digital download", "photo slideshow", "capcut template"]


def make_text(occ, motif, n, market_path, price):
    key = occ.lower()
    tags, seen = [], set()
    market_tags = []
    if market_path and os.path.exists(market_path):
        for r in json.load(open(market_path))["rows"]:
            if key.split()[0] in r["label"]:
                market_tags = r.get("top_tags", [])
    for t in OCCASION_TAGS.get(key, [key + " slideshow"]) + market_tags + COMMON_TAGS:
        t = re.sub(r"\s+", " ", t.strip().lower())
        if 2 < len(t) <= 20 and t not in seen:
            seen.add(t); tags.append(t)
        if len(tags) == 13:
            break
    title = ("%s Slideshow Backgrounds, %d %s Video Templates for a %s Party Slideshow, Canva CapCut PowerPoint"
             % (occ, n, motif.title(), occ))
    if len(title) > 140:
        title = "%s Slideshow Backgrounds, %d %s Video Templates, Canva CapCut PowerPoint" % (occ, n, motif.title())
    desc = "\n".join([
        "%d light %s slideshow backgrounds for your %s slideshow, each 3840 x 2160 pixels (16:9, the shape of a TV "
        "and a laptop), with a calm open centre for a photo." % (n, motif, occ.lower()),
        "",
        "WHAT YOU GET",
        "- %d %s backgrounds, 3840 x 2160 JPEG" % (n, motif),
        "- One PDF with a Google Drive link to all of them (no ZIP files and no unzipping on Etsy)",
        "- Simple steps for Canva, CapCut, PowerPoint, Keynote and Premiere",
        "",
        "HOW IT WORKS",
        "1. Buy and download the PDF from Etsy.",
        "2. Open the Google Drive link inside and save the backgrounds.",
        "3. Add your photos, music and words in the app you like.",
        "",
        "PLEASE NOTE",
        "- This is a digital download. Nothing is shipped.",
        "- Music, photos and text are not included.",
        "- For personal use: your own celebrations and the videos you share with family and friends.",
        "- " + AI_NOTE,
        "",
        "Questions? Message LiteDesignz on Etsy. We are happy to help.",
    ])
    return {"title": title, "description": desc, "tags": tags, "price": price}


def live_tag_sets():
    for p in [os.path.join(W, "publisher/etsy-shop/listings.json"), os.path.join(W, "agent/etsy-shop/listings.json")]:
        if os.path.exists(p):
            try:
                d = json.load(open(p))
                rows = d.get("results") if isinstance(d, dict) else d
                return [sorted(t.lower() for t in (r.get("tags") or [])) for r in rows or []]
            except Exception:  # noqa: BLE001
                pass
    return []


# ---------------------------------------------------------------- 7 register
def register(out, slug, files):
    rel = [os.path.relpath(f, os.path.join(W, "webdesigner")) for f in files]
    if any(r.startswith("..") for r in rel):
        return {"ok": False, "error": "packet is outside the webdesigner workspace; not registered"}
    js = ('const fs=require("fs"),path=require("path"),crypto=require("crypto");'
          'const {makeDeliverableManifest}=require("./sidecar/deliverable-manifest.js");'
          'const W=process.argv[1];const files=JSON.parse(process.argv[3]);'
          'const m=makeDeliverableManifest({fs,path,crypto,now:()=>Date.now(),root:path.join(W,".deliverables"),'
          'workspaceRootOf:a=>path.join(W,String(a||"agent"))});'
          'const r=m.register({ownerAgentId:"webdesigner",runId:process.argv[2],projectId:"litedesignz",'
          'shareWith:["agent","publisher","qceditor"],files});'
          'console.log(JSON.stringify({ok:r.ok,entries:(r.entries||[]).length,error:r.error||""}))')
    man = os.path.join(W, ".deliverables", "manifest.jsonl")
    if os.path.exists(man):
        bak = man + ".bak-" + time.strftime("%Y%m%d-%H%M%S") + "-pack"
        open(bak, "wb").write(open(man, "rb").read())
    r = subprocess.run(["node", "-e", js, W, "pack-" + slug, json.dumps(rel)], cwd=os.path.expanduser("~/starnet-next"),
                       capture_output=True, text=True, timeout=120)
    line = [l for l in r.stdout.splitlines() if l.startswith("{")]
    return json.loads(line[-1]) if line else {"ok": False, "error": (r.stderr or "no output")[-300:]}


# ---------------------------------------------------------------- main
def build(a):
    def opt(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    bgs_dir = os.path.expanduser(opt("--bgs"))
    occ = opt("--occasion", "Celebration")
    slug = opt("--slug", re.sub(r"[^a-z0-9]+", "-", occ.lower()).strip("-") + "-garden")
    motif = opt("--motif", "floral garden")
    drive = opt("--drive-link", "")
    if drive and not re.match(r"^https://(drive\.google\.com|www\.dropbox\.com)/", drive):
        sys.exit("--drive-link must be an https Google Drive or Dropbox link")
    price = opt("--price", "39.99")
    expect = int(opt("--expect", "59"))
    out = os.path.expanduser(opt("--out", os.path.join(W, "webdesigner/outbox/litedesignz", slug)))
    market = os.path.expanduser(opt("--market", "")) if opt("--market") else ""
    if not market:
        md = os.path.join(W, "scout/litedesignz/market")
        if os.path.isdir(md):
            ms = sorted(f for f in os.listdir(md) if f.endswith(".json"))
            market = os.path.join(md, ms[-1]) if ms else ""
    cover = os.path.expanduser(opt("--cover", "")) if opt("--cover") else ""
    os.makedirs(out, exist_ok=True)
    rep = {"slug": slug, "occasion": occ, "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "source": bgs_dir,
           "market": market, "stages": {}}
    t = time.time()
    q = qc(bgs_dir, expect); rep["stages"]["qc"] = q
    print("1 qc: %d backgrounds, %s%s" % (q["count"], "PASS" if q["pass"] else "FAIL",
                                         "" if q["pass"] else " - " + "; ".join(q["problems"][:6])))
    files = [r["file"] for r in q["rows"] if "error" not in r]
    bgs = export(bgs_dir, files, out)
    rep["stages"]["export"] = {"count": len(bgs), "dir": os.path.join(out, "backgrounds")}
    print("2 export: %d x 3840x2160 JPEG -> %s" % (len(bgs), os.path.join(out, "backgrounds")))
    imgs = previews(bgs, occ, motif, out)
    if cover:
        imgs.insert(0, (cover, "Cover: %s backgrounds on a TV, laptop, tablet and phone in a white arched courtyard."
                        % occ))
    rep["stages"]["previews"] = {"images": [{"path": p, "alt_text": t_} for p, t_ in imgs], "cover_present": bool(cover)}
    print("3 previews: %d listing images%s" % (len(imgs), "" if cover else " (cover MISSING: Higgsfield device scene)"))
    pdf = build_pdf(bgs, occ, motif, drive, out, slug); rep["stages"]["pdf"] = pdf
    print("4 pdf: %s, %d pages, %.2f MB, clickable Drive link: %s" % (os.path.basename(pdf["path"]), pdf["pages"],
                                                                      pdf["bytes"] / 1e6, pdf["clickable_link"]))
    txt = make_text(occ, motif, len(bgs), market, price)
    clash = sorted(txt["tags"]) in live_tag_sets()
    txt_checks = {"title_len": len(txt["title"]), "title_ok": len(txt["title"]) <= 140, "tags": len(txt["tags"]),
                  "tags_ok": len(txt["tags"]) == 13 and all(len(x) <= 20 for x in txt["tags"]),
                  "ai_note": AI_NOTE in txt["description"], "tag_set_clash_with_live": clash}
    rep["stages"]["text"] = dict(txt, checks=txt_checks)
    print("5 text: title %d chars, %d tags, AI note %s, clash with a live tag set: %s" % (
        txt_checks["title_len"], txt_checks["tags"], txt_checks["ai_note"], clash))
    spec = {"title": txt["title"], "description": txt["description"], "price": price, "tags": txt["tags"],
            "images": [{"path": p, "alt_text": t_} for p, t_ in imgs], "files": [pdf["path"]]}
    sp = os.path.join(out, "drafts", "%s.json" % slug)
    os.makedirs(os.path.dirname(sp), exist_ok=True)
    json.dump(spec, open(sp, "w"), indent=1, ensure_ascii=False)
    dr = subprocess.run([sys.executable, "-I", os.path.join(HERE, "etsy_draft.py"), "draft", sp, "--dry-run"],
                        capture_output=True, text=True, timeout=180)
    dry_ok = dr.returncode == 0 and "dry run" in dr.stdout
    rep["stages"]["spec"] = {"path": sp, "dry_run_ok": dry_ok, "dry_run_output": (dr.stdout + dr.stderr)[-1500:]}
    print("6 spec: %s; etsy_draft.py --dry-run: %s" % (sp, "PASS" if dry_ok else "FAIL\n" + (dr.stdout + dr.stderr)[-800:]))
    blockers = []
    if not q["pass"]:
        blockers.append("background QC failed (%d problems)" % len(q["problems"]))
    if not drive:
        blockers.append("Drive link missing (owner uploads backgrounds/ to Drive, then rebuild with --drive-link)")
    if not cover:
        blockers.append("cover missing (Higgsfield device scene: owner/Duet)")
    if not (txt_checks["title_ok"] and txt_checks["tags_ok"] and txt_checks["ai_note"]) or clash:
        blockers.append("listing text checks failed")
    if not dry_ok:
        blockers.append("etsy_draft.py dry run failed")
    if not pdf["under_20mb"]:
        blockers.append("PDF over 20 MB")
    rep["ready"] = not blockers
    rep["blockers"] = blockers
    if "--register" in a:
        reg_files = [p for p, _ in imgs if p.startswith(out)] + [pdf["path"], sp]
        rep["stages"]["register"] = register(out, slug, reg_files)
        print("7 register: Central Outbox", rep["stages"]["register"])
    rep["seconds"] = round(time.time() - t, 1)
    rep["brand_warnings"] = sorted(set(B.WARNINGS))
    json.dump(rep, open(os.path.join(out, "report.json"), "w"), indent=1, ensure_ascii=False)
    print("READY" if rep["ready"] else "NOT READY: " + "; ".join(blockers))
    print("report:", os.path.join(out, "report.json"))
    return 0 if q["pass"] and dry_ok else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] != "build":
        print(__doc__); sys.exit(0)
    sys.exit(build(a[1:]))
