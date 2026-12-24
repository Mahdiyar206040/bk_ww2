"""Regression tests for the economy and Telegram Web App authentication in bot.py.

The bot is imported against an isolated temporary SQLite database so these tests
never read or modify a developer's or production database.
"""

import hashlib
import hmac
import json
import os
import sqlite3
import tempfile
import unittest
from collections import OrderedDict
from unittest import mock
from urllib.parse import urlencode

# bot.py synchronizes the country catalog during import. Prepare an isolated DB
# before importing it, and initialize the schema required by that synchronization.
_TEST_DB_DIR = tempfile.mkdtemp(prefix="bk-ww2-tests-")
os.environ["DB_PATH"] = os.path.join(_TEST_DB_DIR, "tests.sqlite3")

import database  # noqa: E402

database.init_db()

import bot  # noqa: E402
import government  # noqa: E402
import world_events  # noqa: E402


class EconomyActionTests(unittest.TestCase):
    def test_diplomacy_transaction_rolls_back_player_when_state_write_fails(self):
        uid = 919000001
        original_player = {"c": "IR", "money": 100_000}
        updated_player = {"c": "IR", "money": 50_000}
        database.pset(uid, original_player)
        original_diplomacy = database.kget("diplomacy_state", "{}")

        def write_diplomacy_then_fail(state):
            bot.kset("diplomacy_state", json.dumps(state, ensure_ascii=False))
            raise RuntimeError("simulated diplomacy persistence failure")

        with mock.patch.object(bot, "save_diplomacy", side_effect=write_diplomacy_then_fail):
            with self.assertRaisesRegex(RuntimeError, "simulated diplomacy persistence failure"):
                bot.persist_diplomacy_transaction(
                    {uid: updated_player},
                    {"money_transfers": [{"from": uid, "to": 919000002, "status": "accepted"}]},
                )

        self.assertEqual(database.pget(uid), original_player)
        self.assertEqual(database.kget("diplomacy_state", "{}"), original_diplomacy)

    def make_player(self, **overrides):
        player = {
            "c": "IR",
            "profile_version": bot.PROFILE_VERSION,
            "money": 50_000,
            "income_base": 20_000,
            "power": 30,
            "satisfaction": 70,
            "buildings": {"bank": 1},
            "vault": 0,
            "loan": 0,
            "loan_original": 0,
        }
        player.update(overrides)
        return player

    def test_economy_initialization_adds_missing_fields(self):
        player = {"c": "IR", "profile_version": bot.PROFILE_VERSION}

        changed = bot.ensure_economy(player)

        self.assertTrue(changed)
        self.assertIn("money", player)
        self.assertIn("materials", player)
        self.assertIn("buildings", player)
        self.assertGreaterEqual(player["satisfaction"], 0)
        self.assertLessEqual(player["satisfaction"], 100)

    def test_economy_initialization_does_not_reduce_existing_treasury(self):
        player = self.make_player(money=900_000, oil=900, food=900)

        bot.ensure_economy(player)

        self.assertEqual(player["money"], 900_000)
        self.assertEqual(player["oil"], 900)
        self.assertEqual(player["food"], 900)

    def test_bank_deposit_moves_cash_into_vault(self):
        player = self.make_player()

        error = bot.economy_action(
            player, "economy_bank", {"kind": "deposit", "amount": 12_000}
        )

        self.assertIsNone(error)
        self.assertEqual(player["money"], 38_000)
        self.assertEqual(player["vault"], 12_000)

    def test_bank_withdrawal_moves_vault_balance_into_cash(self):
        player = self.make_player(vault=18_000)

        error = bot.economy_action(
            player, "economy_bank", {"kind": "withdraw", "amount": 8_000}
        )

        self.assertIsNone(error)
        self.assertEqual(player["money"], 58_000)
        self.assertEqual(player["vault"], 10_000)

    def test_bank_rejects_deposit_when_cash_is_insufficient(self):
        player = self.make_player(money=1_500)

        error = bot.economy_action(
            player, "economy_bank", {"kind": "deposit", "amount": 2_000}
        )

        self.assertEqual(error, "پول نقد کافی نیست.")
        self.assertEqual(player["money"], 1_500)
        self.assertEqual(player["vault"], 0)

    def test_bank_services_require_a_bank_building(self):
        player = self.make_player(buildings={})

        error = bot.economy_action(
            player, "economy_bank", {"kind": "deposit", "amount": 2_000}
        )

        self.assertEqual(error, "برای استفاده از خدمات بانکی ابتدا بانک ملی بسازید.")
        self.assertEqual(player["money"], 50_000)

    def test_loan_is_credited_and_recorded(self):
        player = self.make_player()

        error = bot.economy_action(
            player, "economy_bank", {"kind": "loan", "amount": 40_000}
        )

        self.assertIsNone(error)
        self.assertEqual(player["money"], 90_000)
        self.assertEqual(player["loan"], 40_000)
        self.assertEqual(player["loan_original"], 40_000)

    def test_existing_loan_blocks_a_second_loan(self):
        player = self.make_player(loan=10_000, loan_original=10_000)

        error = bot.economy_action(
            player, "economy_bank", {"kind": "loan", "amount": 20_000}
        )

        self.assertEqual(error, "ابتدا وام فعلی را تسویه کنید.")
        self.assertEqual(player["money"], 50_000)
        self.assertEqual(player["loan"], 10_000)

    def test_loan_repayment_reduces_debt_and_clears_original_when_paid(self):
        player = self.make_player(money=30_000, loan=12_000, loan_original=12_000)

        error = bot.economy_action(
            player, "economy_bank", {"kind": "repay", "amount": 20_000}
        )

        self.assertIsNone(error)
        self.assertEqual(player["money"], 18_000)
        self.assertEqual(player["loan"], 0)
        self.assertEqual(player["loan_original"], 0)

    def test_tax_can_only_be_collected_once_per_tehran_day(self):
        player = self.make_player(money=10_000, satisfaction=70)

        first_error = bot.economy_action(player, "economy_tax", {})
        money_after_first_tax = player["money"]
        satisfaction_after_first_tax = player["satisfaction"]
        second_error = bot.economy_action(player, "economy_tax", {})

        self.assertIsNone(first_error)
        self.assertEqual(second_error, "مالیات امروز قبلاً دریافت شده است.")
        self.assertEqual(money_after_first_tax, 30_000)
        self.assertEqual(player["money"], money_after_first_tax)
        self.assertEqual(satisfaction_after_first_tax, 66)
        self.assertEqual(player["satisfaction"], satisfaction_after_first_tax)


    def test_bank_rejects_amounts_outside_allowed_range_without_mutation(self):
        for amount in (0, bot.ECONOMY_BANK_LIMIT + 1):
            with self.subTest(amount=amount):
                player = self.make_player(money=50_000, vault=5_000)
                before = (player["money"], player["vault"])

                error = bot.economy_action(
                    player, "economy_bank", {"kind": "deposit", "amount": amount}
                )

                self.assertIsNotNone(error)
                self.assertEqual((player["money"], player["vault"]), before)

    def test_loan_above_limit_is_rejected_without_crediting_treasury(self):
        player = self.make_player(money=50_000)

        error = bot.economy_action(
            player, "economy_bank",
            {"kind": "loan", "amount": bot.ECONOMY_LOAN_LIMIT + 1},
        )

        self.assertIn("حداکثر وام", error)
        self.assertEqual(player["money"], 50_000)
        self.assertEqual(player["loan"], 0)
        self.assertEqual(player["loan_original"], 0)

    def test_loan_repayment_with_insufficient_cash_preserves_cash_and_debt(self):
        player = self.make_player(money=1_000, loan=5_000, loan_original=5_000)

        error = bot.economy_action(
            player, "economy_bank", {"kind": "repay", "amount": 5_000}
        )

        self.assertEqual(error, "پول نقد کافی نیست.")
        self.assertEqual(player["money"], 1_000)
        self.assertEqual(player["loan"], 5_000)
        self.assertEqual(player["loan_original"], 5_000)

    def test_unknown_bank_operation_does_not_change_balances(self):
        player = self.make_player(money=50_000, vault=12_000)
        before = (player["money"], player["vault"], player["loan"])

        error = bot.economy_action(
            player, "economy_bank", {"kind": "transfer", "amount": 5_000}
        )

        self.assertEqual(error, "عملیات بانکی نامعتبر است.")
        self.assertEqual((player["money"], player["vault"], player["loan"]), before)


    def test_daily_economy_settlement_is_idempotent_within_tehran_day(self):
        player = self.make_player(economy_day=bot.datetime.now(bot.TEHRAN_TZ).date().toordinal() - 1)

        first_result = bot.apply_daily_economy(player)
        after_first = json.dumps(player, sort_keys=True)
        second_result = bot.apply_daily_economy(player)

        self.assertTrue(first_result)
        self.assertFalse(second_result)
        self.assertEqual(json.dumps(player, sort_keys=True), after_first)

    def test_economy_tick_continues_after_one_player_settlement_fails(self):
        players = [
            (910000101, {"c": "AA"}),
            (910000102, {"c": "BB"}),
            (910000103, {"c": "CC"}),
        ]

        def settle(player):
            if player["c"] == "AA":
                raise RuntimeError("temporary player persistence failure")
            return True

        with (
            mock.patch.object(bot, "all_players", return_value=players),
            mock.patch.object(bot, "apply_daily_economy", side_effect=settle) as settle_mock,
            mock.patch.object(bot, "pset") as save_player,
            mock.patch.object(bot, "year_info", return_value={"year": 1934}),
            mock.patch.object(bot, "world_events_process"),
        ):
            bot._economy_tick()

        self.assertEqual(settle_mock.call_count, 3)
        self.assertEqual(
            [call.args[0] for call in save_player.call_args_list],
            [910000102, 910000103],
        )


