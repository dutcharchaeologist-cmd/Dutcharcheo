// How ships sail, take on water, fight and sink.
import * as THREE from '../vendor/three.module.min.js';
import { SHIPS } from './data.js';
import { buildShip } from './ships.js';
import { env, seaHeight } from './sea.js';
import { terrainH, JETTY, jettyPoint } from './world.js';
import { Wake } from './fx.js';
import { Crew } from './people.js';
import { mat } from './models.js';

const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
export const wrap = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; };
const POLAR = up => [[0, .88], [.75, 1], [1.57, .86], [2.2, .6], [2.75, up], [3.15, up * .75]];
export const G = 9.8, V0 = 60;
export function elevation(R, dy = 0) { return .5 * Math.asin(clamp(G * R / (V0 * V0), 0, .98)) + Math.atan2(dy, Math.max(R, 1)); }

const w1 = [0, 0, 0], g1 = [0, 0, 0];
export class Vessel {
  // k = what a shipyard can improve: factors for speed, turning, reloading and repairs, armor = the chance that a ball bounces off, shot = extra balls on board
  constructor(scene, type, look, foe = false) { Object.assign(this, { scene, type, foe, d: SHIPS[type], x: 0, z: 0, y: 0, yaw: 0, speed: 0, sail: 0, sailNow: 0, steer: 0, rudder: 0, anchor: true, water: 0, pitch: 0, roll: 0, sinking: 0, dead: false, grounded: 0, hp: SHIPS[type].hp, fixT: 0, capSpin: 0, pumpT: 0, hold: [] }); this.k = { speed: 1, turn: 1, reload: 1, armor: 0, fix: 1, shot: 0 }; this.dress(look); this.wake = new Wake(scene, this.d.B); }
  dress(look) { const open = this.m?.holes.map(h => h.open); this.m?.group.parent?.remove(this.m.group); this.look = look; this.m = buildShip(this.type, look, this.foe, Vessel.many); this.H = this.m.H; this.crew = new Crew(this.m, this.foe, Vessel.many, this.foe ? undefined : this.skipper); this.scars = []; this.m.tear.value = this.tear || 0; this.scene.add(this.m.group); open?.forEach((o, i) => { if (this.m.holes[i]) this.setHole(i, o); }); this.pose(0); }
  drop() { this.m.group.parent?.remove(this.m.group); this.wake.drop(); }
  setHole(i, o) { // the leak is a real hole in the side; a repair leaves two planks nailed across
    const h = this.m.holes[i], y = this.m.H.mainY + .42; h.open = o; h.mesh.visible = false; if (h.cut) { h.cut.set(0, 0, 0, 0); h.cut = null; } if (o) { h.cut = this.breach(h.z, y, h.side, .40); return; }
    if (this.scars && this.x !== undefined && this.type) for (const [dy, a] of [[-.13, .07], [.14, -.10]]) { const b = new THREE.Mesh(PLANK, mat('spar')); b.position.set(h.mesh.position.x + h.side * .06, y + dy, h.z); b.rotation.x = a; b.castShadow = true; this.m.body.add(b); this.scars.push(b); } }
  /** A cannonball breaks a hole in the hull. p = place in the world. Returns the side it came from, so splinters can fly. */
  scar(p, r = .30 + Math.random() * .16) { this.m.group.updateMatrixWorld(true); const l = this.m.group.worldToLocal(p.clone()), d = this.d, z = clamp(l.z, -d.L * .42, d.L * .36), s = l.x < 0 ? -1 : 1, y = clamp(l.y, .30, this.H.sheer(clamp(z / d.L + .5, .02, .98)) - .28); this.breach(z, y, s, r); return s; }
  breach(z, y, side, r) { const h = this.m.hurt.uHo.value[this.hn = ((this.hn ?? -1) + 1) % 12]; h.set(z, y, side * r, Math.floor(Math.random() * 90)); return h; }
  rip(k) { this.tear = clamp((this.tear || 0) + k, 0, 1); }
  mend() { this.tear = 0; for (const h of this.m.hurt.uHo.value) h.set(0, 0, 0, 0); for (const m of this.scars) m.removeFromParent(); this.scars = []; for (const q of this.m.holes) if (q.open) this.setHole(this.m.holes.indexOf(q), true); }
  get leaks() { return this.m.holes.filter(h => h.open).length; }
  wind() { const r = Math.abs(wrap(this.yaw - env.windA)), P = POLAR(this.d.up); let i = 0; while (i < P.length - 2 && r > P[i + 1][0]) i++; return lerp(P[i][1], P[i + 1][1], clamp((r - P[i][0]) / (P[i + 1][0] - P[i][0]), 0, 1)); }
  toWorld(x, y, z, out = new THREE.Vector3()) { return this.m.group.localToWorld(out.set(x, y, z)); }
  toLocal(x, z) { const dx = x - this.x, dz = z - this.z, s = Math.sin(this.yaw), c = Math.cos(this.yaw); return [dx * c - dz * s, dx * s + dz * c]; }
  hullDist(x, z) { const [a, b] = this.toLocal(x, z); return Math.hypot(Math.max(0, Math.abs(a) - this.d.B / 2), Math.max(0, Math.abs(b) - this.d.L / 2)); }

