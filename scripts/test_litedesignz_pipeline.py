#!/usr/bin/env python3
"""python3 -I scripts/test_litedesignz_pipeline.py — offline regression for the LiteDesignz pack pipeline (2026-12-21).
Synthetic backgrounds (no network, no Etsy, no credits): QC passes distinct images and catches a planted crop and a
planted mirror; a dark image is refused; the PDF's xref offsets and its link annotation are right; listing text keeps
the house rules; the prompt pack is 59 unique prompts with 5 distinct flowers each."""
import json, os, random, re, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import litedesignz_pack as P  # noqa: E402
import litedesignz_prompts as Q  # noqa: E402

fails = []


def ok(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def scene(seed, dark=False):
    r = random.Random(seed)
    im = Image.new("RGB", (3840, 2160), (40, 40, 40) if dark else (245, 236, 215))
    d = ImageDraw.Draw(im)
    for _ in range(60):
        x, y, s = r.randrange(3840), r.randrange(2160), r.randrange(80, 500)
        c = tuple(r.randrange(60, 255) for _ in range(3)) if not dark else (70, 60, 60)
        d.ellipse([x, y, x + s, y + s], fill=c)
    return im.filter(ImageFilter.GaussianBlur(6))


with tempfile.TemporaryDirectory() as t:
    bg = os.path.join(t, "bgs"); os.makedirs(bg)
    for i in range(6):
        scene(i).save(os.path.join(bg, "%02d.jpg" % i), quality=88)
    q = P.qc(bg, 6)
    ok(q["pass"] and not q["near_duplicates"], "6 distinct synthetic backgrounds pass QC")
    a = Image.open(os.path.join(bg, "02.jpg"))
    a.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(bg, "90-mirror.jpg"), quality=88)
    a.crop((70, 40, 3770, 2120)).resize((3840, 2160)).save(os.path.join(bg, "91-crop.jpg"), quality=88)
    scene(99, dark=True).save(os.path.join(bg, "92-dark.jpg"), quality=88)
    q = P.qc(bg, 9)
    pairs = {tuple(sorted(p[:2])) for p in q["near_duplicates"]}
    ok(("02.jpg", "90-mirror.jpg") in pairs, "planted mirror copy is caught")
    ok(("02.jpg", "91-crop.jpg") in pairs, "planted 2% crop is caught")
    ok(any("92-dark.jpg is dark" in p for p in q["problems"]), "dark background refused (light-colours rule)")
    files = sorted(os.listdir(bg))[:6]
    bgs = P.export(bg, files, os.path.join(t, "out"))
    ok(all(Image.open(p).size == (3840, 2160) for p in bgs), "export makes 3840x2160 files")
    pdf = P.build_pdf(bgs, "Graduation", "floral garden", "https://drive.google.com/drive/folders/TEST", os.path.join(t, "out"), "x")
    b = open(pdf["path"], "rb").read()
    sx = int(re.search(rb"startxref\n(\d+)", b).group(1))
    offs = [int(x) for x in re.findall(rb"(\d{10}) 00000 n", b[sx:])]
    ok(b[sx:sx + 4] == b"xref" and all(b[o:].startswith(b"%d 0 obj" % (i + 1)) for i, o in enumerate(offs)),
       "PDF xref offsets all land on their objects")
    ok(b"/URI (https://drive.google.com/drive/folders/TEST)" in b and pdf["pages"] == 4 and pdf["under_20mb"],
       "PDF has 4 pages, the clickable Drive link, and is under 20 MB")
    txt = P.make_text("Graduation", "floral garden", 59, None, "39.99")
    ok(len(txt["title"]) <= 140 and len(txt["tags"]) == 13 and all(len(x) <= 20 for x in txt["tags"])
       and len(set(txt["tags"])) == 13 and P.AI_NOTE in txt["description"], "listing text keeps the house rules")
    rows = Q.pack("Graduation", 59)
    ok(len(rows) == 59 and len({r["prompt"] for r in rows}) == 59 and all(len(set(r["flowers"])) == 5 for r in rows)
       and all("no text" in r["prompt"] for r in rows), "prompt pack: 59 unique, 5 distinct flowers, no text")

