#!/data/data/com.termux/files/usr/bin/bash
# GoM music test 1 (2026-12-11). Order A -> B -> N (keys: C minor -> E minor/ends E major -> A minor).
# Each source gain-matched to ~-16 LUFS; A and B lengthened by one in-key repeat at measured matching points.
# Test only - not in any slideshow.
set -euo pipefail
D=/storage/emulated/0/Download
A="$D/universfield-cinematic-emotional-piano-amp-violin-179450.mp3"   # C minor, -24.1 LUFS
B="$D/universfield-emotional-piano-and-violin-217440.mp3"             # E minor -> E major, -14.2 LUFS
N="$D/icsilviu-nostalgic-violin-and-piano-367923.mp3"                 # A minor (0:00-1:13), -12.2 LUFS
OUT="$D/gom-music-test1.mp3"
F="aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo"
ffmpeg -hide_banner -v error -y -i "$A" -i "$B" -i "$N" -filter_complex "
[0:a]$F,volume=7.9dB,asplit=2[a0][a1];
[a0]atrim=0:97.750,asetpts=PTS-STARTPTS[a1s];
[a1]atrim=26.713:123.0,asetpts=PTS-STARTPTS[a2s];
[a1s][a2s]acrossfade=d=0.3:c1=qsin:c2=qsin[A];
[1:a]$F,volume=-1.8dB,asplit=2[b0][b1];
[b0]atrim=0:87.600,asetpts=PTS-STARTPTS[b1s];
[b1]atrim=46.157:117.6,asetpts=PTS-STARTPTS[b2s];
[b1s][b2s]acrossfade=d=0.3:c1=qsin:c2=qsin[B];
[2:a]$F,volume=-3.8dB,atrim=0:73,asetpts=PTS-STARTPTS,afade=t=out:st=64:d=9[N];
[A][B]acrossfade=d=1.2:c1=tri:c2=tri[AB];
[AB][N]acrossfade=d=3.5:c1=tri:c2=qsin,alimiter=limit=0.89:level=false[out]" \
 -map "[out]" -c:a libmp3lame -b:a 192k -metadata title="Garden of Memories music test 1" "$OUT"
echo "duration: $(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$OUT")"
