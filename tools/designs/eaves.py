"""Design: eaves. The page is a house: a slate roof across the top with each part tappable, the details on the wall below.

For roofers. `spots` matches `services` in order: tiles, flat, window, chimney, gutter, solar.
Optional facts: promises (list), hours (list of [day, time]), rating_only.
"""
from html import escape as e
from pathlib import Path

from designs.parts import SKIP_LINK, badge, callbar, footer_note

META = {"palette": "sky / heather slate / lead / brick / render white", "fonts": "Besley + Instrument Sans",
        "sections": ["roof", "services on the wall", "promises", "reviews", "hours and area"]}
CSS = Path(__file__).with_name("eaves.css").read_text()

CHIMNEY = """<svg class="chimney" viewBox="0 0 120 170" aria-hidden="true"><defs><pattern id="bk" width="24" height="16" patternUnits="userSpaceOnUse"><path fill="#8d4a38" d="M0 0h24v16H0z"/><path fill="#9a5542" d="M0 0h11v7H0zM18 8h6v7h-6zM0 8h5v7H0z"/><path stroke="#c9b3a6" d="M0 7.5h24M0 15.5h24M11.5 0v7M5.500 8v7M17.500 8v7"/></pattern></defs>
<path fill="#a9593f" d="M28 4h22l3 30H25zM70 4h22l3 30H67z"/><path fill="#86432f" d="M26 4h26v5H26zM68 4h26v5H68z"/><path fill="#7a4232" d="M8 34h104v10H8z"/><path fill="url(#bk)" d="M14 44h92v110H14z"/><path fill="#7c848c" d="M8 146l6-10h92l6 10v24H8z"/><path stroke="#5f676f" d="M8 146h104" fill="none"/></svg>"""


def render(f):
    tel, shown, r = f["phone"], e(f["phone_display"]), f.get("reviews") or {}
    second = (f'<a class="btn btn-line" href="sms:{tel}">Text a photo</a>' if f.get("mobile")
              else f'<a class="btn btn-line" href="mailto:{e(f["email"])}">Email a photo</a>' if f.get("email")
              else '<a class="btn btn-line" href="#area">Areas covered</a>')
    pairs = list(zip(f["services"], f["spots"]))
    tags = "".join(f'<li class="at-{s}"><a href="#{s}">{e(n)}</a></li>' for (n, _), s in pairs)
    wall = "".join(f'<div id="{s}"><dt>{e(n)}</dt><dd>{e(d)}</dd></div>' for (n, d), s in pairs)
    rating = (f'<a class="rating" href="{e(r["url"])}" rel="nofollow">Rated {e(r["score"])} from {r["count"]} reviews on Which?</a>'
              if r else "")
    promises = "" if not f.get("promises") else f"""
<section class="promises"><div class="wrap">
  <h2>Before anyone goes up a ladder</h2>
  <ul>{''.join(f'<li>{e(p)}</li>' for p in f['promises'])}</ul>
</div></section>"""
    quotes = "" if not r.get("quotes") else f"""
<section class="reviews"><div class="wrap">
  <h2>What customers said</h2>
  {''.join(f'<figure><blockquote>“{e(t, quote=False)}”</blockquote><figcaption>{e(w)}</figcaption></figure>' for t, w in r['quotes'])}
</div></section>"""
    hours = "" if not f.get("hours") else ("<table><caption>Opening hours</caption>" + "".join(
        f'<tr><th scope="row">{e(d)}</th><td>{e(t)}</td></tr>' for d, t in f["hours"]) + "</table>")
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{e(f['name'])} | Roofers in {e(f['base'])}</title>
<meta name="description" content="{e(f['headline'])} {e(f['intro'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Besley:wght@700&family=Instrument+Sans:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/base.css">
<style>
{CSS}</style>
</head>
<body>
{SKIP_LINK}
<header>
  <div class="wrap sky">
    <p class="firm">{e(f['name'])}, {e(f['base'])}</p>
    <h1>{e(f['headline'])}</h1>
    <p class="intro">{e(f['intro'])}</p>
    <a class="ring" href="tel:{tel}">{shown}</a>
    {rating}
  </div>
  <div class="roof">
    <div class="wrap">{CHIMNEY}
      <span class="velux" aria-hidden="true"></span><span class="panels" aria-hidden="true"></span><span class="dormer" aria-hidden="true"></span>
      <ul aria-label="Parts of the roof">{tags}</ul>
    </div>
  </div>
  <div class="gutter" aria-hidden="true"></div>
</header>
<main id="main">
<section class="wall"><div class="wrap">
  <h2>What needs doing?</h2>
  <dl>{wall}</dl>
</div></section>{promises}{quotes}
<section class="area" id="area"><div class="wrap">
  <div><h2>Where we work</h2>
  <p>{e(f.get('area_note', ''))}</p>
  <a class="big" href="tel:{tel}">{shown}</a></div>
  {hours}
</div></section>
</main>
<footer><div class="wrap">{e(f['legal_name'])} · {shown}<br>{footer_note(f)}</div></footer>
{callbar(f, second)}
{badge(f)}
</body>
</html>
"""
