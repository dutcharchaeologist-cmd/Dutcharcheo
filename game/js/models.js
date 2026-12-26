// Loads the Blender models (assets/*.glb) and dresses them in materials.
// The models carry baked shadow in their vertex colours; colour and texture are set here, so cosmetics can change them.
import * as THREE from '../vendor/three.module.min.js';
import { twigTex } from './art.js';
import { glassMat, windows, roomU } from './interior.js';
import { GLTFLoader } from '../vendor/GLTFLoader.js';
import { clone as cloneRig } from '../vendor/SkeletonUtils.js';

const base = new URL('../assets/', import.meta.url), T = {}, lib = {}, S = THREE.MeshStandardMaterial;
export const night = { glass: [], lamp: [] };
let small = false;
function tex(n) { if (T[n]) return T[n]; const t = new THREE.TextureLoader().load(new URL(`tex/${small ? '' : 'hd/'}${n}.webp`, base).href); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = small ? 2 : 12; if (!/_[nr]$/.test(n)) t.colorSpace = THREE.SRGBColorSpace; return T[n] = t; }
// name: [colour, texture, roughness, metalness, normal strength]
const M = {
  oak: ['#b57f4b', 'wood', .74, 0, 1], bottom: ['#d3c7a2', 'wood', .8, 0, .7], dark: ['#3a2c22', 'wood', .62, 0, .8], paint: ['#2f5d46', 'wood', .55, 0, .5], gold: ['#f4a840', null, .42, .28], deck: ['#d9b988', 'deck', .82, 0, 1], iron: ['#3e4549', null, .46, .6], red: ['#b23224', 'wood', .6, 0, .5], rope: ['#a88a5c', null, .95], spar: ['#b98f60', 'wood', .6, 0, .5], inner: ['#9c4a30', 'wood', .7, 0, .8], white: ['#f3ecdc', null, .7], black: ['#0b0908', null, .9], zp_spiegel: ['#f2efe8', 'zp_spiegel', 1, 1, .9], zp_band: ['#f2efe8', 'zp_band', 1, 1, .9], crown: ['#1d3f86', null, .35, .5], fish: ['#c9bda0', null, .6], soil: ['#4a3524', null, .98], cabbage: ['#7d9a5a', null, .8], cobble: ['#a59c8b', 'cobble', .8, 0, 1], timber: ['#6b4a30', 'wood', .85, 0, 1],
  bark: ['#8d7a64', 'wood', .95, 0, 1.4], steel: ['#74797a', null, .5, .25], blade: ['#c4ccd0', null, .34, .55], skin: ['#e2ab86', null, .62], cloth: ['#f3ecdc', 'cloth', .9, 0, .5], coat: ['#2d5a8a', 'cloth', .88, 0, .6], hat: ['#2a2421', 'cloth', .9, 0, .5], hair: ['#6b4327', null, .85], breech: ['#54483a', 'cloth', .9, 0, .5], leather: ['#5e3b25', null, .6], wool: ['#f1eadc', 'cloth', .98, 0, 1], feather: ['#b83224', 'cloth', .85, 0, .4], blackwool: ['#2c2724', null, .95],
  brick: ['#ffffff', 'brick', .9, 0, 1], brick2: ['#dcc0a6', 'brick', .9, 0, 1], brick3: ['#fff6e2', 'brickY', .9, 0, 1], plaster: ['#f6ead0', 'plaster', .92, 0, .7], stone: ['#cfc6b2', 'plaster', .85, 0, 1], tiles: ['#b8623f', 'tiles', .72, 0, 1.2], tiles2: ['#5b6a76', 'tiles', .5, .1, 1.2], thatch: ['#b39a70', 'thatch', .98, 0, 1.2], trim: ['#e3d9c3', 'wood', .6, 0, .3], shut: ['#9c2a20', 'wood', .55, 0, .4], door: ['#2f5d46', 'wood', .5, 0, .5], clap: ['#2f5d53', 'wood', .7, 0, .8], moss: ['#76854a', null, .95], sail: ['#efe3c6', 'cloth', .92, 0, 1], signface: ['#ffffff', null, .8]
};
/** A material for a part of the game: defMat('ice', '#dfeef5', null, .2) = name, colour, texture (assets/tex) or null, roughness, metalness, strength of the relief. Call it before the model is loaded. */
export const defMat = (n, ...o) => { M[n] ||= o; };
const shared = {}; export const wetU = { value: 0 }, swayU = { value: 0 };
// Large patches of lighter and darker colour, dirt at the foot of walls, a green tide line and extra fine grain up close: no wall repeats itself
const WEAR = `float h3(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float n3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1.,0.,0.)),f.x),mix(h3(i+vec3(0.,1.,0.)),h3(i+vec3(1.,1.,0.)),f.x),f.y),mix(mix(h3(i+vec3(0.,0.,1.)),h3(i+vec3(1.,0.,1.)),f.x),mix(h3(i+vec3(0.,1.,1.)),h3(i+vec3(1.,1.,1.)),f.x),f.y),f.z); }\n`;
const wet = (m, hull, wall) => { const deep = !small; m.customProgramCacheKey = () => 'wet' + !!hull + !!wall + deep; m.onBeforeCompile = s => { s.uniforms.uWet = wetU; s.vertexShader = 'varying vec3 vWp;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvec4 wq=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;\n#endif\n#ifdef USE_BATCHING\nwq=batchingMatrix*wq;\n#endif\nvWp=(modelMatrix*wq).xyz;'); s.fragmentShader = 'uniform float uWet; varying vec3 vWp;\n' + (deep ? WEAR : '') + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>\nfloat wt=max(uWet,${hull ? '1.-smoothstep(.15,1.25,vWp.y+sin(vWp.x*.9)*sin(vWp.z*1.1)*.22)' : '0.'}); diffuseColor.rgb*=1.-.36*wt;${deep ? wall ? `\nfloat big=n3(vWp*.55)*.9+.05, run=n3(vec3(vWp.x*2.6,vWp.y*.22,vWp.z*2.6)); diffuseColor.rgb*=.80+.38*big; diffuseColor.rgb*=mix(vec3(1.),vec3(.95,1.,1.05),(run-.5)*.5); float foot=(1.-smoothstep(1.9,3.5+big,vWp.y))*smoothstep(1.4,2.05,vWp.y); diffuseColor.rgb*=1.-foot*(.20+.30*run); float tide=1.-smoothstep(.35,1.1+.5*run,vWp.y); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.42,.52,.34)+vec3(.004,.010,.002),tide*.85);` : `\nfloat big=n3(vWp*1.3)*.9+.05; diffuseColor.rgb*=.90+.20*big;` : ''}`).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.17,wt*.82);' + (deep ? '\nroughnessFactor=clamp(roughnessFactor+(big-.5)*.22,.06,1.);' : '')).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>${deep ? `\n#ifdef USE_NORMALMAP_TANGENTSPACE\nfloat nearD=1.-smoothstep(2.,14.,length(vViewPosition)); if(nearD>.01){ vec3 dn=texture2D(normalMap,vNormalMapUv*4.7+.31).xyz*2.-1.; normal=normalize(normal+tbn*vec3(dn.xy*normalScale*.42*nearD,0.)); }\n#endif` : ''}`); }; };
export function mat(n, colour) {
  const k = n + (colour || ''); if (shared[k]) return shared[k];
  if (n === 'glass') return shared[k] = glassMat();
  if (n === 'lamp') { const m = new S({ color: '#ffe2a2', roughness: .4, emissive: '#ffc46b', emissiveIntensity: .5, vertexColors: false }); night.lamp.push(m); return shared[k] = m; }
  if (n === 'leaf' || n === 'leaf2') { // light shines through leaves; they move in the wind
    const m = new S({ map: twigTex(n === 'leaf' ? 'leaf' : 'berry'), color: n === 'leaf' ? '#dfe6b8' : '#eef0dc', roughness: .8, vertexColors: true, side: THREE.DoubleSide, alphaTest: .42, alphaToCoverage: !small }); m.userData.wind = true;
    m.onBeforeCompile = s => { s.uniforms.uT = swayU; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position; float sw=sin(uT*1.7+position.y*.8+position.x)*.6+sin(uT*4.3+position.z*3.+position.x*2.)*.25; transformed+=objectNormal*sw*.05;'); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(vNormal);').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n#if NUM_DIR_LIGHTS > 0\nreflectedLight.directDiffuse+=diffuseColor.rgb*directionalLights[0].color*pow(max(dot(-geometryViewDir,directionalLights[0].direction),0.),3.)*.10;\n#endif'); }; return shared[k] = m; }
  const [c, t, r, me0 = 0, ns = 1] = M[n] || ['#cccccc', null, .8], m = new S({ color: new THREE.Color(colour || c).multiplyScalar(t ? 1.42 : 1.18), roughness: r, metalness: n.startsWith('zp_') ? small ? .2 : .55 : me0, vertexColors: true, side: ['cloth', 'hat', 'feather', 'leather', 'sail', 'blade', 'cabbage'].includes(n) ? THREE.DoubleSide : THREE.FrontSide });
  if (t) { m.map = tex(t); if (!small || ['deck', 'brick', 'oak', 'tiles', 'zp_spiegel', 'zp_band'].includes(n)) { m.normalMap = tex(t + '_n'); m.normalScale.set(ns, -ns); } if (!small) { m.roughnessMap = m.aoMap = tex(t + '_r'); m.roughness = Math.min(1, r * 1.28); m.aoMapIntensity = .85; if (n.startsWith('zp_')) { m.metalnessMap = m.roughnessMap; m.roughness = 1; } } } if (!['skin', 'cloth', 'wool', 'hair'].includes(n)) wet(m, ['oak', 'bottom', 'dark', 'timber', 'paint'].includes(n), ['brick', 'brick2', 'brick3', 'plaster', 'stone', 'clap'].includes(n)); return shared[k] = m;
}
// Some hosts do not hand out .glb files to every visitor. Then the same model is read from a .json copy (see blender/to_json.mjs).
// ----- people: one picture per person, plus hair -----
const folk = {}; export const FOLK = ['sailor1', 'sailor2', 'captain', 'guide', 'scholar', 'wright', 'woman1', 'woman2'];
/** Other faces for the same people: [layer over their picture (blender/folk_faces.py), colour of the loose hair]. The first is the person as made. */
export const LOOKS = { sailor1: [0, ['b', '#c9c4ba'], ['c', '#14100d']], sailor2: [0, ['b', '#a08454'], ['c', '#120f0d']], captain: [0, ['b', '#17120f']], guide: [0, ['b', '#5a3a22']], scholar: [0, ['b', '#33241a']], wright: [0, ['b', '#8a6f48']], woman1: [0, ['b', '#2a1c14'], ['c', '#100c0a']], woman2: [0, ['b', '#d8d4cd'], ['c', '#a5592c']] };
const faces = {}, hairs = {};
/** The picture of a person with another face laid over it. Until it is there, the person keeps the first face. */
function face(n, k, m) {
  const S = small ? 512 : 1024, at = f => new THREE.ImageLoader().loadAsync(new URL(f, base).href);
  (faces[n + k] ||= Promise.all([at(`tex/${small ? '' : 'hd/'}folk/${n}.webp`), at(`tex/folk/${n}-${k}.webp`)]).then(l => { const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); for (const i of l) g.drawImage(i, 0, 0, S, S); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = small ? 2 : 12; t.colorSpace = THREE.SRGBColorSpace; return t; })).then(t => { m.map = t; }, () => {});
}
/** The mean colour painted on the loose hair of a person, to turn it into another colour. */
function hairOf(n) { if (hairs[n]) return hairs[n]; const s = new THREE.Color(0, 0, 0); let c = 0; lib[n].traverse(o => { if (o.isMesh && o.userData.part === 'strand') { const a = o.geometry.attributes.color; for (let i = 0; i < a.count; i += 7) { s.r += a.getX(i); s.g += a.getY(i); s.b += a.getZ(i); c++; } } }); return hairs[n] = s.multiplyScalar(1 / Math.max(1, c)); }
const DETAIL = `#include <map_fragment>
vec3 wv=texture2D(tD,vMapUv*11.).rgb; diffuseColor.rgb*=mix(1.,wv.g*1.35,.55);`;
const SKIN = `#include <lights_fragment_end>
#if NUM_DIR_LIGHTS > 0
float nl=dot(normal,directionalLights[0].direction); reflectedLight.directDiffuse+=directionalLights[0].color*diffuseColor.rgb*RECIPROCAL_PI*vec3(.34,.10,.05)*smoothstep(-.4,.2,nl)*(1.-smoothstep(.05,.6,nl));
#endif`; // a little light goes through skin, which gives the red edge of a shadow
function folkMat(n, part, coat, look) {
  const k = 'folk' + n + part + (coat || '') + (look && part !== 'coat' ? look[0] : ''); if (shared[k]) return shared[k]; const m = new S({ roughness: { skin: .56, eye: .07, strand: .62 }[part] || .9, vertexColors: part === 'strand' }); if (part !== 'skin' && part !== 'eye') m.side = THREE.DoubleSide;
  if (part === 'strand') { m.map = tex('folk/strand'); m.alphaTest = small ? .4 : .3; m.alphaToCoverage = !small; m.color.set('#ffffff').multiplyScalar(1.5); if (look) { const a = hairOf(n), b = new THREE.Color(look[1]); m.color.setRGB(...['r', 'g', 'b'].map(q => Math.min(9, b[q] * 1.5 / Math.max(.004, a[q])))); }
    m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(normalize(vNormal)+.8*(viewMatrix*vec4(0.,1.,0.,0.)).xyz);'); }; return shared[k] = m; } // loose hair takes its light from above. Otherwise the sea colours a fair beard green
  m.map = tex('folk/' + n); if (look && part !== 'coat') face(n, look[0], m); if (!small && part !== 'eye') { m.normalMap = tex('folk/' + n + '_n'); m.normalScale.set(1.25, -1.25); } m.color.set(coat || '#ffffff'); if (coat) m.color.lerp(new THREE.Color('#6b6458'), .26).multiplyScalar(.98);
  if (part === 'skin') m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', SKIN); }; else if (part !== 'eye' && !small) { m.onBeforeCompile = s => { s.uniforms.tD = { value: tex('cloth') }; s.fragmentShader = 'uniform sampler2D tD;\n' + s.fragmentShader.replace('#include <map_fragment>', DETAIL); }; }
  return shared[k] = m;
}
export async function loadFolk(names, low) { small = low; const L = new GLTFLoader(); await Promise.all(names.filter(n => !lib[n]).map(async n => { const g = await L.parseAsync(await fetchModel('folk/' + n), ''), o = g.scene.getObjectByName(n) || g.scene.children[0]; o.traverse(m => { if (m.isMesh) { m.userData.part = m.material.name.split('.')[0]; m.castShadow = m.receiveShadow = true; } }); folk[n] = 1; lib[n] = o; })); }
export function person(n, coat, look = 0) { const o = cloneRig(lib[n]), L = LOOKS[n][look % LOOKS[n].length]; o.traverse(m => { if (m.isMesh) m.material = folkMat(n, m.userData.part, m.userData.part === 'coat' ? coat || '#8a8272' : null, L); }); return o; }
let packed = document.documentElement.dataset.models === 'json'; // true once we know that this host gives no .glb
async function fetchModel(f) {
  const r = packed ? null : await fetch(new URL(f + '.glb', base)).catch(() => null); if (r?.ok) return r.arrayBuffer(); const q = await fetch(new URL(f + '.json', base)); if (!q.ok) throw new Error('model ' + f); // a hitch in the connection is no proof
  const j = await q.json(), s = atob(j.gz || j.glb), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); packed = true;
  return j.gz ? new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : a.buffer;
}
export async function load(files, progress, low) {
  small = low; const L = new GLTFLoader(); let got = 0;
  await Promise.all(files.map(async f => { const g = await L.parseAsync(await fetchModel(f), ''); for (const o of [...g.scene.children]) { o.updateMatrixWorld(true); o.traverse(m => { if (m.isMesh) { m.userData.mat = m.material.name; if (m.userData.mat === 'glass') windows(m.geometry, m.matrixWorld); m.material = mat(m.userData.mat); m.castShadow = !small || f !== 'land'; m.receiveShadow = true; if (/^leaf/.test(m.userData.mat)) round(m.geometry); } }); lib[o.name] = o; } progress?.(++got / files.length); }));
}
// leaves are lit as if the whole crown were one soft ball, not as loose cards
function round(g) { g.computeBoundingBox(); const c = g.boundingBox.getCenter(new THREE.Vector3()), h = g.boundingBox.getSize(new THREE.Vector3()), p = g.attributes.position, n = new Float32Array(p.count * 3), v = new THREE.Vector3(); c.y -= h.y * .25; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).sub(c); v.x /= h.x; v.y /= h.y * .8; v.z /= h.z; v.normalize().toArray(n, i * 3); } g.setAttribute('normal', new THREE.BufferAttribute(n, 3)); }
export const has = n => !!lib[n];
/** A copy of a model. swap = { materialName: material } replaces materials on this copy only. */
export function model(n, swap) { const w = new THREE.Group(), c = lib[n].clone(); if (swap) c.traverse(m => { const s = m.isMesh && swap[m.userData.mat]; if (s) m.material = s; }); w.add(c); return w; }
/** Many copies in one draw call per material. */
export function instances(n, matrices, swap) { const w = new THREE.Group(); lib[n].updateMatrixWorld(true); lib[n].traverse(m => { if (!m.isMesh) return; const i = new THREE.InstancedMesh(m.geometry, swap?.[m.userData.mat] || m.material, matrices.length), q = new THREE.Matrix4(); matrices.forEach((x, j) => i.setMatrixAt(j, q.multiplyMatrices(x, m.matrixWorld))); i.castShadow = m.castShadow; i.receiveShadow = true; i.computeBoundingSphere(); w.add(i); }); return w; }
/** Trees: the full model close by, a light one further away. list = { tree1: [Matrix4], tree2: [...] } */
export function forest(list, near = 72, cap = 44) {
  const root = new THREE.Group(), sets = []; for (const n in list) { const all = list[n].map(m => ({ m, x: m.elements[12], z: m.elements[14], d: 0 })), mk = (name, c, sh) => { lib[name].updateMatrixWorld(true); const o = []; lib[name].traverse(q => { if (!q.isMesh) return; const i = new THREE.InstancedMesh(q.geometry, q.material, c); i.castShadow = sh; i.receiveShadow = sh; i.frustumCulled = false; i.count = 0; i.userData.w = q.matrixWorld.clone(); root.add(i); o.push(i); }); return o; }; sets.push({ all, a: mk(n, Math.min(cap, all.length), true), b: mk(n + 'f', all.length, false) }); }
  const q = new THREE.Matrix4(), put = (L, i, m) => { for (const o of L) o.setMatrixAt(i, q.multiplyMatrices(m, o.userData.w)); };
  return { root, update(p) { for (const s of sets) { for (const t of s.all) t.d = Math.hypot(t.x - p.x, t.z - p.z); s.all.sort((a, b) => a.d - b.d); let i = 0, j = 0; for (const t of s.all) { if (t.d < near && i < cap) put(s.a, i++, t.m); else if (t.d < 1300) put(s.b, j++, t.m); } for (const [L, n] of [[s.a, i], [s.b, j]]) for (const o of L) { o.count = n; o.visible = n > 0; o.instanceMatrix.needsUpdate = true; } } } };
}
/** Many different things in as few draw calls as there are materials (GPU batching). Every thing is still left out on its own when it is out of view.
 *  list = [{ n: model, m: Matrix4, swap, tint, far }] */
