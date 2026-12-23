# Reserve Math

**Live:** https://reservemath.lailarallc.com

Finance books the rebate reserve every quarter from an estimate. I worked the same number out from
the program rules, for every distributor agreement and the install bonus in one program year. That
is what re-derived means here. Reserve Math shows how far the booked reserve sat from what the
rules say was earned, in which direction, and the one booking error that explains each gap. Open the
tool and select any step of the bridge to see the quarters behind it.

## What it finds

<!-- Every number in this README sits inside a generated block written by scripts/build_readme.py
     from the site data. No number is hand-entered; prose outside the blocks has no digits, and
     tests/test_readme.py enforces both. -->
<!-- generated:findings:begin -->
- **Galewick's books carried $554,294 of rebate reserve at the 2025 year-end close. The program rules say $511,634 was earned. The reserve was over-accrued by $42,660 (8.3%).**
- By program: distributor volume rebate (20 agreements) $429,964 booked against $396,509 earned; contractor install bonus (1 program) $124,330 booked against $115,125 earned.
- By booking method, the gap through Q4: last year's effective rate +$1,566.50; a flat budget rate +$15,727.00; the tier rate, without the retroactive lookback −$31,028.15; the rulebook rate on total volume, exclusions ignored +$47,189.68; every claim received in the quarter, eligible or not +$9,205.00. They sum to the +$42,660.03 total. Four methods pushed the reserve up and one pulled it down; the mix decided the sign.
- Where finance was right: 29 of 84 quarters landed inside the band (2% of earned or $50). 16 were agreements finance checked against the rules before booking; 13 landed there under the method itself.
- Where it missed: 38 quarters over-accrued and 17 under. Each miss is assigned one driver by the rule frozen in DESIGN: ineligible volume accrued 19, stale booking rate 15, retroactive tier not applied 15, growth bonus misjudged 4, tier misjudged 1, timing 1.
- The gap built through the year: by the end of Q3 the books carried $33,417 more reserve than the rules supported. The year-end entry of −$42,660.03 replaces the estimate with the earned amount.
- Booking methods were drawn once from seed 954396015 (SHA-256 of `galewick-climate-systems/program-year-2025/accrual-booking`, mod 2^32). Earned uses every claim and purchase on record as of 2026-02-27.
<!-- generated:findings:end -->

Galewick Climate Systems is an invented HVAC manufacturer, and its figures are a synthetic dataset:
its distributors, claims, rulebook and booking methods. The method is real. The write-up is at
[lailarallc.com/work/reserve-math](https://lailarallc.com/work/reserve-math). The universe and rulebook are vendored unchanged
from [Payout Math](https://github.com/lailarallc/rebate-payout-validator) at a pinned commit and
verified by hash. The booking methods, their ranges, the tolerance band and the driver rule were
frozen in [docs/DESIGN.md](docs/DESIGN.md) before anything was drawn, and were never tuned after.

## How it works

- `scripts/earned.py` applies the vendored rules engine, unchanged, to every claim and purchase on
  record, and writes what was earned to date at each quarter end.
- `scripts/book.py` assigns each agreement a booking method by the seeded draw in DESIGN, books the
  reserve that method would book, and names the driver for every gap: it removes one method error at
  a time and keeps the one that closes most of the gap.
- `scripts/build_site_data.py` writes the page's data and checks that every breakdown sums to the
  verdict, including the bridge from booked to earned. `web/` renders it, with a one-page summary to
  print or save as a PDF; the browser computes nothing.
- `scripts/build_readme.py` writes the figures in this README from the same data.

Design, anchors and reviews: [docs/DESIGN.md](docs/DESIGN.md), [docs/ANCHORS.md](docs/ANCHORS.md),
[docs/readiness-review.md](docs/readiness-review.md), [docs/design-gate.md](docs/design-gate.md),
[DECISIONS.md](DECISIONS.md).

## Stack

<!-- generated:stack:begin -->
- Python 3.13, standard library only: earned, booking draw, site data, README figures, tests.
- SvelteKit static site: `@sveltejs/kit` ^2.70.3, `svelte` ^5.56.10, `@sveltejs/adapter-static` ^3.0.10, `@sveltejs/vite-plugin-svelte` ^7.3.0, `vite` ^8.2.2.
- Lailara frame v1.6.0, vendored in `web/static/lailara/`.
- Cloudflare Pages, deployed by `lailarallc/reusable-workflows/.github/workflows/pages-deploy.yml@3efbd38f22f2b9f9c805786a644b8711502c8779` after a CI job re-runs the pipeline and refuses stale artifacts.
<!-- generated:stack:end -->

## Run

```
python -I scripts/earned.py
python -I scripts/book.py
python -I scripts/build_site_data.py
python -I scripts/build_readme.py
python -I -m unittest discover -s tests
npm --prefix web ci
npm --prefix web run build
```

---

Built by [Lailara LLC](https://lailarallc.com): data operations, data and process hygiene, and business intelligence.
