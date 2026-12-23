"""Turn a demo into a client's finished site, ready to upload to their own web address.

  python3 tools/golive.py <slug> <domain> [--goatcounter CODE]     # the real thing
  python3 tools/golive.py <slug> example.co.uk --practice          # a rehearsal, still hidden from Google
  ... --form https://...                  the client's own address at a form service, so messages land in their inbox.
                                          Without it the form opens the visitor's email app. Name the service on the privacy page.

Writes clients/<slug>/ (git-ignored). Never changes the demo. The real thing refuses to run until facts.json has:
  "client_confirmed": "YYYY-MM-DD"        the client said in writing that every fact is right
  "registered_office": "address"          UK company websites must show it
  "registered_in": "England and Wales"    or Scotland, or Northern Ireland
"""
import argparse, datetime, json, pathlib, re, shutil, sys
from html import escape as e

from analytics import MARK, snippet
from check_facts import check
from designs.parts import STOCK_NOTE, badge, footer_note
from pagecheck import wellformed

ROOT = pathlib.Path(__file__).resolve().parent.parent
NEEDED = ("client_confirmed", "registered_office", "registered_in", "company_number")
LEFTOVERS = re.compile(r"sam ?site ?pitch|preview|noindex|stock photo|not the official|\.\./", re.I)


def swap(page, old, new, what):
    if page.count(old) != 1:
        sys.exit(f"expected exactly one {what} in the page, found {page.count(old)}. Rebuild the demo first.")
    return page.replace(old, new)


def schema(f, url):
    """Business details for Google. No review score: Google doesn't allow a firm to mark up its own."""
    data = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": f["name"], "legalName": f["legal_name"],
            "url": url, "image": url + "og.jpg", "telephone": "+44" + f["phone"][1:], "areaServed": f["areas"]}
    if f.get("shop"):
        data["address"] = f["shop"]
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


THANKS = """<!DOCTYPE html><html lang="en-GB"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex"><title>Message sent</title>
<body style="font:1.2rem/1.5 system-ui,sans-serif;max-width:32rem;margin:20vh auto;padding:0 1.5rem"><h1 style="font-weight:500">Thanks, that's sent.</h1><p>{name} will get back to you. If it can't wait, ring <a href="tel:{phone}">{shown}</a>.</p><p><a href="./">Back to the website</a></p>
"""


def send_itself(page, url, form):
    """Post the message to a form service instead of opening the visitor's email app."""
    page, n = re.subn(r'<form class="(quote[^"]*)" data-to="[^"]*" action="mailto:[^"]*" method="post" enctype="text/plain">',
                      lambda m: f'<form class="{m[1]}" action="{e(form)}" method="post"><input type="hidden" name="subject" value="Message from your website">'
                                f'<input type="hidden" name="redirect" value="{e(url)}sent.html"><input type="checkbox" name="botcheck" tabindex="-1" aria-hidden="true" style="display:none">', page)
    if n != 1:
        sys.exit(f"expected one message form, found {n}")
    page = swap(page, ">Write my email</button>", ">Send message</button>", "form button")
    return swap(page, "This opens your email app with everything filled in. You press send. Nothing is saved on this page.", "We only use this to get back to you.", "form note")


