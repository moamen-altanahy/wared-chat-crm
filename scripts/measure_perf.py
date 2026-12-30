"""Measure the read endpoints and print the numbers as one JSON line.

Runs against the same SQLite database the tests use, in process, so the number
says what the code costs without a network in the way. CI runs it after the
tests; the line lands in the job log next to the coverage report.
Run: python scripts/measure_perf.py
"""
import json
import os
import statistics
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

os.environ.pop("DATABASE_URL", None)
os.environ["SQLITE_PATH"] = os.path.join(tempfile.gettempdir(), "wared_perf.db")

import app.db as db_module  # noqa: E402
from app import service  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

READS = ["/api/leads", "/api/stats", "/api/status", "/api/export.csv"]
ROUNDS = 60


def p95(values):
    ordered = sorted(values)
    idx = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
    return round(ordered[idx], 2)


def main() -> int:
    db_module.reset_cache()
    db_module.init_db(force=True)
    service.seed_demo(force=True)
    client = TestClient(app)

    result = {}
    for path in READS:
        for _ in range(5):  # warm up, so the first request is not the measurement
            client.get(path)
        times = []
        for _ in range(ROUNDS):
            started = time.perf_counter()
            res = client.get(path)
            times.append((time.perf_counter() - started) * 1000)
            if res.status_code != 200:
                print(json.dumps({"ok": False, "path": path, "status": res.status_code}))
                return 1
        result[path] = {
            "p50Ms": round(statistics.median(times), 2),
            "p95Ms": p95(times),
            "maxMs": round(max(times), 2),
        }

    slowest = max(result.values(), key=lambda r: r["p95Ms"])
    print(json.dumps({
        "ok": True,
        "rounds": ROUNDS,
        "engine": "sqlite",
        "endpoints": result,
        "worstP95Ms": slowest["p95Ms"],
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
