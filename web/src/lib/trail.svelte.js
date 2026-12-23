// Shared between the views: which cause's quarters the grid is asked to show. Display state
// only; it selects rows the data already holds and computes no figure.
import { tick } from 'svelte';

export const trail = $state({ driver: null, label: '' });

/** Open the quarters behind a number: mark them in the grid (view 2) and go there. */
export async function showQuarters(driver = null, label = '') {
	trail.driver = driver;
	trail.label = label;
	await tick();
	const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	const title = document.getElementById('grid-title');
	title?.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' });
	title?.focus({ preventScroll: true });
}
