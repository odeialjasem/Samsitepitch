"""Checks every generated page must pass. build.py runs these after writing a page."""
import os
import re

REQUIRED = {
    "call bar": r'<nav class="callbar"[^>]*>\s*<a[^>]+href="tel:',
    "preview badge": r'class="badge"[^>]*>Preview by Sam Site Pitch<',
    "not-official note": r"Not the official website of",
    "noindex": r'<meta name="robots" content="noindex">',
}


def static(html):
    return [f"missing {name}" for name, rx in REQUIRED.items() if not re.search(rx, html)] + no_schema(html) + wellformed(html)


def first_screen(path, width=360, limit=600):
    """A tel: link must sit in the first `limit` px at `width`, ignoring the fixed call bar."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return ["playwright not installed: first-screen check skipped"]
    with sync_playwright() as p:
        b = p.chromium.launch(headless=not os.environ.get("DISPLAY"))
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


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
OPTIONAL_END = {"p", "li", "dt", "dd", "option", "tr", "td", "th", "thead", "tbody", "tfoot", "html", "head", "body"}


def wellformed(html):
    """Mismatched or unclosed tags (ignoring ones HTML lets you leave open) and duplicate ids."""
    from html.parser import HTMLParser

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.stack, self.out, self.ids = [], [], {}

        def handle_starttag(self, tag, attrs):
            for k, v in attrs:
                if k == "id" and v:
                    self.ids[v] = self.ids.get(v, 0) + 1
            if tag not in VOID:
                self.stack.append((tag, self.getpos()[0]))

        def handle_startendtag(self, tag, attrs):
            self.handle_starttag(tag, attrs)
            if tag not in VOID:
                self.stack.pop()

        def handle_endtag(self, tag):
            if tag in VOID:
                return
            if not any(t == tag for t, _ in self.stack):
                self.out.append(f"stray </{tag}> on line {self.getpos()[0]}")
                return
            while self.stack:
                t, line = self.stack.pop()
                if t == tag:
                    break
                if t not in OPTIONAL_END:
                    self.out.append(f"<{t}> on line {line} closed by </{tag}> on line {self.getpos()[0]}")

    p = P()
    p.feed(html)
    p.close()
    p.out += [f"<{t}> on line {line} never closed" for t, line in p.stack if t not in OPTIONAL_END]
    p.out += [f"duplicate id \"{i}\" ({n}x)" for i, n in p.ids.items() if n > 1]
    return p.out
