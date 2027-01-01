<script>
	// View 2: every agreement, every quarter. Data: $lib/data/grid.json (scripts/views.py grid()).
	// Sorting reorders rows inside their program; it computes no figure.
	import G from '$lib/data/grid.json';
	import M from '$lib/data/method.json';
	const noGap = M.cells - M.over_cells - M.under_cells;
	import { dollars, signed, signedCents, cents } from '$lib/format.js';
	import V from '$lib/data/verdict.json';
	import { replaceState } from '$app/navigation';
	import { trail, viewOf } from '$lib/trail.svelte.js';
	import { parseView, toQuery } from '$lib/view.js';

	import { onMount } from 'svelte';

	// A phone shows the first few agreements of a long program until asked for the rest. Marking a
	// cause shows them all, so no marked quarter is hidden.
	const SHORT = 6;
	let showAll = $state(true);
	onMount(() => {
		const link = parseView(location.search, V.bridge.map((s) => s.key), G.programs.flatMap((p) => p.members.map((m) => m.id)));
		trail.driver = link.view.error || null;
		trail.label = V.bridge.find((s) => s.key === link.view.error)?.label ?? '';
		trail.sort = link.view.sort;
		trail.open = link.view.agreement || null;
		unknownLink = !link.known;
		written = toQuery(link.view);
		linkRead = true;
		// A linked agreement may sit past the first few, so a phone shows them all.
		if (window.matchMedia('(max-width: 640px)').matches && !trail.open) showAll = false;
	});

	// The settings, kept in the address so a copied link opens this view.
	let unknownLink = $state(false);
	let linkRead = $state(false);
	let copied = $state('');
	let written = '';
	const query = $derived(toQuery(viewOf(trail)));
	$effect(() => {
		if (!linkRead || query === written) return;
		written = query;
		copied = '';
		unknownLink = false;
		replaceState(location.pathname + (query ? '?' + query : '') + location.hash, {});
	});
	async function copyLink() {
		try {
			await navigator.clipboard.writeText(location.origin + location.pathname + (query ? '?' + query : '') + '#grid');
			copied = 'Link copied.';
		} catch {
			copied = 'Copy failed. The link in the address bar opens this view.';
		}
	}

	// The quarters a number on view 1 asked for.
	const marked = $derived(
		trail.driver ? G.programs.flatMap((p) => p.members.flatMap((m) => Object.values(m.cells))).filter((c) => c.driver === trail.driver) : []
	);
	const markedGap = $derived(marked.reduce((s, c) => s + c.gap_cents, 0));

	const QS = ['1', '2', '3', '4'];
	const groups = $derived(
		G.programs.map((p) => ({
			...p,
			members:
				trail.sort === 'id' ? p.members : [...p.members].sort((a, b) => b.year_gap_cents - a.year_gap_cents)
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
	<h2 id="grid-title" class="view-title" tabindex="-1">Every Agreement, Every Quarter</h2>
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
			<button type="button" aria-pressed={trail.sort === 'id'} onclick={() => (trail.sort = 'id')}>By agreement</button>
			<button type="button" aria-pressed={trail.sort === 'gap'} onclick={() => (trail.sort = 'gap')}>By year gap</button>
		</div>
	</div>

	<p class="body how">
		Select an agreement to open its working: what was booked, what was earned and the gap in each quarter, and what
		is left of the gap once the named error is put right.
	</p>
	<p class="link-row">
		<button type="button" class="copy" onclick={copyLink}>Copy link to this view</button>
		<a href={'/summary' + (query ? '?' + query : '')}>Print this view on one page</a>
		<span role="status">{copied}</span>
	</p>
	{#if unknownLink}
		<p class="body" role="status">The link had a setting this page does not recognize, so the grid is shown unmarked and in order.</p>
	{/if}
	{#if trail.driver}
		<p class="showing" aria-live="polite">
			Marked: the {marked.length} {marked.length === 1 ? 'quarter' : 'quarters'}
			{trail.driver === 'no_gap' ? 'inside the band' : 'counted under ' + trail.label.toLowerCase()},
			{signedCents(markedGap)} in all.
			<button class="src" onclick={() => (trail.driver = null)}>Clear the marks</button>
		</p>
	{/if}

	<div class="table-scroll">
		<!-- display:block on phones strips table semantics, so the roles are set explicitly. -->
		<!-- svelte-ignore a11y_no_redundant_roles -->
		<table class="data-table grid" class:marking={trail.driver} aria-labelledby="grid-title" role="table">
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
					{#each showAll || trail.driver ? p.members : p.members.slice(0, SHORT) as m (m.id)}
						<tr role="row">
							<th scope="row" class="text" role="rowheader">
								<button class="src open" aria-expanded={trail.open === m.id} onclick={() => (trail.open = trail.open === m.id ? null : m.id)}>{m.id === 'install_bonus' ? m.name : m.id}</button>
								{#if m.id !== 'install_bonus'}<span class="muted name">{m.name}</span>{/if}
							</th>
							<td class="text method" role="cell" data-label="Booking method">
								{m.method}
								{#if m.control}<span class="muted note">checked against the rules by finance before booking</span>{/if}
							</td>
							{#each QS as q}
								{@const c = m.cells[q]}
								<td class="num cell {shade(c)}" class:mark={trail.driver === c.driver} role="cell" data-label="Q{q}">
									<span class="gap">{signed(c.gap_cents)}</span>
									<span class="driver">{c.driver_label}</span>
								</td>
							{/each}
							<td class="num year" role="cell" data-label="Year to date">{signed(m.year_gap_cents)}</td>
						</tr>
						{#if trail.open === m.id}
							<tr class="working" role="row">
								<td colspan="7" role="cell">
									<p class="working-title">Working for {m.id === 'install_bonus' ? m.name : m.id + ', ' + m.name}</p>
									<ul class="working-list">
										{#each QS as q}
											{@const c = m.cells[q]}
											<li>
												<strong>Q{q}.</strong>
												Booked {cents(c.booked_cents)}, earned {cents(c.earned_cents)}: a gap of
												{signedCents(c.gap_cents)}.
												{#if c.driver === 'no_gap'}
													That is inside the band of {cents(c.band_cents)}, so it counts as no gap.
												{:else}
													Named error: {c.driver_label.toLowerCase()}. With that one error put right, the gap
													left is {signedCents(c.residual_cents)}.
												{/if}
											</li>
										{/each}
									</ul>
								</td>
							</tr>
						{/if}
					{/each}
					{#if !(showAll || trail.driver) && p.members.length > SHORT}
						<tr class="more" role="row">
							<td colspan="7" role="cell">
								<button class="src" onclick={() => (showAll = true)}>Show all {p.members.length} agreements</button>
							</td>
						</tr>
					{/if}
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
	.link-row {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 8px 20px;
		margin: 0 0 16px;
		font-size: 15px;
		color: var(--ll-london-20);
	}
	.link-row a {
		color: var(--ll-chicago-20);
		text-underline-offset: 2px;
	}
	.copy {
		font-family: var(--ll-sans);
		font-size: 15px;
		font-weight: 600;
		color: var(--ll-chicago-20);
		background: transparent;
		border: 1px solid var(--ll-chicago-20);
		border-radius: var(--ll-radius);
		min-height: 44px;
		padding: 8px 16px;
		cursor: pointer;
	}
	.copy:hover {
		color: var(--ll-chicago-10);
		border-color: var(--ll-chicago-10);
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
	.how {
		margin-top: 16px;
	}
	/* The title takes focus when a number on view 1 sends the reader here; it shows no ring. */
	#grid-title:focus {
		outline: none;
	}
	#grid-title {
		scroll-margin-top: calc(var(--ll-nav-height) + 16px);
	}
	.showing {
		font-size: 15px;
		color: var(--ll-london-20);
		background: var(--ll-chicago-95);
		border-left: 3px solid var(--ll-chicago-20);
		padding: 8px 12px;
		margin: 0 0 12px;
		max-width: var(--ll-content-measure);
	}
	.showing .src {
		margin-left: 8px;
	}
	.open {
		font-weight: 600;
		font-size: inherit;
	}
	/* While a cause is marked, its quarters keep their shade and an outline; the rest step back. */
	.marking .cell:not(.mark) {
		opacity: 0.3;
	}
	.cell.mark {
		outline: 2px solid var(--ll-chicago-10);
		outline-offset: -2px;
	}
	.working td {
		background: var(--ll-chicago-95);
		padding: 12px 16px;
	}
	.working-title {
		font-weight: 600;
		color: var(--ll-chicago-10);
		margin: 0 0 6px;
	}
	.working-list {
		margin: 0;
		padding: 0;
		list-style: none;
		font-size: 14px;
		line-height: 1.5;
	}
	.working-list li {
		padding: 4px 0;
		border-top: 1px solid var(--ll-chicago-85);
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
	/* Phones: each agreement is its name, its method, then the four quarters side by side and
	   the year beneath. A row is about half the height of one line per quarter. */
	@media (max-width: 640px) {
		.grid tbody tr:not(.working):not(.more),
		.grid tfoot tr {
			display: grid;
			grid-template-columns: repeat(4, minmax(0, 1fr));
			gap: 2px;
		}
		.grid tbody tr > th,
		.grid tfoot tr > th,
		.grid td.method,
		.grid td.year,
		.grid tr > td[data-label='Year to date'] {
			grid-column: 1 / -1;
		}
		.grid td.method {
			display: grid;
			grid-template-columns: auto 1fr;
			column-gap: 12px;
		}
		.grid td.method::before {
			grid-row: span 2;
		}
		.grid tr > td[data-label^='Q'] {
			display: block;
			text-align: left;
			padding: 4px 6px;
			border-left: 0;
			min-width: 0;
		}
		.grid tr > td[data-label^='Q']::before {
			display: block;
			font-size: 11px;
			/* On a shaded cell the label takes the cell's own text colour, which is set for contrast. */
			color: inherit;
		}
		.grid .gap {
			font-size: 13px;
		}
		.grid .driver {
			font-size: 10px;
			overflow-wrap: anywhere;
		}
		.working td {
			padding: 8px 12px;
		}
	}
</style>
