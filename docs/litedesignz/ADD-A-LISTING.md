# Add a LiteDesignz listing — the one procedure (2026-12-15)

Same steps for Claude Duet (browser), Claude Code (`etsy-add-listing` skill) and StarNet PUBLISHER (skill
"Etsy draft listings (API)"). Rules and who does what: `TEAM-SYNC.md`. **Nobody but the owner taps Publish.**

## 1. Check first (read-only)
- `python3 -I ~/starnet/scripts/etsy_sync.py` → read `etsy-shop/listings.md` (PUBLISHER: its own workspace copy).
  Stop if the product is already a draft or live listing.
- The product must be approved by the owner (or a pack type already in TEAM-SYNC's live table).

## 2. Photos (5-10, all this listing's own)
**Steps 2-5 are automated (2026-12-21):** `scripts/litedesignz_pack.py build` (see TEAM-SYNC "The pack pipeline") makes photos 2-5, the PDF, the text and the spec, and runs the dry run. Only the cover and the Drive upload stay manual.
1. **Cover:** a Higgsfield device scene from the owner's favourited set (green-screen TV, laptop, tablet, phone in the
   white arched courtyard with fuchsia bougainvillea) with THIS pack's backgrounds on the screens. Made by Duet or the
   owner in Higgsfield (credits = owner's yes per job). StarNet never generates these unattended.
2. A grid of this pack's backgrounds (4 seasons), 2-3 single-background close-ups with the open centre, a "what you
   get / how it works" image, a device mockup row.
3. Never reuse another listing's images. Light colours, real flowers, real-photo look, 5 flowers per template.
4. Each photo gets **alt text** (what the picture shows, one or two plain sentences, under 500 characters).

## 3. The download = ONE PDF
- The 59 backgrounds (3840x2160) go in a Google Drive folder (owner's Drive; anyone with the link can view).
- The PDF: shop name, pack name, the Drive link (and Dropbox if used), how to download on phone and computer, how to
  use in Canva/CapCut/PowerPoint/Premiere, licence line (personal use), AI note. Under 20 MB. **No ZIPs on Etsy.**

## 4. Text
- **Title** (140 max): plain, what it is first — e.g. "Graduation Slideshow Backgrounds, 59 Floral Garden Video Templates".
- **Description:** what you get (59 backgrounds, 3840x2160, 4 seasons) · how you get them (PDF with a Drive link) ·
  how to use (steps) · "digital download, nothing shipped; music, photos and text not included" · **AI note**:
  "The backgrounds were made with help from AI image tools and chosen and checked by LiteDesignz." · questions line.
- **13 tags**, each 20 characters or less, no repeats of another listing's exact tag set.
- Price: owner decides (packs are $39.99 today).

## 5. Make the draft
- **API (Claude Code / PUBLISHER):** write `drafts/<slug>.json`
  (`{"title","description","price","tags":[13],"images":[{"path","alt_text"}...],"files":["/full/path/pack.pdf"]}`), then
  `python3 -I ~/starnet/scripts/etsy_draft.py draft drafts/<slug>.json --dry-run` — it refuses a spec without an AI note,
  alt text on every image, a PDF download (no ZIP, 20 MB max) or with a tag over 20 characters — then the same
  command without `--dry-run`. Draft only; the tool cannot publish.
- **Browser (Duet):** create the listing on etsy.com, save as draft.
- **AI box:** in the Etsy listing form tick the AI / "designed by" option if the form shows one. The API has NO field to set
  or read it (Etsy OpenAPI checked 2026-12-22) — the owner or Duet ticks it in the editor; never report it as set from the API.
  Same for the shop icon/banner (owner, Etsy app).

## 6. Verify three times
1. **Before sending:** the dry run passes (house rules, files exist).
2. **Right after:** `python3 -I ~/starnet/scripts/etsy_draft.py verify <listing_id> drafts/<slug>.json` → `VERIFY: PASS`
   (state, AI note, 5+ photos, alt text on all, 13 tags, PDF download, and title/price/tags/counts equal the spec).
3. **Next sync:** after the 6-hourly `etsy_sync.py` run (or by hand), the draft shows in `etsy-shop/listings.md` with the
   right photo count, and `verify` passes again. Open the editor link once and look at the cover by eye.

## 7. Hand to the owner
Report: listing id, editor link `https://www.etsy.com/your/shops/me/listing-editor/edit/<id>`, title, price, photo and
file counts, the three verify results quoted, and "tick the AI box if shown". **The owner taps Publish** — one tap.

## Changing a LIVE listing (2026-12-22) — only with the owner's yes for that listing
- `etsy_draft.py personalize ID SPEC [--owner-authorized] [--dry-run]`: Etsy personalization questions from the spec's
  `personalization` list (up to 5; `text_input` or `dropdown`; question 1-45 chars, instructions <= 120, dropdown labels <= 20).
  Saves the current questions to `W/.etsy-personalization-backups/` first, then POSTs and reads back. Download listings cannot have
  variations — a "pick one" menu is a personalization dropdown.
- `etsy_draft.py update ID SPEC --owner-authorized` changes an ACTIVE listing's title/description/tags (never price or state).
- `etsy_draft.py live-update ID SPEC --owner-authorized [--dry-run]`: pre-check → personalize → text → replace-assets → verify,
  stopping at the first failure. `replace-assets` now uploads each new file BEFORE deleting the old one (never 0 files) and refuses an
  active listing that would pass 20 images. Tests: `python3 -I scripts/test_etsy_personalization.py` (offline).
  Read-back compares unescape Etsy's HTML entities (`&#39;` = apostrophe) — first real live-update 4634585355 on 2026-12-22, 12/12 PASS.

