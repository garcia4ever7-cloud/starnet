# Garden of Memories — theme music research (2026-12-11)

**DECISION (owner, 2026-12-11): `gom-music-test2.mp3` is the main theme for every customer order, fitted per order
with `slideshow/gom_music_fit.py --order` (see `SLIDESHOW.md` "Theme music"). test1 and test3 are unused tests.**

Owner's reference sound: YouTube Short https://youtube.com/shorts/WxVMc7_o-4k —
"Love Story X Golden Brown (Live)", Andy Morris with Rob Landes (live violin walking through a school
cafeteria, piano accompaniment, crowd noise). Audio was pulled for analysis only; not used in any video.

## Verdict: cannot be used in sold videos
Mashup of two copyrighted songs: "Love Story" (Taylor Swift, 2008) and "Golden Brown" (The Stranglers, 1981),
plus Morris/Landes' own recording. A sold video would need a sync license from both songs' publishers AND a
master license for the recording. Not practical for Etsy; Etsy removes listings on IP complaints.

## What the clip sounds like (measured)
- Lead: solo violin (seen). Under it: piano chords (heard as low-band energy; title tags #piano; piano not in frame).
  Live room: crowd chatter and cheers.
- Pulse ~0.31 s (~190/min, i.e. ~95 BPM felt). Notes group in 3s and 4s by turns, the shifting waltz feel
  that "Golden Brown" is known for.
- Key centre: B-flat minor / D-flat major (notes Db Ab Bb F dominate; F minor flavour early).
- Build: loudness flat (-17 to -21 dB). Brightness rises instead: the violin climbs about an octave after ~0:39
  (centroid ~900 Hz -> ~1300 Hz, top notes Eb6-F6), ending high.
- Mood: bittersweet and romantic. Wistful minor-key harmony under a singable, hopeful pop melody.

## Brief for a free sound-alike
Solo violin lead + acoustic grand piano only (no drums, synths or vocals). Lilting 3/4 waltz, ~90-100 BPM
felt (or a 3+3+3+4 lilt), minor key (B-flat or F minor) that lifts to its relative major for the chorus.
Piano plays broken-chord arpeggios like a harpsichord ostinato. The violin starts in its low-middle range and
climbs an octave for the last third. Volume stays gentle and steady; the climb comes from register, not
from getting louder. Warm, intimate, live-room feel.

## Free candidates (Pixabay Content License; pages read 2026-12-11)
License: commercial use OK, no credit required. Not allowed: selling the track on its own ("Standalone").
A slideshow with photos and text counts as a new work. Ranked by page details only; not yet listened to.
Avoid tracks marked "Content ID Registered": customers posting the video on YouTube/Facebook may get claims.

| # | Track | Artist | Length | Notes | Page |
|---|---|---|---|---|---|
| 1 | Romantic Waltz - Warm Grand Piano and Strings | JuliusH | 3:00 | waltz, piano + violin tags, no Content ID, human-made | https://pixabay.com/music/modern-classical-romantic-waltz-warm-grand-piano-and-strings-8285/ |
| 2 | Melancholy Piano and Violin | Universfield | 2:52 | minor, bittersweet, no Content ID | https://pixabay.com/music/chamber-music-melancholy-piano-and-violin-197926/ |
| 3 | Nostalgic violin and piano | Icsilviu | 7:59 | covers 7 min alone; AI-generated; no Content ID | https://pixabay.com/music/chamber-music-nostalgic-violin-and-piano-367923/ |
| 4 | Piano and violin waltz | Icsilviu | 2:32 | waltz; AI-generated; no Content ID | https://pixabay.com/music/modern-classical-piano-and-violin-waltz-435542/ |
| 5 | Melancholy (piano and violin) | Surprising_Media | 3:26 | AI-generated; no Content ID | https://pixabay.com/music/nostalgia-melancholy-piano-and-violin-466697/ |
| 6 | Romantic violin and piano song | Surprising_Media | 8:15 | covers 7 min alone; AI-generated; jazz/ambient tags | https://pixabay.com/music/modern-classical-romantic-violin-and-piano-song-501986/ |
| — | The Way Home / Romantic Violin Waltz (3 min.) | Good_B_Music | 3:47 / 3:03 | close fit, but **Content ID Registered** | https://pixabay.com/music/modern-classical-the-way-home-6674/ |

Other sources checked: incompetech (Kevin MacLeod, CC BY 4.0) allows sold videos only with an on-screen
credit; its track list loads by script and could not be read. Free Music Archive violin+piano classical
recordings were all CC BY-NC-ND (not allowed). Musopen terms page returned 403.

Status: nothing added to any slideshow. Owner listens first and picks.

## Test track 1 (2026-12-11) — `Download/gom-music-test1.mp3`, 7:00.8, 192 kbps MP3
Owner-chosen Pixabay tracks (all "Free for use under the Pixabay Content License", no Content ID shown; N is AI-generated):
A = Universfield "Cinematic Emotional Piano & Violin" (179450, C minor, ~96 BPM, -24.1 LUFS),
B = Universfield "Emotional Piano and Violin" (217440, E minor -> ends E major, -14.2 LUFS),
N = Icsilviu "Nostalgic violin and piano" (367923, A minor, first 1:13 only, -12.2 LUFS).
Order A -> B -> N: B's closing E major is the dominant of N's A minor (smooth V -> i). A -> B is a key clash (C minor vs
E minor), so A's decay hands over at low level (1.2 s overlap) instead of a full-chord blend.
Lengthened: A repeats 26.71 s -> 97.75 s once (+71 s; matched audio, corr 0.90), B repeats 46.16 s -> 87.60 s once (+41 s; corr 0.985).
Result: -16.2 LUFS integrated, peak -3.0 dBFS, no click at any join (largest sample jump = the source's own).
Build: `docs/litedesignz/music/build_test1_v2.sh`. Not in any slideshow.

## Test track 2 (2026-12-11) — `Download/gom-music-test2.mp3`, 6:56.6 (owner: test1 opening too long, Nostalgic best)
Sections (output time): 0:00-0:40 Cinematic opening (A 0:00-0:40.5, fades out on its D-major bar) | 0:40-3:16 Emotional
(unchanged from test1) | 3:16-6:57 Nostalgic: 0:00-1:13.6 -> 3:04.0-3:59.1 -> 0:00-1:13.6 -> 3:04.0-3:28 with fade-out.
Mellow-section choice: N 3:04-3:59 is the only later part like the first 1:13 (A minor, slow, violin <= D6); 3:02.4-3:03.9
skipped (bright high burst); 1:25-3:00 skipped (violin E6-B6); 4:00-7:59 skipped (moves to B minor/D major).
Joins sit in measured breaths (N 1:13.4 = -35 dB, N 3:59.1 = -55 dB). Result -16.2 LUFS, peak -2.8 dBFS; largest
sample jump is the source's own chime at N 3:11.7. Build: `docs/litedesignz/music/build_test2.sh`. test1 untouched (md5 same).

## Test track 3 + fitting tool (2026-12-11)
Owner likes test2. test3 (`Download/gom-music-test3.mp3`, 6:55.7) smooths only the first join; build
`docs/litedesignz/music/build_test3.sh`. Shorter-video rule + `gom_music_fit.py`: see `docs/litedesignz/SLIDESHOW.md`
"Theme music". test1/test2 untouched (md5 unchanged).

## Decision (2026-12-11)
Owner did not like test3; **test2 is the theme for every customer order**. gom_music_fit.py now reproduces test2
exactly (full version) and keeps test2's first join in every shorter version; `--order PHOTOS_DIR [--text FILE]` fits
it to each order's planned length (shortest version that covers it). Shortening rule unchanged: Emotional first, then
the opening, never the Nostalgic ending. test3 and its build script stay as an unused test.
