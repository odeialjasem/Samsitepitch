"""Design: seasons. A winter garden first, then a pinned photo that fades through the rest of the year. CSS scroll-driven; plain stacked photos elsewhere.

For gardeners and landscapers. Extra facts: film {title, items [[photo key, season, note]]}, scene [photo key, title, text].
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "bottle green / lichen / foxglove", "fonts": "Bodoni Moda + Figtree",
        "sections": ["giant headline and garden", "the year", "jobs", "full-width scene", "before you ring", "questions", "quote form"]}


def render(f):
    hero = f"""<section class="hero"><div class="wrap"><h1>{e(f['headline'])}</h1>
  <div class="intro"><p>{e(f['intro'])}</p><div class="go"><a class="ring" href="tel:{f['phone']}">Call {e(f['phone_display'])}</a><a class="btn btn-line" href="#quote">Get a quote</a></div>{full.rating(f)}</div></div>
  {photo(f, "hero", "100vw", eager=True, cls="cover")}</section>"""
    x = f["film"]
    items = "".join(f'<li>{photo(f, k, "(min-width:900px) 66vw, 100vw")}<div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>' for k, t, d in x["items"])
    film = f"""<section class="film" id="year"><div class="wrap"><h2>{e(x['title'])}</h2><a href="#work">Skip to the jobs</a></div>
<div class="reel"><ol>{items}</ol></div></section>"""
    k, t, d = f["scene"]
    scene = f'<section class="scene">{photo(f, k, "100vw")}<div><h2>{e(t)}</h2><p>{e(d)}</p></div></section>'
    links = [("#year", "All year round"), ("#work", "What we do"), ("#help", "Before you ring"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "seasons", "family=Bodoni+Moda:wght@600&family=Figtree:wght@400;600;700", links, hero,
                     [film, full.work(f), scene, full.explain(f), full.questions(f), full.ask(f)])
