"""Readiness gate intent tests (DESIGN section 8; brief section 6).

Run: python -I -m unittest discover -s tests
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import book  # noqa: E402

QS = ("1", "2", "3", "4")


def load(name):
    return json.loads((ROOT / "build" / name).read_text(encoding="utf-8"))


class IntentTests(unittest.TestCase):
    def setUp(self):
        self.a = load("accruals.json")
        self.cells = [(r, q, r["cells"][q]) for r in self.a["rows"] for q in QS]

    def test_every_driver_class_is_reported_on_at_least_one_cell(self):
        seen = {c["driver"] for _, _, c in self.cells}
        for d in book.DRIVERS:
            self.assertIn(d, seen, f"driver class {d} never attributed")

    def test_every_policy_has_at_least_one_no_gap_cell(self):
        for p in book.POLICIES:
            n = sum(1 for r, _, c in self.cells if r["policy"] == p and c["driver"] == "no_gap")
            self.assertGreater(n, 0, f"{p} has no No gap cell")

    def test_gaps_occur_in_both_directions(self):
        dirs = {c["direction"] for _, _, c in self.cells if c["driver"] != "no_gap"}
        self.assertEqual(dirs, {"over", "under"})

    def test_no_gap_means_inside_the_owner_band_and_nothing_else_is(self):
        # R3: |gap| <= max(2% of earned, $50)
        for r, q, c in self.cells:
            inside = abs(c["gap_cents"]) * 50 <= abs(c["earned_cents"]) or abs(c["gap_cents"]) <= 5000
            if not r["control"]:
                self.assertEqual(c["driver"] == "no_gap", inside, f"{r['member_id']} Q{q}")
            else:
                self.assertTrue(inside, f"control {r['member_id']} Q{q} outside the band")


class DrawFollowsDesign(unittest.TestCase):
    def setUp(self):
        self.b = load("booking.json")

    def test_seed_is_derived_from_the_frozen_string(self):
        self.assertEqual(self.b["seed"], 954396015)
        self.assertEqual(self.b["seed_string"], "galewick-climate-systems/program-year-2025/accrual-booking")

    def test_five_distributors_per_policy_and_one_control_each(self):
        for p in book.POLICIES:
            members = [d for d, v in self.b["policy"].items() if v == p]
            self.assertEqual(len(members), 5, p)
            self.assertIn(self.b["control"][p], members)

    def test_budget_rates_are_inside_the_frozen_range(self):
        self.assertEqual(sorted(self.b["budget_bp"]),
                         sorted(d for d, v in self.b["policy"].items() if v == "P2"))
        for bp in self.b["budget_bp"].values():
            self.assertIn(bp, range(150, 351, 25))

    def test_control_rows_book_earned_rounded_to_100_dollars(self):
        a = load("accruals.json")
        ctrl = set(self.b["control"].values())
        for r in a["rows"]:
            self.assertEqual(r["control"], r["member_id"] in ctrl)
            if r["control"]:
                for q in QS:
                    c = r["cells"][q]
                    self.assertEqual(c["booked_cents"] % 10000, 0)
                    self.assertLessEqual(abs(c["gap_cents"]), 5000)


class Reproducible(unittest.TestCase):
    def test_a_fresh_run_from_the_seed_reproduces_both_artifacts_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            shutil.copytree(ROOT / "scripts", t / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(ROOT / "vendor", t / "vendor", ignore=shutil.ignore_patterns("__pycache__"))
            (t / "build").mkdir()
            subprocess.run([sys.executable, "-I", str(t / "scripts" / "earned.py")], check=True,
                           capture_output=True)
            subprocess.run([sys.executable, "-I", str(t / "scripts" / "book.py")], check=True,
                           capture_output=True)
            for name in ("earned.json", "booking.json", "accruals.json"):
                self.assertEqual((t / "build" / name).read_text(encoding="utf-8"),
                                 (ROOT / "build" / name).read_text(encoding="utf-8"), name)


class BreakdownsSum(unittest.TestCase):
    def setUp(self):
        self.a = load("accruals.json")

    def test_program_and_portfolio_totals_are_sums_of_rows(self):
        keys = ("booked_cents", "earned_cents", "gap_cents")
        for p, tot in self.a["programs"].items():
            rows = [r for r in self.a["rows"] if r["program"] == p]
            for q in QS:
                for k in keys:
                    self.assertEqual(tot[q][k], sum(r["cells"][q][k] for r in rows), (p, q, k))
                    self.assertEqual(tot[q]["to_date_" + k], sum(r["to_date"][q][k] for r in rows))
        for q in QS:
            for k in keys:
                self.assertEqual(self.a["portfolio"][q][k], sum(t[q][k] for t in self.a["programs"].values()))

    def test_earned_matches_the_engine_artifact(self):
        e = load("earned.json")
        for q in QS:
            self.assertEqual(self.a["portfolio"][q]["to_date_earned_cents"], e["portfolio_to_date_cents"][q])

    def test_year_end_adjustment_reverses_the_q4_balance_sheet_gap(self):
        self.assertEqual(self.a["year_end_adjustment_cents"], -self.a["portfolio"]["4"]["to_date_gap_cents"])


class Golden(unittest.TestCase):
    """Hand-computed from rulebook v1.1 Table B2."""

    def test_p3_tier_2_gap_is_the_threshold_times_the_rate(self):
        # Retroactive 1.75% on all volume vs. 1.75% only above $50,700: the difference is
        # $50,700 x 1.75% = $887.25, whatever the volume inside Tier 2.
        self.assertEqual(book.gu.correct_rebate(10_000_000, 2)
                         - book.gu.rebate_cents(10_000_000, 2, "incremental"), 88_725)

    def test_tolerance_edges(self):
        self.assertTrue(book.no_gap(5000, 0))          # $50 floor
        self.assertFalse(book.no_gap(5001, 0))
        self.assertTrue(book.no_gap(20_000, 1_000_000))   # exactly 2% of $10,000
        self.assertFalse(book.no_gap(20_001, 1_000_000))


if __name__ == "__main__":
    unittest.main()
