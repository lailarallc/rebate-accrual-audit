"""Write the page's data from the build artifacts. The page computes nothing.

Reads build/accruals.json and build/booking.json; writes web/src/lib/data/verdict.json (view 1).
Every figure is a sum of artifact rows, and the sums are checked here before writing.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "web" / "src" / "lib" / "data" / "verdict.json"
LATEST = "4"   # latest closed quarter of the 2025 program year

PROGRAMS = [
    ("volume_rebate", "Distributor volume rebate"),
    ("install_bonus", "Contractor install bonus"),
]
# Booking methods, in DESIGN.md section 4 order. Labels are the page's plain names.
POLICIES = [
    ("P1", "Last year's effective rate", "distributors"),
    ("P2", "A flat budget rate", "distributors"),
    ("P3", "The tier rate, without the retroactive lookback", "distributors"),
    ("P4", "The rulebook rate on total volume, exclusions ignored", "distributors"),
    ("P4-A", "Every claim received in the quarter, eligible or not", "install bonus program"),
]


def main():
    a = json.loads((ROOT / "build" / "accruals.json").read_text(encoding="utf-8"))
    rows, port = a["rows"], a["portfolio"][LATEST]

    programs = []
    for key, label in PROGRAMS:
        t = a["programs"][key][LATEST]
        programs.append({"key": key, "label": label,
                         "rows": sum(1 for r in rows if r["program"] == key),
                         "booked_cents": t["to_date_booked_cents"],
                         "earned_cents": t["to_date_earned_cents"],
                         "gap_cents": t["to_date_gap_cents"]})

    policies = []
    for key, label, unit in POLICIES:
        members = [r for r in rows if r["policy"] == key]
        policies.append({"key": key, "label": label, "unit": unit, "rows": len(members),
                         "controls": sum(1 for r in members if r["control"]),
                         "gap_cents": sum(r["to_date"][LATEST]["gap_cents"] for r in members)})

    cells = [c for r in rows for c in r["cells"].values()]
    result = {
        "schema_version": 1,
        "program_year": 2025,
        "quarter": int(LATEST),
        "booked_cents": port["to_date_booked_cents"],
        "earned_cents": port["to_date_earned_cents"],
        "gap_cents": port["to_date_gap_cents"],
        "programs": programs,
        "policies": policies,
        "cells": len(cells),
        "cells_no_gap": sum(1 for c in cells if c["driver"] == "no_gap"),
        "member_rows": len(rows),
        "record_as_of": "2026-02-27",
    }

    # Breakdowns sum to the verdict.
    for k in ("booked_cents", "earned_cents", "gap_cents"):
        if sum(p[k] for p in programs) != result[k]:
            raise SystemExit(f"program {k} does not sum to the verdict")
    if sum(p["gap_cents"] for p in policies) != result["gap_cents"]:
        raise SystemExit("policy split does not sum to the verdict")
    if sum(p["rows"] for p in policies) != len(rows):
        raise SystemExit("a row has a policy outside the page's list")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, sort_keys=True, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"verdict: booked {result['booked_cents']} earned {result['earned_cents']} gap {result['gap_cents']}")


if __name__ == "__main__":
    main()
