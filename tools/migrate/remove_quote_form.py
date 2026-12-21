"""One-off: swap the dead quote form in the hand-built demos for a 'text a photo' panel."""
import json, pathlib, re
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parents[2]
FORM_JS = re.compile(r"<script>\s*\(function\(\)\{var f=document\.getElementById\('quote-form'\).*?</script>\n?", re.S)

for page in sorted(ROOT.glob("demo/*/index.html")):
    s = page.read_text()
    if "<form" not in s:
        continue
    f = json.loads((page.parent / "facts.json").read_text())
    tel, shown = f["phone"], f["phone_display"]
    if f.get("mobile"):
        body = quote(f"Hi, it's about a job at postcode: ")
        action = f'<a href="sms:{tel}?&body={body}" class="mt-6 inline-flex items-center rounded-xl bg-accent px-5 py-4 font-semibold text-onaccent">Text a photo</a>'
        steps = ["Take a photo of the job: the boiler and its display, the leak, or the room.",
                 f"Text it to {shown} with your postcode.",
                 "You'll get a reply with the next step."]
    else:
        action = f'<a href="tel:{tel}" class="mt-6 inline-flex items-center rounded-xl bg-accent px-5 py-4 font-semibold text-onaccent">Call {shown}</a>'
        steps = ["Ring and say what the job is and where.", "Have a photo ready if you can.",
                 "You'll get a time to come out."]
    panel = ('<div class="lg:col-span-3 rounded-2xl bg-white/5 p-8 ring-1 ring-white/10">\n'
             '      <h3 class="text-xl font-bold text-white">The quickest way to a price</h3>\n'
             '      <ol class="mt-4 list-decimal space-y-3 pl-5 text-slate-300">'
             + "".join(f"<li>{x}</li>" for x in steps) + "</ol>\n      " + action + "\n    </div>")
    s, n = re.subn(r"<form.*?</form>", panel, s, count=1, flags=re.S)
    s = FORM_JS.sub("", s)
    s = s.replace(">Request a quote</h2>", ">Get a price</h2>")
    page.write_text(s)
    print(f"{page.parent.name}: form replaced ({'text' if f.get('mobile') else 'call'})")
