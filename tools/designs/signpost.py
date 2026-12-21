"""Design: signpost. The areas covered sit on a UK primary-route direction sign, the way a driver reads them."""
from html import escape as e
from pathlib import Path

from designs.parts import SKIP_LINK, badge, callbar, footer_note

META = {"palette": "route green / route yellow / white / tarmac", "fonts": "Overpass + Atkinson Hyperlegible",
        "sections": ["hero+sign", "services", "reviews", "contact"]}
CSS = Path(__file__).with_name("signpost.css").read_text()


def render(f):
    tel, shown, first = f["phone"], e(f["phone_display"]), e(f["first_name"])
    sms = f"sms:{tel}" if f.get("mobile") else ""
    r = f.get("reviews") or {}
    second = f'<a class="btn btn-plain" href="{sms}">Text a photo</a>' if sms else '<a class="btn btn-plain" href="#services">See services</a>'
    towns = "".join(f"<li>{e(a)}</li>" for a in f["areas"])
    services = "".join(f"<li><h3>{e(n)}</h3><p>{e(d)}</p></li>" for n, d in f["services"])
    quotes = "".join(f"<figure><blockquote>“{e(q)}”</blockquote><figcaption>{e(w)}</figcaption></figure>"
                     for q, w in r.get("quotes", []))
    reviews = "" if not quotes else f"""
<section class="reviews"><div class="wrap">
  <h2>{e(r['score']) + ' from ' + str(r['count']) + ' reviews on ' + e(r['source']) if r.get('score') else 'What customers told ' + e(r['source'])}</h2>{quotes}
  <a class="more" href="{e(r['url'])}" rel="nofollow">Read them all</a>
</div></section>"""
    proof = f"<p class=\"proof\">{e(f['proof'])}</p>" if f.get("proof") else ""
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
<link href="https://fonts.googleapis.com/css2?family=Overpass:wght@800&family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/base.css">
<style>
{CSS}</style>
</head>
<body>
{SKIP_LINK}
<header class="top"><div class="wrap"><b>{e(f['name'])}</b><a href="tel:{tel}">{shown}</a></div></header>
<main id="main">
<section class="hero"><div class="wrap">
  <div>
    <h1>{e(f['headline'])}</h1>
    <p>{e(f['intro'])}</p>
    <div class="actions"><a class="btn btn-signal" href="tel:{tel}">Call {first}</a>{second}</div>
  </div>
  <div class="sign" role="group" aria-label="Areas covered">
    <p class="route">{e(f['name'])}</p>
    <ul>{towns}</ul>
  </div>
</div></section>
<section class="services" id="services"><div class="wrap">
  <h2>What {first} can sort out</h2>
  <ul>{services}</ul>
  {proof}
</div></section>
{reviews}
<section class="contact"><div class="wrap">
  <h2>{e(f.get('area_note', ''))}</h2>
  <p>Town not on the sign? Ring and ask.</p>
  <a class="big" href="tel:{tel}">{shown}</a>
</div></section>
</main>
<footer><div class="wrap">{e(f['legal_name'])} · {shown}<br>{footer_note(f)}</div></footer>
{callbar(f, second)}
{badge(f)}
</body>
</html>
"""