# ---- 2026-12-21: sign bundle, inventory classifier, Etsy duplicate guard (all offline) ----
import json as _j
import litedesignz_signs as G  # noqa: E402
import litedesignz_inventory as I  # noqa: E402
import etsy_draft as ED  # noqa: E402
with tempfile.TemporaryDirectory() as t:
    spec = {"slug": "t", "product_name": "T", "occasion": "Retirement", "year": "2027", "year_line": "Happy Retirement",
            "colorway": {"foil": "rose"}, "signs": [{"id": "a", "script": "Welcome", "line": "TO THE PARTY", "emblem": "wreath"},
                                                    {"id": "b", "script": "Cards", "line": "THANK YOU", "emblem": "none"}]}
    sp = os.path.join(t, "s.json"); _j.dump(spec, open(sp, "w"))
    rep = G.build(sp, t, ["8x10"])
    b = open(rep["pdfs"][0]["path"], "rb").read()
    ok(rep["pdfs"][0]["pages"] == 2 and rep["pdfs"][0]["px"] == [2400, 3000] and b"/MediaBox [0 0 576.00 720.00]" in b,
       "sign PDF: one page per sign, 2400x3000 px, MediaBox exactly 8x10 in")
    im = Image.open(rep["proofs"][0]).convert("L")
    top = next(y for y in range(im.height) if min(im.crop((int(im.width * .1), y, int(im.width * .9), y + 1)).getdata()) < 200
               and y > im.height * .09)
    ok(im.height * .12 < top < im.height * .45, "sign content is optically centred, not top-heavy (first ink at %d of %d)" % (top, im.height))
    ok(len(rep["listing"]) == 5 and all(x["alt_text"] for x in rep["listing"]), "5 listing images, each with alt text")
    _cov = Image.open(os.path.join(t, "listing", "01-cover.jpg")).convert("RGB")
    _wid = (2400 - 4 * 90) // 3; _gx = 90 + _wid + 45                      # centre of the gap between card 1 and card 2
    _strip = [_cov.getpixel((_gx, y)) for y in range(400, 1200, 20)]
    ok(all(abs(px[0] - 243) < 14 and abs(px[1] - 233) < 14 and abs(px[2] - 228) < 14 for px in _strip),
       "cover cards never overlap: the gap between them is plain background")
ok(I.classify("Sweet 16 Slideshow Backgrounds, 59 Floral", I.OCCASIONS, "") == "sweet 16" and
   I.classify("Custom Memorial Slideshow Video, Funeral Tribute", I.TYPES, "") == "custom-video" and
   I.classify("Graduation Party Sign Bundle", I.TYPES, "") == "printable-signs", "inventory classifies occasion and type")
L = [(1, "active", "Graduation Slideshow Backgrounds, 59 Floral Garden Video Templates, Light Pastel")]
ok(ED.duplicate_of("GRADUATION slideshow backgrounds; 59 floral garden video templates, light pastel", L) and
   not ED.duplicate_of("Graduation Party Sign Bundle, Class of 2027", L), "Etsy title guard: reworded copy caught, new product passes")

# ---- 2026-12-22: script headlines keep a visible word gap ("Kind Words" read as "KindWords" with the font's own space) ----
import numpy as _np
_im = Image.new("RGB", (1200, 330), "white"); _d = ImageDraw.Draw(_im)
_f = G._fit_script(_d, "Kind Words", 1200 * 0.70 * 0.87, 252); G._draw_script(_d, 600, 30, "Kind Words", _f, (0, 0, 0))
_cols = (_np.asarray(_im.convert("L")) < 128).any(axis=0); _xs = _np.where(_cols)[0]; _run = _best = 0
for _v in _cols[_xs[0]:_xs[-1] + 1]:
    _run = 0 if _v else _run + 1; _best = max(_best, _run)
ok(_best >= 0.2 * _f.size, "script headline word gap is visible: %d px at size %d (old setting gave 1 px)" % (_best, _f.size))

# ---- 2026-12-22 advice cards: US Letter 2-up sheet geometry, crop marks, fill-in lines, inventory type ----
from PIL import Image as _Im
_card = _Im.new("RGB", (1500, 2100), (20, 60, 160))
_pg = G.letter_2up(_card)
_px = _pg.load()
ok(_pg.size == (3300, 2550), "US Letter landscape page is exactly 11 x 8.5 in at 300 DPI")
ok(_px[112, 225] == (20, 60, 160) and _px[1611, 2324] == (20, 60, 160) and _px[1687, 225] == (20, 60, 160) and _px[1650, 1200] == (255, 255, 255),
   "two full-size 5 x 7 cards with a 1/4 in gap between them")
