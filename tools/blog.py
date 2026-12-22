"""Copy articles from the BabyLoveGrowth API into /blog as plain pages.

  BABYLOVEGROWTH_API_KEY=... python3 tools/blog.py     # .github/workflows/blog.yml runs this every hour

Only new or changed articles are fetched, one at a time. If the API fails, the last good pages stay as they are.
Pictures are copied here so readers' details don't go to another company.
"""
import datetime, hashlib, html, io, json, os, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser

ROOT = pathlib.Path(os.environ.get("BLOG_ROOT") or pathlib.Path(__file__).resolve().parent.parent)
API = os.environ.get("BLOG_API", "https://api.babylovegrowth.ai/api/integrations")
SITE = "https://samsitepitch.co.uk"
AGENT = "samsitepitch-blog/1.0"
GAP = float(os.environ.get("BLOG_GAP", "2.1"))  # seconds between calls: the limit is 30 a minute
SLUG = re.compile(r"(?!index$)[A-Za-z0-9][A-Za-z0-9_-]{0,240}")  # it becomes a file name, so nothing else is let in
e = lambda s: html.escape(str(s or ""), quote=True)
# The articles are written by AI. These lines said untrue things about Sam Site Pitch, which sells one-page sites.
FIXES = [
    ("dedicated pages for the jobs you prefer", "a section for each job you want more of"),
    ("with dedicated pages for the jobs you want more of and the towns you want to be known in", "with a section for each job you want more of and the towns you cover"),
    ("with dedicated pages for preferred jobs and towns", "with a section for each job you want more of"),
    ("we build sites for UK trades this way", "we build one-page sites for UK trades with that job in mind"),
    ("the four trades we build for most", "four common trades"),
    ("see your own area pages laid out than imagine them", "see your own site laid out than imagine it"),
]
last = 0.0


class Missing(Exception):
    pass


def api(path, key):
    global last
    for _ in range(4):
        time.sleep(max(0, last + GAP - time.monotonic()))
        last = time.monotonic()
        try:
            req = urllib.request.Request(API + path, headers={"X-API-Key": key, "User-Agent": AGENT})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as err:
            if err.code == 404:
                raise Missing(path)
            if err.code != 429:
                raise
            wait = err.headers.get("Retry-After", "")
            time.sleep(min(int(wait) if wait.isdigit() else 60, 300))
    raise RuntimeError("still rate limited after 4 tries")


def every_article(key):
    out = []
    while True:
        page = api(f"/v1/articles?limit=50&offset={len(out)}", key)
        if not isinstance(page, list):
            raise ValueError("the article list wasn't a list")
        out += page
        if len(page) < 50:
            return out


def local_image(url, wide=1600):
    """Save a picture as WebP and return (path, width, height). None if it can't be copied."""
    from PIL import Image
    path = ROOT / "blog/img" / f"{hashlib.sha256(url.encode()).hexdigest()[:16]}-{wide}.webp"
    try:
        if not path.exists():
            if not url.startswith("https://"):
                return None
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=30) as r:
                data = r.read(15_000_001)
            if len(data) > 15_000_000:
                return None
            im = Image.open(io.BytesIO(data))
            im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
            im.thumbnail((wide, wide * 2))
            path.parent.mkdir(parents=True, exist_ok=True)
            im.save(path, "WEBP", quality=80)
        with Image.open(path) as im:
            return f"/blog/img/{path.name}", *im.size
    except Exception as err:
        print(f"picture left where it is ({type(err).__name__})")
        return None


