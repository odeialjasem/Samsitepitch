"""Build a demo page from a facts file.

Usage:
  python3 tools/build.py demo/<slug>/facts.json            # writes demo/<slug>/index.html
  python3 tools/build.py <facts.json> --out <file.html>    # writes elsewhere (dry run)
"""
import argparse, importlib, json, pathlib, sys

REQUIRED = ["slug", "design", "name", "legal_name", "first_name", "phone", "phone_display",
            "base", "areas", "headline", "intro", "services"]
ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(path):
    facts = json.loads(pathlib.Path(path).read_text())
    missing = [k for k in REQUIRED if not facts.get(k)]
    if missing:
        sys.exit(f"{path}: missing {', '.join(missing)}")
    return facts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("facts")
    ap.add_argument("--out")
    a = ap.parse_args()
    facts = load(a.facts)
    sys.path.insert(0, str(ROOT / "tools"))
    design = importlib.import_module(f"designs.{facts['design']}")
    out = pathlib.Path(a.out) if a.out else ROOT / "demo" / facts["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(design.render(facts))
    print(f"built {out}")


if __name__ == "__main__":
    main()
