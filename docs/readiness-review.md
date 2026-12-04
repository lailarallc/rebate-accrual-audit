# Readiness review (PLAN step 6) — 2026-12-04

Independent adversarial review by a fresh agent that had not seen the draw. It worked read-only and
recomputed everything with its own code. Scope: DESIGN.md vs. book.py, independent recompute,
gate-report numbers, test strength, git order, engine identity, realism, guardrail.

**Verdict: PASS WITH FINDINGS.** book.py matches DESIGN.md wherever a number depends on it. An
independent recompute matched all 84 cells to the cent, and the draw matched too. Every number in
`docs/readiness-gate.md` matches the artifacts. Git order is clean. No finding needs a re-draw.

The session spot-checked F2 against `build/accruals.json` and confirmed it: D010 Q2 has a gap of
−$429.22 and a residual of +$458.03; install bonus Q2 has a gap of +$820.00 and a residual of
−$1,180.00.

## Findings

| ID | Sev | Finding | Proposed response (not applied; owner decides) |
|---|---|---|---|
| F1 | HIGH | "Tier misjudged" is mostly the wrong label. 15 of its 16 cells are P2 budget-rate rows that stayed in Tier 2 all year; budget rates of 2.25% and 2.75% are no tier's rate. Its one P1 cell (D011 Q3) is caused by a blended annual rate, not a tier change. | Rename the class, for example to "Stale booking rate" (a rate not re-derived from the quarter's tier). The brief allows renaming classes (section 3.4). No number moves. |
| F2 | MED | In 4 cells, applying the named driver's correction makes the gap bigger: install bonus Q2 and D010 Q2–Q4. Attribution picks the smallest residual but never requires the gap to shrink. | Disclose in the gate report and in view 5. View 3 does not drill these cells. Changing the attribution rule now would be post-hoc, so not proposed. |
| F3 | MED | Several intent tests are guaranteed by construction: P3 is always under, P4 always over, and P3/P4 No gap cells come only from control rows. Some tests are circular (earned vs. the artifact book.py reads; the year-end formula). | Say so in the gate report, test by test. The tests can only genuinely fail on growth and timing. |
| F4 | MED | No test pins the booking formulas (P1 r24, P2, G-always, P4 on GV, P4-A) or the draw order against DESIGN. Correctness today rests on this review. | Add hand-computed golden tests for each formula and a draw-order test. No number moves. |
| F5 | MED | The gate report presents "over-accrual" as a finding. It is mostly set by policy mechanics. Q4 to-date by policy: P4 +$47,189.68, P2 +$15,727.00, P4-A +$9,205.00, P1 +$1,566.50, P3 −$31,028.15. | Restate the direction as a result of the policy mix, with this breakdown. |
| F6 | LOW | "A prior-year rate is right when the tier didn't move" is contradicted: D011 Q2 moved tier and is No gap; D011 Q3 kept its tier and has a gap; D015 Q2 is No gap by a growth coincidence. | Correct the sentence. |
| F7 | LOW | "Committed before its first run" cannot be proven from git (91 seconds apart). test_booking.py arrived with the results; the intent tests were pre-registered as prose only (DESIGN section 8). | Reword to what git shows. |
| F8 | LOW | Two Part A choices DESIGN doesn't state. (a) P4-A books $0 on claims whose claimed model is not in Table A1 (68 claims), so DESIGN's "eligible or not" really means after an A2.1 test. (b) The ineligibility correction keeps full amounts on A8 claims that earn 25%. | Record both in DESIGN as clarifications of what was built, dated after the draw. |
| F9 | LOW | The tolerance uses `abs(earned)` where DESIGN says `earned`. No effect: earned is never negative. | Note in DESIGN. |
| F10 | LOW | Q4 earned excludes late-December installs claimed after the 2026-02-27 as-of date but still within 60 days. | One line in view 5's limits. |
| F11 | LOW | The gate report still says the review was NOT RUN. | Updated in this commit to point here. |

## Verified clean

1. Seed, shuffle, deal, control choice, budget and growth draws follow DESIGN section 6 exactly.
2. 0 mismatches across 80 Part B and 4 Part A cells, booked and earned.
3. Every count and total in the gate report.
4. 29 tests pass.
5. Git order: ANCHORS (`1a69eed`) and DESIGN (`728b791`) precede book.py (`833c093`) and the
   artifacts (`533b528`); book.py is unchanged since `833c093`.
6. Engine identity: $521,804.21 − $17,596.94 + $7,336.49 + $90.00 = $511,633.76. The $90 is
   A001229 (GW-FG96, installed 2025-12-22).
7. Guardrail: the redacted employer name appears in no commit on any ref.
