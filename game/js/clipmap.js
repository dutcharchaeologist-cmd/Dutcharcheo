// Geometry clipmaps: one square net of points around the camera, then a ring twice as coarse, and another, up to the horizon.
// The rings slide along with you in steps. Heights live in a texture; when a ring moves only the new strips are worked out.
import * as THREE from '../vendor/three.module.min.js';
import { ISLANDS } from './data.js';
import { soil, edge, setGrow, isleRaw, seabed } from './terrain.js';

const O = [0, 0, 0, 0], near = [];
/** Height, green, path and wash at any place: the highest land wins. */
export function landAt(x, z, out) { out[0] = seabed(x, z); out[1] = out[2] = out[3] = 0; for (const i of near) { const dx = x - i.x, dz = z - i.z, R = Math.max(i.rx, i.rz) * 1.62, q = dx * dx + dz * dz; if (q > R * R) { if (q < i.reach * i.reach) out[0] = Math.max(out[0], isleRaw(i, x, z)); continue; } soil(i, x, z, O); if (O[0] > out[0]) { out[0] = O[0]; out[1] = O[1]; out[2] = O[2]; out[3] = O[3]; } } return out; }

export function makeClipmap(scene, material, high) {
  const M = high ? 128 : 64, C = high ? 120 : 56, S0 = high ? .4 : .9, LV = high ? 6 : 5, data = new Float32Array(M * M * 4 * LV), tex = new THREE.DataArrayTexture(data, M, M, LV); tex.type = THREE.FloatType; tex.minFilter = tex.magFilter = THREE.NearestFilter; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.needsUpdate = true; near.push(...ISLANDS);
  const lv = Array.from({ length: LV }, (_, l) => ({ s: S0 * 2 ** l, ox: null, oz: null })), U = { uClip: { value: tex }, uLv: { value: lv.map(() => new THREE.Vector4()) }, uBase: { value: 0 } }, half = C * S0 * 2 ** (LV - 1) / 2;
  const grid = ring => { const cell = [], idx = []; for (let z = 0; z <= C; z++) for (let x = 0; x <= C; x++) cell.push(x, 0, z); const hole = C / 4 - 1; for (let z = 0; z < C; z++) for (let x = 0; x < C; x++) { if (ring && Math.abs(x + .5 - C / 2) < hole && Math.abs(z + .5 - C / 2) < hole) continue; const a = z * (C + 1) + x, b = a + C + 1; (x + z) % 2 ? idx.push(a, b, a + 1, a + 1, b, b + 1) : idx.push(a, b, b + 1, a, b + 1, a + 1); } const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(cell, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(cell.length), 3)); g.setIndex(idx); return g; };
  const meshes = [false, true].map(ring => { const g = grid(ring); g.instanceCount = ring ? LV - 1 : 1; const m = new THREE.Mesh(g, material({ LV, M, C, U: { ...U, uBase: { value: ring ? 1 : 0 } } })); m.frustumCulled = false; m.receiveShadow = true; m.layers.enable(2); scene.add(m); return m; });
  const T = [0, 0, 0, 0], put = (l, X, Z, s) => { landAt(X * s, Z * s, T); const k = (l * M * M + (Z & (M - 1)) * M + (X & (M - 1))) * 4; data[k] = T[0]; data[k + 1] = T[1]; data[k + 2] = T[2]; data[k + 3] = T[3]; };
  return { half, meshes, U, centre: new THREE.Vector2(),
    update(cam) { let any = false; lv.forEach((L, l) => { const s = L.s, ox = Math.floor(cam.x / (2 * s) + .5) * 2 - C / 2, oz = Math.floor(cam.z / (2 * s) + .5) * 2 - C / 2; if (L.ox === ox && L.oz === oz) return; setGrow(Math.min(3.4, s * .95)); const a = ox - 2, b = oz - 2, n = C + 5, pa = L.ox == null ? 1e9 : L.ox - 2, pb = L.ox == null ? 1e9 : L.oz - 2; for (let z = b; z < b + n; z++) for (let x = a; x < a + n; x++) { if (x >= pa && x < pa + n && z >= pb && z < pb + n) { x = pa + n - 1; continue; } put(l, x, z, s); } L.ox = ox; L.oz = oz; U.uLv.value[l].set(ox, oz, s, 0); tex.addLayerUpdate(l); any = true; }); setGrow(0); if (any) tex.needsUpdate = true; const L = lv[LV - 1]; this.centre.set((L.ox + C / 2) * L.s, (L.oz + C / 2) * L.s); }
  };
}
/** Vertex shader part: place, slope and soil from the height texture; near the rim a ring already takes the shape of the next one, so there are no cracks. */
export const clipVert = ({ LV, M, C }) => ({ head: `uniform highp sampler2DArray uClip; uniform vec4 uLv[${LV}]; uniform int uBase; varying vec3 vSoil; varying vec3 vW;
  vec4 cm(ivec2 i,int L){ return texelFetch(uClip,ivec3(i&${M - 1},L),0); }
  vec4 cmo(ivec2 i,int L,float k){ vec4 a=cm(i,L); if(k<=0.) return a; ivec2 o=i&1; return mix(a,(cm(i-o,L)+cm(i+o,L))*.5,k); }`,
  normal: `int cL=uBase+gl_InstanceID; vec4 cl=uLv[cL]; ivec2 ci=ivec2(cl.xy)+ivec2(position.xz); vec2 cq=abs(vec2(position.xz)-${(C / 2).toFixed(1)}); float ck=clamp((max(cq.x,cq.y)-${(C * .40).toFixed(1)})/${(C * .07).toFixed(1)},0.,1.);
  vec4 ct=cmo(ci,cL,ck); float nx=cm(ci-ivec2(1,0),cL).r-cm(ci+ivec2(1,0),cL).r, nz=cm(ci-ivec2(0,1),cL).r-cm(ci+ivec2(0,1),cL).r; vec3 objectNormal=normalize(vec3(nx,2.*cl.z,nz));`,
  begin: 'vec3 transformed=vec3(float(ci.x)*cl.z,ct.r,float(ci.y)*cl.z); vSoil=ct.gba; vW=transformed;' });
