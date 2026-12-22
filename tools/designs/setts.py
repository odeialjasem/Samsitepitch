"""Design: setts. Pick a laying pattern and the paving under the headline changes, drawn to scale in CSS.

For driveway, patio and landscaping firms. Extra facts: pattern_note.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "brindle / buff / moss / wet slate", "fonts": "Rethink Sans + Figtree",
        "sections": ["photo and pattern", "memberships", "jobs", "before you lay it", "reviews", "about", "questions", "quote form", "areas"]}
PATTERNS = [("herringbone", "Herringbone"), ("stretcher", "Stretcher bond"), ("basket", "Basketweave")]


def render(f):
    picks = "".join(f'<label class="{c}"><input type="radio" name="lay" id="l-{c}"{" checked" if not i else ""}><i></i><span>{n}</span></label>'
                    for i, (c, n) in enumerate(PATTERNS))
    hero = f"""<section class="hero">{photo(f, "hero", "100vw", eager=True, cls="cover")}<div class="wrap">{full.say(f)}</div></section>
<section class="laid"><div class="wrap"><fieldset><legend>Which pattern?</legend><div>{picks}</div><p>{e(f['pattern_note'])}</p></fieldset></div></section>"""
    links = [("#work", "What we lay"), ("#help", "Before you start"), ("#reviews", "Reviews"), ("#about", "About us"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "setts", "family=Rethink+Sans:wght@800&family=Figtree:wght@400;600;700", links, hero, [
        full.members(f), full.work(f), full.explain(f), full.reviews(f), full.about(f), full.questions(f), full.ask(f), full.towns(f)])
