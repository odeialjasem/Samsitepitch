"""Design: pinned. Plain words set in the photo, with the subject left clear. A smoky glass bar at the top goes to reviews, questions and message.

Facts are the same as `scene`, plus scene.open:
  kind    roof or rail (choices pinned to the real part), strip (low glass strip) or side (glass card)
  big, rest   the headline in two parts. Big words must mean something on their own: never a bare count
  deep, ground, on   words, background, and words over the photo, all from the photo
  front   "img/cut-out.webp", or [clip-path polygon, ...] cut from the main photo to pass in front of the words
  pins    {label: [class, css variables]}, or none
  (scene.job, optional: {title, steps: [[bold, text]] x3, price: [[bold, text]] x4}, how it goes and what changes the price)
  vars    sizes and positions; number: true shows the phone number large
"""
import re
from html import escape as e

from designs import pages, reviews, scene
from designs.parts import photo

META = {**scene.META, "palette": "one colour from the photo, in shades / one accent / smoky glass", "fonts": "Fraunces, thin + Hanken Grotesk"}
FONTS = "family=Fraunces:opsz,wght@72,200;72,300;72,400&family=Hanken+Grotesk:wght@300;400;600;700"
SIZES = "(max-width:60rem) 200vw, 100vw"


def stage(f, o, t):
    def hero(eager=False, style=""):
        im = photo(f, "hero", SIZES, eager=eager)
        return im if eager else im.replace("<img ", f'<img style="clip-path:{style}" ').replace(f'alt="{e(f["photos"]["hero"]["alt"])}"', 'alt=""')
    front = o.get("front") or []
    over = f'<img src="{front}" alt="">' if isinstance(front, str) else "".join(hero(style=p) for p in front)
    small = f'<small>{e(o["rest"])}</small>' if o["kind"] == "strip" else ""
    lead = f'<em>{e(o["lead"])}</em>' if o.get("lead") else ""
    pins = "".join(f'<button type="button" class="pin {o["pins"][x[0]][0]}" style="{o["pins"][x[0]][1]}" data-h="{e(x[2])}" data-p="{e(x[3])}" aria-pressed="{str(i == 0).lower()}"><u></u><i></i><span><b>{e(x[0])}</b></span></button>'
                   for i, x in enumerate(t["options"]) if x[0] in o.get("pins", {}))
    group = f'<div role="group" aria-label="{e(t["title"])}">{pins}</div>' if pins else ""
    return f'{hero(True)}<div class="wash"></div><h1><span class="sr">{e(f["headline"])}</span><span aria-hidden="true">{lead}{e(o["big"])}{small}</span></h1>{over}<div class="fade"></div>{group}'


def tool(f, o, t):
    call = f'<a class="call" href="tel:{f["phone"]}">Call {e(f["first_name"])}</a>'
    if t["kind"] == "list":
        return scene.tool_html(f, t)
    first, own = t["options"][0], not o.get("pins")
    text = f'<a class="or" href="sms:{f["phone"]}">{"Not sure? Text a photo" if o["kind"] == "roof" else "Text a photo"}</a>' if f.get("mobile") else f'<a class="or" href="mailto:{e(f["email"])}">Email a photo</a>' if "photo" in str(t["options"]) and f.get("email") else ""
    seen = {x[1]: f["photos"][x[1]] for x in t["options"]}
    pics = "".join(photo(f, k, "26rem", cls="on" if k == first[1] else "").replace("<img ", f'<img data-k="{k}" ') for k in seen)
    chips = "".join(f'<button type="button" data-k="{x[1]}" data-h="{e(x[2])}" data-p="{e(x[3])}" aria-pressed="{str(i == 0).lower()}">{e(x[0])}</button>' for i, x in enumerate(t["options"]))
    head = f'<div class="inset">{pics}</div><div><h2>{e(t["title"])}</h2><div class="chips"><i class="ghost"></i><i class="ghost"></i><i class="glide"></i>{chips}</div></div>' if own else f'<h2>{e(t["title"])}</h2>'
    return f'{head}<div class="ans" aria-live="polite"><h3>{e(first[2])}</h3><p>{e(first[3])}</p></div><p class="go">{call}{text}</p>'


def stars(score):
    """Filled to the real score, so 4.66 never looks like five out of five."""
    return f'<i class="st rv-all" aria-hidden="true"><span>{reviews.STAR * 5}</span><span class="rv-on" style="width:{float(score) * 20:.1f}%">{reviews.STAR * 5}</span></i>'


def job(j):
    if not j:
        return ""
    steps = "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in j["steps"])
    price = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in j["price"])
    return f'<section class="job in" id="how"><h2>{e(j["title"])}</h2><ol>{steps}</ol><div class="cost g"><h2>What changes the price</h2><dl>{price}</dl></div></section>'


def render(f):
    s, o, k = f["scene"], f["scene"]["open"], f["scene"]["talk"]
    r = s.get("rating") or f["reviews"]
    qa = "".join(f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(k["more"]))
    link = "Read the comments" if f["reviews"].get("quotes") else "See the reviews"
    by = ' <span class="nw">(Trading Standards)</span>' if r["short"] == "Buy With Confidence" else ""
    score = (f'<a class="score" href="#reviews"><b>{e(r["score"])}</b><span>{stars(r["score"])}out of 5, from {r["count"]} customers<br>on {e(r["short"])}{by}<br><u>{link}</u></span></a>')
    if o["kind"] == "rail":
        score = f'<a class="score" href="#reviews"><span>{stars(r["score"])}on {e(r["short"])}, run with Trading Standards<br><u>{link}</u></span></a>'
    real = pages.page

    def page(f, _, fonts, extra):
        said, own = extra["reviews"], f["reviews"]
        said = said.replace("+</b> reviews", "</b> reviews", 1)
        if not own.get("quotes"):
            said = said.replace(f"See them on {e(own['short'])}", f"Read the comments on {e(own['short'])}", 1)
            said = said.replace(f"<b>{e(own['score'])}</b>", f"<b>{e(own['score'])} <span>out of 5</span></b>", 1).replace("out of 5, from", "from", 1)
        elif r["short"] != own.get("short"):
            said = said.replace("</h2>", f'</h2><p class="also">{e(r["score"])} out of 5 from {r["count"]} customers on {e(r["short"])}, run with Trading Standards</p>', 1)
        low = max([float(m) for v in o.get("pins", {}).values() for m in re.findall(r"--mpy:([\d.]+)%", v[1])] or [0]) / 100
        return real(f, "pinned", FONTS, {**extra, "vars": f'--brand:{s["accent"]};--head:"Fraunces";--text:"Hanken Grotesk";--deep:{o["deep"]};--ground:{o["ground"]};--on:{o.get("on", "var(--deep)")};--low:{low:g};{o["vars"]}',
                                         "kind": o["kind"], "glass": " g" if o.get("card") or not o.get("pins") else "", "rest": e(o["rest"]), "stage": stage(f, o, s["tool"]), "tool": tool(f, o, s["tool"]), "score": score, "reviews": said, "job": job(s.get("job")),
                                         "number": f'<a class="bignum" href="tel:{f["phone"]}">{e(f["phone_display"])}</a>' if o.get("number") else "",
                                         "snap": f'<br><a class="or" href="sms:{f["phone"]}">Text a photo</a>' if f.get("mobile") else "",
                                         "talk": f'<section class="talk in" id="ask">{photo(f, k["photo"])}<div><h2>Questions people ask</h2></div><div class="qa">{qa}</div></section>'})
    scene.pages = type("P", (), {"page": staticmethod(page)})
    try:
        return scene.render(f)
    finally:
        scene.pages = pages
