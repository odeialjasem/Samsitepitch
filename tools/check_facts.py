"""Lint every demo/<slug>/facts.json.

Errors (exit 1): broken JSON, a slug that doesn't match its folder, a bad phone number,
or a page marked ready to build (it has a "design") that still has a null field or an unsourced claim.
Warnings: facts files that aren't ready yet, listing what's missing.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OPTIONAL = {"reviews", "proof"}  # null means "none known"; designs leave the section out
RISKY = re.compile(r"gas safe|24 ?h|24/7|emergency|insured|guarantee|accredit|approved|trusted trader|years", re.I)


def check(path):
    errors, warns = [], []
    try:
        f = json.loads(path.read_text())
    except json.JSONDecodeError as ex:
        return [f"invalid JSON: {ex}"], []
    if f.get("slug") != path.parent.name:
        errors.append("slug doesn't match folder")
    if f.get("phone") and not re.fullmatch(r"0\d{10}", f["phone"]):
        errors.append(f"phone {f['phone']!r} isn't an 11-digit UK number")
    nulls = [k for k, v in f.items() if v is None and not k.startswith("_") and k not in OPTIONAL]
    unsourced = [c["text"][:60] for c in f.get("claims", []) if not c.get("source")]
    risky = [t for t in unsourced if RISKY.search(t)]
    ready = bool(f.get("design"))
    for msg in ([f"empty fields: {', '.join(nulls)}"] if nulls else []) + [f"no source: {t}" for t in unsourced]:
        (errors if ready else warns).append(msg)
    if risky and not ready:
        warns.append(f"{len(risky)} risky claim(s) need a source before this page is rebuilt")
    return errors, warns


def main():
    bad = 0
    for path in sorted((ROOT / "demo").glob("*/facts.json")):
        errors, warns = check(path)
        status = "FAIL" if errors else ("todo" if warns else "ok")
        print(f"{status:4}  {path.parent.name}")
        for m in errors:
            print(f"      error: {m}")
        if "-v" in sys.argv:
            for m in warns:
                print(f"      warn: {m}")
        bad += bool(errors)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
