# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
"""One synchronous atomic check-and-consume. No token, key or receipt is stored."""
import json
import re
import sqlite3
import sys

APP_ID = 0x47365231
TABLES = {
    "used": "CREATE TABLE used (key TEXT PRIMARY KEY, expires INTEGER NOT NULL) WITHOUT ROWID",
    "clock": "CREATE TABLE clock (id INTEGER PRIMARY KEY CHECK(id=1), now INTEGER NOT NULL)",
}


def consume(path, value):
    key, expiry, now, capacity = (value.get(k) for k in ("key", "expiresAt", "now", "maxEntries"))
    if (not isinstance(key, str) or not re.fullmatch("sha256:[a-f0-9]{64}", key)
        or any(type(v) is not int or not 0 <= v <= 9007199254740991 for v in (expiry, now, capacity))
        or not capacity or expiry <= now):
        return dict(accepted=False, code="INVALID_CLOCK", reason="Invalid replay key, clock, expiry or capacity")
    con = sqlite3.connect(path, timeout=5, isolation_level=None)
    try:
        con.execute("PRAGMA synchronous=FULL")
        con.execute("BEGIN IMMEDIATE")
        app = con.execute("PRAGMA application_id").fetchone()[0]
        version = con.execute("PRAGMA user_version").fetchone()[0]
        tables = dict(con.execute("SELECT name, sql FROM sqlite_master WHERE type='table'"))
        if app == 0 and version == 0 and not tables:
            for sql in TABLES.values():
                con.execute(sql)
            con.execute(f"PRAGMA application_id={APP_ID}")
            con.execute("PRAGMA user_version=1")
        elif app != APP_ID or version != 1 or tables != TABLES:
            raise ValueError("Unsupported replay database")
        if con.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise ValueError("Replay database integrity failure")
        previous = con.execute("SELECT now FROM clock WHERE id=1").fetchone()
        if previous and now < previous[0]:
            return dict(accepted=False, code="CLOCK_ROLLBACK", reason="Replay store clock moved backwards")
        if con.execute("SELECT 1 FROM used WHERE key=?", (key,)).fetchone():
            return dict(accepted=False, code="ALREADY_CONSUMED", reason="Request/domain/nonce already consumed in persistent store")
        # Never prune or evict: deleting state would permit replay after a clock reset.
        if con.execute("SELECT count(*) FROM used").fetchone()[0] >= capacity:
            return dict(accepted=False, code="CAPACITY", reason="Persistent replay store full; fail closed")
        con.execute("INSERT INTO used VALUES (?,?)", (key, expiry))
        con.execute("INSERT INTO clock VALUES (1,?) ON CONFLICT(id) DO UPDATE SET now=excluded.now", (now,))
        con.execute("COMMIT")
        return dict(accepted=True, code="CONSUMED", reason="First use committed to persistent replay store")
    finally:
        if con.in_transaction:
            con.execute("ROLLBACK")
        con.close()


if __name__ == "__main__":
    try:
        result = consume(sys.argv[1], json.load(sys.stdin))
    except Exception:
        result = dict(accepted=False, code="STORAGE_ERROR", reason="Persistent replay storage unavailable; fail closed")
    print(json.dumps(result))
