# LiteDesignz — flagship product line "Garden of Memories" (record, updated 2026-11-30)

This is the one place that holds the LiteDesignz facts. `handoff.md` and `CLAUDE.md` point here. Live paths are under
`~/.local/share/StarNet/workspaces/` (W).

## The line
- **Shop:** LiteDesignz (Etsy). It is a separate shop from knight4christ's KJV print shop. The KJV rules stay for knight4christ.
- **Flagship (owner, 2026-11-28):** "LiteDesignz Garden of Memories" is our flagship product line. Every agent uses this style and
  theme by default for LiteDesignz work.
- **Style file:** `W/webdesigner/styles/litedesignz-garden-of-memories.md` (status active, main LiteDesignz style). Its row in
  `styles/index.md` says it is the default for any LiteDesignz product. The look:
  - a photoreal cottage-garden scene in soft natural light
  - a building in the background (chapel, cottage, gazebo, etc.)
  - real seasonal flowers in the foreground
  - an open, calm centre for a photo or text
  - no text or verses in the art
  - made at 4K, then cropped to 3840x2160
- **Shop text:** v2 by PUBLISHER (run `7e2f6ed2`, $0.08), saved as `W/publisher/outbox/litedesignz/shop-text-drafts-v2.md`.
  - Shop title: "Garden Floral Digital Keepsakes and Memorial Designs" (52 characters).
  - No KJV, verses or watercolor. The Nov 27 v1 drafts are kept.
- **Branding in the Outbox:**
  - Banner v5: `W/webdesigner/outbox/litedesignz/banner-3360x840-v5.png`, with "LiteDesignz" lettered by Higgsfield (job `9e9c5ccf`).
  - Icon v4: `W/webdesigner/outbox/litedesignz/icon-500x500-v4.png`.
  - Older banners v1–v4 and icons v1–v5 are kept.
- **Etsy:** uploading to Etsy is blocked by a sign-in error, so the owner uploads by phone. Agents never upload to Etsy.
- **Products:** digital downloads first. ~~Slideshows versus digital downloads is not decided yet.~~ [2026-11-30: both are
  done — downloads and memorial slideshow videos; reels next. See "Goals" and "Slideshow team" below.]

## Master images (owner's Higgsfield jobs)
| Image | Original job | 4K / widened job |
|---|---|---|
| Garden master | `f961bb96-83be-40ce-bc5d-6939a30e55ab` (2688x1520) | `98f074fa-425d-4e73-83f8-30020cc4d9c7` (5090x2160) |
| Peony "Eternal Love" | `ed347807-9f25-46a1-b5e6-e13a9c15cd5b` | `85c562e9-69d8-4c5e-b7e9-c0b7ea0a9264` (5090x2160) |

The sources are in `W/webdesigner/workshop/hf-litedesignz-redo/`, along with `crop_redo.py`.

## The 20 slideshow backgrounds
- **Source:** the owner's Higgsfield jobs, each 4096x2323. Claude Code only downloaded them, with $0 StarNet spend.
- **Originals:** `W/webdesigner/workshop/hf-litedesignz-seasons/<name>-original.png`.
- **Crops:** `W/webdesigner/outbox/litedesignz/seasons/bg-<name>-3840x2160.png`. Each is a centred 16:9 crop
  (0,9)-(4096,2313), scaled down with Lanczos to 3840x2160. The scripts are `crop_seasons.py` and `crop_set2.py`.
- **Registered:** all 40 files (20 crops and 20 originals) are in CENTRAL OUTBOX (project `litedesignz`, runId
  `hf-litedesignz-seasons`) and in MY WORK ▸ DELIVERABLES (cards `litedesignz-season-*`), as "LiteDesignz seasonal slideshow
  backgrounds".
- **Checked:** every file was fetched the way the page fetches it and is byte-identical to the saved file. QC passes 20/20.
- **Helpers:** `register-set.sh` and `verify-set.mjs` are in the same workshop folder.

