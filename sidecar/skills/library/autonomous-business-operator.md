---
name: Autonomous Business Operator
slug: autonomous-business-operator
description: Run one complete business-development cycle with the crew — research, choose, create, check, list — and stop at the owner's approval line with a checked packet.
category: Business
requires: [cabinet, workbench]
license: MIT
version: 1.0.0
default: false
---

Use this when the Commander says something like "find our next profitable product and run the business workflow". The cycle is run by a program that holds the plan, the state and the quality gates; the crew does the judgement. Do not try to hold the nine stages in your head or improvise the order — start the program, watch it, and report what it says.

## Start, watch, resume
1. **Start:** `python3 -I ~/starnet/scripts/business_operator.py cycle --business litedesignz` (shell). Each business has a profile at `~/starnet/businesses/<business>/profile.json`: brand, inventory source, product templates, which agent does which stage, and the publish policy.
2. **Watch:** the cycle writes `business/<business>/cycles/<id>/STATUS.md` in NIGHT4CHRIST's workspace — one line per stage, with attempts and findings. `business_operator.py status --business litedesignz` prints the newest one.
3. **Resume after any interruption:** `business_operator.py resume --business litedesignz --cycle <id>` — finished stages are kept, the cycle continues at the first unfinished one. `business_operator.py auto --business litedesignz` does this by itself: it resumes an interrupted or blocked cycle, and starts a new one only when there is none (this is what the weekly schedule runs).

## Product lines, batches, the owner's approval
- Two templates today: `printable-signs` (5-8 garden signs in 4 sizes) and `advice-cards` (2-4 fill-in card designs in 5x7, 4x6 and
  US Letter two-per-page + a matching 8x10 table sign). `cycle --type advice-cards` makes this cycle propose only that line.
- `auto --count N` makes up to N products in one run, each a different pick; it stops early when a cycle needs a person.
- Approval is ONE command the owner runs: `business_operator.py approve --business litedesignz --cycle <id> --i-approve
  [--price X] [--publish]` (draft → verify → optional publish → read-back → outcome recorded). Never run it yourself, and never
  type `--i-approve` for anyone: it exists so the owner's decision stays the owner's.

## Flowers: never the same flowers across listings (owner's standing rule, 2026-12-22)
- Every product wears its own flower LOOK (main flowers + supporting flowers + palette), defined in the business profile
  (`brand.looks`) and tracked per live listing in `business/<business>/looks-registry.json`. The program picks the look at the
  concept stage: a matching pair of ONE occasion (signs + advice cards) shares its partner's look; anything else gets a look no
  listing or unfinished cycle uses. When every look is taken the cycle stops for a person ("LOOK (new flowers needed…)"):
  new floral art costs Higgsfield credits, so only the owner can say yes.
- STORYWRITER and COPYWRITER are told the product's flowers; captions, alt text and descriptions name only those.
- The flower library (`litedesignz/FLOWERS.md` in each agent's folder; DESIGNER's style `litedesignz-flower-library`) lists
  what every live listing already uses, untaken looks, and real flowers by colour (light first), season, occasion, meaning,
  how they photograph and what image models get wrong. Read it before proposing a new look.

## What the crew does in a cycle
- **inventory** (program): reads every listing in the shop; nothing the shop already sells can be proposed (occasion x product type).
- **research — SCOUT:** real Etsy search data plus the business memory → 2-6 new candidates, each with quoted evidence and a price band.
- **strategy — HARVEST:** picks one, recommends a price inside the template's band (a recommendation, never a price decision).
- **concept — STORYWRITER:** writes the product spec (the wording IS the product) in the business's house style.
- **create** (program): the template builder renders the print files and listing images from the spec.
- **design_review — DESIGNER:** looks at every page; a buyer-visible problem sends the spec back with exact fixes.
- **qc — program + QC_EDITOR:** PDF integrity and exact print sizes, file limits, spelling against a word list, then a visual and claims review; blockers go back to the stage that owns them.
- **listing — COPYWRITER + program:** title, description, 13 tags; checked against the house rules, the truthful AI note and a read-only duplicate-title check.
- **decision** (program): writes APPROVAL-PACKET.json and stops. **learn** (program): records the cycle in the business memory that the next SCOUT and HARVEST read first.

## Rules
- **The owner holds business authority.** No spending, no Etsy draft or listing change, no publishing, no price decision without the owner's explicit yes. The cycle ends at `awaiting_owner_approval`; the packet lists the exact commands the owner approves.
- **A failed gate is not an error to hide.** It goes back to the agent that owns it with the exact findings; after the retry limit the cycle stops with `needs_person` and says why.
- **Report the program's words.** When asked how the cycle went, quote STATUS.md and the gate files — never summarise a stage as passed that the program did not mark done.
- **Performance:** `business_operator.py performance` snapshots live views and favourites into the business memory (ranked as views per day by product type and occasion); sales totals per listing (orders, units, revenue — never buyer data) are added once the owner's Etsy login grants transactions_r (the next `etsy_draft.py login` asks for it).
- **Report:** `business_operator.py digest` writes one screen for the owner (every cycle, what needs them, shop attention). After the owner publishes a cycle's product, `record-outcome --cycle <id> --listing <id>` links it, so the next cycles learn from its views.
- **Corrections:** `resume --cycle <id> --from <stage> --feedback "text"` hands a person's correction to that stage. Only one cycle per business runs at a time; a cycle started while the station is down stops as `blocked` and burns no retries.
