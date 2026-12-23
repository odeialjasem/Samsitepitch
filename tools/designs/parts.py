"""Parts every design must include. Designs call these, never hand-write them."""
from html import escape as e
from urllib.parse import quote


def callbar(f, second):
    return (f'<nav class="callbar" aria-label="Quick contact"><a class="btn btn-signal" href="tel:{f["phone"]}">'
            f'Call {e(f["first_name"])}</a>{second}</nav>')


def badge(f):
    subject = quote("A website for my business" if f.get("example") else "Website for " + f["name"])
    words = "This is an example. The firm is made up. Want one like it for yours?" if f.get("example") else f"This is a preview Sam made for {e(f['name'])}. Like it? Get in touch."
    return f"""<button class="badge" type="button" aria-controls="pv" aria-expanded="false">Preview by Sam Site Pitch</button>
<div class="card" id="pv" role="dialog" aria-label="About this preview" hidden>
  <p>{words}</p>
  <div class="row"><a href="mailto:Sam@samsitepitch.co.uk?subject={subject}">Email Sam</a><button type="button" class="shut">Close</button></div>
  <div class="visits"><p>No cookies here. I count visits and call or text taps, only to make previews better. <a href="../../#privacy">How it works</a></p>
  <button type="button" class="nocount">Don't count me</button><p role="status"></p></div>
</div>
<script src="../../assets/badge.js" defer></script>"""


VISITS = '<button type="button" class="open-visits" aria-controls="pv">Cookies and visits</button>.'


def footer_note(f):
    if f.get("example"):
        return 'An example made by Sam Site Pitch. Not the official website of a real firm. <a href="../../">See who Sam is</a>. <a href="../../#privacy">Privacy</a>. ' + VISITS
    return (f"Preview made by Sam Site Pitch. Not the official website of {e(f['legal_name'])}. "
            '<a href="../../#privacy">Privacy, and how to have this taken down</a>. ' + VISITS)


SKIP_LINK = '<a class="skip" href="#main">Skip to main content</a>'


def photo(f, key, sizes="100vw", eager=False, cls=""):
    """A library photo named in facts["photos"]. build.py copies the file and images.py adds the srcset."""
    p = f["photos"][key]
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="img/{p["file"]}" alt="{e(p["alt"])}" sizes="{sizes}" {load}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>'


def site_header(f, links, logo=None):
    """Sticky bar: name, menu and call button. `links` is a list of (href, label)."""
    items = "".join(f'<a href="{h}">{e(t)}</a>' for h, t in links)
    return (f'<header class="bar"><div class="wrap"><a class="logo" href="#top">{logo or e(f["name"])}</a>'
            f'<nav class="links" aria-label="Main">{items}</nav>'
            f'<a class="btn btn-signal bar-call" href="tel:{f["phone"]}">{e(f["phone_display"])}</a>'
            f'<details class="menu"><summary>Menu</summary><nav aria-label="Menu">{items}</nav></details></div></header>')


def faqs(items):
    return '<div class="faqs">' + "".join(
        f"<details{' open' if i == 0 else ''}><summary>{e(q)}</summary><p>{e(a)}</p></details>" for i, (q, a) in enumerate(items)) + "</div>"


def quote_form(f, topics, label="What's it about?", hint="What's going on?"):
    """Opens the visitor's own email app with the message written. Nothing is stored or sent by the page."""
    if not f.get("email"):
        return ""
    opts = '<option value="">Choose one</option>' + "".join(f"<option>{e(t)}</option>" for t in topics)
    return f"""<form class="quote" data-to="{e(f['email'])}" action="mailto:{e(f['email'])}" method="post" enctype="text/plain">
  <label>Your name<input name="Name" autocomplete="name" spellcheck="false" required></label>
  <label>Phone<input name="Phone" type="tel" autocomplete="tel" required></label>
  <label>Postcode (optional)<input name="Postcode" autocomplete="postal-code"></label>
  <label>{e(label)}<select name="Job">{opts}</select></label>
  <label class="wide">{e(hint)} (optional)<textarea name="Message" rows="4"></textarea></label>
  <button class="btn btn-signal wide" type="submit">Write my email</button>
  <p class="wide">This opens your email app with everything filled in. You press send. Nothing is saved on this page.</p>
</form>"""


STOCK_NOTE = "Photos are stock pictures for this preview. Your own jobs would go here."
SITE_JS = '<script src="../../assets/site.js" defer></script>'
