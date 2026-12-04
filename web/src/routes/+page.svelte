<script>
	// View 1, the verdict. Every number comes from $lib/data/verdict.json, which
	// scripts/build_site_data.py writes from build/accruals.json. None is typed by hand.
	import V from '$lib/data/verdict.json';

	const nf = new Intl.NumberFormat('en-US');
	const dollars = (c) => (c < 0 ? '−' : '') + '$' + nf.format(Math.round(Math.abs(c) / 100));
	const cents = (c) =>
		(c < 0 ? '−' : '') +
		'$' +
		new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(Math.abs(c) / 100);
	const signed = (c) => (c > 0 ? '+' : c < 0 ? '−' : '') + dollars(Math.abs(c));
	const pct = (a, b) => ((100 * a) / b).toFixed(1) + '%';
	const dir = (c) => (c > 0 ? 'over' : c < 0 ? 'under' : 'even');

	const over = V.gap_cents > 0;
	const q = 'Q' + V.quarter + ' ' + V.program_year;

	// Per-policy split: bars diverge from a zero line. Scale to the largest absolute gap.
	const maxAbs = Math.max(...V.policies.map((p) => Math.abs(p.gap_cents)));
	const bars = V.policies.map((p) => ({ ...p, w: (50 * Math.abs(p.gap_cents)) / maxAbs }));
</script>

<svelte:head>
	<title>Reserve Math | Lailara LLC</title>
</svelte:head>

