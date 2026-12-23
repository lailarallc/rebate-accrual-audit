<script>
	import Fold from '$lib/Fold.svelte';
	// View 5: method and limits. Counts and lists from $lib/data/method.json (scripts/views.py method()).
	import M from '$lib/data/method.json';
	import { bp, signedCents, memberLabel } from '$lib/format.js';

	const MEANING = {
		no_gap: 'Booked within 2% of earned, or within $50.',
		tier_misjudged: "Last year's rate, which reflects a different tier than this quarter's volume earned.",
		stale_booking_rate: "A flat budget rate set at the start of the year, which is no tier's rate.",
		retro_not_applied: 'The tier rate applied only above each threshold, not to every dollar.',
		ineligible_volume: 'Booked on volume or claims the rules exclude.',
		timing: 'Booked on claims received in the quarter, not on installs made in it.',
		growth_misjudged: 'Growth bonus booked without the hurdle test, or never booked.'
	};
	const list = (xs) => (xs.length < 2 ? xs.join('') : xs.slice(0, -1).join(', ') + ' and ' + xs[xs.length - 1]);
	const quarters = (qs) => (qs.length === 4 ? 'all four quarters' : list(qs.map((q) => 'Q' + q)));
	const detail = (p) => {
		if (p.key === 'P4-A') return 'Assigned, not drawn: at a quarter end finance can see only the claims in hand.';
		if (p.key === 'P2')
			return 'Budget rates drawn from ' + bp(M.budget_range_bp[0]) + ' to ' + bp(M.budget_range_bp[1]) + ': ' +
				list(Object.entries(p.budget_bp).map(([m, b]) => m + ' ' + bp(b))) + '.';
		return '';
	};
	const g = M.growth_practice;
	const t = M.timing[0];
</script>

