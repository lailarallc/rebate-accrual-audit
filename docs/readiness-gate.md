# Readiness gate — first and only draw, 2026-12-04

`scripts/book.py` was committed as `833c093` ("not yet run") and is unchanged since. The draw
commit `533b528` followed 91 seconds later, so git alone cannot prove the order of commit and first
run; the session's record is that the code ran first after that commit. `tests/test_booking.py`
arrived with the results: the intent tests were pre-registered in prose (DESIGN section 8), not as
code (review F7). Drawn once from seed 954396015 per `docs/DESIGN.md` section 6. No drawn number has
changed since. Artifacts:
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
| Stale booking rate (renamed from Tier misjudged, R8) | 15 (all P2) |
| Tier misjudged | 1 (D011 Q3, P1) |
| Retroactive tier not applied | 15 |
| Growth bonus misjudged | 4 |
| Timing | 1 (install bonus Q1) |

## Where finance was right

- **Control rows (by construction):** D007 (P1), D006 (P2), D016 (P3), D002 (P4), all four
  quarters. Booked = earned rounded to $100.
- **By policy, unaided:** D014 and D019 (P1) all four quarters, D011 (P1) Q1, Q2, Q4, D015 (P1) Q2,
  D004 (P2) Q3. Not one rule explains them (review F6): D014 and D019 sat in one tier in both
  years; D011 Q2 changed tier and still landed inside the band; D015 Q2 is inside only because the
  always-booked growth bonus happened to match the growth earned that quarter.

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
   *Correction, 2026-12-04 (D18, no number moves):* "within a tier" is too narrow. D005 is Tier 3 in
   Q1 and Tier 4 from Q2 with the same gap, because Tier 4 is graduated above $327,600 in the
   rulebook too, so Tiers 3 and 4 share the Tier 3 shortfall.
2. **Timing is thin.** It is the driver on one cell. Ineligible claims dominate the install bonus
   from Q2. The class exists; it does not carry a story by itself.
3. **Two P1 rows are exactly right all year** (D014, D019, gaps of cents). Honest both ways, but
   those rows are right by a stable tier, not by a control. View 5 should say which is which.
4. **The year-end direction comes from the policy mix, not from the data (review F5).** P4 is over
   by construction (gross volume ≥ qualifying volume) and P3 is under by construction (graduated ≤
   retroactive). Q4 to-date gap by policy: P4 +$47,189.68, P2 +$15,727.00, P4-A +$9,205.00,
   P1 +$1,566.50, P3 −$31,028.15; total +$42,660.03. View 1 says this (Max's sentence) with the
   split underneath.
5. **In four cells the named driver does not explain the gap (review F2).** The attribution rule
   picks the correction with the smallest residual but does not require it to shrink the gap.
   Install bonus Q2: gap +$820.00, driver ineligible volume, residual −$1,180.00. D010 Q2–Q4: gaps
   −$429.22 / −$209.46 / −$397.10, driver retroactive not applied, residuals +$458.03 / +$677.79 /
   +$490.15 (an always-booked growth bonus offsets the retroactive shortfall). The rule is not
   changed after the draw; view 5 discloses these cells and view 3 does not drill them.

## How much the intent tests can prove (review F3)

| Test | Can it fail on this design? |
|---|---|
| Every driver class appears | Only for growth (drawn) and timing (one cell). Stale booking rate (P2), retroactive (P3) and ineligible (P4) are guaranteed by the policy mechanics |
| No gap per policy | Guaranteed by the control rows; P3 and P4 have No gap cells only there |
| Both directions | Guaranteed: P4 is always over, P3 always under |
| Control rows book earned rounded to $100 | True by construction |
| Earned matches the engine artifact | Circular: book.py reads that artifact |
| Year-end adjustment reverses the Q4 gap | Restates the code's formula |
| Reproducible from seed | Proves determinism, not correctness |
| Engine identity (D4) | Can fail: compares to Payout Math's published results |
| Formula and draw-order tests (`tests/test_formulas.py`, added after the review) | Can fail: each re-derives a value from DESIGN and raw CSVs; each was mutation-checked |