class FactionActionRegressionTests(unittest.TestCase):
    def make_state(self, **group_overrides):
        group = {
            "id": "axis",
            "name": "Axis",
            "leader_code": "DE",
            "member_codes": [],
            "left_codes": [],
            "government_rules": ["fascism"],
            "government_rule": "fascism",
            "rule_source": "leader",
            "requests": [],
        }
        group.update(group_overrides)
        return {"version": 2, "factions": {"axis": group}}

    def run_action(self, player, action, body, state):
        store = {"faction_system": json.dumps(state, ensure_ascii=False)}
        with (
            mock.patch.object(bot, "kget", side_effect=lambda key, default="": store.get(key, default)),
            mock.patch.object(bot, "kset", side_effect=lambda key, value: store.__setitem__(key, value)),
        ):
            result = bot.faction_action(700001, player, action, body)
        saved = json.loads(store.get("faction_system", "{}"))
        return result, saved

    def test_faction_request_rejects_unknown_faction_without_creating_membership(self):
        player = {"c": "FR", "power": 50}
        result, saved = self.run_action(player, "faction_request", {"faction_id": "unknown"}, self.make_state())

        self.assertEqual(result, "جناح انتخاب‌شده معتبر نیست.")
        self.assertEqual(saved["factions"]["axis"]["member_codes"], [])
        self.assertEqual(saved["factions"]["axis"]["requests"], [])

    def test_faction_request_enforces_government_eligibility(self):
        player = {"c": "FR", "power": 50}
        result, saved = self.run_action(player, "faction_request", {"faction_id": "axis"}, self.make_state())

        self.assertIn("نوع حکومت کشور شما مطابقت ندارد", result)
        self.assertEqual(saved["factions"]["axis"]["requests"], [])

    def test_faction_request_rejects_country_already_in_another_faction(self):
        player = {"c": "DE", "power": 50}
        state = self.make_state(member_codes=["DE"])
        result, saved = self.run_action(player, "faction_request", {"faction_id": "axis"}, state)

        self.assertEqual(result, "کشور شما هم‌اکنون عضو یک جناح است.")
        self.assertEqual(saved["factions"]["axis"]["member_codes"], ["DE"])

    def test_only_faction_leader_can_change_membership_rules(self):
        player = {"c": "FR", "power": 50}
        result, saved = self.run_action(
            player, "faction_rules",
            {"faction_id": "axis", "government_rules": ["democracy"]},
            self.make_state(),
        )

        self.assertEqual(result, "فقط رهبر جناح می‌تواند قوانین، درخواست‌ها یا اعضای آن را مدیریت کند.")
        self.assertEqual(saved["factions"]["axis"]["government_rules"], ["fascism"])

    def test_faction_request_is_recorded_once_and_duplicate_pending_request_is_blocked(self):
        player = {"c": "IT", "power": 50}
        state = self.make_state()
        state["factions"]["axis"]["government_rules"] = ["fascism", "monarchy"]
        state["factions"]["axis"]["government_rule"] = "multiple"
        store = {"faction_system": json.dumps(state, ensure_ascii=False)}

        with (
            mock.patch.object(bot, "kget", side_effect=lambda key, default="": store.get(key, default)),
            mock.patch.object(bot, "kset", side_effect=lambda key, value: store.__setitem__(key, value)),
            mock.patch.object(bot.time, "time", return_value=1_800_000_000),
        ):
            first = bot.faction_action(700002, player, "faction_request", {"faction_id": "axis"})
            saved_once = json.loads(store["faction_system"])
            second = bot.faction_action(700002, player, "faction_request", {"faction_id": "axis"})

        requests = saved_once["factions"]["axis"]["requests"]
        self.assertIsNone(first)
        self.assertEqual(len(requests), 1)
        self.assertEqual(requests[0]["country_code"], "IT")
        self.assertEqual(requests[0]["status"], "pending")
        self.assertIn("درخواست عضویت شما", second)
        self.assertEqual(len(json.loads(store["faction_system"])["factions"]["axis"]["requests"]), 1)


