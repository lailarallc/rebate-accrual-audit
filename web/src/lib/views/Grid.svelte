<script>
	// View 2: every agreement, every quarter. Data: $lib/data/grid.json (scripts/views.py grid()).
	// Sorting reorders rows inside their program; it computes no figure.
	import G from '$lib/data/grid.json';
	import M from '$lib/data/method.json';
	const noGap = M.cells - M.over_cells - M.under_cells;
	import { dollars, signed } from '$lib/format.js';

	const QS = ['1', '2', '3', '4'];
	let sortBy = $state('id');
	const groups = $derived(
		G.programs.map((p) => ({
			...p,
			members:
				sortBy === 'id' ? p.members : [...p.members].sort((a, b) => b.year_gap_cents - a.year_gap_cents)
		}))
	);
	const shade = (c) => (c.size === 0 ? 'nogap' : (c.gap_cents > 0 ? 'over-' : 'under-') + c.size);
	const [lo, hi] = G.size_edges_cents;
	const sizes = [
		{ n: 1, label: 'Outside the band, under ' + dollars(lo) },
		{ n: 2, label: dollars(lo) + ' to ' + dollars(hi - 100) },
		{ n: 3, label: dollars(hi) + ' and up' }
	];
</script>

<section class="view" id="grid" aria-labelledby="grid-title">
	<p class="eyebrow">2 · Every quarter</p>
	<h2 id="grid-title" class="view-title">Every agreement, every quarter</h2>
	<p class="body">
		Twenty distributor agreements and one install bonus, four quarters each. Every cell asks the same question: what
		finance booked, minus what the rules say was earned.
	</p>

	<div class="controls">
		<div class="legend" aria-label="Colour key">
			<span class="key"><span class="swatch over-2"></span>Over-accrued</span>
			<span class="key"><span class="swatch under-2"></span>Under-accrued</span>
			<span class="key"><span class="swatch nogap"></span>Unshaded: inside the band, 2% or $50</span>
			{#each sizes as s}
				<span class="key"><span class="swatch over-{s.n}"></span><span class="swatch under-{s.n}"></span>{s.label}</span>
			{/each}
		</div>
		<div class="sort" role="group" aria-label="Sort rows">
			<span class="muted">Sort</span>
			<button type="button" aria-pressed={sortBy === 'id'} onclick={() => (sortBy = 'id')}>By agreement</button>
			<button type="button" aria-pressed={sortBy === 'gap'} onclick={() => (sortBy = 'gap')}>By year gap</button>
		</div>
	</div>

	<div class="table-scroll">
		<!-- display:block on phones strips table semantics, so the roles are set explicitly. -->
		<!-- svelte-ignore a11y_no_redundant_roles -->
		<table class="data-table grid" aria-labelledby="grid-title" role="table">
			<thead role="rowgroup">
				<tr role="row">
					<th scope="col" class="text" role="columnheader">Agreement</th>
					<th scope="col" class="text" role="columnheader">Booking method</th>
					{#each QS as q}<th scope="col" class="num" role="columnheader">Q{q}</th>{/each}
					<th scope="col" class="num" role="columnheader">Year to date</th>
				</tr>
			</thead>
			{#each groups as p}
				<tbody role="rowgroup">
					<tr class="program" role="row">
						<th scope="rowgroup" class="text" colspan="2" role="rowheader">{p.label}</th>
						{#each QS as q}<td class="num" role="cell" data-label="Q{q}">{signed(p.quarter_gap_cents[q])}</td>{/each}
						<td class="num" role="cell" data-label="Year to date">{signed(p.year_gap_cents)}</td>
					</tr>
					{#each p.members as m (m.id)}
						<tr role="row">
							<th scope="row" class="text" role="rowheader">
								{m.id === 'install_bonus' ? m.name : m.id}
								{#if m.id !== 'install_bonus'}<span class="muted name">{m.name}</span>{/if}
							</th>
							<td class="text method" role="cell" data-label="Booking method">
								{m.method}
								{#if m.control}<span class="muted note">checked against the rules by finance before booking</span>{/if}
							</td>
							{#each QS as q}
								{@const c = m.cells[q]}
								<td class="num cell {shade(c)}" role="cell" data-label="Q{q}">
									<span class="gap">{signed(c.gap_cents)}</span>
									<span class="driver">{c.driver_label}</span>
								</td>
							{/each}
							<td class="num year" role="cell" data-label="Year to date">{signed(m.year_gap_cents)}</td>
						</tr>
					{/each}
				</tbody>
			{/each}
			<tfoot role="rowgroup">
				<tr role="row">
					<th scope="row" class="text" colspan="2" role="rowheader">Total</th>
					{#each QS as q}<td class="num" role="cell" data-label="Q{q}">{signed(G.total.quarter_gap_cents[q])}</td>{/each}
					<td class="num" role="cell" data-label="Year to date">{signed(G.total.year_gap_cents)}</td>
				</tr>
			</tfoot>
		</table>
	</div>

	<p class="body verdict-slot">
		Finance's estimate held in {noGap} of {M.cells} quarters. In the other {M.over_cells + M.under_cells} it missed, and
		for most agreements it missed the same way quarter after quarter, because an agreement booked with the wrong method stays wrong until someone checks
		it against the rules.
	</p>
	<p class="footnote">
		Each cell is booked minus earned in that quarter alone; the year column is the four quarters added up. Plus is
		over-accrued, minus is under-accrued. The label under each figure is the one booking error that, corrected on its
		own, closes most of that quarter's gap (view 5 has the rule). A quarter within 2% of earned, or within $50, is
		inside the band: no gap, left unshaded. Every shaded quarter is outside the band. Shading shows direction and
		size only.
	</p>
</section>

<style>
	.controls {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		align-items: center;
		gap: 12px 24px;
		margin: 8px 0 16px;
	}
	.legend {
		display: flex;
		flex-wrap: wrap;
		gap: 8px 16px;
		font-size: 13px;
		color: var(--ll-london-20);
	}
	.key {
		display: inline-flex;
		align-items: center;
		gap: 4px;
	}
	.swatch {
		display: inline-block;
		width: 14px;
		height: 14px;
	}
	.swatch.nogap {
		background: #fff;
		border: 1px solid var(--ll-london-85);
	}
	.sort {
		display: flex;
		align-items: center;
		gap: 8px;
		font-size: 13px;
	}
	.sort button {
		font-family: var(--ll-sans);
		font-size: 13px;
		font-weight: 600;
		padding: 6px 12px;
		border-radius: var(--ll-radius);
		border: 1px solid var(--ll-chicago-20);
		background: transparent;
		color: var(--ll-chicago-20);
		cursor: pointer;
	}
	.sort button[aria-pressed='true'] {
		background: var(--ll-chicago-20);
		color: #fff;
	}
	.sort button:hover {
		border-color: var(--ll-chicago-10);
	}
	.sort button:focus-visible {
		outline: 2px solid var(--ll-london-5);
		outline-offset: 2px;
	}
	@media (min-width: 641px) {
		.grid {
			min-width: 860px;
		}
	}
	.grid tbody tr {
		background: transparent;
	}
	.program th,
	.program td {
		background: var(--ll-london-95, #f2f2f2);
		font-weight: 600;
		color: var(--ll-london-5);
	}
	.name,
	.note {
		display: block;
		font-weight: 400;
		font-size: 12px;
	}
	.method {
		min-width: 150px;
	}
	.cell {
		border-left: 2px solid var(--ll-canvas, #f5f3ee);
		min-width: 104px;
	}
	.cell.nogap {
		background: #fff;
	}
	.gap {
		display: block;
		font-weight: 600;
	}
	.driver {
		display: block;
		font-size: 11px;
		white-space: normal;
		line-height: 1.3;
		opacity: 0.9;
	}
	.cell.nogap .driver {
		color: var(--ll-london-35);
	}
	.year {
		font-weight: 600;
	}
	.verdict-slot {
		margin-top: 24px;
	}
	/* Phones: a stacked cell puts its label on the left and the gap over its driver on the right. */
	@media (max-width: 640px) {
		.grid td.cell,
		.grid td.method {
			display: grid;
			grid-template-columns: auto 1fr;
			column-gap: 12px;
			border-left: 0;
		}
		.grid td.cell::before,
		.grid td.method::before {
			grid-row: span 2;
		}
		/* On a shaded cell the label takes the cell's own text colour, which is set for contrast. */
		.grid td.cell::before {
			color: inherit;
		}
	}
</style>
