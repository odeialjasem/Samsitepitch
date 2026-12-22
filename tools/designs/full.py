"""Sections shared by the full-site designs. A design supplies its hero, one section of its own, an order and a stylesheet.

Facts used: topline [2], address, hours (text or [[day, time]]), areas, area_note, photos {key: {file, alt}}, members [[a, b]],
explain {title, text, items [[title, text]]}, work_title, work_text, services [[name, text, photo key, [points]]],
reviews {score, count, url, quotes [[text, who]]}, about {title, text [], facts []}, advice, faqs [[q, a]], ask_title, ask_text,
topics [], form_hint, links {"#help": "Menu name"} to rename a menu item. With a rating but no quotes, the reviews section is left out.
"""
from html import escape as e
from pathlib import Path

from fonts import head as fonts_head
from designs.parts import SITE_JS, SKIP_LINK, STOCK_NOTE, badge, callbar, faqs, footer_note, photo, quote_form, site_header

BASE = Path(__file__).with_name("full.css").read_text()


def ul(items, cls=""):
    return f'<ul{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def css(design):
    return BASE + Path(__file__).with_name(design + ".css").read_text()


def recolour(f):
    """Optional facts["colours"] ({"--brand": "#..."}), so two demos on one design don't look the same."""
    c = f.get("colours")
    return ":root{" + ";".join(f"{k}:{v}" for k, v in c.items()) + "}\n" if c else ""


def rating(f):
    r = f.get("reviews")
    return "" if not r or not r.get("score") else (f'<a class="rating" href="{e(r["url"])}" rel="nofollow">Rated {e(r["score"])} from {r["count"]} reviews on '
                             f'{e(r.get("short", "Which?"))}</a>')


def say(f, call=None):
    return f"""<div class="say"><h1>{e(f['headline'])}</h1><p>{e(f['intro'])}</p>
    <div class="go"><a class="ring" href="tel:{f['phone']}">{e(call or 'Call ' + f['phone_display'])}</a><a class="btn btn-line" href="#quote">Get a quote</a></div>
    {rating(f)}</div>"""


