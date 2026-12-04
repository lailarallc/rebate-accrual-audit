"""Draw finance's booking policies once, book the accruals, and attribute every gap.

Implements docs/DESIGN.md (frozen 2026-12-04) exactly: section 6 draw order, section 4 policies,
section 5 control rows, section 3 tolerance, section 7 attribution. Earned comes from
build/earned.json (Payout Math's engine, D3/D4/D8); nothing here recomputes it except as an
integrity check.

Outputs (sorted keys, no floats, money in cents, byte-stable on re-run):
  build/booking.json   the draws
  build/accruals.json  booked, earned, gap, band, driver per cell; subtotals; cumulative
"""

import hashlib
import json
import random
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import earned as E  # noqa: E402

gu, pm = E.gu, E.pm
ROOT = E.ROOT
BOOKING = ROOT / "build" / "booking.json"
ACCRUALS = ROOT / "build" / "accruals.json"

SEED_STRING = "galewick-climate-systems/program-year-2025/accrual-booking"
SEED = int(hashlib.sha256(SEED_STRING.encode()).hexdigest(), 16) % (2**32)
POLICIES = ("P1", "P2", "P3", "P4")
BUDGET_BP = list(range(150, 351, 25))          # 1.50%..3.50%, in hundredths of a percent
GROWTH_PRACTICES = ("G-test", "G-always", "G-never")
GROWTH_WEIGHTS = (2, 1, 1)
# Attribution order (DESIGN section 7); ties go to the earlier entry.
DRIVERS = ("tier_misjudged", "stale_booking_rate", "retro_not_applied", "ineligible_volume", "timing", "growth_misjudged")
GROWTH_MILLIONTHS = round(gu.PARAMS["growth_bonus_pct"] * 10000)
Q = E.QUARTERS


def draw(distributors):
    """DESIGN section 6, one stream, in order. Consumption never depends on a drawn value."""
    rng = random.Random(SEED)
    ids = sorted(distributors)
    rng.shuffle(ids)
    policy = {d: POLICIES[i % 4] for i, d in enumerate(ids)}
    control = {}
    for p in POLICIES:
        control[p] = rng.choice(sorted(d for d in policy if policy[d] == p))
    budget_bp = {}
    for d in sorted(d for d in policy if policy[d] == "P2"):
        budget_bp[d] = rng.choice(BUDGET_BP)
    growth = {}
    for d in sorted(policy):
        growth[d] = rng.choices(GROWTH_PRACTICES, weights=GROWTH_WEIGHTS)[0]
    return {"seed_string": SEED_STRING, "seed": SEED, "policy": policy,
            "control": control, "budget_bp": budget_bp, "growth_practice": growth}


def volumes():
    """(d, q) -> (QV, GV); d -> {q: baseline}."""
    eq, nb, rt = {}, {}, {}
    for r in pm.read("purchase_lines.csv"):
        k = (r["distributor_id"], E.quarter_of(date.fromisoformat(r["invoice_date"])))
        b = nb if r["sku"] in gu.NON_B1 else eq
        b[k] = b.get(k, 0) + int(r["amount_cents"])
    for r in pm.read("return_credits.csv"):
        k = (r["distributor_id"], E.quarter_of(date.fromisoformat(r["credit_date"])))
        rt[k] = rt.get(k, 0) + int(r["amount_cents"])
    vol = {k: (eq[k] - rt.get(k, 0), eq[k] + nb.get(k, 0)) for k in eq}
    bl = {}
    for r in pm.read("baselines_2024.csv"):
        bl.setdefault(r["distributor_id"], {})[int(r["quarter"])] = int(r["qualifying_volume_cents"])
    return vol, bl


def rb(v):
    return gu.correct_rebate(v, gu.tier_for(v))


