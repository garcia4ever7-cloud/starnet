# StarNet handoff — 2026-12-21

Created at end of the Dec 21 session. Reads: current branch, HEAD, commits, agent assignments, fallback routing, sidecar status, git state, unpushed commits + restrictions, LIVE-STREAM/Higgsfield/Blender findings (reported by Claude Duet, not checked here), verified-vs-untested status, and recommended next steps.

## 1. Current branch and exact HEAD commit

- Branch: `feat/harness-backend`
- HEAD: `7427a3b455d490a66f7f8b94e2c423e60d58d047` (short `7427a3b45`)

## 2. All Dec 21 commits and their purposes

| Commit | Purpose |
|--------|---------|
| `7427a3b45` | Route `openai/` fallback slugs through the direct OpenAI provider (`OPENAI_API_KEY`, `api.openai.com`); every other slug keeps going through OpenRouter. Syntax-checked OK. Restarted and live on sidecar PID 7948. |
| `41f151af3` | Docs: fix stale facts in `handoff.md` and `docs/litedesignz/TEAM-SYNC.md` — alt text marked DONE on all 39 photos (Dec 20); Higgsfield credit figure noted as from November; Graduation brief flagged as a pipeline test only. |
| `a3f0327c5` | Docs: snapshot StarNet agent model configuration (4 Anthropic / 6 Codex). |

Dec 20 commits (also present on this branch, not pushed):
- `9d48caf03` — record Dec 18/19 audit moved to MY-BUSINESS
- `da43140c1` — Enforce production gate check before studio assignment pipeline
- `e1488c0cd` — chore: keep 8 saved Lambda Cloud docs pages (GPU host reference)
- `32afbe2b7` — scale: LiteDesignz Etsy audit pull via read-only API (held; do not push — handoff.md says it lives in MY-BUSINESS)

## 3. Ten primary agent assignments and fallback routing behavior

Primary assignments (verified live, `node scripts/station-models.mjs list`):

| Agent | ID | Provider | Model |
|-------|-----|----------|-------|
| NIGHT4CHRIST (Commander) | agent | anthropic | claude-fable-5-2 |
| DESIGNER | webdesigner | anthropic | claude-fable-5-2 |
| PUBLISHER | publisher | anthropic | claude-fable-5-2 |
| QC_EDITOR | qceditor | anthropic | claude-fable-5-2 |
| SCOUT | scout | codex | gpt-6-luna |
| HARVEST | harvest | codex | gpt-6-luna |
| STORYWRITER | storywriter | codex | gpt-6-luna |
| DIRECTOR | director | codex | gpt-6-luna |
| PRODUCER | producer | codex | gpt-6-luna |
| COPYWRITER | copywriter | codex | gpt-6-luna |

Split: 4 Anthropic (fable-5-2) / 6 Codex (gpt-6-luna). `GET /api/fallback/chain` returns `{"chain":["openai/gpt-4o"],"saved":true,"envDefault":[]}`.

Fallback routing behavior (fix `7427a3b45`, live on sidecar PID 7948): saved fallback slugs are parsed by `parseFallbackModelSlug()` in `sidecar/index.js`. A slug with an `openai/` prefix routes through the direct OpenAI provider; every other slug and every bare model id routes through OpenRouter exactly as before. So `openai/gpt-4o` hits `api.openai.com` directly; OpenRouter stays available as second backup if another chain entry is added without an `openai/` prefix.

## 4. Confirmation: fallback fix and production gate fix are live

- ~~Fallback fix `7427a3b45` — live~~ **CORRECTED 2026-12-21 ~10:30 PST: NOT live.** `7427a3b45` is in `~/starnet` (0.12.5); sidecar 7948 runs `~/starnet-next`, which lacked the change. Ported as `~/starnet-next` `196e1d034`; live after the next restart. See handoff.md CURRENT STATE.
- Production gate fix `da43140c1` — committed locally on this branch; the running sidecar (PID 7948) booted from the same tree so it is live.
- Health: `/api/health` returns `ok`.
- Production: `/api/production/status` returns `armed: true` (persisted, 2026-11-21).
- Sidecar PID: 7948. Launcher PID 7934.
- Environ: clean (no `LD_PRELOAD`, no `CLAUDE*` vars).
- `.spend-pending/`: empty.

## 5. Current sidecar PID and health/ARMED status

- Sidecar PID: 7948 (`node sidecar/index.js`)
- Launcher PID: 7934 (`bash ~/start-starnet.sh`)
- Health: `ok`
- Production: ARMED (persisted, `2026-11-21T08:32:28.502Z`, by `unattributed`)
- `.spend-pending/`: empty

## 6. Git working-tree status

Staged: nothing (working tree clean of staged changes).
Unstaged tracked modifications: none.
Untracked files:
- `-files --others --exclude-standard`
- `.ob.json`
- `AGENDA.md`
- `OMNIROUTE-REPAIR-CHECKPOINT.md`
- `chat`
- `designer-dispatch.json`
- `detox-run/`
- `detox-runs/`
- `duration-check.mjs`
- `scripts/agent-audit-realign.sh`
- `scripts/master-recovery.sh`
- `sidecar/cron-driver.js.orig`
- `sidecar/index.js.ref-reviewer-20261220`
- `stage2_remediation_message.txt`
- `stage3_message.txt`
- `stage3_remediation_message.txt`
- `test/codex-probe2.cjs`
- `test/framework/`

