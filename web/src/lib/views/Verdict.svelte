<script>
	// View 1, the verdict. Every number comes from $lib/data/verdict.json, which
	// scripts/build_site_data.py writes from build/accruals.json. None is typed by hand.
	import V from '$lib/data/verdict.json';
	import { dollars, cents, signed, pct, dir } from '$lib/format.js';
	import { showQuarters } from '$lib/trail.svelte.js';

	const over = V.gap_cents > 0;
	const q = 'Q' + V.quarter + ' ' + V.program_year;

	// Per-policy split: bars diverge from a zero line. Scale to the largest absolute gap.
	const maxAbs = Math.max(...V.policies.map((p) => Math.abs(p.gap_cents)));
	const bars = V.policies.map((p) => ({ ...p, w: (50 * Math.abs(p.gap_cents)) / maxAbs }));

	// The bridge: booked, less each booking error, equals earned. The scale runs over the span
	// the running reserve covers, so the steps can be seen; every step prints its own figure.
	const span = V.bridge.flatMap((s) => [s.from_cents, s.to_cents]);
	const lo = Math.min(...span);
	const hi = Math.max(...span);
	const x = (c) => (100 * (c - lo)) / (hi - lo);
	const quarters = (n) => n + (n === 1 ? ' quarter' : ' quarters');
</script>