def band(earned):
    return max(2 * abs(earned) // 100, 5000)


def no_gap(gap, earned):
    return abs(gap) * 50 <= abs(earned) or abs(gap) <= 5000


def round_100(c):
    return (c + 5000) // 10000 * 10000


def cell(booked, earned, corrections, control):
    gap = booked - earned
    c = {"booked_cents": booked, "earned_cents": earned, "gap_cents": gap, "band_cents": band(earned),
         "direction": "over" if gap > 0 else "under" if gap < 0 else "none"}
    if control or no_gap(gap, earned):
        c.update(driver="no_gap", residual_cents=gap)
        return c
    best = None
    for name in DRIVERS:
        if name in corrections:
            resid = corrections[name] - earned
            if best is None or abs(resid) < abs(best[1]):
                best = (name, resid)
    c.update(driver=best[0], residual_cents=best[1])
    return c


def book_distributor(d, b, vol, bl, earned_q):
    pol, gp = b["policy"][d], b["growth_practice"][d]
    control = b["control"][pol] == d
    if pol == "P1":
        num = sum(rb(bl[d][q]) for q in Q)
        den = sum(bl[d][q] for q in Q)
    cells = {}
    for q in Q:
        qv, gv = vol[(d, q)]
        base_bl = bl[d].get(q)
        gb = gu.growth_cents(qv, base_bl)
        if rb(qv) + gb != earned_q[q]:
            raise SystemExit(f"{d} Q{q}: rulebook recompute differs from Payout Math's earned")
        corr = {}
        if pol == "P4":
            booked = rb(gv) + gu.growth_cents(gv, base_bl)
            corr["ineligible_volume"] = rb(qv) + gb
            corr["growth_misjudged"] = rb(gv) + gb
        else:
            if pol == "P1":
                rebate = qv * num // den
            elif pol == "P2":
                rebate = qv * b["budget_bp"][d] * 100 // 1_000_000
            else:  # P3
                rebate = gu.rebate_cents(qv, gu.tier_for(qv), "incremental")
            growth = (gb if gp == "G-test" else qv * GROWTH_MILLIONTHS // 1_000_000
                      if gp == "G-always" else 0)
            booked = rebate + growth
            # R8: a P2 budget rate is a stale booking rate; a P1 prior-year rate is a tier call.
            corr[{"P1": "tier_misjudged", "P2": "stale_booking_rate", "P3": "retro_not_applied"}[pol]] = (
                rb(qv) + growth)
            corr["growth_misjudged"] = rebate + gb
        if control:
            booked = round_100(earned_q[q])
        cells[q] = cell(booked, earned_q[q], corr, control)
    return pol, gp, control, cells


def book_install_bonus(earned_q):
    """P4-A (D11): Table A1 amount for the claimed model, every claim received in the quarter."""
    per_claim = E.claim_earned()

    def full(r):
        m = r["claim_model"]
        return gu.amount_cents(m, date.fromisoformat(r["install_date"])) if m in gu.ELIGIBLE else 0

    booked, paying, by_install = ({q: 0 for q in Q} for _ in range(3))
    for r in pm.read("claims.csv"):
        recv, inst = date.fromisoformat(r["received_date"]), date.fromisoformat(r["install_date"])
        amt = full(r)
        if recv.year == gu.YEAR:
            q = E.quarter_of(recv)
            booked[q] += amt
            if per_claim[r["claim_id"]][1] > 0:
                paying[q] += amt
        if inst.year == gu.YEAR:
            by_install[E.quarter_of(inst)] += amt
    return {q: cell(booked[q], earned_q[q],
                    {"ineligible_volume": paying[q], "timing": by_install[q]}, False) for q in Q}


def cumulate(cells):
    out, b, e = {}, 0, 0
    for q in Q:
        b += cells[q]["booked_cents"]
        e += cells[q]["earned_cents"]
        out[q] = {"booked_cents": b, "earned_cents": e, "gap_cents": b - e}
    return out


def main():
    earned = json.loads((ROOT / "build" / "earned.json").read_text(encoding="utf-8"))
    earned_rows = {r["member_id"]: {int(k): v for k, v in r["in_quarter_cents"].items()}
                   for r in earned["rows"]}
    distributors = [m for m in earned_rows if m != E.PROGRAM_A]
    b = draw(distributors)
    vol, bl = volumes()

    rows = []
    for d in sorted(distributors):
        pol, gp, control, cells = book_distributor(d, b, vol, bl, earned_rows[d])
        rows.append({"program": E.PROGRAM_B, "member_id": d, "policy": pol, "growth_practice": gp,
                     "control": control, "cells": cells, "to_date": cumulate(cells)})
    a_cells = book_install_bonus(earned_rows[E.PROGRAM_A])
    rows.append({"program": E.PROGRAM_A, "member_id": E.PROGRAM_A, "policy": "P4-A",
                 "growth_practice": None, "control": False, "cells": a_cells,
                 "to_date": cumulate(a_cells)})

    def total(members):
        t = {}
        for q in Q:
            bq = sum(r["cells"][q]["booked_cents"] for r in members)
            eq = sum(r["cells"][q]["earned_cents"] for r in members)
            cb = sum(r["to_date"][q]["booked_cents"] for r in members)
            ce = sum(r["to_date"][q]["earned_cents"] for r in members)
            t[q] = {"booked_cents": bq, "earned_cents": eq, "gap_cents": bq - eq,
                    "to_date_booked_cents": cb, "to_date_earned_cents": ce, "to_date_gap_cents": cb - ce}
        return t

    programs = {p: total([r for r in rows if r["program"] == p]) for p in (E.PROGRAM_A, E.PROGRAM_B)}
    portfolio = total(rows)
    result = {
        "schema_version": 1,
        "seed": SEED,
        "tolerance": "max(2% of earned, $50.00)",
        "rows": rows,
        "programs": programs,
        "portfolio": portfolio,
        "year_end_adjustment_cents": -portfolio[4]["to_date_gap_cents"],
    }
    for path, obj in ((BOOKING, b), (ACCRUALS, result)):
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n",
                        encoding="utf-8", newline="\n")
    p = portfolio[4]
    print(f"Q4 to date: booked {pm.money(p['to_date_booked_cents'])}  earned "
          f"{pm.money(p['to_date_earned_cents'])}  gap {pm.money(p['to_date_gap_cents'])}")


if __name__ == "__main__":
    main()
