// A copied link must open on the same settings and the same quarters. Node built-ins only.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { DEFAULT, parseView, toQuery } from '../web/src/lib/view.js';

const read = (n) => JSON.parse(fs.readFileSync(new URL(`../web/src/lib/data/${n}.json`, import.meta.url), 'utf8'));
const V = read('verdict');
const G = read('grid');
const members = G.programs.flatMap((p) => p.members);
const errors = V.bridge.map((s) => s.key);
const agreements = members.map((m) => m.id);
const parse = (q) => parseView(q, errors, agreements);

test('a link round trip gives the same settings', () => {
	for (const change of [{}, { error: 'timing' }, { sort: 'gap' }, { agreement: 'install_bonus' }, { error: errors[0], sort: 'gap', agreement: 'D001' }]) {
		const view = { ...DEFAULT, ...change };
		assert.deepEqual(parse('?' + toQuery(view)), { view, known: true });
	}
	assert.equal(toQuery(DEFAULT), '');
});

test('an unknown or old setting gives the default view and says so', () => {
	for (const q of ['?error=gone', '?sort=name', '?sort=constructor', '?agreement=D099', '?quarter=3'])
		assert.deepEqual(parse(q), { view: { ...DEFAULT }, known: false }, q);
});

test('the quarters a link marks add up to the bridge step it names', () => {
	const cells = members.flatMap((m) => Object.values(m.cells));
	for (const s of V.bridge) {
		const marked = cells.filter((c) => c.driver === s.key);
		assert.equal(marked.length, s.cells, s.label);
		assert.equal(marked.reduce((n, c) => n + c.gap_cents, 0), s.gap_cents, s.label);
	}
});
