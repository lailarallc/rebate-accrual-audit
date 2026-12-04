# rebate-accrual-audit (working name: Accrual Math)

Tier: Heavy

Sequel to Payout Math (`lailarallc/rebate-payout-validator`). Per Galewick program, per quarter of
program year 2025, it compares the rebate accrual finance booked against what the Galewick
rulebook says was earned to date, and names the one driver that explains the gap.

**Business question:** The balance sheet says $X. The rules say $Y. The gap is $Z, in this
direction, for this reason.

Input brief: `docs/BRIEF.md` (process input, not a spec). Clarification record:
`docs/clarify-log.md`. State files: PLAN.md, HANDOFF.md, DECISIONS.md, FAILURES.md. Read PLAN.md
and HANDOFF.md at session start.

## Stack (planned; confirm in DECISIONS before adding anything)

- Python, stdlib only, every script run with `python -I` (house pattern from Payout Math).
- Static precompute: the build writes JSON; the page renders tables and SVG from it. No live
  compute in the browser.
- Front end and deploy: the house static pattern and the org deploy workflow, styled with
  lailara-frame. Read the Lailara design system before any UI code.

## Integrity rules (pre-registered; do not relitigate)

- The Galewick universe and rulebook are vendored from Payout Math at a pinned commit, verified by
  hash. Never regenerate, re-draw, or hand-edit them here. Never edit the Payout Math repo from here.
- Booking policies, their parameters, the tolerance, and the driver classes are drawn or frozen
  once, in `docs/DESIGN.md`, with the seed recorded, before any view exists. Never tuned after
  results.
- Seeds are derived (SHA-256 of a fixed string, mod 2^32), not chosen.
- Every number on the page and in the README is artifact-fed. Breakdowns sum to verdicts.
- Honest both ways: the page shows where finance was right, at full size.
- Bad news at full size. A failed gate or bound is disclosed, not tuned.
- Names are owner-class. Any new name is screened against real businesses.
- Guardrail: nothing mirrors any real employer, client, or program. Booking policies are synthetic,
  drawn from ranges.

## Fork policy

Decide doctrine-derivable forks, log them in DECISIONS.md, flag them for Max. Bring the owner only
money (dollar amounts and bands), names, scope cuts, publishing or visibility, and credentials.
