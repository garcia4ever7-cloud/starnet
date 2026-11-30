# LiteDesignz "Garden of Memories" slideshow team — record (2026-11-30)

The memorial slideshow video builder for LiteDesignz. Everything lives in DESIGNER's StarNet workspace
(`W = ~/.local/share/StarNet/workspaces`, so `W/webdesigner/...`). Nothing has gone to Etsy; nothing was spent building it.

## Goals (owner, 2026-11-30)
- 2 of 3 met: **digital downloads** (Garden of Memories images, 137 in both Outbox views) and **memorial slideshow videos**
  (this tool) are done. **Reels are next.**

## Files
| What | Where |
|---|---|
| Builder (live, v3) | `W/webdesigner/slideshow/gom_build.py` (backups `.bak-20261130-v1`, `.bak-20261130-v2` beside it) |
| 57 backgrounds | `W/webdesigner/slideshow/bgs/00.jpg`–`56.jpg` (00 = intro) + `bgs/SOURCES.json` (Higgsfield job + source per file) |
| Checker (v3) | `W/webdesigner/workshop/gom-slideshow/verify_gom.py` (backups `.bak-20261130-v1`, `-v2`) |
| Tests, test photos, sample text | `W/webdesigner/workshop/gom-slideshow/` (`test-photos-60/20/10/3`, `refuse-*`, `sample-text-400.txt`, `test-60/` 1080p v1, `test-v2/`, `test-v3/`, `test-music/`) |
| Test report v2+v3 | `W/webdesigner/workshop/gom-slideshow/test-v3/gom-v3-tests.report.json` |
| Claude Code skill | `~/.claude/skills/garden-of-memories-slideshow/SKILL.md` |

## The 57 backgrounds (`slideshow/bgs`)
- `00.jpg` = intro: the LEFT 3840x2160 of the garden 4K `98f074fa` (5090x2160), so the whole cottage shows.
- `01`–`56` = the owner's order of Higgsfield 4K jobs (20 earlier seasons/bouquets/remembrance sets + the 36 "r4" backgrounds of
  2026-11-30), each a centred 16:9 crop (4096x2323 -> 4096x2304, rows 9..2313) Lanczos to 3840x2160, JPEG q92.
