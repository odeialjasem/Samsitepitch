"""Design: signpost. A direction sign of the towns covered, planted in front of a van on its way.

For call-out trades. Needs 3 to 8 areas with short names. Hero photo: wide, moving, dark or plain.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "route green / route yellow / tarmac", "fonts": "Overpass + Atkinson Hyperlegible",
        "sections": ["headline on tarmac", "van and road sign", "memberships", "before Jay gets there", "jobs", "reviews", "about", "questions", "quote form", "area"]}


def render(f):
    sign = "".join(f"<li>{e(a)}</li>" for a in f["areas"])
    hero = f"""<section class="hero"><div class="wrap">{full.say(f)}</div></section>
<section class="road">{photo(f, "hero", "100vw", eager=True, cls="cover")}
  <div class="wrap"><div class="post"><p>{e(f['name'])}</p><ul aria-label="Areas covered">{sign}</ul></div></div></section>"""
    links = [("#work", "What we do"), ("#help", "Boiler help"), *([("#reviews", "Reviews")] if f.get("reviews") else []), ("#about", "About"),
             ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "signpost", "family=Overpass:wght@800&family=Atkinson+Hyperlegible:wght@400;700", links, hero, [
        full.members(f), full.explain(f), full.work(f), full.reviews(f) if f.get("reviews") else "", full.about(f), full.questions(f), full.ask(f),
        full.towns(f)])
