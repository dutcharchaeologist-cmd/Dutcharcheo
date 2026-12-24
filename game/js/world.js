// Islands: terrain, buildings, plants, people. terrainH() is used for looks, walking and running aground.
import * as THREE from '../vendor/three.module.min.js';
import { ISLANDS } from './data.js';
import { Paint, PAINT, person } from './ships.js';
import { env } from './sea.js';

const lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = (x, y) => { const a = Math.floor(x), b = Math.floor(y), u = x - a, v = y - b, U = u * u * (3 - 2 * u), V = v * v * (3 - 2 * v); return lerp(lerp(hash(a, b), hash(a + 1, b), U), lerp(hash(a, b + 1), hash(a + 1, b + 1), U), V); };
export const rng = s => { let a = Math.abs(Math.floor(s * 99991)) + 1; return () => (a = (a * 48271) % 2147483647) / 2147483647; };

for (const i of ISLANDS) { i.c = Math.cos(i.rot); i.s = Math.sin(i.rot); i.flats = []; }
export const isle = id => ISLANDS.find(i => i.id === id);
const toLocal = (i, x, z) => { const dx = x - i.x, dz = z - i.z; return [dx * i.c + dz * i.s, -dx * i.s + dz * i.c]; };
const toWorld = (i, u, v) => [i.x + u * i.c - v * i.s, i.z + u * i.s + v * i.c];
export function edge(i, x, z) { // 0 = middle, 1 = coast
  const [u, v] = toLocal(i, x, z), a = u / i.rx, b = v / i.rz, d = Math.hypot(a, b), q = Math.atan2(b, a);
  return d * (1 + .055 * Math.sin(3 * q + i.seed) + .035 * Math.sin(5 * q + i.seed * 2) + .02 * Math.sin(9 * q + i.seed * 3)) ;
}
function isleH(i, x, z) {
  const d = edge(i, x, z), t = 1 - d; if (t < -.75) return -9; const R = Math.min(i.rx, i.rz);
  if (t < 0) return Math.max(-9, t * R * .30);
  let y = Math.min(t * R * .13, 1.5) + ss(.06, .4, t) * .7;
  const ridge = 1 - Math.abs(noise(x * .045 + i.seed, z * .045) * 2 - 1), n = ridge * .7 + noise(x * .11, z * .11 + i.seed) * .3;
  y += ss(.10, .42, t) * n * n * i.h; for (const f of i.flats) { const q = ss(f.r, f.r + 9, Math.hypot(x - f.x, z - f.z)); y = lerp(f.y, y, q); } return y;
}
export function terrainH(x, z) { let h = -9; for (const i of ISLANDS) { const R = Math.max(i.rx, i.rz) * 1.9; if (Math.abs(x - i.x) < R && Math.abs(z - i.z) < R) h = Math.max(h, isleH(i, x, z)); } return h; }
export function nearestIsle(x, z) { let b = ISLANDS[0], m = 1e9; for (const i of ISLANDS) { const d = edge(i, x, z), q = (d - 1) * Math.min(i.rx, i.rz); if (q < m) { m = q; b = i; } } return { i: b, d: m }; }

// ---------- harbour at Texel: jetty towards the east ----------
const tx = isle('texel'); export const JETTY = (() => { const a = .52, dir = [Math.cos(a), Math.sin(a)]; let r = 40; while (isleHraw(tx, tx.x + dir[0] * r, tx.z + dir[1] * r) > .9) r += 1; const len = 44; return { x: tx.x + dir[0] * (r - 4), z: tx.z + dir[1] * (r - 4), dx: dir[0], dz: dir[1], len, w: 2.1, y: 1.75 }; })();
function isleHraw(i, x, z) { return isleH(i, x, z); }
export const jettyPoint = (along, side = 0) => [JETTY.x + JETTY.dx * along - JETTY.dz * side, JETTY.z + JETTY.dz * along + JETTY.dx * side];
export function onJetty(x, z) { const a = (x - JETTY.x) * JETTY.dx + (z - JETTY.z) * JETTY.dz, b = -(x - JETTY.x) * JETTY.dz + (z - JETTY.z) * JETTY.dx; return (a > -1 && a < JETTY.len && Math.abs(b) < JETTY.w) || (a > JETTY.len - 5 && a < JETTY.len && Math.abs(b) < 5); }
export const groundH = (x, z) => onJetty(x, z) ? Math.max(JETTY.y, terrainH(x, z)) : terrainH(x, z);
const TOWN = (() => { const [x, z] = jettyPoint(-20); return { x, z }; })(); tx.flats.push({ x: TOWN.x, z: TOWN.z, r: 24, y: 2.0 });
for (const i of ISLANDS) if (i.farm || i.light) i.flats.push({ x: i.x, z: i.z, r: i.id === 'griend' ? 5 : 10, y: i.id === 'schokland' || i.id === 'marken' ? 4.4 : 3.6 });

