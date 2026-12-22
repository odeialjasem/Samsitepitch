"""Design: plan. A surveyor's floor plan of a house: tap the room you want changed.

For builders. `rooms` is six [label, note, anchor id]; `spots` gives an id per service, in order.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "drawing-office blue / tracing paper / pencil / signal red", "fonts": "Schibsted Grotesk + IBM Plex Sans",
        "sections": ["floor plan", "memberships", "jobs", "adaptations feature", "reviews", "before you build", "about", "questions", "quote form", "area"]}


def render(f):
    rooms = "".join(f'<li><a href="#{i}"><b>{e(a)}</b><span>{e(n)}</span></a></li>' for a, n, i in f["rooms"])
    hero = f"""<section class="hero"><div class="wrap">{full.say(f)}
  <div class="house"><p>Tap the room you want to change</p><ul>{rooms}</ul></div></div></section>"""
    x = f["feature"]
    quote = "" if not x.get("quote") else f'<figure><blockquote>“{e(x["quote"][0], quote=False)}”</blockquote><figcaption>{e(x["quote"][1])}</figcaption></figure>'
    feature = f"""<section class="feature" id="{x['id']}">{photo(f, "feature", "(min-width:900px) 50vw, 100vw")}
  <div><h2>{e(x['title'])}</h2><p class="lead">{e(x['text'])}</p>{full.ul(x['points'])}
  {quote}</div></section>"""
    links = [("#work", "Building work"), (f"#{x['id']}", x["link"]), ("#reviews", "Reviews"), ("#about", "About us"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "plan", "family=Schibsted+Grotesk:wght@800&family=IBM+Plex+Sans:wght@400;600;700", links, hero, [
        full.members(f), full.work(f, f["spots"]), feature, full.reviews(f), full.explain(f), full.about(f), full.questions(f), full.ask(f), full.towns(f)])
