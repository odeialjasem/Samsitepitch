"""Design: livery. A warm room, then the phone number sign-written across the page like the side of a van.

For heating engineers. The hero photo needs a plain wall on its left. Optional facts: sheet {title, text, rows [[item, note]], total}.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "plaster / navy / signal yellow", "fonts": "Barlow Condensed + Public Sans",
        "sections": ["warm room", "sign-written number", "itemised quote", "jobs", "reviews", "before you ring", "about", "questions", "quote form", "areas"]}


def render(f):
    hero = f"""<section class="hero"><div class="room">{photo(f, "hero", "(min-width:900px) 75vw, 100vw", eager=True)}</div>
  <div class="wrap">{full.say(f)}</div></section>
<a class="sign" href="tel:{f['phone']}"><span class="wrap"><b>{e(f['sign'])}</b><strong>{e(f['phone_display'])}</strong></span></a>"""
    s = f.get("sheet")
    sheet = "" if not s else f"""<section class="itemised"><div class="wrap">
  <div><h2>{e(s['title'])}</h2><p class="lead">{e(s['text'])}</p></div>
  <div class="sheet"><p>Quote for: your boiler</p><dl>{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in s["rows"])}</dl><p class="total">{e(s['total'])}</p></div>
</div></section>"""
    links = [("#work", "What " + f["first_name"] + " does"), *([("#reviews", "Reviews")] if f.get("reviews") else []), ("#help", "Boiler help"),
             ("#about", "About"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "livery", "family=Barlow+Condensed:wght@800&family=Public+Sans:wght@400;600;700", links, hero, [
        full.members(f), sheet, full.work(f), full.reviews(f) if f.get("reviews") else "", full.explain(f), full.about(f), full.questions(f),
        full.ask(f), full.towns(f)])
