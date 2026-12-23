<script>
	// A titled block that is always open on a computer and can be folded on a phone, where the
	// page is long. It starts open in the built page, so nothing is hidden without scripts; on a
	// phone it then closes unless `phoneOpen` is set. Display only.
	import { onMount } from 'svelte';
	let { title, sub = '', id = undefined, phoneOpen = false, children } = $props();
	let open = $state(true);
	onMount(() => {
		if (!phoneOpen && window.matchMedia('(max-width: 640px)').matches) open = false;
	});
</script>

<details class="fold" bind:open>
	<summary>
		<h3 {id} class="block-title">{title}</h3>
		{#if sub}<span class="block-sub">{sub}</span>{/if}
	</summary>
	{@render children()}
</details>

<style>
	summary {
		list-style: none;
		cursor: default;
		pointer-events: none;
	}
	summary::-webkit-details-marker {
		display: none;
	}
	@media (max-width: 640px) {
		summary {
			cursor: pointer;
			pointer-events: auto;
			display: grid;
			grid-template-columns: 1fr auto;
			column-gap: 12px;
			align-items: baseline;
			padding: 4px 0;
			border-bottom: 1px solid var(--ll-london-85);
		}
		summary::after {
			content: 'Show';
			grid-column: 2;
			grid-row: 1;
			font-size: 13px;
			font-weight: 600;
			color: var(--ll-chicago-20);
			text-decoration: underline;
			text-underline-offset: 2px;
		}
		.fold[open] > summary::after {
			content: 'Hide';
		}
		summary :global(.block-title) {
			margin-top: 16px;
		}
		summary :global(.block-sub) {
			grid-column: 1 / -1;
		}
		.fold[open] > summary {
			margin-bottom: 12px;
		}
	}
</style>
