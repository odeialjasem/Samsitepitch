"""Design: inverter. The hero is a solar inverter whose screen reads 0.0 kW, the moment a customer rings.

For solar and electrical firms. Extra facts: fault (title, text, items), times (title, items of [job, time, note]),
members (list), hours (string).
"""
from html import escape as e
from pathlib import Path

from designs.parts import SKIP_LINK, badge, callbar, footer_note

META = {"palette": "midday yellow / casing white / LCD green / graphite", "fonts": "Chivo + Chivo Mono",
        "sections": ["inverter", "likely faults", "other work", "how long it takes", "members, hours and area"]}
CSS = Path(__file__).with_name("inverter.css").read_text()

ZERO = "M6 2h28l-5 6H11zM3 5l6 6v18l-4 4-2-2zM37 5l-6 6v18l4 4 2-2zM3 39l2-2 4 4v18l-6 6zM37 39l-2-2-4 4v18l6 6zM6 68h28l-5-6H11z"
SCREEN = (f'<svg viewBox="0 0 112 70" aria-hidden="true"><path d="{ZERO}"/><path d="M46 60h8v8h-8z"/>'
          f'<path transform="translate(60)" d="{ZERO}"/></svg>')


def rows(items):
    return "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in items)


def render(f):
    tel, shown, r = f["phone"], e(f["phone_display"]), f.get("reviews") or {}
    second = (f'<a class="btn btn-line" href="sms:{tel}">Text a photo</a>' if f.get("mobile")
              else f'<a class="btn btn-line" href="mailto:{e(f["email"])}">Email</a>' if f.get("email")
              else '<a class="btn btn-line" href="#area">Areas covered</a>')
    fault, times = f["fault"], f.get("times")
    rating = (f'<a class="rating" href="{e(r["url"])}" rel="nofollow">Rated {e(r["score"])} from {r["count"]} reviews on Which?</a>'
              if r else "")
    timing = "" if not times else f"""
<section class="times"><div class="wrap">
  <h2>{e(times['title'])}</h2>
  <ul>{''.join(f'<li><span>{e(j)}</span><b>{e(t)}</b><p>{e(n)}</p></li>' for j, t, n in times['items'])}</ul>
</div></section>"""
    members = "" if not f.get("members") else f'<ul class="members">{"".join(f"<li>{e(m)}</li>" for m in f["members"])}</ul>'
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
<link href="https://fonts.googleapis.com/css2?family=Chivo:wght@400;600;800&family=Chivo+Mono:wght@500&display=swap" rel="stylesheet">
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
    <a class="ring" href="tel:{tel}">{shown}</a>
    {rating}
  </div>
  <div class="unit" role="img" aria-label="A solar inverter with its screen reading 0.0 kilowatts">
    <div class="lcd"><p><span>Output now</span><span>12:40</span></p><div>{SCREEN}<b>kW</b></div><p><span>Today</span><span>0.0 kWh</span></p></div>
    <p class="leds"><span>Grid</span><span class="on">Fault</span></p>
  </div>
</div></header>
<main id="main">
<section class="fault"><div class="wrap">
  <div><h2>{e(fault['title'])}</h2><p>{e(fault['text'])}</p></div>
  <dl>{rows(fault['items'])}</dl>
</div></section>
<section class="work"><div class="wrap">
  <h2>We’re electricians first</h2>
  <dl>{rows(f['services'])}</dl>
</div></section>{timing}
<section class="area" id="area"><div class="wrap">
  <div><h2>Where to find us</h2>
  <p>{e(f.get('area_note', ''))}</p>{hours}
  <a class="big" href="tel:{tel}">{shown}</a></div>
  {members}
</div></section>
</main>
<footer><div class="wrap">{e(f['legal_name'])} · {shown}<br>{footer_note(f)}</div></footer>
{callbar(f, second)}
{badge(f)}
</body>
</html>
"""
