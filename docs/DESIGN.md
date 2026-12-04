# DESIGN — frozen 2026-12-04, before any booking data exists

Status: **FROZEN** pending Max's review. Nothing in this file is drawn yet; the draw runs in PLAN
step 5, in the order below, once. After that, nothing here changes because of a result. A change
found necessary in review is logged in DECISIONS as a design change with its reason, before the
draw, or, after the draw, as a disclosed deviation with the population it moves.

Sources: rulebook = `vendor/payout-math/rules/galewick-program-rules.md` (v1.1); anchors =
`docs/ANCHORS.md`; forks and rulings = DECISIONS D1–D10, R1–R4.

---

## 1. Rows, programs, quarters

- **Programs (top level, D10):** Distributor Volume Rebate (Part B) and Contractor Install Bonus
  (Part A).
- **Rows:** 20 distributor rows under Part B (D001–D020); one row for Part A (the program itself).
- **Quarters:** Q1–Q4 2025. Activity is dated by invoice or credit date (Part B, B2.1) and by
  install date (Part A, A2.2).
- **Earned:** `build/earned.json`, Payout Math's engine unchanged (D3, D4, D8).

## 2. What is compared

- **Cell (row × quarter):** booked in the quarter vs. earned in the quarter. Gap = booked − earned.
  Positive = over-accrued; negative = under-accrued.
- **Balance-sheet gap at a quarter end:** cumulative booked − cumulative earned. Payments reduce the
  booked liability and the true liability by the same amount, so they cancel; the misstatement is
  the cumulative accrual gap. View 1 and view 4 use this figure.
- **Year-end adjustment (D6):** full-year earned − cumulative booked through Q4, booked at Galewick's
  year-end close. It is compared to earned, never to paid.
- **Money:** integer cents. Every computed booked amount is rounded down to the cent (as rulebook
  B6.3 does for earned). No floats.

## 3. Tolerance (owner ruling R3)

> A cell is **No gap** when |booked − earned| ≤ max(2% × earned, $50.00).

- Computed in cents: `abs(gap) * 50 <= earned` or `abs(gap) <= 5000`.
- Applied to every cell. Stated in these words in view 5.

## 4. Booking policies

Each policy is a way of skipping ASC 606-10-32-14's "update each period" step (ANCHORS A1). None
is drawn from any real company's practice. Notation: QV = the quarter's qualifying volume under
B3 (Table B1 purchases dated in the quarter minus Table B1 returns credited in the quarter);
GV = gross invoiced volume (all lines, including parts, accessories, controls and freight, before
return credits); RB(v, t) = the rulebook B4 amount on volume v at tier t with Table B2's method;
GB = the rulebook B5 growth amount.

| Policy | Name | Booked rebate (before growth) |
|---|---|---|
| P1 | Prior-year effective rate | QV × r24, where r24 = Σ_q RB(BL_q, tier(BL_q)) / Σ_q BL_q over the row's four 2024 baselines (Table B3; D7). Integer division, rounded down. |
| P2 | Flat budget rate | QV × r_b, where r_b is drawn once per row at program start (section 6). |
| P3 | Current tier, no retroactive lookback | The tier the quarter's QV reaches is identified correctly, but each tier's rate is applied only to the volume inside that tier's band (fully incremental). Tier 2–3 quarters under-accrue the volume below the threshold. |
| P4 | Rulebook on total volume | RB(GV, tier(GV)), plus growth tested on GV. Ineligible lines and unnetted returns are accrued. |

**Growth practice (drawn per Part B row, section 6), added to P1–P3:**

| Practice | Booked growth |
|---|---|
| G-test | GB on QV, hurdle tested against Table B3 (correct) |
| G-always | 0.75% × QV every quarter, hurdle never tested |
| G-never | $0 every quarter |