<div class="lailara-container">
	<section class="view" id="verdict" aria-labelledby="verdict-title">
		<div class="ll-column">
			<p class="eyebrow">Reserve Math · Galewick Climate Systems · {V.program_year} program year</p>
			<h1 id="verdict-title" class="verdict">
				<span class="ll-headline-number">{dollars(Math.abs(V.gap_cents))}</span>
				<span class="verdict-line">
					{over ? 'more' : 'less'} rebate reserve on Galewick's books at the {V.program_year} year-end close than its
					program rules say was earned.
				</span>
			</h1>
			<p class="lede">
				Finance already has a name for this number: the rebate reserve. It gets booked every quarter from an
				estimate. Reserve Math works the same number out from the program rules instead, and shows where the two
				disagree.
			</p>
		</div>

		<div class="stats">
			<div class="stat">
				<span class="ll-benchmark-value">{dollars(V.booked_cents)}</span>
				<span class="stat-label">booked to the rebate reserve through {q}</span>
			</div>
			<div class="stat">
				<span class="ll-benchmark-value">{dollars(V.earned_cents)}</span>
				<span class="stat-label">earned under the program rules through {q}</span>
			</div>
			<div class="stat">
				<span class="ll-benchmark-value">{V.cells_no_gap} of {V.cells}</span>
				<span class="stat-label">
					agreement quarters where finance booked within 2% or $50 of what was earned. There, the estimate held.
				</span>
			</div>
		</div>

		<h2 id="programs-title" class="table-title">The two accruals finance books</h2>
		<div class="table-scroll">
		<table class="programs" aria-labelledby="programs-title">
			<thead>
				<tr>
					<th scope="col" class="text">Program</th>
					<th scope="col" class="num">Booked</th>
					<th scope="col" class="num">Earned</th>
					<th scope="col" class="num">Gap</th>
					<th scope="col" class="text">Books are</th>
				</tr>
			</thead>
			<tbody>
				{#each V.programs as p}
					<tr>
						<th scope="row" class="text">
							{p.label}
							<span class="muted">· {p.rows} {p.rows === 1 ? 'program' : 'distributor agreements'}</span>
						</th>
						<td class="num">{cents(p.booked_cents)}</td>
						<td class="num">{cents(p.earned_cents)}</td>
						<td class="num">{cents(p.gap_cents)}</td>
						<td class="text">{dir(p.gap_cents)}-accrued by {pct(Math.abs(p.gap_cents), p.earned_cents)}</td>
					</tr>
				{/each}
			</tbody>
			<tfoot>
				<tr>
					<th scope="row" class="text">Total</th>
					<td class="num">{cents(V.booked_cents)}</td>
					<td class="num">{cents(V.earned_cents)}</td>
					<td class="num">{cents(V.gap_cents)}</td>
					<td class="text">{dir(V.gap_cents)}-accrued by {pct(Math.abs(V.gap_cents), V.earned_cents)}</td>
				</tr>
			</tfoot>
		</table>
		</div>

		<div class="ll-column direction">
			<p class="placeholder" data-placeholder="max-direction-sentence">[MAX: direction sentence]</p>
		</div>

		<figure class="chart" aria-labelledby="split-title">
			<figcaption>
				<span id="split-title" class="chart-title">Where the {dollars(Math.abs(V.gap_cents))} came from, by booking method</span>
				<span class="chart-sub">Gap between booked and earned through {q}, by the method finance used. Right of the line is over-accrued; left is under.</span>
			</figcaption>
			<ol class="split">
				{#each bars as b}
					<li>
						<div class="split-label">
							{b.label}
							<span class="muted">· {b.rows} {b.unit}{b.controls ? ', ' + b.controls + ' booked to the rules' : ''}</span>
						</div>
						<div class="split-row">
							<svg class="split-bar" viewBox="0 0 100 16" preserveAspectRatio="none" role="img"
								aria-label="{b.label}: {signed(b.gap_cents)} {dir(b.gap_cents)}-accrued">
								<line x1="50" y1="0" x2="50" y2="16" class="zero" />
								{#if b.gap_cents >= 0}
									<rect x="50" y="2" width={Math.max(b.w, 0.4)} height="12" class="bar-over" />
								{:else}
									<rect x={50 - b.w} y="2" width={Math.max(b.w, 0.4)} height="12" class="bar-under" />
								{/if}
							</svg>
							<span class="split-value {dir(b.gap_cents)}">{signed(b.gap_cents)}</span>
						</div>
					</li>
				{/each}
			</ol>
		</figure>
		<p class="footnote">
			Bars sum to the {cents(V.gap_cents)} total. Booked and earned are cumulative through December 31,
			{V.program_year}, before the year-end adjustment. Earned applies Galewick's published program rules to every
			claim and purchase on record as of February 27, 2026. Each distributor agreement uses one booking method all
			year; one agreement per method was booked to the rules by finance's own review. A gap within 2% of earned, or
			within $50, counts as no gap.
		</p>
	</section>
</div>

<style>
	.view {
		padding: 0 0 var(--ll-section-gap);
	}
	.eyebrow {
		font-family: var(--ll-sans);
		font-size: 14px;
		font-weight: 600;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: var(--ll-red-42);
		margin: 0 0 12px;
	}
	.verdict {
		margin: 0;
		font-weight: 400;
	}
	.verdict .ll-headline-number {
		display: block;
		color: var(--ll-london-5);
	}
	.verdict-line {
		display: block;
		font-family: var(--ll-serif);
		font-size: 28px;
		line-height: 1.25;
		color: var(--ll-london-5);
		margin-top: 4px;
	}
	.lede {
		font-size: 17px;
		line-height: 1.6;
		color: var(--ll-london-20);
		margin: 24px 0 0;
	}
	.muted {
		color: var(--ll-london-35);
		font-weight: 400;
	}
	.stats {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 24px;
		margin: 40px 0 0;
		padding: 24px 0;
		border-top: 1px solid var(--ll-london-85);
		border-bottom: 1px solid var(--ll-london-85);
	}
	.stat {
		display: flex;
		flex-direction: column;
		gap: 4px;
	}
	.stat .ll-benchmark-value {
		color: var(--ll-london-5);
	}
	.stat-label {
		font-size: 15px;
		line-height: 1.4;
		color: var(--ll-london-35);
	}

	/* Table: design system "Tables". Header Chicago-20, alternating rows, numbers right. */
	.programs {
		width: 100%;
		border-collapse: collapse;
		margin: 0;
		font-size: 13px;
		color: var(--ll-london-20);
	}
	.table-title,
	.chart-title {
		display: block;
		font-family: var(--ll-serif);
		font-size: 22px;
		font-weight: 700;
		line-height: 1.3;
		color: var(--ll-london-5);
		text-align: left;
		margin: 0 0 12px;
	}
	h2.table-title {
		margin-top: 40px;
	}
	.programs thead th {
		background: var(--ll-chicago-20);
		color: #fff;
		font-weight: 600;
		border-right: 1px solid var(--ll-chicago-10);
	}
	.programs thead th:last-child {
		border-right: 0;
	}
	.programs th,
	.programs td {
		padding: 8px 12px;
		border-bottom: 1px solid var(--ll-london-90);
	}
	.programs tbody tr:nth-child(odd) {
		background: #fff;
	}
	.programs tbody th,
	.programs tfoot th {
		font-weight: 600;
	}
	.programs tfoot th,
	.programs tfoot td {
		font-weight: 600;
		border-top: 1px solid var(--ll-london-85);
	}
	.num {
		text-align: right;
		font-variant-numeric: tabular-nums;
		white-space: nowrap;
	}
	.text {
		text-align: left;
	}

	.direction {
		margin-top: 48px;
	}
	.placeholder {
		font-size: 17px;
		line-height: 1.6;
		margin: 0;
		padding: 8px 12px;
		color: var(--ll-red-30);
		border: 1px dashed var(--ll-red-42);
		border-radius: var(--ll-radius);
	}

	.chart {
		margin: 24px 0 0;
	}
	.chart figcaption {
		margin-bottom: 8px;
	}
	.chart-sub {
		display: block;
		font-size: 14px;
		color: var(--ll-london-35);
	}
	.split {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.split li {
		padding: 10px 0;
		border-bottom: 1px solid var(--ll-london-90);
	}
	.split-label {
		font-size: 14px;
		color: var(--ll-london-20);
		margin-bottom: 4px;
	}
	.split-row {
		display: grid;
		grid-template-columns: 1fr 96px;
		align-items: center;
		gap: 12px;
	}
	.split-bar {
		display: block;
		width: 100%;
		height: 16px;
	}
	.zero {
		stroke: var(--ll-london-40);
		stroke-width: 0.3;
	}
	.bar-over {
		fill: var(--ll-chicago-20);
	}
	.bar-under {
		fill: var(--ll-chicago-70);
	}
	.split-value {
		font-size: 14px;
		font-weight: 600;
		text-align: right;
		font-variant-numeric: tabular-nums;
		color: var(--ll-london-5);
	}
	.footnote {
		font-size: 13px;
		font-style: italic;
		line-height: 1.5;
		color: var(--ll-london-35);
		max-width: var(--ll-content-measure);
		margin: 24px 0 0;
	}

	@media (max-width: 640px) {
		.verdict-line {
			font-size: 22px;
		}
		.lede {
			font-size: 15px;
		}
		.stats {
			grid-template-columns: 1fr;
			gap: 16px;
		}
		.table-scroll {
			overflow-x: auto;
		}
		.programs {
			min-width: 640px;
		}
		.split-row {
			grid-template-columns: 1fr 80px;
		}
	}
</style>
