# StarNet Agent Configuration — Snapshot & Restoration Guide

## Overview

This directory contains a **sanitized, version-controlled snapshot** of StarNet's live agent model configuration. It was captured on 2026-12-21 after a verified model-split change:

- **4 agents** on Anthropic / claude-fable-5-2: NIGHT4CHRIST, DESIGNER, PUBLISHER, QC_EDITOR
- **6 agents** on Codex / gpt-6-luna: SCOUT, HARVEST, STORYWRITER, DIRECTOR, PRODUCER, COPYWRITER
- **Fallback chain**: `openai/gpt-4o` (via OpenRouter) for all agents when their primary provider hits an eligible error

## Files

| File | Contents | Secrets? |
|------|----------|----------|
| `starnet-agent-configuration.json` | Sanitized agent assignments, fallback chain, provider notes | **No** — contains no keys, tokens, or credentials |
| `STARNET_CONFIG_RESTORE.md` | This file — restoration procedure | **No** |

## What is NOT in this snapshot (intentionally)

- API keys (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`, `GEMINI_API_KEY`, etc.)
- Codex OAuth access/refresh tokens (`workspaces/codex/tokens.json`)
- StarNet API token (`STARNET_API_TOKEN`)
- Any other provider credentials or private runtime data

These live in `~/.config/starnet/env` and `~/.local/share/StarNet/workspaces/codex/tokens.json` and are **never version controlled**.

## Restoration Procedure

The snapshot reconstructs the **intended configuration** but does not contain secrets. Restoration must be done through StarNet's own routes so the authority seal and revision tracking stay intact:

### Step 1: Verify prerequisites

```bash
# Station must be running
curl -s http://127.0.0.1:8787/api/health   # expect: ok

# Codex must be signed in (for the 6 codex agents)
curl -s -H "x-starnet-token: $TOKEN" http://127.0.0.1:8787/api/auth/codex/status
# expect: {"connected":true,...}
```

If codex is not connected, complete the device-code sign-in via the StarNet UI (Settings → Providers → ChatGPT (Codex) → SIGN IN) or `POST /api/auth/codex/start`.

### Step 2: Set each agent's provider and model

Use `scripts/station-models.mjs` (the safe, snapshot-first tool):

```bash
# Anthropic agents
node scripts/station-models.mjs set agent claude-fable-5-2 --provider anthropic
node scripts/station-models.mjs set webdesigner claude-fable-5-2 --provider anthropic
node scripts/station-models.mjs set publisher claude-fable-5-2 --provider anthropic
node scripts/station-models.mjs set qceditor claude-fable-5-2 --provider anthropic

# Codex agents
node scripts/station-models.mjs set scout gpt-6-luna --provider codex
node scripts/station-models.mjs set harvest gpt-6-luna --provider codex
node scripts/station-models.mjs set storywriter gpt-6-luna --provider codex
node scripts/station-models.mjs set director gpt-6-luna --provider codex
node scripts/station-models.mjs set producer gpt-6-luna --provider codex
node scripts/station-models.mjs set copywriter gpt-6-luna --provider codex
```

Each command auto-snapshots, backs up `agent.save.json`/`agent.roster.json`, pushes to the live sidecar, and verifies with a tiny live inference request.

### Step 3: Set the fallback chain

```bash
curl -s -X POST http://127.0.0.1:8787/api/fallback/chain \
  -H "x-starnet-token: $TOKEN" -H 'Content-Type: application/json' \
  -d '{"models":["openai/gpt-4o"]}'
```

### Step 4: Verify

```bash
# Confirm all assignments
node scripts/station-models.mjs list

# Confirm fallback chain
curl -s -H "x-starnet-token: $TOKEN" http://127.0.0.1:8787/api/fallback/chain
```

## Verification That No Secrets Are Present

The JSON snapshot contains only: agent IDs, names, providers, model slugs, approval modes, execution profiles, reasoning efforts, skill lists, and role descriptions. No API keys, OAuth tokens, passwords, or private runtime data. Verified by inspection — every value is a non-secret identifier or label.

## Do Not

- Do not hand-edit `agent.save.json` or `agent.roster.json` (the roster is sealed by the authority seal).
- Do not commit `~/.config/starnet/env` or `workspaces/codex/tokens.json`.
- Do not push to GitHub until the owner reviews and explicitly authorizes it.
- The live StarNet system must remain operational throughout any restoration.
