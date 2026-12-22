#!/usr/bin/env python3
"""How smoothly pages scroll. Run it alone: anything else running makes the numbers worse.

  python3 tools/fps.py                 every demo
  python3 tools/fps.py <slug> ...      just these (or a path to any .html)

Measures a computer (1440) and a phone four times slower than this machine (390). There is no graphics card here,
so real devices do better, but under 45 means something is redrawn on every frame. Usual causes: backdrop-filter,
filter: blur or drop-shadow on big or moving things, masks and clip-paths that change, box-shadow animation.
"""
import pathlib, sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOW = 45
START = "window.__t=[];window.__on=true;(()=>{let l=0;const f=t=>{if(l)__t.push(t-l);l=t;__on&&requestAnimationFrame(f)};requestAnimationFrame(f)})()"
STOP = "(()=>{__on=false;return Math.round(1000*__t.length/__t.reduce((a,b)=>a+b))})()"


def measure(browser, url, width, height, slower):
    ctx = browser.new_context(viewport={"width": width, "height": height})
    page = ctx.new_page()
    page.goto(url)
    page.wait_for_timeout(400)
    ctx.new_cdp_session(page).send("Emulation.setCPUThrottlingRate", {"rate": slower})
    page.mouse.move(width / 2, height / 2)
    page.evaluate(START)
    for _ in range(35):
        page.mouse.wheel(0, 160)
        page.wait_for_timeout(16)
    fps = page.evaluate(STOP)
    ctx.close()
    return fps


def main(names):
    pages = [pathlib.Path(n).resolve() if n.endswith(".html") else ROOT / "demo" / n / "index.html" for n in names] or sorted(ROOT.glob("demo/*/index.html"))
    bad = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        for f in pages:
            pc, phone = (measure(browser, f.as_uri(), *v) for v in ((1440, 900, 1), (390, 844, 4)))
            slow = min(pc, phone) < LOW
            bad += slow
            print(f"{'SLOW' if slow else 'ok  '} computer {pc:3} phone {phone:3}  {f.parent.name}", flush=True)
    print(f"{len(pages) - bad}/{len(pages)} pages scroll smoothly")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
