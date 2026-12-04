# External anchors — pinned 2026-12-04, before any data generation

Every source was opened on 2026-12-04 (no citation from memory or search snippets). Quotes are
under 15 words; the rest is paraphrase. Rulebook math needs no external anchor: the Galewick
rulebook (vendored, `vendor/payout-math/rules/galewick-program-rules.md`) is the anchor.

Tiers: **standard-setter**, **Big Four**, **vendor** (trade commentary sold by someone selling the
fix; framing only, never a number in the tool).

## A1. ASC 606 variable consideration — standard-setter

- **Source:** FASB, ASU 2014-09, Section A (May 2014), the free official text; the Codification
  itself needs a login. https://storage.fasb.org/ASU%202014-09_Section%20A.pdf (printed pp. 32–34).
- **606-10-32-5, 32-6:** a rebate or incentive makes consideration variable; the entity estimates it.
- **32-8, 32-9:** estimate by expected value or most likely amount, consistently, using all
  reasonably available information.
- **32-11 to 32-12 (the constraint):** include variable consideration only where a significant
  revenue reversal is probable not to occur. (32-13 is the IP-royalty exception, not the constraint.)
- **32-14:** update the estimate at the end of each reporting period. Changes go through 32-42 to
  32-45; 32-43 puts them in revenue in the period of the change (the catch-up).
- **Used by:** view 5 (method), view 4 (why the year-end adjustment lands in Q4 revenue), D6.

## A2. ASC 606 consideration payable to a customer — standard-setter

- **Source:** same PDF, printed pp. 36–37.
- **606-10-32-25:** covers amounts paid to the customer "or to other parties that purchase" from
  the customer. It reduces the transaction price; if variable, it is estimated under 32-5 to 32-13.
- **32-27:** recognise the reduction at the later of the related revenue or the promise to pay.
- **Used by:** D1. Distributors are Galewick's customers (Part B); installing contractors buy from
  distributors, so the install bonus (Part A) is in scope as a payment to a customer's customer.
- **Current wording note:** 32-25 has since been restructured into items (a)–(c); the
  customer's-customer wording is unchanged. FASB Proposed ASU 2026-ED700 (22 Oct 2026, comments
  closed 23 Nov 2026, not final) would add 32-25B/C for payments outside the distribution chain.
  Contractors are inside the chain, so it does not change D1. Mention in view 5.
  https://storage.fasb.org/Proposed%20ASU%20Revenue%20from%20Contracts%20with%20Customers%20(Topic%20606)%E2%80%94Consideration%20Payable%20to%20a%20Customer.pdf

## A3. ASC 606 Example 24, volume discount incentive — standard-setter

- **Source:** same PDF, printed pp. 96–97, 606-10-55-216 to 55-220.
- **Paraphrase:** a retrospective price cut above an annual volume threshold is variable
  consideration. In Q1 the entity expects the threshold missed and recognises full price; in Q2 it
  expects the threshold met and takes the Q1 shortfall as a catch-up in Q2 revenue.
- **Used by:** the "Retroactive tier not applied" and "Tier misjudged" drivers (DESIGN.md), and
  view 3's explanation. Galewick's tiers reset each quarter (rulebook B4.2), so the catch-up here
  happens within a quarter's estimate, not across quarters.

## A4. IFRS 15 — standard-setter (official EU reproduction)

- **Source:** Commission Regulation (EU) 2016/1905, OJ L 295, 29.10.2016, which adopts IFRS 15.
  https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R1905 (ifrs.org text needs
  registration).
- **Paras 50–54, 56–57, 59, 70–72** mirror A1 and A2. One real difference: the IFRS constraint
  threshold is "highly probable", where US GAAP says "probable".
- **Used by:** the one-line "outside the US" note in view 5.

## A5. Big Four — PwC Viewpoint, US Revenue guide, Chapter 4 (dated 17 Nov 2026)

- **RR 4.3.3.3 Volume discounts, RR 4.3.3.4 Rebates, RR 4.3.4 Changes in the estimate:** estimate
  expected rebates from expected volume, revise at every reporting date, and treat retroactive
  volume discounts as variable consideration.
  https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/revenue_from_contrac/revenue_from_contrac_US/chapter_4_determinin_US/43variable_considera_US.html
- **RR 4.6, 4.6.1.1:** payments to a customer's customer in the distribution chain are treated as
  payments to the customer.
  https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/revenue_from_contrac/revenue_from_contrac_US/chapter_4_determinin_US/46consideration_paya_US.html
- **Backup:** KPMG IFRG, "Revenue – Reviewing estimates" (updated 29 Oct 2025): rebates and volume
  discounts are reassessed at each reporting date.
  https://kpmg.com/xx/en/our-insights/ifrg/2024/frut-revenue-cycle-07a.html
- **Used by:** view 5's statement that the booked number should be re-derived every quarter.

## A6. Trade commentary — vendor, framing only

- ProfitOptics, "Where rebate management breaks down for manufacturers" (14 Apr 2026), section
  "Accrual accuracy": accruals rest on historical averages and assumed rates that drift as programs
  get more conditional.
  https://www.profitoptics.com/insights/where-rebate-management-breaks-down-for-manufacturers
- Enable, "7 Common Problems with Accounting for Rebates" (11 May 2020), problems 2–3: tiered deals
  produce wrong accrual estimates; corrections spike the income statement.
  https://www.enable.com/resources/articles/7-common-problems-with-accounting-for-rebates/
- **Not found:** any neutral (non-vendor) measurement of accrual error rates. The tool cites no
  error-rate figure.
- **Used by:** case-study framing only.

## What these anchors justify in the booking policies

- The four policies (DESIGN.md) are each a way of skipping 32-14's "update each period" step: a
  prior-year rate, a budget rate, a rate that ignores retroactivity (A3), or the rulebook on volume
  the rules exclude. None is drawn from any real company's practice.
