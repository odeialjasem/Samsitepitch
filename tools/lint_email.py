"""Lint pitch emails before O approves them.

  python3 tools/lint_email.py drafts.json     # [{"slug", "subject", "body"}, ...]

Exit 1 if any email has an error. Rules come from CLAUDE.md section 4 and the "Writing cold emails
that sound human" doc.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BANNED = ["hope this email finds you", "came across", "reach out", "touch base", "online presence", "elevate",
          "enhance", "transform", "unlock", "leverage", "harness", "streamline", "seamless", "cutting-edge",
          "innovative", "digital age", "don't hesitate", "amazing", "incredible", "delve", "pivotal",
          "at your earliest convenience", "free website", "quick question", "just bumping", "never heard back",
          "optimize", "solution", "game-changer", "boost"]
RISKY = re.compile(r"gas safe|24[- ]?(?:hour|hr|/7)|\d+(?:\.\d)? from \d+|(?:\d+\+?|ten|twenty|thirty|forty|fifty) years|which\?|checkatrade|worcester bosch|accredit",
                   re.I)


OPT_OUT = re.compile(r"leave you be|won't bother you|left you alone")  # n8n's Lint Gate uses the same list
ROBOTIC = re.compile(r"(?:reply|text)(?: with)? \W?(?:stop|no thanks)|unsubscribe")
FOUND = {"google": "google.com/maps", "which? trusted traders": "which.co.uk", "buy with confidence": "buywithconfidence"}  # what we say -> what a source URL must contain
PRIVACY = "samsitepitch.co.uk/#privacy"  # UK GDPR: tell people how their details are used
MAX_GRADE = 5  # Flesch-Kincaid grade; reading age is about grade + 5, so 5 is roughly age 10


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w) or w
    return max(1, len(re.findall(r"[aeiouy]+", w)))


def grade(text):
    """Flesch-Kincaid grade of the message, ignoring links."""
    text = re.sub(r"\S+\.(?:co\.uk|com|uk)\S*", "", text)
    sentences = max(1, len(re.findall(r"[.!?]+(?:\s|$)", text)))
    words = re.findall(r"[A-Za-z']+", text)
    if not words:
        return 0
    return 0.39 * len(words) / sentences + 11.8 * sum(map(syllables, words)) / len(words) - 15.59


def split(body):
    """Message text before the sign-off (a line that's just 'Sam' or 'Cheers,')."""
    m = re.search(r"\n\s*(?:Cheers,?|Thanks,?|Sam)\s*\n", body)
    return (body[:m.start()], body[m.start():]) if m else (body, "")


def check(mail, openers):
    err, warn = [], []
    subj, body, slug = mail["subject"], mail["body"], mail["slug"]
    text, sign = split(body)
    words = len(re.findall(r"[A-Za-z0-9'£.?-]+", text))
    if not 50 <= words <= 90:
        err.append(f"{words} words (50-90)")
    elif words > 80:
        warn.append(f"{words} words: aim for 80 or under")
    g = grade(text)
    if g > MAX_GRADE + 2:
        err.append(f"reading grade {g:.1f}: too hard (aim for {MAX_GRADE} or under, about age 9-10)")
    elif g > MAX_GRADE:
        warn.append(f"reading grade {g:.1f} (aim for {MAX_GRADE} or under): shorter sentences, plainer words")
    sw = subj.split()
    if not 2 <= len(sw) <= 6:
        err.append(f"subject is {len(sw)} words (2-6)")
    if sum(w[0].isupper() for w in sw[1:] if w[0].isalpha()) > 1:
        warn.append("subject looks like Title Case")
    for ph in re.findall(r"\[[^\]\n]{1,40}\]|\{[^}\n]{1,40}\}", subj + body):
        err.append(f"placeholder left in: {ph}")
    links = re.findall(r"(?:https?://)?[\w.-]+\.(?:co\.uk|com|uk|net|org)(?:/[^\s]*)?", body)
    links = [l for l in links if "@" not in l and not l.lower().startswith(("sam@",))]
    links = [l for l in links if "/" in l and PRIVACY not in l]
    if PRIVACY not in body:
        err.append(f"no privacy link ({PRIVACY})")
    if len(links) != 1:
        err.append(f"{len(links)} links (need exactly 1, plus the privacy link)")
    elif f"samsitepitch.co.uk/demo/{slug}" not in links[0]:
        err.append(f"link isn't this lead's demo: {links[0]}")
    low = re.sub(r"\S*samsitepitch\S*", "", body.lower())  # a firm's own name in the link is not our wording
    err += [f"banned phrase: {b}" for b in BANNED if b in low]
    if "—" in body or " – " in body:
        err.append("long dash")
    if re.search(r"\b\w+, \w+(?: \w+)?,? and \w+", text.rsplit("\n\n", 1)[0]):  # the last line is the question
        warn.append("possible list of three")
    if not OPT_OUT.search(low):
        err.append("no easy way to say no")
    if ROBOTIC.search(low):
        err.append("robotic opt-out line: put it in the question, in plain words")
    if not re.search(r"found (?:you|your details)", low):
        err.append("no 'where I found you' line")
    if not re.search(r"\?\s*(?:no worries|$)", text.strip(), re.I | re.M) and text.count("?") == 0:
        err.append("no question")
    if text.count("?") > 2:
        warn.append(f"{text.count('?')} questions (aim for 1)")
    first = re.split(r"(?<=[.!?])\s", text.split("\n", 2)[-1].strip(), maxsplit=1)[0][:40].lower()
    if first in openers:
        err.append("same opening line as another email in this batch")
    openers.add(first)
    facts = ROOT / "demo" / slug / "facts.json"
    if facts.exists():
        f = json.loads(facts.read_text())
        squash = lambda x: re.sub(r"[\s-]|our", "", x.lower())
        sourced = [c for c in f.get("claims") or [] if c.get("source")]
        rev = f.get("reviews") if (f.get("reviews") or {}).get("source") else None
        known = squash(json.dumps([sourced, rev]))
        urls = " ".join([c["source"] for c in sourced] + ([rev.get("url") or ""] if rev else [])).lower()
        found = re.search(r"found (?:you|your details) (?:on|through) ([^.]+)", low)
        if found:
            place = next((k for k in FOUND if k in found[1]), None)
            own = [u for u in urls.split() if not re.search(r"which\.co\.uk|buywithconfidence|company-information|checkatrade|planningportal|nationalgas", u)]
            if (place and FOUND[place] not in urls) or (not place and not ("your website" in found[1] and own)):
                err.append(f"'I found you' source isn't in facts.json: {found[1].strip()}")
        for claim in RISKY.findall(text):
            if squash(claim) not in known:
                err.append(f"claim has no source in facts.json: {claim}")
    else:
        warn.append("no facts.json for this slug, so claims can't be checked")
    return err, warn, words


def main(path):
    mails, openers, bad = json.loads(pathlib.Path(path).read_text()), set(), 0
    for m in mails:
        err, warn, words = check(m, openers)
        print(f"{'FAIL' if err else 'ok  '}  {m['slug']} ({words} words, grade {grade(split(m['body'])[0]):.1f}): {m['subject']}")
        for x in err:
            print(f"        error: {x}")
        for x in warn:
            print(f"        warn:  {x}")
        bad += bool(err)
    print(f"\n{len(mails) - bad}/{len(mails)} emails pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
