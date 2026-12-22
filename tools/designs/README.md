# Designs

Each design is `<name>.py` (with `META` and `render(facts)`) plus `<name>.css`. Pick one by setting `"design"` in a demo's `facts.json`.

| Design | Concept | Palette | Fonts |
|---|---|---|---|
| livery | **Full.** A warm room (plain wall on the photo's left), then the number sign-written across the page | plaster / navy / signal yellow | Barlow Condensed + Public Sans |
| jobsheet | **Full.** A job sheet with two phone numbers over a photo of the job | carbon blue / paper / stamp red | Familjen Grotesk + Source Sans 3 |
| counter | **Full.** A trade-counter board with dotted leaders over a workbench, plus a showroom band | merchant green / brass / galvanised | Archivo expanded + IBM Plex Sans |
| signpost | **Full.** Towns covered on a road sign in front of a van | route green / yellow / tarmac | Overpass + Atkinson Hyperlegible |
| glaze | **Full.** A glazed-tile wall running into a real bathroom, the number one digit per tile | oxblood / white tile / grout | Hepta Slab + Hanken Grotesk |
| fuseboard | **Full.** A consumer unit over a kitchen photo: breakers are numbered services, the red main switch makes the call | plaster / board white / switch red | Red Hat Display + Red Hat Text |
| eaves | **Full.** A photo of a real roof: tap the chimney, tiles, gutter or window (roofers) | lead blue / clay / chalk | Besley + Instrument Sans |
| inverter | **Full.** An inverter reading 0.0 kW over a solar roof (solar and electrical) | midday yellow / casing white / LCD green | Chivo + Chivo Mono |
| frontdoor | **Full.** A real front door you can try in five colours, and the accent follows (windows and doors) | stone / white / the door colour | Gabarito + Albert Sans |
| hearth | **Full.** One blue flame in the dark, then a warm, light house (heating, gas fires, underfloor) | night / flame blue / apricot / linen | Bricolage Grotesque + Figtree |
| swatch | **Full.** A living room whose wall changes colour when you tap a paint; the page follows (decorators) | the wall colour / dust-sheet white | Young Serif + Figtree |
| plan | **Full.** A floor plan: tap the room you want to change (builders, joiners) | tracing blue / red pencil | see `plan.py` |
| cores | **Full.** Tick the jobs you want and it writes the text message. `cable: false` hides the cable stripes for other trades (electricians, carpenters) | cable colours / chalk | see `cores.py` |
| stages | **Full.** One job told in full-screen photos that stack as you scroll, then a price table (builders, extensions, lofts, kitchens). Live example: `example-extension` | plaster pink / petrol | Literata + Instrument Sans |
| seasons | **Full.** Opens on frost, then a pinned photo fades from spring to autumn (gardeners, landscapers). Live example: `example-garden` | bottle green / lichen / foxglove | Bodoni Moda + Figtree |
| evening | **Full.** A winter evening told by the clock, from frost to firelight (stoves, sweeps, heating). Live example: `example-stoves` | frost / night / ember | Rokkitt + Asap |
| tendays | **Full.** The job on a tappable calendar, with what you'll be without each day (bathrooms, kitchens). Live example: `example-bathroom` | white / mint / navy / cobalt | Epilogue + Gantari |
| setts | **Full.** Tap a paving pattern and the blocks lay themselves (driveways) | moss / buff | see `setts.py` |
| scene | **Full.** The first screen is one photo that changes as you tap; customer comments come straight after it; the number floats in a soft white glow (any single trade) | the photo's own colours / one accent / smoke glass | Hanken Grotesk, or Schibsted Grotesk + Public Sans |
| layers | **Full.** Click the drain cover and go down through the drive; each layer has a question to ask any firm (driveways, drains, groundwork) | hedge green / block red / smoke glass | Schibsted Grotesk + Public Sans |
| joblist | **Full.** Tap what's wrong with the house and it keeps the list and writes what to say (firms with several trades) | slate / brick / smoke glass | Hanken Grotesk |

**Variety rule:** `build.py` won't use a design that appears in the last N built demos, where N = min(3, number of designs - 1). Add designs to make the rule stricter. Before adding one, run it through `.claude/skills/demo-site/checklist.md` in the workspace.

**Full designs** share `full.py` and `full.css` (menu, services with photos, reviews, FAQs, quote form, footer). A new design adds a hero, a section order and a short stylesheet. To reuse a design, set `colours` in `facts.json` so the two sites don't look alike.

**Reviews** come from `reviews.py` on every full design (from 22 Dec 2026): a centred heading with the real source, a row of cards that goes round, and a link to the source. Save up to 8 real quotes in `facts.json` as `[text, who, stars]`; leave `stars` out unless that reviewer's own rating is known. For a new hand-made design, call `from_facts(f)` or `section(...)`.
