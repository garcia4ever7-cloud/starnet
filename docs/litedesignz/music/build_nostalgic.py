#!/usr/bin/env python3
"""Nostalgic violin and piano - long and short versions built only from its slow, mellow parts (2026-12-11 option).
usage: build_nostalgic.py long|short OUT.mp3 [--gain DB]
Pieces (original times, s) and joins:
  T  = 0.0-73.6     A-minor theme, piano opening (owner's favourite part)
  C  = 197.0-239.1  mellow A-minor passage (enters in the pause before its 3:17.93 downbeat; ends in the 3:59 breath)
  CB = 197.0-e      C continuing through the composer's own key change at 4:00 into the gentle B-minor build
  Q  = 324.78-479.1 quiet B-minor passage from its downbeat, the fuller D-major phrase, then the original ending
long : T -> C -> T -> CB(e=293.37) -> Q      short: T -> CB(e=281.94) -> Q
Breath joins: 1.0 s equal-power crossfades inside the music's own pauses. Build -> quiet: 1.5 s equal-power
crossfade starting on both downbeats together (same 2.856 s bar, same B-minor/D-major chords).
"""
import subprocess, sys
SRC = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else \
    '/data/data/com.termux/files/home/.local/share/StarNet/workspaces/webdesigner/slideshow/music/src/icsilviu-nostalgic-violin-and-piano-367923.mp3'
mode, out = sys.argv[1], sys.argv[2]
gain = float(sys.argv[sys.argv.index('--gain') + 1]) if '--gain' in sys.argv else 0.0
T_END, C0 = 74.6, 197.0
pieces = {'long':  [(0.0, T_END), (C0, 239.6), (0.0, T_END), (C0, 293.37 + 1.5), (324.78, 479.1)],
          'short': [(0.0, T_END), (C0, 281.94 + 1.5), (324.78, 479.1)]}[mode]
xf = {'long': [1.0, 1.0, 1.0, 1.5], 'short': [1.0, 1.5]}[mode]
F = 'aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo'
g = ['[0:a]%s,volume=%gdB,asplit=%d%s' % (F, gain, len(pieces), ''.join('[s%d]' % i for i in range(len(pieces))))]
for i, (a, b) in enumerate(pieces):
    g.append('[s%d]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS[p%d]' % (i, a, b, i))
cur = 'p0'
for i, d in enumerate(xf):
    nxt = 'j%d' % i
    g.append('[%s][p%d]acrossfade=d=%.1f:c1=qsin:c2=qsin[%s]' % (cur, i + 1, d, nxt))
    cur = nxt
total = sum(b - a for a, b in pieces) - sum(xf)
g.append('[%s]afade=t=out:st=%.3f:d=4,alimiter=limit=0.89:level=false[out]' % (cur, total - 4))
subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-i', SRC, '-filter_complex', ';\n'.join(g), '-map', '[out]',
                '-c:a', 'libmp3lame', '-b:a', '192k', '-metadata',
                'title=Nostalgic violin and piano (%s version, Garden of Memories option)' % mode, out], check=True)
print(mode, 'planned %.1f s' % total)
