"""Design: scene. The whole first screen is one photo. Tap what's wrong, or what you want, and the photo changes with the answer.

For any single trade. Extra facts: summary, about.facts as [[bold, text]] and scene:
  look      dark or light, for the words over the main photo
  accent    one colour picked out of the main photo
  fonts     "hanken" or "schibsted"
  order     "wide" or "pair": which way the work photos start
  tool      {title, kind: "pick" or "list", options: [[label, photo key, heading, answer], ...]}
  work      {title, lead}
  moment    [photo key, big words, sentence]
  talk      {title, lead, open: [[them, us], ...], more: [[question, answer], ...], photo}
  rating    optional: the Trading Standards score, when `reviews` holds another source's
"""
import json
from html import escape as e

from designs import pages, reviews
from designs.parts import photo

META = {"palette": "the photo's own colours / one accent from it / smoke glass", "fonts": "Hanken Grotesk, or Schibsted Grotesk + Public Sans",
        "sections": ["full-screen photo that changes as you tap", "customer comments", "the work in photos", "one big fact", "who they are", "how a call might go", "quote form"]}
FONTS = {"hanken": ("family=Hanken+Grotesk:wght@300;400;600;700", '"Hanken Grotesk"', '"Hanken Grotesk"'),
         "schibsted": ("family=Public+Sans:wght@300;400;600;700&family=Schibsted+Grotesk:wght@600;700;800", '"Schibsted Grotesk"', '"Public Sans"')}


def shots(f, tool):
    keys = list(dict.fromkeys(["hero"] + [o[1] for o in tool["options"]])) if tool["kind"] == "pick" else ["hero"]
    return "".join(photo(f, k, f["photos"][k].get("sizes", "100vw"), eager=k == "hero", cls="on" if k == "hero" else "").replace("<img ", f'<img data-k="{k}" ') for k in keys)


def tool_html(f, t):
    call = f'<a class="call" href="tel:{f["phone"]}">Call {e(f["first_name"])}</a>'
    if t["kind"] == "list":
        ticks = "".join(f'<label class="tick"><input type="checkbox" value="{e(o[2])}">{e(o[0])}</label>' for o in t["options"])
        send = f'<a class="call" id="send" href="sms:{f["phone"]}">Text {e(f["first_name"])}<span></span></a>' if f.get("mobile") else call
        return f'<h2>{e(t["title"])}</h2><div class="ticks">{ticks}</div><p class="said" aria-live="polite">{e(t["hint"])}</p>{send}'
    chips = "".join(f'<button type="button" data-k="{o[1]}" data-h="{e(o[2])}" data-p="{e(o[3])}" aria-pressed="{"true" if i == 0 else "false"}">{e(o[0])}</button>' for i, o in enumerate(t["options"]))
    first = t["options"][0]
    text = f'<a class="or" href="sms:{f["phone"]}">Text a photo</a>' if f.get("mobile") else ""
    return (f'<h2>{e(t["title"])}</h2><div class="chips">{chips}</div><div class="ans" aria-live="polite"><h3>{e(first[2])}</h3><p>{e(first[3])}</p></div><p class="go">{call}{text}</p>')


def work(f, w, order):
    rows = sorted(f["services"], key=lambda r: not r[2])
    pics, bare = sum(bool(r[2]) for r in rows), sum(not r[2] for r in rows)
    alone = {pics - 1} if pics % 2 == (order == "pair") else set()
    alone |= {len(rows) - 1} if bare % 2 else set()
    out = []
    for i, (title, text, key, tips) in enumerate(rows):
        im = f'<div class="im">{photo(f, key, "(min-width:60rem) 58vw, 100vw")}</div>' if key else ""
        tip = "".join(f"<small>{e(x)}</small>" for x in tips)
        out.append(f'<figure class="{"" if key else "bare"}{" solo" if i in alone else ""}">{im}<figcaption><h3>{e(title)}</h3><p>{e(text)}</p>{tip}</figcaption></figure>')
    return f'<section class="work in {order}" id="work"><div class="lead"><h2>{e(w["title"])}</h2><p>{e(w["lead"])}</p></div><div class="mos">{"".join(out)}</div></section>'


def said_by(f):
    """Real comments, straight after the first screen. None published: the source's real score, and where to read more."""
    r = f["reviews"]
    if r.get("quotes"):
        return reviews.from_facts(f, expand=False)
    stars = f'<span class="rv-all" aria-hidden="true"><span>{reviews.STAR * 5}</span><span class="rv-on" style="width:{float(r["score"]) * 20:.1f}%">{reviews.STAR * 5}</span></span>'
    return (f'<section class="none" id="reviews"><style>{reviews.CSS}</style><h2>What customers gave us</h2><b>{e(r["score"])}</b>{stars}'
            f'<p>out of 5, from {r["count"]} reviews on {e(r["source"])}</p><a href="{e(r["url"])}" rel="nofollow">See them on {e(r["short"])}</a></section>')


def render(f):
    s = f["scene"]
    query, head, body = FONTS[s["fonts"]]
    r = s.get("rating") or f["reviews"]
    m, k = s["moment"], s["talk"]
    said = "".join(f'<p class="me">{e(a)}</p><p class="us g">{e(b)}</p>' for a, b in k["open"])
    more = "".join(f'<button type="button" data-a="{e(b)}">{e(a)}</button>' for a, b in k["more"])
    plain = "".join(f"<p><b>{e(a)}</b> {e(b)}</p>" for a, b in k["more"])
    return pages.page(f, "scene", query, {
        "look": s["look"], "ask_text": e(f["ask_text"]), "vars": f'--brand:{s["accent"]};--head:{head};--text:{body}', "shots": shots(f, s["tool"]), "tool": tool_html(f, s["tool"]),
        "score": f'<a class="score" href="#reviews"><b>{e(r["score"])}</b><span>from {r["count"]} reviews on {e(r["short"])}<br><u>{("Read our Google comments" if s.get("rating") else "Read what customers say") if f["reviews"].get("quotes") else "See the reviews"}</u></span></a>',
        "reviews": said_by(f), "work": work(f, s["work"], s["order"]), "moment": f'<section class="moment">{photo(f, m[0])}<p class="in"><b>{e(m[1])}</b><span>{e(m[2])}</span></p></section>',
        "talk": f'<section class="talk in" id="ask">{photo(f, k["photo"])}<div><h2>{e(k["title"])}</h2><p class="sub">{e(k["lead"])}</p></div><div><div class="chat" aria-live="polite">{said}</div><div class="more">{more}</div><noscript><style>.more{{display:none}}</style>{plain}</noscript></div></section>',
        "endphoto": photo(f, "end")})
