"""Static integration checks for Telegram Mini App frontend assets."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import unittest


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
INDEX_FILE = REPOSITORY_ROOT / "index.html"


class ScriptSourceParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "script":
            return
        attributes = dict(attrs)
        source = attributes.get("src")
        if source:
            self.sources.append(source)


class FrontendAssetIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = INDEX_FILE.read_text(encoding="utf-8")
        cls.parser = ScriptSourceParser()
        cls.parser.feed(cls.html)

    def test_local_script_references_exist_and_are_cache_busted(self):
        local_sources = [
            source for source in self.parser.sources
            if urlsplit(source).path.startswith("/static/")
        ]
        self.assertTrue(local_sources, "No local frontend scripts were found.")

        for source in local_sources:
            with self.subTest(source=source):
                parsed = urlsplit(source)
                asset_path = REPOSITORY_ROOT / parsed.path.lstrip("/")
                self.assertTrue(asset_path.is_file(), f"Missing frontend asset: {parsed.path}")
                self.assertTrue(
                    parse_qs(parsed.query).get("v"),
                    f"Local script is missing its cache-busting version: {source}",
                )

    def test_script_sources_are_not_loaded_more_than_once(self):
        self.assertEqual(
            len(self.parser.sources),
            len(set(self.parser.sources)),
            "A script source is included more than once in index.html.",
        )

    def test_telegram_web_app_sdk_is_included(self):
        self.assertIn("https://telegram.org/js/telegram-web-app.js", self.parser.sources)


if __name__ == "__main__":
    unittest.main()
