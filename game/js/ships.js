// Ship models, built from code: lofted hull, decks, rig, painted stern. Local axes: +z = bow, +x = port, +y = up.
import * as THREE from '../vendor/three.module.min.js';
import { SHIPS, COSMETICS } from './data.js';
import { sailTex, flagTex, sternTex, plankTex, holeTex } from './art.js';

const V3 = (x, y, z) => new THREE.Vector3(x, y, z), C = c => new THREE.Color(c);
const lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };

// Collects coloured shapes into one mesh, which keeps the number of draw calls low.
export class Paint {
  constructor() { this.p = []; this.n = []; this.c = []; }
  add(geo, col, m) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone(); if (m) g.applyMatrix4(m); const k = C(col), p = g.attributes.position, n = g.attributes.normal;
    for (let i = 0; i < p.count; i++) { this.p.push(p.getX(i), p.getY(i), p.getZ(i)); this.n.push(n.getX(i), n.getY(i), n.getZ(i)); this.c.push(k.r, k.g, k.b); } return this;
  }
  at(geo, col, x, y, z, rx = 0, ry = 0, rz = 0, s = 1) { const m = new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), typeof s === 'number' ? V3(s, s, s) : V3(...s)); return this.add(geo, col, m); }
  box(w, h, d, col, ...a) { return this.at(new THREE.BoxGeometry(w, h, d), col, ...a); }
  cyl(r1, r2, h, col, ...a) { return this.at(new THREE.CylinderGeometry(r1, r2, h, 10), col, ...a); }
  ball(r, col, ...a) { return this.at(new THREE.SphereGeometry(r, 10, 8), col, ...a); }
  rod(a, b, r, col, r2 = r) { const d = b.clone().sub(a), l = d.length(); return this.add(new THREE.CylinderGeometry(r2, r, l, 7), col, new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(.5), new THREE.Quaternion().setFromUnitVectors(V3(0, 1, 0), d.normalize()), V3(1, 1, 1))); }
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); return g; }
  mesh(shadow = true) { const m = new THREE.Mesh(this.geometry(), PAINT); m.castShadow = shadow; m.receiveShadow = true; return m; }
}
export const PAINT = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });

// ---------- hull shape: used for the model, for walking on deck and for hit tests ----------
export function hullOf(type) {
  const d = SHIPS[type], Z = d.zones;
  const deckAt = z => { for (const q of Z) if (z < q.z1) return q.y; return Z[Z.length - 1].y; };
  const smoothDeck = z => { let y = Z[0].y; for (let i = 1; i < Z.length; i++) y = lerp(y, Z[i].y, ss((z - Z[i].z0 + 1.1) / 2.2)); return y; };
  const sheer = u => smoothDeck((u - .5) * d.L) + d.bul + .5 * Math.pow(clamp((u - .72) / .28, 0, 1), 2) * d.bul + .35 * Math.pow(clamp((.3 - u) / .3, 0, 1), 2) * d.bul;
  const plan = u => d.B / 2 * (u < .42 ? lerp(d.sternW, 1, ss(u / .42)) : 1) * (u > .52 ? Math.pow(Math.max(0, 1 - Math.pow((u - .52) / .48, 2.7)), .6) : 1);
  const pt = (u, y) => {
    const S = sheer(u), k = -d.draft, v = clamp((y - k) / (S - k), 0, 1), vm = (d.draft + .35) / (S + d.draft), stern = ss((.3 - u) / .3), bow = ss((u - .62) / .38);
    let w; if (v < vm) w = Math.pow(Math.sin(v / vm * Math.PI / 2), lerp(.5, 1.5, stern) + bow * .55); else w = 1 - lerp(.13, .24, stern) * Math.pow((v - vm) / (1 - vm), 1.5);
    return V3(plan(u) * w, y, (u - .5) * d.L - Math.pow(1 - v, 1.9) * d.L * .13 * bow - y * .1 * stern + stern * .0);
  };
  // half width of the hull at local z and height y (uses the station at deck level)
  const half = (z, y) => pt(clamp(z / d.L + .5, 0, 1), y).x;
  const mainZ = Z.find(q => q.z1 > 0 && q.z0 < 0) || Z[1], ramps = [];
  for (let i = 1; i < Z.length; i++) { const a = Z[i - 1], b = Z[i], dh = a.y - b.y, len = Math.abs(dh) * .95 + .3, zc = b.z0; const x = half(zc, Math.max(a.y, b.y)) * .56; for (const s of [-1, 1]) ramps.push(dh > 0 ? { x: s * x, z0: zc, z1: zc + len, y0: a.y, y1: b.y } : { x: s * x, z0: zc - len, z1: zc, y0: a.y, y1: b.y }); }
  const RW = type === 'jacht' ? .42 : .55;
  const walk = (x, z) => { for (const r of ramps) if (Math.abs(x - r.x) < RW && z >= r.z0 - .01 && z <= r.z1 + .01) return lerp(r.y0, r.y1, (z - r.z0) / (r.z1 - r.z0)); return deckAt(z); };
  return { d, deckAt, sheer, pt, half, ramps, RW, walk, mainY: mainZ.y, main: mainZ };
}

