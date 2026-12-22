#!/usr/bin/env python3
"""Measure where a floral art layer leaves room for the text panel (LiteDesignz flower looks, 2026-12-22).

  python3 -I scripts/litedesignz_look_measure.py LAYER.png [LAYER2.png ...]

For each transparent art layer: the largest band of rows whose CENTRAL 40 % strip is nearly free of flowers (the panel may
cover flower edges at its sides; it is opaque). Calibrated 12-22 on the Graduation layers: garland 0.58/0.56, bouquet 0.37/0.62+,
corners 0.51/0.60 = the values the renderer already used. Prints the sign panel centre and the card panel (centre, height), both as fractions of the page height,
plus how much art sits under the strip. The renderer uses them through spec["panel_centers"] (signs) and spec["card_panels"]
(cards); a new look's values go into businesses/<biz>/profile.json brand.looks.<id>.
"""
import json, sys
import numpy as np
from PIL import Image


def open_band(alpha, strip, thresh=0.015):
    h, w = alpha.shape
    x0, x1 = int(w * (1 - strip) / 2), int(w * (1 + strip) / 2)
    cover = (alpha[:, x0:x1] > 40).mean(axis=1)            # share of the strip covered by flowers, per row
    free = cover < thresh
    best, cur, start = (0, 0, 0), 0, 0
    for y, f in enumerate(free):
        if f:
            if cur == 0:
                start = y
            cur += 1
            if cur > best[0]:
                best = (cur, start, y)
        else:
            cur = 0
    n, a, b = best
    return (a + b) / 2 / h, n / h, float(cover.mean())


def measure(path, size=(600, 800)):
    im = Image.open(path).convert("RGBA").resize(size, Image.BILINEAR)
    alpha = np.asarray(im)[:, :, 3].astype(np.int32)
    c, o, cov = open_band(alpha, 0.40, 0.03)
    return {"layer": path, "center": round(c, 3), "open": round(o, 3), "card_panel": [round(c, 3), round(min(o, 0.62), 3)],
            "art_cover": round(cov, 3)}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    print(json.dumps([measure(p) for p in sys.argv[1:]], indent=1))
