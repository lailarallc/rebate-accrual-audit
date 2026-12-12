<script>
	// View 3: three cells worked through. Data: $lib/data/drills.json (scripts/views.py drills()),
	// recomputed from the vendored data and checked to the cent against build/accruals.json.
	import D from '$lib/data/drills.json';
	import { cents, signedCents, rate, bp } from '$lib/format.js';

	const tier = (n) => D.tiers[n - 1];
	const growthLine = (d) =>
		d.growth_earned_cents > 0
			? 'cleared the ' + d.growth_threshold_pct + '% hurdle'
			: 'below the ' + d.growth_threshold_pct + '% hurdle, so no bonus';
	const GROWTH_PRACTICE = {
		'G-test': 'tested against the hurdle',
		'G-always': '0.75% booked every quarter, hurdle never tested',
		'G-never': 'never booked'
	};
	const where = (d) => (d.kind === 'install_bonus' ? 'Install bonus program' : d.member + ', ' + d.name);
	const stale = D.stale_rows;
	const ids = stale.map((s) => s.member);
	const staleNames = ids.slice(0, -1).join(', ') + ' and ' + ids[ids.length - 1];
	const lb = D.lookback;
	// R10: an agreement that moves into Tier 4 keeps the Tier 3 gap; name it and the Tier 3 row it matches.
	const t4 = stale.find((s) => s.tiers.includes(4));
	const t4From = t4 ? t4.tiers.indexOf(4) + 1 : 0;
	const t3Twin = t4 ? stale.find((s) => s !== t4 && s.gap_cents === t4.gap_cents) : null;
	// R10: a quarter gap larger than the year's, explained by the other quarters' directions.
	const qList = (qs) => qs.map((q) => 'Q' + q).join(qs.length > 2 ? ', ' : ' and ');
	const offset = (d) => {
		const o = Object.entries(d.other_quarter_gaps_cents);
		return {
			under: qList(o.filter(([, g]) => g < 0).map(([q]) => q)),
			underCents: -o.filter(([, g]) => g < 0).reduce((t, [, g]) => t + g, 0),
			over: qList(o.filter(([, g]) => g > 0).map(([q]) => q))
		};
	};
	const exceedsYear = (d) => Math.sign(d.gap_cents) === Math.sign(d.year_gap_cents) &&
		Math.abs(d.gap_cents) > Math.abs(d.year_gap_cents);
</script>

