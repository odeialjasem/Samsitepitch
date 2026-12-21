"""Photo library: pick non-repeating photos, and top the library up from Unsplash.

  python3 tools/photos.py report                    # how often each photo is used
  python3 tools/photos.py pick <tag> [--avoid N]    # least-used photo with that tag
  UNSPLASH_ACCESS_KEY=... python3 tools/photos.py fetch "<query>" <tag> [count]

The key comes from the environment only. Never commit it.
"""
import env  # noqa: F401  (loads .env)
import json, os, pathlib, sys, urllib.parse, urllib.request

LIB = pathlib.Path(__file__).resolve().parent.parent / "assets" / "photos"
MANIFEST = LIB / "manifest.json"


def load():
    return json.loads(MANIFEST.read_text())


def save(items):
    MANIFEST.write_text(json.dumps(items, indent=2) + "\n")


def pick(tag, avoid=()):
    """Least-used photo with the tag that none of the `avoid` slugs use."""
    pool = [p for p in load() if tag in p["tags"] and not set(p["used_in"]) & set(avoid)]
    if not pool:
        sys.exit(f"no unused '{tag}' photo left; fetch more with: photos.py fetch")
    return min(pool, key=lambda p: len(p["used_in"]))


def fetch(query, tag, count=10):
    key = os.environ.get("UNSPLASH_ACCESS_KEY")
    if not key:
        sys.exit("set UNSPLASH_ACCESS_KEY (free at unsplash.com/developers)")
    url = "https://api.unsplash.com/search/photos?" + urllib.parse.urlencode(
        {"query": query, "per_page": count, "orientation": "landscape", "content_filter": "high"})
    req = urllib.request.Request(url, headers={"Authorization": f"Client-ID {key}", "Accept-Version": "v1"})
    results = json.load(urllib.request.urlopen(req))["results"]
    items, have = load(), {p.get("unsplash_id") for p in load()}
    for r in results:
        if r["id"] in have:
            continue
        name = f"u-{r['id']}.jpg"
        try:
            # Unsplash API guidelines: trigger the download endpoint for every photo kept
            urllib.request.urlopen(urllib.request.Request(r["links"]["download_location"],
                                                          headers={"Authorization": f"Client-ID {key}"}))
            urllib.request.urlretrieve(r["urls"]["raw"] + "&w=1400&q=68&fm=jpg", LIB / name)
        except urllib.error.HTTPError as ex:
            print(f"stopped at {r['id']}: HTTP {ex.code} (the free key allows 50 requests an hour)")
            break
        items.append({"file": name, "alt": r.get("alt_description") or query, "tags": [tag],
                      "source": "Unsplash", "licence": "Unsplash License", "unsplash_id": r["id"],
                      "credit": r["user"]["name"], "used_in": []})
        print("added", name)
    save(items)


def main():
    cmd = sys.argv[1:] or ["report"]
    if cmd[0] == "report":
        for p in sorted(load(), key=lambda p: -len(p["used_in"])):
            flag = "  OVERUSED" if len(p["used_in"]) > 2 else ""
            print(f"{len(p['used_in']):2}  {p['file']:18} {','.join(p['tags']):18} {p['alt'][:40]}{flag}")
        print(f"{len(load())} photos (target: 40+)")
    elif cmd[0] == "pick":
        n = int(cmd[cmd.index("--avoid") + 1]) if "--avoid" in cmd else 0
        print(pick(cmd[1], avoid=cmd[3:3 + n] if n else ())["file"])
    elif cmd[0] == "fetch":
        fetch(cmd[1], cmd[2], int(cmd[3]) if len(cmd) > 3 else 10)


if __name__ == "__main__":
    main()
