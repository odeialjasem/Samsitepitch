"""Add (or remove) cookieless GoatCounter view counts, and call and text button taps, on every demo.

  python3 tools/analytics.py add <goatcounter-code>    # e.g. samsitepitch -> samsitepitch.goatcounter.com
  python3 tools/analytics.py remove

GoatCounter sets no cookies and stores no personal data, so no cookie banner is needed. Each demo
is counted under its own path (/demo/<slug>/), and taps as events named call/demo/<slug>/ and text/demo/<slug>/. Emails stay plain text with no tracking.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = re.compile(r"<!-- views:start -->.*?<!-- views:end -->\n", re.S)


TAPS = ("<script>document.querySelectorAll('a[href^=\"tel:\"],a[href^=\"sms:\"]').forEach(a=>{"
        "const k=a.protocol=='tel:'?'call':'text';a.dataset.goatcounterClick=k+location.pathname;"
        "a.dataset.goatcounterTitle=k+' button tapped'})</script>\n")


def snippet(code):
    return (f'<!-- views:start -->\n{TAPS}<script data-goatcounter="https://{code}.goatcounter.com/count" '
            f'async src="https://gc.zgo.at/count.js"></script>\n<!-- views:end -->\n')


def main(args):
    if not args or args[0] not in ("add", "remove") or (args[0] == "add" and len(args) < 2):
        sys.exit(__doc__)
    for page in sorted(ROOT.glob("demo/*/index.html")):
        s = MARK.sub("", page.read_text())
        if args[0] == "add":
            if not re.fullmatch(r"[a-z0-9-]+", args[1]):
                sys.exit("code should be the lowercase GoatCounter site code")
            s = s.replace("</body>", snippet(args[1]) + "</body>", 1)
        page.write_text(s)
        print(f"{args[0]}: {page.parent.name}")


if __name__ == "__main__":
    main(sys.argv[1:])
