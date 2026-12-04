"""Readiness tests for the vendored engine and the as-of extension (PLAN steps 2-3).

Run: python -I -m unittest discover -s tests
"""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "vendor" / "payout-math"
sys.path.insert(0, str(ROOT / "scripts"))
import earned  # noqa: E402

gu, pm = earned.gu, earned.pm


def published():
    return json.loads((VENDOR / "build" / "results.json").read_text(encoding="utf-8"))


def committed_earned():
    return json.loads((ROOT / "build" / "earned.json").read_text(encoding="utf-8"))


def in_process_claims():
    """Claims Payout Math skips under C0: pending, received within PROCESSING days of AS_OF."""
    return [r for r in pm.read("claims.csv")
            if r["status"] == "pending"
            and (gu.AS_OF - date.fromisoformat(r["received_date"])).days <= gu.PROCESSING]


class Vendored(unittest.TestCase):
    def test_every_vendored_file_matches_its_manifest_hash(self):
        m = json.loads((VENDOR / "MANIFEST.json").read_text(encoding="utf-8"))
        on_disk = {p.relative_to(VENDOR).as_posix() for p in VENDOR.rglob("*")
                   if p.is_file() and p.name != "MANIFEST.json" and "__pycache__" not in p.parts}
        self.assertEqual(on_disk, set(m["sha256"]), "vendored file set differs from MANIFEST")
        for rel, want in m["sha256"].items():
            got = hashlib.sha256((VENDOR / rel).read_bytes()).hexdigest()
            self.assertEqual(got, want, f"{rel} drifted from source commit {m['source_commit']}")

    def test_planted_truth_is_not_vendored(self):
        self.assertFalse((VENDOR / "data" / "planted.csv").exists())

    def test_vendored_validator_reproduces_payout_math_results_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "pm"
            shutil.copytree(VENDOR, copy, ignore=shutil.ignore_patterns("__pycache__"))
            subprocess.run([sys.executable, "-I", str(copy / "scripts" / "validate.py")],
                           check=True, capture_output=True)
            self.assertEqual((copy / "build" / "results.json").read_bytes(),
                             (VENDOR / "build" / "results.json").read_bytes())


class EngineIdentity(unittest.TestCase):
    """DECISIONS D4: earned against earned, to the cent, reconciled to Payout Math's verdict."""

    @classmethod
    def setUpClass(cls):
        cls.e = earned.build()
        cls.pub = published()
        cls.delta = {f["record_id"]: f["delta_cents"] for f in cls.pub["flagged"]}
        cls.in_process = {r["claim_id"] for r in in_process_claims()}
        cls.in_process_earned = sum(e for cid, (_, e) in earned.claim_earned().items()
                                    if cid in cls.in_process)

    def test_each_distributor_q4_to_date_equals_payout_math_earned(self):
        rows = {r["member_id"]: r for r in self.e["rows"]}
        want = {}
        for s in pm.read("rebate_statements.csv"):
            rid = f"{s['distributor_id']}-Q{s['quarter']}"
            want[s["distributor_id"]] = (want.get(s["distributor_id"], 0)
                                         + int(s["total_paid_cents"]) - self.delta.get(rid, 0))
        self.assertEqual(len(want), 20)
        for did, cents in want.items():
            self.assertEqual(rows[did]["to_date_cents"][4], cents, did)

    def test_install_bonus_q4_to_date_equals_payout_math_earned_plus_in_process(self):
        pm_earned = sum(int(r["paid_cents"]) - self.delta.get(r["claim_id"], 0)
                        for r in pm.read("claims.csv") if r["claim_id"] not in self.in_process)
        row = next(r for r in self.e["rows"] if r["member_id"] == earned.PROGRAM_A)
        self.assertEqual(row["to_date_cents"][4], pm_earned + self.in_process_earned)

    def test_portfolio_reconciles_to_paid_minus_over_plus_under_plus_in_process(self):
        v = self.pub["verdict"]
        self.assertEqual(len(self.in_process), self.pub["universe"]["in_process_claims"])
        self.assertEqual(self.e["portfolio_to_date_cents"][4],
                         v["approved_cents"] - v["over_cents"] + v["under_cents"] + self.in_process_earned)

    def test_build_reproduces_the_committed_artifact_byte_for_byte(self):
        fresh = json.dumps(json.loads(json.dumps(self.e)), sort_keys=True, separators=(",", ":")) + "\n"
        self.assertEqual(fresh, (ROOT / "build" / "earned.json").read_text(encoding="utf-8"))


