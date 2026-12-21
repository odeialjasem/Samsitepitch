"""One-off: compile each demo's Tailwind (from the play CDN) to static inline CSS.

Needs the Tailwind v3 CLI: python3 tools/migrate/static_tailwind.py <dir with node_modules/.bin/tailwindcss>
"""
import json, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
CLI = pathlib.Path(sys.argv[1]) / "node_modules" / ".bin" / "tailwindcss"
CDN = re.compile(r'<script src="https://cdn\.tailwindcss\.com[^"]*"></script>\n?')
CFG = re.compile(r"<script>tailwind\.config = (\{.*?\});</script>\n?", re.S)

for page in sorted(ROOT.glob("demo/*/index.html")):
    s = page.read_text()
    if not CDN.search(s):
        continue
    m = CFG.search(s)
    theme = json.loads(m.group(1)).get("theme", {}) if m else {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "tailwind.config.js").write_text(
            f"module.exports = {{content: [{json.dumps(str(page))}], theme: {json.dumps(theme)}, plugins: []}};\n")
        (tmp / "in.css").write_text("@tailwind base;\n@tailwind components;\n@tailwind utilities;\n")
        subprocess.run([str(CLI), "-c", str(tmp / "tailwind.config.js"), "-i", str(tmp / "in.css"),
                        "-o", str(tmp / "out.css"), "--minify"], check=True, capture_output=True)
        css = (tmp / "out.css").read_text()
    s = CDN.sub("", s)
    s = CFG.sub("", s) if m else s
    s = s.replace("</head>", f'<style id="tw">{css}</style>\n</head>', 1)
    page.write_text(s)
    print(f"{page.parent.name}: {len(css) // 1024} KB static CSS")
