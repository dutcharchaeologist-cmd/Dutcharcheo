// Forts on lonely islands: walls, guards, a commander and a treasure chest that only opens when all of them are down.
import * as THREE from '../vendor/three.module.min.js';
import { model, mat, batch, has } from './models.js';
import { Human, landFloor } from './people.js';
import { Boarding, arm, SAILOR, CAPTAIN, MATE } from './boarding.js';
import { FORTS, groundH, solids, rng } from './terrain.js';
import { flagTex } from './art.js';
import { env } from './sea.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), wrap = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; };
const at4 = (x, y, z, ry, s = 1) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromAxisAngle(UP, ry), V(s, s, s));
// per strength: guards, how many come at you at once, first group, pay, minutes until a new garrison moves in
const LEVEL = { 1: { men: 3, once: 1, first: 2, pay: 420, xp: 90 }, 2: { men: 5, once: 1, first: 3, pay: 760, xp: 150 }, 3: { men: 7, once: 2, first: 3, pay: 1400, xp: 260 } }, BACK = 25;
const COAT = ['#3a3f4a', '#4a2f2a', '#2f3d33', '#50412c', '#3b2f45'];
const flagU = { value: 0 };

function flag(id) {
  const g = new THREE.PlaneGeometry(3.6, 2.3, 14, 4).translate(1.8, 0, 0), m = new THREE.MeshStandardMaterial({ map: flagTex(id), side: THREE.DoubleSide, roughness: .9 });
  m.onBeforeCompile = s => { s.uniforms.uT = flagU; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position; float q=position.x*.30; transformed.z+=sin(position.x*2.1-uT*5.2+position.y*.6)*.20*q; transformed.y-=q*q*.22;'); }; const o = new THREE.Mesh(g, m); o.castShadow = true; return o;
}

/** Everything of one fort that never moves, plus its flag and chest. */
function build(f, L, scene) {
  const { S, y, isle: i } = f, yaw = (u, v) => { const [a, b] = f.at(0, 0), [c, d] = f.at(u, v); return Math.atan2(c - a, d - b); }, r = rng(i.seed), add = (n, u, v, ry, dy = 0, s = 1, sx = 1) => { const [x, z] = f.at(u, v), m = at4(x, y + dy, z, ry, s); if (sx !== 1) m.scale(V(sx, 1, 1)); L.push({ n, m, far: ['crate', 'barrel', 'vuurkorf'].includes(n) ? 320 : 1500 }); }, stop = (u, v, q) => { const [x, z] = f.at(u, v), o = { x, z, r: q }; solids.push(o); f.solids.push(o); }; f.solids = []; f.guns = [];
  const side = (k, a, b) => { const n = Math.max(1, Math.round((b - a) / 4)), w = (b - a) / n, ang = k * Math.PI / 2, dir = [Math.sin(ang), Math.cos(ang)], along = [Math.cos(ang), -Math.sin(ang)]; for (let q = 0; q < n; q++) { const s = a + w * (q + .5); add('fmuur', dir[0] * S + along[0] * s, dir[1] * S + along[1] * s, yaw(...dir), 0, 1, w / 4); } for (let s = a; s <= b; s += 1.15) stop(dir[0] * S + along[0] * s, dir[1] * S + along[1] * s, .8); };
  side(0, -S + 1.6, -4.1); side(0, 4.1, S - 1.6); for (const k of [1, 2, 3]) side(k, -S + 1.6, S - 1.6);
  for (const [a, b] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) { add('fhoek', a * S, b * S, yaw(a, b)); stop(a * S, b * S, 3.3); add('cannon', a * (S + .7), b * (S + .7), yaw(a, b) - Math.PI / 2, 5.38, 1.05); const [x, z] = f.at(a * (S + 2.2), b * (S + 2.2)); f.guns.push({ x, y: y + 6.3, z, load: r() * 6 }); }
  add('fpoort', 0, S, yaw(0, 1)); for (const s of [1, -1]) for (const v of [-1.3, 0, 1.3]) for (const u of [2.5, 3.7]) stop(s * u, S + v, .78);
  add('ftoren', 0, -S + 4.7, yaw(0, 1)); for (let a = -3; a <= 3; a += 1.5) for (const q of [-3, 3]) { stop(a, -S + 4.7 + q, .75); stop(q, -S + 4.7 + a, .75); }
  add('fbarak', S - 3.7, .5, yaw(-1, 0)); for (let a = -3.6; a <= 3.6; a += 1.2) for (const q of [-1.6, 0, 1.6]) stop(S - 3.7 + q, .5 + a, .95);
  for (const [u, v] of [[-3.1, S - 3.4], [3.1, S - 3.4], [-3.6, -S + 10.6], [3.6, -S + 10.6]]) { add('vuurkorf', u, v, 0); stop(u, v, .3); const [x, z] = f.at(u, v); f.fires.push([x, y + 1.75, z]); }
  for (let q = 0; q < 5 + f.lvl * 2; q++) { const u = -S + 2.4 + r() * 2.6, v = -S + 5 + r() * (2 * S - 10), n = r() < .5 ? 'crate' : 'barrel'; add(n, u, v, r() * 6, -.03, .85 + r() * .3); stop(u, v, .55); if (n === 'crate' && r() < .5) add('crate', u, v, r() * 6, .92, .75); }
  // the chest on its step in front of the tower
  const c = f.chest = new THREE.Group(), [cx, cz] = f.at(0, -S + 10.9); c.add(model('skist')); const lid = f.lid = new THREE.Group(); lid.position.set(0, .62, -.46); lid.add(model('sdeksel')); c.add(lid); f.gold = model('sgoud'); f.gold.visible = false; c.add(f.gold); c.position.set(cx, y + .26, cz); c.rotation.y = yaw(0, 1); c.scale.setScalar(1.15); f.group.add(c); stop(0, -S + 10.9, .85);
  const step = new THREE.Mesh(new THREE.BoxGeometry(2.6, .28, 1.9), mat('stone').clone()); step.material.vertexColors = false; step.position.set(cx, y + .12, cz); step.rotation.y = c.rotation.y; step.receiveShadow = step.castShadow = true; f.group.add(step);
  const [tx, tz] = f.at(0, -S + 4.7); f.flags = { foe: flag('burgundy'), ours: flag('states') }; for (const k in f.flags) { const o = f.flags[k]; o.position.set(tx, y + 12.5 + 10.9, tz); o.layers.enable(1); f.group.add(o); }
}

/** The fight inside a fort. The men think exactly like on board a ship; only the floor and the walls differ. */
class Raid extends Boarding {
  constructor(ctx, f) {
    super(ctx, null); this.fort = f; this.K = LEVEL[f.lvl]; this.phase = 'quiet'; this.looted = false; this.max = this.K.once; this.mates = []; this.t = 0; const g = f.group;
    this.foe = { type: 'fort', fort: f, roll: 0, pitch: 0, m: { body: g }, H: { walk: (x, z) => groundH(x, z), RW: 1, ramps: [] }, toWorld: (x, y, z, o = V(0, 0, 0)) => o.set(x, y, z) }; this.men = []; const S = f.S;
    for (let i = 0; i < this.K.men; i++) { const h = new Human(i % 2 ? 'sailor2' : 'sailor1', { coat: COAT[i % 5], seed: (i * .37 + f.lvl * .21) % 1, scale: .98 + (i % 3) * .02 }); this.enlist(h, SAILOR); } this.boss = this.enlist(new Human('captain', { coat: '#6e1f1a', seed: .6, scale: 1.05, look: 1 }), { ...CAPTAIN, hp: 5 + f.lvl * 2 }); this.boss.boss = true; this.reset();
  }
  enlist(h, k) { h.floor = landFloor(h, groundH); this.fort.group.add(h.g); const m = this.fighter(h, 1, k); arm(h); this.men.push(m); return m; }
  /** Every man that falls gives you your breath back. */
  die(e) { super.die(e); const P = this.ctx.P; P.hp = Math.min(100, P.hp + 9); }
  /** Everyone back to his post, rested. */
  reset() {
    const { S, at } = this.fort, posts = [[-2.4, S - 5.0], [2.4, S - 5.0], [-5, 1], [4, -2], [-3, -S + 9], [5.5, S - 7], [-7, -5]]; this.phase = 'quiet'; this.looted = false; this.men.forEach((m, i) => { const [u, v] = m.boss ? [1.9, -S + 9.6] : posts[i % posts.length], [x, z] = at(u, v), g = m.h.g; g.position.set(x, groundH(x, z), z); g.rotation.set(0, Math.atan2(at(u, v + 5)[0] - x, at(u, v + 5)[1] - z), 0); g.visible = true; m.post = [x, z, g.rotation.y]; m.hp = m.k.hp; m.h.die = 0; m.tgt = 'you'; m.beat = Math.random() * 9; this.set(m, m.boss ? 'watch' : i < this.K.first ? 'guard' : 'hold'); arm(m.h); }); this.total = this.men.length;
    const f = this.fort; f.gold.visible = false; f.lid.rotation.x = 0; f.flags.foe.visible = true; f.flags.ours.visible = false;
  }
  /** Your sailors walk along. */
  bring(crew, n, x, z) { this.me = this.ctx.me(); for (const h of crew.men.slice(0, n)) { const m = this.fighter(h, -1, MATE); m.floor = h.floor; h.away = true; this.fort.group.add(h.g); h.g.rotation.set(0, 0, 0); const a = this.mates.length; h.g.position.set(x + (a % 2 ? 1.3 : -1.3), groundH(x, z), z + 1 + a * .7); h.floor = landFloor(h, groundH); h.deck = null; arm(h); m.st = 'follow'; this.mates.push(m); } }
  inside(x, z, e = 0) { const [u, v] = this.fort.local(x, z); return Math.max(Math.abs(u), Math.abs(v)) < this.fort.S + e; }
  /** Walls are in the way: go through the gate. */
  walk(m, x, z, sp, dt) { const g = m.h.g.position, a = this.inside(g.x, g.z), b = this.inside(x, z); if (a !== b) { const { S, at, local } = this.fort, [u, v] = local(g.x, g.z); if (a) [x, z] = Math.abs(u) < 1.1 && v > S - 5 ? at(0, S + 4) : at(0, S - 4); else [x, z] = Math.abs(u) < 1.1 && v < S + 6 ? at(0, S - 4) : at(v < S ? Math.sign(u || 1) * (S + 6) : 0, v < S - 2 ? S + 6 : S + 4.5); } return super.walk(m, x, z, sp, dt); }
  /** May someone stand here? */
  static ok(f, x, z, y) { if (groundH(x, z) - y > .7) return false; for (const o of f.solids) if (Math.hypot(x - o.x, z - o.z) < o.r + .30) return false; return true; }
  update(dt, landed) {
    if (this.shown) return; const P = this.ctx.P; this.t += dt; const S = this.fort.S;
    if (this.phase === 'quiet') {
      for (const m of this.men) { const h = m.h, g = h.g.position; h.mv = 0; m.beat -= dt; if (m.boss) h.update(dt, 'watch'); else { if (m.beat < 0) { m.beat = 5 + Math.random() * 9; const a = Math.random() * 6.28; m.way = Math.random() < .6 ? [m.post[0] + Math.cos(a) * 2.6, m.post[1] + Math.sin(a) * 2.6] : null; } const go = m.way && this.walk(m, ...m.way, 1.1, dt); if (go) { h.face(Math.atan2(m.way[0] - g.x, m.way[1] - g.z), dt, 4); h.pace = .5; } else h.face(m.post[2], dt, 2); g.y = groundH(g.x, g.z); h.update(dt, go ? 'walk' : 'idle'); } }
      if (landed && (this.inside(P.x, P.z, -1) || this.men.some(m => Math.hypot(m.h.g.position.x - P.x, m.h.g.position.z - P.z) < 9.5))) { this.phase = 'fight'; this.ctx.sfx.bell(); this.ctx.sfx.draw(); this.ctx.toast('tAlarm', true); for (const m of this.mates) this.set(m, 'guard'); this.pair(); }
    } else {
      if (this.phase === 'fight') { const busy = this.men.filter(m => !['dead', 'hold', 'watch'].includes(m.st)).length; if (busy < this.K.once + 1) { const n = this.men.find(m => m.st === 'hold'); if (n) { this.set(n, 'guard'); n.tgt = 'you'; } } }
      for (const m of this.men) { if (m.st === 'hold') { m.t += dt; m.h.face(Math.atan2(P.x - m.h.g.position.x, P.z - m.h.g.position.z), dt, 3); m.h.mv = 0; m.h.fs = 'guard'; m.h.fu = 0; m.h.update(dt, 'fight'); } else this.tick(m, dt); }
      if (this.phase === 'fight' && !this.left) { this.phase = 'won'; for (const m of this.mates) this.set(m, 'cheer'); this.ctx.fortWon(this.fort); }
      if (this.looted) { const l = this.fort.lid.rotation; l.x += (-1.75 - l.x) * Math.min(1, dt * 4); }
    }
    for (const m of this.mates) { if (m.puppet) continue; const h = m.h, g = h.g.position; if (m.st === 'follow' || (m.st === 'cheer' && m.t > 4)) { m.t += dt; h.mv = 0; const d = Math.hypot(P.x - g.x, P.z - g.z), go = d > 3.2 + this.mates.indexOf(m) * .6 && this.walk(m, P.x, P.z, d > 7 ? 4.6 : 2.6, dt); if (go) h.face(Math.atan2(P.x - g.x, P.z - g.z), dt, 6); g.y = groundH(g.x, g.z); h.pace = .5; h.update(dt, go ? 'walk' : 'idle', d < 6 ? { x: P.x, y: P.y + 1.6, z: P.z } : null); } else this.tick(m, dt); }
    if (this.phase !== 'quiet' || this.mates.length) this.apart(dt);
  }
  /** Your men go back on board. */
  home() { for (const m of this.mates) { if (m.puppet) continue; const h = m.h; h.away = false; h.floor = m.floor; if (h.blade) h.blade.removeFromParent(); this.me.m.body.add(h.g); const [x, z] = this.me.crew.spot(h.i, this.me.crew.men.length); h.g.position.set(x, this.me.H.walk(x, z), z); h.g.rotation.set(0, 0, 0); h.job = null; } this.mates = []; }
}

/** All forts together. ctx = the same as for boarding, plus fortWon(fort) and boom(gun, fort). */
export class Forts {
  constructor(scene, ctx, save) {
    this.ctx = ctx; this.save = save; this.now = null; this.list = FORTS; save.forts ||= {}; const L = []; for (const f of FORTS) { f.group = new THREE.Group(); f.fires = []; scene.add(f.group); build(f, L, scene); }
    this.B = batch(L); scene.add(this.B.root); this.wait = 0; this.halo = null; const P = FORTS.flatMap(f => f.fires.flat()), c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), k = g.createRadialGradient(32, 32, 0, 32, 32, 32); k.addColorStop(0, '#fff'); k.addColorStop(.25, '#fff8'); k.addColorStop(1, '#fff0'); g.fillStyle = k; g.fillRect(0, 0, 64, 64); this.halo = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(P, 3)), new THREE.PointsMaterial({ map: new THREE.CanvasTexture(c), color: '#ff8a30', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, size: 3.4 })); this.halo.frustumCulled = false; scene.add(this.halo);
  }
  /** free = the forts that the captain has taken, while you sail along on somebody else's ship. */
  cleared(f) { if (this.free) return this.free.has(f.id); const t = this.save.forts[f.id]; return !!t && Date.now() - t < BACK * 60000; }
  /** A new garrison, for example because the story needs one. */
  arm(id) { delete this.save.forts[id]; const f = FORTS.find(q => q.id === id); if (f.raid && f.raid.phase !== 'fight') f.raid.reset(); }
  update(dt, cam, P, landed, me) {
    flagU.value = env.t % 1000; if ((this.wait -= dt) < 0) { this.wait = .5; this.B.cull(cam); } this.halo.material.opacity = (.10 + env.night * .5) * (.85 + .15 * Math.sin(env.t * 9) * Math.sin(env.t * 5.3)); this.now = null;
    for (const f of FORTS) { const d = Math.hypot(cam.x - f.x, cam.z - f.z), near = d < 230 && has('sailor1'); f.group.visible = d < 1500; if (!near) { if (f.raid && d > 300 && f.raid.phase !== 'quiet') { f.raid.home(); if (!this.cleared(f)) f.raid.reset(); } continue; }
      const free = this.cleared(f); if (!f.raid) { f.raid = new Raid(this.ctx, f); if (free) { f.raid.phase = 'won'; f.raid.looted = true; for (const m of f.raid.men) m.h.g.visible = false; f.gold.visible = false; f.lid.rotation.x = -1.75; } } const R = f.raid; if (!free && R.phase === 'won' && R.looted) R.reset(); f.flags.foe.visible = R.phase !== 'won'; f.flags.ours.visible = R.phase === 'won'; R.update(dt, landed && d < 200); if (landed) this.now = R;
      // the guns on the corners fire at ships that come close, until they are under the walls
      if (!landed && me && R.phase === 'quiet') { const q = Math.hypot(me.x - f.x, me.z - f.z); if (q < 215 && q > 62 && !me.anchor && !me.sinking) for (const g of f.guns) if ((g.load -= dt) < 0) { g.load = 9 + Math.random() * 5; const a = Math.atan2(me.x - g.x, me.z - g.z), out = Math.atan2(g.x - f.x, g.z - f.z); if (Math.abs(wrap(a - out)) < 1.15) this.ctx.boom(g, f); } } }
  }
  /** What the chest gives. */
  pay(f) { return LEVEL[f.lvl]; }
}
export { Raid };
