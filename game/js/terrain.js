// The shape of the land. No graphics here, so blender/erosion.mjs can use the same formulas.
// Height = coast + dunes + what rain and wind took away or put down (erosion map) + flat places for houses.
import { ISLANDS, WRECKS } from './data.js';
import { hamlet } from './wfc.js';

export const lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
export const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export const noise = (x, y) => { const a = Math.floor(x), b = Math.floor(y), u = x - a, v = y - b, U = u * u * (3 - 2 * u), V = v * v * (3 - 2 * v); return lerp(lerp(hash(a, b), hash(a + 1, b), U), lerp(hash(a, b + 1), hash(a + 1, b + 1), U), V); };
export const rng = s => { let a = Math.abs(Math.floor(s * 99991)) + 1; return () => (a = (a * 48271) % 2147483647) / 2147483647; };

for (const i of ISLANDS) { i.c = Math.cos(i.rot); i.s = Math.sin(i.rot); i.flats = []; }
export const isle = id => ISLANDS.find(i => i.id === id);
export const toLocal = (i, x, z) => { const dx = x - i.x, dz = z - i.z; return [dx * i.c + dz * i.s, -dx * i.s + dz * i.c]; };
export const toWorld = (i, u, v) => [i.x + u * i.c - v * i.s, i.z + u * i.s + v * i.c];
export function edge(i, x, z) { // 0 = middle, 1 = coast
  const [u, v] = toLocal(i, x, z), a = u / i.rx, b = v / i.rz, d = Math.hypot(a, b), q = Math.atan2(b, a);
  return d * (1 + (i.main ? .12 : 1) * (.055 * Math.sin(3 * q + i.seed) + .035 * Math.sin(5 * q + i.seed * 2) + .02 * Math.sin(9 * q + i.seed * 3)));
}
// ---------- erosion: a map per island, made in advance by blender/erosion.mjs ----------
export const RELIEF = { n: 192, span: 1.1, lo: -2.6, hi: 1.5 }; let relief = null;
/** pixels = RGBA of erosion.webp: islands next to each other, 5 per row. Red = height change, green = where water ran, blue = where sand settled. */
export function setRelief(im) { const n = RELIEF.n; relief = ISLANDS.filter(i => !i.main).map((isl, q) => { const h = new Float32Array(n * n), f = new Float32Array(n * n), ox = q % 5 * n, oy = (q / 5 | 0) * n; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const p = ((oy + y) * im.width + ox + x) * 4, k = y * n + x; h[k] = im.data[p] / 255 * (RELIEF.hi - RELIEF.lo) + RELIEF.lo; f[k] = im.data[p + 1] / 255 - im.data[p + 2] / 255; }
    // a texel is smaller on a small island: round the gullies off and keep them shallower there, so that you can still walk
    const size = Math.min(1, Math.min(isl.rx, isl.rz) / 150), g = new Float32Array(n * n); for (let r = size < .8 ? 3 : 2; r--;) { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let s = 0, w = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const X = x + a, Y = y + b; if (X < 0 || Y < 0 || X >= n || Y >= n) continue; const c = (a ? 1 : 2) * (b ? 1 : 2); s += h[Y * n + X] * c; w += c; } g[y * n + x] = s / w; } h.set(g); } for (let k = 0; k < n * n; k++) h[k] *= .45 + .55 * size;
    return { h, f }; }); }
