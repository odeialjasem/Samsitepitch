"""Design: frontdoor. A real front door you can try in five colours; the page's accent colour follows. CSS only.

For window and door fitters. Extra facts: colour_note, and an optional "door" (the colour it opens on). The door photos are in assets/doors (one recoloured stock photo).
"""
from html import escape as e

from designs import full

META = {"palette": "the door colour / stone / white / ink", "fonts": "Gabarito + Albert Sans",
        "sections": ["door", "memberships", "long quote", "what's fitted", "about", "questions", "quote form", "area"]}
COLOURS = [("red", "Red"), ("blue", "Blue"), ("green", "Green"), ("grey", "Grey"), ("black", "Black")]


def render(f):
    first = f.get("door", "red")
    order = sorted(COLOURS, key=lambda c: c[0] != first)
    picks = "".join(f'<label class="{c}"><input type="radio" name="door" id="d-{c}"{" checked" if not i else ""}><span>{n}</span></label>'
                    for i, (c, n) in enumerate(order))
    doors = "".join(f'<img class="{c}" src="../../assets/doors/{c}.webp" srcset="../../assets/doors/{c}-560.webp 560w, ../../assets/doors/{c}.webp 860w" '
                    f'sizes="(min-width:900px) 45vw, 100vw" width="860" height="1068" {"fetchpriority=" + chr(34) + "high" + chr(34) if not i else "loading=" + chr(34) + "lazy" + chr(34) + " fetchpriority=" + chr(34) + "low" + chr(34)} '
                    f'alt="A {n.lower()} front door with leaded glass and a wreath, in a red-brick wall">' for i, (c, n) in enumerate(order))
    hero = f"""<section class="hero">{full.say(f, "Ring " + f["first_name"] + ", " + f["phone_display"])}
  <div class="door">{doors}</div>
  <fieldset><legend>Try a colour</legend><div>{picks}</div><p>{e(f['colour_note'])}</p></fieldset>
</section>"""
    links = [("#work", "Doors and windows"), ("#reviews", "Reviews"), ("#about", "About Neil"), ("#questions", "Questions"), ("#quote", "Free quote")]
    return full.page(f, "frontdoor", "family=Gabarito:wght@700&family=Albert+Sans:wght@400;600;700", links, hero, [
        full.members(f), full.reviews(f, f.get("reviews_title", "What customers say")), full.work(f), full.explain(f), full.about(f), full.questions(f), full.ask(f),
        full.towns(f, f["area_title"])])
