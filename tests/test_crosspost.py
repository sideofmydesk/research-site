import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import crosspost  # noqa: E402


def make_edition(root: Path, slug="edition-3", meta=None, title_html=None, body="Body\n"):
    d = root / slug
    d.mkdir()
    (d / "crosspost.md").write_text(body)
    if meta is not None:
        (d / "crosspost.json").write_text(json.dumps(meta))
    if title_html is not None:
        (d / "index.html").write_text(f"<html><title>{title_html}</title></html>")
    return d


class FakeSite:
    def __init__(self, name, existing=None):
        self.name, self.existing, self.posted = name, existing, []

    def find(self, url):
        return self.existing

    def publish(self, ed):
        self.posted.append(ed.slug)
        return f"https://{self.name}/{ed.slug}"


class LoadEdition(unittest.TestCase):
    def test_meta_wins(self):
        with tempfile.TemporaryDirectory() as t:
            d = make_edition(Path(t), meta={"title": "T", "tags": ["ai", "proofs"]}, title_html="X | Y")
            ed = crosspost.load_edition(d)
            self.assertEqual((ed.title, ed.tags), ("T", ["ai", "proofs"]))
            self.assertEqual(ed.canonical_url, "https://research.sideofmydesk.com/edition-3/")

    def test_title_from_index_and_default_tags(self):
        with tempfile.TemporaryDirectory() as t:
            d = make_edition(Path(t), title_html="Do A &amp; B? | Side Of My Desk&trade; Research")
            ed = crosspost.load_edition(d)
            self.assertEqual(ed.title, "Do A & B?")
            self.assertEqual(ed.tags, crosspost.DEFAULT_TAGS)

    def test_rejects_bad_input(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            cases = [
                make_edition(root, slug="notes", title_html="x"),
                make_edition(root, slug="edition-4", meta={"title": "T", "tags": ["a", "b", "c", "d", "e"]}),
                make_edition(root, slug="edition-5", meta={"title": "T", "tags": ["Claude-Code"]}),
                make_edition(root, slug="edition-6"),
                make_edition(root, slug="edition-7", title_html="x", body="  \n"),
            ]
            for d in cases:
                with self.subTest(d=d.name):
                    with self.assertRaises(crosspost.CrosspostError):
                        crosspost.load_edition(d)


class Run(unittest.TestCase):
    def setUp(self):
        self.ed = crosspost.Edition("edition-3", "T", ["ai"], "Body")

    def test_dry_run_posts_nothing(self):
        dev, hn = FakeSite("dev"), FakeSite("hn")
        lines = crosspost.run(self.ed, [dev, hn], publish=False)
        self.assertEqual(dev.posted + hn.posted, [])
        self.assertIn("dev: dry run, would post", lines)

    def test_publish_skips_existing(self):
        dev, hn = FakeSite("dev", existing="https://dev/old"), FakeSite("hn")
        with mock.patch.object(crosspost, "wait_for_live") as live:
            lines = crosspost.run(self.ed, [dev, hn], publish=True)
        live.assert_called_once_with(self.ed.canonical_url)
        self.assertEqual((dev.posted, hn.posted), ([], ["edition-3"]))
        self.assertIn("dev: already posted, skipped (https://dev/old)", lines)

    def test_publish_needs_both_secrets(self):
        with tempfile.TemporaryDirectory() as t:
            d = make_edition(Path(t), title_html="T")
            with mock.patch.dict("os.environ", {"DEV_API_KEY": "k"}, clear=True), \
                 mock.patch("builtins.print"):
                self.assertEqual(crosspost.main([str(d), "--mode", "publish"]), 1)


class Payloads(unittest.TestCase):
    def test_dev_payload(self):
        ed = crosspost.Edition("edition-3", "T", ["ai", "research"], "Body")
        with mock.patch.object(crosspost, "http_json", return_value={"url": "u"}) as h:
            self.assertEqual(crosspost.Dev("k").publish(ed), "u")
        kwargs = h.call_args.kwargs
        self.assertEqual(kwargs["headers"], {"api-key": "k"})
        self.assertEqual(kwargs["payload"]["article"]["canonical_url"], ed.canonical_url)
        self.assertTrue(kwargs["payload"]["article"]["published"])

    def test_hashnode_find_matches_canonical_and_payload(self):
        page = {"data": {"publication": {"id": "pub1", "posts": {
            "edges": [{"node": {"url": "https://hn/p", "canonicalUrl": "https://research.sideofmydesk.com/edition-2"}}],
            "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}
        hn = crosspost.Hashnode("tok")
        with mock.patch.object(crosspost, "http_json", return_value=page):
            self.assertEqual(hn.find("https://research.sideofmydesk.com/edition-2/"), "https://hn/p")
            self.assertIsNone(hn.find("https://research.sideofmydesk.com/edition-3/"))
        ed = crosspost.Edition("edition-3", "T", ["ai"], "Body")
        done = {"data": {"publishPost": {"post": {"url": "https://hn/new"}}}}
        with mock.patch.object(crosspost, "http_json", return_value=done) as h:
            self.assertEqual(hn.publish(ed), "https://hn/new")
        inp = h.call_args.kwargs["payload"]["variables"]["input"]
        self.assertEqual((inp["publicationId"], inp["originalArticleURL"]), ("pub1", ed.canonical_url))
        self.assertEqual(h.call_args.kwargs["headers"], {"Authorization": "tok"})


    def test_http_json_reports_non_json_reply_without_secrets(self):
        class Resp:
            status = 200
            headers = {"Content-Type": "text/html"}
            def read(self): return b"<html>\n  Playground  tok-secret </html>"
            def geturl(self): return "https://gql.example/"
            def __enter__(self): return self
            def __exit__(self, *a): return False
        with mock.patch.dict(crosspost.os.environ, {"HASHNODE_TOKEN": "tok-secret"}), \
                mock.patch.object(crosspost.urllib.request, "urlopen", return_value=Resp()):
            with self.assertRaises(crosspost.CrosspostError) as ctx:
                crosspost.http_json("https://gql.example", method="POST", payload={})
        msg = str(ctx.exception)
        self.assertIn("HTTP 200 (text/html) from https://gql.example/, not JSON", msg)
        self.assertIn("Playground", msg)
        self.assertNotIn("tok-secret", msg)

if __name__ == "__main__":
    unittest.main()