P4 rows test growth on GV (part of P4's single error), regardless of growth practice.

**Part A (the install bonus row) is P4-A, assigned, not drawn.**

- Booked in quarter Q = the Table A1 full amount, at the install-date rate, for every claim
  **received** in Q, eligible or not (no A1, A3, A4, A5, A6, A7 or A8 test).
- **Why assigned (fork D11):** at a quarter end finance can see only claims in hand; an install not
  yet claimed is invisible to it. Every practicable Part A booking works from received claims, so
  this is the only realistic policy for the row. P1 is unavailable (no 2024 install data, D7); a
  budget rate would be a second invention with no data basis. Its errors are the timing driver
  (installs in Q claimed after Q, or claims received in Q for earlier installs) and the
  ineligible-volume driver.

## 5. "Finance was right" by construction — the control rows

- For each of P1–P4, one Part B row assigned that policy is drawn as a **control row** (section 6).
- Its booked amount in every quarter = earned, rounded half-up to the nearest $100 (finance books
  round journal entries). The rounding error is at most $50, so the cell is always within the R3
  band. The page says why: finance's quarter-close review caught that policy's error on that
  agreement and booked the rules. This is the "No gap: the control is working" case.
- Any other cell that lands inside the band through its policy is also tagged No gap. Nothing is
  steered toward or away from that.

## 6. The draw (PLAN step 5; not yet run)

- **Seed string:** `galewick-climate-systems/program-year-2025/accrual-booking`
- **Seed:** SHA-256 of the seed string, as an integer, mod 2^32 = **954396015**. Derived, not chosen.
- **Generator:** Python `random.Random(954396015)`. One stream, consumed in exactly this order:
  1. **Policy assignment.** Shuffle the sorted distributor IDs (`rng.shuffle`), then deal
     round-robin into P1, P2, P3, P4: five rows each.
  2. **Control rows.** For P1, P2, P3, P4 in that order: `rng.choice` over that policy's rows,
     sorted by ID.
  3. **Budget rates.** For each P2 row in ID order: `rng.choice` over 1.50%–3.50% in 0.25-point
     steps (9 values). Basis: CITE 2–4% tier-rate examples (Hyperbots, in Payout Math's anchors),
     widened half a point each side, STRUCTURAL.
  4. **Growth practice.** For each Part B row in ID order: `rng.choices` over G-test / G-always /
     G-never with weights 2 / 1 / 1. Basis: STRUCTURAL (most finance teams test a stated hurdle;
     the two failure modes split evenly). Drawn for every row, including P4 and control rows, so
     stream consumption does not depend on any earlier draw's value.
- **Output:** `build/booking.json` (the draws) and `build/accruals.json` (booked, earned, gap,
  band, driver per cell; subtotals; cumulative). Both byte-stable on re-run.

## 7. Driver classes and attribution

Each class names one booking error. Each cites the rule it breaks and the Payout Math defect class
it echoes (D5).

| Driver | Rule | Echoes | Produced by | Correction used for attribution |
|---|---|---|---|---|
| Tier misjudged | B4.1, B4.2 | #12, #17 | P1, P2 | Replace the booked rate with RB(QV, tier(QV)) |
| Retroactive tier not applied | B4, Table B2; A3 | #13 | P3 | Replace the incremental amount with RB(QV, tier(QV)) |
| Ineligible volume accrued | B3.2, B3.3; A2.1, A1–A7 | #14, #16, #7 | P4, P4-A | Part B: replace GV with QV. Part A: drop claims the rules do not pay |
| Timing | A2.2, A4.1 | — | P4-A | Replace received-date basis with install-date basis |
| Growth bonus misjudged | B5.1, B5.2 | #15 | G-always, G-never, P4 | Replace booked growth with GB on QV |
| No gap | — | — | any | Cell inside the R3 band |

**Attribution rule (deterministic):** for a cell outside the band, apply each available correction
alone and recompute the gap. The driver is the correction that leaves the smallest |gap|. Ties go
to the earlier row of the table above. The residual after that correction is shown in view 3 as
"other". A control-row cell is always No gap.

**"Tier misjudged" note:** the brief's "tier crossing not anticipated (mid-year)" cannot occur,
because Galewick's tiers reset each quarter (B4.2). At quarter grain the same error is a booked rate
that reflects a different tier than the quarter's volume earns. ASC 606 Example 24 (ANCHORS A3) is
the pattern.

## 8. Intent tests (readiness gate, brief section 6)

1. Every driver class in section 7 other than No gap is the attributed driver on at least one cell.
2. Every policy P1–P4 has at least one No gap cell. (Control rows guarantee it; the test proves it.)
3. Cells over-accrued and cells under-accrued both exist.
4. Engine identity (D4), already passing.
5. A fresh run from the seed reproduces `build/booking.json` and `build/accruals.json` byte for
   byte.
6. Rows sum to program subtotals; programs sum to the portfolio; cumulative = running sum (D10).

**If test 1 or 3 fails on the first draw:** that is a gate failure, disclosed at full size and
brought to the owner. No re-seed, no range change, no re-weighting to make a class appear.

## 8a. Clarifications after the draw (2026-12-04, review F8, F9; no number changes)

These record what was built where this file's words were looser than the code. Each was confirmed
by the independent review's recompute.

- **P4-A and Table A1 (F8a).** "Eligible or not" means no A1, A3–A8 test. A claim whose *claimed*
  model is not in Table A1 has no Table A1 amount, so P4-A books $0 for it (68 of 1,235 claims).
  The #7 echo cited for Part A therefore never occurs.
- **Part A ineligibility correction (F8b).** "Drop claims the rules do not pay" keeps the full
  Table A1 amount on A8 claims that earn 25%. The 75% difference stays in the residual.
- **Tolerance (F9).** The code compares against |earned|. Earned is never negative, so this is the
  same rule.
- **Rename (owner ruling R8).** In section 7, the class produced by P2 is **Stale booking rate**
  (a budget rate not re-derived from the quarter's tier); P1 keeps **Tier misjudged**. Attribution
  order: tier misjudged, stale booking rate, retroactive, ineligible, timing, growth. Only one of
  the first two is available on any row, so no tie changed.
- **Attribution limit (F2).** The rule does not require the chosen correction to shrink the gap.
  Four cells are like that; they are disclosed, and the rule is not changed after the draw.

## 9. Feasibility facts looked at before freezing (structure only, no policy scored)

Read from the vendored data on 2026-12-04, to check the policies can behave as described. No
booked amount was computed.

- Ineligible lines plus returns are 5.6% to 24.8% of qualifying volume (median 14.8%). So P4 is
  never inside a 2% band on its own, and needs its control row.
- 63 of 80 distributor-quarters sit in the same tier as the prior quarter (Q1 against the 2024 Q4
  baseline). So a prior-year rate (P1) will often sit on the right tier; P1's errors are expected to come mostly from tier changes and growth.
- 9 of 80 distributor-quarters earn the growth bonus.
- All 20 distributors were enrolled before 2025 (B1 never zeroes a quarter).
