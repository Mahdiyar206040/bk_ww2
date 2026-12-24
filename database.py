"""Persistent database layer for Burnt Kingdoms WW2.

Uses PostgreSQL when DATABASE_URL is configured (recommended for production).
Falls back to SQLite for local development or deployments with a persistent
volume. Provider-specific volume variables are supported only for compatibility.
"""
from __future__ import annotations

import json
import os
import sqlite3
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
USE_POSTGRES = bool(DATABASE_URL)
BASE_DIR = Path(__file__).resolve().parent
_DB_LOCK = threading.RLock()
_TX_LOCAL = threading.local()


def resolve_sqlite_path(environ=None) -> Path:
    """Resolve SQLite storage without tying the app to one hosting provider.

    Precedence: DB_PATH, SQLITE_PATH, DATA_DIR, legacy Railway volume path,
    then the repository directory for local development.
    """
    config = os.environ if environ is None else environ
    explicit_path = str(config.get("DB_PATH") or config.get("SQLITE_PATH") or "").strip()
    if explicit_path:
        return Path(explicit_path).expanduser()

    data_dir = str(
        config.get("DATA_DIR") or config.get("RAILWAY_VOLUME_MOUNT_PATH") or ""
    ).strip()
    if data_dir:
        return Path(data_dir).expanduser() / "bk_ww2.db"
    return BASE_DIR / "bk_ww2.db"

if USE_POSTGRES:
    import psycopg
    from psycopg.rows import dict_row

    # Railway private-network URLs do not require SSL; psycopg uses the URL's
    # sslmode if one is explicitly supplied.
    def _pg_connect():
        """Open a connection that cannot hang forever on a dead network path."""
        conn = psycopg.connect(
            DATABASE_URL, row_factory=dict_row, connect_timeout=10,
            keepalives=1, keepalives_idle=20, keepalives_interval=5, keepalives_count=3,
            tcp_user_timeout=15000,
        )
        try:  # may be rejected by some poolers; harmless if so
            conn.execute("SET statement_timeout = 15000")
            conn.commit()
        except Exception:
            try:
                conn.rollback()
            except Exception:
                pass
        return conn

    class _PgProxy:
        """Thread-safe, self-healing wrapper around one psycopg connection.

        - RLock: safe to call from worker threads (asyncio.to_thread) and the loop.
        - Reconnects once if the connection died (idle timeout, pooler restart).
        - Rolls back after a failed statement so the connection is never stuck in
          an aborted transaction.
        """

        def __init__(self):
            self._conn = _pg_connect()
            self._in_tx = False

        def _reconnect(self):
            try:
                self._conn.close()
            except Exception:
                pass
            self._conn = _pg_connect()

        def execute(self, sql, params=()):
            with _DB_LOCK:
                try:
                    return self._conn.execute(sql, params)
                except (psycopg.OperationalError, psycopg.InterfaceError) as exc:
                    if self._in_tx:
                        raise
                    print(f"[database] connection lost ({type(exc).__name__}); reconnecting")
                    self._reconnect()
                    return self._conn.execute(sql, params)
                except psycopg.Error:
                    if not self._in_tx:
                        try:
                            self._conn.rollback()
                        except Exception:
                            pass
                    raise

        def commit(self):
            with _DB_LOCK:
                try:
                    self._conn.commit()
                except (psycopg.OperationalError, psycopg.InterfaceError):
                    self._reconnect()
                    raise

        def rollback(self):
            with _DB_LOCK:
                self._conn.rollback()

        @contextmanager
        def transaction(self):
            with _DB_LOCK:
                self._in_tx = True
                try:
                    with self._conn.transaction():
                        yield
                finally:
                    self._in_tx = False

    db = _PgProxy()
else:
    DB_PATH = resolve_sqlite_path()
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(DB_PATH), check_same_thread=False, timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA busy_timeout=30000")


def _execute(sql: str, params: tuple = ()):
    """Execute portable parameterized SQL on the selected backend."""
    if USE_POSTGRES:
        sql = sql.replace("?", "%s")
    with _DB_LOCK:
        return db.execute(sql, params)


