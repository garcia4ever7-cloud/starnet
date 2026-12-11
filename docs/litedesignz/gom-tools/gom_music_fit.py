#!/usr/bin/env python3
"""Garden of Memories theme music, fitted to a video length (owner-chosen theme = gom-music-test2.mp3, 2026-12-11).

  python3 gom_music_fit.py OUT.mp3 --order PHOTOS_DIR [--text FILE]   # an order: fit to that video's planned length
  python3 gom_music_fit.py OUT.mp3 [--length SECONDS] [--list]

Full theme = 6:56.6, sample-for-sample test2: Cinematic opening (0:40.5) -> Emotional (2:39, one in-key repeat) ->
Nostalgic ending (3:42:
its first 1:13, its mellow 3:04-3:59 passage, the first 1:13 again, then 3:04-3:28 with the fade-out).

Owner's shortening rule (2026-12-11): shorter videos lose music ONLY before the Nostalgic ending, never inside it.
Trim the Emotional middle first, so it "drops" into the second transition sooner instead of being prolonged; only
when Emotional is at its shortest, shorten the Cinematic opening. Every Emotional cut sits on a measured in-key
matching point; a shorter opening ends exactly one or two 4-bar phrases (10.03 s) earlier with test2's same first join
(4 s fade, 1.5 s overlap, Emotional from its start); the fade-out at the end never changes.

gom_build.py makes the video as long as the song (min 5:00), so pass the fitted file with --music and the video
follows it. --order works out the length the order's photos and text need (gom_build.py's own plan, no music) and
picks the SHORTEST option that still covers it (a song shorter than the video would be looped). If the order needs
more than the full theme (6:56.6), it refuses (exit 5): ask the owner; never loop or stretch the theme. --length picks the option nearest the wanted length (ties -> shorter). Shortest option = 5:14.3.
Never overwrites OUT. Sources + licence: music/src/ (Pixabay Content License, no Content ID).
"""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'music', 'src')
CIN = os.path.join(SRC, 'universfield-cinematic-emotional-piano-amp-violin-179450.mp3')   # C minor, -24.1 LUFS
EMO = os.path.join(SRC, 'universfield-emotional-piano-and-violin-217440.mp3')             # E minor -> E major
NOS = os.path.join(SRC, 'icsilviu-nostalgic-violin-and-piano-367923.mp3')                 # A minor

# Opening (test2's first join): ends at 40.5 s with a 4 s fade; shorter openings end one/two 4-bar phrases earlier.
OPENINGS = {'open40': 40.5, 'open30': 30.47, 'open20': 20.44}
OPEN_FADE = 4.0
# Emotional: starts at 0 s, as in test2; segments are joined by 0.3 s crossfades centred on
# matched points (corr 0.97-0.985): 87.45<->46.31, 77.32<->56.75 (both directions).
EMOTIONAL = {
    'emo-full':   [(0.0, 87.600), (46.157, 117.6)],          # one 41 s repeat (test2's middle)
    'emo-rep20':  [(0.0, 77.470), (56.599, 117.6)],          # 20.6 s repeat instead
    'emo-plain':  [(0.0, 117.6)],                            # no repeat
    'emo-skip20': [(0.0, 56.900), (77.172, 117.6)],          # skips 56.75 -> 77.32
    'emo-skip41': [(0.0, 46.457), (87.300, 117.6)],          # skips 46.31 -> 87.45 (shortest middle)
}
# Preference order: Emotional trimmed first, opening only after Emotional is at its shortest.
LADDER = [('open40', 'emo-full'), ('open40', 'emo-rep20'), ('open40', 'emo-plain'), ('open40', 'emo-skip20'),
          ('open40', 'emo-skip41'), ('open30', 'emo-skip41'), ('open20', 'emo-skip41')]
# Nostalgic ending, fixed: (start, end, gain dB, fade-out (st, d) or None); joins sit in measured breaths.
NOSTALGIC = [(0.0, 73.6, -3.8, None), (184.0, 239.1, -3.3, None), (0.0, 73.6, -3.8, None), (184.0, 208.1, -3.8, (14, 10.1))]
NOS_XF = [(1.5, 'tri', 'qsin'), (1.0, 'tri', 'tri'), (1.5, 'tri', 'qsin')]
JOIN_AB, JOIN_BN, SEG_XF = 1.5, 3.5, 0.3


def length(op, emo):
    a = OPENINGS[op]
    b = sum(e - s for s, e in EMOTIONAL[emo]) - SEG_XF * (len(EMOTIONAL[emo]) - 1)
    n = sum(e - s for s, e, _, _ in NOSTALGIC) - sum(x[0] for x in NOS_XF)
    return a + b + n - JOIN_AB - JOIN_BN


