"""One-off: pull facts out of the hand-built demos into demo/<slug>/facts.json.

Claims are copied with "source": null. Someone must add the source before the claim can be shown again.
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
RISKY = re.compile(r"gas safe|24[- ]?hours?|24/7|emergency|no call[- ]out|guarantee|insured|accredited|years", re.I)


def text(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()


def section(s, sid):
    m = re.search(rf'<section[^>]*id="{sid}".*?</section>', s, re.S)
    return m.group(0) if m else ""


def pairs(sec):
    return [[text(h), text(p)] for h, p in re.findall(r"<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>", sec, re.S)]


def extract(slug):
    s = (ROOT / "demo" / slug / "index.html").read_text()
    tel = re.search(r'href="tel:([0-9+]+)"', s)
    mail = [m for m in re.findall(r'href="mailto:([^"?]+)', s) if "samsitepitch" not in m.lower()]
    title = text(re.search(r"<title>(.*?)</title>", s, re.S).group(1))
    legal = title.split("|")[0].strip()
    rev = section(s, "reviews")
    quotes = [[text(q).strip("“”\" "), ""] for q in re.findall(r"<(?:blockquote|p)[^>]*>\s*(“[^<]*”)", rev)]
    claims = [{"text": t, "source": None} for t, _ in pairs(section(s, "why"))]
    for m in sorted(set(re.findall(r"[^.<>]*(?:Gas Safe|24 hours|24/7)[^.<>]*", s))):
        claims.append({"text": text(m), "source": None})
    num = tel.group(1) if tel else ""
    return {
        "slug": slug,
        "design": None,
        "name": re.sub(r"\s+(Ltd|Limited|LLP)\.?$", "", legal),
        "legal_name": legal,
        "first_name": None,
        "trade": None,
        "phone": num,
        "phone_display": f"{num[:5]} {num[5:]}" if len(num) == 11 else num,
        "mobile": num.startswith("07"),
        "email": mail[0] if mail else None,
        "base": None,
        "areas": [],
        "area_note": text(section(s, "area"))[:300],
        "headline": text(re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S).group(1)),
        "intro": None,
        "services": pairs(section(s, "services")),
        "reviews": {"score": None, "count": None, "source": None, "url": None, "quotes": quotes} if quotes else None,
        "claims": claims,
        "_note": "Extracted from the old hand-built page. Fill in the nulls and add a source to every claim before building.",
    }


if __name__ == "__main__":
    for d in sorted((ROOT / "demo").iterdir()):
        out = d / "facts.json"
        if out.exists() and "--force" not in sys.argv:
            continue
        out.write_text(json.dumps(extract(d.name), indent=2, ensure_ascii=False) + "\n")
        print("wrote", out.relative_to(ROOT))
