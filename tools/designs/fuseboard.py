"""Design: fuseboard. A consumer unit in front of a real kitchen: breakers are numbered services, the red main switch rings the firm.

For electricians with 5 to 8 services. Extra facts: safety.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "plaster / board white / switch red / ink", "fonts": "Red Hat Display + Red Hat Text",
        "sections": ["fuse board", "memberships", "why it trips", "services", "reviews", "shop", "questions", "quote form", "areas"]}


def render(f):
    tel, shown, first = f["phone"], e(f["phone_display"]), e(f["first_name"])
    n = [f"c{i}" for i in range(1, len(f["services"]) + 1)]
    breakers = "".join(f'<li><a href="#c{i}"><span class="lever"></span><b>{i}</b><span class="name">{e(s[0])}</span></a></li>'
                       for i, s in enumerate(f["services"], 1))
    hero = f"""<section class="hero">{photo(f, "hero", "100vw", eager=True, cls="cover")}
  <div class="wrap">{full.say(f)}
  <div class="board">
    <a class="main" href="tel:{tel}" aria-label="Call {first} on {shown}"><span class="lever"></span><span><small>Call {first}</small>{shown}</span></a>
    <ol aria-label="Services">{breakers}</ol>
  </div></div>
</section>"""
    safety = f'<section class="safety"><p class="wrap">{e(f["safety"])}</p></section>' if f.get("safety") else ""
    links = [("#work", "Services"), ("#help", "Fuse boards"), ("#reviews", "Reviews"), ("#about", "The shop"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "fuseboard", "family=Red+Hat+Display:wght@800&family=Red+Hat+Text:wght@400;600;700", links, hero, [
        full.members(f), full.explain(f), safety, full.work(f, n), full.reviews(f), full.about(f), full.questions(f), full.ask(f), full.towns(f)])
