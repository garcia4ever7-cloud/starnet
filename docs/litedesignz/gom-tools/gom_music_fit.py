#!/usr/bin/env python3
"""Garden of Memories song, fitted to a video's length (owner's choice 2026-12-11: gom-music-nostalgic-long.mp3).

  python3 gom_music_fit.py OUT.mp3 --order PHOTOS_DIR [--text FILE] [--theme NAME]   # every order: fit to its planned length
  python3 gom_music_fit.py OUT.mp3 [--length SECONDS] [--list]

EVERY slideshow order gets this song automatically: no "pick the song" step, no asking. The song is "Nostalgic violin
and piano" (Icsilviu, Pixabay) built only from its slow, mellow parts. Full version = 7:19.5, sample for sample the
owner-approved Download/gom-music-nostalgic-long.mp3:
  theme with the piano opening (0:00-1:14.6) -> mellow A-minor passage (3:17-3:59) -> theme again -> mellow passage
  flowing through the composer's own key change into the gentle B-minor build (to 4:53.37) -> quiet B-minor passage
  (from 5:24.78) -> fuller D-major phrase -> the original's real ending (to 7:59.1).

Fitting rule (owner): every version keeps the piano opening and the real ending. Shorter videos drop or trim the
middle at the same natural joins as the short version (theme/mellow joins in the music's own breaths; the build
leaves on an even bar line, 2.856 s bars, straight onto the quiet passage's 5:24.78 downbeat). Never a mid-phrase cut,
never an early fade-out. Shortest = 5:01.4 (covers the 5:00 minimum). A video a little past 7:19.5 gets the song
extended by repeating part of the quiet B-minor passage at its own downbeats (+11.4 to +40.0 s, up to 7:59.5);
only beyond that the tool refuses (exit 5): ask the owner.

gom_build.py makes the video as long as the song (min 5:00), so the song starts with the first scene and its real
ending lands as the video fades out. --order works out the length the photos and text need (gom_build.py's own
plan, no music) and picks the SHORTEST version that still covers it (a song shorter than the video would loop).
Each version is levelled to -16 LUFS (gain rounded to 0.1 dB). Never overwrites OUT.
Themes (v8, 2026-12-22): pass the order's --theme (memorial default) - the five packs have 59 backgrounds and their own
fonts, so the planned length comes from that theme's plan. The song is the same for every theme (owner).
Source + licence: music/src/ (Pixabay Content License, no Content ID; never share or commit the bare track).
The earlier three-song theme (test5/test2) lives on in gom_music_fit.py.bak-20261211-nostalgic.
"""
import argparse, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
NOS = os.path.join(HERE, 'music', 'src', 'icsilviu-nostalgic-violin-and-piano-367923.mp3')
BAR, G0 = 2.856, 241.96            # B-minor half: bar length and first downbeat (4:01.96)
Q_IN = 324.78                      # quiet passage downbeat (5:24.78)
END = 479.1                        # original's real ending
T = (0.0, 74.6)                    # theme with the piano opening, cut inside its 1:13 breath
C = (197.0, 239.6)                 # mellow A-minor passage: enters in its pause before 3:17.93, ends in the 3:59 breath
C_START, B_START = 197.0, 239.0    # B = starts in the 3:59 breath, straight into the composer's key change at 4:00
EXITS = [2, 4, 6, 8, 10, 12, 14, 16, 18]   # build leaves on even bars (all score 1.14-1.20 against the 5:24.78 entry)
# quiet-passage repeats for videos past 7:19.5: (play to downbeat, jump back to downbeat), bar-aligned, same chords
REPEATS = [(356.20, 344.78), (344.78, 327.64), (370.48, 347.63), (356.20, 327.64), (364.77, 324.78)]
XF_BREATH, XF_QUIET, XF_LOOP = 1.0, 1.5, 0.5


def exit_t(k):
    return round(G0 + BAR * k, 2)


def versions():
    """-> list of (name, pieces [(start, end)], crossfades [s])."""
    v = []
    for k in EXITS:
        e = exit_t(k)
        v.append(('full-b%d' % k, [T, C, T, (C_START, e + 1.5), (Q_IN, END)], [XF_BREATH] * 3 + [XF_QUIET]))
        v.append(('one-mellow-b%d' % k, [T, C, T, (B_START, e + 1.5), (Q_IN, END)], [XF_BREATH] * 3 + [XF_QUIET]))
        v.append(('theme-twice-b%d' % k, [T, T, (B_START, e + 1.5), (Q_IN, END)], [XF_BREATH] * 2 + [XF_QUIET]))
        v.append(('short-b%d' % k, [T, (C_START, e + 1.5), (Q_IN, END)], [XF_BREATH, XF_QUIET]))
    e = exit_t(18)
    for to, back in REPEATS:
        v.append(('extended+%.1f' % (to - back),
                  [T, C, T, (C_START, e + 1.5), (Q_IN, to + XF_LOOP), (back, END)],
                  [XF_BREATH] * 3 + [XF_QUIET, XF_LOOP]))
    return v


