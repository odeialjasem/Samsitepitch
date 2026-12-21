"""One-off (21 Dec): take claims with no source off the older hand-built demos, and record the ones now proven."""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
RATED = r"Rated \d\.\d from \d+ Google reviews\.?"
WHICH = "https://trustedtraders.which.co.uk/businesses/"
# slug: why-cards to drop, sections to drop, (pattern, replacement) wording fixes
FIX = {
    "devine-plumbing-and-heating-services-ltd": (["Gas Safe registered"], [], []),
    "ace-plumbing-and-heating": (["Rated 4.9 on Google"], [], [
        (r"Call, email or fill in the form below and tell us", "Call or email and tell us")]),
    "a-stewart-plumber-and-heating": (
        ["Rated 4.9 on Google", "Established in 2010", "Minimum 7-year Vaillant warranty", "Free estimates and quotes"], ["reviews"], [
        (r", trading since 2010", ""), (r" in 2010, and he", ", and he"), (r"Request a free quote", "Request a quote"),
        (r"Free estimate or quote", "Estimate or quote"),
        (r", and his customers have given him a [^<]*?Google reviews\.", ".")]),
    "jh-property-maintenance-plumbing-and-heating": ([], ["reviews", "why"], [
        (r", established for 12 years, with 25\+ years&#x27; experience as a mechanical engineer", ""),
        (r" for 12 years, backed by more than 25 years&#x27; experience as a mechanical engineer", "")]),
    "jnp-plumbing-and-heating": ([], ["reviews", "why"], [
        (r"<p[^>]*>We stand behind our work:.*?</p>", ""),
        (r"We turn up on time</h3>(\s*<p[^>]*>).*?</p>", r"Talk it through</h3>\1We&#x27;ll go through the job with you and answer any questions.</p>"),
        (r"Guaranteed work</h3>(\s*<p[^>]*>).*?</p>", r"Get it sorted</h3>\1We&#x27;ll arrange a time to come out and get the work done.</p>")]),
}
PROVEN = {
    "ace-plumbing-and-heating": "https://www.aceplumbingandheating.com/",
    "bolton-plumbing-and-heating-ltd": "https://www.boltonplumbingandheating.co.uk/",
    "c-and-j-plumbing-and-heating-limited": WHICH + "c-j-plumbing-heating-limited/",
    "genies-plumbing-and-heating-experts-limited": WHICH + "genie-s-plumbing-heating-experts-limited/",
    "devine-plumbing-and-heating-services-ltd": WHICH + "devine-plumbing-and-heating-services-ltd/",
}


def strip(page, cards, sections, wording):
    head, li, end = re.search(r"(.*?<ul[^>]*aria-label=\"Highlights\">)(.*?)(</ul>.*)", page, re.S).groups()
    li = "".join(x for x in re.findall(r"<li.*?</li>", li, re.S) if not re.search(r"Google|" + "|".join(map(re.escape, cards or ["Google"])), x))
    page = head + li + end
    for title in cards:
        page, n = re.subn(r"<div class=\"[^\"]*\">\s*<div class=\"[^\"]*\"><svg(?:(?!<h3).)*?</svg></div>\s*<div><h3[^>]*>" + re.escape(title) + r"</h3><p[^>]*>.*?</p></div>\s*</div>", "", page, flags=re.S)
        assert n == 1, (title, n)
    for s in sections:
        page, n = re.subn(rf'<section id="{s}".*?</section>\n?', "", page, flags=re.S)
        assert n == 1, (s, n)
        page = re.sub(rf'<a href="#{s}"[^>]*>.*?</a>', "", page, flags=re.S)
    for a, b in wording:
        page, n = re.subn(a, b, page, flags=re.S)
        assert n, a
    page = re.sub(r" ?Customers have given us a \d\.\d rating from \d+ Google reviews\.", "", page)
    return re.sub(r"\s?" + RATED + r" ?", lambda m: " " if m[0][0] == " " and m[0][-1] == " " else "", page)


for slug, args in FIX.items():
    path = ROOT / "demo" / slug / "index.html"
    path.write_text(strip(path.read_text(), *args))
    left = re.findall(r"(?i)rated \d|google review|guarantee|10% off|7-year|free estimate|since 2010", path.read_text())
    print(slug, "left over:", left or "none")

for path in (ROOT / "demo").glob("*/facts.json"):
    f = json.loads(path.read_text())
    if f.get("design"):
        continue
    src = PROVEN.get(f["slug"])
    keep = []
    for c in f["claims"]:
        if not c.get("source"):
            if not src or re.search(r"google|gas safe", c["text"], re.I):
                continue
            c["source"] = src
        keep.append(c)
    f["claims"] = keep
    path.write_text(json.dumps(f, indent=2, ensure_ascii=False) + "\n")
