"""Reconcile synthetic snapshots and replay into an in-memory SQLite copy."""
import argparse
from contextlib import closing
import json
import sqlite3


# Immutable events: operation ID, course ID and progress points.
ACKED = [("p1", "c1", 10), ("p2", "c1", 20), ("p3", "c2", 5)]
RECOVERED = {
    "clean": ACKED,
    "gap": [ACKED[0], ACKED[2]],
    "equal-count": [ACKED[0], ("p9", "c1", 20), ACKED[2]],
    "conflict": [ACKED[0], ("p2", "c1", 99), ACKED[2]],
    "duplicate": ACKED + [ACKED[0]],
}


def audit(expected, recovered):
    def index(rows):
        indexed, duplicates = {}, set()
        for op, *values in rows:
            if op in indexed:
                duplicates.add(op)
            indexed[op] = values
        return indexed, duplicates

    source, dup_src = index(expected)
    target, dup_dst = index(recovered)
    return {
        "missing": sorted(source.keys() - target.keys()),
        "extra": sorted(target.keys() - source.keys()),
        "conflict": sorted(op for op in source.keys() & target.keys()
                           if source[op] != target[op]),
        "duplicate": sorted(dup_src | dup_dst),
    }


def apply_once(db, row):
    # A single local transaction commits both the ID and its business effect.
    with db:
        db.execute("INSERT INTO event VALUES (?, ?, ?) "
                   "ON CONFLICT(op) DO NOTHING", row)
        stored = db.execute("SELECT * FROM event WHERE op = ?",
                            (row[0],)).fetchone()
        if stored != row:
            raise ValueError("ID already exists with different content")


def exercise(scenario, replay):
    restored = RECOVERED[scenario]
    before = audit(ACKED, restored)
    after = before
    totals = None
    applied = []
    if replay and not any(before[k] for k in ("extra", "conflict", "duplicate")):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE event (op TEXT PRIMARY KEY NOT NULL,"
                       " course TEXT NOT NULL, points INTEGER NOT NULL)")
            for row in restored:
                apply_once(db, row)
            # Repeat the same authorized synthetic set; count net new rows.
            for _ in range(2):
                start = db.total_changes
                for row in ACKED:
                    apply_once(db, row)
                applied.append(db.total_changes - start)
            after = audit(ACKED, db.execute("SELECT * FROM event"))
            totals = dict(db.execute("SELECT course, SUM(points) FROM event "
                                     "GROUP BY course"))
    return {"before": before, "after": after, "applied": applied,
            "totals": totals, "decision": "HOLD" if any(after.values())
            else "PASS_DATA_ONLY"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=RECOVERED)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    result = exercise(args.scenario, args.replay)
    print(json.dumps(result, indent=2))
    raise SystemExit(2 if result["decision"] == "HOLD" else 0)
