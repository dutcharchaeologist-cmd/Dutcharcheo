// Rooms you can walk into, such as the museum and the inn. A room stands far outside the map; while you are inside,
// everything outside is hidden and waits (see goIn in main.js). All places are in metres from the middle of the room: x = right, y = up from the floor,
// z = towards the door. The floor lies at oy in the world, so that the damp and moss of walls near the sea stay away.
import * as THREE from '../vendor/three.module.min.js';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';
import { mat } from './models.js';
import { env } from './sea.js';

const lerp = (a, b, t) => a + (b - a) * t, hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const own = {}; // materials that only rooms use
/** Black and white marble, laid diagonally or straight, or red and yellow clay tiles. */
function tiles(kind) {
  if (own[kind]) return own[kind]; const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'), P = { marble: ['#e9e4d8', '#26282b'], clay: ['#8a4a33', '#a17b50'] }[kind];
  for (let i = 0; i < 4; i++) { const x = (i % 2) * 256, y = (i >> 1) * 256, d = (i % 2) ^ (i >> 1); g.fillStyle = P[d]; g.fillRect(x, y, 256, 256); g.save(); g.beginPath(); g.rect(x, y, 256, 256); g.clip(); for (let n = 0; n < (kind === 'marble' ? 15 : 60); n++) { g.strokeStyle = kind === 'marble' ? d ? `rgba(210,215,220,${.05 + hash(n, i) * .16})` : `rgba(90,90,100,${.04 + hash(n, i) * .12})` : `rgba(60,25,10,${.03 + hash(n, i) * .06})`; g.lineWidth = .6 + hash(n, i + 9) * (kind === 'marble' ? 2.4 : 9); g.beginPath(); let a = x + hash(n, 1 + i) * 256, b = y + hash(n, 2 + i) * 256; g.moveTo(a, b); for (let q = 0; q < 6; q++) { a += (hash(n * 7 + q, i) - .35) * 90; b += (hash(n * 5 + q, i + 3) - .5) * 80; g.lineTo(a, b); } g.stroke(); } g.restore(); g.strokeStyle = 'rgba(40,34,28,.55)'; g.lineWidth = 3; g.strokeRect(x, y, 256, 256); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return own[kind] = new THREE.MeshStandardMaterial({ map: t, roughness: kind === 'marble' ? .24 : .62, metalness: 0, vertexColors: true });
}
/** Small panes in lead: bright by day, dark blue at night. */
function pane() {
  if (own.pane) return own.pane; const c = document.createElement('canvas'); c.width = 128; c.height = 192; const g = c.getContext('2d'), k = g.createLinearGradient(0, 0, 0, 192); k.addColorStop(0, '#f3f8fb'); k.addColorStop(.6, '#dfe9ea'); k.addColorStop(1, '#b9c6bd'); g.fillStyle = k; g.fillRect(0, 0, 128, 192);
  for (let y = 0; y < 6; y++) for (let x = 0; x < 4; x++) { g.fillStyle = `rgba(${hash(x, y) > .5 ? '255,255,240' : '120,150,140'},${hash(y, x) * .22})`; g.fillRect(x * 32, y * 32, 32, 32); } g.strokeStyle = '#2b2a28'; g.lineWidth = 3; for (let x = 0; x <= 4; x++) { g.beginPath(); g.moveTo(x * 32, 0); g.lineTo(x * 32, 192); g.stroke(); } for (let y = 0; y <= 6; y++) { g.beginPath(); g.moveTo(0, y * 32); g.lineTo(128, y * 32); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return own.pane = new THREE.MeshStandardMaterial({ color: '#0c0f12', emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 1, roughness: .15, side: THREE.DoubleSide });
}

// Seen by nobody, but the sun does not get past it: without it thin lines of light leak along the panelling.
const BLOCK = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, shadowSide: THREE.DoubleSide }); BLOCK.vertexColors = true;
let count = 0;
export class Room {
  /** o: id = also the key of its name in the texts; w, d, h = size; door = x of the door in the south wall; windows = [{ side: 'N'|'E'|'S'|'W', at, y, w, h }];
   *  floor: 'marble' | 'clay' | a material of models.js; wall, panel, beam: materials; dado = height of the panelling (0 = none); beams = metres between the beams (0 = none);
   *  sun = direction the daylight comes from; bright = strength of the soft light; lamp = [x, y, z] of the lamp; start = [x, z] where you come in */
  constructor(g, o) {
    Object.assign(this, { g, w: 9, d: 7, h: 3.3, door: 0, windows: [], floor: 'marble', wall: 'plaster', panel: 'timber', beam: 'dark', dado: 1.05, beams: 1.5, sun: [.62, .62, -.8], bright: 1, warm: '#ffc27a' }, o);
    this.ox = -7000 - 260 * count++; this.oz = 0; this.oy = 60; this.group = new THREE.Group(); this.group.position.set(this.ox, this.oy, this.oz); this.group.visible = false; this.parts = new Map(); this.solids = []; this.boxes = []; this.spots = []; this.people = []; this.span = Math.max(this.w, this.d) * .75 + 2; this.lamp ||= [0, this.h - .7, 0]; this.start ||= [this.door, this.d / 2 - 1.1]; this.yaw ??= Math.PI;
    this.shell(); this.spot(this.door, this.d / 2 - .4, 1.25, 'aOut', () => g.goOut());
  }
  /** A place in the world for a place in the room. */
  at(x, z) { return [this.ox + x, this.oz + z]; }
  /** Adds a block of a material (see models.js) to the room: w, h, d = size, x, y, z = its middle. Pieces of one material become one mesh in done(). */
  piece(m, w, h, d, x, y, z, ry = 0, shade = 1, rx = 0, rz = 0) {
    const b = new THREE.BoxGeometry(w, h, d), n = b.attributes.position.count, u = b.attributes.uv, N = b.attributes.normal, c = new Float32Array(n * 3).fill(shade); for (let i = 0; i < n; i++) { const a = Math.abs(N.getX(i)) > .5 ? [d, h] : Math.abs(N.getY(i)) > .5 ? [w, d] : [w, h], long = typeof m === 'string' && m !== 'deck' && a[1] > a[0] * 2 && /timber|dark|oak|trim|wood|door|spar/.test(m); u.setXY(i, long ? u.getY(i) * a[1] / 2 : u.getX(i) * a[0] / 2, long ? u.getX(i) * a[0] / 2 : u.getY(i) * a[1] / 2); }
    b.setAttribute('color', new THREE.BufferAttribute(c, 3)); return this.geo(m, b, x, y, z, rx, ry, rz);
  }
  /** Any geometry, with the material m. It needs no colours of its own. */
  geo(m, geo, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) { const q = geo.index ? geo.toNonIndexed() : geo; if (!q.attributes.color) q.setAttribute('color', new THREE.BufferAttribute(new Float32Array(q.attributes.position.count * 3).fill(1), 3)); for (const k in q.attributes) if (!['position', 'normal', 'uv', 'color'].includes(k)) q.deleteAttribute(k); q.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), new THREE.Vector3(1, 1, 1))); this.parts.has(m) || this.parts.set(m, []); this.parts.get(m).push(q); return this; }
  /** A thing that stands in the room. r > 0: you cannot walk through it. */
  add(o, x, y, z, ry = 0, r = 0) { o.position.set(x, y, z); o.rotation.y = ry; this.group.add(o); if (r) this.solids.push({ x: this.ox + x, z: this.oz + z, r }); return o; }
  /** A square obstacle, for tables and cabinets. */
  block(x, z, w, d) { this.boxes.push({ x: this.ox + x, z: this.oz + z, w: w / 2 + .34, d: d / 2 + .34 }); return this; }
  /** A place where you can do something. k = text key, f = what happens, o = { a: words in the text, hold, tick, snd, on: () => is it there now? } */
  spot(x, z, r, k, f, o = {}) { const s = { x: this.ox + x, z: this.oz + z, r, k, f, ...o }; this.spots.push(s); return s; }
  shell() {
    const { w, d, h } = this, T = .34, walls = { N: [w, 0, -d / 2 - T / 2, 0], S: [w, 0, d / 2 + T / 2, 0], W: [d, -w / 2 - T / 2, 0, Math.PI / 2], E: [d, w / 2 + T / 2, 0, Math.PI / 2] }; this.panes = [];
    for (const side in walls) {
      const [len, cx, cz, ry] = walls[side], L = len + T * 2, put = (m, pw, ph, pd, a, y, out = 0, shade = 1) => { const c = Math.cos(ry), s = Math.sin(ry); this.piece(m, pw, ph, pd, cx + c * a + s * out, y, cz - s * a + c * out, ry, shade); }, holes = this.windows.filter(q => q.side === side).map(q => ({ a: side === 'E' || side === 'W' ? -q.at : q.at, y: q.y ?? 1.05, w: q.w ?? 1.1, h: q.h ?? 1.6 })); if (side === 'S') holes.push({ a: this.door, y: 0, w: 1.12, h: 2.12, door: true });
      holes.sort((p, q) => p.a - q.a); let a = -L / 2; const inn = side === 'N' || side === 'W' ? 1 : -1, wall = (from, to, y0, y1) => { if (to - from > .01 && y1 - y0 > .01) { put(this.wall, to - from + .02, y1 - y0 + .02, T, (from + to) / 2, (y0 + y1) / 2); put(BLOCK, to - from + .03, y1 - y0 + .06, T * .6, (from + to) / 2, (y0 + y1) / 2, -inn * .04); } }, dado = (from, to) => { if (!this.dado || to - from < .05) return; const n = Math.max(1, Math.round((to - from) / .62)), k = (to - from) / n; put(this.panel, to - from, this.dado, .04, (from + to) / 2, this.dado / 2, inn * (T / 2 + .02), .92); put(this.panel, to - from, .07, .09, (from + to) / 2, this.dado + .03, inn * (T / 2 + .045), 1.1); put(this.panel, to - from, .13, .07, (from + to) / 2, .065, inn * (T / 2 + .035), .8); for (let i = 0; i < n; i++) put(this.panel, k - .16, this.dado - .42, .03, from + (i + .5) * k, this.dado / 2 + .04, inn * (T / 2 + .05), 1.06); };
      for (const q of holes) {
        const l = q.a - q.w / 2, r = q.a + q.w / 2; wall(a, l, 0, h); dado(Math.max(a, -len / 2), l); wall(l, r, 0, q.y); wall(l, r, q.y + q.h, h); if (!q.door && q.y >= this.dado - .01) dado(l, r); a = r;
        if (q.door) { put('door', q.w - .06, q.h - .03, .07, q.a, q.h / 2, .02); for (const y of [.45, 1.65]) put('iron', q.w * .7, .05, .02, q.a - q.w * .1, y, inn * .06); for (const e of [-1, 1]) put(this.panel, .12, q.h + .1, T + .05, q.a + e * (q.w / 2 + .05), (q.h + .1) / 2); put(this.panel, q.w + .3, .14, T + .07, q.a, q.h + .07); continue; }
        for (const e of [-1, 1]) put('trim', .07, q.h, T * .55, q.a + e * (q.w / 2 - .035), q.y + q.h / 2, -inn * .05); for (const y of [q.y + .035, q.y + q.h - .035, q.y + q.h * .62]) put('trim', q.w, .07, T * .5, q.a, y, -inn * .05); put('trim', .06, q.h, T * .45, q.a, q.y + q.h / 2, -inn * .05); put('trim', q.w + .16, .05, T * .7, q.a, q.y - .02, inn * T * .3);
        const g = new THREE.PlaneGeometry(q.w, q.h), m = new THREE.Mesh(g, pane()), c = Math.cos(ry), s = Math.sin(ry), out = -inn * .10; m.position.set(cx + c * q.a + s * out, q.y + q.h / 2, cz - s * q.a + c * out); m.rotation.y = ry + (inn > 0 ? 0 : Math.PI); m.castShadow = false; this.group.add(m); this.panes.push(m);
      }
      wall(a, L / 2, 0, h); dado(a, len / 2);
    }
    const F = new THREE.PlaneGeometry(w + T, d + T).rotateX(-Math.PI / 2), u = F.attributes.uv, k = this.floor === 'marble' ? 1.1 : this.floor === 'clay' ? .5 : 2; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * w / k, u.getY(i) * d / k); F.setAttribute('color', new THREE.BufferAttribute(new Float32Array(u.count * 3).fill(1), 3)); const f = this.ground0 = new THREE.Mesh(F, ['marble', 'clay'].includes(this.floor) ? tiles(this.floor) : mat(this.floor)); f.receiveShadow = true; this.group.add(f);
    this.piece('deck', w + T * 2, .08, d + T * 2, 0, h + .12, 0, 0, .62); this.piece(BLOCK, w + 1.4, .1, d + 1.4, 0, h + .24, 0); if (this.beams) { const n = Math.max(1, Math.round(w / this.beams)); for (let i = 0; i <= n; i++) this.piece(this.beam, .17, .20, d + T, lerp(-w / 2, w / 2, i / n), h - .02, 0); }
  }
  /** Turns all pieces into meshes. Call it once, when the room is furnished. */
  done() { for (const [m, l] of this.parts) { const g = mergeGeometries(l), o = new THREE.Mesh(g, tilesOr(m)); o.castShadow = o.receiveShadow = true; this.group.add(o); } this.parts.clear(); this.group.traverse(o => { if (o.isMesh) o.frustumCulled = o.isSkinnedMesh ? false : o.frustumCulled; }); return this; }
  // ----- used by main.js -----
  ground() { return this.oy; }
  /** Where you end up when you want to stand at (x, z): not in a wall or a table. */
  fit(x, z) {
    const m = .36; x = Math.min(this.ox + this.w / 2 - m, Math.max(this.ox - this.w / 2 + m, x)); z = Math.min(this.oz + this.d / 2 - m, Math.max(this.oz - this.d / 2 + m, z));
    for (const b of this.boxes) { const a = x - b.x, c = z - b.z, p = b.w - Math.abs(a), q = b.d - Math.abs(c); if (p > 0 && q > 0) { if (p < q) x += Math.sign(a || 1) * p; else z += Math.sign(c || 1) * q; } }
    for (const s of this.solids) { const a = x - s.x, c = z - s.z, d = Math.hypot(a, c), r = s.r + .32; if (d < r && d > .001) { x = s.x + a / d * r; z = s.z + c / d * r; } } return [x, z];
  }
  /** The nearest thing to do, preferably the one you look at. */
  act(P, yaw) { let b = null, m = 9; for (const s of this.spots) { if (s.on && !s.on()) continue; const dx = s.x - P.x, dz = s.z - P.z, d = Math.hypot(dx, dz); if (d > s.r) continue; const q = d - (Math.sin(yaw) * dx + Math.cos(yaw) * dz) / Math.max(d, .2) * .8; if (q < m) { m = q; b = s; } } return b && { k: b.k, a: typeof b.a === 'function' ? b.a() : b.a, hold: b.hold, tick: b.tick, snd: b.snd, f: b.f }; }
  /** Daylight through the windows, a lamp when it gets dark. Called after the sea has set the light for outside. */
  light(scene, sea, lamp) {
    const n = Math.max(env.night, env.storm * .6), day = 1 - n, L = Math.hypot(...this.sun); sea.sun.position.set(this.ox + this.sun[0] / L * 40, this.oy + this.sun[1] / L * 40, this.oz + this.sun[2] / L * 40); sea.sun.target.position.set(this.ox, this.oy, this.oz); sea.sun.color.set('#fff0d6'); sea.sun.intensity = 9 * day * day + .12;
    scene.environmentIntensity = (.62 * day + .10) * this.bright; sea.hemi.color.set('#e8e2d4'); sea.hemi.groundColor.set('#8a6f52'); sea.hemi.intensity = (.62 * day + .22) * this.bright + env.flash; scene.fog.density = 0; const p = own.pane; if (p) { p.emissiveIntensity = .10 + day * 1.05 + env.flash * 2; p.emissive.set(n > .5 ? '#6f8fc0' : '#ffffff'); }
    lamp.color.set(this.warm); lamp.position.set(this.ox + this.lamp[0], this.oy + this.lamp[1], this.oz + this.lamp[2]); lamp.intensity = (7 + n * 26) * (this.g.quality ? 1 : .55);
  }
  update(dt) { this.tick?.(dt); }
}
const tilesOr = m => m.isMaterial ? m : m === 'marble' || m === 'clay' ? tiles(m) : mat(m);
