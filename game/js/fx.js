// Smoke, spray, splinters and wakes. All particles share one draw call and move on the graphics card.
import * as THREE from '../vendor/three.module.min.js';
import { puffTex, foamTex } from './art.js';
import { seaHeight, seaAt, env } from './sea.js';

/** Particles live on the graphics card. JavaScript writes one line of numbers when a particle is born; the shader works out for itself
 *  where it is at any moment (drag and gravity have an exact formula). So thousands cost no more than one. */
export class Fx {
  constructor(scene, n = 700) {
    this.n = n; this.i = 0; this.t = 0; this.lo = 1e9; this.hi = -1; this.rich = n > 4000 ? 2.6 : 1; const g = this.g = new THREE.BufferGeometry(); this.at = {};
    for (const [k, s] of [['position', 3], ['vel', 4], ['par', 4], ['col', 4], ['born', 1]]) { const b = this.at[k] = new THREE.BufferAttribute(new Float32Array(n * s), s); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, b); } this.at.born.array.fill(-999);
    const m = new THREE.ShaderMaterial({ uniforms: { t: { value: puffTex() }, h: { value: 800 }, uNow: { value: 0 }, uLit: { value: new THREE.Color(1, 1, 1) } }, transparent: true, depthWrite: false,
      vertexShader: `attribute vec4 vel,par,col; attribute float born; uniform float h,uNow; uniform vec3 uLit; varying vec4 c; varying float vR; void main(){ float a=uNow-born, L=vel.w, k=a/max(L,.001); if(a<0.||k>=1.){ gl_Position=vec4(2.,2.,2.,1.); gl_PointSize=0.; c=vec4(0.); return; }
        float d=max(par.w,.02), e=(1.-exp(-d*a))/d; vec3 p=position+vel.xyz*e; p.y+=-par.z/d*a+par.z/d*e; vec4 q=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*q; gl_PointSize=min(mix(par.x,par.y,sqrt(k))*h/max(-q.z,.3),h*.8);
        float glow=step(1.3,max(col.r,max(col.g,col.b))); c=vec4(col.rgb*mix(uLit,vec3(1.),glow),col.a*(1.-k*k)*smoothstep(.2,1.4,-q.z)); vR=fract(born*37.13+position.x)*6.283; }`,
      fragmentShader: 'uniform sampler2D t; varying vec4 c; varying float vR; void main(){ vec2 u=gl_PointCoord-.5; float s=sin(vR),o=cos(vR); u=mat2(o,-s,s,o)*u+.5; float a=texture2D(t,u).a*c.a; if(a<.01) discard; gl_FragColor=vec4(c.rgb,a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    this.p = new THREE.Points(g, m); this.p.frustumCulled = false; this.p.renderOrder = 5; this.p.layers.set(1); scene.add(this.p); this.m = m;
  }
  add(x, y, z, vx, vy, vz, life, s0, s1, c, a, grav = 0, drag = 1) { const i = this.i = (this.i + 1) % this.n, A = this.at; A.position.setXYZ(i, x, y, z); A.vel.setXYZW(i, vx, vy, vz, life); A.par.setXYZW(i, s0, s1, grav, drag); A.col.setXYZW(i, c[0], c[1], c[2], a); A.born.setX(i, this.t); this.lo = Math.min(this.lo, i); this.hi = Math.max(this.hi, i); }
  smoke(p, dir, n = 12, s = 1) { n *= this.rich; for (let i = 0; i < n; i++) { const k = 3 + Math.random() * 11, r = () => (Math.random() - .5) * 2.2; this.add(p.x, p.y, p.z, dir.x * k + r(), dir.y * k + r() * .6 + .5, dir.z * k + r(), 1.4 + Math.random() * 1.6, .8 * s, (3 + Math.random() * 2.5) * s, [.92, .90, .85], .75, -.25, 2.6); } for (let i = 0; i < 5; i++) this.add(p.x, p.y, p.z, dir.x * (8 + i * 5), dir.y * 8, dir.z * (8 + i * 5), .11, 1.4 * s, .7 * s, [3.6, 1.9, .6], 1); }
  splash(x, z, s = 1) { const y = seaHeight(x, z); for (let i = 0; i < 20 * s * this.rich; i++) { const a = Math.random() * 6.28, k = Math.random() * 2.2 * s; this.add(x, y, z, Math.cos(a) * k, (4 + Math.random() * 7) * s, Math.sin(a) * k, .9 + Math.random() * .6, .5 * s, 1.5 * s, [.92, .97, 1], .8, 11, .3); } }
  bow(s, k) { // spray thrown up by the bow, blown back over the deck
    const w = s.speed * .55; for (let i = 0; i < 34 * k * this.rich; i++) { const q = Math.random() < .5 ? 1 : -1, a = s.toWorld(q * s.d.B * (.06 + Math.random() * .24), 0, s.d.L * (.36 + Math.random() * .1)), out = 1.5 + Math.random() * 3.5, c = Math.cos(s.yaw), n = Math.sin(s.yaw); this.add(a.x, seaHeight(a.x, a.z) + .2, a.z, c * q * out + n * w, (3.2 + Math.random() * 5.2) * (.7 + k * .3), -n * q * out + c * w, .9 + Math.random() * .7, .5, 2.2 + Math.random() * 1.6, [.93, .97, 1], .55, 9.5, .5); }
  }
  wood(p, n = 16) { n *= this.rich; for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, k = 2 + Math.random() * 6; this.add(p.x, p.y, p.z, Math.cos(a) * k, 2 + Math.random() * 6, Math.sin(a) * k, 1.1 + Math.random() * .7, .25 + Math.random() * .3, .2, [.42, .25, .12], 1, 10, .3); } for (let i = 0; i < 6; i++) this.add(p.x, p.y, p.z, (Math.random() - .5) * 3, 1 + Math.random() * 2, (Math.random() - .5) * 3, 1.2, .7, 2.6, [.45, .40, .34], .6, -.3, 2); }
  sand(x, y, z) { for (let i = 0; i < 12; i++) { const a = Math.random() * 6.28, k = .6 + Math.random() * 1.8; this.add(x, y + .1, z, Math.cos(a) * k, 1.6 + Math.random() * 2.4, Math.sin(a) * k, .7, .14, .3, [.72, .58, .36], .95, 9, .5); } }
  glint(x, y, z) { for (let i = 0; i < 26; i++) { const a = Math.random() * 6.28, k = .4 + Math.random() * 1.8; this.add(x, y + .3, z, Math.cos(a) * k, 1.2 + Math.random() * 2.8, Math.sin(a) * k, 1 + Math.random(), .12, .05, [2.6, 1.9, .7], 1, 2.2, .8); } }
  /** Spray torn off the tops of breaking waves: only where the Jacobian says the water folds over. */
  spindrift(cam, dt) { const n = Math.min(60, (env.storm * 1500 + 260 * Math.max(0, env.amp - 1.5)) * dt * (this.rich > 1 ? 1 : .3)); for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, r = 6 + Math.random() ** 1.5 * 90, x = cam.x + Math.cos(a) * r, z = cam.z + Math.sin(a) * r, w = seaAt(x, z); if (w.j > .70 || w.h < .3) continue; const k = 5 + env.storm * 7, sx = Math.sin(env.windA), cz = Math.cos(env.windA); this.add(x, w.h + .1, z, sx * k + Math.random() * 2 - 1, 1 + Math.random() * 2.2, cz * k + Math.random() * 2 - 1, .6 + Math.random() * .9, .25, 1.6 + Math.random() * 1.6, [.90, .95, 1], .30, 5, .7); } }
  update(dt, h) {
    this.t += dt; const U = this.m.uniforms, l = (1 - env.night * .80) * (1 - env.storm * .38) + env.flash * .6; U.h.value = h; U.uNow.value = this.t; U.uLit.value.setRGB(l, l * (1 - env.night * .02), l * (1 + env.night * .15)); if (this.hi < 0) return;
    for (const k in this.at) { const b = this.at[k]; b.clearUpdateRanges(); b.addUpdateRange(this.lo * b.itemSize, (this.hi - this.lo + 1) * b.itemSize); b.needsUpdate = true; } this.lo = 1e9; this.hi = -1;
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
