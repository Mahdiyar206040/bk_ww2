"""Safety and validation tests for operational helper scripts."""
import unittest

from scripts.local_load_test import validate_target
from scripts.smoke_check import SmokeCheckError, normalize_base_url


class OperationalToolSafetyTests(unittest.TestCase):
    def test_smoke_check_accepts_https_staging_url(self):
        self.assertEqual(
            normalize_base_url(" https://staging.example.onrender.com/ "),
            "https://staging.example.onrender.com",
        )

    def test_smoke_check_rejects_plain_http_remote_host(self):
        with self.assertRaises(SmokeCheckError):
            normalize_base_url("http://example.com")

    def test_smoke_check_rejects_embedded_credentials(self):
        with self.assertRaises(SmokeCheckError):
            normalize_base_url("https://user:password@example.com")

    def test_load_probe_accepts_localhost_only(self):
        self.assertEqual(
            validate_target("http://127.0.0.1:8080", 5, 10),
            "http://127.0.0.1:8080",
        )

    def test_load_probe_rejects_remote_hosts(self):
        with self.assertRaises(ValueError):
            validate_target("https://bk-ww2.onrender.com", 2, 5)

    def test_load_probe_bounds_concurrency_and_duration(self):
        with self.assertRaises(ValueError):
            validate_target("http://localhost:8080", 21, 5)
        with self.assertRaises(ValueError):
            validate_target("http://localhost:8080", 2, 31)


if __name__ == "__main__":
    unittest.main()
