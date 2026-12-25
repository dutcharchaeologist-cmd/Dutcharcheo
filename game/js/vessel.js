// How ships sail, take on water, fight and sink.
import * as THREE from '../vendor/three.module.min.js';
import { SHIPS } from './data.js';
import { buildShip } from './ships.js';
import { env, seaHeight } from './sea.js';
import { terrainH, JETTY, jettyPoint } from './world.js';
import { Wake } from './fx.js';
import { Crew } from './people.js';
import { holeTex } from './art.js';

const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
export const wrap = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; };
const POLAR = up => [[0, .88], [.75, 1], [1.57, .86], [2.2, .6], [2.75, up], [3.15, up * .75]];
export const G = 9.8, V0 = 60;
export function elevation(R, dy = 0) { return .5 * Math.asin(clamp(G * R / (V0 * V0), 0, .98)) + Math.atan2(dy, Math.max(R, 1)); }

export class Vessel {
  constructor(scene, type, look, foe = false) { Object.assign(this, { scene, type, foe, d: SHIPS[type], x: 0, z: 0, y: 0, yaw: 0, speed: 0, sail: 0, sailNow: 0, steer: 0, rudder: 0, anchor: true, water: 0, pitch: 0, roll: 0, sinking: 0, dead: false, grounded: 0, hp: SHIPS[type].hp, fixT: 0, capSpin: 0, pumpT: 0, hold: [] }); this.dress(look); this.wake = new Wake(scene, this.d.B); }
  dress(look) { const open = this.m?.holes.map(h => h.open); this.m?.group.parent?.remove(this.m.group); this.look = look; this.m = buildShip(this.type, look, this.foe); this.H = this.m.H; this.crew = new Crew(this.m, this.foe, Vessel.many, this.foe ? undefined : this.skipper); this.scars = []; this.m.tear.value = this.tear || 0; this.scene.add(this.m.group); open?.forEach((o, i) => { if (this.m.holes[i]) this.setHole(i, o); }); this.pose(0); }
  drop() { this.m.group.parent?.remove(this.m.group); this.wake.drop(); }
  setHole(i, o) { const h = this.m.holes[i]; h.open = o; h.mesh.visible = o; }
  /** A cannonball leaves a mark on the outside of the hull and tears the sails. */
  scar(p) { const l = this.m.group.worldToLocal(p.clone()), d = this.d, z = clamp(l.z, -d.L * .42, d.L * .36), s = l.x < 0 ? -1 : 1, y = clamp(l.y, .35, this.H.sheer(clamp(z / d.L + .5, .02, .98)) - .3), k = .75 + Math.random() * .5, m = new THREE.Mesh(SCAR, SCARM ||= new THREE.MeshLambertMaterial({ map: holeTex(), transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); m.scale.set(k, k * .8, 1); m.position.set(s * (this.H.half(z, y) + .07), y, z); m.rotation.set(0, s * Math.PI / 2 + s * Math.atan2(this.H.half(z - .5, y) - this.H.half(z + .5, y), 1) * -1, Math.random() * .6 - .3); this.m.body.add(m); this.scars.push(m); if (this.scars.length > 14) this.scars.shift().removeFromParent(); }
  rip(k) { this.tear = clamp((this.tear || 0) + k, 0, 1); }
  mend() { this.tear = 0; for (const m of this.scars) m.removeFromParent(); this.scars = []; }
  get leaks() { return this.m.holes.filter(h => h.open).length; }
  wind() { const r = Math.abs(wrap(this.yaw - env.windA)), P = POLAR(this.d.up); let i = 0; while (i < P.length - 2 && r > P[i + 1][0]) i++; return lerp(P[i][1], P[i + 1][1], clamp((r - P[i][0]) / (P[i + 1][0] - P[i][0]), 0, 1)); }
  toWorld(x, y, z, out = new THREE.Vector3()) { return this.m.group.localToWorld(out.set(x, y, z)); }
  toLocal(x, z) { const dx = x - this.x, dz = z - this.z, s = Math.sin(this.yaw), c = Math.cos(this.yaw); return [dx * c - dz * s, dx * s + dz * c]; }
  hullDist(x, z) { const [a, b] = this.toLocal(x, z); return Math.hypot(Math.max(0, Math.abs(a) - this.d.B / 2), Math.max(0, Math.abs(b) - this.d.L / 2)); }

  update(dt, cb = {}) {
    const d = this.d;
    if (this.sinking) { this.sinking += dt; this.sail = 0; this.speed *= 1 - dt * .5; if (this.sinking > 11) this.dead = true; }
    this.sailNow += clamp(this.sail - this.sailNow, -dt * .45, dt * .38); const wf = this.wind();
    const want = this.anchor ? 0 : d.speed * this.sailNow * wf * env.windS * (1 - .6 * this.water) * (1 - .18 * (this.tear || 0)); this.m.tear.value += ((this.tear || 0) - this.m.tear.value) * Math.min(1, dt * 6); this.speed += (want - this.speed) * (this.anchor ? 1.3 : want > this.speed ? d.accel : d.accel * .6) * dt;
    this.rudder += (this.steer - this.rudder) * Math.min(1, dt * 2.6); if (!this.anchor && !this.sinking) this.yaw -= this.rudder * d.turn * (.18 + .82 * clamp(Math.abs(this.speed) / 6, 0, 1)) * dt; this.yaw = wrap(this.yaw);
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw); this.x += s * this.speed * dt; this.z += c * this.speed * dt;
    // running aground, and fenders against the jetty
    if (!this.sinking) { let nx = 0, nz = 0; for (const [a, b] of [[0, .46], [0, -.42], [.42, .1], [-.42, .1], [0, 0]]) { const px = this.x + s * b * d.L + c * a * d.B, pz = this.z + c * b * d.L - s * a * d.B, h = terrainH(px, pz); if (h > -d.draft * .85) { nx += terrainH(px - 3, pz) - terrainH(px + 3, pz); nz += terrainH(px, pz - 3) - terrainH(px, pz + 3); } }
      for (let a = 0; a < JETTY.len; a += 3) for (const q of a > JETTY.len - 5 ? [-4.5, 0, 4.5] : [0]) { const [px, pz] = jettyPoint(a, q), [lx, lz] = this.toLocal(px, pz), r = 1.4; if (Math.abs(lx) < d.B / 2 + r && Math.abs(lz) < d.L / 2 + r) { const e = this.x - px, f = this.z - pz, n = Math.hypot(e, f) || 1; nx += e / n; nz += f / n; } }
      const n = Math.hypot(nx, nz); if (n > .001) { const hard = Math.abs(this.speed); if (!this.grounded && hard > 1.5) { cb.ground?.(hard); } this.grounded = 1; this.x += nx / n * 5 * dt; this.z += nz / n * 5 * dt; this.speed *= Math.exp(-dt * 4.5); } else this.grounded = Math.max(0, this.grounded - dt * .5); }
    if (!this.foe) { // leaks, crew helping out
      // too much sail in a storm: the sea comes over the rail faster than the crew can pump
      this.swamp = env.storm > .5 && !this.anchor && !this.sinking && this.sail > .5 ? (this.sail - .3) * .0135 : 0;
      this.water = clamp(this.water + this.swamp * dt + this.leaks * .0056 * dt - (this.leaks || this.swamp ? .0016 : .012) * d.crew * dt * .6, 0, 1); if (this.leaks) { this.fixT += dt * d.crew; if (this.fixT > 26) { this.fixT = 0; const i = this.m.holes.findIndex(h => h.open); if (i >= 0) { this.setHole(i, false); cb.fixed?.(); } } } if (this.water >= 1 && !this.sinking) { this.sinking = .01; cb.sunk?.(); } }
    this.pose(dt); this.wake.update(dt, this.x, this.z, this.yaw, this.speed, d.L);
  }

  pose(dt) {
    const d = this.d, m = this.m, s = Math.sin(this.yaw), c = Math.cos(this.yaw), L = d.L * .36, B = d.B * .45, t = env.t;
    const hb = seaHeight(this.x + s * L, this.z + c * L), ha = seaHeight(this.x - s * L, this.z - c * L), hp = seaHeight(this.x + c * B, this.z - s * B), hs = seaHeight(this.x - c * B, this.z + s * B);
    const rel = wrap(env.windA - this.yaw), sk = this.sinking, k = dt ? Math.min(1, dt * 3.6) : 1; let y = (hb + ha + hp + hs) / 4 * .94 - .34 - this.water * .8, p = Math.atan2(ha - hb, L * 2) * .92, r = Math.atan2(hp - hs, B * 2) * .5 - Math.sin(rel) * .075 * this.sailNow + this.rudder * -.045 * clamp(this.speed / 9, 0, 1);
    if (sk) { y -= Math.pow(sk, 1.7) * .22 * (d.L / 20); p -= Math.min(.55, sk * .06); r += Math.min(.5, sk * .05); }
    this.y = lerp(this.y, y, k); this.pitch = lerp(this.pitch, p, k); this.roll = lerp(this.roll, r, k); m.group.position.set(this.x, this.y, this.z);
    // slam: the bow digs into a wave this frame
    const dip = hb - (this.y - Math.sin(this.pitch) * L); this.slam = dt && dip > .72 && this.dip <= .72 && !sk ? 1 : 0; this.dip = dip;
    m.group.rotation.set(this.pitch, this.yaw, this.roll, 'YXZ');
    const wf = this.wind(), sn = this.sailNow, lee = Math.sin(rel) >= 0 ? 1 : -1;
    for (const a of m.sails) { const b = a.b * (.22 + .85 * wf * sn) * (1 + Math.sin(t * 2.1 + a.b * 9) * .05); if (a.sq) a.m.scale.set(1, .05 + .95 * sn, b); else { const q = .06 + .94 * sn; a.m.scale.set(b * lee, q, 1); a.m.position.y = a.top * (1 - q); } }
    for (const b of m.braces) { const w = b.fa ? -lee * lerp(1.15, .14, Math.abs(rel) / Math.PI) * b.k : clamp(rel * .5, -.68, .68); b.g.rotation.y = lerp(b.g.rotation.y, w, dt ? Math.min(1, dt * 1.2) : 1); }
    for (const f of m.flags) f.rotation.y = rel + Math.PI + Math.sin(t * .9 + f.position.y) * .10; m.tm.rotation.z = this.rudder * 3.4;
    this.capSpin *= Math.exp(-dt * 1.2); m.cap.rotation.y += this.capSpin * dt; this.pumpT = Math.max(0, this.pumpT - dt); m.lever.rotation.x = this.pumpT > 0 ? Math.sin(t * 7) * .38 : -.12;
    for (const g of m.cannons) { g.load = Math.max(0, g.load - dt); g.kick *= Math.exp(-dt * 3.2); g.mesh.position.z = -g.kick * .75; }
    m.stern.material.emissiveIntensity = .08 + env.night * .25;
  }
  hitTest(p) { const [x, z] = this.toLocal(p.x, p.z), d = this.d; if (Math.abs(z) > d.L / 2) return false; const y = p.y - this.y, u = clamp(z / d.L + .5, .001, .999); return y > -1.2 && y < this.H.sheer(u) + .35 && Math.abs(x) < this.H.half(z, Math.max(0, y)) + .3; }
}

const SCAR = new THREE.PlaneGeometry(1.1, 1.1); let SCARM;
/** Dutch merchant on a fixed round past the islands. Peaceful, and greets you. */
export class Trader extends Vessel {
  constructor(scene, type, look, route, name) { super(scene, type, look); this.skipper = '#33475a'; this.dress(look); const [x, z] = route[0]; Object.assign(this, { x, z, route, name, n: 1, anchor: false, sail: .75, hello: 0 }); this.yaw = Math.atan2(route[1][0] - x, route[1][1] - z); this.pose(0); }
  think(dt) {
    const g = this.route[this.n]; if (Math.hypot(g[0] - this.x, g[1] - this.z) < 70) this.n = (this.n + 1) % this.route.length; let aim = Math.atan2(g[0] - this.x, g[1] - this.z); this.sail = env.storm > .4 ? .35 : .75; this.hello -= dt;
    const clear = a => { for (const r of [24, 46, 72]) if (terrainH(this.x + Math.sin(a) * r, this.z + Math.cos(a) * r) > -this.d.draft - 1.2) return r; return 99; }; if (clear(this.yaw) < 99) { const l = clear(this.yaw + .8), r = clear(this.yaw - .8); aim = this.yaw + (l >= r ? 1 : -1) * 1.4; }
    this.steer = clamp(wrap(this.yaw - aim) * 1.8, -1, 1);
  }
}

/** Dunkirk privateer: patrols, chases, turns its side towards you and fires. */
export class Foe extends Vessel {
  constructor(scene, type, x, z, name) { super(scene, type, { sail: 'foe', flag: 'burgundy', paint: 'black', stern: 'sun' }, true); Object.assign(this, { x, z, home: [x, z], name, anchor: false, sail: .6, yaw: Math.random() * 6.28, goal: null, seen: false, reload: [3, 3], turnSide: Math.random() < .5 ? 1 : -1 }); }
  think(dt, me, safe, fire) {
    if (this.sinking) return; const dx = me.x - this.x, dz = me.z - this.z, R = Math.hypot(dx, dz), hot = !safe && !me.sinking && R < (env.storm > .5 ? 120 : this.seen ? 330 : 210); let aim; // you can shake them off in a storm
   
    if (hot) { this.first = !this.seen; this.seen = true; const to = Math.atan2(dx, dz); if (R > 95) { aim = Math.atan2(dx + Math.sin(me.yaw) * me.speed * R * .03, dz + Math.cos(me.yaw) * me.speed * R * .03); this.sail = 1; } else { const side = Math.sin(to - this.yaw) >= 0 ? 1 : -1; aim = to - side * (R < 40 ? 2.1 : 1.5); this.sail = R < 45 ? .75 : .85; } }
    else { this.first = this.seen = false; if (!this.goal || Math.hypot(this.goal[0] - this.x, this.goal[1] - this.z) < 45) { const a = Math.random() * 6.28, r = 80 + Math.random() * 190; this.goal = [this.home[0] + Math.cos(a) * r, this.home[1] + Math.sin(a) * r]; } aim = Math.atan2(this.goal[0] - this.x, this.goal[1] - this.z); this.sail = .6; }
    // look ahead for shallows
    const clear = a => { for (const r of [22, 44, 70]) if (terrainH(this.x + Math.sin(a) * r, this.z + Math.cos(a) * r) > -this.d.draft - 1.2) return r; return 99; }; const here = clear(this.yaw); if (here < 99) { const l = clear(this.yaw + .8), r = clear(this.yaw - .8); aim = this.yaw + (l === r ? this.turnSide : l > r ? 1 : -1) * 1.4; if (here < 30) this.sail = .4; if (Math.random() < dt * .3) this.goal = null; }
    this.steer = clamp(wrap(this.yaw - aim) * 1.8, -1, 1);
    this.reload = this.reload.map(r => r - dt); if (hot && R < 165) { const [lx, lz] = this.toLocal(me.x, me.z), i = lx > 0 ? 0 : 1; if (this.reload[i] <= 0 && Math.abs(Math.atan2(lz, Math.abs(lx))) < .42) { this.reload[i] = 7.5 + Math.random() * 3.5; fire(this, i ? -1 : 1, me); } }
  }
}
