import json, unittest
from datetime import datetime, timezone
from pathlib import Path
from osint.analyze import analyze, dedupe, grade, has, trends
from osint.collect import parse_gdelt, parse_mastodon, parse_rss

CFG = json.loads((Path(__file__).parents[1] / "config.json").read_text())

class Tests(unittest.TestCase):
    def test_word_boundary(self):
        self.assertTrue(has("port", "Two ports closed"))
        self.assertFalse(has("port", "Annual report"))

    def test_grade_rejects_lookalike(self):
        t = CFG["source_reliability"]
        self.assertEqual(grade("https://www.bbc.com/x", t), "B")
        self.assertEqual(grade("https://notbbc.com/x", t), "F")

    def test_analyze_and_dedupe(self):
        i = {"title": "Tanker attack in Arabian Sea", "url": "https://a.com/1", "kind": "news",
             "published": "2026-12-23T00:00:00+00:00"}
        r = analyze(i, CFG)
        self.assertIn("trade_disruption", r["categories"])
        self.assertEqual(r["locations"], ["Arabian Sea"])
        self.assertEqual(r["severity"], 3)
        self.assertEqual(len(dedupe([i, dict(i)])), 1)
        now = datetime(2026, 12, 23, 1, tzinfo=timezone.utc)
        self.assertEqual(trends([r], now)["trade_disruption"], (1, 0))

    def test_parsers(self):
        g = b'{"articles":[{"title":"T","url":"u","seendate":"20261223T010000Z"}]}'
        m = b'[{"content":"<p>Hi &amp; bye</p>","url":"u","created_at":"2026-12-23T01:00:00.000Z"}]'
        x = b"<rss><channel><item><title>T</title><link>u</link><pubDate>Wed, 23 Dec 2026 01:00:00 GMT</pubDate></item></channel></rss>"
        self.assertEqual(parse_gdelt(g)[0]["title"], "T")
        self.assertEqual(parse_mastodon(m)[0]["title"], "Hi & bye")
        self.assertEqual(parse_rss(x)[0]["url"], "u")

if __name__ == "__main__":
    unittest.main()
