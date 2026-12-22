"""Design: jobsheet. A filled-in job sheet laid over a photo of the job. Made for firms with two numbers (day and evening).

Extra facts: lines [[label, tel, shown]] with the one to ring first at the top, sheet_note.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "carbon blue / paper / stamp red", "fonts": "Familjen Grotesk + Source Sans 3",
        "sections": ["photo and job sheet", "memberships", "reviews", "turn the water off", "jobs", "about", "questions", "quote form", "areas"]}


def render(f):
    rows = "".join(f'<a href="tel:{t}"><span>{e(a)}</span><b>{e(s)}</b></a>' for a, t, s in f["lines"])
    first = f["lines"][0]
    hero = f"""<section class="hero">{photo(f, "hero", "(min-width:900px) 55vw, 100vw", eager=True, cls="cover")}
  <div class="say"><h1>{e(f['headline'])}</h1><p>{e(f['intro'])}</p>
    <div class="go"><a class="ring" href="tel:{first[1]}">Call {e(first[2])}</a><a class="btn btn-line" href="#quote">Get a quote</a></div></div>
  <div class="ticket"><p>{e(f['sheet_note'])}</p>{rows}</div>
</section>"""
    links = [("#work", "What we do"), ("#help", "Burst pipe?"), ("#reviews", "Reviews"), ("#about", "About us"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "jobsheet", "family=Familjen+Grotesk:wght@700&family=Source+Sans+3:wght@400;600;700", links, hero, [
        full.members(f), full.explain(f), full.work(f), full.reviews(f), full.about(f), full.questions(f), full.ask(f), full.towns(f)])
