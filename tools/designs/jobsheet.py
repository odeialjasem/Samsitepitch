"""Design: job sheet. A ruled sheet in the hero holds the facts a customer needs.

Optional facts: lines, a list of [label, number, number as shown], when a firm has more than one phone line;
after_hours, [button text, number], which replaces the second button.
"""
from html import escape as e
from pathlib import Path
from urllib.parse import quote

from designs.parts import SKIP_LINK, badge, callbar, footer_note

META = {"palette": "white / carbon blue / stamp red", "fonts": "Familjen Grotesk + Source Sans 3",
        "sections": ["hero+sheet", "services", "reviews", "area"]}
CSS = Path(__file__).with_name("jobsheet.css").read_text()


def render(f):
    tel, shown, first = f["phone"], e(f["phone_display"]), e(f["first_name"])
    sms = f"sms:{tel}" if f.get("mobile") else ""
    r = f.get("reviews") or {}
    rows = [(e(k), f'<a href="tel:{n}">{e(s)}</a>') for k, n, s in f.get("lines") or [("Call", tel, f["phone_display"])]]
    if f.get("trade"):
        rows.append(("Engineer", f"{first}, {e(f['trade'])}"))
    rows.append(("Areas", e(", ".join(f["areas"]))))
    if r:
        rows.append(("Reviews", f"{e(r['score'])} from {r['count']} on {e(r['source'])}"))
    if f.get("proof"):
        rows.append(("Quotes", e(f["proof"])))
    sheet = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)
    services = "".join(f"<li><div><h3>{e(n)}</h3><p>{e(d)}</p></div></li>" for n, d in f["services"])
    quotes = "".join(f"<figure><blockquote>“{e(q)}”</blockquote><figcaption>{e(w)}</figcaption></figure>"
                     for q, w in r.get("quotes", []))
    reviews = "" if not quotes else f"""
<section class="reviews"><div class="wrap">
  <h2>What customers say</h2>{quotes}
  <a class="more" href="{e(r['url'])}" rel="nofollow">Read all {r['count']} reviews on {e(r['source'])}</a>
</div></section>"""
    second = f'<a class="btn btn-dark" href="{sms}">Text a photo</a>' if sms else '<a class="btn btn-dark" href="#area">Areas covered</a>'
    if f.get("after_hours"):
        label, number = f["after_hours"]
        second = f'<a class="btn btn-dark" href="tel:{number}">{e(label)}</a>'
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
<link href="https://fonts.googleapis.com/css2?family=Familjen+Grotesk:wght@700&family=Source+Sans+3:wght@400;600&display=swap" rel="stylesheet">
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
  <div class="sheet"><h2>{e(f['name'])}</h2><dl>{sheet}</dl></div>
</div></section>
<section class="services"><div class="wrap">
  <h2>Jobs {first} takes on</h2>
  <ol>{services}</ol>
</div></section>
{reviews}
<section class="area" id="area"><div class="wrap">
  <h2>Areas covered</h2>
  <p>{e(f.get('area_note', ''))} If your town isn't listed, ring and ask.</p>
  <ul>{''.join(f'<li>{e(a)}</li>' for a in f['areas'])}</ul>
</div></section>
</main>
<footer><div class="wrap">{e(f['legal_name'])} · {shown}<br>{footer_note(f)}</div></footer>
{callbar(f, second)}
{badge(f)}
</body>
</html>
"""
