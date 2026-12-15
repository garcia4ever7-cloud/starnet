---
name: etsy-add-listing
description: Add a new LiteDesignz Etsy listing as a checked DRAFT (photos with alt text, one PDF with the Drive link, text, 13 tags, AI note, API draft, verify three times) and hand it to the owner for the one Publish tap. Use when the owner or Claude Duet asks to list a new pack or product, or to check a listing against the shop rules.
---

# Add a LiteDesignz listing (draft only)

Read first, every time: `~/starnet/docs/litedesignz/TEAM-SYNC.md` (who does what, live listings, house rules) and
`~/starnet/docs/litedesignz/ADD-A-LISTING.md` (the full procedure). Also the `etsy-rules` skill. Never publish, never
spend, never open or print a key.

## Steps
1. **Check the shop** (read-only): `python3 -I ~/starnet/scripts/etsy_read_test.py` and
   `python3 -I ~/starnet/scripts/etsy_sync.py`; stop if the product already exists as a draft or live listing.
2. **Photos**: 5-10 of this listing's OWN images, cover = the owner's Higgsfield device scene (TV/laptop/tablet/phone in
   the white arched courtyard with fuchsia bougainvillea) showing this pack. Higgsfield jobs only with the owner's yes
   per job (credits). Write alt text for each.
3. **Download**: ONE PDF with the Google Drive link (59 backgrounds at 3840x2160 live in Drive). No ZIPs; 20 MB max.
4. **Text**: title (140 max), description with the AI note, 13 tags of 20 characters or less. Price = owner's.
5. **Spec + check 1**: write `drafts/<slug>.json` (in `$CLAUDE_JOB_DIR/tmp` or PUBLISHER's workspace) and run
   `python3 -I ~/starnet/scripts/etsy_draft.py draft <spec> --dry-run` until it passes the house rules.
6. **Draft**: same command without `--dry-run` (only when the owner asked for the draft). Draft only.
7. **Check 2**: `python3 -I ~/starnet/scripts/etsy_draft.py verify <id> <spec>` → `VERIFY: PASS`.
8. **Check 3**: `etsy_sync.py` again → the draft is in `W/agent/etsy-shop/listings.md` with the right counts.
9. **Report** to the owner: id, editor link, the three check outputs quoted, "tick the AI / designed-by box if shown",
   then **the owner taps Publish**. Record the new listing in TEAM-SYNC.md's live table once it is live.

Check any existing listing: `python3 -I ~/starnet/scripts/etsy_draft.py verify <listing_id>` (read-only).
If `etsy_draft.py status` says not signed in: run `etsy_draft.py login` with the owner present (they approve on Etsy).
