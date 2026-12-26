// Extra parts of the game. Every part is one file in js/mods/ and knows the game only through the object `g` (made in main.js).
// A part that breaks is switched off, piece by piece; the rest of the game goes on. How to write one: see js/mods/README.md.
import { addTexts } from './i18n.js';

/** The parts that are on, in the order in which they may answer first. */
export const LIST = ['crew', 'guide', 'dig', 'museum', 'house', 'arms', 'trade', 'inn', 'street', 'dutchman', 'dive', 'nova', 'voices', 'service', 'photo', 'credits'];
export const mods = [], broken = [];
const strikes = {};
const trip = (m, h, e) => { const k = m.id + '.' + h, n = strikes[k] = (strikes[k] || 0) + 1; if (n === 1) { broken.push(k + ': ' + (e?.message || e)); console.error('part ' + k, e); } if (n > 2) m[h] = null; };
/** Every part hears it. */
export function each(h, ...a) { for (const m of mods) if (m[h]) try { m[h](...a); } catch (e) { trip(m, h, e); } }
/** The first part with an answer wins. No answer = null, undefined or false. */
export function first(h, ...a) { for (const m of mods) if (m[h]) try { const r = m[h](...a); if (r != null && r !== false) return r; } catch (e) { trip(m, h, e); } return null; }
/** The answers of all parts in one list. */
export function all(h, ...a) { const l = []; for (const m of mods) if (m[h]) try { l.push(...(m[h](...a) || [])); } catch (e) { trip(m, h, e); } return l; }
/** Every part may change a value: tune('pay', 90, id). */
export function tune(k, v, ...a) { for (const m of mods) if (m.tune) try { const r = m.tune(k, v, ...a); if (r != null) v = r; } catch (e) { trip(m, 'tune', e); } return v; }
/** Something happened: every part gets on(event, ...). */
export const tell = (ev, ...a) => each('on', ev, ...a);
/** Loads the parts. ?mods=museum,trade loads only those (for tests), ?mods= loads none. */
export async function loadMods(g) {
  const q = new URLSearchParams(location.search).get('mods'), names = q == null ? LIST : q.split(',').filter(Boolean);
  const got = await Promise.all(names.map(n => import(`./mods/${n}.js`).then(m => [n, m.default], e => { broken.push(`${n}: ${e?.message || e}`); console.error('part ' + n, e); return null; })));
  for (const x of got) if (x) try { const m = x[1](g) || {}; m.id = x[0]; if (m.texts) addTexts(m.texts); if (m.css) { const s = document.createElement('style'); s.textContent = m.css; document.head.append(s); } mods.push(m); g.mods[m.id] = m; } catch (e) { broken.push(`${x[0]}: ${e?.message || e}`); console.error('part ' + x[0], e); }
}
