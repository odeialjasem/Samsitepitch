"""Phone screenshot of each demo, to attach to the follow-up email ("here's how it looks on a phone").

  python3 tools/followup_shot.py [slug ...]    # writes followups/<slug>.png (kept off the live site)
"""
import os
import pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main(slugs):
    out = ROOT / "followups"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(headless=not os.environ.get("DISPLAY"))
        for slug in slugs:
            pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True)
            pg.emulate_media(reduced_motion="reduce")
            pg.goto((ROOT / "demo" / slug / "index.html").as_uri())
            pg.wait_for_timeout(700)
            pg.screenshot(path=str(out / f"{slug}.png"))
            pg.close()
            print(f"followups/{slug}.png")
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:] or sorted(d.name for d in (ROOT / "demo").iterdir() if (d / "index.html").exists()))
