"""Integration tests for the PostgreSQL backend.

These tests run only when DATABASE_URL points to a disposable test database.
They never connect to or modify the production database.
"""

import json
import os
import unittest
from unittest.mock import patch

import database


@unittest.skipUnless(database.USE_POSTGRES, "PostgreSQL integration job only")
class PostgreSQLPersistenceIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.environ.get("CI_POSTGRES_TEST"):
            raise RuntimeError(
                "Refusing to run PostgreSQL integration tests without CI_POSTGRES_TEST=1"
            )
        database.init_db()

    def setUp(self):
        for table in (
            "settings",
            "players",
            "country_catalog",
            "country_politics",
            "season_history",
            "audit_log",
        ):
            # The table identifier comes only from the fixed literal allowlist above.
            database.db.execute(f"DELETE FROM {table}")  # nosec B608
        database.db.commit()
        database.init_db()

    def test_schema_initialization_is_idempotent_and_preserves_settings(self):
        database.kset("integration_marker", "keep")
        database.init_db()
        database.init_db()

        self.assertEqual(database.kget("schema_version"), "3")
        self.assertEqual(database.kget("season"), "wait")
        self.assertEqual(database.kget("season_number"), "1")
        self.assertEqual(database.kget("integration_marker"), "keep")

    def test_player_and_settings_round_trip_after_new_connection(self):
        player = {
            "c": "IR",
            "username": "PostgresTester",
            "money": 725000,
            "research": {"done": ["industry_1"], "active": []},
        }
        database.kset("integration_marker", "persisted")
        database.pset(920000001, player)

        self.assertEqual(database.kget("integration_marker"), "persisted")
        self.assertEqual(database.pget(920000001), player)
        self.assertEqual(database.find_player_by_country("ir"), (920000001, player))
        self.assertEqual(database.find_uid_by_username("@postgrestester"), 920000001)

    def test_atomic_rolls_back_player_and_settings_writes_together(self):
        uid = 920000099
        original = {"c": "IR", "money": 80000}
        database.pset(uid, original)

        with self.assertRaisesRegex(RuntimeError, "simulated transfer failure"):
            with database.atomic():
                database.pset(uid, {"c": "IR", "money": 30000})
                database.kset("atomic_transfer_marker", "accepted")
                raise RuntimeError("simulated transfer failure")

        self.assertEqual(database.pget(uid), original)
        self.assertIsNone(database.kget("atomic_transfer_marker"))
        database.kset("atomic_recovery_marker", "ok")
        self.assertEqual(database.kget("atomic_recovery_marker"), "ok")

    def test_player_upsert_unique_country_and_connection_recovery(self):
        import psycopg

        database.pset(920000002, {"c": "DE", "money": 100})
        database.pset(920000002, {"c": "DE", "money": 250})
        self.assertEqual(database.pget(920000002)["money"], 250)

        with self.assertRaises(psycopg.errors.UniqueViolation):
            database.pset(920000003, {"c": "de", "money": 999})

        # A failed statement must not leave the shared connection in an aborted state.
        self.assertIsNone(database.pget(920000003))
        database.kset("connection_recovered", "yes")
        self.assertEqual(database.kget("connection_recovered"), "yes")

    def test_country_catalog_sync_rolls_back_serialization_failure(self):
        valid_country = {"name": "Alpha", "government_type": "democracy"}

        with self.assertRaises(TypeError):
            database.sync_country_catalog({
                "AA": valid_country,
                "ZZ": {"name": object(), "government_type": "monarchy"},
            })

        count = database.db.execute(
            "SELECT COUNT(*) AS count FROM country_catalog WHERE country_code='AA'"
        ).fetchone()["count"]
        self.assertEqual(count, 0)
        database.kset("catalog_transaction_recovered", "yes")
        self.assertEqual(database.kget("catalog_transaction_recovered"), "yes")

    def test_country_catalog_and_politics_round_trip(self):
        countries = {
            "ir": {"name": "Iran", "government_type": "monarchy", "population": 10},
            "de": {"name": "Germany", "government_type": "fascism", "population": 20},
        }
        stored = database.sync_country_catalog(countries)

        self.assertEqual(set(stored), {"IR", "DE"})
        self.assertEqual(stored["IR"]["government_type"], "monarchy")
        with self.assertRaises(ValueError):
            database.sync_country_catalog({
                "XX": {"name": "Invalid", "government_type": "unknown"}
            })

        database.save_country_politics(" ir ", {"parties": {"communism": 40}})
        database.save_country_politics("IR", {"parties": {"communism": 45}})
        self.assertEqual(
            database.load_country_politics(),
            {"IR": {"parties": {"communism": 45}}},
        )

    def test_season_reset_rolls_back_when_audit_insert_fails(self):
        database.pset(920000011, {"c": "IR", "money": 880000, "alive": False})
        original_execute = database._execute

        def fail_on_history_insert(sql, params=()):
            if str(sql).lstrip().upper().startswith("INSERT INTO SEASON_HISTORY"):
                raise RuntimeError("simulated history write failure")
            return original_execute(sql, params)

        with patch.object(database, "_execute", side_effect=fail_on_history_insert):
            with self.assertRaisesRegex(RuntimeError, "simulated history write failure"):
                database.reset_season(actor_id=777)

        self.assertEqual(database.kget("season"), "wait")
        self.assertEqual(database.kget("season_number"), "1")
        self.assertEqual(
            database.pget(920000011),
            {"c": "IR", "money": 880000, "alive": False},
        )
        self.assertEqual(
            database.db.execute("SELECT COUNT(*) AS count FROM season_history").fetchone()["count"],
            0,
        )
        self.assertEqual(
            database.db.execute("SELECT COUNT(*) AS count FROM audit_log").fetchone()["count"],
            0,
        )
        database.kset("reset_rollback_recovered", "yes")
        self.assertEqual(database.kget("reset_rollback_recovered"), "yes")

    def test_season_reset_is_atomic_and_preserves_player_profiles(self):
        assigned = {
            "c": "IR",
            "alive": False,
            "money": 880000,
            "research": {"done": ["industry_1"]},
            "last_country": "TR",
        }
        unassigned = {"c": "", "username": "returning-player", "money": 120000}
        database.pset(920000006, assigned)
        database.pset(920000007, unassigned)

        new_season, released = database.reset_season(actor_id=777)

        self.assertEqual((new_season, released), (2, 1))
        self.assertEqual(database.kget("season"), "wait")
        self.assertEqual(database.kget("season_number"), "2")
        reset_profile = database.pget(920000006)
        self.assertEqual(reset_profile["money"], 880000)
        self.assertEqual(reset_profile["c"], "")
        self.assertTrue(reset_profile["alive"])
        self.assertNotIn("research", reset_profile)
        self.assertNotIn("last_country", reset_profile)
        self.assertEqual(
            database.pget(920000007),
            {**unassigned, "alive": True},
        )
        self.assertEqual(database.all_players(), [])

        history = database.db.execute(
            "SELECT season_number, action, actor_id, details FROM season_history"
        ).fetchone()
        audit = database.db.execute(
            "SELECT actor_id, action, target, details FROM audit_log"
        ).fetchone()
        self.assertEqual(history["season_number"], 2)
        self.assertEqual(history["action"], "reset")
        self.assertEqual(history["actor_id"], 777)
        self.assertEqual(json.loads(history["details"])["released_countries"], 1)
        self.assertEqual(audit["actor_id"], 777)
        self.assertEqual(audit["action"], "season_reset")
        self.assertEqual(audit["target"], "2")
        self.assertEqual(json.loads(audit["details"])["released_countries"], 1)


if __name__ == "__main__":
    unittest.main()
