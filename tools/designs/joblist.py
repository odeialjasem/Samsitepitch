"""Design: joblist. Tick the jobs you see on the way down the house; the bar keeps the list and writes what to say.

For a firm with several trades. Extra facts: summary, about.facts as [[bold, text]], call_questions [[question, answer]].
"""
from html import escape as e

from designs import pages

META = {"palette": "slate / brick / window white / smoke glass", "fonts": "Hanken Grotesk",
        "sections": ["house with tappable faults", "six trades with tick boxes", "who they are", "how a call might go", "your list", "quote form"]}
JOBS = [("Door that sticks", "a door that sticks"), ("Cracked tile", "a cracked tile"), ("Loose gutter", "a loose gutter"), ("Patch of plaster", "a patch of plaster"),
        ("Skirting to fit", "some skirting to fit"), ("Room to paint", "a room to paint"), ("Slipped slates", "some slipped slates"), ("Stain on the ceiling", "a stain on the ceiling"), ("Cracked wall", "a cracked wall")]


def render(f):
    a, _, b = e(f["headline"]).partition(". ")
    return pages.page(f, "joblist", "family=Hanken+Grotesk:wght@300;400;600;700", {
        "headline": f"{a}. <br>{b}", "rate": pages.rate(f, " g"),
        "intro": f'<span class="w">{e(f["intro"])}</span><span class="n">{e(f["intro_phone"])}</span>',
        "ask": "".join(f'<button type="button" data-a="{e(y)}">{e(x)}</button>' for x, y in f["call_questions"]),
        "plain": "".join(f"<p><b>{e(x)}</b> {e(y)}</p>" for x, y in f["call_questions"]),
        "picks": "".join(f'<label class="tick"><input type="checkbox" value="{v}">{t}</label>' for t, v in JOBS)})
