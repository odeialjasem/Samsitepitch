"""Photo library: pick non-repeating photos, and top the library up from Unsplash.

  python3 tools/photos.py report                    # how often each photo is used
  python3 tools/photos.py pick <tag> [--avoid N]    # least-used photo with that tag
  python3 tools/photos.py search "<query>" [...]    # contact sheets in ~/.cache/unsplash, thumbnails only
  python3 tools/photos.py keep <id> <tag> "<alt>"   # add one searched photo to the library
  python3 tools/photos.py owed                      # send Unsplash the download calls the hourly limit delayed

Always search, look at the sheet, then keep: never add a photo nobody has looked at.

The key comes from the environment only. Never commit it.
"""
import env  # noqa: F401  (loads .env)
import io, json, os, pathlib, re, sys, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

LIB = pathlib.Path(__file__).resolve().parent.parent / "assets" / "photos"
MANIFEST = LIB / "manifest.json"
CACHE = pathlib.Path.home() / ".cache" / "unsplash"
OWED = pathlib.Path.home() / ".cache" / "unsplash-owed.json"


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


def api(url):
    key = os.environ.get("UNSPLASH_ACCESS_KEY")
    if not key:
        sys.exit("set UNSPLASH_ACCESS_KEY (free at unsplash.com/developers)")
    return urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": f"Client-ID {key}", "Accept-Version": "v1"}))


def search(query):
    from PIL import Image, ImageDraw
    found = json.load(api("https://api.unsplash.com/search/photos?" + urllib.parse.urlencode(
        {"query": query, "per_page": 15, "orientation": "landscape", "content_filter": "high"})))["results"]
    CACHE.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1500, 660), "white")
    for i, r in enumerate(found):
        im = Image.open(io.BytesIO(urllib.request.urlopen(r["urls"]["small"]).read())).convert("RGB")
        im.thumbnail((290, 195))
        x, y = i % 5 * 300, i // 5 * 220
        sheet.paste(im, (x, y))
        ImageDraw.Draw(sheet).text((x + 2, y + 198), r["id"], fill="black")
        (CACHE / f"{r['id']}.json").write_text(json.dumps(r))
    out = CACHE / (re.sub(r"\W+", "-", query) + ".png")
    sheet.save(out)
    return out


def owe(url=None):
    """Unsplash asks for this call on every photo used. Past the hourly limit, note it and send it later."""
    todo = json.loads(OWED.read_text()) if OWED.exists() else []
    todo += [url] if url else []
    while todo:
        try:
            api(todo[0])
        except urllib.error.HTTPError as ex:
            if ex.code != 403:
                raise
            break
        todo.pop(0)
    OWED.write_text(json.dumps(todo))
    return len(todo)


def keep(uid, tag, alt):
    items = load()
    if any(p.get("unsplash_id") == uid for p in items):
        return
    r = json.loads((CACHE / f"{uid}.json").read_text())
    owe(r["links"]["download_location"])
    name = f"u-{uid}.jpg"
    urllib.request.urlretrieve(r["urls"]["raw"] + "&w=1600&q=72&fm=jpg", LIB / name)
    items.append({"file": name, "alt": alt, "tags": tag.split(","), "source": "Unsplash", "licence": "Unsplash License",
                  "unsplash_id": uid, "credit": r["user"]["name"], "used_in": []})
    save(items)
    print("added", name)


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
        sys.exit("use search, then keep")
    elif cmd[0] == "search":
        with ThreadPoolExecutor(4) as pool:
            for out in pool.map(search, cmd[1:]):
                print(out)
    elif cmd[0] == "owed":
        print(f"{owe()} download calls still to send")
    elif cmd[0] == "keep":
        keep(*cmd[1:4])


if __name__ == "__main__":
    main()
