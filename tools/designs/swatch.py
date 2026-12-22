"""Design: swatch. A real room whose wall changes when you tap a paint colour; the page follows. CSS only.

For painters and decorators. Extra facts: colour_note. Room photos are in assets/rooms (one stock photo with the wall recoloured).
"""
from html import escape as e

from designs import full

META = {"palette": "the wall colour / dust-sheet white / ink", "fonts": "Young Serif + Figtree",
        "sections": ["room", "memberships", "reviews", "jobs", "what we do before painting", "about", "questions", "quote form", "areas"]}
COLOURS = [("sage", "Sage"), ("ink", "Ink blue"), ("brick", "Brick"), ("ochre", "Ochre"), ("white", "White")]


def render(f):
    picks = "".join(f'<label class="{c}"><input type="radio" name="wall" id="w-{c}"{" checked" if not i else ""}><span>{n}</span></label>'
                    for i, (c, n) in enumerate(COLOURS))
    walls = "".join(f'<img class="{c}" src="../../assets/rooms/{c}.webp" srcset="../../assets/rooms/{c}-800.webp 800w, ../../assets/rooms/{c}.webp 1600w" '
                    f'sizes="100vw" width="1600" height="1067" {"fetchpriority=" + chr(34) + "high" + chr(34) if not i else "loading=" + chr(34) + "lazy" + chr(34) + " fetchpriority=" + chr(34) + "low" + chr(34)} '
                    f'alt="A living room with the wall painted {n.lower()}">' for i, (c, n) in enumerate(COLOURS))
    hero = f"""<section class="hero"><div class="room">{walls}</div>{full.say(f)}
  <fieldset><legend>Try a colour on the wall</legend><div>{picks}</div><p>{e(f['colour_note'])}</p></fieldset>
</section>"""
    links = [("#work", "Inside and out"), ("#reviews", "Reviews"), ("#help", "How we work"), ("#about", "About"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "swatch", "family=Young+Serif&family=Figtree:wght@400;600;700", links, hero, [
        full.members(f), full.work(f), full.reviews(f), full.explain(f), full.about(f), full.questions(f), full.ask(f), full.towns(f)])
