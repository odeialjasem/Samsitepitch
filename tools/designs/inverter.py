"""Design: inverter. A solar inverter whose screen reads 0.0 kW, sitting over a photo of a solar roof.

For solar and electrical firms. Extra facts: photos (hero, fault, street and one per service), topline, fault, feature,
services as [name, text, photo key, points], times, about, members as [name, number], towns, faqs.
"""
from html import escape as e
from pathlib import Path

from designs.parts import (SITE_JS, SKIP_LINK, STOCK_NOTE, badge, callbar, faqs, footer_note, photo, quote_form, site_header)

META = {"palette": "midday yellow / casing white / LCD green / graphite", "fonts": "Chivo + Chivo Mono",
        "sections": ["photo and inverter", "memberships", "likely faults", "solar", "other work", "how long it takes",
                     "about and rating", "questions", "quote form", "areas"]}
CSS = Path(__file__).with_name("inverter.css").read_text()

ZERO = "M6 2h28l-5 6H11zM3 5l6 6v18l-4 4-2-2zM37 5l-6 6v18l4 4 2-2zM3 39l2-2 4 4v18l-6 6zM37 39l-2-2-4 4v18l6 6zM6 68h28l-5-6H11z"
SCREEN = (f'<svg viewBox="0 0 112 70" aria-hidden="true"><path d="{ZERO}"/><path d="M46 60h8v8h-8z"/>'
          f'<path transform="translate(60)" d="{ZERO}"/></svg>')
WEEK = 7


def ul(items):
    return "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def bar(hours):
    """A week drawn as seven days, filled by how long the job takes."""
    return f'<div class="week" aria-hidden="true"><i style="width:{max(hours / (WEEK * 8) * 100, 1):.1f}%"></i></div>'


def render(f):
    tel, shown, r = f["phone"], e(f["phone_display"]), f["reviews"]
    second = f'<a class="btn btn-line" href="#quote">Get a quote</a>'
    fault, feat, times, about = f["fault"], f["feature"], f["times"], f["about"]
    links = [("#faults", "Solar repairs"), ("#work", "What we do"), ("#about", "About"), ("#questions", "Questions"), ("#quote", "Get a quote")]
    work = "".join(f"""
    <article>{photo(f, key, "(min-width:900px) 50vw, 100vw")}
      <h3>{e(name)}</h3><p>{e(text)}</p>{ul(points)}</article>""" for name, text, key, points in f["services"])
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
<body id="top">
{SKIP_LINK}
<div class="topline"><div class="wrap">{"".join(f"<span>{e(t)}</span>" for t in f["topline"])}</div></div>
{site_header(f, links)}
<main id="main">
<section class="hero">
  <div class="say">
    <h1>{e(f['headline'])}</h1>
    <p>{e(f['intro'])}</p>
    <div class="go"><a class="ring" href="tel:{tel}">Call {shown}</a><a class="btn btn-line" href="#quote">Get a quote</a></div>
    <a class="rating" href="{e(r['url'])}" rel="nofollow">Rated {e(r['score'])} from {r['count']} reviews on Which?</a>
  </div>
  <div class="scene">{photo(f, "hero", "(min-width:900px) 58vw, 100vw", eager=True)}
    <div class="unit" role="img" aria-label="A solar inverter with its screen reading 0.0 kilowatts">
      <div class="lcd"><p><span>Output now</span><span>12:40</span></p><div>{SCREEN}<b>kW</b></div><p><span>Today</span><span>0.0 kWh</span></p></div>
      <p class="leds"><span>Grid</span><span class="on">Fault</span></p>
    </div>
  </div>
</section>
<section class="members" aria-label="Memberships"><ul class="wrap">{"".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in f["members"])}</ul></section>

<section class="fault" id="faults"><div class="wrap">
  <div class="pic">{photo(f, "fault", "(min-width:900px) 45vw, 100vw")}</div>
  <div>
    <h2>{e(fault['title'])}</h2>
    <p class="lead">{e(fault['text'])}</p>
    <ol>{"".join(f"<li><span>{e(tag)}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>" for tag, t, d in fault["items"])}</ol>
  </div>
</div></section>

<section class="feature">
  {photo(f, "feature", "100vw")}
  <div class="wrap"><div class="panel"><h2>{e(feat['title'])}</h2><p>{e(feat['text'])}</p>{ul(feat['points'])}
  <a class="btn btn-signal" href="#quote">Ask about solar</a></div></div>
</section>

<section class="work" id="work"><div class="wrap">
  <h2>{e(f['work_title'])}</h2>
  <p class="lead">{e(f['work_text'])}</p>
  <div class="jobs">{work}</div>
</div></section>

<section class="times"><div class="wrap">
  <h2>{e(times['title'])}</h2>
  <ul>{"".join(f'<li><h3>{e(j)}</h3><b>{e(t)}</b>{bar(h)}<p>{e(n)}</p></li>' for j, t, h, n in times["items"])}</ul>
</div></section>

<section class="about" id="about"><div class="wrap">
  <div><h2>{e(about['title'])}</h2>{"".join(f"<p>{e(p)}</p>" for p in about["text"])}</div>
  <a class="score" href="{e(r['url'])}" rel="nofollow"><b>{e(r['score'])}</b><span>out of 5, from {r['count']} customer reviews on Which? Trusted Traders</span><u>Read them on Which?</u></a>
</div></section>

<section class="questions" id="questions"><div class="wrap">
  <div><h2>Things people ask us</h2><p class="lead">{e(f['advice'])}</p><a class="btn btn-line" href="tel:{tel}">Call {shown}</a></div>
  {faqs(f["faqs"])}
</div></section>

<section class="ask" id="quote"><div class="wrap">
  <div><h2>{e(f['ask_title'])}</h2><p class="lead">{e(f['ask_text'])}</p>
    <a class="big" href="tel:{tel}">{shown}</a>
    <address>{e(f['address'])}</address><p>{e(f['hours'])}</p></div>
  {quote_form(f, f["topics"], "What do you need?", f["form_hint"])}
</div></section>

<section class="towns"><div class="wrap">
  <div><h2>Where we work</h2><p class="lead">{e(f['area_note'])}</p>{ul(f['areas'])}</div>
  {photo(f, "street", "(min-width:900px) 50vw, 100vw")}
</div></section>
</main>
<footer><div class="wrap">
  <div><p class="logo">{e(f['name'])}</p><p>{e(f['address'])}</p></div>
  <nav aria-label="Footer">{"".join(f'<a href="{h}">{e(t)}</a>' for h, t in links)}</nav>
  <div><a href="tel:{tel}">{shown}</a><a href="mailto:{e(f['email'])}">{e(f['email'])}</a><p>{e(f['hours'])}</p></div>
  <p class="small">{e(f['legal_name'])}, company {e(f['company_number'])}.<br>{footer_note(f)} {STOCK_NOTE}</p>
</div></footer>
{callbar(f, second)}
{badge(f)}
{SITE_JS}
</body>
</html>
"""
