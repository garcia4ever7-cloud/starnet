---
name: garden-of-memories-slideshow
description: Use when a LiteDesignz customer sends photos (and their own text) for a Garden of Memories memorial slideshow video, to build, check and deliver it in StarNet.
---
Tools (StarNet DESIGNER, workspace ~/.local/share/StarNet/workspaces/webdesigner): slideshow/bgs/00-56.jpg (00 = intro) + bgs/LAYOUT.json (each background's building edge), slideshow/gom_build.py (v5) PHOTOS_DIR OUT.mp4 [--music] [--name] [--dates] [--text FILE] [--style original|soft-edge], workshop/gom-slideshow/verify_gom.py (v5) VIDEO REPORT PHOTOS_DIR BGS_DIR OUT_JSON [TEXT_FILE] [--style original|soft-edge]. Read the script first.

LOCKED STANDARD (owner-approved 2026-12-08, order1 v5: "It came out perfect. I loved everything about it"): gom_build.py v5 + verify_gom.py v5 + bgs/LAYOUT.json, soft-edge style. Its defaults ARE the standard: a new order builds the approved way with no extra flags. Do not change the defaults, the layout numbers or LAYOUT.json without the owner's OK. Versioned copies: ~/starnet/docs/litedesignz/gom-tools/.

Photo style: soft-edge is the default (the approved look). The starter prompt may say "Style: original" or "Style: soft-edge"; pass it as --style to gom_build.py and to verify_gom.py. original = crisp cream frame + soft shadow; soft-edge = no frame, edges feathered into the garden (outer 6% of the photo's short side only, so faces are never faded). If the prompt names no style, build with the default (soft-edge) and say so in the report.

Photo size and place (v5, automatic): plain bars baked into a photo (black letterbox, screenshot borders, flat padding with a hard edge) are trimmed; real picture is never cut and every trim is in the report (trim_px). A photo shorter than 75% of the frame height grows, shape kept, never cropped, to 82% of the height or 46% of the width, whichever comes first; bigger photos stay as they are (so wide 4:3 landscapes keep about 64% height). Photos centre at 62% across, where the garden blurs out; if that would touch the building on the left (bgs/LAYOUT.json + 2% gap) the photo moves right only as far as needed and stays 2% inside the right edge. Text cards and the name card stay centred at 56.5%. If a new background is added, add its building edge to LAYOUT.json (fraction of width, read by eye).

Rules: max 60 photos (ask owner which if more); no duplicates; at least 5:00 (any count from 1 to 60 fits: photos hold up to 14 s each, and garden-only scenes fill the rest to reach 5:00); all 57 backgrounds are always used, each once (backgrounds photos don't use become garden-only scenes, spread evenly between the photos); only the customer's own text, copied exactly, no verses or added captions; nothing to Etsy, nothing spent; outputs go to DELIVERABLES and CENTRAL OUTBOX (.py to DELIVERABLES only).

Customer text slots: name (--name), dates (--dates), opening message, per-photo captions, closing message. Long customer text goes on garden scenes as timed cards (--text FILE: the story as plain text; optional marker lines @opening, @story, @closing, and "@caption FILENAME: text" for a one-line caption just under that photo). Cards split at sentence ends, about 3 lines / 40 words each, never mid-sentence; each shows max(6, characters/15 + 2) s on its own garden scene, never over a photo; same soft serif look and fades as the name card. Text cards take their time first; if there are more cards than spare backgrounds, photos share backgrounds and the video runs longer. An empty slot stays empty.

Steps:
1. Put photos, text.txt and song in slideshow/orders/<order-id>/ (photos in photos/, the customer's originals untouched in raw/).
2. Check count, duplicates, small photos (<1000px short side), rotation. Convert HEIC with ffmpeg (Pillow cannot read it). Same photo sent as HEIC + JPG + PNG, or a story repeating a post: keep one. Phone screenshots: crop off status bars, app buttons and black margins first (workshop/gom-slideshow/order_crop.py does most of it; check every crop by eye, never cut a face); the builder then trims any plain bars left. Text the poster put on a photo (stickers, "Say something…") stays; flag it.
3. Show the owner the text exactly and get a yes before rendering.
4. Music: customer's song or a royalty-free track from StarNet; ask if none chosen.
5. Render with the order's --style (~10 min for 60).
6. Verify length, each photo and background once, the style (verify_gom.py --style), the layout (layout_ok: size rule, shape kept, trims only plain bars, clear of every building, frame left of the photo is bare background), text letter for letter, no text on faces, clean audio fade. Pull 3+ frames and look: tall phone shots should fill most of the height.
7. Register video and report in DELIVERABLES and OUTBOX named for the order.
8. Report length, photo count, style (and "no style named, used soft-edge (standard)" when that applies), location and anything flagged.
