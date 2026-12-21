name: litedesignz-wedding-stationery (display name: LiteDesignz Wedding Stationery)
status: active (2026-12-21: the look of the live wedding pack 4639672419 and the live Graduation Party Sign Bundle 4645616402)
look: premium wedding-stationery typography over photoreal blush and peach garden roses — cream ground, cocoa script, fine caramel accents, generous space.
subjects: printable signs, invitations, programs, thank-you cards, shop logo and banner, listing images, any product where WORDS are the product
palette: warm ivory #FBF6EF ground · cocoa #4A3A31 headline script · taupe #605046 tracked capitals · caramel #B98F62 rules/rings · deep caramel #8B633E under WHITE text (pills: 4.9:1) · champagne #E2D0B4 hairlines · blush/peach/ivory flowers from the art layers
light and texture: soft daylight in the flower art; flat clean paper otherwise (a faint grain is fine); soft card shadows, never hard drop shadows
lettering: IN the design, typeset by code, never drawn by AI. Great Vibes (script headline, cocoa) · Playfair Display (serif, italic for warm sub-lines) · Montserrat 500 tracked capitals (labels). All OFL, installed at ~/.local/share/fonts/litedesignz/. Text sits on a cream panel or open cream ground; no text over flowers.
never: gold-foil yellow or white text on light caramel (fails contrast); text touching flowers or another text block; text clipped by the edge or the round avatar crop; Cormorant/generic serif in place of the brand fonts; AI-drawn lettering; stock clip-art; claiming "no AI" when the flower art came from Higgsfield
flowers: reuse the owner's 8K transparent layers (already paid) in workshop/hf-litedesignz-grad-signs-v2/art-{0-top-garland,1-bottom-bouquet,2-diagonal-corners}.png; new flower art = a Higgsfield quote + the owner's yes first
tools (run them, do not hand-draw):
  - signs/stationery: python3 -I ~/starnet/scripts/litedesignz_signs.py build SPEC.json --out DIR --style garden --art <3 art PNGs>  (spec = wording; panel fits the text; balanced line breaks; 4 print sizes; listing images)
  - logo/banner/icons: python3 -I ~/starnet/scripts/litedesignz_brandmarks.py build --out DIR  (3 icon options + 3360x840 banner + 500/1000 exports + 48 px proof)
  - every option is gated automatically (report.json): text inside the safe zone (circle for icons), no text collisions, text clear of flowers/decoration (<=2%), contrast >= 4.5:1. A FAIL is not shown to the owner — fix and rebuild.
proof: outbox/litedesignz/graduation-party-signs-2027-v2/ (live product) and outbox/litedesignz/brandmarks-v2/options-sheet.png
