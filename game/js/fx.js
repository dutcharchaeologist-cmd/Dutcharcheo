// Smoke, spray, splinters and wakes. All particles share one draw call.
import * as THREE from '../vendor/three.module.min.js';
import { puffTex, foamTex } from './art.js';
import { seaHeight, env } from './sea.js';

export class Fx {
  constructor(scene, n = 700) {
    this.n = n; this.i = 0; this.a = Array.from({ length: n }, () => ({ life: 0 })); const g = this.g = new THREE.BufferGeometry();
    for (const [k, s] of [['position', 3], ['col', 4], ['size', 1]]) { const b = new THREE.BufferAttribute(new Float32Array(n * s), s); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, b); }
    const m = new THREE.ShaderMaterial({ uniforms: { t: { value: puffTex() }, h: { value: 800 } }, transparent: true, depthWrite: false,
      vertexShader: 'attribute vec4 col; attribute float size; uniform float h; varying vec4 c; void main(){ c=col; vec4 p=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*p; gl_PointSize=min(size*h/max(-p.z,.3),h*.8); }',
      fragmentShader: 'uniform sampler2D t; varying vec4 c; void main(){ float a=texture2D(t,gl_PointCoord).a*c.a; if(a<.01) discard; gl_FragColor=vec4(c.rgb,a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    this.p = new THREE.Points(g, m); this.p.frustumCulled = false; this.p.renderOrder = 5; this.p.layers.set(1); scene.add(this.p); this.m = m;
  }
  add(x, y, z, vx, vy, vz, life, s0, s1, c, a, grav = 0, drag = 1) { const p = this.a[this.i = (this.i + 1) % this.n]; Object.assign(p, { x, y, z, vx, vy, vz, life, max: life, s0, s1, c, a, grav, drag }); }
  smoke(p, dir, n = 12, s = 1) { for (let i = 0; i < n; i++) { const k = 3 + Math.random() * 11, r = () => (Math.random() - .5) * 2.2; this.add(p.x, p.y, p.z, dir.x * k + r(), dir.y * k + r() * .6 + .5, dir.z * k + r(), 1.4 + Math.random() * 1.6, .8 * s, (3 + Math.random() * 2.5) * s, [.92, .90, .85], .75, -.25, 2.6); } for (let i = 0; i < 5; i++) this.add(p.x, p.y, p.z, dir.x * (8 + i * 5), dir.y * 8, dir.z * (8 + i * 5), .11, 1.4 * s, .7 * s, [3.6, 1.9, .6], 1); }
  splash(x, z, s = 1) { const y = seaHeight(x, z); for (let i = 0; i < 20 * s; i++) { const a = Math.random() * 6.28, k = Math.random() * 2.2 * s; this.add(x, y, z, Math.cos(a) * k, (4 + Math.random() * 7) * s, Math.sin(a) * k, .9 + Math.random() * .6, .5 * s, 1.5 * s, [.92, .97, 1], .8, 11, .3); } }
  bow(s, k) { // spray thrown up by the bow, blown back over the deck
    const w = s.speed * .55; for (let i = 0; i < 34 * k; i++) { const q = Math.random() < .5 ? 1 : -1, a = s.toWorld(q * s.d.B * (.06 + Math.random() * .24), 0, s.d.L * (.36 + Math.random() * .1)), out = 1.5 + Math.random() * 3.5, c = Math.cos(s.yaw), n = Math.sin(s.yaw); this.add(a.x, seaHeight(a.x, a.z) + .2, a.z, c * q * out + n * w, (3.2 + Math.random() * 5.2) * (.7 + k * .3), -n * q * out + c * w, .9 + Math.random() * .7, .5, 2.2 + Math.random() * 1.6, [.93, .97, 1], .55, 9.5, .5); }
  }
  wood(p, n = 16) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, k = 2 + Math.random() * 6; this.add(p.x, p.y, p.z, Math.cos(a) * k, 2 + Math.random() * 6, Math.sin(a) * k, 1.1 + Math.random() * .7, .25 + Math.random() * .3, .2, [.42, .25, .12], 1, 10, .3); } for (let i = 0; i < 6; i++) this.add(p.x, p.y, p.z, (Math.random() - .5) * 3, 1 + Math.random() * 2, (Math.random() - .5) * 3, 1.2, .7, 2.6, [.45, .40, .34], .6, -.3, 2); }
  sand(x, y, z) { for (let i = 0; i < 12; i++) { const a = Math.random() * 6.28, k = .6 + Math.random() * 1.8; this.add(x, y + .1, z, Math.cos(a) * k, 1.6 + Math.random() * 2.4, Math.sin(a) * k, .7, .14, .3, [.72, .58, .36], .95, 9, .5); } }
  glint(x, y, z) { for (let i = 0; i < 26; i++) { const a = Math.random() * 6.28, k = .4 + Math.random() * 1.8; this.add(x, y + .3, z, Math.cos(a) * k, 1.2 + Math.random() * 2.8, Math.sin(a) * k, 1 + Math.random(), .12, .05, [2.6, 1.9, .7], 1, 2.2, .8); } }
  update(dt, h) {
    this.m.uniforms.h.value = h; const { position: P, col: C, size: S } = this.g.attributes;
    this.a.forEach((p, i) => { if (p.life <= 0) { S.array[i] = 0; C.array[i * 4 + 3] = 0; return; } p.life -= dt; const q = Math.exp(-p.drag * dt); p.vx *= q; p.vz *= q; p.vy = p.vy * q - p.grav * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; const k = 1 - Math.max(0, p.life) / p.max; P.setXYZ(i, p.x, p.y, p.z); C.setXYZW(i, ...p.c, p.a * (1 - k * k)); S.array[i] = p.s0 + (p.s1 - p.s0) * Math.sqrt(k); });
    P.needsUpdate = C.needsUpdate = S.needsUpdate = true;
  }
}

