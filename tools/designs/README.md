# Designs

Each design is `<name>.py` (with `META` and `render(facts)`) plus `<name>.css`. Pick one by setting `"design"` in a demo's `facts.json`.

| Design | Concept | Palette | Fonts |
|---|---|---|---|
| livery | Sign-written van: the phone number is the headline | navy / signal yellow / white | Barlow Condensed + Public Sans |
| jobsheet | A ruled job sheet in the hero holds the key facts | white / carbon blue / stamp red | Familjen Grotesk + Source Sans 3 |
| counter | Merchant trade counter: services on a green board with dotted leaders | galvanised grey / merchant green / brass | Archivo expanded + IBM Plex Sans |
| signpost | Areas covered on a primary-route direction sign | route green / route yellow / tarmac | Overpass + Atkinson Hyperlegible |
| glaze | Glazed-tile shopfront: the phone number is set one digit per tile | oxblood glaze / white tile / grout grey | Hepta Slab + Hanken Grotesk |
| fuseboard | A consumer unit: breakers are numbered services, the red main switch makes the call | plaster / board white / switch red | Red Hat Display + Red Hat Text |
| eaves | The page is a house: tap the part of the slate roof that needs work, details on the wall below (roofers) | sky / heather slate / brick | Besley + Instrument Sans |
| inverter | A solar inverter reading 0.0 kW, then likely faults and honest job times (solar and electrical) | midday yellow / casing white / LCD green | Chivo + Chivo Mono |
| frontdoor | A front door you can repaint, and the page accent follows it (windows and doors) | cloud / white / the door colour | Gabarito + Albert Sans |

**Variety rule:** `build.py` won't use a design that appears in the last N built demos, where N = min(3, number of designs - 1). Add designs to make the rule stricter. Before adding one, run it through `.claude/skills/demo-site/checklist.md` in the workspace.