class TelegramAuthTests(unittest.TestCase):
    def test_unknown_environment_requires_telegram_token_by_default(self):
        with self.assertRaisesRegex(RuntimeError, "BOT_TOKEN is required"):
            bot.validate_runtime_security_config({})

    def test_production_environment_requires_telegram_token(self):
        with self.assertRaisesRegex(RuntimeError, "BOT_TOKEN is required"):
            bot.validate_runtime_security_config({"BK_ENV": "production"})

    def test_render_environment_requires_telegram_token(self):
        with self.assertRaisesRegex(RuntimeError, "BOT_TOKEN is required"):
            bot.validate_runtime_security_config({"RENDER_SERVICE_ID": "srv-test"})

    def test_local_environment_requires_explicit_tokenless_opt_in(self):
        with self.assertRaisesRegex(RuntimeError, "BOT_TOKEN is required"):
            bot.validate_runtime_security_config({"APP_ENV": "development"})

    def test_explicit_local_development_opt_in_allows_tokenless_mode(self):
        bot.validate_runtime_security_config({
            "APP_ENV": "development",
            "BK_ALLOW_INSECURE_DEV_AUTH": "true",
        })

    def test_tokenless_opt_in_is_rejected_on_render(self):
        with self.assertRaisesRegex(RuntimeError, "BOT_TOKEN is required"):
            bot.validate_runtime_security_config({
                "APP_ENV": "development",
                "BK_ALLOW_INSECURE_DEV_AUTH": "true",
                "RENDER_SERVICE_ID": "srv-test",
            })

    def test_tokenless_opt_in_is_rejected_in_production(self):
        with self.assertRaisesRegex(RuntimeError, "BOT_TOKEN is required"):
            bot.validate_runtime_security_config({
                "BK_ENV": "production",
                "BK_ALLOW_INSECURE_DEV_AUTH": "true",
            })

    def test_production_marker_cannot_be_overridden_by_development_marker(self):
        with self.assertRaisesRegex(RuntimeError, "BOT_TOKEN is required"):
            bot.validate_runtime_security_config({
                "BK_ENV": "development",
                "APP_ENV": "production",
                "BK_ALLOW_INSECURE_DEV_AUTH": "true",
            })

    def test_production_environment_accepts_configured_telegram_token(self):
        bot.validate_runtime_security_config({
            "APP_ENV": "production",
            "BOT_TOKEN": "configured-test-token",
        })

    def setUp(self):
        self.original_token = bot.TOKEN
        bot.TOKEN = "test-bot-token"

    def tearDown(self):
        bot.TOKEN = self.original_token

    def make_signed_init_data(self, user, auth_date=None):
        fields = {
            "auth_date": str(int(bot.time.time()) if auth_date is None else auth_date),
            "query_id": "AAExampleQuery",
            "user": json.dumps(user, separators=(",", ":"), ensure_ascii=False),
        }
        secret = hmac.new(
            b"WebAppData", bot.TOKEN.encode("utf-8"), hashlib.sha256
        ).digest()
        check_string = "\n".join(
            f"{key}={value}" for key, value in sorted(fields.items())
        )
        fields["hash"] = hmac.new(
            secret, check_string.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        return urlencode(fields)

    def test_valid_telegram_signature_returns_user(self):
        user = {"id": 123456, "first_name": "Test", "username": "tester"}

        with mock.patch.object(bot, "TOKEN", "test-bot-token"):
            result = bot.auth(self.make_signed_init_data(user))

        self.assertEqual(result, user)

    def test_tampered_telegram_data_is_rejected(self):
        init_data = self.make_signed_init_data({"id": 123456, "first_name": "Test"})
        tampered = init_data.replace("123456", "654321")

        self.assertIsNone(bot.auth(tampered))

    def test_telegram_init_data_older_than_24_hours_is_rejected(self):
        now = 1_800_000_000
        init_data = self.make_signed_init_data(
            {"id": 123456}, auth_date=now - 24 * 60 * 60 - 1
        )

        with mock.patch.object(bot.time, "time", return_value=now):
            self.assertIsNone(bot.auth(init_data))

    def test_telegram_init_data_at_24_hour_boundary_is_accepted(self):
        now = 1_800_000_000
        user = {"id": 123456}
        init_data = self.make_signed_init_data(
            user, auth_date=now - 24 * 60 * 60
        )

        with mock.patch.object(bot.time, "time", return_value=now):
            self.assertEqual(bot.auth(init_data), user)

    def test_telegram_init_data_more_than_60_seconds_in_future_is_rejected(self):
        now = 1_800_000_000
        init_data = self.make_signed_init_data(
            {"id": 123456}, auth_date=now + 61
        )

        with mock.patch.object(bot.time, "time", return_value=now):
            self.assertIsNone(bot.auth(init_data))

    def test_telegram_init_data_with_missing_auth_date_is_rejected(self):
        init_data = urlencode({
            "user": json.dumps({"id": 123456}, separators=(",", ":")),
            "query_id": "AAExampleQuery",
        })
        fields = dict(__import__("urllib.parse", fromlist=["parse_qsl"]).parse_qsl(init_data))
        secret = hmac.new(
            b"WebAppData", bot.TOKEN.encode("utf-8"), hashlib.sha256
        ).digest()
        check_string = "\\n".join(
            f"{key}={value}" for key, value in sorted(fields.items())
        )
        fields["hash"] = hmac.new(
            secret, check_string.encode("utf-8"), hashlib.sha256
        ).hexdigest()

        self.assertIsNone(bot.auth(urlencode(fields)))

    def test_missing_init_data_is_rejected_when_token_is_configured(self):
        self.assertIsNone(bot.auth(""))

    def test_tokenless_auth_is_rejected_without_explicit_local_opt_in(self):
        with mock.patch.object(bot, "TOKEN", ""), mock.patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(bot.auth(""))

    def test_tokenless_auth_requires_local_opt_in_even_for_supplied_user_data(self):
        init_data = urlencode({
            "auth_date": str(int(bot.time.time())),
            "user": json.dumps({"id": 123456}),
        })
        with mock.patch.object(bot, "TOKEN", ""), mock.patch.dict(
            os.environ, {"APP_ENV": "production", "BK_ALLOW_INSECURE_DEV_AUTH": "true"},
            clear=True,
        ):
            self.assertIsNone(bot.auth(init_data))

    def test_tokenless_auth_works_only_with_explicit_local_opt_in(self):
        with mock.patch.object(bot, "TOKEN", ""), mock.patch.dict(
            os.environ,
            {"APP_ENV": "development", "BK_ALLOW_INSECURE_DEV_AUTH": "true"},
            clear=True,
        ):
            result = bot.auth("")
        self.assertEqual(result["id"], 1001)

    def test_missing_hash_is_rejected(self):
        init_data = urlencode({
            "auth_date": "1798000000",
            "user": json.dumps({"id": 123456}),
        })

        self.assertIsNone(bot.auth(init_data))



class PoliticalAndIntelligenceRegressionTests(unittest.TestCase):
    def test_party_distribution_is_normalized_to_exactly_100(self):
        values = bot.normalize_party_values({
            "democracy": 17.4,
            "fascism": 28.2,
            "communism": 54.4,
        })

        self.assertEqual(sum(values.values()), 100)
        self.assertTrue(all(0 <= value <= 100 for value in values.values()))

    def test_iran_monarchy_support_stays_between_democracy_and_communism(self):
        saved = {"democracy": 30, "fascism": 20, "communism": 50}
        with mock.patch.object(bot, "party_popularity_for", return_value=saved), \
             mock.patch.dict(bot.COUNTRIES, {"IR": {"government_type": "monarchy"}}):
            support = bot.political_support_for("IR")

        self.assertEqual(sum(support.values()), 100)
        self.assertGreater(support["monarchy"], support["democracy"])
        self.assertLess(support["monarchy"], support["communism"])

    def test_counterintelligence_security_is_clamped_to_100(self):
        target = {
            "intelligence_agency_established": True,
            "intelligence": {"security_index": 120, "level": 10},
        }

        self.assertEqual(bot.intel_effective_security(target, now=1_800_000_000), 100)

    def test_counterintelligence_influence_factor_has_a_floor(self):
        self.assertEqual(bot.counterintel_influence_factor(100), 0.25)
        self.assertEqual(bot.counterintel_influence_factor(0), 1.0)
        self.assertEqual(bot.counterintel_influence_factor(-50), 1.0)

    def test_detained_spy_records_capture_source_and_clears_active_mission(self):
        player = {"c": "DE"}
        target = {"c": "FR"}
        spy = {
            "id": "spy-test-1",
            "portrait": 3,
            "status": "infiltrating",
            "mission_id": "mission-7",
            "infiltration_id": "infiltration-2",
        }

        bot.detain_spy(12345, player, spy, 67890, target, now=1_800_000_000)

        self.assertEqual(spy["status"], "detained")
        self.assertEqual(spy["captured_by"], "FR")
        self.assertNotIn("mission_id", spy)
        self.assertNotIn("infiltration_id", spy)
        detained = target["intelligence"]["detained_spies"]
        self.assertEqual(len(detained), 1)
        self.assertEqual(detained[0]["source_uid"], 12345)
        self.assertEqual(detained[0]["source_code"], "DE")
        self.assertEqual(detained[0]["id"], "spy-test-1")



    def test_detainee_release_restores_spy_and_clears_capture_metadata(self):
        host = {"c": "FR", "intelligence_agency_established": True, "intelligence": {"detained_spies": [{"id": "spy-1", "source_uid": 20}]}}
        source = {"c": "DE", "intelligence_agency_established": True, "intelligence": {"spy_roster": [{
            "id": "spy-1", "status": "detained", "captured_by": "FR",
            "captured_at": 1_800_000_000, "detention_held": True,
        }], "spies": 1}}
        players = {10: host, 20: source}

        error = bot.intelligence_action(
            10, host, "intelligence_detainee",
            {"spy_id": "spy-1", "decision": "release", "source_uid": 20},
            test_players=players,
        )

        self.assertIsNone(error)
        spy = source["intelligence"]["spy_roster"][0]
        self.assertEqual(spy["status"], "available")
        self.assertNotIn("captured_by", spy)
        self.assertNotIn("captured_at", spy)
        self.assertEqual(host["intelligence"]["detained_spies"], [])

    def test_detainee_execute_removes_spy_and_records_resolution(self):
        host = {"c": "FR", "intelligence_agency_established": True, "intelligence": {"detained_spies": [{"id": "spy-2", "source_uid": 20}]}}
        source = {"c": "DE", "intelligence_agency_established": True, "intelligence": {"spy_roster": [{
            "id": "spy-2", "status": "detained", "captured_by": "FR",
            "captured_at": 1_800_000_000,
        }], "spies": 1}}
        players = {10: host, 20: source}

        error = bot.intelligence_action(
            10, host, "intelligence_detainee",
            {"spy_id": "spy-2", "decision": "execute", "source_uid": 20},
            test_players=players,
        )

        self.assertIsNone(error)
        self.assertEqual(source["intelligence"]["spy_roster"], [])
        self.assertEqual(source["intelligence"]["spies"], 0)
        history = source["intelligence"]["detention_history"]
        self.assertEqual(history[-1]["decision"], "executed")
        self.assertEqual(history[-1]["captured_by"], "FR")
        self.assertEqual(host["intelligence"]["detained_spies"], [])

    def test_detainee_invalid_decision_does_not_change_either_country(self):
        host = {"c": "FR", "intelligence_agency_established": True, "intelligence": {"detained_spies": [{"id": "spy-3", "source_uid": 20}]}}
        source = {"c": "DE", "intelligence_agency_established": True, "intelligence": {"spy_roster": [{
            "id": "spy-3", "status": "detained", "captured_by": "FR",
        }], "spies": 1}}
        players = {10: host, 20: source}

        error = bot.intelligence_action(
            10, host, "intelligence_detainee",
            {"spy_id": "spy-3", "decision": "invalid", "source_uid": 20},
            test_players=players,
        )

        self.assertEqual(error, "تصمیم انتخاب‌شده معتبر نیست.")
        self.assertEqual(source["intelligence"]["spy_roster"][0]["status"], "detained")
        self.assertEqual(len(host["intelligence"]["detained_spies"]), 1)
        self.assertEqual(source["intelligence"]["spies"], 1)

    def test_spy_recruitment_respects_level_capacity_without_second_charge(self):
        player = {
            "c": "IR", "money": 20_000, "intelligence_agency_established": True,
            "intelligence": {"level": 1, "spies": 0, "spy_roster": [], "recruiting": []},
        }
        with mock.patch.object(bot.time, "time", return_value=1_800_000_000):
            first = bot.intelligence_action(10, player, "intelligence_recruit", {})
            balance_after_first = player["money"]
            second = bot.intelligence_action(10, player, "intelligence_recruit", {})

        self.assertIsNone(first)
        self.assertEqual(balance_after_first, 17_000)
        self.assertIn("ظرفیت سطح فعلی پر است", second)
        self.assertEqual(player["money"], balance_after_first)
        self.assertEqual(len(player["intelligence"]["recruiting"]), 1)


class GovernmentAndWorldEventRegressionTests(unittest.TestCase):
    def make_player(self, **overrides):
        player = {
            "c": "IR",
            "money": 500_000,
            "power": 100,
            "satisfaction": 70,
            "income_base": 20_000,
        }
        player.update(overrides)
        return player

    def test_cabinet_rejects_unknown_role_without_spending_power(self):
        player = self.make_player()

        error = government.cabinet_action(
            player, {"role": "unknown", "minister_id": "gen_economy_0"},
            "cabinet_appoint", "monarchy", bot.safe_float,
        )

        self.assertEqual(error, "کرسی وزارت معتبر نیست.")
        self.assertEqual(player["power"], 100)
        self.assertEqual(player["cabinet"]["seats"], {})

    def test_cabinet_appointment_spends_exact_cost_and_sets_only_selected_seat(self):
        player = self.make_player()
        candidate = government.find_minister("IR", "economy", "gen_economy_0")
        self.assertIsNotNone(candidate)

        error = government.cabinet_action(
            player, {"role": "economy", "minister_id": candidate["id"]},
            "cabinet_appoint", "monarchy", bot.safe_float,
        )

        self.assertIsNone(error)
        self.assertEqual(player["power"], 100 - candidate["cost"])
        self.assertEqual(player["cabinet"]["seats"], {"economy": candidate["id"]})

    def test_changing_government_clears_old_cabinet_seats(self):
        player = self.make_player(cabinet={
            "government": "monarchy",
            "seats": {"economy": "gen_economy_0"},
            "cooldowns": {},
        })

        state = government.cabinet_state(player, "democracy")

        self.assertEqual(state["government"], "democracy")
        self.assertEqual(state["seats"], {})

    def test_election_polls_are_reproducible_and_normalized(self):
        player = self.make_player()
        state = government.election_state(player, 1934)

        first = government.election_polls("IR", player, state, day=1234)
        second = government.election_polls("IR", player, state, day=1234)

        self.assertEqual(first, second)
        self.assertAlmostEqual(sum(first.values()), 100.0, delta=0.2)
        self.assertTrue(all(value >= 0 for value in first.values()))

    def test_due_election_updates_mandate_and_advances_schedule_once(self):
        player = self.make_player(election={"next_year": 1936, "campaign": {}, "history": []})

        first = government.process_election(player, 1936, bot.safe_float)

        self.assertIsNotNone(first)
        self.assertEqual(first["year"], 1936)
        self.assertIn(first["winner_id"], government.election_candidates("IR") and
                      {candidate["id"] for candidate in government.election_candidates("IR")})
        self.assertEqual(player["election"]["next_year"], 1938)
        self.assertEqual(len(player["election"]["history"]), 1)

        second = government.process_election(player, 1936, bot.safe_float)
        self.assertIsNone(second)
        self.assertEqual(len(player["election"]["history"]), 1)

    def test_congress_allocates_exact_seat_totals_for_every_chamber(self):
        player = self.make_player()
        support = {"democracy": 45, "fascism": 20, "communism": 15, "monarchy": 20}

        _name, chambers = government.congress_chambers("IR", player, support, 1934)

        self.assertTrue(chambers)
        for chamber in chambers:
            self.assertEqual(sum(faction["seats"] for faction in chamber["factions"]), chamber["total"])
            self.assertEqual(chamber["majority"], chamber["total"] // 2 + 1)

    def test_world_event_calendar_keeps_recurring_years_on_schedule(self):
        events_1934 = {event["type"]: event for event in world_events.event_definitions(1934)}
        events_1935 = {event["type"]: event for event in world_events.event_definitions(1935)}

        self.assertEqual(events_1934["olympics"]["year"], 1936)
        self.assertEqual(events_1934["worldcup"]["year"], 1938)
        self.assertEqual(events_1935["olympics"]["year"], 1936)
        self.assertEqual(events_1935["worldcup"]["year"], 1938)
        self.assertEqual(events_1934["conference"]["year"], 1934)

    def test_world_event_registration_charges_once_and_rejects_duplicate(self):
        state = {}
        store = {"season_number": "1"}
        get = lambda key, default=None: store.get(key, default)
        set_value = lambda key, value: store.__setitem__(key, value)
        event_id = "nobel-literature-1934"
        player = self.make_player()

        first = world_events.world_event_join(
            123, player, {"event_id": event_id, "tier": "basic"},
            1934, get, set_value,
        )
        self.assertIsNone(first)
        self.assertEqual(player["money"], 480_000)

        second = world_events.world_event_join(
            123, player, {"event_id": event_id, "tier": "basic"},
            1934, get, set_value,
        )
        self.assertEqual(second, "کشور شما قبلاً در این رویداد ثبت‌نام کرده است.")
        self.assertEqual(player["money"], 480_000)

        saved = json.loads(store["world_events_state"])
        self.assertIn("IR", saved[event_id]["participants"])
        self.assertEqual(saved[event_id]["participants"]["IR"]["uid"], 123)

    def test_world_event_rejects_ineligible_country_without_charging(self):
        store = {"season_number": "1"}
        get = lambda key, default=None: store.get(key, default)
        set_value = lambda key, value: store.__setitem__(key, value)
        player = self.make_player(satisfaction=20)

        error = world_events.world_event_join(
            123, player, {"event_id": "nobel-literature-1934", "tier": "basic"},
            1934, get, set_value,
        )

        self.assertIn("رضایت عمومی", error)
        self.assertEqual(player["money"], 500_000)
        saved_state = json.loads(store["world_events_state"])
        self.assertEqual(saved_state, {"_season": "1"})
        self.assertNotIn("nobel-literature-1934", saved_state)



class PoliticalAndWorldEventActionRegressionTests(unittest.TestCase):
    def make_player(self, **overrides):
        player = {
            "c": "IR", "money": 500_000, "power": 100,
            "satisfaction": 70, "income_base": 20_000,
        }
        player.update(overrides)
        return player

    def test_election_endorse_rejects_unknown_candidate_without_spending_power(self):
        player = self.make_player()

        error = government.election_action(
            player, {"candidate_id": "not-a-candidate"}, "election_endorse",
            1934, bot.safe_float, bot.safe_int, 10_000,
        )

        self.assertEqual(error, "نامزد انتخاب‌شده معتبر نیست.")
        self.assertEqual(player["power"], 100)
        self.assertNotIn("endorsed", player.get("election", {}))

    def test_election_campaign_requires_a_valid_endorsement_without_spending_resources(self):
        player = self.make_player()

        error = government.election_action(
            player, {}, "election_campaign", 1934,
            bot.safe_float, bot.safe_int, 10_000,
        )

        self.assertEqual(error, "ابتدا از یکی از نامزدها حمایت کنید.")
        self.assertEqual(player["money"], 500_000)
        self.assertEqual(player["power"], 100)
        self.assertEqual(player["election"]["campaign"], {})

    def test_election_campaign_charges_exact_cost_and_sets_cooldown(self):
        player = self.make_player()
        candidate_id = government.election_candidates("IR")[0]["id"]
        endorsed = government.election_action(
            player, {"candidate_id": candidate_id}, "election_endorse",
            1934, bot.safe_float, bot.safe_int, 10_000,
        )
        self.assertIsNone(endorsed)

        with mock.patch.object(government.time, "time", return_value=1_800_000_000):
            error = government.election_action(
                player, {}, "election_campaign", 1934,
                bot.safe_float, bot.safe_int, 10_000,
            )

        self.assertIsNone(error)
        state = player["election"]
        self.assertEqual(player["power"], 100 - government.ELECTION_CAMPAIGN_POWER)
        self.assertEqual(player["money"], 490_000)
        self.assertEqual(state["campaign"][candidate_id], government.ELECTION_CAMPAIGN_GAIN)
        self.assertEqual(
            state["campaign_ready_at"],
            1_800_000_000 + government.ELECTION_CAMPAIGN_COOLDOWN,
        )

    def test_election_endorsement_switch_costs_power_only_when_candidate_changes(self):
        player = self.make_player()
        candidates = government.election_candidates("IR")
        first_id, second_id = candidates[0]["id"], candidates[1]["id"]

        first = government.election_action(
            player, {"candidate_id": first_id}, "election_endorse",
            1934, bot.safe_float, bot.safe_int, 10_000,
        )
        repeated = government.election_action(
            player, {"candidate_id": first_id}, "election_endorse",
            1934, bot.safe_float, bot.safe_int, 10_000,
        )
        switched = government.election_action(
            player, {"candidate_id": second_id}, "election_endorse",
            1934, bot.safe_float, bot.safe_int, 10_000,
        )

        self.assertIsNone(first)
        self.assertEqual(repeated, "از این نامزد هم‌اکنون حمایت می‌کنید.")
        self.assertIsNone(switched)
        self.assertEqual(player["power"], 100 - government.ELECTION_SWITCH_POWER)
        self.assertEqual(player["election"]["endorsed"], second_id)

    def test_congress_rejects_unknown_bill_without_spending_power(self):
        player = self.make_player()
        support = {"democracy": 45, "fascism": 20, "communism": 15, "monarchy": 20}

        error = government.congress_action(
            player, {"bill_id": "unknown-bill"}, "congress_propose",
            1934, support, bot.safe_float,
        )

        self.assertEqual(error, "لایحه معتبر نیست.")
        self.assertEqual(player["power"], 100)
        self.assertNotIn("debate", player["congress"])

    def test_congress_rejects_bill_when_political_power_is_insufficient(self):
        player = self.make_player(power=1)
        support = {"democracy": 45, "fascism": 20, "communism": 15, "monarchy": 20}
        bill_id = "farm_relief"
        cost = government.BILLS[bill_id]["cost"]

        error = government.congress_action(
            player, {"bill_id": bill_id}, "congress_propose",
            1934, support, bot.safe_float,
        )

        self.assertIn(f"{cost} قدرت سیاسی", error)
        self.assertEqual(player["power"], 1)
        self.assertNotIn("debate", player["congress"])

    def test_congress_proposal_and_lobby_charge_exact_power_and_update_debate(self):
        player = self.make_player(power=100)
        support = {"democracy": 45, "fascism": 20, "communism": 15, "monarchy": 20}
        bill_id = "farm_relief"
        bill_cost = government.BILLS[bill_id]["cost"]

        with mock.patch.object(government.time, "time", return_value=1_800_000_000):
            proposal_error = government.congress_action(
                player, {"bill_id": bill_id}, "congress_propose",
                1934, support, bot.safe_float,
            )
            after_proposal = player["power"]
            debate_before = dict(player["congress"]["debate"])
            lobby_error = government.congress_action(
                player, {}, "congress_lobby", 1934, support, bot.safe_float,
            )

        self.assertIsNone(proposal_error)
        self.assertIsNone(lobby_error)
        self.assertEqual(after_proposal, 100 - bill_cost)
        self.assertEqual(player["power"], after_proposal - government.CONGRESS_LOBBY_POWER)
        self.assertEqual(player["congress"]["debate"]["bill_id"], bill_id)
        self.assertEqual(player["congress"]["debate"]["lobby"], 1)
        self.assertGreaterEqual(
            player["congress"]["debate"]["projected"], debate_before["projected"]
        )

    def test_world_conference_registration_requires_a_valid_stance_without_charging(self):
        store = {"season_number": "1"}
        get = lambda key, default=None: store.get(key, default)
        set_value = lambda key, value: store.__setitem__(key, value)
        player = self.make_player()
        conference = next(
            event for event in world_events.event_definitions(1934)
            if event["type"] == "conference"
        )

        error = world_events.world_event_join(
            123, player,
            {"event_id": conference["id"], "tier": "basic", "stance": "invalid-stance"},
            1934, get, set_value,
        )

        self.assertEqual(error, "موضع هیئت خود را در این کنفرانس انتخاب کنید.")
        self.assertEqual(player["money"], 500_000)
        self.assertNotIn(conference["id"], json.loads(store["world_events_state"]))

    def test_world_event_rejects_stale_event_id_without_charging(self):
        store = {"season_number": "1"}
        get = lambda key, default=None: store.get(key, default)
        set_value = lambda key, value: store.__setitem__(key, value)
        player = self.make_player()
        olympics = next(
            event for event in world_events.event_definitions(1934)
            if event["type"] == "olympics"
        )

        next_year_events = world_events.event_definitions(olympics["year"] + 1)
        self.assertNotIn(olympics["id"], {event["id"] for event in next_year_events})

        error = world_events.world_event_join(
            123, player, {"event_id": olympics["id"], "tier": "basic"},
            olympics["year"] + 1, get, set_value,
        )

        self.assertEqual(error, "این رویداد در تقویم فعلی وجود ندارد.")
        self.assertEqual(player["money"], 500_000)
        self.assertNotIn("world_events_state", store)


class DatabasePersistenceIntegrationTests(unittest.TestCase):
    """Exercise the real database module against a disposable on-disk SQLite DB."""

    @classmethod
    def setUpClass(cls):
        cls.original_db = database.db
        cls.original_backend = database.USE_POSTGRES
        cls.temp_dir = tempfile.TemporaryDirectory(prefix="bk-ww2-db-integration-")
        cls.db_path = os.path.join(cls.temp_dir.name, "integration.sqlite3")
        database.USE_POSTGRES = False
        cls.connection = sqlite3.connect(cls.db_path, timeout=30)
        cls.connection.row_factory = sqlite3.Row
        cls.connection.execute("PRAGMA foreign_keys=ON")
        cls.connection.execute("PRAGMA busy_timeout=30000")
        database.db = cls.connection
        database.init_db()

    @classmethod
    def tearDownClass(cls):
        try:
            database.db.close()
        finally:
            database.db = cls.original_db
            database.USE_POSTGRES = cls.original_backend
            cls.temp_dir.cleanup()

    def setUp(self):
        for table in (
            "settings", "players", "country_catalog", "country_politics",
            "season_history", "audit_log",
        ):
            # The table identifier comes only from the fixed literal allowlist above.
            database.db.execute(f"DELETE FROM {table}")  # nosec B608
        database.db.commit()
        database.init_db()

    def test_atomic_rolls_back_player_and_settings_writes_together(self):
        uid = 910000099
        original = {"c": "IR", "money": 80_000}
        database.pset(uid, original)

        with self.assertRaisesRegex(RuntimeError, "simulated transfer failure"):
            with database.atomic():
                database.pset(uid, {"c": "IR", "money": 30_000})
                database.kset("atomic_transfer_marker", "accepted")
                raise RuntimeError("simulated transfer failure")

        self.assertEqual(database.pget(uid), original)
        self.assertIsNone(database.kget("atomic_transfer_marker"))
        database.kset("atomic_recovery_marker", "ok")
        self.assertEqual(database.kget("atomic_recovery_marker"), "ok")

    def test_schema_initialization_is_idempotent(self):
        database.init_db()
        database.init_db()

        self.assertEqual(database.kget("schema_version"), "3")
        self.assertEqual(database.kget("season"), "wait")
        self.assertEqual(database.kget("season_number"), "1")
        self.assertEqual(
            database.db.execute("SELECT COUNT(*) FROM settings").fetchone()[0], 3
        )

    def test_settings_and_player_records_survive_connection_reopen(self):
        player = {
            "c": "IR",
            "username": "PersistentTester",
            "money": 725_000,
            "research": {"done": ["industry_1"], "active": []},
        }
        database.kset("integration_marker", "saved")
        database.pset(910000001, player)

        database.db.close()
        reopened = sqlite3.connect(self.db_path, timeout=30)
        reopened.row_factory = sqlite3.Row
        reopened.execute("PRAGMA foreign_keys=ON")
        database.db = reopened

        self.assertEqual(database.kget("integration_marker"), "saved")
        self.assertEqual(database.pget(910000001), player)
        self.assertEqual(database.find_player_by_country("ir"), (910000001, player))
        self.assertEqual(database.find_uid_by_username("@persistenttester"), 910000001)

    def test_player_upsert_and_country_uniqueness_are_enforced(self):
        database.pset(910000002, {"c": "DE", "money": 100})
        database.pset(910000002, {"c": "DE", "money": 250})

        self.assertEqual(database.pget(910000002)["money"], 250)
        with self.assertRaises(sqlite3.IntegrityError):
            database.pset(910000003, {"c": "de", "money": 999})

        self.assertIsNone(database.pget(910000003))
        self.assertEqual(database.find_player_by_country("DE")[0], 910000002)

    def test_player_delete_and_active_player_listing(self):
        database.pset(910000004, {"c": "FR", "money": 50})
        database.pset(910000005, {"c": "", "username": "unassigned"})

        self.assertEqual(database.all_players(), [(910000004, {"c": "FR", "money": 50})])
        database.pdel(910000004)

        self.assertIsNone(database.pget(910000004))
        self.assertEqual(database.all_players(), [])

    def test_country_catalog_sync_round_trips_and_rejects_invalid_government(self):
        countries = {
            "ir": {"name": "Iran", "government_type": "monarchy", "population": 10},
            "de": {"name": "Germany", "government_type": "fascism", "population": 20},
        }

        stored = database.sync_country_catalog(countries)

        self.assertEqual(set(stored), {"IR", "DE"})
        self.assertEqual(stored["IR"]["government_type"], "monarchy")
        self.assertEqual(stored["DE"]["name"], "Germany")
        with self.assertRaises(ValueError):
            database.sync_country_catalog({
                "XX": {"name": "Invalid", "government_type": "unknown"}
            })

    def test_country_catalog_sync_rolls_back_partial_batch_failures(self):
        valid_country = {"name": "Alpha", "government_type": "democracy"}
        with self.assertRaises(ValueError):
            database.sync_country_catalog({
                "AA": valid_country,
                "ZZ": {"name": "Invalid", "government_type": "unknown"},
            })
        self.assertIsNone(
            database.db.execute(
                "SELECT country_code FROM country_catalog WHERE country_code='AA'"
            ).fetchone()
        )

        with self.assertRaises(TypeError):
            database.sync_country_catalog({
                "AA": valid_country,
                "ZZ": {"name": object(), "government_type": "monarchy"},
            })
        self.assertIsNone(
            database.db.execute(
                "SELECT country_code FROM country_catalog WHERE country_code='AA'"
            ).fetchone()
        )

        database.kset("catalog_transaction_recovered", "yes")
        self.assertEqual(database.kget("catalog_transaction_recovered"), "yes")

    def test_country_politics_is_normalized_and_updated(self):
        database.save_country_politics(" ir ", {"parties": {"communism": 40}})
        database.save_country_politics("IR", {"parties": {"communism": 45}})

        self.assertEqual(
            database.load_country_politics(),
            {"IR": {"parties": {"communism": 45}}},
        )
        with self.assertRaises(ValueError):
            database.save_country_politics(" ", {"parties": {}})

    def test_season_reset_preserves_profiles_and_writes_history_and_audit(self):
        assigned = {
            "c": "IR",
            "alive": False,
            "money": 880_000,
            "research": {"done": ["industry_1"]},
            "last_country": "TR",
        }
        unassigned = {"c": "", "username": "returning-player", "money": 120_000}
        database.pset(910000006, assigned)
        database.pset(910000007, unassigned)

        new_season, released = database.reset_season(actor_id=777)

        self.assertEqual((new_season, released), (2, 1))
        self.assertEqual(database.kget("season"), "wait")
        self.assertEqual(database.kget("season_number"), "2")
        reset_profile = database.pget(910000006)
        self.assertEqual(reset_profile["money"], 880_000)
        self.assertEqual(reset_profile["c"], "")
        self.assertTrue(reset_profile["alive"])
        self.assertNotIn("research", reset_profile)
        self.assertNotIn("last_country", reset_profile)
        self.assertEqual(database.pget(910000007), {**unassigned, "alive": True})
        self.assertEqual(database.all_players(), [])
        history = database.db.execute(
            "SELECT season_number, action, actor_id FROM season_history"
        ).fetchone()
        audit = database.db.execute(
            "SELECT actor_id, action, target FROM audit_log"
        ).fetchone()
        self.assertEqual(tuple(history), (2, "reset", 777))
        self.assertEqual(tuple(audit), (777, "season_reset", "2"))


    def test_season_reset_rolls_back_every_write_when_audit_insert_fails(self):
        database.pset(910000011, {"c": "IR", "money": 880_000, "alive": False})
        original_execute = database._execute

        def fail_on_history_insert(sql, params=()):
            if str(sql).lstrip().upper().startswith("INSERT INTO SEASON_HISTORY"):
                raise RuntimeError("simulated history write failure")
            return original_execute(sql, params)

        with mock.patch.object(database, "_execute", side_effect=fail_on_history_insert):
            with self.assertRaisesRegex(RuntimeError, "simulated history write failure"):
                database.reset_season(actor_id=777)

        self.assertEqual(database.kget("season"), "wait")
        self.assertEqual(database.kget("season_number"), "1")
        self.assertEqual(
            database.pget(910000011),
            {"c": "IR", "money": 880_000, "alive": False},
        )
        self.assertEqual(database.db.execute("SELECT COUNT(*) FROM season_history").fetchone()[0], 0)
        self.assertEqual(database.db.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0], 0)
        database.kset("reset_rollback_recovered", "yes")
        self.assertEqual(database.kget("reset_rollback_recovered"), "yes")

    def test_player_save_is_a_serialized_snapshot_not_a_live_reference(self):
        player = {"c": "IR", "money": 7000, "inventory": {"food": 12}}
        database.pset(910000008, player)
        player["money"] = 0
        player["inventory"]["food"] = 0

        stored = database.pget(910000008)

        self.assertEqual(stored["money"], 7000)
        self.assertEqual(stored["inventory"], {"food": 12})
        self.assertEqual(database.find_player_by_country("IR")[0], 910000008)

    def test_corrupt_player_json_is_ignored_without_breaking_other_profiles(self):
        database.pset(910000009, {"c": "DE", "money": 500})
        database.db.execute(
            "INSERT INTO players(uid, country_code, data, created_at, updated_at) "
            "VALUES(?, ?, ?, ?, ?)",
            (910000010, "FR", "{broken-json", 1, 1),
        )
        database.db.commit()

        self.assertIsNone(database.pget(910000010))
        self.assertEqual(database.find_player_by_country("FR"), (None, None))
        self.assertEqual(database.all_players(), [(910000009, {"c": "DE", "money": 500})])


class EconomyCatchUpRegressionTests(unittest.TestCase):
    def test_settlement_preserves_backlog_after_thirty_day_safety_batch(self):
        today = bot.datetime.now(bot.TEHRAN_TZ).date().toordinal()
        player = {
            "c": "IR",
            "alive": True,
            "economy_day": today - 31,
            "money": 0,
            "oil": 0,
            "materials": {},
            "food": 0,
            "power": 0,
            "manpower": 0,
            "satisfaction": 50,
            "infantry": 0,
            "buildings": {},
            "famine_days": 0,
            "unrest_days": 0,
            "loan": 0,
        }
        daily = {
            "money": 100,
            "oil": 0,
            "materials": {},
            "food": 1000,
            "political_power": 0,
            "manpower": 0,
            "manpower_cap": 1000,
            "welfare_net": 0,
        }
        patches = (
            mock.patch.object(bot, "ensure_economy", return_value=False),
            mock.patch.object(bot, "advance_training", return_value=False),
            mock.patch.object(bot, "daily_yields", return_value=daily),
            mock.patch.object(bot, "run_military_factories"),
            mock.patch.object(bot, "clamp_power"),
            mock.patch.object(bot, "player_government", return_value="democracy"),
            mock.patch.object(bot, "regime_daily"),
            mock.patch.object(bot, "research_game_year", return_value=1934),
        )
        with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5], patches[6], patches[7]:
            self.assertTrue(bot.apply_daily_economy(player))
            self.assertEqual(player["money"], 3000)
            self.assertEqual(player["economy_day"], today - 1)

            self.assertTrue(bot.apply_daily_economy(player))
            self.assertEqual(player["money"], 3100)
            self.assertEqual(player["economy_day"], today)

            self.assertFalse(bot.apply_daily_economy(player))
            self.assertEqual(player["money"], 3100)


