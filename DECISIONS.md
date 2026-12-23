# rebate-accrual-audit — Decisions Log

Permanent record of choices that should survive session turnover. If a decision is reversed,
strike it through and add the replacement below; don't delete.

Entries marked **[fork, for Max]** were decided by the session under the global fork policy and
are flagged for after-the-fact review. Evidence for each is in `docs/clarify-log.md`.

---

## Architecture & Pipeline

### 2026-12-04 — D1. Galewick's books, four quarters of 2025. [fork, for Max]
- **Decision:** Model the payer's side (Galewick, the manufacturer). Horizon is Q1–Q4 2025.
- **Why:** Brief default for Q2 and Q3. Galewick's own revenue is what rebates reduce (ASC 606
  consideration payable to a customer, including a customer's customer, which covers installing
  contractors). The seeded draw covers 2025 only; 2024 exists only as Part B baselines, so 8
  quarters would mean generating a new year, which the brief forbids.
- **Scope:** global.

### ~~2026-12-04 — D2. A "program" row is one member agreement: 21 rows.~~ Superseded by D10 (grain kept, hierarchy added). [fork, for Max]
- **Decision:** The grid has 20 distributor volume-rebate rows (Part B, one per distributor) and one
  contractor install-bonus row (Part A, pooled). Booking policy is drawn per row.
- **Why:** Galewick runs two programs. The brief needs at least one row per policy type booking
  within tolerance (4 policies) plus every driver class seeded; two rows cannot hold that.
  Finance accrues distributor rebates per agreement in practice, so per-distributor rows are the
  natural grain. Brief Q4 default (per program, not company-wide) is kept at this grain.
- **Scope:** grid, policies, intent tests.
- **Do not:** split Part A by contractor. It is one program with one liability.

### 2026-12-04 — D3. Vendor Payout Math at a pinned commit; never edit it from here. [fork, for Max]
- **Decision:** Copy `rules/galewick-program-rules.md`, `rules/parameters.json`, `data/*.csv`, and
  `scripts/validate.py` from `lailarallc/rebate-payout-validator` at `75d6315` into `vendor/`, with a
  MANIFEST of SHA-256 hashes and a test that fails on drift. The as-of cutoff is a wrapper in this
  repo around the vendored rule functions.
- **Why:** Brief section 7 says "import or vendor; do not fork the generator" and "add an as-of
  parameter; otherwise unchanged." Payout Math is public and deploys on push, so editing it is a
  production change for a sequel's convenience. Vendoring by hash is the fleet's canonical pattern.
  The engine-identity test (D4) proves the wrapper did not change the engine.
- **Alternatives rejected:** a shared package (speculative abstraction, two consumers);
  a git submodule (heavier, and it pins the deploy too).
- **Amended at build (2026-12-04):** `validate.py` imports its rule arithmetic from
  `generate_universe.py`, so that file is vendored unchanged and imported for its functions and
  parameters only; its generation code is never called. `data/planted.csv` is not vendored. The
  as-of extension wraps the engine by closing its C0 in-process window for the run (D8), and a test
  confirms the window is restored.
- **Do not:** call any generation function, or vendor `roll_parameters.py` / `render_rules.py`. The
  universe is data here.

### 2026-12-04 — D4. Engine-identity test compares earned to earned, not to paid. [fork, for Max]
- **Decision:** Q4 cumulative earned for each row equals the sum of Payout Math's per-record
  `earned` for the same member, to the cent. A second test reconciles the portfolio total to
  Payout Math's published figures: paid − over + under + earned on in-process claims.
- **Why:** The brief's wording ("equals Payout Math's full-year payout") would compare earned to
  paid, and paid carries the 129 planted defects by design. The test's stated purpose is "the engine
  is the same engine," which only an earned-to-earned comparison proves. Breakdowns-sum-to-verdicts
  doctrine supplies the reconciliation.
