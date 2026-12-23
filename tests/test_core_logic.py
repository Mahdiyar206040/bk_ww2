"""Regression tests for pure Burnt Kingdoms game logic."""

import unittest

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


if __name__ == "__main__":
    unittest.main()