class PoliticalBalanceRegressionTests(unittest.TestCase):
    def test_election_poll_shares_are_bounded_and_normalized(self):
        for code in ("IR", "DE", "GB"):
            with self.subTest(country=code):
                player = {"c": code, "satisfaction": 50}
                state = {"next_year": 1936, "mandate": {}, "campaign": {}}

                first = government.election_polls(code, player, state, day=12345)
                second = government.election_polls(code, player, state, day=12345)

                self.assertEqual(first, second)
                self.assertTrue(first)
                self.assertTrue(all(0 <= share <= 100 for share in first.values()))
                self.assertAlmostEqual(sum(first.values()), 100.0, delta=0.2)


class ApiOriginSecurityTests(unittest.TestCase):
    def make_request(self, origin, host="bk-ww2.onrender.com"):
        headers = {} if origin is None else {"Origin": origin}
        return mock.Mock(headers=headers, host=host)

    def test_missing_origin_remains_allowed_for_telegram_compatibility(self):
        self.assertTrue(bot.is_allowed_api_origin(self.make_request(None)))

    def test_same_host_origin_is_allowed(self):
        self.assertTrue(bot.is_allowed_api_origin(
            self.make_request("https://bk-ww2.onrender.com")
        ))

    def test_explicitly_configured_origin_is_allowed(self):
        with mock.patch.dict(
            os.environ, {"BK_ALLOWED_ORIGINS": "https://trusted.example"}
        ):
            self.assertTrue(bot.is_allowed_api_origin(
                self.make_request("https://trusted.example")
            ))

    def test_unconfigured_cross_origin_is_rejected(self):
        with mock.patch.dict(os.environ, {"BK_ALLOWED_ORIGINS": ""}):
            self.assertFalse(bot.is_allowed_api_origin(
                self.make_request("https://attacker.example")
            ))

    def test_malformed_or_non_origin_urls_are_rejected(self):
        invalid_origins = (
            "javascript:alert(1)",
            "https://trusted.example/path",
            "https://trusted.example?x=1",
            "https://user@trusted.example",
            "not a url",
        )
        for origin in invalid_origins:
            with self.subTest(origin=origin):
                self.assertFalse(bot.is_allowed_api_origin(
                    self.make_request(origin)
                ))


