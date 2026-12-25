# StarNet routines for the Knight show — ready to create, NOT created (2026-12-25)

Creating, enabling or granting a routine changes the live station: each step below needs the owner's yes (and a desk
code where StarNet asks for one). Nothing here was sent to StarNet. Routine shape and rules: `CLAUDE.md`
"Routines (scheduled jobs)"; edit with `POST /api/cron/update {id, patch:{...}}`; never `POST /api/cron/run` in an audit.

The live show itself is NOT a StarNet agent run: one reply must come in seconds, so it runs in LIVE-STREAM
(`07-LLM/live_brain.py` and friends). StarNet does the slow, thoughtful work around it — and learns after every stream.

| # | Routine | Agent | When | Cap | Reads | Writes (never to the synced folder) |
|---|---|---|---|---|---|---|
| 1 | Knight show prep | NIGHT4CHRIST | 2 h before a scheduled show | $1 | knight-memory README TODOs, last show's review | `01-SPECS/specs/show-<date>.json` rundown in a separate LIVE-STREAM clone, branch `show-prep-<date>` → Outbox |
| 2 | Knight post-show review | NIGHT4CHRIST (+ QC_EDITOR worker) | 30 min after a show | $1 | `07-LLM/outbox/replies.jsonl`, the chat inbox, `07-LLM/output/eval-*` | review note → Outbox; proposed additions to `07-LLM/knight_answers_hints.json` and knight-memory as a branch |
| 3 | Knight health | SCOUT (cheapest model) | every 15 min during show windows only | $0.10 | `05-PLAYOUT/phone_services.sh status all`, last outbox line time | an owner notification when something is down |
| 4 | Clip request (on demand) | DIRECTOR → PRODUCER | when a rundown asks for a new gesture | Higgsfield credits only with `00-CONTROL/approvals/enhance-<job>.json` | the rundown | a Blender clay blocking job (skill `blender-to-ai-video`) |

## 1. Knight show prep — prompt

> You prepare tonight's Knight's Watch stream. Read `07-LLM/knight-memory/README.md` ("Where we left off") and the
> last post-show review. Pick ONE theme from the objections in `objections-qa.md` that the last streams answered least.
> Write a rundown JSON (opening, 3 teaching segments, 2 call-to-chat lines, closing). Every scripture line must be copied
> from `kjv/whole-bible.txt` and pass `python3 _tools/check_knight_memory.py`. Never invent a verse or a GodLogic quote.
> Commit on a new branch in the separate clone `~/knight-live/LIVE-STREAM-work`; do not push; register the file in the
> Outbox. Done = checker passes + Outbox row exists.

## 2. Knight post-show review — prompt (the learning loop)

> Read the stream's `replies.jsonl` and chat inbox. Report: replies sent to review and why; any "unverified quote"
> notes; questions the model answered that are really one of the 24 hard questions — list them with the question number
> so they can be added as example wordings to `07-LLM/knight_answers_hints.json` (next stream they get the instant
> pre-verified answer); new hard questions with no answer yet (draft a Say line + KJV verses, run the checker);
> regulars seen (names and bond level only — never message text). Run `python3 07-LLM/eval_knight.py` (no `--model`)
> and attach the fast-path score. Propose changes as a branch; the owner approves.

This is the part that makes the knight better every week without the owner: real viewer wording → instant verified
answers next time, measured by the same held-out eval.

## 3. Knight health — prompt

> Every 15 minutes inside a show window: run `05-PLAYOUT/phone_services.sh status all` (voice, guard) and check the
> newest line time in `07-LLM/outbox/replies.jsonl`. If a service is down or nothing was said for 10 minutes while the
> stream is live, notify the owner with the exact line. Do not restart anything yourself.

## Owner steps to turn this on (each its own yes)
1. Decide the schedule (days/times of the show).
2. Create routines 1–3 in SCHEDULES (or via `POST /api/cron/...` with the owner present), caps as above.
3. Grant routine 2 `orchestrator` if QC_EDITOR should help (desk code); grants drop when NIGHT4CHRIST's dossier changes.
4. The `STARNET_API_KEY` line + restart only if the brain should also go through StarNet `/v1` (see the research doc §7).
