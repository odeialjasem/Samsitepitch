"""python3 -m unittest discover tests"""
import json, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from check_facts import check


def run(raw=None, **facts):
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "test-firm-ltd" / "facts.json"
        path.parent.mkdir()
        path.write_text(json.dumps({"slug": "test-firm-ltd", **facts}) if raw is None else raw)
        return check(path)


class CheckFacts(unittest.TestCase):
    def test_good_facts_pass(self):
        claims = [{"text": "Gas Safe registered", "source": "https://example.com"}]
        self.assertEqual(run(design="setts", phone="01612345678", reviews=None, claims=claims), ([], []))

    def test_broken_files(self):
        self.assertIn("invalid JSON", run(raw="{")[0][0])
        self.assertIn("slug doesn't match folder", run(slug="other")[0])
        for phone in ("0161 234 5678", "+441612345678", "0161234567"):
            self.assertIn("isn't an 11-digit UK number", run(phone=phone)[0][0])

    def test_gaps_block_only_pages_ready_to_build(self):
        gaps = {"town": None, "claims": [{"text": "24 hour call-outs"}]}
        found = ["empty fields: town", "no source: 24 hour call-outs"]
        self.assertEqual(run(design="setts", **gaps), (found, []))
        errors, warns = run(**gaps)
        self.assertEqual((errors, warns[:2], len(warns)), ([], found, 3))

    def test_harmless_claim_has_no_risk_warning(self):
        self.assertEqual(run(claims=[{"text": "Tidy work"}])[1], ["no source: Tidy work"])


if __name__ == "__main__":
    unittest.main()
