"""HTTP smoke tests for the public and authenticated Mini App endpoints.

The app is mounted with an isolated SQLite database so these tests never touch
a developer or production database.
"""

import asyncio
import hashlib
import hmac
import json
import os
import tempfile
import time
from unittest.mock import AsyncMock, patch
from urllib.parse import urlencode

_TEST_DB_DIR = tempfile.mkdtemp(prefix="bk-ww2-http-tests-")
os.environ["DB_PATH"] = os.path.join(_TEST_DB_DIR, "http-tests.sqlite3")

import database  # noqa: E402

database.init_db()

from aiohttp import web  # noqa: E402
from aiohttp.test_utils import AioHTTPTestCase  # noqa: E402

import bot  # noqa: E402


class HTTPHandlerRegressionTests(AioHTTPTestCase):
    async def asyncSetUp(self):
        # Legacy endpoint tests exercise the compatibility path. Dedicated
        # tests explicitly enable secure sessions and verify the production
        # default separately.
        self._secure_sessions_patch = patch.object(bot, "SECURE_SESSIONS_ENABLED", False)
        self._secure_sessions_patch.start()
        self.addCleanup(self._secure_sessions_patch.stop)
        await super().asyncSetUp()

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
        payload = await response.json()
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["app"], "bk_ww2")
        self.assertIsInstance(payload["uptime_seconds"], int)
        self.assertGreaterEqual(payload["uptime_seconds"], 0)
        self.assertIsInstance(payload["database_configured"], bool)

    async def test_public_catalog_contains_game_metadata(self):
        response = await self.client.request("GET", "/api/catalog")

        self.assertEqual(response.status, 200)
        payload = await response.json()
        self.assertIn("countries", payload)
        self.assertIn("factions", payload)
        self.assertIn("ideologies", payload)
        self.assertTrue(payload["countries"])
        self.assertIn("IR", payload["countries"])

    async def test_api_rate_limit_returns_429_after_user_budget_is_exhausted(self):
        user_id = 82999
        with (
            patch.object(bot, "auth", return_value={"id": user_id, "first_name": "CI"}),
            patch.object(bot, "API_RATE_LIMIT_REQUESTS", 2),
            patch.dict(bot._API_REQUEST_TIMESTAMPS, {}, clear=True),
            patch.object(bot, "check_user_membership", new=AsyncMock()) as membership_mock,
        ):
            first = await self.client.request(
                "POST", "/api/unknown_for_rate_limit", json={"init": "signed-test-data"}
            )
            second = await self.client.request(
                "POST", "/api/unknown_for_rate_limit", json={"init": "signed-test-data"}
            )
            limited = await self.client.request(
                "POST", "/api/unknown_for_rate_limit", json={"init": "signed-test-data"}
            )
            payload = await limited.json()

        self.assertEqual(first.status, 404)
        self.assertEqual(second.status, 404)
        self.assertEqual(limited.status, 429, repr(payload))
        self.assertTrue(payload.get("rate_limited"))
        self.assertGreaterEqual(payload.get("retry_after", 0), 1)
        self.assertEqual(limited.headers.get("Retry-After"), str(payload["retry_after"]))
        membership_mock.assert_not_awaited()

    def test_secure_sessions_are_enabled_by_default_with_explicit_emergency_opt_out(self):
        self.assertTrue(bot.secure_sessions_enabled({}))
        self.assertTrue(bot.secure_sessions_enabled({"BK_ENABLE_SECURE_SESSIONS": "true"}))
        self.assertFalse(bot.secure_sessions_enabled({"BK_ENABLE_SECURE_SESSIONS": "false"}))
        self.assertFalse(bot.secure_sessions_enabled({"BK_ENABLE_SECURE_SESSIONS": "0"}))

    async def test_secure_session_exchange_can_be_disabled_for_emergency_rollback(self):
        with (
            patch.object(bot, "SECURE_SESSIONS_ENABLED", False),
            patch.object(bot, "auth") as auth_mock,
        ):
            response = await self.client.request(
                "POST", "/api/session", json={"init": "unused-test-init-data"}
            )

        self.assertEqual(response.status, 404)
        self.assertTrue((await response.json()).get("secure_sessions_disabled"))
        auth_mock.assert_not_called()

    async def test_secure_session_exchange_issues_opaque_token_and_rejects_replay(self):
        uid = 83001
        init_data = urlencode({
            "auth_date": str(int(time.time())),
            "query_id": f"session-test-{uid}-{time.time_ns()}",
            "user": json.dumps({"id": uid}),
        })
        with (
            patch.object(bot, "SECURE_SESSIONS_ENABLED", True),
            patch.object(bot, "auth", return_value={"id": uid}),
        ):
            first = await self.client.request("POST", "/api/session", json={"init": init_data})
            first_payload = await first.json()
            # Telegram signs a canonical field set, not the query-string order.
            # Reordering parameters must not create a second exchange opportunity.
            reordered_init_data = "&".join(reversed(init_data.split("&")))
            replay = await self.client.request(
                "POST", "/api/session", json={"init": reordered_init_data}
            )
            replay_payload = await replay.json()

        self.assertEqual(first.status, 200, repr(first_payload))
        token = first_payload.get("session_token")
        self.assertIsInstance(token, str)
        self.assertGreaterEqual(len(token), 40)
        self.assertNotEqual(token, init_data)
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        self.assertEqual(database.get_auth_session(token_hash), uid)
        self.assertIsNone(database.get_auth_session(token_hash, now=first_payload["expires_at"]))
        self.assertEqual(first.headers.get("Cache-Control"), "no-store")
        self.assertEqual(replay.status, 409, repr(replay_payload))
        self.assertTrue(replay_payload.get("init_data_replayed"))

    async def test_secure_api_rejects_missing_bearer_session_without_falling_back_to_init_data(self):
        with (
            patch.object(bot, "SECURE_SESSIONS_ENABLED", True),
            patch.object(bot, "get_auth_session", return_value=None),
            patch.object(bot, "auth") as auth_mock,
            patch.object(bot, "check_user_membership", new=AsyncMock()) as membership_mock,
        ):
            response = await self.client.request(
                "POST", "/api/state", json={"init": "legacy-init-data"}
            )

        self.assertEqual(response.status, 401)
        self.assertEqual(response.headers.get("Cache-Control"), "no-store")
        self.assertEqual(response.headers.get("Pragma"), "no-cache")
        self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(response.headers.get("Referrer-Policy"), "no-referrer")
        auth_mock.assert_not_called()
        membership_mock.assert_not_awaited()

    async def test_secure_session_token_authenticates_api_without_reusing_init_data(self):
        uid = 83007
        init_data = urlencode({
            "auth_date": str(int(time.time())),
            "query_id": f"session-api-test-{uid}-{time.time_ns()}",
            "user": json.dumps({"id": uid}),
        })
        with (
            patch.object(bot, "SECURE_SESSIONS_ENABLED", True),
            patch.object(bot, "auth", return_value={"id": uid}) as auth_mock,
            patch.object(
                bot, "check_user_membership", new=AsyncMock(return_value=(True, []))
            ) as membership_mock,
            patch.object(bot, "get_api_state", return_value={"secure_session": True}),
            patch.object(bot, "pget", return_value=None),
        ):
            session_response = await self.client.request(
                "POST", "/api/session", json={"init": init_data}
            )
            session_payload = await session_response.json()
            self.assertEqual(session_response.status, 200, repr(session_payload))

            token = session_payload["session_token"]
            api_response = await self.client.request(
                "POST",
                "/api/check_membership",
                headers={"Authorization": f"Bearer {token}"},
                # This forged legacy value must be ignored when secure sessions
                # are enabled; only the server-issued Bearer token authenticates.
                json={"init": "forged-legacy-init-data"},
            )
            api_payload = await api_response.json()

        self.assertEqual(api_response.status, 200, repr(api_payload))
        self.assertTrue(api_payload.get("ok"))
        auth_mock.assert_called_once_with(init_data)
        membership_mock.assert_awaited_once_with(uid, force=True)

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

    async def test_api_rejects_oversized_json_before_authentication(self):
        oversized_body = b" " * (bot.API_MAX_BODY_BYTES + 1)
        with patch.object(bot, "auth") as auth_mock:
            response = await self.client.request(
                "POST",
                "/api/state",
                data=oversized_body,
                headers={"Content-Type": "application/json"},
            )
            payload = await response.json()

        self.assertEqual(response.status, 413)
        self.assertTrue(payload.get("payload_too_large"))
        self.assertEqual(payload.get("max_bytes"), bot.API_MAX_BODY_BYTES)
        auth_mock.assert_not_called()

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

    async def test_unknown_api_action_is_rejected_before_player_creation_or_membership_lookup(self):
        with (
            patch.object(bot, "auth", return_value={"id": 82004, "first_name": "CI"}),
            patch.object(bot, "check_user_membership", new=AsyncMock()) as membership_mock,
            patch.object(bot, "pget", return_value=None),
            patch.object(bot, "pset") as save_player,
        ):
            response = await self.client.request(
                "POST", "/api/this_action_does_not_exist",
                json={"init": "signed-test-data"},
            )
            payload = await response.json()

        self.assertEqual(response.status, 404, repr(payload))
        self.assertTrue(payload.get("unknown_action"))
        self.assertFalse(payload.get("ok"))
        membership_mock.assert_not_awaited()
        save_player.assert_not_called()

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

    async def test_api_preflight_allows_same_host_origin_with_restricted_methods(self):
        origin = str(self.client.make_url("/")).rstrip("/")
        response = await self.client.request(
            "OPTIONS", "/api/state", headers={"Origin": origin}
        )

        self.assertEqual(response.status, 204)
        self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), origin)
        self.assertEqual(response.headers.get("Access-Control-Allow-Methods"), "POST, OPTIONS")
        self.assertIn("Authorization", response.headers.get("Access-Control-Allow-Headers", ""))
        self.assertEqual(response.headers.get("Vary"), "Origin")

    async def test_api_preflight_rejects_untrusted_origin(self):
        response = await self.client.request(
            "OPTIONS", "/api/state", headers={"Origin": "https://attacker.example"}
        )

        self.assertEqual(response.status, 403)
        payload = await response.json()
        self.assertTrue(payload.get("origin_not_allowed"))
        self.assertNotIn("Access-Control-Allow-Origin", response.headers)

    async def test_api_post_rejects_untrusted_origin_before_authentication(self):
        with patch.object(bot, "auth") as auth_mock:
            response = await self.client.request(
                "POST", "/api/state",
                headers={"Origin": "https://attacker.example"},
                json={"init": "signed-test-data"},
            )

        self.assertEqual(response.status, 403)
        self.assertTrue((await response.json()).get("origin_not_allowed"))
        auth_mock.assert_not_called()

    async def test_api_post_echoes_explicitly_configured_trusted_origin(self):
        origin = "https://mini.example"
        with (
            patch.dict(os.environ, {"BK_ALLOWED_ORIGINS": origin}),
            patch.object(bot, "_api_handler_impl", return_value=web.json_response({"ok": True})),
        ):
            response = await self.client.request(
                "POST", "/api/state",
                headers={"Origin": origin},
                json={"init": "signed-test-data"},
            )

        self.assertEqual(response.status, 200)
        self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), origin)
        self.assertEqual(response.headers.get("Vary"), "Origin")


    async def test_api_releases_global_action_lock_after_unexpected_action_error(self):
        player = {
            "c": "IR", "alive": True, "money": 50_000, "power": 50,
            "buildings": {"bank": 1}, "loan": 0, "vault": 0,
            "income_base": 20_000, "satisfaction": 70,
            "profile_version": bot.PROFILE_VERSION,
        }
        with (
            patch.object(bot, "auth", return_value={"id": 82002, "first_name": "CI"}),
            patch.object(bot, "check_user_membership", new=AsyncMock(return_value=(True, []))),
            patch.object(bot, "kget", side_effect=lambda key, default=None: "live" if key == "season" else default),
            patch.object(bot, "year_info", return_value={"year": 1934}),
            patch.object(bot, "world_events_process"),
            patch.object(bot.trade_mod, "tick"),
            patch.object(bot, "absorb_party_bonus", return_value=False),
            patch.object(bot, "apply_daily_economy", return_value=False),
            patch.object(bot, "economy_action", side_effect=[RuntimeError("transient failure"), None]),
            patch.object(bot, "get_api_state", return_value={"test": True}),
            patch.object(bot, "pget", return_value=player),
            patch.object(bot, "pset") as save_player,
        ):
            first = await self.client.request(
                "POST", "/api/economy_bank",
                json={"init": "signed-test-data", "kind": "deposit", "amount": 1000},
            )
            first_payload = await first.json()
            second = await self.client.request(
                "POST", "/api/economy_bank",
                json={"init": "signed-test-data", "kind": "deposit", "amount": 1000},
            )
            second_payload = await second.json()

        self.assertEqual(first.status, 500, repr(first_payload))
        self.assertTrue(first_payload.get("server_error"))
        self.assertEqual(second.status, 200, repr(second_payload))
        self.assertEqual(save_player.call_count, 1)

    async def _run_concurrent_economy_actions(self, player, action, bodies):
        action_results = []
        real_economy_action = bot.economy_action

        def record_economy_action(target, action_name, body):
            result = real_economy_action(target, action_name, body)
            action_results.append((action_name, dict(body), result))
            return result

        with (
            patch.object(bot, "auth", return_value={"id": 82001, "first_name": "CI"}),
            patch.object(bot, "check_user_membership", new=AsyncMock(return_value=(True, []))),
            patch.object(bot, "kget", side_effect=lambda key, default=None: "live" if key == "season" else default),
            patch.object(bot, "year_info", return_value={"year": 1934}),
            patch.object(bot, "world_events_process"),
            patch.object(bot.trade_mod, "tick"),
            patch.object(bot, "absorb_party_bonus", return_value=False),
            patch.object(bot, "apply_daily_economy", return_value=False),
            patch.object(bot, "economy_action", side_effect=record_economy_action),
            patch.object(bot, "get_api_state", return_value={"test": True}),
            patch.object(bot, "pget", return_value=player),
            patch.object(bot, "pset") as save_player,
        ):
            responses = await asyncio.gather(*[
                self.client.request(
                    "POST", f"/api/{action}",
                    json={"init": "signed-test-data", **body},
                )
                for body in bodies
            ])
            payloads = [await response.json() for response in responses]

        return payloads, save_player, action_results

    async def test_concurrent_duplicate_loan_requests_credit_the_treasury_once(self):
        player = {
            "c": "IR", "alive": True, "money": 50_000, "power": 50,
            "buildings": {"bank": 1}, "loan": 0, "vault": 0,
            "income_base": 20_000, "satisfaction": 70,
            "profile_version": bot.PROFILE_VERSION,
        }

        payloads, save_player, action_results = await self._run_concurrent_economy_actions(
            player, "economy_bank",
            [{"kind": "loan", "amount": 100_000}, {"kind": "loan", "amount": 100_000}],
        )

        self.assertEqual(sum(bool(item.get("ok")) for item in payloads), 1, repr((payloads, action_results)))
        self.assertEqual(player["loan"], 100_000)
        self.assertEqual(player["money"], 150_000)
        self.assertEqual(save_player.call_count, 1)

    async def test_concurrent_deposits_cannot_overdraw_available_cash(self):
        player = {
            "c": "IR", "alive": True, "money": 50_000, "power": 50,
            "buildings": {"bank": 1}, "loan": 0, "vault": 0,
            "income_base": 20_000, "satisfaction": 70,
            "profile_version": bot.PROFILE_VERSION,
        }

        payloads, save_player, action_results = await self._run_concurrent_economy_actions(
            player, "economy_bank",
            [{"kind": "deposit", "amount": 40_000}, {"kind": "deposit", "amount": 40_000}],
        )

        self.assertEqual(sum(bool(item.get("ok")) for item in payloads), 1, repr(payloads))
        self.assertEqual(player["money"], 10_000)
        self.assertEqual(player["vault"], 40_000)
        self.assertEqual(save_player.call_count, 1)

    async def test_concurrent_daily_tax_requests_pay_only_once(self):
        player = {
            "c": "IR", "alive": True, "money": 10_000, "power": 50,
            "buildings": {}, "income_base": 20_000, "satisfaction": 70,
            "tax_date": "1900-01-01", "profile_version": bot.PROFILE_VERSION,
        }
        original_money = player["money"]

        payloads, save_player, action_results = await self._run_concurrent_economy_actions(
            player, "economy_tax", [{}, {}],
        )

        self.assertEqual(sum(bool(item.get("ok")) for item in payloads), 1)
        self.assertEqual(player["tax_date"], bot.datetime.now(bot.TEHRAN_TZ).date().isoformat())
        self.assertGreater(player["money"], original_money)
        self.assertEqual(save_player.call_count, 1)

    async def test_failed_bank_operation_does_not_save_or_mutate_player(self):
        player = {
            "c": "IR", "alive": True, "money": 500, "power": 50,
            "buildings": {"bank": 1}, "loan": 0, "vault": 0,
            "income_base": 20_000, "satisfaction": 70,
            "profile_version": bot.PROFILE_VERSION,
        }
        original_balances = (player["money"], player["vault"], player["loan"])

        payloads, save_player, action_results = await self._run_concurrent_economy_actions(
            player, "economy_bank", [{"kind": "deposit", "amount": 40_000}],
        )

        self.assertFalse(payloads[0].get("ok"), repr((payloads, action_results)))
        self.assertEqual(action_results[0][2], "پول نقد کافی نیست.")
        self.assertEqual(
            (player["money"], player["vault"], player["loan"]), original_balances
        )
        save_player.assert_not_called()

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

    @staticmethod
    def _signed_init_data(token, user_value, auth_date=None):
        fields = {
            "auth_date": str(auth_date if auth_date is not None else int(time.time())),
            "user": user_value,
            "query_id": "AAE-test-query",
        }
        check_string = "\n".join(f"{key}={value}" for key, value in sorted(fields.items()))
        secret = hmac.new(b"WebAppData", token.encode("utf-8"), hashlib.sha256).digest()
        fields["hash"] = hmac.new(secret, check_string.encode("utf-8"), hashlib.sha256).hexdigest()
        return urlencode(fields)

    def test_auth_accepts_correctly_signed_telegram_init_data(self):
        token = "ci-auth-token"
        user_json = json.dumps({"id": 83001, "first_name": "CI"}, separators=(",", ":"))
        signed = self._signed_init_data(token, user_json)
        with patch.object(bot, "TOKEN", token):
            user = bot.auth(signed)
        self.assertEqual(user, {"id": 83001, "first_name": "CI"})

    def test_auth_rejects_init_data_when_user_field_is_tampered(self):
        token = "ci-auth-token"
        user_json = json.dumps({"id": 83002}, separators=(",", ":"))
        signed = self._signed_init_data(token, user_json).replace("83002", "83003")
        with patch.object(bot, "TOKEN", token):
            user = bot.auth(signed)
        self.assertIsNone(user)

    def test_auth_rejects_malformed_user_json_even_with_valid_signature(self):
        token = "ci-auth-token"
        signed = self._signed_init_data(token, "{not-json")
        with patch.object(bot, "TOKEN", token):
            user = bot.auth(signed)
        self.assertIsNone(user)

    def test_auth_rejects_signed_payload_without_user_identity(self):
        token = "ci-auth-token"
        signed = self._signed_init_data(token, json.dumps({"first_name": "No ID"}))
        with patch.object(bot, "TOKEN", token):
            user = bot.auth(signed)
        self.assertIsNone(user)
    def test_auth_rejects_expired_telegram_init_data(self):
        token = "ci-auth-token"
        user_json = json.dumps({"id": 83004}, separators=(",", ":"))
        signed = self._signed_init_data(token, user_json, auth_date=1)
        with patch.object(bot, "TOKEN", token):
            user = bot.auth(signed)
        self.assertIsNone(user)

    def test_auth_rejects_future_telegram_init_data(self):
        token = "ci-auth-token"
        user_json = json.dumps({"id": 83005}, separators=(",", ":"))
        signed = self._signed_init_data(token, user_json, auth_date=int(time.time()) + 3600)
        with patch.object(bot, "TOKEN", token):
            user = bot.auth(signed)
        self.assertIsNone(user)

if __name__ == "__main__":
    import unittest

    unittest.main()
