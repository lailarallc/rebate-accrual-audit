# Design gate (PLAN step 12) — 2026-12-05

Run on the live preview, https://reservemath.pages.dev, at commit 3ba6dd0 (R10 applied).
Result: **5 of 6 pass. The cold read of view 1 fails.** Step 12 stays open.

**Final result (Max, R12, 2026-12-09): 6 of 6 pass. Step 12 is closed.** See the ruling at the end.

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | 30-second cold read of view 1 | **FAIL** | A fresh agent, no context, given view 1's text only. It got the number and direction right ($42,660, 8.3% over), but the cause came out as "mixed methods, mostly over", and it flagged terms that need outside context (below). |
| 2 | No view needs Payout Math | PASS | Payout Math is named twice, both in view 5 as provenance (the rules engine is reused unchanged; its tests). No figure or step depends on having read it. |
| 3 | Frame compliance | PASS | lailara-frame v1.5.1 header linking lailarallc.com and the standard dark footer; 1200px container; design-system tokens only. Direction hues now match Payout Math (R10). At 1440px and 375px: no page overflow, wide tables scroll inside their box, no console errors. `noindex, nofollow` set while on the preview. |
| 4 | Honest both ways, views 1 and 5 | PASS | View 1: "29 of 84 … There, the estimate held." Max's direction sentence says the sign was luck of the mix. View 5: "Where finance was right" is its own full section, with control and by-method counts. |
| 5 | Guardrail review | PASS | The real company name the brief's guardrail lines carried (D9) is in no tracked file and not in the built page (scripted check, printed counts only). Universe and rulebook are vendored at 75d6315 and unchanged. Booking methods are drawn from ranges (DESIGN). |
| 6 | Name screen | PASS | Reserve Math screened 2026-12-04 (`docs/name-screen.md`, R5). Owner-ruled. No new names this arc. |

## Cold-read findings (item 1), with the recommended fix

The reader's words are quoted. A fix that touches Max's verbatim copy is his to make.

1. **"Finance already has a name for this number: the rebate reserve."** The reader could not
   tell whether "this number" meant $42,660 or $554,294. This is Max's intro sentence.
   Recommendation: Max rewords it so it points at the booked balance.
2. **"29 of 84 quarters checked."** The 84 is not explained in view 1; it is 21 programs × 4
   quarters, which view 2 says. Recommendation: add "(21 programs, four quarters each)" to the stat
   label. That is session copy.
3. **"one agreement per method was booked to the rules by finance's own review"** read as jargon.
   It is session copy in the footnote. Recommendation: "In each method, finance booked one
   agreement exactly as the rules say."
4. **"before the year-end adjustment"** is undefined in view 1. View 4 defines it. Recommendation:
   "before the year-end correction to actual," or a pointer to view 4.
5. **The method bar labels** ("without the retroactive lookback", "exclusions ignored") are not
   defined in view 1. Views 3 and 5 define them. Recommendation: a one-line pointer under the
   chart ("Each method is worked through in view 3"), not definitions in view 1.

Not acted on: the reader also asked what "Reserve Math" is. It is the product name in the eyebrow
and the intro already says what it does.

No number, rule or band moved. Nothing above was changed to pass the gate.

---

## Cold read re-run — 2026-12-05, after R11 (`1f37f79`)

A fresh agent that had not seen the first attempt ran the same prompt. It read view 1's text as
deployed, with the same model as the first run. **Result: FAIL.** Step 12 stays open.

**What it got right:** the number, the direction and the cause: "$42,660 (about 8.3%) higher than
the program rules say was earned, mostly because finance's estimating methods overshoot, with one
method undershooting." That matches the page's finding. The first run also got the finding right.
Both failed on terms, not on the finding.

**Stumbles, quoted from the reader:**
1. "View 5 defines each method" / "View 3" / "view 4": these read as views it had not seen. On
   the page, the next thing under view 1 is a numbered nav ("2 · Every quarter" … "5 · Method and
   limits"). The reader was given view 1's text only, without the nav, in both runs. Two of these
   pointers were added by R11.
2. "Reserve Math" is never defined. It is the product name in the eyebrow; the intro says what it
   does. The first run raised the same point.
3. The "29 of 84" stat reads as cluttered, and "the estimate held" is unclear. R11 lengthened the
   label.
4. "booked to the rules" and "before the year-end correction to actual" read as jargon.
5. "Earned" versus "booked" is never plainly defined.
6. "Every claim received in the quarter, eligible or not" is unclear.

**What Max has to rule on (nothing changed; the gate is not re-scored):**
- **The pass bar.** The gate's wording is "a cold reader gets the finding right in 30 seconds
  without outside knowledge". Both readers got the finding right, and both failed the page on
  jargon. Whether jargon alone fails the gate is Max's ruling, not this session's.
- **The test setup.** Both runs omitted the nav that sits under view 1. Showing it is a change to
  the test, so it is also his call.
- **The copy.** If the bar is no stumbles, the candidates are a plain definition of booked vs
  earned in view 1, a shorter stat label, and renaming the method labels. The labels are frozen
  in DESIGN; changing them would be a ruling.

---

## Max's ruling — R12: the cold read PASSES

**Item 1 result: PASS.** The gate is "a cold reader gets the finding right in 30 seconds without
outside knowledge". Both readers got the number, the direction and the cause right, so the
finding was read correctly. The jargon stumbles above are copy defects, not a gate failure. Max's
copy fixes were applied after the ruling (R12, a to f). They did not decide the result. There is
no third cold-read run.

**Test setup, from now on:** a cold read of view 1 includes the numbered nav that sits under it
("2 · Every quarter" … "5 · Method and limits"). The "view N" pointers in view 1 are read against
that nav.

**Method labels** stay as frozen in DESIGN. Glosses under a label are allowed; renames are not.

Gate result: **6 of 6 pass.** No number, rule, band or label moved.
