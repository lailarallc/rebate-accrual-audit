<script>
	// One page for print or "Save as PDF". Every number comes from $lib/data, as on the main page.
	import V from '$lib/data/verdict.json';
	import M from '$lib/data/method.json';
	import R from '$lib/data/drift.json';
	import G from '$lib/data/grid.json';
	import { onMount } from 'svelte';
	import { dollars, signed, pct, dir } from '$lib/format.js';
	import { DEFAULT, SORTS, parseView, toQuery } from '$lib/view.js';
	const q = 'Q' + V.quarter + ' ' + V.program_year;

	// The settings a link carries: the error marked, the sort, and the agreement that is open.
	const members = G.programs.flatMap((p) => p.members);
	let view = $state.raw({ ...DEFAULT });
	let unknown = $state(false);
	onMount(() => {
		const link = parseView(location.search, V.bridge.map((s) => s.key), members.map((m) => m.id));
		view = link.view;
		unknown = !link.known;
	});
	const step = $derived(V.bridge.find((s) => s.key === view.error));
	const agreement = $derived(members.find((m) => m.id === view.agreement));
	const named = (m) => (m.id === 'install_bonus' ? m.name : m.id + ', ' + m.name);
</script>

<svelte:head>
	<title>Reserve Math: One-Page Summary | Lailara LLC</title>
	<meta name="description" content="A one-page summary of Reserve Math to print or save as a PDF: the rebate reserve on the books, the reserve the program rules support, and the errors between them. Built on a synthetic dataset." />
	<link rel="canonical" href="https://reservemath.lailarallc.com/summary" />
</svelte:head>

