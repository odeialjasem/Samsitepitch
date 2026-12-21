"""Draft a pitch email from a demo's facts.json, record the angle, then lint it.

  python3 tools/write_email.py <slug> --angle trust|searcher|own-words [--source "Which? Trusted Traders"]

Sam's mobile comes from the SAM_MOBILE environment variable. If it isn't set, the draft keeps
[mobile] and the linter fails it, as it should. The draft is a starting point: read it, change it,
make it sound like Sam.
"""
import env  # noqa: F401  (loads .env)
import argparse, datetime, json, os, pathlib, sys
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from lint_email import PRIVACY, check  # noqa: E402


def sourced(f):
    return [c["text"] for c in f.get("claims") or [] if c.get("source")]


def draft(f, angle):
    first, town, name = f.get("first_name") or "there", f["areas"][0], f["name"]
    link = f"samsitepitch.co.uk/demo/{f['slug']}/"
    r = f.get("reviews") or {}
    if angle == "trust":
        if r.get("source") and r.get("count"):
            hook = f"Rated {r['score']} from {r['count']} reviews on {r['source'].split(' Trusted')[0]} is a lot of happy people round {town}."
        elif sourced(f):
            hook = f"{sourced(f)[0]} is the kind of thing people check before they ring someone in {town}."
        else:
            sys.exit("trust angle needs a sourced review score or claim in facts.json")
        subject = "Your website, already built"
        middle = (f"I'm Sam. I build websites for local trades, and I've made a preview of what yours could look like:\n{link}\n\n"
                  f"When something breaks, the idea is they find that first and ring you.")
    elif angle == "searcher":
        service = f["services"][0][0].lower()
        hook = f"When someone in {town} searches for {service}, they tend to ring whoever they find first."
        subject = "A website preview for you"
        middle = (f"I'm Sam, a web designer. I've put together a preview site for {name}, with your services, "
                  f"the areas you cover and a big call button:\n{link}\n\nHappy to change anything on it.")
    elif angle == "own-words":
        line = f.get("own_line")
        if not line:
            sys.exit('own-words angle needs "own_line" in facts.json: a paraphrase of a line from their own site')
        hook = f"{line} stuck with me."
        subject = "An idea for your website"
        middle = (f"I'm Sam, a web designer, and I've built a page around that idea:\n{link}\n\n"
                  f"It could work as a landing page for local searches.")
    else:
        sys.exit("angle must be trust, searcher or own-words")
    mobile = os.environ.get("SAM_MOBILE", "[mobile]")
    body = (f"Hi {first},\n\n{hook}\n\n{middle}\n\nWorth a look? If not, just say and I'll leave you be.\n\n"
            f"Sam\nSam Site Pitch · {mobile}\n"
            f"I found you on {{source}}. How I look after your details: {PRIVACY}")
    return subject, body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--angle", choices=["trust", "searcher", "own-words"])
    ap.add_argument("--source", default=None, help="where you found their details")
    ap.add_argument("--followup", action="store_true", help="print the one follow-up instead")
    a = ap.parse_args()
    path = ROOT / "demo" / a.slug / "facts.json"
    f = json.loads(path.read_text())
    if a.followup:
        first = f.get("first_name") or "there"
        print(f"Reply in the same thread (subject: Re: {(f.get('pitch') or {}).get('subject', 'your original subject')})\n")
        print(f"Hi {first}, I've attached how your preview looks on a phone, "
              f"and I'm happy to change the wording or colours so it feels more like you. "
              f"Want me to keep it live, or take it down? If you'd rather I left you alone, just say.\n\nSam\n"
              f"How I look after your details: {PRIVACY}")
        print(f"\nAttach: followups/{a.slug}.png (make it with tools/followup_shot.py {a.slug})")
        return
    if not a.angle:
        ap.error("--angle is needed for a first email")
    subject, body = draft(f, a.angle)
    src = a.source or (f.get("reviews") or {}).get("source") or "[source]"
    body = body.replace("{source}", src)
    err, warn, words = check({"slug": a.slug, "subject": subject, "body": body}, set())
    f["pitch"] = {"angle": a.angle, "subject": subject, "drafted_at": datetime.date.today().isoformat(),
                  "lint": "pass" if not err else "fail"}
    path.write_text(json.dumps(f, indent=2, ensure_ascii=False) + "\n")
    to = f.get("email") or ""
    print(f"To: {to}\nSubject: {subject}\n\n{body}\n")
    print(f"mailto:{to}?subject={quote(subject)}&body={quote(body.replace(chr(10), chr(13) + chr(10)), safe='')}\n")
    print(f"lint: {'PASS' if not err else 'FAIL'} ({words} words)")
    for x in err:
        print(f"  error: {x}")
    for x in warn:
        print(f"  warn:  {x}")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
