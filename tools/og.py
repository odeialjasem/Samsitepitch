"""Add link-preview tags, an og.jpg screenshot, a monogram favicon, a home-screen icon and the status bar colour to demo pages.

  python3 tools/og.py [slug ...]      # all demos if none given; safe to re-run
"""
import os
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://samsitepitch.co.uk"
SKIP = {"and", "&", "the", "of", "ltd", "limited", "llp"}


def monogram(name):
    words = [w for w in re.findall(r"[A-Za-z]+(?:'s)?", name) if w.lower() not in SKIP]
    if words and words[0].isupper() and len(words[0]) <= 3:
        return words[0]
    return "".join(w[0] for w in words[:2]).upper() or "S"


# The colour at the very top of the page, so the phone's status bar matches it
TOP_COLOUR = """() => {
  for (let el = document.elementFromPoint(innerWidth / 2, 4); el; el = el.parentElement) {
    const c = getComputedStyle(el).backgroundColor.match(/[\\d.]+/g);
    if (c && (c.length < 4 || +c[3] > .9)) return '#' + c.slice(0, 3).map(n => Math.round(n).toString(16).padStart(2, '0')).join('');
  }
  return '#ffffff';
}"""


def favicon(letters):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#16181d"/>'
            f'<text x="32" y="42" font-family="Arial,sans-serif" font-weight="700" font-size="{({1: 34, 2: 28}).get(len(letters), 21)}" '
            f'fill="#fff" text-anchor="middle">{letters}</text></svg>\n')


def tags(page, slug, name, colour):
    title = html.unescape(re.search(r"<title>(.*?)</title>", page, re.S).group(1))
    desc = re.search(r'<meta name="description" content="([^"]*)"', page)
    desc = html.unescape(desc.group(1)) if desc else f"A website preview for {name}."
    url = f"{SITE}/demo/{slug}/"
    e = lambda s: html.escape(s, quote=True)
    return ("<!-- og:start -->\n"
            f'<meta property="og:type" content="website">\n'
            f'<meta property="og:title" content="{e(title)}">\n'
            f'<meta property="og:description" content="{e(desc)}">\n'
            f'<meta property="og:url" content="{url}">\n'
            f'<meta property="og:image" content="{url}og.jpg">\n'
            f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            f'<link rel="icon" href="favicon.svg" type="image/svg+xml">\n'
            f'<link rel="apple-touch-icon" href="icon-180.png">\n<meta name="theme-color" content="{colour}">\n'
            "<!-- og:end -->\n")


def apply(slug, browser):
    d = ROOT / "demo" / slug
    page = (d / "index.html").read_text()
    facts = json.loads((d / "facts.json").read_text())
    page = re.sub(r"<!-- og:start -->.*?<!-- og:end -->\n", "", page, flags=re.S)
    page = re.sub(r'<meta name="theme-color"[^>]*>\n?', "", page)
    (d / "index.html").write_text(page)
    (d / "favicon.svg").write_text(favicon(monogram(facts["name"])))
    pg = browser.new_page(viewport={"width": 1440, "height": 756}, device_scale_factor=1200 / 1440)
    pg.emulate_media(reduced_motion="reduce")
    pg.goto((d / "index.html").as_uri())
    pg.add_style_tag(content=".badge,#sp-badge,.callbar,#callbar{display:none!important}")
    pg.wait_for_timeout(700)
    pg.screenshot(path=str(d / "og.jpg"), type="jpeg", quality=78)
    colour = pg.evaluate(TOP_COLOUR)
    pg.set_viewport_size({"width": 180, "height": 180})
    pg.set_content(f'<style>body{{margin:0;background:#16181d}}svg{{display:block;width:180px;height:180px}}</style>{(d / "favicon.svg").read_text()}')
    pg.screenshot(path=str(d / "icon-180.png"))
    pg.close()
    (d / "index.html").write_text(page.replace("</head>", tags(page, slug, facts["name"], colour) + "</head>", 1))
    print(f"og: {slug} ({monogram(facts['name'])})")


def main(slugs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(headless=not os.environ.get("DISPLAY"))
        for s in slugs:
            apply(s, b)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:] or sorted(d.name for d in (ROOT / "demo").iterdir() if (d / "facts.json").exists()))