@contextmanager
def atomic():
    """Commit a group of database writes together on SQLite and PostgreSQL."""
    with _DB_LOCK:
        depth = getattr(_TX_LOCAL, "depth", 0)
        if depth:
            _TX_LOCAL.depth = depth + 1
            try:
                yield
            finally:
                _TX_LOCAL.depth = depth
            return

        _TX_LOCAL.depth = 1
        try:
            if USE_POSTGRES:
                with db.transaction():
                    yield
            else:
                db.execute("BEGIN IMMEDIATE")
                try:
                    yield
                    db.commit()
                except Exception:
                    db.rollback()
                    raise
        finally:
            _TX_LOCAL.depth = 0


def create_auth_session(
    session_hash: str,
    init_data_hash: str,
    uid: int,
    created_at: int,
    expires_at: int,
    init_data_expires_at: int,
) -> bool:
    """Create one opaque auth session; each signed Telegram initData is single-use."""
    with atomic():
        # Keep replay fingerprints until Telegram initData itself is no longer valid.
        _execute(
            "DELETE FROM auth_sessions WHERE init_data_expires_at <= ?",
            (int(created_at),),
        )
        cursor = _execute(
            "INSERT INTO auth_sessions "
            "(session_hash, init_data_hash, uid, created_at, expires_at, init_data_expires_at, revoked_at) "
            "VALUES(?, ?, ?, ?, ?, ?, NULL) ON CONFLICT DO NOTHING",
            (
                str(session_hash), str(init_data_hash), int(uid), int(created_at),
                int(expires_at), int(init_data_expires_at),
            ),
        )
        return cursor.rowcount == 1


def get_auth_session(session_hash: str, now: int | None = None) -> int | None:
    """Return the Telegram user ID for a live, non-revoked opaque session hash."""
    current = int(time.time()) if now is None else int(now)
    row = _execute(
        "SELECT uid, expires_at, revoked_at FROM auth_sessions WHERE session_hash=?",
        (str(session_hash),),
    ).fetchone()
    if not row or row["revoked_at"] is not None or int(row["expires_at"]) <= current:
        return None
    return int(row["uid"])


def _commit_if_needed():
    """Avoid committing an enclosing atomic transaction from a helper."""
    if getattr(_TX_LOCAL, "depth", 0):
        return
    if USE_POSTGRES and getattr(db, "_in_tx", False):
        return
    with _DB_LOCK:
        db.commit()


def _table_exists(name: str) -> bool:
    if USE_POSTGRES:
        return _execute(
            "SELECT 1 FROM information_schema.tables WHERE table_schema=current_schema() AND table_name=?",
            (name,),
        ).fetchone() is not None
    return _execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def _columns(name: str) -> set[str]:
    if USE_POSTGRES:
        rows = _execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_schema=current_schema() AND table_name=?",
            (name,),
        ).fetchall()
        return {row["column_name"] for row in rows}
    return {row["name"] for row in _execute(f"PRAGMA table_info({name})").fetchall()}


