"""Earned to date, per member row and quarter, from Payout Math's own engine.

The engine is the vendored Payout Math validator (vendor/payout-math, pinned by hash), run
unchanged. Its per-record EARNED is read back as paid - delta for flagged records and paid for
every other record. The as-of extension (DECISIONS D8) lives here, not in the engine:

- Each record is dated by its activity: install date (Part A, A2.2), statement quarter (Part B,
  B2.1). Earned through quarter Q is every record whose activity falls in Q1..Q.
- Claims still in process on Payout Math's as-of date (rulebook C0) are owed if the rules say they
  earn (A9.1), so an accrual counts them. Payout Math skips them; here the engine runs with its
  in-process window closed so they are judged like every other claim.

Output: build/earned.json (sorted keys, no floats, money in cents).
"""

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "vendor" / "payout-math"
OUT = ROOT / "build" / "earned.json"
sys.path.insert(0, str(VENDOR / "scripts"))
import generate_universe as gu  # noqa: E402  rule arithmetic and parameters only
import validate as pm  # noqa: E402  Payout Math's validator, unchanged

QUARTERS = (1, 2, 3, 4)
PROGRAM_A = "install_bonus"
PROGRAM_B = "volume_rebate"


def quarter_of(d):
    return (d.month - 1) // 3 + 1


def run_engine():
    """Run Payout Math's validator with the C0 in-process window closed. Returns its outputs."""
    saved = pm.AS_OF
    pm.AS_OF = date(9999, 1, 1)  # nothing is "received within the last 35 days"
    try:
        flagged_a, _, _, _, in_process = pm.validate_claims()
    finally:
        pm.AS_OF = saved
    if in_process:
        raise SystemExit("in-process window did not close")
    flagged_b, _, _ = pm.validate_statements()
    return flagged_a, flagged_b


def claim_earned():
    """claim_id -> (install_date, earned_cents) for every claim."""
    flagged_a, _ = run_engine()
    delta = {f["record_id"]: f["delta_cents"] for f in flagged_a}
    out = {}
    for r in pm.read("claims.csv"):
        earned = int(r["paid_cents"]) - delta.get(r["claim_id"], 0)
        out[r["claim_id"]] = (date.fromisoformat(r["install_date"]), earned)
    return out


def statement_earned():
    """(distributor_id, quarter) -> earned_cents for every statement."""
    _, flagged_b = run_engine()
    delta = {f["record_id"]: f["delta_cents"] for f in flagged_b}
    return {(s["distributor_id"], int(s["quarter"])):
            int(s["total_paid_cents"]) - delta.get(f"{s['distributor_id']}-Q{s['quarter']}", 0)
            for s in pm.read("rebate_statements.csv")}


def build():
    rows = {}

    # Part A: one row, the program. Earned lands in the quarter of the install date.
    by_q = {q: 0 for q in QUARTERS}
    for cid, (inst, earned) in claim_earned().items():
        if inst.year != gu.YEAR:
            if earned:
                raise SystemExit(f"{cid} earns {earned} with an install outside {gu.YEAR}")
            continue
        by_q[quarter_of(inst)] += earned
    rows[PROGRAM_A] = {"program": PROGRAM_A, "member_id": PROGRAM_A, "in_quarter_cents": by_q}

    # Part B: one row per distributor, under the volume rebate program.
    names = {r["distributor_id"]: r["name"] for r in pm.read("distributors.csv")}
    for (did, q), earned in statement_earned().items():
        row = rows.setdefault(did, {"program": PROGRAM_B, "member_id": did, "member_name": names[did],
                                    "in_quarter_cents": {k: 0 for k in QUARTERS}})
        row["in_quarter_cents"][q] = earned

    for row in rows.values():
        run = 0
        row["to_date_cents"] = {}
        for q in QUARTERS:
            run += row["in_quarter_cents"][q]
            row["to_date_cents"][q] = run

    programs = {}
    for p in (PROGRAM_A, PROGRAM_B):
        members = [r for r in rows.values() if r["program"] == p]
        programs[p] = {
            "rows": len(members),
            "in_quarter_cents": {q: sum(r["in_quarter_cents"][q] for r in members) for q in QUARTERS},
            "to_date_cents": {q: sum(r["to_date_cents"][q] for r in members) for q in QUARTERS},
        }
    total = {q: sum(programs[p]["to_date_cents"][q] for p in programs) for q in QUARTERS}
    return {
        "schema_version": 1,
        "program_year": gu.YEAR,
        "record_as_of": gu.AS_OF.isoformat(),
        "rows": [rows[k] for k in sorted(rows)],
        "programs": programs,
        "portfolio_to_date_cents": total,
    }


def main():
    result = build()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n",
                   encoding="utf-8", newline="\n")
    t = result["portfolio_to_date_cents"]
    print("earned to date: " + "  ".join(f"Q{q} {pm.money(t[q])}" for q in QUARTERS))


if __name__ == "__main__":
    main()
