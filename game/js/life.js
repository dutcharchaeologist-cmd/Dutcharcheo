// Life at sea: seals on the sandbanks, porpoises next to the bow, a merchantman on its round, and fire on a beaten ship.
import * as THREE from '../vendor/three.module.min.js';
import { model, has } from './models.js';
import { env, seaHeight } from './sea.js';
import { ISLANDS } from './data.js';
import { isle, edge, terrainH, nearestIsle } from './world.js';
import { Trader } from './vessel.js';
import * as snd from './audio.js';

const lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), rand = (a, b) => a + Math.random() * (b - a);
const ROUND = [[-730, 470], [-590, 90], [-330, -190], [150, -420], [430, -490], [680, -290], [960, -200], [690, 180], [180, 420], [-140, 560], [-330, 480], [-640, 540]], NAMES = ['De Goede Hoop', 'De Vrouw Maria', 'Het Lam', 'De Jonge Tobias'];

export function makeLife(scene, fx, many) {
  const layer = o => { o.traverse(q => q.layers.set(1)); return o; };
  // ----- seals lie just above the water line -----
  const seals = []; for (const [id, a0, n] of [['griend', 2.2, many ? 6 : 3], ['vlieland', .4, many ? 4 : 2], ['schier', 1.2, many ? 4 : 0]]) { const i = isle(id); for (let k = 0; k < n; k++) { const a = a0 + k * .085 + (k % 2) * .02; let r = 1.25, x, z; do { r -= .006; x = i.x + Math.cos(a) * i.rx * r; z = i.z + Math.sin(a) * i.rz * r; } while (terrainH(x, z) < .62 && r > .5); const g = layer(model('seal')), out = Math.atan2(x - i.x, z - i.z); g.scale.setScalar(.82 + (k * 7 % 5) * .07); scene.add(g); seals.push({ g, x, z, yaw: out + rand(-.9, .9), out, y: terrainH(x, z) - .03, s: k * 1.7, gone: 0 }); } }
  // ----- porpoises -----
  const pod = { t: 18, on: 0, l: [] }; for (let k = 0; k < 3; k++) { const g = layer(model('porpoise')); g.visible = false; scene.add(g); pod.l.push({ g, s: k * .37, d: k * 2.6, up: false }); }
  // ----- barrels and crates washed ashore: smash them with your sword -----
  const wash = []; ISLANDS.forEach((i, q) => { const n = i.main ? 0 : many ? 3 : 2; for (let k = 0; k < n; k++) { let a = (q * 2.1 + k * 2.3 + .7) % 6.283, r = 1.2, x, z, y; do { r -= .006; x = i.x + (Math.cos(a) * i.rx * i.c - Math.sin(a) * i.rz * i.s) * r; z = i.z + (Math.cos(a) * i.rx * i.s + Math.sin(a) * i.rz * i.c) * r; y = terrainH(x, z); } while (y < .75 && r > .5); const box = (q + k) % 3 === 0, g = layer(model(box ? 'crate' : 'barrel')); g.scale.setScalar(box ? .72 : .95); g.position.set(x, y - (box ? .10 : -.18), z); g.rotation.set(box ? .16 : 1.45, a * 3, box ? .1 : .2); scene.add(g); wash.push({ g, x, z, y, gone: 0 }); } });
  let trader = null, made = false;
  return {
    get trader() { return trader; }, seals, pod, wash,
    /** Anything breakable in front of (x, z)? */
    smash(x, z, yaw) { for (const w of wash) { const d = Math.hypot(w.x - x, w.z - z); if (w.gone || d > 2.1) continue; if (d > .7 && Math.cos(Math.atan2(w.x - x, w.z - z) - yaw) < .5) continue; w.gone = 300; w.g.visible = false; return w; } return null; },
    /** me = your ship, you = where you are (ship or person), cb.greet(name) */
    update(dt, me, you, foes, cam, cb) {
      const t = env.t;
      for (const s of seals) { const d = Math.hypot(s.x - you.x, s.z - you.z), view = Math.hypot(s.x - cam.x, s.z - cam.z); if (view > 330) { s.g.visible = false; if (d > 200) s.gone = 0; continue; } if (!s.gone && d < (you === me ? 34 : 11)) s.gone = .01; if (s.gone) s.gone += dt; const k = s.gone, m = Math.max(0, k - .5) * 1.9, x = s.x + Math.sin(s.out) * m, z = s.z + Math.cos(s.out) * m, y = Math.max(terrainH(x, z) - .03, seaHeight(x, z) - .25) - Math.max(0, m - 9) * .12; s.g.visible = m < 17; s.g.position.set(x, y + (k > .5 ? Math.abs(Math.sin(t * 7 + s.s)) * .07 : 0), z); s.g.rotation.set(k > .5 ? Math.sin(t * 7 + s.s) * .11 : Math.max(0, Math.sin(t * .21 + s.s)) ** 8 * -.16, k ? lerp(s.yaw, s.out, Math.min(1, k * 1.6)) : s.yaw, Math.sin(t * .13 + s.s * 3) * .05); if (m > 7 && !s.wet) { s.wet = true; fx.splash(x, z, .35); } if (!k) s.wet = false; }
      for (const w of wash) { const d = Math.hypot(w.x - cam.x, w.z - cam.z); if (w.gone > 0) { w.gone -= dt; if (w.gone <= 0 && d < 70) w.gone = 5; if (w.gone < 0) w.gone = 0; } w.g.visible = !w.gone && d < 260; }
      // a pod keeps you company now and then
      if (pod.on > 0) { pod.on -= dt; const c = Math.cos(me.yaw), n = Math.sin(me.yaw); for (const p of pod.l) { const q = ((t * .42 + p.s) % 1), jump = Math.sin(q * Math.PI * 2), side = pod.side * (me.d.B / 2 + 4.5 + p.d * .6), fwd = me.d.L * .30 - p.d + Math.sin(t * .3 + p.s * 9) * 2, x = me.x + c * side + n * fwd, z = me.z - n * side + c * fwd, h = seaHeight(x, z), y = h - .42 + jump * .85; p.g.visible = jump > -.55 && pod.on > .4; p.g.position.set(x, y, z); p.g.rotation.set(-Math.cos(q * Math.PI * 2) * .62, me.yaw, 0, 'YXZ'); const up = jump > .22; if (up !== p.up) { p.up = up; fx.splash(x, z, .22); if (up && Math.random() < .5) snd.sfx.blow(Math.hypot(x - cam.x, z - cam.z)); } } if (pod.on <= 0) for (const p of pod.l) p.g.visible = false; }
      else if ((pod.t -= dt) < 0) { pod.t = 5; if (me.speed > 4 && env.storm < .4 && nearestIsle(me.x, me.z).d > 60 && !foes.some(f => f.seen && !f.sinking)) { pod.on = rand(18, 30); pod.t = rand(60, 120); pod.side = Math.random() < .5 ? 1 : -1; } }
      // the merchant
      if (!made && many && has('snauw')) { made = true; const k = Math.random() * ROUND.length | 0; trader = new Trader(scene, 'snauw', { sail: 'plain', flag: 'states', paint: 'green', stern: 'mill' }, [...ROUND.slice(k), ...ROUND.slice(0, k)], NAMES[Math.random() * NAMES.length | 0]); }
      if (trader) { const dx = trader.x - me.x, dz = trader.z - me.z, d = Math.hypot(dx, dz), m = (trader.d.B + me.d.B) / 2 + 6; trader.think(dt); trader.update(dt); trader.m.group.visible = Math.hypot(trader.x - cam.x, trader.z - cam.z) < 900; if (d < m) { const q = (m - d) * dt * 3; trader.x += dx / d * q; trader.z += dz / d * q; me.x -= dx / d * q; me.z -= dz / d * q; } if (d < 105 && trader.hello < 0) { trader.hello = 300; trader.crew.hail = 7; me.crew.hail = 6; cb.greet(trader.name); } trader.crew.update(dt, trader, null, cam); }
      // fire and smoke on a ship that is losing
      for (const f of foes) { const k = f.hp / f.d.hp; if (k > .5 || f.sinking > 7) continue; f.burn = (f.burn || 0) + dt * (f.sinking ? 34 : 12 + (1 - k * 2) * 26); while (f.burn > 1) { f.burn--; const z = f.d.gunZ[Math.random() * f.d.guns | 0] + rand(-1, 1), p = f.toWorld(rand(-1, 1) * f.d.B * .28, f.m.H.walk(0, z) + .1, z), w = env.windA, q = Math.random(); if (q < .5) fx.add(p.x, p.y + .2, p.z, Math.sin(w) * 1.2 + rand(-.4, .4), rand(1.8, 3.8), Math.cos(w) * 1.2 + rand(-.4, .4), rand(.45, .95), rand(1.1, 2.3), .3, [3.4, rand(1.0, 1.7), .28], .95, -1.5, .6); else fx.add(p.x, p.y + .8, p.z, Math.sin(w) * 3 + rand(-.6, .6), rand(2.2, 3.8), Math.cos(w) * 3 + rand(-.6, .6), rand(2.6, 4.6), 1.8, rand(6.5, 10.5), [.055, .05, .048], .82, -.4, .35); } }
    }
  };
}
