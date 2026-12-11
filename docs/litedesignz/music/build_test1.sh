#!/data/data/com.termux/files/usr/bin/bash
# Joins 3 Pixabay tracks (owner-chosen, 2026-12-11) into one test MP3. Analysis/test only; not in any slideshow.
set -euo pipefail
DL=~/storage/downloads
find1() { ls -t "$DL"/*.mp3 2>/dev/null | grep -iE "$1" | head -1; }
A=$(find1 '179450|cinematic-emotional-piano')      # Universfield - Cinematic Emotional Piano & Violin (2:04)
B=$(find1 '217440|emotional-piano-and-violin')     # Universfield - Emotional Piano and Violin (1:58)
C=$(find1 '367923|nostalgic-violin-and-piano')     # Icsilviu - Nostalgic violin and piano (use 0:00-1:13)
for v in A B C; do [ -n "${!v}" ] || { echo "missing track $v"; exit 2; }; echo "$v: ${!v}"; done
# guard: A and B patterns could match the same file
[ "$A" != "$B" ] || { echo "A and B matched the same file"; exit 2; }
OUT=$DL/gom-music-test1.mp3
XF=${XF:-5}
ffmpeg -hide_banner -v error -y -i "$A" -i "$B" -i "$C" -filter_complex "
[0:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-18:TP=-1.5:LRA=11[a];
[1:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-18:TP=-1.5:LRA=11[b];
[2:a]atrim=0:73,asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-18:TP=-1.5:LRA=11,afade=t=out:st=65:d=8[c];
[a][b]acrossfade=d=${XF}:c1=tri:c2=tri[ab];[ab][c]acrossfade=d=${XF}:c1=tri:c2=tri,aresample=44100[out]" \
  -map "[out]" -c:a libmp3lame -b:a 192k -metadata title="GoM music test 1" "$OUT"
ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$OUT"