class Clean(HTMLParser):
    """Keep the article as sent, minus anything that could run code or track a reader."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.out, self.skip, self.h1, self.pics = [], None, 0, 0

    def handle_starttag(self, tag, attrs, close=""):
        if self.skip:
            return
        a = {k: v or "" for k, v in attrs if not k.startswith("on") and k not in ("srcset", "sizes")}
        if tag == "script" and a.get("type") != "application/ld+json" or tag in ("style", "object", "embed", "form"):
            self.skip = tag if tag != "embed" else None
            return
        if any(re.match(r"\s*(javascript|data):", a.get(k, ""), re.I) for k in ("href", "src")):
            a = {k: v for k, v in a.items() if k not in ("href", "src")}
        if tag == "iframe":
            u = urllib.parse.urlsplit(a.get("src", ""))
            host = (u.hostname or "").removeprefix("www.")
            if host not in ("youtube.com", "youtube-nocookie.com", "player.vimeo.com"):
                self.skip = "iframe"
                return
            if host == "youtube.com":
                a["src"] = u._replace(scheme="https", netloc="www.youtube-nocookie.com").geturl()
            a = {"loading": "lazy", "title": "Video"} | a
        if tag == "img":
            self.pics += 1
            if got := local_image(a.get("src", "")):
                a |= {"src": got[0], "width": got[1], "height": got[2]}
            a = {"alt": "", "referrerpolicy": "no-referrer"} | a
            if self.pics > 1:
                a["loading"] = "lazy"
        if tag == "h1":
            self.h1 += 1
            tag = "h1" if self.h1 == 1 else "h2"
        self.out.append(f"<{tag}" + "".join(f' {k}="{e(v)}"' if v != "" or k == "alt" else f" {k}" for k, v in a.items()) + ">")

    def handle_endtag(self, tag):
        if self.skip:
            self.skip = None if tag == self.skip else self.skip
            return
        self.out.append(f"</{'h2' if tag == 'h1' and self.h1 > 1 else tag}>")

    def handle_data(self, d):
        self.skip or self.out.append(d)

    def handle_entityref(self, n):
        self.skip or self.out.append(f"&{n};")

    def handle_charref(self, n):
        self.skip or self.out.append(f"&#{n};")


def day(a):
    """The publish date, or the last edit if the publish date is still to come."""
    d = datetime.date.fromisoformat(min(a["published_at"] or a["created_at"], a["updated_at"])[:10])
    return f'<time datetime="{d}">{d.day} {d:%B %Y}</time>'


def page(title, desc, url, body, lang="en-GB", head=""):
    icon = re.search(r'<link rel="icon"[^>]*>', (ROOT / "index.html").read_text())[0]
    return f"""<!DOCTYPE html>
