"""Design: cores. Three cable colours run through the page; tap the jobs you want and they're written into the quote form.

For electricians. Extra facts: picks [job names], pick_title, cable (false hides the stripes, for other trades). Works without the script too: each job is a link to the form.
"""
from html import escape as e

from designs import full
from designs.parts import photo

META = {"palette": "live brown / neutral blue / earth green-yellow / chalk", "fonts": "Sora + Public Sans",
        "sections": ["list builder", "memberships", "rewire explainer", "jobs", "reviews", "about", "questions", "quote form", "areas"]}
SCRIPT = """<script>
const box=document.querySelector('.quote textarea'),go=document.querySelector('.list .btn'),on=()=>[...document.querySelectorAll('.list input:checked')].map(i=>i.value);
document.querySelectorAll('.list input').forEach(i=>i.addEventListener('change',()=>{const n=on().length;go.textContent=n?`Ask about ${n===1?'this':'these '+n}`:'Ask for a quote'}));
go.addEventListener('click',()=>{if(on().length)box.value='I\\'d like: '+on().join(', ')});
</script>"""


def render(f):
    picks = "".join(f'<label><input type="checkbox" value="{e(p)}"><span>{e(p)}</span></label>' for p in f["picks"])
    cable = '<i class="cable" aria-hidden="true"></i>' if f.get("cable", True) else ""
    hero = f"""<section class="hero"><div class="wrap">{full.say(f)}
  <fieldset class="list"><legend>{e(f['pick_title'])}</legend><div>{picks}</div><a class="btn btn-signal" href="#quote">Ask for a quote</a></fieldset></div>
  {photo(f, "hero", "100vw", eager=True, cls="cover")}{cable}</section>"""
    links = [("#help", f["explain"]["link"]), ("#work", "What " + f["first_name"] + " does"), ("#reviews", "Reviews"), ("#about", "About"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    return full.page(f, "cores", "family=Sora:wght@700&family=Public+Sans:wght@400;600;700", links, hero, [
        full.members(f), full.explain(f), full.work(f), full.reviews(f), full.about(f), full.questions(f), full.ask(f), full.towns(f)]).replace("</body>", SCRIPT + "\n</body>")
