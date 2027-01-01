// What a link to this page can carry: the error marked in the grid, the sort and the agreement
// that is open. Nothing else goes in the address.
export const DEFAULT = { error: '', sort: 'id', agreement: '' };
export const SORTS = { id: 'By agreement', gap: 'By year gap' };

const KEYS = Object.keys(DEFAULT);

export function toQuery(view) {
	const q = new URLSearchParams();
	for (const k of KEYS) if (view[k] !== DEFAULT[k]) q.set(k, view[k]);
	return q.toString();
}

/**
 * Read a link's settings. `errors` and `agreements` are the keys the page knows. Anything not
 * recognized returns the default view with known: false, so the page can say so.
 */
export function parseView(search, errors, agreements) {
	const q = new URLSearchParams(search);
	const view = Object.fromEntries(KEYS.map((k) => [k, q.get(k) ?? DEFAULT[k]]));
	const known =
		[...q.keys()].every((k) => KEYS.includes(k)) &&
		(view.error === '' || errors.includes(view.error)) &&
		Object.hasOwn(SORTS, view.sort) &&
		(view.agreement === '' || agreements.includes(view.agreement));
	return known ? { view, known } : { view: { ...DEFAULT }, known };
}
