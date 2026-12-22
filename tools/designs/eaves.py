"""Design: eaves. A real photo of a tiled house: tap the chimney, tiles, gutter or window and it takes you to that job.

For roofers. `spots` gives an id per service, in order. `taps` is [[id, label, left %, top %]] on the hero photo.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "lead blue / clay tile / chalk / ink", "fonts": "Besley + Instrument Sans",
        "sections": ["tappable roof", "memberships", "jobs", "reviews", "what to do now", "about", "questions", "quote form", "areas"]}


def render(f):
    taps = "".join(f'<li style="left:{x}%;top:{y}%"><a href="#{i}">{e(t)}</a></li>' for i, t, x, y in f["taps"])
    hero = f"""<section class="hero">{full.say(f)}
  <div class="roof">{photo(f, "hero", "(min-width:900px) 60vw, 100vw", eager=True)}<ul aria-label="Tap the part that needs work">{taps}</ul></div>
</section>"""
    links = [("#work", "Roof repairs"), ("#reviews", "Reviews"), ("#about", "About us"), ("#questions", "Questions"), ("#area", "Areas")]
    return full.page(f, "eaves", "family=Besley:wght@700&family=Instrument+Sans:wght@400;600;700", links, hero, [
        full.members(f), full.work(f, f["spots"]), full.reviews(f), full.explain(f), full.about(f), full.questions(f), full.ask(f), full.towns(f)])