  update(dt, cb = {}) {
    const d = this.d;
    if (this.sinking) { this.sinking += dt; this.sail = 0; this.speed *= 1 - dt * .5; if (this.sinking > 11) this.dead = true; }
    this.sailNow += clamp(this.sail - this.sailNow, -dt * .45, dt * .38); const wf = this.wind();
    const want = this.anchor ? 0 : d.speed * this.k.speed * this.sailNow * wf * env.windS * (1 - .6 * this.water) * (1 - .18 * (this.tear || 0)); this.m.tear.value += ((this.tear || 0) - this.m.tear.value) * Math.min(1, dt * 6); this.speed += (want - this.speed) * (this.anchor ? 1.3 : want > this.speed ? d.accel : d.accel * .6) * dt;
    this.rudder += (this.steer - this.rudder) * Math.min(1, dt * 2.6); if (!this.anchor && !this.sinking) this.yaw -= this.rudder * d.turn * this.k.turn * (.18 + .82 * clamp(Math.abs(this.speed) / 6, 0, 1)) * dt; this.yaw = wrap(this.yaw);
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw); this.x += s * this.speed * dt; this.z += c * this.speed * dt;
    // running aground, and fenders against the jetty
    if (!this.sinking) { let nx = 0, nz = 0; for (const [a, b] of [[0, .46], [0, -.42], [.42, .1], [-.42, .1], [0, 0]]) { const px = this.x + s * b * d.L + c * a * d.B, pz = this.z + c * b * d.L - s * a * d.B, h = terrainH(px, pz); if (h > -d.draft * .85) { nx += terrainH(px - 3, pz) - terrainH(px + 3, pz); nz += terrainH(px, pz - 3) - terrainH(px, pz + 3); } }
      for (let a = 0; a < JETTY.len; a += 3) for (const q of a > JETTY.len - 5 ? [-4.5, 0, 4.5] : [0]) { const [px, pz] = jettyPoint(a, q), [lx, lz] = this.toLocal(px, pz), r = 1.4; if (Math.abs(lx) < d.B / 2 + r && Math.abs(lz) < d.L / 2 + r) { const e = this.x - px, f = this.z - pz, n = Math.hypot(e, f) || 1; nx += e / n; nz += f / n; } }
      const n = Math.hypot(nx, nz); if (n > .001) { const hard = Math.abs(this.speed); if (!this.grounded && hard > 1.5) { cb.ground?.(hard); } this.grounded = 1; this.x += nx / n * 5 * dt; this.z += nz / n * 5 * dt; this.speed *= Math.exp(-dt * 4.5); } else this.grounded = Math.max(0, this.grounded - dt * .5); }
    if (!this.foe) { // leaks, crew helping out
      this.water = clamp(this.water + this.leaks * .0056 * dt - (this.leaks ? .0016 : .012) * d.crew * this.k.fix * dt * .6, 0, 1); if (this.leaks) { this.fixT += dt * d.crew * this.k.fix; if (this.fixT > 26) { this.fixT = 0; const i = this.m.holes.findIndex(h => h.open); if (i >= 0) { this.setHole(i, false); cb.fixed?.(); } } } if (this.water >= 1 && !this.sinking) { this.sinking = .01; cb.sunk?.(); } }
    this.pose(dt); this.wake.update(dt, this.x, this.z, this.yaw, this.speed, d.L);
  }

  /** Buoyancy: the hull is cut into 15 columns. Every column that sits deeper than at rest is pushed up, every column that hangs in the air pulls down.
   *  Together they lift, pitch and roll the ship. heel = extra lean from wind and rudder. Returns the water height at the bow. */
  float(dt, heel) {
    const d = this.d, H = this.H, c = Math.cos(this.yaw), s = Math.sin(this.yaw), REST = .34; if (!this.cols || this.cols.t !== this.type) { const P = this.cols = []; P.t = this.type; let zz = 0, xx = 0, W = 0; for (const q of [-.42, -.21, 0, .21, .42]) for (const e of [-.62, 0, .62]) { const hw = H.half(q * d.L, .1), w = hw * (e ? 1 : 1.25), p = { x: e * hw, z: q * d.L, w, h: 0 }; P.push(p); W += w; zz += w * p.z * p.z; xx += w * p.x * p.x; } for (const p of P) { p.lift = p.w / W; p.mz = p.w * p.z / zz; p.mx = p.w * p.x / xx; } this.free = H.sheer(.5) - REST; }
    const P = this.cols; let mean = 0; for (const p of P) { p.h = seaHeight(this.x + c * p.x + s * p.z, this.z - s * p.x + c * p.z, 2); mean += p.lift * p.h; }
    if (!dt || this.by == null) { this.by = mean - REST - this.water * .8; this.bp = this.br = this.vy = this.vp = this.vr = 0; for (const p of P) { this.bp -= p.mz * p.h; this.br += p.mx * p.h * .8; } this.was = mean; return P[13].h; }
    const up = clamp((mean - this.was) / dt, -11, 11), k = 9.8 / (d.draft * .72), n = Math.max(1, Math.ceil(dt / .012)), h = dt / n, w0 = Math.sqrt(k); this.was = mean;
    for (let i = 0; i < n; i++) { let f = -this.water * .8, tp = 0, tr = 0; const sp = Math.sin(this.bp), sr = Math.sin(this.br);
      for (const p of P) { const q = clamp(p.h - (this.by + REST + p.x * sr - p.z * sp), -d.draft, this.free); f += p.lift * q; tp -= p.mz * q; tr += p.mx * q; }
      this.vy += (k * f - 1.15 * w0 * (this.vy - up)) * h; this.vp += (k * .95 * tp - 1.05 * w0 * this.vp) * h; this.vr += (k * .55 * (tr * .72 + heel - this.br * .28) - .62 * w0 * this.vr) * h; this.by += this.vy * h; this.bp += this.vp * h; this.br += this.vr * h; }
    this.bp = clamp(this.bp, -.75, .75); this.br = clamp(this.br, -.7, .7); if (!this.anchor && !this.sinking) this.speed += Math.sin(this.bp) * 1.1 * dt; // down the face of a wave she runs faster
    return P[13].h;
  }

  pose(dt) {
    const d = this.d, m = this.m, t = env.t, rel = wrap(env.windA - this.yaw), sk = this.sinking, L = d.L * .36, hb = this.float(dt, -Math.sin(rel) * .085 * this.sailNow - this.rudder * .05 * clamp(this.speed / 9, 0, 1));
    this.y = this.by; this.pitch = this.bp; this.roll = this.br; if (sk) { this.y -= Math.pow(sk, 1.7) * .22 * (d.L / 20); this.pitch -= Math.min(.55, sk * .06); this.roll += Math.min(.5, sk * .05); } m.group.position.set(this.x, this.y, this.z);
    // slam: the bow digs into a wave this frame
    const dip = hb - (this.y - Math.sin(this.pitch) * L); this.slam = dt && dip > .72 && this.dip <= .72 && !sk ? 1 : 0; this.dip = dip;
    m.group.rotation.set(this.pitch, this.yaw, this.roll, 'YXZ');
    const wf = this.wind(), sn = this.sailNow, lee = Math.sin(rel) >= 0 ? 1 : -1;
    m.hurt.uInv.value.copy(m.body.matrixWorld).invert(); if (Vessel.many) this.canvas(dt, sn, lee); else
    for (const a of m.sails) { const b = a.b * (.22 + .85 * wf * sn) * (1 + Math.sin(t * 2.1 + a.b * 9) * .05); if (a.sq) a.m.scale.set(1, .05 + .95 * sn, b); else { const q = .06 + .94 * sn; a.m.scale.set(b * lee, q, 1); a.m.position.y = a.top * (1 - q); } }
    for (const b of m.braces) { const w = b.fa ? -lee * lerp(1.15, .14, Math.abs(rel) / Math.PI) * b.k : clamp(rel * .5, -.68, .68); b.g.rotation.y = lerp(b.g.rotation.y, w, dt ? Math.min(1, dt * 1.2) : 1); }
    if (!Vessel.many) for (const f of m.flags) f.rotation.y = rel + Math.PI + Math.sin(t * .9 + f.position.y) * .10; m.tm.rotation.z = this.rudder * 3.4;
    this.capSpin *= Math.exp(-dt * 1.2); m.cap.rotation.y += this.capSpin * dt; this.pumpT = Math.max(0, this.pumpT - dt); m.lever.rotation.x = this.pumpT > 0 ? Math.sin(t * 7) * .38 : -.12;
    for (const g of m.cannons) { g.load = Math.max(0, g.load - dt); g.kick *= Math.exp(-dt * 3.2); g.mesh.position.z = -g.kick * .75; }
    m.stern.material.emissiveIntensity = .08 + env.night * .25;
  }
  /** Wind in the cloth of sails and flags: true wind minus the speed of the ship, with gusts. */
  canvas(dt, sn, lee) {
    const m = this.m, cam = Vessel.eye, far = cam ? Math.hypot(cam.x - this.x, cam.z - this.z) : 0; this.cloth = (this.cloth || 0) + dt; if (far > 120 && this.cloth < (far > 300 ? .25 : .066)) return; const h = Math.min(.05, this.cloth); this.cloth = 0; if (!h) return;
    const t = env.t, W = 9.5 * env.windS, gust = 1 + .16 * Math.sin(t * .83 + this.x * .01) + .10 * Math.sin(t * 2.7), a = env.windA + .10 * Math.sin(t * .61) + .05 * Math.sin(t * 2.2), ax = Math.sin(a) * W * gust - Math.sin(this.yaw) * this.speed * .8, az = Math.cos(a) * W * gust - Math.cos(this.yaw) * this.speed * .8, L = (mesh, x, y, z, o) => { const e = mesh.matrixWorld.elements; o[0] = e[0] * x + e[1] * y + e[2] * z; o[1] = e[4] * x + e[5] * y + e[6] * z; o[2] = e[8] * x + e[9] * y + e[10] * z; return o; };
    for (const s of m.sails) { const c = s.cl, len = Math.max(.07, sn), top = s.sq ? 0 : s.top, H = c.home, R = c.rest; for (let i = 1; i < H.length; i += 3) H[i] = top + (R[i] - top) * len; const w = L(s.m, ax, 0, az, w1), g = L(s.m, 0, -1, 0, g1); if (s.sq) { w[2] = Math.max(w[2], W * .55) * 1.05; w[0] *= .5; } else { w[0] = lee * Math.max(Math.abs(w[0]), W * .42); w[2] *= .6; } const k = this.sinking ? .2 : .35 + .65 * sn; c.step(h, w[0] * k, w[1] * k, w[2] * k, g[0], g[1], g[2], len); if (Math.random() < .02) c.sane(); }
    for (const f of m.flags) { const w = L(f, ax, 0, az, w1), g = L(f, 0, -1, 0, g1), q = Math.sin(t * 9 + f.position.y) * .10 + Math.sin(t * 5.3 + f.position.z) * .12; f.cl.step(h, w[0] - w[2] * q, w[1], w[2] + w[0] * q, g[0], g[1], g[2]); if (Math.random() < .02) f.cl.sane(); }
  }
  hitTest(p) { const [x, z] = this.toLocal(p.x, p.z), d = this.d; if (Math.abs(z) > d.L / 2) return false; const y = p.y - this.y, u = clamp(z / d.L + .5, .001, .999); return y > -1.2 && y < this.H.sheer(u) + .35 && Math.abs(x) < this.H.half(z, Math.max(0, y)) + .3; }
}

