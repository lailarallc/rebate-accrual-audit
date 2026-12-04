# Readiness gate — first and only draw, 2026-12-04

Code committed before its first run (`833c093`, "not yet run"); drawn once from seed 954396015 per
`docs/DESIGN.md` section 6. Nothing was changed after seeing results. Artifacts:
`build/booking.json`, `build/accruals.json`. Tests: 29 pass (`python -I -m unittest discover -s tests`).

## Gate checklist (brief section 6)

| Item | Result |
|---|---|
| ANCHORS.md pinned with sources | PASS (`1a69eed`, before the draw) |
| Policies and driver classes frozen in DESIGN.md with seed | PASS (`728b791`, before the draw) |
| Every driver class reported on at least one cell | PASS: all five |
| At least one No gap per policy | PASS: P1 16, P2 5, P3 4, P4 4 cells |
| Gaps in both directions | PASS: 38 over, 17 under |
| Engine identity to the cent (D4) | PASS |
| Re-run from seed reproduces every byte | PASS |
| Independent adversarial review (PLAN step 6) | PASS WITH FINDINGS — `docs/readiness-review.md` |

## The draw

| Policy | Rows (control in bold) |
|---|---|
| P1 prior-year rate | **D007**, D011, D014, D015, D019 |
| P2 budget rate | D001 (2.75%), D004 (3.25%), **D006** (1.50%), D009 (2.75%), D013 (2.25%) |
| P3 no retroactive lookback | D003, D005, D010, **D016**, D020 |
| P4 rulebook on total volume | **D002**, D008, D012, D017, D018 |
| P4-A (assigned, D11) | install bonus |

Growth practice: G-test 15 rows; G-always 3 (D010, D015, D017; D017 is P4, where growth practice
has no effect); G-never 2 (D013, D014).

## Drivers (84 cells)

| Driver | Cells |
|---|---|
| No gap | 29 |
| Ineligible volume accrued | 19 (P4 rows 16, install bonus 3) |
| Tier misjudged | 16 |
| Retroactive tier not applied | 15 |
| Growth bonus misjudged | 4 |
| Timing | 1 (install bonus Q1) |

## Where finance was right

- **Control rows (by construction):** D007 (P1), D006 (P2), D016 (P3), D002 (P4), all four
  quarters. Booked = earned rounded to $100.
- **By policy, unaided:** D014 and D019 (P1) all four quarters, D011 (P1) Q1, Q2, Q4, D015 (P1) Q2,
  D004 (P2) Q3. A prior-year rate is right when the tier didn't move.

## Totals (artifact: `build/accruals.json`)

| | Booked to date Q4 | Earned to date Q4 | Gap |
|---|---|---|---|
| Distributor Volume Rebate | $429,963.79 | $396,508.76 | +$33,455.03 over |
| Contractor Install Bonus | $124,330.00 | $115,125.00 | +$9,205.00 over |
| Portfolio | $554,293.79 | $511,633.76 | +$42,660.03 over |

Cumulative portfolio gap: Q1 +$1,109.81, Q2 +$15,914.95, Q3 +$33,416.96, Q4 +$42,660.03. The
install bonus is under-accrued through Q2 (−$4,550.00, −$3,730.00 cumulative) and over from Q3.

## Findings for the reviewer (disclosed, not tuned)

1. **P3 gaps are constant by quarter.** D003 and D005 show −$3,344.25 every quarter; D020
   −$887.25. That is the arithmetic: the gap between retroactive and graduated rates is fixed within
   a tier ($163,800 × 3.25% − $113,100 × 1.75% at Tier 3; $50,700 × 1.75% at Tier 2). A reader may
   read it as synthetic. View 3 should explain it rather than hide it.
2. **Timing is thin.** It is the driver on one cell. Ineligible claims dominate the install bonus
   from Q2. The class exists; it does not carry a story by itself.
3. **Two P1 rows are exactly right all year** (D014, D019, gaps of cents). Honest both ways, but
   those rows are right by a stable tier, not by a control. View 5 should say which is which.
4. **The portfolio verdict is over-accrual.** 38 of 55 gap cells are over. The brief's framing
   ("the CFO learns the balance sheet was wrong") holds; the direction is over, not under.
