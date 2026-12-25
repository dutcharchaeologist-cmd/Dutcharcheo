// Writes every model in assets/ as text (.json) for hosts that do not serve .glb. Usage: node to_json.mjs <out folder>
import fs from 'node:fs'; import path from 'node:path';
const src = new URL('../assets/', import.meta.url), out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
fs.mkdirSync(path.join(out, 'folk'), { recursive: true });
for (const f of fs.readdirSync(src, { recursive: true }).filter(f => f.endsWith('.glb'))) fs.writeFileSync(path.join(out, f.replace('.glb', '.json')), JSON.stringify({ glb: fs.readFileSync(new URL(f, src)).toString('base64') }));
