"""HTTP smoke tests for the public and authenticated Mini App endpoints.

The app is mounted with an isolated SQLite database so these tests never touch
a developer or production database.
"""

import os
import tempfile
from unittest.mock import AsyncMock, patch

_TEST_DB_DIR = tempfile.mkdtemp(prefix="bk-ww2-http-tests-")
os.environ["DB_PATH"] = os.path.join(_TEST_DB_DIR, "http-tests.sqlite3")

import database  # noqa: E402

database.init_db()

from aiohttp import web  # noqa: E402
from aiohttp.test_utils import AioHTTPTestCase  # noqa: E402

import bot  # noqa: E402


class HTTPHandlerRegressionTests(AioHTTPTestCase):
    async def get_application(self):
        app = web.Application()
        app.router.add_get("/health", bot.health_handler)
        app.router.add_get("/api/catalog", bot.catalog_handler)
        app.router.add_options("/api/{a}", bot.options_handler)
        app.router.add_post("/api/{a}", bot.api_handler)
        return app

    async def test_health_endpoint_returns_database_independent_status(self):
        response = await self.client.request("GET", "/health")

        self.assertEqual(response.status, 200)
        self.assertEqual(
            await response.json(),
            {"status": "ok", "app": "bk_ww2"},
        )

    async def test_public_catalog_contains_game_metadata(self):
        response = await self.client.request("GET", "/api/catalog")

        self.assertEqual(response.status, 200)
        payload = await response.json()
        self.assertIn("countries", payload)
        self.assertIn("factions", payload)
        self.assertIn("ideologies", payload)
        self.assertTrue(payload["countries"])
        self.assertIn("IR", payload["countries"])

    async def test_api_rejects_missing_telegram_init_data_with_json_401(self):
        # Production rejects empty initData when a bot token is configured.
        # Force that production auth mode only for this request; the rest of the
        # test suite keeps the local tokenless-development behavior.
        with patch.object(bot, "TOKEN", "ci-test-token"):
            response = await self.client.request(
                "POST", "/api/state", json={"init": ""}
            )

        self.assertEqual(response.status, 401)
        payload = await response.json()
        self.assertIn("err", payload)
        self.assertNotIn("text/html", response.headers.get("Content-Type", ""))

    async def test_api_rejects_malformed_json_with_json_400(self):
        with patch.object(bot, "auth") as auth_mock:
            response = await self.client.request(
                "POST",
                "/api/state",
                data="this is not json",
                headers={"Content-Type": "application/json"},
            )

        self.assertEqual(response.status, 400)
        payload = await response.json()
        self.assertTrue(payload.get("invalid_json"))
        self.assertNotIn("text/html", response.headers.get("Content-Type", ""))
        auth_mock.assert_not_called()

    async def test_api_rejects_non_object_json_without_auth_or_state_changes(self):
        with patch.object(bot, "auth") as auth_mock:
            response = await self.client.request(
                "POST", "/api/economy_build", json=["unexpected", "array"]
            )

        self.assertEqual(response.status, 400)
        payload = await response.json()
        self.assertTrue(payload.get("invalid_body"))
        auth_mock.assert_not_called()

    async def test_api_rejects_authenticated_user_without_numeric_id(self):
        with (
            patch.object(bot, "auth", return_value={"first_name": "Invalid"}),
            patch.object(bot, "check_user_membership", new=AsyncMock()) as membership_mock,
        ):
            response = await self.client.request(
                "POST", "/api/state", json={"init": "signed-test-data"}
            )

        self.assertEqual(response.status, 401)
        self.assertIn("err", await response.json())
        membership_mock.assert_not_awaited()

    async def test_api_rejects_non_object_auth_result(self):
        with (
            patch.object(bot, "auth", return_value=["not", "a", "user"]),
            patch.object(bot, "check_user_membership", new=AsyncMock()) as membership_mock,
        ):
            response = await self.client.request(
                "POST", "/api/state", json={"init": "signed-test-data"}
            )

        self.assertEqual(response.status, 401)
        membership_mock.assert_not_awaited()

    async def test_authenticated_user_without_channel_membership_is_blocked(self):
        with (
            patch.object(bot, "auth", return_value={"id": 81001, "first_name": "CI"}),
            patch.object(bot, "check_user_membership", new=AsyncMock(return_value=(False, [{"username": "required_channel"}]))),
            patch.object(bot, "kget", return_value="live"),
            patch.object(bot, "get_api_state", return_value={"season": "live"}),
        ):
            response = await self.client.request(
                "POST", "/api/economy_build", json={"init": "signed-test-data"}
            )

        self.assertEqual(response.status, 403)
        payload = await response.json()
        self.assertTrue(payload.get("must_join"))
        self.assertIn("missing", payload)

    async def test_authenticated_management_action_is_locked_before_live_season(self):
        with (
            patch.object(bot, "auth", return_value={"id": 81002, "first_name": "CI"}),
            patch.object(bot, "check_user_membership", new=AsyncMock(return_value=(True, []))),
            patch.object(bot, "kget", return_value="wait"),
            patch.object(bot, "get_api_state", return_value={"season": "wait"}),
        ):
            response = await self.client.request(
                "POST", "/api/economy_build", json={"init": "signed-test-data"}
            )

        self.assertEqual(response.status, 409)
        payload = await response.json()
        self.assertTrue(payload.get("season_locked"))
        self.assertIn("err", payload)

    async def test_api_preflight_allows_expected_methods_and_headers(self):
        response = await self.client.request("OPTIONS", "/api/state")

        self.assertEqual(response.status, 204)
        self.assertEqual(
            response.headers.get("Access-Control-Allow-Methods"),
            "GET, POST, OPTIONS",
        )
        self.assertIn(
            "Authorization",
            response.headers.get("Access-Control-Allow-Headers", ""),
        )


if __name__ == "__main__":
    import unittest

    unittest.main()


    async def test_api_rejects_tampered_telegram_signature_before_membership_check(self):
        tampered = "auth_date=1&user=%7B%22id%22%3A81003%7D&hash=invalid-signature"
        with (
            patch.object(bot, "TOKEN", "ci-test-token"),
            patch.object(bot, "check_user_membership", new=AsyncMock()) as membership_mock,
        ):
            response = await self.client.request(
                "POST", "/api/state", json={"init": tampered}
            )

        self.assertEqual(response.status, 401)
        self.assertIn("err", await response.json())
        membership_mock.assert_not_awaited()
