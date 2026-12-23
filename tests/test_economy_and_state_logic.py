"""Regression tests for trade, crisis, and government-state logic."""

import unittest

from crises import _affects, _code, aid_amount, crisis_effects
from regimes import regime_effects, regime_state
from trade import (
    ROUTES,
    _clean_bundle,
    _has_bank,
    freight,
    load_state,
    process,
    route_block,
)


class TradeValidationTests(unittest.TestCase):
    def test_bundle_keeps_only_positive_supported_resources(self):
        bundle = _clean_bundle({
            "money": "1200",
            "resources": {"oil": "12.8", "food": -3, "unknown": 90},
            "equipment": {"rifle": "4", "bad": "invalid", "empty": 0},
        })

        self.assertEqual(bundle, {
            "money": 1200,
            "resources": {"oil": 12},
            "equipment": {"rifle": 4},
        })

    def test_invalid_or_negative_money_is_normalized_to_zero(self):
        self.assertEqual(_clean_bundle({"money": "-500"})["money"], 0)
        self.assertEqual(_clean_bundle({"money": "not-a-number"})["money"], 0)

    def test_air_route_is_available_even_without_geo_records(self):
        self.assertIsNone(route_block("air", "UNKNOWN_A", "UNKNOWN_B"))

    def test_unknown_route_is_rejected(self):
        self.assertIsNotNone(route_block("teleport", "DE", "FR"))

    def test_freight_uses_route_rate_and_rounds_up(self):
        route = "sea"
        expected = 16  # ceil(10 * 1001 * 0.0015)
        self.assertEqual(freight(10, route, 1001), expected)
        self.assertIn(route, ROUTES)

    def test_bank_requires_a_positive_bank_building_count(self):
        self.assertTrue(_has_bank({"buildings": {"bank": 1}}))
        self.assertFalse(_has_bank({"buildings": {"bank": 0}}))
        self.assertFalse(_has_bank({}))

    def test_corrupt_trade_state_falls_back_to_empty_state(self):
        state = load_state(lambda key, default: "{broken-json")
        self.assertEqual(state, {"trades": []})

    def test_expired_pending_offer_is_closed(self):
        state = {"trades": [{
            "status": "pending",
            "expires_at": 99,
        }]}

        class Context:
            def __init__(self):
                self.saved = None

            def kset(self, key, value):
                self.saved = (key, value)

        ctx = Context()
        changed = process(ctx, state, now=100)

        self.assertTrue(changed)
        self.assertEqual(state["trades"][0]["status"], "expired")
        self.assertEqual(state["trades"][0]["closed_at"], 100)
        self.assertIsNotNone(ctx.saved)


class CrisisLogicTests(unittest.TestCase):
    def test_country_code_is_normalized(self):
        self.assertEqual(_code({"c": " ir "}), "IR")
        self.assertEqual(_code({}), "")

    def test_crisis_affects_only_listed_countries_or_all(self):
        self.assertTrue(_affects({"countries": ["IR", "TR"]}, "IR"))
        self.assertFalse(_affects({"countries": ["IR", "TR"]}, "DE"))
        self.assertTrue(_affects({"countries": ["ALL"]}, "DE"))

    def test_aid_amount_has_minimum_and_scales_with_income(self):
        self.assertEqual(aid_amount(0), 5000)
        self.assertEqual(aid_amount(20000), 10000)

    def test_crisis_effects_sum_active_entries_and_ignore_expired(self):
        player = {"crises": {
            "active_a": {"until": 9999999999, "modifier": {"income_pct": -4, "power_daily": -0.5}},
            "active_b": {"until": 9999999999, "modifier": {"income_pct": -3}},
            "expired": {"until": 1, "modifier": {"income_pct": -100}},
        }}

        effects = crisis_effects(player)

        self.assertEqual(effects["income_pct"], -7)
        self.assertEqual(effects["power_daily"], -0.5)


class RegimeLogicTests(unittest.TestCase):
    def test_regime_state_initializes_fascist_defaults(self):
        player = {}
        state = regime_state(player, "fascism")

        self.assertEqual(state["type"], "fascism")
        self.assertEqual(state["authority"], 55.0)
        self.assertIsNone(state["campaign"])
        self.assertEqual(state["cooldowns"], {})

    def test_changing_government_reinitializes_regime_state(self):
        player = {"regime": {"type": "fascism", "authority": 92}}
        state = regime_state(player, "communism")

        self.assertEqual(state["type"], "communism")
        self.assertEqual(state["unity"], 60.0)
        self.assertNotIn("authority", state)

    def test_fascist_authority_thresholds_change_daily_effects(self):
        high = {"regime": {"type": "fascism", "authority": 75}}
        low = {"regime": {"type": "fascism", "authority": 20}}

        self.assertEqual(
            regime_effects(high, "fascism"),
            {"power_daily": 1.5, "manpower_pct": 5.0},
        )
        self.assertEqual(
            regime_effects(low, "fascism"),
            {"power_daily": -1.0, "satisfaction_daily": -1.0},
        )

    def test_communist_unity_thresholds_change_daily_effects(self):
        high = {"regime": {"type": "communism", "unity": 80}}
        low = {"regime": {"type": "communism", "unity": 20}}

        self.assertEqual(
            regime_effects(high, "communism"),
            {"power_daily": 1.0, "research_pct": 5.0},
        )
        self.assertEqual(
            regime_effects(low, "communism"),
            {"satisfaction_daily": -0.8, "income_pct": -5.0},
        )

    def test_monarchy_rewards_loyal_estates(self):
        player = {"regime": {
            "type": "monarchy",
            "estates": {
                "nobility": 70,
                "clergy": 70,
                "army": 70,
                "merchants": 70,
            },
        }}

        effects = regime_effects(player, "monarchy")

        self.assertEqual(effects["income_pct"], 6.0)
        self.assertEqual(effects["satisfaction_daily"], 0.6)
        self.assertEqual(effects["manpower_pct"], 10.0)
        self.assertEqual(effects["resource_pct"], 8.0)
        self.assertEqual(effects["power_daily"], 1.0)


if __name__ == "__main__":
    unittest.main()