| Set | Name | Higgsfield job |
|---|---|---|
| 1 seasons | spring (white chapel) | `e3dad384-9197-4e4e-b9fe-2197ce3c7ef0` |
| 1 seasons | summer (Victorian greenhouse) | `9b7a4dac-a030-4eab-ac31-7da45d58a643` |
| 1 seasons | fall (stone cottage) | `7fb36942-40d9-42fa-abf9-5566d0edd2f9` |
| 1 seasons | winter (gazebo with lights) | `afc2536c-53bf-48b3-b153-f86862a937f6` |
| 2 owner bouquets | pastel-farmhouse | `656afa84-b564-413e-a4f4-927daedf9005` |
| 2 owner bouquets | pastel-footbridge | `9b4e14d8-9c58-4d5f-a0e7-8f537abb651a` |
| 2 owner bouquets | sunflower-barn | `156d75fa-d02c-45d3-b527-395e67b3edfa` |
| 2 owner bouquets | sunflower-lighthouse | `97672800-15a7-4cb5-bb47-3198a8f54336` |
| 2 owner bouquets | carnation-church | `d5c40404-b8d2-4df3-95f9-8d0e31a03fcd` |
| 2 owner bouquets | carnation-windmill | `043c5b54-fd3a-4dee-8d25-0e03d83ebb81` |
| 2 owner bouquets | dahlia-thatched-cottage | `52630c2c-2eeb-45e0-a6d0-8ea5d28790a6` |
| 2 owner bouquets | dahlia-brick-manor | `14990cae-3603-462c-a33b-33c24f8a8d12` |
| 3 remembrance flowers | spring-tudor-cottage | `ed90e827-779a-48a4-9f51-f24058262cd5` |
| 3 remembrance flowers | spring-wisteria-pergola | `657006ce-5a41-4839-8243-a2fec5c86ac3` |
| 3 remembrance flowers | summer-tuscan-villa | `46ca66e0-0ead-4f95-8e3f-ec298d64377c` |
| 3 remembrance flowers | summer-columned-house | `8ce5cfb2-b832-4fe4-a240-e1a19eb810f8` |
| 3 remembrance flowers | fall-log-cabin | `b2ce6860-ae53-4298-bb63-4a0e4c554ac9` |
| 3 remembrance flowers | fall-water-mill | `32d40db8-26d5-4640-bc05-5449d2f2a68d` |
| 3 remembrance flowers | winter-chalet | `9cbbf326-2365-4a24-885e-686cded8c2df` |
| 3 remembrance flowers | winter-red-cottage | `70346366-82ca-47bf-9d11-7befb5b0c780` |