class ApiIpRateLimitTests(unittest.TestCase):
    def setUp(self):
        self.original_buckets = bot._API_IP_REQUEST_TIMESTAMPS
        bot._API_IP_REQUEST_TIMESTAMPS = OrderedDict()

    def tearDown(self):
        bot._API_IP_REQUEST_TIMESTAMPS = self.original_buckets

    def test_only_valid_cloudflare_client_ip_header_is_used(self):
        self.assertEqual(
            bot.trusted_api_client_ip({"CF-Connecting-IP": "2001:db8::1"}),
            "2001:db8::1",
        )
        self.assertEqual(
            bot.trusted_api_client_ip({"CF-Connecting-IP": "203.0.113.8"}),
            "203.0.113.8",
        )
        self.assertIsNone(bot.trusted_api_client_ip({
            "CF-Connecting-IP": "not-an-ip",
            "X-Forwarded-For": "203.0.113.8",
        }))
        self.assertIsNone(bot.trusted_api_client_ip({
            "X-Forwarded-For": "203.0.113.8",
        }))

    def test_ip_limit_blocks_excess_requests_and_returns_retry_after(self):
        with (
            mock.patch.object(bot, "API_IP_RATE_LIMIT_REQUESTS", 2),
            mock.patch.object(bot, "API_IP_RATE_LIMIT_WINDOW_SECONDS", 60.0),
        ):
            self.assertEqual(bot.consume_api_ip_rate_limit("203.0.113.9", now=10.0), (True, 0))
            self.assertEqual(bot.consume_api_ip_rate_limit("203.0.113.9", now=11.0), (True, 0))
            allowed, retry_after = bot.consume_api_ip_rate_limit("203.0.113.9", now=12.0)

        self.assertFalse(allowed)
        self.assertEqual(retry_after, 58)

    def test_expired_ip_bucket_starts_a_fresh_window(self):
        with (
            mock.patch.object(bot, "API_IP_RATE_LIMIT_REQUESTS", 1),
            mock.patch.object(bot, "API_IP_RATE_LIMIT_WINDOW_SECONDS", 60.0),
        ):
            self.assertEqual(bot.consume_api_ip_rate_limit("203.0.113.10", now=1.0), (True, 0))
            self.assertEqual(bot.consume_api_ip_rate_limit("203.0.113.10", now=61.0), (True, 0))

    def test_ip_bucket_storage_is_bounded(self):
        with mock.patch.object(bot, "API_IP_RATE_LIMIT_MAX_BUCKETS", 2):
            for ip in ("203.0.113.1", "203.0.113.2", "203.0.113.3"):
                self.assertEqual(bot.consume_api_ip_rate_limit(ip, now=10.0), (True, 0))

        self.assertEqual(len(bot._API_IP_REQUEST_TIMESTAMPS), 2)
        self.assertNotIn("203.0.113.1", bot._API_IP_REQUEST_TIMESTAMPS)


