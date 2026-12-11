#!/data/data/com.termux/files/usr/bin/bash
# GoM music test 5 (2026-12-11, owner: "better"; now the main theme): test2 with only the first join changed - opening plays to its phrase end (41.91 s), last phrase eased down 3.5 dB to match Emotional, 2.5 s equal-power crossfade landing on Emotional phrase-2 downbeat (14.027 s).
# Layout: A open (0:00-0:40.5) -> B (same as test1, one in-key repeat) -> N1 (N 0:00-1:13.6) -> M (N 3:04.0-3:59.1)
#         -> N1 again -> M first 24 s with fade-out. All N pieces A minor; joins sit in measured breaths.
# Test only - not in any slideshow.
set -euo pipefail
D=/storage/emulated/0/Download
A="$D/universfield-cinematic-emotional-piano-amp-violin-179450.mp3"
B="$D/universfield-emotional-piano-and-violin-217440.mp3"
N="$D/icsilviu-nostalgic-violin-and-piano-367923.mp3"
OUT="$D/gom-music-test5.mp3"
[ -e "$OUT" ] && { echo "refusing to overwrite $OUT"; exit 3; }
F="aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo"
ffmpeg -hide_banner -v error -i "$A" -i "$B" -i "$N" -filter_complex "
[0:a]$F,volume=8.5dB,atrim=0:41.910,asetpts=PTS-STARTPTS,volume='if(lt(t,32),1,if(lt(t,39.41),pow(10,-3.5*(t-32)/7.41/20),pow(10,-3.5/20)))':eval=frame[A];
[1:a]$F,volume=-1.8dB,asplit=2[b0][b1];
[b0]atrim=11.527:87.600,asetpts=PTS-STARTPTS[b1s];
[b1]atrim=46.157:117.6,asetpts=PTS-STARTPTS[b2s];
[b1s][b2s]acrossfade=d=0.3:c1=qsin:c2=qsin[B];
[2:a]$F,asplit=4[n0][n1][n2][n3];
[n0]volume=-3.8dB,atrim=0:73.6,asetpts=PTS-STARTPTS[N1];
[n1]volume=-3.3dB,atrim=184.0:239.1,asetpts=PTS-STARTPTS[M];
[n2]volume=-3.8dB,atrim=0:73.6,asetpts=PTS-STARTPTS[N1b];
[n3]volume=-3.8dB,atrim=184.0:208.1,asetpts=PTS-STARTPTS,afade=t=out:st=14:d=10.1[Mend];
[A][B]acrossfade=d=2.5:c1=qsin:c2=qsin[x1];
[x1][N1]acrossfade=d=3.5:c1=tri:c2=qsin[x2];
[x2][M]acrossfade=d=1.5:c1=tri:c2=qsin[x3];
[x3][N1b]acrossfade=d=1.0:c1=tri:c2=tri[x4];
[x4][Mend]acrossfade=d=1.5:c1=tri:c2=qsin,alimiter=limit=0.89:level=false[out]" \
 -map "[out]" -c:a libmp3lame -b:a 192k -metadata title="Garden of Memories music test 5" "$OUT"
echo "duration: $(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$OUT")"
