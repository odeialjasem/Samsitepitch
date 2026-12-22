"""Design: counter. A trade-counter board of what they do, hung over a workbench photo.

For firms with a showroom or a long list of jobs. Extra facts: board {title, rows [[job, note, href]]}, shop_title, shop_text (optional showroom band).
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "merchant green / brass / galvanised", "fonts": "Archivo expanded + IBM Plex Sans",
        "sections": ["board over the bench", "memberships", "showroom", "jobs", "reviews", "before you ring", "about", "questions", "quote form", "areas"]}


def render(f):
    b = f["board"]
    rows = "".join(f'<li><a href="#work"><span>{e(a)}</span><i></i><b>{e(n)}</b></a></li>' for a, n in b["rows"])
    hero = f"""<section class="hero">{photo(f, "hero", "100vw", eager=True, cls="cover")}
  <div class="wrap">{full.say(f)}<div class="board"><p>{e(b['title'])}</p><ul>{rows}</ul></div></div></section>"""
    shop = "" if not f.get("shop_title") else f"""<section class="shop" id="shop"><div class="wrap">
  <div><h2>{e(f['shop_title'])}</h2><p class="lead">{e(f['shop_text'])}</p><address>{e(f['address'])}</address>{full.hours(f)}</div>
  {photo(f, "shop", "(min-width:900px) 50vw, 100vw")}</div></section>"""
    links = [("#work", "What we do"), *([("#shop", "Showroom")] if shop else []), *([("#reviews", "Reviews")] if f.get("reviews") else []),
             ("#about", "About"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page({**f, "hours": None} if shop else f, "counter", "family=Archivo:wdth,wght@125,800&family=IBM+Plex+Sans:wght@400;600;700", links, hero, [
        full.members(f), shop, full.work(f), full.reviews(f) if f.get("reviews") else "", full.explain(f), full.about(f), full.questions(f),
        full.ask({**f, "hours": None} if shop else f), full.towns(f)])
