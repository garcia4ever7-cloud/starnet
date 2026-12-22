# LiteDesignz flower library and the "never the same flowers" rule (2026-12-22)

Read this before making ANY product, listing photo, background pack or scene. It is the shop's memory of which flowers are
already taken, and a working library of real flowers (light colours first) with season, colour, occasion, meaning, how each
one photographs, and what an image model typically gets wrong about it.

## 1. The standing rule (owner, 2026-12-22)

- **Every listing and every product uses different flowers. Never the same flowers across listings.**
- A **look** = its main (hero) flowers + its supporting flowers + its colour palette. No two listings share a main flower.
- The only exception is a **matching set of ONE occasion** sold as a pair (e.g. Retirement signs + Retirement advice cards,
  Graduation signs + Graduation advice cards): the pair shares one look on purpose, so buyers see they belong together.
- Before choosing flowers: read the register (section 2), pick mains that appear in NO other listing's mains, and record the
  new look there (and in `businesses/litedesignz/profile.json` → `brand.looks`) the day it is made.
- Real flowers only: real species, real colours, real growth habits. Nothing that reads as AI (see section 6).
- The shop leans LIGHT: ivory, white, blush, peach, butter, lilac and sky blue carry every look; one deeper accent at most.

## 2. Register — what is already taken (checked against the live shop 2026-12-22)

