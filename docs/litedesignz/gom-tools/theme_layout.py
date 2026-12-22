#!/usr/bin/env python3
"""theme_layout.py - measure each background's building edge for gom_build themes (v8, 2026-12-22).

gom_build keeps photos clear of the building/flower column on the LEFT of every background (LAYOUT.json "building_right",
a fraction of the frame width; photos keep their left edge gap_frac right of it). Memorial's values were read by eye.
For the theme packs (59 backgrounds each) this tool measures the edge from a column "busy" profile (edges + colour),
calibrated against memorial's by-eye values, and draws contact sheets so every value is checked by eye.

  python3 -I theme_layout.py calibrate                      # fit the detector to memorial's by-eye LAYOUT.json
  python3 -I theme_layout.py measure BGS_DIR [--write]      # print (and write BGS_DIR/LAYOUT.json) the edges
  python3 -I theme_layout.py sheet BGS_DIR OUT.jpg          # contact sheet: red = edge, blue = largest photo box
  python3 -I theme_layout.py openness DIR                   # rank images by how open the right half is (intro pick)
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SW, SH = 384, 216                  # analysis size
ROWS = (0.08, 0.80)                # rows that decide the edge (the bottom flower bed is left out)
PHOTO_CX, GROW_W, GROW_H, RIGHT_M, GAP = 0.62, 0.46, 0.82, 0.02, 0.02   # gom_build v5 layout numbers (largest photo)
PARAMS = {'edge': 10.0, 'sat': 0.30, 'busy': 0.30, 'win': 0.05, 'start': 0.12, 'margin': 0.0}


def busy_map(path, p=PARAMS):
    im = Image.open(path).convert('RGB').resize((SW, SH), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32)
    g = a @ np.array([0.299, 0.587, 0.114], np.float32)
    gx = np.abs(np.diff(g, axis=1, append=g[:, -1:])); gy = np.abs(np.diff(g, axis=0, append=g[-1:, :]))
    e = gx + gy
    k = np.ones(3, np.float32) / 3                     # 3x3 box blur
    e = np.apply_along_axis(lambda r: np.convolve(r, k, 'same'), 1, e)
    e = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, e)
    mx, mn = a.max(axis=2), a.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    return (e > p['edge']) | (sat > p['sat'])


def edge_of(path, p=PARAMS):
    """First guess of the building edge: the rightmost column (left of 70%) whose rows 25-75% are mostly busy
    (5-column smoothing, busy share >= 0.65), minus the median bias against memorial's by-eye values (0.033).
    Calibrated 2026-12-22 on memorial 01-56: mean error 0.055 after the bias, so EVERY value is checked by eye."""
    b = busy_map(path, dict(p, edge=6.0, sat=0.35))
    col = b[int(0.25 * SH):int(0.75 * SH)].mean(axis=0)
    c = np.convolve(col, np.ones(5) / 5, 'same')
    xs = np.where(c[:int(0.70 * SW)] >= 0.65)[0]
    e = (xs.max() / SW) if len(xs) else 0.20
    return round(min(0.62, max(0.15, e - 0.033)), 2)


def openness(path, p=PARAMS):
    b = busy_map(path, p)
    return float(b[int(0.15 * SH):int(0.85 * SH), int(0.50 * SW):int(0.95 * SW)].mean())


def numbered(d):
    out = []
    k = 0
    while os.path.isfile(os.path.join(d, '%02d.jpg' % k)):
        out.append('%02d' % k); k += 1
    return out


def calibrate():
    mem = os.path.join(HERE, 'bgs')
    truth = json.load(open(os.path.join(mem, 'LAYOUT.json')))['building_right']
    keys = [k for k in numbered(mem) if k in truth and k != '00']
    maps = {}
    best = None
    for edge in (6.0, 8.0, 10.0, 12.0, 15.0):
        for sat in (0.22, 0.26, 0.30, 0.35):
            for busy in (0.2, 0.25, 0.3, 0.35, 0.4):
                for win in (0.03, 0.05, 0.08):
                    p = dict(PARAMS, edge=edge, sat=sat, busy=busy, win=win)
                    errs = []
                    for k in keys:
                        mk = (k, edge, sat)
                        if mk not in maps:
                            maps[mk] = busy_map(os.path.join(mem, k + '.jpg'), p)
                        col = maps[mk][int(ROWS[0] * SH):int(ROWS[1] * SH)].mean(axis=0)
                        w = max(1, int(win * SW)); x = int(p['start'] * SW)
                        while x < int(0.70 * SW) and not (col[x:x + w] < busy).all():
                            x += 1
                        errs.append(x / SW - truth[k])
                    errs = np.array(errs)
                    bias = float(np.median(errs))
                    mae = float(np.abs(errs - bias).mean())
                    under = float((errs - bias < -0.04).mean())     # measured edge clearly LEFT of the eye value = risky
                    score = mae + 0.5 * under
                    if best is None or score < best[0]:
                        best = (score, mae, under, bias, p)
    score, mae, under, bias, p = best
    p['margin'] = round(-bias + 0.01, 3)      # shift so the median matches the eye values, +1% on the safe side
    print(json.dumps({'params': p, 'mae_after_bias': round(mae, 3), 'share_more_than_4pct_left': round(under, 3),
                      'median_bias': round(bias, 3), 'n': len(keys)}, indent=1))
    return p


def layout_for(bgs, p):
    keys = numbered(bgs)
    return {k: edge_of(os.path.join(bgs, k + '.jpg'), p) for k in keys}


def photo_box(edge, W=SW, H=SH):
    """largest photo gom_build v5 can show: 46% W x 82% H, centred 62%, moved right to clear edge+gap, 2% from the right."""
    pw, ph = GROW_W * W, min(GROW_H * H, GROW_W * W)   # worst case: a square-ish photo at full width
    x0 = PHOTO_CX * W - pw / 2
    safe = (edge + GAP) * W
    if x0 < safe:
        x0 = safe
    x0 = min(x0, W * (1 - RIGHT_M) - pw)
    y0 = 0.47 * H - ph / 2
    return x0, y0, x0 + pw, y0 + ph


def sheet(bgs, out, lay=None):
    lay = lay or json.load(open(os.path.join(bgs, 'LAYOUT.json')))['building_right']
    keys = numbered(bgs)
    tw, th, cols = 320, 180, 8
    rows = (len(keys) + cols - 1) // cols
    S = Image.new('RGB', (cols * tw, rows * (th + 18)), 'white')
    d = ImageDraw.Draw(S)
    for i, k in enumerate(keys):
        im = Image.open(os.path.join(bgs, k + '.jpg')).convert('RGB').resize((tw, th))
        dd = ImageDraw.Draw(im)
        e = lay.get(k, 0.40)
        dd.line([(e * tw, 0), (e * tw, th)], fill=(255, 0, 0), width=2)
        x0, y0, x1, y1 = photo_box(e, tw, th)
        dd.rectangle([x0, y0, x1, y1], outline=(0, 90, 255), width=1)
        if k == '00':
            dd.rectangle([max(0.50, e + 0.02) * tw, 0.08 * th, 0.95 * tw, 0.92 * th], outline=(0, 160, 0), width=1)
        x, y = (i % cols) * tw, (i // cols) * (th + 18)
        S.paste(im, (x, y))
        d.text((x + 4, y + th + 2), '%s  edge %.2f' % (k, e), fill=(0, 0, 0))
    S.save(out, quality=82)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'calibrate':
        calibrate()
    elif cmd == 'measure':
        p = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and sys.argv[3].endswith('.json') else PARAMS
        lay = layout_for(sys.argv[2], p)
        print(json.dumps(lay))
    elif cmd == 'sheet':
        sheet(sys.argv[2], sys.argv[3])
    elif cmd == 'openness':
        d = sys.argv[2]
        fs = sorted(f for f in os.listdir(d) if f.lower().endswith('.jpg'))
        for f, s in sorted(((f, openness(os.path.join(d, f))) for f in fs), key=lambda x: x[1])[:12]:
            print('%.3f %s edge %.2f' % (s, f, edge_of(os.path.join(d, f))))
    else:
        print(__doc__)
