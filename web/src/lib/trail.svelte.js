// Shared between the views: which cause's quarters the grid is asked to show, its sort and the
// agreement that is open. A link to this page carries these three (view.js). Display state
// only; it selects rows the data already holds and computes no figure.
import { tick } from 'svelte';

export const trail = $state({ driver: null, label: '', sort: 'id', open: null });

/** The settings as a link carries them. */
export const viewOf = (t) => ({ error: t.driver ?? '', sort: t.sort, agreement: t.open ?? '' });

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
