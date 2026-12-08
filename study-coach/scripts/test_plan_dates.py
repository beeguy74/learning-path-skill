"""Tests for plan_dates.py. Run from this folder: python3 -m unittest test_plan_dates -v"""
import sys
import unittest
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from plan_dates import (  # noqa: E402
    check_plan,
    cron_tz,
    cron_utc,
    dst_changes,
    heading,
    parse_weekdays,
    session_dates,
)


class PlanDatesTest(unittest.TestCase):
    def test_cloud1_dates(self):
        ds = session_dates(date(2026,11,24), parse_weekdays("mon-sat"), set(), 12, None)
        self.assertEqual(heading(1, ds[0]), "### Day 1 — Tue 2026-11-24")
        self.assertEqual(heading(6, ds[5]), "### Day 6 — Mon 2026-11-30")
        self.assertEqual(heading(12, ds[11]), "### Day 12 — Mon 2026-12-07")

    def test_skip_and_end(self):
        ds = session_dates(date(2026,11,24), parse_weekdays("mon-sat"), {date(2026,11,26)}, None, date(2026,11,28))
        self.assertEqual(ds, [date(2026,11,24), date(2026,11,25), date(2026,11,27), date(2026,11,28)])

    def test_start_on_day_off_and_skip_on_sunday(self):
        ds = session_dates(date(2026,11,29), parse_weekdays("mon-fri"), {date(2026,12,6)}, 6, None)
        self.assertEqual(ds, [date(2026,11,30), date(2026,12,1), date(2026,12,2),
                              date(2026,12,3), date(2026,12,4), date(2026,12,7)])

    def test_weekday_specs(self):
        self.assertEqual(parse_weekdays("mon-wed,fri"), {0,1,2,4})
        self.assertEqual(parse_weekdays("sat-mon"), {5,6,0})
        with self.assertRaises(ValueError): parse_weekdays("funday")

    def test_check_plan_valid_and_first_day(self):
        lines = [heading(7+i, d) for i, d in enumerate(session_dates(date(2026,12,1), {0,1,2,3,4,5}, set(), 3, None))]
        self.assertEqual(check_plan("\n\n".join(lines)), [])
        self.assertTrue(lines[0].startswith("### Day 7 — Tue"))

    def test_check_plan_errors(self):
        bad = "\n".join(["### Day 1 — Tue 2026-11-24", "### Day 3 — Wed 2026-11-25", "### Day 3 — Thu 2026-11-26",
                         "### Day 4 - Fri 2026-11-27", "### Day 5 — Thu 2026-11-26", "### Day 6 — Mon 2026-11-28"])
        errs = check_plan(bad)
        for word in ["gap", "duplicate", "em dash", "weekday", "not after"]:
            self.assertTrue(any(word in e for e in errs), word)

    def test_check_plan_level_en_dash_empty(self):
        self.assertTrue(any("level" in e for e in check_plan("### Day 1 — Tue 2026-11-24\n## Day 2 — Wed 2026-11-25")))
        self.assertTrue(any("em dash" in e for e in check_plan("### Day 1 – Tue 2026-11-24")))
        self.assertTrue(any("no session" in e for e in check_plan("# Plan\n\nnothing here")))
        self.assertTrue(any("malformed" in e for e in check_plan("### Day 1 — Tue 2026-11-24 (skipped)")))
        self.assertEqual(check_plan("\ufeff### Day 1 — Tue 2026-11-24"), [])
        self.assertTrue(any("indent" in e for e in check_plan("  ### Day 1 — Tue 2026-11-24")))
        self.assertTrue(any("placeholder" in e for e in check_plan("### Day 1 — Tue 2026-11-24\n### Day N — Dow YYYY-MM-DD")))
        self.assertTrue(any("placeholder" in e for e in check_plan("### Day 1 — Tue 2026-11-24\n### {{SESSION_HEADING}}")))

    def test_cron_tz_form(self):
        self.assertEqual(cron_tz("Europe/Paris", "08:40", parse_weekdays("mon-sat")), "CRON_TZ=Europe/Paris 40 8 * * 1-6")

    def test_cron_paris_winter_and_dst(self):
        wd = parse_weekdays("mon-sat")
        self.assertEqual(cron_utc("Europe/Paris", "08:40", wd, date(2026,11,24)), "40 7 * * 1-6")
        self.assertEqual(dst_changes("Europe/Paris", "08:40", wd, date(2027,3,20), date(2027,4,5)),
                         [(date(2027,3,28), "40 6 * * 1-6")])

    def test_cron_crosses_midnight_back(self):
        self.assertEqual(cron_utc("Asia/Tokyo", "08:00", parse_weekdays("mon-fri"), date(2026,12,7)), "0 23 * * 0-4")

    def test_cron_crosses_midnight_forward(self):
        self.assertEqual(cron_utc("America/Los_Angeles", "18:00", parse_weekdays("mon-sat"), date(2026,12,7)), "0 2 * * 0,2-6")

    def test_cron_weekday_list_format(self):
        self.assertEqual(cron_utc("UTC", "09:00", parse_weekdays("mon,wed,fri"), date(2026,12,7)), "0 9 * * 1,3,5")

    def test_comment_runs_at_most_two_lines(self):
        for name in ["plan_dates.py", "test_plan_dates.py", "test_skill_files.py"]:
            path = HERE / name
            if not path.exists() and name == "test_skill_files.py":
                continue
            lines = path.read_text().splitlines()
            if lines and lines[0].startswith("#!"):
                lines = lines[1:]
            run = 0
            for line in lines:
                run = run + 1 if line.strip().startswith("#") else 0
                self.assertLessEqual(run, 2, name)


if __name__ == "__main__":
    unittest.main()