<section class="verdict-view" id="verdict" aria-labelledby="verdict-title">
		<div class="ll-column">
			<p class="eyebrow">Reserve Math · Galewick Climate Systems · {V.program_year} program year</p>
			<p class="kicker-line">A check of the rebate reserve against the program rules that set it.</p>
			<h1 id="verdict-title" class="verdict">
				<span class="ll-headline-number">{dollars(Math.abs(V.gap_cents))}</span>
				<span class="verdict-line">
					{over ? 'more' : 'less'} rebate reserve on Galewick's books at the {V.program_year} year-end close than its
					program rules say was earned.
				</span>
			</h1>
			<p class="source">
				<span class="tag">Counted</span>
				<button class="src" onclick={() => showQuarters()}>See every quarter behind it</button>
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
				<span class="stat-label">quarters where finance's estimate landed within 2% or $50 of what was earned.</span>
			</div>
		</div>
		<p class="stats-gloss">
			Booked is what finance put on the balance sheet. Earned is what the program rules say Galewick owed on that date.
		</p>

		<div class="ll-column">
			<p class="lede">
				Finance already has a name for the {dollars(V.booked_cents)} above: the rebate reserve. It gets booked every
				quarter from an estimate. Reserve Math works that same reserve out from the program rules instead, and shows
				where the two disagree.
			</p>
			<p class="lede">
				I worked the reserve out from the rules for every agreement and every quarter, and put each answer next to
				what finance booked. That is what re-derived means here. The bridge below takes the booked reserve down to
				the earned amount one booking error at a time. Select any step to see the quarters behind it. Galewick
				Climate Systems is an invented HVAC manufacturer, and its figures are a synthetic dataset.
			</p>
		</div>

		<figure class="chart bridge" aria-labelledby="bridge-title">
			<figcaption>
				<div id="bridge-title" class="chart-title">From the Reserve on the Books to the Reserve the Rules Support</div>
				<p class="chart-sub">
					{dollars(V.booked_cents)} booked through {q}, less each booking error, leaves {dollars(V.earned_cents)} earned.
					Each step is the reserve that one error put on the books, or kept off them.
				</p>
			</figcaption>
			<ol class="steps">
				<li class="end">
					<span class="step-label">Booked to the rebate reserve</span>
					<svg class="step-bar" viewBox="0 0 100 16" preserveAspectRatio="none" aria-hidden="true">
						<line x1={x(V.booked_cents)} y1="0" x2={x(V.booked_cents)} y2="16" class="mark" />
					</svg>
					<span class="step-value">{dollars(V.booked_cents)}</span>
				</li>
				{#each V.bridge as s}
					<li>
						<span class="step-label">
							{s.label}
							<span class="muted">· {quarters(s.cells)}</span>
							<button class="src" onclick={() => showQuarters(s.key, s.label)}
								aria-label={'See the ' + quarters(s.cells) + ' behind ' + s.label}>See them</button>
						</span>
						<svg class="step-bar" viewBox="0 0 100 16" preserveAspectRatio="none" role="img"
							aria-label="{s.label}: {signed(-s.gap_cents)}, leaving {dollars(s.to_cents)}">
							<rect x={Math.min(x(s.from_cents), x(s.to_cents))} y="2"
								width={Math.max(Math.abs(x(s.to_cents) - x(s.from_cents)), 0.4)} height="12"
								class={s.gap_cents >= 0 ? 'bar-over' : 'bar-under'} />
						</svg>
						<span class="step-value">{signed(-s.gap_cents)} <span class="muted leaves">leaves {dollars(s.to_cents)}</span></span>
					</li>
				{/each}
				<li class="end">
					<span class="step-label">Earned under the program rules</span>
					<svg class="step-bar" viewBox="0 0 100 16" preserveAspectRatio="none" aria-hidden="true">
						<line x1={x(V.earned_cents)} y1="0" x2={x(V.earned_cents)} y2="16" class="mark" />
					</svg>
					<span class="step-value">{dollars(V.earned_cents)}</span>
				</li>
			</ol>
			<p class="chart-pointer">
				A step that comes off is reserve an error put on the books that the rules do not support. A step that goes
				back on is reserve the rules support that an error kept off. Every quarter's gap is counted under the one
				error that explains most of it, so the steps add up to the {cents(V.gap_cents)} gap exactly. The scale covers
				{dollars(lo)} to {dollars(hi)}, not zero up, so that the steps can be seen.
			</p>
		</figure>

		<h2 id="programs-title" class="table-title">The Two Accruals Finance Books</h2>
		<div class="table-scroll">
		<!-- display:block on phones strips table semantics, so the roles are set explicitly. -->
		<!-- svelte-ignore a11y_no_redundant_roles -->
		<table class="programs" aria-labelledby="programs-title" role="table">
			<thead role="rowgroup">
				<tr role="row">
					<th scope="col" class="text" role="columnheader">Program</th>
					<th scope="col" class="num" role="columnheader">Booked</th>
					<th scope="col" class="num" role="columnheader">Earned</th>
					<th scope="col" class="num" role="columnheader">Gap</th>
					<th scope="col" class="text" role="columnheader">Books are</th>
				</tr>
			</thead>
			<tbody role="rowgroup">
				{#each V.programs as p}
					<tr role="row">
						<th scope="row" class="text" role="rowheader">
							{p.label}
							<span class="muted">· {p.rows} {p.rows === 1 ? 'program' : 'distributor agreements'}</span>
						</th>
						<td class="num" role="cell" data-label="Booked">{cents(p.booked_cents)}</td>
						<td class="num" role="cell" data-label="Earned">{cents(p.earned_cents)}</td>
						<td class="num" role="cell" data-label="Gap">{cents(p.gap_cents)}</td>
						<td class="text" role="cell" data-label="Books are">{dir(p.gap_cents)}-accrued by {pct(Math.abs(p.gap_cents), p.earned_cents)}</td>
					</tr>
				{/each}
			</tbody>
			<tfoot role="rowgroup">
				<tr role="row">
					<th scope="row" class="text" role="rowheader">Total</th>
					<td class="num" role="cell" data-label="Booked">{cents(V.booked_cents)}</td>
					<td class="num" role="cell" data-label="Earned">{cents(V.earned_cents)}</td>
					<td class="num" role="cell" data-label="Gap">{cents(V.gap_cents)}</td>
					<td class="text" role="cell" data-label="Books are">{dir(V.gap_cents)}-accrued by {pct(Math.abs(V.gap_cents), V.earned_cents)}</td>
				</tr>
			</tfoot>
		</table>
		</div>

		<div class="ll-column direction">
			<p class="direction-text">
					Over-accrued is the total, not the pattern. Four booking methods pushed the books up and one pulled them
					down hard, and the mix decided the sign. Same rules, same claims, a different mix of methods, and Galewick
					could have been under-reserved instead.
				</p>
		</div>

		<figure class="chart" aria-labelledby="split-title">
			<figcaption>
				<div id="split-title" class="chart-title">Where the {dollars(Math.abs(V.gap_cents))} Came From, by Booking Method</div>
				<p class="chart-sub">Gap between booked and earned through {q}, by the method finance used. Right of the line is over-accrued; left is under.</p>
			</figcaption>
			<ol class="split">
				{#each bars as b}
					<li>
						<div class="split-label">
							{b.label}
							<span class="muted">· {b.rows} {b.unit}{b.controls ? ', ' + b.controls + ' checked against the rules by finance before booking' : ''}</span>
						</div>
						{#if b.gloss}<div class="split-gloss">{b.gloss}</div>{/if}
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
			<p class="chart-pointer">View 5 defines each method. View 3 works three of them through from the claims.</p>
		</figure>
		<p class="footnote">
			Bars sum to the {cents(V.gap_cents)} total. Booked and earned are cumulative through December 31,
			{V.program_year}, before the year-end entry that replaces the estimate with the earned amount (view 4). Earned applies Galewick's published program rules to every
			claim and purchase on record as of February 27, 2026. Each distributor agreement uses one booking method all
			year. In each distributor method, one agreement was checked against the rules by finance before booking, rounded to the nearest $100. A gap within 2% of earned, or
			within $50, counts as no gap.
		</p>
</section>

<style>
	.verdict-view {
		padding: 0 0 var(--ll-section-gap);
	}
	.eyebrow {
		font-family: var(--ll-sans);
		font-size: 14px;
		font-weight: 600;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: var(--ll-hk-25);
		margin: 0 0 12px;
	}
	.kicker-line {
		font-family: var(--ll-sans);
		font-size: 15px;
		line-height: 1.4;
		color: var(--ll-london-35);
		margin: -4px 0 16px;
	}
	.verdict {
		margin: 0;
		font-weight: 400;
	}
	.verdict .ll-headline-number {
		display: block;
		color: var(--ll-chicago-10);
	}
	.source {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 6px 12px;
		margin: 8px 0 0;
		font-size: 14px;
	}
	.tag {
		font-size: 12px;
		font-weight: 600;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: var(--ll-hk-25);
		border: 1px solid var(--ll-hk-25);
		border-radius: var(--ll-radius);
		padding: 0 6px;
	}
	.lede + .lede {
		margin-top: 16px;
	}
	.bridge {
		margin-top: 32px;
	}
	.steps {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.steps li {
		display: grid;
		grid-template-columns: minmax(0, 300px) 1fr minmax(0, 190px);
		align-items: center;
		gap: 12px;
		padding: 8px 0;
		border-bottom: 1px solid var(--ll-london-90);
	}
	.step-label {
		font-size: 14px;
		line-height: 1.35;
		color: var(--ll-london-20);
	}
	.steps .end .step-label,
	.steps .end .step-value {
		font-weight: 600;
		color: var(--ll-chicago-10);
	}
	.step-bar {
		display: block;
		width: 100%;
		height: 16px;
	}
	.mark {
		stroke: var(--ll-chicago-10);
		stroke-width: 0.6;
	}
	.step-value {
		font-size: 14px;
		font-weight: 600;
		text-align: right;
		font-variant-numeric: tabular-nums;
		color: var(--ll-london-5);
	}
	.leaves {
		display: block;
		font-size: 12px;
	}
	.verdict-line {
		display: block;
		font-family: var(--ll-serif);
		font-size: 28px;
		line-height: 1.25;
		font-weight: 600;
		color: var(--ll-chicago-10);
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
	.stats-gloss {
		font-size: 15px;
		line-height: 1.5;
		color: var(--ll-london-35);
		max-width: var(--ll-content-measure);
		margin: 12px 0 0;
	}
	.stat .ll-benchmark-value {
		color: var(--ll-chicago-10);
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
		font-weight: 600;
		line-height: 1.3;
		color: var(--ll-chicago-10);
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

	.chart-pointer {
		font-size: 14px;
		line-height: 1.5;
		color: var(--ll-london-35);
		margin: 12px 0 0;
	}
	.direction {
		margin-top: 48px;
	}
	.direction-text {
		font-size: 17px;
		line-height: 1.6;
		color: var(--ll-london-20);
		margin: 0;
	}

	.chart {
		margin: 24px 0 0;
	}
	.chart figcaption {
		margin-bottom: 8px;
	}
	.chart-sub {
		display: block;
		margin: 0;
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
	.split-gloss {
		font-size: 13px;
		line-height: 1.4;
		color: var(--ll-london-35);
		margin: -2px 0 4px;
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
		fill: var(--ll-tokyo-40);
	}
	.bar-under {
		fill: var(--ll-hk-35);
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
		.lede,
		.direction-text {
			font-size: 15px;
		}
		.stats {
			grid-template-columns: 1fr;
			gap: 16px;
		}
		/* The programs table stacks each row as a block of labeled lines: nothing scrolls
		   sideways on a phone (owner rule, 2026-12-09). The program name is the lead line. */
		.programs,
		.programs tbody,
		.programs tfoot,
		.programs tr,
		.programs th,
		.programs td {
			display: block;
			width: 100%;
			box-sizing: border-box;
		}
		.programs thead {
			position: absolute;
			width: 1px;
			height: 1px;
			overflow: hidden;
			clip: rect(0 0 0 0);
			white-space: nowrap;
		}
		.programs tr {
			padding: 8px 0;
			border-bottom: 1px solid var(--ll-london-90);
		}
		.programs tbody th,
		.programs tfoot th,
		.programs td,
		.programs tfoot td {
			border: none;
			padding: 4px 12px;
		}
		.programs td[data-label] {
			display: flex;
			justify-content: space-between;
			align-items: baseline;
			gap: 12px;
			text-align: right;
			white-space: normal;
			overflow-wrap: anywhere;
		}
		.programs td[data-label]::before {
			content: attr(data-label);
			flex: 0 0 auto;
			font-family: var(--ll-sans);
			font-size: 13px;
			text-align: left;
			font-weight: 600;
			color: var(--ll-london-35);
		}
		.programs td:empty {
			display: none;
		}
		.programs tfoot tr {
			background: var(--ll-london-95);
			border-top: 2px solid var(--ll-london-85);
		}
		.split-row {
			grid-template-columns: 1fr 80px;
		}
		/* The bridge stacks: label, then the bar beside its figure. */
		.steps li {
			grid-template-columns: 1fr 104px;
			gap: 4px 12px;
		}
		.step-label {
			grid-column: 1 / -1;
		}
	}
</style>
