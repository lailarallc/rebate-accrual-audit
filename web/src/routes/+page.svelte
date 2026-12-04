<script>
	// One page, five views. Each view reads its own JSON from $lib/data; the page computes nothing.
	import Verdict from '$lib/views/Verdict.svelte';
	import Grid from '$lib/views/Grid.svelte';
	import Drills from '$lib/views/Drills.svelte';
	import Drift from '$lib/views/Drift.svelte';
	import Method from '$lib/views/Method.svelte';
</script>

<svelte:head>
	<title>Reserve Math | Lailara LLC</title>
</svelte:head>

<div class="lailara-container">
	<Verdict />
	<nav class="views-nav" aria-label="On this page">
		<a href="#grid">2 · Every quarter</a>
		<a href="#drills">3 · Three gaps worked through</a>
		<a href="#drift">4 · Through the year</a>
		<a href="#method">5 · Method and limits</a>
	</nav>
	<Grid />
	<Drills />
	<Drift />
	<Method />
</div>

<style>
	.views-nav {
		display: flex;
		flex-wrap: wrap;
		gap: 8px 24px;
		padding: 0 0 24px;
		font-size: 15px;
	}
	.views-nav a {
		color: var(--ll-london-20);
		text-decoration: underline;
	}
	.views-nav a:hover {
		color: var(--ll-chicago-20);
	}
</style>
