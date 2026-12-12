<script>
	// View 4: how the gap built through the year, and the year-end adjustment (DECISIONS D6).
	// Data: $lib/data/drift.json (scripts/views.py drift()).
	import R from '$lib/data/drift.json';
	import { cents, dollars, signed, signedCents } from '$lib/format.js';

	const QS = ['1', '2', '3', '4'];
	const last = R.quarters[R.quarters.length - 1];
	// Waterfall steps on one horizontal scale. Each step is a span [from, to] in cents.
	const steps = [
		...R.quarters.map((x) => ({
			label: 'End of Q' + x.quarter,
			from: 0,
			to: x.to_date_gap_cents,
			value: x.to_date_gap_cents,
			kind: x.to_date_gap_cents >= 0 ? 'over' : 'under'
		})),
		{
			label: 'Year-end adjustment',
			from: last.to_date_gap_cents,
			to: last.to_date_gap_cents + R.year_end_adjustment_cents,
			value: R.year_end_adjustment_cents,
			kind: 'adjust'
		},
		{ label: 'After the close', from: 0, to: 0, value: 0, kind: 'zero' }
	];
	const lo = Math.min(0, ...steps.flatMap((s) => [s.from, s.to]));
	const hi = Math.max(0, ...steps.flatMap((s) => [s.from, s.to]));
	const x = (c) => (100 * (c - lo)) / (hi - lo);
</script>

<section class="view" id="drift" aria-labelledby="drift-title">
	<p class="eyebrow">4 · Through the year</p>
	<h2 id="drift-title" class="view-title">How the gap built up, and how the close takes it out</h2>
	<p class="body">
		A reserve gap does not stand still. Each quarter's estimate adds to the last, and the balance sheet carries the sum
		until the year-end close replaces it with the real number.
	</p>

	<figure class="chart" aria-labelledby="drift-chart-title">
		<figcaption>
			<div id="drift-chart-title" class="block-title">Rebate reserve on the books minus what was earned, at each quarter end</div>
			<p class="block-sub">Portfolio, 2025, cumulative. The year-end adjustment books earned in place of the estimate.</p>
		</figcaption>
		<ol class="steps">
			{#each steps as s}
				<li>
					<span class="step-label">{s.label}</span>
					<svg class="step-bar" viewBox="0 0 100 16" preserveAspectRatio="none" role="img"
						aria-label="{s.label}: {signed(s.value)}">
						<line x1={x(0)} y1="0" x2={x(0)} y2="16" class="zero" />
						{#if s.kind !== 'zero'}
							<rect x={Math.min(x(s.from), x(s.to))} y="2" width={Math.max(Math.abs(x(s.to) - x(s.from)), 0.4)}
								height="12" class="bar-{s.kind}" />
						{/if}
					</svg>
					<span class="step-value">{signed(s.value)}</span>
				</li>
			{/each}
		</ol>
	</figure>

	<h3 id="drift-table-title" class="block-title">Quarter by quarter</h3>
	<div class="table-scroll">
		<!-- display:block on phones strips table semantics, so the roles are set explicitly. -->
		<!-- svelte-ignore a11y_no_redundant_roles -->
		<table class="data-table drift-table" aria-labelledby="drift-table-title" role="table">
			<thead role="rowgroup">
				<tr role="row">
					<th scope="col" class="text" role="columnheader"></th>
					{#each QS as q}<th scope="col" class="num" role="columnheader">Q{q}</th>{/each}
				</tr>
			</thead>
			<tbody role="rowgroup">
				<tr role="row">
					<th scope="row" class="text" role="rowheader">Gap added in the quarter</th>
					{#each R.quarters as x}<td class="num" role="cell" data-label="Q{x.quarter}">{signedCents(x.in_quarter_gap_cents)}</td>{/each}
				</tr>
				<tr class="strong" role="row">
					<th scope="row" class="text" role="rowheader">Gap on the books at quarter end</th>
					{#each R.quarters as x}<td class="num" role="cell" data-label="Q{x.quarter}">{signedCents(x.to_date_gap_cents)}</td>{/each}
				</tr>
				{#each R.programs as p}
					<tr role="row">
						<th scope="row" class="text sub" role="rowheader">{p.label}, at quarter end</th>
						{#each QS as q}<td class="num" role="cell" data-label="Q{q}">{signedCents(p.to_date_gap_cents[q])}</td>{/each}
					</tr>
				{/each}
			</tbody>
		</table>
	</div>

	<p class="body verdict-slot">
		By the end of Q3 the books carried {dollars(R.quarters[2].to_date_gap_cents)} more reserve than the rules supported,
		and nothing fixed it but waiting for year end. A quarterly check against the rules would have shown the gap at Q2.
	</p>
	<p class="footnote">
		Plus is over-accrued, minus is under-accrued. The year-end adjustment is full-year earned
		({cents(R.full_year_earned_cents)}) minus everything booked through Q4, booked at Galewick's
		year-end close. It is measured against what the rules say was earned, never against what Galewick paid. Under ASC 606
		an estimate like this is updated at the end of every reporting period (606-10-32-14), and the change lands in revenue
		in the period it is made (606-10-32-43).
	</p>
</section>

<style>
	.chart {
		margin: 0;
	}
	.steps {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.steps li {
		display: grid;
		grid-template-columns: 180px 1fr 104px;
		align-items: center;
		gap: 12px;
		padding: 8px 0;
		border-bottom: 1px solid var(--ll-london-90);
		font-size: 14px;
		color: var(--ll-london-20);
	}
	.step-bar {
		display: block;
		width: 100%;
		height: 16px;
	}
	.zero {
		stroke: var(--ll-london-40);
		stroke-width: 0.3;
	}
	.bar-over {
		fill: var(--ll-tokyo-40);
	}
	.bar-under,
	.bar-adjust {
		fill: var(--ll-hk-35);
	}
	.step-value {
		text-align: right;
		font-weight: 600;
		font-variant-numeric: tabular-nums;
		color: var(--ll-london-5);
	}
	.drift-table {
		max-width: 860px;
	}
	@media (min-width: 641px) {
		.drift-table {
			min-width: 560px;
		}
	}
	.strong th,
	.strong td {
		font-weight: 600;
		color: var(--ll-london-5);
	}
	.sub {
		font-weight: 400;
	}
	.verdict-slot {
		margin-top: 24px;
	}
	@media (max-width: 640px) {
		.steps li {
			grid-template-columns: 1fr 88px;
			gap: 4px 12px;
		}
		.step-label {
			grid-column: 1 / -1;
		}
	}
</style>