def init_db() -> None:
    if USE_POSTGRES:
        _execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at BIGINT NOT NULL
            )
        """)
        _execute("""
            CREATE TABLE IF NOT EXISTS players (
                uid BIGINT PRIMARY KEY,
                country_code TEXT UNIQUE,
                data TEXT NOT NULL,
                created_at BIGINT NOT NULL,
                updated_at BIGINT NOT NULL
            )
        """)
        _execute("""
            CREATE TABLE IF NOT EXISTS country_catalog (
                country_code TEXT PRIMARY KEY,
                government_type TEXT NOT NULL,
                data TEXT NOT NULL,
                updated_at BIGINT NOT NULL
            )
        """)
        _execute("""
            CREATE TABLE IF NOT EXISTS country_politics (
                country_code TEXT PRIMARY KEY,
                data TEXT NOT NULL,
                updated_at BIGINT NOT NULL
            )
        """)
        _execute("""
            CREATE TABLE IF NOT EXISTS season_history (
                id BIGSERIAL PRIMARY KEY,
                season_number BIGINT NOT NULL,
                action TEXT NOT NULL,
                actor_id BIGINT,
                details TEXT NOT NULL DEFAULT '{}',
                created_at BIGINT NOT NULL
            )
        """)
        _execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id BIGSERIAL PRIMARY KEY,
                actor_id BIGINT,
                action TEXT NOT NULL,
                target TEXT,
                details TEXT NOT NULL DEFAULT '{}',
                created_at BIGINT NOT NULL
            )
        """)
        _execute("""
            CREATE TABLE IF NOT EXISTS auth_sessions (
                session_hash TEXT PRIMARY KEY,
                init_data_hash TEXT NOT NULL UNIQUE,
                uid BIGINT NOT NULL,
                created_at BIGINT NOT NULL,
                expires_at BIGINT NOT NULL,
                init_data_expires_at BIGINT NOT NULL,
                revoked_at BIGINT
            )
        """)
        _execute("CREATE INDEX IF NOT EXISTS idx_players_country ON players(country_code)")
        _execute("CREATE INDEX IF NOT EXISTS idx_season_history_number ON season_history(season_number)")
        now = int(time.time())
        _execute(
            "INSERT INTO settings(key, value, updated_at) VALUES(?, ?, ?) ON CONFLICT(key) DO NOTHING",
            ("season", "wait", now),
        )
        _execute(
            "INSERT INTO settings(key, value, updated_at) VALUES(?, ?, ?) ON CONFLICT(key) DO NOTHING",
            ("season_number", "1", now),
        )
        _execute(
            "INSERT INTO settings(key, value, updated_at) VALUES(?, ?, ?) ON CONFLICT(key) DO NOTHING",
            ("schema_version", "3", now),
        )
        db.commit()
        print("[database] PostgreSQL connected; schema ready")
        return

    # SQLite path retained for local development and legacy local databases.
    if _table_exists("players") and not {"uid", "data", "country_code"}.issubset(_columns("players")):
        if not _table_exists("players_legacy"):
            _execute("ALTER TABLE players RENAME TO players_legacy")
        else:
            _execute("DROP TABLE players")
    _execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at INTEGER NOT NULL
        )
    """)
    _execute("""
        CREATE TABLE IF NOT EXISTS players (
            uid INTEGER PRIMARY KEY, country_code TEXT UNIQUE, data TEXT NOT NULL,
            created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL
        )
    """)
    _execute("""
        CREATE TABLE IF NOT EXISTS country_catalog (
            country_code TEXT PRIMARY KEY,
            government_type TEXT NOT NULL,
            data TEXT NOT NULL,
            updated_at INTEGER NOT NULL
        )
    """)
    _execute("""
        CREATE TABLE IF NOT EXISTS country_politics (
            country_code TEXT PRIMARY KEY,
            data TEXT NOT NULL,
            updated_at INTEGER NOT NULL
        )
    """)
    _execute("""
        CREATE TABLE IF NOT EXISTS season_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, season_number INTEGER NOT NULL,
            action TEXT NOT NULL, actor_id INTEGER, details TEXT NOT NULL DEFAULT '{}',
            created_at INTEGER NOT NULL
        )
    """)
    _execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT, actor_id INTEGER, action TEXT NOT NULL,
            target TEXT, details TEXT NOT NULL DEFAULT '{}', created_at INTEGER NOT NULL
        )
    """)
    _execute("""
        CREATE TABLE IF NOT EXISTS auth_sessions (
            session_hash TEXT PRIMARY KEY,
            init_data_hash TEXT NOT NULL UNIQUE,
            uid INTEGER NOT NULL,
            created_at INTEGER NOT NULL,
            expires_at INTEGER NOT NULL,
            init_data_expires_at INTEGER NOT NULL,
            revoked_at INTEGER
        )
    """)
    _execute("CREATE INDEX IF NOT EXISTS idx_players_country ON players(country_code)")
    _execute("CREATE INDEX IF NOT EXISTS idx_season_history_number ON season_history(season_number)")

    if _table_exists("kv"):
        for row in _execute("SELECT k, v FROM kv").fetchall():
            _execute(
                "INSERT OR IGNORE INTO settings(key, value, updated_at) VALUES(?, ?, ?)",
                (str(row["k"]), str(row["v"]), int(time.time())),
            )

    if _table_exists("players_legacy"):
        rows = _execute("SELECT uid, data FROM players_legacy").fetchall()
        for row in rows:
            try:
                data = json.loads(row["data"])
                if not isinstance(data, dict):
                    continue
                code = str(data.get("c") or "").strip().upper() or None
                if code and _execute("SELECT 1 FROM players WHERE country_code=?", (code,)).fetchone():
                    code = None
                    data["c"] = ""
                now = int(time.time())
                _execute(
                    "INSERT OR IGNORE INTO players(uid, country_code, data, created_at, updated_at) VALUES(?, ?, ?, ?, ?)",
                    (int(row["uid"]), code, json.dumps(data, ensure_ascii=False), int(data.get("created_at") or now), now),
                )
            except (ValueError, TypeError, json.JSONDecodeError):
                continue

    now = int(time.time())
    _execute("INSERT OR IGNORE INTO settings(key, value, updated_at) VALUES('season', 'wait', ?)", (now,))
    _execute("INSERT OR IGNORE INTO settings(key, value, updated_at) VALUES('season_number', '1', ?)", (now,))
    _execute("INSERT OR IGNORE INTO settings(key, value, updated_at) VALUES('schema_version', '3', ?)", (now,))
    db.commit()