export const solids = []; // {x,z,r} obstacles on land
export const NPCS = [];

// ---------- buildings ----------
const T3 = (a, b, c) => new THREE.Vector3(a, b, c);
function prism(w, h, d) { const s = new THREE.Shape([new THREE.Vector2(-w / 2, 0), new THREE.Vector2(w / 2, 0), new THREE.Vector2(0, h)]); const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2); return g; }
function house(P, x, y, z, ry, o = {}) {
  const w = o.w || 5, d = o.d || 8, h = o.h || 3.2, wall = o.wall || '#9b4a35', roof = o.roof || '#b5532f', M = new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);
  const add = (g, c, a = 0, b = 0, e = 0, r = 0) => P.add(g, c, M.clone().multiply(new THREE.Matrix4().makeRotationY(r).setPosition(a, b, e)));
  add(new THREE.BoxGeometry(w, h + 1, d), wall, 0, h / 2 - .5, 0); const rh = w * .62; add(prism(w + .5, rh, d - .3), roof, 0, h, 0);
  if (o.step) { // stepped gable, the "trapgevel"
    for (const s of [1, -1]) { const n = 5; for (let i = 0; i < n; i++) { const ww = w * (1 - i / n) + .1; add(new THREE.BoxGeometry(ww, rh / n + .16, .42), wall, 0, h + rh / n * (i + .5) + .15, s * d / 2); add(new THREE.BoxGeometry(ww + .14, .09, .52), '#eadfc6', 0, h + rh / n * (i + 1) + .23, s * d / 2); } }
  } else for (const s of [1, -1]) add(prism(w, rh - .1, .3), o.gable || '#4d6b52', 0, h, s * (d / 2 - .02));
  const f = d / 2 + .06; add(new THREE.BoxGeometry(1.05, 2.05, .1), o.door || '#2f5d46', 0, 1.02, f); add(new THREE.BoxGeometry(1.3, .12, .14), '#eadfc6', 0, 2.12, f);
  for (const a of [-1, 1]) { const wx = a * w * .31; add(new THREE.BoxGeometry(.9, 1.2, .08), '#efe6d2', wx, 1.65, f - .01); add(new THREE.BoxGeometry(.72, 1.02, .1), '#2b3b45', wx, 1.65, f); add(new THREE.BoxGeometry(.05, 1.02, .12), '#efe6d2', wx, 1.65, f); add(new THREE.BoxGeometry(.72, .05, .12), '#efe6d2', wx, 1.75, f); for (const q of [-1, 1]) add(new THREE.BoxGeometry(.3, 1.16, .07), q * a > 0 ? '#c23b22' : '#c23b22', wx + q * .62, 1.65, f - .02); for (const e of [-.25, .22]) { add(new THREE.BoxGeometry(.08, 1.0, .85), '#2b3b45', a * (w / 2 + .03), 1.7, e * d); add(new THREE.BoxGeometry(.06, 1.2, 1.05), '#efe6d2', a * (w / 2 + .01), 1.7, e * d); } }
  if (h > 4) for (const a of [-1, 0, 1]) { add(new THREE.BoxGeometry(.8, 1.1, .08), '#efe6d2', a * w * .3, 3.9, f - .01); add(new THREE.BoxGeometry(.62, .92, .1), '#2b3b45', a * w * .3, 3.9, f); }
  add(new THREE.BoxGeometry(.75, 1.7, .75), '#7f3b2a', w * .1, h + rh * .95, -d * .22); solids.push({ x, z, r: Math.min(w, d) / 2 + .7 }); if (d > w + 1) for (const s of [1, -1]) solids.push({ x: x + Math.sin(ry) * s * d * .3, z: z + Math.cos(ry) * s * d * .3, r: w / 2 + .5 });
}
const mills = [];
function windmill(scene, P, x, y, z, ry, s = 1) {
  P.at(new THREE.CylinderGeometry(3.4 * s, 4.2 * s, 3.4 * s, 8), '#9b4a35', x, y + 1.6 * s, z).at(new THREE.CylinderGeometry(4.9 * s, 4.9 * s, .16, 16), '#8a6a45', x, y + 3.5 * s, z).at(new THREE.CylinderGeometry(2.1 * s, 3.3 * s, 7 * s, 8), '#4a4437', x, y + 6.9 * s, z).at(new THREE.SphereGeometry(2.2 * s, 10, 6, 0, 6.3, 0, 1.6), '#6b4a30', x, y + 10.3 * s, z, 0, 0, 0, [1, 1.05, 1.25]);
  for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283; P.box(.07, .9 * s, .07, '#eadfc6', x + Math.cos(a) * 4.8 * s, y + 4 * s, z + Math.sin(a) * 4.8 * s); } P.box(1.1 * s, 2 * s, .2, '#2f5d46', x + Math.sin(ry) * 3.95 * s, y + 1.2 * s, z + Math.cos(ry) * 3.95 * s, 0, ry, 0);
  const g = new THREE.Group(); g.position.set(x + Math.sin(ry) * 3.0 * s, y + 10.9 * s, z + Math.cos(ry) * 3.0 * s); g.rotation.y = ry; const r = new THREE.Group(), q = new Paint(); q.ball(.4 * s, '#c23b22', 0, 0, .1);
  for (let k = 0; k < 4; k++) { const m = new THREE.Matrix4().makeRotationZ(k * Math.PI / 2), a = (w, h, d, c, X, Y, Z = 0) => q.add(new THREE.BoxGeometry(w * s, h * s, d * s), c, m.clone().multiply(new THREE.Matrix4().makeTranslation(X * s, Y * s, Z * s))); a(.22, 8.6, .2, '#eadfc6', 0, 4.3); a(1.25, 6.6, .05, '#e6dabb', .78, 5.1, .02); for (let i = 0; i < 9; i++) a(1.35, .07, .1, '#7a5a3a', .78, 1.9 + i * .8, .05); a(.07, 6.6, .1, '#7a5a3a', 1.42, 5.1, .05); }
  r.add(q.mesh()); g.add(r); scene.add(g); mills.push(r); solids.push({ x, z, r: 4.4 * s });
}
function brandaris(scene, P, x, y, z) { // Terschelling lighthouse, square and yellow
  P.box(5.4, 19, 5.4, '#d8b25a', x, y + 9, z).box(5.8, .5, 5.8, '#b98f3c', x, y + 6.4, z).box(5.8, .5, 5.8, '#b98f3c', x, y + 12.4, z).box(6.4, .6, 6.4, '#b98f3c', x, y + 18.6, z).box(1.2, 2.4, .2, '#3a2a1c', x, y + 1.2, z + 2.75).cyl(1.8, 1.9, 2.4, '#2b3b45', x, y + 20, z).at(new THREE.ConeGeometry(2.3, 1.6, 10), '#8e2b20', x, y + 22, z);
  for (const h of [4, 9.4, 15.4]) for (const s of [1, -1]) P.box(.8, 1.3, .1, '#2b3b45', x, y + h, z + s * 2.74).box(.1, 1.3, .8, '#2b3b45', x + s * 2.74, y + h, z); solids.push({ x, z, r: 4.2 });
  const m = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 1.5, 10), new THREE.MeshBasicMaterial({ color: '#ffe2a0' })); m.position.set(x, y + 20, z); scene.add(m);
  const beam = new THREE.Mesh(new THREE.ConeGeometry(16, 170, 18, 1, true).translate(0, -85, 0).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ffe9b8', transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); beam.position.copy(m.position); scene.add(beam); return beam;
}

