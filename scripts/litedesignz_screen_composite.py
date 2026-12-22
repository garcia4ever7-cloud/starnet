#!/usr/bin/env python3
"""Put REAL slideshow frames onto the chroma screens of a mockup scene (blue OR green) - LiteDesignz, 2026-12-22.

  python3 -I scripts/litedesignz_screen_composite.py SCENE OUT FRAME [FRAME ...] [--order x|y] [--key auto|blue|green]

One FRAME per screen, matched left to right (--order x). Each frame is fitted to its own screen's shape so nothing is ever
stretched: a landscape screen letterboxes it (black bars, as a video plays); a portrait screen (tablet/phone held upright)
shows the frame filling the screen around 62% across, where the slideshow's photos and words sit. Green screens are turned into the tested blue key
(channels swapped only inside the screen areas, so green leaves stay green); then litedesignz_scene_composite.place()
warps each frame onto its screen (four-corner perspective, the screen's light carried over). Exit 2 = the number of
screens found differs from the number of frames (nothing written).
"""
import json, math, os, sys, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import litedesignz_scene_composite as S  # noqa: E402


def to_blue_key(img, key='auto'):
    a = np.asarray(img, dtype=np.float32) / 255.0
    green = a[..., 1] - np.maximum(a[..., 0], a[..., 2])
    blue = a[..., 2] - np.maximum(a[..., 0], a[..., 1])
    H, W = green.shape
    g_core = (green > 0.30) & (a[..., 1] > 0.45)
    b_core = (blue > S.T_CORE) & (a[..., 2] > 0.30)
    if key == 'auto':
        key = 'green' if g_core.sum() > b_core.sum() else 'blue'
    if key == 'blue':
        return img, 'blue'
    lab, n = ndi.label(ndi.binary_opening(g_core, iterations=2))
    keep = np.zeros_like(g_core)
    for i in range(1, n + 1):
        comp = lab == i
        if comp.sum() >= 0.002 * H * W:
            keep |= comp
    mask = ndi.binary_dilation(keep, iterations=8) & (green > 0.0)
    out = a.copy()
    out[..., 1][mask], out[..., 2][mask] = a[..., 2][mask], a[..., 1][mask]
    return Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)), 'green'


def side(p, q):
    return math.hypot(q[0] - p[0], q[1] - p[1])


def fill(frame, aspect, cx=0.62, width=1440):
    """portrait screens: crop the frame to the screen's aspect around cx (no stretch, no black bars)."""
    ch = frame.height
    cw = min(frame.width, round(ch * aspect))
    x0 = int(min(max(0, cx * frame.width - cw / 2), frame.width - cw))
    return frame.crop((x0, 0, x0 + cw, ch)).resize((width, max(2, round(width / aspect))), Image.LANCZOS)


def letterbox(frame, aspect, width=1920):
    """frame fitted inside a canvas of the screen's aspect (w/h), black bars like a video player."""
    cw = width
    ch = max(2, round(width / aspect))
    can = Image.new('RGB', (cw, ch), (10, 10, 12))
    s = min(cw / frame.width, ch / frame.height)
    f = frame.resize((max(1, round(frame.width * s)), max(1, round(frame.height * s))), Image.LANCZOS)
    can.paste(f, ((cw - f.width) // 2, (ch - f.height) // 2))
    return can


def composite(scene_p, frames, order='x', key='auto'):
    """-> (PIL image, info) with each frame on its screen; raises ValueError when screens != frames."""
    scene, key = to_blue_key(S.load(scene_p), key)
    _, _, _, boards = S.find_boards(scene)
    boards.sort(key=lambda b: b['bbox'][0] if order == 'x' else b['bbox'][1])
    if len(boards) != len(frames):
        raise ValueError('found %d screens for %d frames' % (len(boards), len(frames)))
    with tempfile.TemporaryDirectory() as tmp:
        designs = []
        for k, (b, fp) in enumerate(zip(boards, frames)):
            q = b['quad']
            w = (side(q[0], q[1]) + side(q[3], q[2])) / 2
            h = (side(q[0], q[3]) + side(q[1], q[2])) / 2
            fr = fp if isinstance(fp, Image.Image) else Image.open(fp).convert('RGB')
            asp = w / max(h, 1)
            d = os.path.join(tmp, 'design-%d.png' % k)
            (fill(fr, asp) if asp < 1.0 else letterbox(fr, asp)).save(d)
            designs.append(d)
        sp = os.path.join(tmp, 'scene-blue.png')
        scene.save(sp)
        img, bds = S.place(S.load(sp), designs, order, 0.0, 0.002)
    if img is None:
        raise ValueError('compositor refused')
    return img, {'key': key, 'screens': [{'bbox': b['bbox'], 'corners': b['corners']} for b in boards]}


def main(argv):
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
    flags = {'--order', '--key'}
    pos = [x for i, x in enumerate(argv) if x not in flags and (i == 0 or argv[i - 1] not in flags)]
    if len(pos) < 3:
        print(__doc__); return 1
    scene_p, out_p, frames = pos[0], pos[1], pos[2:]
    if os.path.exists(out_p):
        print('REFUSED: %s exists (never overwritten)' % out_p); return 3
    scene, key = to_blue_key(S.load(scene_p), opt('--key', 'auto'))
    _, _, _, boards = S.find_boards(scene)
    order = opt('--order', 'x')
    boards.sort(key=lambda b: b['bbox'][0] if order == 'x' else b['bbox'][1])
    if len(boards) != len(frames):
        print(json.dumps({'error': 'found %d screens for %d frames - nothing written' % (len(boards), len(frames)),
                          'key': key, 'screens': [b['bbox'] for b in boards]}, indent=1))
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        designs = []
        for k, (b, fp) in enumerate(zip(boards, frames)):
            q = b['quad']                                       # tl, tr, br, bl
            w = (side(q[0], q[1]) + side(q[3], q[2])) / 2
            h = (side(q[0], q[3]) + side(q[1], q[2])) / 2
            d = os.path.join(tmp, 'design-%d.png' % k)
            fr, asp = Image.open(fp).convert('RGB'), w / max(h, 1)
            (fill(fr, asp) if asp < 1.0 else letterbox(fr, asp)).save(d)
            designs.append(d)
        sp = os.path.join(tmp, 'scene-blue.png')
        scene.save(sp)
        img, bds = S.place(S.load(sp), designs, order, 0.0, 0.002)
        if img is None:
            print(json.dumps({'error': 'compositor refused', 'boards': bds}, indent=1)); return 2
        img.save(out_p)
    print(json.dumps({'out': out_p, 'key': key, 'screens': [{'bbox': b['bbox'], 'corners': b['corners']} for b in boards]}))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