class BreakdownsSum(unittest.TestCase):
    """DECISIONS D10: rows sum to programs, programs sum to the portfolio, to-date is cumulative."""

    def setUp(self):
        self.e = committed_earned()

    def test_program_subtotals_are_sums_of_their_rows(self):
        for p, tot in self.e["programs"].items():
            members = [r for r in self.e["rows"] if r["program"] == p]
            self.assertEqual(len(members), tot["rows"])
            for q in ("1", "2", "3", "4"):
                self.assertEqual(sum(r["to_date_cents"][q] for r in members), tot["to_date_cents"][q])
                self.assertEqual(sum(r["in_quarter_cents"][q] for r in members), tot["in_quarter_cents"][q])

    def test_two_programs_and_twenty_one_rows(self):
        self.assertEqual(sorted(self.e["programs"]), [earned.PROGRAM_A, earned.PROGRAM_B])
        self.assertEqual(self.e["programs"][earned.PROGRAM_A]["rows"], 1)
        self.assertEqual(self.e["programs"][earned.PROGRAM_B]["rows"], 20)

    def test_portfolio_is_sum_of_programs(self):
        for q in ("1", "2", "3", "4"):
            self.assertEqual(sum(p["to_date_cents"][q] for p in self.e["programs"].values()),
                             self.e["portfolio_to_date_cents"][q])

    def test_to_date_is_running_sum_of_in_quarter(self):
        for r in self.e["rows"]:
            run = 0
            for q in ("1", "2", "3", "4"):
                run += r["in_quarter_cents"][q]
                self.assertEqual(r["to_date_cents"][q], run, r["member_id"])


class Golden(unittest.TestCase):
    """Hand-computed from rulebook v1.1, independent of the data."""

    def test_quarter_cutoffs(self):
        self.assertEqual(earned.quarter_of(date(2025, 3, 31)), 1)
        self.assertEqual(earned.quarter_of(date(2025, 4, 1)), 2)
        self.assertEqual(earned.quarter_of(date(2025, 9, 30)), 3)
        self.assertEqual(earned.quarter_of(date(2025, 12, 31)), 4)

    def test_spring_rate_ends_inside_q2(self):
        # A2.2: GW-AC15 is $75 through Apr 30 (Q2), $50 from May 1. Furnaces flat.
        self.assertEqual(gu.amount_cents("GW-AC15", date(2025, 3, 31)), 7500)
        self.assertEqual(gu.amount_cents("GW-AC15", date(2025, 4, 30)), 7500)
        self.assertEqual(gu.amount_cents("GW-AC15", date(2025, 5, 1)), 5000)
        self.assertEqual(gu.amount_cents("GW-FG96", date(2025, 3, 15)), 9000)

    def test_tier_boundaries(self):
        # B4: $163,800 exactly is Tier 3, retroactive 3.25% = $5,323.50.
        self.assertEqual(gu.tier_for(16_380_000), 3)
        self.assertEqual(gu.correct_rebate(16_380_000, 3), 532_350)
        # Tier 4 at $400,000: 3.25% x $327,600 + 5.25% x $72,400 = $10,647 + $3,801.
        self.assertEqual(gu.correct_rebate(40_000_000, 4), 1_444_800)
        # $50,699.99 earns nothing.
        self.assertEqual(gu.tier_for(5_069_999), 1)

    def test_in_process_window_is_restored_after_engine_run(self):
        earned.run_engine()
        self.assertEqual(pm.AS_OF, gu.AS_OF)
        self.assertEqual(pm.AS_OF, date(2026, 2, 27))


if __name__ == "__main__":
    unittest.main()
