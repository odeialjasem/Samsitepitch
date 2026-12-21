"""Design: van livery. The phone number is the headline, like a sign-written van door."""

META = {"palette": "navy / signal yellow / white", "fonts": "Barlow Condensed + Public Sans",
        "sections": ["hero", "proof", "text-a-photo", "services", "reviews", "area"]}
from html import escape as e
from pathlib import Path
from urllib.parse import quote

CSS = (Path(__file__).with_name("livery.css")).read_text()


def render(f):
    tel, shown, first = f["phone"], e(f["phone_display"]), e(f["first_name"])
    sms = f"sms:{tel}" if f.get("mobile") else ""
    r = f.get("reviews") or {}
    services = "".join(f"<div><dt>{e(n)}</dt><dd>{e(d)}</dd></div>" for n, d in f["services"])
    areas = "".join(f"<li>{e(a)}</li>" for a in f["areas"])
    quotes = "".join(f"<figure><blockquote>“{e(q)}”</blockquote><figcaption>{e(w)}</figcaption></figure>"
                     for q, w in r.get("quotes", []))
    proof = ""
    if r:
        proof = f"<b>{e(r['source'])}: rated {e(r['score'])} from {r['count']} reviews.</b> "
    proof += e(f.get("proof", ""))
    text_cta = (f" Not sure what's wrong? <a href=\"{sms}\">Text {first} a photo</a>." if sms else "")
    photo_section = "" if not sms else f"""
<section class="photo"><div class="wrap">
  <div>
    <h2>Boiler showing a fault code?</h2>
    <p>Take a photo of the boiler and its display, then text it to {first}. It helps them see what's going on before coming out.</p>
  </div>
  <div><a class="btn btn-dark" href="{sms}?&body={quote(f'Hi {f["first_name"]}, my boiler is showing: ')}">Text {first} a photo</a></div>
</div></section>"""
    review_section = "" if not quotes else f"""
<section class="reviews"><div class="wrap">
  <h2>From {e(r['source'])}</h2>
  {quotes}
  <a class="more" href="{e(r['url'])}" rel="nofollow">Read all {r['count']} reviews</a>
</div></section>"""
    second = (f'<a class="btn btn-dark" href="{sms}">Text a photo</a>' if sms
              else '<a class="btn btn-dark" href="#area">Areas covered</a>')
    mail = quote(f"Website for {f['name']}")
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{e(f['name'])} | {e(f['headline'].rstrip('.'))} in {e(f['areas'][0])}</title>
<meta name="description" content="{e(f['intro'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;800&family=Public+Sans:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/base.css">
<style>
{CSS}</style>
</head>
<body>

<header class="van">
  <div class="wrap">
    <div class="firm">{e(f['name'])} <small>{e(f['base'])}</small></div>
    <h1>{e(f['headline'])} Ring {first} on</h1>
    <a class="tel" href="tel:{tel}">{shown}</a>
    <p>{e(f['intro'])}{text_cta}</p>
  </div>
</header>

<main>
<div class="proof"><div class="wrap"><p>{proof}</p></div></div>
{photo_section}
<section class="services"><div class="wrap">
  <h2>What {first} does</h2>
  <dl>{services}</dl>
</div></section>
{review_section}
<section class="area" id="area"><div class="wrap">
  <h2>Where {first} works</h2>
  <p>{e(f.get('area_note', ''))} If your town isn't listed, ring and ask.</p>
  <ul>{areas}</ul>
</div></section>
</main>

<footer><div class="wrap">{e(f['legal_name'])} · {shown}{' · <a href="mailto:' + e(f['email']) + '">' + e(f['email']) + '</a>' if f.get('email') else ''}<br>Preview made by Sam Site Pitch. Not the official website of {e(f['legal_name'])}.</div></footer>

<nav class="callbar">
  <a class="btn btn-signal" href="tel:{tel}">Call {first}</a>
  {second}
</nav>

<button class="badge" type="button" aria-controls="pv" aria-expanded="false">Preview by Sam Site Pitch</button>
<div class="card" id="pv" hidden>
  <p>This is a preview Sam made for {e(f['name'])}. Like it? Get in touch.</p>
  <div class="row"><a href="mailto:Sam@samsitepitch.co.uk?subject={mail}">Email Sam</a><button type="button">Close</button></div>
</div>
<script src="../../assets/badge.js" defer></script>
</body>
</html>
"""
