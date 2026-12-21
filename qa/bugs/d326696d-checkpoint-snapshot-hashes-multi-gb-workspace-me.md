---
fingerprint: d326696d
slug: checkpoint-snapshot-hashes-multi-gb-workspace-me
title: Checkpoint snapshot hashes multi-GB workspace media: pre-write git add hits its 15 s bound, saves no restore point, and times out fs_write
surface: safecell
severity: P1
status: open
found: 2026-12-21
lane: owner/phone-port
fix:
origin: audit
---

# Checkpoint snapshot hashes multi-GB workspace media: pre-write git add hits its 15 s bound, saves no restore point, and times out fs_write

## Symptom

Chain `ebc4f07d` (LiteDesignz weekly beat, 2026-12-21 03:00 PST): DESIGNER spent its whole $1 worker cap in 2 turns and produced nothing. Its one
`fs_write` (the pack brief, ~14.8k output tokens already paid for) ran 130 s and ended "timeout", so the brief was lost; PUBLISHER and QC_EDITOR
were never dispatched. NIGHT4CHRIST's own `fs_write` calls have timed out the same way 10 times in `runs.jsonl` history.

## Repro

1. Live workspace `W/webdesigner` (4.6 GB; 995 image/video/audio/zip/pdf files = 4.8 GB) or `W/agent` (4.4 GB).
2. Scratch root with `<root>/webdesigner -> W/webdesigner` (symlink), real git runner `sidecar/checkpoint-git.js`.
3. `makeCheckpointStore({root, runGit, ...}).snapshot('webdesigner', {label:'fs.write'})` - the call every first mutating tool of a turn makes
   (`sidecar/index.js` `checkpointMutation`).
4. Old code: returns null after ~15.2 s (`git add -A` killed at the 15 s bound, `index.lock` left; the log's
   `checkpoint.staleLock ... index.lock`). No restore point is ever saved, and the stall is spent inside the tool's time budget.

## Evidence

- `sidecar/checkpoint-store.js` `EXCLUDE_LINES` was `['.attachments/']` only, so `git add -A` hashed every media file.
- Live log 2026-12-21: `agent.cost webdesigner ... tokensOut 14831`, `checkpoint.staleLock ... index.lock`, `agent.run.end webdesigner reason budget usd 1.008`;
  `runs.jsonl` toolTrace `fs_write ok:false summary:timeout ms:130025` (run fd76859c).
- Shadow repos: `.checkpoints/agent` 3.8 GB, `.checkpoints/webdesigner` 850 MB, both over the 500 MB ceiling (log `still over: automatic passes paused 30 min`).
- Replay (real workspaces, scratch shadow repos, workspace read-only): webdesigner old 15,195 ms / null -> new 1,768 ms / created (246 files, 35.6 MB);
  agent old 15,206 ms / null -> new 789 ms / created (965 files, 10.0 MB).
- Regression: `test/checkpoint-media-exclude.test.js` (12 assertions; 4 fail on the old store). All 15 existing checkpoint suites green (1,201 assertions).

## Siblings

- Project-root scopes (`scope.id` non-empty) are untouched by design: `ensureExclude` returns early, the Commander's own folders keep their rules.
- `reinitFromCurrentTree` and `forgetAttachments` read the same info/exclude, so a re-init baseline is media-free too (covered by the replay's fresh repo).
- Restore: ignored files are left on disk by a rewind (same path `.attachments/` already uses; `checkpoint-attachments` + undo suites green).
- Trade-off (accepted): media files no longer have an undo point. Finished media lives in the Outbox/Library.

## Verdict

Source fixed in ~/starnet-next. Live only after a sidecar restart (owner's yes). The first snapshot per agent after the restart pays one gc +
re-init of the old oversized repo (old restore points for agent/webdesigner are replaced by one media-free baseline; none of them were
usable - every recent add failed). Close as fixed once a live fs_write by DESIGNER is seen completing with a `checkpoint.created`.
