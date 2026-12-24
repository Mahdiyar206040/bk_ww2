"""Regression tests for the deployment smoke-check URL boundary."""

import unittest
from unittest.mock import patch

from scripts.smoke_check import SmokeCheckError, fetch_json, normalize_base_url


class SmokeCheckUrlValidationTests(unittest.TestCase):
    def test_accepts_https_base_url(self):
        self.assertEqual(normalize_base_url("https://staging.example"), "https://staging.example")

    def test_accepts_local_http_base_url(self):
        self.assertEqual(normalize_base_url("http://localhost:8765"), "http://localhost:8765")

    def test_rejects_non_http_schemes(self):
        for value in ("file:///etc/passwd", "ftp://staging.example", "javascript:alert(1)"):
            with self.subTest(value=value):
                with self.assertRaises(SmokeCheckError):
                    normalize_base_url(value)

    def test_rejects_remote_plain_http(self):
        with self.assertRaises(SmokeCheckError):
            normalize_base_url("http://staging.example")

    def test_rejects_embedded_credentials(self):
        with self.assertRaises(SmokeCheckError):
            normalize_base_url("https://user:password@staging.example")

    def test_rejects_path_query_and_fragment_in_base_url(self):
        for value in (
            "https://staging.example/api",
            "https://staging.example?token=secret",
            "https://staging.example#fragment",
        ):
            with self.subTest(value=value):
                with self.assertRaises(SmokeCheckError):
                    normalize_base_url(value)

    def test_fetch_json_rejects_unsafe_url_before_network_access(self):
        with patch("scripts.smoke_check.urlopen") as open_url:
            for value in ("file:///etc/passwd", "http://remote.example/health"):
                with self.subTest(value=value):
                    with self.assertRaises(SmokeCheckError):
                        fetch_json(value)
            open_url.assert_not_called()


if __name__ == "__main__":
    unittest.main()
