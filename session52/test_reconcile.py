import sqlite3
import unittest

from reconcile import ACKED, apply_once, exercise


class RecoveryTests(unittest.TestCase):
    def test_equal_counts_hide_missing_and_extra(self):
        result = exercise("equal-count", True)
        self.assertEqual(result["before"]["missing"], ["p2"])
        self.assertEqual(result["before"]["extra"], ["p9"])
        self.assertEqual(result["applied"], [])
        self.assertEqual(result["decision"], "HOLD")

    def test_gap_replayed_twice(self):
        self.assertEqual(exercise("gap", False)["decision"], "HOLD")
        result = exercise("gap", True)
        self.assertEqual(result["applied"], [1, 0])
        self.assertEqual(result["totals"], {"c1": 30, "c2": 5})
        self.assertEqual(result["decision"], "PASS_DATA_ONLY")

    def test_clean_conflict_and_duplicate(self):
        self.assertEqual(exercise("clean", False)["decision"], "PASS_DATA_ONLY")
        for scenario in ("conflict", "duplicate"):
            with self.subTest(scenario=scenario):
                result = exercise(scenario, True)
                self.assertEqual(result["applied"], [])
                self.assertEqual(result["decision"], "HOLD")

    def test_same_id_with_different_content_never_overwrites(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE event (op TEXT PRIMARY KEY, course TEXT,"
                   " points INTEGER)")
        apply_once(db, ACKED[0])
        with self.assertRaises(ValueError):
            apply_once(db, ("p1", "c1", 99))
        self.assertEqual(db.execute("SELECT * FROM event").fetchone(), ACKED[0])
