import json, os, pathlib, sys, tempfile, unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import blog


def art(slug, updated="2026-12-20T09:00:00.000Z", **more):
    return {"slug": slug, "title": f"All about {slug} & more", "meta_description": 'A "quoted" line', "hero_image_url": "", "languageCode": "en",
            "created_at": "2026-12-01T09:00:00.000Z", "updated_at": updated, "published_at": "2026-12-20T09:00:00.000Z", "jsonLd": {"x": 1},
            "content_html": f'<script type="application/ld+json">{{"a":"b"}}</script><h1>All about {slug}</h1><p>Hi &amp; bye</p>'} | more


class Blog(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        (self.root / "tools").mkdir()
        (self.root / "index.html").write_text('<link rel="icon" href="x">')
        self.arts, self.calls, self.broken = [], [], set()

        def api(path, key):
            self.calls.append(path)
            if "?" in path:
                off = int(path.split("offset=")[1])
                return self.arts[off:off + 50]
            slug = path.rsplit("/", 1)[1]
            if slug in self.broken:
                raise blog.Missing(slug)
            return next(a for a in self.arts if a["slug"] == slug)
        for p in (patch.object(blog, "ROOT", self.root), patch.object(blog, "api", api), patch("builtins.print")):
            p.start()
            self.addCleanup(p.stop)

    def read(self, f):
        return (self.root / f).read_text()

    def test_pages_sitemap_and_paging(self):
        self.arts = [art(f"post-{n}") for n in range(53)]
        blog.sync("k")
        self.assertEqual(self.read("blog/index.html").count("<li>"), 53)
        self.assertEqual(self.read("sitemap.xml").count("<url>"), 55)
        p = self.read("blog/post-1.html")
        for want in ('<html lang="en">', "<title>All about post-1 &amp; more</title>", 'canonical" href="https://samsitepitch.co.uk/blog/post-1"',
                     'content="A &quot;quoted&quot; line"', 'og:type" content="article"', 'ld+json">{"a":"b"}</script>', "Hi &amp; bye"):
            self.assertIn(want, p)
        self.assertEqual(p.count("<h1"), 1)

    def test_only_changed_articles_are_fetched(self):
        self.arts = [art("one"), art("two")]
        blog.sync("k")
        self.calls.clear()
        self.arts[1] = art("two", updated="2026-12-21T09:00:00.000Z")
        blog.sync("k")
        self.assertEqual([c for c in self.calls if "by-slug" in c], ["/v1/articles/by-slug/two"])

    def test_a_stale_copy_is_fetched_again(self):
        self.arts = [art("one")]
        blog.sync("k")
        stale, real = self.arts[0], blog.api
        self.arts = [art("one", updated="2026-12-22T09:00:00.000Z", content_html="<h1>One</h1><p>New words</p>")]
        with patch.object(blog, "api", lambda p, k: stale if "by-slug" in p else real(p, k)):
            blog.sync("k")
        self.assertNotIn("New words", self.read("blog/one.html"))
        blog.sync("k")
        self.assertIn("New words", self.read("blog/one.html"))

    def test_failures_keep_the_last_good_copy(self):
        self.arts = [art("one"), art("two")]
        blog.sync("k")
        self.arts[0] = art("one", updated="2026-12-22T09:00:00.000Z")
        self.broken = {"one"}
        blog.sync("k")
        self.assertIn('/blog/one"', self.read("blog/index.html"))
        self.arts = []
        with self.assertRaises(SystemExit):
            blog.sync("k")
        self.assertTrue((self.root / "blog/one.html").exists())

    def test_withdrawn_article_goes_and_bad_slugs_are_ignored(self):
        self.arts = [art("one"), art("two"), art("../../index"), art("index")]
        blog.sync("k")
        self.assertEqual(sorted(json.loads(self.read("tools/blog-state.json"))), ["one", "two"])
        self.arts = [art("two")]
        blog.sync("k")
        self.assertFalse((self.root / "blog/one.html").exists())
        self.assertNotIn("/blog/one", self.read("sitemap.xml"))

    def test_risky_html_is_removed(self):
        html = ('<h1>A</h1><h1>B</h1><script>alert(1)</script><p onclick="x()">Safe</p><a href="javascript:x()">link</a><style>p{}</style>'
                '<iframe src="https://evil.example/x"></iframe><iframe src="https://www.youtube.com/embed/abc"></iframe><p>End</p>')
        self.arts = [art("one", content_html=html, jsonLd=None)]
        blog.sync("k")
        p = self.read("blog/one.html")
        for bad in ("alert(1)", "onclick", "javascript:", "evil.example", "www.youtube.com/", "<style>"):
            self.assertNotIn(bad, p)
        for good in ("Safe", "End", "youtube-nocookie.com/embed/abc", "<h2>B</h2>", '"@type": "Article"'):
            self.assertIn(good, p)


if __name__ == "__main__":
    unittest.main()
