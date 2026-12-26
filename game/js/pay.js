// The only place that knows about payments. It runs in TEST MODE: nobody is charged.
//
// Going live without a server of your own (README, "Echte betalingen"):
//   1. node tools/codes.mjs key          makes your key pair; put the public key in PUBLIC_KEY below, keep the private one to yourself
//   2. node tools/codes.mjs make delft 500 > delft.txt     500 purchase codes for one set; your shop sends one to every buyer
//   3. put the address of each product in CHECKOUT and set TEST_MODE to false
// The game checks the signature of a code, so nobody can invent one. It cannot see whether a code was already used by somebody else;
// for looks alone that is a fair deal. With accounts and a server you can do better.
export const TEST_MODE = true;
export const CHECKOUT = { provinces: '', delft: '', tulip: '' };
export const PUBLIC_KEY = ''; // "x.y" as printed by tools/codes.mjs

export async function buy(set) {
  if (TEST_MODE) return { ok: true, test: true, id: set.id };
  if (!CHECKOUT[set.id]) throw new Error('No checkout address for ' + set.id); window.open(CHECKOUT[set.id], '_blank', 'noopener'); return { ok: false, code: true };
}
const bytes = s => Uint8Array.from(atob(s.replaceAll('-', '+').replaceAll('_', '/')), c => c.charCodeAt(0));
/** Which set does this code open? null = not a code of ours. A code is <set>.<number>.<signature>. */
export async function redeem(text, key = PUBLIC_KEY) {
  try {
    const m = /([a-z]+)\.(\d+)\.([\w-]{80,100})/.exec(text.replace(/\s+/g, '')), [x, y] = key.split('.'); if (!m || !y) return null;
    const k = await crypto.subtle.importKey('jwk', { kty: 'EC', crv: 'P-256', x, y }, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']);
    return await crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, k, bytes(m[3]), new TextEncoder().encode(`kaper:${m[1]}.${m[2]}`)) ? m[1] : null;
  } catch { return null; }
}
