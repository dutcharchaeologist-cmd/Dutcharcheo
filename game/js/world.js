// Islands: terrain, buildings, plants, people. terrainH() is used for looks, walking and running aground.
import * as THREE from '../vendor/three.module.min.js';
import { ISLANDS } from './data.js';
import { Paint, PAINT } from './ships.js';
import { model, mat, instances, groundTex, setNight, swayU } from './models.js';
import { makeGrass } from './grass.js';
import { Human, makeHarbour } from './people.js';
import { signTex } from './art.js';
import { env, nature, oceanFn } from './sea.js';
import { cloudU, cloudShade } from './clouds.js';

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
const TOWN = (() => { const [x, z] = jettyPoint(-22); return { x, z }; })(); tx.flats.push({ x: TOWN.x, z: TOWN.z, r: 27, y: 2.0 });
for (const i of ISLANDS) if (i.farm || i.light) i.flats.push({ x: i.x, z: i.z, r: 11, y: i.id === 'schokland' || i.id === 'marken' ? 4.4 : 3.6 });

export const solids = []; // {x,z,r} obstacles on land
export const NPCS = [];

function street(x, z, q) { const a = (x - JETTY.x) * JETTY.dx + (z - JETTY.z) * JETTY.dz, b = -(x - JETTY.x) * JETTY.dz + (z - JETTY.z) * JETTY.dx, w = a > -30 && a < 1 ? 3.4 : a > -46 && a <= -30 ? 2.6 : 0, d = Math.min(w ? Math.abs(b) - w : 9, Math.abs(a + 13) < 2.2 ? Math.abs(b) - 16 : 9); return d < 0 ? -1 : d < 2 ? lerp(-1, Math.min(q, .4), d / 2) : q; }
// how green is it here? [height, 0..1]
function cover(x, z) { const { i } = nearestIsle(x, z), y = isleH(i, x, z); if (y < 1.7) return [y, 0]; const q = ss(2.0, 3.0, y + (noise(x * .13, z * .13) - .5) * 2.0), a = i.port ? street(x, z, q) : q; if (a > .3) for (const s of solids) if (Math.hypot(s.x - x, s.z - z) < s.r - .2) return [y, 0]; return [y, a]; }
const T3 = (a, b, c) => new THREE.Vector3(a, b, c), UP = T3(0, 1, 0);
const at4 = (x, y, z, ry = 0, s = 1) => new THREE.Matrix4().compose(T3(x, y, z), new THREE.Quaternion().setFromAxisAngle(UP, ry), T3(s, s, s));
const HOUSE = { house1: [5.8, 9], house2: [5.4, 8.5], house3: [6.2, 8], house4: [4.8, 7.6], house5: [4.8, 7.2], church: [7.6, 14] };

