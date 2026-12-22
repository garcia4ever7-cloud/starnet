# LiteDesignz team sync — who does what (started 2026-12-15)

One team, four helpers, one shop. Read this before any LiteDesignz work. Live listings change: re-read them
(`python3 -I ~/starnet/scripts/etsy_read_test.py`, read-only) before acting on the table below.

## Who does what

| Helper | Does | Never does |
|---|---|---|
| **Claude Duet** (owner's browser assistant) | Makes and edits listings in the browser on etsy.com, writes shop text, makes Higgsfield mockups and device scenes (with the owner) | Publish (owner's tap) |
| **Claude Code** (this phone, `~/starnet`) | Builds and repairs tools and StarNet, renders customer slideshow videos in any of the 6 themes (`garden-of-memories-slideshow` skill), makes API drafts with `scripts/etsy_draft.py` when asked, keeps the docs | Publish, spend, touch keys or payments |
| **StarNet** (agents on the phone) | Research (SCOUT, HARVEST), design briefs and Higgsfield prompt packs (DESIGNER), rule checks (QC_EDITOR), listing packets and API drafts (PUBLISHER), weekly report (NIGHT4CHRIST) | Publish, spend outside caps, generate Higgsfield images (credits need the owner's yes per job) |
| **Higgsfield** (owner's account) | Real-photo garden backgrounds, mockups, device scenes; the owner's favourited items are the approved set | Used only by Duet or the owner, or by Claude Code with the owner's yes per job |
| **Owner** | Taps Publish, approves money, prices, Higgsfield jobs and any new product line | — |

The Studio team (STORYWRITER, DIRECTOR, PRODUCER, COPYWRITER, QC_EDITOR's video side) is kept as is for future
YouTube Shorts / reels. Its routines stay OFF until the owner starts that work.

## Live listings (read from Etsy 2026-12-15)

| Listing | What | Price |
|---|---|---|
| 4634585355 | Custom Memorial Slideshow Video (done for you, 48 h) | $200.00 |
| 4635920575 | Memorial Slideshow Backgrounds, 59 garden | $39.99 |
| 4639672419 | Wedding Slideshow Backgrounds, 59 floral garden | $39.99 |
| 4640166209 | Quinceañera Slideshow Backgrounds, 59 floral Mexican garden | $39.99 |
| 4640181405 | Sweet 16 Slideshow Backgrounds, 59 floral garden | $39.99 |

## House rules (every listing)
- **Each pack = 59 light, real-photo garden backgrounds** (3840x2160), delivered as **ONE PDF with a Google Drive link**.
  No ZIPs. Etsy's limit is 20 MB per digital file.
- **Own images per listing.** Each listing has its own original backgrounds and mockups; never reuse another listing's
  images (also on Pinterest pins).
- **Cover = Higgsfield device scene:** the owner's favourited set — green-screen TV, laptop, tablet and phone in a white
  arched courtyard with fuchsia bougainvillea — with that pack's own background on the screens.
- **Style:** light colours; real flowers only (roses, hydrangeas, peonies, bougainvillea…, nothing invented); real-photo
  look, no AI look (no plastic sheen, warped petals, melted text, extra fingers); **5 flowers per template**
  (5 flower kinds per background, e.g. quinceañera); calm open centre for a photo; no text in the art.
- **AI note on every listing** in the description, e.g. "The backgrounds were made with help from AI image tools and
  chosen and checked by LiteDesignz." Owner ticks the AI / "designed by" box in the Etsy form if it shows one.
- **Alt text on every photo — DONE** (all 39 photos across the 4 pack listings, Dec 20); 13 tags (20 characters or less each), title 140 or less, 5-10 photos.
- **Publish is the owner's one tap.** Every helper stops at a checked draft.
- **NEVER the same flowers across listings (owner's standing rule, 2026-12-22).** Every listing and product has its own
  flowers: no two listings share a MAIN flower; only a matching pair of ONE occasion (signs + advice cards) shares one look.
  Before choosing flowers read `FLOWERS.md` (in your `litedesignz/` folder; master `docs/litedesignz/FLOWERS.md`): section 2
  lists what each live listing already uses (Graduation = garden roses, ranunculus, sweet peas; Retirement = pastel meadow:
  delphinium, coral dahlias, chamomile, stock, carnations, gerbera; Quinceañera signs = bougainvillea + alstroemeria + Talavera;
  Sweet 16 pack = peonies), section 3 lists untaken looks, section 4 the real-flower library (light first: season, colour,
  occasion, how it photographs, AI tells). Captions, alt text and descriptions name the listing's OWN flowers only.

How to add a listing: `docs/litedesignz/ADD-A-LISTING.md` (Claude Code skill `etsy-add-listing`; PUBLISHER's
StarNet skill "Etsy draft listings (API)"). Check any listing read-only: `python3 -I ~/starnet/scripts/etsy_draft.py verify <id>`.

## Gaps found 2026-12-15 by `etsy_draft.py verify` (read-only; fix in the browser, Duet's job)
- Alt text: **DONE** (all 39 photos across the 4 pack listings, Dec 20).
- Memorial backgrounds 4635920575 has 4 photos (aim 5-10) and its description still says the set is for weddings,
  sweet sixteens etc. — now that each occasion has its own pack, make it memorial only.
- Custom video 4634585355: ~~its instant download is a PNG instruction sheet~~ (re-read 12-22: it is a PDF; a new 4-page theme-aware instruction PDF is prepared with the listing update).
- Pinterest pins week-of-2026-12-14: the wedding and Sweet 16 pins use memorial images and link to 4635920575 — remake
  them from each pack's own images and link to 4639672419 / 4640181405.

## StarNet unattended (status 2026-12-15)
- Weekly chain `ebc4f07d` (Mon 03:00 LA, NIGHT4CHRIST leads, $5 cap, $1 per worker) now runs the **LiteDesignz weekly
  beat**: SCOUT reads the shop copy and saved research → DESIGNER writes a prompt pack/brief (text only) → QC_EDITOR
  checks it against these rules (text only, no image opening) → PUBLISHER writes a listing packet (spec JSON + dry run).
  No images are generated and nothing is sent to Etsy unattended. Old KJV prompt backed up next to `cron.jobs.json`.
- Etsy listing sync: cron every 6 h (`17 */6 * * *`) → `W/agent/etsy-shop/` and `W/publisher/etsy-shop/`.
- Daily prep worker (`~/litedesignz-leads/worker/ld_worker.py`, 07:30) → `Download/litedesignz-daily-report.md`.
- **Blocked:** the direct Anthropic account answered "credit balance is too low" on 12-14 — every agent runs on it,
  so no agent run works until the owner adds credit or picks other models. After the 12-15 dossier edit the chain's
  `orchestrator` grant must be re-ticked in SCHEDULES (desk code, owner).

## The pack pipeline (2026-12-21) — tools every helper and agent uses, $0, no Etsy writes
- **Research:** `python3 -I ~/starnet/scripts/litedesignz_market.py` → `W/scout/litedesignz/market/market-YYYYMMDD.{md,json}`
  (Etsy's own search data: active listings, prices, favourites, share under 1 year old; ranked, thin markets flagged).
  12-21 result: Graduation slideshow is the next pack (median $35, 164 competitors, 72% new). Our $39.99 sits above the
  wedding/Sweet 16 75th percentile — price is the owner's call.
- **Prompts:** `python3 -I ~/starnet/scripts/litedesignz_prompts.py --occasion Graduation` → 59 unique house-style prompts
  in `W/webdesigner/litedesignz/<slug>-garden/` (5 real flower kinds each, no text). DESIGNER: run this, do NOT type
  59 prompts (that spent $0.65 of the $1 cap on 12-21). Generation needs the owner's yes: quote 0.75 credits/image on
  Higgsfield `nano_banana_3` default resolution (≈44 for 59; 4K not quoted).
- **Pack:** `python3 -I ~/starnet/scripts/litedesignz_pack.py build --bgs DIR --occasion X [--drive-link URL] [--cover PATH] --register`
  → QC (16:9, ≥3840x2160, light, near-duplicates incl. mirrored), 3840x2160 exports for Drive, 4 brand listing images
  with alt text, the ONE PDF (clickable Drive link), title/description/13 tags, spec + `etsy_draft.py --dry-run`, Central
  Outbox registration, `report.json` with READY or the exact blockers. Brand rules: `BRAND.md`. Test:
  `python3 -I ~/starnet/scripts/test_litedesignz_pipeline.py`. Not checked by code: text in the art, AI look → QC_EDITOR by eye.
- **Draft:** `etsy_draft.py draft <spec> ` only with the owner's yes (OAuth valid, scopes listings_w/listings_r/shops_r).

## Product workflow v2 (2026-12-21) — idea to verified Etsy DRAFT, $0, agents do the work
- **0 Inventory (no duplicates):** `scripts/litedesignz_inventory.py` (also runs after every 6-hourly `etsy_sync.py`) →
  `etsy-shop/inventory.{md,json}` in 8 workspaces. Before making anything: `litedesignz_inventory.py check "<occasion>" "<type>"`
  (exit 3 = already sold). Live 12-21: slideshow backgrounds × wedding, memorial, quinceañera, Sweet 16, graduation,
  engagement; custom memorial video; printable signs × graduation (draft 4645616402).
- **1 SCOUT** validates from `scout/litedesignz/market/*.json` (`litedesignz_market.py`) → `handoff/01-scout-validation.md`.
- **2 HARVEST** decides GO/price/collection → `handoff/02-harvest-decision.md`.
- **3 STORYWRITER** writes the product spec (the wording IS the product) → `handoff/03-spec-final.json`.
- **4 DESIGNER's tool** `scripts/litedesignz_signs.py build SPEC --out W/webdesigner/outbox/litedesignz/<slug>` → 4 print PDFs
  (8x10…18x24, 300 DPI, one sign per page) + print guide + 5 listing images with alt text. Backgrounds packs: `litedesignz_pack.py`.
- **5 COPYWRITER** returns title/description/13 tags JSON; **6 QC_EDITOR** inspects files and images (verdict + findings);
  a human/lead rules on any QC finding in writing.
- **7 PUBLISHER** runs `inventory check` → `etsy_draft.py draft SPEC --dry-run` → `draft SPEC` (ONCE) → `verify ID SPEC`.
  The tool refuses a second draft of the same spec or any title already in the shop; `update ID SPEC` (drafts only) and
  `resume ID SPEC` (finish failed uploads) recover. It cannot publish. The owner taps Publish.
- Run any agent step for real: `node scripts/litedesignz_agent.mjs <agent> PROMPT OUTDIR [--provider codex --model gpt-6-luna]`
  (isTask + roster system; $0.01 watchdog; Codex runs book $0). Signs are a typography product: "no text in the art"
  governs the photo backgrounds (SCOUT/HARVEST 12-21).
- **Next products (data `scout/litedesignz/market/new-categories/`):** Retirement party signs (12,384 listings, median $9.52,
  new occasion), Bridal shower signs ($11, pairs with the wedding pack), Sweet 16 / Quinceañera signs (pair with live packs).
  Each is one new spec for `litedesignz_signs.py`.

## Autonomous business operator (2026-12-22) — one command runs a whole cycle
- `python3 -I ~/starnet/scripts/business_operator.py cycle --business litedesignz` — code holds the plan, state and gates; agents
  do the judgement: inventory → SCOUT research → HARVEST strategy → STORYWRITER spec → template build → DESIGNER review → code + QC_EDITOR
  QC → COPYWRITER listing (+ house rules, duplicate check) → decision (APPROVAL-PACKET.json, stops) → learn (business memory).
- Watch: `W/agent/business/litedesignz/cycles/<id>/STATUS.md` (+ gates/, out/, log.txt). Resume: `resume --cycle <id> [--from <stage>]`.
- A failed gate goes back to the agent that owns it with exact findings; layout faults stop for a person; after the retry limit the cycle
  stops with `needs_person`. Business memory every SCOUT/HARVEST reads first: `W/agent/business/litedesignz/knowledge/knowledge.md`
  (past cycles + live views/favourites; `business_operator.py performance` refreshes it).
- Authority: the cycle never spends, never touches Etsy, never decides a price. It ends at `awaiting_owner_approval`, with
  `REPORT.md` + `APPROVAL-PACKET.json` in the cycle folder and the product registered in the Central Outbox (visible at once).
- Owner loop: `business_operator.py digest` (also `Download/litedesignz-operator-digest.md`); after publishing a cycle's product,
  `record-outcome --cycle <id> --listing <id>` so its views feed the next decisions. `resume ... --feedback "text"` hands a person's
  correction to the stage it resumes from. Weekly run: `scripts/business_operator_scheduled.sh` → `business_operator.py auto` (finishes a
  cycle that was interrupted or blocked before starting a new one; the crontab line is the owner's to add). Verified under a cron-like
  empty environment 12-22 (env loaded, Etsy read, real SCOUT run, exit 0).
- Safety: one cycle per business at a time (lock); a down station or unsettled spend receipts stop the cycle as `blocked`
  without burning retries; a stage killed mid-run is detected and re-run on resume.
- Profile (brand, templates, agents, publish policy): `~/starnet/businesses/litedesignz/profile.json`. Skill text: library skill
  `autonomous-business-operator` (loads at the next sidecar restart).
- **12-22 upgrades:** (1) a SECOND PRODUCT LINE — `advice-cards`: fill-in advice/wishes cards (2-4 designs, 5x7 + 4x6 + US Letter
  two-per-page with crop marks) + a matching 8x10 table sign, same garden style, 5 PDFs, Etsy category 1350; cards and signs of one
  occasion name each other when the other is LIVE. `cycle --type advice-cards` asks for that line. (2) `auto --count N` makes N
  products in one run (wrapper: `BO_COUNT=N`). (3) The owner approves with ONE command:
  `business_operator.py approve --business litedesignz --cycle <id> --i-approve [--price 9.99] [--publish]` = draft → verify →
  (publish) → read-back → outcome recorded; agents and Claude never run it on their own. (4) Sales learning: per-listing order and
  revenue totals (never buyer names or addresses) start flowing into the business memory after the owner's next `etsy_draft.py login`
  (it now asks for transactions_r; until then the operator says so).
- **Price rule (owner, 12-22):** HARVEST recommends, then code sets the final recommendation: the LIVE price of the same product type
  when the shop sells one (sign bundles = $8.99, listing 4645616402), otherwise HARVEST's number rounded to the nearest .99 inside the
  template band. REPORT.md shows HARVEST's number and the rule. `approve` refuses a packet price the rule disagrees with until the
  owner passes `--price` explicitly.

## Custom slideshow orders in ANY theme (2026-12-22) — read `SLIDESHOW-THEMES.md`
- The custom video (4634585355) can be made in all six themes: Memorial, Wedding, Quinceañera, Sweet 16, Engagement,
  Graduation. Each theme uses that pack's own 59 backgrounds and a text style matched to the pack; memorial looks exactly
  as approved. Builder `gom_build.py` v8 `--theme`; one order = `gom_order.py init` → `proof` → the owner's yes →
  `render --owner-approved` (independent check `verify_gom.py` v6 included). Song: gom-music-nostalgic-long, automatic.
- Who: NIGHT4CHRIST collects the order (skill "Route a LiteDesignz slideshow order") → DESIGNER builds it (skill
  "LiteDesignz slideshow order (any theme)") → PUBLISHER writes the delivery note → the owner delivers. Claude Code repairs
  and can also run the same three commands. Nothing goes to Etsy or the customer from StarNet.
- The listing update (Theme dropdown via Etsy personalization, new photos per theme) is PREPARED, not live — the owner
  says yes after the samples (`Download/litedesignz-video-samples/themes/`).

## What Etsy's API can and cannot do (checked in Etsy's own OpenAPI spec, 2026-12-22)
- CAN (scripts/etsy_draft.py): drafts, title/description/tags, photos + alt text, PDF files, personalization questions
  (the theme dropdown), verify, publish (owner's yes only).
- CANNOT: the **"made with AI" / AI generator choice** (no field to set or even read — only who_made/when_made exist) and the
  **shop icon / banner** (updateShop takes only title, announcement, sale messages). Those are the OWNER'S taps in the Etsy
  app / listing editor `https://www.etsy.com/your/shops/me/listing-editor/edit/<id>`. Never report them as done from the API.
- Etsy's read-back HTML-escapes text (an apostrophe comes back as `&#39;`); etsy_draft.py unescapes before comparing.
- Before Monday's chain: `node ~/starnet/scripts/routine_grant_check.mjs` (also runs Sundays 18:00; report in
  NIGHT4CHRIST's `litedesignz/routine-grant-check.txt`). LAPSED = the owner re-grants in SCHEDULES; changing NIGHT4CHRIST's
  dossier, model or the routine's prompt makes it lapse.

## Next work
1. Owner: add Anthropic credit (or choose a model plan), re-grant the chain.
2. Duet: alt text on all 5 listings; memorial pack to 5+ photos and memorial-only text; custom video download as PDF.
3. Duet/owner: remake the wedding and Sweet 16 pins; next week's pins from each pack's own images.
4. StarNet (Mon chain): next occasion pack brief (graduation, baby shower, anniversary…) chosen from SCOUT's evidence.
5. Later: reels team (Studio crew) for YouTube Shorts from the packs and the slideshow samples.
