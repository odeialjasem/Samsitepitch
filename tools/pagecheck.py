"""Checks every generated page must pass. build.py runs these after writing a page."""
import re

REQUIRED = {
    "call bar": r'<nav class="callbar"[^>]*>\s*<a[^>]+href="tel:',
    "preview badge": r'class="badge"[^>]*>Preview by Sam Site Pitch<',
    "not-official note": r"Not the official website of",
    "noindex": r'<meta name="robots" content="noindex">',
}


def static(html):
    return [f"missing {name}" for name, rx in REQUIRED.items() if not re.search(rx, html)] + no_schema(html)


def first_screen(path, width=360, limit=600):
    """A tel: link must sit in the first `limit` px at `width`, ignoring the fixed call bar."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return ["playwright not installed: first-screen check skipped"]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": width, "height": 800}, is_mobile=True)
        pg.goto(path.resolve().as_uri())
        top = pg.evaluate("""() => Math.min(...[...document.querySelectorAll('a[href^="tel:"]')]
            .filter(a => !a.closest('.callbar') && a.offsetParent)
            .map(a => a.getBoundingClientRect().top), Infinity)""")
        b.close()
    return [] if top < limit else [f"no call link in the first {limit}px at {width}px (first one at {top:.0f}px)"]


def no_schema(html):
    """Previews must not publish structured data about a business we don't represent."""
    return ["has ld+json schema (add it only when the client goes live)"] if "application/ld+json" in html else []
