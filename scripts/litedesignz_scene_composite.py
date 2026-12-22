#!/usr/bin/env python3
"""Put the REAL product design into a Higgsfield scene (LiteDesignz, 2026-12-22).

Why: an image model asked to draw a sign re-draws its lettering (wrong letters = a listing photo that misstates the product).
So the scene is generated with a blank placeholder board/card painted flat chroma-key blue, and this tool warps the exact
product file onto each blue area: perspective from the area's four corners, the scene's light and shadow carried over from
the blue's brightness, anything standing in front of the board kept (it is not blue), and a blue-spill clean-up at the edge.
The design's own proportions are never stretched: when the board's shape differs by more than 2 %, the design sits centred
on a mat of the board's shape (the mat colour is the design's own background).

  python3 -I scripts/litedesignz_scene_composite.py find  SCENE.png [--debug OUT.jpg]
  python3 -I scripts/litedesignz_scene_composite.py place SCENE.png OUT.png DESIGN.jpg [DESIGN2.jpg ...] [--order x|area]
        [--warm 0.03] [--min-area 0.002]
Boards are matched to the designs left to right (--order x, default) or largest first (--order area).
Exit 2 when the number of blue areas differs from the number of designs (nothing written) — look at the scene first.
"""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

T_CORE, T_SOFT0, T_SOFT1 = 0.18, 0.035, 0.16      # blueness thresholds: board core, soft-edge ramp start/end


def load(path):
    return Image.open(path).convert("RGB")


def blueness(a):
    return a[..., 2] - np.maximum(a[..., 0], a[..., 1])