<html lang="{e(lang)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
{head}{icon}
<link rel="preload" href="/assets/fonts/hanken-grotesk-400-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/blog.css">
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header><div class="wrap"><a class="logo" href="/">Sam Site Pitch</a><nav aria-label="Main"><a href="/blog/">Blog</a> <a class="mail" href="mailto:Sam@samsitepitch.co.uk">Sam@samsitepitch.co.uk</a> <a class="tel" href="tel:+447539399418">Ring Sam</a></nav></div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">Sam Site Pitch · <a href="mailto:Sam@samsitepitch.co.uk">Sam@samsitepitch.co.uk</a> · <a href="tel:+447539399418">07539 399418</a> · <a href="/#privacy">Privacy</a></div></footer>
</body>
</html>
"""


def article_page(a):
    c = Clean()
    text = a["content_html"]
    for wrong, right in FIXES:
        text = text.replace(wrong, right)
    if "dedicated page" in text:
        print(f"CHECK {a['slug']}: it still mentions dedicated pages")
    c.feed(text)
    c.close()
    body, url, hero = "".join(c.out), f"{SITE}/blog/{a['slug']}", a.get("hero_image_url")
    if not c.h1:
        body = f"<h1>{e(a['title'])}</h1>\n{body}"
    if not a.get("jsonLd"):
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["meta_description"],
              "image": hero or None, "datePublished": a["published_at"], "dateModified": a["updated_at"], "url": url}
        body += '\n<script type="application/ld+json">' + json.dumps({k: v for k, v in ld.items() if v}).replace("<", "\\u003c") + "</script>"
    pic = f'<meta property="og:image" content="{e(hero)}">\n' if hero else ""
    head = f'<meta property="og:type" content="article">\n{pic}<meta name="twitter:card" content="{"summary_large_image" if hero else "summary"}">\n<meta name="twitter:title" content="{e(a["title"])}">\n<meta name="twitter:description" content="{e(a["meta_description"])}">\n'
    foot = f'<p class="posted">Posted {day(a)}. <a href="/blog/">All articles</a></p>'
    return page(a["title"], a["meta_description"], url, f'<article class="wrap prose">\n{body}\n{foot}\n</article>', a.get("languageCode") or "en-GB", head)


def index_page(items):
    cards = []
    for n, a in enumerate(items):
        got = a.get("hero_image_url") and local_image(a["hero_image_url"], 900)
        img = f'<img src="{got[0]}" width="{got[1]}" height="{got[2]}" alt=""{" loading=lazy" if n else ""}>' if got else ""
        cards.append(f'<li><a href="/blog/{a["slug"]}">{img}<h2>{e(a["title"])}</h2></a><p>{e(a["meta_description"])}</p>{day(a)}</li>')
    show = f'<ul class="cards">{"".join(cards)}</ul>' if cards else '<p class="none">Nothing here yet. The first article is on its way.</p>'
    return page("Blog | Sam Site Pitch", "Plain advice on websites and getting found online, for UK trades and local firms.", f"{SITE}/blog/",
                f'<div class="wrap"><h1>Blog</h1>\n<p class="lead">Websites and getting found online, for trades and local firms.</p>\n{show}</div>', head='<meta property="og:type" content="website">\n')


def write(path, text):
    if not path.exists() or path.read_text() != text:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        print("wrote", path.relative_to(ROOT))


def sync(key):
    blog, state = ROOT / "blog", ROOT / "tools/blog-state.json"
    old = json.loads(state.read_text()) if state.exists() else {}
    everything = every_article(key)
    listed = [a for a in everything if SLUG.fullmatch(a.get("slug") or "")]
    if len(listed) < len(everything):
        print(f"{len(everything) - len(listed)} left out: their web address has characters we don't allow")
    if old and not listed:
        sys.exit("The list came back empty but we have articles. Nothing changed: check the API.")
    new, failed = {}, 0
    for a in listed:
        slug, f = a["slug"], blog / f"{a['slug']}.html"
        if f.exists() and old.get(slug) == a["updated_at"]:
            new[slug] = old[slug]
            continue
        try:
            full = api(f"/v1/articles/by-slug/{slug}", key)
            write(f, article_page(full))
            new[slug] = full["updated_at"]  # they can serve an old copy for 10 minutes, so this may be older than the list says
        except Exception as err:
            failed += 1
            print(f"{slug}: kept as it was ({type(err).__name__})")
            if slug in old and f.exists():
                new[slug] = old[slug]
    items = sorted((a for a in listed if a["slug"] in new), key=lambda a: a["published_at"] or a["created_at"], reverse=True)
    write(blog / "index.html", index_page(items))
    for slug in old.keys() - {a["slug"] for a in listed}:
        (blog / f"{slug}.html").unlink(missing_ok=True)
        print("removed", slug)
    used = "".join(p.read_text() for p in blog.glob("*.html"))
    for p in (blog / "img").glob("*.webp"):
        p.name in used or p.unlink()
    rows = [f"<loc>{SITE}/</loc>", f"<loc>{SITE}/blog/</loc>" + (f"<lastmod>{max(new.values())}</lastmod>" if new else "")]
    rows += [f"<loc>{SITE}/blog/{a['slug']}</loc><lastmod>{e(a['updated_at'])}</lastmod>" for a in items]
    write(ROOT / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url>{r}</url>\n" for r in rows) + "</urlset>\n")
    write(state, json.dumps(new, indent=1, sort_keys=True) + "\n")
    print(f"{len(items)} articles on the blog, {failed} failed")


if __name__ == "__main__":
    key = os.environ.get("BABYLOVEGROWTH_API_KEY")
    if not key:
        sys.exit("BABYLOVEGROWTH_API_KEY isn't set. Add it to .env here, and to the repo's Actions secrets on GitHub.")
    try:
        sync(key)
    except (urllib.error.URLError, RuntimeError, ValueError) as err:
        sys.exit(f"The API call failed ({getattr(err, 'code', type(err).__name__)}). The blog stays as it was.")
