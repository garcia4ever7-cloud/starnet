# StarNet handoff — read this first (updated 2026-11-28, end of session c2fcd585; the owner will /clear)

Phone station (Galaxy Z Fold 8, Termux, F-Droid build). Live data: `~/.local/share/StarNet/workspaces/` (W).
Repo `~/starnet` is PUBLIC on GitHub — push only with the owner's yes for that push. Never print keys or tokens.

## START HERE (2026-12-21 end of paid session) — the one-screen summary; details in the dated blocks below
- **Repos & branches.** Docs/scripts: `~/starnet`, local branch `feat/harness-backend`; everything safe from 2026-12-21 is PUSHED to
  GitHub `origin/feat/harness-backend-station-20261124` (fast-forward, no force). Two commits stay LOCAL ONLY on purpose:
  `32afbe2b7` (Etsy audit JSON, private business data) and `e1488c0cd` (third-party Lambda pages) — never push them (repo is PUBLIC).
  Live code: `~/starnet-next`, branch `phone-port-v0.15.4` → pushed to GitHub `origin/phone-port-v0.15.4` (checkpoint media fix
  196e1d034 + bug record b945294fe). Left uncommitted on purpose there: the GPT-4o reviewer edit in `sidecar/index.js` (owner decision).
- **Runtime.** Sidecar PID 19294 (launcher 19271) runs `~/starnet-next` (`readlink /proc/<pid>/cwd`), health ok, ARMED,
  `.spend-pending` 0. Restarted 2026-12-21 (owner-approved) → checkpoint fix live (DESIGNER/NIGHT4CHRIST writes 0.2-0.3 s).
- **Etsy (shop LiteDesignz 68905930).** OAuth scopes `listings_w listings_r shops_r` (no `shops_w`). `scripts/etsy_draft.py`:
  draft / update / resume / replace-assets / verify / publish (`--owner-authorized`, verify first), duplicate guard + ledger
  `W/.etsy-drafts.jsonl`, retries. Inventory: `scripts/litedesignz_inventory.py` (+ every 6 h via `etsy_sync.py`).
