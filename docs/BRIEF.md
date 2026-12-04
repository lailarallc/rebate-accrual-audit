# Brief: Accrual Math (working name)

Lane: Rebate & incentive payouts
Sequel to: Payout Math (payoutmath.lailarallc.com, repo lailarallc/rebate-payout-validator)
Proposed repo: lailarallc/rebate-accrual-audit (private; flip public at launch via /publish)
Author: Max, 2026-11-06. Status: draft for /ce -> clarify -> plan.

This brief is a process input, not a spec. The Code session clarifies, plans, and decides doctrine-derivable forks itself. Money, names, scope cuts, publishing, and credentials go to the owner.

---

## 1. Business question

Finance books a rebate accrual every quarter. The number comes from an estimate: last year's effective rate times this quarter's volume, a budget rate, or a flat percentage someone set in January. Nobody re-derives it from the program rules. At program year-end a true-up lands and the CFO learns the balance sheet was wrong for three quarters.

The question Accrual Math answers, per program, per quarter:

> The balance sheet says $X. The rules say $Y. The gap is $Z, in this direction, for this reason.

"The rules say $Y" is earned-to-date: apply the Galewick rulebook to actual volume as of the quarter cutoff. That is Payout Math's engine with an as-of date on it.

## 2. Fit

- CFO sequel to Payout Math. Payout Math asks "was the check right?" Accrual Math asks "was the liability right before the check existed?" Same universe, same rules, different reader.
- Practitioner anchor: real. Shawn's rebate experience is deep, so the "how finance actually books this" judgment calls are first-hand. Pin them in the brief as stated assumptions, not as facts about any employer.
- Hard guardrail: nothing mirrors any real employer or client. Galewick is already distance-by-construction; the booking policies below are drawn from ranges, not copied from anywhere.
- Deterministic. No probability, no forecast. Every number is reproducible from the seed and the rulebook.

## 3. What the data has to contain

Reuse Galewick Climate Systems wholesale: members, programs, tiers, eligibility rules, seeded transaction draw, published rulebook. Do not regenerate it.

New, seed-locked, drawn from ranges and pinned before results exist:

1. A quarter calendar over one program year (4 quarters; see open question 3 for 8).
2. Finance's booking policy per program. One of a small set of synthetic policies, assigned by seeded draw:
   - prior-year effective rate x actual quarter volume
   - flat budget rate set at program start
   - current-tier rate applied to all volume (no retro-tier lookback)
   - rulebook rate on total volume ignoring eligibility exclusions