const PLANK = new THREE.BoxGeometry(.05, .19, 1.25); PLANK.setAttribute('color', new THREE.BufferAttribute(new Float32Array(72).fill(1), 3));
/** Dutch merchant on a fixed round past the islands. Peaceful, and greets you. */
export class Trader extends Vessel {
  constructor(scene, type, look, route, name) { super(scene, type, look); this.skipper = '#33475a'; this.dress(look); const [x, z] = route[0]; Object.assign(this, { x, z, route, name, n: 1, anchor: false, sail: .75, hello: 0 }); this.yaw = Math.atan2(route[1][0] - x, route[1][1] - z); this.pose(0); }
  think(dt) {
    const g = this.route[this.n]; if (Math.hypot(g[0] - this.x, g[1] - this.z) < 70) this.n = (this.n + 1) % this.route.length; let aim = Math.atan2(g[0] - this.x, g[1] - this.z); this.sail = .75; this.hello -= dt;
    const clear = a => { for (const r of [24, 46, 72]) if (terrainH(this.x + Math.sin(a) * r, this.z + Math.cos(a) * r) > -this.d.draft - 1.2) return r; return 99; }; if (clear(this.yaw) < 99) { const l = clear(this.yaw + .8), r = clear(this.yaw - .8); aim = this.yaw + (l >= r ? 1 : -1) * 1.4; }
    this.steer = clamp(wrap(this.yaw - aim) * 1.8, -1, 1);
  }
}

