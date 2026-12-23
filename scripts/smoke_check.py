"""Read-only deployment smoke check for Burnt Kingdoms.

Checks only the public liveness endpoint and public country catalog. It never
submits player actions, Telegram credentials, or database mutations.
"""
from __future__ import annotations

import argparse
import json
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class SmokeCheckError(RuntimeError):
    """Raised when a deployment does not pass its read-only smoke checks."""


def normalize_base_url(value: str) -> str:
    value = str(value or "").strip().rstrip("/")
    parsed = urlsplit(value)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        raise SmokeCheckError("Provide a complete http(s) base URL.")
    if parsed.username or parsed.password:
        raise SmokeCheckError("Credentials must not be embedded in the base URL.")
    if parsed.scheme == "http" and parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise SmokeCheckError("Plain HTTP is allowed only for a local development server.")
    return value


def fetch_json(url: str, timeout: float = 8.0) -> dict:
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "BK-WW2-SmokeCheck/1.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            if response.status != 200:
                raise SmokeCheckError(f"{url} returned HTTP {response.status}.")
            payload = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise SmokeCheckError(f"Could not validate {url}: {exc}") from exc
    if not isinstance(payload, dict):
        raise SmokeCheckError(f"{url} did not return a JSON object.")
    return payload


def check_once(base_url: str, timeout: float = 8.0) -> None:
    base_url = normalize_base_url(base_url)
    health = fetch_json(f"{base_url}/health", timeout)
    if health.get("status") != "ok" or health.get("app") != "bk_ww2":
        raise SmokeCheckError("The liveness endpoint returned an unexpected status.")
    catalog = fetch_json(f"{base_url}/api/catalog", timeout)
    if not all(key in catalog for key in ("countries", "factions", "ideologies")):
        raise SmokeCheckError("The public catalog is missing required game metadata.")
    if not isinstance(catalog["countries"], dict) or not catalog["countries"]:
        raise SmokeCheckError("The public country catalog is empty or malformed.")
    if "IR" not in catalog["countries"]:
        raise SmokeCheckError("The public catalog does not contain the expected IR entry.")


def run_with_retries(base_url: str, retries: int = 1, interval: float = 5.0, timeout: float = 8.0) -> None:
    if retries < 1 or retries > 60:
        raise SmokeCheckError("retries must be between 1 and 60.")
    last_error = None
    for attempt in range(retries):
        try:
            check_once(base_url, timeout)
            return
        except SmokeCheckError as exc:
            last_error = exc
            if attempt + 1 < retries:
                time.sleep(interval)
    raise SmokeCheckError(str(last_error))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True, help="Staging or local server base URL.")
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--interval", type=float, default=5.0)
    parser.add_argument("--timeout", type=float, default=8.0)
    args = parser.parse_args()
    try:
        run_with_retries(args.base_url, args.retries, args.interval, args.timeout)
    except SmokeCheckError as exc:
        parser.exit(1, f"SMOKE CHECK FAILED: {exc}\n")
    print("SMOKE CHECK PASSED: /health and /api/catalog are responding correctly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
