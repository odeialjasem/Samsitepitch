"""Build a demo page from a facts file.

Usage:
  python3 tools/build.py demo/<slug>/facts.json            # writes demo/<slug>/index.html
  python3 tools/build.py <facts.json> --out <file.html>    # writes elsewhere (dry run)
"""
import argparse, datetime, importlib, json, pathlib, sys

REQUIRED = ["slug", "design", "name", "legal_name", "first_name", "phone", "phone_display",
            "base", "areas", "headline", "intro", "services"]
ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(path):
    facts = json.loads(pathlib.Path(path).read_text())
    missing = [k for k in REQUIRED if not facts.get(k)]
    if missing:
        sys.exit(f"{path}: missing {', '.join(missing)}")
    return facts


def recent_designs(slug):
    """Designs of the most recently built other demos, newest first."""
    built = []
    for p in (ROOT / "demo").glob("*/facts.json"):
        f = json.loads(p.read_text())
        if f.get("slug") != slug and f.get("design") and f.get("built_at"):
            built.append((f["built_at"], f["design"]))
    return [d for _, d in sorted(built, reverse=True)]


def check_variety(facts):
    """Refuse a design used by any of the last N demos, N = min(3, number of designs - 1)."""
    designs = [p.stem for p in (ROOT / "tools" / "designs").glob("*.py") if p.stem not in ("__init__", "parts", "full")]
    n = min(3, len(designs) - 1)
    recent = recent_designs(facts["slug"])[:n]
    if facts["design"] in recent:
        sys.exit(f"design '{facts['design']}' was used in the last {n} demos ({', '.join(recent)}). "
                 f"Pick another from: {', '.join(sorted(set(designs) - set(recent)))}, or pass --allow-repeat.")


def place_photos(facts, folder):
    """Copy the library photos the page uses into img/ and record the use."""
    if not facts.get("photos"):
        return
    import images, photos, shutil
    (folder / "img").mkdir(exist_ok=True)
    used = {p["file"] for p in facts["photos"].values()}
    for name in used:
        shutil.copy(photos.LIB / name, folder / "img" / name)
    library = photos.load()
    for p in library:
        others = [s for s in p["used_in"] if s != facts["slug"]]
        p["used_in"] = others + [facts["slug"]] if p["file"] in used else others
    photos.save(library)
    images.run(facts["slug"])


OLD_STYLE = set("cores counter eaves frontdoor fuseboard glaze hearth inverter jobsheet livery plan setts signpost swatch".split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("facts")
    ap.add_argument("--out")
    ap.add_argument("--allow-repeat", action="store_true")
    ap.add_argument("--old-style", action="store_true", help="only if O asks for one of the old designs")
    a = ap.parse_args()
    sys.path.insert(0, str(ROOT / "tools"))
    facts = load(a.facts)
    from check_facts import check
    errors, _ = check(pathlib.Path(a.facts)) if pathlib.Path(a.facts).name == "facts.json" else ([], [])
    if errors:
        sys.exit("refusing to build:\n  " + "\n  ".join(errors))
    if not a.old_style and not (ROOT / "demo" / facts["slug"] / "index.html").exists() and facts["design"] in OLD_STYLE:
        sys.exit(f"'{facts['design']}' is one of the old block-style designs, which O doesn't like. New firms get a page in the style of "
                 "n-t-building-and-maintenance-limited and darren-bird-construction-ltd: see 'The standard' in CLAUDE.md section 5.")
    if not a.out and not a.allow_repeat:
        check_variety(facts)
    design = importlib.import_module(f"designs.{facts['design']}")
    out = pathlib.Path(a.out) if a.out else ROOT / "demo" / facts["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    html = design.render(facts)
    from pagecheck import first_screen, static
    problems = static(html)
    if problems:
        sys.exit("page check failed: " + "; ".join(problems))
    if out.exists():  # keep the view counter a rebuild would otherwise drop
        from analytics import MARK
        kept = MARK.search(out.read_text())
        if kept:
            html = html.replace("</body>", kept.group(0) + "</body>", 1)
    out.write_text(html)
    if not a.out:
        place_photos(facts, out.parent)
    import write_config
    write_config.main()  # keeps the new facts.json off the live site
    if not a.out:
        import og
        og.main([facts["slug"]])
    problems = first_screen(out)
    if problems:
        print("warning: " + "; ".join(problems))
    if not a.out:
        facts["built_at"] = datetime.datetime.now().isoformat(timespec="seconds")
        pathlib.Path(a.facts).write_text(json.dumps(facts, indent=2, ensure_ascii=False) + "\n")
    print(f"built {out}")


if __name__ == "__main__":
    main()
