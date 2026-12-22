"""Browser QA for every demo (or the slugs given).

  python3 tools/qa.py [slug ...] [--shots DIR]

Fails (exit 1) on: sideways scroll, badge overlapping the call bar, wrapped button text,
tap targets under 44px, script errors, no call link in the first screen on phones, text covered by something else, broken HTML (unclosed or
mismatched tags, duplicate ids), or a first load on a phone (390px) over BUDGET_KB: HTML, CSS, JS, fonts and images, not the view counter.
"""
import os
import datetime, hashlib, json, pathlib, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from playwright.sync_api import sync_playwright
from pagecheck import wellformed

ROOT = pathlib.Path(__file__).resolve().parent.parent
WIDTHS = [360, 390, 768, 1440]
AXE_URL = "https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js"
AXE_FILE = pathlib.Path.home() / ".cache" / "axe-4.10.2.min.js"
BUDGET_KB = 500
NOT_COUNTED = ("gc.zgo.at", "goatcounter.com")
LOCK = Lock()
RESULTS = ROOT / ".qa.json"  # git-ignored: the last result per page, read by status.py


def page_hash(slug):
    return hashlib.sha1((ROOT / "demo" / slug / "index.html").read_bytes()).hexdigest()


def save_results(results):
    old = json.loads(RESULTS.read_text()) if RESULTS.exists() else {}
    RESULTS.write_text(json.dumps({**old, **results}, indent=1) + "\n")


def size(req):
    """Bytes for one request: file size for local files, body size for network ones."""
    if req.url.startswith("file://"):
        f = pathlib.Path(urllib.request.url2pathname(req.url.split("?")[0][7:]))
        return f.stat().st_size if f.exists() else 0
    try:
        return req.sizes()["responseBodySize"]
    except Exception:
        return 0


def axe_source():
    if not AXE_FILE.exists():
        AXE_FILE.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(AXE_URL, AXE_FILE)
    return AXE_FILE.read_text()


def axe(pg):
    """Serious and critical accessibility violations, via axe-core."""
    pg.add_script_tag(content=axe_source())
    res = pg.evaluate("() => axe.run(document, {resultTypes: ['violations']})")
    return [f"a11y {v['impact']}: {v['id']} ({len(v['nodes'])}x) {v['help']}"
            for v in res["violations"] if v["impact"] in ("serious", "critical")]
PROBE = """(w) => {
  const out = [], vis = el => el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const r = el => el.getBoundingClientRect();
  const swipes = el => { for (let p = el.parentElement; p; p = p.parentElement) if (/auto|scroll/.test(getComputedStyle(p).overflowX) && p.scrollWidth > p.clientWidth + 1) return true; return false; };
  if (document.documentElement.scrollWidth > w + 1) out.push(`sideways scroll (${document.documentElement.scrollWidth}px wide)`);
  const bar = document.querySelector('.callbar, #callbar'), badge = document.querySelector('.badge, #sp-pill');
  if (vis(bar) && vis(badge)) { const a = r(bar), b = r(badge); if (b.bottom > a.top + 1 && b.right > a.left + 1 && b.left < a.right - 1) out.push('badge overlaps call bar'); }
  const taps = [...document.querySelectorAll('a.btn, button, .callbar a, #callbar a, header nav a, #sp-pill')].filter(vis);
  for (const el of taps) {
    const box = r(el), name = (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 24);
    const min = w < 1024 ? 43.5 : 24; if (box.height < min && box.width > 0) out.push(`tap target ${Math.round(box.height)}px tall (min ${Math.ceil(min)}): "${name}"`);
    if (box.width > 0 && !el.closest('header nav') && !swipes(el) && (box.right > w + 1 || box.left < -1)) out.push(`runs off the screen: "${name}"`);
    const lh = parseFloat(getComputedStyle(el).lineHeight) || 20;
    if (el.matches('a.btn, .callbar a, #callbar a') && box.height > lh * 2.2 + 24) out.push(`button text wraps: "${name}"`);
  }
  if (w < 768) {
    const tel = [...document.querySelectorAll('a[href^="tel:"]')].filter(a => vis(a) && !a.closest('.callbar, #callbar'));
    if (!tel.length || Math.min(...tel.map(a => r(a).top)) > 600) out.push('no call link in the first 600px');
  }
  const pinned = [...document.querySelectorAll('header, .callbar, .badge')]; pinned.forEach(el => el.style.pointerEvents = 'none');
  for (const el of [...document.querySelectorAll('main :is(h1,h2,h3,p,a,li,legend,blockquote)')].filter(el => vis(el) && !el.closest('details:not([open]) > :not(summary)'))) {
    el.scrollIntoView({block: 'center', behavior: 'instant'});
    const range = document.createRange(); range.selectNodeContents(el);
    const lines = [...range.getClientRects()].filter(b => b.width > 8 && b.height > 8);
    for (const b of [lines[0], lines.at(-1)]) {
      const top = b && document.elementFromPoint(b.left + 6, b.top + b.height / 2);
      if (top && top !== el && !el.contains(top) && !top.contains(el)) { out.push(`text is covered: "${el.textContent.trim().slice(0, 40)}"`); break; }
    }
  }
  scrollTo(0, 0); pinned.forEach(el => el.style.pointerEvents = '');
  return [...new Set(out)];
}"""


