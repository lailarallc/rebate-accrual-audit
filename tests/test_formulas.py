"""Booking formulas and the draw, pinned against DESIGN.md independently of book.py (review F4).

Each test re-derives a value from DESIGN's words and the raw vendored CSVs, using only the
rulebook's own arithmetic (vendored, hash-pinned) and none of book.py's booking code.

Run: python -I -m unittest discover -s tests
"""

import csv
import hashlib
import json
import random
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "vendor" / "payout-math" / "data"
sys.path.insert(0, str(ROOT / "vendor" / "payout-math" / "scripts"))
import generate_universe as gu  # noqa: E402  rulebook arithmetic only

NON_B1 = {"PARTS", "ACCESSORIES", "CONTROLS", "FREIGHT"}


def rows(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def qtr(s):
    return (int(s[5:7]) - 1) // 3 + 1


def qv_gv(d, q):
    eq = nb = rt = 0
    for r in rows("purchase_lines.csv"):
        if r["distributor_id"] == d and qtr(r["invoice_date"]) == q:
            if r["sku"] in NON_B1:
                nb += int(r["amount_cents"])
            else:
                eq += int(r["amount_cents"])
    for r in rows("return_credits.csv"):
        if r["distributor_id"] == d and qtr(r["credit_date"]) == q:
            rt += int(r["amount_cents"])
    return eq - rt, eq + nb


def baselines(d):
    return {int(r["quarter"]): int(r["qualifying_volume_cents"])
            for r in rows("baselines_2024.csv") if r["distributor_id"] == d}


def earned_b(v, bl):
    return gu.correct_rebate(v, gu.tier_for(v)) + gu.growth_cents(v, bl)


def accruals():
    return json.loads((ROOT / "build" / "accruals.json").read_text(encoding="utf-8"))


def cell(member, q):
    r = next(r for r in accruals()["rows"] if r["member_id"] == member)
    return r["cells"][str(q)]


def booking():
    return json.loads((ROOT / "build" / "booking.json").read_text(encoding="utf-8"))


class DrawOrder(unittest.TestCase):
    def test_draw_replays_design_section_6_step_by_step(self):
        seed = int(hashlib.sha256(
            b"galewick-climate-systems/program-year-2025/accrual-booking").hexdigest(), 16) % 2**32
        rng = random.Random(seed)
        ids = sorted(r["distributor_id"] for r in rows("distributors.csv"))
        rng.shuffle(ids)
        policy = {d: ("P1", "P2", "P3", "P4")[i % 4] for i, d in enumerate(ids)}
        control = {p: rng.choice(sorted(d for d in policy if policy[d] == p))
                   for p in ("P1", "P2", "P3", "P4")}
        budget = {d: rng.choice(list(range(150, 351, 25)))
                  for d in sorted(d for d in policy if policy[d] == "P2")}
        growth = {d: rng.choices(["G-test", "G-always", "G-never"], weights=[2, 1, 1])[0]
                  for d in sorted(policy)}
        b = booking()
        self.assertEqual(b["policy"], policy)
        self.assertEqual(b["control"], control)
        self.assertEqual(b["budget_bp"], budget)
        self.assertEqual(b["growth_practice"], growth)


class PolicyFormulas(unittest.TestCase):
    """One cell per formula, re-derived from DESIGN section 4."""

    def test_p1_prior_year_rate_on_qualifying_volume(self):
        d, q = "D011", 3   # P1, G-test, not a control row
        bl = baselines(d)
        num = sum(gu.correct_rebate(bl[k], gu.tier_for(bl[k])) for k in (1, 2, 3, 4))
        den = sum(bl.values())
        qv, _ = qv_gv(d, q)
        want = qv * num // den + gu.growth_cents(qv, bl[q])
        self.assertEqual(cell(d, q)["booked_cents"], want)

    def test_p2_budget_rate_with_growth_never(self):
        d, q = "D013", 2   # P2 at 2.25%, G-never
        qv, _ = qv_gv(d, q)
        self.assertEqual(booking()["budget_bp"][d], 225)
        self.assertEqual(cell(d, q)["booked_cents"], qv * 225 // 10_000)

    def test_p3_fully_incremental_with_growth_always(self):
        d, q = "D010", 2   # P3, G-always
        qv, _ = qv_gv(d, q)
        t = gu.tier_for(qv)
        bands, total = [(50_700, 163_800, 175), (163_800, 327_600, 325), (327_600, None, 525)], 0
        for lo, hi, rate in bands:
            top = qv if hi is None else min(qv, hi * 100)
            if top > lo * 100:
                total += (top - lo * 100) * rate * 100 // 1_000_000
        self.assertGreaterEqual(t, 2)
        self.assertEqual(cell(d, q)["booked_cents"], total + qv * 7_500 // 1_000_000)

    def test_p4_rulebook_on_gross_volume(self):
        d, q = "D012", 2
        _, gv = qv_gv(d, q)
        want = gu.correct_rebate(gv, gu.tier_for(gv)) + gu.growth_cents(gv, baselines(d)[q])
        self.assertEqual(cell(d, q)["booked_cents"], want)

    def test_control_row_books_earned_rounded_half_up_to_100_dollars(self):
        d, q = "D007", 2
        qv, _ = qv_gv(d, q)
        e = earned_b(qv, baselines(d)[q])
        self.assertEqual(cell(d, q)["booked_cents"], (e + 5_000) // 10_000 * 10_000)

    def test_p4a_books_claimed_model_amounts_on_claims_received_in_the_quarter(self):
        for q in (1, 3):
            want = 0
            for r in rows("claims.csv"):
                recv = date.fromisoformat(r["received_date"])
                if recv.year == 2025 and qtr(r["received_date"]) == q and r["claim_model"] in gu.ELIGIBLE:
                    want += gu.amount_cents(r["claim_model"], date.fromisoformat(r["install_date"]))
            self.assertEqual(cell("install_bonus", q)["booked_cents"], want, f"Q{q}")


class Labels(unittest.TestCase):
    """R8: the rename covers the budget-rate cells only."""

    def test_stale_booking_rate_is_exactly_the_p2_cells_and_tier_keeps_its_one_cell(self):
        a = accruals()
        by = {}
        for r in a["rows"]:
            for q, c in r["cells"].items():
                by.setdefault(c["driver"], []).append((r["policy"], r["member_id"], q))
        self.assertEqual(len(by["stale_booking_rate"]), 15)
        self.assertEqual({p for p, _, _ in by["stale_booking_rate"]}, {"P2"})
        self.assertEqual(by["tier_misjudged"], [("P1", "D011", "3")])


if __name__ == "__main__":
    unittest.main()