<section class="view" id="method" aria-labelledby="method-title">
	<p class="eyebrow">5 · Method and limits</p>
	<h2 id="method-title" class="view-title">How the Numbers Were Made, and What They Cannot Show</h2>
	<p class="body">
		Everything above was built to be checked. This section says what earned means, how each booking method was
		assigned, where the band and the driver rule came from, and what the page cannot tell you.
	</p>

	<Fold title="What Earned Means">
		<p class="body">
			Earned applies Galewick's published program rules to every claim and purchase on record as of February 27, 2026.
			The rules engine is the one from Payout Math, run unchanged. A quarter's earned amount counts installs made in that
			quarter (the install bonus) and purchases invoiced in it, less returns credited in it (the volume rebate).
		</p>

	</Fold>
	<Fold title="How Finance Booked">
		<p class="body">
			Each distributor agreement was given one booking method for the whole year, five agreements per method, by a draw
			made once from a seed fixed in advance (SHA-256 of "{M.seed_string}", mod 2³² = {M.seed}). The draw has
			not been repeated or changed. None of these methods is taken from any real company.
		</p>
		<div class="table-scroll">
			<!-- display:block on phones strips table semantics, so the roles are set explicitly. -->
			<!-- svelte-ignore a11y_no_redundant_roles -->
			<table class="data-table method-table" role="table">
				<thead role="rowgroup">
					<tr role="row">
						<th scope="col" class="text" role="columnheader">Booking method</th>
						<th scope="col" class="text" role="columnheader">Agreements</th>
						<th scope="col" class="text" role="columnheader">Notes</th>
					</tr>
				</thead>
				<tbody role="rowgroup">
					{#each M.policies as p}
						<tr role="row">
							<th scope="row" class="text" role="rowheader">{p.label}</th>
							<td class="text" role="cell" data-label="Agreements">{list(p.members.map(memberLabel))}</td>
							<td class="text" role="cell" data-label="Notes">{detail(p)}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
		<p class="body after">
			Growth bonus, on the methods that book it on its own: tested against the hurdle on {g['G-test'].length} agreements,
			booked at 0.75% every quarter without the test on {list(g['G-always'])}, and never booked on {list(g['G-never'])}.
			The total-volume method tests growth on total volume.
		</p>

	</Fold>
	<Fold title="What Counts as No Gap">
		<p class="body">
			A quarter counts as no gap when finance booked within 2% of what was earned, or within $50, whichever is larger.
			The band was set before any booking was drawn.
		</p>

	</Fold>
	<Fold title="How a Gap Gets Its Driver">
		<p class="body">
			For each quarter outside the band, each booking error that could apply is corrected on its own, and the gap is
			worked out again. The driver is the correction that leaves the smallest gap. What it leaves is the part no single
			error explains.
		</p>
		<div class="table-scroll">
			<!-- display:block on phones strips table semantics, so the roles are set explicitly. -->
			<!-- svelte-ignore a11y_no_redundant_roles -->
			<table class="data-table drivers-table" role="table">
				<thead role="rowgroup">
					<tr role="row">
						<th scope="col" class="text" role="columnheader">Driver</th>
						<th scope="col" class="text" role="columnheader">What finance did</th>
						<th scope="col" class="num" role="columnheader">Quarters</th>
					</tr>
				</thead>
				<tbody role="rowgroup">
					{#each M.drivers as d}
						<tr role="row">
							<th scope="row" class="text" role="rowheader">{d.label}</th>
							<td class="text" role="cell" data-label="What finance did">{MEANING[d.key]}</td>
							<td class="num" role="cell" data-label="Quarters">{d.cells}</td>
						</tr>
					{/each}
				</tbody>
				<tfoot role="rowgroup">
					<tr role="row">
						<th scope="row" class="text" colspan="2" role="rowheader">All quarters checked</th>
						<td class="num" role="cell" data-label="Quarters">{M.cells}</td>
					</tr>
				</tfoot>
			</table>
		</div>
		<p class="body after">
			{M.over_cells} quarters are over-accrued and {M.under_cells} under-accrued. Timing is the driver in one quarter only:
			the {memberLabel(t.member).toLowerCase()} in Q{t.quarter}, {signedCents(t.gap_cents)}, when claims for some
			first-quarter installs had not arrived by the quarter end.
		</p>

	</Fold>
	<Fold title="Where Finance Was Right">
		<p class="body">
			{M.control_cells + M.luck_cells} of {M.cells} quarters are no gap, for two different reasons.
		</p>
		<ul class="body facts">
			<li>
				<strong>{M.control_cells} by review.</strong> On one agreement per method, finance's quarter-close review caught
				the method's error and booked the rules, rounded to the nearest $100: {list(M.controls.map((c) => c.member))},
				all four quarters. These are the control working.
			</li>
			<li>
				<strong>{M.luck_cells} by the method itself.</strong>
				{list(M.luck.map((l) => l.member + ' in ' + quarters(l.quarters)))}. No single rule explains them. Some sat in one tier in both
				years, one changed tier and still landed inside the band, and one quarter matched only because a growth bonus
				booked every quarter happened to equal the bonus earned.
			</li>
		</ul>

	</Fold>
	<Fold title="Limits">
		<ul class="body facts">
			<li>
				<strong>In {M.f2.length} quarters the driver does not explain the gap.</strong> The rule picks the correction that
				leaves the smallest gap, but does not require it to be smaller than the gap it started from. The rule was fixed
				before the data was drawn and is not changed after.
				<span class="inline-list">
					{#each M.f2 as f}
						<span>{memberLabel(f.member)} Q{f.quarter}: gap {signedCents(f.gap_cents)}, {f.driver_label.toLowerCase()} leaves {signedCents(f.residual_cents)}.</span>
					{/each}
				</span>
			</li>
			<li>
				<strong>Q4 earned is not final.</strong> An install in the last days of December can be claimed up to 60 days
				later, which falls after the February 27, 2026 record date. Any such claim is not in Q4 earned.
			</li>
			<li>
				<strong>The direction is set by the method mix.</strong> Booking on total volume never books less than the rules,
				because total volume is never less than qualifying volume. Booking without the lookback never books more volume
				rebate than the rules. The year-end sign follows from how many agreements use each.
			</li>
			<li>
				<strong>Some checks cannot fail on this design.</strong> The stale-rate, lookback and ineligible-volume drivers
				appear because of how those methods work, and every method has a no-gap quarter because of the rows booked by
				review. Only the growth and timing drivers could have failed to appear. The checks that can fail are the match to
				Payout Math's published results and the tests that rework each booking method from the raw invoices, returns and
				claims.
			</li>
			<li>
				<strong>Earned, not paid.</strong> Gaps and the year-end adjustment are measured against what the rules say was
				earned. What Galewick actually paid is a separate question.
			</li>
			<li>
				<strong>Outside the US.</strong> IFRS 15 has the same estimate-and-update rule. Its limit on booking variable
				consideration says "highly probable" where US GAAP says "probable".
			</li>
		</ul>
	</Fold>
</section>

<style>
	.after {
		margin-top: 12px;
	}
	.method-table,
	.drivers-table {
		max-width: 960px;
	}
	.method-table td,
	.drivers-table td {
		white-space: normal;
	}
	.facts {
		padding-left: 20px;
	}
	.facts li {
		margin-bottom: 12px;
	}
	.inline-list {
		display: block;
		margin-top: 4px;
		font-size: 15px;
		color: var(--ll-london-35);
	}
	.inline-list span {
		display: block;
	}
</style>
