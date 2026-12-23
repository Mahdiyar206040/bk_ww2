"""Regression tests for the economy and Telegram Web App authentication in bot.py.

The bot is imported against an isolated temporary SQLite database so these tests
never read or modify a developer's or production database.
"""

import hashlib
import hmac
import json
import os
import tempfile
import unittest
from urllib.parse import urlencode

# bot.py synchronizes the country catalog during import. Prepare an isolated DB
# before importing it, and initialize the schema required by that synchronization.
_TEST_DB_DIR = tempfile.mkdtemp(prefix="bk-ww2-tests-")
os.environ["DB_PATH"] = os.path.join(_TEST_DB_DIR, "tests.sqlite3")

import database  # noqa: E402

database.init_db()

import bot  # noqa: E402


class EconomyActionTests(unittest.TestCase):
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


class TelegramAuthTests(unittest.TestCase):
    def setUp(self):
        self.original_token = bot.TOKEN
        bot.TOKEN = "test-bot-token"

    def tearDown(self):
        bot.TOKEN = self.original_token

    def make_signed_init_data(self, user):
        fields = {
            "auth_date": "1798000000",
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

        result = bot.auth(self.make_signed_init_data(user))

        self.assertEqual(result, user)

    def test_tampered_telegram_data_is_rejected(self):
        init_data = self.make_signed_init_data({"id": 123456, "first_name": "Test"})
        tampered = init_data.replace("123456", "654321")

        self.assertIsNone(bot.auth(tampered))

    def test_missing_init_data_is_rejected_when_token_is_configured(self):
        self.assertIsNone(bot.auth(""))

    def test_missing_hash_is_rejected(self):
        init_data = urlencode({
            "auth_date": "1798000000",
            "user": json.dumps({"id": 123456}),
        })

        self.assertIsNone(bot.auth(init_data))


if __name__ == "__main__":
    unittest.main()
