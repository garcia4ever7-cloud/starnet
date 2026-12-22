#!/usr/bin/env python3
"""theme_setup.py - turn a downloaded pack (themes/<t>/src/*.jpg, the Drive names) into a gom_build theme folder (v8).

  python3 -I theme_setup.py THEME            # -> themes/<t>/bgs/00..NN.jpg, bgs/SOURCES.json, bgs/LAYOUT.json (first guess),
                                             #    themes/<t>/layout-sheet.jpg (check every edge by eye, then fix LAYOUT.json)
00 = the intro: the most open right half (title zone) among backgrounds whose edge is <= 0.45; 01..NN keep the Drive order.
Copies files (no links). SOURCES.json holds Drive ids - PRIVATE, never commit (the backgrounds are the paid product).
"""
import hashlib, json, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme_layout as tl

HERE = os.path.dirname(os.path.abspath(__file__))


def main(t):
    base = os.path.join(HERE, 'themes', t)
    src = os.path.join(base, 'src')
    meta = json.load(open(os.path.join(base, 'SOURCES.src.json')))
    files = [r['file'] for r in meta['files']]
    assert all(os.path.isfile(os.path.join(src, f)) for f in files)
    edges = {f: tl.edge_of(os.path.join(src, f)) for f in files}
    opn = {f: tl.openness(os.path.join(src, f)) for f in files}
    cands = sorted((f for f in files if edges[f] <= 0.45), key=lambda f: opn[f]) or sorted(files, key=lambda f: opn[f])
    intro = cands[0]
    order = [intro] + [f for f in files if f != intro]
    bgs = os.path.join(base, 'bgs')
    if os.path.isdir(bgs) and os.listdir(bgs):
        sys.exit('REFUSED: %s is not empty (never overwritten)' % bgs)
    os.makedirs(bgs, exist_ok=True)
    rows, lay = [], {}
    by_name = {r['file']: r for r in meta['files']}
    for k, f in enumerate(order):
        dst = os.path.join(bgs, '%02d.jpg' % k)
        shutil.copyfile(os.path.join(src, f), dst)
        h = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
        assert h == by_name[f]['sha256']
        rows.append({'file': '%02d.jpg' % k, 'source': f, 'drive_id': by_name[f]['drive_id'], 'sha256': h,
                     'size': by_name[f]['size'], 'intro': k == 0})
        lay['%02d' % k] = edges[f]
    json.dump({'about': 'LiteDesignz %s pack -> gom_build theme backgrounds (00 = intro = %s). PRIVATE: Drive ids; never commit.'
               % (t, intro), 'drive_folder_id': meta['drive_folder_id'], 'made': time.strftime('%Y-%m-%d %H:%M %Z'),
               'files': rows}, open(os.path.join(bgs, 'SOURCES.json'), 'w'), indent=1)
    json.dump({'about': ('building_right = right edge of the building/flower column on the left of each background, as a '
                         'fraction of frame width (first guess by theme_layout.py, then checked and corrected by eye on '
                         'layout-sheet.jpg, 2026-12-22). Photos keep their left edge at least gap_frac right of it. '
                         '00 is the intro (no photos).'),
               'gap_frac': 0.02, 'building_right': lay, 'checked_by_eye': False},
              open(os.path.join(bgs, 'LAYOUT.json'), 'w'), indent=1)
    tl.sheet(bgs, os.path.join(base, 'layout-sheet.jpg'), lay)
    print(t, 'intro', intro, 'openness %.3f' % opn[intro], 'edges min %.2f max %.2f' % (min(lay.values()), max(lay.values())))


if __name__ == '__main__':
    for t in sys.argv[1:]:
        main(t)
