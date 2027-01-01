<script>
	// View 6: how to check the page's figures. Every number comes from $lib/data; none is typed.
	import V from '$lib/data/verdict.json';
	import D from '$lib/data/drills.json';
	import { dollars, cents } from '$lib/format.js';
	import { trail, viewOf } from '$lib/trail.svelte.js';
	import { toQuery } from '$lib/view.js';
	const query = $derived(toQuery(viewOf(trail)));
	const first = D.drills[0];
</script>

<section class="view" id="check" aria-labelledby="check-title">
	<p class="eyebrow">6 · Check it</p>
	<h2 id="check-title" class="view-title">How to Check These Figures</h2>
	<ol class="body steps">
		<li>
			<strong>Open one agreement.</strong> In <a href="#grid">view 2</a>, select any agreement. Each quarter shows what
			was booked, what was earned and the gap. Booked minus earned should equal the gap to the cent.
		</li>
		<li>
			<strong>Work one quarter by hand.</strong> <a href="#drills">View 3</a> takes three quarters from the raw
			invoices, returns and claims to the earned amount, with the rate and the threshold from the program rules on
			each line. The first one should come to {cents(first.earned_cents)} earned.
		</li>
		<li>
			<strong>Add the bridge up.</strong> Start from {dollars(V.booked_cents)} booked at the top of the page, take
			each step off or put it back on, and you should land on {dollars(V.earned_cents)} earned. Select a step to
			see the quarters it counts and their total.
		</li>
		<li>
			<strong>Take the code.</strong> The data, the booking methods, the rule that names each error and the tests
			are in the <a href="https://github.com/lailarallc/rebate-accrual-audit" target="_blank" rel="noopener">public repository</a>.
			The program rules are published with
			<a href="https://payoutmath.lailarallc.com/rules" target="_blank" rel="noopener">Payout Math</a>, which uses
			the same invented company.
		</li>
	</ol>
	<p class="body">
		Every figure on this page is counted from Galewick's records and rules. None is estimated, so none carries a
		range.
	</p>
	<p class="body actions">
		<a class="button" href={'/summary' + (query ? '?' + query : '')}>One-page summary to print or save as a PDF</a>
		<a href="https://lailarallc.com/work/reserve-math" target="_blank" rel="noopener">Read the write-up</a>
	</p>
</section>

<style>
	.steps {
		padding-left: 22px;
	}
	.steps li {
		margin-bottom: 12px;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 12px 24px;
		margin-top: 24px;
	}
	.button {
		display: inline-block;
		font-size: 15px;
		font-weight: 600;
		color: var(--ll-paper);
		background: var(--ll-hk-25);
		border-radius: var(--ll-radius);
		padding: 8px 16px;
		text-decoration: none;
	}
	.button:hover {
		background: var(--ll-hk-15);
		color: var(--ll-paper);
	}
</style>
