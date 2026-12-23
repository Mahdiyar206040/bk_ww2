"""Regression tests for trade, crisis, and government-state logic."""

import json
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
    trade_action,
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


class TradeSettlementRegressionTests(unittest.TestCase):
    @staticmethod
    def make_context(players, state, change=None):
        class Context:
            def __init__(self):
                self.players = players
                self.state_json = json.dumps(state)
                self.saved_players = []
                self.saved_state = None
                self.countries = {"IR": {"name_fa": "ایران"}, "DE": {"name_fa": "آلمان"}}

            def find(self, code):
                return self.players.get(code, (None, None))

            def kget(self, key, default=None):
                return self.state_json if key == "trade_system" else default

            def kset(self, key, value):
                if key == "trade_system":
                    self.state_json = value
                    self.saved_state = value

            def pset(self, uid, player):
                self.saved_players.append((uid, player))
                for code, (current_uid, _) in list(self.players.items()):
                    if current_uid == uid:
                        self.players[code] = (uid, player)
                        break

            def stock(self, player, resource):
                return int((player.get("resources") or {}).get(resource, 0))

            def change(self, player, resource, amount):
                if change:
                    change(player, resource, amount)
                resources = player.setdefault("resources", {})
                resources[resource] = int(resources.get(resource, 0)) + amount

            def item_info(self, player, item_id):
                return None

        ctx = Context()
        return TradeContext(
            pget=lambda uid: None,
            pset=ctx.pset,
            find_player_by_country=ctx.find,
            kget=ctx.kget,
            kset=ctx.kset,
            item_info=ctx.item_info,
            stock=ctx.stock,
            change=ctx.change,
            countries=ctx.countries,
        ), ctx

    def test_accepting_the_same_trade_twice_does_not_deduct_goods_twice(self):
        proposer = {"c": "IR", "alive": True, "resources": {"food": 20}, "money": 0}
        receiver = {"c": "DE", "alive": True, "resources": {"oil": 20}, "money": 0}
        state = {"trades": [{
            "id": "trade-once", "from_code": "IR", "from_uid": 1,
            "to_code": "DE", "to_uid": 2, "route": "air",
            "give": {"money": 0, "resources": {"food": 7}, "equipment": {}},
            "take": {"money": 0, "resources": {"oil": 4}, "equipment": {}},
            "status": "pending", "hours": 1, "fee_from": 0, "fee_to": 0,
            "manifest": {},
        }]}
        ctx, _ = self.make_context({"IR": (1, proposer), "DE": (2, receiver)}, state)

        error, touched = trade_action(ctx, 2, receiver, "trade_accept", {"trade_id": "trade-once"})
        self.assertIsNone(error)
        self.assertEqual(set(touched), {1, 2})
        self.assertEqual(proposer["resources"]["food"], 13)
        self.assertEqual(receiver["resources"]["oil"], 16)

        error, touched = trade_action(ctx, 2, receiver, "trade_accept", {"trade_id": "trade-once"})

        self.assertIsNotNone(error)
        self.assertEqual(touched, {})
        self.assertEqual(proposer["resources"]["food"], 13)
        self.assertEqual(receiver["resources"]["oil"], 16)

    def test_missing_destination_keeps_arrived_convoy_in_transit_for_retry(self):
        state = {"trades": [{
            "id": "retry-missing-owner", "status": "in_transit",
            "from_code": "IR", "to_code": "DE", "route": "air",
            "give": {"money": 0, "resources": {"food": 5}, "equipment": {}},
            "take": {"money": 0, "resources": {"oil": 3}, "equipment": {}},
            "arrive_at": 10, "return_at": 30, "manifest": {},
        }]}
        iran = {"c": "IR", "resources": {"oil": 10}}
        ctx, raw = self.make_context({"IR": (1, iran), "DE": (None, None)}, state)

        changed = process(ctx, state, now=10)

        self.assertFalse(changed)
        self.assertEqual(state["trades"][0]["status"], "in_transit")
        self.assertEqual(iran["resources"]["oil"], 10)
        self.assertEqual(raw.saved_players, [])
        self.assertIsNone(raw.saved_state)

    def test_failed_bundle_application_does_not_partially_commit_delivery(self):
        state = {"trades": [{
            "id": "retry-failed-bundle", "status": "in_transit",
            "from_code": "IR", "to_code": "DE", "route": "air",
            "give": {"money": 0, "resources": {"food": 5}, "equipment": {}},
            "take": {"money": 0, "resources": {"oil": 3}, "equipment": {}},
            "arrive_at": 10, "return_at": 30, "manifest": {},
        }]}
        iran = {"c": "IR", "resources": {"oil": 10}}
        germany = {"c": "DE", "resources": {"food": 10}}

        def fail_on_oil(player, resource, amount):
            if resource == "oil":
                raise RuntimeError("simulated storage failure")

        ctx, raw = self.make_context(
            {"IR": (1, iran), "DE": (2, germany)}, state, change=fail_on_oil
        )

        changed = process(ctx, state, now=10)

        self.assertFalse(changed)
        self.assertEqual(state["trades"][0]["status"], "in_transit")
        self.assertEqual(iran["resources"]["oil"], 10)
        self.assertEqual(germany["resources"]["food"], 10)
        self.assertEqual(raw.saved_players, [])

    def test_arrived_convoy_delivers_each_bundle_only_once(self):
        state = {"trades": [{
            "id": "deliver-once", "status": "in_transit",
            "from_code": "IR", "to_code": "DE", "route": "air",
            "give": {"money": 0, "resources": {"food": 5}, "equipment": {}},
            "take": {"money": 0, "resources": {"oil": 3}, "equipment": {}},
            "arrive_at": 10, "return_at": 30, "manifest": {},
        }]}
        iran = {"c": "IR", "resources": {"oil": 10}}
        germany = {"c": "DE", "resources": {"food": 10}}
        ctx, raw = self.make_context({"IR": (1, iran), "DE": (2, germany)}, state)

        changed = process(ctx, state, now=10)
        self.assertTrue(changed)
        self.assertEqual(state["trades"][0]["status"], "returning")
        self.assertEqual(raw.players["DE"][1]["food"] if "food" in raw.players["DE"][1] else raw.players["DE"][1]["resources"]["food"], 15)
        self.assertEqual(raw.players["IR"][1]["resources"]["oil"], 13)
        self.assertEqual(len(raw.saved_players), 2)

        changed_again = process(ctx, state, now=11)

        self.assertFalse(changed_again)
        self.assertEqual(raw.players["DE"][1]["resources"]["food"], 15)
        self.assertEqual(raw.players["IR"][1]["resources"]["oil"], 13)
        self.assertEqual(len(raw.saved_players), 2)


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
