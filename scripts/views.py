"""Data for views 2-5. Called by build_site_data.py; writes nothing itself.

Every number here is read from build/accruals.json or build/booking.json, or recomputed from the
vendored data with the same rulebook functions book.py uses and then checked to the cent against
build/accruals.json. A mismatch stops the build.
"""

import json
from datetime import date

import book as B

E, gu, pm = B.E, B.gu, B.pm
ROOT = B.ROOT
Q = ("1", "2", "3", "4")
PROGRAMS = (("volume_rebate", "Distributor volume rebate"), ("install_bonus", "Contractor install bonus"))
POLICY_LABEL = {
    "P1": "Last year's effective rate",
    "P2": "A flat budget rate",
    "P3": "The tier rate, without the retroactive lookback",
    "P4": "The rulebook rate on total volume, exclusions ignored",
    "P4-A": "Every claim received in the quarter, eligible or not",
}
POLICY_SHORT = {"P1": "Last year's rate", "P2": "Flat budget rate", "P3": "Tier rate, no lookback",
                "P4": "Rules on total volume", "P4-A": "Every claim received"}
DRIVER_LABEL = {
    "no_gap": "No gap",
    "tier_misjudged": "Tier misjudged",
    "stale_booking_rate": "Stale booking rate",
    "retro_not_applied": "Retroactive tier not applied",
    "ineligible_volume": "Ineligible volume accrued",
    "timing": "Timing",
    "growth_misjudged": "Growth bonus misjudged",
}
# View 2 shading: size of an out-of-band gap. Display buckets, fixed in dollars (DECISIONS D17).
SIZE_EDGES_CENTS = (100_000, 500_000)   # under $1,000 | $1,000 to $4,999.99 | $5,000 and up
# View 3: one drilled cell per large driver (DECISIONS D17).
DRILL_DRIVERS = ("ineligible_volume", "stale_booking_rate", "retro_not_applied")


def check(cond, msg):
    if not cond:
        raise SystemExit("views: " + msg)


def names():
    out = {r["distributor_id"]: r["name"] for r in pm.read("distributors.csv")}
    out[E.PROGRAM_A] = "Install bonus program"
    return out


def size(c):
    if c["driver"] == "no_gap":
        return 0
    g = abs(c["gap_cents"])
    return 1 if g < SIZE_EDGES_CENTS[0] else 2 if g < SIZE_EDGES_CENTS[1] else 3


def f2_cells(a):
    """Cells where the named driver's correction does not shrink the gap (review F2)."""
    return [(r["member_id"], q) for r in a["rows"] for q in Q
            if r["cells"][q]["driver"] != "no_gap"
            and abs(r["cells"][q]["residual_cents"]) >= abs(r["cells"][q]["gap_cents"])]


# ---------------------------------------------------------------- view 1, the bridge

# Booked, less each booking error, equals earned. Over-accruals come off first, then
# under-accruals go back on, each group in a fixed order; quarters inside the band come last.
BRIDGE_ORDER = ("ineligible_volume", "stale_booking_rate", "growth_misjudged", "retro_not_applied",
                "timing", "tier_misjudged", "no_gap")


def bridge(a):
    """Each quarter's gap is counted under its one named driver, so the steps sum to the gap."""
    cells = [c for r in a["rows"] for c in r["cells"].values()]
    check({c["driver"] for c in cells} <= set(BRIDGE_ORDER), "a driver is missing from the bridge")
    port = a["portfolio"]["4"]
    steps, running = [], port["to_date_booked_cents"]
    for key in BRIDGE_ORDER:
        mine = [c for c in cells if c["driver"] == key]
        gap = sum(c["gap_cents"] for c in mine)
        steps.append({"key": key, "label": "Quarters inside the band" if key == "no_gap" else DRIVER_LABEL[key],
                      "cells": len(mine), "gap_cents": gap, "from_cents": running, "to_cents": running - gap})
        running -= gap
    check(running == port["to_date_earned_cents"], "the bridge does not run from booked to earned")
    check(sum(s["cells"] for s in steps) == len(cells), "the bridge does not count every quarter")
    return steps


# ---------------------------------------------------------------- view 2