- **Note:** an accrual counts claims in process on the as-of date if the rules say they earn (A9.1);
  Payout Math skips them (C0). The reconciliation shows that line separately.

### 2026-12-04 — D5. Driver classes are accrual errors, cross-referenced to Payout Math's rules. [fork, for Max]
- **Decision:** Keep the brief's accrual-side taxonomy (brief Q5). Each class names the booking
  error and cites the rulebook rule and the Payout Math defect class it echoes:
  - Tier misjudged (B4.1, B4.2; echoes #12, #17). Redefined at quarter grain: the booked rate
    reflects a different tier than the quarter's volume earns. There is no mid-year crossing in
    this rulebook.
  - Retroactive tier not applied (B4, Table B2; echoes #13).
  - Ineligible volume accrued (B3.2, B3.3, A2.1; echoes #14, #16, #7).
  - Timing (A2.2, A4.1, B2.1): install-date or invoice-date activity booked in the wrong quarter.
  - ~~Cap or floor ignored~~: dropped by owner ruling R2 (rulebook has none).
  - Growth bonus misjudged (B5.1, B5.2; echoes #15). Added by owner ruling R2.
  - No gap.
- **Why:** Payout Math's 18 classes describe a wrong check. These describe a wrong estimate before
  any check. Mapping one onto the other would mislabel both; cross-referencing keeps the link.
- **Final freeze:** in `docs/DESIGN.md`.

### 2026-12-04 — D6. The year-end true-up is Galewick's close, not a rulebook event. [fork, for Max]
- **Decision:** View 4's last point is full-year earned minus cumulative booked through Q4, booked
  as the year-end adjustment. It compares accrual to earned, never to paid.
- **Why:** Part B settles each quarter (B6.2) and Part A has no settlement date, so no rule creates
  a year-end true-up. Payment defects are Payout Math's story; mixing them in would double-count
  that tool and blur this one. Method view states this.

### 2026-12-04 — D7. "Prior-year effective rate" is available only where 2024 exists. [fork, for Max]
- **Decision:** For a distributor row, the 2024 effective rate is the rulebook applied to that
  distributor's Table B3 baselines (no growth bonus: 2023 baselines don't exist). The install-bonus
  row cannot draw this policy.
- **Why:** Deterministic and reproducible from vendored data; no new 2024 data invented.

### 2026-12-04 — D8. "Earned to date" is judged on the full record as of 2026-02-27. [fork, for Max]
- **Decision:** Earned through quarter Q is the rulebook applied to all activity dated on or before
  Q's end (install date for Part A, invoice/credit date for Part B), using claims and documents as
  they stood on Payout Math's as-of date. Finance's booking at Q's end sees only what it could see
  then, through its policy.
- **Why:** The question is whether the liability was right, which needs the full record. What
  finance could know at the cutoff is what the booking policy models, and the timing class is where
  the difference shows. Payout Math's as-of date keeps the engine identity.

---

## Data & Schema

(Booking policies, parameter ranges, tolerance, and seed are frozen in `docs/DESIGN.md` at the
readiness gate.)


## Owner rulings

### ~~2026-12-04 — R1. Name: Accrual Math. (owner)~~ Superseded by R5.
- Subdomain was to be accrualmath.lailarallc.com. Screen: CLEAR WITH NEAR-MISSES (`docs/name-screen.md`).

### 2026-12-04 — R2. Cap-or-floor driver dropped; "Growth bonus misjudged" added. (owner)
- **Why:** the Galewick rulebook has no cap or floor, and the rulebook stays untouched.
- The new class: the 0.75% growth bonus (B5.1) booked without testing the 113% hurdle against the
  Table B3 baseline (B5.2), or not booked where the hurdle is met.

### 2026-12-04 — R3. "No gap" tolerance: |booked − earned| within 2% of earned, $50 minimum. (owner)
- Applied per row-quarter. Band = max(2% × earned, $50). Frozen in `docs/DESIGN.md` before any
  data exists and stated plainly in view 5.

### 2026-12-04 — R4. Monthly view is out. (owner)

### 2026-12-04 — R5. Name: Reserve Math. (owner)
- Replaces R1 after the Accrual Math screen found a registered ACCRUAL mark in accounting SaaS.
- Domain: reservemath.lailarallc.com. Repo name stays `rebate-accrual-audit`. Screen and the
  reason for leaving Accrual Math: `docs/name-screen.md`.

### 2026-12-10 — R14. Launch: custom domain attached, noindex removed; no preview route. (owner)
- **Ruling:** no preview route for the website case study. Launch in order; this is step 1.
- **Did:** the deploy workflow gains Payout Math's idempotent domain job (Cloudflare REST API,
  Pages domain plus proxied CNAME), for reservemath.lailarallc.com. `noindex, nofollow` is removed
  from `web/src/app.html`. Tests pin both. Supersedes D14's preview-only rule.
- **Not yet:** README Live line (D19 adds it once the domain is confirmed), website branch merge,
  grid card, `/publish`, profile README row.

### 2026-12-10 — R15. View 2 verdict and the verdict footnote corrected before publish. (owner)
- **Ruling:** the pre-publish code review found that View 2's "it missed the same way quarter after
  quarter" is wrong for 2 of 21 rows (D010 and the install bonus change direction after Q1), and
  that "in each method" counts the install bonus method, which has no checked agreement. Honest
  both ways applies to the copy too.
- **Did:** View 2 now reads "In the other 55 it missed, and for most agreements it missed the same
  way quarter after quarter, ..." (verbatim). Footnote: "In each distributor method, one agreement
  was checked ...". Sentence test updated; a new test pins the footnote. Figures still render from
  the data.

### 2026-12-09 — R13. One wording for the control agreements; D19 and fix (d) approved. (owner)
- "booked to the rules" is replaced with "checked against the rules by finance before booking" in
  the view 1 bar sublabel and the view 2 grid note, so the wording is the same everywhere. A test
  fails if any view uses the old phrase.
- D19 (generated README, no Live line until launch) and the adapted R12 fix (d) are approved.

### 2026-12-09 — D19. README figures are generated; no Live line until launch. [fork, for Max]
- **Decision:** README.md follows the template and Payout Math's pattern: every number sits in a
  generated block written by `scripts/build_readme.py` from the site data, and
  `tests/test_readme.py` fails on a digit outside a block or a stale README. The `**Live:**` line
  is omitted: the template drops it when there is no lailarallc.com deployment, and the README
  standard forbids a `.pages.dev` URL. It goes in when reservemath.lailarallc.com is attached.
- **Why:** artifact-fed copy (CLAUDE.md integrity rules); the domain is an owner launch step (D14).
- **Do not:** hand-type a figure into README.md, or add the preview URL to it.

### 2026-12-09 — R12. Cold read passes on the finding; Max's copy fixes a–f applied. (owner)
- **Gate:** design-gate item 1 is PASS. Number, direction and cause were read correctly in both
  runs; jargon is copy, not a gate failure. No third run. Step 12 closed, 6 of 6.
- **Test setup:** future cold reads include the nav under view 1. Recorded in `docs/design-gate.md`.
- **Labels:** method labels stay as frozen in DESIGN. Glosses allowed, renames not.
- **Copy, verbatim:** (a) a line under the eyebrow: "A check of the rebate reserve against the
  program rules that set it." (b) The no-gap stat label is now "quarters where finance's estimate
  landed within 2% or $50 of what was earned."; the value "29 of 84" reads into it. This drops the
  R11 parenthetical and "There, the estimate held." (c) Under the stats: "Booked is what finance
  put on the balance sheet. Earned is what the program rules say Galewick owed on that date."
  (e) Footnote: "before the year-end entry that replaces the estimate with the earned amount
  (view 4)". (f) Gloss under the install bonus method, carried in verdict.json as `gloss`.
- **(d), adapted to the live text [fork, for Max]:** the phrase Max named ("booked to the rules by
  finance's own review") was the pre-R11 wording. Live it read "In each method, finance booked one
  agreement to the rules, rounded to the nearest $100." It now reads "In each method, one agreement
  was checked against the rules by finance before booking, rounded to the nearest $100." Max's
  phrase is verbatim; the sentence around it was turned to take it.
- **Not changed, flagged for Max:** the bar sublabel in view 1 (", 1 booked to the rules") and the
  view 2 grid note ("booked to the rules") still use the phrase. The ruling named only the footnote.

### 2026-12-05 — R11. Cold-read rulings: all five fixes applied; Max rewords the intro. (owner)
- **Fix 1:** view 1 intro is Max's new sentence, verbatim: "Finance already has a name for the
  $554,294 above…". The figure renders from verdict.json. **[fork, for Max]** The intro sat above
  the stats, so "above" was false where it stood. It now sits directly under the three stats, and a
  test pins that order. No word changed.
- **Fixes 2–5,** applied from `docs/design-gate.md`. Three were corrected where the recommendation
  as written was wrong. **[fork, for Max]**
  - (2) Stat label: "(20 distributor agreements and the install bonus, four quarters each)". The
    gate file said "21 programs". There are two programs, so that would have contradicted the table
    under it.
  - (3) Footnote: "In each method, finance booked one agreement to the rules, rounded to the
    nearest $100". The gate file said "exactly as the rules say". Control rows round to $100
    (DESIGN section 5), so "exactly" was false.
  - (4) "before the year-end correction to actual (view 4)".
  - (5) Pointer under the chart: "View 5 defines each method. View 3 works three of them through
    from the claims." The gate file pointed every method to view 3. View 3 drills three of the
    five; view 5 defines all five.
- The install bonus correction in R10 is approved by Max.

### 2026-12-05 — R10. Max's audit of views 2–5: approved with four fixes and seven sentences. (owner)
- **Fix 1, direction hues:** over-accrued is now Tokyo (berry), under-accrued Hong Kong (teal), on
  every view: view 2 shading, view 1 split bars, view 4 waterfall. This is Payout Math's mapping
  (overpaid Tokyo-40, underpaid Hong Kong). The design system's divergent palette has only these two
  hues, so the fix is the mapping plus copy: the legend names direction ("Over-accrued",
  "Under-accrued"), and a test fails if "green" or "red" appears in any view. Supersedes D16's
  mapping; D16's rule (divergent palette, one meaning per colour) stands.
- **Fix 2, legend:** one rule. "Unshaded: inside the band, 2% or $50"; the lightest shade is
  "Outside the band, under $1,000". The "No gap" key is gone. The footnote says the same.
- **Fix 3, D005:** one sentence from Table B2, no number changed. Tier 4 pays 3.25% on the first
  $327,600 and 5.25% only above it, so from $163,800 up the no-lookback method books what the rules
  pay; it misses only the same reach-back below $163,800 that it misses for D003. Rendered from the
  tier table, so the figures are artifact-fed.
- **Fix 4, install bonus Q3, corrected to the data [fork, for Max]:** the audit said the quarter gap
  (+$9,408.75) exceeds the year (+$9,205) "because other quarters ran under". Only Q1 ran under
  (−$4,550); Q2 (+$820) and Q4 (+$3,526.25) ran over. The page says Q1 ran $4,550 under, more than
  Q2 and Q4 ran over. Computed from `other_quarter_gaps_cents` (new in drills.json, checked to sum to
  the year).
- **Seven sentences:** in verbatim. The counts in the view 2 verdict (29, 84, 55) and the $33,417 in
  the view 4 verdict render from method.json and drift.json; a test renders them and compares
  against Max's text word for word. Placeholder test replaced by: no `[MAX:` remains.

### 2026-12-04 — R9. Max's audit of view 1: approved with three copy fixes; views 2–5 authorized. (owner)
- **Numbers tie:** program rows and the five method bars sum to the headline; honest-both-ways line
  present; headline reads as a CFO sentence. Nothing structural changed.
- **Fixes applied verbatim:** (1) "29 of 84 agreement quarters" became "29 of 84 quarters checked"
  (the install bonus is not an agreement). (2) Chart title and subtitle are now separate block
  elements, so they no longer run together in page text; checked at 1440px and 375px. (3) The
  direction placeholder is Max's sentence, word for word. A test fails if the split stops being
  four methods up and one down.
- **D13–D15 approved.** D15's headline stays.
- **Views 2–5:** built per PLAN with `[MAX: ...]` placeholders for every intro line and verdict
  sentence (seven, listed in PLAN step 8–11 and pinned by a test). Same preview URL. Stop for Max's
  audit before the design gate.

### 2026-12-04 — R8. Review responses applied; "Tier misjudged" split by what it is. (owner)
- **Applied:** every proposed response in `docs/readiness-review.md`. None moves a drawn number;
  the rebuild changed 15 driver labels and nothing else (checked field by field).
- **Rename and counts:** the P2 budget-rate class is **Stale booking rate**: 15 cells (D001 Q1–Q4,
  D004 Q1/Q2/Q4, D009 Q1–Q4, D013 Q1–Q4). **Tier misjudged** keeps its one P1 cell, D011 Q3. The
  owner ruled it keeps its own label.
  - The review read that cell as a blended-rate error, since D011 was Tier 4 in Q3 of both years.
  - The session checked it against DESIGN's definition and kept the tier label. The booked rate is
    D011's 2024 blend, which was Tier 3 in three of four quarters (3.27%). Q3 2025 earned at Tier 4
    depth (3.47%). So the booked rate reflects a different tier than the quarter earned. Flagged
    for Max.
- **View 1 direction:** per-policy split under the headline, with placeholder
  `[MAX: direction sentence]` above it.
- **Do not:** fold a cell into a class to make a count tidy, or change the attribution rule after
  the draw.

### 2026-12-04 — R7. Readiness gate approved on the owner's read; view 1 intro sentence supplied. (owner)
- Nothing re-seeded or tuned. The three disclosed findings are explanation problems, not data
  problems: Timing gets a sentence in view 5; constant-gap rows are explained in view 3.
- View 1 intro is Max's sentence, verbatim (PLAN step 7). Step 6 review authorized.

### 2026-12-04 — R6. D10–D12 approved; step 5 (the draw) authorized. (owner)
- Stop at the readiness gate and report drivers, directions and "finance was right" rows.

---

## Architecture & Pipeline (continued)

### 2026-12-04 — D10. Program is the top level; member rows sit under it. [fork, for Max]
- **Decision:** The grid has two program rows, each with a subtotal: Distributor Volume Rebate
  (20 distributor rows grouped under it) and Contractor Install Bonus (one row, the program
  itself). View 1 rolls up to the two programs and their total. Booking policy is still drawn per
  member row (D2's grain), so the honest-both-ways and per-policy tests still have rows to land on.
- **Why:** Owner direction, given for logging as a fork: a CFO books two accruals, not twenty-one.
  Subtotals are sums of their rows (breakdowns sum to verdicts), tested.
- **Do not:** show a distributor row outside its program group, or a program total that is not the
  sum of its rows.

### 2026-12-04 — D11. The install bonus row books from claims received, by assignment. [fork, for Max]
- **Decision:** The Part A row is not in the policy draw. It books P4-A: Table A1 amounts on every
  claim received in the quarter, with no eligibility test (DESIGN section 4).
- **Why:** At a quarter end, finance sees only claims in hand. P1 has no 2024 data (D7), and a
  budget rate for Part A would be a second invented parameter with no data basis. This is also the
  only policy that produces the brief's timing driver, which lives in Part A's 60-day claim lag.
- **Cost, disclosed:** P4 is the only policy that covers both row types (Part B and Part A).

### 2026-12-04 — D12. "Anchors before data" means before any booking draw. [fork, for Max]
- **Decision:** `build/earned.json` (the rulebook applied to vendored data) was built before
  ANCHORS.md was pinned. It is a computation on existing data, not generated data. ANCHORS.md and
  DESIGN.md both precede every drawn value; git history shows it.
- **Why:** the brief's rule protects the booking policies and ranges from being chosen after seeing
  results. Earned is fixed by the rulebook and identical to Payout Math's.

### 2026-12-04 — D13. The web stack is Payout Math's, copied with its lockfile. [fork, for Max]
- **Decision:** `web/` reuses Payout Math's SvelteKit static setup at 75d6315: `package.json` and
  `package-lock.json` (only the package name changed), `svelte.config.js`, `vite.config.js`, and
  lailara-frame v1.5.1 with its fonts. No new dependency. What each does: `svelte` and
  `@sveltejs/kit` render the page at build time; `@sveltejs/adapter-static` writes plain HTML with
  no server; `vite` and `@sveltejs/vite-plugin-svelte` run the build. The browser computes nothing.
- **Why:** CLAUDE.md names the house static pattern. The same lockfile means the same versions
  Payout Math already ships, so there is nothing new to vet.
- **Data path:** `scripts/build_site_data.py` writes `web/src/lib/data/verdict.json` (imported at
  build time), not `web/static/data/` as PLAN first said. CI rebuilds it and fails on any diff.

### 2026-12-04 — D14. View 1 deploys to a preview URL only, noindex, no custom domain. [fork, for Max]
- **Decision:** The org deploy workflow publishes Cloudflare Pages project `reservemath` on push to
  main. The preview is its `*.pages.dev` address. The page carries `noindex, nofollow`. There is no
  domain-attach job; reservemath.lailarallc.com (R5) is attached at launch, after Max's audit and
  views 2–5.
- **Why:** Owner instruction: "deploy to a preview URL, and stop for Max's audit before views 2–5."
  A custom subdomain is a publishing step, owner-class. The repo stays private.
- **Do not:** add the domain job or drop noindex without the owner's launch word.

### 2026-12-04 — D15. The headline line under the number is session copy. [fork, for Max]
- **Decision:** View 1's headline reads "$42,660 more rebate reserve on Galewick's books at the
  2025 year-end close than its program rules say was earned." The number and "more/less" are
  artifact-fed; the wording was drafted by the session.
- **Why:** PLAN step 7 asks for the gap and its direction in one sentence, and only the intro and
  the direction sentence were reserved for Max. Flagged so Max can replace it on audit.

### 2026-12-04 — D16. Direction is coloured with the design system's divergent palette. [fork, for Max]
- **Mapping superseded by R10 (2026-12-05):** over = Tokyo, under = Hong Kong, matching Payout Math.
- **Decision:** Over-accrued is Hong Kong (teal), under-accrued is Tokyo (berry), darker = larger,
  on every view. View 1's split bars moved from the Chicago pair to Hong Kong-35 / Tokyo-40 to match.
- **Why:** LAILARA_DESIGN_SYSTEM.md "Divergent Chart Palette" is the rule for positive-vs-negative
  values; the Chicago pair is the categorical palette. One meaning, one colour, across five views.
  No layout or number changed in view 1.

### 2026-12-04 — D17. Display rules for views 2 and 3, fixed before building them. [fork, for Max]
- **View 2 shading:** a cell inside the R3 band is unshaded. Otherwise shade by |gap|: under $1,000,
  $1,000 to $4,999.99, $5,000 and up. Fixed dollar edges, stated in the legend. Display only: no
  finding depends on them.
- **View 3 drills:** one cell for each of the three drivers that explain most cells (ineligible
  volume, stale booking rate, retroactive). The cell is the largest |gap| for that driver; ties go to
  the lower member id, then the earlier quarter; F2 cells (correction does not shrink the gap) are
  excluded. Result: install bonus Q3, D004 Q2, D003 Q1. A test re-derives the picks.
- **Why:** a rule picks the examples, so none is hand-chosen. Largest gap shows the driver at
  its plainest.
- **Do not:** swap a drilled cell for a tidier one; change the rule and log it instead.

### 2026-12-04 — D18. One page, five sections; drill figures recomputed, then tied to the artifact. [fork, for Max]
- **Decision:** All five views are sections of one page (`web/src/lib/views/*.svelte`), with an
  on-page index under view 1. View 3's inputs (volumes, tiers, bands, claim counts) are recomputed
  by `scripts/views.py` from the vendored data with book.py's own functions, and the build stops
  unless booked, earned and residual match `build/accruals.json` to the cent.
- **Why:** PLAN calls the views vertical slices of one story; one URL keeps the 30-second read
  (design gate) on view 1. accruals.json holds outcomes, not inputs, so the drill must rebuild them;
  tying back to the artifact keeps every figure artifact-fed.
- **Correction found while building (no number moves):** the gate report said the P3 constant gap
  is "fixed within a tier". D005 is Tier 3 in Q1 and Tier 4 from Q2, with the same gap: Tier 4 is
  graduated above $327,600 in the rulebook too, so Tiers 3 and 4 share one shortfall. Corrected in
  `docs/readiness-gate.md` finding 1 and explained in view 3.

---

## Repository hygiene

### 2026-12-04 — D9. The repo copy of the brief has the real company name redacted. [fork, for Max]
- **Decision:** `docs/BRIEF.md` is the brief verbatim except two guardrail lines (26, 88), where a
  real company's name reads "any real employer or client." The original stays outside the repo at
  `~/projects/ACCRUAL_MATH_BRIEF.md`.
- **Why:** Payout Math's DECISIONS (2026-10-16) record a history rewrite because a guardrail line
  named the owner's employer, and forbid rewrites after publication. This repo flips public at
  launch. Redacting before the first commit costs nothing; finding it later costs a rewrite.
- **Do not:** commit any real employer or client name, in any file, including guardrails.

---

## Reversed / Superseded

(none)

## 2026-12-23 — 2027 refresh: frame 1.6.0, the bridge, and the working behind every quarter

- **Decision (owner, 2027 plan):** Reserve Math takes its full pass: the 2027 frame, colors and tab icon, a first-person opening in voice v3, and its upgrade, a bridge from booked to earned.
- **Bridge.** `views.bridge()` sums each quarter's gap under its one named driver, in a fixed order: over-accruals come off, under-accruals go back on, quarters inside the band last. It is checked to run from booked to earned and to count all 84 quarters once. The scale covers only the span the running reserve crosses, and the page says so.
- **Number links.** Each bridge step marks its quarters in view 2 and prints their total. Each agreement opens its working: booked, earned, gap, named error and what is left after it, per quarter. `grid.json` cells gain booked, earned, residual and band.
- **Max's and the owner's locked sentences are unchanged.** New copy sits beside them; every wording test still passes. Driver labels and method labels are unchanged.
- **Phone page.** About 21,300px before, about 12,000px after: the grid shows a quarter strip per agreement and the first six agreements until asked; views 3 and 5 fold by heading. On a computer nothing folds.
- **One-page PDF.** `/summary`, prerendered from the same data, prints on one letter sheet.
- **Unchanged:** the vendored universe (still pinned at 75d6315), the draw, the booking methods, every dollar.
- **Left for the owner:** the write-up on the website says "An independent review recomputed all 84 quarters". The review was a fresh Claude session (`docs/readiness-review.md`). Naming it and the no-AI rule pull in opposite directions, so the wording needs her ruling.

