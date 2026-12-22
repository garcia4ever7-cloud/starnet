#!/usr/bin/env python3
"""gom_sample_cut.py - a short SAMPLE of a finished slideshow, for the owner and listing previews (v8 themes, 2026-12-22).

  python3 -I gom_sample_cut.py FULL.mp4 OUT.mp4 [--photos 3] [--preset medium]

Reads FULL.report.json (gom_build) and joins, with 1 s crossfades: the intro + title card, the first opening text card,
the first N photo scenes, and the closing card + outro to black. The music is the video's own, from the start, faded
out over the last 3 s. A sample is never a customer video (customers always get the full build; the song is never cut
for them). Never overwrites OUT.
"""
import argparse, json, os, subprocess, sys

XF = 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('full'); ap.add_argument('out')
    ap.add_argument('--photos', type=int, default=3)
    ap.add_argument('--preset', default='medium')
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit('REFUSED: %s exists (never overwritten)' % a.out)
    rep = json.load(open(os.path.splitext(a.full)[0] + '.report.json', encoding='utf-8'))
    B = rep['backgrounds']
    T = rep['lengths']['planned_total_s']
    parts = []
    intro = B[0]
    first = B[1] if len(B) > 1 else None
    if first and first['type'] == 'garden-text':                 # opening card right after the intro
        parts.append((0.0, first['end_s']))
    else:
        parts.append((0.0, intro['end_s']))
    photo_scenes = [b for b in B if b['type'] == 'photo'][:a.photos]
    for b in photo_scenes:
        parts.append((b['start_s'], b['end_s']))
    last = B[-1]
    tail_start = last['start_s']
    if len(B) > 2 and B[-2]['type'] == 'garden-text' and B[-2]['start_s'] > parts[-1][1]:
        tail_start = B[-2]['start_s']                            # closing card, then the outro
    parts.append((max(tail_start, T - 22.0), T))
    # drop overlaps (a part must start after the previous one ends)
    clean = [parts[0]]
    for s, e in parts[1:]:
        if s >= clean[-1][1] - 0.01:
            clean.append((s, e))
    parts = clean
    durs = [e - s for s, e in parts]
    total = sum(durs) - XF * (len(parts) - 1)
    fc, prev, off = [], '[v0]', 0.0
    for k, (s, e) in enumerate(parts):
        fc.append('[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS[v%d]' % (s, e, k))
    for k in range(1, len(parts)):
        off += durs[k - 1] - XF
        lab = '[x%d]' % k
        fc.append('%s[v%d]xfade=transition=fade:duration=%.3f:offset=%.3f%s' % (prev, k, XF, off, lab))
        prev = lab
    fc.append('[0:a]atrim=0:%.3f,asetpts=N/SR/TB,afade=t=out:st=%.3f:d=3[a]' % (total, total - 3))
    tmp = a.out + '.part.mp4'
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', a.full, '-filter_complex', ';'.join(fc),
           '-map', prev, '-map', '[a]', '-c:v', 'libx264', '-preset', a.preset, '-crf', '19', '-pix_fmt', 'yuv420p',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp]
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit('ffmpeg failed (%d)' % r.returncode)
    os.replace(tmp, a.out)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1',
                              a.out], capture_output=True, text=True).stdout)
    print(json.dumps({'sample': a.out, 'from': a.full, 'theme': (rep.get('theme') or {}).get('theme', 'memorial'),
                      'parts_s': [[round(s, 2), round(e, 2)] for s, e in parts], 'seconds': round(d, 2)}))


if __name__ == '__main__':
    main()
