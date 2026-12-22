# LiteDesignz custom slideshow videos in ANY theme (gom_build v8, 2026-12-22)

One custom listing (4634585355, $200) — the buyer picks the theme in the listing's **Theme** dropdown. Every theme uses
that shop pack's own 59 backgrounds and a text style matched to that pack. Memorial is the default and looks exactly as
the owner approved (v5 layout, v7 title cards).

| Theme key | Buyer sees | Pack listing | Backgrounds | Text style (on-screen words) |
|---|---|---|---|---|
| `memorial` | Memorial | 4635920575 | 57 (`slideshow/bgs/00-56`, 4K) | Cormorant, warm brown on cream, gold script name (the approved look) |
| `wedding` | Wedding | 4639672419 | 59 (`slideshow/themes/wedding/bgs/00-58`) | Playfair, cocoa, caramel script |
| `quinceanera` | Quinceañera | 4640166209 | 59 | Playfair, deep berry, fuchsia script |
| `sweet16` | Sweet 16 | 4640181405 | 59 | Playfair, plum, rose script |
| `engagement` | Engagement | 4645407149 | 59 | Cormorant, olive, antique-gold script |
| `graduation` | Graduation | 4645449197 | 59 | Cormorant, navy, gold script |

Everything else is the same for every theme: photos whole and never cropped (soft edges by default, "Framed" = the
original crisp frame), centred where the garden is open and kept clear of the building/flowers on the left
(`LAYOUT.json` per theme), at least 5:00, up to 60 photos, all of the theme's backgrounds once each, the customer's own
words copied exactly on garden scenes only (never over a photo or a face), the four title cards, and the song
**gom-music-nostalgic-long** fitted to the video automatically (no asking).

## Taking an order (DESIGNER, in its workspace `~/.local/share/StarNet/workspaces/webdesigner/`)
1. Order folder `slideshow/orders/<order-id>/`: customer originals untouched in `raw/`, usable photos in `photos/`
   (HEIC → JPG with ffmpeg; drop exact repeats; crop phone-screenshot bars with `workshop/gom-slideshow/order_crop.py`,
   never cutting a face), the customer's words in `text.txt` exactly (`@opening`, `@story`, `@closing`,
   `@caption FILE: text`). More than 60 photos → ask the owner which.
2. `python3 -I slideshow/gom_order.py init slideshow/orders/<id> --theme <key> --name "<as written>" --dates "<line under the name>"`
   (+ `--style original` if the buyer chose Framed; `--title-style whole-soft --portrait photos/<clear face photo>` when
   there is a good portrait, else the default minimal).
3. `python3 -I slideshow/gom_order.py proof slideshow/orders/<id>` → shows the proof frame path and the exact on-screen
   text. **Stop. The owner must say yes** to the frame and the words.
4. Only after that yes: `python3 -I slideshow/gom_order.py render slideshow/orders/<id> --owner-approved` (10–15 min).
   It builds with `gom_build.py --theme`, then runs the independent check `verify_gom.py`; exit 0 = PASS.
5. Look at 3+ frames, register the video + report in Central Outbox and DELIVERABLES (project litedesignz), report to
   the owner. Nothing is sent to Etsy or the customer by StarNet — the owner delivers.

Never: change gom_build defaults or LAYOUT numbers, use Higgsfield, add words the customer did not write, loop or cut
the song by hand (`gom_music_fit.py` exit 5 = video over 7:59.5 → ask the owner).

## Files (all in `W/webdesigner/slideshow/`)
`gom_build.py` v8 (`--theme`), `gom_titles.py`, `gom_music_fit.py` (`--theme`), `gom_order.py` (init/proof/render),
`gom_sample_cut.py` (short samples only, never for customers), `themes/themes.json` + `themes/<key>/style.json`,
`themes/<key>/bgs/` (00 = intro, `LAYOUT.json`), `theme_layout.py` + `theme_setup.py` (adding a future pack).
Checker: `W/webdesigner/workshop/gom-slideshow/verify_gom.py` v6. Versioned copies: `~/starnet/docs/litedesignz/gom-tools/`.
The background JPGs and `bgs/SOURCES.json` (Drive ids) are the paid product: never commit, share or upload them.

## Adding a new pack later
Download its 59 backgrounds into `themes/<key>/src/` (+ `SOURCES.src.json`), run `python3 -I theme_setup.py <key>`,
check `themes/<key>/layout-sheet.jpg` by eye (fix `LAYOUT.json`, set `checked_by_eye`), add `themes/<key>/style.json`
(ink ≥ 7:1 on its glow, script ≥ 3.3:1) and a `themes.json` row, then make a sample and get the owner's yes.

## Status (2026-12-22)
Six 1080p samples made and checked (verify PASS each): `Download/litedesignz-video-samples/themes/`. The listing update for
4634585355 (Theme dropdown + new photos + instruction PDF) is PREPARED in
`W/webdesigner/outbox/litedesignz/custom-video-themes-20261222/listing/` and goes live only on the owner's yes (APPLY.md).

