// Loads the Blender models (assets/*.glb) and dresses them in materials.
// The models carry baked shadow in their vertex colours; colour and texture are set here, so cosmetics can change them.
import * as THREE from '../vendor/three.module.min.js';
import { GLTFLoader } from '../vendor/GLTFLoader.js';

const base = new URL('../assets/', import.meta.url), T = {}, lib = {}, S = THREE.MeshStandardMaterial;
export const night = { glass: [], lamp: [] };
let small = false;
function tex(n) { if (T[n]) return T[n]; const t = new THREE.TextureLoader().load(new URL(`tex/${n}.webp`, base).href); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = small ? 2 : 6; if (!n.endsWith('_n')) t.colorSpace = THREE.SRGBColorSpace; return T[n] = t; }
// name: [colour, texture, roughness, metalness, normal strength]
const M = {
  oak: ['#b57f4b', 'wood', .74, 0, 1], bottom: ['#d3c7a2', 'wood', .8, 0, .7], dark: ['#3a2c22', 'wood', .62, 0, .8], paint: ['#2f5d46', 'wood', .55, 0, .5], gold: ['#e3a93f', null, .34, .55], deck: ['#d9b988', 'deck', .82, 0, 1], iron: ['#3e4549', null, .46, .6], red: ['#b23224', 'wood', .6, 0, .5], rope: ['#a88a5c', null, .95], spar: ['#b98f60', 'wood', .6, 0, .5], inner: ['#9c4a30', 'wood', .7, 0, .8], white: ['#f3ecdc', null, .7], black: ['#0b0908', null, .9], timber: ['#6b4a30', 'wood', .85, 0, 1],
  steel: ['#aab3b8', null, .42, .35], skin: ['#e2ab86', null, .62], cloth: ['#f3ecdc', 'cloth', .9, 0, .5], coat: ['#2d5a8a', 'cloth', .88, 0, .6], hat: ['#2a2421', 'cloth', .9, 0, .5], hair: ['#6b4327', null, .85], breech: ['#54483a', 'cloth', .9, 0, .5], leather: ['#5e3b25', null, .6], wool: ['#f1eadc', 'cloth', .98, 0, 1], feather: ['#b83224', 'cloth', .85, 0, .4], blackwool: ['#2c2724', null, .95],
  brick: ['#ffffff', 'brick', .9, 0, 1], brick2: ['#e8c3a4', 'brick', .9, 0, 1], brick3: ['#fff6e2', 'brickY', .9, 0, 1], plaster: ['#f6ead0', 'plaster', .92, 0, .7], stone: ['#d9d0bb', 'plaster', .85, 0, 1], tiles: ['#cf6a3f', 'tiles', .72, 0, 1.2], tiles2: ['#5b6a76', 'tiles', .5, .1, 1.2], thatch: ['#b39a70', 'thatch', .98, 0, 1.2], trim: ['#f4ecd9', 'wood', .6, 0, .3], shut: ['#bf2f23', 'wood', .55, 0, .4], door: ['#2f5d46', 'wood', .5, 0, .5], clap: ['#2f5d53', 'wood', .7, 0, .8], moss: ['#76854a', null, .95], sail: ['#efe3c6', 'cloth', .92, 0, 1], signface: ['#ffffff', null, .8]
};
const shared = {};
export function mat(n, colour) {
  const k = n + (colour || ''); if (shared[k]) return shared[k];
  if (n === 'glass') { const m = new S({ color: '#6f8792', roughness: .12, metalness: .35, emissive: '#ffc56a', emissiveIntensity: .1, vertexColors: true }); night.glass.push(m); return shared[k] = m; }
  if (n === 'lamp') { const m = new S({ color: '#ffe2a2', roughness: .4, emissive: '#ffc46b', emissiveIntensity: .5, vertexColors: false }); night.lamp.push(m); return shared[k] = m; }
  const [c, t, r, me = 0, ns = 1] = M[n] || ['#cccccc', null, .8], m = new S({ color: new THREE.Color(colour || c).multiplyScalar(t ? 1.42 : 1.18), roughness: r, metalness: me, vertexColors: true, side: ['cloth', 'hat', 'feather', 'leather', 'sail'].includes(n) ? THREE.DoubleSide : THREE.FrontSide });
  if (t) { m.map = tex(t); if (!small || ['deck', 'brick', 'oak', 'tiles'].includes(n)) { m.normalMap = tex(t + '_n'); m.normalScale.set(ns, -ns); } } return shared[k] = m;
}
// Some hosts do not hand out .glb files to every visitor. Then the same model is read from a .json copy (see blender/to_json.mjs).
async function fetchModel(f) {
  const r = await fetch(new URL(f + '.glb', base)).catch(() => null); if (r?.ok) return r.arrayBuffer();
  const j = await (await fetch(new URL(f + '.json', base))).json(), s = atob(j.glb), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return a.buffer;
}
export async function load(files, progress, low) {
  small = low; const L = new GLTFLoader(); let got = 0;
  await Promise.all(files.map(async f => { const g = await L.parseAsync(await fetchModel(f), ''); for (const o of [...g.scene.children]) { o.traverse(m => { if (m.isMesh) { m.userData.mat = m.material.name; m.material = mat(m.userData.mat); m.castShadow = !small || f !== 'land'; m.receiveShadow = true; } }); lib[o.name] = o; } progress?.(++got / files.length); }));
}
export const has = n => !!lib[n];
/** A copy of a model. swap = { materialName: material } replaces materials on this copy only. */
export function model(n, swap) { const w = new THREE.Group(), c = lib[n].clone(); if (swap) c.traverse(m => { const s = m.isMesh && swap[m.userData.mat]; if (s) m.material = s; }); w.add(c); return w; }
/** Many copies in one draw call per material. */
export function instances(n, matrices, swap) { const w = new THREE.Group(); lib[n].updateMatrixWorld(true); lib[n].traverse(m => { if (!m.isMesh) return; const i = new THREE.InstancedMesh(m.geometry, swap?.[m.userData.mat] || m.material, matrices.length), q = new THREE.Matrix4(); matrices.forEach((x, j) => i.setMatrixAt(j, q.multiplyMatrices(x, m.matrixWorld))); i.castShadow = m.castShadow; i.receiveShadow = true; i.computeBoundingSphere(); w.add(i); }); return w; }
export function setNight(k) { for (const m of night.glass) m.emissiveIntensity = .06 + k * 1.5; for (const m of night.lamp) m.emissiveIntensity = .35 + k * 3; }
export const groundTex = () => [tex('sand'), tex('grass'), tex('sand_n'), tex('cobble'), tex('cobble_n')];
