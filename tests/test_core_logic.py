"""Regression tests for pure Burnt Kingdoms game logic."""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from country_profiles import starting_profile
from research import TECHS, research_action, research_slots
import trade as trade_mod
from trade import distance_km, route_block


class CountryProfileTests(unittest.TestCase):
    def test_known_country_has_complete_positive_starting_profile(self):
        profile = starting_profile("DE")

        for key in ("power", "money", "income", "infantry", "manpower",
                    "satisfaction", "oil", "food", "materials", "buildings"):
            self.assertIn(key, profile)

        for key in ("power", "money", "income", "infantry", "manpower",
                    "satisfaction", "oil", "food"):
            self.assertGreater(profile[key], 0)

    def test_country_codes_are_case_insensitive(self):
        self.assertEqual(starting_profile("de"), starting_profile("DE"))


class TradeLogicTests(unittest.TestCase):
    def test_unknown_route_is_rejected(self):
        self.assertIsNotNone(route_block("teleport", "DE", "FR"))

    def test_unknown_country_distance_uses_documented_fallback(self):
        self.assertEqual(distance_km("UNKNOWN_A", "UNKNOWN_B"), 3000.0)


class ResearchLogicTests(unittest.TestCase):
    def test_technology_prerequisites_reference_existing_technologies(self):
        for tech_id, tech in TECHS.items():
            for prerequisite in tech["prereqs"]:
                self.assertIn(prerequisite, TECHS, msg=f"{tech_id} -> {prerequisite}")

    def test_research_rejects_technology_before_historical_year(self):
        player = {"c": "DE", "research": {"done": [], "active": []}}
        money = {"value": 100_000}
        message = research_action(
            player, "research_start", {"tech_id": "inf_weapons_2"}, 1934,
            lambda: money["value"],
            lambda value: money.update(value=value),
        )

        self.assertIsNotNone(message)
        self.assertIn("1936", message)
        self.assertEqual(money["value"], 100_000)
        self.assertEqual(player["research"]["active"], [])

    def test_research_rejects_missing_prerequisite(self):
        player = {"c": "DE", "research": {"done": [], "active": []}}
        money = {"value": 100_000}
        message = research_action(
            player, "research_start", {"tech_id": "inf_weapons_2"}, 1936,
            lambda: money["value"],
            lambda value: money.update(value=value),
        )

        self.assertIsNotNone(message)
        self.assertIn("پیش‌نیاز", message)
        self.assertEqual(money["value"], 100_000)

    def test_research_start_deducts_cost_and_occupies_a_slot(self):
        player = {"c": "DE", "research": {"done": [], "active": []}}
        money = {"value": 100_000}
        cost = TECHS["inf_weapons_1"]["cost"]
        message = research_action(
            player, "research_start", {"tech_id": "inf_weapons_1"}, 1934,
            lambda: money["value"],
            lambda value: money.update(value=value),
        )

        self.assertIsNone(message)
        self.assertEqual(money["value"], 100_000 - cost)
        self.assertEqual(len(player["research"]["active"]), 1)
        self.assertEqual(research_slots(player), 2)


    def test_research_rejects_unknown_technology_without_charging(self):
        player = {"c": "DE", "research": {"done": [], "active": []}}
        money = {"value": 100_000}

        message = research_action(
            player, "research_start", {"tech_id": "not-a-real-tech"}, 1934,
            lambda: money["value"],
            lambda value: money.update(value=value),
        )

        self.assertEqual(message, "فناوری انتخاب‌شده معتبر نیست.")
        self.assertEqual(money["value"], 100_000)
        self.assertEqual(player["research"]["active"], [])

    def test_research_rejects_duplicate_active_technology_without_charging(self):
        player = {
            "c": "DE",
            "research": {
                "done": [],
                "active": [{"id": "inf_weapons_1", "started_at": 1, "finish_at": 4_000_000_000}],
            },
        }
        money = {"value": 100_000}

        message = research_action(
            player, "research_start", {"tech_id": "inf_weapons_1"}, 1934,
            lambda: money["value"],
            lambda value: money.update(value=value),
        )

        self.assertIn("هم‌اکنون در حال پژوهش", message)
        self.assertEqual(money["value"], 100_000)
        self.assertEqual(len(player["research"]["active"]), 1)

    def test_research_cancel_of_inactive_technology_does_not_refund_money(self):
        player = {"c": "DE", "research": {"done": [], "active": []}}
        money = {"value": 100_000}

        message = research_action(
            player, "research_cancel", {"tech_id": "inf_weapons_1"}, 1934,
            lambda: money["value"],
            lambda value: money.update(value=value),
        )

        self.assertEqual(message, "این فناوری در حال پژوهش نیست.")
        self.assertEqual(money["value"], 100_000)
        self.assertEqual(player["research"]["active"], [])


class TradeValidationTests(unittest.TestCase):
    def test_trade_bundle_rejects_non_object_input_as_empty_bundle(self):
        self.assertEqual(
            trade_mod._clean_bundle(["oil", 500]),
            {"money": 0, "resources": {}, "equipment": {}},
        )

    def test_trade_bundle_filters_unknown_negative_and_non_numeric_resources(self):
        bundle = trade_mod._clean_bundle({
            "money": -500,
            "resources": {"oil": "12", "unknown": 50, "food": -3, "iron": "many"},
            "equipment": {},
        })

        self.assertEqual(bundle, {
            "money": 0,
            "resources": {"oil": 12},
            "equipment": {},
        })

    def test_trade_bundle_keeps_only_positive_valid_equipment_quantities(self):
        bundle = trade_mod._clean_bundle({
            "equipment": {"rifle_1936": "4", "bad": "invalid", "zero": 0, "": 9},
        })

        self.assertEqual(bundle["equipment"], {"rifle_1936": 4})

    def test_sea_trade_is_rejected_when_either_country_is_landlocked(self):
        self.assertIsNotNone(trade_mod.route_block("sea", "CH", "GB"))
        self.assertIsNone(trade_mod.route_block("sea", "FR", "GB"))

    def test_land_trade_requires_connected_home_territory(self):
        self.assertIsNone(trade_mod.route_block("land", "DE", "FR"))
        self.assertIsNotNone(trade_mod.route_block("land", "GB", "FR"))
        self.assertIsNotNone(trade_mod.route_block("teleport", "DE", "FR"))