- **LIVE PRODUCT:** listing **4645616402** "Graduation Party Sign Bundle" (v2 garden florals, $8.99), ACTIVE since 2026-12-21,
  https://www.etsy.com/listing/4645616402/graduation-party-sign-bundle-class-of. **+3 agent-made products LIVE since 2026-12-22
  ~03:25 PST (owner's "publish ... do it now"):** 4646150293 retirement signs $8.99, 4646142668 quinceañera signs $8.99,
  4646152787 retirement advice cards $4.99 — each with 2 Higgsfield scene photos (see CURRENT STATE). Shop: 11 active, 0 drafts.
  **Since 12-22 ~05:15 every listing wears its OWN flowers** (owner's standing rule): Graduation = garden roses (unchanged);
  Retirement signs + cards = "pastel meadow" (delphinium, coral dahlias, chamomile, stock, carnations, gerbera); Quinceañera =
  "bougainvillea & Talavera". Read `docs/litedesignz/FLOWERS.md` before making anything.
- **Workflow (reusable):** TEAM-SYNC.md "Product workflow v2": inventory check → SCOUT → HARVEST → STORYWRITER spec →
  `litedesignz_signs.py` (v1 gold / v2 `--style garden --art ...`) → COPYWRITER → QC_EDITOR → PUBLISHER draft → owner yes → publish.
  Agents run for real via `scripts/litedesignz_agent.mjs` (Codex runs book $0). Tests: `python3 -I scripts/test_litedesignz_pipeline.py`.
- **AUTONOMOUS BUSINESS OPERATOR (2026-12-22):** `python3 -I scripts/business_operator.py cycle --business litedesignz` runs a full
  cycle with the real agents ($0, Codex) and stops at `awaiting_owner_approval` (never touches Etsy/money/prices). Profile
  `businesses/litedesignz/profile.json`; cycles + REPORT.md + APPROVAL-PACKET.json under `W/agent/business/litedesignz/cycles/`;
  memory `.../knowledge/knowledge.md`; digest `Download/litedesignz-operator-digest.md`. (The retirement + quinceañera sign
  products that waited here were PUBLISHED 2026-12-22.) Weekly cron line is installed (owner, 12-22 02:14; first fire Wed 12-23 04:10).
  Run it from Claude Code only with `~/.config/starnet/env` loaded (else every agent run = "forbidden token").
- **Dependability checkpoint (2026-12-22 evening):** atomic state writes, PID-reuse-proof lock, `auto` resume-first mode, market text
  cleaned before agents read it, digest no longer overwritten by tests. Engine tests 41/41, pipeline 16/16; wrapper verified under a
  cron-like empty environment; cycle products verified in the OUTBOX page (22 rows). Local backups: `/sdcard/Download/starnet-backups/20261222/`
  (git bundles of both repos + business state + the paid flower art, with SHA256SUMS). Ready-to-push branch `safe-push-20261222`
  (held commits excluded) — NOT pushed: owner's yes needed.
- **GitHub after the 12-22 night push (verified with `git ls-remote`):** `feat/harness-backend-station-20261124` = 4d494123d (fast-forward
  from 5ae105cea, cherry-picked from local `feat/harness-backend`, held commits 32afbe2b7/e1488c0cd excluded, secret scan clean);
  `phone-port-v0.15.4` = a7bd265bd (skill docs only). The local branch `safe-push-20261222` is what was pushed; build the next push
  the same way (cherry-pick onto `origin/feat/harness-backend-station-20261124` in a worktree), never push `feat/harness-backend` itself.
- **10x upgrade (2026-12-22 night, PUSHED with the owner's "make things 10 times better then push"):** second product line
  `advice-cards` (fill-in cards 5x7/4x6/US Letter two-copies-per-page + matching 8x10 table sign); `auto --count N` batches;
  owner's ONE command `business_operator.py approve --business litedesignz --cycle <id> --i-approve [--price X] [--publish]`;
  sales totals once the next Etsy login grants transactions_r; one review picture per waiting product in Download/.
  ~~THREE products now wait for the owner~~ → all three PUBLISHED 2026-12-22 (listings above). Waiting now: graduation ADVICE
  CARDS (cycle 20261222-024522, $4.99, pairs with 4645616402) — see CURRENT STATE.
- **2026-12-22 (later): custom slideshow videos in ANY theme** — builder v8 `--theme`, six 1080p samples (verify PASS) in
  `Download/litedesignz-video-samples/themes/`, listing 4634585355 update PREPARED (Theme dropdown, 9 new photos, PDF) — apply only on
  the owner's yes; **owner re-grants chain ebc4f07d before Mon 12-28 03:00.** Details: CURRENT STATE, first block.
- **2026-12-23: LIVE-STREAM Blender skills** — 17 EL4CTEO skills + `livestream-blender` entry skill + `blender-to-ai-video`
  (grey-clay blocking → Seedance on Higgsfield) + automatic Blender 5.3.1 in cloud sessions, LIVE-STREAM master 8c4acb4.
  Claude Duet: plugin "LIVE-STREAM Blender" 1.0.0 (9 skills) uploaded 12-23 02:45, listed in Duet as `livestream-blender:*`;
  **1.1.0 (10 skills) waits in `Download/livestream-blender-plugin.zip` for the owner's re-upload.** Not yet run in a real
  cloud session. Details: CURRENT STATE, first blocks.
- **2026-12-23: LIVE-STREAM knight memory** — `07-LLM/knight-memory/` (phone copy `/sdcard/Download/LIVE-STREAM-synced/07-LLM/
  knight-memory/`): the knight's memory for the Bible-teaching stream (owner's core rule first, whole KJV exact, 24 objections,
  GodLogic notes + 39-video list, the owner's research brief). Loader OFF until go-live. LIVE-STREAM master 656fb9f. Its
  README opens with "Where we left off". Gemini video-watching route: researched, waits for the owner's yes (nothing installed).
- **Next session:** shop LOGO — brief `docs/handoffs/2026-12-21-next-session-shop-logo.md`. Other open items: owner ticks Etsy's AI
  box on 4645616402 if shown; next sign sets (Retirement / Bridal shower); weekly chain prompt could adopt the workflow (re-grant needed).

### 2026-12-22 night — "make things 10 times better then push" (owner's request; $0, no restart, nothing sent to Etsy)
- **What changed (commits a76a2af32, ab51fc442, e6f463592 + this handoff; live tree a7bd265bd):**
  1. Second product line **advice-cards** — `litedesignz_signs.build_garden_cards`: 2-4 fill-in card designs (ruled or numbered
     lines, sign-off line) on the three paid floral layers, panels sized from each layer's measured open space; PDFs 5x7 + 4x6 (one
     card per page) + US Letter landscape (one page per design holding two copies, crop marks only on outer edges) + 8x10 table
     sign + print guide = 5 files; 5 listing images. Etsy category 1350 (what 25 of the top 50 "retirement advice cards" use,
     probed). Engine: every gate/reviewer prompt/listing fact comes from the template's builder; `--type advice-cards` focuses a
     cycle; cards and signs of one occasion name each other only when the other is LIVE; inventory classifies advice-card listings.
  2. `auto/cycle --count N` (wrapper `BO_COUNT=N`): N products per run, own folder each, stops at the first needs_person.
  3. `approve` — the owner's one command: draft → verify → (publish) → read-back → outcome recorded. Refuses without
     `--i-approve`; resumable (failed uploads → `etsy_draft.py resume`; a verified draft is published later with `--publish`);
     never a second draft; `--price` refused once a draft exists. Output strings checked against etsy_draft.py's real prints.
     NOT run live (it would touch Etsy) — tested with a mocked Etsy only.
  4. Sales: `performance` adds per-listing orders/units/revenue from receipts (no buyer fields stored). Probed 12-22: receipts answer
     403 "requires scope: transactions_r"; `etsy_draft.py` SCOPES now asks for it at the NEXT login (token refresh unaffected).
  5. `REVIEW.jpg` per waiting product (title, price, the 5 listing images, the approve command) + Download copy (real workspace only);
     made for all three waiting products. Print guide shrinks to fit; contact sheet keeps each page's shape.
- **Proof run:** cycle `20261221-194936` (`cycle --type advice-cards`): SCOUT 4 candidates → HARVEST retirement advice cards $4.99 →
  STORYWRITER 4 designs (Good Advice, Best Wishes, Fresh Ideas [numbered], More Joy) + table sign "Share a Thought" → DESIGNER PASS →
  QC_EDITOR FAIL once: it expected two DIFFERENT designs per US Letter page — the facts never said "two copies of one design", so
  they now do (qc-facts layout line, QC note, listing facts, guide) → resumed from create → DESIGNER PASS, QC PASS, listing PASS,
  packet, Outbox 11 entries. 8 runs, $0. Title "Retirement Advice & Wishes Cards Printable Set, 4 Designs".
- **Tests:** engine 69/69, pipeline 22/22. Station: class-loadouts 2656 OK, prefix-lanes 21635 OK, skill-market-tools OK;
  `prefix-lanes.e2e` red on this phone ("sidecar became healthy but did not serve a boot token" — Android local-peer token
  refusal at boot, before any skill text is read; environmental, not from this change).
- **Open / owner:** approve or reject the 3 waiting products (pictures in Download/); `etsy_draft.py login` once to grant
  transactions_r; crontab line (optionally `BO_COUNT=2`); sidecar restart so agents load the updated operator skill.
- **Next 3 steps:** (1) owner reviews the 3 pictures and runs `approve` for the yeses; (2) after the first sales scope login, run
  `performance` and check the receipts shape against the defensive reader (first real answer not yet seen); (3) next lines:
  matching advice cards for graduation (pairs with live listing 4645616402) via `auto --type advice-cards`.

### 2026-12-22 evening — dependability checkpoint (no push, no restart, no spend)
- **Found and fixed (each with a test):** (1) the test suite copied a FAKE digest over the owner's `Download/litedesignz-operator-digest.md`
  (it showed a test cycle) — digest now only leaves the real workspace; real digest regenerated. (2) `state.json` and other state files
  were rewritten in place — a crash mid-write could make a cycle unresumable — now temp+fsync+rename everywhere. (3) the lock trusted a
  bare PID (Android reuses PIDs) — now PID + kernel start time. (4) the weekly run would strand an interrupted cycle — `auto` resumes
  interrupted/blocked cycles first (never needs_person / awaiting approval). (5) other sellers' titles/tags flowed raw to SCOUT (shell
  tools) — now cleaned + named as data. (6) profile wording implied auto_within_policy could publish — documented as report-only.
- **Verified live:** wrapper under `env -i HOME PATH SHELL` (cron-like) with `BO_UNTIL=research`: env loaded, Etsy read, `auto` started a
  cycle, real SCOUT run 10/10 tools $0, in-flight products skipped, exit 0 (test cycle `20261221-191444` left `stopped_at_research`, never
  auto-resumed). OUTBOX through the real page: 22 rows for the two cycle products; agent config fingerprint unchanged; no browser left.
  `git fsck` clean on both repos.
- **Backups (local, owner's phone storage):** `/sdcard/Download/starnet-backups/20261222/` — incremental git bundles (local-only commits on
  top of the GitHub tips: restore with `git clone`/`git fetch <bundle>` after fetching GitHub), business state tarball, the 3 paid 8K art
  layers, SHA256SUMS, README. The bundle includes the two held private commits (Etsy audit JSON, Lambda pages) — that is why it stays
  local; never upload it to the public repo.
- **Push prepared, not done:** `~/starnet` branch `safe-push-20261222` = GitHub `feat/harness-backend-station-20261124` + this session's
  safe commits (cherry-picked, held commits excluded, scanned). On the owner's yes:
  `git -C ~/starnet push origin safe-push-20261222:feat/harness-backend-station-20261124` (fast-forward) and
  `git -C ~/starnet push origin phone-port-v0.15.4` (live code: skill commits d8803676d, 0cbd9c7a2).

### 2026-12-22 — autonomous-business-operator built, two real cycles run to the owner's approval line ($0)
- **Engine** `scripts/business_operator.py` (+ `businesses/litedesignz/profile.json`, `scripts/business_operator_scheduled.sh`,
  tests `scripts/test_business_operator.py` 32/32): inventory → SCOUT → HARVEST → STORYWRITER → template build → DESIGNER → code
  gates + QC_EDITOR → COPYWRITER → decision (APPROVAL-PACKET, Outbox registration, REPORT.md) → learn. Routing by kind (wording →
  STORYWRITER, listing → COPYWRITER, layout → person); minor points + listing-image polish after 3 QC rounds → owner's report;
  reviewer "missing file" claims checked against its inputs; lock; preflight; interrupted-stage recovery; resume --from/--feedback;
  in-flight duplicate refusal; inventory-proven cross-sell line; digest; record-outcome; views/day learning.
- **Cycle 1** (retirement signs, 20261221-160951): long, because every round exposed a real defect, each now fixed + tested —
  stale files across retries, layout vs wording routing, "Kind Words" read as one word (script now set word by word: gap 1 px →
  41 px), italic line overflow, flowers ghosting through panels (now opaque), overlapping cover (negative gap), contact-sheet
  misreads, detail caption clipping/crop, unbalanced grid, a reviewer's false "files missing" claim. Final: DESIGNER PASS, QC PASS,
  awaiting owner. 39 agent runs, $0.
- **Cycle 2** (quinceañera signs, 20261221-182236): from scratch, untouched — every stage passed FIRST TRY, 0 retries, 6 agent
  runs, $0, ~16 min; SCOUT skipped retirement (in flight); HARVEST used a .99 price point.
- **Library skill** `~/starnet-next/sidecar/skills/library/autonomous-business-operator.md` (commit d8803676d) — parsed by StarNet's
  own catalog (76 skills); LOADS AT THE NEXT SIDECAR RESTART (owner's yes). Station tests: bundle-source-integrity 29, class-loadouts
  2656, catalog suites — all OK.
- **Owner actions to make it run itself:** (1) add the weekly line: `(crontab -l; echo "10 4 * * 3 $HOME/starnet/scripts/business_operator_scheduled.sh litedesignz") | crontab -`;
  (2) restart the sidecar when convenient (loads the skill); (3) review/approve the two packets; after publishing run
  `business_operator.py record-outcome --cycle <id> --listing <id>`; (4) Etsy re-login with `transactions_r` to learn from sales.
- Live sign bundle 4645616402 could get the same quality upgrades (opaque panels, word gap, honest cover) — owner's call (live listing).

### 2026-12-21 evening — logo work finished locally; DESIGNER got a brand system + self-checking layout (nothing live changed)
- **Logo concepts (free session):** all 9 files were ALREADY in MY WORK → DELIVERABLES (run logo-deliverables-20261221, kept; checked once
  through the real page: 9 cards, every file HTTP 200 and byte-equal to disk). Not re-registered (would duplicate). Review: not shippable —
  concept 1 clipped wordmark, concept 2 wordmark collides with the photo, concept 3 (the "final" exports) has a stray blob over the
  tagline; all use Cormorant/pale gold, not the live brand.
- **NEW `scripts/litedesignz_brandmarks.py`** ($0, owner's paid flower layers): shop icon A (LD monogram + roses), B (script name + roses),
  C (drawn laurel crest + script L) + 3360x840 banner, 500/1000 exports + 48 px proofs, and a design GATE per option (text inside safe
  zone/round crop, no collisions, text clear of flowers AND drawn decoration <=2%, contrast >= 4.5:1). Result: 4/4 PASS (old concepts:
  3/3 visibly defective). The gate caught real faults (B wordmark on flowers; white on light caramel 2.9:1) and one gap of its own
  (drawn dots invisible to it) that was fixed.
- **DESIGNER style library:** `W/webdesigner/styles/litedesignz-wedding-stationery.md` (+ index row; copy in docs/litedesignz/): palette,
  fonts, rules, the two tools, the gate. **DESIGNER ran it end-to-end itself** (codex, run dfb8126b, 12/12 tools, $0): built the set into
  `W/webdesigner/outbox/litedesignz/brandmarks-designer-20261221/`, analysed the images, wrote RECOMMENDATION.md (C crest; runner-up A).
  Files registered in Central Outbox (manifest, 15 entries).
- **Blocked by rule (not by a bug):** DELIVERABLES cards come only from the deliverable store (token route `POST /api/deliverables/register`
  or the Workshop keep lifecycle) and Workshop builds; an agent's `deliverable_note` from `/api/run` lands only in runs.jsonl. The owner
  forbade Claude handling the token, so the new brand marks are NOT in DELIVERABLES — owner can register from the page, or a Workshop build.
- **Finding for the live sign bundle 4645616402:** its "CLASS OF 2027" pills are white on caramel #B98F62 = 2.9:1 (below 4.5). Fix = deep
  caramel #8B633E (4.9:1); needs a rebuild + the owner's yes to replace the live listing's assets.
- Next: owner picks the icon (A or C) + banner; the Etsy logo method is still unresearched (token has no shops_w) — see the logo brief.

## CURRENT STATE (updated 2026-12-22 ~02:25 PST — re-check live before acting; read-only checks listed under "Verify")
See `docs/handoffs/2026-12-21-starnet-handoff.md` for the full Dec 21 session handoff.

### 2026-12-25 ~05:30 PST — KNIGHT v2 ("make 100 times better", owner): deeper research + 9 show features ($0; nothing pushed/streamed; no restart)
- **Report v2:** `docs/live-stream/KNIGHT-LIVE-SETUP-RESEARCH.md` (§0 final verdict; copy in Download) + NEW
  `docs/live-stream/STARNET-KNIGHT-ROUTINES.md` (show prep, post-show learning loop, health, clip requests — designs only).
- **Research (primary sources):** YouTube monetization page — "Generic or Repetitive Content", "AI Personas Related to Sensitive
  Topics" (health/legal/finance/politics; religion not listed), live streams included; AI disclosure only for realistic
  content. Free key-less probe: REST `liveChat/messages/stream` exists and answers a JSON array. Landscape: Neuro-sama is the
  only AI VTuber near 1M (285 listed); AI Jesus Twitch precedent; Japan/China/Korea scanned (no better open runtime).
- **Built (LIVE-STREAM scratch clone, branch `phone-dataplane-20261225`, v2 commit on top of d1d1218, NOT pushed):**
  instant pre-verified answers (`07-LLM/knight_answers.py` + phone embedder `embedder.py`, MiniLM int8 in `~/knight-live/models/minilm`;
  held-out 24/34 right, 0 wrong); quiet-time segments (`show_director.py`); viewer memory (`viewer_memory.py`, counts/dates only);
  triage (duplicates, 3-strike trolls, stated objections count); graceful model outage; sentence-by-sentence voice;
  streamList chat reader (`--stream`, mock-tested only); StarNet bearer (`llm.api_key_env`); eval harness (`eval_knight.py` +
  held-out set); service manager `05-PLAYOUT/phone_services.sh` (PID files, no pkill, RAM guard); compositor scales the glow once.
- **Tests:** test_knight_show 34/0 (new), test_live 31/0, test_knight_memory 23/0, test_jobctl 28/0.
- **Rehearsal 2** (no model on purpose): see report §4b. Phone bottleneck = compositing (~3 cores), not encoding.
- **Commit:** LIVE-STREAM scratch clone `~/knight-live/LIVE-STREAM-work` branch `phone-dataplane-20261225` = `8d71e8e` (v2) on `d1d1218` (v1),
  secret scan clean, **NOT pushed**. Compose fix measured: 7.08 s sentence 9.4 s → 4.1 s, frames bit-identical (PSNR inf).
- **Rehearsal 2 MP4:** `Download/knight-rehearsal2-phone-20261225.mp4` (127.5 s): Daniel #1, Grace thanked (model down), Tom #17,
  troll blocked, Ben #1, Ana duplicate skipped, Aisha waits, segment queued; transcript clean, refs spoken "chapter … verse …".
- **Servers: all STOPPED** at the end (`05-PLAYOUT/phone_services.sh status all` → stopped; RAM back to ~3.1 GB free).
- **Next 3 steps:** (1) owner: push yes/no + `block_controversial: false`; (2) owner: brain route (StarNet `/v1` key + restart)
  then `07-LLM/eval_knight.py --model` on 2–3 models (cents) and pick by score; (3) owner: YouTube API key + unlisted test →
  real-chat rehearsal to a file (`chat.method: stream`).

### 2026-12-25 ~04:40 PST — KNIGHT LIVE-STREAM: deep research + phone build (owner's mission; $0; nothing pushed/streamed; no restart)
- **Report:** `docs/live-stream/KNIGHT-LIVE-SETUP-RESEARCH.md` (copy `/sdcard/Download/KNIGHT-LIVE-SETUP-RESEARCH.md`):
  ranked top 5, architecture, StarNet plan, costs, first 3 steps. Verdict: keep LIVE-STREAM, graft parts from AITuber OnAir
  (comment triage, viewer bonds), Lumi_Nox (SQLite viewer memory), ARTI (sentence-safe caps, thanks-once); no GPU host needed
  for a masked knight. "Kira" and "LiveVTuber Stage" do not exist; MoltStream is Kick-only, stale since 04-10.
- **Installed on the phone (all in `~/knight-live/`, outside every repo):** `pkg` python-onnxruntime + espeak (5 new packages,
  0 upgraded); venv `.venv` with kokoro-onnx (2 Android fixes in the venv: phonemizer dlinfo → /proc/self/maps, speed dtype);
  Kokoro-82M int8 + voices; whisper.cpp + base.en (checker); llama.cpp `llama-server` + Qwen3Guard-Gen-0.6B Q8 + Qwen3-1.7B Q4
  (stand-in only). `knight_voice_server.py` = OpenAI-style voice on :8880. **All servers STOPPED** at the end (RAM back to 4.1 GB).
- **Verified [ran it]:** HW encode 720p30 8.6× real time (`h264_mediacodec`); Kokoro 3× real time idle, every word right by
  whisper; LIVE-STREAM `09-VOICE/tts.py --backend kokoro` works unchanged against the phone voice; full mock rehearsal on the
  phone (148 s 720p, Super Chats first, guard block, picture + sound checked) → `~/knight-live/out/rehearsal-phone.ts`, MP4 in
  Download (`knight-rehearsal-phone-20261225-before-fixes.mp4`).
- **Found (fix before go-live):** guard labels Quran-vs-Jesus questions *Controversial* → default `block_controversial: true`
  silences the show's topic (owner: set false; Unsafe stays blocked); reply guard on llama.cpp needs `--no-prefill-assistant`;
  45-word cap broke John 1:14; a lone `</think>` was spoken aloud; references read as numbers; YouTube `list` polling ≈ 2.8 h/day
  of free quota (build `streamList`); Android gives Termux 4 cores (mask 0x33) at ~1.4 GHz; a 1.7B on-phone brain answered in
  Dutch → the brain must be a cloud model (Haiku 5.5 ≈ $0.03/h, Sonnet 5.5 ≈ $0.62/h, owner's choice).
- **Code (LIVE-STREAM, NOT pushed):** scratch clone `~/knight-live/LIVE-STREAM-work`, local branch `phone-dataplane-20261225`,
  commit `d1d1218` (voice server, MediaCodec, sentence-safe cap, `</think>` strip, KJV quote verifier, rehearsal patience, brain
  timeout, 5 new tests). Its `origin` now points at GitHub (not the synced folder). The synced folder was not touched.
- **Tests (scratch clone):** test_live 31/0, test_knight_memory 23/0, test_jobctl 28/0, routing_check, validate_config,
  check_knight_memory pass; check_links 57 broken — same before and after (pre-existing).
- **Mistake, no damage:** three `pkill -f`/pattern kills matched their own shell (exit 144); only my own test processes and
  shells died. Use exact PIDs (`ps -eo pid,args | grep "[n]ame"`, then `kill <pid>` in a separate command).
- **Next 3 steps:** (1) owner: yes/no to push `phone-dataplane-20261225` (a branch, not master) + decide `block_controversial`
  and the phone-data-plane rule; (2) owner: brain route — `STARNET_API_KEY` in env + restart (StarNet `/v1`, report §7–8 step 2)
  or a direct-API key for per-reply speed; pick the model; (3) owner: YouTube Data API key + unlisted test broadcast → report
  §8 step 3 (real chat → file, nothing streamed).

### WHERE WE LEFT OFF — 2026-12-23 ~09:00 PST (save-point; the owner paused)
- **Bible research** (MY-BUSINESS `research/bible/`, main b365a05): John 1:18 is done with **P66 only** (μονογενης θεος, 200–225 per
  INTF). Next: read P75, Sinaiticus (01, every hand), Vaticanus (03) and the other 5 (02, 04, 019/L, 032/W, 038/Θ) from the INTF
  NTVMR API **one request every few seconds** (it refused connections after 6 quick ones), then John 1:1c (θεὸς ἦν ὁ λόγος).
- The John 1:18 finding is **not yet in the knight memory** (LIVE-STREAM `07-LLM/knight-memory/`, master 2a3ea5c).
- **Gemini API key (owner, Dec 23, 09:48 PT):** now in `~/.config/starnet/env` as `GEMINI_API_KEY` (typed with read -s; mode 600;
  never printed, logged or committed). **Switched (owner's yes, ~10:10):** the old line is commented out with a dated note, leaving
  one active `GEMINI_API_KEY`, the new key (backup `~/.config/starnet/env.bak-20261223-gemini`, mode 600; it holds every station
  key, so delete it with the old line once the new key is confirmed).
  - Verified: the launchers, `business_operator_scheduled.sh` and `yt-transcript.sh` load the file with `set -a; . env`; a
    launcher-style load now gives the new key (compared by hash). The sidecar's gemini provider reads `GEMINI_API_KEY` first
    (`providers/registry.js`); no other code parses that variable. Both keys list the same 75 models, including
    gemini-flash-lite-latest and gemini-3-flash-preview (free list call, no spend). The 4 gemini-pinned routines are disabled.
  - **At the next StarNet start** (none done; owner's yes needed): the sidecar's Gemini provider uses the new key. Until then the
    running sidecar 31368 keeps the old one. Scripts that load the env per run (yt-transcript.sh) use the new key now.
    Not verifiable without spending: the new project's quota and billing tier.
  - Rollback: restore the backup (or swap which line is commented), then restart with the owner's yes.
  - The `watch-gemini` skill is still not built (it needs the owner's yes).
- **Waiting on the owner:** the ChatGPT chat's text (export zip, pasted text or screenshots).
- **Later (~09:20, owner):** one master prompt drafted, merging both repos: `/sdcard/Download/MASTER-PROMPT-jesus-is-god-bible-research.md`
  (outside every repo; nothing pushed, renamed or reconfigured). Read first: the owner's new files from 08:43, LIVE-STREAM 3b34c94
  (`research/connected-bible-agent-handoff.md`) and MY-BUSINESS c93d653 (`research/bible/00-connected-bible-research-protocol.md`).
- Repos at this save-point: LIVE-STREAM 2a3ea5c, MY-BUSINESS b365a05; on the station branch, the copy of this note is the tip
  (held 32afbe2b7 and e1488c0cd never pushed; feat/harness-backend itself not pushed).

### 2026-12-23 ~08:00 PST — DONE: the knight's live-stream memory (owner's request; LIVE-STREAM pushed; $0; starnet not pushed)
- **LIVE-STREAM f5e014d → 3e8166a → 656fb9f** (fast-forward, `git ls-remote` verified; the phone's synced copy pulled 656fb9f).
  Folder `07-LLM/knight-memory/`. `/sdcard/Download/LIVE-STREAM` is the stale 12-16 original and is not synced; the live phone
  copy is `/sdcard/Download/LIVE-STREAM-synced`.
- Added beside the story thread's (Claude Duet's) files, none of which changed: persona.md + theme.md (the owner's core rule first,
  in the owner's words), objections-qa.md (24 questions), kjv/whole-bible.txt (66 books, 31,102 verses, from open-bibles
  eng-kjv.osis.xml) + 6 subject files + SOURCE.md + variants-gutenberg-10.txt (191 verses), godlogic/videos/ (39 files; main
  arguments TODO), stories/, research/ (the owner's brief on the identity of Jesus Christ + its record; not started),
  index.json, README.md ("Where we left off / how to continue" first).
- Loader `07-LLM/knight_memory.py`, wired into live_brain.py, **OFF** (`brain.knight_memory.enabled` false). The base persona now
  names the owner's knight of The Knight's Watch, not "Sir Verdant".
- Tested: check_knight_memory pass (also against the source file), test_knight_memory 24/24, test_live 26/26, test_jobctl 28/28,
  validate_config + routing_check pass, check_links the same 31 entries as master, gitleaks no leaks, phone_push rules 0 hits.
- Found: Project Gutenberg #10 has typos, modern spellings, "My LORD" at John 20:28 and 135 verses carried into unnumbered
  paragraphs, so the KJV source is open-bibles (Gutenberg kept as the cross-check). YouTube: watch pages load, captions are
  token-gated (0 bytes), then "unusual traffic"; godlogicapologetics.com and podbean are Cloudflare bot checks. None bypassed.
- Not verified: the loader with the real model; whether the safety guard (block_controversial) blocks Bible/Islam talk; the 45-word
  reply cap against quotes. All need the GPU host.
- Video skill research (owner's request, read-only): the best route is Gemini's own YouTube-URL input (public videos; free tier
  8 h/day). Existing GitHub skills either need google-genai (pydantic-core is not on this phone) or browser cookies (rejected).
  Proposed: a new stdlib-only skill beside `watch`. **Waits for the owner's yes and a Gemini key the owner saves; nothing installed.**
- Open TODOs: the list at the top of the folder's README.
- Later (~08:20): the owner's takeover prompt saved as `research/takeover-prompt-my-business-dossier.md` (not run; it names
  MY-BUSINESS research/bible/JESUS-IS-GOD-PRIMARY-SOURCE-RESEARCH.md as the source of truth). The ChatGPT share link could not be
  read (754-byte preview, no messages): waits for an export zip, pasted text or screenshots. LIVE-STREAM now past 656fb9f.
- Later (~08:45, owner: "do what you think is best"): Bible research started in **MY-BUSINESS research/bible (main b365a05)**.
  John 1:18: P66 (200–225, INTF) verified as μονογενης θεος; SBLGNT, WH, Tregelles and NA28 print θεός, RP/KJV have υἱός;
  confidence moderate. The INTF API (ntvmr.uni-muenster.de) refused connections after 6 quick requests: retry slowly. Next:
  P75/01/03 and the other witnesses, then John 1:1c. Pushed from a scratch clone (`git -c credential.helper=store`).
- Next 3 steps: (1) owner: transcripts, screen recordings or a yes to the Gemini route, to fill the GodLogic arguments; (2) GPU host:
  test the guard and the 45-word cap with sample questions; (3) the research brief when the owner says go.

### 2026-12-27 — knight-memory improvement cycle (LIVE-STREAM pushed master e360260, fast-forward 2516c02→e360260)
- **Repo:** LIVE-STREAM master `e360260` (branch `master`, `git ls-remote` verified); both checks pass:
  `python3 _tools/check_knight_memory.py` exit 0; `python3 00-CONTROL/tests/test_knight_memory.py` 24/24.
- **Committed `e360260` (1 file, all `load: no`, loader stays off, nothing outside knight-memory):**
  - `research/README.md`: recorded spot-checks done this cycle, all correct — Qur'an 5:72-75, 4:157-158, 19:35 vs Pickthall 1930
    (api.alquran.cloud/en.pickthall); Nicaea 325 creed ("very God of very God", "begotten not made", "one substance with the
    Father") vs newadvent.org/fathers/3801.htm; Rashi on Isaiah 53:3 vs sefaria.org/api/texts/Rashi_on_Isaiah.53.3. No wrong facts
    found. Unitarian source still open; Colwell/Harner (JSTOR blocked), Maimonides Kings 11:4 censored passage, Epicurus/Lactantius,
    Mackie, Ehrman, and Muslim debaters remain TODO.
- **Spot-checks:** all quotes verified correct; no changes needed to research files. Working tree clean after commit.
- **starnet not pushed** (this cycle's go-ahead covered LIVE-STREAM only). `feat/harness-backend-station-20261124` untouched;
  held commits 32afbe2b7 / e1488c0cd still never pushed. `~/starnet-next` untouched.

### 2026-12-23 ~04:00 PST — DONE: new skill `blender-to-ai-video` + plugin 1.1.0 ZIP (owner's request; LIVE-STREAM pushed; $0)
- **LIVE-STREAM e533001 → 8c4acb4** (fast-forward, `git ls-remote` verified): `.claude/skills/blender-to-ai-video/SKILL.md`
  (scene as a story, the grey-clay blocking prompt, music in the .blend, blocking review + fixes by frame number (frame 505
  example), Claude checking its own renders, exact vs simple geometry, clay clip as Seedance video reference + character
  sheets/tags, the no-blocking comparison, redo only bad sections with 480p drafts, wonky poses copied, the 4 traps, costs
  ($126 Claude usage, 42,000 Artlist credits); the desktop MCP setup kept as optional) + `references/source-transcript.txt`
  (the owner's paste in 11 parts, chapters 1-11, spellings fixed). Adapted to Higgsfield, the knight forms (`first` and
  `ashen` share one shape: never in one clip) and the demon beast. Also `build_plugin.py` 1.1.0 (10 skills; vendored check
  by the VENDORED.sha256 folders, not the `blender-` prefix), pointer rows (livestream-blender SKILL.md, AGENTS.md,
  VENDORED.md), setup.md records the 02:45 upload, CHANGELOG entry.
- **Download:** `livestream-blender-plugin.zip` replaced by 1.1.0 (206,685 B, sha256 0d8c57ca…, built from 8c4acb4) + updated
  HOW-TO. **Owner: upload it once more** (same steps); it should update the existing plugin [Likely: the garden plugin shows
  version 0003 under one plugin id].
- **Tested (phone):** shim 24/24, installer 22/22, two builds byte-identical, `claude plugin validate --strict` passed, 61 skill
  files byte-identical to the repo, a tampered vendored file still stops the build, check_links the same 30, gitleaks clean
  (files, diff, commit), phone_push patterns 0. **Not verified:** the re-upload; the method end to end (cloud render + credits).
- YouTube refused yt-dlp on the phone ("Sign in to confirm you're not a bot"): /learn and /watch could not fetch; not bypassed.
  Higgsfield was read only (`models_explore`: `seedance_2_5` omni_reference ≤10 video / ≤30 image / ≤10 audio refs, 4-30 s,
  480p = draft finalized by `draft_job_id`; default `auto` = Seedance 2.6). No credits spent.
- **Next 3 steps:** (1) owner re-uploads the ZIP; (2) first real use: a video-team thread blocks one knight-vs-demon shot in
  clay with music, Duet writes the prompt, Higgsfield quote → owner decides; (3) the cloud-session Blender checklist (VERIFIED.md).

### 2026-12-23 ~02:56 PST — owner's request: this job's handoff commits pushed the safe way (station 60f206012)
- Copied with `-x` messages onto GitHub `feat/harness-backend-station-20261124` as local branch `safe-push-20261223`: c2a707920 → 1b6d1f48d,
  40fd1aeb4 → 79cb4fcdd, 20a9e7f84 → 25842d27e, bbf3bdded → 60f206012 (**8d956a096 → 60f206012**, fast-forward, no force; `git ls-remote`
  verified). All applied cleanly (`git merge-tree --write-tree --merge-base` + `commit-tree`, no 3.3 GB worktree); handoff.md and CLAUDE.md
  byte-identical to local. Checks: 32afbe2b7 / e1488c0cd not in the pushed history; only handoff.md + CLAUDE.md changed; gitleaks on the
  range "no leaks found"; no private email or key patterns. `feat/harness-backend` itself NOT pushed (held commits in its range).
  `~/starnet-next` untouched (nothing to push). Still local only: this note.

### 2026-12-23 ~02:50 PST — Duet plugin UPLOADED and listed in Duet (owner's check); this job's commits pushed (owner's request; $0)
- **Upload (owner, 02:45 PST):** `livestream-blender-plugin.zip` (sha256 18bcc81a…, built from LIVE-STREAM 6df9758) uploaded at
  claude.ai/plugins. claude.ai shows the plugin "LIVE-STREAM Blender" with 9 skills, and Duet's skill list shows them as
  `livestream-blender:*`. Checked by the owner in claude.ai and in Duet; Claude Code here cannot see the account (no browser connected).
- **LIVE-STREAM 6df9758 → e533001** (fast-forward, `git ls-remote` verified): a CHANGELOG entry recording the upload. No skill file
  changed, so the uploaded plugin still matches master. The skill's `references/setup.md` still lists "the ZIP upload itself" as not
  verified; left on purpose so the upload stays identical to the repo, to be corrected with the next skill change + re-upload. Scans:
  gitleaks no leaks, phone_push key patterns 0 hits; check_links the same 30 pre-existing entries.
- **~/starnet push (owner's request):** `feat/harness-backend` itself is NOT pushed: its upstream range (`origin/feat/harness-backend-20261122`,
  ahead 100) contains the held 32afbe2b7 and e1488c0cd. This job's handoff commits (c2a707920, 40fd1aeb4, 20a9e7f84 + this one) go up
  the established safe way after this note is committed: cherry-picked (`-x`) onto GitHub `feat/harness-backend-station-20261124` as
  local branch `safe-push-20261223`, built with `git merge-tree` + `commit-tree` (no worktree; the station tree is 3.3 GB). Result and
  hashes: the next note (local).
- **Still not verified:** Duet USING the skills in a real task (listed is not used); a real Blender install + render in a cloud session.
- **Next 3 steps:** (1) Duet's next video-team thread runs the setup checklist and commits `.claude/skills/livestream-blender/VERIFIED.md`;
  (2) first real Duet test: ask Duet to plan one knight-fight shot and check that it opens `livestream-blender:livestream-blender` and
  hands the build to a Claude Code cloud session on LIVE-STREAM; (3) with the next skill change: fix setup.md's upload line, rebuild the
  ZIP (`build_plugin.py`) and upload it again. Optional owner taps: `download.blender.org` on the cloud allowlist; `rm ~/.local/bin/claude`.

### 2026-12-23 ~00:40 PST — Blender skills reach Claude Duet (owner: "make sure all skills reach him"; LIVE-STREAM master 6df9758; $0)
- **Research [Certain, Anthropic help center + product page]:** Duet uses the skills/plugins of the owner's claude.ai account (no
  separate Duet setting); one plugin ZIP can bundle many skills (claude.ai/plugins → Add → Upload plugin); Duet can start Claude Code
  sessions. **Duet confirmed from inside (owner relayed):** uploaded account skills reach Duet's main chat and channels; Blender scenes are
  built by Duet's video-team threads = Claude Code cloud sessions on LIVE-STREAM (repo attached to every thread: likely, not verified).
- **LIVE-STREAM f9ed6b1 → 6df9758** (fast-forward, `git ls-remote` verified; phone copy pulled it 00:35): setup scripts moved into
  `.claude/skills/livestream-blender/scripts/` (git mv) so the skill carries its own setup; hook path updated; SKILL.md "Where are you?"
  (repo checkout / Duet or claude.ai chat → plan here, build in a cloud session / Higgsfield box = credits, owner's yes);
  `scripts/build_plugin.py` builds the upload ZIP from the repo (one source; checks VENDORED.sha256; reproducible).
- **Ready for the owner:** `/sdcard/Download/livestream-blender-plugin.zip` (192,822 B, sha256 18bcc81a…, built from 6df9758; 9 skills:
  livestream-blender + core, camera-framing, animation, rendering, compositing, weather-fx, lighting-lookdev, simulation) and
  `livestream-blender-plugin-HOW-TO-UPLOAD.txt`. One step: Chrome → claude.ai/plugins → Add → Upload plugin → pick the ZIP.
- **Tested (phone):** shim 24/24, installer/hook 22/22, jobctl 28/28, routing pass, check_links = the same 30 pre-existing, unpacked ZIP
  passes `claude plugin validate` (also --strict; only a directory-listing icon warning), 59 skill files byte-identical to the repo,
  gitleaks clean (changes, ZIP contents, commit). **Not verified:** ~~the upload~~ (done 02:45, block above), Duet using the skills, Blender inside Duet's own computer
  (claude.ai sandbox Python/network undocumented → SKILL.md hands building to a cloud session), the first real cloud-session install.
- **Side finding (not touched):** `~/.local/bin/claude` → `~/.local/share/claude/versions/2.1.352` (Dec 17; raw aarch64 binary Android
  can't run) although `DISABLE_AUTOUPDATER=1`. Sessions run the patched 2.1.331 (`$PREFIX/bin/claude`), so nothing is broken in practice;
  anything resolving `claude` via PATH would fail. Fix per CLAUDE.md: `rm ~/.local/bin/claude` (owner's call); 2.1.352 = an available
  upgrade (STATION_FIELD_NOTES §12 procedure).
- **Next 3 steps:** (1) ~~owner uploads the ZIP (one step)~~ DONE 02:45; (2) Duet's next video-team thread runs the setup checklist and commits
  `.claude/skills/livestream-blender/VERIFIED.md`; (3) after skill changes in the repo: rebuild the ZIP and upload it again.

### 2026-12-23 ~00:10 PST — LIVE-STREAM: Blender skills + automatic Blender 5.3.1 in cloud sessions (owner's request; pushed to LIVE-STREAM master f9ed6b1; $0)
- **Session start (sync rule, read live):** `~/starnet` feat/harness-backend @df9d17458; sidecar 31368 (launcher 30971, cwd
  `~/starnet-next`), health ok, ARMED (file unchanged), `.spend-pending` 0. No restart, nothing in StarNet changed.
- **Phone check [Certain]:** no `blender`, no proot/proot-distro, no Blender MCP in any Claude config. Only
  `~/downloads/blender-5.3.0-linux-x64 (1).tar.xz` (x86_64; sha256 = official `dacb8264…`): cannot run on this aarch64 phone,
  and LIVE-STREAM's rule is that the phone never runs Blender.
- **Our Blender version:** cloud sessions pip-install `bpy` (5.3 since 12-17, [Likely] 5.3.1; one 12-17 note used bpy 4.2);
  the repo's saved .blend files are 5.3 format. EL4CTEO needs 5.2 LTS or 5.3 → compatible, **no upgrade asked or made**. The new
  setup pins 5.3.1 (same series; official sha256 pinned).
- **Installed in LIVE-STREAM** (separate clone in the scratchpad, never inside the pull-only synced copy; master 502d785 →
  **f9ed6b1**, fast-forward, verified with `git ls-remote`): 17 of 28 **EL4CTEO/blender-skills** (MIT, 7.1k stars, v2.1.2 commit
  04fbfe6) in `.claude/skills/`, unmodified, `VENDORED.md` + `VENDORED.sha256`. Skipped: 11 game-asset skills; **arjun988/blender-skills
  entirely** (every step via a live Blender over MCP; its camera/VFX/combat text files are 16-120-line generic checklists); Blender Lab's
  official MCP, ahujasid/mcp-for-blender and Qwen's plugin (all need a running Blender with an add-on).
- **Built:** `.claude/skills/livestream-blender/` (entry skill: setup, repo rules, shot loop, skill map, + references fight-craft,
  render-budget, review-recipes, setup) and `.claude/settings.json` SessionStart hook → `.claude/blender/session_start.sh` (cloud only,
  `CLAUDE_CODE_REMOTE=true`; silent elsewhere) → `ensure_blender.sh`: existing Blender ≥ 5.2, else the official build if
  download.blender.org answers (not on the default cloud allowlist), else bpy 5.3.1 from PyPI + `blender_shim.py` (Blender's CLI on the
  bpy module); refuses any download whose sha256 differs; real 32 px Cycles smoke render before "ready"; `~/.local/bin/blender` +
  `BLENDER_EXE`. Also: AGENTS.md route row + guardrail 5 corrected (Blender scripts did run, in cloud sessions); CHANGELOG entry;
  `_tools/check_links.py` accepts root-relative paths in `.claude/` docs (still checked).
- **Tested (phone):** shim 24/24 (stand-in bpy, incl. the real EL4CTEO runner → shim → env_report.py round trip; caught + fixed a
  runpy argv[0] bug), installer/hook 22/22 (fake tools: phone guard, reuse 5.3.1, ignore 4.2, tampered wheel REFUSED, lock, all hook
  branches), LIVE-STREAM test_jobctl 28/28, routing_check pass, check_links = the same 30 pre-existing broken entries as master (0 new),
  ffmpeg review recipes run on a committed preview, gitleaks clean (files + commit), phone_push key patterns 0 hits.
- **After the push [Certain]:** a fresh clone of GitHub master f9ed6b1 → 99/99 vendored files match `VENDORED.sha256`, settings.json
  valid, shim 24/24 and installer/hook 22/22 again. The phone copy pulled it by itself at 00:10:02 (sync log: `updated 502d785 ->
  f9ed6b1`); `.claude/` is there and its 5 untracked phone-builder files are untouched.
- **NOT verified:** a real install + render in a cloud session (x86_64 only). The first cloud session runs the checklist in
  LIVE-STREAM `.claude/skills/livestream-blender/references/setup.md` and commits `.claude/blender/VERIFIED.md`.
- **Next 3 steps:** (1) open a cloud session on LIVE-STREAM; it auto-installs Blender — run the setup checklist; (2) run the next fight
  or Santa shot through the livestream-blender loop (camera_frame per shot camera, step-1 impact windows, embers/snow/bloom); (3) GitHub
  Actions render runner: **NOT built, not recommended for now** (owner 12-23: "only build this if you recommend"). Reasons: private-repo
  runners are 2 vCPU vs ~4 in cloud sessions; Free plan = 2,000 min/month, too little for long or final CPU renders; the runner image has no
  ffmpeg; the phone's deploy key cannot read Actions results (private API needs a token) and may not be allowed to push workflow files
  (unverified); the cloud Blender setup is itself still unverified. Revisit only if a verified cloud session cannot finish a needed render;
  for finals the real step up is a GPU (paid, owner's call).
  Optional owner tap: add `download.blender.org` to the cloud environment's Allowed domains to get the official build instead of bpy.

### 2026-12-22 ~12:10 PST — owner's yes: 42b963df3 + d4fc9dcd9 pushed the safe way (station 7fc885868)
- Cherry-picked (`-x`) in a worktree onto GitHub `feat/harness-backend-station-20261124` as local branch `safe-push-20261222e` →
  **49c27b17a → 7fc885868** (new hashes 01610b43e, 7fc885868; fast-forward, no force; `git ls-remote` verified). Both applied cleanly.
  Checks: 32afbe2b7 / e1488c0cd absent; gitleaks on the range "no leaks found"; no Drive ids / media; 7 of 8 touched files byte-equal to
  local, handoff.md differs only by the one-line 043297ec7 push note (still local). Etsy tests 143/143 and grant check (exit 0) run from
  the worktree. `~/starnet-next` unchanged (nothing to push). Still local only: 043297ec7 and this note.

### 2026-12-22 ~12:05 PST — owner's yes: custom-video listing 4634585355 UPDATED LIVE; AI choice = owner tap; today's work built into StarNet
- **LIVE (owner: "yes to putting it all up on Etsy"):** `etsy_draft.py live-update 4634585355 <custom-video-themes-20261222/listing/spec.json>
  --owner-authorized`. Run 1 (11:51): personalization 3 questions POSTed + read back OK, then STOPPED at (c): the read-back compare saw
  `WHAT&#39;S` vs `WHAT'S` (Etsy HTML-escapes text on read; the stored text was right — unescaped = spec exactly). Fix: `etsy_text()`
  unescape in `cmd_update` + verify's title check (backup `etsy_draft.py.bak-20261222-unescape`, test added, 143/143). Run 2 (11:52):
  all 5 steps — personalization re-sent identically, text "match the spec", 9 photos up / 8 old deleted, PDF up then old PDF deleted,
  **VERIFY 12/12 PASS**, state active, price $200 unchanged. Re-read by etsy_sync 11:54 (title, tags, description, 8->9 images).
  Undo material: `W/.etsy-personalization-backups/4634585355-20261222T195159Z.json` (the old 1 question) + the 8 old photos in
  `W/webdesigner/workshop/hf-listing-refs-20261222/`.
- **"Made with AI" choice — the API CANNOT set it [Certain]:** Etsy OpenAPI 3.0.0 updateListing has no AI field, and GET listing returns
  none (only who_made=i_did, when_made=2020_2026 on all four). So for **4646150293, 4646142668, 4645616402 (and 4634585355)** it was
  NOT set and could not be read — **owner taps it** in `https://www.etsy.com/your/shops/me/listing-editor/edit/<id>`. Every listing
  carries the AI note in its description (verify checks it).
- **Built into StarNet (owner: "build what you do into StarNet's infrastructure"):**
  1. `scripts/routine_grant_check.mjs` (read-only; recomputes each granted routine's grantDrive with the live tree's granted-context.js;
     exit 1 = LAPSED) — **crontab Sun 18:00** (backup `~/.local/state/starnet/crontab.bak-20261222-grantcheck`), report to NIGHT4CHRIST's
     `litedesignz/routine-grant-check.txt` + `Download/starnet-routine-grant-check.txt`; tested under `env -i` (chain HOLDS).
  2. TEAM-SYNC.md "What Etsy's API can and cannot do" (AI choice + shop icon/banner = owner taps; entity-escaped read-back; grant check)
     — synced to 8 agents' `litedesignz/` (etsy_sync hand run 11:54). ADD-A-LISTING.md + Claude Code skill `etsy-add-listing` same rule.
  3. PUBLISHER custom skill "Etsy draft listings (API)" — new section "What the API cannot do" (route edit, read back: active, guard allow,
     scan safe; old body in `~/.local/share/StarNet/skill-backups/publisher-etsy-draft-listings-api-20261222.md`).
  4. `business_operator.py approve` now returns `owner_taps` and puts the AI-choice editor link in next_action (engine tests 91/91).
  - **NIGHT4CHRIST deliberately untouched** (dossier/skills) so the Mon 12-28 grant stays valid; it reads the rule via synced TEAM-SYNC.
- **Next 3 steps:** (1) owner: tick the AI choice on 4646150293, 4646142668, 4645616402, 4634585355 in the editor and look at 4634585355
  in the app (cover, theme dropdown); optionally upload the 15 s six-theme clip as its listing video; (2) owner: pick logo A/B/C +
  banner in `Download/litedesignz-logo-pick/` and upload in the Etsy app; (3) after Mon 12-28 03:00: read the chain result, then add the
  LiteDesignz block to NIGHT4CHRIST + re-grant (run `routine_grant_check.mjs` after).

### 2026-12-22 ~11:55 PST — chain grant VERIFIED good for Mon 12-28; shop-logo method answered (read-only, $0, nothing sent anywhere)
- **Session start (read live):** `~/starnet` feat/harness-backend @043297ec7, `~/starnet-next` phone-port-v0.15.4 @b790a283d. **The phone
  rebooted 11:07 PST; Termux:Boot restarted StarNet** (boot.log 11:07-11:08): launcher 30971, **sidecar 31368**, cwd `~/starnet-next`,
  no CLAUDE*/LD_PRELOAD in its environment, health ok, ARMED (file unchanged), `.spend-pending` 0, config CONSISTENT (save rev 6391).
- **Chain ebc4f07d grant — OK [Certain, read from code + live record]:** `unattendedGrants ["orchestrator"]`, enabled, state scheduled,
  `nextRunAt 2026-12-28T11:00Z` (= Mon 03:00 PST), gate armed, cap $5. `grantDrive` = d1:a56b1ac0…(anthropic + claude-fable-5-2, recomputed
  exactly):3ce36528…(= api.anthropic.com/v1):**cb99ede2…**. NIGHT4CHRIST's live instructions digest, recomputed with the sidecar's own
  `granted-context.js` from agent.roster.json (routine has no skills, prompt invokes none) = **cb99ede2…** → all four parts match, so
  `routineDriveMoved` returns '' and the Monday run keeps its grants. Seal not held (a roster save landed 11:23 and the routine save 11:39:52,
  both refused while held). Owner's 11:40 desk re-grant is consistent with cron.jobs.json mtime 11:39:52.
- **CORRECTION to the 09:00 block:** the "12-22 LiteDesignz context block for … NIGHT4CHRIST" and "digest cb99ede2 -> 849bd40c" were never
  true on disk: NIGHT4CHRIST's dossier has 0 mentions of LiteDesignz/slideshow in the live roster, the save, and every roster backup back to
  11-21 (DESIGNER and PUBLISHER do have the block). Its digest never moved. NIGHT4CHRIST still has the custom skill "Route a LiteDesignz
  slideshow order" (read back via GET /api/agent-skills). **Do NOT add the block to NIGHT4CHRIST before Monday** — it would drop the grant
  again; if wanted, add it after the 12-28 run and re-grant.
- **Shop logo method — answered [Certain, Etsy's own OpenAPI spec 3.0.0 downloaded 12-22]:** no endpoint sets a shop icon or banner;
  `updateShop` (PUT, needs shops_w) only takes title, announcement, sale_message, digital_sale_message, policy_additional. So a new scope
  would NOT help; the owner changes the icon/banner in the Etsy app / Shop Manager. Live shop (GET /shops/68905930): icon =
  **our `icon-500x500-v4.png`** (pixel diff 3.1 vs the live 500x500 JPEG), `image_url_760x100` null = **no banner**.
  Pick folder for the owner: `Download/litedesignz-logo-pick/` (live icon, options sheet, A/B/C at 500 px, banner 3360x840, README).
- **Not done (deliberately, at 11:55):** ~~`etsy_draft.py live-update 4634585355`~~ (DONE 12:05 on the owner's yes, block above); Openverse photo swap
  (today's 10 searches were used this morning); no restart, no spend, no push.
- **Next 3 steps:** (1) owner: watch the 6 theme samples, then yes/no to the 4634585355 listing update (one command, APPLY.md);
  (2) owner: pick icon A/B/C (+ banner yes/no) and upload it in the Etsy app; tell Claude which, to record; (3) after the Mon 12-28 03:00 run,
  read its result (`GET /api/cron` lastOutput/lastFire; look for "ran without its unattended grants" in sidecar.log), then decide on the
  NIGHT4CHRIST LiteDesignz block (+ re-grant).

### 2026-12-22 ~09:00 PST — DONE: custom slideshow videos in ANY theme (owner's request; plan approved; NOTHING sent to Etsy)
- **Session start (Sync rule, read live):** `~/starnet` feat/harness-backend @856bd536f, live code `~/starnet-next` @b790a283d
  (unchanged this session), sidecar 22620 (launcher 22594), health ok, ARMED, `.spend-pending` 0. No restart.
- **Builder v8 (W/webdesigner/slideshow, copies in docs/litedesignz/gom-tools/):** `gom_build.py --theme memorial|wedding|
  quinceanera|sweet16|engagement|graduation` = that pack's own backgrounds + a matched text style (`themes/themes.json`,
  `themes/<t>/style.json`, `themes/<t>/bgs/00..58` + LAYOUT.json). **Memorial proven byte-identical to v7** (360p A/B: same
  sha256, 9000/9000 frames, audio). The 5 packs came from the owner's link-shared Drive folders ("LiteDesignz <Theme> Garden
  Backgrounds (59)", 59 x 1920x1080 each; JPGs + `bgs/SOURCES.json` with Drive ids stay in W, never in git). `gom_music_fit.py
  --theme` (same song for every theme), `verify_gom.py` v6, `gom_order.py init|proof|render --owner-approved`, `gom_sample_cut.py`,
  `theme_setup.py` + `theme_layout.py` (edges checked by eye on 5 contact sheets).
- **Samples (all 1080p, all verify PASS, 5:01.44 each, all backgrounds once, 3 text cards):** `Download/litedesignz-video-samples/
  themes/<theme>-sample.mp4` (~50-70 s highlights) + `-stills.jpg`, `themes-overview.jpg`, `listing-video-six-themes-15s.mp4`
  (optional Etsy listing video, no sound). Full videos: `W/webdesigner/slideshow/samples/themes/<t>/out/`. Sample photos: 60 CC0
  (Openverse, PROVENANCE.md per theme, no faces; quinceañera/graduation mostly décor because Openverse allows 10 searches/day);
  memorial = the fictional AI "Ricardo Alvarez" set.
- **StarNet can take an order alone — proven:** DESIGNER (codex, $0) ran the new skill twice. Run 1 found two real defects (it wrote
  `@opening words` on one line; verify sampled the last scene under the closing name card, mse 60.3 vs 60) -> both fixed
  (`gom_order.py` splits such lines; verify checks before the name card) + skill example + background render/poll step. Run 2
  (`orders/test-wedding-2`): folder, init, proof, background render, **verify PASS** (59/59, 2 cards + caption), 19 tools, $0.
- **StarNet records (routes, read back):** custom skills DESIGNER "LiteDesignz slideshow order (any theme)" + NIGHT4CHRIST "Route a
  LiteDesignz slideshow order"; PUBLISHER skill gained "live listings are owner-only"; 12-22 LiteDesignz context block for
  DESIGNER, PUBLISHER, NIGHT4CHRIST (owner chose "both"; save rev 6363 -> 6364, CONSISTENT); `SLIDESHOW-THEMES.md` synced to 8
  agents (etsy_sync hand run 08:01: 11 listings, 0 changes).
- **Listing update PREPARED, not sent:** `W/webdesigner/outbox/litedesignz/custom-video-themes-20261222/listing/` — spec.json, 9
  photos 3000x2250 (cover = this listing's own TV scene with all six title cards; 6 themed Higgsfield TV scenes with the real
  sample frames composited, graduation = a never-used 12-21 scene; how it works; what's included), alt.json, the new 4-page
  instruction PDF (912 KB), REVIEW.jpg (+ `Download/litedesignz-review-custom-video-themes.jpg`), APPLY.md. Theme menu =
  Etsy **personalization dropdown** (download listings cannot have variations: 0 of 586 checked; Etsy docs allow up to 5
  questions incl. dropdowns): "Choose your theme" (required) + "Names, dates and event date" (required) + "Photo style"
  (optional). Text drafted by COPYWRITER (codex, $0), edited; QC_EDITOR (codex, $0) FAIL -> 1 valid fix (57 to 59 scenes), 5
  overruled in writing (QC-NOTES.md). `etsy_draft.py live-update ... --dry-run`: every check passed. Live listing re-read
  08:5x: unchanged (active, $200, 8 photos, 1 PDF, 13 tags).
- **Etsy tool:** `etsy_draft.py personalize / update --owner-authorized (active) / live-update`, verify reads questions back;
  **fix:** live replace-assets used to delete a 1-file listing's only PDF before uploading the new one (now upload first).
  `scripts/test_etsy_personalization.py` 142/142 offline; pipeline tests PASS.
- **Spend:** Higgsfield 12 credits (owner: "use higgsfield for mockups"; quote 2/scene shown first): 5 themed scenes + 1
  replacement (the first quinceañera scene copied that pack's photo 9 courtyard too closely). Balance 58.09 -> 46.09.
  Everything else $0 (codex agent runs, local renders, free Drive/Openverse downloads).
- **Commits:** local f22ffd1e2, 1ca892689, bb6b8664d, 464c33d05, faeb41c0a (+ the 05:30/05:35 notes 800d038f3, 856bd536f). **PUSHED (owner asked):** cherry-picked (-x) in a worktree onto GitHub `feat/harness-backend-station-20261124` as local branch `safe-push-20261222d` -> **4b93933b8 -> 49c27b17a** (fast-forward, `git ls-remote` verified); gitleaks 7 commits no leaks; 32afbe2b7/e1488c0cd and their files absent; no media files or Drive ids in the range. `~/starnet-next` unchanged (nothing to push). This push note itself is a local commit.
- **OWNER ACTIONS:** (1) **before Mon 12-28 03:00 re-grant chain ebc4f07d** (NIGHT4CHRIST dossier changed; grant digest
  cb99ede2 -> 849bd40c): SCHEDULES -> chain row -> EDIT TASK -> change one word -> SAVE CHANGES -> "Keep allowing" -> desk code
  from `grep "Confirm at the desk" ~/.local/state/starnet/sidecar.log | tail -1`. (2) Watch the 6 samples; say yes/no to the theme
  looks. (3) After the samples: yes to the listing update -> `python3 -I ~/starnet/scripts/etsy_draft.py live-update 4634585355
  <listing>/spec.json --owner-authorized` (APPLY.md). (4) Optional: upload the 15 s clip as the listing video; re-upload the
  updated skill to claude.ai (`Download/litedesignz-for-duet/garden-of-memories-slideshow-skill/`; the synced copy is Nov-30).
- **Next 3 steps:** (1) owner reviews samples + REVIEW.jpg -> apply the listing update (one command) and check it in the app;
  (2) re-grant the chain before Monday; (3) first real themed order through NIGHT4CHRIST -> DESIGNER (proof -> owner yes ->
  render), and swap the quinceañera/graduation filler sample photos for better CC0 ones when Openverse allows more searches.

### 2026-12-22 ~05:35 PST — owner's yes: the 02:00 handoff note e257d7ac1 pushed the same safe way (station 4b93933b8)
- Cherry-picked (`-x`) in a worktree onto GitHub's station branch as `safe-push-20261222c` → `feat/harness-backend-station-20261124`
  **9439353ca → 4b93933b8** (fast-forward, no force, `git ls-remote` verified). One expected handoff.md conflict, resolved to local
  62732c260's handoff.md (= the station's + exactly the 21-line note; md5 equal). Range = 1 commit, handoff.md only, gitleaks clean;
  32afbe2b7 / e1488c0cd and their files absent. GitHub's station handoff now matches local through 62732c260; only the 05:30 and
  05:35 notes (this one) stay local.

### 2026-12-22 ~05:30 PST — owner's yes: today's 4 commits pushed the safe way (station branch 9439353ca)
- **Pushed:** f8136642a, b1f573796, 19fb77838, 62732c260 cherry-picked (`-x`) in a worktree onto `origin/feat/harness-backend-station-20261124`
  as local branch `safe-push-20261222b` → GitHub `feat/harness-backend-station-20261124` **f0f2d514c → 9439353ca** (fast-forward, no
  force; verified with `git ls-remote`). New hashes: 5b7dfe3a8, 5138ea925, 9680bd55d, 9439353ca.
- **Checks first:** 32afbe2b7 / e1488c0cd not in the branch and their 16 files absent from its tree; gitleaks on the range clean;
  engine 91/91 + pipeline 25/25 run from the worktree itself. The station tree differs from local `1c3e76190` only by the two held
  commits' files, so the 14 files our commits touch were identical on both sides.
- **One handoff resolution:** f8136642a's handoff.md hunk built on `e257d7ac1` (02:00 handoff-only note, NOT in the owner's list, still
  local). Resolved as "that commit's own handoff.md minus the e257d7ac1 block", so GitHub's handoff lacks only that one block.
  e257d7ac1 can be pushed later on the owner's yes.
- **Still local only:** e257d7ac1 and this note (on `feat/harness-backend`, which itself is never pushed: it holds the two private commits).

### 2026-12-22 ~05:25 PST — owner: "Restart and push. And commit." (restart done; phone-port pushed; feat/harness-backend NOT pushed)
- **Restart (owner's yes, clean `env -i` recipe):** receipts 0 and no runs in flight first; old launcher 5501 / sidecar 5541 stopped by
  PID (graceful SIGTERM shutdown). **New: launcher 22594, sidecar 22620**, cwd `~/starnet-next`, health ok, no CLAUDE* vars and no
  preload shim in its environment, ARMED (file unchanged), receipts 0, config CONSISTENT. Chain `ebc4f07d` grant intact
  (`orchestrator`, digest `cb99ede2…` still matches; next Mon 12-28 03:00 PST). The running catalog now holds the updated
  `autonomous-business-operator` skill (5,905 chars, flower-rule section confirmed via GET /api/skills). No log errors since boot.
- **Pushed:** `phone-port-v0.15.4` a7bd265bd → **b790a283d** on GitHub (operator skill flower rule; fast-forward, gitleaks clean,
  verified with `git ls-remote`). Note: `~/starnet-next`'s origin is the LOCAL `~/starnet` repo — a push there is only hop one;
  hop two is `git -C ~/starnet push origin phone-port-v0.15.4`.
- **NOT pushed: `~/starnet feat/harness-backend`.** The held private commits 32afbe2b7 (Etsy audit) and e1488c0cd (Lambda pages) are
  in its history and on no GitHub branch, so any push of it would publish them (repo is PUBLIC). Today's local commits there
  (f8136642a, b1f573796, 19fb77838 + this note) can go up the established safe way on the owner's yes: cherry-pick onto
  `origin/feat/harness-backend-station-20261124` in a worktree and push that branch fast-forward.
- **Committed:** only this note (nothing else of this session was uncommitted; the `~/starnet-next` sidecar/index.js GPT-4o reviewer
  edit stays uncommitted by the owner's decision).
- **Next 3 steps:** (1) owner: yes/no to the safe cherry-pick push of today's `~/starnet` commits; (2) look at the 3 re-flowered
  listings in the Etsy app; (3) graduation cards approve/reject, then pick the next flower look before any new occasion.

### 2026-12-22 ~05:15 PST — owner: "every listing needs different flowers" → 3 live listings re-flowered; flower library + rule in every skill; engine enforces it
- **Owner's references used:** `/storage/emulated/0/Download/flowers/` IMG_6273 (pastel wrapped bouquet), IMG_6269 (coral carnation +
  alstroemeria), IMG_6648 (Pinterest pastel bridal collage). Cropped before upload (no person, tattoo, app screen/username, florist
  sticker): `W/webdesigner/workshop/hf-flower-refs-20261222/cropped/`. Used only for flower kinds, colours and mix.
- **New looks (Higgsfield nano_banana_3, 8K transparent, 3 layouts each, 6 × 6.25 = 37.5 credits, checked at 100 %: real anatomy):**
  `pastel-meadow` (sky-blue delphinium, coral/peach dahlias, chamomile, lilac stock, pink/peach carnations, pink gerbera + white tulips,
  scabiosa, tweedia, cosmos, craspedia; olive/grasses; NO roses/ranunculus/sweet peas/eucalyptus = Graduation's) and
  `bougainvillea-talavera` (fuchsia/magenta bougainvillea, cream/blush alstroemeria + white astilbe, plumeria, one cobalt Talavera pot).
  Layers: `W/webdesigner/workshop/hf-litedesignz-looks/<look>/art-{0,1,2}-*.png` (Central Outbox: 6 entries). Palettes: Retirement soft
  white + dusty-blue pill + slate script; Quinceañera pale blush + cobalt pill + berry script (all text ≥ 5.3:1). Graduation untouched.
- **Products rebuilt** (spec look + palette + measured panels + truthful captions; backups `<product>.bak-20261222-flowers/`,
  `out/spec.json.bak-20261222-flowers`): retirement signs, quinceañera signs (7 signs × 4 sizes, PDFs ≤ 16.0 MB), retirement cards
  (writing lines 5/6/5/5). **New scenes** (12 × 2 = 24 credits, picks s00/s03/s04/s06/s09/s11 in
  `W/webdesigner/workshop/hf-listing-scenes-20261222b/PICKS.json`), real files composited, 0 placeholder pixels left.
- **Live Etsy update (owner: "update the listings now"):** new guarded `etsy_draft.py replace-assets ID SPEC --owner-authorized` for
  ACTIVE listings (images first, then files swapped one at a time — never fewer than 4 files). 4646150293, 4646142668, 4646152787:
  22/22 calls each, verify 11/11, still active, photo 1 + alt texts new, Etsy file sizes = the new PDFs (MiB). Shop 11 active.
- **Credits:** this turn 61.5 (= quotes). **Not from Claude Code:** two "Genjutsu Lite – Motion Transfer" charges (20 + 20) at
  04:55/04:58 PST, like the 42-credit Seedance video at 03:02. Balance now **58.09**.
- **Rule + research everywhere:** `docs/litedesignz/FLOWERS.md` (register of taken flowers per live listing and pack, 14 untaken
  looks, ~110 real flowers by colour with season/role/occasion/meaning/how they photograph/AI tells, occasion guide, generation
  checklist). Copies: Claude Code `etsy-rules` skill (§0 + `flowers.md`) and `etsy-add-listing`; DESIGNER style
  `litedesignz-flower-library` (+ index); TEAM-SYNC house rule; 8 agents' `litedesignz/` folders (etsy_sync now also syncs FLOWERS.md
  to STORYWRITER + COPYWRITER); `autonomous-business-operator` library skill (`~/starnet-next`, loads at the NEXT sidecar restart).
  Memory: `feedback_never_same_flowers.md`.
- **Engine:** `brand.looks` + `looks-registry.json` (4 live listings recorded); pick at concept (pairs share, else unused, else
  `LOOK (new flowers needed…)` → needs_person before any agent run); flowers named in STORYWRITER/COPYWRITER prompts; approve records
  the look; SCOUT told the pairable products (now: graduation advice-cards (waiting), quinceañera advice-cards). Renderer palette via
  `colorway.garden` (default pixel-identical). Tests: engine 91/91, pipeline 25/25 (live-swap mock), bundle-source-integrity 29,
  skill-market-catalog 20.
- **Heads-up for Wed 12-23 04:10 weekly run:** all three looks are taken, so it can only make a pairable product (quinceañera advice
  cards); anything else stops at concept asking for a new look (new art = credits = owner).
- **Git:** local commits only (this repo + `~/starnet-next` skill); nothing pushed.
- **Next 3 steps:** (1) owner looks at the 3 listings in the Etsy app; (2) approve/reject graduation cards (`approve --business
  litedesignz --cycle 20261222-024522 --i-approve [--publish]`; it pairs with Graduation's look by design); (3) choose the next look
  from FLOWERS.md §3 (≈ 37.5 credits for 3 layers) before the next new occasion, and restart StarNet when convenient so agents load the
  updated operator skill.

### 2026-12-22 ~03:35 PST — owner: "publish the listing they made and have Higgsfield make the images better using my shop as references" → 3 listings LIVE; graduation advice cards made ($0, waiting); NIGHT4CHRIST carries the operator skill
- **Session start (Sync rule, read live):** branch `feat/harness-backend`, HEAD `f8136642a`; sidecar 5541 (launcher 5501), cwd `~/starnet-next`,
  health ok, ARMED (`.production-arm.json` 2026-11-21), `.spend-pending` 0, agent config CONSISTENT rev 6362.
- **NIGHT4CHRIST skill:** `autonomous-business-operator` added to its `skills[]` through StarNet's routes (POST /api/save rev 6362→6363,
  POST /api/roster count 10); only `skills` changed (system text byte-identical, other 9 agents identical), integrity CONSISTENT; live
  catalog GET /api/skills lists it (76 skills, gear cabinet+workbench available). **Chain `ebc4f07d` grant KEPT**: the grant binds the
  agent's instructions + the routine's own skills, not the agent's `skills[]` — computed digest `cb99ede2…` before and after = grantDrive
  part 4; GET /api/cron: `unattendedGrants ["orchestrator"]`, next Mon 12-28 03:00 PST. Backups `W/*.bak-20261222-n4c-operator-skill`
  (save, roster, seal, cron). Not yet seen in a real NIGHT4CHRIST run (that run costs: Fable).
- **Re-grant taps (needed only if the grant drops while `orchestrator` is still listed):** SCHEDULES → chain row → ✎ EDIT TASK → change
  one word → ✓ SAVE CHANGES → page asks "Keep allowing" → type the code from `grep "Confirm at the desk" ~/.local/state/starnet/sidecar.log | tail -1`.
  An EMPTY grant list has no tap path in this page version (field notes, new section).
- **Published (owner's explicit instruction; `business_operator.py approve --i-approve`, first live use: draft + verify 11/11 → read back
  photos/price/note → `--publish`):** **4646150293** retirement signs $8.99 (rule; packet said $9.04), **4646142668** quinceañera signs
  $8.99 (my call: the shop's .99 rule over HARVEST's $9.99; market median $10.09, new listing), **4646152787** retirement advice cards
  $4.99. Each: 6 photos (new scene cover + scene lifestyle + 4 original product images; old flat cover dropped), 5 PDFs, AI note extended
  ("party scenes … AI-generated sample settings with our real designs placed into them; easels, frames, flowers and decor are not
  included"). Shop: 11 active, 0 drafts (state-filtered read). Etsy's $0.20 listing fee applies ×3. Inventory refreshed (classified right).
  Spec backups `drafts/etsy-spec.json.bak-20261222-scenes`; packets/states `*.bak-20261222-publish`.
- **Higgsfield (owner-approved this turn, quote first):** 9 live shop photos (text overlays cropped off) uploaded as image_references;
  12 × nano_banana_3 4K 4:3 scenes with a flat chroma-blue placeholder = **24 credits** (2 each = the quote). Picks in
  `W/webdesigner/workshop/hf-listing-scenes-20261222/PICKS.json` (R1 01, R2 02, Q1 05, Q2 07, A1 09, A2 10); job ids in
  `hf-listing-refs-20261222/jobs-scenes-20261222.txt`. **Balance 225.59 → 159.59: the other 42 credits = a Seedance 2.6 video at
  03:02 PST that Claude Code did NOT make** (transactions; no video call this session) — owner / Duet / another session. +200 package 02:10.
- **New tools (tested):** `scripts/litedesignz_scene_composite.py` (blue area → EXACT design warped in; RANSAC edge lines rebuild a hidden
  corner, synthetic test within 0.5 px; scene light carried over; board edge drawn as foam edge; no stretch > 2 % → mat) and
  `scripts/litedesignz_scene_listing.py PLAN.json` (3000x2250 + shop-style pill). Final 6 photos: 0 leftover blue pixels; designs checked
  at full size. Central Outbox: 6 entries (projects `cycle-<id>-scenes`); NOT in DELIVERABLES (token route).
- **Graduation advice cards — cycle `20261222-024522`** (`auto --type advice-cards --occasion graduation`): **awaiting_owner_approval**,
  $4.99, 18 agent runs, $0. Designs Kind Advice / Bright Wishes / Big Hopes + "A Note for You" table sign; guide says "Matches the
  LiteDesignz Graduation Party Signs"; title "Graduation Advice & Wishes Cards, Floral Guest Book Cards and Table Sign, Printable PDF Set".
  Review picture `Download/litedesignz-review-20261222-024522.jpg` (md5 = cycle REVIEW.jpg). On the way (all $0): 3 SCOUT runs refused
  "forbidden token" (started from Claude's shell without the env — memory note); QC said the cover title was clipped (measured: 73 px
  clear, overruled with a note); a DESIGNER re-review called the GRADUATION wording a "wedding" conflict → STORYWRITER rewrites failed the
  wording gate → approved concept restored (`state.json.bak-20261222-restore`, rewrite kept as `out/spec.json.rewrite-20261222`).
  Last QC note (handed to COPYWRITER, not a blocker): the cover's "+1 MORE CARD DESIGN" and table-sign labelling could be clearer.
- **Engine (tested):** `--occasion` focus (SCOUT prompt + research gate; one candidate allowed under a focus); cross-sell line prefers the
  sign/card pair over the slideshow pack (replay: before "…slideshow backgrounds", after "…Party Signs"). Engine 82/82, pipeline 22/22.
- **Free key check:** env Anthropic key GET /v1/models 200; OpenRouter 200, $6.18 left of $45. The 401 probe lines at the 02:14 restart
  are other (page-saved) keys.
- **Git:** local commit only; GitHub unchanged (station f0f2d514c, phone-port a7bd265bd). Not pushed.
- **Next 3 steps:** (1) owner: look at the 3 live listings in the Etsy app (tick Etsy's AI / "designed by" option if shown) and decide on
  the graduation cards: `approve --business litedesignz --cycle 20261222-024522 --i-approve [--publish]`; (2) read
  `business-operator.log` after Wed 12-23 04:10 (first weekly fire) and the Mon 12-28 03:00 chain run (first with the operator skill);
  (3) give the graduation cards (and live 4645616402) scene covers the same way (~4 credits per product, owner's yes).

### 2026-12-22 ~02:25 PST — owner restarted StarNet + added the weekly cron line; .99 price rule built (no publish, no push, no Etsy login)
- **Restart verified (read-only):** sidecar **5541** (launcher 5501), cwd `~/starnet-next`, started ~02:14:40, health ok, `.spend-pending` 0,
  ARMED (`.production-arm.json`, unchanged since 2026-11-21). Its environment has no CLAUDE* variables; its LD_PRELOAD is Termux's own
  `libtermux-exec-ld-preload.so` (normal for a launch from the owner's tab — not Claude's shim). `/api/production/status` needs the
  token, so the armed state was read from the file.
- **Operator skill:** the boot (02:14) came after the skill file's last write (12-21 19:50), and the station's own loader parses it
  with the 12-22 section (76 library skills) — so the catalog holds the new text [Likely: the in-memory catalog was not read; that
  needs the token]. **No agent lists `autonomous-business-operator` in its skills[] (0 of 10)**, so it is in no agent's prompt yet.
  Adding it to an agent is an agent change (for NIGHT4CHRIST it revokes the chain grant). Seen in the log: the aux-governor
  deferred scout/skill-review aux runs (token ceiling 201080/200000 in 24 h).
- **Weekly cron:** line present (crontab line 9, absolute paths, log `business-operator.cron.out`); crond running; first fire
  **Wednesday 2026-12-23 04:10** — not yet observed.
- **Price rule built** (`price_rule` in `business_operator.py`): the live price of the same product type when the shop sells one,
  else the nearest .99 (halfway up) inside the template band; applied in the strategy stage (HARVEST's number + the reason kept in
  strategy.json and REPORT.md); HARVEST's prompt now names the rule; `approve` refuses a packet price the rule disagrees with until
  `--price` is given. Engine tests **76/76** (7 new). Preview on the waiting packets (not changed): retirement signs $9.04 → **$8.99**,
  quinceañera signs $9.99 → **$8.99** (same live ladder as graduation, all 7-sign bundles), advice cards $4.99 stays. So approving
  the two sign bundles now needs `--price 8.99` (rule) or the old price, explicitly.
- **Git:** local commits only (this block + the price rule); GitHub unchanged (station f0f2d514c, phone-port a7bd265bd).
- **Next 3 steps:** (1) owner approves the yeses — `approve --business litedesignz --cycle 20261221-160951 --i-approve --price 8.99`
  (add `--publish` to go live), same for 20261221-182236 / 20261221-194936; (2) check `business-operator.log` after the Wednesday
  04:10 run; (3) decide whether NIGHT4CHRIST (or another agent) should carry the operator skill (needs a chain re-grant for NIGHT4CHRIST).

### 2026-12-22 night — read-only check after the 10x push (only this file changed; no publish, no push, no Etsy login)
- **Cycle 20261221-194936 (retirement ADVICE CARDS) FINISHED** at the owner's line: `awaiting_owner_approval`, all 10 stages done,
  8 agent runs, **$0 booked** (each run $0, Codex). Products waiting for the owner (pictures `Download/litedesignz-review-<id>.jpg`):
  20261221-160951 retirement signs (rec. $9.04), 20261221-182236 quinceañera signs (rec. $9.99), 20261221-194936 retirement advice
  cards (rec. $4.99).
- **Why $9.04, not $8.99:** HARVEST used the market scan's median for "retirement party signs" (12,370 active listings, median $9.04)
  as its recommendation, and `gate_strategy` only checks the template band ($6-$15). The engine knows neither .99 endings nor the
  shop's own price ladder (live graduation bundle 4645616402 = $8.99). It is a recommendation: approve with `--price 8.99` to keep
  the ladder. Proposed fix (NOT built): profile rule for .99 endings + same-type price alignment in `gate_strategy`.
- **Weekly schedule — owner adds the line** (`crontab -e`). crond is RUNNING (PID 1056); the crontab already sets SHELL/PATH/HOME
  for the 6-hourly etsy_sync line; the wrapper is executable with a Termux shebang. Exact line (Wednesdays 04:10; prefix
  `BO_COUNT=2 ` for two products per run). It has never fired yet:
  `10 4 * * 3 /data/data/com.termux/files/home/starnet/scripts/business_operator_scheduled.sh litedesignz >> /data/data/com.termux/files/home/.local/state/starnet/business-operator.cron.out 2>&1`
- **Restart (owner's own Termux tab; loads the updated operator skill):** `.spend-pending` must be empty → `kill 19271; kill 19294`
  (launcher, then sidecar — PIDs read 12-22 night; re-read with `pgrep -af 'start-starnet.sh|node sidecar/index.js'`) → wait until
  `curl -s -m 2 http://127.0.0.1:8787/api/health` stops answering → `cd ~ && setsid nohup bash ~/start-starnet.sh >> ~/.local/state/starnet/launcher.out 2>&1 < /dev/null &`.
- **Git:** GitHub station `f0f2d514c`, phone-port `a7bd265bd` (unchanged); this note is a LOCAL commit only.
- **Next 3 steps:** (1) owner reviews the 3 pictures and approves the yeses (retirement signs suggested at `--price 8.99`);
  (2) owner adds the cron line and restarts StarNet; (3) build the price-ending rule, then `auto --type advice-cards` for
  graduation advice cards (pairs with live listing 4645616402).

### 2026-12-21 late afternoon PST — PUBLISHED (owner's explicit authorisation): listing 4645616402 is ACTIVE
- Live: https://www.etsy.com/listing/4645616402/graduation-party-sign-bundle-class-of — Graduation Party Sign Bundle v2 (garden florals), $8.99.
- Done via `etsy_draft.py`: `update` (text) → `replace-assets` (first live run: 5 images + 5 PDFs uploaded 201, old deleted 204) →
  `verify` 11/11 → new `publish --owner-authorized` (verify first, sends only state=active) → Etsy reports state=active.
- Independent read-back: 5 v2 images (perceptual match to local v2), 5 v2 PDFs, description with the accurate AI note; shop 8 active,
  0 drafts; the other 7 listings unchanged. Public page fetch by script = HTTP 403 (Etsy bot block) — look by eye in a browser.
- Owner to do: open the listing editor once and tick Etsy's AI/"designed by" option if the form shows one (the API has no field);
  Etsy's $0.20 listing fee applies. Inventory refreshed (graduation × printable-signs = active).

### 2026-12-21 afternoon PST — Graduation signs REDESIGNED (v2, premium garden florals); Etsy draft 4645616402 NOT changed
- **Reference used:** the live wedding listing 4639672419's own 10 photos (read via API): cocoa script, Playfair serif, tracked
  Montserrat caps, caramel pills, cream panels, real-photo blush/peach roses. Fonts installed (OFL): `~/.local/share/fonts/litedesignz/`.
- **Higgsfield (owner-approved, quote first):** 3 x `nano_banana_3` 8K transparent PNG = **18.75 credits** (cap 25; balance 44.34
  before). Jobs ef20a298 / dca771b1 / 382f365f, all usable first try. Files 7008x9344 RGBA in
  `W/webdesigner/workshop/hf-litedesignz-grad-signs-v2/art-{0-top-garland,1-bottom-bouquet,2-diagonal-corners}.png`.
- **v2 product** (`W/webdesigner/outbox/litedesignz/graduation-party-signs-2027-v2/`, v1 folder untouched): 7 signs x 4 sizes, every page
  checked (px + inches), PDFs 5.3/8.7/15.6/15.8 MB + guide; 5 listing images; `drafts/etsy-spec.json` passes house rules (local only);
  `compare-v1-v2.jpg`. Truth fixes: v2 says the florals are AI-assisted (v1 text said "no AI"), no gold/foil/border claims.
- **QC_EDITOR (codex, 26 tools, $0):** winner v2; blocker "Real garden flowers" caption → fixed; "pages unverified" → verified by script;
  light supporting text → darkened. Choice: **v2**.
- **To apply (needs the owner's yes):** `etsy_draft.py update 4645616402 <v2 spec>` (text) + `replace-assets 4645616402 <v2 spec>`
  (images/files; written, NOT yet run live) + `verify`. Price is $8.99 on the draft; premium look may justify $11.99 (owner).

### 2026-12-21 midday PST — FIRST REAL ETSY DRAFT made by the agents: 4645616402 (Graduation Party Sign Bundle, $8.99)
- **Etsy (live, owner-authorised one draft):** shop LiteDesignz 68905930 read (7 active, 0 drafts before). Draft **4645616402**
  created by PUBLISHER (codex run) through `etsy_draft.py`; independently read back: state draft, type download, taxonomy 1334
  (Party Decor > Banners & Signs), $8.99, title/description/13 tags equal the spec, 5 images 2400x1800 with alt text, 5 PDFs
  (sizes equal the local files). 7 active listings unchanged. Editor: https://www.etsy.com/your/shops/me/listing-editor/edit/4645616402
- **Correction:** Graduation and Engagement slideshow packs were ALREADY live (4645449197, 4645407149) — my earlier "Graduation is next"
  was stale (TEAM-SYNC table 12-15). Inventory tool now prevents this.
- **Agents ran for real, $0 (codex):** SCOUT (10 tools, GO WITH CHANGES), HARVEST (5, $8.99, collection plan), STORYWRITER (10, final
  7-sign spec), COPYWRITER (5, listing JSON; one 21-char tag fixed), QC_EDITOR (17 incl. image analysis, codex override; its FAIL
  overruled in writing: it misread "5 files"; 2 valid notes fixed), PUBLISHER (7, draft + verify). Handoff files under each
  agent's `litedesignz/handoff/`. DESIGNER's step = the `litedesignz_signs.py` tool, run by Claude Code (not an agent run).
- **New/changed (tested):** `litedesignz_signs.py`, `litedesignz_inventory.py` (+ hooked into `etsy_sync.py`), `litedesignz_agent.mjs`,
  `etsy_draft.py` (retries 429/GET-5xx, duplicate guard + ledger `W/.etsy-drafts.jsonl`, `update`, `resume`; all tested live on the
  draft: 2nd create refused, update read back equal, resume 5/5, active listing refused). Offline test 14/14 PASS.
  Outbox manifest got 11 entries (not checked in the UI). Live slideshow listings use taxonomy 12486 "Social Media Templates" (owner may change).
- **Next 3:** (1) owner looks at draft 4645616402 by eye, ticks nothing AI-related (no AI used), taps Publish if happy. (2) next sign
  spec: Retirement (new occasion) or Bridal shower → same pipeline. (3) teach the weekly chain this workflow (prompt edit drops the
  grant → owner re-grants) or keep running it on demand.

### 2026-12-21 late morning PST — restart done, fix LIVE; LiteDesignz pack pipeline built ($0)
- **Restart (owner-approved in the brief):** sidecar **19294**, launcher 19271, cwd `~/starnet-next`, clean env (0 LD_PRELOAD/CLAUDE),
  ARMED, `.spend-pending` 0, chain `["openai/gpt-4o"]` saved. `196e1d034` (media-free snapshots + openai/ fallback direct) is live.
- **Checkpoint fix verified live** through the real fs.write path `POST /api/autonomy/write` ($0): webdesigner 4.7 s once (re-init
  890 MB -> 15 MB), then 0.19 s; agent 17 s once (3.8 GB -> 2 MB), then 0.28 s. Bug d326696d closed (`b945294fe`). ~4.7 GB freed.
  The openai/ fallback hop itself is not exercised live yet (needs a primary failure).
- **Etsy integration (read-only checks):** OAuth valid, scopes `listings_w listings_r shops_r`; `etsy_draft.py` creates drafts,
  uploads images + files, reads back, verifies. No publish call by design. Missing for performance data: `transactions_r` scope.
- **New, all $0, tested:** `scripts/litedesignz_market.py` (Etsy search data -> ranked candidates; `W/scout/litedesignz/market/`),
  `scripts/litedesignz_prompts.py` (59 house-style prompts; Graduation pack written to `W/webdesigner/litedesignz/graduation-garden/`),
  `scripts/litedesignz_brand.py` + `docs/litedesignz/BRAND.md`, `scripts/litedesignz_pack.py` (QC -> exports -> 4 listing images ->
  one PDF with clickable Drive link -> text/13 tags -> spec -> `etsy_draft.py --dry-run` -> Outbox -> report READY/blockers),
  `scripts/test_litedesignz_pipeline.py` (9/9 PASS). End-to-end run on the 57 memorial backgrounds (scratchpad, not registered):
  17 s, dry run PASS, NOT READY only for Drive link + cover. QC near-duplicate check recalibrated after it falsely flagged 6
  distinct pairs (16x16 dHash <= 40; distinct scenes >= 54). PDF structure checked by script, not opened in a viewer.
  `--register` (Central Outbox) is written but NOT run live.
- **Market (12-21):** next pack = Graduation (median $35, 164 listings, 72% < 1 yr). $39.99 is above the wedding/Sweet 16 p75.
  Higgsfield quote: 0.75 credits/image `nano_banana_3` default res (~44 for 59); 4K not quoted. Nothing generated.
- Agents learn the tools via `TEAM-SYNC.md` "The pack pipeline" (synced into 6 workspaces); the chain prompt was NOT edited (would drop its grant).
- **Next 3:** (1) owner: yes/no to ~44 credits for the 59 Graduation backgrounds (+ a device-scene cover). (2) generate -> owner
  uploads `backgrounds/` to Drive -> `litedesignz_pack.py build --drive-link ... --cover ... --register` -> READY. (3) owner yes ->
  `etsy_draft.py draft` -> `verify` -> owner taps Publish. Also: raise DESIGNER worker cap $1 -> $1.50 (owner) if briefs stay long.

### 2026-12-21 ~10:30 PST — chain stall root-caused and fixed in source (NOT live until a restart, owner's yes)
- **Correction:** the Dec 21 fallback fix `7427a3b45` went to `~/starnet` (old 0.12.5 tree). The live sidecar 7948 runs
  `~/starnet-next` (`readlink /proc/7948/cwd`), which had no `parseFallbackModelSlug`. The `OK-GPT4O-DIRECT` test passed
  because it named `provider:"openai"` directly; it never exercised the chain. Until a restart the saved chain
  `openai/gpt-4o` still runs via OpenRouter. Now ported: `~/starnet-next` `196e1d034` (local, not pushed).
- **Today's 03:00 chain (`bd16fd8c`, $1.25 lead + $1.01 DESIGNER):** Anthropic credit is back (run succeeded). Grant works
  (2 dispatches). SCOUT done ($0, codex). DESIGNER: 2 turns, 14,831 output tokens of brief in one `fs_write`, which ran 130 s
  -> "timeout" -> brief lost -> $1 worker cap -> PUBLISHER/QC never dispatched.
- **Root cause:** the pre-write checkpoint snapshot ran `git add -A` over ~4.8 GB of media in `W/webdesigner` (and 4.4 GB in
  `W/agent`); on this phone it hit its 15 s bound every time, saved no restore point, left `index.lock`. 11 write timeouts in
  `runs.jsonl` history (10 NIGHT4CHRIST, 1 DESIGNER). Fix `196e1d034`: `sidecar/checkpoint-store.js` `EXCLUDE_LINES` also
  names media extensions (png/jpg/webp/mp4/mov/mp3/wav/zip/pdf…, case-folded). Replay on the REAL workspaces (scratch shadow
  repo): webdesigner 15.2 s / none -> 1.8 s / created; agent 15.2 s / none -> 0.8 s / created. Test
  `test/checkpoint-media-exclude.test.js` 12 OK (4 fail on old code); 15 checkpoint suites (1,201) + 20 fallback/recovery
  suites green; full `test:fast` NOT run. Bug `qa/bugs/d326696d` (open until seen live). Trade-off: media has no undo point.
- **After the restart:** each agent's first write pays one gc + re-init of its oversized shadow repo (old restore points
  replaced by one media-free baseline; none were usable). Backups: `sidecar/checkpoint-store.js.bak-20261221-media-exclude`,
  `sidecar/index.js.bak-20261221-fallback-openai`, `test/fast.list.bak-20261221-media-exclude`. Undo: `git revert 196e1d034` + restart.
- **Next 3:** (1) owner yes -> clean restart (`.spend-pending` 0 first, `env -i` recipe); check `readlink /proc/<pid>/cwd`
  = starnet-next. (2) one owner-approved DESIGNER `fs_write` probe (or wait for Mon 12-28 03:00) and confirm
  `checkpoint.created` + write ok, then close d326696d. (3) owner decides DESIGNER's budget: a 15k-token brief on Fable costs
  ~$0.65 a turn, so the $1/worker cap is still tight (raise `STARNET_BUDGET_PER_WORKER` to 1.50, or split the brief).

### 2026-12-18/19 PST — audit + catch-up session
- **Audit moved to MY-BUSINESS:** the read-only Etsy audit (`scale-out/litedesignz-etsy/`, built with StarNet's read-only
  Etsy key, $0 spent, nothing changed on Etsy) is copied into the private MY-BUSINESS repo at
  `05-LISTING/litedesignz-etsy-audit-20261218/` (business.json, shop.json, listings.json, summary.json,
  listing_ids.json, competitors.json, AUDIT_REPORT.md). Scanned for keys/secrets — clean, public Etsy ids only.
- **Held, owner decides:** local-only `32afbe2b7` (12-17 Etsy audit) is still 1 ahead of the station branch in `~/starnet`.
  This repo is PUBLIC (no private branches exist on it): do not push `32afbe2b7` here; the audit now lives in MY-BUSINESS.
  Untracked `lambda_*.html` = saved Lambda Cloud docs/pricing pages (the "api_key" hits are documentation examples) — not pushed.
- **Station (read-only checks):** health ok, `.spend-pending` 0, ARMED, OmniRoute client key matches env (HTTP 200).
  Anthropic key VALID (free GET /v1/models 200), Gemini key valid; the blocker is Anthropic CREDIT. Chain `ebc4f07d`
  enabled, next Mon 12-21 03:00 PST, cap $5, `unattendedGrants` EMPTY (re-tick needed). Not paused (owner's call).
  **Fallback chain VERIFIED 2026-12-21:** saved chain `["openai/gpt-4o"]`, `saved:true`; the `openai/` prefix routes through
  the direct OpenAI provider (`OPENAI_API_KEY`, `api.openai.com`), not OpenRouter. Owner-approved minimal inference test
  returned `OK-GPT4O-DIRECT`, outcome succeeded, cost $0.053 (21,139 tokens in).
- **Etsy (read-only API):** 5 active listings, 13 tags each, 1 video each. Alt text is DONE on all 39 photos across the
  4 pack listings (Dec 20). Quinceañera and Sweet 16 already exceed the "5-10 photos" house rule (Etsy allows 20). Only ZIP
  wording is the deliberate "No ZIP files and no unzipping." Quinceañera video checked: courtyard, no wedding scene, no
  captions in frames every 2 s. Sweet 16 photos 10 and 11 are near-identical party-screen shots (likely the look-alike).
  Sweet 16 mockups show AI-made people while the AI note names only backgrounds — disclosure gap (etsy-rules L73;
  SB 1050 note, 2027-01-01). Pack listings say HD 1920x1080 (not 4K).
- **Pinterest worker fixed** (~/litedesignz-leads, private, backups `*.bak-20261218-pins`): each pack links to its own
  listing; quinceañera added; graduation retired (no listing); "4K"/"Final Cut" removed from pack copy; wedding / Sweet 16 /
  quinceañera pins use their listing's own cover photo (cache `pinterest/listing-covers/`). Tested on weeks 12-21 and 12-28:
  14/14 links right. Old pins in Downloads (`pin-3..5`, `week-of-2026-12-14`) still say 4K / link to the memorial pack.
- **LIVE-STREAM:** the real project is `/sdcard/Download/LIVE-STREAM-synced` (private GitHub, contains the old copy's
  commits); `/sdcard/Download/LIVE-STREAM` is the stale 12-16 original. Defects found (not fixed, another session works
  there): go-live rule names only the approvals folder; `.gitignore` `output/*` only covers root; render_clip title has no
  fade/rise; 11/13 `.sh` not executable; Higgsfield exits 75 after a paid POST (retry can pay twice); 5 contracts' input
  checks can never pass (placeholder paths). No rented GPU recorded.
- **Skills:** 40 installed; 8 need an own website (scale, scale-seo, spy, seo, search, web, page-writer, emails); 7 exact
  duplicate skill files in Downloads (2.2 MB). Nothing installed or deleted. champmack link token exposed in chat — rotate.
- **Later 12-18 (owner-approved):** the 8 `lambda_*.html` are committed LOCALLY as `e1488c0cd` (on top of held `32afbe2b7`; not
  pushed; third-party Lambda pages; the API page's private_key is the docs' "..." example). Never commit inside
  LIVE-STREAM-synced: its phone copy only fast-forwards from GitHub master (a local commit stops the 5-minute pull), and phone
  changes go up only through `_tools/phone_push.sh` to the `phone-sync` branch, which refuses the whole upload if any file
  looks like a key.
- **Skills (supersedes "nothing installed" above):** 7 website-only skills moved to `~/.claude/skills-removed-20261218/`
  (RESTORE.md). The Lead Playbook's Ultra Sales is installed (5 skills, basic tier; Apify, mailbox, Instantly and domain skipped, so it only writes to a file);
  work folder `~/litedesignz-leads/ultrasales-out/funeral-homes-usa`, seeded from the existing funeral-home list (identical
  `leads.py`; writer split: 204 of 647 fit and have an email). Setup stops at its step 1: the owner gives 3-5 emails
  they wrote, the offer and next step, the postal address. Reasons for the other 7 packs: MY-BUSINESS `00-SYSTEMS/knowledge-and-skills.md` (commits `d9ec00701`, `b00e3a17c`, pushed).
- **Pins:** weeks 12-21 and 12-28 dry-run 14/14 right; a real worker run at 16:32 says "Nothing today". Corrected copies of
  this week's Tue/Thu/Sat pins: `Download/litedesignz-pinterest-pins/week-of-2026-12-14/fixed/` (and Duet's folder).
- **Drive / credit:** the three pack folders are not on the phone and no Drive link is saved here; need the owner's three
  share links (the worker no longer needs them). Anthropic balance is console-only: platform.claude.com/settings/billing.

### 2026-12-14 PST (12-15 UTC) — TEAM SYNC: Claude Code + StarNet + Claude Duet + Higgsfield run LiteDesignz as one team
- **Start at `docs/litedesignz/TEAM-SYNC.md`** (who does what, 5 live listings, house rules, gaps, next work) and
  `docs/litedesignz/ADD-A-LISTING.md` (one procedure for Duet, Claude Code skill `etsy-add-listing`, PUBLISHER skill).
- **Live (read 12-14 19:0x PST):** health ok, sidecar 8820, `.spend-pending` 0, ARMED, save/roster rev **6244** CONSISTENT.
  Etsy read test: 5 active listings — 4634585355 custom video $200; packs $39.99: 4635920575 memorial, 4639672419 wedding,
  4640166209 quinceañera, 4640181405 Sweet 16. 0 drafts.
- **`scripts/etsy_draft.py`** (backup `.bak-20261215-preverify`): house rules checked before anything is sent (AI note,
  alt text on every image, digital files = PDF ≤ 20 MB, tags ≤ 20 chars, title ≤ 140; warns < 13 tags / < 5 photos) and a new
  read-only `verify <id> [SPEC]`. Offline test: bad spec refused with 4 reasons, good spec passes the dry run. Live verify of
  all 5 listings (GET only): **alt text missing on all 5**; memorial pack has 4 photos; custom video's download is a PNG.
- **`scripts/etsy_sync.py`** (backup `.bak-20261215-mirrors`): shop copy mirrored to publisher, scout, webdesigner, qceditor
  `etsy-shop/`; TEAM-SYNC.md + ADD-A-LISTING.md copied into `<agent>/litedesignz/` for agent, publisher, scout,
  webdesigner, qceditor, harvest on every sync (cron 6-hourly). Ran once by hand: ok, files present.
- **Dossiers** (route recipe, backups `W/agent.{save,roster}.json`, `authority-seal.json`, `cron.jobs.json`
  `.bak-20261215-teamsync`): NIGHT4CHRIST, SCOUT, DESIGNER, PUBLISHER, HARVEST `context` got the block "LITEDESIGNZ — THE LIVE
  SHOP (updated 2026-12-15)" (replaces the 11-28 FLAGSHIP note on SCOUT/DESIGNER/PUBLISHER; appended on NIGHT4CHRIST/HARVEST)
  + one role line each. Studio five rows byte-identical (not touched, routines stay OFF).
- **PUBLISHER skill "Etsy draft listings (API)"** rewritten via `POST /api/agent-skills/manage` `edit` (guard allow, scan safe;
  old body `~/.local/share/StarNet/skill-backups/publisher.etsy-draft-listings-api.SKILL.md.20261215`; repo copy
  `docs/litedesignz/SKILL-publisher-etsy-draft-listings-api.md`). Scheduled runs stop at spec + dry run.
- **Chain `ebc4f07d` → "LiteDesignz weekly beat"** (prompt via `POST /api/cron/update`; old KJV prompt
  `W/cron-ebc4f07d-prompt.bak-20261215-kjv.txt`; new one `docs/litedesignz/chain-ebc4f07d-litedesignz-beat.txt`). Text only:
  SCOUT evidence → DESIGNER pack brief + 59 Higgsfield prompts → QC_EDITOR reads ONLY the brief → PUBLISHER spec + dry run.
  Fixes the 12-07 stop (QC_EDITOR spent its $1 opening images; PUBLISHER never dispatched) without raising the $1/worker
  env cap (no restart). Cap $5, Mon 03:00 LA, next 12-21. **Not run** (no test fire — Anthropic is out of credit).
- **BLOCKED (owner):** (1) 12-14 03:03 chain failed `anthropic http 400 — credit balance is too low` after SCOUT ($1.57 lead +
  $0.28 SCOUT). All 10 agents are on direct Anthropic (Fable 5.2 ×4, Opus 5.5 ×6); fallback chain = OpenRouter, which has
  **$6.18 left of $45** (read 12-14) — one Haiku run there cost $3.82, so switching would empty it in 1-2 beats. Add Anthropic
  credit or choose a model plan. (2) The chain's `orchestrator` grant is gone (`unattendedGrants: []` after the prompt edit;
  NIGHT4CHRIST's dossier also changed) — re-tick it in SCHEDULES with the desk code from `sidecar.log`.
- Duet bundle: `Download/litedesignz-for-duet/` (pins week-of-12-14, Pinterest plan, how-it-works mockups, v7 title cards).


### 2026-12-13/14 — Garden of Memories v7 (owner's yes) + lead list done
- **gom_build.py v7** = v5 layout + v6 BT.709 colour (measured error 3.07 -> 1.53; order1 rebuilt: same 12,976 frames,
  0 px differ > 40 levels, checker pass) + four title cards in `gom_titles.py` (`--title-style hero|minimal|whole-soft|
  whole-print`, `--portrait`, `--portrait-crop`, `--intro-only`). Full 5:00 build with whole-soft passes verify_gom.
  Skill + SLIDESHOW.md + gom-tools copies updated; v5/v6 backups kept. Samples (fictional "Ricardo Alvarez" only) in
  slideshow/samples/, Downloads/litedesignz-video-samples/, DELIVERABLES + CENTRAL OUTBOX.
- Video skills: `video-editor` installed (read in full); photo-slideshow (Remotion), HyperFrames (risky), paid-AI ones
  skipped; audio-mixing passes but not needed (song measures -16 LUFS, limiter); memorial-tribute unread (GitHub limit).
  Higgsfield MCP is not connected to Claude Code here; not used.
- **Funeral-home leads DONE**: 647 homes (292 duplicates merged), 450 fit, 204 with a public email (53 general inbox),
  44 states; only 5 mention tribute videos on their sites. 9 names were street addresses (collector bug, two-line
  addresses) -> collector fixed (name from the linkName anchor), directory re-read, 9 names corrected by phone, 0 left.
  Next (owner): Gmail login at a private prompt + a postal address for CAN-SPAM, then a first batch of ~20 for approval.

### 2026-12-13 ~08:55 PST — LiteDesignz growth kit (all outside this repo, in `~/litedesignz-leads/`, private)
- **Skills installed** (`~/.claude/skills`, tested on Termux): `leads`, `lead-emails`, `humanizer`, `outcome`, `emails`,
  `email-writer`, `email-sender` (from Downloads), `skill-finder` (basic tier — the git push token was NOT copied into its
  key file; the classifier blocked it, correctly), `pinterest-organic`, `social-media-posts` (via skill-finder, files read).
- **Funeral-home leads:** 939 SELECTED independent members in 47 states (robots-allowed public results, 10 s delay),
  `out/funeral-homes-usa/`; `leads.py build` reading 659 sites in the background (started ~08:25). Nothing sent.
- **Pinterest:** plan `pinterest/pinterest-plan.md` (verdict Test, decision date 2027-03-13); 6 pins in
  Downloads/litedesignz-pinterest-pins/ (made from the 59 backgrounds, $0, checked by eye).
- **Daily prep worker** `worker/ld_worker.py`, cron `30 7 * * *` (verified firing under cron 08:52): Etsy deltas,
  next week's 7 pins + captions (Sundays), leads summary (rebuild on the 1st), email-queue count → Downloads/
  litedesignz-daily-report.md. Never sends, posts or publishes; no Higgsfield (credits need a yes per job).
- Termux:API app missing (termux-notification hangs) → report file only.

### 2026-12-13 — ETSY API connected (read works; drafts built, waiting on the owner's Etsy sign-in)
- **App key saved** through StarNet's route (`POST /api/servicekeys {name:"Etsy"}`) as `ETSY_API_KEY`
  (`keystring:shared_secret`, the form Etsy v3 needs in `x-api-key`); in `connectors/servicekeys.json`. The owner pasted the
  key in chat and chose to use it anyway (advised: regenerate the shared secret, re-save on the API KEYS page). Catalog
  policy keeps it `unattendedSupported:false`, so cron agents do not get it.
- **Read test PASSES** (`python3 -I scripts/etsy_read_test.py`, 2026-12-12 20:2x PST): shop LiteDesignz id 68905930,
  2 active digital listings — 4635920575 backgrounds $39.99, 4634585355 custom slideshow $200.00, 13 tags each.
- **Listing sync BUILT + LIVE-TESTED** — `scripts/etsy_sync.py` (GET only) writes `W/agent/etsy-shop/` `listings.json`,
  `listings.md`, `changes.jsonl` (new/gone/field changes), `sync.log`. Run twice → 0 changes; a planted local edit was
  detected (price, tags) and its test rows removed. Active listings only until the owner signs in (then also
  draft/inactive/expired/sold_out). **Not scheduled** — no cron on the phone; run it by hand or pick a schedule.
- **Draft tool BUILT, NOT YET RUN against Etsy** — `scripts/etsy_draft.py` (`login` PKCE S256 → token saved as StarNet
  key "Etsy OAuth"/`ETSY_OAUTH_API_KEY` compact JSON, auto-refresh; `finish "<url>"`; `status`; `draft SPEC.json
  [--dry-run]`). Drafts only: no updateListing call, refuses `state`, stops unless Etsy replies `state=draft`. Shapes
  from Etsy's OAS 3.0 spec + free probes (fake code → `invalid_grant`; draft without bearer → 401 "requires scope:
  listings_w"). Offline: dry run OK, `state` refused.
- **SIGNED IN 2026-12-12 22:22 PST** (owner set callback `http://localhost:3003/oauth/redirect` in the Etsy app, then
  granted): token saved as `ETSY_OAUTH_API_KEY`; `status` → Etsy user 1303729356, shop 68905930, 0 drafts. Renewal
  tested live (token forced expired → new access token + rotated refresh token saved). Sync now covers
  active+draft+inactive+expired+sold_out. Earlier "application isn't recognized" = callback URL not yet saved on the app.
  Fixed: the browser loaded the redirect twice and the 2nd load marked a successful login as failed (lock + keep
  first success; the fix itself not re-run through a real sign-in). **TEST DRAFT MADE 2026-12-12 22:24 PST** (owner's request): listing 4639116000, state=draft, $1.00, digital
  download, 1 image (201) + 1 digital file (201), 3 comma-joined tags read back as 3 separate tags; sync logged it as
  `new`. Owner should delete it on etsy.com (no listings_d scope by design). Drafts tool = VERIFIED end to end.
- **SYNC SCHEDULED 2026-12-12 22:27 PST** (owner's request): `cronie` 1.7.2-4 installed (only package, no upgrades);
  crontab `17 */6 * * *` (00:17/06:17/12:17/18:17 local) runs `etsy_sync.py --quiet`, output
  `~/.local/state/starnet/etsy-sync.cron.out`. crond started with the clean `env -i` recipe (no LD_PRELOAD/CLAUDE vars,
  checked in /proc). A temporary every-minute line fired at 22:27:01 (sync.log `ok listings=3 … changes=0`), then
  removed. Boot: `~/.termux/boot/20-crond` starts crond if absent — NOT yet tested by a reboot. Undo: `crontab -r`,
  kill crond by PID, delete `20-crond`.
- **PUBLISHER skill 2026-12-12 22:31 PST** (owner's request): custom skill "Etsy draft listings (API)" created for
  `publisher` via `POST /api/agent-skills/manage` (active, not withheld; guard 'caution' = the Etsy editor URL only).
  Steps: sync → read listings.md → spec JSON → `--dry-run` → draft → report id/link; never publish, never read keys.
  **LIVE-TESTED 2026-12-12 22:35 PST (owner's yes):** PUBLISHER run 12045475 (Fable 5.2, $0.914, 7 turns) — skill_view,
  shell_exec sync (exit 0), fs_write spec `W/publisher/drafts/test-publisher-dry-run.json`, shell_exec dry run (exit 0,
  same 3 lines as Claude's), no draft made. Its fs_read of `agent/etsy-shop/listings.md` was REFUSED (another agent's
  workspace) → sync now mirrors listings.json/.md to `W/publisher/etsy-shop/` and the skill points there (patched via
  route; the mirrored read itself not re-run). A first run ($0.037) got NO tools: `/api/run` is chat-only unless the body
  has `isTask:true`, and it carries no dossier unless `system` is sent (the page sends both). Cron/chain runs of PUBLISHER
  with this skill: not tested.

### 2026-12-11 — SONG: gom-music-nostalgic-long.mp3 is AUTOMATIC for every Garden of Memories order (read this block first)
- **Owner's final choice:** every slideshow order and customer request automatically gets
  `gom-music-nostalgic-long.mp3` (Nostalgic violin and piano, slow/mellow parts only, 7:19.5), fitted to the video's length.
  No "pick the song" step, no asking. test5 and test2 are kept as backups only (files + `docs/litedesignz/music/`).
- **Every order:** `python3 W/webdesigner/slideshow/gom_music_fit.py orders/<id>/song.mp3 --order orders/<id>/photos
  [--text orders/<id>/text.txt]`, then `gom_build.py ... --music orders/<id>/song.mp3`.
- **Fitting rule (owner):** Every version keeps the piano opening and the original's real ending; shorter videos drop or trim the middle only at the natural joins (the music's own breaths, and the build leaving on an even bar line onto the quiet passage's 5:24.78 downbeat). Never a mid-phrase cut, never an early fade-out. 37 versions from 5:01.4 to 7:59.5 (about 3-6 s apart): shortest 5:01.4 covers the 5:00 minimum; full song 7:19.5; a video a little past 7:19.5 gets the song extended by repeating part of the quiet B-minor passage at its own downbeats (up to 7:59.5); only past 7:59.5 does the tool refuse (exit 5) and the owner is asked.
- **Blend:** The song starts with the first scene; gom_build.py makes the video exactly as long as the song, so the song's real ending lands as the video fades out.
- Source + licence: `W/webdesigner/slideshow/music/src/` (Pixabay Content License, no Content ID); reference copy
  `W/webdesigner/slideshow/music/gom-music-nostalgic-long.mp3`. MP3s are never committed (`*.mp3` ignored). Record:
  `docs/litedesignz/SLIDESHOW.md` "Theme music", `docs/litedesignz/MUSIC-PICKS.md`; skill
  `~/.claude/skills/garden-of-memories-slideshow` (THEME MUSIC); tool copy `docs/litedesignz/gom-tools/gom_music_fit.py`.
- **Git (2026-12-11): PUSHED and verified with `git ls-remote`.** `feat/harness-backend` ->
  `origin/feat/harness-backend-station-20261124` includes `05c17b40a`, `bd7d25eed`, `b6cf189fb` (test2 theme) and
  `23c7df7f2` (gom-music-nostalgic-long = the automatic song). `phone-port-v0.15.4` on GitHub = `1e0273f28`
  (docs; the 11-28 notes wrongly said `ae58a3312` had been pushed then). Gitleaks: no leaks. Running code unchanged.


### 2026-12-08 — Garden of Memories slideshow v5 = LOCKED STANDARD (owner-approved) (read this block first)
- **Owner on order1 v5: "It came out perfect. I loved everything about it."** v5 is the standard for every future order.
  Defaults ARE the standard — a new order builds the approved way with **no extra flags**:
  `python3 W/webdesigner/slideshow/gom_build.py PHOTOS OUT.mp4 [--music] [--name] [--dates] [--text FILE]` →
  v5 layout (plain-bar trim; photos under 75% H grow to 82% H / 46% W; centred 62% across; clear of each building via
  `slideshow/bgs/LAYOUT.json` + 2% gap) and **soft-edge** style (default changed from original on 2026-12-08; `--style original`
  still available). Check with `verify_gom.py` v5 (style + layout check). Don't change defaults/numbers/LAYOUT.json without the owner.
- Dry check 2026-12-08: a new order folder (3 photos + text, no flags, 640x360) → v5, soft-edge, layout file loaded, verify pass.
- Saved: workspace files (backups `gom_build.py.bak-20261207-v4`, `.bak-20261208-pre-lock`); versioned copies
  `docs/litedesignz/gom-tools/` (gom_build.py, verify_gom.py, LAYOUT.json, order_crop.py, skill copy); skill
  `~/.claude/skills/garden-of-memories-slideshow/SKILL.md` (LOCKED STANDARD section). Record: `docs/litedesignz/SLIDESHOW.md`.
- order1 (first customer order): v5 video `gom-order1-soft-edge-v5.mp4` 7:12.533, 58 photos, 15 text cards, verify pass incl.
  layout 58/58 — DELIVERABLES `litedesignz-gom-order1-video-v5` (+ `-report-v5`, `-verify-v5`) and CENTRAL OUTBOX (runId `gom-order1`).
- Listing image: "HOW IT WORKS" 2000x2000 (`litedesignz-gom-listing-how-it-works`, runId `gom-listing-how`), owner-approved claims only.
- **Open:** order1 is silent (no song chosen; no royalty-free default track picked yet). Square/near-square photos at full
  size can touch the bottom-right corner flowers on some backgrounds (rule caps width at 46%; owner may lower it). Wide 4:3
  landscapes stay ~64% height by the rule.


### 2026-12-01 — photo styles added (read with the 11-30 block below)
- **gom_build.py v4 / verify_gom.py v4: `--style original|soft-edge`, default original.** original = crisp cream frame + shadow
  (proven byte-identical to v3 output); soft-edge = no frame, edges feathered into the garden over the outer 6% of the photo's
  short side only (faces never faded). Text cards, captions, timing identical. Skill updated: "Style: original|soft-edge" in the
  starter prompt → `--style`; none named → original, said in the report. Record: `docs/litedesignz/SLIDESHOW.md` "Photo styles".
- **Tests ($0, 10 photos, 1080p, verified):** style original **5:00.000**, style soft-edge **5:00.000** (9.98 s/photo, 2 text cards,
  all 57 backgrounds, style check 10/10 each; an original video checked as soft-edge fails 0/10). Stills + report registered in
  DELIVERABLES and CENTRAL OUTBOX (`litedesignz-gom-style-still-original`, `-still-soft-edge`, `litedesignz-gom-style-tests-report`);
  CENTRAL OUTBOX 285 rows, DELIVERABLES 327 cards. Notes committed locally, NOT pushed (owner asked).

### 2026-11-30 — slideshow team built; 137 LiteDesignz images (read this block first)
- **Goals (owner):** 2 of 3 met — **digital downloads** and **memorial slideshow videos** are done. **Reels are next.**
- **Slideshow tool — DONE and tested, nothing to Etsy, $0 spent.** Full record: **`docs/litedesignz/SLIDESHOW.md`**.
  Builder `W/webdesigner/slideshow/gom_build.py` **v3** (`PHOTOS_DIR OUT.mp4 [--music] [--name] [--dates] [--text FILE] [--size WxH]`);
  57 backgrounds `W/webdesigner/slideshow/bgs/00–56.jpg` (00 = intro); checker `W/webdesigner/workshop/gom-slideshow/verify_gom.py`
  v3; skill `~/.claude/skills/garden-of-memories-slideshow/SKILL.md`. Rules: any 1–60 photos ≥ 5:00; photos up to 14 s; garden-only
  scenes fill the rest; all 57 backgrounds in every video once each; customer text as timed cards on garden scenes only (never over a
  face), copied exactly. Backups of v1/v2 beside the files (`.bak-20261130-v1`, `-v2`).
- **Test results (all verified frame by frame by verify_gom.py, pass everywhere):** v3 **20 photos + 403-word made-up text →
  6:14.867**, 14 cards (174.9 s), 5.0 s/photo, 22 plain garden scenes × 5 s, all 57 backgrounds, 403/403 words exact, 2 captions
  exact, 0 cards over a photo; v3 **60 photos → 5:00.000**, 5.633 s/photo, all 57. v2 (before the all-57 rule): 60/20/10/3 photos all
  5:00.000 (5.63 / 14 / 14 / 14 s). v1 1080p 60 photos 5:20.000 (old timing; it is the registered 1080p test video). Refusals: 61
  photos (exit 2), exact and near duplicate (exit 3). Combined report `W/webdesigner/workshop/gom-slideshow/test-v3/gom-v3-tests.report.json`.
- **Registered (DESIGNER, runId `gom-slideshow`, project litedesignz):** DELIVERABLES `litedesignz-gom-slideshow-tool` (v1),
  `-test60-video`, `-test60-report`, `-tool-v3`, `-tests-v3`, `-notes-20261130`; CENTRAL OUTBOX the test video, both reports and the
  notes. `.py` files go to DELIVERABLES only (CENTRAL OUTBOX refuses .py by rule).
- **LiteDesignz images: 137 in BOTH CENTRAL OUTBOX and DELIVERABLES** (59 + 36 r4 backgrounds + 6 mockups + 36 separate crops),
  byte-verified. Detail + IDs: `docs/LITEDESIGNZ.md` "2026-11-30 additions".
- **Mon 11-30 03:00 chain ran (read-only look, not analysed further):** lead + SCOUT/DESIGNER/QC_EDITOR workers, **$4.76 total**
  (under the $5 cap); QC_EDITOR stopped on its $1 worker cap ($1.14); PUBLISHER was not dispatched; routine state ok, next 12-07 03:00.
  Save `_saveRevision` **5936**, integrity CONSISTENT, 0 receipts (14:3x PST).
- **Still open (owner):** (1) ~~pick a **royalty-free song**~~ DONE 2026-12-11 (gom-music-nostalgic-long, automatic); (2) the **missing-cards decision** — 33 DELIVERABLES
  cards (not LiteDesignz) vanished because 16 conversations were deleted from the page on 11-28 5:29–7:09 PM (34 cards from
  NIGHT4CHRIST's Faith Journal v8 chat and one SCOUT routine thread; 23 of 24 files still on disk) — Option 1 re-register the files as new
  cards (recommended) or Option 2 hand-undo the deletes (not advised); was the delete intended?; (3) light vs dark text-card lettering
  (dark name-card look used); (4) optional fresh 1080p v3 test render (~10 min).
- **Next steps:** reels (goal 3); answer the open items above; first real customer order through the skill (360p preview, then 1080p,
  verify, register both views).

### 2026-11-28 state (below; superseded where the block above differs: save rev, image count, chain ran)
- **Station:** v0.15.4 from `~/starnet-next`, branch `phone-port-v0.15.4`, code `93abce2bd`, tip `ae58a3312` (docs only; = GitHub). Launcher 8798, sidecar
  **8820** (since 2026-11-27 ~00:25). Production ARMED (persisted, 2026-11-21, unattributed). Save `_saveRevision` **5764**,
  integrity CONSISTENT. `.spend-pending/` 0. Env has `STARNET_TRUST_LOCAL_PEERS=1`, `STARNET_DESK_CODE_TO_LOG=1`,
  `STARNET_BUDGET_PER_WORKER=1.00`, `STARNET_BUDGET_WORKER_POOL=2.00` (the pool is ignored on v0.15.4: one cap covers lead + workers).
- **Models (roster, read 2026-11-28):** Fable 5.2 (`anthropic/claude-fable-5-2`) on NIGHT4CHRIST, DESIGNER, PUBLISHER, QC_EDITOR;
  Opus 5.5 (`anthropic/claude-opus-5-5`) on SCOUT, HARVEST, STORYWRITER, DIRECTOR, PRODUCER, COPYWRITER. approvalMode full on 8,
  ask on PRODUCER and COPYWRITER. Prices in `~/starnet-next/sidecar/providers/prices.js`: Fable 5.2 $8/$40 (fixed 11-26), Opus 5.5
  $4/$20 — both match the published prices. The "Opus price mismatch" is only the OLD 0.12.5 tree's table ($5/$25, Opus 5's price):
  it matters only after a rollback.
- **Routines:** only the chain `ebc4f07d` is ON — Mondays 03:00 America/Los_Angeles, next **Mon 11-30 03:00 PST**, lead Fable,
  cap **$5** for lead + all workers, $1 per worker (env), grant `orchestrator`, fingerprint `…cb99ede2` (still matches: NIGHT4CHRIST
  was not edited). All 10 other routines paused (`enabled:false`). Editing NIGHT4CHRIST's instructions/skills/model or the chain's
  prompt/model/skills drops the grant -> re-grant in SCHEDULES (desk code in `~/.local/state/starnet/sidecar.log`).
- **Commits (all pushed, verified by `git ls-remote`):** `~/starnet-next` `phone-port-v0.15.4`: `3c9c1fac3` (port), `0c10e9dd6` (QC JPEG +
  Fable 5.2 price), `93abce2bd` (retired page key). `~/starnet` local branch `feat/harness-backend` is pushed to
  **`origin/feat/harness-backend-station-20261124`** (its upstream setting points at `-20261122`, so `git status` says "ahead" — ignore;
  push with `git push origin feat/harness-backend:feat/harness-backend-station-20261124`): `0464184f4`, `8f5f9c3d4`, `55117de8f`,
  `168715ed3`, plus **`d227b5908`** (2026-11-28 notes; this hash line was added in the next commit). `~/starnet-next` also has docs-only
  **`ae58a3312`** (port-notes line) on top of `93abce2bd`, pushed — the running code is still `93abce2bd`.
- **Backups:** rollback set `W.bak-20261126-2236-pre0154` + env/launcher/boot `.bak-20261126-2236-pre0154` (keep to at least 12-03).
  Today: `agent.save.json`, `agent.roster.json`, `authority-seal.json`, `cron.jobs.json` `.bak-20261128-flagship`;
  `.deliverables/manifest.jsonl` + `deliverables.library.jsonl` `.bak-20261128-{redo,v5,text-v2,seasons,set2,set3}`;
  `webdesigner/styles/index.md.bak-20261128-garden`; notes `*.bak-20261128-handoff-final` (never commit any `.bak*`).
- **LiteDesignz = flagship line "Garden of Memories"** — everything is in **`docs/LITEDESIGNZ.md`**: shop text v2 (title "Garden Floral Digital
  Keepsakes and Memorial Designs"; no KJV, verses or watercolor), banner v5 + icon v4, master images (garden `f961bb96` / 4K `98f074fa`;
  peony "Eternal Love" `ed347807` / 4K `85c562e9`), all 20 slideshow backgrounds with job IDs (set 1 seasons, set 2 owner bouquets,
  set 3 remembrance flowers), the house style `webdesigner/styles/litedesignz-garden-of-memories.md` (active, main), Higgsfield credits
  (82 used — credit figure from November; owner's figures), rules, and the briefs in `docs/litedesignz/`. Etsy upload is blocked by a sign-in error: the
  owner uploads by phone. Digital downloads first; slideshows vs downloads undecided.
  - CLOSED 2026-12-21: The Dec 20-21 Graduation brief was a **StarNet pipeline test only** (NIGHT4CHRIST → SCOUT → DESIGNER → QC_EDITOR, QC returned PASS). It is
    NOT a real listing: no images generated, nothing published. The real Graduation and Engagement packs are being made **outside StarNet**
    (by Claude Duet / owner) with new flowers, not via Higgsfield. Closed — no further action in StarNet.
- **Flagship note in the dossiers (2026-11-28, through StarNet's routes):** DESIGNER, PUBLISHER, SCOUT `context` got the note
  (`POST /api/save` 5763 -> 5764, then full-roster `POST /api/roster` count 10; integrity CONSISTENT). **NIGHT4CHRIST held back** — any
  dossier edit changes its grant digest and Monday's chain would lose `orchestrator`; it gets the style default via `styles/index.md`.
  Side effect: the paused SCOUT routine `3d117f09` (grant `connectors`) was fingerprinted on SCOUT's old text — re-grant it if it is
  ever turned back on. Recipe: `STATION_FIELD_NOTES.md` "v7 dossier edit through StarNet's routes (2026-11-28)".
- **Rules (owner):** everything through StarNet and the Outbox (register in BOTH CENTRAL OUTBOX and MY WORK ▸ DELIVERABLES); Higgsfield
  to upgrade images (show the credit cost first); no Bible verses on LiteDesignz shop images; agents run unattended; nothing published by
  agents; no new keys/accounts; no model/cap/routine change without the owner's yes; back up before every edit.

- **Higgsfield-vs-Outbox check (2026-11-28 ~08:50 PST, $0): 59 LiteDesignz images in BOTH CENTRAL OUTBOX and DELIVERABLES, byte-verified by page-style ticketed fetch, no duplicates.** 8 added: garden master `f961bb96` and its 4K `98f074fa`, peony "Eternal Love" `ed347807` and its 4K `85c562e9`, banner v5 source `9e9c5ccf`, icon v3 base `33a0bd39` and its 4K `a05ad363` (each registered in BOTH views), and icon v3's DELIVERABLES card re-added as `litedesignz-icon-500x500-v3-card2` (the old card was cleared 11-27 10:44 and a cleared ID stays hidden). Left out on purpose: the 25 Higgsfield 2K drafts made before each upscale and the 2 widening (outpaint) steps — the same pictures at lower resolution; the style file is a note, not an image (exists, not registered). Backups `.deliverables/manifest.jsonl`, `deliverables.library.jsonl`, `deliverables.store` `.bak-20261128-hfcheck`. Check script + result: `docs/litedesignz/verify/` (`check-all.mjs`, `final.txt`).

## OWNER STEPS STILL OPEN
1. SETTINGS ▸ PROVIDERS: remove the browser's saved **ANTHROPIC** and **GEMINI** keys (row ✕ REMOVE -> ✕ CONFIRM within 5 s). Harmless
   since 11-27 (station drops them for page runs), but they are old keys.
2. Tap **MY WORK ▸ CENTRAL OUTBOX** once (owner's own open step; LiteDesignz rows: filter Project = litedesignz).
3. [11-30: it ran, $4.76 under the $5 cap; QC_EDITOR hit its $1 worker cap ($1.14); PUBLISHER not dispatched — owner to decide whether to raise the per-worker cap.] After **Mon 11-30 03:00**: check the chain's cost against the $5 cap (`runs.jsonl`, lead `ebc4f07d`). PUBLISHER (Fable) may need more
   than the $1 per-worker cap — raising `STARNET_BUDGET_PER_WORKER` needs the owner's yes and a restart (receipts 0, not within 12 h of 03:00).
4. Delete `W/.secrets/provider-keys.json.bak-20261126-pre-remove` (holds the two OLD keys, mode 600) once satisfied.
5. **RESTORE question:** at 22:43 on 11-26 three boot-offer RESTOREs ran (additive: 17 old conversations came back incl. "(restored copy)"
   duplicates, 2× General). Did the owner press RESTORE, and keep or delete the duplicates?
6. **Repo private?** `~/starnet` is public; the notes name the shops, job IDs and station layout (no secrets). Owner's call.
7. Opus price: no action on live (see Models); only relevant if the station is rolled back to 0.12.5.
8. ~~**[11-30] Royalty-free song** for the slideshow default music~~ DONE 2026-12-11: gom-music-nostalgic-long.mp3, automatic for every order (see CURRENT STATE).
9. **[11-30] Missing DELIVERABLES cards** (33, hidden by the 11-28 conversation deletes) — Option 1 / Option 2, see the 11-30 block.
10. Older open items still stand (below): approve/reject Outbox items, "Verses for Hard Days" publish, Commander-dossier cd_32, two
   withheld skills, `shell.exec` jail, $60 capital ceiling vs ledger.

## NEXT STEPS (for the next session)
1. Before anything: `/starnet-live-health`; `ls W/.spend-pending`; `node scripts/agent-config-integrity.mjs` (in `~/starnet-next`).
2. Monday 11-30 after 03:00: read the chain run (cost, workers, outputs). Register its outputs in both Outbox views by hand if the run-end
   collector missed shell outputs (`docs/LITEDESIGNZ.md`, helpers `register-set.sh` / `verify-set.mjs`).
3. LiteDesignz products: wait for the owner's choice (slideshows vs downloads); default style = Garden of Memories.

### Knight memory (LIVE-STREAM repo, 07-LLM/knight-memory/) — expanded 2026-12-24
- Built 7 new research notes under `research/`, all `load: no` in index.json: jesus-deity-evidence.md, trinity-evidence.md, islam-quran-jesus.md, atheism-skepticism.md, original-languages.md, translations-comparison.md, jehovah-witnesses-unitarians.md. Plus quran-surah2-primary.md (verified Qur'an primary source from al-quran.cloud API: Surah 2:41/75/85/136 and Surah 3:3/50 quoted word-for-word).
- All KJV quotations verified word-for-word against kjv/whole-bible.txt; `_tools/check_knight_memory.py` passes (exit 0). Opponent arguments presented as categories NOT yet quoted from original sources (Watchtower/NWT, Unitarian, Muslim scholar, atheist/skeptic sources all unfetched). Original-language word studies and translations comparison are planned, not sourced.
- Nothing committed, pushed, or changed on master. Working tree has staged change to research/1-john-5-7.md (TR expansion) + 8 untracked new files. No StarNet, Etsy, or production files touched.
- Next session: retrieve opponents' original publications (Qur'an.com surahs 5/6/7/10/61, UUA beliefs, JW/Unitarian sources), complete original-language word studies, fetch planned Bible translations, research early Christian writings.

### Verify (read-only, free)
`curl -s -m4 127.0.0.1:8787/api/health`; `GET /api/production/status`; `GET /api/cron` (chain enabled, grant, cap 5);
`GET /api/outbox?agent=agent` (198 rows on 11-28; 59 LiteDesignz images); `GET /api/deliverables?agent=agent` (304 total on 11-28; 59 LiteDesignz images); roster models from
`W/agent.roster.json`. Header `x-starnet-token` from `~/.config/starnet/env`.

# v0.15.4 SWITCH-OVER — DONE 2026-11-26 (record below; superseded where it disagrees with CURRENT STATE above)

## Owner decisions for the switch-over (DECIDED 2026-11-26 ~22:00 PST, Thursday night, owner)
1. **Chain budget on v0.15.4: $5.00 per run (`maxCostUsd: 5`), covering the lead AND all workers** (one spend pool on
   v0.15.4). Only the cap changes; the `orchestrator` delegation grant stays. Checked in the port's code: `maxCostUsd` is not
   in `cron-store.js` `RUN_FIELDS` (so the edit does not revoke the grant) and `handleCronUpdate` asks for no desk code for a
   cap edit (only for adding grants). Applied to the 8788 copy in P5 and to live after S8 (on v0.15.4, not on 0.12.5 —
   on 0.12.5 a $5 cap would mean $5 lead + $2 worker pool). Rollback restores the $2.00 cap with the backup.
2. **Desk codes:** turn on `STARNET_DESK_CODE_TO_LOG=1` and `STARNET_TRUST_LOCAL_PEERS=1` (S5). Trade-off accepted: anything
   that reads `sidecar.log` can read a desk code.
3. **Higgsfield key leak:** no separate 0.12.5 patch — the switch-over fixes it.
Running order: P5 -> S0..S12, one step at a time with its test; Claude stops for the owner before any spend (P5 / S10), any
desk code, and any failed test. No push.

## P5 RESULT (2026-11-26 22:15–22:26 PST, owner's yes; real keys on the 8788 copy; $4.71 spent)
Launcher: `~/starnet-next-work/tests/run-test-station-REALKEYS.sh`; output `~/starnet-next-work/test-output/p5-realkeys/`
(`runnow.ndjson`, `test-station.log`, `pre-test-snapshot/`). Build `3c9c1fac3` (0.15.4, clean). Copy chain cap set to $5 (grant kept).
- Lead NIGHT4CHRIST (Fable) `6d1a4ec8`: done/succeeded, 13 turns, **$2.16**. 3 sequential team.dispatch, unattended via the grant.
- SCOUT `d09041cf` (Opus 5.5) $0.34 succeeded · QC_EDITOR `effc21bc` (Fable) $1.17 succeeded (Psalm 46:1 kit passed) ·
  **PUBLISHER `d06437de` (Fable) $1.04 out_of_budget** at the $1 per-worker cap, no draft. DESIGNER not dispatched (kit reused).
- Total **$4.71** (runs.jsonl; ledger rows carry no usd). 0 Apify, 0 image generations. 3 host handoff files, +1 Outbox row.
- Cause of the PUBLISHER stop [Likely]: the chain prompt names the LIVE path `~/.local/share/StarNet/workspaces`; on the copy the
  workers' file tools are jailed to the copy, so PUBLISHER could not reach its sources and burned turns. On live the paths match.
- **Isolation finding:** the copy's agents read the LIVE kit via unjailed `shell.exec` (P0 cd082d49); QC_EDITOR's shell cwd stuck in
  the live kit folder and it created `qc-psalm-46-1/` (preview JPGs) inside LIVE `webdesigner/outbox/psalm-46-1-kit/download/`
  06:22:11Z, moved it to live `qceditor/` 06:22:28Z, then to the copy 06:22:47Z. Live contents are back as before (kit files'
  mtimes 11-26 03:0x unchanged); everything else it did on live was reads. Same behaviour exists on 0.12.5.
- Money note: a Monday run where DESIGNER builds a new kit will likely exceed $5 (this run had no DESIGNER stage).
- Owner (22:3x): go on to S0–S12; KEEP the $5 pool and the $1 per-worker cap.

## SWITCH-OVER PROGRESS (TS=20261126-2236, also in `~/starnet-next-work/SWITCHOVER_TS`)
- S0 all 7 true (outbox 137, rev 5603). S1 tabs closed (owner). S2 0.12.5 stopped clean 22:36 (receipts 0 before/after).
- S3 backups: `workspaces.bak-20261126-2236-pre0154` (diff -rq: identical, 8,324 entries), `env.bak-…`, `start-starnet.sh.bak-…`,
  `~/.termux/start-starnet.bak-…`; S4 `cron.jobs.json.bak-…`. S5 env +2 lines (mode 600). S6 launcher line 14 -> `$HOME/starnet-next`.
- S7 v0.15.4 UP 22:38: launcher 9843, sidecar **9868**, build 3c9c1fac3 clean, environ clean, ARMED persisted, chain enabled +
  grant + $2 + gateBlocked false, outbox 137, 3 grant fingerprints recorded, no errors. **Differs from the plan:** the boot is
  KEYED, not "unkeyed" — `STARNET_CONNECTOR_ENCRYPTION_KEY` (in the env) keys the authority seal, so `agent.roster.json` was sealed
  once (`authority-seal.json`). Approval modes/models unchanged (8 full, 2 ask), integrity CONSISTENT, nothing dropped.
  CONSEQUENCE: a hand edit of agent.roster.json outside StarNet is no longer obeyed (read as its safe default) — change agents
  only through StarNet's own routes/page from now on; keep STARNET_CONNECTOR_ENCRYPTION_KEY in the env.
- S8 DONE 22:43 (owner opened the page): save v7; `agent.save.pre-history-ref.json` = the exact v6 save (rev 5603, content-identical
  to the backup); integrity CONSISTENT; 10 models unchanged; routing no longer held (`/api/routing/lines/stats`). Also at
  22:43:13/27/41 three boot-offer RESTOREs of preserved `agent.save-conflict-*` copies ran (backups
  `agent.save-before-restore-*.json`): ADDITIVE ONLY — 17 conversations came back (old routine sessions + "(restored copy)"
  duplicates incl. 2× General); nothing removed (all 79 v6 conversations present). Owner to confirm they pressed RESTORE.
- Chain cap set to **$5** on live 22:5x (`cron.jobs.json.bak-20261126-2236-pre-cap5`); grant kept (grantsDropped []); other routines
  unchanged (every routine also gained a host-written `intakeBinding` observation — not editable, not used to dispatch).
- **Grant check for Monday [Certain]:** NIGHT4CHRIST's roster `system` changed 12,265 -> 10,900 chars (the accepted v7 dossier
  refresh) but `GrantedContext.instructionsOf()` is byte-identical (7,899 chars) and its digest `cb99ede2…` equals the chain's
  stored `grantDrive` — Monday's fire keeps `orchestrator`.
- **"failover (auth) … claude-fable-5-2 → anthropic/claude-haiku-5.5" (22:44, owner saw it) — ROOT CAUSE [Certain]:** the
  BROWSER's saved Anthropic key (localStorage, fp 833e21f4) is an old key: free `GET /v1/models` -> **401 invalid x-api-key**;
  the env key (fp b952d106) -> 200. On v0.15.4 a page run sends the browser's key with every run (per-run key wins), so three
  page-started NIGHT4CHRIST runs (goal decomposition etc., `27de5e86` `26090e78` `157c2210`) failed auth and fell over to
  OpenRouter Haiku ($0.007). The page also handed both its keys to the station at 22:42:58 (`.secrets/provider-keys.json`; its
  Gemini key is the OLD 3ee737a7, env has 77849313). Unattended runs are NOT affected: credential-store order is keychain
  (desktop only) > environment > page copy, and a cron run passes no per-run key -> env key (P5 proved it with Fable).
  FIX = owner, in the StarNet page: clear (or replace) the saved ANTHROPIC and GEMINI keys; a run with no page key uses the
  station's env key. Claude must not type keys.

## 2026-11-26 ~23:00–23:45 PST — owner's 7-step list (stay on v0.15.4; no new keys, no paid runs, no Apify)
1. **Station page copies REMOVED** (owner's yes): `POST /api/providers/engine-key` empty body for anthropic + gemini -> tombstones,
   `keySource: environment`, `unattendedReady: true` (backup `.secrets/provider-keys.json.bak-20261126-pre-remove`, mode 600 — it
   still holds the two OLD keys; delete it once the owner is satisfied). Free check: env Anthropic key `GET /v1/models` 200 (Fable 5.2
   + Opus 5.5 listed), env Gemini 200. **Owner still to clear the browser's own copy:** SETTINGS ▸ PROVIDERS -> ANTHROPIC key row ->
   ✕ REMOVE -> ✕ CONFIRM (within 5 s); same on GEMINI. Until then, runs the PAGE starts still fail over to Haiku.
2. **S9 (read-only):** chain ON, `0 3 * * 1` America/Los_Angeles, next Mon 11/30 03:00 PT, `$5`, grant `orchestrator`, fingerprint
   unchanged, not gate-blocked; `/api/outbox` 137 rows; page ships CENTRAL OUTBOX (`outbox.js` 200). The window opening on screen is
   the owner's tap to check. Restored copies left alone (owner did not press RESTORE).
3. **QC accepts JPEG** — `~/starnet-next/sidecar/tools/builtin/image-qc.js` (backup `.bak-20261126-jpeg-qc`): `parseJpeg`/`parseImage`
   (SOI, segment lengths, SOFn dimensions, SOS, EOI; DPI from JFIF unit 1/2). Kits NOT regenerated. Test `test/image-qc-jpeg.test.js`
   (21 OK; fails on the old module) in `test/fast.list`; record `qa/bugs/1b5addcc` (register OK, 463). Siblings green:
   studio-qc-integration 59, print-prep 46, studio-orchestration 11, qa-bugs-register, source-text-integrity, persist.lint.
4. **Opus 5.5 price correct** ($4/$20, cache read 0.05x = $0.20) vs platform.claude.com pricing — no change. **Fable 5.2 wrong in
   v0.15.4** (no row -> Fable 5 $10/$50, read 0.1x; published $8/$40, read $0.20) — **FIXED (owner's yes, 23:5x):** own rows for Fable 5.2 + Mythos 5.2 at
   $8/$40, cacheRead 0.025 (backup `prices.js.bak-20261126-fable52`); test `test/prices.fable52.port.test.js` (11 OK; 6 fail on the old
   table) in fast.list; price/budget/cap suites green (provider.prices 27, prices.all-providers 140, context.price-tier-window 92,
   claude-cli-effort 222, thinking-binding 120, native-defer 180, unpriced-ceiling 52, routine-cost-cap.port 13, budget-caps 77).
   Billing still books cache reads at the family 0.1x by design (safe direction); `cacheRatesOf` reads 0.025.
5. **Secret sweep — CLEAN** (both repos, every tracked file + full history of all refs: `~/starnet` 18,298 commits, `~/starnet-next`
   18,175). (a) The 15 REAL secret values (every env key/token, the 2 old browser keys, the GitHub credential, OmniRoute client key,
   the Kling key in the settings backup, the test token) searched verbatim: **0 hits anywhere**. (b) Strict real-format keys
   (`sk-ant-api…`, `sk-or-v1-…`, `sk-proj-…`) outside test/: 0 in the tree; 7 history commits, all synthetic and saying so
   (`abcdef…abcdef`, "native proof not real key", "live fake", "recipe lanes mock", "tasks regression dummy"; 22–41 chars vs 73 for
   a real OpenRouter key). (c) gitleaks: history 121 / tree 39 (`~/starnet`), 4 / 127 (`~/starnet-next`) — every one a test fixture,
   placeholder (`YOUR_TOKEN`, `<workspace-lineage-http-token-32bytes>`), SHA-256, asset/budget key name, the literal
   `BEGIN RSA PRIVATE KEY` in a redaction list, or Edge-TTS's public client constant (`sidecar/edgetts.js`). Nothing moved to env.
   One account identifier (an Airtable user id, not a credential) redacted from tracked `docs/CLAUDE_ARCHIVE_20261120.md`
   (backup `.bak-20261126-redact`); it stays in public history — no rewrite (owner's call). Reports (redacted, no values):
   session scratchpad `secret-scan/`.
6. **Committed + pushed** (owner's yes, sweep clean): `~/starnet-next` `phone-port-v0.15.4` = `3c9c1fac3` (the port) + `0c10e9dd6`
   (QC JPEG + Fable 5.2 price), pushed to GitHub as branch `phone-port-v0.15.4`; `~/starnet` `feat/harness-backend` (docs: 0464184f4,
   8f5f9c3d4 and the commit carrying this line) pushed to `feat/harness-backend-station-20261124`. Left out on purpose: every `.bak*`,
   `OMNIROUTE-REPAIR-CHECKPOINT.md`, untracked notes/scratch (`chat`, `detox-run*`, `.ob.json`, …). Not done: the authority-census
   matrix re-capture (it pins to a commit; owner decision, see PHONE_PORT_NOTES 3g).

## 2026-11-27 ~00:10–00:30 PST — browser's old keys stop riding page runs (owner asked; no tap needed)
- The page does NOT forget its own key when the station holds a REMOVE tombstone (harness.js boot hand-over only keeps its rev),
  so every page chat kept sending the OLD Anthropic key. **Station-side rule added** (`~/starnet-next/sidecar/index.js`, backup
  `.bak-20261127-retired-page-key`): in `handleRun`, when the page sends a key for provider X AND X's station page copy is a REMOVE
  tombstone AND the station's own key for X comes from the environment, the body's key / spare keys / endpoint are dropped and the
  run uses the env key. A key saved deliberately in any page replaces the tombstone and is honoured again. No key added, changed,
  deleted or logged; the browser's localStorage still holds the old keys (harmless now).
- **Proof, free + offline** (8788 copy, sandbox HOME, offline guard, fake keys, Anthropic -> local mock recording only key
  fingerprints): pristine v0.15.4 sent the removed OLD key (`c767487f`) = the live bug; the fix sent the ENV key (`c784a2db`) on
  `claude-fable-5-2`, run done/succeeded, 0 fallbacks; a NEW key saved afterwards (`00f7c54e`) was used. Scripts + logs: session
  scratchpad `pagekey/`. Copy's key file restored. Regression suites green: credential-store.no-crossing 145, engine-credential 169,
  engine-key-sync 49, route-authority census, persist.lint 102, source-text-integrity, failopen-ratchet 151.
  `credential-store.endpoint-pair.e2e` fails identically on the pristine baseline (Android boot-token fixture) — pre-existing.
  Covered since 2026-11-27 by `test/retired-page-key.e2e.test.js` (http.list; 21 OK; on pristine v0.15.4 row 2 fails).
  `credential-store.remove-rotate.e2e` 117/117 on both trees (run via `run-test-clean.sh`).
- **Live** after a clean restart 00:2x (receipts 0, nothing in flight, ~50 h before Mon 03:00): launcher **8798**, sidecar **8820**;
  chain $5 + grant, ARMED, outbox 137, integrity CONSISTENT. Live preconditions hold (both tombstones, env keys); env key
  `GET /v1/models/claude-fable-5-2` -> 200. No page run has happened since the restart, so a live page-run row is still to be seen:
  the next page chat should log `[credentials] a page sent a saved anthropic key …` once and record `anthropic/claude-fable-5-2`
  with no fallback in runs.jsonl.
- **Committed + pushed** (owner's yes; staged diff scanned: scan-staged hits = the test's 4 fake keys only, gitleaks clean, 0 of 13
  real secret values): `phone-port-v0.15.4` = **`93abce2bd`** on GitHub (verified by ls-remote). This handoff edit is local only.
7. **Restart 23:3x** for the QC fix (receipts 0, nothing in flight; ~51 h before Mon 03:00): launcher **8612**, sidecar **8637**, clean
   environ, ARMED, chain $5 + grant, outbox 137, routing not held, integrity CONSISTENT, 0 error lines.
   **Second restart 23:5x** for the price fix (same checks, all held): launcher **15531**, sidecar **15547**.

## Where the upgrade stands (plan steps 0-6)
| Step | What | State |
|---|---|---|
| 0 | Plan the 0.12.5 -> v0.15.4 upgrade | DONE |
| 1 | Install v0.15.4 in a sandbox (`~/starnet-next`) | DONE |
| 2 | Termux fixes (4) | DONE |
| 3 | v7 data move tested on a copy (8788) | DONE ($0) |
| 4 | Shop-safety port (production gate, Apify cap, schema guard, Etsy lifecycle) | DONE ($0) |
| 4b | Pipeline port (orchestrator grant, handoff files, studio tools, Central Outbox + approval commits, studio video pipeline, integrity script, skill) + full regression sweep + per-routine spend cap | DONE ($0) — this session |
| 5 | ONE real-key chain test, capped (owner's yes; spends) | NOT STARTED |
| 6 | Switch-over (cutover) of the live station | NOT STARTED — needs the owner's yes; steps below |

**Commits (2026-11-26 night, LOCAL ONLY — nothing pushed: repo public).** The repo is public and these notes describe the
Higgsfield key leak that is live on 0.12.5, so no push until the owner decides (and ideally after the switch-over fixes it):
- `~/starnet` `feat/harness-backend`: **`0464184f4`** docs (CLAUDE.md, handoff.md, STATION_FIELD_NOTES.md) + the commit that
  adds these hashes (see `git log -2`). Branch is ahead of `origin/feat/harness-backend-station-20261124`; do NOT push.
- `~/starnet-next` new local branch **`phone-port-v0.15.4`**: **`3c9c1fac3`** — the whole port (183 files) on top of upstream
  `124b20a6b`. No upstream set; its `origin` (= `~/starnet`) untouched. Restore anything with `git -C ~/starnet-next show 3c9c1fac3`.
- Both scanned before committing: gitleaks (no leaks) + `~/starnet-next-work/tests/scan-staged.sh` (keys, tokens, desk codes,
  account-like digits): every hit reviewed — timestamps, paths, a PNG/MP4 fixture, variable names, test-only tokens.
- Not committed on purpose: the `*.bak-20261126-port` backups; other sessions' untracked files (e.g. OMNIROUTE-REPAIR-CHECKPOINT.md).
  `sidecar/cron-orchestrator.js` has no local change (already committed earlier in `b82cc582d`).

**Live station = 0.12.5 on :8787, untouched by all of the above.** Nothing committed, pushed, restarted or spent; no key,
model, cap or routine changed. All tests ran on the copy `~/starnet-testws/` on port 8788 with a sandbox HOME, every
non-loopback connection blocked (`offline-guard.cjs`) and an obviously fake Anthropic key.

## Live state (read-only, 2026-11-26 ~19:30 PST — re-check before acting, it drifts)
- Sidecar **12486**, launcher **12468**, health ok, OmniRoute up. `.spend-pending/` empty.
- `agent.save.json` `_saveRevision` **5603**; integrity CONSISTENT (`node scripts/agent-config-integrity.mjs`).
- Models: **Fable 5.2** (`anthropic/claude-fable-5-2`) on NIGHT4CHRIST (`agent`), DESIGNER (`webdesigner`), PUBLISHER, QC_EDITOR
  (`qceditor`); **Opus 5.5** (`anthropic/claude-opus-5-5`) on SCOUT, HARVEST, STORYWRITER, DIRECTOR, PRODUCER, COPYWRITER.
  Fallback chain (OpenRouter): claude-haiku-5.5 » gemini-3-flash-preview » gpt-5-mini.
- Production **ARMED** (`.production-arm.json`: `{"armed":true,"at":"2026-11-21T08:32:28.502Z","by":"unattributed"}`).
- Routines: only the chain **`ebc4f07d` is ON** — `0 3 * * 1` America/Los_Angeles (next **Mon 11-30 03:00 PST**), lead
  `anthropic/claude-fable-5-2`, `maxCostUsd` $2.00, `unattendedGrants: ['orchestrator']`. Five others paused (09:30 decision).
- Live env (names; values read only for non-secrets): `STARNET_CRON_MAX_RUN_MS=1200000`, `STARNET_BUDGET_PER_WORKER=1.00`,
  `STARNET_BUDGET_WORKER_POOL=2.00`, `STUDIO_PROVIDER=openai`, `STUDIO_MODEL=gpt-6-luna`, `ANTHROPIC_BASE_URL` = api.anthropic.com,
  keys for Anthropic/OpenRouter/OpenAI/Gemini/HF/Kling/OmniRoute. **No `STARNET_TRUST_LOCAL_PEERS`** (v0.15.4 needs it — step S5).
- Git `~/starnet`: branch `feat/harness-backend`, tip `006c1646e` (the chain-retry fix, committed + pushed 11-26 12:41; 0/0 with
  `origin/feat/harness-backend-station-20261124`). Modified: this file, CLAUDE.md, STATION_FIELD_NOTES.md (docs, this session).

## Where everything is
- **`~/starnet-next`** — upstream v0.15.4 (`124b20a6b`, detached HEAD; a local clone whose `origin` is `~/starnet`), with the
  whole port applied, UNCOMMITTED. Own `node_modules` (`npm ci --force --ignore-scripts`; node-pty built from source; sharp wasm).
  Write-up: `~/starnet-next/PHONE_PORT_NOTES.md` (sections 1 Termux, 2 shop safety, 3 pipeline incl. 3g sweep fixes, 4 tests).
  **183 changed/new files** (`~/starnet-next-work/changed-files.final.txt`): the 115 by category below, plus **68 HTTP-list tests**
  that now arm their own sandbox (one line each; list in `test-output/sweep2/http-gate-list.txt`):
- **Termux fixes** (4): `sidecar/persist/replace.js`, `sidecar/process-identity.js`, `sidecar/workspace-owner.js`, `test/workspace-owner-election.test.js`
- **Production gate + routine caps** (5): `sidecar/cron-driver.js`, `sidecar/cron-store.js`, `sidecar/deskproof.js`, `sidecar/index.js`, `sidecar/production-gate.js` (new)
- **Apify cap** (4): `sidecar/hostquota.js` (new), `sidecar/mcp/manager.js`, `sidecar/mcp/translate.js`, `sidecar/tools/builtin/web.js`
- **Routine permission + delegation** (6): `sidecar/capability/project-tools.js`, `sidecar/dispatch-budget.js` (new), `sidecar/handoff-store.js` (new), `sidecar/inputpolicy.js`, `sidecar/permissions.js`, `sidecar/tools/builtin/orchestration.js`
- **Print & studio tools** (8): `sidecar/tools/builtin/higgsfield.js` (new), `sidecar/tools/builtin/image-qc.js` (new), `sidecar/tools/builtin/mockup-compose.js` (new), `sidecar/tools/builtin/openai-image.js` (new), `sidecar/tools/builtin/print-prep.js` (new), `sidecar/tools/builtin/stock-image.js` (new), `sidecar/tools/builtin/vector-export.js` (new), `sidecar/tools/builtin/video-probe.js` (new)
- **Deliverables register + Outbox (server)** (6): `sidecar/apitickets.js`, `sidecar/capability/registry.js`, `sidecar/deliverable-files.js` (new), `sidecar/deliverable-manifest.js` (new), `sidecar/tools/builtin/outbox.js` (new), `sidecar/video-verify.js` (new)
- **Outbox UI (frontend + website mirror)** (12): `frontend/app/apiticket.js`, `frontend/app/outbox.js` (new), `frontend/app/stationui.js`, `frontend/app/toolprops.js`, `frontend/css/app.css`, `frontend/index.html`, `website/app/app/apiticket.js`, `website/app/app/outbox.js` (new), `website/app/app/stationui.js`, `website/app/app/toolprops.js`, `website/app/css/app.css`, `website/app/index.html`
- **Studio video pipeline** (5): `sidecar/audio-finish.js` (new), `sidecar/cron-orchestrator.js` (new), `sidecar/higgsfield-video.js` (new), `sidecar/project-orchestration.js` (new), `sidecar/video-providers.js` (new)
- **Integrity script + skill** (3): `scripts/agent-config-integrity.mjs` (new), `sidecar/skills/library/judgment-rubrics.md` (new), `test/agent-config-integrity.test.js` (new)
- **Tool guards / catalog / persist** (4): `sidecar/etsy-workflow.js` (new), `sidecar/tools/catalog.js`, `sidecar/tools/registry.js`, `sidecar/tools/tool.js`
- **Tests: ported phone tests** (27): `test/deliverable-files.test.js` (new), `test/deliverable-manifest.test.js` (new), `test/dispatch-handoff-race.test.js` (new), `test/dispatch-lease-invariant.test.js` (new), `test/etsy-workflow.test.js` (new), `test/headless-dispatch.test.js` (new), `test/higgsfield-registry.test.js` (new), `test/higgsfield.test.js` (new), `test/hostquota-run-cap.test.js` (new), `test/mockup-compose.test.js` (new), `test/openai-image.test.js` (new), `test/orchestration-deliverables.test.js` (new), `test/outbox-approval-route.test.js` (new), `test/outbox-large-artifact.test.js` (new), `test/outbox-nine-agents.test.js` (new), `test/outbox-route.test.js` (new), `test/outbox-studio-bridge.test.js` (new), `test/outbox-tools.test.js` (new), `test/outbox-ui.test.js` (new), `test/outbox-unverified-approval.test.js` (new), `test/print-prep.test.js` (new), `test/stock-image.test.js` (new), `test/studio-capture.test.js` (new), `test/studio-orchestration.test.js` (new), `test/studio-pipeline-advance.test.js` (new), `test/studio-qc-integration.test.js` (new), `test/vector-export.test.js` (new)
- **Tests: new port tests** (6): `test/higgsfield.port-security.test.js` (new), `test/hostquota.port-wiring.test.js` (new), `test/production-gate.port.test.js` (new), `test/production-gate.test.js` (new), `test/routine-cost-cap.port.test.js` (new), `test/tool-schema.port.test.js` (new)
- **Tests: upstream tests adapted** (24): `test/capgate.test.js`, `test/claude-cli-compact-tools.test.js`, `test/credential-store.no-crossing.test.js`, `test/crew-defaults.invariant.test.js`, `test/cron.images-grant.e2e.test.js`, `test/cron.run-now.e2e.test.js`, `test/cron.session-transcript.e2e.test.js`, `test/cron.station-default.e2e.test.js`, `test/cron.upgrade-backlog.e2e.test.js`, `test/fast.list`, `test/front-doors-tabs.test.js`, `test/harness.integration.test.js`, `test/helpers/sidecar-fixture.js`, `test/inputpolicy.test.js`, `test/outcome-family.census.test.js`, `test/reply-assembler.census.test.js`, `test/route-authority.census.test.js`, `test/routine-delivery.parts.e2e.test.js`, `test/routine-delivery.session-return.e2e.test.js`, `test/routine-drive.http.test.js`, `test/routine-history.publication.http.test.js`, `test/routine-keys.e2e.test.js`, `test/routing.b5.test.js`, `test/tool-withheld-message.test.js`
- **Docs** (1): `PHONE_PORT_NOTES.md` (new)

- **`~/starnet-next-work`** — everything that is not source (README.md inside):
  `1-termux-fixes/` (patches + `.bak` test) · `2-shop-safety/` (patches, the 10 phone commits in `orig/`, phone tests, edit
  scripts) · `3-pipeline/` (`patches/pipeline-port.patch`, `orig/phone-index-blocks/` = phone handler blocks lifted verbatim,
  `orig/phone-css/`, `phone-tests/`, `scripts/`, `authority-matrix.diff.txt`) · `all-changes-vs-v0.15.4.{tracked,new-files}.patch`
  (the whole port) · `changed-files.*` · `env/test.env` (8788 settings, NO provider keys) + `env/live-env-NAMES-only.txt` ·
  `tests/` (`run-test-station.sh`, `run-test-station-step4.sh` = fake key, `run-test-clean.sh` / `run-test-clean-ARMED.sh`
  (`PORT_ROOT=` picks the tree), `sweep.sh`, `offline-guard.cjs`, `cdp-eval.mjs`, `probes/`) · `test-output/` (station logs,
  API answers per step, `step4/`, `step5-pipeline/`, `sweep/`, `sweep2/` = FINAL sweeps, `reruns/`, `cron-suites/`,
  blocked-network logs) · `baseline-v0154-termux/` (pristine v0.15.4 + Termux fixes, for "is this failure pre-existing?") ·
  `tree-after-step4/` · `home/` (sandbox HOME; deletable). The two trees are 3.5 GB each.
- **`~/starnet-testws/`** — the 12 GB test copy of the live workspace (already migrated to v7 by step 3). Restored to its
  pre-test bytes after every test (snapshots in `test-output/*/pre-test-snapshot/`).

## What the port changes (summary — detail in PHONE_PORT_NOTES.md)
- **Termux (4):** workspace lock copy fallback (persist `copyExclusive`), EPERM `/proc` liveness, android treated as linux in
  process-identity, `.bak` EACCES = "no hard links" (was log noise; backups were never lost).
- **Shop safety:** production gate (state file, routes, run-start refusal, cron "declined" outcome, routine snapshot,
  workshop buttons; **arming now asks for the desk code**, disarming never does), Apify cap 8/day + 3/run at both doors,
  tool schema/name guards, Etsy lifecycle module (not wired, as on the phone).
- **Pipeline:** `orchestrator` routine grant (object + consent + depth fence), host handoff files in the lead's outbox, the
  lease-outlives-dispatch invariant, 8 print/studio tools, Central Outbox (manifest at `workspaces/.deliverables`, run-end
  registration, outbox tools, `/api/outbox`, `/api/artifact`, approval + QC writers, `/api/deliverables/register`, UI window
  CENTRAL OUTBOX under MY WORK, tickets), the studio video pipeline (`/api/studio/*`), integrity script, `judgment-rubrics`.
- **Per-routine spend cap (found + ported tonight):** v0.15.4 carried the field but read it nowhere — with station PER RUN = 0
  every routine would have had NO per-run cap. Ported as `routineCapUsd`, lower-only; **on v0.15.4 the chain's $2.00 cap
  covers the lead AND all its workers** (run-spend-pool.js); `STARNET_BUDGET_WORKER_POOL` is ignored; per-worker $1.00 still applies.
- **Security fix (live bug!):** Higgsfield key headers could be steered to another host by a model-supplied endpoint or a
  response status URL. Fixed in the port only.
- **Superseded / not ported on purpose:** pooled worker budget (upstream's spend pool is stricter), the 0.12.5 chain-retry
  patch (upstream's driver already ignores worker runIds), video.kling / image_upscale_kling (never callable), phone
  `image.js` routing (v0.15.4 keeps its own image router), `cron-orchestration-tasks.js` (dead), slow-phase diagnostic log.

## Test results (final tree)
- **Fast list (`test/fast.list`, 1,904 tests), full sweep on the frozen tree + re-run of every failure:** 1,875 pass.
  29 fail: **28 fail identically on pristine v0.15.4 + the Termux fixes** (pre-existing on this phone — browser/WebGL/scene
  bakes need a display, real-socket/SNI tests vs the offline guard, release-train/updater (desktop), workshop e2e and
  boot-security (403 token on Android), durable-store-faults (expects a hard link), prompt-scrub P2 hash (clock/locale),
  voice, channels.store-cache, notebook-peer-reads, save-persist-cost, session-reliability, prop-recovery, workspace-probe,
  skills.package-hardening (EACCES link)); **1 is the port's: `authority-census`** — the captured authority matrix differs in
  734 cells, ALL about the 10 ported tools (`~/starnet-next-work/3-pipeline/authority-matrix.diff.txt`); a re-capture is pinned
  to a commit hash, so it waits for a commit (owner decision). Lists: `test-output/sweep2/final/fast-classification.tsv`.
- **HTTP list (`test/http.list`, 401 tests — never swept before; the fast sweep does not cover it):** first pass 242 pass,
  159 fail. Classified (`tests/classify.sh`: port -> port with sandbox armed -> baseline): **0 port regressions.**
  **68 were the production gate** refusing unattended metered MOCK runs on a fresh, disarmed test sandbox (upstream tests
  written before a gate existed; includes workers dispatched by an interactive lead, which the gate judges as unattended,
  as on 0.12.5). Each now arms its own sandbox (`process.env.STARNET_PRODUCTION_ARMED = '1'`, like the phone's bd14f909c); all
  68 re-run green on the plain runner. **91 fail identically on the baseline** (pre-existing on this phone): 35 boot token
  withheld by the Android peer check in the fixture, 17 other 403s (token/desk on Android), 12 timeouts, 27 other env.
  Final: **310 pass, 91 pre-existing.** Lists: `test-output/sweep2/http-classification.all.tsv`, `http-armed-verify/`.
- **Live-shape runs on 8788** ($0 each): boot clean; ARMED carried over; disarmed Run Now refused + recorded "declined";
  armed Run Now passed the gate; Outbox reads the copied live manifest as **137 rows** (identical to the phone module:
  PUBLISHER 55, QC_EDITOR 57, DESIGNER 49); artifact fetch byte-exact; approval/QC/path gates refuse; ticketed fetch works and
  cannot be replayed as another agent; studio pipeline starts/stops; `/api/run` NDJSON contract (runId + typed outcome)
  confirmed; integrity CONSISTENT; copy restored byte for byte.
- **Final smoke on the finished tree (8788, 2026-11-26 ~20:25 PST):** `/api/version` = `{"app":"0.15.4","buildSha":"124b20a6b…",
  "buildDirty":true}`; production persisted ARMED; chain keeps `maxCostUsd:2`, grant + fingerprint; Outbox 137 rows. It also
  caught a real bug: the arming desk action was not on deskproof.js's whitelist (500 "unknown desk action") — fixed and re-run:
  disarm 200 without asking; arm from disarmed 403 + challenge; code in the log (with `STARNET_DESK_CODE_TO_LOG=1`); confirm 200;
  ARMED, recorded "final smoke — unverified". Copy restored; integrity CONSISTENT; only boot probes blocked; $0.

## SWITCH-OVER PLAN (each step needs the owner's yes; test + undo per step)
Do it on a weekday daytime with the owner at the phone, **not** within ~12 h before Monday 03:00 PST, and after the owner has
decided the chain cap (Recommendation 1). Total time ~45 min (the workspace copy is ~12 GB). Claude may run the commands; the
owner types any desk code. `TS=$(date +%Y%m%d-%H%M)` once, reuse it.

**P5 — Plan step 5 FIRST, on the 8788 copy (recommended before the switch; owner's yes; spends real money).** Proves the
whole pipeline on v0.15.4 with real keys while live keeps running 0.12.5. How: copy `tests/run-test-station-step4.sh` to a
`run-test-station-REALKEYS.sh` that (a) does NOT load `offline-guard.cjs`, (b) instead of the fake key does
`set -a; . ~/.config/starnet/env; set +a` INSIDE that one process (never print it), (c) keeps port 8788, the sandbox HOME and
`STARNET_WORKSPACES=~/starnet-testws/workspaces`, and (d) adds `STARNET_HOST_DAILY_LIMITS=apify.com=3` (the copy has its own
Apify counter, separate from live's 8/day). Snapshot the copy (as in step 5 of the port), boot, set the copy's chain cap to
the decided value (`POST /api/cron/update {"id":"ebc4f07d-a26e-4e40-ae4f-01f8a56ea909","patch":{"maxCostUsd":<X>}}`), then ONE
Run Now of the chain (`POST /api/cron/run`, never `curl -m`). The copy has no chat channels configured (checked), so no bot is
shared with live. Note: with real keys the copy's own background passes (quest refresh on its "caught-up" fast path, reflection after
runs) can make a few small paid calls, as live does; the Run Now is the main spend. Watch what S10 lists. Afterwards SIGTERM the 8788 sidecar by PID and keep its logs; the copy is a sandbox.
Undo: none needed (live untouched); the spend is real.

**S0 — Pre-flight (read-only).** `curl -s -m4 http://127.0.0.1:8787/api/health` = ok · `ls ~/.local/share/StarNet/workspaces/.spend-pending/`
= empty · `GET /api/cron` (header `x-starnet-token`) shows no `inFlight:true` · `node scripts/agent-config-integrity.mjs` = exit 0 ·
`df -h ~` ≥ 20 GB free · record `GET /api/outbox?agent=agent` `count` (compare in S7) · note launcher/sidecar PIDs (`pgrep -af start-starnet.sh`, `pgrep -af 'node sidecar/index\.js'`).
Test: all seven true. Undo: none (read-only). **If any fails, stop.**

**S1 — Close every StarNet browser tab** (an old 0.12.5 page would push its roster to the new station). Test: no tab open.

**S2 — Stop 0.12.5 cleanly** (CLAUDE.md recipe): count `.spend-pending` again (must be 0), `kill <launcher PID>`, then
`kill <sidecar PID>`, wait until `curl …/api/health` fails and `pgrep -af 'node sidecar/index\.js'` is empty (≤ 30 s).
Test: port 8787 closed, no node sidecar. Undo: start 0.12.5 again with the `env -i` recipe (launcher unchanged at this point).

**S3 — Backups (with the station stopped, so the copy is consistent):**
`cp -a ~/.local/share/StarNet/workspaces ~/.local/share/StarNet/workspaces.bak-$TS-pre0154` ·
`cp -p ~/.config/starnet/env ~/.config/starnet/env.bak-$TS-pre0154` · `cp -p ~/start-starnet.sh ~/start-starnet.sh.bak-$TS-pre0154` ·
`cp -p ~/.termux/boot/start-starnet ~/.termux/start-starnet.bak-$TS-pre0154` (outside boot/ so Termux:Boot does not run it).
Test: `du -s` of the copy ≈ the original; `cmp` the save, roster, cron.jobs.json, `.production-arm.json`,
`.deliverables/manifest.jsonl`. Undo: delete the copies (nothing else changed).

**S4 — (optional, recommended) Mark the moment:** `cp -p workspaces/cron.jobs.json workspaces/cron.jobs.json.bak-$TS-pre0154`.

**S5 — Env: add TWO lines** to `~/.config/starnet/env` (append; keep mode 600; never print the file):
`STARNET_TRUST_LOCAL_PEERS=1` — Android denies `/proc/net/tcp`, so without it v0.15.4 withholds the token from the page and the
page cannot open (and the page must open once, S8).
`STARNET_DESK_CODE_TO_LOG=1` — **required on this phone.** The launcher pipes the sidecar's console into `sidecar.log`, and
v0.15.4 refuses to write desk codes to a kept log unless this is set ("This station's console is kept in a log, so its code is
not written here … start it with STARNET_DESK_CODE_TO_LOG=1"). Without it NO raise can be confirmed: re-granting the chain,
arming production, Full Access, spending raises. Trade-off: anything that can read `sidecar.log` (this Termux user, a Claude
session) can read the code. Verified on 8788 tonight: without it, arming asked and printed no code; with it, the code was in the
log and the confirm armed the station.
Test: `grep -cE '^STARNET_(TRUST_LOCAL_PEERS|DESK_CODE_TO_LOG)=1$' ~/.config/starnet/env` = 2; `stat -c %a` = 600.
Undo: `cp -p env.bak-$TS-pre0154 env`.

**S6 — Launcher points at the new tree:** in `~/start-starnet.sh` change line 14 to
`STARNET_DIR="${STARNET_DIR:-$HOME/starnet-next}"`. This one line switches manual starts, `starnet-up.sh` and Termux:Boot
(boot -> starnet-up.sh -> start-starnet.sh). Test: `bash -n ~/start-starnet.sh`; `grep -n STARNET_DIR= ~/start-starnet.sh`.
Undo: `cp -p ~/start-starnet.sh.bak-$TS-pre0154 ~/start-starnet.sh`.

**S7 — Start v0.15.4** with the clean-env recipe from CLAUDE.md (cheat sheet, "When Claude Code runs a restart"), never from a
Claude shell directly. Test (all must hold): `/api/health` ok; `GET /api/version` reports 0.15.4; `/proc/<sidecar>/environ` has
no `LD_PRELOAD` and no `CLAUDE*`; `tail -80 ~/.local/state/starnet/sidecar.log` has no uncaught error and no
`[dispatch] … does NOT fit` warning; expected lines: `authority-seal unkeyed`, `[cron] recorded the model of 3 routine(s) allowed
to run unattended` (grant fingerprints, first boot only — the chain, the dispatch smoke test and the Etsy research routine); `GET /api/production/status` = armed/persisted; `GET /api/cron`
= chain enabled, `unattendedGrants:['orchestrator']`, `maxCostUsd:2`, `gateBlocked:false`; `GET /api/outbox?agent=agent`
count = the count recorded in S0. Undo: stop it (S2 recipe), restore the launcher (S6 undo), start 0.12.5 — the data is still v6 until S8.

**S8 — Open StarNet once in Chrome** (`http://127.0.0.1:8787`, a fresh tab). The page moves the save v6 -> v7 by itself
(seconds) and keeps `agent.save.pre-history-ref.json` (the v6 file). **Until this has happened, routines and channels refuse
to run** (0.15.0 notes). Test: `agent.save.pre-history-ref.json` exists; `node ~/starnet-next/scripts/agent-config-integrity.mjs`
= CONSISTENT; `node ~/starnet/scripts/station-models.mjs list` shows the same 10 models; sidecar.log has no "waiting for a
migration"; COMMS shows the chats. Undo after S8 = **full rollback** (below) — v7 is one-way for 0.12.5.

**S9 — Post-switch checks:** CENTRAL OUTBOX tab opens (MY WORK); SCHEDULES shows the chain armed with its next run; the
grant is intact (no "runs without its unattended grants" in the log after a Run Now). Raises now ask for a 6-digit desk
code that the sidecar prints in `~/.local/state/starnet/sidecar.log` (`tail` it, type the code in the page).

**S10 — Plan step 5 on the live station (only if P5 was skipped; owner's yes; spends):** one Run Now of the chain on v0.15.4 with its (decided) cap. Watch:
`runs.jsonl` (lead + worker rows, `usd`, `reason`/`outcome`), handoff files `workspaces/agent/outbox/<ts>-agent-to-*.md`,
new rows in `/api/outbox`, DESIGNER's `image_generate`/print-prep outputs, SCOUT's Apify calls (≤3), the spend total vs cap.
Never pass `curl -m` or pipe Run Now to `head` (it aborts the run). This is the proof the pipeline works on v0.15.4.

**S11 — (optional) Termux:Boot test:** reboot the phone; `~/.local/state/starnet/boot.log` must show `UP` and `/api/version`
0.15.4. Undo: none needed (boot script unchanged).

**S12 — Keep the backups ≥ 7 days** (and `~/starnet` untouched) until v0.15.4 has run Monday's chain cleanly.

**FULL ROLLBACK to 0.12.5** (any time after S7/S8): stop v0.15.4 (S2 recipe) · `mv workspaces workspaces.failed-0154-$TS` ·
`cp -a workspaces.bak-$TS-pre0154 workspaces` · restore the launcher (S6 undo) · (optional) restore env (S5 undo; the extra
line is harmless) · start with the clean-env recipe · reload tabs · integrity CONSISTENT. Anything v0.15.4 produced after the
switch (runs, Outbox rows, handoff files) stays in `workspaces.failed-0154-$TS` — copy files back by hand if needed.

## Recommendations — top risks for unattended runs (Monday 03:00 chain, safety holds, production switch, spend caps)
1. **Chain budget will likely cut Monday's run short.** [Likely] Past chain fires cost $0.35–$0.99 lead+workers on gemini/gpt-5
   (11-24..11-26). The chain is now Fable (lead) + Fable/Opus workers (≈5–100× per token; SCOUT alone spent $0.685 this
   morning). On v0.15.4 one **$2.00 pool covers lead + workers** (0.12.5: $2 lead + $2 worker pool). Do: decide the cap before
   the switch — e.g. `POST /api/cron/update {"id":"ebc4f07d-…","patch":{"maxCostUsd":5}}` (owner's yes), or keep $2 and accept a
   partial run (the run stops cleanly on budget). Measure it in P5 first. If the switch is not done before Monday, nothing
   changes: 0.12.5 runs Monday's chain as today ($2 lead + $2 worker pool).
2. **v7 move needs the page.** If nobody opens StarNet after S7, every routine refuses (no spend, but no work). Do S8 at once.
3. **Without `STARNET_TRUST_LOCAL_PEERS=1` the page cannot open on Android** (token withheld) — so S8 fails. S5 first.
4. **Grant fingerprints.** v0.15.4 stamps the chain's grant with NIGHT4CHRIST's instructions, skills and the routine's model
   at first boot. Any later dossier/skill/model edit makes the chain run **without** `orchestrator` (no delegation; log
   "runs without its unattended grants"). Also, **editing the routine's own prompt, model, provider, skills, agent, script or toolsets
   revokes its grant** (cron-store `RUN_FIELDS`, checked in code); a `maxCostUsd` edit does NOT. Do: after any such edit,
   re-grant in SCHEDULES (desk code) and check the log before the next fire.
5. **A granted run's prompt is smaller on v0.15.4** (agent's own instructions + routine note; no Commander dossier, memory,
   standing brief or crew names). Watch the first chain's quality in S10; the Etsy rules live in the agent docs, so they stay.
6. **Desk codes need `STARNET_DESK_CODE_TO_LOG=1` (S5) and then live in `sidecar.log`.** Arming production (desk-gated by the
   port; disarming never asks), Full Access, routine grants, spending raises and toolsets all ask. Flow (verified on 8788):
   the request answers 403 `desk_confirm_required` with a challenge; the page shows it; the 6-digit code is in
   `tail ~/.local/state/starnet/sidecar.log` ("Confirm at the desk: …"); type it in the page. From curl:
   headers `x-starnet-desk-proof: <challenge id>` + `x-starnet-desk-code: <code>`. 5 wrong codes lock raises for a while.
7. **Live security bug until the switch:** `higgsfield.generate` (0.12.5) can leak the Higgsfield key. The switch fixes it.
   Until then avoid Higgsfield calls (DESIGNER used it 6 times historically).
8. **Opus 5.5 price:** v0.15.4's table says $4/$20 per Mtok, 0.12.5 says $5/$25. If v0.15.4 is low, Opus spend books ~20% low
   and caps stop later than they should. Check Anthropic's price page; fix `sidecar/providers/prices.js` if needed.
9. **Print files fail QC (phone bug, ported as-is):** print-prep writes JPEG, image_quality_check accepts PNG only. The chain's
   QC stage will report print files as failed. Decide: teach QC JPEG (print-prep has a JFIF DPI reader) or leave.
10. **Second dispatch after tainted input is refused** (same on 0.12.5): once a worker's output (e.g. SCOUT's web data)
    reaches the lead, a NEW `team.dispatch` call is refused unattended. The chain works today because one sequential
    dispatch covers all stages — keep the chain prompt that way.
11. **Dispatch window got longer:** with `STARNET_CRON_MAX_RUN_MS=1200000` v0.15.4 derives 2,580 s per dispatch (phone 1,080 s);
    the 90-min routine wall still bounds the run. Fine, but a stuck worker now burns up to ~43 min before an honest timeout.
12. **OmniRoute unused by v0.15.4** (no `omniroute` provider; `OMNIROUTE_API_KEY` ignored). Nothing live uses it; the launcher still
    starts it (RAM only). Leave or remove later.
13. **Studio pipeline** runs on `openai/gpt-6-luna` (env), priced; its status can stay "running" forever after a submit failure
    (phone bug, ported as-is).
14. **Committing the port:** `~/starnet-next` is an uncommitted detached tree whose `origin` is the PUBLIC repo's local clone.
    Decide branch/commit strategy before pushing anything (45 gitleaks findings are still open); then re-capture the
    authority matrix (`test/authority-census.test.js`) on that commit.
15. **Disk:** backups 12 GB + test copy 12 GB + work trees 7 GB. Delete `~/starnet-testws`, `baseline-v0154-termux/`,
    `tree-after-step4/` and `home/` only after the switch-over is proven (owner's call).

## Open owner decisions (consolidated)
1. Chain cap on v0.15.4 (Rec. 1). 2. When to do S0–S12 and step 5 (spends). 3. Print-prep JPEG vs QC PNG (Rec. 9).
4. Opus price (Rec. 8). 5. Commit/branch/push strategy for the port (Rec. 14) + authority-matrix re-capture. 6. Keep arming
desk-gated (port default) or revert to token-only. 7. Accept `STARNET_DESK_CODE_TO_LOG=1` (S5; codes readable by anything that
reads sidecar.log) — without it no raise can be confirmed on this phone. 8. Patch the live 0.12.5 Higgsfield key leak now
(needs a restart) or wait for the switch (Rec. 7). 9. Older decisions below still open: OpenRouter balance ($6.32 of $45),
Anthropic balance (console), approvalMode `full` on 8 of 10, repo public + gitleaks, Kling key backup file, 137 Outbox items,
ledger $139.67 vs $60 ceiling, production armed "unattributed".

## How to work on the port (for a fresh session)
- Tests: `~/starnet-next-work/tests/run-test-clean.sh test/<name>.test.js` (clean env, no keys, offline guard; `PORT_ROOT=` picks
  the tree; `run-test-clean-ARMED.sh` arms the sandbox). Pre-existing? Run it with
  `PORT_ROOT=~/starnet-next-work/baseline-v0154-termux`. Whole list: `tests/sweep.sh <outdir> [list]`. Sort failures:
  `tests/classify.sh <failed-list> <outdir>` (port -> port armed -> baseline; verdicts pass-now / gate-needs-armed-sandbox /
  pre-existing / PORT-REGRESSION). `run-test-station-DESKLOG.sh` = the 8788 station with desk codes in its log.
- Live-shape test: snapshot the copy's state files, `tests/run-test-station-step4.sh` (8788, fake key, offline guard), test,
  SIGTERM it by PID (cwd `~/starnet-next`), restore the snapshot, run the integrity script on `~/starnet-testws/workspaces`.
- Never touch the live station, `~/.config/starnet/env`, Termux:Boot or `~/starnet` code without the owner's yes.

---

# HISTORICAL — this file as it stood earlier on 2026-11-26 (kept verbatim; superseded where it disagrees with the above)

# StarNet handoff — read this first (updated 2026-11-27, pipeline port)

Phone station (Termux). Repo `~/starnet` is PUBLIC (GitHub confirmed 05:00) — push only with the owner's yes for that push
(08:40: yes for the three docs commits). Live data: `~/.local/share/StarNet/workspaces/`.
Then read `CLAUDE.md` "Where we left off" and the newest section of `STATION_FIELD_NOTES.md`.

## v0.15.4 update: plan steps 1–3 DONE in a sandbox (2026-11-26 ~13:15 PST). Live 0.12.5 untouched on 8787.
- **Where things are:** `~/starnet-next` is upstream v0.15.4 (`124b20a6b`, detached, uncommitted). It has 3 Termux fixes and
  `PHONE_PORT_NOTES.md`, which lists every change by category. The test leftovers, patch, test env and test scripts
  are in `~/starnet-next-work/` (see its README). The test workspace copy is `~/starnet-testws/`.
- **Step 1, install:** `npm ci --force --ignore-scripts` (plain `npm ci` refuses android, because of onnxruntime-node).
  node-pty is built from source with `--nodedir=$PREFIX`. sharp uses the lockfile's `@img/sharp-wasm32` build
  (hash-checked). Voice (onnxruntime) is not usable on Android.
- **Step 2, Termux fixes:** workspace-owner hard-link copy fallback and EPERM `/proc` check, android treated as
  linux in process-identity, and the matching lock-test fix. All 4 lock and identity tests pass.
  `STARNET_TRUST_LOCAL_PEERS=1` is only in the test env file.
- **Step 3, v7 on a copy:** booted on 8788 with a sandbox HOME, all network blocked and a FAKE Anthropic key
  (now deleted). The page went in by itself. Save v6 to v7, `pre-history-ref` kept, all 71 sessions' chats load
  exactly as in v6, agents identical, integrity CONSISTENT. $0 spent, and all 7 network attempts were blocked.
- **Owner decision (DECIDED 2026-11-26, owner): KEEP the 2 refreshed dossier lines.** The 0.15.4 page rewrites 2
  untouched dossier "seed" lines (identity #1 and standing order #2) to match NIGHT4CHRIST's current docs (upstream
  `2ef2cb718`, by design). The owner accepts the refreshed text; do NOT clear them on 0.12.5 before cutover.
  Also, 8 old routine-run sessions leave the session list (0.15.3 rule).
- **Fourth Termux fix DONE (step 4).** Correction: `.bak` copies were never lost (upstream already copies when
  `link()` fails). The fix stops the `persist.bak.link EACCES` noise (EACCES counted as no-hard-links, Android only).
  The step-2 lock fallback was reworked onto persist's `copyExclusive` (upstream `persist.lint` forbids bare writes).

## v0.15.4 update: PIPELINE PORT DONE in the sandbox (2026-11-27). Live 0.12.5 untouched on 8787. Stopped before cutover.
Full detail: `~/starnet-next/PHONE_PORT_NOTES.md` section 3 (+ 4 for tests). Work files: `~/starnet-next-work/3-pipeline/`.
- **Ported (all adapted, nothing committed):** the `orchestrator` routine grant (object + consent + depth fence), host
  handoff files, the lease-outlives-dispatch invariant; the 8 print/studio tools; the Central Outbox (manifest, run-end
  registration, outbox tools, /api/outbox, /api/artifact, approval + QC writers, /api/deliverables/register, UI window,
  tickets) including the 4 held-back commits `b0dcc0b2c` (outbox half), `c9b56ca46`, `21e1e7c79`, `6b141f46d`; the studio
  video pipeline (cron-orchestrator + no-delegate prompt, /api/studio/*); the integrity script; the `judgment-rubrics` skill.
- **Without the grant port the chain could not delegate on v0.15.4** (upstream drops unknown grant names) — fixed; the
  chain's `['orchestrator']` survives the load.
- **8788 test ($0, network blocked, fake key):** clean boot; ARMED carried over; Outbox reads the copied live manifest as
  137 rows (identical to the phone module); artifact fetch byte-exact; approval/QC/path gates refuse correctly; ticketed
  retrieval works and cannot be replayed as another agent; studio pipeline starts and stops cleanly (no OpenRouter key in
  the test env); /api/run's stream contract confirmed. Integrity CONSISTENT; test copy restored byte for byte.
- **Owner decisions (new):** see "Open owner decisions — pipeline port" below.

## v0.15.4 update: plan step 4 shop-safety DONE in the sandbox (2026-11-26 ~14:45 PST). Live 0.12.5 untouched.
Full detail: `~/starnet-next/PHONE_PORT_NOTES.md` sections 1, 2 and 4. Patches: `~/starnet-next-work/2-shop-safety/`.
- **Finding:** all 10 commits fix PHONE-ONLY features (none of them, and none of their bases, are in upstream), so
  each was adapted, not cherry-picked.
- **Ported:** the production gate (`2f5f3486c`, `c0a1d0096`, `e5c8da4ab` plus its base); the Apify cap (`8557798db`
  plus `hostquota.js`, both doors); `b0dcc0b2c` generic half (schema-key guard and argument hint); the Etsy lifecycle
  (`14160ee7b`, a library nothing imports yet). Same state files as 0.12.5 (`.production-arm.json`,
  `.host-daily-quota.json`), so the ARMED state and today's Apify count carry over at cutover.
- **Superseded:** `893070f29`. Upstream's `run-spend-pool.js` makes the lead's cap cover all its workers.
  **`BUDGET_WORKER_POOL` is ignored on v0.15.4: the chain's $2.00 becomes lead + workers together** (today:
  $2 + $2). Owner may want to raise the chain cap before cutover.
- **Blocked until the pipeline port:** `c9b56ca46`, `21e1e7c79`, `6b141f46d` and the outbox half of `b0dcc0b2c`
  (they need the phone-only `deliverable-manifest.js`, outbox UI, `cron-orchestrator.js` and studio tools).
- **Not needed after cutover:** the live chain-retry patch. v0.15.4's cron driver already ignores worker runIds.
- **Adaptations to know about:** the gate refusal is `failureCode 'production_disarmed'` (v0.15.4 uses
  "refused" for model refusals), and the routine is recorded as `declined` (no retry, no streak, still scheduled).
  The workshop "Commander pressed it" flag feeds the gate only, not `accessSurface`. The HUD's `cron.result` still
  says "failed" for a declined fire (wording nit).
- **8788 test ($0, network blocked, fake key):** status carried over ARMED. Disarm logs the recorded label
  ("unverified"). Run Now while disarmed was REFUSED before any provider call and recorded as declined. Run Now
  while armed passed the gate, then was blocked at the network, `usd 0`. All 11 attempts were blocked. Integrity
  CONSISTENT. The test copy was restored from `test-output/step4/pre-test-snapshot/`. Note: the chain is OFF in the
  test copy (ON live).
- **Owner decision (recorded 2026-11-26): keep the 2 refreshed dossier lines** (see above).
- **Next: plan step 4, part 2, the pipeline commits** (print and studio tools, deliverables register, the
  cron-orchestrator prompt, the integrity script, the `orchestrator` routine permission). The 4 blocked outbox
  commits ride with the deliverables register. Then step 5 ($2-capped chain test with real keys, owner's yes),
  then step 6 (cutover).

## Open owner decisions — pipeline port (2026-11-27)
1. **Print-prep vs QC (phone bug):** `image_print_prep` ships JPEG (Etsy 20 MB rule) but `image_quality_check` only accepts
   PNG, so QC of a print-prep file fails today on 0.12.5 too. Teach QC to read JPEG (print-prep already has a JFIF DPI
   reader it could reuse), or leave it. Ported unchanged.
2. **`image_generate` routing:** v0.15.4 keeps its own router (default `google/gemini-3.1-flash-image`); the phone's
   OpenRouter-key fix and native Gemini fallback were not ported (that would change models/keys). Confirm it renders with
   the real keys in the $2 step-5 test.
3. **Studio stage model:** the studio pipeline still runs every stage on `anthropic/claude-sonnet-4.5` via OpenRouter
   unless `STUDIO_MODEL`/`STUDIO_PROVIDER` are set — not the agents' own models. Unchanged on purpose.
4. **Chain budget (from step 4):** on v0.15.4 the chain's $2.00 cap covers lead + workers together (today $2 + $2 pool).
5. **Dispatch window:** derived default is 420 s per team.dispatch on v0.15.4 (the phone uses 360 s); an explicit
   `STARNET_DISPATCH_TIMEOUT_MS` in the env would override it — check the env before cutover (not read here).
6. **Studio status (phone bug):** a studio project whose stage fails at submit stays "running" forever. Fix or leave.
7. **New MY WORK tab:** CENTRAL OUTBOX sits after DELIVERABLES (upstream's own OUTBOX alias still opens DELIVERABLES'
   TO REVIEW section). Keep, rename or move.

## Current state (checked live 04:29, re-checked 05:00, read-only)
- [12:12 PST: now sidecar 12486, launcher 12468, after the chain-fix restart] Sidecar 29630 (health ok, app 200), OmniRoute 29422/29443. Started by the Termux:Boot test reboot at 00:33 PST.
- Cron healthy, not halted. Production ARMED (2026-11-21, unattributed). `.spend-pending/` empty.
- **09:30 (owner's yes 08:48): routines PAUSED until the store is in production.** OFF: SCOUT `7b22107c`, HARVEST
  `d22650c8`, Quality Gate `41a7de48`, Concept Queue `e7fccdb8`, Print Kit `b8c6f80c`. ON: only the chain `ebc4f07d`,
  now **Mondays 03:00 America/Los_Angeles** (`0 3 * * 1`, next 11-30). Undo: `{"enabled":true}` per routine; chain
  `{"schedule":"0 3 * * *","timezone":"America/Los_Angeles"}`. Backup `cron.jobs.json.bak-20261126-pause`. Details: CLAUDE.md top.
- Earlier — Routines ON (next run): SCOUT daily 09:00 · Etsy pipeline chain 03:00 (11-27) · HARVEST Tue 10:00 (12-01) ·
  Quality Gate Draft, Scripture Art Concept Queue, Print Kit Readiness Plan (11-30 09:00).
- Agent config: integrity CONSISTENT, `agent.save.json` `_saveRevision` 5577 (05:00).
- **Models (08:32, owner's yes): split.** Fable 5.2: NIGHT4CHRIST, DESIGNER, QC_EDITOR, PUBLISHER. Opus 5.5
  (`anthropic/claude-opus-5-5`): SCOUT, HARVEST, STORYWRITER, DIRECTOR, PRODUCER, COPYWRITER. Rev **5583**, integrity
  CONSISTENT, save/roster/live agree. Routine pins: SCOUT `7b22107c` + Weekly Income Scan `d22650c8` → anthropic/
  claude-opus-5-5; chain lead `ebc4f07d` → anthropic/claude-fable-5-2 (model and provider changed; nothing else).
  Backups `*.bak-20261126-opus-split` (save, roster, cron). Undo: CLAUDE.md "Where we left off — 08:40".
- Earlier — **Models (04:42): all 10 agents on `anthropic/claude-fable-5-2`** (was: NIGHT4CHRIST empty, 7× openai gpt-5,
  PUBLISHER gemini-3.5-flash, SCOUT gemini-flash-lite). Backups `agent.{save,roster}.json.bak-20261126-044208-models`;
  undo `node scripts/station-models.mjs revert`. Details and the measured model limits: CLAUDE.md item 1.
  Re-checked 05:00: Fable on all 10 in save, roster and `GET /api/runtime/agent`.
- Spend estimate at Fable (CLAUDE.md item 2): ~$5/day as routines stand, ~$7/day if the three pins move [Guessing,
  ~70% cache hits] — BUT the per-run caps ($0.25; chain $0.50) were set for cheap models and will likely stop Fable runs
  first (decision 1) — **caps raised 05:45: chain $2.00, the other 5 ON routines $1.00** (decision 1 DONE).
  Workers are capped separately ($1.00 each, $2.00 pool per lead run). The $25/day rail is the outer limit.
- Git: branch `feat/harness-backend`, pushed to `origin/feat/harness-backend-station-20261124`. Always push explicitly
  to that branch (`git push origin HEAD:refs/heads/feat/harness-backend-station-20261124`); never force; never push
  `origin/feat/harness-backend` (it diverged, 5,382 remote-only commits). Remote tip `2acc52622` (05:00, 0/0).
  08:40: the 05:20 docs fix, the 05:45 caps note and the 08:40 model-split note pushed with the owner's yes.

## Done today (2026-11-26, PST)
1. 00:33: Termux:Boot crash recovery tested — reboot brought StarNet up on its own.
2. Read-only dossier audit (blockers: SCOUT ask-before-scraping, NIGHT4CHRIST NIV reels, status words never set).
3. Diagnosis of the 03:00 chain failure (below).
4. 04:17: the owner's 18-part dossier bundle installed for all 10 agents — docs only, both files, rev 5574 → 5575,
   full-roster POST. Backups (workspaces dir, never commit): `agent.save.json.bak-20261126-041644` (1,088,103 B),
   `agent.roster.json.bak-20261126-041644` (150,760 B), `webdesigner/styles.bak-20261126-041644/`.
   Bundle text + dry-run/apply scripts kept privately at `~/.local/share/StarNet/dossier-install-20261126/`.
5. Style library: `webdesigner/styles/index.md` rewritten (2 styles: soft-watercolor-sunrise active,
   gothic-blackletter-faith trial). Existing style files untouched.
6. 04:42: all 10 agents moved to claude-fable-5-2 (rev 5576).
7. 04:46: three owner-approved fixes (rev 5577): QC_EDITOR context gets the shared Etsy-rules block (copied from
   SCOUT); DESIGNER manual step 2 gets the "lettering: in-art" exception; gothic style file gets `status: trial` +
   `lettering: in-art (exception to wordless master)` (index row updated); HARVEST routine "KJV/NIV" → "KJV".
   Backups: `agent.{save,roster}.json.bak-20261126-044623-fixes`, `cron.jobs.json.bak-20261126-044623-harvest-kjv`,
   `webdesigner/styles/{gothic-blackletter-faith,index}.md.bak-20261126-044623`. Verified field by field: only
   `qceditor.docs.context`, `webdesigner.docs.manual`, their roster prompts and the HARVEST prompt changed.
8. Pushed to `feat/harness-backend-station-20261124` (6 commits): `8557798db` Apify 3-per-run cap and `95370d285`
   field notes (both committed 11-25 22:02, pushed 04:32), `eb9e67100` dossier install + chain diagnosis,
   `5ec382504` handoff.md added, `7fe7bd3d1` Fable move, `2acc52622` the 3 fixes (tip).
9. 05:00 read-only re-check (all PASS) and 05:20 docs correction (CLAUDE.md, field notes, this file, etsy-rules
   skill, Claude memory, starmem pins) — committed locally, NOT pushed. Backups `*.bak-20261126-docs`.

## Verify results
- 04:17 and again 04:24: 10/10 PASS — new identity line in roster prompt and save docs; Etsy/Studio rule blocks fully
  expanded (no `[[...]]`); "NIV" only as "never NIV" / "never published"; no old blocker lines; roster prompt equals
  the install; `doc.agent` matches its roster entry; integrity CONSISTENT; backups present at the sizes above.
- No GET route returns roster prompt text (`/api/runtime/agent` = id/name/model/provider). Check `agent.roster.json`.

## Last night's failure (03:00 chain)
QC_EDITOR (openai gpt-5) hit `provider_stream timeout` ×4 plus every fallback → `fetch failed (ERR_HTTP2_STREAM_ERROR)`.
Cron counted the run failed and re-ran the whole chain at 03:20 / 03:28 / 03:32 (gemini rate_limit, OpenRouter
timeouts). Providers answer normally since. Cause [Likely]: transient provider/network failure, not configuration.

## Chain-retry fix LIVE — 2026-11-26 12:12 PST (owner's yes)
Patch applied to `sidecar/cron-driver.js` (backup `sidecar/cron-driver.js.orig`, uncommitted); `node --check` OK; replay:
old `failed`, patched `ok`. Restarted with the clean-env recipe (CLAUDE.md), `.spend-pending/` 0 before and after.
Now: launcher 12468, sidecar **12486** (replaces 29630), health ok, buildSha `b82cc582d` dirty, no shim/CLAUDE vars, no new
log errors; all 11 routines byte-identical to the pre-restart snapshot (only the chain on, Mon 03:00 LA, $2, next 11-30).
A worker error no longer re-fires the chain. Undo: restore `.orig` and restart the same way.

## Chain 03:00 failure — ROOT CAUSE FOUND 09:35 (fix now LIVE, see above)
`sidecar/cron-driver.js` `startFire` sink sets `state.errMsg` on ANY `agent.run.error` in the stream — including a
dispatched WORKER's (different runId). 11-26: QC_EDITOR workers `ea12470a`/`82175bd8` died on `ERR_HTTP2_STREAM_ERROR`;
the lead `a9c37d84` ended `done`, yet cron recorded `failed` + transient → 3 auto-retries (03:20/03:28/03:32, maxRetries 3,
90 s backoff — station-wide, no per-routine knob). Patch (ignore error/capdenied/run.end events whose runId ≠ the lead's):
`~/.local/share/StarNet/chainfix-20261126/cron-driver.patch`; `node --check` OK on a copy; replay of the real 11-26
events: live code → `failed`, patched → `ok`. Not applied to the repo (would only take effect after a restart). Chain
error state cleared via `POST /api/cron/update {patch:{enabled:true}}` (resumeJob: state scheduled, failures 0, next
11-30 03:00; runs.jsonl unchanged — nothing ran). Backup `cron.jobs.json.bak-20261126-chainfix`. ~~Until the patch is
live, a worker error on Monday re-fires the chain up to 3× (≤ ~$4 each, ≤ ~$16, under the $25 rail).~~ [Live 12:12 PST.]

## Open owner decisions (05:20)
1. ~~**Per-run spend caps.**~~ **DONE 05:45 (owner's yes):** chain `ebc4f07d` $0.50 → $2.00; SCOUT, HARVEST,
   Quality Gate, Concept Queue, Print Kit $0.25 → $1.00, via `POST /api/cron/update` and read back. Backup
   `cron.jobs.json.bak-20261126-caps`; undo = same patch with 0.5 / 0.25. The chain cap does NOT count worker spend
   (workers: env $1.00 each, $2.00 pool per lead run) — CLAUDE.md item 2b. Was: `maxCostUsd`: SCOUT, HARVEST and the three 11-30 routines $0.25; chain $0.50 — set
   for cheap models. On Fable (~100× gemini-flash-lite) the 11-30 routines likely cost ~$0.20–0.70 and stop on the cap
   [Likely]; the chain's Fable workers may hit $0.50 [Guessing; worker spend vs chain cap not checked]. Raise caps or
   keep cheaper models.
2. ~~**Routine model pins.**~~ **DONE 08:32 (owner's yes):** chain lead → Fable 5.2; SCOUT and HARVEST routines →
   Opus 5.5; 6 agents → Opus 5.5 (see Current state).
3. **OpenRouter $6.32 of $45** (re-read 05:00) — it carries the fallback chain (haiku-5.5, gemini-3-flash-preview,
   gpt-5-mini). Top up or not.
4. **Anthropic balance:** all 10 agents now depend on it; not readable by API — check the console.
5. **approvalMode `full` on 8 of 10** ("AUTHORITY — FULL POWER" block); only PRODUCER and COPYWRITER are `ask`.
6. ~~**Garbled owner-profile lines**~~ **DONE 09:40 (owner's yes, rev 5585):** cd_14, cd_28 rewritten; cd_15/cd_20/cd_21
   now say KJV (they named NIV as the translation — they quoted no verse, so there was no wording to swap); cd_4 now lets
   routines proceed without the owner's tap (money/settings stay owner-only); **cd_12 "i want to talk to commander" left
   as-is (meaning unclear)**. Correction: the block reaches only NIGHT4CHRIST's prompt + `_commander.dossier.json` (cron
   personas), not every agent. Backups `agent.{save,roster}.json` + `_commander.dossier.json` `.bak-20261126-dossierfix`.
   Was: (Commander dossier, `doc.dossier`, in every agent's prompt): garbled `cd_14`
   ("…allows when I so . so do it"), `cd_28` ("…what to work on nextI…"), `cd_12` ("i want to talk to commander");
   NIV lines `cd_15`, `cd_20`, `cd_21` contradict KJV-only; `cd_4` "ask me before making changes" fights unattended work.
7. **Repo is public** (GitHub API 05:00) — make it private? 45 gitleaks findings to review either way. Nothing is
   pushed until this is decided. [08:40: owner said yes to pushing the three docs commits; the privacy question stays open.]
8. **Kling key backup** `~/.claude/settings.json.bak-20261125-pre-kling-removal` (mode 600) still holds the key — delete.
9. `sidecar/cron-orchestrator.js` (live since 11-22, uncommitted, no test).
10. Publish "Verses for Hard Days" by hand; 137 Outbox items pending; never publish the NIV set-of-3.
11. Money: ledger lifetime $139.67 vs $60 ceiling. Security: jail `shell.exec`.
12. Production ARMED since 2026-11-21, unattributed — confirm that is intended.

## Traps
- On the OpenAI wire (chat/completions) gpt-6.x cannot call tools and gpt-5.4/5.5 only with reasoning off; do not
  assign them to tool-using agents. gemini-3.1-pro-preview is 429 (no quota). Without the live price cache
  (`liveprices.cache.json`) gpt-6.x is priced at the $2.5/$10 fallback, understating spend.
- `POST /api/cron/run` is Run Now — it spends money. Use `GET /api/cron` to read routines.
- The browser owns the roster: after any hand edit, the owner must reload StarNet tabs, or an old tab pushes old
  prompts back (save is protected by `_saveRevision`; roster only by timestamp).
- Header is `x-starnet-token` (token in `~/.config/starnet/env`, never print it).
- Never restart by killing node alone; use the `env -i` recipe in CLAUDE.md, and only with the owner's yes.
- Never commit `agent.save.json`, `agent.roster.json`, backups, `.env`/env files or anything with keys.
- `scripts/git-push-safe.mjs` misreports direction; trust `git rev-list --left-right --count`.

## Exact next steps
0. ~~Decide the caps~~ done 05:45 (decision 1).
1. Reload the StarNet tab. Confirm the Commander shows claude-fable-5-2 (no "no model selected").
2. After 09:20: read SCOUT's 09:00 run in `runs.jsonl` (first run on the new dossier + live Apify cap, and first on
   Opus 5.5 — check `usd` against the $1.00 cap).
3. After 11-27 03:30: read the chain run (first on Fable workers); QC_EDITOR should answer "VERDICT: PASS/CHANGES";
   check `usd` per run against the $2.00 lead cap and the $2.00 worker pool.
4. ~~11-30 (Mon) 09:00: the three null/null routines … 12-01 (Tue) 10:00: HARVEST~~ PAUSED 09:30 (owner's yes). The only
   scheduled run is the chain, Mon 11-30 03:00 PST — read it after 03:30.
   [SCOUT's 11-26 09:00 run (step 2) happened before the pause: Opus 5.5, `budget` stop at $0.685 of the $1.00 cap, 6 turns.]
5. Work the owner decisions above only with a yes.

## 2026-11-27 ~01:00 PST — dossier audit vs the Nov 26 plan (read-only; NO edits needed)
Plan = the owner's bundle (`~/.local/share/StarNet/dossier-install-20261126/agent-dossiers-bundle-20261126.txt`, parsed exactly as
its `plan.js`) + `fixes.js` (04:46: QC_EDITOR Etsy-rules block, DESIGNER step-2 in-art exception) + HARVEST's approved 09:30
"routine paused" lines. Compared field by field (identity, purpose, context, manual, skills) in three snapshots: the save after the
09:30 edit (`agent.save.json.bak-20261126-dossierfix`, rev 5584), pre-switch (rev 5603) and LIVE v7 (rev 5641).
- **All 10 match the plan** in all three: 9 byte-equal to bundle+fixes; HARVEST = bundle + the approved 09:30 lines (unchanged since).
  Skills identical in all three. Every live roster prompt starts with the planned identity and carries the planned
  purpose/context/manual block exactly once. Commander's `doc.agent.docs` == NIGHT4CHRIST's.
- **Changed by the switch-over, outside the dossier fields** (v0.15.4's own prompt framing; not reverted): the 8 Full-Access agents'
  authority text now says "inside your project folders" (v0.15.3 reach rule, TRUSTED PROJECT; approvalMode still full); the Studio four
  also get the "What you know about your Commander" block; NIGHT4CHRIST's prompt carries the 2 refreshed Commander-dossier lines
  cd_1/cd_10 (owner accepted 11-26). The 09:40 Commander-dossier fixes (cd_4, cd_14, cd_15, cd_20, cd_21, cd_28) are intact.
  New since the switch: Commander-dossier item **cd_32** ("validates tool availability and research readiness before operation"),
  learned by v0.15.4's background study pass at 22:52 from an old Nov 2 SCOUT test run — not in the plan; left for the owner.
- **Skills withheld (same on 0.12.5 — `REVIEW_ACTORS` rule):** NIGHT4CHRIST `handle-model-provider-failures-gracefully` and SCOUT
  `research-etsy-competitor-pricing-for-digital-products` were written by background-review, so they wait for the Commander's
  approval in ABILITIES ▸ SKILLS. Not changed.
- No file edited, no restart, NIGHT4CHRIST untouched: chain grant fingerprint `…cb99ede2` still matches.

## 2026-11-27 ~09:45 PST — LiteDesignz shop branding: STOPPED by the owner at ~$0.95 (budget ~$1)
- Reuse check: DESIGNER's native-4K master `webdesigner/outbox/quality-test/isaiah-40-31-4k-test.png` (3712x4608, text-free, soft
  watercolor sunrise, two eagles in the sky) suits the 3360x840 banner (full-width 3712x928 band, downscale; top y≈1335 or 1200).
  It has no single-peak-with-sun motif, so the icons needed new art. Fonts for lettering: `webdesigner/fonts/CormorantGaramond-
  {Medium,Italic}.ttf` + `OFL.txt`. KJV text checked in `agent/tools/data/verses_kjv.json` (Isaiah 40:31, Philippians 4:13).
- Made (DESIGNER run `9e8adf95`, Fable, interactive, cancelled by Claude's spend watchdog at $0.77): `outbox/litedesignz/icon-art-v1.png`
  and `icon-art-v2.png` (1024x1024, one peak + sun, centred — good) — **in the Outbox** (manifest 232 -> 234). An earlier attempt
  (`17184e68`, $0.05) ran without tools. Not made: banners, 500x500 icons, QC, fonts/licence record, PUBLISHER's text drafts.
- **Findings (fix before the next try):**
  1. `/api/run` attaches tools only with `isTask: true` in the body (the page sends it); without it the agent answers "no tools".
  2. v0.15.4's shell fence refuses a command containing backslashes as "drive-root paths (\…)" — a Python heredoc with `\n` trips it.
     Have the agent `fs_write` the script, then `shell_exec` `python3 <file>`.
  3. **Outbox gap:** v0.15.4's run-end registration (`sidecar/artifacts.js`) records only fs.write/append/edit/patch and image_generate —
     NOT shell outputs and NOT image_print_prep / mockup_compose / vector_export / openai_image_generate outputs (0.12.5 had the same
     list; the existing kit rows were back-filled by hand, runId "pre-existing-kit"). Monday's chain outputs made that way won't show in
     the Outbox on their own.
  4. image_generate cost is booked `unpriced` (≈$0.067/image on OpenRouter, not in StarNet's books).
  5. Cost shape: each DESIGNER Fable turn re-reads ~41–46k tokens ($0.44 uncached first turn, ~$0.16–0.18 cached after).
- Briefs + watchdog runner: session scratchpad `litedesignz/` (brief-designer.md, run-agent.mjs). Nothing published; no model, cap,
  routine or dossier changed; 0 receipts.

## 2026-11-27 ~10:30 PST — LiteDesignz shop branding DONE (draft; nothing published) — $1.47 of the owner's $2
- Style per owner: light, NOT watercolor — cream paper, blush rose corners, gold flourish frame, soft cloud wash. Built by DESIGNER
  (run `6442f7ee`, Fable, task run, $1.40 — stopped by Claude's watchdog after its script ran; first turn $1.11 = 17k output tokens) from
  the station's own art only: `refs/litedesignz/` (COPIES of agent/outbox title-floral-1080p, cover-art-A/B, faith-journal-cover-twilight)
  + its own Rooted & Reflecting cover and the Isaiah 40:31 / Philippians 4:13 4x5 prints. No new AI images, no Higgsfield (owner chose
  to skip: StarNet's higgsfield.generate is text-to-image only and unpriced). Script: `webdesigner/scripts/build_litedesignz.py`.
- Files (webdesigner/outbox/litedesignz/): banner-3360x840-v1.png (brand), banner-3360x840-v2.png (features Isaiah 40:31, Rooted &
  Reflecting, Philippians 4:13), icon-500x500-v1.png (rose in gold ring), icon-500x500-v2.png ("LD" monogram + rose sprig).
  image_quality_check code (run locally by Claude, free): 4/4 PASS. Fonts: Cormorant Garamond Medium/Italic (SIL OFL, webdesigner/fonts).
  The fonts-and-licences record and the agent-side QC step were not reached (watchdog stop) — facts are here instead.
- Text: PUBLISHER (run `52d670a3`, Fable, tool-free, $0.07) -> saved VERBATIM by Claude to publisher/outbox/litedesignz/shop-text-drafts.md.
  Checked by code: title 50 chars; Philippians 4:13 quoted exactly with (KJV); no reviews/sales/"prints only"/non-KJV.
- Outbox: all 5 registered BY HAND with deliverable-manifest.register() under the producing agent's real runId (owner's instruction;
  the run-end collector misses shell outputs and a stopped run registers nothing). Manifest 234 -> 239 (backup
  `.deliverables/manifest.jsonl.bak-20261127-litedesignz`); live /api/outbox lists 7 litedesignz rows (incl. the older icon-art-v1/v2,
  which the owner said to ignore). All unverified / not_reviewed / pending approval.
- Cost lesson: a tool-free run for pure writing costs ~$0.07 on Fable; a task run pays ~42k tokens of tool definitions per turn.
- **Visibility fix (2026-11-27 ~11:00, $0, no agent turns):** the owner's "Outbox" door is MY WORK ▸ DELIVERABLES (the Library,
  `/api/deliverables`), not CENTRAL OUTBOX (`/api/outbox`). The Library builds cards from each run's own artifact list, so it showed only
  `build_litedesignz.py` (stopped run) and no images. Fixed with the station's free route `POST /api/deliverables/register`: byte-identical
  COPIES in `webdesigner/workshop/6442f7ee-…/litedesignz/` (4 PNGs) and `publisher/workshop/52d670a3-…/litedesignz/shop-text-drafts.md`,
  5 rows `litedesignz-*`, status kept (backups `deliverables.library.jsonl.bak-20261127-litedesignz`, `deliverables.store.bak-…`). Read back:
  Library rows 1–5 of 250, image previews; `/api/file` with a page-style file ticket (no token header) returns each file byte-identical at
  full size. CENTRAL OUTBOX already had them (rows 138–144 of 144, oldest-first — filter Project = litedesignz); `/api/artifact` with an
  artifact ticket returns each byte-identical. Originals in `outbox/litedesignz/` unchanged.
- **Icon v3 (2026-11-27 ~10:45, owner's request; $0 StarNet, 4 Higgsfield credits from the owner's Plus wallet via the Higgsfield
  connector in the Claude session):** text-free base = Higgsfield gpt_image_2_6 (2K, high, 2 credits; reference = our cover-art-B, uploaded
  to Higgsfield) job 33a0bd39; Higgsfield 4K upscale (bytedance, 2 credits) job a05ad363 — slightly smooths paper grain/petal lines,
  invisible at 500 px; "LD" + gold rule lettered by Claude Code (`webdesigner/workshop/claude-code-litedesignz-icon-v3/letter_icon_v3.py`,
  Cormorant Garamond Medium, OFL). Output `webdesigner/outbox/litedesignz/icon-500x500-v3.png` (500x500, 407,938 B, QC pass); v2 kept.
  Registered in CENTRAL OUTBOX (manifest; runId `claude-code-litedesignz-icon-v3` — not an agent run) and DELIVERABLES (card
  `litedesignz-icon-500x500-v3`, position 1); page-style ticketed fetch returns it byte-identical in both. Sources (2K base, 4K upscale)
  kept in that workshop folder. Note: the owner named faith-journal-cover-twilight as the look, but its listed features matched cover-art-B
  (twilight is a dark night sky) — the listed features were followed.
- **Owner-picked Higgsfield redo (2026-11-28, $0 StarNet; Higgsfield work done by the owner, 8 credits; Claude only downloaded):** sources in
  `webdesigner/workshop/hf-litedesignz-redo/` (garden original f961bb96 2688x1520; garden widened+4K 98f074fa 5090x2160; peony original
  ed347807; peony widened+4K 85c562e9 5090x2160) + `crop_redo.py`. New files in `webdesigner/outbox/litedesignz/` (older versions kept):
  banner-3360x840-v3.png (garden, full-width 4:1 band, bottom-aligned y 888-2160 -> 3360x840), banner-3360x840-v4.png (peony, same band),
  icon-500x500-v4.png (garden original crop (0,560)-(700,1260): two big pink roses + hydrangeas, circle-safe), icon-500x500-v5.png (peony
  original crop (0,700)-(820,1520)). No text. All downscales. QC 4/4. Registered in CENTRAL OUTBOX (manifest, runId `hf-litedesignz-redo`) and
  DELIVERABLES (cards `litedesignz-…-v3/-v4/-v5`, positions 1–4); page-style ticketed fetch byte-identical in both.
- **Banner v5 (2026-11-28, $0 StarNet, no Higgsfield credits used by Claude):** owner's Higgsfield 21:9 garden image with "LiteDesignz" in gold
  already lettered by Higgsfield (job 9e9c5ccf) -> original saved as `webdesigner/workshop/hf-litedesignz-redo/garden-21x9-litedesignz.png`
  (3840x1648). `webdesigner/outbox/litedesignz/banner-3360x840-v5.png` = full-width 4:1 band y 505–1465 -> 3360x840 (downscale x0.875; code in
  `crop_redo.py`). Checked by eye at 1:1: spelling exactly "LiteDesignz" (capital L and D, one word) plus a gold infinity-knot flourish; nothing
  clipped; text+flourish box in the final x1369–2494, y101–420 (margins L1369 T101 R866 B420), inside Etsy's middle 60% (672–2688). Flowers kept:
  cottage + climbing roses + hydrangeas left, hydrangea/rose bush right, delphinium/lavender border; only the bottom 183 px of the source cut.
  No local text added. QC pass. Registered in CENTRAL OUTBOX (manifest) and DELIVERABLES (card `litedesignz-banner-3360x840-v5`, #1);
  page-style fetch byte-identical in both. All older files kept (banner v1–v4 incl. peony v4, icons v1–v5).
- **Shop text v2 (2026-11-28, $0.08 — owner chose PUBLISHER on its own Fable model over a free model):** PUBLISHER run `7e2f6ed2`, tool-free,
  rewrote the Nov 27 drafts for the garden/keepsake look; saved VERBATIM as `publisher/outbox/litedesignz/shop-text-drafts-v2.md` (1,612 B).
  Note: the Nov 27 drafts live in publisher/outbox (not webdesigner/outbox) and had no section names — v2 adds 4 suggested sections.
  Checked by code: title 52/55, About headline 48, sections 14–20/24, no KJV/scripture/verse/watercolor/mountain/journal/slideshow/Christmas/
  "Garden of Memories"/availability or review claims. Registered in CENTRAL OUTBOX (manifest) and DELIVERABLES (card `litedesignz-shop-text-drafts-v2`, #1);
  page-style fetch byte-identical. Nov 27 drafts unchanged (sha256 fc3c62ec…). Nothing published.
- **Seasonal slideshow backgrounds (2026-11-28, $0 StarNet, no Higgsfield credits used by Claude — downloads only):** the owner's Higgsfield jobs
  spring e3dad384 (white chapel), summer 9b7a4dac (Victorian greenhouse), fall 7fb36942 (stone cottage), winter afc2536c (gazebo with lights),
  each 4096x2323. Originals in `webdesigner/workshop/hf-litedesignz-seasons/{season}-original.png`; crops in
  `webdesigner/outbox/litedesignz/seasons/bg-{season}-3840x2160.png` = centred 16:9 crop (0,9)-(4096,2313), Lanczos down to 3840x2160
  (`crop_seasons.py`). Only 9 px top / 10 px bottom trimmed; no building top or flower cut. QC 4/4. All 8 (4 crops + 4 originals) registered as
  "LiteDesignz seasonal slideshow backgrounds" in CENTRAL OUTBOX (manifest, project litedesignz, runId `hf-litedesignz-seasons`) and DELIVERABLES
  (cards `litedesignz-season-*`, positions 1–8; crops via byte-identical copies in the workshop folder); page-style fetch byte-identical in both.
  Backups `manifest.jsonl.bak-20261128-seasons`, `deliverables.library.jsonl.bak-20261128-seasons`. Nothing published. (The first attempt stopped at
  the usage limit before saving anything.)
- **Slideshow backgrounds sets 2 + 3 (2026-11-28, $0 StarNet, downloads only — owner's Higgsfield jobs):** same rule as the seasons set
  (centred 16:9 crop (0,9)-(4096,2313) of 4096x2323, Lanczos -> 3840x2160; `workshop/hf-litedesignz-seasons/crop_set2.py`).
  Set 2: pastel-farmhouse, pastel-footbridge, sunflower-barn, sunflower-lighthouse, carnation-church, carnation-windmill, dahlia-thatched-cottage,
  dahlia-brick-manor. Set 3: spring-tudor-cottage, spring-wisteria-pergola, summer-tuscan-villa, summer-columned-house, fall-log-cabin,
  fall-water-mill, winter-chalet, winter-red-cottage. Originals `workshop/hf-litedesignz-seasons/<name>-original.png`; crops
  `outbox/litedesignz/seasons/bg-<name>-3840x2160.png`. No building top or flower cut by the 9/10 px trim (two roofs/pergola already ran off the
  originals' top). QC 16/16. All 32 files registered as "LiteDesignz seasonal slideshow backgrounds" in CENTRAL OUTBOX (project litedesignz,
  runId hf-litedesignz-seasons; rows 159 -> 191) and DELIVERABLES (cards litedesignz-season-*; 264 -> 296); every file page-style fetched
  byte-identical in both. Backups `*.bak-20261128-set2`, `*.bak-20261128-set3`. Nothing published.
- **New house style (2026-11-28):** `webdesigner/styles/litedesignz-garden-of-memories.md` (active, MAIN for LiteDesignz) + index row and
  LiteDesignz default line (backup `index.md.bak-20261128-garden`). Style files only; no dossier, model, cap or routine changed (NIGHT4CHRIST
  untouched, chain grant safe). Register/verify helpers copied to `workshop/hf-litedesignz-seasons/`.
- ~~OPEN (stopped at usage limit)~~ DONE later on 2026-11-28: notes refreshed, briefs copied to `docs/litedesignz/`, flagship note added
  (see CURRENT STATE at the top). The whole session scratchpad is archived (NOT in git) at `~/starnet-next-work/scratch-c2fcd585-20261128/`.
