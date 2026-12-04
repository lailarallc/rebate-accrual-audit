# rebate-accrual-audit — Handoff Log

Session-by-session state. For durable choices see DECISIONS.md; for the arc see PLAN.md.

---

## 2026-12-04 (2) — Steps 1–4 done; stopped for Max's review

**Did:** Logged owner rulings R1–R4 and forks D10–D12. Name screen (`docs/name-screen.md`):
CLEAR WITH NEAR-MISSES, one MED (Accrual, Inc.). Pinned anchors (`docs/ANCHORS.md`). Vendored
Payout Math at 75d6315 with a hash manifest. Built `scripts/earned.py` (as-of earned from
Payout Math's unchanged engine). 15 tests pass. Froze `docs/DESIGN.md` (policies, growth
practice, control rows, tolerance, seed 954396015, draw order, attribution, intent tests).

**State:** Earned to date (`build/earned.json`): portfolio Q4 $511,633.76 = Payout Math paid −
over + under + $90.00 earned on in-process claims. Nothing drawn. No views.

**Next:** On Max's sign-off and the owner's name ruling, PLAN step 5: `scripts/book.py` runs the
draw in DESIGN section 6 order, then the intent tests.

---

## 2026-12-04 — Project initialized; plan written; waiting on owner

**Did:** Created the repo (private, lailarallc). Copied the brief to `docs/BRIEF.md`. Checked the
brief against Payout Math at `75d6315` (`docs/clarify-log.md`). Logged eight forks (DECISIONS
D1–D8). Wrote PLAN.md.

**Next:** On the owner's reply, PLAN step 1: pin anchors in `docs/ANCHORS.md`.
