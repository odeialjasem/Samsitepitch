# Designs

Each design is `<name>.py` (with `META` and `render(facts)`) plus `<name>.css`. Pick one by setting `"design"` in a demo's `facts.json`.

| Design | Concept | Palette | Fonts |
|---|---|---|---|
| livery | Sign-written van: the phone number is the headline | navy / signal yellow / white | Barlow Condensed + Public Sans |
| jobsheet | A ruled job sheet in the hero holds the key facts | white / carbon blue / stamp red | Familjen Grotesk + Source Sans 3 |
| counter | Merchant trade counter: services on a green board with dotted leaders | galvanised grey / merchant green / brass | Archivo expanded + IBM Plex Sans |
| signpost | Areas covered on a primary-route direction sign | route green / route yellow / tarmac | Overpass + Atkinson Hyperlegible |
| glaze | Glazed-tile shopfront: the phone number is set one digit per tile | oxblood glaze / white tile / grout grey | Hepta Slab + Hanken Grotesk |
| fuseboard | **Full.** A consumer unit over a kitchen photo: breakers are numbered services, the red main switch makes the call | plaster / board white / switch red | Red Hat Display + Red Hat Text |
| eaves | **Full.** A photo of a real roof: tap the chimney, tiles, gutter or window (roofers) | lead blue / clay / chalk | Besley + Instrument Sans |
| inverter | **Full.** An inverter reading 0.0 kW over a solar roof (solar and electrical) | midday yellow / casing white / LCD green | Chivo + Chivo Mono |
| frontdoor | **Full.** A real front door you can try in five colours, and the accent follows (windows and doors) | stone / white / the door colour | Gabarito + Albert Sans |

**Variety rule:** `build.py` won't use a design that appears in the last N built demos, where N = min(3, number of designs - 1). Add designs to make the rule stricter. Before adding one, run it through `.claude/skills/demo-site/checklist.md` in the workspace.

**Full designs** share `full.py` and `full.css` (menu, services with photos, reviews, FAQs, quote form, footer). A new design adds a hero, a section order and a short stylesheet. Designs not marked Full are the old thin ones: don't use them for new demos.
