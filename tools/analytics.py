"""Add (or remove) cookieless GoatCounter view counts, and call and text button taps, on every demo.

  python3 tools/analytics.py add <goatcounter-code>    # e.g. samsitepitch -> samsitepitch.goatcounter.com
  python3 tools/analytics.py remove

assets/views.js does the counting with our own copy of GoatCounter's count.js. No cookies, so no banner, but UK law (PECR)
still needs clear information and an easy way to say no: every demo links to the privacy notice, which has a "Don't count my
visits" button, and browsers that send Global Privacy Control or Do Not Track are never counted. Each demo is counted under
its own path, and taps as call/demo/<slug>/ and text/demo/<slug>/. Emails have no tracking.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = re.compile(r"<!-- views:start -->.*?<!-- views:end -->\n", re.S)


def snippet(code, base="../../"):
    return f'<!-- views:start -->\n<script src="{base}assets/views.js" data-code="{code}" defer></script>\n<!-- views:end -->\n'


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
