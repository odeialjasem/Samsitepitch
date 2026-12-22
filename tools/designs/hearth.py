"""Design: hearth. One blue flame in the dark, then a warm, light house below it.

For heating, gas fire and underfloor firms. The hero photo must be dark on its left so the words sit on it without an overlay.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "night / flame blue / apricot / linen", "fonts": "Bricolage Grotesque + Figtree",
        "sections": ["flame", "memberships", "about", "jobs", "before you ring", "questions", "quote form", "area"]}


def render(f):
    hero = f"""<section class="hero">{photo(f, "hero", "100vw", eager=True, cls="cover")}<div class="wrap">{full.say(f)}</div></section>"""
    links = [("#about", "About"), ("#work", "What " + f["first_name"] + " does"), ("#help", "Boiler help"), ("#reviews", "Reviews"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "hearth", "family=Bricolage+Grotesque:wght@700&family=Figtree:wght@400;600;700", links, hero, [
        full.about(f), full.work(f), full.members(f), full.reviews(f), full.explain(f), full.questions(f), full.ask(f), full.towns(f, f.get("area_title", "Where we work"))])