function pick(m, i, x, z) { const [u, v] = toLocal(i, x, z), n = RELIEF.n, a = (u / i.rx / RELIEF.span * .5 + .5) * (n - 1), b = (v / i.rz / RELIEF.span * .5 + .5) * (n - 1); if (a < 0 || b < 0 || a >= n - 1 || b >= n - 1) return 0; const c = Math.floor(a), d = Math.floor(b), s = a - c, t = b - d, k = d * n + c; return (m[k] * (1 - s) + m[k + 1] * s) * (1 - t) + (m[k + n] * (1 - s) + m[k + n + 1] * s) * t; }
/** Above 0: a gully where rain runs. Below 0: sand that was washed together. */
export const wash = (i, x, z) => relief && !i.main ? pick(relief[ISLANDS.indexOf(i)].f, i, x, z) : 0;
export const DEEP = -30; // the open sea: deeper than the lowest trough of a storm wave (about 14 m), so that you never see the bottom there
/** The bottom at m metres from the coast (m below 0): a shelf that runs down to 9 m, and past it the bottom drops away. */
const shelf = m => m > -30 ? m * .30 : Math.max(DEEP, -9 + (m + 30) * .20);
for (const i of ISLANDS) i.reach = Math.max(i.rx, i.rz) * (1 + 136 / Math.min(i.rx, i.rz)) * 1.12; // from here on it is as deep as the open sea
export function isleRaw(i, x, z) {
  const d = edge(i, x, z), t = 1 - d, R = Math.min(i.rx, i.rz); if (t < 0) return shelf(t * R);
  const y = Math.min(t * R * .13, 1.5) + ss(.06, .4, t) * .7, ridge = 1 - Math.abs(noise(x * .045 + i.seed, z * .045) * 2 - 1), n = ridge * .7 + noise(x * .11, z * .11 + i.seed) * .3;
  return y + ss(.10, .42, t) * n * n * i.h;
}
const flatD = (f, x, z) => { if (!f.half) return Math.hypot(x - f.x, z - f.z) - f.r; const dx = x - f.x, dz = z - f.z, u = Math.abs(dx * f.c + dz * f.s) - f.half[0], v = Math.abs(-dx * f.s + dz * f.c) - f.half[1]; return Math.hypot(Math.max(0, u), Math.max(0, v)); };
export function isleH(i, x, z) { let y = isleRaw(i, x, z); if (i.port) return city(x, z, y); if (y <= 0) return y; const dry = y; if (relief && !i.main) y += pick(relief[ISLANDS.indexOf(i)].h, i, x, z); for (const f of i.flats) { const d = flatD(f, x, z); if (d < 26) y = lerp(dry, y, ss(4, 26, d)); if (d < 14) y = lerp(f.y, y, ss(0, 14, d)); } return y; }
/** The bottom away from the islands: deep, but shallower where a wreck lies. */
export function seabed(x, z) { let h = DEEP; for (const w of WRECKS) { const d = Math.hypot(x - w.x, z - w.z); if (d < w.r * 2.6) h = Math.max(h, lerp(w.y + (noise(x * .13, z * .13) - .5) * .7, DEEP, ss(w.r, w.r * 2.6, d))); } return h; }
/** Land that a part of the game lays down for as long as it is needed, such as the ice of Nova Zembla: { x, z, r = half the size, h(x, z) = height }. It is drawn by that part; here it only counts for walking, sailing and the camera. */
export const extra = [];
export function terrainH(x, z) { let h = seabed(x, z); for (const i of ISLANDS) if (Math.abs(x - i.x) < i.reach && Math.abs(z - i.z) < i.reach) h = Math.max(h, isleH(i, x, z)); for (const e of extra) if (Math.abs(x - e.x) < e.r && Math.abs(z - e.z) < e.r) h = Math.max(h, e.h(x, z)); return h; }
export function nearestIsle(x, z) { let b = ISLANDS[0], m = 1e9; for (const i of ISLANDS) { const d = edge(i, x, z), q = (d - 1) * Math.min(i.rx, i.rz); if (q < m) { m = q; b = i; } } return { i: b, d: m }; }