3. Booked accrual per program per quarter, produced by applying that policy. Finance is not always wrong: at least one program per policy type must book within tolerance of earned, by construction, so the tool is honest both ways.
4. Gap driver classes, pre-registered (names are working, Code session may rename):
   - Tier crossing not anticipated (volume crossed a threshold mid-year; booked rate stale)
   - Retroactive tier not applied (rulebook pays the new rate on all volume; finance booked it only on the increment)
   - Ineligible volume accrued (products, members, or channels excluded by rule were counted)
   - Timing (volume recognised in the wrong quarter under the rulebook's cutoff rule)
   - Cap or floor ignored (program maximum or minimum not reflected)
   - No gap (booked within tolerance; the control is working)

Rates, thresholds, and policy mix are drawn once, before any view is built, and never tuned after results.

## 4. External anchors (pin with sources BEFORE data generation)

- ASC 606 variable consideration and consideration payable to a customer (the manufacturer's side: rebates reduce revenue and are accrued as earned, not as paid).
- IFRS 15 equivalent, for the one-line "this is how it reads outside the US."
- A public audit-firm or Big Four technical note on rebate accrual estimation and true-up timing.
- Trade or industry commentary on channel rebate accrual error being common (for the case study's framing, not for the numbers).

The Code session finds and pins these with URLs in docs/ANCHORS.md as step one of the plan. Rulebook math needs no external anchor; the rulebook is the anchor.

## 5. Views, each with a 30-second verdict

1. The verdict (landing). One number: total booked vs total earned across all programs for the latest closed quarter, the gap, and whether the books are over or under. One sentence under it in plain English. A CFO who has never seen Payout Math reads this and knows whether to keep scrolling.
2. Program x quarter grid. Rows are programs, columns are quarters. Each cell: booked, earned, gap, driver tag. Colour only for direction and magnitude. Sortable by gap.
3. Why the gap exists. One program, one quarter, drilled: the rulebook path that produced earned, the policy that produced booked, and the single driver class that explains most of the difference.
4. Drift over the year. Cumulative gap by quarter across the portfolio, with the true-up at program year-end as the last point. Verdict: "By Q3 the balance sheet was $X off and nobody had a reason to look."
5. Method and limits. What the tool assumes about finance's policy, what it does not model (cash timing, FX, multi-year programs), and the honest-both-ways statement: here are the programs where finance was right.

Static precompute. Every view is a rendered table or SVG from a JSON the build step writes. No live compute in the browser.

## 6. Gates, pre-registered

Readiness gate (must pass before any view is built):
- ANCHORS.md pinned with sources.
- Booking policies and driver classes frozen in docs/DESIGN.md with the seed recorded.
- Intent tests written and passing:
  - For each seeded driver class, the tool reports that class on at least one program-quarter.
  - At least one program per policy type shows "No gap."
  - Gaps occur in both directions (over-accrued and under-accrued) across the portfolio.
  - Earned-to-date for the final quarter equals Payout Math's full-year payout for the same program, to the cent. This is the one test that proves the engine is the same engine.
  - Re-running the build from the seed reproduces every number.

Design gate (must pass before the case study is written):
- Verdict view legible in 30 seconds to a CFO cold.
- No view requires reading Payout Math first.
- Design system compliance (lailara-frame).
- Honest-both-ways copy present in views 1 and 5.
- Guardrail review: no name, rate, structure, or phrasing that resembles any real employer or client.

Launch pattern after the design gate: tool live -> Max audits the live page -> case study at lailarallc.com/work/accrual-math (Max's copy, dash-free) -> grid card -> /publish -> profile README row with counted totals.

## 7. Reuse inventory

| Reuse | From | How |
|---|---|---|
| Galewick universe, rulebook, seeded draw | rebate-payout-validator | Import or vendor the generated dataset; do not fork the generator |
| Earned calculation engine | rebate-payout-validator | Add an as-of cutoff parameter; otherwise unchanged |
| Design system | lailara-frame | As-is |
| Static precompute + org deploy workflow | house pattern | As-is |
| Case study template, grid card, README row | lailara-website, profile repo | As-is |
| Brief -> /ce -> clarify -> plan | house process | This document is the input |

## 8. Open questions (owner decides where marked)

1. Name (owner). "Accrual Math" is the candidate to beat. Alternatives: Reserve Math, True-Up Math, Book Math, Earned Math. Domain follows the name: accrualmath.lailarallc.com.
2. Whose books. Default: Galewick's, as the payer. Rebates reduce Galewick's revenue. (Session decides unless it wants to flip to the recipient side, which changes the ASC anchor.)
3. Horizon. 4 quarters (one program year, cleaner true-up story) or 8 (shows the error repeating). Default 4; session may extend if the seeded draw already spans two years.
4. Policy granularity. One booking policy per program, or one policy for the whole company. Default per program; it makes the grid more interesting and the "finance was right here" cases possible.
5. Driver taxonomy. Keep the six classes above, or map onto Payout Math's existing defect classes where they overlap. Session decides and logs the fork.
6. Scope cut (owner). Monthly view is out unless it falls out of the quarterly build for free.

## 9. Estimate

1 to 2 weeks of Code sessions.

| Step | Time |
|---|---|
| /ce, clarify, plan, pin anchors | 1 day |
| Booking policies, driver classes, seeded generation, DESIGN.md frozen | 2 days |
| Engine as-of cutoff + intent tests passing (readiness gate) | 2 days |
| Five views, static precompute, deploy | 3 days |
| Design gate, Max audit, case study, grid card, /publish, README row | 2 days |

Fastest path to a first number on screen: view 1 only, after the readiness gate, at day 5.
