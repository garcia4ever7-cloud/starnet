# Next session brief — LiteDesignz Etsy SHOP LOGO (written 2026-12-21, end of the paid session)

Goal from the owner: find out whether StarNet / Claude Code can update the **real** LiteDesignz Etsy shop logo, prepare a
professional logo that matches the brand, and **change nothing live until the owner approves both the design and the method**.

## Read first
1. `~/starnet/handoff.md` → the "START HERE" block and CURRENT STATE (2026-12-21).
2. `docs/litedesignz/TEAM-SYNC.md` (house rules, "Product workflow v2"), `docs/litedesignz/BRAND.md` (brand kit).
3. This file.

## What is already known (verified 2026-12-21) — do not re-investigate
- Etsy OAuth works from this phone: `python3 -I ~/starnet/scripts/etsy_draft.py status` (read-only). Token scopes requested at
  login: **`listings_w listings_r shops_r` only** (`SCOPES` in `scripts/etsy_draft.py`). There is **no `shops_w`** — so do NOT assume
  the token can change shop branding. Listing permissions are not shop-branding permissions.
- Shop: LiteDesignz, shop_id 68905930, title "Treasured memories, beautifully crafted to last.", 8 active listings (inventory:
  `W/agent/etsy-shop/inventory.md`, refreshed every 6 h by `scripts/etsy_sync.py`).
- Existing brand assets on the phone: `W/webdesigner/outbox/litedesignz/` → `banner-3360x840-v1..v5.png`, `icon-500x500-v1..v5.png`,
  `icon-art-v1/v2.png`, `logo-concepts/`, `logo-deliverables/` (W = `~/.local/share/StarNet/workspaces`). A logo script exists:
  `scripts/litedesignz_logo_compose.py` (untracked; read it before using). Which icon is live on Etsy is NOT recorded — read it.
- Brand look (from the live wedding listing 4639672419's own photos): cocoa-brown script (Great Vibes-like), Playfair Display serif,
  tracked Montserrat capitals, caramel pill `#B98F62`, cream/ivory grounds, blush/peach garden roses. Fonts (OFL) installed at
  `~/.local/share/fonts/litedesignz/`.

## What to find out (in this order; read-only until the owner says yes)
1. Read the shop as Etsy returns it (`GET /v3/application/shops/68905930`) and note the icon/banner fields it exposes.
2. Read Etsy's published OpenAPI spec (https://www.etsy.com/openapi/generated/oas/3.0.0.json) for any shop-icon / shop-banner
   upload or update endpoint and the scope it needs. **Probe, do not assume** (CLAUDE.md rule 8): an endpoint missing from the spec
   means the API cannot do it; the method is then the owner in the Etsy app / browser (Shop Manager → Settings → Info & Appearance).
3. If an endpoint exists and needs `shops_w`: adding it means a NEW OAuth login by the owner (`etsy_draft.py login`, with SCOPES
   extended) — that is the owner's decision; never paste tokens into chat.
4. Design: 2-3 logo options at Etsy's shop-icon size (square, 500x500 minimum; check Etsy's current spec), in the brand look above,
   readable at small size, no other seller's design copied. Show them to the owner; no upload.

## Do not
- Change the live logo, banner or any listing without the owner's explicit yes for that exact action.
- Spend Higgsfield credits without a quote and the owner's yes (balance was ~25.6 credits after 2026-12-21).
- Push the held local commits `32afbe2b7` (Etsy audit JSON) or `e1488c0cd` (Lambda pages) — they stay local on `feat/harness-backend`.

## ANSWERED 2026-12-22 (read-only, $0)
- Etsy OpenAPI 3.0.0 has NO shop icon/banner endpoint; `updateShop` (shops_w) edits only title, announcement, sale messages,
  policy_additional. Adding shops_w would not help. Method = the owner in the Etsy app / Shop Manager.
- Live icon = `icon-500x500-v4.png` (pixel diff 3.1); no banner set (`image_url_760x100` null).
- Options A/B/C + banner (12-21 `litedesignz_brandmarks.py`, gate 4/4 PASS; DESIGNER recommends C) copied to `Download/litedesignz-logo-pick/`.
- Open: the owner's pick and upload.
