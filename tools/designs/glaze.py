"""Design: glaze. A glazed-tile wall running into a real bathroom, with the phone number set one digit per tile.

For bathroom and plumbing firms. Extra facts: feature {title, text, note, points, quote [text, who]} and photos hero, feature.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "oxblood glaze / white tile / grout", "fonts": "Hepta Slab + Hanken Grotesk",
        "sections": ["tile wall and bathroom", "number in tiles", "memberships", "feature", "jobs", "story", "reviews", "before you ring", "questions", "quote form", "areas"]}


def render(f):
    digits = "".join(f"<i>{c}</i>" if c != " " else "<s></s>" for c in f["phone_display"])
    hero = f"""<section class="hero">{full.say(f)}<div class="pane">{photo(f, "hero", "(min-width:900px) 52vw, 100vw", eager=True)}</div></section>
<a class="tiles" href="tel:{f['phone']}" aria-label="Call {e(f['first_name'])} on {e(f['phone_display'])}"><span class="wrap" aria-hidden="true">{digits}</span></a>"""
    x = f["feature"]
    quote = "" if not x.get("quote") else f'<figure><blockquote>“{e(x["quote"][0], quote=False)}”</blockquote><figcaption>{e(x["quote"][1])}</figcaption></figure>'
    feature = f"""<section class="feature" id="bathrooms"><div class="wrap">
  <div><h2>{e(x['title'])}</h2><p class="lead">{e(x['text'])}</p><p>{e(x['note'])}</p>{full.ul(x["points"], "facts")}</div>
  <div>{photo(f, "feature", "(min-width:900px) 45vw, 100vw")}{quote}</div>
</div></section>"""
    links = [("#bathrooms", "Bathrooms"), ("#work", "Plumbing and heating"), ("#about", "About " + f["first_name"]), ("#reviews", "Reviews"), ("#questions", "Questions"),
             ("#quote", "Get a quote")]
    return full.page(f, "glaze", "family=Hanken+Grotesk:wght@400;600;700&family=Hepta+Slab:wght@700", links, hero, [
        full.members(f), feature, full.work(f), full.about(f), full.reviews(f), full.explain(f), full.questions(f), full.ask(f), full.towns(f)])