def find_boards(img, min_frac=0.002):
    a = np.asarray(img, dtype=np.float32) / 255.0
    bl = blueness(a)
    core = (bl > T_CORE) & (a[..., 2] > 0.30)
    core = ndi.binary_opening(core, iterations=2)
    lab, n = ndi.label(core)
    H, W = core.shape
    boards = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(xs) < min_frac * H * W:
            continue
        s, d = xs + ys, xs - ys          # extreme points of x+y and x-y are the vertices of a convex quadrilateral
        quad = [(int(xs[s.argmin()]), int(ys[s.argmin()])), (int(xs[d.argmax()]), int(ys[d.argmax()])),
                (int(xs[s.argmax()]), int(ys[s.argmax()])), (int(xs[d.argmin()]), int(ys[d.argmin()]))]
        refined, how = refine_quad(lab == i, quad)
        hull_area = poly_area(refined)
        boards.append({"label": i, "quad": refined, "corners": how, "area": int(len(xs)), "fill": round(len(xs) / max(1.0, hull_area), 3),
                       "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], "aspect": round(quad_aspect(refined), 4)})
    return a, bl, lab, boards


def refine_quad(comp, quad0, iters=500, tol=1.5):
    """Corners from the four straight EDGES (RANSAC lines on the boundary, intersected), so a corner hidden behind a flower
    or an easel clamp is reconstructed instead of jumping to the nearest visible blue pixel. Falls back to quad0."""
    edge = comp & ~ndi.binary_erosion(comp, iterations=1)
    ys, xs = np.nonzero(edge)
    pts = np.stack([xs, ys], 1).astype(float)
    if len(pts) < 40:
        return quad0, "extremes"
    rng = np.random.default_rng(7)
    lines, left = [], pts
    for _ in range(4):
        if len(left) < 20:
            break
        best, best_in = None, None
        for _ in range(iters):
            p, q = left[rng.integers(len(left))], left[rng.integers(len(left))]
            d = q - p; L = np.hypot(*d)
            if L < 10:
                continue
            n = np.array([-d[1], d[0]]) / L
            inl = np.abs((left - p) @ n) < tol
            if best_in is None or inl.sum() > best_in.sum():
                best, best_in = (p, n), inl
        if best_in is None or best_in.sum() < 0.08 * len(pts) / 4 * 4 * 0.25:
            break
        P = left[best_in]; c = P.mean(0)
        _, _, vt = np.linalg.svd(P - c)          # total least squares on the inliers
        direction = vt[0]; normal = np.array([-direction[1], direction[0]])
        lines.append((c, direction, normal, len(P)))
        left = left[~best_in]
    if len(lines) != 4:
        return quad0, "extremes"
    horiz = [l for l in lines if abs(l[1][0]) >= abs(l[1][1])]
    vert = [l for l in lines if abs(l[1][0]) < abs(l[1][1])]
    if len(horiz) != 2 or len(vert) != 2:
        return quad0, "extremes"
    top, bottom = sorted(horiz, key=lambda l: l[0][1])
    lft, rgt = sorted(vert, key=lambda l: l[0][0])

    def meet(l1, l2):
        A = np.array([l1[2], l2[2]]); b = np.array([l1[2] @ l1[0], l2[2] @ l2[0]])
        return np.linalg.solve(A, b)
    try:
        q = [meet(top, lft), meet(top, rgt), meet(bottom, rgt), meet(bottom, lft)]
    except np.linalg.LinAlgError:
        return quad0, "extremes"
    h, w = comp.shape
    if any(not (-0.05 * w <= p[0] <= 1.05 * w and -0.05 * h <= p[1] <= 1.05 * h) for p in q):
        return quad0, "extremes"
    return [(round(float(p[0]), 1), round(float(p[1]), 1)) for p in q], "edges"


def poly_area(q):
    x = np.array([p[0] for p in q], float); y = np.array([p[1] for p in q], float)
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def quad_aspect(q):
    tl, tr, br, bl = [np.array(p, float) for p in q]
    w = (np.linalg.norm(tr - tl) + np.linalg.norm(br - bl)) / 2
    h = (np.linalg.norm(bl - tl) + np.linalg.norm(br - tr)) / 2
    return w / max(h, 1e-6)


def homography(src, dst):
    """3x3 H with dst ~ H @ src (four point pairs)."""
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, vt = np.linalg.svd(np.array(A, float))
    H = vt[-1].reshape(3, 3)
    return H / H[2, 2]


def expand(quad, px):
    c = np.mean(np.array(quad, float), axis=0)
    out = []
    for p in quad:
        v = np.array(p, float) - c
        out.append(tuple(np.array(p, float) + v / max(np.linalg.norm(v), 1e-6) * px))
    return out


def matted(design, board_aspect, tol=0.02):
    """The design unchanged when the board has its shape (within tol); else centred on a mat of the board's shape."""
    w, h = design.size
    da = w / h
    if abs(board_aspect - da) / da <= tol:
        return design, False
    px = np.asarray(design, dtype=np.float32)
    corners = np.concatenate([px[:8, :8].reshape(-1, 3), px[:8, -8:].reshape(-1, 3), px[-8:, :8].reshape(-1, 3), px[-8:, -8:].reshape(-1, 3)])
    mat = tuple(int(v) for v in np.median(corners, axis=0))
    if board_aspect > da:   # board wider than the design
        W, H = int(round(h * board_aspect)), h
    else:
        W, H = w, int(round(w / board_aspect))
    canvas = Image.new("RGB", (W, H), mat)
    canvas.paste(design, ((W - w) // 2, (H - h) // 2))
    return canvas, True


def place(scene, designs, order="x", warm=0.03, min_frac=0.002):
    a, bl, lab, boards = find_boards(scene, min_frac)
    if len(boards) != len(designs):
        return None, boards
    boards.sort(key=(lambda b: b["bbox"][0]) if order == "x" else (lambda b: -b["area"]))
    out = a.copy()
    H, W = bl.shape
    for b, dpath in zip(boards, designs):
        design, was_matted = matted(load(dpath), b["aspect"])
        b["design"], b["matted"] = dpath, was_matted
        dw, dh = design.size
        quad = expand(b["quad"], 2.0)
        Hm = homography([(0, 0), (dw, 0), (dw, dh), (0, dh)], quad)
        Hi = np.linalg.inv(Hm); Hi = Hi / Hi[2, 2]
        warped = design.transform((W, H), Image.PERSPECTIVE, tuple(Hi.flatten()[:8]), resample=Image.BICUBIC)
        cover = Image.new("L", design.size, 255).transform((W, H), Image.PERSPECTIVE, tuple(Hi.flatten()[:8]), resample=Image.BILINEAR)
        wa = np.asarray(warped, dtype=np.float32) / 255.0
        ca = np.asarray(cover, dtype=np.float32) / 255.0
        comp = lab == b["label"]
        near = ndi.binary_dilation(comp, iterations=8)
        # light and shadow: the blue's brightness relative to the board's median, smoothed (normalised convolution)
        blue = a[..., 2]
        med = float(np.median(blue[comp]))
        sh = np.where(comp, blue / max(med, 1e-3), 0.0)
        num = ndi.gaussian_filter(sh, 6); den = ndi.gaussian_filter(comp.astype(np.float32), 6)
        shade = np.clip(np.where(den > 1e-3, num / np.maximum(den, 1e-3), 1.0), 0.72, 1.12)
        tint = np.array([1.0, 1.0 - warm * 0.35, 1.0 - warm], np.float32)       # sunlit scenes are warm
        prod = np.clip(wa * shade[..., None] * tint, 0, 1)
        # alpha: soft ramp on blueness near this board only (occluders in front are not blue -> stay)
        alpha = np.clip((bl - T_SOFT0) / (T_SOFT1 - T_SOFT0), 0, 1) * near * ca
        # the board's own edge (its thickness, drawn in shadowed blue just outside its face) becomes a foam-board edge:
        # cream, shaded by how bright that blue was; then a plain despill for the faint blue spill on nearby things
        edge_px = near & (ca < 0.5) & (bl > 0.10)
        rel = np.clip(blue[edge_px] / max(med, 1e-3) * 0.92, 0.35, 1.0)
        out[edge_px] = np.array([0.93, 0.905, 0.865], np.float32)[None, :] * rel[:, None]
        ring = near & (bl > 0) & ~edge_px
        sp = out[ring]
        sp[:, 2] = np.minimum(sp[:, 2], np.maximum(sp[:, 0], sp[:, 1]))
        out[ring] = sp
        out = out * (1 - alpha[..., None]) + prod * alpha[..., None]
    img = Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8))
    return img, boards


def debug_view(scene, boards, path):
    from PIL import ImageDraw
    im = scene.copy(); dr = ImageDraw.Draw(im)
    for b in boards:
        q = b["quad"]
        dr.line(q + [q[0]], fill=(255, 0, 0), width=max(3, im.width // 600))
        for p in q:
            r = max(6, im.width // 300); dr.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=(255, 255, 0), width=3)
    im.thumbnail((1600, 1600)); im.save(path, quality=88)


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 1
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
    if argv[0] == "find":
        sc = load(argv[1]); _, _, _, boards = find_boards(sc, float(opt("--min-area", 0.002)))
        print(json.dumps({"size": sc.size, "boards": boards}, indent=1))
        if opt("--debug"):
            debug_view(sc, boards, opt("--debug"))
        return 0
    if argv[0] == "place":
        flags = {"--order", "--warm", "--min-area"}
        pos = [x for i, x in enumerate(argv[1:], 1) if x not in flags and argv[i - 1] not in flags]
        scene_p, out_p, designs = pos[0], pos[1], pos[2:]
        img, boards = place(load(scene_p), designs, opt("--order", "x"), float(opt("--warm", 0.03)), float(opt("--min-area", 0.002)))
        if img is None:
            print(json.dumps({"error": "found %d blue areas for %d designs — nothing written" % (len(boards), len(designs)), "boards": boards}, indent=1))
            return 2
        img.save(out_p)
        print(json.dumps({"out": out_p, "boards": boards}, indent=1))
        return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
