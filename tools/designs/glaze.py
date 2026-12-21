"""Design: glaze. A glazed tile shopfront with the phone number set one digit per tile.

Optional facts: feature (title, text, note, photo, alt, caption, quote), story (title, text), safety.
"""
from html import escape as e
from pathlib import Path

from designs.parts import SKIP_LINK, badge, callbar, footer_note

META = {"palette": "oxblood glaze / white tile / grout grey / ink", "fonts": "Hepta Slab + Hanken Grotesk",
        "sections": ["tile wall", "feature", "services", "story", "reviews", "area"]}
CSS = Path(__file__).with_name("glaze.css").read_text()


def tiles(shown):
    return "".join(f'<span class="set">{"".join(f"<i>{d}</i>" for d in part)}</span>' for part in shown.split())


def quote(q, who):
    return f"<figure><blockquote>“{e(q, quote=False)}”</blockquote><figcaption>{e(who)}</figcaption></figure>"


def feature(x):
    if not x:
        return ""
    return f"""
<section class="feature"><div class="wrap">
  <figure class="photo"><img src="{e(x['photo'])}" alt="{e(x['alt'])}" loading="lazy"><figcaption>{e(x['caption'])}</figcaption></figure>
  <div><h2>{e(x['title'])}</h2><p>{e(x['text'])}</p>{quote(*x['quote'])}<p>{e(x['note'])}</p></div>
</div></section>"""


def render(f):
    tel, shown, first = f["phone"], e(f["phone_display"]), e(f["first_name"])
    sms = f"sms:{tel}" if f.get("mobile") else ""
    r, story = f.get("reviews") or {}, f.get("story")
    second = f'<a class="btn btn-line" href="{sms}">Text a photo</a>' if sms else '<a class="btn btn-line" href="#area">Areas covered</a>'
    services = "".join(f"<div><dt>{e(n)}</dt><dd>{e(d)}</dd></div>" for n, d in f["services"])
    safety = f'<p class="safety">{e(f["safety"])}</p>' if f.get("safety") else ""
    about = "" if not story else f"""
<section class="story"><div class="wrap"><h2>{e(story['title'])}</h2><p>{e(story['text'])}</p></div></section>"""
    towns = "" if len(f["areas"]) < 2 else f"<ul>{''.join(f'<li>{e(a)}</li>' for a in f['areas'])}</ul>"
    rating = (f'<a class="rating" href="{e(r["url"])}" rel="nofollow">{e(r["score"])} from {r["count"]} reviews on Which?</a>'
              if r else "")
    reviews = "" if not r.get("quotes") else f"""
<section class="reviews"><div class="wrap">
  <h2>What customers told Which?</h2>
  <div class="quotes">{''.join(quote(q, w) for q, w in r['quotes'])}</div>
  <a class="more" href="{e(r['url'])}" rel="nofollow">Read all {r['count']} reviews</a>
</div></section>"""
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
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;600&family=Hepta+Slab:wght@700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/base.css">
<style>
{CSS}</style>
</head>
<body>
{SKIP_LINK}
<header class="wall"><div class="wrap">
  <p class="firm">{e(f['name'])}</p>
  <h1>{e(f['headline'])}</h1>
  <a class="number" href="tel:{tel}" aria-label="Call {first} on {shown}">{tiles(f['phone_display'])}</a>
  <p class="intro">{e(f['intro'])}</p>
  <div class="actions"><a class="btn btn-tile" href="tel:{tel}">Call {first}</a>{second}</div>
  {rating}
</div></header>
<main id="main">{feature(f.get('feature'))}
<section class="services"><div class="wrap">
  <h2>{'Other work' if f.get('feature') else 'Work'} {first} takes on</h2>
  <dl>{services}</dl>
  {safety}
</div></section>{about}{reviews}
<section class="area" id="area"><div class="wrap">
  <h2>Where {first} works</h2>
  <p>{e(f.get('area_note', ''))} If your town isn't here, ring and ask.</p>
  {towns}
</div></section>
</main>
<footer><div class="wrap">{e(f['legal_name'])} · <a href="tel:{tel}">{shown}</a><br>{footer_note(f)}</div></footer>
{callbar(f, second)}
{badge(f)}
</body>
</html>
"""