def graph(op, emo):
    F = 'aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo'
    a_end = OPENINGS[op]
    g = ['[0:a]%s,volume=8.5dB,atrim=0:%.3f,asetpts=PTS-STARTPTS,afade=t=out:st=%.3f:d=%g[A]'
         % (F, a_end, a_end - OPEN_FADE, OPEN_FADE)]
    segs = EMOTIONAL[emo]
    g.append('[1:a]%s,volume=-1.8dB,asplit=%d%s' % (F, len(segs), ''.join('[b%d]' % i for i in range(len(segs))))
             if len(segs) > 1 else '[1:a]%s,volume=-1.8dB[b0]' % F)
    for i, (s, e) in enumerate(segs):
        g.append('[b%d]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS[bs%d]' % (i, s, e, i))
    cur = 'bs0'
    for i in range(1, len(segs)):
        g.append('[%s][bs%d]acrossfade=d=%.1f:c1=qsin:c2=qsin[bj%d]' % (cur, i, SEG_XF, i))
        cur = 'bj%d' % i
    g.append('[%s]anull[B]' % cur)
    g.append('[2:a]%s,asplit=%d%s' % (F, len(NOSTALGIC), ''.join('[n%d]' % i for i in range(len(NOSTALGIC)))))
    for i, (s, e, gain, fade) in enumerate(NOSTALGIC):
        fo = ',afade=t=out:st=%g:d=%g' % fade if fade else ''
        g.append('[n%d]volume=%gdB,atrim=%.3f:%.3f,asetpts=PTS-STARTPTS%s[N%d]' % (i, gain, s, e, fo, i))
    g.append('[A][B]acrossfade=d=%.1f:c1=tri:c2=tri[x0]' % JOIN_AB)
    g.append('[x0][N0]acrossfade=d=%.1f:c1=tri:c2=qsin[x1]' % JOIN_BN)
    for i, (d, c1, c2) in enumerate(NOS_XF):
        last = i == len(NOS_XF) - 1
        g.append('[x%d][N%d]acrossfade=d=%.1f:c1=%s:c2=%s%s[%s]' % (i + 1, i + 1, d, c1, c2,
                 ',alimiter=limit=0.89:level=false' if last else '', 'out' if last else 'x%d' % (i + 2)))
    return ';\n'.join(g)


def order_length(photos_dir, text):
    """Length gom_build.py plans for this order without music (photos at 5-14 s, cards' reading time, min 5:00)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('gom_build', os.path.join(HERE, 'gom_build.py'))
    gb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gb)
    photos, _ = gb.check_photos(photos_dir)
    secs = [c['seconds'] for c in gb.make_cards(gb.parse_text(text)[0])] if text else []
    P, G, G_text, G_plain, L, g, target = gb.plan(len(photos), 0.0, secs)
    fixed = gb.INTRO + gb.OUTRO - gb.NBG * gb.XFADE + sum(secs) + 2 * gb.XFADE * G_text
    return fixed + len(photos) * L + G_plain * g, len(photos), len(secs)


def mmss(s):
    return '%d:%04.1f' % (s // 60, s % 60)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out', nargs='?')
    ap.add_argument('--length', type=float, help='wanted length in seconds (default: full theme)')
    ap.add_argument('--list', action='store_true', help='show the options and exit')
    ap.add_argument('--order', metavar='PHOTOS_DIR', help="fit to this order's planned video length")
    ap.add_argument('--text', metavar='FILE', help="the order's text.txt (with --order)")
    a = ap.parse_args()
    opts = [(op, emo, length(op, emo)) for op, emo in LADDER]
    if a.list or not a.out:
        for op, emo, L in opts:
            print('%-7s %-11s %s (%.1f s)' % (op, emo, mmss(L), L))
        return 0 if a.list else 2
    if os.path.exists(a.out):
        print('refusing to overwrite %s' % a.out, file=sys.stderr)
        return 3
    for f in (CIN, EMO, NOS):
        if not os.path.isfile(f):
            print('missing source %s' % f, file=sys.stderr)
            return 4
    if a.order:
        need, n, c = order_length(a.order, a.text)
        fit = [o for o in opts if o[2] >= need - 0.05]
        print('order: %d photos, %d text cards -> planned video %s (%.3f s)' % (n, c, mmss(need), need))
        if not fit:
            print('refused: the order needs %s but the full theme is %s; ask the owner (never loop the theme)'
                  % (mmss(need), mmss(opts[0][2])), file=sys.stderr)
            return 5
        op, emo, L = min(fit, key=lambda o: o[2])
    elif a.length is None or a.length >= opts[0][2]:
        op, emo, L = opts[0]
        if a.length and a.length > L + 1:
            print('note: wanted %s is longer than the full theme %s; the theme is not extended (ask the owner)'
                  % (mmss(a.length), mmss(L)), file=sys.stderr)
    else:
        op, emo, L = min(opts, key=lambda o: (abs(o[2] - a.length), o[2]))
        if a.length < opts[-1][2] - 1:
            print('note: wanted %s is shorter than the shortest fit %s' % (mmss(a.length), mmss(opts[-1][2])),
                  file=sys.stderr)
    cmd = ['ffmpeg', '-hide_banner', '-v', 'error', '-i', CIN, '-i', EMO, '-i', NOS, '-filter_complex', graph(op, emo),
           '-map', '[out]', '-c:a', 'libmp3lame', '-b:a', '192k',
           '-metadata', 'title=Garden of Memories theme (%s, %s)' % (op, emo), a.out]
    subprocess.run(cmd, check=True)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                              'default=nw=1:nk=1', a.out], capture_output=True, text=True).stdout)
    print('%s  %s + %s  planned %s  measured %s (%.3f s)' % (a.out, op, emo, mmss(L), mmss(d), d))
    return 0


if __name__ == '__main__':
    sys.exit(main())
