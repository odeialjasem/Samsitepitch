"""Design: tendays. A bathroom job as a plain calendar: which day it is, what happens, and what you'll be without.

For bathroom and kitchen fitters. Extra facts: days {title, text, total, items [[day number, photo key, headline, note, without]]}.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "white / mint / navy / cobalt", "fonts": "Epilogue + Gantari",
        "sections": ["headline and calendar", "the days", "jobs", "questions", "quote form"]}


def render(f):
    x = f["days"]
    marked = {n for n, *_ in x["items"]}
    cal = "".join(f'<li><a href="#day-{n}"><span>Day</span> {n}</a></li>' if n in marked else f"<li><b>{n}</b></li>" for n in range(1, x["total"] + 1))
    hero = f"""<section class="hero"><div class="wrap">{full.say(f)}{photo(f, "hero", "(min-width:900px) 50vw, 100vw", eager=True, cls="cover")}</div>
  <nav class="wrap" aria-label="The job, day by day"><ol class="cal">{cal}</ol></nav></section>"""
    items = "".join(f"""<li id="day-{n}"><p class="n"><span>Day</span> {n}</p>{photo(f, k, "(min-width:900px) 50vw, 100vw")}
    <div><h3>{e(h)}</h3><p>{e(d)}</p><p class="w"><b>You'll be without</b> {e(w)}</p></div></li>""" for n, k, h, d, w in x["items"])
    days = f"""<section class="days" id="days"><div class="wrap"><h2>{e(x['title'])}</h2><p class="lead">{e(x['text'])}</p><ol>{items}</ol></div></section>"""
    links = [("#days", "Day by day"), ("#work", "What we fit"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "tendays", "family=Epilogue:wght@800&family=Gantari:wght@400;600;700", links, hero,
                     [days, full.work(f), full.questions(f), full.ask(f)])
