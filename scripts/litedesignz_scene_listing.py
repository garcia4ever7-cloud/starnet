#!/usr/bin/env python3
"""Listing photos from Higgsfield scenes + the REAL designs (LiteDesignz, 2026-12-22).

  python3 -I scripts/litedesignz_scene_listing.py PLAN.json
PLAN = {"jobs": [{"scene": "...png", "designs": ["proof/01-welcome.jpg"], "out": ".../listing/00-scene-cover.jpg",
                  "pill": ["7 PRINTABLE SIGNS  ·  8×10 TO 18×24", "SAMPLE SETTING  ·  INSTANT DOWNLOAD"], "order": "x"}]}
Each job: scripts/litedesignz_scene_composite.py puts the designs on the scene's blue placeholder(s) (exact pixels, scene
light), the frame is fitted to 3000x2250 (4:3, the shop's newer listing size), an optional pill caption in the shop's style
(cream pill, tracked Montserrat capitals in cocoa) is drawn at the bottom, and a JPEG (q90) is written. A job whose scene
does not hold exactly as many blue areas as it has designs is refused (nothing written) and reported.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import litedesignz_scene_composite as S  # noqa: E402

FONTS = os.path.expanduser("~/.local/share/fonts/litedesignz")
COCOA, CARAMEL, CREAM = (74, 58, 48), (139, 99, 62), (251, 247, 242)
OUT_W, OUT_H = 3000, 2250


def font(size, weight="SemiBold"):
    f = ImageFont.truetype(os.path.join(FONTS, "Montserrat.ttf"), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:  # noqa: BLE001 - a static font has no variations; use it as it is
        pass
    return f


def tracked(draw, xy, text, f, fill, track):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + track
    return x


def tracked_len(draw, text, f, track):
    return sum(draw.textlength(ch, font=f) for ch in text) + track * max(0, len(text) - 1)


def fit_43(img):
    w, h = img.size
    if abs(w / h - 4 / 3) > 0.002:            # centre-crop to exactly 4:3 first (never stretch)
        if w / h > 4 / 3:
            nw = int(round(h * 4 / 3)); img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(round(w * 3 / 4)); img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return img.resize((OUT_W, OUT_H), Image.LANCZOS)


def pill(img, lines):
    base = img.convert("RGBA")
    over = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    f1, f2 = font(54, "SemiBold"), font(36, "Medium")
    t1, t2 = 9, 7
    w1 = tracked_len(d, lines[0], f1, t1)
    w2 = tracked_len(d, lines[1], f2, t2) if len(lines) > 1 else 0
    pw = int(max(w1, w2) + 150)
    ph = 118 if len(lines) == 1 else 178
    x0 = (OUT_W - pw) // 2; y0 = OUT_H - ph - 70
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=ph // 2 if len(lines) == 1 else 60, fill=CREAM + (236,))
    tracked(d, ((OUT_W - w1) / 2, y0 + 28), lines[0], f1, COCOA + (255,), t1)
    if len(lines) > 1:
        tracked(d, ((OUT_W - w2) / 2, y0 + 106), lines[1], f2, CARAMEL + (255,), t2)
    return Image.alpha_composite(base, over).convert("RGB")


def run(plan):
    report = []
    for job in plan["jobs"]:
        img, boards = S.place(S.load(job["scene"]), job["designs"], job.get("order", "x"), float(job.get("warm", 0.03)))
        if img is None:
            report.append({"out": job["out"], "ok": False, "why": "%d blue areas for %d designs" % (len(boards), len(job["designs"])), "boards": boards})
            continue
        img = fit_43(img)
        if job.get("pill"):
            img = pill(img, job["pill"])
        os.makedirs(os.path.dirname(job["out"]), exist_ok=True)
        img.save(job["out"], quality=90, optimize=True)
        report.append({"out": job["out"], "ok": True, "size": img.size, "bytes": os.path.getsize(job["out"]),
                       "boards": [{k: b[k] for k in ("quad", "corners", "aspect", "matted", "fill", "design")} for b in boards]})
    return report


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(1)
    rep = run(json.load(open(sys.argv[1])))
    print(json.dumps(rep, indent=1, default=str))
    sys.exit(0 if all(r["ok"] for r in rep) else 2)
