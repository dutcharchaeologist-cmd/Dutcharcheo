// Islands: terrain, buildings, plants, people. terrainH() is used for looks, walking and running aground.
import * as THREE from '../vendor/three.module.min.js';
import { ISLANDS } from './data.js';
import { lerp, clamp, ss, hash, noise, rng, isle, toWorld, edge, isleH, terrainH, nearestIsle, tx, JETTY, jettyPoint, onJetty, groundH, TOWN, HAMLETS, SQ, solids, cover, soil } from './terrain.js';
export { rng, isle, edge, terrainH, nearestIsle, JETTY, jettyPoint, onJetty, groundH, solids } from './terrain.js';
import { Paint, PAINT } from './ships.js';
import { model, mat, instances, forest, setNight, swayU } from './models.js';
import { makeGrass } from './grass.js';
import { groundMat, groundU } from './ground.js';
import { makeClipmap } from './clipmap.js';
import { buildCity } from './city.js';
import { Human, makeHarbour } from './people.js';
import { signTex } from './art.js';
import { env } from './sea.js';

export const NPCS = [];
const T3 = (a, b, c) => new THREE.Vector3(a, b, c), UP = T3(0, 1, 0);
const at4 = (x, y, z, ry = 0, s = 1) => new THREE.Matrix4().compose(T3(x, y, z), new THREE.Quaternion().setFromAxisAngle(UP, ry), T3(s, s, s));
const HOUSE = { house1: [5.8, 9], house2: [5.4, 8.5], house3: [6.2, 8], house4: [4.8, 7.6], house5: [4.8, 7.2], church: [7.6, 14] };

