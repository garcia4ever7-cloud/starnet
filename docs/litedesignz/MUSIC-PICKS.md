# Garden of Memories — theme music research (2026-12-11)

**DECISION (owner, 2026-12-11, final): `gom-music-nostalgic-long.mp3` (7:19.5) is THE song for every slideshow order, automatically,
fitted to each video's length with `slideshow/gom_music_fit.py --order` — no "pick the song" step, no asking (see
`SLIDESHOW.md` "Theme music"). test5 and test2 are kept as backups; test1 and test3 are unused tests.**Content ID Registered** | https://pixabay.com/music/modern-classical-the-way-home-6674/ |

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

## Decision 2 (2026-12-11): test5 replaces test2
Owner on test2: the first transition "seems to stop, then start again". Research applied (Audacity manual, DJ.Studio,
Sound on Sound, Pro Tools Expert): cut on the outgoing phrase end, no fade to silence, equal-power crossfade, enter on
the incoming phrase downbeat, match loudness. test2's join broke all of these (4 s fade to silence, linear 1.5 s
crossfade, Emotional's sparse first chord dying to -36 dB, opening 3.5 dB louder). test5 (`music/build_test5.sh`):
opening to its phrase end 41.91 s, last phrase eased -3.5 dB, 2.5 s equal-power crossfade onto Emotional's phrase-2
downbeat (14.027 s). Join region: lowest -31 dB and 1.5 s below -26 dB (test2: -37 dB, 5.5 s). Owner: "better".
gom_music_fit.py now builds test5 exactly (full) and keeps test5's join in every shorter version (6:45.5 ... 5:03.2).

## Option (2026-12-11, not the default): Nostalgic violin and piano only — long + short
Files: `Download/gom-music-nostalgic-long.mp3` (7:19.5) and `gom-music-nostalgic-short.mp3` (5:12.9), -16.0 LUFS.
Built by `docs/litedesignz/music/build_nostalgic.py long|short OUT --gain DB` from the original's slow, mellow parts only:
- USED: 0:00-1:14.6 theme with the piano opening (A minor, ~97 BPM, violin <= D6); 3:17.0-3:59.1 mellow A-minor
  passage (enters in its own pause before the 3:17.93 downbeat); 3:59-4:53 the composer's own key change into the
  gentle B-minor build (piano 7-11 notes/s, low melody); 5:24.78-7:59.1 quiet B minor -> fuller D-major phrase -> the
  original's own ending (piano 3-10 notes/s).
- LEFT OUT: 1:15-3:16 (piano 18-46 notes/s, violin E6-C7), 3:05-3:13 burst, 4:53-5:24 (loudest, -8 dB, D7 notes).
- Long: theme -> mellow -> theme -> mellow + key change + build -> quiet -> ending. Short: theme -> mellow + key
  change + build (to 4:41.9) -> quiet -> ending. Breath joins sit in the music's own pauses (2.1 s / 1.2 s vs the
  original's 2.6 s / 1.5 s); build -> quiet is a 1.5 s equal-power crossfade on both downbeats (same 2.856 s bar,
  chords before/after 0.95 vs 0.81 typical). No clicks (the largest jump is the theme's own first piano note).
Long covers order1's 7:12.5 (the test5 theme, 6:45.5, does not).

## Decision 3 (2026-12-11, final): gom-music-nostalgic-long.mp3 is the song for every order
Owner: "the winner". gom_music_fit.py now fits this song (37 versions, 5:01.4-7:59.5) and replaces the test5 theme.
Every version keeps the piano opening and the original's real ending; shorter videos drop or trim the middle only at the natural joins (the music's own breaths, and the build leaving on an even bar line onto the quiet passage's 5:24.78 downbeat). Never a mid-phrase cut, never an early fade-out. 37 versions from 5:01.4 to 7:59.5 (about 3-6 s apart): shortest 5:01.4 covers the 5:00 minimum; full song 7:19.5; a video a little past 7:19.5 gets the song extended by repeating part of the quiet B-minor passage at its own downbeats (up to 7:59.5); only past 7:59.5 does the tool refuse (exit 5) and the owner is asked. The song starts with the first scene; gom_build.py makes the video exactly as long as the song, so the song's real ending lands as the video fades out.

## Check results (2026-12-11): all 37 fitted versions of gom-music-nostalgic-long
Built every version with gom_music_fit.py and measured: 37/37 OK. Loudness -16.0 LUFS each; durations = planned.
Breath joins dip to -33..-38 dB (the music's own pauses; the original's are -35 and -48 dB); build -> quiet joins and
quiet-passage repeats never drop below -25 dB (no pause). Largest sample jump near any join 0.117-0.121 = the theme's
own first piano note returning (the original's opening has 0.154), so no clicks. Full and 5:12.9 versions are
sample-identical to the approved Download files. --order: order1 7:12.5 -> full-b16 7:13.8; 3 photos (5:00) ->
short-b10 5:01.4; 20 photos + 400-word text (6:14.9) -> one-mellow-b12 6:20.4; 7:25 -> extended+11.4 7:30.9;
8:05 -> refused (exit 5).
