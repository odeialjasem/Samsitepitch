"""Design: merchant counter. Services read like a trade-counter board, each line ending in what to ask for."""
from html import escape as e
from pathlib import Path

from designs.parts import SKIP_LINK, badge, callbar, footer_note

META = {"palette": "galvanised grey / merchant green / brass / ink", "fonts": "Archivo (expanded) + IBM Plex Sans",
        "sections": ["hero", "counter board", "reviews", "area"]}
CSS = Path(__file__).with_name("counter.css").read_text()


def render(f):
    tel, shown, first = f["phone"], e(f["phone_display"]), e(f["first_name"])
    sms = f"sms:{tel}" if f.get("mobile") else ""
    r = f.get("reviews") or {}
    second = f'<a class="btn btn-line" href="{sms}">Text a photo</a>' if sms else '<a class="btn btn-line" href="#area">Areas covered</a>'
    board = "".join(f'<li><h3>{e(n)}</h3><span aria-hidden="true"></span><p>{e(d)}</p></li>' for n, d in f["services"])
    rating = (f'<p class="rating"><b>{e(r["score"])}</b> from {r["count"]} reviews on {e(r["source"])}</p>' if r else "")
    quotes = "".join(f"<figure><blockquote>“{e(q)}”</blockquote><figcaption>{e(w)}</figcaption></figure>"
                     for q, w in r.get("quotes", []))
    reviews = "" if not quotes else f"""
<section class="reviews"><div class="wrap">
  <h2>From the customers</h2><div class="quotes">{quotes}</div>
  <a class="more" href="{e(r['url'])}" rel="nofollow">All {r['count']} reviews on {e(r['source'])}</a>
</div></section>"""
    proof = f'<p class="proof">{e(f["proof"])}</p>' if f.get("proof") else ""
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
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@125,800&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/base.css">
<style>
{CSS}</style>
</head>
<body>
{SKIP_LINK}
<main id="main">
<section class="hero"><div class="wrap">
  <p class="name">{e(f['name'])}</p>
  <h1>{e(f['headline'])}</h1>
  <p class="intro">{e(f['intro'])}</p>
  {rating}
  <div class="actions"><a class="btn btn-go" href="tel:{tel}">Call {first} · {shown}</a>{second}</div>
</div></section>
<section class="board"><div class="wrap">
  <h2>On the counter</h2>
  <ul>{board}</ul>
  {proof}
</div></section>
{reviews}
<section class="area" id="area"><div class="wrap">
  <h2>Where {first} works</h2>
  <p>{e(f.get('area_note', ''))} Not on the list? Ring and ask.</p>
  <p class="towns">{' · '.join(e(a) for a in f['areas'])}</p>
</div></section>
</main>
<footer><div class="wrap">{e(f['legal_name'])} · {shown}<br>{footer_note(f)}</div></footer>
{callbar(f, second)}
{badge(f)}
</body>
</html>
"""