const geoCache = {};
function grid(rows, cols, fn, uv) { // fn(i,j) -> Vector3
  const p = [], t = [], ix = []; for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) { const v = fn(i / cols, j / rows); p.push(v.x, v.y, v.z); const q = uv ? uv(i / cols, j / rows, v) : [i / cols, 1 - j / rows]; t.push(q[0], q[1]); }
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const a = j * (cols + 1) + i, b = a + cols + 1; ix.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(t, 2)); g.setIndex(ix); g.computeVertexNormals(); return g;
}
function tint(g, col) { const n = g.attributes.position.count, k = C(col), a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = k.r; a[i * 3 + 1] = k.g; a[i * 3 + 2] = k.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; }
function merge(list) { const out = { position: [], normal: [], uv: [], color: [] }; for (let g of list) { g = g.toNonIndexed(); for (const k in out) { const a = g.attributes[k].array; for (let i = 0; i < a.length; i++) out[k].push(a[i]); } } const g = new THREE.BufferGeometry(); for (const k in out) g.setAttribute(k, new THREE.Float32BufferAttribute(out[k], k === 'uv' ? 2 : 3)); return g; }

const flagU = { value: 0 };
export const tickFlags = t => { flagU.value = t; };
function flagMat(map) {
  const m = new THREE.MeshLambertMaterial({ map, side: THREE.DoubleSide, emissive: '#fff', emissiveMap: map, emissiveIntensity: .32 }); m.onBeforeCompile = s => { s.uniforms.uT = flagU; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position; float q=uv.x; transformed.x+=sin(q*7.-uT*6.)*.13*q*length(vec2(position.z,.3)); transformed.y+=sin(q*4.-uT*4.)*.05*q-q*q*.12;'); }; return m;
}

export function person(coat, hat = 'wide', pants = '#4b4236') {
  const p = new Paint(), skin = '#d9a37c';
  p.cyl(.09, .08, .5, '#ece2cc', .11, .25, 0).cyl(.09, .08, .5, '#ece2cc', -.11, .25, 0).box(.13, .1, .27, '#241c16', .11, .05, .05).box(.13, .1, .27, '#241c16', -.11, .05, .05);
  p.cyl(.2, .21, .34, pants, 0, .62, 0).cyl(.17, .25, .62, coat, 0, 1.05, 0).cyl(.13, .15, .09, '#f3ecdc', 0, 1.38, 0).ball(.15, skin, 0, 1.55, 0, 0, 0, 0, [1, 1.15, 1]).ball(.035, skin, 0, 1.54, .15);
  p.cyl(.06, .07, .55, coat, .27, 1.05, .04, -.25, 0, .22).cyl(.06, .07, .55, coat, -.27, 1.05, .04, -.25, 0, -.22).ball(.065, skin, .33, .8, .12).ball(.065, skin, -.33, .8, .12);
  if (hat === 'wide') p.cyl(.33, .33, .03, '#1d1916', 0, 1.67, 0).cyl(.14, .17, .22, '#1d1916', 0, 1.79, 0).cyl(.175, .175, .05, '#c23b22', 0, 1.71, 0); else if (hat === 'cap') p.ball(.17, hat === 'cap' ? '#a5342a' : '#333', 0, 1.65, 0, 0, 0, 0, [1, .8, 1]); else p.cyl(.2, .16, .14, '#f3ecdc', 0, 1.67, 0).ball(.17, '#f3ecdc', 0, 1.66, -.03);
  if (hat === 'cap') p.at(new THREE.ConeGeometry(.12, .16, 8), '#6b4326', 0, 1.42, .08, Math.PI);
  const g = new THREE.Group(); g.add(p.mesh()); return g;
}

const barrel = () => geoCache.barrel ||= new THREE.LatheGeometry([[0, -.85], [.08, -.85], [.1, -.78], [.17, -.74], [.18, -.6], [.15, -.55], [.14, .1], [.16, .12], [.13, .18], [.11, .72], [.15, .78], [.15, .88], [.08, .88], [.08, .7]].map(a => new THREE.Vector2(...a)), 12);
export function cannonMesh(s = 1) {
  const p = new Paint(); p.at(barrel(), '#33383a', 0, .52, .1, Math.PI / 2);
  p.box(.12, .34, 1.05, '#8d4f2c', .2, .3, -.12).box(.12, .34, 1.05, '#8d4f2c', -.2, .3, -.12).box(.5, .1, .9, '#6d3b20', 0, .2, -.12);
  for (const z of [.25, -.5]) for (const x of [.3, -.3]) p.cyl(.13, .13, .1, '#4a2c1a', x, .13, z, 0, 0, Math.PI / 2);
  const m = p.mesh(); m.scale.setScalar(s); return m;
}

/** Builds a ship. look = {sail, flag, paint, stern}; foe ships get dark sails and the Burgundy cross. */
export function buildShip(type, look, foe = false) {
  const H = hullOf(type), { d, pt, sheer, half } = H, Lh = d.L / 2, group = new THREE.Group(), body = new THREE.Group(); group.add(body);
  const pc = foe ? ['#2a2422', '#7c2a20'] : COSMETICS.paint.find(p => p.id === look.paint).c, [col, gold] = pc;
  const oak = look.paint === 'delft' && !foe ? '#cfd8e2' : '#a3703f', dark = look.paint === 'delft' && !foe ? '#1f4fa3' : '#2a1e16', deckC = '#c9a474';

  // ----- hull planking -----
  const parts = [], NU = 44, un = i => i < .5 ? i : .5 + (1 - Math.pow(1 - (i - .5) * 2, 1.55)) * .5;
  for (const s of [1, -1]) {
    const band = (y0, y1, c, rows) => { const g = grid(rows, NU, (i, j) => { const u = un(i), a = y0(u), b = y1(u), p = pt(u, lerp(b, a, j)); p.x *= s; return p; }, (i, j, v) => [v.z / 5, v.y / 2.1]); if (s < 0) { g.index.array.reverse(); g.computeVertexNormals(); } parts.push(tint(g, c)); };
    const top = u => sheer(u), up = u => sheer(u) - d.bul * 1.12, wl = () => .12;
    band(() => -d.draft, wl, '#c8bb95', 7); band(wl, up, oak, 7); band(up, top, col, 3);
  }
  // decks, bulkheads
  d.zones.forEach((q, n) => {
    const z1 = Math.min(q.z1, Lh - .05), y = q.y, g = grid(26, 6, (i, j) => { const z = lerp(q.z0 + (n ? 0 : .05 - y * .1), z1, j), h = Math.max(.02, half(z, y + .02) - .03); return V3((i * 2 - 1) * h, y, z); }, (i, j, v) => [v.z / 5, v.x / 2.1]); parts.push(tint(g, deckC));
    const nx = d.zones[n + 1]; if (nx) { const a = Math.min(y, nx.y), b = Math.max(y, nx.y), z = nx.z0, h = half(z, a) - .02; const w = grid(1, 1, (i, j) => V3((i * 2 - 1) * h, lerp(b, a, j), z), (i, j, v) => [v.y / 2.1, v.x / 5]); parts.push(tint(w, '#8a5a33')); }
  });
  const hullG = merge(parts); const hull = new THREE.Mesh(hullG, new THREE.MeshLambertMaterial({ map: plankTex(), vertexColors: true, side: THREE.DoubleSide })); hull.castShadow = hull.receiveShadow = true; body.add(hull);

  // ----- painted details -----
  const P = new Paint();
  const wale = (yf, w, t, c) => { for (const s of [1, -1]) { const g = grid(3, NU, (i, j) => { const u = un(i), y = yf(u), k = [[0, w / 2], [t, w / 2], [t, -w / 2], [0, -w / 2]][Math.round(j * 3)], p = pt(u, clamp(y, -d.draft, sheer(u))); return V3(s * (p.x + k[0]), y + k[1], p.z + (u > .97 ? k[0] : 0)); }); P.add(g, c); } };
  const k = d.B / 10; wale(u => .75 * k + .25 + .3 * u * u, .26 * k + .06, .09, dark); wale(u => sheer(u) - d.bul * 1.12, .16, .08, gold); wale(u => sheer(u) + .03, .12, .1, dark); wale(u => sheer(u) - d.bul * .55, .06, .05, gold);
  if (type !== 'jacht') wale(u => 1.55 * k + .45 + .35 * u * u, .2 * k + .06, .09, dark);
  if (type === 'spiegel') wale(u => 2.75 + .35 * u * u, .16, .08, dark);
  // stem, rudder, beak with a red lion
  const stem = []; for (let j = 0; j <= 8; j++) stem.push(pt(1, lerp(-d.draft, sheer(1), j / 8)));
  for (let j = 0; j < 8; j++) P.rod(stem[j], stem[j + 1], .16 * k + .06, dark);
  const st = pt(0, 0); P.box(.12, d.draft + 1.1, .7 * k + .3, '#5e3b22', 0, -d.draft / 2 + .45, st.z - .35 * k - .1);
  const bx = Lh + .1, by = sheer(1) - d.bul * .9;
  if (type !== 'jacht') { const bl = d.L * .09; for (const s of [1, -1]) { P.rod(V3(s * .9 * k, by + .2, bx - 1.2 * k), V3(s * .12, by + .75 * k, bx + bl), .06, gold); P.rod(V3(s * .9 * k, by - .5 * k, bx - 1.2 * k), V3(s * .1, by + .15 * k, bx + bl), .07, col); } for (const s of [1, -1]) P.add(grid(4, 8, (i, j) => { const a = lerp(by + .2, by + .75 * k, i), b = lerp(by - 1.1 * k, by + .1 * k, Math.sqrt(i)); return V3(s * lerp(1.0 * k, .1, i) * (1 - j * .55), lerp(a, b, j), lerp(bx - 1.3 * k, bx + bl, i)); }), col);
    for (let i = 0; i < 4; i++) for (const s of [1, -1]) { const q = i / 4; P.rod(V3(s * lerp(1.0 * k, .1, q), lerp(by + .2, by + .75 * k, q), lerp(bx - 1.3 * k, bx + bl, q)), V3(s * lerp(1.0 * k, .1, q) * .45, lerp(by - 1.1 * k, by + .1 * k, Math.sqrt(q)), lerp(bx - 1.3 * k, bx + bl, q)), .05, gold); } P.rod(V3(0, by - 1.15 * k, bx - 1.1 * k), V3(0, by + .1 * k, bx + bl), .1 * k + .03, dark); lionFig(P, 0, by + .75 * k, bx + bl, k * 1.05); }
  else lionFig(P, 0, sheer(1) + .1, bx, .5);
  // stairs
  for (const r of H.ramps) { const n = Math.max(3, Math.round(Math.abs(r.y0 - r.y1) / .28)); for (let i = 0; i < n; i++) { const q = (i + .5) / n; P.box(H.RW * 1.7, .06, (r.z1 - r.z0) / n * .95, '#9a6a3d', r.x, lerp(r.y0, r.y1, q), lerp(r.z0, r.z1, q)); } for (const s of [-1, 1]) P.rod(V3(r.x + s * H.RW * .9, r.y0 - .05, r.z0), V3(r.x + s * H.RW * .9, r.y1 - .05, r.z1), .04, dark); }
  // railings at the edge of raised decks, door below
  d.zones.forEach((q, n) => { const nx = d.zones[n + 1]; if (!nx) return; const hi = q.y > nx.y ? q : nx, z = nx.z0 + (hi === q ? -.1 : .1), lo = Math.min(q.y, nx.y), rx = H.ramps.find(r => Math.abs(r.z0 - nx.z0) < .01 || Math.abs(r.z1 - nx.z0) < .01).x, w = Math.abs(rx) - H.RW - .1; P.box(w * 2, .07, .09, gold, 0, hi.y + .85, z); for (let x = -w; x <= w + .01; x += w / 4) P.cyl(.035, .05, .85, col, x, hi.y + .42, z); const s = hi === q ? 1 : -1; if (hi.y - lo > .9) { P.box(.8 * Math.min(1, k + .3), Math.min(1.55, hi.y - lo - .15), .06, '#4a2f1c', 0, lo + Math.min(1.55, hi.y - lo - .15) / 2, nx.z0 + s * .03); P.ball(.04, gold, .26, lo + .7, nx.z0 + s * .08); } });

  // ----- stern -----
  const S0 = sheer(0), ta = d.taff, y0 = type === 'jacht' ? .35 : .9 * k + .3, rake = y => pt(0, clamp(y, 0, S0)).z - Math.max(0, y - S0) * .14 - .03;
  const wAt = y => y <= S0 ? pt(0, y).x + .02 : (pt(0, S0).x + .02) * Math.pow(Math.max(0, 1 - Math.pow((y - S0) / ta, 2.4)), .5);
  const sg = grid(22, 10, (i, j) => { const y = lerp(S0 + ta, y0, Math.pow(j, .9)); return V3((1 - i * 2) * wAt(y), y, rake(y)); }, (i, j, v) => [(1 - v.x / wAt(lerp(y0, S0, .5)) + 0) * .5, clamp((v.y - y0) / (S0 + ta * .75 - y0), 0, 1)]);
  const stern = new THREE.Mesh(sg, new THREE.MeshLambertMaterial({ map: sternTex(foe ? 'sun' : look.stern, pc), side: THREE.DoubleSide, emissive: '#ffcf7a', emissiveIntensity: 0 })); stern.castShadow = true; body.add(stern);
  for (let j = 0; j < 14; j++) { const q = i => { const a = i / 14 * Math.PI, y = S0 + Math.sin(a) * ta; return V3(Math.cos(a) * wAt(Math.max(S0, y - .001)), y, rake(y)); }; P.rod(q(j), q(j + 1), .08 * k + .03, gold); }
  for (const s of [1, -1]) P.rod(V3(s * wAt(y0), y0, rake(y0)), V3(s * wAt(S0), S0, rake(S0)), .09 * k + .03, gold);
  P.add(grid(12, 8, (i, j) => { const y = lerp(y0 + .04, -d.draft, j); return V3((1 - i * 2) * pt(0, y).x, y, pt(0, Math.max(0, y)).z - .02); }), oak);
  const lamps = [], nl = type === 'spiegel' ? 3 : 1; const lampM = new THREE.MeshBasicMaterial({ color: '#ffdf9a' });
  for (let i = 0; i < nl; i++) { const x = (i - (nl - 1) / 2) * 2.1, y = S0 + ta * (x ? .82 : 1) + .1, z = rake(y) - .35; P.rod(V3(x, y - .3, z + .35), V3(x, y + .1, z), .04, dark).cyl(.2 * k + .08, .13 * k + .05, .07, gold, x, y + .1, z).at(new THREE.ConeGeometry(.22 * k + .08, .22, 6), gold, x, y + .72 * (.5 + k / 2), z); const m = new THREE.Mesh(new THREE.CylinderGeometry(.17 * k + .06, .12 * k + .05, .48 * (.5 + k / 2), 6), lampM); m.position.set(x, y + .4 * (.5 + k / 2), z); body.add(m); lamps.push(m); }

  // ----- gun ports, cannons -----
  const cannons = [], my = H.mainY;
  for (const z of d.gunZ) for (const s of [1, -1]) {
    const hx = half(z, my + .55), a = Math.atan2(half(z - .5, my + .5) - half(z + .5, my + .5), 1);
    P.box(.16, .62, .72, '#15100d', s * (hx + .02), my + .52, z, 0, s * a, 0).box(.08, .6, .74, '#b03a2a', s * (hx + .3), my + 1.08, z, 0, s * a, s * 1.1);
    const c = cannonMesh(type === 'jacht' ? .8 : 1), piv = new THREE.Group(); piv.position.set(s * (hx - .72), my, z); piv.rotation.y = s * Math.PI / 2; piv.add(c); body.add(piv); cannons.push({ side: s, x: piv.position.x, y: my, z, mesh: c, piv, load: 0, kick: 0 });
  }
  if (type === 'spiegel') for (let i = 0; i < 9; i++) { const z = -11 + i * 2.75; for (const s of [1, -1]) { const y = 1.75, hx = half(z, y); P.box(.14, .62, .74, '#15100d', s * (hx + .02), y, z).box(.07, .6, .76, '#b03a2a', s * (hx + .34), y + .52, z, 0, 0, s * 1.15).cyl(.13, .13, .7, '#33383a', s * (hx + .2), y, z, 0, 0, Math.PI / 2); } }

  // ----- deck gear -----
  const helmZ = type === 'jacht' ? -5.4 : type === 'snauw' ? -8.4 : -9.2, helmY = H.deckAt(helmZ), tiller = new THREE.Group(); tiller.position.set(0, helmY, helmZ);
  const tp = new Paint(); if (type === 'jacht') { tp.rod(V3(0, .75, -2.5), V3(0, .95, .7), .07, '#7a4a28', .05).ball(.09, gold, 0, .97, .75); } else { tp.rod(V3(0, 0, .55), V3(0, 1.45, .55), .06, '#7a4a28', .045).ball(.08, gold, 0, 1.47, .55); P.box(1.5, .08, .5, '#5a3a20', 0, helmY + .02, helmZ + .55); } const tm = tp.mesh(); tiller.add(tm); body.add(tiller);
  const capZ = type === 'jacht' ? 4.6 : type === 'snauw' ? 7.6 : 10.8, capY = H.deckAt(capZ), cap = new THREE.Group(); cap.position.set(0, capY, capZ); const cp = new Paint(); cp.cyl(.24, .34, .75, '#7a4a28', 0, .38, 0).cyl(.36, .36, .16, '#5a3a20', 0, .82, 0); for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; cp.rod(V3(0, .82, 0), V3(Math.cos(a) * 1.05, .82, Math.sin(a) * 1.05), .035, '#a3703f'); } cap.add(cp.mesh()); if (type === 'jacht') cap.scale.setScalar(.8); body.add(cap);
  const pumpZ = type === 'jacht' ? -.9 : type === 'snauw' ? -2.2 : -3, pumpX = type === 'jacht' ? -.95 : -1.3, pump = new THREE.Group(); pump.position.set(pumpX, my, pumpZ); P.cyl(.13, .15, 1.05, '#6d4426', pumpX, my + .52, pumpZ).cyl(.17, .17, .07, '#33383a', pumpX, my + 1.0, pumpZ).box(.09, .08, .3, '#6d4426', pumpX, my + .8, pumpZ - .22); const lever = new THREE.Group(); lever.position.y = 1.12; lever.add(new Paint().rod(V3(0, 0, -.2), V3(0, .12, .85), .035, '#a3703f').mesh()); pump.add(lever); body.add(pump);
  const bar = (x, z, s = 1) => P.cyl(.24 * s, .2 * s, .34 * s, '#94602f', x, my + .51 * s, z).cyl(.2 * s, .24 * s, .34 * s, '#94602f', x, my + .17 * s, z).cyl(.25 * s, .25 * s, .05, '#33383a', x, my + .35 * s, z);
  if (type !== 'jacht') { bar(1.15, pumpZ + .1); bar(1.3, pumpZ + .75, .85); P.box(1.5, .16, 1.9, '#6d4426', 0, my + .08, type === 'snauw' ? 2.6 : 3.4).box(1.3, .02, 1.7, '#3a2718', 0, my + .17, type === 'snauw' ? 2.6 : 3.4); } else bar(.9, -.9, .8);
  for (const s of [1, -1]) for (const z of d.gunZ) for (let i = 0; i < 3; i++) P.ball(.09, '#22272a', s * (half(z, my) - .22), my + .1, z + .62 + i * .17);
  if (type === 'jacht') for (const s of [1, -1]) { const g = new THREE.CylinderGeometry(1, 1, .1, 18, 1, false, 0, Math.PI * 1.1); P.at(g, '#8a5a33', s * (half(.6, .5) + .16), .55, .4, 0, 0, Math.PI / 2, [1.25, 1, 1.0]); P.box(.08, 1.5, .1, '#33383a', s * (half(.6, .6) + .22), .7, .6, .3); }

  // ----- rig -----
  const lines = [], ln = (a, b) => lines.push(a.x, a.y, a.z, b.x, b.y, b.z), sails = [], braces = [], flags = [], mastC = '#b98a52';
  const sid = foe ? 'foe' : look.sail, sm = e => { const m = new THREE.MeshLambertMaterial({ map: sailTex(sid, e), side: THREE.DoubleSide, emissive: '#fff', emissiveMap: sailTex(sid, e), emissiveIntensity: .27 }); return m; }, mE = sm(true), mP = sm(false);
  const mast = (z, hgt, r, rk = 0) => { const y = H.deckAt(z) - .5, top = V3(0, y + hgt, z - hgt * rk); P.rod(V3(0, y, z), top, r, mastC, r * .45); return { z, y, top, at: q => V3(0, y + hgt * q, z - hgt * rk * q) }; };
  const square = (m, q, wt, wb, h, e) => { const p = m.at(q), b = new THREE.Group(); b.position.copy(p); b.position.z += .28 * k + .1; const yp = new Paint(); yp.rod(V3(-wt / 2 - .4, 0, 0), V3(0, .05, 0), .05 * k + .03, mastC, .11 * k + .03).rod(V3(wt / 2 + .4, 0, 0), V3(0, .05, 0), .05 * k + .03, mastC, .11 * k + .03); b.add(yp.mesh());
    const g = grid(10, 10, (i, j) => { const x = (i * 2 - 1), w = lerp(wt, wb, j) / 2, arc = j * (1 - x * x) * .07; return V3(-x * w, -(j - arc) * h, (1 - Math.pow(Math.abs(x), 2.2)) * Math.sin(Math.min(1, j * 1.08) * Math.PI * .86 + .12)); }); const s = new THREE.Mesh(g, e ? mE : mP); s.position.z = .1; s.castShadow = true; b.add(s); body.add(b); sails.push({ m: s, b: h * .2, sq: true }); braces.push({ g: b, k: 1 }); return b; };
  const fore = (o, a, e2, t2, bl, e) => { // fore-and-aft: corners [throat, peak, clew, tack] relative to pivot o, in the y/z plane
    const b = new THREE.Group(); b.position.copy(o); const g = grid(9, 9, (i, j) => { const y0 = lerp(a[0][0], a[1][0], i), z0 = lerp(a[0][1], a[1][1], i), y1 = lerp(a[3][0], a[2][0], i), z1 = lerp(a[3][1], a[2][1], i); return V3(Math.sin(i * Math.PI * .9 + .1) * Math.sin(j * Math.PI * .8 + .25), lerp(y0, y1, j), lerp(z0, z1, j)); }); const s = new THREE.Mesh(g, e ? mE : mP); s.castShadow = true; b.add(s); body.add(b); sails.push({ m: s, b: bl, sq: false, top: a[0][0] }); braces.push({ g: b, k: e2, fa: true, jib: t2 }); return b; };
  const shroud = (m, q, dz) => { const top = m.at(q), y = z => sheer(z / d.L + .5) - .1; for (const s of [1, -1]) { const ft = [0, 1, 2, 3].map(i => { const z = m.z + dz + (i - 2.2) * .62 * (k + .3); return V3(s * (half(z, y(z)) + .12), y(z), z); }); ft.forEach(f => ln(f, top)); for (let i = 1; i < 9; i++) { const c = i / 11; ln(ft[0].clone().lerp(top, c), ft[3].clone().lerp(top, c)); } } };
  const flag = (id, x, y, z, w, h) => { const g = new THREE.PlaneGeometry(w, h, 14, 4); g.rotateY(Math.PI / 2); g.translate(0, 0, -w / 2); const m = new THREE.Mesh(g, flagMat(flagTex(id))); const piv = new THREE.Group(); piv.position.set(x, y, z); piv.add(m); body.add(piv); flags.push(piv); };
  const fid = foe ? 'burgundy' : look.flag, tops = (m, q, r) => { const p = m.at(q); P.cyl(r, r * .72, .22, '#7a4a28', p.x, p.y, p.z).cyl(r * 1.04, r * 1.04, .06, gold, p.x, p.y + .12, p.z); };
  let top;
  if (type === 'jacht') {
    const m = mast(.9, 13.2, .19); top = m.top; shroud(m, .82, -.6);
    const o = V3(0, m.at(.2).y, m.z - .15), H1 = 7.0; const gf = fore(o, [[H1, 0], [H1 + 2.9, -4.4], [.25, -5.9], [0, 0]], 1, 0, 1.0, true); gf.add(new Paint().rod(V3(0, 0, 0), V3(0, .25, -6.1), .08, mastC).rod(V3(0, H1, 0), V3(0, H1 + 3.0, -4.6), .07, mastC).mesh());
    const bs = V3(0, sheer(1) + 1.0, Lh + 3.4); P.rod(V3(0, sheer(1) - .1, Lh - 1.5), bs, .1, mastC, .06); const f = m.at(.80); fore(V3(0, 0, 0), [[f.y, f.z + .2], [f.y, f.z + .25], [sheer(.9) + .7, 2.2], [bs.y + .15, bs.z - .2]], .15, 1, .8, false); ln(f, bs); ln(m.at(.98), bs);
    flag(fid, 0, m.top.y + .1, m.top.z, 2.6, 1.3); flag(fid, 0, S0 + ta + 1.5, rake(S0) - .5, 2.4, 1.6); P.rod(V3(0, S0, rake(S0)), V3(0, S0 + ta + 2.4, rake(S0) - .6), .05, mastC);
  } else if (type === 'snauw') {
    const a = mast(6.3, 17.5, .25), b = mast(-2.6, 19.5, .28, .015); top = b.top; for (const [m, w] of [[a, .92], [b, 1]]) { tops(m, .56, .75); shroud(m, .56, -.5); square(m, .52, 8.8 * w, 9.4 * w, 6.4, m === b); square(m, .83, 6.2 * w, 8.6 * w, 5.0, m === a); ln(m.at(.86), m.at(1)); }
    const o = V3(0, b.at(.16).y, b.z - .3); const gf = fore(o, [[5.2, -.1], [7.2, -4.4], [1.3, -5.6], [.8, -.1]], 1, 0, .9, false); gf.add(new Paint().rod(V3(0, 5.2, 0), V3(0, 7.3, -4.6), .07, mastC).mesh());
    const bs = V3(0, sheer(1) + 2.2, Lh + 6); P.rod(V3(0, sheer(1) - .4, Lh - 2.2), bs, .16, mastC, .07); fore(V3(0, 0, 0), [[a.at(.72).y, a.at(.72).z + .3], [a.at(.72).y, a.at(.72).z + .35], [sheer(.93) + 1.2, Lh - 2.6], [bs.y - .2, bs.z - .8]], .12, 1, 1, false); ln(a.at(.72), bs); ln(a.top, bs); ln(b.at(.75), a.at(.4)); ln(b.top, a.at(.9));
    flag(fid, 0, b.top.y + .2, b.top.z, 3.6, 1.6); flag(fid, 0, S0 + ta + 2.2, rake(S0) - .7, 3.4, 2.2); P.rod(V3(0, S0, rake(S0)), V3(0, S0 + ta + 3.4, rake(S0) - .8), .06, mastC);
  } else {
    const a = mast(11, 24, .36), b = mast(-.6, 27.5, .42, .01), c = mast(-11.3, 17.5, .27, .03); top = b.top;
    for (const [m, w] of [[a, .9], [b, 1]]) { tops(m, .50, 1.15); tops(m, .79, .6); shroud(m, .50, -.7); square(m, .46, 13 * w, 13.6 * w, 8.2, m === b); square(m, .765, 9.4 * w, 12.4 * w, 7.4, m === a); square(m, .95, 5.6 * w, 8.4 * w, 4.0, false); }
    tops(c, .56, .7); shroud(c, .56, -.3); square(c, .88, 5.2, 6.6, 4.4, false); const o = V3(0, c.at(.1).y, c.z - .3), gf = fore(o, [[4.0, 3.4], [10.5, -4.6], [1.3, -5.4], [2.6, 1.6]], 1, 0, 1.1, false); gf.add(new Paint().rod(V3(0, 2.6, 4.9), V3(0, 11.2, -5.5), .1, mastC).mesh());
    const bs = V3(0, sheer(1) + 4.6, Lh + 9.5); P.rod(V3(0, sheer(1) - .8, Lh - 2.5), bs, .27, mastC, .1); square({ at: () => V3(0, sheer(1) + 2.3, Lh + 5.2) }, 0, 7, 7.4, 3.6, false); ln(a.at(.52), bs); ln(a.at(.8), bs); ln(b.at(.52), V3(0, a.at(.12).y, a.z)); ln(b.at(.8), a.at(.52)); ln(c.at(.6), b.at(.15)); ln(b.top, a.at(.9));
    flag(fid, 0, b.top.y + .2, b.top.z, 5.2, 2.0); flag(fid, 0, a.top.y + .2, a.top.z, 3.4, 1.4); flag(fid, 0, S0 + ta + 3.2, rake(S0) - 1, 5, 3.3); P.rod(V3(0, S0, rake(S0)), V3(0, S0 + ta + 5, rake(S0) - 1.2), .09, mastC);
  }
  const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(lines, 3)); body.add(new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: '#2b2119', transparent: true, opacity: .75 })));
  body.add(P.mesh());

  // ----- leaks: spots on the inside of the bulwark -----
  const holes = []; const hm = new THREE.MeshBasicMaterial({ map: holeTex(), transparent: true, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  const gap = d.gunZ.length > 1 ? (d.gunZ[1] - d.gunZ[0]) / 2 : 1; for (let i = 0; i < d.holes; i++) { const s = i % 2 ? 1 : -1, z = d.gunZ[(i >> 1) % d.guns] + (i >> 1 >= d.guns ? -gap : gap) * .98, y = my + .42, x = s * (half(z, y) - .07); const m = new THREE.Mesh(new THREE.PlaneGeometry(.95, .8), hm); m.position.set(x, y, z); m.rotation.y = s * Math.PI / 2; m.visible = false; body.add(m); holes.push({ x: x - s * .55, y: my, z, side: s, mesh: m, open: false }); }

  const wl = []; for (let i = 0; i <= 28; i++) { const u = un(i / 28), p = pt(u, .45); wl.push([p.x, p.z]); }
  // ----- crew -----
  const crew = [], coats = foe ? ['#3b3330', '#4a2a26', '#2c3a3a', '#544430'] : ['#27527f', '#8e2b20', '#2f5d46', '#b07a2c'];
  for (let i = 0; i < d.crew; i++) { const m = person(coats[i % 4], i % 2 ? 'cap' : 'wide'), z = lerp(H.main.z0 + 1.4, Math.min(H.main.z1, Lh) - (type === 'jacht' ? 5.6 : 6), d.crew > 1 ? i / (d.crew - 1) : .35), x = (i % 2 ? -1 : 1) * half(z, my) * .5; m.position.set(x, my, z); m.rotation.y = i * 1.9; body.add(m); crew.push({ m, a: i * 1.9, p: i }); }
  if (foe) { const m = person('#5a1f1c', 'wide', '#222'); m.position.set(0, helmY, helmZ - .2); body.add(m); crew.push({ m, a: 0, p: 5 }); }

  return { group, body, H, type, wl, d, sails, braces, flags, cannons, holes, crew, tiller, tm, cap, lever, lamps, stern, mats: [mE, mP], top,
    helm: { x: 0, y: helmY, z: helmZ }, capst: { x: 0, y: capY, z: capZ + (type === 'jacht' ? -1.1 : -1.4) }, pump: { x: pumpX + .1, y: my, z: pumpZ + 1.05 },
    ladder: [1, -1].map(s => ({ x: s * (half(H.main.z0 + .9, my) - .55), y: my, z: H.main.z0 + (type === 'jacht' ? 3.6 : 1.1), side: s })) };
}

function lionFig(P, x, y, z, s) { // crouching red lion, the usual Dutch figurehead
  const r = '#b3281e', g = '#e9b13c'; P.ball(.42 * s, r, x, y - .1 * s, z - .55 * s, .5, 0, 0, [.75, .8, 1.5]).ball(.44 * s, g, x, y + .42 * s, z, 0, 0, 0, [1, 1.05, .85]).ball(.29 * s, r, x, y + .46 * s, z + .25 * s).ball(.16 * s, r, x, y + .38 * s, z + .5 * s, 0, 0, 0, [1, .8, 1.1]).ball(.05 * s, '#1a1210', x, y + .45 * s, z + .66 * s);
  for (const k of [1, -1]) P.rod(V3(x + k * .2 * s, y, z - .1 * s), V3(x + k * .22 * s, y - .25 * s, z + .5 * s), .1 * s, r).ball(.12 * s, g, x + k * .22 * s, y - .26 * s, z + .54 * s).ball(.09 * s, r, x + k * .27 * s, y + .8 * s, z).ball(.045 * s, '#1a1210', x + k * .12 * s, y + .56 * s, z + .48 * s);
  P.at(new THREE.CylinderGeometry(.24 * s, .2 * s, .2 * s, 8, 1, true), g, x, y + .93 * s, z + .05 * s);
}
