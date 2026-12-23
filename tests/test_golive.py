"""python3 -m unittest discover tests"""
import json, pathlib, re, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from golive import LEFTOVERS, convert


class GoLive(unittest.TestCase):
    def test_every_design_converts_cleanly(self):
        done = set()
        for path in sorted(ROOT.glob("demo/*/facts.json")):
            f = json.loads(path.read_text())
            if f["design"] in done or f.get("example"):
                continue
            done.add(f["design"])
            with self.subTest(design=f["design"]):
                f.update(registered_office="1 High Street, Anytown", registered_in="England and Wales")
                page = convert(f, (path.parent / "index.html").read_text(), "example.co.uk", False, None)
                self.assertEqual(sorted({m.group(0) for m in LEFTOVERS.finditer(page)}), [])
                sends = convert(f, (path.parent / "index.html").read_text(), "example.co.uk", False, None, "https://form.example/abc") if f.get("email") else ""
                if sends:
                    self.assertIn('action="https://form.example/abc"', sends)
                    self.assertNotIn('action="mailto:', sends)
                foot = re.sub(r"<[^>]+>", "", page[page.rfind("<footer"):page.rfind("</footer>")])
                self.assertEqual(foot.count(f["company_number"]), 1, "company number shown once")
                for name in re.findall(r"assets/([\w/-]+\.\w+)", page):
                    self.assertTrue((ROOT / "assets" / name).exists(), name)
        self.assertGreater(len(done), 5)


if __name__ == "__main__":
    unittest.main()
