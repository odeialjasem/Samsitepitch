"""Design: evening. One winter evening told by the clock: frost outside, then the stove. The page goes from cold blue to firelight.

For stoves, sweeps and heating. Extra facts: clock {title, items [[photo key, time, headline, note]]}.
The hero photo needs empty sky at the top, because the headline sits in it.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "frost / night / ember", "fonts": "Rokkitt + Asap",
        "sections": ["headline in the sky", "the clock", "jobs", "before you light it", "questions", "quote form"]}


def render(f):
    hero = f"""<section class="hero">{photo(f, "hero", "100vw", eager=True, cls="cover")}<div class="wrap">{full.say(f)}</div></section>"""
    x = f["clock"]
    items = "".join(f"""<li><div class="wrap"><time>{e(t)}</time>{photo(f, k, "(min-width:900px) 60vw, 100vw")}<div><h3>{e(h)}</h3><p>{e(d)}</p></div></div></li>"""
                    for k, t, h, d in x["items"])
    clock = f"""<section class="clock" id="evening" aria-label="{e(x['title'])}"><ol>{items}</ol></section>"""
    links = [("#evening", "A night in"), ("#help", "Before you light it"), ("#work", "What we do"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "evening", "family=Rokkitt:wght@700&family=Asap:wght@400;600;700", links, hero,
                     [clock, full.explain(f), full.work(f), full.questions(f), full.ask(f)])
