# LiteDesignz "Garden of Memories" slideshow team — record (2026-11-30, photo styles 2026-12-01, six themes v8 2026-12-22)

The memorial slideshow video builder for LiteDesignz. Everything lives in DESIGNER's StarNet workspace
(`W = ~/.local/share/StarNet/workspaces`, so `W/webdesigner/...`). Nothing has gone to Etsy; nothing was spent building it.

## Goals (owner, 2026-11-30)
- 2 of 3 met: **digital downloads** (Garden of Memories images, 137 in both Outbox views) and **memorial slideshow videos**
  (this tool) are done. **Reels are next.**

## Files
| What | Where |
|---|---|
| Builder (live, v5) | `W/webdesigner/slideshow/gom_build.py` (backups `.bak-20261130-v1`, `.bak-20261130-v2`, `.bak-20261201-v3` beside it) |
| 57 backgrounds | `W/webdesigner/slideshow/bgs/00.jpg`–`56.jpg` (00 = intro) + `bgs/SOURCES.json` (Higgsfield job + source per file) |
| Checker (v5) | `W/webdesigner/workshop/gom-slideshow/verify_gom.py` (backups `.bak-20261130-v1`, `-v2`, `.bak-20261201-v3`) |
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

## gom_build.py v4 — usage
`python3 gom_build.py PHOTOS_DIR OUT.mp4 [--music SONG] [--name "Name"] [--dates "1941 – 2026"] [--text FILE] [--style original|soft-edge] [--bgs DIR] [--preset P] [--size WxH]`
- Photos: 1–60, sorted by filename; 61+ refused (exit 2). Duplicates stop the build (exit 3): same sha256, or 256-bit dHash
  within 20 bits. Short side < 1000 px is flagged (still used). EXIF rotation applied.
