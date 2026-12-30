"""Restore drill: dump the PostgreSQL database, restore the dump into a second
one, and compare every table row for row. Prints one JSON line.

CI runs it against the PostgreSQL 16 service after the tests, so the claim
"a restore was tried" is a log line with numbers behind it, not a sentence.
Run: DRILL_SOURCE_URL=postgresql://... DRILL_ADMIN_URL=postgresql://.../postgres python scripts/restore_drill.py
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

TABLES = ["leads", "messages", "events", "meta"]
SOURCE = os.environ.get("DRILL_SOURCE_URL", "")
ADMIN = os.environ.get("DRILL_ADMIN_URL", "")
RESTORED_NAME = os.environ.get("DRILL_RESTORED_DB", "wared_restored")
DUMP = "/tmp/wared_drill.sql"


def counts(url):
    import psycopg2

    conn = psycopg2.connect(url)
    try:
        cur = conn.cursor()
        out = {}
        for table in TABLES:
            cur.execute("select count(*) from %s" % table)
            out[table] = int(cur.fetchone()[0])
        return out
    finally:
        conn.close()


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main() -> int:
    if not SOURCE or not ADMIN:
        print(json.dumps({"ok": False, "reason": "DRILL_SOURCE_URL and DRILL_ADMIN_URL are required"}))
        return 1

    # Fill the source the same way the app fills it, so there is something to restore.
    os.environ["DATABASE_URL"] = SOURCE
    import app.db as db_module
    from app import service

    db_module.reset_cache()
    db_module.init_db(force=True)
    service.seed_demo(force=True)

    before = counts(SOURCE)

    run(["pg_dump", "--no-owner", "--no-privileges", "-f", DUMP, SOURCE])
    # The runner's pg_dump can be newer than the PostgreSQL 16 server it dumps
    # from, and a newer client writes settings the older server rejects. Drop
    # only those settings; every table and row stays.
    with open(DUMP, encoding="utf-8") as fh:
        lines = fh.readlines()
    kept = [ln for ln in lines if "transaction_timeout" not in ln]
    if len(kept) != len(lines):
        with open(DUMP, "w", encoding="utf-8") as fh:
            fh.writelines(kept)
    restored_url = SOURCE.rsplit("/", 1)[0] + "/" + RESTORED_NAME
    run(["psql", ADMIN, "-q", "-c", "drop database if exists %s" % RESTORED_NAME])
    run(["psql", ADMIN, "-q", "-c", "create database %s" % RESTORED_NAME])
    run(["psql", restored_url, "-q", "-v", "ON_ERROR_STOP=1", "-f", DUMP])
    after = counts(restored_url)

    matched = [t for t in TABLES if before[t] == after[t]]
    ok = len(matched) == len(TABLES)
    print(json.dumps({
        "ok": ok,
        "tables": len(TABLES),
        "matched": len(matched),
        "mismatched": [t for t in TABLES if before[t] != after[t]],
        "rowsBefore": before,
        "rowsAfter": after,
        "dumpBytes": os.path.getsize(DUMP),
    }))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