// ---------- the port of Amsterdam: jetty towards the east ----------
export const tx = isle('amsterdam'); export const JETTY = (() => { const a = -.05, dir = [Math.cos(a), Math.sin(a)]; let r = 600; while (isleRaw(tx, tx.x + dir[0] * r, tx.z + dir[1] * r) > .9) r += 1; const len = 44; return { x: tx.x + dir[0] * (r - 4), z: tx.z + dir[1] * (r - 4), dx: dir[0], dz: dir[1], len, w: 2.1, y: 1.75 }; })();
export const jettyPoint = (along, side = 0) => [JETTY.x + JETTY.dx * along - JETTY.dz * side, JETTY.z + JETTY.dz * along + JETTY.dx * side];
export function onJetty(x, z) { const a = (x - JETTY.x) * JETTY.dx + (z - JETTY.z) * JETTY.dz, b = -(x - JETTY.x) * JETTY.dz + (z - JETTY.z) * JETTY.dx; return (a > -1 && a < JETTY.len && Math.abs(b) < JETTY.w) || (a > JETTY.len - 5 && a < JETTY.len && Math.abs(b) < 5); }
export const groundH = (x, z) => { const h = onJetty(x, z) ? Math.max(JETTY.y, terrainH(x, z)) : terrainH(x, z); return h < 2.2 && x < -700 ? Math.max(h, bridgeH(x, z)) : h; };
export const TOWN = (() => { const [x, z] = jettyPoint(-22); return { x, z }; })();
/** Places in the city: a = metres along the line of the jetty (below 0 = into the city), b = to the side. */
export const inCity = (x, z) => [(x - JETTY.x) * JETTY.dx + (z - JETTY.z) * JETTY.dz, -(x - JETTY.x) * JETTY.dz + (z - JETTY.z) * JETTY.dx];
// water: [from a, to a, from b, to b, bottom]. The first is the harbour itself, then the canal along the houses and the one that joins them.
export const CITY = { half: 126, deep: 150, y: 2.0, water: [[0, 34, -150, 150, -3.6], [-65, -54, -118, 118, -2.1], [-55, 1, 44, 54, -2.4]] };
// bridges: [middle a, middle b, length, width, direction 0 = along a, 1 = along b, rise]
export const BRIDGES = [[-59.5, 0, 13.6, 5.2, 0, 1.15], [-59.5, -58, 13.6, 4.4, 0, 1.15], [-59.5, 84, 13.6, 4.4, 0, 1.15], [-7.5, 49, 12.6, 4.0, 1, .75], [-48.6, 49, 12.6, 4.4, 1, 1.0]];
let grow = 0; export const setGrow = v => { grow = v; }; // the coarse rings of the clipmap keep the slope behind the quay wall
function city(x, z, y) {
  const [a, b] = inCity(x, z); if (a > 40 || a < -CITY.deep - 30 || Math.abs(b) > CITY.half + 34) return y; const k = (1 - ss(CITY.half, CITY.half + 28, Math.abs(b))) * (1 - ss(CITY.deep, CITY.deep + 26, -a)) * (1 - ss(24, 38, a)); let h = CITY.y; for (const w of CITY.water) if (a > w[0] - grow && a < w[1] + grow && b > w[2] - grow && b < w[3] + grow) h = Math.min(h, w[4]); return lerp(y, h, k);
}
export function bridgeH(x, z) { const [a, b] = inCity(x, z); for (const [ma, mb, L, W, dir, up] of BRIDGES) { const u = dir ? b - mb : a - ma, v = dir ? a - ma : b - mb; if (Math.abs(u) < L / 2 && Math.abs(v) < W / 2) return CITY.y + .06 + up * (1 - (2 * u / L) ** 2) ** .8; } return -9; }
for (const i of ISLANDS) if (i.light) i.flats.push({ x: i.x, z: i.z, r: 11, y: 3.6 });

// ---------- forts: a square yard behind walls, the gate looks towards local +z ----------
export const FORTS = ISLANDS.filter(i => i.fort).map(i => { const S = [0, 12.5, 15.5, 19][i.fort], y = 4.1, f = { isle: i, id: i.id, lvl: i.fort, S, y, x: i.x, z: i.z, ry: Math.atan2(toWorld({ ...i, x: 0, z: 0 }, 0, 1)[0], toWorld({ ...i, x: 0, z: 0 }, 0, 1)[1]) }; i.flats.push({ x: i.x, z: i.z, y, c: i.c, s: i.s, half: [S + 2.5, S + 2.5] }); f.at = (u, v) => toWorld(i, u, v); f.local = (x, z) => toLocal(i, x, z); return i.court = f; });