def convert(f, page, domain, practice, code, form=None):
    url = f"https://{domain}/"
    shared = (ROOT / "assets" / "base.css").read_text()
    base = re.sub(r"/\* Preview badge.*?(?=@media \(min-width:48em\))", "", shared, flags=re.S)
    base = re.sub(r"\n  \.(?:badge|card)\{[^}]*\}", "", base)
    page = MARK.sub("", page)
    for part in badge(f).split("\n", 1):  # the button and its card can sit in different places
        page = swap(page, part, "", "preview badge")
    page = swap(page, shared, base, "copy of base.css").replace("../../assets/", "assets/")
    page = page.replace(f"https://samsitepitch.co.uk/demo/{f['slug']}/", url)
    if form:
        page = send_itself(page, url, form)
    if not practice:
        page = swap(page, '<meta name="robots" content="noindex">\n', "", "noindex tag")
    office = f"Registered in {f.get('registered_in', '[country]')}, company number {f.get('company_number', '[number]')}. Registered office: {f.get('registered_office', '[address]')}."
    if f"company {f.get('company_number')}" in page:  # some designs already give it just before this note
        office = office.replace(f", company number {f['company_number']}", "")
    page = swap(page, footer_note(f), e(office), "footer note")
    page = page.replace(STOCK_NOTE, "Some photos are stock pictures.")
    page = re.sub(r"/\* Concept:.*?\*/\n", "", page, flags=re.S)
    page = page.replace("</head>", f'<link rel="canonical" href="{url}">\n' + schema(f, url) + "</head>", 1)
    page = page.replace("</head>", "<style>.dock>:only-child{margin-left:auto}</style>\n</head>", 1)  # the badge was holding it on the right
    if code:
        page = page.replace("</body>", snippet(code, "") + "</body>", 1)
    return page


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("domain")
    ap.add_argument("--practice", action="store_true")
    ap.add_argument("--goatcounter", help="a GoatCounter code for this client (their own, not samsitepitch)")
    ap.add_argument("--form", help="https address the message form posts to")
    a = ap.parse_args()
    if a.form and not re.fullmatch(r"https://[\w./-]+", a.form):
        sys.exit("--form must be an https:// address")
    if not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", a.domain):
        sys.exit("give the bare domain, e.g. smithplumbing.co.uk")
    if a.goatcounter and (a.goatcounter == "samsitepitch" or not re.fullmatch(r"[a-z0-9-]+", a.goatcounter)):
        sys.exit("give the client their own GoatCounter code")
    demo = ROOT / "demo" / a.slug
    f = json.loads((demo / "facts.json").read_text())
    if not f.get("design"):
        sys.exit("this is an older hand-made demo. Rebuild it with a design first (see tools/designs/README.md).")
    if f.get("example"):
        sys.exit("this is a made-up firm, not a client.")
    problems = check(demo / "facts.json")[0]
    if not a.practice:
        problems += [f'facts.json needs "{k}"' for k in NEEDED if not f.get(k)]
    if problems:
        sys.exit("not ready:\n  " + "\n  ".join(problems))
    page = convert(f, (demo / "index.html").read_text(), a.domain, a.practice, a.goatcounter, a.form)
    left = sorted({m.group(0) for m in LEFTOVERS.finditer(page)} - ({"noindex"} if a.practice else set()))
    bad = wellformed(page) + [f'still says "{x}"' for x in left]
    if bad and not a.practice:
        sys.exit("not ready:\n  " + "\n  ".join(bad))
    out = ROOT / "clients" / a.slug
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / "index.html").write_text(page)
    if a.goatcounter:  # views.js loads this one itself
        (out / "assets").mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "assets" / "count.js", out / "assets")
    for name in set(re.findall(r"assets/([\w/-]+\.\w+)", page)):  # fonts, site.js, and door or room photos
        (out / "assets" / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "assets" / name, out / "assets" / name)
    if a.form:
        (out / "sent.html").write_text(THANKS.format(name=e(f["name"]), phone=f["phone"], shown=e(f["phone_display"])))
        js = out / "assets" / "site.js"  # this script would open the email app instead
        js.write_text(swap(js.read_text(), "'form.quote'", "'form.quote[data-to]'", "form script"))
    else:
        print("the form still opens the visitor's email app: use --form for a paying client")
    for item in demo.iterdir():
        if item.name == "img":
            shutil.copytree(item, out / "img")
        elif item.suffix in (".jpg", ".svg", ".png"):
            shutil.copy(item, out)
    allow = "Disallow: /" if a.practice else f"Allow: /\nSitemap: https://{a.domain}/sitemap.xml"
    (out / "robots.txt").write_text(f"User-agent: *\n{allow}\n")
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                     f"<url><loc>https://{a.domain}/</loc><lastmod>{datetime.date.today()}</lastmod></url></urlset>\n")
    for x in bad:
        print("fix before the real thing:", x)
    print(f"{'PRACTICE copy' if a.practice else 'READY'}: clients/{a.slug}/ ({len(list(out.rglob('*')))} files) for https://{a.domain}/")


if __name__ == "__main__":
    main()
