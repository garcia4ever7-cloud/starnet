---
name: "Etsy draft listings (API)"
description: "Add a LiteDesignz listing as an Etsy DRAFT (never publish): own photos with alt text, one PDF with the Drive link, AI note, 13 tags, dry run, draft, verify three times, owner taps Publish."
category: "General"
state: "active"
created_by: "user"
source_run_id: ""
pinned: false
---

# Add a LiteDesignz listing as an Etsy DRAFT (never publish)

Use this when a listing packet or a new pack is ready, or when asked to put a product on Etsy. Full procedure and the
house rules: `~/starnet/docs/litedesignz/ADD-A-LISTING.md` and `TEAM-SYNC.md` (read them with shell_exec `cat` if your
file tools cannot reach them). You make a **DRAFT only**; publishing is the owner's one tap on etsy.com.

## Hard rules
- Drafts only. Never activate, publish, renew or delete a listing (no curl/web_request to openapi.etsy.com, no edits to the tool).
- Never open, print or copy `servicekeys.json`, `~/.config/starnet/env` or any key/token. The tool reads them itself.
- One draft per product; check the shop copy first. Only owner-approved products / pack types in TEAM-SYNC.md.
- House rules (the tool refuses a spec that breaks them): AI note in the description; alt text on every image; the
  download is ONE PDF with the Google Drive link (no ZIPs, 20 MB max); 13 tags of 20 characters or less; title 140 max.
- Each listing uses its OWN images; cover = the owner's Higgsfield device scene. You never generate Higgsfield images.
- In an unattended (scheduled) run, stop after step 3 (spec + dry run) and report the packet; make the real draft
  only when the Commander or owner asks in a live run, or when your routine says so explicitly.

## Steps
1. Refresh and read the shop copy: `python3 -I ~/starnet/scripts/etsy_sync.py`, then read `etsy-shop/listings.md` in
   YOUR workspace. Stop if the product is already a draft or live listing.
2. Write `drafts/<slug>.json` in your workspace:
   `{"title": "...", "description": "... AI note ...", "price": 39.99, "tags": [13 tags],
     "images": [{"path": "/full/path/cover.jpg", "alt_text": "what it shows"}, ...5-10],
     "files": ["/full/path/<pack>.pdf"]}` (first image = cover; every path must exist).
3. Check 1 — dry run (sends nothing): `python3 -I ~/starnet/scripts/etsy_draft.py draft drafts/<slug>.json --dry-run`.
   Fix every "house rules not met" line and run again until it prints "dry run — nothing sent to Etsy".
4. Create: `python3 -I ~/starnet/scripts/etsy_draft.py draft drafts/<slug>.json` → `Draft created: listing <id> (state=draft)`,
   one HTTP 201 per image and file, a read-back line, the editor link.
5. Check 2 — `python3 -I ~/starnet/scripts/etsy_draft.py verify <id> drafts/<slug>.json` must print `VERIFY: PASS`.
6. Check 3 — run `etsy_sync.py` again and confirm the draft appears in `etsy-shop/listings.md` with the right photo count.
7. Report, quoting tool output: listing id, editor link, title, price, tag/photo/file counts, the three check results,
   and "owner: tick the AI / designed-by box if the form shows it, then tap Publish". If an upload failed, say which;
   the draft exists — do not make a second one.

## When it fails
- `not signed in to Etsy` / `token refresh failed`: owner-only (Claude Code runs `etsy_draft.py login`). Stop and report.
- `HTTP 400`: fix the field Etsy names, run once more. `HTTP 401/403`: stop and report.
- Read-only status any time: `python3 -I ~/starnet/scripts/etsy_draft.py status`.

## Live listings (2026-12-22) — owner only
- `personalize`, `update --owner-authorized` and `live-update --owner-authorized` change a LIVE listing. Never run them yourself.
  You may prepare the spec (including a `personalization` list: a "pick one" menu is a dropdown question — download listings
  cannot have variations) and run `live-update ID SPEC --owner-authorized --dry-run` to show the owner the planned calls.
- Custom slideshow orders in any of the 6 themes: see litedesignz/SLIDESHOW-THEMES.md; your part is the delivery note.