- Output 1920x1080 30 fps H.264 crf 18 yuv420p + AAC 192k; `--size 640x360` for quick tests. Music looped, 2 s fade in,
  5 s fade out; no music = silent track. Never overwrites OUT. Writes `OUT.report.json` (counts, lengths, schedule, every
  card's exact text). Exit 4 = setup problem (missing bgs/music/text, bad caption, ffmpeg).
- Look: photo fitted in 50% x 70% of the frame, cream border, soft shadow, centred 56.5% across / 47% down; 0.8 s photo
  fades; photo scenes zoom 10%; garden-only scenes drift sideways; 1 s crossfade into every scene; intro 8 s on 00; the
  last scene runs 10 s more and fades to black over the last 5 s. Name/dates (Cormorant Garamond, dark brown on a cream
  glow) on intro + outro only when given.

## Photo styles (v4, 2026-12-01) — `--style original|soft-edge`, default original
- **original** (default): the photo in a crisp cream frame with a soft drop shadow — the v3 look. Proven unchanged: at 360p
  the v3 backup and v4 `--style original` made a byte-identical MP4 (same sha256, same frame md5s) from the same inputs.
- **soft-edge**: no frame and no shadow; the photo gets an alpha mask whose outer band — 6% of the displayed photo's short
  side (`FEATHER_FRAC = 0.06`, 32–43 px at 1080p) — is a Gaussian-blurred ramp (step at half the band, sigma = band/6) from 0
  at the edge to full at the band's inner line; inside the band the photo is forced fully opaque, so faces are never faded.
- Photo size and place, captions (still under where the frame sits), text cards, timing and backgrounds are identical in
  both styles (checked: the two test reports' schedules match exactly).
- Customer orders: the skill's starter prompt says "Style: original" or "Style: soft-edge"; no style named → original, and
  the delivery report says so.

## v8 THEMES (2026-12-22, owner's request) — one builder, six shop themes; memorial unchanged
- `gom_build.py` v8 `--theme memorial|wedding|quinceanera|sweet16|engagement|graduation` (`slideshow/themes/themes.json`): each
  theme = that pack's own backgrounds (memorial `slideshow/bgs/00-56` 4K; the five packs `slideshow/themes/<t>/bgs/00-58`,
  1920x1080, downloaded from the owner's link-shared Drive folders "LiteDesignz <Theme> Garden Backgrounds (59)") + a text style
  in `themes/<t>/style.json` matched to the pack's listing look (wedding/quinceañera/sweet 16: Playfair, cocoa/berry/plum ink,
  caramel/fuchsia/rose script; engagement/graduation: Cormorant, olive/navy ink, gold script). Contrast: ink >= 7:1 on its glow,
  script >= 3.3:1 (memorial's approved gold = 3.30). `NBG` = file count - 1; gap-free numbering checked; report adds `theme`,
  `background_count`, `all_backgrounds_used`.
- **Memorial proven unchanged:** v7 vs v8 (no flag) vs v8 `--theme memorial`, 640x360, same 3 photos + text + captions + music,
  and whole-soft + original style: identical file sha256, 9000/9000 frames, audio, report (except tool/time/new keys).
- **Layouts:** `theme_setup.py` (00 = the most open right half; 01-58 Drive order) + `theme_layout.py` (edge from a column busy
  profile, calibrated on memorial's by-eye values: mean error 0.055, so every sheet was checked by eye — all photo boxes clear of
  the left column; as on memorial, a full-size square photo can touch the bottom-right flowers).
- `gom_music_fit.py --theme` (planned length from that theme's plan; same song for every theme); `verify_gom.py` v6 (count from the
  report, lookup by file name, theme glow, lenient LAYOUT); `gom_order.py init|proof|render --owner-approved` (one order, same
  tools, short agent runs); `gom_sample_cut.py` (samples only). Agent doc: `SLIDESHOW-THEMES.md`.
- **Tests:** wedding 360p end-to-end verify pass (59/59 backgrounds, 55 clean garden scenes, text exact, 5:01.440 = fitted song).
  1080p samples per theme: `Download/litedesignz-video-samples/themes/<theme>-sample.mp4` + `-stills.jpg` (full videos in
  `W/webdesigner/slideshow/samples/themes/<theme>/out/`). Sample photos: CC0/public-domain via Openverse (PROVENANCE.md per
  theme, no identifiable faces); memorial reuses the fictional AI "Ricardo Alvarez" set.
- Known look (unchanged, owner-approved on memorial): the title-card glow behind script names renders as a faint grey shadow
  (PIL paste on a transparent layer); a true cream glow is a one-line change — owner's call, since memorial is locked.

## LOCKED STANDARD (2026-12-08)
Owner approved order1 v5 ("It came out perfect. I loved everything about it"). v5 + soft-edge is the standard for every
order; `--style` now defaults to **soft-edge** (was original), so a new order needs no extra flags. Dry check: 3 photos + text,
no flags → v5, soft-edge, LAYOUT.json loaded, verify pass. Changing defaults, layout numbers or LAYOUT.json needs the owner's OK.

## v7 title cards (2026-12-13, owner's choice) — the CURRENT standard = v5 layout + v6 colour + these openings
- Owner: "Set it up to be the main ones": hero, minimal, whole-soft, whole-print (`gom_titles.py`, flags `--title-style`,
  `--portrait`, `--portrait-crop`, `--intro-only` for an 8 s proof). Default with `--name`: whole-soft if `--portrait`, else
  minimal; `plain` = the old serif card. Intro stays 8.0 s, so timing and music fitting are unchanged; closing card unchanged.
- Proof: intro-only renders of all four (samples/v7-titles-r2/, fictional "Ricardo Alvarez"), looked at by eye; a full
  5:00 1080p build with whole-soft (samples/v7-full/) passes verify_gom (summary pass: true, 57/57 backgrounds, 51 clean
  garden scenes, layout ok, ends black). Missing portrait for a portrait style is refused with a clear message.
- Fixed while testing: intro-only previews first showed the end fade and closing card (T shortened) — now skipped in
  intro-only; hero's automatic crop now aims at head and shoulders (60% width, from 4% down).
- Skill updated (TITLE CARDS section + steps 3, 5, 8); copies in `docs/litedesignz/gom-tools/` (v6 kept `.bak-20261213-v6`).

## v6 colour fix (2026-12-13, owner's yes) — the CURRENT standard; everything else is v5 unchanged
- `gom_build.py` v6 converts RGB->YUV with the HD matrix and tags the file BT.709 (`scale=out_color_matrix=bt709` +
  `setparams` — on ffmpeg 8 the frame properties override `-color_*` flags, so both are needed). Before: ffmpeg's
  default BT.601 and no tags, so TVs/phones showed colours slightly warm. Measured on bg 24 as an HD player decodes it:
  avg error 3.07 -> 1.53 of 255.
- Proof (order1, same 58 photos + text, soft-edge): checker pass; 12,976 frames, 7:12.533 as v5; tags tv/bt709/bt709/bt709;
  frames at 3/61/150/222/333/425 s decoded each with its own matrix: mean diff 1.06-1.51, 0 pixels > 40 levels ->
  layout, timing and photos identical. Test output: `orders/order1/out/v6-colour-test/`. v5 kept:
  `gom_build.py.bak-20261213-v5-before-colour`; versioned copy `docs/litedesignz/gom-tools/gom_build.py` (v5 kept as `.bak-20261213-v5`).
- Title card SAMPLES (not in gom_build yet): `title_card_sample.py` (A hero) and `title_card_options.py` (B–I; G/H/I
  keep the photo whole), outputs `samples/`, fictional "Ricardo Alvarez" only.

## Photo size and place (v5, 2026-12-07)
Why: in the first customer video (order1, v4) tall phone shots and photos with baked-in bars filled only ~65% of the
height in a narrow strip; frames pulled from the video confirmed it.
- **Plain-bar trim:** black letterbox / screenshot borders / flat padding baked into a photo are trimmed before sizing
  (`trim_bars`: edge lines >= 97% within 16 levels of one colour, gentle gradients OK, thin marks like status-bar text
  crossed (2.5%), 1-45% of the side, must end in a hard edge, rounded toward the bar). Report: `trim_px` per photo.
  A plain sky or wall that fades into the picture is never cut. order1: 8 photos trimmed.
- **Size:** base fit 50% x 70% (as v4); a photo shorter than **75%** of the frame height grows, shape kept, never
  cropped, to **82% of the height or 46% of the width**, whichever first. Bigger photos stay (wide 4:3 landscapes keep
  ~64%). order1: 49 of 58 grown; tall shots went from 720 to 886 px high.
- **Place:** centred at **62%** across (was 56.5%), where the garden blurs out. `slideshow/bgs/LAYOUT.json` holds each
  background's building edge (fraction of width, read by eye from crops with a 2% grid; 55 corrected 0.47 -> 0.51
  after a frame showed the gate pillar). A photo moves right only as far as needed to clear edge + 2%, and stays 2%
  inside the right edge (shrinks only if both cannot hold). order1: 19 shifted right. Text cards and name card stay
  at 56.5%. Captions follow the photo, kept on screen.
- **verify_gom.py v5** adds a layout check per photo: trimmed strips really are plain bars meeting the picture at a
  hard edge (line medians, 16 px edge window), size recomputed from the rule, shape kept, left edge clear of the
  LAYOUT.json building edge, inside the frame, and in the video frame the whole area left of the photo is still the
  bare background (MSE <= 60). Tamper test: moving a photo onto the building or changing its size fails.
- Backups: `gom_build.py.bak-20261207-v4`, `verify_gom.py.bak-20261207-v4`. Versioned copies of the scripts, the
  layout table, the crop helper and the skill: `docs/litedesignz/gom-tools/`.
- Not changed: timing, backgrounds, text cards, styles. Known leftover: a gradient app band on
  `Screenshot_..._103507` (only 83-93% one colour per line) is not trimmed, by design.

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

## verify_gom.py v4
`python3 verify_gom.py VIDEO REPORT PHOTOS_DIR BGS_DIR OUT_JSON [TEXT_FILE] [--style original|soft-edge]` — independent of the build report's claims:
reads frames back out of the MP4 and matches by pixels: each photo slot vs every input photo; each photo scene's
left strip vs every background at the scheduled zoom; each garden scene's whole frame (proves no photo); each text scene
outside the card box (background) and inside it (card really on screen). Re-reads the text file itself and compares every
word in order; captions exact; no card overlaps a photo; ffprobe facts; end black; ≥ 5:00; all 57 backgrounds (v3).
**Style check (v4):** at every photo slot, full-resolution pixels vs the photo and vs the background behind it, on the
photo's outer 1–2 px ring, 3–4 px outside it, a band just inside the feather, and the centre. original passes when the ring
matches the photo and the cream frame is outside (hard edge); soft-edge passes when the ring is nearer the garden than the
photo and the garden is outside, while the inner band and centre are still the untouched photo. Without `--style` it checks
the style the report names. An original video checked as soft-edge fails 0/10, so the check really tells them apart.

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
| **v4 10 photos, style original** (+ short text, 1 caption) | 1080p | **5:00.000** | 9.98 | 44 × 5.0 s (+2 text scenes) | 2 | **57** |
| **v4 10 photos, style soft-edge** (same inputs) | 1080p | **5:00.000** | 9.98 | 44 × 5.0 s (+2 text scenes) | 2 | **57** |
- v3 text test: 403/403 words exact in order, 2 captions exact, 0 cards overlapping a photo, 1 long-sentence card (54 words,
  5 lines). Sample text is made up ("Eleanor May Whitfield"), in `sample-text-400.txt`.
- Refusals proven: 61 photos (exit 2), exact copy and resized re-save (dHash 7 bits) (exit 3); no output written.
- v4 style tests (2026-12-01, `W/webdesigner/workshop/gom-slideshow/test-style/`, report `gom-style-tests.report.json`): both pass
  every check, style 10/10. Pixel means (0–255): original ring vs photo 1.4–2.4, outside vs cream 0.7–1.1; soft-edge ring vs
  garden 0.9–1.2, outside vs garden 0.9–1.1; inner band and centre vs photo 0.2–0.9 in both. Stills of photo 04 at 109.9 s:
  `still-original-test04.png` (crisp cream frame + shadow) and `still-soft-edge-test04.png` (no frame, edges fade into the
  garden; centre and caption unchanged). Render 10 min (original) / 12 min (soft-edge) at 1080p.
- Speed on this phone: 1080p ~25 fps render (60 photos ≈ 10 min); 360p 60 photos ≈ 1–2.5 min.
- The registered 1080p test video is v1 (5:20). A fresh 1080p v3 render (~10 min) has not been made yet.

## Registered in StarNet (DESIGNER, runId `gom-slideshow`, project litedesignz)
- DELIVERABLES: `litedesignz-gom-slideshow-tool` (v1 script), `-test60-video` (v1 1080p, 163 MB), `-test60-report`,
  `-tool-v3` (v3 script), `-tests-v3` (v2+v3 test report), `-notes-20261130` (copy of this record) and
  `litedesignz-record-notes-20261130` (copy of `docs/LITEDESIGNZ.md`); copies in `W/webdesigner/workshop/gom-slideshow/notes/`;
  2026-12-01: `litedesignz-gom-style-still-original`, `-still-soft-edge`, `litedesignz-gom-style-tests-report`.
- CENTRAL OUTBOX: the v1 test video + report, the v2/v3 test report, both note copies, the two style stills + style report. `.py` files are refused there by
  station rule (`deliverable-manifest.js`: .py/.sh/.ipynb = scratch helpers), so scripts are in DELIVERABLES only.

## Open (owner)
- ~~**Royalty-free song** still to pick for the default music~~ DONE 2026-12-11: every order automatically gets gom-music-nostalgic-long.mp3 (see "Theme music").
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

## Customer orders
| Order | Date | Photos | Style | Length | Result | Registered (runId `gom-order1`) |
|---|---|---|---|---|---|---|
| order1 v4 | 2026-12-07 | 58 (60 sent: 2 duplicates dropped, 10 HEIC converted, 33 screenshots cropped) | soft-edge | 7:12.533 | pass; 15 text cards, silent (no song chosen), no name card | `litedesignz-gom-order1-video` / `-report` / `-verify` |
| order1 v5 | 2026-12-07 | same 58 | soft-edge | 7:12.533 | pass incl. layout 58/58; 49 grown, 19 shifted right, 8 bars trimmed | `litedesignz-gom-order1-video-v5` / `-report-v5` / `-verify-v5` |
Order files: `W/webdesigner/slideshow/orders/order1/` (raw/, photos/, text.txt, out/; first v5 draft with bg 55 at 0.47 kept in out/draft-v5/).

## Theme music (2026-12-11) — gom-music-nostalgic-long.mp3 is AUTOMATIC for every order (owner)
- **Every slideshow order and every customer request automatically gets `gom-music-nostalgic-long.mp3`, fitted to the video's
  length. No "pick the song" step, no asking.** It is "Nostalgic violin and piano" (Icsilviu, Pixabay) built only from
  its slow, mellow parts; the owner: "the winner". Earlier themes `gom-music-test5.mp3` and `gom-music-test2.mp3` (and
  their scripts in `docs/litedesignz/music/`) are kept as backups only.
- **Full song (7:19.5):** theme with the piano opening (orig 0:00-1:14.6) -> mellow A-minor passage (3:17-3:59) ->
  theme again -> mellow passage flowing through the composer's own key change into the gentle B-minor build (to 4:53.37)
  -> quiet B-minor passage (from 5:24.78) -> fuller D-major phrase -> the original's real ending (to 7:59.1). Left out:
  1:15-3:16 (busy piano, violin E6-C7), 3:05-3:13 burst, 4:53-5:24 (loudest, D7 notes).
- **Tool:** `W/webdesigner/slideshow/gom_music_fit.py OUT.mp3 --order PHOTOS [--text FILE]` (copy in `gom-tools/`; the
  test5 tool is `gom_music_fit.py.bak-20261211-nostalgic`). It plans the length the photos and text need with
  gom_build.py's own `plan()` and picks the SHORTEST version that covers it. Full version = the approved file sample
  for sample (38,763,018 samples, max difference 0); the 5:12.9 version = `gom-music-nostalgic-short.mp3` exactly.
- **Fitting rule (owner):** Every version keeps the piano opening and the original's real ending; shorter videos drop or trim the middle only at the natural joins (the music's own breaths, and the build leaving on an even bar line onto the quiet passage's 5:24.78 downbeat). Never a mid-phrase cut, never an early fade-out. 37 versions from 5:01.4 to 7:59.5 (about 3-6 s apart): shortest 5:01.4 covers the 5:00 minimum; full song 7:19.5; a video a little past 7:19.5 gets the song extended by repeating part of the quiet B-minor passage at its own downbeats (up to 7:59.5); only past 7:59.5 does the tool refuse (exit 5) and the owner is asked.
- **Blend:** The song starts with the first scene; gom_build.py makes the video exactly as long as the song, so the song's real ending lands as the video fades out.
- Version families (all keep the piano opening + real ending): full (6:33.8-7:19.5, build exit bars 2-18),
  one-mellow (5:51.8-6:37.5, second mellow pass dropped), theme-twice (5:10.2-5:55.9, first mellow pass dropped),
  short (5:01.4-5:24.3, as the 5:12.9 short version), extended (7:30.9-7:59.5, quiet-passage repeats of 4/6/8/10/14 bars).
  Build exits: even bars from 4:07.67 to 4:53.37 (chord/level match 1.14-1.20 against the 5:24.78 entry).
  Each version is levelled to -16 LUFS. Checks: see "Check results" in `docs/litedesignz/MUSIC-PICKS.md`.
- Source + licence: `W/webdesigner/slideshow/music/src/` (Pixabay Content License, no Content ID); the MP3s are never
  committed (`*.mp3` is git-ignored).