export function makeWorld(scene, quality) {
  const groups = {}, tufts = [], shells = [], mills = [], sheep = [], piles = []; let beam = null; const far = groundMat(null), farM = [], S4 = [0, 0, 0, 0], clip = makeClipmap(scene, groundMat, quality); groundU.uT = windU; groundU.uSunK = sunU;
  for (const i of ISLANDS) {
    const G = groups[i.id] = new THREE.Group(); G.userData = i.main ? { x: JETTY.x, z: JETTY.z } : { x: i.x, z: i.z }; scene.add(G);
    { const N = i.main ? 110 : quality ? 72 : 48, ex = i.main ? 1.12 : 1.42, g = new THREE.PlaneGeometry(2, 2, N, N); g.rotateX(-Math.PI / 2); const p = g.attributes.position, so = []; for (let j = 0; j < p.count; j++) { const [x, z] = toWorld(i, p.getX(j) * i.rx * ex, p.getZ(j) * i.rz * ex); soil(i, x, z, S4); p.setXYZ(j, x, Math.max(S4[0], -6), z); so.push(S4[1], S4[2], S4[3]); }
      g.setAttribute('soil', new THREE.Float32BufferAttribute(so, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, far); m.layers.enable(2); m.receiveShadow = true; m.userData.i = i; scene.add(m); farM.push(m); } if (i.main) continue;
    const r = rng(i.seed), n = clamp(i.rx * i.rz / (quality ? 5 : 14), 90, quality ? 1300 : 420) | 0;
    for (let j = 0; j < n; j++) { const a = r() * 6.283, q = Math.sqrt(r()) * .93, [x, z] = toWorld(i, Math.cos(a) * q * i.rx, Math.sin(a) * q * i.rz), y = isleH(i, x, z); if (y > 1.9 && !i.flats.some(f => Math.hypot(x - f.x, z - f.z) < (f.half ? Math.max(...f.half) + 1 : f.r - 1))) tufts.push([x, y, z, .6 + r() * .9, r() * 6]); else if (y > .3 && y < 1.6 && r() < .35) shells.push([x, y, z, .5 + r(), r() * 6]); }
    if (!i.port) for (let q = 0; q < 8; q++) { const a = i.seed + q * .11, [x, z] = toWorld(i, Math.cos(a) * i.rx * (1 + q * .024), Math.sin(a) * i.rz * (1 + q * .024)); piles.push(at4(x, isleH(i, x, z) + 1.2 - q * .06, z, q * 2)); }
  }
  const at = (i, u, v) => { const [x, z] = toWorld(i, u, v); return [x, isleH(i, x, z), z]; };
  const put = (id, n, x, y, z, ry = 0, s = 1, swap, r) => { const m = model(n, swap); m.position.set(x, y, z); m.rotation.y = ry; m.scale.setScalar(s); groups[id].add(m); const h = HOUSE[n]; if (h) { const [w, d] = h; for (const q of [-1, 0, 1]) solids.push({ x: x + Math.sin(ry) * q * (d - w) / 2, z: z + Math.cos(ry) * q * (d - w) / 2, r: w / 2 + .55 }); if (n === 'church') solids.push({ x: x + Math.sin(ry) * 8.7, z: z + Math.cos(ry) * 8.7, r: 2.9 }); } else if (r) solids.push({ x, z, r }); return m; };
  const mill = (id, x, y, z, ry, s) => { put(id, 'mill', x, y, z, ry, s, null, 4.3 * s); const r = model('millsails'); r.position.set(x + Math.sin(ry) * 3.55 * s, y + 11.75 * s, z + Math.cos(ry) * 3.55 * s); r.rotation.set(0, ry, 0, 'YXZ'); r.scale.setScalar(s); groups[id].add(r); mills.push(r); };
  const paints = { green: '#2f5d46', blue: '#27527f', red: '#8e2b20', ink: '#23302f' }, dr = c => ({ door: mat('door', paints[c]) });

  // ----- Amsterdam -----
  let trees, tuftsNear, treeT = 0; const cityTrees = [], city = buildCity(scene, quality, cityTrees);
  { const J = JETTY, side = (a, b) => { const [x, z] = jettyPoint(a, b); return [x, isleH(tx, x, z), z]; }, face = Math.atan2(J.dx, J.dz), L = 5.5, secs = [];
    for (let a = -1.5; a < J.len - 1; a += L) { const [x, z] = jettyPoint(a); secs.push(at4(x, J.y, z, face).scale(T3(1, 1, L / 5.2))); for (const q of [1, -1]) { const [px, pz] = jettyPoint(a + 2.6, q * 2.15); if (a > 0) piles.push(at4(px, J.y, pz, a)); } }
    for (const b of [-3.4, 3.4]) { const [x, z] = jettyPoint(J.len - 5.1, b); secs.push(at4(x, J.y - .012, z, face).scale(T3(.78, 1, 1))); } for (const b of [5.1, 1.75, -1.75, -5.1]) for (const a of [J.len, J.len - 5]) if (Math.abs(b) > 2 || a === J.len) { const [x, z] = jettyPoint(a, b); piles.push(at4(x, J.y + .12, z, a + b)); } groups.amsterdam.add(instances('jetty', secs));
    for (const [a, b, s] of [[-128, -92, 1.1], [-124, 44, 1], [-134, 108, 1.05], [-150, 6, 1]]) { const [x, y, z] = side(a, b); mill('amsterdam', x, y - .2, z, face, s); }
    { const [x, y, z] = side(-5.5, -18); put('amsterdam', 'slip', x, y - .1, z, face, 1); for (const q of [-3, 0, 3]) { const w = side(-5.5 + q, -18); solids.push({ x: w[0], z: w[2], r: 3.1 }); } } { const [x, y, z] = side(-15.6, -36); put('amsterdam', 'boat', x, y - .02, z, face + .5, 1, null, 1).rotation.z = .16; } { const [x, y, z] = side(-14.8, -40); put('amsterdam', 'boat', x, y - .02, z, face + .2, 1, { door: mat('door', paints.red) }, 1).rotation.z = -.14; }
    const B = []; for (const [a, b, h] of [[-3.2, 5.6, 0], [-4, 5.8, 0], [-3.7, 6.5, 0], [-3.6, 5.95, .68], [-11.2, 5.6, 0], [-11.3, 6.4, 0], [-11, -5.4, 0], [-7.4, -13.2, 0], [-8.1, -13.4, 0]]) { const [x, y, z] = side(a, b); B.push(at4(x, y + h - .02, z, a * 9)); if (!h) solids.push({ x, z, r: .32 }); } groups.amsterdam.add(instances('barrel', B));
    const Cr = []; for (const [a, b, h, s] of [[-2.2, -5.9, 0, 1], [-3.4, -5.5, 0, .85], [-2.7, -7.1, 0, .9], [-2.2, -5.9, .98, .75], [-5.4, 7.2, 0, .9]]) { const [x, y, z] = side(a, b); Cr.push(at4(x, y + h - .03, z, a * 3, s)); if (!h) solids.push({ x, z, r: .62 }); } groups.amsterdam.add(instances('crate', Cr));
    const who = [['voyage', 'guide', -7, 4.2, '#2d5a8a', 0], ['cabinet', 'scholar', -10.5, -4.2, '#4b2f4e', 0], ['shop', 'wright', -5.4, -10.6, '#9a6a3a', .5]];
    for (const [id, n, a, b, coat, turn] of who) { const [x, y, z] = side(a, b), ry = Math.atan2(jettyPoint(a + 6)[0] - x, jettyPoint(a + 6)[1] - z) + turn, h = new Human(n, { coat, seed: .3 + a * .01, scale: 1.02, look: 0 }); h.g.position.set(x, y, z); h.g.rotation.y = ry; groups.amsterdam.add(h.g); solids.push({ x, z, r: .4 }); NPCS.push({ id, x, y, z, h, ry });
      const [sx, sy, sz] = side(a - 1.1, b + (b > 0 ? 1.0 : -1.0)); put('amsterdam', 'sign', sx, sy - .1, sz, ry + (b > 0 ? .1 : -.1), 1, { signface: new THREE.MeshStandardMaterial({ map: signTex(id), roughness: .8, vertexColors: false }) }, .25); } }
  // ----- other islands -----
  { const i = isle('terschelling'), [x, y, z] = at(i, 0, 0); put('terschelling', 'brandaris', x, y - .1, z, .2, 1, null, 4.2); // the tower burned coal on an open fire. A light that turns came only in 1837
    const c = document.createElement('canvas'); c.width = c.height = 128; const q = c.getContext('2d'), r = q.createRadialGradient(64, 64, 0, 64, 64, 64); for (const [a, k] of [[0, 'rgba(255,240,205,1)'], [.09, 'rgba(255,205,125,.95)'], [.26, 'rgba(255,172,86,.34)'], [.55, 'rgba(255,158,72,.09)'], [1, 'rgba(255,150,60,0)']]) r.addColorStop(a, k); q.fillStyle = r; q.fillRect(0, 0, 128, 128); const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace;
    beam = new THREE.Sprite(new THREE.SpriteMaterial({ map: T, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); beam.position.set(x, y + 21.9, z); beam.renderOrder = 4; beam.layers.set(1); scene.add(beam); }
  for (const [id, list] of [['schier', [[8, 2, .6, 'house4']]]]) list.forEach(([u, v, r, n], q) => { const [x, y, z] = at(isle(id), u, v); put(id, n, x, y - .15, z, r, 1, { ...dr(['green', 'red', 'blue'][q % 3]), ...(q % 2 ? { clap: mat('clap', '#34495a') } : {}) }); });
  { const [x, y, z] = at(isle('wieringen'), 44, 4); mill('wieringen', x, y - .2, z, 1, .85); } { const [x, y, z] = at(isle('ameland'), 34, -2); mill('ameland', x, y - .2, z, 2.6, .85); }
  { const i = isle('vlieland'), W = new Paint(); for (let q = 0; q < 10; q++) for (const s of [1, -1]) { const w = 1.0 + Math.sin(q / 9 * 3) * 1.4, [x, y, z] = at(i, 30 + q * 1.4, 32 + s * w), [x2, , z2] = at(i, 30 + q * 1.4, 32 + s * (w + .7)), h = 1.1 + hash(q, s) * 1.7; W.rod(T3(x, y - .7, z), T3(x2, y + h, z2), .15, '#6b5a48', .08); } const a = at(i, 28.5, 32), b = at(i, 44, 32); W.rod(T3(a[0], a[1] - .1, a[2]), T3(b[0], b[1] - .1, b[2]), .22, '#5b4a3a'); const m = W.mesh(); m.material = mat('timber'); groups.vlieland.add(m); const G = isle('griend'); for (let q = 0; q < 10; q++) { const [x, y, z] = at(G, Math.cos(q) * 9, Math.sin(q) * 7); piles.push(at4(x, y + .1 + hash(q, 1) * .5, z, q, .7)); } for (const [id, u, v] of [['griend', 20, 14], ['urk', 38, 18], ['marken', 36, 26], ['schokland', 18, 30], ['schier', 40, 24]]) { const [x, y, z] = at(isle(id), u, v); if (y > .4) put(id, 'boat', x, y, z, u, 1, { door: mat('door', paints.blue) }, 1); } }
  scene.add(instances('pile', piles));
  for (const [id, n] of [['texel', 14], ['wieringen', 9], ['ameland', 8], ['schier', 7]]) { const i = isle(id), r = rng(i.seed + 3); for (let q = 0, t = 0; q < n && t < 200; t++) { const [x, y, z] = at(i, (r() - .5) * i.rx * 1.1, (r() - .5) * i.rz * 1.1); if (y < 2.3 || solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + 1.5)) continue; q++; sheep.push(at4(x, y - .04, z, r() * 6.28, .95 + r() * .3)); } }
  { const o = instances('sheep', sheep); o.children.forEach(c => c.layers.set(1)); scene.add(o); } // layer 1: not mirrored in the water
  // trees around the farms and in town, sea buckthorn in the dunes
  {
const by = {}, T2 = {}; for (const [x, y, z, n, s] of cityTrees) (T2['tree' + n] ||= []).push(at4(x, y, z, n === 2 ? .5 + (x * 7 % 5) * .16 : x * 1.7, s)); trees = forest(T2, quality ? 72 : 45, quality ? 44 : 18); scene.add(trees.root);
    for (const [id, n] of [['texel', 40], ['vlieland', 46], ['terschelling', 60], ['ameland', 48], ['schier', 40]]) { const i = isle(id), r = rng(i.seed + 21), l = []; for (let t = 0; l.length < n && t < 1500; t++) { const a = r() * 6.28, q = Math.sqrt(r()) * .8, [x, z] = toWorld(i, Math.cos(a) * q * i.rx, Math.sin(a) * q * i.rz), y = isleH(i, x, z); if (y < 3.1 || noise(x * .06 + 9, z * .06) < .48 || solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + 2)) continue; l.push(at4(x, y - .1, z, r() * 6.28, .9 + r() * 1.1)); } (by[id] ||= {}).bush = l; }
    for (const id in by) for (const n in by[id]) { const o = instances(n, by[id][n]); if (n === 'bush') o.children.forEach(c => c.layers.set(1)); groups[id].add(o); } }
  // marram grass and shells
  { const g = new THREE.BufferGeometry(), v = [], n = [], cc = []; for (let b = 0; b < (quality ? 34 : 15); b++) { const a = b * 2.4, r = .04 + (b % 5) * .055, x = Math.cos(a) * r, z = Math.sin(a) * r, l = .62 + (b * 7 % 5) * .13, w = quality ? .013 : .024, bend = .12 + (b % 3) * .12, P2 = (q, s) => [x + Math.cos(a) * bend * q * q * 1.6 - s * w * (1 - q) * Math.sin(a), l * q * (1 - q * .12), z + Math.sin(a) * bend * q * q * 1.6 + s * w * (1 - q) * Math.cos(a)], S = quality ? [[0, 1], [0, -1], [.4, 1], [.4, 1], [0, -1], [.4, -1], [.4, 1], [.4, -1], [.74, 1], [.74, 1], [.4, -1], [.74, -1], [.74, 1], [.74, -1], [1, 0]] : [[0, 1], [0, -1], [.55, 1], [.55, 1], [0, -1], [.55, -1], [.55, 1], [.55, -1], [1, 0]]; for (const [q, s] of S) { v.push(...P2(q, s)); n.push(0, 1, 0); cc.push(.26 + q * .42, .31 + q * .34, .12 + q * .22); } } g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cc, 3));
    const gm = PAINT.clone(); gm.onBeforeCompile = s => { s.uniforms.uT = windU; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position; vec4 ip=instanceMatrix*vec4(0.,0.,0.,1.); float sw=sin(uT*2.1+ip.x*.3+ip.z*.2)*.5+sin(uT*3.7+ip.x)*.2; transformed.x+=sw*.16*position.y*position.y; transformed.z+=sw*.1*position.y*position.y;'); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(vNormal);'); };
    const M = new THREE.Matrix4(), TN = Math.min(tufts.length, quality ? 1100 : 420), m = new THREE.InstancedMesh(g, gm, TN), all = tufts.map(([x, y, z, s, a]) => ({ x, z, m: at4(x, y - .05, z, a, s) })); m.count = 0; m.frustumCulled = false;
    let was = T3(1e9, 0, 0); tuftsNear = p => { if (Math.hypot(p.x - was.x, p.z - was.z) < 12) return; was.copy(p); let n = 0; for (const R of [110, 260]) for (const t of all) { const d = Math.hypot(t.x - p.x, t.z - p.z); if (n < TN && d < R && d >= (R > 110 ? 110 : 0)) m.setMatrixAt(n++, t.m); } m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; }; // only the tufts around you m.receiveShadow = true; m.layers.set(1); scene.add(m);
    const sm = new THREE.InstancedMesh(new THREE.SphereGeometry(.09, 6, 4), new THREE.MeshLambertMaterial({ color: '#f1e9dc' }), shells.length), q = new THREE.Quaternion(); shells.forEach(([x, y, z, s, a], j) => sm.setMatrixAt(j, M.compose(T3(x, y + .02, z), q.setFromAxisAngle(UP, a), T3(s, s * .4, s * .7)))); sm.frustumCulled = false; sm.layers.set(1); scene.add(sm); }
  // gulls
  const gulls = [], gg = new Paint(); gg.ball(.16, '#f4f1ea', 0, 0, 0, 0, 0, 0, [.8, .7, 2]).ball(.09, '#f4f1ea', 0, .05, .3).cyl(.015, .03, .12, '#e0a030', 0, .04, .42, Math.PI / 2); const NG = 26, wg = new THREE.BufferGeometry(), wv = []; for (const s of [1, -1]) wv.push(0, 0, .16, 0, 0, -.16, s * .75, .05, -.04, 0, 0, -.16, s * 1.25, 0, -.3, s * .75, .05, -.04); wg.setAttribute('position', new THREE.Float32BufferAttribute(wv, 3)); wg.computeVertexNormals(); const phase = new THREE.InstancedBufferAttribute(new Float32Array(NG), 1); for (let j = 0; j < NG; j++) phase.setX(j, j * 1.7); wg.setAttribute('ph', phase);
  const wm = new THREE.MeshStandardMaterial({ color: '#e9e9e4', roughness: .8, side: THREE.DoubleSide }); wm.onBeforeCompile = s => { s.uniforms.uT = windU; s.vertexShader = 'attribute float ph; uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position; float fl=sin(uT*7.+ph)*max(0.,sin(uT*.5+ph*2.))*.6+.1; float sx=abs(position.x); transformed.y+=sin(fl)*sx; transformed.x*=cos(fl);'); };
  const gb = new THREE.InstancedMesh(gg.geometry(), PAINT, NG), gw = new THREE.InstancedMesh(wg, wm, NG); for (const m of [gb, gw]) { m.frustumCulled = false; m.layers.set(1); scene.add(m); } for (let j = 0; j < NG; j++) gulls.push({ r: 14 + hash(j, 1) * 46, h: 9 + hash(j, 2) * 19, s: (.16 + hash(j, 3) * .15) * (j % 2 ? 1 : -1), p: j * 1.7 }); const GM = new THREE.Matrix4(), GQ = new THREE.Quaternion(), GE = new THREE.Euler(), GP = T3(0, 0, 0), GS = T3(1, 1, 1);
  const harbour = makeHarbour(scene, (a, b) => jettyPoint(a, b), quality, groundH);
  const reach = quality ? 1050 : 620, grass = quality ? makeGrass(scene, cover) : null;
  return {
    harbour,
    update(dt, focus, you) {
      const t = env.t; windU.value = swayU.value = t; grass?.update(focus); sunU.value = (1 - env.night) * (1 - env.storm * .9); const dark = Math.max(env.night, env.storm * .7); setNight(dark, Math.min(1, env.storm * 1.2)); for (const m of mills) m.rotation.z -= dt * .62 * env.windS; if (beam) { const f = .84 + .10 * Math.sin(t * 7.3) * Math.sin(t * 4.1 + 1) + .06 * Math.sin(t * 17 + 2 * Math.sin(t * 3)), d = Math.hypot(beam.position.x - focus.x, beam.position.z - focus.z); beam.material.opacity = dark * f * (1 - (env.mist || 0) * .9); beam.scale.setScalar((7 + d * .022) * (.93 + f * .08)); beam.visible = dark > .02; }
      clip.update(focus); city.update(dt, focus); if ((treeT -= dt) < 0) { treeT = .5; trees.update(focus); tuftsNear?.(focus); } groundU.uBox.value.set(clip.centre.x, clip.centre.y, clip.half * .985); for (const m of farM) { const i = m.userData.i, d = Math.max(Math.abs(i.x - clip.centre.x), Math.abs(i.z - clip.centre.y)) + Math.max(i.rx, i.rz) * 1.45; m.visible = d > clip.half * .985; }
      for (const id in groups) { const g = groups[id]; g.visible = Math.hypot(g.userData.x - focus.x, g.userData.z - focus.z) < reach; }
      harbour.update(dt, focus, you); if (groups.amsterdam.visible) for (const n of NPCS) { const d = Math.hypot(n.x - focus.x, n.z - focus.z); if (d > 90) continue; const near = you ? Math.hypot(n.x - you.x, n.z - you.z) : 99; n.h.face(near < 3.4 ? Math.atan2(you.x - n.x, you.z - n.z) : n.ry, dt, 2.2); n.h.update(dt, near < 3.4 ? 'talk' : n.id === 'shop' ? (Math.sin(t * .09) > -.2 ? 'hammer' : 'hips') : n.id === 'voyage' ? 'hips' : 'idle', near < 8 ? you : null); }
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
