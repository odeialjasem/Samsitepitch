"""python3 -m unittest discover tests"""
import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from lint_email import check

BODY = """Hi there,

One of your customers said you swept up before you left. People remember that sort of thing for years after.

I'm Sam. I've made a preview of what your website could look like, with your number right at the top:
samsitepitch.co.uk/demo/{slug}/

It could help a few more people nearby find you and ring.

Worth a look? If not, just say and I'll leave you be.

Sam
I found you on Which? Trusted Traders. How I look after your details: samsitepitch.co.uk/#privacy"""


def errors(old="", new="", slug="test-firm-ltd", subject="A page for you", openers=None):
    body = BODY.format(slug=slug)
    assert old in body
    return check({"slug": slug, "subject": subject, "body": body.replace(old, new) if old else body}, set() if openers is None else openers)[0]


class LintEmail(unittest.TestCase):
    def test_good_email_passes(self):
        self.assertEqual(errors(), [])

    def test_bad_bodies(self):
        link = "samsitepitch.co.uk/demo/test-firm-ltd/"
        for old, new, want in [
            ("there", "[name]", "placeholder"),
            (" How I look after your details: samsitepitch.co.uk/#privacy", "", "no privacy link"),
            (link, "samsitepitch.co.uk/demo/other-firm/", "isn't this lead's demo"),
            (link, f"{link} {link}", "links (need exactly 1"),
            ("a few more", "seamless", "banned phrase"),
            ("ring.", "ring — today.", "long dash"),
            ("just say", "reply STOP", "robotic opt-out"),
            (" If not, just say and I'll leave you be.", "", "no easy way to say no"),
            ("Hi there,", "Hi there, " + "word " * 60, "words (50-90)"),
            ("I found you on Which? Trusted Traders. ", "", "where I found you"),
        ]:
            with self.subTest(want=want):
                got = errors(old, new)
                self.assertTrue(any(want in e for e in got), got)

    def test_subject_length(self):
        self.assertTrue(any("subject is" in e for e in errors(subject="Hello")))

    def test_same_opener_twice(self):
        seen = set()
        errors(openers=seen)
        self.assertTrue(any("same opening line" in e for e in errors(openers=seen)))

    def test_claims_and_source_must_be_in_facts(self):
        real = "stove-care-ltd"  # found on Buy With Confidence, not Which?
        self.assertTrue(any("source isn't in facts.json" in e for e in errors(slug=real)))
        self.assertTrue(any("source isn't in facts.json" in e for e in errors("Which? Trusted Traders", "the moon", slug=real)))
        self.assertFalse(any("source isn't" in e for e in errors("Which? Trusted Traders", "Buy With Confidence", slug=real)))
        self.assertTrue(any("claim has no source" in e for e in errors("before you left", "and you're Gas Safe", slug=real)))


if __name__ == "__main__":
    unittest.main()