| Look id | Listings | Main flowers (taken) | Supporting | Palette |
|---|---|---|---|---|
| `garden-blush-roses` | 4645616402 Graduation signs; graduation advice cards cycle 20261222-024522 (pair) | blush/peach David Austin-style garden roses, ivory ranunculus, pale pink sweet peas | champagne spray roses, white stock, jasmine vine, silver-dollar and seeded eucalyptus, dusty miller, maidenhair fern | cream paper, caramel pill, cocoa script |
| `pastel-meadow` | 4646150293 Retirement signs + 4646152787 Retirement advice cards (pair) | sky-blue delphinium, coral/peach dahlias (incl. pompon), white chamomile, lilac stock, pink/peach carnations, pink gerbera | white tulips, lavender scabiosa, blue oxypetalum (tweedia), white cosmos, yellow craspedia, olive, grasses | soft white paper, dusty-blue pill, slate script |
| `bougainvillea-talavera` | 4646142668 Quinceañera signs | fuchsia/magenta bougainvillea, cream & blush alstroemeria | white astilbe, creamy plumeria, cobalt-and-white Talavera pot | pale blush paper, cobalt pill, berry script |
| slideshow packs (scenery, not a product look) | 4645407149 Engagement, 4645449197 Graduation, 4640181405 Sweet 16, 4640166209 Quinceañera, 4639672419 Wedding, 4635920575 Memorial, 4634585355 Custom slideshow video (6 themes since 12-22: each theme shows its own pack's scenery) | garden roses, peonies, white & blue hydrangeas, wisteria, lavender; Sweet 16 hero = pink peonies; Quinceañera = pink bougainvillea courtyards | seasonal garden scenery from `scripts/litedesignz_prompts.py` (≈35 species: tulips, lilacs, magnolia, cherry blossom, delphinium, foxglove, cosmos, dahlia, clematis, chrysanthemum, aster, hellebore, camellia, amaryllis, snowdrops …) | golden-hour cottage gardens |

Rules of thumb from the register: roses, ranunculus, sweet peas and eucalyptus are now the Graduation signature; peonies are
the Sweet 16 signature; bougainvillea belongs to Quinceañera. Do not build a NEW product look on any of those.

## 3. Ready, untaken looks for future products (mains do not collide with section 2)

| Look idea | Mains | Supporting | Light palette | Fits |
|---|---|---|---|---|
| Spring Bulb Garden | white & butter tulips, white narcissus (paperwhite / 'Thalia'), pale blue muscari | white hyacinth, fritillaria meleagris (white form), spring grass | ivory, butter, sky | Easter, baby shower, spring birthday, baptism |
| Lisianthus & Lily of the Valley | white & champagne lisianthus, lily of the valley | white freesia, spirea, bleeding-heart 'Alba' | white, ivory, sage | baptism, first communion, christening, elegant bridal |
| Hellebore Winter | hellebores (white/blush 'Ivory Prince'), white anemones (green-eyed, not black) | paperwhites, snowberry, silver brunia | ivory, celadon, silver | winter wedding, memorial, Christmas, anniversary |
| Orchid & Calla | white phalaenopsis orchids, white/blush calla lilies | bear grass loops, glossy tropical leaves, white anthurium | white, blush, fresh green | modern bridal shower, engagement, milestone birthday |
| Cherry & Plum Blossom | cherry blossom branches, plum blossom | white quince (chaenomeles 'Nivalis'), almond blossom | blush, white, bark brown | spring wedding, Lunar New Year, graduation (Japan) |
| Magnolia & Camellia | white magnolia, blush camellia | gardenia, glossy camellia leaves | ivory, blush, deep green | southern wedding, Mother's Day, anniversary |
| Cosmos & Zinnia Cottage | pale pink & white cosmos, peach & cream zinnias | white Queen Anne's lace, ammi, nigella | blush, peach, ivory | summer birthday, picnic, kids' parties |
| Pale Blue Meadow | cornflower (pale blue), forget-me-nots, blue nigella | white feverfew, borage, love-in-a-mist pods | sky, ivory | baby boy shower, memorial (gentle), sailor themes |
| Citrus & Mimosa | butter freesia, lemon mimosa (acacia), white stephanotis | waxflower, lemon leaves (salal) | butter, ivory, sage | summer shower, retirement 2, brunch |
| Lilac & Sweet William | lilac (white & pale mauve), white sweet william | white clematis, lamb's ear | mauve, ivory | Mother's Day, 50th birthday, memorial (soft) |
| Protea Pastel | blush king protea, pink pincushion protea (leucospermum) | silver brunia, soft grasses | blush, peach, silver | modern bohemian wedding, 30th/40th birthday |
| Gardenia & Stephanotis | gardenias, stephanotis | myrtle, orange blossom | ivory, green | classic bridal, vow renewal, anniversary |
| Wildflower Meadow (white) | white ox-eye daisies, Queen Anne's lace, white yarrow | grasses, clover, buttercup accents | white, green, butter | farm wedding, picnic shower, retirement (outdoors) |
| Poppy & Anemone Blush | Iceland poppies (peach, cream), blush anemones | poppy pods, vetch tendrils | peach, cream | spring bridal shower, Mother's Day |

Before using one: check section 2 again (a look becomes taken the day a product uses it) and avoid any main that a pack hero uses.

## 4. Flower library — light colours first

Season = peak in the US (Northern Hemisphere) garden/local market; most commercial stems are grown year-round in Colombia,
Ecuador, Kenya and the Netherlands, so season mostly sets the MOOD of a design, not whether a buyer could find the flower.
Role: F = focal (big face), S = secondary, L = line/spike, Fi = filler, G = greenery, V = vine/trailing.

### 4a. White / ivory / cream
| Flower | Season | Role | Occasions | Meaning | How it photographs | AI tells to check |
|---|---|---|---|---|---|---|
| Garden rose (white, 'Patience', 'Tibet') | late spring–fall | F | wedding, memorial | purity, love | cupped many-petal rosette; whites clip easily — expose for petals | petals fused into a whirl; no stamen visible in cupped form is correct |
| Peony (white 'Duchesse de Nemours') | May–June | F | wedding, shower | prosperity, romance | huge ruffled bowl, golden centre on semi-doubles | petal edges too symmetric; leaves wrong (should be deeply lobed) |
| Ranunculus (white) | Feb–May | F | wedding, spring | radiant charm | tight paper-thin spiral layers, green eye | spiral too perfect; missing green centre |
| Lisianthus (white/champagne) | summer (year-round) | S | baptism, wedding | appreciation | rose-like ruffled cups + slim buds; looks silky | buds missing; flowers all open at once |
| Anemone (white, green or blue eye) | Oct–May | F | winter wedding | anticipation | flat cup, dark contrasting centre — strong graphic accent | wrong centre (should be a ring of stamens round a knob) |
| Calla lily (white) | spring–summer | L/F | modern wedding, Mexican art (Rivera) | magnificence | sculptural spathe with yellow spadix; elegant line | spathe too stiff/plastic; spadix missing |
| Phalaenopsis orchid | year-round | F | modern, tropical | refinement | flat moth flowers on arching spray | 6 petals instead of 3 petals + 3 sepals with lip; lip shape wrong |
| Gardenia | May–July | F | bridal, southern | secret love | creamy waxy petals that bruise brown | too glossy plastic; leaves should be dark glossy oval |
| Stephanotis | spring–summer | Fi | bridal | marital happiness | small waxy star trumpets | 4 or 6 lobes (should be 5) |
| Lily of the valley | April–May | Fi/L | baptism, bridal | return of happiness | tiny nodding bells on one side of the stem | bells on both sides; upright bells |
| Paperwhite narcissus | Nov–Mar | S | winter, Christmas | rebirth | clusters of small white stars, pale cup | 5 or 7 petals (6 tepals) |
| Tulip (white 'Maureen', parrot white) | Feb–May | S/F | spring, Easter | perfect love | smooth cups that open and bend — move naturally | 6 tepals rule; leaves should be broad strap-like |
| Freesia (white) | winter–spring | S | shower, bridal | trust | one-sided arching flower spike, buds at the tip | buds at the wrong end |
| Sweet pea (white) | spring | Fi/V | spring wedding | blissful pleasure | ruffled translucent wings, curling tendrils | tendrils missing; flowers rose-like |
| Stock (white) | spring | L | wedding, shower | lasting beauty | dense clove-scented spike, frilly | spike too even/tubular |
| Snapdragon (white) | spring–summer | L | spring, kids | graciousness | dragon-mouth florets up a spike | florets facing all ways evenly |
| Astilbe (white) | summer | Fi/L | wedding, quince | patience | feathery plumes — soft, adds air | plumes look like smoke/blur |
| Gypsophila (baby's breath) | year-round | Fi | baby, bridal | everlasting love | cloud of tiny dots — beautiful against dark, invisible on cream | over-dense white blob |
| Waxflower | winter–spring | Fi | modern | lasting love | tiny waxy 5-petal stars on needle foliage | needle leaves missing |
| Queen Anne's lace / ammi | summer | Fi | meadow, farm | sanctuary | flat lace umbels | umbels too dense |
| Ox-eye daisy / chamomile (matricaria) | summer | Fi/S | picnic, retirement | innocence, energy in adversity | white rays + yellow dome; cheerful | ray count chaotic; doubled centres |
| Cosmos (white 'Purity') | summer–fall | S | cottage | harmony | 8 flat rays, airy stems | wrong ray count; leaves should be feathery |
| Hellebore (ivory) | Dec–Apr | S | winter, memorial | serenity | nodding saucers with stamen crown | flower facing up (they nod) |
| Magnolia (white) | Mar–Apr | F | southern, spring | dignity | big waxy goblets on bare branches | leaves present with spring blooms (usually bare) |
| Orange blossom (azahar) | spring | Fi | Spanish/Mexican bridal | eternal love | small white waxy 5-petal stars, glossy leaves | fruit and blossom mixed wrong |
| Plumeria / frangipani (cream) | summer | S | tropical, quince, luau | new beginnings | 5 overlapping waxy petals with yellow heart, spiral | 4 or 6 petals; petals not overlapping |
| Tuberose (nardo) | summer–fall | L | Mexican celebrations, bridal | pleasure | waxy white tubular florets up a stem | florets too rose-like |
| Hydrangea (white) | summer | F (mass) | wedding, memorial | gratitude | big mophead of 4-petal florets — reads as one mass | florets with 5 petals; no individual florets visible |
| Spirea / bridal wreath | spring | V/Fi | spring wedding | victory | arching wands of tiny white clusters | wands too stiff |

### 4b. Blush / pale pink
| Flower | Season | Role | Occasions | Meaning | How it photographs | AI tells |
|---|---|---|---|---|---|---|
| Garden rose (blush 'Keira', 'Miranda') | late spring–fall | F | wedding (TAKEN: graduation look) | admiration | dense rosettes | — |
| Peony (blush 'Sarah Bernhardt') | May–June | F | (TAKEN: Sweet 16 pack hero) | romance | — | — |
| Carnation (pale pink, peach) | year-round | S/F | retirement (TAKEN: pastel-meadow), Mother's Day | gratitude, a mother's love | frilly serrated ruffles — texture reads well small | edges smooth instead of serrated; grassy blue-green leaves |
| Gerbera (soft pink) | year-round | F | birthday, retirement (TAKEN) | cheerfulness | flat bold daisy — very graphic, can look plastic | double rows too perfect; hairy stem missing |
| Lisianthus (blush) | summer | S | shower | gratitude | silky cups | — |
| Sweet pea (blush) | spring | Fi | (TAKEN: graduation) | — | — | — |
| Cherry blossom | Mar–Apr | V/Fi | spring, Japan | transience | 5 notched petals in clusters on dark branches | petals without the notch |
| Camellia (blush) | Dec–Mar | F | winter, Mother's Day | longing | flat layered formal rosettes, glossy leaves | too rose-like |
| Astilbe (pink) | summer | Fi/L | cottage | patience | soft plumes | — |
| Scabiosa (blush) | summer | S | (TAKEN supporting: pastel-meadow) | — | — | — |
| Cosmos (pale pink) | summer–fall | S | cottage, picnic | order and beauty | airy, translucent | — |
| Dahlia (blush 'Café au Lait') | Aug–Oct | F | fall wedding | dignity | huge, layered, geometric | geometry too perfect, petals plastic |
| Protea (blush king) | year-round | F | modern | courage, change | bold bracts, fuzzy centre | centre too smooth |
| Anemone (blush) | winter–spring | F | spring shower | anticipation | — | — |
| Bleeding heart | spring | V | spring, memorial | compassion | heart lockets dangling in a row | hearts facing up |
| Lilac (pale mauve) | Apr–May | L/F | Mother's Day | first love | dense cone of 4-petal florets | florets with 5 petals |
| Hollyhock (blush) | summer | L | cottage | ambition | tall spires of open saucers | — |
| Foxglove (pale pink) | late spring | L | cottage, (pack scenery) | — | spotted bells on one side | spots missing; bells on all sides |
| Alstroemeria (blush) | year-round | S | (TAKEN: quinceañera) | friendship | speckled lily-like trumpets | 6 tepals with fine dark flecks on inner 2 |
| Bougainvillea (pale pink) | summer | V | (TAKEN: quinceañera) | passion | papery bracts around tiny white flowers | bracts as normal petals; white true flower missing |

### 4c. Peach / apricot / coral
| Flower | Season | Role | Occasions | Meaning | How it photographs | AI tells |
|---|---|---|---|---|---|---|
| Garden rose (peach 'Juliet') | late spring–fall | F | (TAKEN: graduation) | — | — | — |
| Ranunculus (peach, coral) | Feb–May | F | (TAKEN: graduation) | — | — | — |
| Dahlia (coral, apricot, pompon) | Aug–Oct | F | (TAKEN: pastel-meadow) | — | — | — |
| Iceland poppy (peach/cream) | Feb–May | F | spring, Mother's Day | imagination | crinkled tissue petals, hairy bent stems | petals too smooth; stems straight |
| Zinnia (peach 'Queen Lime Blush') | summer–fall | S | cottage, kids | lasting friendship | layered domes | — |
| Tulip (apricot 'Apricot Beauty') | spring | S | Easter | — | — | — |
| Snapdragon (peach) | spring–summer | L | spring | — | — | — |
| Lisianthus (apricot) | summer | S | — | — | — | — |
| Carnation (peach) | year-round | S | (TAKEN supporting: pastel-meadow) | — | — | — |
| Spray rose (apricot) | year-round | Fi | (TAKEN: graduation) | — | — | — |
| Geum, nasturtium (pale apricot) | summer | Fi | garden party | — | small, delicate | — |
| Chrysanthemum (peach spider/disbud) | fall | F | fall, (avoid white for celebrations: funeral meaning in many cultures) | — | — | — |

### 4d. Butter / pale yellow
| Flower | Season | Role | Occasions | Meaning | How it photographs | AI tells |
|---|---|---|---|---|---|---|
| Craspedia (billy balls) | summer | Fi | modern, retirement (TAKEN supporting) | good health | perfect yellow spheres — tiny graphic dots | — |
| Freesia (butter) | winter–spring | S | shower | friendship | — | — |
| Mimosa / acacia | Jan–Mar | Fi | spring, Women's Day | sensitivity | fluffy pom-pom clusters | — |
| Narcissus / daffodil (pale 'Thalia', 'Ice Follies') | Feb–Apr | S | Easter, spring | rebirth | trumpet + 6 tepals | cup missing; wrong tepal count |
| Yarrow (butter) | summer | Fi | meadow | healing | flat plates of tiny flowers | — |
| Tulip (butter) | spring | S | Easter | cheerful thoughts | — | — |
| Ranunculus (butter) | spring | F | (avoid: graduation's ranunculus family) | — | — | — |
| Solidago (goldenrod) | late summer | Fi | fall | encouragement | feathery yellow plumes | — |
| Yellow carnation | — | — | AVOID for celebrations (traditional "disappointment") | — | — | — |

### 4e. Lilac / lavender / mauve (light)
| Flower | Season | Role | Occasions | Meaning | How it photographs | AI tells |
|---|---|---|---|---|---|---|
| Stock (lilac) | spring | L | (TAKEN: pastel-meadow) | — | — | — |
| Scabiosa (lavender) | summer | S | (TAKEN supporting: pastel-meadow) | — | pincushion centre + frilled rim | centre must stay a domed pincushion |
| Lilac | Apr–May | L/F | Mother's Day, memorial | first love | — | — |
| Lavender | summer | L/Fi | Provençal, memorial (pack scenery) | devotion | slim purple spikes — reads as texture | spikes too fat |
| Clematis (pale mauve) | late spring–summer | V | cottage | mental beauty | flat 4–6 sepals on vines | — |
| Sweet pea (lavender) | spring | Fi | (graduation family) | — | — | — |
| Lisianthus (lavender) | summer | S | — | — | — | — |
| Wisteria | Apr–May | V | (TAKEN: pack scenery) | — | — | — |
| Hyacinth (lilac, white) | Feb–Apr | L | Easter | sincerity | dense starry spike | — |
| Statice / limonium (lavender) | year-round | Fi | dried, rustic | remembrance | papery clusters — keeps colour | — |
| Aster (pale lavender) | late summer–fall | Fi | fall, (pack scenery) | patience | small daisies | — |
| Allium (lavender globe) | late spring | L/F | modern | unity | perfect spheres of stars | — |

### 4f. Blue (pale)
| Flower | Season | Role | Occasions | Meaning | How it photographs | AI tells |
|---|---|---|---|---|---|---|
| Delphinium / larkspur (sky blue) | summer | L | (TAKEN: pastel-meadow) | open heart | tall spurs; blues shift purple on camera — check colour | spurs missing; florets too rose-like |
| Oxypetalum / tweedia | spring–summer | Fi | (TAKEN supporting: pastel-meadow) | belief | 5-pointed pale-blue stars with a darker eye | stars with 6 points |
| Hydrangea (pale blue) | summer | F | (TAKEN: pack scenery) | — | — | — |
| Muscari (grape hyacinth) | Mar–Apr | Fi/L | spring, baby boy | power | tiny blue bead spikes | — |
| Forget-me-not | spring | Fi | memorial, baby | true love, remembrance | tiny 5-petal sky stars with yellow eye | — |
| Cornflower (pale blue) | summer | Fi | meadow, baby boy | hope | frilly blue heads | — |
| Nigella (love-in-a-mist) | summer | Fi | cottage | perplexity | lacy bracts + horned pods (pods photograph beautifully) | — |
| Blue thistle (eryngium) | summer | Fi | rustic | independence | spiky silver-blue | — |
| Agapanthus | summer | F | modern | love letters | globe of blue trumpets | — |
| Anemone (blue 'Mona Lisa') | winter–spring | F | — | — | — | — |

### 4g. Greenery (choose per look; eucalyptus is TAKEN by graduation)
olive branches (silvery, Mediterranean), italian ruscus (glossy, trailing), smilax (garland vine), pittosporum (variegated,
compact), salal / lemon leaf (broad), maidenhair fern (TAKEN: graduation), asparagus fern (feathery), lamb's ear (velvet
silver), dusty miller (TAKEN: graduation), bay laurel, myrtle, jasmine vine (TAKEN: graduation), ivy (pack scenery),
grasses (bunny tail, pennisetum), bear grass (loops), magnolia leaves (bronze backs), monstera/palm (tropical only),
silver brunia (balls), clematis vine, scented geranium, mint and herbs (garden-party looks).

### 4h. Deeper accents (use ONE at most in a light look)
fuchsia bougainvillea (taken), magenta dahlia, burgundy scabiosa, chocolate cosmos, plum calla, wine ranunculus,
navy cornflower, cobalt (Talavera ceramics), coral protea, marsala garden rose, deep teal eryngium.

## 5. Occasion guide (light-first; pick a look whose mains are untaken)

- **Wedding / bridal shower / engagement**: whites + blush; orange blossom (Spanish/Mexican bridal), gardenia, stephanotis,
  lily of the valley, lisianthus, orchids, callas, anemones, sweet peas (taken). Avoid yellow carnations (disappointment).
- **Baby shower**: girl — blush cosmos, pale pink snapdragons, astilbe, bleeding heart; boy — cornflower, forget-me-not,
  muscari, nigella; neutral — white wildflowers, butter freesia, mimosa, chamomile (taken by retirement mains).
- **Baptism / first communion / christening**: white lily of the valley, lisianthus, stephanotis, white tulips, spirea,
  gypsophila; doves and crosses stay out of the flower art.
- **Graduation**: school colours are NOT the art; light florals of the season (taken: garden roses, ranunculus, sweet peas).
- **Retirement**: relaxed garden/meadow, "next chapter" freshness (taken: pastel-meadow).
- **Birthdays**: by month flowers — Jan carnation/snowdrop, Feb violet/primrose, Mar daffodil, Apr daisy/sweet pea, May lily
  of the valley/hawthorn, Jun rose/honeysuckle, Jul larkspur/water lily, Aug gladiolus/poppy, Sep aster/morning glory,
  Oct marigold/cosmos, Nov chrysanthemum, Dec narcissus/holly. Milestones: blush protea (30/40), white lilac (50).
- **Anniversary**: by tradition — 1st carnation, 2nd lily of the valley, 3rd sunflower, 4th hydrangea, 5th daisy, 6th calla,
  7th freesia, 8th lilac, 9th bird of paradise, 10th daffodil, 25th iris, 50th yellow rose/violet.
- **Quinceañera / Sweet 16**: quince — bougainvillea look taken; next: orange blossom + tuberose + plumeria (white Mexican
  celebration flowers) with Talavera or papel-picado accents; Sweet 16 pack = pink peonies (taken).
- **Memorial / funeral**: white and soft: lilies (stargazer-free white oriental), white hellebore, forget-me-not, white
  hydrangea (pack), lily of the valley, white roses (graduation family — avoid as mains). White chrysanthemum = funeral in
  much of Europe/Asia, so keep it for memorial only. Marigold (cempasúchil) belongs to Día de los Muertos — never in
  celebration products.
- **Holidays**: Easter — tulips, narcissus, hyacinth, muscari; Mother's Day — carnations (taken), peonies (taken), lilac,
  sweet William, gardenia; Christmas/winter — paperwhites, amaryllis (white), hellebores, white anemones, ilex berries
  (red = one accent), pine; Lunar New Year — plum blossom, peony (taken), orchid, kumquat; fall — dahlias (taken), zinnias,
  chrysanthemum (non-white), asters, wheat, rose hips.

## 6. Making flowers that look real (generation and checking)

- **Name species precisely** ("white 'Thalia' narcissus", "blush 'Café au Lait' dahlia") and give their habit ("nodding
  hellebores", "one-sided freesia spikes", "arching bougainvillea with papery bracts").
- **Mix bloom stages**: buds, half-open, open — an arrangement of identical fully open heads reads as AI.
- **Check at 100 % zoom before using any art**: petal counts (lily/tulip/narcissus 6, plumeria 5, stephanotis 5, phalaenopsis
  3+3+lip, hydrangea florets 4), centres (anemone stamen ring, scabiosa pincushion, daisy domes), leaves on the right plant,
  stems that connect, no melted petals, no repeated (cloned) flower heads, no fantasy hybrids.
- **Light flowers on a cream page**: white and ivory blooms vanish on cream — give them a soft shadow and keep green and one
  mid-tone (blush, peach, sky) near every white cluster; check the text panel never sits on flowers.
- **Blues drift**: delphinium, tweedia and cornflower often render purple; ask for "true pale sky blue" and check.
- **References**: use the owner's reference photos only for flower kinds, colours and mix; crop people, names, app screens and
  florist stickers out first, and never copy a photographed bouquet's arrangement.
- **Text-safe rule stays**: lettering is never drawn by an image model; real files are composited (scripts/litedesignz_scene_composite.py).

## 7. How the station uses this file

- `businesses/litedesignz/profile.json` → `brand.looks`: each look's art layers, colours and flowers; the operator picks a
  look per product and refuses a look another listing already uses (pairs of one occasion excepted). A product with no free
  look stops for the owner ("a new flower look needs Higgsfield credits").
- Copies: DESIGNER's style library (`W/webdesigner/styles/litedesignz-flower-library.md`), TEAM-SYNC.md house rules (synced to
  every agent), the Claude Code `etsy-rules` skill (`flowers.md`), the `autonomous-business-operator` library skill.
