"""Design: stages. One job told in full-screen photos: each stage slides up over the last as you scroll. No JavaScript.

For builders, extensions, lofts, kitchens and bathrooms: any job with a before, a middle and an after.
Extra facts: story_title, stages [[photo key, headline, note, photo position on phones]], ledger {title, text, rows [[item, who or when, note]]}.
Stage words describe the job in general, unless a claim about the firm has a source.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "plaster pink / petrol / white", "fonts": "Literata + Instrument Sans",
        "sections": ["house and number", "the job in stages", "price table", "jobs", "before you ring", "reviews", "about", "questions", "quote form", "area"]}


def story(f):
    n = len(f["stages"])
    items = "".join(f"""<li style="--at:{at}">{photo(f, key, "100vw")}<div><i aria-hidden="true">{"<b></b>" * i}{"<u></u>" * (n - i)}</i>
    <h3>{e(head)}</h3><p>{e(note)}</p></div></li>""" for i, (key, head, note, at) in enumerate(f["stages"], 1))
    return f"""<section class="story" id="story"><div class="wrap"><h2>{e(f['story_title'])}</h2><a href="#price">Skip to the price</a></div>
<ol>{items}</ol></section>"""


def ledger(f):
    x = f["ledger"]
    rows = "".join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in x["rows"])
    return f"""<section class="ledger" id="price"><div class="wrap"><div><h2>{e(x['title'])}</h2><p class="lead">{e(x['text'])}</p></div>
<table>{rows}</table></div></section>"""


def render(f):
    hero = f"""<section class="hero">{full.say(f)}{photo(f, "hero", "(min-width:900px) 56vw, 100vw", eager=True, cls="cover")}</section>"""
    links = [("#story", "How a job goes"), ("#price", "The price"), ("#work", "What we build"), ("#reviews", "Reviews"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "stages", "family=Literata:wght@600&family=Instrument+Sans:wght@400;600;700", links, hero, [
        s for s in (full.members(f) if f.get("members") else "", story(f), ledger(f), full.work(f), full.reviews(f), full.explain(f),
                    full.about(f) if f.get("about") else "", full.questions(f), full.ask(f), full.towns(f)) if s])