// ---------- hamlets, laid out by Wave Function Collapse ----------
export const SQ = 7; // one square in metres
export const HAMLETS = [['wieringen', -4, 2, 7, 5, 6, 9, 2], ['urk', 0, 0, 6, 5, 6, 9, 2], ['marken', 0, 0, 6, 5, 6, 9, 2], ['schokland', 0, 0, 4, 9, 5, 9, 1], ['ameland', -12, 4, 6, 4, 4, 7, 2], ['terschelling', 40, 2, 6, 4, 4, 7, 2], ['texel', 10, -6, 7, 6, 7, 11, 2]].map(([id, u, v, cols, rows, lo, hi, side]) => {
  const i = isle(id), [x, z] = toWorld(i, u, v), y = id === 'schokland' || id === 'marken' ? 4.4 : 3.5; i.flats.push({ x, z, y, c: i.c, s: i.s, half: [cols * SQ / 2 - 1, rows * SQ / 2 - 1] }); const h = { ...hamlet(cols, rows, rng(i.seed + 5.5), [lo, hi], side), isle: i, u, v, cols, rows };
  h.at = (a, b) => toWorld(i, u + (a - cols / 2) * SQ, v + (b - rows / 2) * SQ); h.map = []; for (const q of h.tiles) h.map[q.y * cols + q.x] = q; return i.hamlet = h;
});
/** Signed distance to the nearest path of a hamlet, in metres (below 0 = on the path). */
function lane(i, x, z) {
  const h = i.hamlet; if (!h) return 9; const [u, v] = toLocal(i, x, z), a = (u - h.u) / SQ + h.cols / 2, b = (v - h.v) / SQ + h.rows / 2, c = Math.floor(a), d = Math.floor(b); let m = 9; const wob = (noise(x * .5, z * .5) - .5) * .7;
  for (let y = d - 1; y <= d + 1; y++) for (let k = c - 1; k <= c + 1; k++) { if (k < 0 || y < 0 || k >= h.cols || y >= h.rows) continue; const t = h.map[y * h.cols + k]; if (!t.s.includes('p')) continue; const p = (a - k - .5) * SQ, q = (b - y - .5) * SQ; for (let e = 0; e < 4; e++) if (t.s[e] === 'p') { const [ex, ez] = [[0, -1], [1, 0], [0, 1], [-1, 0]][e], s = Math.min(SQ / 2, Math.max(t.n === 'house' ? 1.6 : 0, p * ex + q * ez)); m = Math.min(m, Math.hypot(p - ex * s, q - ez * s) - 1.05); } if (t.n === 'well') m = Math.min(m, Math.hypot(p, q) - 2.6); }
  const [ex, ey, es] = h.exit, dir = [[0, -1], [1, 0], [0, 1], [-1, 0]][es], px = (a - ex - .5) * SQ, pz = (b - ey - .5) * SQ, s = Math.min(70, Math.max(SQ / 2, px * dir[0] + pz * dir[1])), bend = Math.sin(s * .13 + i.seed) * Math.min(3, (s - SQ / 2) * .12); m = Math.min(m, Math.hypot(px - dir[0] * s - dir[1] * bend, pz - dir[1] * s - dir[0] * bend) - .85); return m + wob * .5;
}

export const solids = []; // {x,z,r} obstacles on land

/** Below 0 = paved. The city is cobbled up to the last row of houses; behind it lie gardens and one road. */
function street(x, z, q) { const [a, b] = inCity(x, z), e = Math.max(Math.abs(b) - CITY.half - 2, -a - 86), d = Math.min(e, Math.max(Math.abs(b) - 2.7, -a - 170)); return d < 0 ? -1 : d < 2 ? lerp(-1, Math.min(q, .4), d / 2) : q; }
const green = (y, x, z) => ss(2.0, 3.0, y + (noise(x * .13, z * .13) - .5) * 2.0);
/** What the ground is like: out = [height, how green 0..1, path (above 0 cobbles, below 0 crushed shells), wash (gully above 0, drift sand below 0)]. */
export function soil(i, x, z, out = [0, 0, 0, 0]) {
  const y = isleH(i, x, z); out[0] = y; out[1] = out[2] = out[3] = 0; if (y < .2) return out; let q = green(y, x, z); if (i.main) q = Math.max(q, ss(.012, .05, 1 - edge(i, x, z)) * (.72 + .5 * noise(x * .021, z * .021))); const w = wash(i, x, z); out[3] = w; q = Math.max(0, Math.min(1, q - Math.max(0, -w - .25) * .9));
  if (i.port) { const s = street(x, z, q); out[2] = Math.max(0, -s); q = Math.max(0, s); } else if (i.court) { const [u, v] = toLocal(i, x, z), S = i.court.S, a = Math.max(Math.abs(u), Math.abs(v)) - S, road = Math.max(Math.abs(u + Math.sin(v * .12) * 1.4 * ss(S, S + 14, v)) - 1.7, S - 2 - v); if (a < 1) { const p = 1 - ss(-.4, 1, a); out[2] = p; q *= 1 - p; } else if (road < 1) { const p = (1 - ss(-.5, 1, road)) * ss(.7, 1.3, y); out[2] = -p; q *= 1 - p; } } else if (i.hamlet) { const d = lane(i, x, z); if (d < .9) { const p = 1 - ss(-.35, .9, d); out[2] = -p * ss(.7, 1.3, y); q *= 1 - p; } } out[1] = q; return out;
}
const S4 = [0, 0, 0, 0];
// how green is it here, for planting grass? [height, 0..1]
export function cover(x, z) { const { i } = nearestIsle(x, z); soil(i, x, z, S4); if (S4[0] < 1.7) return [S4[0], 0]; const a = S4[1]; if (a > .3) for (const s of solids) if (Math.hypot(s.x - x, s.z - z) < s.r - .2) return [S4[0], 0]; return [S4[0], a]; }
