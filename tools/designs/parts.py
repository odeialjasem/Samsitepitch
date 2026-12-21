"""Parts every design must include. Designs call these, never hand-write them."""
from html import escape as e
from urllib.parse import quote


def callbar(f, second):
    return (f'<nav class="callbar" aria-label="Quick contact"><a class="btn btn-signal" href="tel:{f["phone"]}">'
            f'Call {e(f["first_name"])}</a>{second}</nav>')


def badge(f):
    subject = quote("Website for " + f["name"])
    return f"""<button class="badge" type="button" aria-controls="pv" aria-expanded="false">Preview by Sam Site Pitch</button>
<div class="card" id="pv" role="dialog" aria-label="About this preview" hidden>
  <p>This is a preview Sam made for {e(f['name'])}. Like it? Get in touch.</p>
  <div class="row"><a href="mailto:Sam@samsitepitch.co.uk?subject={subject}">Email Sam</a><button type="button">Close</button></div>
</div>
<script src="../../assets/badge.js" defer></script>"""


def footer_note(f):
    return f"Preview made by Sam Site Pitch. Not the official website of {e(f['legal_name'])}."


SKIP_LINK = '<a class="skip" href="#main">Skip to main content</a>'
