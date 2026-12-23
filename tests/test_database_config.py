"""Provider-neutral database configuration tests."""

import tempfile
import unittest
from pathlib import Path

import database


class SQLitePathResolutionTests(unittest.TestCase):
    def test_explicit_db_path_has_highest_priority(self):
        with tempfile.TemporaryDirectory() as tmp:
            expected = Path(tmp) / "explicit.db"
            actual = database.resolve_sqlite_path({
                "DB_PATH": str(expected),
                "SQLITE_PATH": str(Path(tmp) / "alias.db"),
                "DATA_DIR": tmp,
            })
            self.assertEqual(actual, expected)

    def test_sqlite_path_alias_is_supported(self):
        with tempfile.TemporaryDirectory() as tmp:
            expected = Path(tmp) / "alias.db"
            self.assertEqual(
                database.resolve_sqlite_path({"SQLITE_PATH": str(expected)}),
                expected,
            )

    def test_generic_data_dir_is_used_for_persistent_volume(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                database.resolve_sqlite_path({"DATA_DIR": tmp}),
                Path(tmp) / "bk_ww2.db",
            )

    def test_legacy_railway_volume_remains_compatible(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                database.resolve_sqlite_path({"RAILWAY_VOLUME_MOUNT_PATH": tmp}),
                Path(tmp) / "bk_ww2.db",
            )

    def test_local_default_is_used_without_storage_configuration(self):
        self.assertEqual(database.resolve_sqlite_path({}), database.BASE_DIR / "bk_ww2.db")


if __name__ == "__main__":
    unittest.main()