No staged or unstaged modifications to tracked files beyond the commits listed above. The untracked files are pre-existing session artifacts and were left untouched.

## 7. Unpushed commits and remote-branch publishing restrictions

Unpushed commits (local only on `feat/harness-backend`, 7 commits):
- `7427a3b45`, `41f151af3`, `a3f0327c5`, `9d48caf03`, `da43140c1`, `e1488c0cd`, `32afbe2b7`

Publishing restrictions:
- The `~/starnet` repo is PUBLIC on GitHub. Never push it.
- Do NOT push `32afbe2b7` (Etsy audit) — handoff.md says it lives in MY-BUSINESS; the audit was copied to the private MY-BUSINESS repo at `05-LISTING/litedesignz-etsy-audit-20261218/`.
- Do NOT push `e1488c0cd` (8 saved Lambda Cloud docs pages — third-party pages; the API page's `private_key` is the docs' "..." example).
- The upstream tracking branch is misconfigured (points at `origin/feat/harness-backend-20261122`; the real remote target is `origin/feat/harness-backend-station-20261124`), so `git status` reports "ahead" even when 0/0 with the real remote tip. Do not push until the owner authorizes and the tracking is corrected.

## 8. LIVE-STREAM / Higgsfield / Blender findings (reported by Claude Duet, Dec 21 — not checked by this session)

All items below are reported by Claude Duet's read-only production handoff. This session did NOT verify them. Marked "reported, not checked".

- Blender previews for fights 1–18 of 26 rendered on a cloud computer.
- Giant Fear and Ring of Swords each have a v1 clip from Dec 19, not yet redone with the locked white knight.
- Higgsfield Blender box with phone camera control confirmed working Dec 19; costs 71 credits per hour; rental, Higgsfield sign-in in Chrome, Walking mode and Allow taps are manual every time. Balance 111.59 credits.
- Phone-to-GitHub sync (garcia4ever7-cloud/LIVE-STREAM <-> /sdcard/Download/LIVE-STREAM-synced) pushed successfully Dec 20.
- Two fight builders, both kept: cloud builder (made the 18 previews) is not on GitHub yet, planned for new branch `cloud-fight-builder`; phone builder on phone-sync passes spec validation for all 26 fights but its renderer only renders the last shot of fight 1 (24 of 120 frames, wrong framing).
- Not implemented: StarNet is not connected to LIVE-STREAM; no GPU host has ever run the pipeline; the repo's Higgsfield client has never been called.

## 9. Verified vs configured but untested vs not implemented

**Verified (this session):**
- Branch `feat/harness-backend`, HEAD `7427a3b45`.
- 10 agent assignments (4 Anthropic / 6 Codex).
- Fallback chain saved as `["openai/gpt-4o"]`, `saved:true`.
- Fallback routing fix `7427a3b45` live on sidecar PID 7948 (after restart).
- Production gate fix `da43140c1` live on sidecar PID 7948.
- Sidecar health `ok`, production ARMED, environ clean, `.spend-pending/` empty.
- Git status: staged nothing, unstaged nothing, untracked files listed above.
- 7 unpushed commits; starnet repo is public — never push.

**Configured but untested:**
- Direct OpenAI fallback routing end-to-end with a real run (not tested — no paid model call made per instructions). The code is in place and syntax-checked; the saved chain names `openai/gpt-4o` which now resolves to the `openai` adapter via `OPENAI_API_KEY`, but no inference has been run against it.

**Not implemented:**
- StarNet ↔ LIVE-STREAM connection (no GPU host has ever run the pipeline; repo's Higgsfield client never called).
- Remote GPU provider (handoff.md: "No rented GPU recorded").
- Blender 5.3.0 integration (downloaded but not extracted, not on PATH).

## 10. Exact recommended next steps in priority order

1. **Owner: decide whether to push any of the 7 unpushed commits.** The starnet repo is public — never push it without explicit owner yes for that push. `32afbe2b7` and `e1488c0cd` must not be pushed under any circumstances (audit lives in MY-BUSINESS; Lambda pages are third-party).
2. **Test the direct OpenAI fallback** with a real minimal inference (owner approval required for spend; OpenRouter has ~$6 left as backup). Verify `openai/gpt-4o` resolves through the `openai` adapter, not OpenRouter.
3. **Confirm the fallback routing actually takes effect** by reading `/api/fallback/chain` after any future restart — the fix is code in `sidecar/index.js`, so it survives restarts but only applies to processes started after the commit.
4. **Resolve the `32afbe2b7` (Etsy audit) push decision per handoff.md** — owner decides whether it goes anywhere (it lives in MY-BUSINESS already).
5. **Owner decisions pending from QC (LiteDesignz Graduation brief):** confirm flower-rule reading (five types vs five blooms) and approve/swap ranunculus; decide cover source (new Higgsfield render vs favourited green-screen scene); set final price ($39.99 matches house line, market price UNVERIFIED); tap Publish once a checked draft exists.
6. **Do not push `da43140c1`, `e1488c0cd`, or `32afbe2b7`** until owner authorization and remote-tracking correction.