- Sources were the byte-verified local Higgsfield downloads (sizes matched Higgsfield's HEAD Content-Length for all 57);
  no ID appeared in a filename under `~/starnet`, so nothing was re-downloaded. Map: `bgs/SOURCES.json`.
- Order 00→56 (owner's list, Higgsfield job ID prefixes): 98f074fa e3dad384 1d1495ea 656afa84 668f6874 ed90e827 9e1341b9
  73b7c3c3 d5c40404 6288d310 9559bbe9 617c2681 6304fd86 35c82ee1 657006ce 9b4e14d8 4c02cb14 cfec4e64 36dd1507 9b7a4dac
  3d273317 46ca66e0 2cdfd457 d1089d70 012f2dc5 6177135f ced6a17c 4ec30566 8ce5cfb2 aa387fd3 eeccbe6c 97ecd5bc 44a24be8
  ba5bc3f0 21deff2b 156d75fa df297c23 97672800 14990cae 93a10d1f 043c5b54 7fb36942 52630c2c bfd7cf21 b848dec1 32d40db8
  4dce008f 36f9bbc4 af063d31 b2ce6860 0e94394f afc2536c 70346366 aa2bb1c7 9cbbf326 c62767c9 9b813517
  (full IDs: `docs/LITEDESIGNZ.md` tables).

## gom_build.py v3 — usage
`python3 gom_build.py PHOTOS_DIR OUT.mp4 [--music SONG] [--name "Name"] [--dates "1941 – 2026"] [--text FILE] [--bgs DIR] [--preset P] [--size WxH]`
- Photos: 1–60, sorted by filename; 61+ refused (exit 2). Duplicates stop the build (exit 3): same sha256, or 256-bit dHash
  within 20 bits. Short side < 1000 px is flagged (still used). EXIF rotation applied.
- Output 1920x1080 30 fps H.264 crf 18 yuv420p + AAC 192k; `--size 640x360` for quick tests. Music looped, 2 s fade in,
  5 s fade out; no music = silent track. Never overwrites OUT. Writes `OUT.report.json` (counts, lengths, schedule, every
  card's exact text). Exit 4 = setup problem (missing bgs/music/text, bad caption, ffmpeg).
- Look: photo fitted in 50% x 70% of the frame, cream border, soft shadow, centred 56.5% across / 47% down; 0.8 s photo
  fades; photo scenes zoom 10%; garden-only scenes drift sideways; 1 s crossfade into every scene; intro 8 s on 00; the
  last scene runs 10 s more and fades to black over the last 5 s. Name/dates (Cormorant Garamond, dark brown on a cream
  glow) on intro + outro only when given.

## Timing rules (v3)
- **Any count 1–60 makes at least 5:00** (target = max(5:00, song length)). **All 57 backgrounds appear in every video,
  each once, in order.** Backgrounds the photos don't use become garden-only scenes, spread evenly between the photos.
- Photos hold up to 14 s each (min 5 s): L = clamp((target − fixed − plain×5) / N, 5, 14). Plain garden scenes are booked at
  5 s first so photos get the most time, then stretch to 5–6 s to land on the target (past 6 s only if photos are at 14 s).
- With no text: 60 photos 5.63 s, 40 → 6.45 s, 20 → 7.9 s, 10 → 10.8 s, 3 → 14 s (+53 garden scenes 5.58 s), 1 → 14 s.
- More than 56 photos: photos share backgrounds (60 photos: 4 scenes hold 2).

## Customer text (`--text FILE`, v3)
- Copied exactly, nothing added (no verses, no captions we wrote). UTF-8 plain text = the story. Marker lines (never shown):
  `@opening`, `@story`, `@closing`, and `@caption FILENAME: text` (one line, shown just UNDER that photo's frame, never on it).
- Split into cards at sentence ends and paragraph breaks, ≤ 3 lines / 40 words, never mid-sentence (a longer single
  sentence gets its own card, flagged `long_sentence`). Line breaks inside a paragraph (verses) are kept. Line breaks are
  measured at 1080p so every `--size` splits the same way.
- Each card: max(6, characters/15 + 2) s on its own garden scene, starting 1 s after the crossfade in and ending 1 s before
  the next one — never on screen with a photo, so never over a face. Opening cards right after the intro, closing cards
  right before the outro, story cards spread evenly between the photos.
- Text takes time first; if text pushes past 5:00 the video runs longer (photos and plain gardens drop to 5 s). More cards
  than spare backgrounds: photos share backgrounds; more than 55 cards: garden scenes show several cards in turn. The report
  says which (`text_handling`).
- Look: same as the name card (Cormorant Garamond Medium, dark brown on a soft cream glow, 0.8 s fades). The owner asked
  for "light with a gentle shadow, same look as the name card"; light letters were judged too weak on the pale misty
  centres, so the name-card look was kept — owner may still choose light lettering. Captions: Medium 44 px (italic 40 px was
  too faint).

## verify_gom.py v3
`python3 verify_gom.py VIDEO REPORT PHOTOS_DIR BGS_DIR OUT_JSON [TEXT_FILE]` — independent of the build report's claims:
reads frames back out of the MP4 and matches by pixels: each photo slot vs every input photo; each photo scene's
left strip vs every background at the scheduled zoom; each garden scene's whole frame (proves no photo); each text scene
outside the card box (background) and inside it (card really on screen). Re-reads the text file itself and compares every
word in order; captions exact; no card overlaps a photo; ffprobe facts; end black; ≥ 5:00; all 57 backgrounds (v3).

## Test results (all verified frame by frame; `pass: true` everywhere)
| Test | Size | Length | s/photo | Garden-only | Text cards | Backgrounds |
|---|---|---|---|---|---|---|
| v1 60 photos | 1080p | 5:20.000 (old 320 s floor) | 5.967 | 0 | 0 | 57 |
| v1 3 photos + music + name | 1080p | 0:42 (before the 5:00 rule) | 9 | 0 | 0 | 4 |
| v2 60 photos | 360p | 5:00.000 | 5.633 | 0 | 0 | 57 |
| v2 20 photos | 360p | 5:00.000 | 14.0 | 5 × 5.40 s | 0 | 26 |
| v2 10 photos | 360p | 5:00.000 | 14.0 | 34 × 5.47 s | 0 | 45 |
| v2 3 photos | 360p | 5:00.000 | 14.0 | 53 × 5.58 s | 0 | 57 |
| **v3 20 photos + 403-word text** | 360p | **6:14.867** | 5.0 | 22 × 5.0 s (+14 text scenes) | **14** (174.9 s) | **57** |
| **v3 60 photos, no text** | 360p | **5:00.000** | 5.633 | 0 | 0 | **57** |
- v3 text test: 403/403 words exact in order, 2 captions exact, 0 cards overlapping a photo, 1 long-sentence card (54 words,
  5 lines). Sample text is made up ("Eleanor May Whitfield"), in `sample-text-400.txt`.
- Refusals proven: 61 photos (exit 2), exact copy and resized re-save (dHash 7 bits) (exit 3); no output written.
- Speed on this phone: 1080p ~25 fps render (60 photos ≈ 10 min); 360p 60 photos ≈ 1–2.5 min.
- The registered 1080p test video is v1 (5:20). A fresh 1080p v3 render (~10 min) has not been made yet.

## Registered in StarNet (DESIGNER, runId `gom-slideshow`, project litedesignz)
- DELIVERABLES: `litedesignz-gom-slideshow-tool` (v1 script), `-test60-video` (v1 1080p, 163 MB), `-test60-report`,
  `-tool-v3` (v3 script), `-tests-v3` (v2+v3 test report), `-notes-20261130` (copy of this record) and
  `litedesignz-record-notes-20261130` (copy of `docs/LITEDESIGNZ.md`); copies in `W/webdesigner/workshop/gom-slideshow/notes/`.
- CENTRAL OUTBOX: the v1 test video + report, the v2/v3 test report, both note copies. `.py` files are refused there by
  station rule (`deliverable-manifest.js`: .py/.sh/.ipynb = scratch helpers), so scripts are in DELIVERABLES only.

## Open (owner)
- **Royalty-free song** still to pick for the default music (customer's song otherwise).
- **33 missing DELIVERABLES cards** (decision waiting on the owner): they were hidden when 16 conversations were deleted
  from the page on 11-28 5:29–7:09 PM (34 cards from two of them: NIGHT4CHRIST's Faith Journal v8 chat, Oct 27–30, and one
  SCOUT routine thread). 23 of 24 files are still on disk. Option 1 (recommended): re-register the surviving files as new
  cards (16 images ± documents). Option 2 (not advised): undo the conversation deletes by hand-editing
  `session-tombstones.json`. Also asked: was the 11-28 delete intended?
- Light vs dark text-card lettering (see Customer text).
- Optional: a fresh 1080p v3 test render.

## Competitor: MemoryMotionCo
Etsy shop selling custom funeral slideshow videos (listing 4582291650; template listings 4535616302 / 4537014479 /
4538733017) — the shop the owner wants to beat. Research 2026-11-23/25, records:
- `~/.claude/projects/-data-data-com-termux-files-home-starnet/memory/project_memorial_competitor_memorymotionco.md`
  (what their listing video shows; where we lose; upgrade ranking), contact sheets in
  `~/memorial-prototype-20261124/competitor-analysis/`, and the older memorial engine in `~/starnet/memorial/`
  (`README.md`, `MEMORIAL_SESSION_HANDOFF.md`).
- Their first impression: TV-mockup room, hero portrait blended into candles/florals, big gold-brown script name revealed
  like handwriting, warm and luxurious. SCOUT's 11-22 "weaknesses" note was built from search snippets (unverified).
- Lessons that apply to this builder: judge by "do the first 10 seconds beat their listing video?"; the title card is what a
  buyer sees first (gom_build's intro is a name card on the cottage background — no hero portrait or script write-on yet,
  which the 11-25 research ranked #1); keep it model-free; Higgsfield `upscale_image` repaints — never use it on customer photos.
