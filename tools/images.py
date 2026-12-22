"""Convert demo images to responsive WebP and delete unused files.

  python3 tools/images.py [slug ...]

For each <img src="img/x.jpg">: writes img/x-800.webp and img/x-1600.webp, then rewrites the tag
with srcset, sizes, width and height. Files in img/ that no page uses are deleted. Safe to re-run.
"""
import pathlib, re, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
WIDTHS = (800, 1600)


def convert(src):
    im = Image.open(src).convert("RGB")
    out = {}
    for w in WIDTHS:
        w = min(w, im.width)
        dst = src.with_name(f"{src.stem}-{w}.webp")
        if not dst.exists():
            small = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            small.save(dst, "WEBP", quality=60 if w == WIDTHS[0] else 72, method=6)
            for q in (45, 32, 24, 18):  # leaves and gravel are too heavy for a phone at full quality
                if w == WIDTHS[0] and dst.stat().st_size > 66_000:
                    small.save(dst, "WEBP", quality=q, method=6)
            if w == WIDTHS[0] and dst.stat().st_size > 75_000:  # gravel and sand: fewer pixels, not more smearing
                small.resize((560, round(560 * im.height / im.width)), Image.LANCZOS).save(dst, "WEBP", quality=30, method=6)
        out[w] = dst.name
    return out, im.size


def fix_tag(tag, d):
    m = re.search(r'src="img/([^"]+\.(?:jpe?g|png))"', tag)
    if not m:
        return tag
    variants, (w, h) = convert(d / "img" / m.group(1))
    hero = "inset-0" in tag or 'fetchpriority="high"' in tag
    own = re.search(r'sizes="([^"]+)"', tag)
    sizes = own.group(1) if own else "100vw" if hero else "(min-width: 1024px) 50vw, 100vw"
    srcset = ", ".join(f"img/{n} {vw}w" for vw, n in variants.items())
    tag = re.sub(r'\s(?:width|height|srcset|sizes)="[^"]*"', "", tag)
    tag = tag.replace(m.group(0), f'src="img/{variants[max(variants)]}" srcset="{srcset}" sizes="{sizes}" '
                                  f'width="{w}" height="{h}"')
    return tag


def run(slug):
    d = ROOT / "demo" / slug
    page = d / "index.html"
    s = page.read_text()
    s = re.sub(r"<img\b[^>]*>", lambda m: fix_tag(m.group(0), d), s)
    page.write_text(s)
    used = set(re.findall(r'img/([^"\s,]+)', s))
    before = sum(f.stat().st_size for f in (d / "img").iterdir())
    for f in (d / "img").iterdir():
        if f.name not in used:
            f.unlink()
    after = sum(f.stat().st_size for f in (d / "img").iterdir())
    print(f"{slug}: img/ {before // 1024} KB -> {after // 1024} KB")


if __name__ == "__main__":
    for slug in sys.argv[1:] or sorted(p.parent.name for p in ROOT.glob("demo/*/img")):
        run(slug)