<section class="view" id="drills" aria-labelledby="drills-title">
	<p class="eyebrow">3 · Three gaps worked through</p>
	<h2 id="drills-title" class="view-title">Three gaps, worked through from the rules</h2>
	<p class="body">
		Three drivers explain most of the money. Each is worked through below for one quarter, starting from the raw
		claims, so a reviewer can follow the correction instead of taking the label on trust.
	</p>

	{#each D.drills as d}
		<article class="drill" aria-labelledby="drill-{d.member}-{d.quarter}">
			<header class="drill-head">
				<h3 id="drill-{d.member}-{d.quarter}" class="block-title">{d.driver_label}</h3>
				<p class="block-sub">
					{where(d)} · Q{d.quarter} 2025 · Booked by: {d.method.charAt(0).toLowerCase() + d.method.slice(1)}
				</p>
			</header>

			<div class="paths">
				<div class="path">
					<h4>What the rules say was earned</h4>
					{#if d.kind === 'part_b'}
						<dl>
							<dt>Equipment invoiced in the quarter</dt><dd>{cents(d.equipment_cents)}</dd>
							<dt>Less returns credited</dt><dd>{cents(-d.returns_cents)}</dd>
							<dt>Qualifying volume</dt><dd>{cents(d.qv_cents)}</dd>
							<dt>
								Tier {d.tier} (from {cents(tier(d.tier).threshold_cents)}): {rate(d.tier_rate_millionths)} on all
								qualifying volume
							</dt><dd>{cents(d.rulebook_rebate_cents)}</dd>
							<dt>
								Growth bonus: volume was {d.volume_vs_baseline_pct}% of the same quarter of 2024,
								{growthLine(d)}
							</dt><dd>{cents(d.growth_earned_cents)}</dd>
							<dt class="total">Earned</dt><dd class="total">{cents(d.earned_cents)}</dd>
						</dl>
					{:else}
						<dl>
							<dt>Claims for Q{d.quarter} installs that the rules pay</dt><dd>{d.earning_claims_installed}</dd>
							<dt class="total">Earned (Table A1 amounts, 25% where paperwork was late)</dt>
							<dd class="total">{cents(d.earned_cents)}</dd>
						</dl>
					{/if}
				</div>

				<div class="path">
					<h4>What finance booked</h4>
					{#if d.policy === 'P2'}
						<dl>
							<dt>Qualifying volume</dt><dd>{cents(d.qv_cents)}</dd>
							<dt>Flat budget rate, set at the start of the year</dt><dd>{bp(d.budget_bp)}</dd>
							<dt>Volume rebate booked</dt><dd>{cents(d.booked_rebate_cents)}</dd>
							<dt>Growth bonus ({GROWTH_PRACTICE[d.growth_practice]})</dt><dd>{cents(d.growth_booked_cents)}</dd>
							<dt class="total">Booked</dt><dd class="total">{cents(d.booked_cents)}</dd>
						</dl>
					{:else if d.policy === 'P3'}
						<dl>
							<dt>Qualifying volume</dt><dd>{cents(d.qv_cents)}</dd>
							<dt>First {cents(tier(2).threshold_cents)}, Tier 1</dt><dd>{cents(0)}</dd>
							{#each d.bands as b}
								<dt>
									{cents(b.from_cents)} to {cents(b.to_cents)} at the Tier {b.tier} rate, {rate(b.rate_millionths)}
								</dt><dd>{cents(b.amount_cents)}</dd>
							{/each}
							<dt>Growth bonus ({GROWTH_PRACTICE[d.growth_practice]})</dt><dd>{cents(d.growth_booked_cents)}</dd>
							<dt class="total">Booked</dt><dd class="total">{cents(d.booked_cents)}</dd>
						</dl>
					{:else}
						<dl>
							<dt>Claims received in Q{d.quarter}, for installs in any quarter</dt><dd>{d.received.n}</dd>
							<dt class="total">Booked (the Table A1 amount on every one, no eligibility test)</dt>
							<dd class="total">{cents(d.booked_cents)}</dd>
						</dl>
					{/if}
				</div>
			</div>

			<div class="driver-box">
				<p class="gap-line">
					Gap: <strong>{signedCents(d.gap_cents)}</strong>
					<span class="muted">({d.gap_cents > 0 ? 'over-accrued' : 'under-accrued'})</span>
				</p>
				{#if exceedsYear(d)}
					{@const o = offset(d)}
					<p>
						That is more than the program's {signedCents(d.year_gap_cents)} for the full year, because {o.under} ran
						{cents(o.underCents)} under, more than {o.over} ran over.
					</p>
				{/if}
				{#if d.policy === 'P2'}
					<p>
						Replace the {bp(d.budget_bp)} budget rate with the Tier {d.tier} rate the quarter's volume earned,
						{rate(d.tier_rate_millionths)}, and the booking becomes {cents(d.corrected_booked_cents)}. The gap goes from
						{signedCents(d.gap_cents)} to {signedCents(d.residual_cents)}.
					</p>
				{:else if d.policy === 'P3'}
					<p>
						Apply the Tier {d.tier} rate to all qualifying volume, as the rulebook does, and the booking becomes
						{cents(d.corrected_booked_cents)}. The gap goes from {signedCents(d.gap_cents)} to
						{signedCents(d.residual_cents)}.
					</p>
				{:else}
					<p>
						{d.not_earned.n} of the {d.received.n} claims received in Q{d.quarter} are claims the rules do not pay,
						worth {cents(d.not_earned.cents)} at Table A1 amounts: {d.not_earned.denied_n} that Galewick denied
						({cents(d.not_earned.denied_cents)}) and {d.not_earned.paid_n} that Galewick paid although the rules do
						not ({cents(d.not_earned.paid_cents)}). Drop them and the booking becomes
						{cents(d.corrected_booked_cents)}. The gap goes from {signedCents(d.gap_cents)} to
						{signedCents(d.residual_cents)}.
					</p>
					<p>
						The other {cents(d.residual_cents)}: {cents(d.residual_timing_cents)} is timing (claims received in the
						quarter for installs in other quarters, net of this quarter's installs claimed later) and
						{cents(d.residual_partial_cents)} is claims that earn 25% because one document arrived late (rule A8).
					</p>
				{/if}
			</div>

			{#if d.policy === 'P3'}
				<div class="stale" aria-labelledby="stale-title">
					<h4 id="stale-title">Why {staleNames} show the same gap every quarter</h4>
					<p>
						This method misses the reach-back: the tier rate should apply to every dollar, and the method applies it
						only above each threshold. What it misses is fixed by the thresholds, not by the volume. At Tier 3 it is
						{#each lb['3'].terms as t, i}{i ? ' less ' : ''}{cents(t.volume_cents)} at {rate(t.rate_millionths)}{/each}:
						{cents(lb['3'].shortfall_cents)}. At Tier 2 it is {cents(lb['2'].terms[0].volume_cents)} at
						{rate(lb['2'].terms[0].rate_millionths)}: {cents(lb['2'].shortfall_cents)}. So a method that is never
						re-derived books the same wrong number every quarter.
					</p>
					{#if t4 && t3Twin}
						<p>
							{t4.member} sits in Tier 4 from Q{t4From} yet shows the same gap as {t3Twin.member} in Tier 3, because
							Table B2 pays Tier 4 at {rate(tier(3).rate_millionths)} on the first {cents(tier(4).threshold_cents)} and
							{rate(tier(4).rate_millionths)} only above it, so from {cents(tier(3).threshold_cents)} up this method
							books what the rules pay and misses only the same reach-back below {cents(tier(3).threshold_cents)}.
						</p>
					{/if}
					<div class="table-scroll">
					<!-- display:block on phones strips table semantics, so the roles are set explicitly. -->
					<!-- svelte-ignore a11y_no_redundant_roles -->
					<table class="data-table stale-table" role="table">
						<thead role="rowgroup">
							<tr role="row">
								<th scope="col" class="text" role="columnheader">Agreement</th>
								<th scope="col" class="text" role="columnheader">Tier, Q1 to Q4</th>
								<th scope="col" class="num" role="columnheader">Gap each quarter</th>
								<th scope="col" class="num" role="columnheader">Gap for the year</th>
							</tr>
						</thead>
						<tbody role="rowgroup">
							{#each stale as s}
								<tr role="row">
									<th scope="row" class="text" role="rowheader">{s.member}</th>
									<td class="text" role="cell" data-label="Tier, Q1 to Q4">{s.tiers.join(', ')}</td>
									<td class="num" role="cell" data-label="Gap each quarter">{signedCents(s.gap_cents)}</td>
									<td class="num" role="cell" data-label="Gap for the year">{signedCents(s.year_gap_cents)}</td>
								</tr>
							{/each}
						</tbody>
					</table>
					</div>
				</div>
			{/if}
		</article>
	{/each}

	<p class="body verdict-slot">
		None of these gaps needed new data to find. Each one closes by applying a rule Galewick already published to volume
		Galewick already had.
	</p>
	<p class="footnote">
		One quarter is worked through for each of the three drivers that explain most quarters. The quarter shown is the
		one with the largest gap for that driver; ties go to the lower agreement number, then the earlier quarter. Quarters
		where the driver's correction does not shrink the gap are not shown here; view 5 lists them. Every figure above is
		recomputed from the claims, invoices and returns on record and matches the booked and earned figures behind view 2
		to the cent.
	</p>
</section>

<style>
	.drill {
		margin-top: 16px;
		padding-bottom: 24px;
		border-bottom: 1px solid var(--ll-london-85);
	}
	.paths {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 24px;
	}
	.path {
		background: #fff;
		padding: 16px;
		border: 1px solid var(--ll-london-90);
	}
	h4 {
		font-family: var(--ll-sans);
		font-size: 14px;
		font-weight: 600;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: var(--ll-london-35);
		margin: 0 0 8px;
	}
	dl {
		display: grid;
		grid-template-columns: 1fr auto;
		gap: 6px 16px;
		margin: 0;
		font-size: 14px;
		color: var(--ll-london-20);
	}
	dt {
		margin: 0;
	}
	dd {
		margin: 0;
		text-align: right;
		font-variant-numeric: tabular-nums;
		white-space: nowrap;
	}
	.total {
		font-weight: 600;
		color: var(--ll-london-5);
		border-top: 1px solid var(--ll-london-85);
		padding-top: 6px;
	}
	.driver-box {
		margin-top: 16px;
		max-width: var(--ll-content-measure);
		font-size: 15px;
		line-height: 1.6;
		color: var(--ll-london-20);
	}
	.driver-box p {
		margin: 0 0 8px;
	}
	.gap-line {
		font-size: 17px;
	}
	.stale {
		margin-top: 16px;
		padding: 16px;
		background: var(--ll-london-95);
		max-width: 860px;
	}
	.stale p {
		font-size: 15px;
		line-height: 1.6;
		color: var(--ll-london-20);
		margin: 0 0 12px;
	}
	.stale-table {
		max-width: 640px;
	}
	@media (min-width: 641px) {
		.stale-table {
			min-width: 480px;
		}
	}
	.verdict-slot {
		margin-top: 24px;
	}
	@media (max-width: 640px) {
		.paths {
			grid-template-columns: 1fr;
			gap: 12px;
		}
		dl {
			font-size: 13px;
		}
		.driver-box,
		.stale p {
			font-size: 14px;
		}
	}
</style>