def grid(a):
    nm = names()
    out = []
    for key, label in PROGRAMS:
        members = []
        for r in (r for r in a["rows"] if r["program"] == key):
            members.append({
                "id": r["member_id"], "name": nm[r["member_id"]], "policy": r["policy"],
                "method": POLICY_SHORT[r["policy"]], "control": r["control"],
                # booked, earned, residual and band let the page open any quarter's working.
                "cells": {q: {"gap_cents": c["gap_cents"], "driver": c["driver"],
                              "driver_label": DRIVER_LABEL[c["driver"]], "direction": c["direction"],
                              "size": size(c), "booked_cents": c["booked_cents"],
                              "earned_cents": c["earned_cents"], "residual_cents": c["residual_cents"],
                              "band_cents": c["band_cents"]} for q, c in r["cells"].items()},
                "year_gap_cents": r["to_date"]["4"]["gap_cents"],
            })
        t = a["programs"][key]
        sub = {q: t[q]["gap_cents"] for q in Q}
        year = t["4"]["to_date_gap_cents"]
        for q in Q:
            check(sum(m["cells"][q]["gap_cents"] for m in members) == sub[q], f"{key} Q{q} rows != subtotal")
        check(sum(m["year_gap_cents"] for m in members) == year, f"{key} year rows != subtotal")
        out.append({"key": key, "label": label, "members": members, "quarter_gap_cents": sub,
                    "year_gap_cents": year})
    port = a["portfolio"]
    total = {"quarter_gap_cents": {q: port[q]["gap_cents"] for q in Q},
             "year_gap_cents": port["4"]["to_date_gap_cents"]}
    for q in Q:
        check(sum(p["quarter_gap_cents"][q] for p in out) == total["quarter_gap_cents"][q], f"Q{q} programs")
    check(sum(p["year_gap_cents"] for p in out) == total["year_gap_cents"], "year programs")
    return {"programs": out, "total": total, "size_edges_cents": list(SIZE_EDGES_CENTS)}


# ---------------------------------------------------------------- view 3

def components():
    """(d, q) -> equipment, other lines, returns; all in cents. Same reads as book.volumes()."""
    eq, nb, rt = {}, {}, {}
    for r in pm.read("purchase_lines.csv"):
        k = (r["distributor_id"], E.quarter_of(date.fromisoformat(r["invoice_date"])))
        b = nb if r["sku"] in gu.NON_B1 else eq
        b[k] = b.get(k, 0) + int(r["amount_cents"])
    for r in pm.read("return_credits.csv"):
        k = (r["distributor_id"], E.quarter_of(date.fromisoformat(r["credit_date"])))
        rt[k] = rt.get(k, 0) + int(r["amount_cents"])
    return eq, nb, rt


def tier_rows():
    return [{"tier": t["tier"], "threshold_cents": 100 * t["threshold_usd"],
             "rate_millionths": gu.rate_bp(t["tier"])} for t in gu.TIERS]


def pick(a, driver, excluded):
    """Largest |gap| for the driver; ties to the lower member id, then the earlier quarter."""
    cands = [(-abs(r["cells"][q]["gap_cents"]), r["member_id"], q, r) for r in a["rows"] for q in Q
             if r["cells"][q]["driver"] == driver and (r["member_id"], q) not in excluded]
    check(cands, f"no cell to drill for {driver}")
    _, _, q, r = min(cands, key=lambda c: c[:3])
    return r, q


