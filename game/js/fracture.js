// Splinters: the pieces that Voronoi fracture (voronoi.js) breaks out of hulls, barrels and crates.
import * as THREE from '../vendor/three.module.min.js';
import { bob, env } from './sea.js';
import { terrainH } from './world.js';
import { cells } from './voronoi.js';

function prism(pts, at, t) { // outline -> thin plank with thickness t, centred on its own point
  const v = [], n = pts.length, P = (i, z) => [pts[i % n][0] - at[0], pts[i % n][1] - at[1], z], tri = (a, b, c) => v.push(...a, ...b, ...c); for (let i = 1; i < n - 1; i++) { tri(P(0, t), P(i, t), P(i + 1, t)); tri(P(0, -t), P(i + 1, -t), P(i, -t)); } for (let i = 0; i < n; i++) { tri(P(i, t), P(i, -t), P(i + 1, -t)); tri(P(i, t), P(i + 1, -t), P(i + 1, t)); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.computeVertexNormals(); const uv = []; for (let i = 0; i < v.length; i += 3) uv.push((v[i] + at[0]) * .5, (v[i + 1] + v[i + 2] + at[1]) * .5); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); return g;
}
/** Splinters: one draw call for all of them. They fly, tumble, float and slowly sink. */
export class Debris {
  constructor(scene, mat, max = 360) {
    this.max = max; this.live = []; this.kinds = []; const G = []; for (let k = 0; k < 6; k++) for (const c of cells(20.3 + k * 7, 11.1 + k * 3, .75, k * 3)) if (G.length < 44) G.push(prism(c.pts, c.at, .035 + (G.length % 4) * .012)); const verts = G.reduce((s, g) => s + g.attributes.position.count, 0);
    this.b = new THREE.BatchedMesh(max, verts, 0, mat); this.b.castShadow = this.b.receiveShadow = true; this.b.frustumCulled = false; this.b.perObjectFrustumCulled = false; this.b.sortObjects = false; this.b.layers.set(1); for (const g of G) this.kinds.push(this.b.addGeometry(g)); this.slots = []; const M = new THREE.Matrix4().makeScale(0, 0, 0); for (let i = 0; i < max; i++) { const id = this.b.addInstance(this.kinds[i % this.kinds.length]); this.b.setMatrixAt(id, M); this.b.setVisibleAt(id, false); this.slots.push(id); } this.i = 0; scene.add(this.b); this.g = G;
  }
  /** n pieces from p, thrown along dir. size = scale. */
  burst(p, dir, n, speed = 6, size = 1, spread = .8) { for (let i = 0; i < n; i++) { const id = this.slots[this.i = (this.i + 1) % this.max], r = () => (Math.random() - .5) * 2, v = speed * (.35 + Math.random() * .9); const o = this.live.find(q => q.id === id) || {}; if (!o.id && o.id !== 0) this.live.push(o); Object.assign(o, { id, x: p.x + r() * .3 * size, y: p.y + r() * .3 * size, z: p.z + r() * .3 * size, vx: dir.x * v + r() * v * spread, vy: dir.y * v + (1 + Math.random() * 3.5) * Math.min(1.4, speed / 5), vz: dir.z * v + r() * v * spread, q: new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 3, r() * 3, r() * 3)), w: new THREE.Vector3(r() * 9, r() * 9, r() * 9), s: size * (.55 + Math.random() * .75), t: 0, wet: false, tx: 0, tz: 0, life: 15 + Math.random() * 14 }); this.b.setVisibleAt(id, true); this.b.setGeometryIdAt(id, this.kinds[Math.random() * this.kinds.length | 0]); } }
  update(dt, splash) {
    for (const o of this.live) { o.t += dt; if (!o.wet) { o.vy -= 9.8 * dt; o.x += o.vx * dt; o.y += o.vy * dt; o.z += o.vz * dt; const a = o.w.length() * dt; if (a > 0) o.q.premultiply(Q.setFromAxisAngle(A.copy(o.w).normalize(), a)); if (o.y < 3.5) { const g = terrainH(o.x, o.z); if (g > .1 && o.y < g + .04) { o.y = g + .04; o.vx *= .5; o.vz *= .5; o.vy = Math.abs(o.vy) > 1.5 ? -o.vy * .25 : 0; o.w.multiplyScalar(.4); } else if (g <= .1) { const y0 = o.y; const w = bob(P0.set(o.x, o.y, o.z), 0, .2); if (y0 < w.h) { o.wet = true; o.vy *= .15; if (o.s > .7) splash?.(o.x, o.z, .12); } } } }
      else { o.life -= dt; const f = Math.exp(-dt * 1.4); o.vx *= f; o.vz *= f; o.x += o.vx * dt; o.z += o.vz * dt; bob(o, dt, .16); if (o.life < 4) o.y -= (4 - o.life) * dt * .35; Q.setFromEuler(E.set(o.tx - Math.PI / 2, 0, o.tz)); o.q.slerp(Q, Math.min(1, dt * 1.6)); }
      const gone = o.life < 0 || o.t > 60; M4.compose(A.set(o.x, o.y, o.z), o.q, B.setScalar(gone ? 0 : o.s)); this.b.setMatrixAt(o.id, M4); if (gone) { this.b.setVisibleAt(o.id, false); o.dead = true; } } if (this.live.some(o => o.dead)) this.live = this.live.filter(o => !o.dead); this.b.visible = this.live.length > 0;
  }
}
const Q = new THREE.Quaternion(), A = new THREE.Vector3(), B = new THREE.Vector3(), M4 = new THREE.Matrix4(), E = new THREE.Euler(0, 0, 0, 'YXZ'), P0 = Object.assign(new THREE.Vector3(), { vy: 0 });
