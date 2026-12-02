import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from main import schedule

from datetime import date

def row(tape, pool, last_used, uses, status="active"):
    return {"tape_id": tape, "pool": pool, "last_used": last_used,
            "uses": str(uses), "status": status}

class TestBackupTapeRotationScheduler(unittest.TestCase):
    def test_daily_tape_due_next_day(self):
        r, _, _ = schedule([row("T1", "daily", "2026-11-10", 5)],
                           date(2026, 11, 11))
        self.assertEqual(r[0]["verdict"], "DUE")

    def test_daily_tape_ok_before_next_rotation(self):
        r, _, _ = schedule([row("T1", "daily", "2026-11-10", 5)],
                           date(2026, 11, 10))
        self.assertEqual(r[0]["verdict"], "OK")

    def test_weekly_interval_is_7_days(self):
        r, _, _ = schedule([row("T1", "weekly", "2026-11-01", 5)],
                           date(2026, 11, 8))
        self.assertEqual(r[0]["verdict"], "DUE")

    def test_monthly_interval_is_30_days(self):
        r, _, _ = schedule([row("T1", "monthly", "2026-10-01", 5)],
                           date(2026, 10, 30))
        self.assertEqual(r[0]["verdict"], "OK")

    def test_100_uses_means_retire(self):
        r, _, _ = schedule([row("T1", "daily", "2026-11-10", 100)],
                           date(2026, 11, 10))
        self.assertEqual(r[0]["verdict"], "RETIRE")

    def test_retired_status_means_retire(self):
        r, _, _ = schedule([row("T1", "daily", "2026-11-10", 5, "retired")],
                           date(2026, 11, 10))
        self.assertEqual(r[0]["verdict"], "RETIRE")

    def test_default_as_of_is_latest_last_used(self):
        _, _, as_of = schedule([row("T1", "daily", "2026-11-10", 5),
                                row("T2", "daily", "2026-11-16", 5)])
        self.assertEqual(as_of, date(2026, 11, 16))

    def test_invalid_row_is_skipped(self):
        r, skipped, _ = schedule([row("T1", "daily", "2026-11-10", 5),
                                  {"tape_id": "T2", "pool": "yearly",
                                   "last_used": "2026-11-10", "uses": "5",
                                   "status": "active"}],
                                 date(2026, 11, 11))
        self.assertEqual((len(r), skipped), (1, 1))

    def test_empty_input(self):
        r, skipped, _ = schedule([], date(2026, 11, 17))
        self.assertEqual((r, skipped), ([], 0))

if __name__ == "__main__":
    unittest.main()