def drill_part_b(r, q, booking, comp):
    d, qi = r["member_id"], int(q)
    cell = r["cells"][q]
    eq, nb, rt = (x.get((d, qi), 0) for x in comp)
    qv, gv = eq - rt, eq + nb
    vol, bl = B.volumes()
    check(vol[(d, qi)] == (qv, gv), f"{d} Q{q} volumes")
    base = bl[d].get(qi)
    tier = gu.tier_for(qv)
    rbq = B.rb(qv)
    gb = gu.growth_cents(qv, base)
    check(rbq + gb == cell["earned_cents"], f"{d} Q{q} earned")
    gp = r["growth_practice"]
    growth = gb if gp == "G-test" else qv * B.GROWTH_MILLIONTHS // 1_000_000 if gp == "G-always" else 0
    pol = r["policy"]
    out = {"kind": "part_b", "member": d, "policy": pol, "quarter": qi, "growth_practice": gp,
           "equipment_cents": eq, "returns_cents": rt, "other_lines_cents": nb, "qv_cents": qv,
           "tier": tier, "tier_rate_millionths": gu.rate_bp(tier), "rulebook_rebate_cents": rbq,
           "baseline_cents": base, "growth_threshold_pct": gu.PARAMS["growth_threshold_pct"],
           "growth_earned_cents": gb, "growth_booked_cents": growth,
           # display string, one decimal, rounded half up in integers (no float in the JSON)
           "volume_vs_baseline_pct": "%d.%d" % divmod((qv * 2000 // base + 1) // 2, 10)}
    if pol == "P2":
        bp = booking["budget_bp"][d]
        rebate = qv * bp * 100 // 1_000_000
        out.update(budget_bp=bp, booked_rebate_cents=rebate)
    elif pol == "P3":
        bands = []
        for t in gu.TIERS[1:tier]:
            lo = 100 * t["threshold_usd"]
            hi = qv if t["tier"] == tier else min(qv, 100 * gu.TIERS[t["tier"]]["threshold_usd"])
            bands.append({"tier": t["tier"], "from_cents": lo, "to_cents": hi,
                          "rate_millionths": gu.rate_bp(t["tier"]),
                          "amount_cents": (hi - lo) * gu.rate_bp(t["tier"]) // 1_000_000})
        rebate = sum(b["amount_cents"] for b in bands)
        check(rebate == gu.rebate_cents(qv, tier, "incremental"), f"{d} Q{q} bands")
        out.update(bands=bands, booked_rebate_cents=rebate)
    else:
        raise SystemExit(f"views: no drill layout for policy {pol}")
    check(rebate + growth == cell["booked_cents"], f"{d} Q{q} booked")
    corrected = rbq + growth
    check(corrected - cell["earned_cents"] == cell["residual_cents"], f"{d} Q{q} residual")
    out["corrected_booked_cents"] = corrected
    return out


def drill_install_bonus(q, cell):
    qi = int(q)
    per_claim = E.claim_earned()
    full = lambda r: (gu.amount_cents(r["claim_model"], date.fromisoformat(r["install_date"]))  # noqa: E731
                      if r["claim_model"] in gu.ELIGIBLE else 0)
    recv = {"n": 0, "cents": 0}
    unpaid = {"n": 0, "cents": 0, "denied_n": 0, "denied_cents": 0, "paid_n": 0, "paid_cents": 0,
              "pending_n": 0, "pending_cents": 0}
    paying_recv = paying_inst_full = earned_inst = n_paying_inst = 0
    for r in pm.read("claims.csv"):
        rd, inst = date.fromisoformat(r["received_date"]), date.fromisoformat(r["install_date"])
        amt, earned = full(r), per_claim[r["claim_id"]][1]
        if rd.year == gu.YEAR and E.quarter_of(rd) == qi:
            recv["n"] += 1
            recv["cents"] += amt
            if earned > 0:
                paying_recv += amt
            elif amt > 0:
                unpaid["n"] += 1
                unpaid["cents"] += amt
                unpaid[r["status"] + "_n"] += 1
                unpaid[r["status"] + "_cents"] += amt
        if inst.year == gu.YEAR and E.quarter_of(inst) == qi and earned > 0:
            n_paying_inst += 1
            paying_inst_full += amt
            earned_inst += earned
    check(recv["cents"] == cell["booked_cents"], f"install bonus Q{q} booked")
    check(earned_inst == cell["earned_cents"], f"install bonus Q{q} earned")
    check(recv["cents"] - unpaid["cents"] == paying_recv, f"install bonus Q{q} split")
    check(paying_recv - cell["earned_cents"] == cell["residual_cents"], f"install bonus Q{q} residual")
    timing = paying_recv - paying_inst_full
    partial = paying_inst_full - earned_inst
    check(timing + partial == cell["residual_cents"], f"install bonus Q{q} residual parts")
    return {"kind": "install_bonus", "member": E.PROGRAM_A, "policy": "P4-A", "quarter": qi,
            "received": recv, "not_earned": unpaid, "corrected_booked_cents": paying_recv,
            "earning_claims_installed": n_paying_inst, "residual_timing_cents": timing,
            "residual_partial_cents": partial}


def stale_rows(a):
    """P3 rows whose gap is the same every quarter, with the arithmetic that fixes it."""
    tiers = tier_rows()
    out = []
    for r in a["rows"]:
        if r["policy"] != "P3" or r["control"]:
            continue
        gaps = {r["cells"][q]["gap_cents"] for q in Q}
        if len(gaps) != 1 or r["cells"]["1"]["driver"] == "no_gap":
            continue
        gap = gaps.pop()
        vol, _ = B.volumes()
        by_q = [gu.tier_for(vol[(r["member_id"], int(q))][0]) for q in Q]
        # The lookback reaches back to the Tier 3 threshold at most: Tier 4 is graduated above its
        # own threshold in the rulebook too (B4, Table B2), so Tiers 3 and 4 share one shortfall.
        reach = {min(t, 3) for t in by_q}
        check(len(reach) == 1, f"{r['member_id']} has a constant gap across different lookbacks")
        t = reach.pop()
        # Retroactive minus graduated: depends on the thresholds, not on volume.
        lookback = sum(tiers[k - 1]["threshold_cents"] * (tiers[k - 1]["rate_millionths"] - tiers[k - 2]["rate_millionths"])
                       for k in range(2, t + 1)) // 1_000_000
        check(lookback == -gap, f"{r['member_id']} constant gap is not the threshold arithmetic")
        out.append({"member": r["member_id"], "tiers": by_q, "lookback_tier": t, "gap_cents": gap,
                    "year_gap_cents": r["to_date"]["4"]["gap_cents"]})
    return out


def drills(a):
    booking = json.loads((ROOT / "build" / "booking.json").read_text(encoding="utf-8"))
    nm = names()
    excluded = set(f2_cells(a))
    comp = components()
    out = []
    for driver in DRILL_DRIVERS:
        r, q = pick(a, driver, excluded)
        cell = r["cells"][q]
        body = (drill_install_bonus(q, cell) if r["program"] == E.PROGRAM_A
                else drill_part_b(r, q, booking, comp))
        body.update(driver=driver, driver_label=DRIVER_LABEL[driver], name=nm[r["member_id"]],
                    method=POLICY_LABEL[r["policy"]], booked_cents=cell["booked_cents"],
                    earned_cents=cell["earned_cents"], gap_cents=cell["gap_cents"],
                    residual_cents=cell["residual_cents"], band_cents=cell["band_cents"],
                    year_gap_cents=r["to_date"]["4"]["gap_cents"],
                    other_quarter_gaps_cents={k: c["gap_cents"] for k, c in r["cells"].items() if k != q})
        # The year is the four quarters added up (R10: view 3 explains a quarter gap above the year's).
        check(body["year_gap_cents"] == cell["gap_cents"] + sum(body["other_quarter_gaps_cents"].values()),
              f"{r['member_id']} year gap is not its quarters")
        out.append(body)
    rows = stale_rows(a)
    tiers = tier_rows()
    terms = {}
    for t in sorted({x["lookback_tier"] for x in rows}):
        # shortfall = T_t x r_t, less each lower band's width x its rate
        ts = [{"sign": 1, "volume_cents": tiers[t - 1]["threshold_cents"],
               "rate_millionths": tiers[t - 1]["rate_millionths"]}]
        for k in range(2, t):
            ts.append({"sign": -1, "volume_cents": tiers[k]["threshold_cents"] - tiers[k - 1]["threshold_cents"],
                       "rate_millionths": tiers[k - 1]["rate_millionths"]})
        for x in ts:
            x["amount_cents"] = x["volume_cents"] * x["rate_millionths"] // 1_000_000
        total = sum(x["sign"] * x["amount_cents"] for x in ts)
        check(all(-r["gap_cents"] == total for r in rows if r["lookback_tier"] == t), f"tier {t} terms")
        terms[str(t)] = {"terms": ts, "shortfall_cents": total}
    return {"drills": out, "tiers": tiers, "stale_rows": rows, "lookback": terms,
            "rule": "largest gap per driver; ties to the lower member id, then the earlier quarter; "
                    "cells where the correction does not shrink the gap are not drilled"}


# ---------------------------------------------------------------- view 4

def drift(a):
    port = a["portfolio"]
    quarters = [{"quarter": int(q), "in_quarter_gap_cents": port[q]["gap_cents"],
                 "to_date_booked_cents": port[q]["to_date_booked_cents"],
                 "to_date_earned_cents": port[q]["to_date_earned_cents"],
                 "to_date_gap_cents": port[q]["to_date_gap_cents"]} for q in Q]
    run = 0
    for x in quarters:
        run += x["in_quarter_gap_cents"]
        check(run == x["to_date_gap_cents"], f"Q{x['quarter']} cumulative")
    programs = [{"key": k, "label": lab,
                 "in_quarter_gap_cents": {q: a["programs"][k][q]["gap_cents"] for q in Q},
                 "to_date_gap_cents": {q: a["programs"][k][q]["to_date_gap_cents"] for q in Q}}
                for k, lab in PROGRAMS]
    for q in Q:
        check(sum(p["to_date_gap_cents"][q] for p in programs) == port[q]["to_date_gap_cents"], f"Q{q} programs")
    adj = a["year_end_adjustment_cents"]
    check(quarters[-1]["to_date_gap_cents"] + adj == 0, "adjustment does not close the gap")
    return {"quarters": quarters, "programs": programs, "year_end_adjustment_cents": adj,
            "full_year_earned_cents": port["4"]["to_date_earned_cents"]}


# ---------------------------------------------------------------- view 5

def method(a):
    booking = json.loads((ROOT / "build" / "booking.json").read_text(encoding="utf-8"))
    cells = [(r, q, r["cells"][q]) for r in a["rows"] for q in Q]
    counts = {k: 0 for k in DRIVER_LABEL}
    for _, _, c in cells:
        counts[c["driver"]] += 1
    drivers = [{"key": k, "label": DRIVER_LABEL[k], "cells": counts[k]} for k in DRIVER_LABEL]
    check(sum(counts.values()) == len(cells), "driver counts")

    controls = [{"policy": p, "member": booking["control"][p], "method": POLICY_LABEL[p]}
                for p in B.POLICIES]
    control_cells = sum(1 for r, _, c in cells if r["control"] and c["driver"] == "no_gap")
    luck = []
    for r in a["rows"]:
        qs = [int(q) for q in Q if not r["control"] and r["cells"][q]["driver"] == "no_gap"]
        if qs:
            luck.append({"member": r["member_id"], "policy": r["policy"], "quarters": qs})
    luck_cells = sum(len(x["quarters"]) for x in luck)
    check(control_cells + luck_cells == counts["no_gap"], "no gap split")

    f2 = [{"member": m, "quarter": int(q), "driver_label": DRIVER_LABEL[c["driver"]],
           "gap_cents": c["gap_cents"], "residual_cents": c["residual_cents"]}
          for r, q, c in cells for m in [r["member_id"]] if (m, q) in set(f2_cells(a))]
    timing = [{"member": r["member_id"], "quarter": int(q), "gap_cents": c["gap_cents"],
               "residual_cents": c["residual_cents"]} for r, q, c in cells if c["driver"] == "timing"]

    policies = []
    for p in list(B.POLICIES) + ["P4-A"]:
        ms = sorted(r["member_id"] for r in a["rows"] if r["policy"] == p)
        policies.append({"key": p, "label": POLICY_LABEL[p], "members": ms,
                         "budget_bp": {m: booking["budget_bp"][m] for m in ms if m in booking["budget_bp"]}})
    growth = {}
    for r in a["rows"]:
        if r["growth_practice"] and r["policy"] != "P4":
            growth.setdefault(r["growth_practice"], []).append(r["member_id"])

    return {
        "cells": len(cells),
        "over_cells": sum(1 for _, _, c in cells if c["driver"] != "no_gap" and c["gap_cents"] > 0),
        "under_cells": sum(1 for _, _, c in cells if c["driver"] != "no_gap" and c["gap_cents"] < 0),
        "drivers": drivers, "controls": controls, "control_cells": control_cells,
        "luck": luck, "luck_cells": luck_cells, "f2": f2, "timing": timing,
        "policies": policies, "growth_practice": growth,
        "seed": a["seed"], "seed_string": booking["seed_string"],
        "budget_range_bp": [B.BUDGET_BP[0], B.BUDGET_BP[-1]],
        "record_as_of": gu.AS_OF.isoformat(),
    }


def build(a):
    return {"grid.json": grid(a), "drills.json": drills(a), "drift.json": drift(a),
            "method.json": method(a)}