export function makeWorld(scene, quality) {
  const col = new THREE.Color(), c = { wet: '#a08a63', sand: '#e0c793', dune: '#d8c08a', grass: '#8d9a55', green: '#6d8c4a', bed: '#5d6a52' }, k = Object.fromEntries(Object.entries(c).map(([a, b]) => [a, new THREE.Color(b)]));
  const P = {}, tufts = [], shells = []; let beam = null;
  for (const i of ISLANDS) {
    const N = quality ? 92 : 64, ex = 1.42, g = new THREE.PlaneGeometry(2, 2, N, N); g.rotateX(-Math.PI / 2); const p = g.attributes.position, cols = [];
    for (let j = 0; j < p.count; j++) { const [x, z] = toWorld(i, p.getX(j) * i.rx * ex, p.getZ(j) * i.rz * ex), y = isleH(i, x, z), n = noise(x * .35, z * .35); p.setXYZ(j, x, Math.max(y, -6), z);
      col.copy(k.bed).lerp(k.wet, ss(-2.5, -.2, y)).lerp(k.sand, ss(.15, .75, y)).lerp(k.dune, ss(1.4, 2.2, y)); const gr = ss(2.0, 3.0, y + (noise(x * .13, z * .13) - .5) * 2.0); col.lerp(i.farm || i.port ? k.green : k.grass, gr * (.85 + n * .15)); col.multiplyScalar(.90 + n * .16); cols.push(col.r, col.g, col.b); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true })); m.receiveShadow = true; m.name = i.id; scene.add(m);
    P[i.id] = new Paint(); const r = rng(i.seed), A = i.rx * i.rz, n = clamp(A / (quality ? 9 : 18), 60, quality ? 720 : 330) | 0;
    for (let j = 0; j < n; j++) { const a = r() * 6.283, q = Math.sqrt(r()) * .93, [x, z] = toWorld(i, Math.cos(a) * q * i.rx, Math.sin(a) * q * i.rz), y = isleH(i, x, z); if (y > 1.9 && !i.flats.some(f => Math.hypot(x - f.x, z - f.z) < f.r - 1)) tufts.push([x, y, z, .6 + r() * .9, r() * 6]); else if (y > .3 && y < 1.6 && r() < .35) shells.push([x, y, z, .5 + r(), r() * 6]); }
    if (!i.port) for (let q = 0; q < 7; q++) { const a = i.seed + q * .13, [x, z] = toWorld(i, Math.cos(a) * i.rx * (1 + q * .025), Math.sin(a) * i.rz * (1 + q * .025)); P[i.id].cyl(.16, .2, 3.4, '#4a3826', x, isleH(i, x, z) + .9, z); } // groyne
  }
  const at = (i, u, v) => { const [x, z] = toWorld(i, u, v); return [x, isleH(i, x, z), z]; };
  // ----- Texel: harbour town -----
  { const p = P.texel, J = JETTY, side = (a, b) => { const [x, z] = jettyPoint(a, b); return [x, isleH(tx, x, z), z]; }, face = Math.atan2(J.dx, J.dz);
    for (let a = -2; a < J.len; a += .62) { const [x, z] = jettyPoint(a); p.box(J.w * 2, .12, .54, a % 1.24 < .6 ? '#9a7549' : '#8b683f', x, J.y - .06, z, 0, face, 0); }
    { const [x, z] = jettyPoint(J.len - 2.5); p.box(10, .14, 5, '#93704a', x, J.y - .09, z, 0, face, 0); }
    for (let a = 1; a < J.len; a += 5.2) for (const s of [1, -1]) { const [x, z] = jettyPoint(a, s * J.w); p.cyl(.17, .2, 7, '#4a3826', x, J.y - 2.8, z).cyl(.2, .2, .1, '#eadfc6', x, J.y + .75, z); }
    for (const b of [4.7, -4.7]) for (const a of [J.len - .4, J.len - 4.6]) { const [x, z] = jettyPoint(a, b); p.cyl(.24, .26, 7.4, '#4a3826', x, J.y - 2.6, z).cyl(.27, .27, .12, '#eadfc6', x, J.y + 1.15, z); }
    const H = [[-15, 9.5, 5.6, 5.2, 8.5, '#8e3f2c', true], [-15, -9.5, 5.2, 4.8, 8, '#a65a3c', true], [-24, 13.5, 5, 3.2, 8, '#efe3c8', false], [-27, -13, 6, 3.4, 9, '#6f3527', true], [-34, 5, 6.4, 5, 9, '#9b4a35', true], [-35.5, -5.5, 5, 3.1, 7.5, '#e4d5b4', false]];
    H.forEach(([a, b, w, h, d, wall, step], n) => { const [x, y, z] = side(a, b); house(p, x, y, z, face + (b > 12 ? .25 : b < -12 ? -.25 : 0), { w, h, d, wall, step, roof: n % 2 ? '#3f4a50' : '#b5532f', door: ['#2f5d46', '#27527f', '#8e2b20'][n % 3] }); });
    { const [x, y, z] = side(-47, 24); windmill(scene, p, x, y, z, face, 1.05); } { const [x, y, z] = side(-30, -31); windmill(scene, p, x, y, z, face + .3, .85); }
    // slipway with a hull under construction, next to the shipwright
    { const [x, y, z] = side(-6, -14); for (let i = 0; i < 9; i++) { const q = i / 8, R = 1.6 * Math.sin(q * 2.6 + .35); for (const s of [1, -1]) { const w = side(-6 + (q - .5) * 9, -14 + s * R); p.rod(T3(...side(-6 + (q - .5) * 9, -14)).setY(y + .7), T3(w[0], y + 1.5, w[2]), .07, '#c29a63').rod(T3(w[0], y + 1.5, w[2]), T3(w[0], y + 2.7, w[2]), .06, '#c29a63'); } } p.rod(T3(...side(-11, -14)).setY(y + .65), T3(...side(-1.4, -14)).setY(y + .75), .15, '#9a6a3d'); solids.push({ x, z, r: 2.6 }); }
    for (let i = 0; i < 9; i++) { const [x, y, z] = side(-3.5 - (i % 3) * .95, 5.4 + (i / 3 | 0) * .95); p.cyl(.38, .32, .55, '#94602f', x, y + .8, z).cyl(.32, .38, .55, '#94602f', x, y + .27, z).cyl(.39, .39, .07, '#33383a', x, y + .55, z); }
    for (const [a, b, s] of [[-2, -5.6, .9], [-3.2, -5.2, .7], [-2.4, -6.7, .8], [-2, -5.6, .6]]) { const [x, y, z] = side(a, b); p.box(s, s, s, '#b98a52', x, y + s / 2 + (s === .6 ? .9 : 0), z, 0, a, 0); }
    const who = [['voyage', -7, 4.3, '#27527f', 'wide'], ['cabinet', -10.5, -4.2, '#4b2f4e', 'wide'], ['shop', -3.2, -8.4, '#8a5a33', 'cap']];
    for (const [id, a, b, coat, hat] of who) { const [x, y, z] = side(a, b), m = person(coat, hat); m.scale.setScalar(1.06); m.position.set(x, y, z); m.rotation.y = Math.atan2(jettyPoint(0)[0] - x, jettyPoint(0)[1] - z); scene.add(m); NPCS.push({ id, x, y, z, m, ry: m.rotation.y }); solids.push({ x, z, r: .5 });
      const [sx, sy, sz] = side(a - .6, b + (b > 0 ? 1.3 : -1.3)); p.cyl(.06, .07, 2.6, '#5e3b22', sx, sy + 1.3, sz).box(1.25, .75, .08, { voyage: '#27527f', cabinet: '#8e2b20', shop: '#2f5d46' }[id], sx, sy + 2.3, sz, 0, m.rotation.y, 0).box(1.38, .07, .12, '#e9b13c', sx, sy + 2.7, sz, 0, m.rotation.y, 0); const nx = Math.sin(m.rotation.y) * .07, nz = Math.cos(m.rotation.y) * .07; if (id === 'voyage') p.box(.7, .1, .05, '#f3ecdc', sx + nx, sy + 2.3, sz + nz, 0, m.rotation.y, .75).box(.7, .1, .05, '#f3ecdc', sx + nx, sy + 2.3, sz + nz, 0, m.rotation.y, -.75); if (id === 'cabinet') p.at(new THREE.TorusGeometry(.2, .05, 6, 14), '#f3ecdc', sx + nx, sy + 2.3, sz + nz, 0, m.rotation.y, 0); if (id === 'shop') p.box(.09, .55, .05, '#f3ecdc', sx + nx, sy + 2.28, sz + nz, 0, m.rotation.y, 0).box(.36, .14, .06, '#f3ecdc', sx + nx, sy + 2.5, sz + nz, 0, m.rotation.y, 0); } }
  // ----- other islands -----
  { const i = isle('terschelling'); beam = brandaris(scene, P.terschelling, ...at(i, 0, 0)); for (const [u, v, r] of [[13, 7, .4], [16, -5, -.3], [-14, 5, 1]]) { const [x, y, z] = at(i, u, v); house(P.terschelling, x, y - .1, z, r, { w: 4.6, d: 7, h: 2.7, wall: '#a65a3c', roof: '#b5532f' }); } }
  for (const [id, list] of [['wieringen', [[0, 0, .3], [10, 9, 1.6], [-13, -5, .7]]], ['urk', [[0, 0, 0], [-8, 8, .5], [9, 5, -.4], [2, -11, 2]]], ['schokland', [[0, 0, 0], [3, 12, .3], [-3, -13, -.2]]], ['marken', [[0, 0, .4], [9, 7, 1], [-10, 4, -.4], [2, -10, 2.2]]], ['ameland', [[-14, 4, .5], [-3, 8, .2]]], ['schier', [[8, 2, .6]]]]) list.forEach(([u, v, r], n) => { const [x, y, z] = at(isle(id), u, v), wood = id === 'marken' || id === 'schokland'; house(P[id], x, y - .1, z, r, { w: 4.8, d: 7.4, h: 2.6, wall: wood ? ['#2f5d46', '#3b4a52'][n % 2] : ['#a65a3c', '#efe3c8'][n % 2], roof: '#b5532f', gable: wood ? '#e4d5b4' : '#2f5d46' }); });
  { const [x, y, z] = at(isle('wieringen'), 24, -6); windmill(scene, P.wieringen, x, y, z, 1, .8); } { const [x, y, z] = at(isle('ameland'), 26, -4); windmill(scene, P.ameland, x, y, z, 2.6, .85); }
  // wreck ribs on Vlieland, ditch village remains on Griend
  { const i = isle('vlieland'), p = P.vlieland; for (let q = 0; q < 9; q++) for (const s of [1, -1]) { const [x, y, z] = at(i, 30 + q * 1.5, 31.5 + s * (1.2 + Math.sin(q / 8 * 3) * 1.3)); p.rod(T3(x, y - .6, z), T3(x, y + 1.2 + hash(q, s) * 1.6, z + s * .5), .13, '#3a2c1f', .08); } const G = isle('griend'); for (let q = 0; q < 10; q++) { const [x, y, z] = at(G, Math.cos(q) * 9, Math.sin(q) * 7); P.griend.cyl(.12, .15, .9 + hash(q, 1), '#3a2c1f', x, y + .3, z, (hash(q, 2) - .5) * .5, 0, 0); } }
  // sheep
  for (const [id, n] of [['texel', 14], ['wieringen', 8], ['ameland', 7], ['schier', 6]]) { const i = isle(id), r = rng(i.seed + 3); for (let q = 0, t = 0; q < n && t < 200; t++) { const [x, y, z] = at(i, (r() - .5) * i.rx * 1.1, (r() - .5) * i.rz * 1.1); if (y < 2.3 || (id === 'texel' && Math.hypot(x - TOWN.x, z - TOWN.z) < 30) || solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + 1.5)) continue; q++; const a = r() * 6.28, f = [Math.sin(a), Math.cos(a)], p = P[id]; p.ball(.42, '#efe8d8', x, y + .62, z, 0, a, 0, [.85, .85, 1.3]).ball(.17, '#3a322c', x + f[0] * .62, y + .82, z + f[1] * .62, 0, a, 0, [.8, 1, 1.25]); for (const s of [1, -1]) for (const e of [.3, -.3]) p.cyl(.045, .045, .42, '#3a322c', x + f[0] * e + f[1] * s * .18, y + .2, z + f[1] * e - f[0] * s * .18); } }
  for (const id in P) scene.add(P[id].mesh(quality));
  // instanced marram grass and shells
  { const g = new THREE.BufferGeometry(), v = [], n = [], cc = []; for (let b = 0; b < 9; b++) { const a = b * 2.4, r = .08 + (b % 3) * .1, x = Math.cos(a) * r, z = Math.sin(a) * r, l = .7 + (b * 7 % 5) * .13, o = [Math.cos(a) * .38, Math.sin(a) * .38], w = .045; v.push(x - w * Math.sin(a), 0, z + w * Math.cos(a), x + w * Math.sin(a), 0, z - w * Math.cos(a), x + o[0], l, z + o[1]); for (let q = 0; q < 3; q++) n.push(0, 1, 0); cc.push(.30, .33, .13, .30, .33, .13, .70, .68, .36); } g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cc, 3));
    const m = new THREE.InstancedMesh(g, PAINT, tufts.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = T3(0, 1, 0); tufts.forEach(([x, y, z, s, a], j) => m.setMatrixAt(j, M.compose(T3(x, y - .05, z), q.setFromAxisAngle(up, a), T3(s, s, s)))); m.frustumCulled = false; scene.add(m);
    const sg = new THREE.SphereGeometry(.09, 6, 4); const sm = new THREE.InstancedMesh(sg, new THREE.MeshLambertMaterial({ color: '#f1e9dc' }), shells.length); shells.forEach(([x, y, z, s, a], j) => sm.setMatrixAt(j, M.compose(T3(x, y + .02, z), q.setFromAxisAngle(up, a), T3(s, s * .4, s * .7)))); sm.frustumCulled = false; scene.add(sm); }
  // gulls
  const gulls = [], gg = new Paint(); gg.ball(.16, '#f4f1ea', 0, 0, 0, 0, 0, 0, [.8, .7, 2]); const wing = s => { const w = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([0, 0, .16, 0, 0, -.16, s * .75, .05, -.04, 0, 0, -.16, s * 1.25, 0, -.3, s * .75, .05, -.04], 3)), new THREE.MeshBasicMaterial({ color: '#e4e4e0', side: THREE.DoubleSide })); return w; };
  for (let j = 0; j < 12; j++) { const g = new THREE.Group(); g.add(new THREE.Mesh(gg.geometry(), PAINT)); const a = wing(1), b = wing(-1); g.add(a, b); scene.add(g); gulls.push({ g, a, b, r: 14 + hash(j, 1) * 36, h: 9 + hash(j, 2) * 17, s: (.16 + hash(j, 3) * .15) * (j % 2 ? 1 : -1), p: j * 1.7 }); }

  return {
    update(dt, focus) {
      const t = env.t; for (const m of mills) m.rotation.z -= dt * .7 * env.windS; if (beam) { beam.rotation.y = t * .5; beam.material.opacity = env.night * .10; }
      for (const n of NPCS) { n.m.rotation.y = n.ry + Math.sin(t * .6 + n.x) * .14; n.m.scale.y = 1.06 + Math.sin(t * 1.7 + n.z) * .012; }
      for (const u of gulls) { const a = t * u.s + u.p, cx = focus.x, cz = focus.z; u.g.position.set(cx + Math.cos(a) * u.r + Math.sin(t * .05 + u.p) * 20, u.h + Math.sin(t * .4 + u.p) * 2, cz + Math.sin(a) * u.r); u.g.rotation.set(0, -a + (u.s > 0 ? 0 : Math.PI), u.s > 0 ? -.25 : .25); const f = Math.sin(t * 7 + u.p) * Math.max(0, Math.sin(t * .5 + u.p * 2)) * .6; u.a.rotation.z = f + .1; u.b.rotation.z = -f - .1; u.g.visible = env.night < .6; }
    }
  };
}

/** A diggable spot on an island: dry, not too steep, away from houses. */
export function digSpot(i, r = Math.random) {
  for (let n = 0; n < 400; n++) { const a = r() * 6.283, q = Math.sqrt(r()) * .85, [x, z] = toWorld(i, Math.cos(a) * q * i.rx, Math.sin(a) * q * i.rz), y = isleH(i, x, z); if (y < .9 || y > 6) continue; if (Math.abs(isleH(i, x + 1.5, z) - y) > .9 || Math.abs(isleH(i, x, z + 1.5) - y) > .9) continue; if (solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + 3)) continue; return { x, y, z }; }
  return { x: i.x, y: isleH(i, i.x, i.z), z: i.z };
}