export class Wake { // foam ribbon behind a ship
  constructor(scene, w) { const N = this.N = 44, g = this.g = new THREE.BufferGeometry(); this.w = w; this.pts = []; this.acc = 0; this.v = 0; this.pos = new Float32Array(N * 3 * 3); this.col = new Float32Array(N * 3 * 4).fill(1); this.uv = new Float32Array(N * 3 * 2); const ix = []; for (let i = 0; i < N - 1; i++) for (let k = 0; k < 2; k++) { const a = i * 3 + k; ix.push(a, a + 1, a + 3, a + 1, a + 4, a + 3); } g.setIndex(ix); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(this.col, 4)); g.setAttribute('uv', new THREE.BufferAttribute(this.uv, 2)); this.m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: foamTex(), vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 })); const n = new Float32Array(N * 9); for (let i = 1; i < n.length; i += 3) n[i] = 1; g.setAttribute('normal', new THREE.BufferAttribute(n, 3)); this.m.frustumCulled = false; this.m.renderOrder = 2; this.m.layers.set(1); scene.add(this.m); }
  update(dt, x, z, yaw, speed, L) {
    const sx = x - Math.sin(yaw) * L * .44, sz = z - Math.cos(yaw) * L * .44; if (Math.hypot(sx - (this.lx ?? sx), sz - (this.lz ?? sz)) > 12) this.pts.length = 0; this.lx = sx; this.lz = sz; this.acc += Math.abs(speed) * dt; for (const p of this.pts) p.t += dt;
    if (this.acc > 2.2 || !this.pts.length) { this.acc = 0; this.v += .16; this.pts.unshift({ x: sx, z: sz, dx: Math.cos(yaw), dz: -Math.sin(yaw), t: 0, k: Math.min(1, Math.abs(speed) / 9), v: this.v }); if (this.pts.length > this.N - 1) this.pts.pop(); }
    const all = [{ x: sx, z: sz, dx: Math.cos(yaw), dz: -Math.sin(yaw), t: 0, k: Math.min(1, Math.abs(speed) / 9), v: this.v + this.acc * .07 }, ...this.pts];
    for (let i = 0; i < this.N; i++) { const p = all[Math.min(i, all.length - 1)], w = this.w * (.42 + p.t * .16), a = i >= all.length ? 0 : p.k * Math.max(0, 1 - p.t / 9) * .85; for (let k = 0; k < 3; k++) { const q = i * 3 + k, s = (k - 1) * w, X = p.x + p.dx * s, Z = p.z + p.dz * s; this.pos[q * 3] = X; this.pos[q * 3 + 1] = seaHeight(X, Z) + .1; this.pos[q * 3 + 2] = Z; this.col[q * 4 + 3] = a; this.uv[q * 2] = k / 2; this.uv[q * 2 + 1] = p.v; } }
    this.m.material.color.setScalar(.92 - env.night * .72); for (const k of ['position', 'color', 'uv']) this.g.attributes[k].needsUpdate = true;
  }
  drop() { this.m.parent?.remove(this.m); this.g.dispose(); }
}
