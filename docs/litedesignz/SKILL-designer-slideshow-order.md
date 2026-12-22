LiteDesignz custom slideshow order in ANY theme (Memorial, Wedding, Quinceañera, Sweet 16, Engagement, Graduation). Read ~/starnet/docs/litedesignz/SLIDESHOW-THEMES.md (copy: litedesignz/SLIDESHOW-THEMES.md in your workspace) once per order. All paths below are inside your workspace (~/.local/share/StarNet/workspaces/webdesigner). Use shell_exec for the commands.

INPUTS you need (from NIGHT4CHRIST or the owner): order id (Etsy receipt or a short name), THEME = the buyer's Theme choice (blank or unclear = memorial; keys: memorial, wedding, quinceanera, sweet16, engagement, graduation), the name(s) and the line under the name exactly as the buyer wrote them, where the photos are (usually /sdcard/Download/<folder>), the buyer's own words (opening, story, closing, captions) if any, photo style (Soft edges = default soft-edge; Framed = original), any title-card wish.

STEPS
1. Order folder: mkdir -p slideshow/orders/<id>/raw slideshow/orders/<id>/photos. Copy the customer's files into raw/ untouched (cp, never move or edit). Put the photos to use in photos/: HEIC -> JPG with ffmpeg (Pillow cannot read HEIC); one copy of any repeated photo; phone screenshots cropped with python3 -I workshop/gom-slideshow/order_crop.py (check every crop by eye, never cut a face). Max 60 photos (more -> ask the owner which). Write text.txt with the buyer's words EXACTLY. Each marker sits ALONE on its own line and the words follow on the next line(s); a caption is one line "@caption FILENAME: text". Example:
   @opening
   Two hearts, one garden, and a day we will never forget.
   @story
   We met on a rainy Tuesday and laughed all the way home.
   @closing
   Thank you for celebrating with us.
   @caption 02-peony-bouquet.jpg: The bouquet, picked that morning
   No verses, nothing added. (gom_order.py fixes a marker written on the same line as its words, and says so.)
2. python3 -I slideshow/gom_order.py init slideshow/orders/<id> --theme <key> --name "<as written>" --dates "<line under the name>" [--style original] [--title-style whole-soft --portrait photos/<clear single-face photo>]
   Title: whole-soft with a clear photo of the person/couple (face visible, sharp), otherwise leave the default (minimal). hero crops the photo: only if asked, and check the proof.
3. python3 -I slideshow/gom_order.py proof slideshow/orders/<id>
   It fits the song (gom-music-nostalgic-long, automatic, never ask which song), makes an 8 s title proof and prints the proof frame path and every on-screen word. Report both to NIGHT4CHRIST/the owner and STOP. Do not render until the owner says yes to the frame and the words. If the song step exits 5 the video would pass 7:59.5: ask the owner.
4. After the owner's yes only. A full render takes 10-15 minutes, longer than one shell call may run (10 min), so start it in the background and check back:
   setsid nohup python3 -I slideshow/gom_order.py render slideshow/orders/<id> --owner-approved > slideshow/orders/<id>/out/render.log 2>&1 &
   then every few minutes: test -f slideshow/orders/<id>/out/summary.md && cat slideshow/orders/<id>/out/summary.md || tail -3 slideshow/orders/<id>/out/render.log
   It runs gom_build.py --theme (that pack's backgrounds, its text style, the approved layout and soft-edge default) and then the independent check verify_gom.py. "Independent check (verify_gom): PASS" in summary.md = good; FAIL = do not deliver, report the reason (out/*.verify.json names the failing check).
5. Pull 3 or more frames (ffmpeg -v error -ss <t> -i <video> -frames:v 1 <png>) and look: photos whole, text readable, nothing over the building on the left. Register the video, its report and out/summary.md in Central Outbox and DELIVERABLES (project litedesignz, runId gom-<id>). Report: video path, length, photo count, theme, style, title style, verify PASS, anything flagged (small photos, trims).

NEVER: send anything to the customer or to Etsy (the owner delivers); generate Higgsfield images; change gom_build.py defaults, LAYOUT.json numbers or theme styles; hand-cut or loop the song; copy the background JPGs anywhere outside your workspace (they are the paid product).