def length(pieces, xf):
    return sum(b - a for a, b in pieces) - sum(xf)


def graph(pieces, xf, gain):
    F = 'aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo'
    g = ['[0:a]%s,volume=%gdB,asplit=%d%s' % (F, gain, len(pieces), ''.join('[s%d]' % i for i in range(len(pieces))))]
    for i, (a, b) in enumerate(pieces):
        g.append('[s%d]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS[p%d]' % (i, a, b, i))
    cur = 'p0'
    for i, d in enumerate(xf):
        g.append('[%s][p%d]acrossfade=d=%.1f:c1=qsin:c2=qsin[j%d]' % (cur, i + 1, d, i))
        cur = 'j%d' % i
    g.append('[%s]afade=t=out:st=%.3f:d=4,alimiter=limit=0.89:level=false[out]' % (cur, length(pieces, xf) - 4))
    return ';\n'.join(g)


def render(pieces, xf, gain, out, title):
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', NOS, '-filter_complex', graph(pieces, xf, gain),
                    '-map', '[out]', '-c:a', 'libmp3lame', '-b:a', '192k', '-metadata', 'title=' + title, out], check=True)


def lufs(path):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr.split('Summary:')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', err).group(1))


def order_length(photos_dir, text, theme='memorial'):
    """Length gom_build.py plans for this order without music (photos at 5-14 s, cards' reading time, min 5:00)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('gom_build', os.path.join(HERE, 'gom_build.py'))
    gb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gb)
    gb.set_theme(theme)                    # v8: that theme's background count and card font decide the plan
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
    ap.add_argument('--length', type=float, help='wanted length in seconds (default: the full 7:19.5 song)')
    ap.add_argument('--order', metavar='PHOTOS_DIR', help="fit to this order's planned video length")
    ap.add_argument('--text', metavar='FILE', help="the order's text.txt (with --order)")
    ap.add_argument('--list', action='store_true', help='show the versions and exit')
    ap.add_argument('--theme', default='memorial', help="the order's theme (with --order; default memorial)")
    a = ap.parse_args()
    vs = sorted(((n, p, x, length(p, x)) for n, p, x in versions()), key=lambda v: v[3])
    usable = [v for v in vs if v[3] >= 300.0]                 # every version must cover the 5:00 minimum
    full = [v for v in vs if v[0] == 'full-b18'][0]
    normal = [v for v in usable if not v[0].startswith('extended')]
    extended = [v for v in usable if v[0].startswith('extended')]
    if a.list or not a.out:
        for n, p, x, L in usable:
            print('%-16s %s (%.1f s)%s' % (n, mmss(L), L, '  <- the full song' if n == 'full-b18' else ''))
        return 0 if a.list else 2
    if os.path.exists(a.out):
        print('refusing to overwrite %s' % a.out, file=sys.stderr)
        return 3
    if not os.path.isfile(NOS):
        print('missing source %s' % NOS, file=sys.stderr)
        return 4
    if a.order:
        need, n, c = order_length(a.order, a.text, a.theme)
        print('order (theme %s): %d photos, %d text cards -> planned video %s (%.3f s)' % (a.theme, n, c, mmss(need), need))
    else:
        need = a.length if a.length is not None else full[3]
    if need <= full[3] + 0.05:
        pick = min((v for v in normal if v[3] >= need - 0.05), key=lambda v: (v[3], len(v[1])))
    else:
        fit = [v for v in extended if v[3] >= need - 0.05]
        if not fit:
            print('refused: needs %s but the longest version is %s; ask the owner (never loop the song)'
                  % (mmss(need), mmss(extended[-1][3])), file=sys.stderr)
            return 5
        pick = min(fit, key=lambda v: v[3])
    name, pieces, xf, L = pick
    with tempfile.TemporaryDirectory() as tmp:
        probe = os.path.join(tmp, 'probe.mp3')
        render(pieces, xf, 0.0, probe, 'probe')
        gain = round(-16.0 - lufs(probe), 1)
    render(pieces, xf, gain, a.out, 'Garden of Memories song (Nostalgic violin and piano, %s)' % name)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                              'default=nw=1:nk=1', a.out], capture_output=True, text=True).stdout)
    print('%s  %s  planned %s  measured %s (%.3f s)  gain %+.1f dB' % (a.out, name, mmss(L), mmss(d), d, gain))
    return 0


if __name__ == '__main__':
    sys.exit(main())