export function batch(list) {
  const by = new Map(), root = new THREE.Group(), q = new THREE.Matrix4(); for (const it of list) { if (!lib[it.n]) continue; lib[it.n].updateMatrixWorld(true); lib[it.n].traverse(o => { if (!o.isMesh) return; const mt = it.swap?.[o.userData.mat] || o.material, k = mt.uuid; let e = by.get(k); if (!e) by.set(k, e = { mt, geo: new Map(), put: [], v: 0, i: 0 }); if (!e.geo.has(o.geometry)) { e.geo.set(o.geometry, null); e.v += o.geometry.attributes.position.count; e.i += o.geometry.index.count; } e.put.push([o.geometry, q.clone().multiplyMatrices(it.m, o.matrixWorld), it, o.userData.mat]); }); }
  const all = []; for (const e of by.values()) { const b = new THREE.BatchedMesh(e.put.length, e.v, e.i, e.mt); b.sortObjects = false; b.castShadow = b.receiveShadow = true; b.frustumCulled = false; const names = [...new Set([...e.geo.keys()].flatMap(g => Object.keys(g.attributes)))]; for (const g of e.geo.keys()) { // same kind of numbers for every part
      const G = new THREE.BufferGeometry(), n = g.attributes.position.count; G.setIndex(g.index); for (const k of names) { const s = SIZE[k] || 3, a = g.attributes[k], f = new Float32Array(n * s); if (a) for (let i = 0; i < n; i++) for (let c = 0; c < s; c++) f[i * s + c] = a.getComponent(i, c); else if (k === 'color') f.fill(1); G.setAttribute(k, new THREE.BufferAttribute(f, s)); } e.geo.set(g, b.addGeometry(G)); } for (const [g, mx, it, nm] of e.put) { const id = b.addInstance(e.geo.get(g)); b.setMatrixAt(id, mx); if (it.tint && /^(brick|plaster|clap)/.test(nm)) b.setColorAt(id, it.tint); else b.setColorAt(id, WHITE); all.push({ b, id, x: mx.elements[12], z: mx.elements[14], far: Math.min(it.far || 1300, FINE[nm] || 1300), on: true }); } root.add(b); }
  return { root, count: all.length, /** leave out small things that are far away */ cull(p) { for (const o of all) { const on = Math.hypot(o.x - p.x, o.z - p.z) < o.far; if (on !== o.on) { o.on = on; o.b.setVisibleAt(o.id, on); } } } };
}
const WHITE = new THREE.Color(1, 1, 1), SIZE = { uv: 2, win: 4, wseed: 1 }, FINE = { iron: 130, rope: 90, gold: 420, door: 420 };
/** Indoors nothing is wet. */
export const dry = () => { wetU.value = 0; };
export function setNight(k, rain = 0) { wetU.value = rain; roomU.uNightR.value = k; roomU.uDayR.value = 1 - k * .92; for (const m of night.lamp) m.emissiveIntensity = .35 + k * 3; }
export const clothNormal = () => tex('cloth_n');
export const groundTex = () => [tex('sand'), tex('grass'), tex('sand_n'), tex('cobble'), tex('cobble_n')];
