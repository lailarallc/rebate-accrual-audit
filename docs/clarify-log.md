# Clarify log: brief vs. the Galewick universe

Session 2026-12-04. Input: `docs/BRIEF.md`. Checked against `lailarallc/rebate-payout-validator`
at `75d6315` (origin/main): `rules/galewick-program-rules.md` v1.1, `rules/parameters.json`,
`scripts/validate.py`, `data/*.csv`, `build/results.json`, DECISIONS.md.

## What the universe actually is

- **Two programs, not many.** Part A, Contractor Install Bonus (42 contractors, 1,235 claims,
  per-unit bonus by install date). Part B, Distributor Volume Rebate (20 distributors, 80
  distributor-quarters).
- **Part B resets every quarter (B2.1, B4.2).** Each quarter is measured on its own; tiers do not
  carry. There is no annual volume, no mid-year threshold, and no year-end true-up inside the rules.
  Rebates are paid within 60 days after quarter end (B6.2).
- **No caps or floors anywhere.** No program maximum, no per-member maximum, no minimum payment.
  The only "floor" is Tier 1 at 0%.
- **Part A earns on the install date (A2.2), claimed up to 60 days later (A4.1).** Installs late in
  a quarter are claimed in the next one. This is where real timing error lives.
- **Payout Math publishes paid, not earned, as its headline.** $521,804.21 is total paid. Earned is
  per record. Paid − over + under = $511,543.76, plus the earned value of 5 claims still in
  process on the 2026-02-27 as-of date (C0), which Payout Math skips.
- **2024 data exists only as Part B quarterly baselines (Table B3).** No 2024 install-bonus data.

## Where the brief and the universe disagree

| # | Brief says | Universe says | Resolution |
|---|---|---|---|
| 1 | "Per program" policy; one program per policy type books within tolerance | Two programs. Four policies need at least four rows | Row = one member agreement: 20 distributor rebates + the install bonus program = 21 rows. DECISIONS D2 |
| 2 | Driver "tier crossing not anticipated (crossed mid-year)" | Tiers are quarterly; no mid-year crossing | Redefine at quarter grain: booked rate reflects a different tier than the quarter's volume earned. DECISIONS D5 |
| 3 | Driver "cap or floor ignored" | Rulebook has no cap or floor | **Owner question.** Brief also says reuse the rulebook wholesale. Two instructions conflict |
| 4 | Engine test: final-quarter earned = "Payout Math's full-year payout" | Payout Math's full-year figure is paid, which includes 129 defects | Test against Payout Math's per-record earned, reconciled to its published paid/over/under. DECISIONS D4 |
| 5 | "True-up at program year-end" | Part B settles quarterly; Part A has no year-end settlement | True-up = full-year earned vs. cumulative booked, as Galewick's year-end close. DECISIONS D6 |
| 6 | "Prior-year effective rate" policy | 2024 exists for Part B only | Part B: rulebook applied to Table B3. Part A: policy not eligible for the install bonus row. DECISIONS D7 |
| 7 | "Add an as-of parameter to the engine" | Engine lives in a public repo that deploys on push | Vendor engine and data at a pinned SHA; extend here; never edit Payout Math. DECISIONS D3 |

## Brief open questions (section 8)

| Q | Owner? | Status |
|---|---|---|
| 1 Name | Owner | **Open** |
| 2 Whose books | Session | Decided: Galewick's, as payer. D1 |
| 3 Horizon | Session | Decided: 4 quarters. The draw spans 2025 only. D1 |
| 4 Policy granularity | Session | Decided: per row. D2 |
| 5 Driver taxonomy | Session | Decided: keep the accrual classes, cross-reference Payout Math's. D5 |
| 6 Monthly view | Owner | Brief's own rule applies: out, because it is not free (booking is quarterly, Part B has no monthly measurement). Confirm |

## New questions the brief did not ask

- **Tolerance band for "No gap."** A dollar or percentage band. Owner-class (bands).
- **Cap/floor class.** See row 3.