**Higgsfield credits (owner's figures, 2026-11-28):** 82 used in total, 840 left.

## Outbox check (2026-11-28)
**Higgsfield-vs-Outbox check (2026-11-28 ~08:50 PST, $0): 59 LiteDesignz images in BOTH CENTRAL OUTBOX and DELIVERABLES, byte-verified by page-style ticketed fetch, no duplicates.** 8 added: garden master `f961bb96` and its 4K `98f074fa`, peony "Eternal Love" `ed347807` and its 4K `85c562e9`, banner v5 source `9e9c5ccf`, icon v3 base `33a0bd39` and its 4K `a05ad363` (each registered in BOTH views), and icon v3's DELIVERABLES card re-added as `litedesignz-icon-500x500-v3-card2` (the old card was cleared 11-27 10:44 and a cleared ID stays hidden). Left out on purpose: the 25 Higgsfield 2K drafts made before each upscale and the 2 widening (outpaint) steps — the same pictures at lower resolution; the style file is a note, not an image (exists, not registered). Backups `.deliverables/manifest.jsonl`, `deliverables.library.jsonl`, `deliverables.store` `.bak-20261128-hfcheck`. Check script + result: `docs/litedesignz/verify/` (`check-all.mjs`, `final.txt`).

## 2026-11-30 additions — 137 LiteDesignz images in both views
- **Saved from Higgsfield ($0, downloads only):** 36 backgrounds `bg-gom-r4-01..36.png` (4096x2323, unaltered 4K upscale jobs)
  and 6 mockups `gom-mockup-1..6.jpg` (3840x2160; #4 portrait 2160x3840; owner's Higgsfield uploads) in
  `W/webdesigner/workshop/hf-litedesignz-gom-r4/`. Job and media IDs: the table below and the DELIVERABLES
  card summaries (`litedesignz-gom-r4-bg-NN`, `litedesignz-gom-mockup-N`). An off-style batch in the same day's Higgsfield
  history was left out on purpose (owner).

| r4 # | Higgsfield 4K job | r4 # | Higgsfield 4K job |
|---|---|---|---|
| 01 | `012f2dc5-c200-4fc3-96ca-8ac99df2cd37` | 19 | `ba5bc3f0-9068-4f4f-b3c7-c020fe4833fe` |
| 02 | `617c2681-9323-46f7-bae9-547a28ac5822` | 20 | `6304fd86-ffe6-44ca-9b3c-967818573b80` |
| 03 | `73b7c3c3-ef64-4f30-aca0-bcfa9cca90dd` | 21 | `df297c23-6f64-403d-98c6-a283ff3fe618` |
| 04 | `1d1495ea-c7e4-4fa9-98b1-7520df3562fe` | 22 | `cfec4e64-b485-40c4-8bef-4e8b1ecc455f` |
| 05 | `9e1341b9-5371-4102-aa28-ccefa91bc883` | 23 | `b848dec1-4d16-444e-a2ed-ace237054dda` |
| 06 | `4c02cb14-268c-4a76-b550-e392fcb0f908` | 24 | `4ec30566-d43f-4c9c-a98c-fb8f45468135` |
| 07 | `3d273317-0639-46bc-b94c-4fdc53b1052d` | 25 | `35c82ee1-ec86-41f0-a153-49f23db66ec7` |
| 08 | `eeccbe6c-ed77-43a7-b907-f401e6e24c60` | 26 | `36dd1507-af5b-48f0-9e05-6dd278b149ef` |
| 09 | `2cdfd457-7c83-498e-a85e-3fa591de5390` | 27 | `97ecd5bc-14e8-4437-8ed7-687d83516965` |
| 10 | `d1089d70-5275-435a-a793-3e0528900f5b` | 28 | `44a24be8-78b0-414c-9238-0c5e68b30705` |
| 11 | `93a10d1f-d140-47ab-9dd4-4d3f59ded64b` | 29 | `9b813517-207b-4e5f-9299-f6e4faea55ee` |
| 12 | `36f9bbc4-8624-430a-905b-a5573bfe5c10` | 30 | `21deff2b-9b37-4f9e-b3f8-a67a62494baa` |
| 13 | `af063d31-b417-495d-bb74-70729b2d32d4` | 31 | `4dce008f-a36d-455c-a86f-a4c747e964e0` |
| 14 | `bfd7cf21-7911-49a2-ae3c-aa2908cc7972` | 32 | `6288d310-ea3c-4d52-bb4f-17611d5fa510` |
| 15 | `0e94394f-8c66-4742-bf9e-c53212d69e20` | 33 | `aa387fd3-c9ec-4698-995f-b60e62fe0e81` |
| 16 | `aa2bb1c7-e3f1-4c66-925d-39cc5f9cae71` | 34 | `ced6a17c-156f-493f-b5a8-514c84f2cac5` |
| 17 | `6177135f-c058-4915-9e82-7725307fad2e` | 35 | `668f6874-6e82-4014-b2d4-d7bac34fd561` |
| 18 | `9559bbe9-c6aa-48f8-a660-9979d7a9210a` | 36 | `c62767c9-7378-4c08-9d9c-668f26181455` |

Mockups (Higgsfield upload media IDs): gom-mockup-1 `3752ccc6-ede9-4be4-9604-1962c2c8661b`, gom-mockup-2 `1ddb823e-47d7-4c46-b0f3-ced7a7a021d6`, gom-mockup-3 `4c853a9f-58de-474f-b4ca-3f51915baa4f`, gom-mockup-4 `7078aabf-93bd-4336-af51-a4083adf6859`, gom-mockup-5 `6d4cbed5-8be3-4a5a-912b-d8ac1421fb21`, gom-mockup-6 `b90955de-f3f5-482a-be84-e24b9ace7e82`.

- **36 separate crops** `W/webdesigner/outbox/litedesignz/gom-r4/bg-gom-r4-NN-3840x2160.png` (centred 16:9, Lanczos; identical
  DELIVERABLES copies in `workshop/hf-litedesignz-gom-r4/crops/`, cards `litedesignz-gom-r4-crop-NN`). Originals unchanged
  (sha256 checked before/after).
- **Count:** 59 + 36 + 6 + 36 = **137 LiteDesignz images in BOTH CENTRAL OUTBOX and DELIVERABLES**, byte-verified by
  page-style ticketed fetch, no duplicates (`docs/litedesignz/verify/check-all.mjs` with the gom-r4 folders added).
  Backups `*.bak-20261130-gomr4`, `*.bak-20261130-gomr4-crops`.
- **Missing DELIVERABLES cards (owner decision pending):** 33 non-LiteDesignz cards vanished after 16 conversations were deleted
  from the page on 11-28 (5:29–7:09 PM) — see `docs/litedesignz/SLIDESHOW.md` "Open".

## Goals (owner, 2026-11-30)
2 of 3 met: **digital downloads** (this line's images) and **memorial slideshow videos** are done. **Reels are next.**

## Slideshow team (memorial videos) — 2026-11-30
Full record: **`docs/litedesignz/SLIDESHOW.md`**. In short: `W/webdesigner/slideshow/gom_build.py` v3 builds a Garden of
Memories memorial video from 1–60 customer photos, every video ≥ 5:00, all 57 backgrounds (`slideshow/bgs/00–56.jpg`,
00 = intro) once each, photos up to 14 s, garden-only scenes fill the rest, customer text (`--text`) as timed cards on garden
scenes only (never over a face), copied exactly. Checker `W/webdesigner/workshop/gom-slideshow/verify_gom.py`; Claude Code
skill `~/.claude/skills/garden-of-memories-slideshow/SKILL.md`. Competitor to beat: MemoryMotionCo (research pointers in
SLIDESHOW.md). Still open: the missing-cards decision. (Song DONE 2026-12-11: gom-music-nostalgic-long.mp3, automatic for every order — see SLIDESHOW.md "Theme music".)

## Rules for this line
- Everything goes through StarNet and the Outbox, registered in both CENTRAL OUTBOX and DELIVERABLES.
- Higgsfield is the tool for upgrading images. Show the credit cost before any Higgsfield job.
- No Bible verses on shop images.
- Agents run unattended inside their caps. Nothing is published to Etsy by an agent.

## Who knows the flagship (2026-11-28)
The note text is kept in `docs/litedesignz/flagship-note.txt`.
- **DESIGNER, PUBLISHER and SCOUT:** a short flagship note was added at the end of each one's `context` doc.
  - How: through StarNet's own routes. `POST /api/save` took it to rev 5763 -> 5764, then a full-roster `POST /api/roster`
    (count 10) followed.
  - Checks: integrity CONSISTENT, and both copies carry the note.
  - Backups: `agent.save.json`, `agent.roster.json`, `authority-seal.json` and `cron.jobs.json`, each with the suffix
    `.bak-20261128-flagship`.
- **NIGHT4CHRIST: held back, not edited.** Its instructions are part of Monday's chain grant fingerprint (`grantDrive …cb99ede2`;
  `GrantedContext.instructionsOf` covers identity, purpose, context and manual). Any dossier edit would make the 03:00 chain run
  without `orchestrator` until the owner re-grants it in SCHEDULES with a desk code.
  - Checked after the edit: its roster row is byte-identical and instructionsOf is still 7,899 characters.
  - NIGHT4CHRIST still gets the style default through DESIGNER's `styles/index.md`. Starmem notes do not reach StarNet agents;
    starmem is Claude Code's memory.
- **SCOUT side effect:** the disabled routine `3d117f09` ("Research Etsy for new product opportunities", grant `connectors`) was
  fingerprinted on SCOUT's old instructions. If it is ever turned back on, re-grant it in SCHEDULES. The chain `ebc4f07d` is not
  affected, because its fingerprint covers only NIGHT4CHRIST.

## Briefs and run helpers
These are copied from the Claude Code session scratchpad into `docs/litedesignz/`:
- `brief-designer.md` and `brief-designer-go.md` (Nov 27 attempt 1)
- `brief-designer-v1-build.md` and `brief-publisher-v1.md` (the Nov 27 build and v1 text)
- `brief-publisher-v2.md` (shop text v2)
- `publisher-reply-v1.txt` and `publisher-reply-v2.txt` (verbatim replies)
- `run-agent.mjs` and `run-agent-text.mjs` (watchdog runners; these read the token from the env and contain no secrets)
- `flagship-note.txt`
