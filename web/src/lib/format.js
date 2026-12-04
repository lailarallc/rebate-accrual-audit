// Display formatting only. Every value comes in as integer cents or a rate from the JSON in
// $lib/data; nothing here derives a figure.
const MINUS = '−';
const whole = new Intl.NumberFormat('en-US');
const twoDp = new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

/** $1,234 (whole dollars, rounded to the nearest dollar). */
export const dollars = (c) => (c < 0 ? MINUS : '') + '$' + whole.format(Math.round(Math.abs(c) / 100));
/** $1,234.56 */
export const cents = (c) => (c < 0 ? MINUS : '') + '$' + twoDp.format(Math.abs(c) / 100);
/** +$1,234 / −$1,234 / $0 */
export const signed = (c) => (c > 0 ? '+' : c < 0 ? MINUS : '') + dollars(Math.abs(c));
/** +$1,234.56 / −$1,234.56 / $0.00 */
export const signedCents = (c) => (c > 0 ? '+' : c < 0 ? MINUS : '') + cents(Math.abs(c));
/** 17500 millionths -> 1.75% */
export const rate = (m) => twoDp.format(m / 10000) + '%';
/** 325 hundredths of a percent -> 3.25% */
export const bp = (b) => twoDp.format(b / 100) + '%';
export const pct = (a, b) => ((100 * a) / b).toFixed(1) + '%';
export const dir = (c) => (c > 0 ? 'over' : c < 0 ? 'under' : 'even');
/** $5K, $10K, $1.2M: compact axis labels. */
export const compact = (c) => {
	const d = Math.abs(c) / 100;
	const s = d >= 1e6 ? (d / 1e6).toFixed(1).replace(/\.0$/, '') + 'M' : d >= 1e3 ? Math.round(d / 1e3) + 'K' : String(Math.round(d));
	return (c < 0 ? MINUS : '') + '$' + s;
};
export const memberLabel = (id) => (id === 'install_bonus' ? 'Install bonus program' : id);
