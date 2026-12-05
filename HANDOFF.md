# rebate-accrual-audit — Handoff Log

Session-by-session state. For durable choices see DECISIONS.md; for the arc see PLAN.md.

---

## 2026-12-05 (7) — Cold-read fixes in (R11); the re-run cold read still fails

**Did:**
- R11 is live (`1f37f79`): Max's reworded intro, moved under the stats so "above" is true.
- Findings 2–5 are applied, three of them corrected to the facts.
- 66 tests pass. Checked at 1440px and 375px.
- A fresh cold reader got the finding right: number, direction, and the cause, methods mostly
  over with one under. It still failed the page on jargon and on the "view N" pointers.

**State:** step 12 is open. `docs/design-gate.md` has the re-run findings and three questions for
Max: the pass bar, the test setup (the nav was left out of both runs), and the copy. The
case-study inputs were not listed, because the gate did not pass.

**Next:** Max rules. Then apply, re-run the cold read with a fresh agent, and close step 12.

---

## 2026-12-05 (6) — Max's views 2–5 audit applied; design gate run: 5 pass, cold read fails

**Did:** R10 applied (`3ba6dd0`, live on the preview):
- Direction hues now match Payout Math: over is Tokyo, under is Hong Kong.
- The view 2 legend is one rule.
- View 3 explains D005 from Table B2. It also explains why the install bonus Q3 gap exceeds the
  year. This was corrected to the data: only Q1 ran under. Flagged for Max.
- Max's seven sentences are in verbatim, with their figures rendered from the data.
- No `[MAX:` remains. 64 tests pass.

Then the design gate (`docs/design-gate.md`): five items pass; the 30-second cold read of view 1
fails, with five copy findings and a recommended fix for each.

**State:** step 12 is open on the cold read. Nothing was changed to pass it.

**Next:** Max rules on the cold-read fixes:
- Finding 1 is his intro sentence.
- Findings 2–5 are session copy, ready to apply on his word.

Then re-run the cold read. Then step 13 (README, `/pre-ship`). Stop before the case study.

---

## 2026-12-04 (5) — Max's view 1 fixes in; views 2–5 built and on the preview; stopped for Max's audit

**Did:** R9 applied: "29 of 84 quarters checked", chart title and subtitle split into separate
blocks, Max's direction sentence verbatim. Views 2–5 built as sections of the one page
(`web/src/lib/views/`), data from `scripts/views.py` via `build_site_data.py` (D18). Divergent
palette for direction everywhere (D16); drill and shading rules fixed before building (D17).
Found and corrected one gate-report sentence (D005's constant gap spans Tiers 3 and 4; no number
moved). Checked at 1440px and 375px: no page overflow, sort works, no console errors. 57 tests pass.

**State:** seven `[MAX: ...]` placeholders open (view intros 2–5, verdict sentences 2–4), pinned by
`tests/test_site.py`. The page is on the preview URL (D14).

**Next:** Max audits views 2–5 and writes the seven sentences. Then the design gate (PLAN step 12).

---

## 2026-12-04 (4) — Review applied; view 1 built and on a preview URL; stopped for Max's audit

**Did:** Step 6 independent review (PASS WITH FINDINGS, `docs/readiness-review.md`); every
response applied (R8), including the split of "Tier misjudged": 15 P2 cells are now "Stale
booking rate", D011 Q3 keeps "Tier misjudged". No number moved. View 1 built
(`scripts/build_site_data.py` -> `web/src/lib/data/verdict.json`, `web/` SvelteKit static, D13),
checked at 1440px and 375px, deployed to the Pages preview (D14). 46 tests pass.

**State:** View 1 shows the headline gap (+$42,660.03 at Q4 2025), Max's intro verbatim, booked /
earned / 29-of-84 no-gap stats, the program table, the `[MAX: direction sentence]` placeholder,
and the per-policy split. Headline line under the number is session copy (D15).

**Next:** Max audits view 1 and writes the direction sentence. Then view 2 (PLAN step 8). The
custom domain waits for launch (D14).

---

## 2026-12-04 (3) — Draw done; stopped at the readiness gate

**Did:** Owner rulings R5 (name: Reserve Math, reservemath.lailarallc.com) and R6 (D10–D12
approved, draw authorized). Reserve Math screen: CLEAR WITH NEAR-MISSES, two MED (pending/refused
"Reserve"-prefixed finance marks). View 1 copy placeholder logged in PLAN (Max writes it).
`scripts/book.py` committed before its first run, then drawn once. 29 tests pass.

**State:** `docs/readiness-gate.md`. All five drivers appear; 38 over / 17 under; every policy has
No gap cells. Portfolio over-accrued $42,660.03 at Q4. Independent review (step 6) not run.

**Next:** Owner reply on the gate, then PLAN step 6 (independent adversarial review), then view 1.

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