export function makeWorld(scene, quality) {
  const col = new THREE.Color(), k = Object.fromEntries(Object.entries({ wet: '#8f7a56', sand: '#e3cc9c', dune: '#dcc794', grass: '#a3a566', green: '#8fa062', bed: '#5d6a52' }).map(([a, b]) => [a, new THREE.Color(b)]));
  const groups = {}, tufts = [], shells = [], mills = [], sheep = [], piles = []; let beam = null; const [tSand, tGrass, tSandN, tCob, tCobN] = groundTex();
  const ground = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, metalness: 0 });
  ground.onBeforeCompile = sh => { Object.assign(sh.uniforms, { tS: { value: tSand }, tG: { value: tGrass }, tN: { value: tSandN }, tC: { value: tCob }, tCN: { value: tCobN }, uO: { value: nature.ocean }, uT: windU, uSunK: sunU }); sh.vertexShader = 'attribute float gr; varying float vGr; varying vec3 vW;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvGr=gr; vW=(modelMatrix*vec4(transformed,1.)).xyz;'); Object.assign(sh.uniforms, cloudU); sh.fragmentShader = oceanFn + cloudShade + 'uniform float uT,uSunK; uniform sampler2D tS,tG,tN,tC,tCN; varying float vGr; varying vec3 vW;\n' + sh.fragmentShader.replace('#include <map_fragment>', 'vec3 a=texture2D(tS,vW.xz*.23).rgb*texture2D(tS,vW.zx*.031+.3).rgb*1.12, b=texture2D(tG,vW.xz*.42).rgb*(.62+texture2D(tG,vW.zx*.031).g*.62); b=mix(b,vec3(dot(b,vec3(.33))),.45)*vec3(1.04,1.,.9); float q=smoothstep(.25,.75,vGr+(b.g-.72)*.5); float pv=smoothstep(.25,.75,-vGr+(a.g-.8)*.6); q*=1.-pv; diffuseColor.rgb=mix(diffuseColor.rgb*mix(a,b,q),texture2D(tC,vW.xz*.66).rgb*vec3(.66,.60,.52)*(.7+texture2D(tG,vW.zx*.03).g*.45),pv); if(vW.y<.35){ float dw=clamp(.2-vW.y,0.,6.); vec3 o1=oc(vW.xz/11.+.2,uT/6.4), o2=oc(vW.zx/7.3,uT/5.1+.4); float ca=pow(clamp(1.-abs(o1.x+o2.y)*.85,0.,1.),7.); diffuseColor.rgb*=mix(.62,1.,exp(-dw*2.))+min(ca,.55)*1.5*uSunK*smoothstep(0.,.5,dw)*exp(-dw*.45); }').replace('#include <normal_fragment_maps>', 'vec2 rp=(texture2D(tN,vW.xz*.23).xy-.5)*.5*(1.-q)*(1.-pv)+(b.rg-.55)*.25*q+(texture2D(tCN,vW.xz*.66).xy-.5)*vec2(1.,-1.)*1.1*pv; normal=normalize(normal+(viewMatrix*vec4(rp.x,0.,rp.y,0.)).xyz);').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directDiffuse*=cshade(vW.xz);'); };
  for (const i of ISLANDS) {
    const G = groups[i.id] = new THREE.Group(); G.userData = { x: i.x, z: i.z }; scene.add(G);
    const N = i.port ? (quality ? 200 : 130) : quality ? 120 : 76, ex = 1.42, g = new THREE.PlaneGeometry(2, 2, N, N); g.rotateX(-Math.PI / 2); const p = g.attributes.position, cols = [], gr = [];
    for (let j = 0; j < p.count; j++) { const [x, z] = toWorld(i, p.getX(j) * i.rx * ex, p.getZ(j) * i.rz * ex), y = isleH(i, x, z), n = noise(x * .35, z * .35); p.setXYZ(j, x, Math.max(y, -6), z); const q = ss(2.0, 3.0, y + (noise(x * .13, z * .13) - .5) * 2.0);
      col.copy(k.bed).lerp(k.wet, ss(-2.5, -.2, y)).lerp(k.sand, ss(.15, .75, y)).lerp(k.dune, ss(1.4, 2.2, y)).lerp(i.farm || i.port ? k.green : k.grass, q * (.85 + n * .15)).multiplyScalar(.95 + n * .12); cols.push(col.r, col.g, col.b); gr.push(i.port ? street(x, z, q) : q); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); g.setAttribute('gr', new THREE.Float32BufferAttribute(gr, 1)); g.computeVertexNormals(); const m = new THREE.Mesh(g, ground); m.layers.enable(2); m.receiveShadow = true; scene.add(m);
    const r = rng(i.seed), n = clamp(i.rx * i.rz / (quality ? 5 : 14), 90, quality ? 1300 : 420) | 0;
    for (let j = 0; j < n; j++) { const a = r() * 6.283, q = Math.sqrt(r()) * .93, [x, z] = toWorld(i, Math.cos(a) * q * i.rx, Math.sin(a) * q * i.rz), y = isleH(i, x, z); if (y > 1.9 && !i.flats.some(f => Math.hypot(x - f.x, z - f.z) < f.r - 1)) tufts.push([x, y, z, .6 + r() * .9, r() * 6]); else if (y > .3 && y < 1.6 && r() < .35) shells.push([x, y, z, .5 + r(), r() * 6]); }
    if (!i.port) for (let q = 0; q < 8; q++) { const a = i.seed + q * .11, [x, z] = toWorld(i, Math.cos(a) * i.rx * (1 + q * .024), Math.sin(a) * i.rz * (1 + q * .024)); piles.push(at4(x, isleH(i, x, z) + 1.2 - q * .06, z, q * 2)); }
  }
  const at = (i, u, v) => { const [x, z] = toWorld(i, u, v); return [x, isleH(i, x, z), z]; };
  const put = (id, n, x, y, z, ry = 0, s = 1, swap, r) => { const m = model(n, swap); m.position.set(x, y, z); m.rotation.y = ry; m.scale.setScalar(s); groups[id].add(m); const h = HOUSE[n]; if (h) { const [w, d] = h; for (const q of [-1, 0, 1]) solids.push({ x: x + Math.sin(ry) * q * (d - w) / 2, z: z + Math.cos(ry) * q * (d - w) / 2, r: w / 2 + .55 }); if (n === 'church') solids.push({ x: x + Math.sin(ry) * 8.7, z: z + Math.cos(ry) * 8.7, r: 2.9 }); } else if (r) solids.push({ x, z, r }); return m; };
  const mill = (id, x, y, z, ry, s) => { put(id, 'mill', x, y, z, ry, s, null, 4.3 * s); const r = model('millsails'); r.position.set(x + Math.sin(ry) * 3.55 * s, y + 11.75 * s, z + Math.cos(ry) * 3.55 * s); r.rotation.set(0, ry, 0, 'YXZ'); r.scale.setScalar(s); groups[id].add(r); mills.push(r); };
  const paints = { green: '#2f5d46', blue: '#27527f', red: '#8e2b20', ink: '#23302f' }, dr = c => ({ door: mat('door', paints[c]) });

  // ----- Texel: harbour town -----
  { const J = JETTY, side = (a, b) => { const [x, z] = jettyPoint(a, b); return [x, isleH(tx, x, z), z]; }, face = Math.atan2(J.dx, J.dz), L = 5.5, secs = [];
    for (let a = -1.5; a < J.len - 1; a += L) { const [x, z] = jettyPoint(a); secs.push(at4(x, J.y, z, face).scale(T3(1, 1, L / 5.2))); for (const q of [1, -1]) { const [px, pz] = jettyPoint(a + 2.6, q * 2.15); if (a > 0) piles.push(at4(px, J.y, pz, a)); } }
    for (const b of [-3.4, 3.4]) { const [x, z] = jettyPoint(J.len - 5.1, b); secs.push(at4(x, J.y - .012, z, face).scale(T3(.78, 1, 1))); } for (const b of [5.1, 1.75, -1.75, -5.1]) for (const a of [J.len, J.len - 5]) if (Math.abs(b) > 2 || a === J.len) { const [x, z] = jettyPoint(a, b); piles.push(at4(x, J.y + .12, z, a + b)); } groups.texel.add(instances('jetty', secs));
    const H = [['house1', -15, 9.6, 1, 'green'], ['house2', -15, -9.8, 1, 'blue'], ['house3', -25.5, 14.5, 1, 'red'], ['house4', -26, -15, 1.08, 'green'], ['house2', -34, 6.2, 1, 'red'], ['house1', -36.5, -4.6, .95, 'blue']];
    H.forEach(([n, a, b, s, c]) => { const [x, y, z] = side(a, b); put('texel', n, x, Math.min(y, 2.1), z, face + (b > 12 ? .22 : b < -12 ? -.22 : 0), s, dr(c)); }); { const [x, y, z] = side(-52, 6); put('texel', 'church', x, y - .4, z, face - .35, 1); }
    { const [x, y, z] = side(-46, 29); mill('texel', x, y - .2, z, face + .1, 1.05); } { const [x, y, z] = side(-30, -34); mill('texel', x, y - .2, z, face - .1, .9); }
    { const [x, y, z] = side(-5.5, -18); put('texel', 'slip', x, y - .1, z, face, 1); for (const q of [-3, 0, 3]) { const w = side(-5.5 + q, -18); solids.push({ x: w[0], z: w[2], r: 3.1 }); } } { const [x, y, z] = side(1.2, 8.5); put('texel', 'boat', x, y - .02, z, face + .5, 1, null, 1).rotation.z = .16; } { const [x, y, z] = side(.6, 11.6); put('texel', 'boat', x, y - .02, z, face + .2, 1, { door: mat('door', paints.red) }, 1).rotation.z = -.14; }
    const B = []; for (const [a, b, h] of [[-3.2, 5.6, 0], [-4, 5.8, 0], [-3.7, 6.5, 0], [-3.6, 5.95, .68], [-11.2, 5.6, 0], [-11.3, 6.4, 0], [-11, -5.4, 0], [-7.4, -13.2, 0], [-8.1, -13.4, 0]]) { const [x, y, z] = side(a, b); B.push(at4(x, y + h - .02, z, a * 9)); if (!h) solids.push({ x, z, r: .32 }); } groups.texel.add(instances('barrel', B));
    const Cr = []; for (const [a, b, h, s] of [[-2.2, -5.9, 0, 1], [-3.4, -5.5, 0, .85], [-2.7, -7.1, 0, .9], [-2.2, -5.9, .98, .75], [-5.4, 7.2, 0, .9]]) { const [x, y, z] = side(a, b); Cr.push(at4(x, y + h - .03, z, a * 3, s)); if (!h) solids.push({ x, z, r: .62 }); } groups.texel.add(instances('crate', Cr));
    const who = [['voyage', 'guide', -7, 4.2, '#2d5a8a', 0], ['cabinet', 'scholar', -10.5, -4.2, '#4b2f4e', 0], ['shop', 'wright', -5.4, -10.6, '#9a6a3a', .5]];
    for (const [id, n, a, b, coat, turn] of who) { const [x, y, z] = side(a, b), ry = Math.atan2(jettyPoint(a + 6)[0] - x, jettyPoint(a + 6)[1] - z) + turn, h = new Human(n, { coat, seed: .3 + a * .01, scale: 1.02 }); h.g.position.set(x, y, z); h.g.rotation.y = ry; groups.texel.add(h.g); solids.push({ x, z, r: .4 }); NPCS.push({ id, x, y, z, h, ry });
      const [sx, sy, sz] = side(a - 1.1, b + (b > 0 ? 1.0 : -1.0)); put('texel', 'sign', sx, sy - .1, sz, ry + (b > 0 ? .1 : -.1), 1, { signface: new THREE.MeshStandardMaterial({ map: signTex(id), roughness: .8, vertexColors: false }) }, .25); } }
  // ----- other islands -----
  { const i = isle('terschelling'), [x, y, z] = at(i, 0, 0); put('terschelling', 'brandaris', x, y - .1, z, .2, 1, null, 4.2); beam = new THREE.Mesh(new THREE.ConeGeometry(14, 190, 20, 1, true).translate(0, -95, 0).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ffe9b8', transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); beam.position.set(x, y + 21.7, z); beam.renderOrder = 4; beam.layers.set(1); scene.add(beam); }
  for (const [id, list] of [['terschelling', [[15, 8, .4, 'house4'], [18, -6, -.3, 'house2'], [-15, 6, 1, 'house4']]], ['wieringen', [[0, 0, .3, 'house3'], [11, 10, 1.6, 'house4'], [-14, -5, .7, 'house4']]], ['urk', [[0, 0, 0, 'house5'], [-9, 9, .5, 'house4'], [10, 5, -.4, 'house5'], [2, -12, 2, 'house4']]], ['schokland', [[0, 0, 0, 'house5'], [3, 13, .3, 'house5'], [-3, -14, -.2, 'house5']]], ['marken', [[0, 0, .4, 'house5'], [10, 7, 1, 'house5'], [-11, 4, -.4, 'house5'], [2, -11, 2.2, 'house5']]], ['ameland', [[-15, 4, .5, 'house4'], [-3, 9, .2, 'house3']]], ['schier', [[8, 2, .6, 'house4']]]]) list.forEach(([u, v, r, n], q) => { const [x, y, z] = at(isle(id), u, v); put(id, n, x, y - .15, z, r, 1, { ...dr(['green', 'red', 'blue'][q % 3]), ...(q % 2 ? { clap: mat('clap', '#34495a') } : {}) }); });
  { const [x, y, z] = at(isle('wieringen'), 26, -6); mill('wieringen', x, y - .2, z, 1, .85); } { const [x, y, z] = at(isle('ameland'), 28, -4); mill('ameland', x, y - .2, z, 2.6, .85); }
  { const i = isle('vlieland'), W = new Paint(); for (let q = 0; q < 10; q++) for (const s of [1, -1]) { const w = 1.0 + Math.sin(q / 9 * 3) * 1.4, [x, y, z] = at(i, 30 + q * 1.4, 32 + s * w), [x2, , z2] = at(i, 30 + q * 1.4, 32 + s * (w + .7)), h = 1.1 + hash(q, s) * 1.7; W.rod(T3(x, y - .7, z), T3(x2, y + h, z2), .15, '#6b5a48', .08); } const a = at(i, 28.5, 32), b = at(i, 44, 32); W.rod(T3(a[0], a[1] - .1, a[2]), T3(b[0], b[1] - .1, b[2]), .22, '#5b4a3a'); const m = W.mesh(); m.material = mat('timber'); groups.vlieland.add(m); const G = isle('griend'); for (let q = 0; q < 10; q++) { const [x, y, z] = at(G, Math.cos(q) * 9, Math.sin(q) * 7); piles.push(at4(x, y + .1 + hash(q, 1) * .5, z, q, .7)); } for (const [id, u, v] of [['griend', 20, 14], ['urk', 30, 18], ['marken', 26, 24], ['schokland', 18, 30], ['schier', 40, 24]]) { const [x, y, z] = at(isle(id), u, v); if (y > .4) put(id, 'boat', x, y, z, u, 1, { door: mat('door', paints.blue) }, 1); } }
  scene.add(instances('pile', piles));
  for (const [id, n] of [['texel', 16], ['wieringen', 9], ['ameland', 8], ['schier', 7]]) { const i = isle(id), r = rng(i.seed + 3); for (let q = 0, t = 0; q < n && t < 200; t++) { const [x, y, z] = at(i, (r() - .5) * i.rx * 1.1, (r() - .5) * i.rz * 1.1); if (y < 2.3 || (id === 'texel' && Math.hypot(x - TOWN.x, z - TOWN.z) < 32) || solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + 1.5)) continue; q++; sheep.push(at4(x, y - .04, z, r() * 6.28, .95 + r() * .3)); } }
  { const o = instances('sheep', sheep); o.children.forEach(c => c.layers.set(1)); scene.add(o); } // layer 1: not mirrored in the water
  // trees around the farms and in town, sea buckthorn in the dunes
  { const trees = [], side = (a, b) => jettyPoint(a, b); for (const [a, b, n, s] of [[-22.6, 6.6, 2, .95], [-21.8, -7.4, 1, .85], [-44, 16, 1, 1.1], [-41, -14, 1, 1], [-46, -17, 2, 1.1], [-33, 21, 1, .9], [-60, -10, 1, 1.15], [-64, 14, 1, 1], [-20, 24, 2, 1.1], [-16, -27, 2, 1]]) { const [x, z] = side(a, b); trees.push(['texel', x, z, n, s]); }
    for (const [id, n] of [['wieringen', 7], ['urk', 5], ['schokland', 4], ['marken', 4], ['ameland', 5], ['terschelling', 5], ['schier', 6]]) { const i = isle(id), r = rng(i.seed + 8); for (let q = 0, t = 0; q < n && t < 300; t++) { const a = r() * 6.28, d = 7 + r() * 17, [x, z] = toWorld(i, Math.cos(a) * d, Math.sin(a) * d * .8); if (isleH(i, x, z) < 2.4 || solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + 2.4)) continue; q++; trees.push([id, x, z, r() < .55 ? 2 : 1, .75 + r() * .4]); solids.push({ x, z, r: .45 }); } }
    const by = {}; trees.forEach(([id, x, z, n, s], q) => { if (id === 'texel') solids.push({ x, z, r: .45 }); ((by[id] ||= {})['tree' + n] ||= []).push(at4(x, isleH(isle(id), x, z) - .05, z, n === 2 ? .5 + (q % 5) * .16 : q * 1.7, s)); });
    for (const [id, n] of [['texel', 34], ['vlieland', 46], ['terschelling', 60], ['ameland', 48], ['schier', 40]]) { const i = isle(id), r = rng(i.seed + 21), l = []; for (let t = 0; l.length < n && t < 1500; t++) { const a = r() * 6.28, q = Math.sqrt(r()) * .8, [x, z] = toWorld(i, Math.cos(a) * q * i.rx, Math.sin(a) * q * i.rz), y = isleH(i, x, z); if (y < 3.1 || noise(x * .06 + 9, z * .06) < .48 || (i.port && Math.hypot(x - TOWN.x, z - TOWN.z) < 38) || solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + 2)) continue; l.push(at4(x, y - .1, z, r() * 6.28, .9 + r() * 1.1)); } (by[id] ||= {}).bush = l; }
    for (const id in by) for (const n in by[id]) { const o = instances(n, by[id][n]); if (n === 'bush') o.children.forEach(c => c.layers.set(1)); groups[id].add(o); } }
  // marram grass and shells
  { const g = new THREE.BufferGeometry(), v = [], n = [], cc = []; for (let b = 0; b < (quality ? 34 : 15); b++) { const a = b * 2.4, r = .04 + (b % 5) * .055, x = Math.cos(a) * r, z = Math.sin(a) * r, l = .62 + (b * 7 % 5) * .13, w = quality ? .013 : .024, bend = .12 + (b % 3) * .12, P2 = (q, s) => [x + Math.cos(a) * bend * q * q * 1.6 - s * w * (1 - q) * Math.sin(a), l * q * (1 - q * .12), z + Math.sin(a) * bend * q * q * 1.6 + s * w * (1 - q) * Math.cos(a)], S = quality ? [[0, 1], [0, -1], [.4, 1], [.4, 1], [0, -1], [.4, -1], [.4, 1], [.4, -1], [.74, 1], [.74, 1], [.4, -1], [.74, -1], [.74, 1], [.74, -1], [1, 0]] : [[0, 1], [0, -1], [.55, 1], [.55, 1], [0, -1], [.55, -1], [.55, 1], [.55, -1], [1, 0]]; for (const [q, s] of S) { v.push(...P2(q, s)); n.push(0, 1, 0); cc.push(.26 + q * .42, .31 + q * .34, .12 + q * .22); } } g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cc, 3));
    const gm = PAINT.clone(); gm.onBeforeCompile = s => { s.uniforms.uT = windU; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position; vec4 ip=instanceMatrix*vec4(0.,0.,0.,1.); float sw=sin(uT*2.1+ip.x*.3+ip.z*.2)*.5+sin(uT*3.7+ip.x)*.2; transformed.x+=sw*.16*position.y*position.y; transformed.z+=sw*.1*position.y*position.y;'); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(vNormal);'); };
    const m = new THREE.InstancedMesh(g, gm, tufts.length), M = new THREE.Matrix4(); tufts.forEach(([x, y, z, s, a], j) => m.setMatrixAt(j, M.copy(at4(x, y - .05, z, a, s)))); m.frustumCulled = false; m.receiveShadow = true; m.layers.set(1); scene.add(m);
    const sm = new THREE.InstancedMesh(new THREE.SphereGeometry(.09, 6, 4), new THREE.MeshLambertMaterial({ color: '#f1e9dc' }), shells.length), q = new THREE.Quaternion(); shells.forEach(([x, y, z, s, a], j) => sm.setMatrixAt(j, M.compose(T3(x, y + .02, z), q.setFromAxisAngle(UP, a), T3(s, s * .4, s * .7)))); sm.frustumCulled = false; sm.layers.set(1); scene.add(sm); }
  // gulls
  const gulls = [], gg = new Paint(); gg.ball(.16, '#f4f1ea', 0, 0, 0, 0, 0, 0, [.8, .7, 2]).ball(.09, '#f4f1ea', 0, .05, .3).cyl(.015, .03, .12, '#e0a030', 0, .04, .42, Math.PI / 2); const NG = 26, wg = new THREE.BufferGeometry(), wv = []; for (const s of [1, -1]) wv.push(0, 0, .16, 0, 0, -.16, s * .75, .05, -.04, 0, 0, -.16, s * 1.25, 0, -.3, s * .75, .05, -.04); wg.setAttribute('position', new THREE.Float32BufferAttribute(wv, 3)); wg.computeVertexNormals(); const phase = new THREE.InstancedBufferAttribute(new Float32Array(NG), 1); for (let j = 0; j < NG; j++) phase.setX(j, j * 1.7); wg.setAttribute('ph', phase);
  const wm = new THREE.MeshStandardMaterial({ color: '#e9e9e4', roughness: .8, side: THREE.DoubleSide }); wm.onBeforeCompile = s => { s.uniforms.uT = windU; s.vertexShader = 'attribute float ph; uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position; float fl=sin(uT*7.+ph)*max(0.,sin(uT*.5+ph*2.))*.6+.1; float sx=abs(position.x); transformed.y+=sin(fl)*sx; transformed.x*=cos(fl);'); };
  const gb = new THREE.InstancedMesh(gg.geometry(), PAINT, NG), gw = new THREE.InstancedMesh(wg, wm, NG); for (const m of [gb, gw]) { m.frustumCulled = false; m.layers.set(1); scene.add(m); } for (let j = 0; j < NG; j++) gulls.push({ r: 14 + hash(j, 1) * 46, h: 9 + hash(j, 2) * 19, s: (.16 + hash(j, 3) * .15) * (j % 2 ? 1 : -1), p: j * 1.7 }); const GM = new THREE.Matrix4(), GQ = new THREE.Quaternion(), GE = new THREE.Euler(), GP = T3(0, 0, 0), GS = T3(1, 1, 1);
  const harbour = makeHarbour(scene, (a, b) => jettyPoint(a, b), quality, groundH);
  const far = quality ? 1050 : 620, grass = quality ? makeGrass(scene, cover) : null;
  return {
    harbour,
    update(dt, focus, you) {
      const t = env.t; windU.value = swayU.value = t; grass?.update(focus); sunU.value = (1 - env.night) * (1 - env.storm * .9); const dark = Math.max(env.night, env.storm * .7); setNight(dark, Math.min(1, env.storm * 1.2)); for (const m of mills) m.rotation.z -= dt * .62 * env.windS; if (beam) { beam.rotation.y = t * .5; beam.material.opacity = dark * .10; }
      for (const id in groups) { const g = groups[id]; g.visible = Math.hypot(g.userData.x - focus.x, g.userData.z - focus.z) < far; }
      harbour.update(dt, focus, you); if (groups.texel.visible) for (const n of NPCS) { const d = Math.hypot(n.x - focus.x, n.z - focus.z); if (d > 90) continue; const near = you ? Math.hypot(n.x - you.x, n.z - you.z) : 99; n.h.face(near < 3.4 ? Math.atan2(you.x - n.x, you.z - n.z) : n.ry, dt, 2.2); n.h.update(dt, near < 3.4 ? 'talk' : n.id === 'shop' ? (Math.sin(t * .09) > -.2 ? 'hammer' : 'hips') : n.id === 'voyage' ? 'hips' : 'idle', near < 8 ? you : null); }
      gb.visible = gw.visible = env.night < .6 && env.storm < .5; if (gb.visible) { gulls.forEach((u, i) => { const a = t * u.s + u.p; GP.set(focus.x + Math.cos(a) * u.r + Math.sin(t * .05 + u.p) * 20, u.h + Math.sin(t * .4 + u.p) * 2, focus.z + Math.sin(a) * u.r); GM.compose(GP, GQ.setFromEuler(GE.set(0, -a + (u.s > 0 ? 0 : Math.PI), u.s > 0 ? -.25 : .25)), GS); gb.setMatrixAt(i, GM); gw.setMatrixAt(i, GM); }); gb.instanceMatrix.needsUpdate = gw.instanceMatrix.needsUpdate = true; }
    }
  };
}
const windU = { value: 0 }, sunU = { value: 1 };

/** A diggable spot on an island: dry, not too steep, away from houses. */
export function digSpot(i, r = Math.random) {
  for (let n = 0; n < 400; n++) { const a = r() * 6.283, q = Math.sqrt(r()) * .85, [x, z] = toWorld(i, Math.cos(a) * q * i.rx, Math.sin(a) * q * i.rz), y = isleH(i, x, z); if (y < .9 || y > 6) continue; if (Math.abs(isleH(i, x + 1.5, z) - y) > .9 || Math.abs(isleH(i, x, z + 1.5) - y) > .9) continue; if (solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + 3)) continue; return { x, y, z }; }
  return { x: i.x, y: isleH(i, i.x, i.z), z: i.z };
}
