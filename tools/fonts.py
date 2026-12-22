"""Fonts served from our own site, so a page never waits on Google before it shows.

head(query) gives the preload links and one inline style: the @font-face rules plus assets/base.css.
A new Google Fonts query is downloaded once (Latin only) into assets/fonts and listed in fonts.json.
"""
import json, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIR = ROOT / "assets" / "fonts"
INDEX = DIR / "fonts.json"
AGENT = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30).read()


def fetch(query):
    """[[family, weight or range, stretch, file]], one per font file."""
    css = get(f"https://fonts.googleapis.com/css2?{query}&display=swap").decode()
    files = {}
    for block in re.findall(r"/\* latin \*/\s*@font-face \{(.*?)\}", css, re.S):
        p = dict(re.findall(r"([\w-]+): ([^;]+);", block))
        url = re.search(r"url\((.*?)\)", p["src"]).group(1)
        files.setdefault(url, [p["font-family"].strip("'"), [], p.get("font-stretch", ""), url])[1].append(int(p["font-weight"]))
    out = []
    for family, weights, stretch, url in files.values():
        weight = " ".join(map(str, sorted({min(weights), max(weights)})))
        name = re.sub(r"\W+", "-", f"{family}-{weight}").lower() + ".woff2"
        (DIR / name).write_bytes(get(url))
        out.append([family, weight, stretch, name])
    return out


def faces(query):
    index = json.loads(INDEX.read_text()) if INDEX.exists() else {}
    if query not in index:
        index[query] = fetch(query)
        INDEX.write_text(json.dumps(index, indent=1) + "\n")
    return index[query]


def head(query, assets="../../assets", base=True):
    fonts = faces(query)
    links = "".join(f'<link rel="preload" href="{assets}/fonts/{n}" as="font" type="font/woff2" crossorigin>\n' for *_, n in fonts[:2])
    rules = "".join(f'@font-face{{font-family:"{fam}";font-weight:{w};{f"font-stretch:{s};" if s and s != "100%" else ""}font-display:swap;'
                    f'src:url({assets}/fonts/{n}) format("woff2")}}\n' for fam, w, s, n in fonts)
    return f"{links}<style>\n{rules}{(ROOT / 'assets' / 'base.css').read_text() if base else ''}</style>\n"