class TradeSettlementRegressionTests(unittest.TestCase):
    def make_context(self, players, fail_change=False):
        saved = []
        state_store = {}
        def find(code):
            item = players.get(code)
            return (item[0], item[1]) if item else (None, None)
        def change(player, resource, amount):
            if fail_change:
                raise RuntimeError("simulated inventory write failure")
            player[resource] = int(player.get(resource, 0)) + amount
        ctx = SimpleNamespace(
            find=find,
            pset=lambda uid, player: saved.append((uid, player)),
            change=change,
            kget=lambda key, default="": state_store.get(key, default),
            kset=lambda key, value: state_store.__setitem__(key, value),
            countries={"DE": {"name_fa": "آلمان"}, "FR": {"name_fa": "فرانسه"}},
        )
        return ctx, saved, state_store

    def make_arriving_trade(self):
        return {
            "id": "trade-test-1", "from_code": "DE", "from_uid": 11,
            "to_code": "FR", "to_uid": 22, "route": "land",
            "give": {"money": 0, "resources": {"food": 10}, "equipment": {}},
            "take": {"money": 2500, "resources": {}, "equipment": {}},
            "manifest": {}, "status": "in_transit",
            "arrive_at": 100, "return_at": 300, "created_at": 1,
        }

    def test_arrival_delivers_both_sides_once_and_moves_convoy_to_returning(self):
        players = {
            "DE": (11, {"c": "DE", "money": 1000}),
            "FR": (22, {"c": "FR", "food": 3}),
        }
        ctx, saved, _ = self.make_context(players)
        state = {"trades": [self.make_arriving_trade()]}
        fake_news = SimpleNamespace(news_add=Mock())

        with patch.dict("sys.modules", {"news": fake_news}):
            changed = trade_mod.process(ctx, state, now=150)

        self.assertTrue(changed)
        self.assertEqual(state["trades"][0]["status"], "returning")
        saved_players = {uid: player for uid, player in saved}
        self.assertEqual(saved_players[22]["food"], 13)
        self.assertEqual(saved_players[11]["money"], 3500)
        self.assertEqual(len(saved), 2)

        changed_again = trade_mod.process(ctx, state, now=200)
        self.assertFalse(changed_again)
        self.assertEqual(len(saved), 2)

    def test_arrival_waits_without_partial_delivery_when_recipient_is_missing(self):
        players = {"DE": (11, {"c": "DE", "money": 1000})}
        ctx, saved, _ = self.make_context(players)
        state = {"trades": [self.make_arriving_trade()]}

        changed = trade_mod.process(ctx, state, now=150)

        self.assertFalse(changed)
        self.assertEqual(state["trades"][0]["status"], "in_transit")
        self.assertEqual(saved, [])

    def test_failed_delivery_preparation_keeps_both_accounts_unmodified(self):
        players = {
            "DE": (11, {"c": "DE", "money": 1000}),
            "FR": (22, {"c": "FR", "food": 3}),
        }
        ctx, saved, _ = self.make_context(players, fail_change=True)
        state = {"trades": [self.make_arriving_trade()]}

        changed = trade_mod.process(ctx, state, now=150)

        self.assertFalse(changed)
        self.assertEqual(state["trades"][0]["status"], "in_transit")
        self.assertEqual(players["DE"][1]["money"], 1000)
        self.assertEqual(players["FR"][1]["food"], 3)
        self.assertEqual(saved, [])

    def test_expired_offer_is_closed_and_not_delivered(self):
        trade = self.make_arriving_trade()
        trade.update({"status": "pending", "expires_at": 100})
        players = {
            "DE": (11, {"c": "DE", "money": 1000}),
            "FR": (22, {"c": "FR", "food": 3}),
        }
        ctx, saved, _ = self.make_context(players)
        state = {"trades": [trade]}

        changed = trade_mod.process(ctx, state, now=150)

        self.assertTrue(changed)
        self.assertEqual(trade["status"], "expired")
        self.assertEqual(trade["closed_at"], 150)
        self.assertEqual(saved, [])

    def test_returned_convoy_is_marked_delivered_without_second_payout(self):
        trade = self.make_arriving_trade()
        trade.update({"status": "returning", "return_at": 100, "delivered_at": 90})
        players = {
            "DE": (11, {"c": "DE", "money": 3500}),
            "FR": (22, {"c": "FR", "food": 13}),
        }
        ctx, saved, _ = self.make_context(players)
        state = {"trades": [trade]}

        changed = trade_mod.process(ctx, state, now=150)

        self.assertTrue(changed)
        self.assertEqual(trade["status"], "delivered")
        self.assertEqual(players["DE"][1]["money"], 3500)
        self.assertEqual(players["FR"][1]["food"], 13)
        self.assertEqual(saved, [])


if __name__ == "__main__":
    unittest.main()
