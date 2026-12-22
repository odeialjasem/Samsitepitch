"""Every check a firm must pass before n8n may email it, tied to the exact page and email checked.

  python3 tools/send_checks.py drafts.json [slug ...] > checks.json

drafts.json is the lint_email.py format: [{"slug", "subject", "body"}, ...]. Prints one record per firm.
Add them as new rows to the n8n table `send_checks` (ToKC8yhZNBFhI8uf). "Send Approved Route 1 Emails" holds a firm with
no record, a failed one, or one whose live page, assets/badge.js or email has changed since. So run this again after
changing any of those. site_sha256 covers the page plus assets/badge.js; email_sha256 covers subject, newline, body.
"""
import contextlib, datetime, hashlib, io, json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor

from playwright.sync_api import sync_playwright

import check_facts, lint_email, qa
from pagecheck import static

ROOT = qa.ROOT
# Common screens, with and without the browser's own bars
SCREENS = [(1280, 585), (1280, 720), (1366, 641), (1366, 768), (1440, 789), (1440, 900), (1536, 742), (1536, 864), (1920, 945), (1920, 1080),
           (360, 640), (360, 740), (390, 664), (390, 844), (412, 780), (430, 740)]
# The badge must not sit on a phone number or call button when the page first opens.
BADGE = """() => {
  const badge = document.querySelector('.badge'), out = [];
  if (!badge) return out;
  const b = badge.getBoundingClientRect(), walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; n = walk.nextNode();) {
    const link = n.parentElement.closest('a[href^="tel:"]');
    if (!n.data.trim() || !link || link.closest('.callbar') || getComputedStyle(n.parentElement).visibility === 'hidden') continue;
    const range = document.createRange(); range.selectNodeContents(n);
    for (const r of range.getClientRects())
      if (Math.min(r.right, b.right) - Math.max(r.left, b.left) > 2 && Math.min(r.bottom, b.bottom) - Math.max(r.top, b.top) > 3) { out.push(link.textContent.trim().replace(/\\s+/g, ' ').slice(0, 30)); break; }
  }
  return [...new Set(out)];
}"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def badge_problems(slug):
    found = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w, h in SCREENS:
            pg = browser.new_page(viewport={"width": w, "height": h}, is_mobile=w < 768)
            pg.emulate_media(reduced_motion="reduce")
            pg.goto((ROOT / "demo" / slug / "index.html").as_uri())
            pg.wait_for_timeout(300)
            for name in pg.evaluate(BADGE):
                found.setdefault(name, []).append(f"{w}x{h}")
            pg.close()
        browser.close()
    return [f'badge covers the call link "{n}" at {", ".join(s)}' for n, s in found.items()]


def site_problems(slug):
    page, facts = ROOT / "demo" / slug / "index.html", ROOT / "demo" / slug / "facts.json"
    if not page.exists():
        return ["no page"]
    out = static(page.read_text())
    if not facts.exists():
        out.append("no facts.json")
    else:
        errors, warns = check_facts.check(facts)
        out += errors + warns
    log = io.StringIO()
    with LOG, contextlib.redirect_stdout(log):
        failed = qa.run([slug])
    if failed:
        out += [line.strip() for line in log.getvalue().splitlines()[1:] if line.strip()]
    return out + badge_problems(slug)


LOG = qa.Lock()  # redirect_stdout is shared by all threads


def main(path, only):
    mails = [m for m in json.loads(pathlib.Path(path).read_text()) if not only or m["slug"] in only]
    missing = set(only) - {m["slug"] for m in mails}
    if missing:
        sys.exit(f"no draft for: {', '.join(sorted(missing))}")
    qa.axe_source()
    with ThreadPoolExecutor(3) as pool:
        sites = list(pool.map(site_problems, [m["slug"] for m in mails]))
    openers, records = set(), []
    for m, site in zip(mails, sites):
        page = ROOT / "demo" / m["slug"] / "index.html"
        errors = lint_email.check(m, openers)[0]
        records.append({
            "slug": m["slug"],
            "site_ok": not site, "site_sha256": sha(page.read_bytes() + (ROOT / "assets/badge.js").read_bytes()) if page.exists() else "", "site_problems": "; ".join(site),
            "email_ok": not errors, "email_sha256": sha(f"{m['subject']}\n{m['body']}".encode()), "email_problems": "; ".join(errors),
            "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        })
        print(f"{'ok  ' if not site and not errors else 'HOLD'} {m['slug']}  {'; '.join(site + errors)}", file=sys.stderr)
    print(json.dumps(records, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
