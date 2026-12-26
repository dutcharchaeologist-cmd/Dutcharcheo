// Boarding: hooks fly over, the ships are pulled together, a plank comes down and you fight on the enemy deck.
// Nobody dies. A beaten privateer drops his sword and kneels; prisoners were worth a ransom.
// All positions of people are in the space of the ship they stand on.
import * as THREE from '../vendor/three.module.min.js';
import { model, mat } from './models.js';
import { env } from './sea.js';
import { inHand } from './people.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, rand = (a, b) => a + Math.random() * (b - a), wrap = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; };
// seconds: how long the sword goes up (your warning), the cut, and the moment he is open
export const SAILOR = { hp: 3, dmg: 13, wind: .68, rest: .85, cool: [.8, 2.0], skill: .34 }, CAPTAIN = { hp: 7, dmg: 18, wind: .56, rest: .70, cool: [.6, 1.5], skill: .52 }, MATE = { hp: 9, dmg: 0, wind: .6, rest: .7, cool: [1.3, 3.0], skill: .5 };
const A = V(0, 0, 0), B = V(0, 0, 0), C = V(0, 0, 0), UP = V(0, 1, 0), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S3 = V(1, 1, 1);

export function arm(h, m) { // a sword in the right hand
  if (!h.blade) { h.blade = model('sword', { steel: mat('blade') }); h.blade.traverse(o => o.layers.set(1)); } h.blade.visible = true; inHand(h, h.blade);
}
export class Boarding {
  /** ctx: scene, P (you), me(), view, sfx, toast, spark(p, n), hurt(dmg, yaw) -> 'hit' | 'parry' | 'perfect', ok(ship, x, z, y, px, pz), won() */
  constructor(ctx, foe) {
    if (!foe) { this.ctx = ctx; this.me = ctx.me(); return; } this.ctx = ctx; this.foe = foe; this.me = ctx.me(); this.t = 0; this.phase = 'throw'; this.looted = false; const me = this.me, [lx, lz] = me.toLocal(foe.x, foe.z); this.sd = lx >= 0 ? 1 : -1; this.dz = clamp(lz, -2, 2); this.fs = foe.toLocal(me.x, me.z)[0] >= 0 ? 1 : -1; this.turn = Math.abs(wrap(foe.yaw - me.yaw)) < Math.PI / 2 ? 0 : Math.PI;
    if (this.turn === 0) this.fs = -this.sd; else this.fs = this.sd; foe.crew.busy = true; foe.steer = 0; me.steer = 0;
    // ropes, hooks and plank
    this.g = new THREE.Group(); ctx.scene.add(this.g); this.ropes = new THREE.InstancedMesh(new THREE.CylinderGeometry(.022, .022, 1, 6).translate(0, .5, 0), new THREE.MeshStandardMaterial({ color: '#a88a5c', roughness: .95 }), 12); this.ropes.frustumCulled = false; this.ropes.castShadow = true;
    const hg = new THREE.TorusGeometry(.10, .016, 6, 10, Math.PI * 1.1); this.hooks = [0, 1, 2].map(() => { const g = new THREE.Group(); for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(hg, new THREE.MeshStandardMaterial({ color: '#4a5054', roughness: .5, metalness: .7 })); m.position.set(Math.cos(i * 2.09) * .10, 0, Math.sin(i * 2.09) * .10); m.rotation.y = -i * 2.09; g.add(m); } this.g.add(g); return g; });
    this.plank = new THREE.Mesh(new THREE.BoxGeometry(.62, .06, 1), mat('deck').clone()); this.plank.material.vertexColors = false; this.plank.castShadow = this.plank.receiveShadow = true; this.plank.visible = false; this.g.add(this.ropes, this.plank); this.g.traverse(o => o.layers.set(1));
    this.chest = model('chest'); const z = foe.H.main.z0 + (foe.type === 'jacht' ? 2.6 : 2.2); this.chest.position.set(foe.H.half(z, foe.H.mainY) * .30 * -this.fs, foe.H.walk(0, z), z); this.chest.rotation.y = .3; foe.m.body.add(this.chest);
    this.plankAt(); this.people();
  }
  plankAt() { // the plank lies amidships, but not on top of a gun
    const f = this.foe, me = this.me; let best = 0, m = -1; for (let z = -me.d.L * .18; z <= me.d.L * .20; z += .3) { const zf = this.turn ? -(z - this.dz) : z - this.dz; let r = 9; for (const c of me.m.cannons) r = Math.min(r, Math.abs(c.z - z)); for (const c of f.m.cannons) r = Math.min(r, Math.abs(c.z - zf)); r = Math.min(r, 1.6) - Math.abs(z) * .04; if (Math.abs(me.H.deckAt(z) - me.H.mainY) > .1 || Math.abs(f.H.deckAt(zf) - f.H.mainY) > .1) continue; if (r > m) { m = r; best = z; } }
    this.pz = best; this.pf = this.turn ? -(best - this.dz) : best - this.dz; const H = f.H; this.land = { x: this.fs * (H.half(this.pf, H.mainY + .3) - .95), z: this.pf, y: H.walk(0, this.pf) }; this.back = { x: this.sd * (me.H.half(best, me.H.mainY + .3) - .95), z: best, y: me.H.walk(0, best) };
  }
  people() {
    const F = this.men = [], foe = this.foe; for (const h of foe.crew.men) F.push(this.fighter(h, 1, SAILOR)); if (foe.crew.cap) { const c = this.fighter(foe.crew.cap, 1, CAPTAIN); c.boss = true; c.st = 'watch'; F.push(c); }
    this.max = Math.min(foe.type === 'jacht' ? 1 : 2, F.length); this.mates = []; const n = { jacht: 1, snauw: 2, spiegel: 3 }[this.me.type]; for (const h of this.me.crew.men.slice(0, n)) { const m = this.fighter(h, -1, MATE); m.st = 'wait'; h.away = true; this.mates.push(m); }
    for (const q of F) arm(q.h); this.total = F.length;
  }
  fighter(h, side, k) { h.fs = 'guard'; h.fu = 0; h.mv = 0; return { h, side, k, hp: k.hp, st: 'guard', t: 0, cool: rand(...k.cool), turn: Math.random() < .5 ? 1 : -1, kx: 0, kz: 0, tgt: null, slot: Math.random() }; }
  get left() { return this.men.filter(m => m.st !== 'dead').length; }

  /** Your sailors jump over after you. */
  land_(n = 0) { for (const m of this.mates) { const h = m.h; this.foe.m.body.add(h.g); const z = this.land.z + (n % 2 ? 1 : -1) * (1.7 + n * .4); n++; h.g.position.set(this.land.x, this.foe.H.walk(this.land.x, z), z); h.deck = this.foe.m; arm(h); m.st = 'guard'; m.t = 0; } this.phase = 'fight'; this.pair(); }
  pair() { // every mate takes on one sailor, the others come for you
    const free = this.men.filter(m => m.st !== 'dead' && !m.boss); for (const m of this.men) m.tgt = 'you'; let i = 0; for (const a of this.mates) { const e = free[free.length - 1 - i]; if (e && free.length - i > 1) { a.tgt = e; e.tgt = a; } else a.tgt = this.men.find(m => m.st !== 'dead') || null; i++; }
  }
  set(m, st) { m.st = st; m.t = 0; m.hit = false; }
  at(m) { if (m === 'you') return this.ctx.P; return m ? m.h.g.position : null; }

  update(dt) {
    const { me, foe, ctx } = this; this.t += dt; const c = Math.cos(me.yaw), s = Math.sin(me.yaw), gap = (me.d.B + foe.d.B) / 2 + .70, gx = me.x + c * this.sd * gap - s * this.dz * -1, gz = me.z - s * this.sd * gap + c * this.dz, pull = this.t < .8 ? 0 : Math.min(1, dt * 1.9);
    for (const b of [me, foe]) { b.speed *= Math.exp(-dt * (this.t < .8 ? .3 : 1.3)); b.sail = 0; b.steer = 0; } if (this.t < .8) { foe.speed = lerp(foe.speed, me.speed, dt * 2); } foe.x += (gx - foe.x) * pull; foe.z += (gz - foe.z) * pull; foe.yaw = wrap(foe.yaw + wrap(me.yaw + this.turn - foe.yaw) * pull);
    this.lines(dt); if (this.phase === 'throw' && this.t > 2.5) { this.phase = 'ready'; ctx.ready(); } if (this.phase === 'throw' || this.phase === 'ready') { for (const m of this.men) this.stand(m, dt); for (const m of this.mates) if (!m.puppet) this.still(m.h, me, dt); return; }
    for (const m of this.men) this.tick(m, dt); for (const m of this.mates) this.tick(m, dt); this.apart(dt);
    if (this.phase === 'fight' && !this.left) { this.phase = 'won'; for (const m of this.mates) this.set(m, 'cheer'); ctx.won(); }
  }
  upright(h, ship) { const r = -ship.roll * .75, p = -ship.pitch * .75, y = h.g.rotation.y; h.g.rotation.z = r * Math.cos(y) + p * Math.sin(y); h.g.rotation.x = p * Math.cos(y) - r * Math.sin(y); }
  still(h, ship, dt) { h.face(this.sd * Math.PI / 2, dt); this.upright(h, ship); h.update(dt, 'idle'); }
  /** Before the plank is down: the enemy gathers opposite you. */
  stand(m, dt) { const h = m.h; if (m.boss) { this.upright(h, this.foe); h.update(dt, 'watch'); return; } const i = this.men.indexOf(m), z = this.land.z + (i - (this.men.length - 2) / 2) * 1.15, x = this.land.x - this.fs * 1.7; h.mv = 0; if (!this.walk(m, x, z, 1.7, dt)) h.face(this.fs * Math.PI / 2, dt); h.fs = 'guard'; h.fu = 0; this.upright(h, this.foe); h.update(dt, 'fight'); }

  /** One step towards (x, z), using the stairs when the deck is higher or lower there. Returns true while moving. */
  walk(m, x, z, sp, dt) {
    const g = m.h.g.position, H = this.foe.H, y0 = H.walk(g.x, g.z), y1 = H.walk(x, z); if (Math.abs(y0 - y1) > .25 || m.stairs) { // decks lie behind each other: take the first stairs on the way
      if (!m.stairs) { const dir = Math.sign(z - g.z) || 1, mid = r => (r.z0 + r.z1) / 2, L = H.ramps.filter(r => dir * (mid(r) - g.z) > -1.2 && dir * (z - mid(r)) > -1.6).sort((a, b) => Math.abs(mid(a) - g.z) - Math.abs(mid(b) - g.z) || Math.abs(a.x - g.x) - Math.abs(b.x - g.x)); if (L[0]) { m.stairs = L[0]; m.up = dir < 0; m.late = 0; } }
      const r = m.stairs; if (r) { m.late += dt; const za = m.up ? r.z1 + .25 : r.z0 - .25, zb = m.up ? r.z0 - .5 : r.z1 + .5, on = Math.abs(g.x - r.x) < H.RW * .6 && (m.up ? g.z < za + .12 : g.z > za - .12); x = r.x; z = on ? zb : za; if ((on && Math.abs(g.z - zb) < .14) || m.late > 9) m.stairs = null; } }
    const dx = x - g.x, dz = z - g.z, d = Math.hypot(dx, dz); if (d < .08) return false; const st = Math.min(d, sp * dt), nx = g.x + dx / d * st, nz = g.z + dz / d * st; let go = false; if (m.stairs || this.ctx.ok(this.foe, nx, nz, g.y, g.x, g.z)) { g.x = nx; g.z = nz; go = true; } else { const sx = -dz / d * m.turn * st, sz = dx / d * m.turn * st; if (this.ctx.ok(this.foe, g.x + sx, g.z + sz, g.y, g.x, g.z)) { g.x += sx; g.z += sz; go = true; } else m.turn *= -1; } g.y = lerp(g.y, H.walk(g.x, g.z), Math.min(1, dt * 12)); const y = m.h.g.rotation.y; m.h.mv = go ? sp * (Math.sin(y) * dx / d + Math.cos(y) * dz / d >= -.2 ? 1 : -1) : 0; m.h.ph += st * 4.2 * (m.h.mv < 0 ? -1 : 1); return go;
  }
  tick(m, dt) {
    if (m.puppet) return; const { h, k } = m, g = h.g.position, you = this.ctx.P; m.t += dt; m.cool -= dt; h.mv = 0; const done = this.phase === 'won';
    g.y = lerp(g.y, this.foe.H.walk(g.x, g.z), Math.min(1, dt * 8)); // also when he gives up halfway down the stairs
    if (m.st === 'dead') { this.upright(h, this.foe); const was = h.die || 0; h.die = was + dt; if (was < .75 && h.die >= .75) this.ctx.sfx.thud(this.ctx.far(this.foe.toWorld(g.x, g.y, g.z))); if (was < 2.5) h.update(dt, 'dead'); return; } if (m.st === 'cheer') { this.upright(h, this.foe); h.update(dt, m.t < 5 ? 'wave' : 'idle'); return; }
    if (m.st === 'watch') { if (this.left <= Math.ceil(this.total / 2) || Math.hypot(you.x - g.x, you.z - g.z) < 3.2) { this.set(m, 'guard'); this.ctx.toast('tCaptain', true); } else { h.face(Math.atan2(you.x - g.x, you.z - g.z), dt, 3); this.upright(h, this.foe); h.update(dt, 'watch'); return; } }
    if (m.tgt !== 'you' && (!m.tgt || m.tgt.st === 'dead')) { if (m.side > 0) m.tgt = 'you'; else m.tgt = this.men.filter(e => e.st !== 'dead' && e.st !== 'watch').sort((a, b) => (a.tgt !== 'you') - (b.tgt !== 'you') || Math.random() - .5)[0] || null; }
    const T = this.at(m.tgt); if (!T || done) { this.upright(h, this.foe); h.fs = 'guard'; h.update(dt, 'fight'); return; } const dx = T.x - g.x, dz = T.z - g.z, d = Math.hypot(dx, dz) || .01, level = Math.abs(T.y - g.y) < .8; if (!m.stairs) h.face(Math.atan2(dx, dz), dt, m.st === 'cut' ? 1.5 : 7);
    // pushed back by a blow
    if (Math.abs(m.kx) + Math.abs(m.kz) > .05) { const nx = g.x + m.kx * dt, nz = g.z + m.kz * dt; if (this.ctx.ok(this.foe, nx, nz, g.y, g.x, g.z)) { g.x = nx; g.z = nz; } const q = Math.exp(-dt * 6); m.kx *= q; m.kz *= q; }
    if (m.st === 'guard') {
      const busy = this.men.filter(e => e.tgt === 'you' && (e.st === 'wind' || e.st === 'cut')).length, turn = m.tgt !== 'you' || busy < this.max, ring = m.tgt === 'you' && !(m.cool < .6 && turn) ? 2.5 + m.slot * .7 : 1.45; if (!level || d > ring + .22) this.walk(m, T.x, T.z, d > 4 ? 2.6 : 1.7, dt); else if (d < ring - .28) this.walk(m, g.x - dx / d, g.z - dz / d, 1.2, dt); else if (m.tgt === 'you') this.walk(m, g.x + dz / d * m.turn, g.z - dx / d * m.turn, .55, dt); if (Math.random() < dt * .25) m.turn *= -1;
      if (level && m.cool < 0 && d < 1.95 && turn) { this.set(m, 'wind'); if (m.tgt === 'you') this.ctx.sfx.draw(); }
    } else if (m.st === 'wind' && m.t > k.wind) { this.set(m, 'cut'); this.ctx.sfx.swish(Math.max(.8, this.ctx.far(this.foe.toWorld(g.x, g.y + 1.2, g.z)))); }
    else if (m.st === 'cut') { if (m.t < .10) this.walk(m, T.x, T.z, 2.4, dt); if (!m.hit && m.t > .10) { m.hit = true; if (d < 2.15 && level) this.strike(m, d); } if (m.t > .24 && m.st === 'cut') { this.set(m, 'rest'); m.cool = rand(...k.cool); } }
    else if (m.st === 'rest' && m.t > k.rest) { if (m.boss && Math.random() < .35) this.set(m, 'wind'); else this.set(m, 'guard'); }
    else if (m.st === 'parry' && m.t > .34) this.set(m, m.tgt === 'you' && Math.random() < .5 ? 'wind' : 'guard'); else if (m.st === 'stagger' && m.t > (m.long ? 1.25 : .6)) { m.long = false; this.set(m, 'guard'); }
    h.fs = m.st; h.fu = clamp(m.t / ({ wind: k.wind, cut: .24, rest: k.rest, stagger: .6 }[m.st] || .3), 0, 1); this.upright(h, this.foe); h.update(dt, 'fight', m.tgt === 'you' ? { x: T.x, y: T.y + 1.55, z: T.z } : null);
  }
  strike(m, d) {
    const g = m.h.g.position; if (m.tgt === 'you') { const r = this.ctx.hurt(m.k.dmg, Math.atan2(g.x - this.ctx.P.x, g.z - this.ctx.P.z)); if (r !== 'hit') { this.clash(this.ctx.P, g); if (r === 'perfect') { this.set(m, 'stagger'); m.long = true; } } return; }
    const e = m.tgt; if (!e) return; if (e.puppet) e.puppet(); if (m.side < 0 && e.st !== 'dead' && Math.random() < .40) this.wound(e, g, false); else { this.clash(e.h.g.position, g); if (e.st === 'guard') this.set(e, 'parry'); }
  }
  clash(a, b) { const p = this.foe.toWorld((a.x + b.x) / 2, (a.y + b.y) / 2 + 1.30, (a.z + b.z) / 2); this.ctx.spark(p, 14); this.ctx.sfx.clang(this.ctx.far(p)); }
  wound(e, from, mine) { if (mine) { e.run = (e.run || 0) + 1; e.cool = rand(.25, .7); } const g = e.h.g.position, dx = g.x - from.x, dz = g.z - from.z, d = Math.hypot(dx, dz) || 1; e.hp -= 1; e.kx = dx / d * 3.2; e.kz = dz / d * 3.2; e.h.jolt = .8; this.ctx.sfx.cut(mine ? 0 : this.ctx.far(this.foe.toWorld(g.x, g.y + 1.2, g.z))); if (e.hp <= 0) this.die(e); else this.set(e, 'stagger'); if (mine && e.tgt !== 'you' && !e.boss) { const old = e.tgt; e.tgt = 'you'; if (old) old.tgt = null; } }
  die(e) { this.set(e, 'dead'); e.h.die = 0; e.h.fall = Math.random() < .5 ? 1 : -1; const h = e.h, s = h.blade, g = h.g.position; if (s) { this.foe.m.body.add(s); s.position.set(g.x + rand(-.5, .5), this.foe.H.walk(g.x, g.z) + .03, g.z + rand(-.5, .5)); s.rotation.set(Math.PI / 2, 0, rand(0, 6)); } this.ctx.sfx.drop(); }
  /** Your cut lands. Returns how many you reached. P = who cuts: you, or a friend on board (then friend = true). */
  cut(yaw, P = this.ctx.P, friend = false) {
    const L = []; for (const e of this.men) { if (e.st === 'dead') continue; const g = e.h.g.position, dx = g.x - P.x, dz = g.z - P.z, d = Math.hypot(dx, dz); if (d < 2.3 && Math.abs(g.y - P.y) < 1.2 && (d < .6 || Math.cos(Math.atan2(dx, dz) - yaw) > .42)) L.push([d, e]); } L.sort((a, b) => a[0] - b[0]);
    for (const [, e] of L.slice(0, 2)) { if (e.st === 'watch') this.set(e, 'guard'); const ready = (e.st === 'guard' && Math.random() < e.k.skill) || (e.run >= 2 && e.st !== 'rest'); if (ready) { e.run = 0; this.set(e, 'parry'); this.clash(e.h.g.position, P); e.cool = Math.min(e.cool, .5); } else this.wound(e, P, !friend); } return L.length;
  }
  apart(dt) { const all = [...this.men, ...this.mates].filter(m => m.st !== 'dead'); for (let i = 0; i < all.length; i++) { const a = all[i].h.g.position; if (all[i].puppet) continue; const push = (b, r, w) => { const dx = a.x - b.x, dz = a.z - b.z, d = Math.hypot(dx, dz); if (d > r || d < .001) return; const q = (r - d) * Math.min(1, dt * 6) * w, nx = a.x + dx / d * q, nz = a.z + dz / d * q; if (this.ctx.ok(this.foe, nx, nz, a.y, a.x, a.z)) { a.x = nx; a.z = nz; } }; for (let j = 0; j < all.length; j++) if (j !== i) push(all[j].h.g.position, .85, .5); push(this.ctx.P, all[i].side < 0 ? 1.75 : .95, 1); } } // your own men keep out of your sight

  // ropes hang between the rails, the plank rests on both
  lines(dt) {
    const { me, foe } = this, L = Math.min(me.d.L, foe.d.L), rail = (b, side, z) => b.toWorld(side * (b.H.half(z, b.H.mainY + .6) - .05), b.H.sheer(clamp(z / b.d.L + .5, .02, .98)) + .03, z, V(0, 0, 0)); let n = 0;
    [-.27, .06, .30].forEach((q, i) => { const z = q * L, a = rail(me, this.sd, z), zf = this.turn ? -(z - this.dz) : z - this.dz, b = rail(foe, this.fs, clamp(zf, -foe.d.L * .42, foe.d.L * .36)), k = clamp((this.t - i * .12) / .62, 0, 1), e = B.copy(a).lerp(b, k); e.y += Math.sin(k * Math.PI) * 3.4; const len = a.distanceTo(e), sag = (this.t > .8 ? .10 : .22) * Math.min(1, len * .3); let p = a.clone(); for (let j = 1; j <= 4; j++) { const u = j / 4, w = C.copy(a).lerp(e, u); w.y -= Math.sin(u * Math.PI) * sag; A.subVectors(w, p); const l = A.length() || .001; M.compose(p, Q.setFromUnitVectors(UP, A.divideScalar(l)), S3.set(1, l, 1)); this.ropes.setMatrixAt(n++, M); p = w.clone(); } this.hooks[i].position.copy(e); this.hooks[i].rotation.y += k < 1 ? dt * 9 : 0; });
    this.ropes.instanceMatrix.needsUpdate = true; if (this.t > 1.7) { const a = rail(me, this.sd, this.pz), b = rail(foe, this.fs, this.pf), k = clamp((this.t - 1.7) / .6, 0, 1); this.plank.visible = true; A.subVectors(b, a); const l = A.length() + 1.1; this.plank.position.copy(a).addScaledVector(A, .5); this.plank.position.y += (1 - k) ** 2 * 2.4 + .05; this.plank.scale.set(1, 1, l); this.plank.lookAt(A.copy(b).setY(b.y + .05 + (1 - k) ** 2 * 5)); if (k >= 1 && !this.thump) { this.thump = true; this.ctx.sfx.creak(); this.ctx.sfx.thud(); } }
  }
  /** how: 'won' | 'fled' | 'lost' */
  end(how) {
    this.over = how; this.ctx.scene.remove(this.g); this.ropes.dispose(); for (const m of this.mates) { if (m.puppet) continue; const h = m.h; h.away = false; h.deck = null; if (h.blade) h.blade.removeFromParent(); this.me.m.body.add(h.g); const [x, z] = this.me.crew.spot(h.i, this.me.crew.men.length); h.g.position.set(x, this.me.H.walk(x, z), z); h.job = null; } if (how !== 'won') { this.chest.removeFromParent(); for (const m of this.men) { m.h.blade?.removeFromParent(); m.h.job = null; } for (const m of this.men) m.h.die = 0; if (this.foe.crew.cap) this.foe.crew.cap.g.position.set(0, this.foe.m.helm.y, this.foe.m.helm.z - .1); this.foe.crew.busy = false; } else { this.foe.crew.busy = false; this.foe.crew.taken(); }
  }
}
