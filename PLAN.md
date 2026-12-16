# rebate-accrual-audit — Current Work Plan

Tier: Heavy. Input: `docs/BRIEF.md`. Clarification: `docs/clarify-log.md`. Forks: DECISIONS D1–D8.

---

## Goal

A static page that tells a CFO, per Galewick program row and per quarter of 2025, how far the
booked rebate accrual sat from what the rulebook says was earned to date, in which direction, and
why. Live, design-gated, and audited by Max.

## Why this arc, why now

Payout Math is live, public, and signed off. Its universe and rulebook are done and proven, so the
sequel costs one engine extension and a booking-policy layer, not a new universe.

## Business question this arc answers

The balance sheet says $X. The rules say $Y. The gap is $Z, in this direction, for this reason.

## Owner gate

Owner answered 2026-12-04 (DECISIONS R1–R6). Steps 1–4 done; step 5 authorized. **Stopped at the
readiness gate (step 6) for the owner.**

## Tasks

### Readiness: anchors, engine, policies (no views until the readiness gate passes)

- [x] 0. Scaffold repo, copy brief to `docs/BRIEF.md`, clarify against the universe, log forks,
      write this plan.
- [x] 1. **Pin external anchors in `docs/ANCHORS.md`, before any data generation.** Each with URL,
      accessed date, source tier (standard-setter / Big Four / trade), and the exact paragraph used:
      - ASC 606: variable consideration (606-10-32-5 to 32-14, including the constraint) and
        consideration payable to a customer (606-10-32-25 to 32-27). Note that a customer's
        customer is covered, which brings the installer bonus in scope.
      - ASC 606 volume-rebate illustration (the volume discount incentive example in 606-10-55),
        for "estimate the rate you expect to earn, update each period."
      - IFRS 15: paras 50–59 (variable consideration) and 70–72 (consideration payable), one line.
      - One Big Four public note on rebate accrual estimation and true-up (KPMG, PwC, Deloitte or
        EY revenue guide).
      - Trade commentary that channel rebate accrual error is common. Framing only; no figure from
        it is used as a number in the tool.
      - Done when: every anchor resolves, the cited paragraph is quoted under 15 words or
        paraphrased, and a line says which view or copy uses it.
- [x] 2. **Vendor Payout Math (D3).** Copy rulebook, parameters, `data/*.csv`, `validate.py` from
      `rebate-payout-validator@75d6315` into `vendor/`. Write `vendor/MANIFEST.json` (SHA-256 per
      file, source SHA). Test: hashes match. Test: running the vendored validator reproduces
      Payout Math's `build/results.json` byte for byte.
- [x] 3. **As-of engine (D8) and engine-identity tests (D4).** `scripts/earned.py`: earned to date
      per row per quarter (cumulative and in-quarter), Part A by install date, Part B by quarter.
      Tests: Q4 cumulative earned = Payout Math per-record earned summed by member, to the cent;
      portfolio total reconciles to paid − over + under + in-process earned; hand-computed golden
      values at a tier boundary and across the Q1/Q2 spring-rate edge.
- [x] 4. **Freeze `docs/DESIGN.md`.** Frozen 2026-12-04; awaiting Max's review before step 5.
      - Four booking policies, each with its parameter range and a basis label (CITE / DIRECTION /
        STRUCTURAL, as Payout Math does). Budget-rate and flat-rate ranges come from ANCHORS or
        are labelled STRUCTURAL.
      - Policy assignment rule: a seeded draw over the 21 rows, plus the pre-registered rule that
        puts at least one row per policy within tolerance by construction. The rule is written down
        before the draw runs.
      - Driver classes (D5) with a deterministic attribution rule: recompute booked with one
        policy error removed at a time; the class that closes most of the gap is the driver.
      - Seed string, derived seed, tolerance.
- [x] 5. **Generate booked accruals and drivers.** Drawn once 2026-12-04; results in
      `docs/readiness-gate.md`. `scripts/book.py` → `build/accruals.json`.
      Intent tests (brief section 6): each seeded driver class reported at least once; at least
      one "No gap" row per policy; gaps in both directions; the engine-identity test; a re-run
      from the seed reproduces every byte.
- [x] 6. **Readiness gate review.** Owner approved the gate 2026-12-04 (R7); review done: PASS WITH FINDINGS (`docs/readiness-review.md`); every response applied (R8). An independent adversarial session reviews ANCHORS, DESIGN,
      and the generated accruals against the gate list. Findings recorded in
      `docs/readiness-review.md`. Gate passes only with every finding fixed or accepted on record.

### Views: one vertical slice at a time, static precompute

- [x] 7. **View 1, the verdict, end to end.** Built 2026-12-04 and deployed to the preview URL
      (D14, noindex, no custom domain). Max audited it 2026-12-04 (R9): three copy fixes applied,
      direction sentence in place.
      **Copy requirement (owner, 2026-12-04):** the intro says finance already calls this number
      the rebate reserve, and the tool checks that reserve against the rulebook. Max wrote it
      (2026-12-04); use it verbatim, do not edit:

      > Finance already has a name for this number: the rebate reserve. It gets booked every
      > quarter from an estimate. Reserve Math works the same number out from the program rules
      > instead, and shows where the two disagree.

      **Direction (owner R8):** the year-end direction is a function of the policy mix. Under the
      headline, show the per-policy split (artifact-fed). Above the split, the marked placeholder
      `[MAX: direction sentence]`. Do not draft it; the design gate fails while it is present.
      Build step writes `web/src/lib/data/verdict.json` (D13);
      page renders booked vs. earned for the latest closed quarter, the gap, the direction, one
      sentence. Lailara design system read first. Deployed via the org deploy workflow to the
      subdomain reservemath.lailarallc.com (R5). Checked at 1440px and 375px.