def kget(key: str, default: Any = None) -> Any:
    row = _execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row["value"] if row else default


def kset(key: str, value: Any) -> None:
    _execute(
        "INSERT INTO settings(key, value, updated_at) VALUES(?, ?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
        (str(key), str(value), int(time.time())),
    )
    _commit_if_needed()


def pget(uid: int) -> dict[str, Any] | None:
    row = _execute("SELECT data FROM players WHERE uid=?", (int(uid),)).fetchone()
    if not row:
        return None
    try:
        value = json.loads(row["data"])
        return value if isinstance(value, dict) else None
    except (ValueError, TypeError):
        return None


def pset(uid: int, data: dict[str, Any]) -> None:
    now = int(time.time())
    code = str(data.get("c") or "").strip().upper() or None
    payload = json.dumps(data, ensure_ascii=False)
    _execute(
        "INSERT INTO players(uid, country_code, data, created_at, updated_at) VALUES(?, ?, ?, ?, ?) "
        "ON CONFLICT(uid) DO UPDATE SET country_code=excluded.country_code, data=excluded.data, updated_at=excluded.updated_at",
        (int(uid), code, payload, int(data.get("created_at") or now), now),
    )
    _commit_if_needed()


def sync_country_catalog(countries: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Persist the authoritative country catalog atomically and return its records."""
    allowed = {"fascism", "communism", "monarchy", "democracy"}
    now = int(time.time())
    normalized_countries = []
    seen_codes = set()

    # Validate the complete batch before issuing any writes. This prevents a late
    # invalid entry (or differently-cased duplicate code) from leaving earlier
    # country updates pending on the shared connection.
    for raw_code, raw_country in countries.items():
        code = str(raw_code or "").strip().upper()
        if not code or not isinstance(raw_country, dict):
            continue
        if code in seen_codes:
            raise ValueError(f"Duplicate country code after normalization: {code}")
        government_type = str(raw_country.get("government_type") or "").strip().lower()
        if government_type not in allowed:
            raise ValueError(f"Invalid government_type for {code}: {government_type!r}")
        country = dict(raw_country)
        country["government_type"] = government_type
        normalized_countries.append((code, country))
        seen_codes.add(code)

    country_codes = [code for code, _ in normalized_countries]
    transaction = db.transaction() if USE_POSTGRES else db
    with transaction:
        for code, country in normalized_countries:
            _execute(
                "INSERT INTO country_catalog(country_code, government_type, data, updated_at) VALUES(?, ?, ?, ?) "
                "ON CONFLICT(country_code) DO UPDATE SET government_type=excluded.government_type, "
                "data=excluded.data, updated_at=excluded.updated_at",
                (code, country["government_type"], json.dumps(country, ensure_ascii=False), now),
            )

    stored = {}
    for row in _execute("SELECT country_code, data FROM country_catalog ORDER BY country_code").fetchall():
        code = str(row["country_code"])
        if code not in country_codes:
            continue
        try:
            country = json.loads(row["data"])
        except (ValueError, TypeError):
            continue
        if isinstance(country, dict):
            stored[code] = country
    if len(stored) != len(country_codes):
        raise RuntimeError(f"Country catalog sync mismatch: expected {len(country_codes)}, got {len(stored)}")
    print(f"[database] Country catalog synced; {len(stored)} countries across 4 government tags")
    return stored

def load_country_politics() -> dict[str, dict[str, Any]]:
    """Load persistent country-level political changes without touching player records."""
    result: dict[str, dict[str, Any]] = {}
    for row in _execute("SELECT country_code, data FROM country_politics").fetchall():
        try:
            payload = json.loads(row["data"])
        except (ValueError, TypeError, json.JSONDecodeError):
            continue
        if isinstance(payload, dict):
            result[str(row["country_code"]).strip().upper()] = payload
    return result


def save_country_politics(code: str, data: dict[str, Any]) -> None:
    """Persist a country's political state; the country code is the unique key."""
    normalized = str(code or "").strip().upper()
    if not normalized or not isinstance(data, dict):
        raise ValueError("A valid country code and political state are required.")
    _execute(
        "INSERT INTO country_politics(country_code, data, updated_at) VALUES(?, ?, ?) "
        "ON CONFLICT(country_code) DO UPDATE SET data=excluded.data, updated_at=excluded.updated_at",
        (normalized, json.dumps(data, ensure_ascii=False), int(time.time())),
    )
    _commit_if_needed()


def pdel(uid: int) -> None:
    _execute("DELETE FROM players WHERE uid=?", (int(uid),))
    _commit_if_needed()


def all_players() -> list[tuple[int, dict[str, Any]]]:
    result: list[tuple[int, dict[str, Any]]] = []
    for row in _execute("SELECT uid, data FROM players ORDER BY uid").fetchall():
        try:
            data = json.loads(row["data"])
            if isinstance(data, dict) and str(data.get("c") or "").strip():
                result.append((int(row["uid"]), data))
        except (ValueError, TypeError):
            continue
    return result


def find_player_by_country(code: str) -> tuple[int | None, dict[str, Any] | None]:
    normalized = str(code or "").strip().upper()
    if not normalized:
        return None, None
    row = _execute("SELECT uid, data FROM players WHERE country_code=?", (normalized,)).fetchone()
    if not row:
        return None, None
    try:
        value = json.loads(row["data"])
        if isinstance(value, dict) and value.get("alive", True) is False:
            return None, None
        return int(row["uid"]), value if isinstance(value, dict) else None
    except (ValueError, TypeError):
        return None, None


def find_uid_by_username(username: str) -> int | None:
    """Find a Telegram user id by their saved @username (any profile, with or without a country)."""
    wanted = str(username or "").strip().lstrip("@").lower()
    if not wanted:
        return None
    for row in _execute("SELECT uid, data FROM players").fetchall():
        try:
            data = json.loads(row["data"])
        except (ValueError, TypeError):
            continue
        if isinstance(data, dict) and str(data.get("username") or "").strip().lstrip("@").lower() == wanted:
            return int(row["uid"])
    return None


def reset_season(actor_id: int | None = None) -> tuple[int, int]:
    """Return (new season number, released country count). Profiles are retained."""
    now = int(time.time())
    current = int(kget("season_number", "1") or "1")
    new_number = current + 1
    released = 0
    # psycopg connection context managers close the connection on exit.
    # Use transaction() for PostgreSQL so the shared connection remains usable
    # by subsequent bot commands and HTTP requests. SQLite keeps its normal context.
    transaction = db.transaction() if USE_POSTGRES else db
    with transaction:
        rows = _execute("SELECT uid, data FROM players").fetchall()
        for row in rows:
            try:
                data = json.loads(row["data"])
                if not isinstance(data, dict):
                    continue
                if data.get("c"):
                    released += 1
                data["c"] = ""
                data["alive"] = True
                data.pop("last_country", None)
                data.pop("research", None)
                _execute(
                    "UPDATE players SET country_code=NULL, data=?, updated_at=? WHERE uid=?",
                    (json.dumps(data, ensure_ascii=False), now, int(row["uid"])),
                )
            except (ValueError, TypeError):
                continue
        _execute(
            "INSERT INTO settings(key, value, updated_at) VALUES('season', 'wait', ?) "
            "ON CONFLICT(key) DO UPDATE SET value='wait', updated_at=excluded.updated_at",
            (now,),
        )
        _execute(
            "INSERT INTO settings(key, value, updated_at) VALUES('season_number', ?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
            (str(new_number), now),
        )
        _execute(
            "INSERT INTO season_history(season_number, action, actor_id, details, created_at) VALUES(?, 'reset', ?, ?, ?)",
            (new_number, actor_id, json.dumps({"released_countries": released}, ensure_ascii=False), now),
        )
        _execute(
            "INSERT INTO audit_log(actor_id, action, target, details, created_at) VALUES(?, 'season_reset', ?, ?, ?)",
            (actor_id, str(new_number), json.dumps({"released_countries": released}, ensure_ascii=False), now),
        )
    return new_number, released


init_db()