# Opens the phone menu: its links must sit on a solid background and all be reachable.
MENU = """() => {
  const d = document.querySelector('details.menu'), nav = d && d.querySelector('nav'), out = [];
  if (!d || !d.getClientRects().length) return out;
  d.open = true;
  const bg = getComputedStyle(nav).backgroundColor, bar = document.querySelector('.callbar').getBoundingClientRect(), n = nav.getBoundingClientRect();
  if (bg === 'transparent' || /, 0\\)$/.test(bg)) out.push('open menu is see-through');
  if (bar.height && n.bottom > bar.top + 1) out.push('open menu runs behind the call bar');
  d.open = false;
  return out;
}"""


def run(slugs, shots=None):
    failed, weights, results = 0, {}, {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not os.environ.get("DISPLAY"))
        large = p.chromium.launch(headless=not os.environ.get("DISPLAY"), args=["--blink-settings=defaultFontSize=32"])  # a phone set to double-size text
        for slug in slugs:
            page_file = ROOT / "demo" / slug / "index.html"
            problems = {}
            for w in WIDTHS:
                pg = browser.new_page(viewport={"width": w, "height": 900}, is_mobile=w < 768)
                pg.emulate_media(reduced_motion="reduce")
                errors = []
                pg.on("pageerror", lambda e: errors.append(f"script error: {str(e)[:80]}"))
                loaded = []
                if w == 390:
                    pg.on("requestfinished", lambda r: loaded.append(r))
                pg.goto(page_file.as_uri())
                if w == WIDTHS[0]:
                    errors += [f"html: {m}" for m in wellformed(page_file.read_text())]
                    if "application/ld+json" in page_file.read_text():
                        errors.append("has ld+json schema on a preview")
                pg.wait_for_timeout(600)
                found = pg.evaluate(PROBE, w) + errors
                if w < 1024:
                    found += pg.evaluate(MENU)
                if w == 390:
                    kb = sum(size(r) for r in loaded if not any(h in r.url for h in NOT_COUNTED)) / 1024
                    if kb > BUDGET_KB:
                        found.append(f"first load {kb:.0f} KB on a phone (budget {BUDGET_KB} KB)")
                    weights[slug] = kb
                    found += axe(pg)
                if found:
                    problems[w] = found
                if shots and w in (390, 1440):
                    pg.screenshot(path=str(pathlib.Path(shots) / f"{slug}-{w}.png"))
                pg.close()
            pg = large.new_page(viewport={"width": 390, "height": 844})
            pg.goto(page_file.as_uri())
            wide = pg.evaluate("document.documentElement.scrollWidth")
            if wide > 391:
                problems["390 large-text "] = [f"sideways scroll ({wide}px wide)"]
            pg.close()
            print(("FAIL " if problems else "ok   ") + f"{slug}  ({weights.get(slug, 0):.0f} KB)")
            for w, found in problems.items():
                for msg in found:
                    print(f"       {w}px: {msg}")
            failed += bool(problems)
            results[slug] = {"ok": not problems, "hash": page_hash(slug), "on": datetime.date.today().isoformat()}
        browser.close()
        large.close()
    with LOCK:
        save_results(results)
    return failed


if __name__ == "__main__":
    args = sys.argv[1:]
    shots = None
    if "--shots" in args:
        i = args.index("--shots"); shots = args[i + 1]; del args[i:i + 2]
        pathlib.Path(shots).mkdir(parents=True, exist_ok=True)
    slugs = args or sorted(d.name for d in (ROOT / "demo").iterdir() if (d / "index.html").exists())
    axe_source()
    halves = [h for h in (slugs[::2], slugs[1::2]) if h]
    with ThreadPoolExecutor(2) as pool:  # each run starts its own browser
        failed = sum(pool.map(lambda h: run(h, shots), halves))
    print(f"\n{len(slugs) - failed}/{len(slugs)} pages pass")
    sys.exit(1 if failed else 0)
