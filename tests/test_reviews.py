import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from designs.reviews import from_facts, heading, section  # noqa: E402


def facts(quotes, short="Which?", count=67):
    return {"reviews": {"short": short, "count": count, "url": "https://example.com/", "quotes": quotes}}


class Reviews(unittest.TestCase):
    def test_no_quotes_no_section(self):
        self.assertEqual(from_facts(facts([])), "")
        self.assertEqual(from_facts({"reviews": None}), "")

    def test_count_is_never_rounded_up(self):
        for count, words in ((251, "Over 250+ "), (250, "Over 200+ "), (32, "Over 30+ "), (30, "Over 20+ "), (12, "12 ")):
            self.assertTrue(heading(count, "Which?").replace("<b>", "").replace("</b>", "").startswith(words), count)
        self.assertEqual(heading(6, "Which?"), "What our customers say")

    def test_google_only_when_it_is_google(self):
        page = from_facts(facts([["Good job.", "Peter, Bury, May 2025. Which? Trusted Traders"]]))
        self.assertNotIn("Google", page)
        self.assertNotIn("#4285F4", page)
        self.assertIn("Read more on Which?", page)

    def test_stars_only_when_known(self):
        self.assertNotIn("out of 5 stars", from_facts(facts([["Good job.", "Peter"]])))
        self.assertIn("4 out of 5 stars", from_facts(facts([["Good job.", "Peter", 4]])))

    def test_quote_from_own_website_says_so(self):
        page = from_facts(facts([["Good job.", "Julie H, flat garage roof. From Thomas Roofing's website."]]))
        self.assertIn("Flat garage roof, from their website", page)

    def test_overall_rating_is_the_sources_own(self):
        f = facts([["Good job.", "Peter"]])
        self.assertNotIn('class="rv-avg"', from_facts(f))
        f["reviews"]["score"] = "4.9"
        self.assertIn('style="width:98.0%"', from_facts(f))

    def test_real_reviewers_never_get_a_stock_face(self):
        self.assertNotIn("<img", from_facts(facts([["Good job.", "Peter"]])))

    def test_two_or_more_become_a_button(self):
        two = from_facts(facts([["Good job.", "Peter"], ["Tidy work, and he swept up after.", "Sue. From Bell's website."]]))
        self.assertIn('class="rv-open" href="#reviews-all"', two)
        self.assertIn("Sue, from their website", two)
        self.assertEqual(two.count('id="reviews"'), 1)
        self.assertNotIn("rv-open", from_facts(facts([["Good job.", "Peter"]])))

    def test_button_never_cuts_a_comment_short(self):
        long = "word " * 60
        self.assertIn("“Short one.”", from_facts(facts([[long, "Peter"], ["Short one.", "Sue"]])))

    def test_words_are_escaped(self):
        self.assertNotIn("<script>x", section([{"text": "<script>x</script>", "name": "A"}], "Which?", scripts=False))


if __name__ == "__main__":
    unittest.main()