def members(f):
    return ('<section class="members" aria-label="Memberships"><ul class="wrap">'
            + "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in f["members"]) + "</ul></section>")


def explain(f):
    x = f["explain"]
    items = "".join(f"<li><h3>{e(t)}</h3><p>{e(d)}</p></li>" for t, d in x["items"])
    return f"""<section class="explain" id="help"><div class="wrap">
  <div>{photo(f, "explain", "(min-width:900px) 45vw, 100vw")}</div>
  <div><h2>{e(x['title'])}</h2><p class="lead">{e(x['text'])}</p><ol>{items}</ol></div>
</div></section>"""


def work(f, ids=None):
    cards = "".join(f"""
    <article{f' id="{ids[i]}"' if ids else ''}>{photo(f, key, "(min-width:900px) 50vw, 100vw")}
      <div><h3>{e(name)}</h3><p>{e(text)}</p>{ul(points)}</div></article>""" for i, (name, text, key, points) in enumerate(f["services"]))
    return f"""<section class="work" id="work"><div class="wrap">
  <h2>{e(f['work_title'])}</h2><p class="lead">{e(f['work_text'])}</p>
  <div class="jobs">{cards}</div>
</div></section>"""


def reviews(f, title="What customers say"):
    r = f.get("reviews")
    if not r or not r.get("quotes"):
        return ""
    figs = "".join(f"<figure><blockquote>“{e(t, quote=False)}”</blockquote><figcaption>{e(w)}</figcaption></figure>" for t, w in r["quotes"])
    return f"""<section class="reviews" id="reviews"><div class="wrap"><h2>{e(title)}</h2>
  <div class="quotes">{figs}</div>
  <a class="more" href="{e(r['url'])}" rel="nofollow">{f"See all {r['count']} reviews on" if r.get('count') else "Read more on"} {e(r.get('short', 'Which?'))}</a>
</div></section>"""


def about(f):
    a = f["about"]
    return f"""<section class="about" id="about"><div class="wrap">
  <div><h2>{e(a['title'])}</h2>{"".join(f"<p>{e(p)}</p>" for p in a["text"])}</div>{ul(a["facts"], "facts")}
</div></section>"""


def questions(f):
    return f"""<section class="questions" id="questions"><div class="wrap">
  <div><h2>Things people ask</h2><p class="lead">{e(f['advice'])}</p><a class="btn btn-line" href="tel:{f['phone']}">Call {e(f['phone_display'])}</a></div>
  {faqs(f["faqs"])}
</div></section>"""


def hours(f):
    h = f.get("hours")
    if not h:
        return ""
    return f"<p>{e(h)}</p>" if isinstance(h, str) else "<table>" + "".join(
        f'<tr><th scope="row">{e(d)}</th><td>{e(t)}</td></tr>' for d, t in h) + "</table>"


def ask(f):
    addr = f"<address>{e(f['address'])}</address>" if f.get("address") else ""
    return f"""<section class="ask" id="quote"><div class="wrap">
  <div><h2>{e(f['ask_title'])}</h2><p class="lead">{e(f['ask_text'])}</p>
    <a class="big" href="tel:{f['phone']}">{e(f['phone_display'])}</a>{addr}{hours(f)}</div>
  {quote_form(f, f["topics"], "What do you need?", f["form_hint"])}
</div></section>"""


def towns(f, title="Where we work"):
    return f"""<section class="towns" id="area"><div class="wrap">
  <div><h2>{e(title)}</h2><p class="lead">{e(f['area_note'])}</p>{ul(f['areas']) if len(f['areas']) > 1 else ''}</div>
  {photo(f, "street", "(min-width:900px) 50vw, 100vw")}
</div></section>"""


def page(f, design, fonts, links, hero, sections):
    """`fonts` is the Google Fonts family query. `sections` is a list of HTML strings in page order."""
    names = f.get("links", {})
    links = [(h, names.get(h, t)) for h, t in links if h != "#reviews" or (f.get("reviews") or {}).get("quotes")]
    shown = e(f["phone_display"])
    second = f'<a class="btn btn-line" href="sms:{f["phone"]}">Text a photo</a>' if f.get("mobile") else '<a class="btn btn-line" href="#quote">Get a quote</a>'
    top = "".join(f"<span>{e(t)}</span>" for t in f["topline"])
    where = f"<p>{e(f['address'])}</p>" if f.get("address") else f"<p>{e(f['base'])}</p>"
    mail = f'<a href="mailto:{e(f["email"])}">{e(f["email"])}</a>' if f.get("email") else ""
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{'Example website for ' + f['example'] + ', by Sam Site Pitch' if f.get('example') else e(f['name']) + ' | ' + e(f['trade']) + ' in ' + e(f['base'])}</title>
<meta name="description" content="{'A made-up firm, so you can click round a whole site. ' if f.get('example') else ''}{e(f['headline'])} {e(f['intro'])}">
{fonts_head(fonts)}<style>
{css(design)}{recolour(f)}</style>
</head>
<body id="top">
{SKIP_LINK}
<div class="topline" role="region" aria-label="At a glance"><div class="wrap">{top}</div></div>
{site_header(f, links, e(f["logo"]) if f.get("logo") else None)}
<main id="main">
{hero}
{chr(10).join(sections)}
</main>
<footer><div class="wrap">
  <div><p class="logo">{e(f['name'])}</p>{where}</div>
  <nav aria-label="Footer">{"".join(f'<a href="{h}">{e(t)}</a>' for h, t in links)}</nav>
  <div><a href="tel:{f['phone']}">{shown}</a>{mail}</div>
  <p class="small">{e(f['legal_name'])}{', company ' + e(f['company_number']) if f.get('company_number') else ''}.<br>{footer_note(f)} {STOCK_NOTE}</p>
</div></footer>
{callbar(f, second)}
{badge(f)}
{SITE_JS}
</body>
</html>
"""
