"""Design: frontdoor. A front door you can repaint, and the page's accent colour follows it. CSS only.

For window and door fitters. Extra facts: story (title, quote, who), colour_note, tidy (quote, who), about (title, text), hours.
"""
from html import escape as e
from pathlib import Path

from designs.parts import SKIP_LINK, badge, callbar, footer_note

META = {"palette": "cloud / white frame / the door colour / ink", "fonts": "Gabarito + Albert Sans",
        "sections": ["door", "one long quote", "what's fitted", "about", "hours and area"]}
CSS = Path(__file__).with_name("frontdoor.css").read_text()
COLOURS = [("blue", "Blue"), ("green", "Green"), ("red", "Red"), ("grey", "Grey"), ("black", "Black")]

DOOR = """<svg viewBox="0 0 300 470" role="img" aria-label="A panelled front door with a glazed top, in the colour you pick">
<defs><linearGradient id="gl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#dfeaf0"/><stop offset=".45" stop-color="#b7cad5"/><stop offset=".5" stop-color="#d3e0e8"/><stop offset="1" stop-color="#a5bbc8"/></linearGradient></defs>
<path fill="#fff" d="M18 0h264v448H18z"/><path fill="#d5dbdf" d="M18 0h5v448h-5zM277 0h5v448h-5zM36 16h228v4H36z"/><path class="slab" d="M38 20h224v428H38z"/><path fill="#0003" d="M38 20h4v428h-4zM38 20h224v4H38z"/>
<g fill="#00000038"><path d="M66 48h76v150H66zM158 48h76v150h-76zM66 268h76v136H66zM158 268h76v136h-76z"/></g>
<path fill="url(#gl)" d="M71 53h66v140H71zM163 53h66v140h-66z"/>
<g class="slab"><path d="M71 273h66v126H71zM163 273h66v126h-66z"/></g><g fill="#ffffff1f"><path d="M80 282h48v108H80zM172 282h48v108h-48z"/></g>
<g fill="#c9ced2"><path d="M112 224h76v18h-76z"/><rect x="238" y="214" width="10" height="52" rx="3"/><rect x="222" y="226" width="22" height="7" rx="3"/></g><path fill="#8b949a" d="M116 232h68v2h-68zM240 250h6v8h-6zM38 436h224v12H38z"/>
<path fill="#c3cacf" d="M0 448h300v22H0z"/><path fill="#a9b2b8" d="M0 464h300v6H0z"/></svg>"""


def render(f):
    tel, shown, first, r = f["phone"], e(f["phone_display"]), e(f["first_name"]), f.get("reviews") or {}
    second = (f'<a class="btn btn-line" href="sms:{tel}">Text a photo</a>' if f.get("mobile")
              else f'<a class="btn btn-line" href="mailto:{e(f["email"])}">Email</a>' if f.get("email")
              else '<a class="btn btn-line" href="#area">Areas covered</a>')
    picks = "".join(f'<label class="{c}"><input type="radio" name="door" id="d-{c}"{" checked" if not i else ""}><span>{n}</span></label>'
                    for i, (c, n) in enumerate(COLOURS))
    rating = (f'<a class="rating" href="{e(r["url"])}" rel="nofollow">Rated {e(r["score"])} from {r["count"]} reviews on Which?</a>'
              if r else "")
    s, t, a = f.get("story"), f.get("tidy"), f.get("about")
    story = "" if not s else f"""
<section class="story"><div class="wrap"><h2>{e(s['title'])}</h2>
  <figure><blockquote>“{e(s['quote'], quote=False)}”</blockquote><figcaption>{e(s['who'])}</figcaption></figure>
</div></section>"""
    tidy = "" if not t else f'<figure><blockquote>“{e(t["quote"], quote=False)}”</blockquote><figcaption>{e(t["who"])}</figcaption></figure>'
    about = "" if not a else f"""
<section class="about"><div class="wrap"><div><h2>{e(a['title'])}</h2><p>{e(a['text'])}</p></div>{tidy}</div></section>"""
    hours = f'<p>{e(f["hours"])}</p>' if f.get("hours") else ""
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{e(f['name'])} | {e(f['trade'])} in {e(f['base'])}</title>
<meta name="description" content="{e(f['headline'])} {e(f['intro'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gabarito:wght@700&family=Albert+Sans:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/base.css">
<style>
{CSS}</style>
</head>
<body>
{SKIP_LINK}
<header><div class="wrap">
  <div class="say">
    <p class="firm">{e(f['name'])}, {e(f['base'])}</p>
    <h1>{e(f['headline'])}</h1>
    <p class="intro">{e(f['intro'])}</p>
    <a class="ring" href="tel:{tel}">Ring {first} <span>{shown}</span></a>
    {rating}
  </div>
  <fieldset><legend>Try a colour</legend>{picks}<p>{e(f.get('colour_note', ''))}</p></fieldset>
  <div class="door">{DOOR}</div>
</div></header>
<main id="main">{story}
<section class="fits"><div class="wrap">
  <h2>What {first} fits</h2>
  <dl>{''.join(f'<div><dt>{e(n)}</dt><dd>{e(d)}</dd></div>' for n, d in f['services'])}</dl>
</div></section>{about}
<section class="area" id="area"><div class="wrap">
  <h2>Quotes are free</h2>
  <p>{e(f.get('area_note', ''))}</p>{hours}
  <a class="big" href="tel:{tel}">{shown}</a>
</div></section>
</main>
<footer><div class="wrap">{e(f['legal_name'])} · {shown}<br>{footer_note(f)}</div></footer>
{callbar(f, second)}
{badge(f)}
</body>
</html>
"""