class ApiRateLimitMemoryTests(unittest.TestCase):
    def test_expired_user_buckets_are_pruned_before_new_bucket_is_added(self):
        buckets = OrderedDict({
            1001: [0.0],
            1002: [59.0],
        })
        with (
            mock.patch.object(bot, "_API_REQUEST_TIMESTAMPS", buckets),
            mock.patch.object(bot, "API_RATE_LIMIT_WINDOW_SECONDS", 60.0),
        ):
            allowed, retry_after = bot.consume_api_rate_limit(1003, now=61.0)

        self.assertTrue(allowed)
        self.assertEqual(retry_after, 0)
        self.assertEqual(list(buckets), [1002, 1003])

    def test_recently_active_bucket_is_retained_and_moved_to_newest_position(self):
        buckets = __import__("collections").OrderedDict({
            2001: [0.0],
            2002: [10.0],
        })
        with (
            mock.patch.object(bot, "_API_REQUEST_TIMESTAMPS", buckets),
            mock.patch.object(bot, "API_RATE_LIMIT_WINDOW_SECONDS", 60.0),
        ):
            allowed, _ = bot.consume_api_rate_limit(2001, now=20.0)

        self.assertTrue(allowed)
        self.assertEqual(list(buckets), [2002, 2001])
        self.assertEqual(buckets[2001], [0.0, 20.0])

    def test_expired_bucket_for_same_user_starts_a_fresh_window(self):
        buckets = __import__("collections").OrderedDict({3001: [0.0, 1.0]})
        with (
            mock.patch.object(bot, "_API_REQUEST_TIMESTAMPS", buckets),
            mock.patch.object(bot, "API_RATE_LIMIT_WINDOW_SECONDS", 60.0),
            mock.patch.object(bot, "API_RATE_LIMIT_REQUESTS", 2),
        ):
            allowed, retry_after = bot.consume_api_rate_limit(3001, now=61.0)

        self.assertTrue(allowed)
        self.assertEqual(retry_after, 0)
        self.assertEqual(buckets[3001], [61.0])


if __name__ == "__main__":
    unittest.main()
