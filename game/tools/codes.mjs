// Purchase codes for the sets in the shop. Only whoever holds the private key can make them; the game checks them with the public key (js/pay.js).
//   node tools/codes.mjs key                       makes a key pair once: private key in ~/kaper-private-key.json, public key on the screen
//   node tools/codes.mjs make <set> <how many> [first number]      prints the codes, one per line
import { webcrypto as C } from 'node:crypto'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const file = process.env.KAPER_KEY || path.join(os.homedir(), 'kaper-private-key.json'), [what, set, count, first = '1'] = process.argv.slice(2), alg = { name: 'ECDSA', namedCurve: 'P-256' };
if (what === 'key') {
  if (fs.existsSync(file)) { console.error(`There is already a key in ${file}. Codes made with it stop working if you replace it.`); process.exit(1); }
  const k = await C.subtle.generateKey(alg, true, ['sign', 'verify']), j = await C.subtle.exportKey('jwk', k.privateKey); fs.writeFileSync(file, JSON.stringify(j), { mode: 0o600 }); console.log(`${j.x}.${j.y}`); console.error(`Private key saved in ${file}. Make a copy, never share it and never put it in the game or on GitHub.`);
} else if (what === 'make' && /^[a-z]+$/.test(set || '') && +count > 0) {
  const k = await C.subtle.importKey('jwk', JSON.parse(fs.readFileSync(file, 'utf8')), alg, false, ['sign']); for (let i = +first; i < +first + +count; i++) { const s = await C.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, k, new TextEncoder().encode(`kaper:${set}.${i}`)); console.log(`${set}.${i}.${Buffer.from(s).toString('base64url')}`); }
} else console.error('Usage: node tools/codes.mjs key   |   node tools/codes.mjs make <set> <how many> [first number]');