/** Dunkirk privateer: patrols, chases, turns its side towards you and fires. */
export class Foe extends Vessel {
  constructor(scene, type, x, z, name) { super(scene, type, { sail: 'foe', flag: 'burgundy', paint: 'black', stern: 'sun' }, true); Object.assign(this, { x, z, home: [x, z], name, anchor: false, sail: .6, yaw: Math.random() * 6.28, goal: null, seen: false, reload: [3, 3], turnSide: Math.random() < .5 ? 1 : -1 }); }
  think(dt, me, safe, fire) {
    if (this.sinking) return; const dx = me.x - this.x, dz = me.z - this.z, R = Math.hypot(dx, dz), hot = !safe && !this.prize && !me.sinking && R < (env.storm > .5 ? 120 : this.seen ? 330 : 210); let aim; // you can shake them off in a storm
   
    if (hot) { this.first = !this.seen; this.seen = true; const to = Math.atan2(dx, dz); if (R > 95) { aim = Math.atan2(dx + Math.sin(me.yaw) * me.speed * R * .03, dz + Math.cos(me.yaw) * me.speed * R * .03); this.sail = 1; } else { const side = Math.sin(to - this.yaw) >= 0 ? 1 : -1; aim = to - side * (R < 40 ? 2.1 : 1.5); this.sail = R < 45 ? .75 : .85; } }
    else if (this.prize) { this.first = this.seen = false; aim = Math.atan2(-760 - this.x, 520 - this.z); this.sail = .7; if (Math.hypot(-760 - this.x, 520 - this.z) < 90 || R > 650) this.dead = true; } // on her way to Amsterdam with your prize crew
    else { this.first = this.seen = false; if (!this.goal || Math.hypot(this.goal[0] - this.x, this.goal[1] - this.z) < 45) { const a = Math.random() * 6.28, r = 80 + Math.random() * 190; this.goal = [this.home[0] + Math.cos(a) * r, this.home[1] + Math.sin(a) * r]; } aim = Math.atan2(this.goal[0] - this.x, this.goal[1] - this.z); this.sail = .6; }
    if (this.hp < this.d.hp * .5) this.sail = Math.min(this.sail, .42); // shot to pieces: slow enough to board
    // look ahead for shallows
    const clear = a => { for (const r of [22, 44, 70]) if (terrainH(this.x + Math.sin(a) * r, this.z + Math.cos(a) * r) > -this.d.draft - 1.2) return r; return 99; }; const here = clear(this.yaw); if (here < 99) { const l = clear(this.yaw + .8), r = clear(this.yaw - .8); aim = this.yaw + (l === r ? this.turnSide : l > r ? 1 : -1) * 1.4; if (here < 30) this.sail = .4; if (Math.random() < dt * .3) this.goal = null; }
    this.steer = clamp(wrap(this.yaw - aim) * 1.8, -1, 1);
    this.reload = this.reload.map(r => r - dt); if (hot && R < 165) { const [lx, lz] = this.toLocal(me.x, me.z), i = lx > 0 ? 0 : 1; if (this.reload[i] <= 0 && Math.abs(Math.atan2(lz, Math.abs(lx))) < .42) { this.reload[i] = 7.5 + Math.random() * 3.5; fire(this, i ? -1 : 1, me); } }
  }
}