<div class="lailara-container">
	<p class="bar no-print">
		<a href={'/' + (toQuery(view) ? '?' + toQuery(view) + '#grid' : '')}>Back to Reserve Math</a>
		<button onclick={() => window.print()}>Print or save as a PDF</button>
	</p>

	<article class="sheet">
		<p class="brand">Lailara LLC <span>Reserve Math · reservemath.lailarallc.com</span></p>
		<h1>Galewick's {V.program_year} Rebate Reserve, Re-Derived From Its Program Rules</h1>
		<p class="note">
			Galewick Climate Systems is an invented HVAC manufacturer, and its figures are a synthetic dataset. Every
			figure on this page is counted, not estimated. Records as of {V.record_as_of}.
		</p>

		<div class="heads">
			<div>
				<span class="big">{dollars(Math.abs(V.gap_cents))}</span>
				<span>{V.gap_cents > 0 ? 'more' : 'less'} rebate reserve on the books at the {V.program_year} year-end close than the program rules say was earned.</span>
			</div>
			<div>
				<span class="big">{V.cells_no_gap} of {V.cells}</span>
				<span>quarters where finance's estimate landed within 2% or $50 of what was earned.</span>
			</div>
		</div>

		<p>
			Finance books the rebate reserve every quarter from an estimate. I worked the same reserve out from the
			program rules for {V.member_rows - 1} distributor agreements and the install bonus, four quarters each, and
			put each answer next to what was booked.
		</p>

		<h2>From the Reserve on the Books to the Reserve the Rules Support</h2>
		{#if unknown}<p class="note" role="status">The link had a setting this page does not recognize, so the summary is shown with none.</p>{/if}
		<p class="note settings">
			<strong>Settings in effect:</strong>
			{step ? 'Error marked: ' + step.label : 'No error marked'}. Sorted {SORTS[view.sort].toLowerCase()}.
			{agreement ? 'Agreement open: ' + named(agreement) : 'No agreement open'}.
		</p>
		<table>
			<thead>
				<tr><th>Step</th><th class="num">Quarters</th><th class="num">Change</th><th class="num">Leaves</th></tr>
			</thead>
			<tbody>
				<tr class="total"><td>Booked to the rebate reserve through {q}</td><td class="num"></td><td class="num"></td><td class="num">{dollars(V.booked_cents)}</td></tr>
				{#each V.bridge as s}
					<tr class:marked={s.key === view.error}><td>{s.label}{#if s.key === view.error}{" (marked)"}{/if}</td><td class="num">{s.cells}</td><td class="num">{signed(-s.gap_cents)}</td><td class="num">{dollars(s.to_cents)}</td></tr>
				{/each}
				<tr class="total"><td>Earned under the program rules</td><td class="num">{V.cells}</td><td class="num">{signed(-V.gap_cents)}</td><td class="num">{dollars(V.earned_cents)}</td></tr>
			</tbody>
		</table>
		<p class="note under">Each quarter's gap is counted under the one booking error that explains most of it.</p>

		{#if agreement}
			<h2>Working for {named(agreement)}</h2>
			<table>
				<thead>
					<tr><th>Quarter</th><th>Named error</th><th class="num">Booked</th><th class="num">Earned</th><th class="num">Gap</th></tr>
				</thead>
				<tbody>
					{#each Object.entries(agreement.cells) as [n, c]}
						<tr><td>Q{n}</td><td>{c.driver === 'no_gap' ? 'None, inside the band' : c.driver_label}</td><td class="num">{dollars(c.booked_cents)}</td><td class="num">{dollars(c.earned_cents)}</td><td class="num">{signed(c.gap_cents)}</td></tr>
					{/each}
				</tbody>
			</table>
		{:else}
		<h2>The Mix of Booking Methods Set the Direction</h2>
		<p>
			The books were {dir(V.gap_cents)}-accrued by {pct(Math.abs(V.gap_cents), V.earned_cents)} of earned.
			{#each V.policies as p, i}{i ? '; ' : ''}{p.label.charAt(0).toLowerCase() + p.label.slice(1)} {signed(p.gap_cents)}{/each}.
			{M.over_cells} quarters were over-accrued and {M.under_cells} under-accrued.
		</p>

		<h2>The Gap Built Through the Year</h2>
		<p>
			{#each R.quarters as x, i}{i ? ', ' : ''}{signed(x.to_date_gap_cents)} at the end of Q{x.quarter}{/each}.
			The year-end entry of {signed(R.year_end_adjustment_cents)} replaces the estimate with the earned amount.
		</p>
		{/if}

		<h2>How to Check These Figures</h2>
		<p>
			Open reservemath.lailarallc.com and select any agreement. Each quarter shows what was booked, what was earned
			and the gap. Select a step of the bridge to see the quarters it counts. Three
			quarters are worked through by hand from the raw invoices, returns and claims.
		</p>
		<p class="foot">Lailara LLC · lailarallc.com · data operations, data and process hygiene, and business intelligence</p>
	</article>
</div>

<style>
	.bar {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 12px;
		max-width: 7.3in;
		margin: 0 auto 16px;
		font-size: 15px;
	}
	.bar a {
		color: var(--ll-chicago-20);
	}
	.bar button {
		font-family: var(--ll-sans);
		font-size: 15px;
		font-weight: 600;
		color: var(--ll-paper);
		background: var(--ll-hk-25);
		border: 0;
		border-radius: var(--ll-radius);
		padding: 8px 16px;
		cursor: pointer;
	}
	.bar button:hover {
		background: var(--ll-hk-15);
	}
	.sheet {
		max-width: 7.3in;
		margin: 0 auto;
		background: var(--ll-paper);
		border: 1px solid var(--ll-london-85);
		padding: 0.5in;
		box-sizing: border-box;
		font-size: 13px;
		line-height: 1.45;
		color: var(--ll-london-20);
	}
	.brand {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		align-items: baseline;
		gap: 4px 12px;
		font-family: var(--ll-serif);
		font-weight: 600;
		font-size: 17px;
		color: var(--ll-chicago-10);
		margin: 0 0 12px;
		padding-bottom: 8px;
		border-bottom: 2px solid var(--ll-hk-25);
	}
	.brand span {
		font-family: var(--ll-sans);
		font-weight: 400;
		font-size: 12px;
		color: var(--ll-london-35);
	}
	h1 {
		font-family: var(--ll-serif);
		font-weight: 600;
		font-size: 22px;
		line-height: 1.2;
		color: var(--ll-chicago-10);
		margin: 0 0 6px;
	}
	h2 {
		font-family: var(--ll-serif);
		font-weight: 600;
		font-size: 15px;
		color: var(--ll-chicago-10);
		margin: 14px 0 4px;
	}
	p {
		margin: 0 0 8px;
	}
	.note {
		font-size: 12px;
		color: var(--ll-london-35);
	}
	.settings {
		color: var(--ll-london-20);
	}
	.marked td {
		font-weight: 600;
		background: var(--ll-chicago-95);
	}
	.under {
		margin-top: 6px;
	}
	.heads {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 24px;
		margin: 12px 0;
		padding: 10px 0;
		border-top: 1px solid var(--ll-london-85);
		border-bottom: 1px solid var(--ll-london-85);
	}
	.big {
		display: block;
		font-family: var(--ll-serif);
		font-weight: 600;
		font-size: 34px;
		line-height: 1.05;
		color: var(--ll-chicago-10);
	}
	table {
		border-collapse: collapse;
		width: 100%;
		font-size: 12px;
	}
	th {
		text-align: left;
		font-weight: 600;
		color: var(--ll-london-5);
		border-bottom: 1px solid var(--ll-london-20);
		padding: 3px 8px 3px 0;
	}
	td {
		border-bottom: 1px solid var(--ll-london-85);
		padding: 3px 8px 3px 0;
		vertical-align: top;
	}
	.num {
		text-align: right;
		font-variant-numeric: tabular-nums;
		white-space: nowrap;
		padding-right: 0;
		padding-left: 8px;
	}
	.total td {
		font-weight: 600;
		color: var(--ll-london-5);
	}
	.foot {
		font-size: 11px;
		color: var(--ll-london-35);
		margin: 12px 0 0;
		padding-top: 8px;
		border-top: 1px solid var(--ll-london-85);
	}
	@media (max-width: 640px) {
		.sheet {
			padding: 16px;
		}
		.heads {
			grid-template-columns: 1fr;
			gap: 12px;
		}
		table {
			font-size: 11px;
		}
		td:first-child {
			overflow-wrap: anywhere;
		}
		.num {
			padding-left: 4px;
		}
	}
	@page {
		size: letter;
		margin: 0.5in;
	}
	@media print {
		.no-print {
			display: none;
		}
		/* The frame's full-height page would push a blank second sheet. */
		:global(.lailara-page) {
			min-height: 0;
			display: block;
		}
		.sheet {
			max-width: none;
			border: 0;
			padding: 0;
		}
	}
</style>