ok(max(_px[112, 190]) < 200 and max(_px[75, 225]) < 200, "corner crop marks are printed outside the card")
ok(min(_px[1650, 225]) > 240 and max(_px[1612, 190]) < 200, "no crop mark runs into the gap between the two cards (only vertical marks there)")
_c = G.render_card_garden({"script": "Words of Wisdom", "line": "Advice for the retiree", "style": "numbered"}, {}, (1050, 1470), seed=1)
ok(_c.info.get("writing_lines", 0) >= 4, "a card leaves room for 4+ writing lines (%s)" % _c.info.get("writing_lines"))
ok(I.classify("Retirement Advice Cards Printable + Table Sign", I.TYPES, None) == "advice-cards"
   and I.classify("Graduation Party Sign Bundle, Class of 2027", I.TYPES, None) == "printable-signs",
   "inventory knows advice-card listings (so the shop never makes the same set twice) and still knows sign bundles")

# ---- 2026-12-22: replace-assets on an ACTIVE listing (owner-authorized) never leaves the listing without files ----
_api0, _mp0, _ledger0 = ED.api, ED.multipart, ED.ledger_add
_state = {"files": [101, 102, 103, 104, 105], "images": [11, 12, 13], "calls": [], "minfiles": 5, "next": 900}
def _fake_api(method, path, data=None, headers=None):
    _state["calls"].append((method, path))
    if method == "GET" and path.startswith("/listings/") and "includes" not in path:
        return 200, {"state": "active", "shop_id": ED.SHOP_ID}
    if method == "GET" and "includes=Images" in path:
        return 200, {"images": [{"listing_image_id": i} for i in _state["images"]]}
    if method == "GET" and path.endswith("/files"):
        return 200, {"results": [{"listing_file_id": f} for f in _state["files"]]}
    if method == "POST" and path.endswith("/files"):
        _state["next"] += 1; _state["files"].append(_state["next"]); return 201, {"listing_file_id": _state["next"]}
    if method == "POST" and path.endswith("/images"):
        _state["next"] += 1; _state["images"].append(_state["next"]); return 201, {"listing_image_id": _state["next"]}
    if method == "DELETE" and "/files/" in path:
        _state["files"].remove(int(path.rsplit("/", 1)[1])); _state["minfiles"] = min(_state["minfiles"], len(_state["files"])); return 204, {}
    if method == "DELETE" and "/images/" in path:
        _state["images"].remove(int(path.rsplit("/", 1)[1])); return 204, {}
    return 500, {"error": "unexpected"}
with tempfile.TemporaryDirectory() as _tl:
    _pdfs = []
    for _k in range(5):
        _pp = os.path.join(_tl, "f%d.pdf" % _k); open(_pp, "wb").write(b"%PDF-1.4 test"); _pdfs.append(_pp)
    _img = os.path.join(_tl, "a.jpg"); Image.new("RGB", (40, 30), (200, 200, 200)).save(_img)
    _sp = os.path.join(_tl, "spec.json")
    json.dump({"title": "T", "description": "made with help from AI image tools", "price": "4.99", "tags": ["a"] * 13,
               "images": [{"path": _img, "alt_text": "x"}] * 6, "files": _pdfs, "taxonomy_id": 1}, open(_sp, "w"))
    ED.api, ED.multipart, ED.ledger_add = _fake_api, (lambda fields, files: (b"", "multipart/form-data")), (lambda row: None)
    try:
        try:
            ED.cmd_replace_assets("1", _sp); ok(False, "an active listing without --owner-authorized must be refused")
        except SystemExit:
            ok(not [c for c in _state["calls"] if c[0] in ("POST", "DELETE")], "replace-assets refuses an ACTIVE listing without --owner-authorized; nothing sent")
        ED.cmd_replace_assets("1", _sp, authorized=True)
        posts_i = [i for i, c in enumerate(_state["calls"]) if c[0] == "POST" and c[1].endswith("/images")]
        dels_i = [i for i, c in enumerate(_state["calls"]) if c[0] == "DELETE" and "/images/" in c[1]]
        ok(len(_state["files"]) == 5 and _state["minfiles"] >= 4 and not set(_state["files"]) & {101, 102, 103, 104, 105},
           "live swap: all 5 files replaced one at a time, the listing never had fewer than 4 files (min %d)" % _state["minfiles"])
        ok(len(_state["images"]) == 6 and max(posts_i) < min(dels_i), "live swap: the 6 new images go up before the old ones are deleted")
    finally:
        ED.api, ED.multipart, ED.ledger_add = _api0, _mp0, _ledger0

print("RESULT:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
