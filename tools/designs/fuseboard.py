"""Design: fuseboard. A consumer unit: each breaker is a numbered service and the red main switch makes the call.

Best with 5 to 8 services with short names. Optional facts: faq (title, text, items), shop (address), safety.
"""
from html import escape as e
from pathlib import Path

from designs.parts import SKIP_LINK, badge, callbar, footer_note

META = {"palette": "plaster / board white / switch red / ink", "fonts": "Red Hat Display + Red Hat Text",
        "sections": ["fuse board", "circuit chart", "questions", "reviews", "shop and area"]}
CSS = Path(__file__).with_name("fuseboard.css").read_text()


def render(f):
    tel, shown, first = f["phone"], e(f["phone_display"]), e(f["first_name"])
    r, q = f.get("reviews") or {}, f.get("faq")
    if f.get("mobile"):
        second = f'<a class="btn btn-line" href="sms:{tel}">Text a photo</a>'
    elif f.get("email"):
        second = f'<a class="btn btn-line" href="mailto:{e(f["email"])}">Email</a>'
    else:
        second = '<a class="btn btn-line" href="#area">Areas covered</a>'
    breakers = "".join(f'<li><a href="#c{i}"><span class="lever"></span><b>{i}</b><span class="name">{e(n)}</span></a></li>'
                       for i, (n, _) in enumerate(f["services"], 1))
    chart = "".join(f'<div id="c{i}"><dt><b>{i}</b>{e(n)}</dt><dd>{e(d)}</dd></div>' for i, (n, d) in enumerate(f["services"], 1))
    safety = f'<p class="safety">{e(f["safety"])}</p>' if f.get("safety") else ""
    rating = (f'<a class="rating" href="{e(r["url"])}" rel="nofollow">Rated {e(r["score"])} from {r["count"]} reviews on Which?</a>'
              if r else "")
    faq = "" if not q else f"""
<section class="faq"><div class="wrap">
  <div><h2>{e(q['title'])}</h2><p>{e(q['text'])}</p></div>
  <dl>{''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a, b in q['items'])}</dl>
</div></section>"""
    reviews = "" if not r.get("quotes") else f"""
<section class="reviews"><div class="wrap">
  <h2>What customers say</h2>
  {''.join(f'<figure><blockquote>“{e(t, quote=False)}”</blockquote><figcaption>{e(w)}</figcaption></figure>' for t, w in r['quotes'])}
  <a class="more" href="{e(r['url'])}" rel="nofollow">Read all {r['count']} reviews on Which?</a>
</div></section>"""
    shop = f'<address>{e(f["shop"])}</address>' if f.get("shop") else ""
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{e(f['name'])} | {e(f['base'])}</title>
<meta name="description" content="{e(f['headline'])} {e(f['intro'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@800&family=Red+Hat+Text:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/base.css">
<style>
{CSS}</style>
</head>
<body>
{SKIP_LINK}
<header><div class="wrap">
  <p class="firm">{e(f['name'])}</p>
  <h1>{e(f['headline'])}</h1>
  <p class="intro">{e(f['intro'])}</p>
  <div class="board">
    <a class="main" href="tel:{tel}" aria-label="Call {first} on {shown}"><span class="lever"></span><span><small>Call {first}</small>{shown}</span></a>
    <ol aria-label="Services">{breakers}</ol>
  </div>
  {rating}
</div></header>
<main id="main">
<section class="chart"><div class="wrap">
  <h2>What’s on the board</h2>
  <dl>{chart}</dl>
  {safety}
</div></section>{faq}{reviews}
<section class="area" id="area"><div class="wrap">
  <div><h2>{'Come to the shop, or ' + first + ' comes to you' if shop else 'Where ' + first + ' works'}</h2>
  <p>{e(f.get('area_note', ''))} If your town isn't here, ring and ask.</p></div>
  <div>{shop}<a class="big" href="tel:{tel}">{shown}</a></div>
</div></section>
</main>
<footer><div class="wrap">{e(f['legal_name'])} · {shown}<br>{footer_note(f)}</div></footer>
{callbar(f, second)}
{badge(f)}
</body>
</html>
"""
