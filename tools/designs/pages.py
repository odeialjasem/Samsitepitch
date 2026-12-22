"""Fills a one-off page design: <design>.html, .css and .js, with {{key}} for each fact. Used by layers and joblist."""
import re
from html import escape as e
from pathlib import Path

from designs.parts import SITE_JS, SKIP_LINK, STOCK_NOTE, badge, footer_note, photo, quote_form
from designs.reviews import STAR, from_facts
from fonts import head as fonts_head


def rate(f, cls=""):
    """The source's own overall rating, with the stars drawn to the exact fraction."""
    r = f.get("reviews") or {}
    if not r.get("score"):
        return ""
    return (f'<section class="rate{cls}" aria-label="Rating"><p><b>{e(r["score"])}</b><span class="stars" aria-hidden="true"><span>{STAR * 5}</span>'
            f'<span class="lit" style="width:{float(r["score"]) * 20:.1f}%">{STAR * 5}</span></span>out of 5</p>'
            f'<a href="{e(r["url"])}" rel="nofollow">{r["count"]} reviews on {e(r["short"])}</a></section>')


def number(x):
    return f'<a href="tel:{x.replace(" ", "")}">{x}</a>' if x.replace(" ", "").isdigit() and len(x) > 9 else e(x)


def who(f):
    a = f["about"]
    facts = "".join(f'<li><b>{number(x)}</b>{e(y)}</li>' for x, y in a["facts"])
    return (f'<section class="who in" id="about"><div><h2>{e(a["title"])}</h2></div><div>{"".join(f"<p>{e(p)}</p>" for p in a["text"])}</div>'
            f'<div class="full"><ul>{facts}</ul></div></section>')


def page(f, design, fonts, extra):
    here = Path(__file__).parent
    html, css, js = ((here / f"{design}.{k}").read_text() for k in ("html", "css", "js"))
    button, card = badge(f).split("\n", 1)
    mail = f'<a href="mailto:{e(f["email"])}">{e(f["email"])}</a>' if f.get("email") else ""
    small = f"{e(f['legal_name'])}, company {e(f['company_number'])}. {footer_note(f)} {STOCK_NOTE}"
    form = quote_form(f, f["topics"], "What do you need?", f["form_hint"]).replace('class="quote"', 'class="quote g"')
    v = {"name": e(f.get("logo") or f["name"]), "first": e(f["first_name"]), "phone": f["phone"], "shown": e(f["phone_display"]), "headline": e(f["headline"]), "intro": e(f["intro"]),
         "rate": rate(f), "who": who(f), "reviews": from_facts(f), "form": form, "badge": button, "card": card, "ask_title": e(f["ask_title"]),
         "footer": f'<footer class="in"><b>{e(f["name"])}</b><span>{e(", ".join(f["areas"]))}</span><a href="tel:{f["phone"]}">{e(f["phone_display"])}</a>{mail}<p class="small">{small}</p></footer>', **extra}

    def fill(m):
        k = m[1]
        if k.startswith("photo:"):
            _, key, *cls = k.split(":")
            return photo(f, key, f["photos"][key].get("sizes", "100vw"), eager=key == "hero", cls=" ".join(cls))
        return v[k]
    body = re.sub(r"\{\{([\w:]+)\}\}", fill, html)
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{e(f['name'])} | {e(f['trade'])} in {e(f['base'])}</title>
<meta name="description" content="{e(f['headline'])} {e(f['summary'])}">
{fonts_head(fonts)}<style>
{css}</style>
</head>
<body id="top">
{SKIP_LINK}
{body}{SITE_JS}
<script>
{js}</script>
</body>
</html>
"""