- [x] 8. View 2, program × quarter grid (sortable by gap; colour only for direction and size).
      **Done 2026-12-05: Max's audit and sentences in (R10).**
- [x] 9. View 3, one row-quarter drilled: rulebook path, policy path, driver.
      **Built 2026-12-04 (D17, D18): install bonus Q3, D004 Q2, D003 Q1, plus the constant-gap
      rows.** **Done 2026-12-05 (R10).**
      **View notes (owner, 2026-12-04):** drills the three large drivers (ineligible volume, tier
      misjudged, retroactive not applied). The constant-gap rows (D003, D005, D020) are explained in
      plain words as what a stale booking method looks like: the same wrong number every quarter.
      Not hidden.
- [x] 10. View 4, cumulative drift by quarter with the year-end adjustment (D6).
      **Done 2026-12-05 (R10).**
- [x] 11. View 5, method and limits, with the honest-both-ways list.
      **Done 2026-12-05, with every limit below (R10).**
      **View note (owner, 2026-12-04):** Timing explains one cell, so it gets one sentence here,
      not a drill in view 3. Also states the R3 tolerance in plain words.
      **Limits to state (review):** the four cells where the named driver does not shrink the gap
      (F2); Q4 earned excludes late-December installs claimed after the 2026-02-27 record date but
      within 60 days (F10); which "finance was right" rows are controls and which are policy luck
      (F6); the intent tests that are guaranteed by construction (F3).

### Design gate and launch (owner steps marked)

- [x] 12. Design gate: 30-second cold read of view 1; no view needs Payout Math; frame
      compliance; honest-both-ways copy in views 1 and 5; guardrail review; name screen.
      **Run 2026-12-05 (`docs/design-gate.md`): 5 of 6 pass; the cold read of view 1 fails. Open.**
      **Re-run after R11: the cold read fails again (finding right, terms not). Open; Max rules.**
      **R12 (Max, 2026-12-09): PASS on the finding; copy fixes a–f applied after. 6 of 6. Closed.**
- [x] 13. Real README (template, artifact-fed numbers), `/pre-ship`.
      **README done 2026-12-09 (D19): generated figures, `tests/test_readme.py`. `/pre-ship` 2026-12-09: READY (fresh clone runs end to end, 76 tests pass, no secrets).**
- [ ] 14. Owner: Max audits the live page.
- [ ] 15. Owner: case study, grid card, `/publish` (visibility flip), profile README row.
      **`/publish` done: repo public; live at https://reservemath.lailarallc.com (R14). Open: case study,
      grid card, profile README row (Max).**

## Out of scope for this arc

- Monthly view (brief Q6: out unless free; it is not free; pending owner confirmation).
- Cash timing, FX, multi-year programs.
- Any change to the Galewick universe, rulebook, or the Payout Math repo.
- A second program year or 2024 install-bonus data.
- Payment defects (Payout Math's story).

## Definition of done for this arc

- [x] ANCHORS.md and DESIGN.md pinned before any booking value is drawn (git history shows the order; D12).
      Checked 2026-12-16: both added 13:41 (1a69eed, 728b791); accruals.json first added 14:20 (533b528).
- [x] DESIGN.md frozen with seed before `build/accruals.json` exists.
      The one later edit (7784cca, R8) appends section 8a, clarifications only; no value changed.
- [x] All intent tests pass, run unpiped, including engine identity to the cent. (80/80, 2026-12-16.)
- [x] Five views live on the owner-named subdomain, built from committed JSON. (200, 2026-12-16.)
- [ ] Design gate passed and recorded; Max's audit signed off.
      Gate passed and recorded (R12, `docs/design-gate.md`). Open: Max's sign-off (step 14).

## Estimate

Brief's 1–2 weeks holds. Steps 1–3: 1.5 days. Steps 4–6: 2 days. Step 7: 1 day. Steps 8–11:
2 days. Steps 12–13: 1 day. Owner steps not counted.

## Open questions for the owner

(none open; R5 and R6 answered 2026-12-04)

---

## Arc history

(none yet)

---

## Improvement history

<!-- Entries are added by /improve — don't delete this section -->

### 2026-12-09 — Improvement pass (pre-publish)
- **Trigger:** user-initiated, before flipping the repo public.
- **What was reviewed:** workflow files, scripts/, web/src, tests/, CI workflow, README, git history
  (six-reviewer /ce:code-review: correctness, security, testing, maintainability, project
  standards, Python).
- **What was fixed:** MIT LICENSE added (same text as the other tool repos); `record_as_of` now read
  from the engine instead of a typed date (output byte-identical).
- **Deferred (none blocks publishing):** View 2 sentence "missed the same way quarter after
  quarter" is not true of 2 of 21 rows (Max copy, owner ruling); verdict footnote "in each method"
  skips the install bonus method, which has no control row (Max copy); attribution and guard paths
  lack direct unit tests; frozen constants (2%/$50, 0.75%, Feb 27) typed in Svelte prose; dead
  `compact()` in format.js; duplicated label tables; `python3 -c` without `-I` in the domain job;
  reusable workflow pinned by tag with `secrets: inherit` (same as Payout Math).
- **Next review:** 2027-01-06.
