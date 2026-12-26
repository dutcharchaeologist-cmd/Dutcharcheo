// Together on one ship. One player is the captain: his game decides about ship, sea, weather, enemies and money.
// A guest's game plays the captain's world back (crew-net.js) and sends along what the guest does. The captain's game carries that out, if it is possible at all.
// Nothing of this runs until somebody asks for it. The guest's own ship and progress stay safely aside.
import { Wire, Clock, Track, newCode, cleanCode, num, int, arr, word } from './crew-net.js';
import { flagTex } from '../art.js';
import { around } from '../host.js';
import { MATE } from '../boarding.js';

const VERSION = 1, MAX = 3, RATE = 1 / 13, TYPES = ['jacht', 'snauw', 'spiegel'], LOOK = ['sail', 'flag', 'paint', 'stern'], WHERE = { title: 0, deck: 1, helm: 2, cannon: 3, land: 4, room: 5, over: 6, cross: 1 }, PH = ['quiet', 'throw', 'ready', 'fight', 'won'], ST = ['guard', 'wind', 'cut', 'rest', 'parry', 'stagger', 'watch', 'hold', 'wait', 'follow', 'cheer', 'dead'];
/** The captain and his three guests: [person, coat, seed, face]. */
const MEN = [['captain', '#7a2a1e', .4, 0], ['sailor1', '#2f5a86', .21, 2], ['sailor2', '#4a6a4a', .63, 1], ['guide', '#a8763a', .5, 1]];
/** Short messages: everybody reads and hears them in his own language. [en, nl, gesture, spoken line] */
const SAY = [['Ahoy!', 'Ahoi!', 'wave', ''], ['A ship!', 'Schip in zicht!', 'point', 'ship'], ['Fire!', 'Vuur!', 'point', 'fire'], ['A leak! Pump!', 'Een lek! Pompen!', 'talk', 'water'], ['Land!', 'Land in zicht!', 'point', 'land'], ['Come with me', 'Kom mee', 'wave', ''], ['Well done!', 'Goed gedaan!', 'wave', 'won'], ['Yes', 'Ja', 'greet', ''], ['No', 'Nee', 'talk', '']];
/** What the captain's game announces is also announced to the guests. */
const NEWS = ['tHit', 'tFixed', 'tSunkFoe', 'tSail', 'tFortFire', 'tAnchorUp', 'tAnchorDown', 'tGround', 'tBoardHint', 'tWon', 'tStocked', 'tStorm', 'tCalm', 'tFortWon', 'tGrapple', 'tAlarm', 'arRig', 'arMast', 'arSwept', 'tNoShot'];
const r1 = v => Math.round(v * 10) / 10, r2 = v => Math.round(v * 100) / 100, r3 = v => Math.round(v * 1000) / 1000, secs = () => performance.now() / 1000;

export default g => {
  const { THREE, env, save, el, btn, t, sfx, P, clamp, lerp, wrap } = g, C = save.crew ||= { name: '' }, L2 = a => a[g.lang() === 'nl' ? 1 : 0], mates = new Map();
  let W = null, role = '', phase = '', why = '', now = 0, sendT = 0, slowT = 0, spoke = [0, 0], swings = 0, chip = null, chipS = '', H = null, G = null, shut = null;

  // ---------- how the others look ----------
  /** A name or a short message above somebody's head. */
  function sign(text, col) {
    const c = document.createElement('canvas'), x = c.getContext('2d'), F = '700 40px Figtree,system-ui,sans-serif'; x.font = F; const w = c.width = Math.ceil(x.measureText(text).width) + 48, h = c.height = 68; x.font = F; x.fillStyle = 'rgba(13,48,56,.82)'; x.beginPath(); x.roundRect(2, 2, w - 4, h - 4, 18); x.fill(); x.fillStyle = col; x.fillRect(16, h - 14, w - 32, 5); x.fillStyle = '#fff'; x.textBaseline = 'middle'; x.fillText(text, 24, h / 2 - 2);
    const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: T, transparent: true, depthWrite: false, fog: false })); s.layers.set(1); s.userData.r = w / h; return s;
  }
  const unsign = s => { if (!s) return; s.removeFromParent(); s.material.map.dispose(); s.material.dispose(); };
  class Mate {
    constructor(no) { const [k, coat, seed, look] = MEN[no]; this.no = no; this.h = new g.Human(k, { coat, seed, look }); this.col = coat; this.at = { x: 0, y: 0, z: 0, yaw: 0 }; this.v = 0; this.c = 0; this.name = ''; this.said = null; this.sayT = 0; this.cutT = 0; this.gun = -1; }
    /** What he says about himself: [where, x, y, z, yaw, pitch, gun, bits, sword cuts, room, aim, aim]. */
    read(b, name) {
      b = arr(b, 12); this.c = int(b[0], 0, 6); const far = this.c === 4 ? 4000 : 60; this.to = { x: num(b[1], -far, far), y: num(b[2], -40, 80), z: num(b[3], -far, far), yaw: num(b[4], -7, 7), pitch: num(b[5], -1.6, 1.6) }; this.gun = int(b[6], -1, 40, -1); this.bits = int(b[7], 0, 255); const n = int(b[8], 0, 1e6); if (this.cuts != null && n !== this.cuts) this.cutT = .5; this.cuts = n; this.room = word(b[9], 12); this.aim = [num(b[10], -.7, .7), num(b[11], -.2, .5)];
      name = word(name) || t('cwMate'); if (name !== this.name && now - (this.nameAt || -9) > 2) { this.name = name; this.nameAt = now; unsign(this.tag); this.tag = sign(name, this.col); this.h.g.add(this.tag); }
    }
    say(i) { const s = SAY[i]; if (!s || now - (this.saidAt || -9) < .7) return; this.saidAt = now; unsign(this.said); this.said = sign(L2(s), '#f0b83a'); this.h.g.add(this.said); this.sayT = 4; this.pose = s[2]; if (s[3]) g.snd.say(s[3], { gap: 0, d: 3 }); else sfx.click(); if (g.mode === 'helm' || g.inside) g.toast('cwSays', false, this.name, L2(s)); }
    drop() { this.free(); this.h.g.removeFromParent(); unsign(this.tag); unsign(this.said); }
    /** Lets go of the gun. */
    free() { const c = this.held; if (c && c !== g.gun) c.mesh.rotation.set(0, 0, 0); this.held = null; }
    update(dt) {
      const { h, to, c } = this, S = g.me, a = this.at, p = h.g.position; if (!to || !c || (c === 5) !== !!g.inside || (c === 5 && g.inside.id !== this.room)) { h.g.visible = false; this.free(); return; }
      let home = S.m.body, ship = S; if (c === 4) { home = g.scene; ship = null; } else if (c === 5) { home = g.inside.group; ship = null; } else if (c === 6) { const f = g.foes.find(f => f.tied) || g.fight?.foe; if (f) { home = f.m.body; ship = f; } }
      let { x, y, z, yaw } = to; const gun = c === 3 ? S.m.cannons[this.gun] : null; if (c === 2) { x = 0; y = S.m.helm.y; z = S.m.helm.z - .1; yaw = 0; } if (gun) { x = gun.x - gun.side * 1.35; z = gun.z; y = S.H.walk(x, z); yaw = gun.side * Math.PI / 2; }
      if (this.held !== gun) { this.free(); this.held = gun; } if (gun && gun !== g.gun) gun.mesh.rotation.set(-this.aim[1], this.aim[0], 0, 'YXZ');
      const jump = h.g.parent !== home || Math.hypot(x - a.x, z - a.z) > 5; if (h.g.parent !== home) home.add(h.g); if (jump) Object.assign(a, { x, y, z, yaw }); const k = Math.min(1, dt * 11), ox = a.x, oz = a.z; a.x += (x - a.x) * k; a.z += (z - a.z) * k; a.y += (y - a.y) * Math.min(1, dt * 15); a.yaw += wrap(yaw - a.yaw) * Math.min(1, dt * 12);
      const d = Math.hypot(a.x - ox, a.z - oz); this.v = lerp(this.v, dt > 0 ? Math.min(8, d / dt) : 0, Math.min(1, dt * 9)); p.set(a.x, a.y, a.z); h.g.visible = true; h.g.rotation.set(0, a.yaw, 0); if (ship) { const r = -ship.roll * .75, q = -ship.pitch * .75, C0 = Math.cos(a.yaw), S0 = Math.sin(a.yaw); h.g.rotation.z = r * C0 + q * S0; h.g.rotation.x = q * C0 - r * S0; }
      const B = this.bits, air = B & 4; let act = this.v > .4 ? 'walk' : 'idle', over = null; if (act === 'walk') { h.ph += d * 4.5 / (h.H * .58); h.pace = clamp(this.v - 1, 0, 1.4); } this.sayT -= dt; this.cutT -= dt; if (this.sayT <= 0 && this.said) { unsign(this.said); this.said = null; } if (this.sayT > 1.2 && act === 'idle') act = this.pose;
      if (c === 2) { g.steerer(h, S.m, S); act = 'helm'; } else if (gun) act = gun.kick > .55 ? 'ears' : 'brace'; else if (B & 32 || this.cutT > 0) { g.armed(h, true); h.fs = this.cutT > 0 ? 'cut' : B & 16 ? 'parry' : 'guard'; h.fu = this.cutT > 0 ? clamp(1 - this.cutT / .5, 0, 1) : 0; h.mv = this.v > .4 ? this.v : 0; act = 'fight'; } else if (air) act = 'jump'; if (act !== 'fight') g.armed(h, false);
      if (B & 1 && act !== 'fight') { this.box ||= (() => { const o = g.model('chest'); o.scale.setScalar(.8); o.position.set(0, h.H * .50, .34); o.traverse(q => q.layers.set(1)); h.g.add(o); return o; })(); over = (q, w) => { for (const [s, e] of [['L', 1], ['R', -1]]) w.ik(q, s, e * .30, w.H * .58, .34, e, -.7, -.3); }; } if (this.box) this.box.visible = !!(B & 1) && act !== 'fight';
      h.floor = air || B & 2 || act === 'fight' ? null : ship ? (this.deckF ||= g.deckFloor(h, null)) && g.deckFloor(h, ship.m) : c === 4 ? (this.landF ||= g.landFloor(h, g.groundH)) : null; h.update(dt, act, null, over);
      const D = g.cam.position.distanceTo(h.g.getWorldPosition(tmp)); if (g.mode !== 'helm' && Math.hypot(tmp.x - g.cam.position.x, tmp.z - g.cam.position.z) < .62) h.g.visible = false; const s = .25 * clamp(D / 5, 1, 7); for (const [o, e] of [[this.tag, 0], [this.said, 1]]) if (o) { o.visible = D < 140 && (e || !this.said || true); o.scale.set(s * o.userData.r, s, 1); o.position.y = 2.02 + s * (.5 + e * 1.1); }
    }
  }
  const tmp = new THREE.Vector3(), mate = no => { let m = mates.get(no); if (!m) mates.set(no, m = new Mate(no)); return m; }, lose = no => { mates.get(no)?.drop(); mates.delete(no); };

  // ---------- what I tell about myself ----------
  function myself() {
    const m = g.mode, v = g.view, r = g.inside; let c = WHERE[m] ?? 0, { x, y, z } = P, w = ''; if (r) { c = r.spots && r.group ? 5 : 0; x -= r.ox; y -= r.oy; z -= r.oz; w = r.id; } else if (m === 'deck' && g.stand) c = 6; const gun = m === 'cannon' ? g.me.m.cannons.indexOf(g.gun) : -1, hot = !!(g.stand && g.fight?.phase === 'fight') || g.raid?.phase === 'fight' || (G && G.hot);
    return [c, r2(x), r2(y), r2(z), r2(wrap(v.yaw)), r2(v.pitch), gun, (g.carry ? 1 : 0) | (P.swim ? 2 : 0) | (P.hop > 0 || P.air ? 4 : 0) | (g.item === 'spade' ? 8 : 0) | (g.blocking ? 16 : 0) | (hot ? 32 : 0), swings, w, r2(g.aim.yaw), r2(g.aim.pitch)];
  }
  const speak = i => { spoke = [spoke[0] + 1, i]; W?.send({ y: spoke }); const s = SAY[i]; if (s[3]) g.snd.say(s[3], { gap: 0 }); g.toast('cwYou', false, L2(s)); };

  // ---------- the captain ----------
  const fids = new WeakMap(); let fidN = 0; const fid = o => { let i = fids.get(o); if (!i) fids.set(o, i = fidN = fidN % 9000 + 1); return i; };
  /** Something that happens once. It stays in the message for a few seconds, so that nobody misses it, not even when his screen hangs for a moment. */
  const tellAll = (k, ...a) => { if (role === 'h' && H.who.size) H.ev.push({ at: now, n: 0, v: [++H.n, k, ...a] }); };
  function host() {
    code0(w => { W = w; role = 'h'; H = { who: new Map(), out: new Set(), ev: [], n: 0, wheel: 0, sail: 0, g: save.g, xp: save.xp, look: '' }; W.send({ v: VERSION, r: 'h', n: C.name || t('cwCap'), m: [], b: myself(), y: spoke, q: [] }); phase = 'on'; });
  }
  const shipLook = () => { const v = g.me; return [v.type, ...LOOK.map(k => v.look?.[k] || '')]; };
  /** A guest is gone, by himself or put ashore: also out of the fight and away from the wheel. */
  function gone(id, m) { if (m.in) { const q = m.man; m.in.mates = m.in.mates.filter(o => o !== q); for (const e of m.in.men) if (e.tgt === q) e.tgt = 'you'; m.in = m.man = null; } H.who.delete(id); lose(m.no); if (H.wheel === m.no) H.wheel = 0; if (H.man === m) H.man = null; H.list = true; }
  function hostTick(dt) {
    const me = g.me, L = W.list().filter(p => !p.me && p.d.r === 'g'), here = new Set(L.map(p => p.id));
    for (const [id, m] of H.who) if (!here.has(id)) { if (now - (m.gone ||= now) > (m.bye ? 0 : 5)) { gone(id, m); g.toast('cwOff', false, m.name); sfx.bell(); refresh(); } } else m.gone = 0;
    for (const p of L) {
      let m = H.who.get(p.id); if (!m) { if (H.who.size >= MAX || H.out.has(p.id) || p.d.v !== VERSION) continue; let no = 1; while ([...H.who.values()].some(q => q.no === no)) no++; if (p.d.bye) continue; m = { no, last: 0, tok: 8, gone: 0, y: null, name: word(p.d.n) || t('cwMate') }; H.who.set(p.id, m); H.list = true; g.toast('cwCome', false, m.name); sfx.bell(); g.me.crew.hail = 4; refresh(); }
      if (p.d.bye) { gone(p.id, m); g.toast('cwOff', false, m.name); sfx.bell(); refresh(); continue; } const M = mate(m.no); M.read(p.d.b, p.d.n); m.name = M.name; const y = arr(p.d.y, 2), yn = int(y[0], 0, 1e6); if (m.y != null && yn !== m.y) M.say(int(y[1], 0, SAY.length - 1)); m.y = yn; m.i = arr(p.d.i, 3); const beat = int(m.i[2], 0, 1e9); if (beat !== m.beat) { m.beat = beat; m.beatAt = now; m.away = false; } else if (now - (m.beatAt ||= now) > 1.8) { m.i = [0, 0]; if (!m.away) { m.away = true; if (H.wheel === m.no) g.toast('cwAway', true, m.name); } } // his screen is off
      m.tok = Math.min(14, m.tok + dt * 9); for (const a of arr(p.d.a, 14)) { const q = arr(a, 8), n = int(q[0], 0, 1e9); if (n <= m.last) continue; m.last = n; if (m.tok < 1) continue; m.tok--; try { order(m, M, q); } catch (e) { console.warn('crew', e); } }
    }
    // the wheel: whoever stands there holds it, the captain first
    const at = [...H.who.values()].filter(m => mates.get(m.no)?.c === 2 && !m.off && !m.away), cur = at.find(m => m.no === H.wheel), can = g.mode !== 'land' && g.mode !== 'helm' && g.mode !== 'title' && !g.inside && !g.fight; H.wheel = !can ? 0 : cur ? cur.no : at[0]?.no || 0; for (const m of H.who.values()) if (mates.get(m.no)?.c !== 2) m.off = false; H.man = at.find(m => m.no === H.wheel) || null;
    if (H.man && !g.isOpen()) { const s = int(H.man.i[1], -1, 1); if (s) g.setSail(s * dt); }
    helpers();
    // what comes in is for everybody
    const d = save.g - H.g, x = save.xp - H.xp; if ((d > 0 || x > 0) && !g.isOpen()) tellAll('$', clamp(d, 0, 2000), clamp(x, 0, 400)); H.g = save.g; H.xp = save.xp;
    if ((sendT -= dt) > 0) return; sendT = H.who.size ? RATE : .4; const v = me, out = { p: [r3(env.t), r2(v.x), r2(v.z), r3(v.yaw), r2(v.speed), r2(v.rudder), r2(v.sailNow), r2(v.sail), r2(v.water), (v.anchor ? 1 : 0) | (g.isOpen() ? 2 : 0) | (g.inside ? 4 : 0) | (g.fight ? 8 : 0) | (g.mode === 'land' ? 16 : 0), v.m.holes.reduce((s, h, i) => s | (h.open ? 1 << i : 0), 0), g.shot, H.wheel, r2(v.tear || 0), r1(v.sinking), r2(v.steer)], b: myself() };
    if (H.who.size) { const F = g.foes.filter(f => Math.hypot(f.x - v.x, f.z - v.z) < 1300).slice(0, 6).map(f => [fid(f), TYPES.indexOf(f.type), r2(f.x), r2(f.z), r3(f.yaw), r1(f.speed), r2(f.sailNow), (f.seen ? 1 : 0) | (f.prize ? 2 : 0) | (f.hunt ? 4 : 0) | (g.fight?.foe === f ? 8 : 0), r2(f.tear || 0), r2(clamp(f.hp / f.d.hp, 0, 1)), r1(f.sinking)]); out.f = F; const z = brawl(); if (z || H.z) { out.z = z; H.z = !!z; } const T = g.life?.trader; if (T) out.w = [r2(T.x), r2(T.z), r3(T.yaw), r1(T.speed), r2(T.sailNow)]; }
    if ((slowT -= RATE) <= 0) { slowT = .5; const o = g.goalNow()?.o; Object.assign(out, { e: [r3(env.t), Math.round(env.day * 1e5) / 1e5, g.storm.left > 0 ? 1 : 0, r2(env.storm), r3(env.windA), r2(env.hold)], o: o ? [r1(o.x), r1(o.z)] : null, d: g.marks.slice(0, 6).filter(m => m.dig && !m.dig.done && g.mods.dig?.job?.m !== m).map(m => [r1(m.dig.x), r1(m.dig.z)]), c: g.crates.slice(0, 9).map(c => [fid(c), r1(c.x), r1(c.z)]), k: g.forts.list.filter(f => g.forts.cleared(f)).map(f => f.id) }); const s = shipLook(), k = s.join(); if (k !== H.look) { H.look = k; out.s = s; } H.list = true; }
    if (H.list) { H.list = false; out.m = [...H.who].map(([id, m]) => [id, m.no]); } H.ev = H.ev.filter(e => e.n++ < 14 || now - e.at < 5); let q = H.ev.map(e => e.v); while (q.length && JSON.stringify(q).length > 1700) q = q.slice(1); const qs = q.length ? q[q.length - 1][0] + ':' + q.length : ''; if (qs !== H.qs) { H.qs = qs; out.q = q; } W.send(out);
  }
  /** The fight I am in, on board or in a fort: [kind, which, phase, enemies, my sailors, plank]. */
  function brawl() {
    const F = g.fight, R = !F && g.raid, o = F || (R && (R.phase !== 'quiet' || R.mates.length) ? R : null); if (!o) return null; const f = m => { const p = m.h.g.position; return [r2(p.x), r2(p.z), r2(wrap(m.h.g.rotation.y)), Math.max(0, ST.indexOf(m.st)), r2(m.h.fu || 0), r1(m.h.mv || 0)]; };
    return [F ? 1 : 2, F ? fid(F.foe) : R.fort.id, PH.indexOf(o.phase), o.men.slice(0, 14).map(f), o.mates.filter(m => !m.puppet).slice(0, 5).map(f), F ? [r2(F.land.x), r2(F.land.z), r2(F.back.x), r2(F.back.z)] : []];
  }
  /** Guests who stand among the enemies are fought too. Nobody can hurt them, and they do hit back. */
  function helpers() {
    const F = g.fight?.phase === 'fight' && g.stand ? g.fight : g.raid?.phase === 'fight' ? g.raid : null; for (const m of H.who.values()) { const M = mates.get(m.no), near = F && !m.away && M?.to && M.c === (F === g.fight ? 6 : 4) && (F === g.fight || Math.hypot(M.to.x - F.fort.x, M.to.z - F.fort.z) < 60);
      if (m.in && (m.in !== F || !near)) { const q = m.man; m.in.mates = m.in.mates.filter(o => o !== q); for (const e of m.in.men) if (e.tgt === q) e.tgt = 'you'; m.in = m.man = null; }
      if (near && !m.in) { m.in = F; m.man = { h: M.h, side: -1, k: MATE, hp: 9, st: 'guard', t: 0, cool: 9, kx: 0, kz: 0, tgt: null, slot: .5, puppet: () => { if (m.man) m.man.st = 'guard'; tellAll('c', m.no); } }; F.mates.push(m.man); F.pair(); } }
  }
  /** A guest wants something. m = who, M = where he stands. */
  function order(m, M, [, k, a, b, c]) {
    const v = g.me, D = o => Math.hypot(M.to.x - o.x, M.to.z - o.z), deck = M.c >= 1 && M.c <= 3; if (g.mode === 'title' || v.sinking) return;
    if (k === 'g' && M.c === 3) { const q = v.m.cannons[int(a, 0, 40, -1)]; if (q && q !== g.gun) { if (q.load < .5) q.load = 0; H.by = m.no; g.gunFire(q, num(b, -.7, .7), num(c, -.2, .45), {}); H.by = 0; } }
    else if (k === 'b' && H.wheel === m.no) g.broadside(num(a, -7, 7)); else if (k === 'r' && deck) { const h = v.m.holes[int(a, 0, 40, -1)]; if (h?.open && D(h) < 3.2) { v.setHole(a, false); g.toast('tFixed'); } }
    else if (k === 'p' && deck && D(v.m.pump) < 3 && now - (m.pump || 0) > .55) { m.pump = now; v.water = Math.max(0, v.water - .055); v.pumpT = .9; }
    else if (k === 'c' && deck && D(v.m.capst) < 3.2) { if (g.mode === 'land' || g.fight) return; v.anchor = !v.anchor; v.capSpin = v.anchor ? -6 : 4; sfx.chain(); g.toast(v.anchor ? 'tAnchorDown' : 'tAnchorUp'); }
    else if (k === 'd' && M.c === 4) { const q = g.marks.find(o => !o.dig.done && Math.hypot(o.dig.x - M.to.x, o.dig.z - M.to.z) < 4); if (q && g.mods.dig?.job?.m !== q) dugBy(q, M); } // not while the captain himself is brushing there
    else if (k === 'x' && m.in && now - (m.cut || 0) > .35) { m.cut = now; m.in.cut(num(a, -7, 7), M.to, true); }
    else if (k === 'o' && m.in && now - (m.bang || 0) > 3.4) { m.bang = now; sfx.pistol?.(); g.mods.arms?.strike(m.in, M.to, num(a, -7, 7), num(b, -1.4, 1.4), false); }
  }
  /** A guest dug something up: it goes to the hold, everybody sees it. */
  function dugBy(q, M) { const story = q.dig.story; if (!story && g.carry) g.hold.push(g.carry); if (!story) g.carry = null; q.dig.shown = true; g.unearth(q); if (story) return; const id = g.carry; g.hold.push(id); g.carry = null; g.keep(); g.toast('cwDug', false, M.name); tellAll('f', id); const f = g.FINDS.find(o => o.id === id); if (f && g.mode !== 'helm' && g.mode !== 'cannon' && !g.isOpen() && !g.fight) g.after(.8, () => { if (!g.isOpen()) g.show('found', f); }); }

  // ---------- a guest ----------
  const act = (...a) => { if (role !== 'g') return; G.acts.push({ at: now, v: [++G.an, ...a] }); G.acts = G.acts.filter(q => now - q.at < 2).slice(-12); W.send({ a: G.acts.map(q => q.v) }); };
  function join(text) {
    const code = cleanCode(text); if (code.length !== 4) { why = 'cwCode4'; refresh(); return; } if (g.fight || g.stand || g.raid?.phase === 'fight') { why = 'cwBusy'; refresh(); return; }
    code0(w => { W = w; role = 'g'; now = secs(); G = { t: now, acts: [], an: 0, clock: new Clock(), ship: new Track(), foes: new Map(), last: 0, L: null, e: null, crates: new Map(), skip: {}, y: new Map(), in: false }; W.send({ bye: null, v: VERSION, r: 'g', n: C.name || t('cwMate'), b: myself(), y: spoke, a: [], i: [0, 0] }); phase = 'seek'; }, code);
  }
  /** Not allowed here, or only a hitch? */
  const reasonOf = c => /^(none|not_|capability_|revoked)/.test(c || '') ? 'cwNone' : 'cwFail';
  /** Everything about the connection that can take a while or fail. */
  let ticket = 0, want = ''; async function code0(f, code = newCode()) { const my = ++ticket; want = code; phase = 'busy'; why = ''; refresh(); try { const w = await Wire.open(code); if (my !== ticket) { if (want !== code) w.leave(); return; } f(w); } catch (e) { if (my !== ticket) return; why = reasonOf(e?.message === 'none' ? 'none' : e?.code); W?.leave(); W = null; role = phase = ''; } refresh(); }
  const look = s => { const a = arr(s, 5), o = { type: TYPES.includes(a[0]) ? a[0] : 'jacht' }; LOOK.forEach((k, i) => { o[k] = g.COSMETICS[k].some(c => c.id === a[i + 1]) ? a[i + 1] : g.COSMETICS[k][0].id; }); return o; };
  function guestTick(dt) {
    const L = W.list(), mine = L.find(p => p.me), H0 = G.id ? L.find(p => p.id === G.id) : L.find(p => !p.me && p.d.r === 'h'); 
    if (!H0 || H0.d.bye) { G.gone ||= now; if (phase === 'seek' && now - G.t > 12) stop('cwNoShip'); else if (phase === 'on' && (H0 || now - G.gone > 6)) stop('cwGone'); return; } G.gone = 0; const d = H0.d; if (!G.id) { G.id = H0.id; G.t = now; if (d.v !== VERSION) { stop('cwOld'); return; } } G.cap = word(d.n) || t('cwCap');
    const list = arr(d.m, 8).map(q => arr(q, 2)).filter(q => typeof q[0] === 'string'), no = int(list.find(q => q[0] === mine?.id)?.[1], 1, MAX, 0); if (!no) { G.not ||= now; if (phase === 'seek' ? now - G.t > 9 : now - G.not > 2) stop(phase === 'seek' ? 'cwFull' : 'cwSent'); return; } G.not = 0; G.no = no;
    const p = arr(d.p, 16), pt = num(p[0], 0, 1e7, -1); if (pt >= 0 && G.clock.add(pt, now)) {
      G.L = { sail: num(p[7], 0, 1), water: num(p[8], 0, 1), bits: int(p[9], 0, 255), holes: int(p[10], 0, 2 ** 30), shot: int(p[11], 0, 999), wheel: int(p[12], 0, MAX), tear: num(p[13], 0, 1), sinking: num(p[14], 0, 60), steer: num(p[15], -1, 1) }; G.ship.add(pt, [num(p[1], -4000, 4000), num(p[2], -4000, 4000), num(p[3], -7, 7), num(p[4], -30, 30), num(p[5], -1.5, 1.5), num(p[6], 0, 1)]);
      const seen = new Set(); for (const q0 of arr(d.f, 6)) { const q = arr(q0, 11), id = int(q[0], 0, 1e6), ty = TYPES[int(q[1], 0, 2)]; if (!id || !g.has(ty)) continue; let f = G.foes.get(id); if (!f) { if (G.foes.size >= 8 || now - (G.newAt || 0) < .25) continue; G.newAt = now; f = { tr: new Track(), ty }; G.foes.set(id, f); } seen.add(id); f.off = 0; f.tr.add(pt, [num(q[2], -4000, 4000), num(q[3], -4000, 4000), num(q[4], -7, 7), num(q[5], -30, 30), num(q[6], 0, 1)]); f.bits = int(q[7], 0, 15); f.tear = num(q[8], 0, 1); f.hp = num(q[9], 0, 1); f.sinking = num(q[10], 0, 30); } for (const [id, f] of G.foes) if (!seen.has(id)) f.off = 1; const w = arr(d.w, 5); if (w.length === 5) (G.trader ||= new Track()).add(pt, [num(w[0], -4000, 4000), num(w[1], -4000, 4000), num(w[2], -7, 7), num(w[3], -30, 30), num(w[4], 0, 1)]);
    }
    const e = arr(d.e, 6); if (e.length === 6) G.e = { t: num(e[0], 0, 1e7), day: num(e[1], 0, 1), on: int(e[2], 0, 1), storm: num(e[3], 0, 1), windA: num(e[4], -1e4, 1e4), hold: num(e[5], 0, 1) }; const o = arr(d.o, 2); G.goal = o.length === 2 ? { x: num(o[0], -4000, 4000), z: num(o[1], -4000, 4000) } : null; G.digs = arr(d.d, 6).map(q => ({ x: num(arr(q, 2)[0], -4000, 4000), z: num(arr(q, 2)[1], -4000, 4000) })); G.box = arr(d.c, 9).map(q => arr(q, 3)).map(q => [int(q[0], 0, 1e6), num(q[1], -4000, 4000), num(q[2], -4000, 4000)]);
    { const z = arr(d.z, 6), man = q => { q = arr(q, 6); return { x: num(q[0], -4000, 4000), z: num(q[1], -4000, 4000), yaw: num(q[2], -7, 7), st: ST[int(q[3], 0, ST.length - 1)], fu: num(q[4], 0, 1), mv: num(q[5], -6, 6) }; }; G.z = z.length === 6 ? { kind: int(z[0], 1, 2, 1), id: z[0] === 2 ? word(z[1], 16) : int(z[1], 0, 1e6), ph: PH[int(z[2], 0, 4)], men: arr(z[3], 14).map(man), mates: arr(z[4], 5).map(man), pl: arr(z[5], 4).map(v => num(v, -40, 40)) } : null; const K = arr(d.k, 20).filter(q => typeof q === 'string'); if (phase === 'on') g.forts.free = new Set(K); }
    if (d.s && G.L && G.e) { const s = look(d.s), k = JSON.stringify(s); if (k !== G.look && now - (G.lookAt || -9) > 2.5) { G.look = k; G.lookAt = now; G.kind = s; if (phase === 'on') change(); } } if (phase === 'seek') { if (g.fight || g.stand || g.raid?.phase === 'fight') { stop('cwBusy'); return; } if (G.L && G.e && G.kind && g.has(G.kind.type) && !g.rowing) enter(); return; }
    // the others on board
    const say = (id, no, D) => { const M = mate(no); M.read(D.b, D.n); const y = arr(D.y, 2), n = int(y[0], 0, 1e6), was = G.y.get(id); if (was != null && n !== was) M.say(int(y[1], 0, SAY.length - 1)); G.y.set(id, n); }; say(H0.id, 0, d); const there = new Set([0]); for (const [id, n0] of list) { const n = int(n0, 1, MAX, 0), q = L.find(p => p.id === id); if (!n || n === no || !q) continue; there.add(n); say(id, n, q.d); } for (const k of [...mates.keys()]) if (!there.has(k)) lose(k);
    // what happened
    G.tok = Math.min(70, (G.tok ?? 70) + dt * 30);
    const Q = arr(d.q, 60).map(q => arr(q, 10)).filter(q => q.length > 1); if (!G.heard) { G.heard = true; G.last = Math.max(0, ...Q.map(q => int(q[0], 0, 1e9))); } else for (const q of Q) { const n = int(q[0], 0, 1e9); G.tok = Math.min(70, G.tok ?? 70); if (n > G.last && n < G.last + 5000) { G.last = n; if (G.tok < 1) continue; G.tok--; try { happened(q); } catch (e) { console.warn('crew', e); } } }
    if ((sendT -= dt) > 0) return; sendT = RATE; const K = g.keys, at = g.mode === 'helm' && !g.isOpen(), st = at ? clamp((K.has('d') || K.has('arrowright') ? 1 : 0) - (K.has('a') || K.has('arrowleft') ? 1 : 0) + g.stick.x * 1.25, -1, 1) : 0, up = at ? (K.has('w') || K.has('arrowup') || K.has('up') || g.stick.y < -.6 ? 1 : 0) - (K.has('s') || K.has('arrowdown') || K.has('down') || g.stick.y > .6 ? 1 : 0) : 0; G.steer = st; G.beat = (G.beat || 0) + 1; W.send({ b: myself(), i: [r2(st), up, G.beat] });
  }
  /** One thing that happened in the captain's game. */
  function happened([, k, a, b, c, d, e, f, h]) {
    const v = g.me; if (k === 's') { const by = int(a, -1, MAX), p = g.V3(num(b, -4000, 4000), num(c, -20, 60), num(d, -4000, 4000)); if (by > 0 && by === G.no) return; const kind = ['', 'chain', 'grape'][int(h, 0, 2)] || null, yaw = num(e, -50, 50), up = num(f, -1.5, 1.5); g.shoot(p, yaw, up, by < 0, 1, kind); if (kind === 'grape') for (let i = 0; i < 6; i++) g.shoot(p, yaw + (Math.random() - .5) * .12, up + (Math.random() - .5) * .07, by < 0, 0, kind, true); if (by >= 0) { const [x, z] = v.toLocal(p.x, p.z), q = v.m.cannons.slice().sort((m, n) => Math.hypot(m.x + m.side * 1.5 - x, m.z - z) - Math.hypot(n.x + n.side * 1.5 - x, n.z - z))[0]; if (q) { q.kick = 1; q.load = q.full = by ? 2.4 : num(arr([a], 1)[0], 0, 0) || 6.5; } } }
    else if (k === 'h') { const f0 = int(a, 0, 1e6), S = f0 ? G.foes.get(f0)?.v : v; if (!S) return; const p = S.toWorld(num(b, -20, 20), num(c, -4, 30), num(d, -50, 50)); S.scar(p); S.crew.jolt(); g.fx.wood(p, f0 ? 22 : 12); sfx.hit(); g.debris.burst(p, { x: 0, y: .5, z: 0 }, 12, 6, 1); if (!f0) g.shake(.8); }
    else if (k === '$') { let n = int(a, 0, 2000), x = int(b, 0, 400); const B = G.purse ||= { g: 4000, x: 600, at: now }; B.g = Math.min(4000, B.g + (now - B.at) * 40); B.x = Math.min(600, B.x + (now - B.at) * 2); B.at = now; // a captain cannot give away more than this
      n = Math.min(n, Math.floor(B.g)); x = Math.min(x, Math.floor(B.x)); B.g -= n; B.x -= x; save.g += n; G.won = (G.won || 0) + n; g.purse(); if (n) { sfx.coin(); g.toast('cwShare', false, n); } if (x) g.gainXP(x); g.store(); }
    else if (k === 'T') { const n = NEWS[int(a, 0, 99, 99)]; if (n) { g.toast(n, !!b); if (n === 'tStorm' || n === 'tSail' || n === 'tAlarm') sfx.bell(); if (n === 'tSunkFoe' || n === 'tWon' || n === 'tFortWon') sfx.cheer(4); } }
    else if (k === 'c') { if (int(a, 0, MAX) === G.no) { sfx.clang(0); g.shake(.2); const c0 = g.cam; g.fx.glint?.(c0.position.x + Math.sin(g.view.yaw), c0.position.y - .3, c0.position.z + Math.cos(g.view.yaw)); } }
    else if (k === 'f') { const f1 = g.FINDS.find(o => o.id === a); if (f1) { sfx.find(); if (g.mode === 'land' || g.mode === 'deck') g.after(.6, () => { if (!g.isOpen() && G) g.show('found', f1); }); else g.toast('cwFound', false, g.L(f1.name)); } }
  }
  const mirror = (v, s, dt) => { v.x = s[0]; v.z = s[1]; v.yaw = wrap(s[2]); v.speed = s[3]; v.pose(dt); v.wake.update(dt, v.x, v.z, v.yaw, v.speed, v.d.L); };
  const onDeck = () => { const v = g.me; if (g.mode === 'cannon') g.leaveGun(); g.mode = 'deck'; const s = G.no === 2 ? -1 : 1; P.x = s * .9; P.z = v.m.helm.z + (G.no === 3 ? 2.2 : 1.3); P.y = P.base = v.H.walk(P.x, P.z); P.hop = P.vy = 0; P.swim = false; g.view.yaw = s * -.5; g.view.pitch = -.04; g.captain.g.visible = false; };
  /** On board of the captain's ship. My own ship, voyage and money stay as they are. */
  function enter() {
    const fresh = !save.seenHelp; if (!g.G.started) g.G.start(); if (g.inside) g.comeOut(); if (g.isOpen()) g.hide(); if (g.mode === 'title') g.G.start(); if (g.mode === 'cannon') g.leaveGun(); if (g.mode === 'helm') g.leaveHelm(); if (g.carry) { g.hold.push(g.carry); g.carry = null; } g.keep(); const me = g.me;
    G.own = { me, shot: g.shot, marks: [...g.marks], wind: env.windA, foes: g.foes.filter(f => (f.hunt || f.story) && !f.sinking) }; me.sail = 0; me.m.group.visible = false; me.wake.m.visible = false; for (const f of g.foes) if (G.own.foes.includes(f)) f.m.group.visible = f.wake.m.visible = false; else f.drop(); g.foes.length = 0; for (const m of g.marks) m.visible = false; g.marks.length = 0; for (const c of g.crates) c.m.removeFromParent(); g.crates.length = 0; g.shots.length = 0; for (const f of g.forts.list) f.raid?.home?.();
    g.guest = api; phase = 'on'; const { type, ...eq } = G.kind; g.sailOn(new g.Vessel(g.scene, type, eq)); G.clock.tick(0, now); api.sail(0); onDeck(); g.toast('cwAboard', false, G.cap); sfx.bell(); g.me.crew.hail = 5; if (fresh) g.after(1.5, () => { if (!g.isOpen()) g.show('help'); }); refresh();
  }
  /** The captain has another ship, or other sails. */
  function change() { const old = g.me, { type, ...eq } = G.kind; if (old.type === type) { old.dress(eq); g.sailOn(old); return; } if (!g.has(type)) return; g.sailOn(new g.Vessel(g.scene, type, eq)); old.drop(); if (g.mode !== 'land') onDeck(); }
  // ----- the captain's fight, seen by a guest -----
  let Z = null; const plankG = new THREE.BoxGeometry(.62, .06, 1);
  function openFight(z) {
    let S = null, home, cast, y, R = null; if (z.kind === 1) { S = G.foes.get(z.id)?.v; if (!S) return; home = S.m.body; y = (a, b) => S.H.walk(a, b); S.crew.busy = true; cast = z.men.map((m, i) => i === z.men.length - 1 && S.crew.cap ? S.crew.cap : S.crew.men[i]); } else { const f = g.forts.list.find(q => q.id === z.id); R = f?.raid; if (!R) return; home = f.group; y = g.groundH; R.shown = true; cast = z.men.map((m, i) => R.men[i]?.h); }
    const extra = []; cast = cast.map((h, i) => { if (h) return h; const e = new g.Human(i % 2 ? 'sailor2' : 'sailor1', { coat: ['#3b3330', '#5a2f28', '#2c3a3a'][i % 3], seed: (i * .37) % 1 }); home.add(e.g); extra.push(e); return e; }); for (const h of cast) { h.die = 0; h.zs = ''; h.zk = 0; }
    if (S) for (const h of S.crew.men) h.out = !cast.includes(h); const crew = g.me.crew.men.slice(0, z.mates.length); for (const h of crew) { h.away = true; h.zfloor = h.floor; h.floor = null; h.zk = 0; h.zs = ''; home.add(h.g); } let plank = null; if (S) { const pm = g.mat('deck').clone(); pm.vertexColors = false; plank = new THREE.Mesh(plankG, pm); plank.castShadow = plank.receiveShadow = true; plank.layers.set(1); plank.visible = false; g.scene.add(plank); }
    Z = { key: z.kind + ':' + z.id, S, R, home, y, cast, extra, crew, plank, me: g.me };
  }
  function closeFight() {
    if (!Z) return; const { S, R, extra, crew, plank, cast, me } = Z; Z = null; if (G) G.hot = false; if (g.stand) { g.stand = null; if (g.mode === 'deck') onDeck(); } for (const h of cast) if (h.blade) h.blade.visible = false; for (const e of extra) e.g.removeFromParent(); if (plank) { plank.removeFromParent(); plank.material.dispose(); }
    for (const h of crew) { h.away = false; h.floor = h.zfloor; if (h.blade) h.blade.visible = false; me.m.body.add(h.g); const [x, z] = me.crew.spot(h.i, me.crew.men.length); h.g.position.set(x, me.H.walk(x, z), z); h.g.rotation.set(0, 0, 0); h.job = null; } if (S) for (const h of S.crew.men) h.out = false; if (S && !S.prize) { S.crew.busy = false; for (const h of S.crew.men) h.die = 0; if (S.crew.cap) S.crew.cap.g.position.set(0, S.m.helm.y, S.m.helm.z - .1); } else if (S) S.crew.busy = false;
    if (R) { R.shown = false; R.reset(); if (g.forts.free?.has(R.fort.id)) { R.phase = 'won'; R.looted = true; for (const m of R.men) m.h.g.visible = false; } }
  }
  function playFight(dt) {
    const z = G.z, key = z ? z.kind + ':' + z.id : ''; if (Z && Z.key !== key) closeFight(); if (!z) return; if (!Z && now - (G.brawlAt || 0) > 1) { G.brawlAt = now; openFight(z); } if (!Z) return; const { S, R, cast, crew, y, plank } = Z, eye = g.cam.position; if (R) { R.phase = z.ph === 'won' ? 'won' : 'fight'; if (z.ph === 'won') { const l = R.fort.lid.rotation; if (g.forts.free?.has(R.fort.id)) { l.x += (-1.75 - l.x) * Math.min(1, dt * 4); R.fort.gold.visible = true; } } }
    const act1 = (h, m, k) => {
      const p = h.g.position, r = h.g.rotation, ox = p.x, oz = p.z; if (!h.zk || Math.hypot(m.x - p.x, m.z - p.z) > 4) { p.x = m.x; p.z = m.z; r.y = m.yaw; h.zk = 1; } else { p.x += (m.x - p.x) * k; p.z += (m.z - p.z) * k; r.y += wrap(m.yaw - r.y) * k; } p.y = y(p.x, p.z); h.g.visible = true; const v = Math.hypot(p.x - ox, p.z - oz), d = eye.distanceTo(h.g.getWorldPosition(tmp)); h.ph += v * 4.2 * (m.mv < 0 ? -1 : 1); h.mv = m.mv; h.pace = .5; if (S) { const a = -S.roll * .75, b = -S.pitch * .75; r.z = a * Math.cos(r.y) + b * Math.sin(r.y); r.x = b * Math.cos(r.y) - a * Math.sin(r.y); }
      if (m.st !== h.zs) { if (h.zs) { if (m.st === 'parry') sfx.clang(d); else if (m.st === 'stagger') sfx.cut(d); else if (m.st === 'cut') sfx.swish(Math.max(.8, d)); else if (m.st === 'dead') { h.die = 0; h.fall = Math.random() < .5 ? 1 : -1; sfx.cut(d); sfx.drop(); } } h.zs = m.st; } g.armed(h, m.st !== 'dead');
      if (m.st === 'dead') { const w = h.die || 0; h.die = w + dt; if (w < .75 && h.die >= .75) sfx.thud(d); if (w < 2.5) h.update(dt, 'dead'); } else if (m.st === 'cheer') h.update(dt, 'wave'); else if (m.st === 'watch') h.update(dt, 'watch'); else if (m.st === 'follow') h.update(dt, v > dt * .3 ? 'walk' : 'idle'); else { h.fs = /hold|wait/.test(m.st) ? 'guard' : m.st; h.fu = m.fu; h.update(dt, 'fight'); }
    }, k = Math.min(1, dt * 10); z.men.forEach((m, i) => { if (cast[i]) act1(cast[i], m, k); }); z.mates.forEach((m, i) => { if (crew[i] && z.ph !== 'throw' && z.ph !== 'ready') act1(crew[i], m, k); }); G.left = z.men.filter(m => m.st !== 'dead').length; G.hot = z.ph === 'fight' && G.left > 0 && (S ? !!g.stand : g.mode === 'land' && Math.hypot(P.x - R.fort.x, P.z - R.fort.z) < 60);
    if (plank && z.pl.length === 4) { const v = g.me, rail = (b, s, q) => b.toWorld(s * (b.H.half(q, b.H.mainY + .6) - .05), b.H.sheer(clamp(q / b.d.L + .5, .02, .98)) + .03, q), a = rail(v, Math.sign(z.pl[2]) || 1, z.pl[3]), b = rail(S, Math.sign(z.pl[0]) || 1, z.pl[1]), l = a.distanceTo(b); plank.visible = (z.ph === 'fight' || z.ph === 'won') && l < 9; if (plank.visible) { plank.position.lerpVectors(a, b, .5); plank.position.y += .05; plank.scale.z = l + 1.1; plank.lookAt(b.x, b.y + .05, b.z); } } if (S && g.stand && g.stand !== S) g.stand = null;
  }
  /** Over the plank and back. */
  const cross = over => g.row(() => { const z = G?.z; if (!z || z.kind !== 1 || !Z?.S) return; const [x, q] = over ? z.pl : z.pl.slice(2), S = over ? Z.S : g.me; g.stand = over ? S : null; P.x = x; P.z = q; P.y = P.base = S.H.walk(x, q); P.hop = P.vy = 0; g.view.yaw = -Math.sign(x) * Math.PI / 2; if (over) { sfx.draw(); g.equip('sword'); } });
  /** Back to my own ship in Amsterdam. */
  function stop(reason) {
    ticket++; want = ''; const was = role, on = phase === 'on'; if (!W && !role) return; if (W) { const w = W; w.send({ bye: 1 }); setTimeout(() => { if (want !== w.code) w.leave(); }, 500); } W = null; role = phase = ''; if (was === 'h' && H) for (const [id, m] of [...H.who]) gone(id, m); for (const k of [...mates.keys()]) lose(k); H = null; const Q = G; G = null; why = reason || '';
    if (was === 'g' && on && Q?.own) {
      const v = g.me, o = Q.own, title = g.mode === 'title'; g.stand = null; const steps = [() => { if (g.mode === 'cannon') g.leaveGun(); }, () => { if (g.inside) g.comeOut(); }, closeFight, () => { g.forts.free = null; for (const f of g.foes) f.drop(); }, () => { g.foes.length = 0; for (const c of g.crates) c.m.removeFromParent(); g.crates.length = 0; for (const m of [...g.marks]) g.unmark(m); g.shots.length = 0; }];
      for (const f of steps) try { f(); } catch (e) { console.warn('crew', e); } g.guest = null; g.sailOn(o.me); try { v.drop(); } catch (e) { console.warn('crew', e); }
      o.me.m.group.visible = true; o.me.wake.m.visible = true; for (const m of o.marks) { m.visible = true; g.marks.push(m); } for (const f of o.foes) { f.m.group.visible = f.wake.m.visible = true; g.foes.push(f); } g.hunt(); g.shot = o.shot; g.storm.stop(); env.windA = o.wind; g.moor(); g.home(); if (title) g.mode = 'title'; g.calmFor(45); g.keep();
    }
    if (reason) g.toast(reason, reason !== 'cwLeft' && reason !== 'cwStop'); refresh();
  }

  /** What main.js asks while I am somebody's guest. */
  const api = {
    leave: () => stop('cwLeft'), rescue: () => { g.stand = null; onDeck(); },
    cut(yaw) { act('x', r2(wrap(yaw))); if (Z && G.hot) for (const h of Z.cast) { if (h.zs === 'dead') continue; const p = h.g.position, dx = p.x - P.x, dz = p.z - P.z; if (Math.hypot(dx, dz) < 2.3 && Math.cos(Math.atan2(dx, dz) - yaw) > .42) { sfx.cut(0); g.shake(.12); break; } } },
    pistol(yaw, pitch) { act('o', r2(wrap(yaw)), r2(pitch)); },
    weather(dt) {
      const s = G.clock.tick(dt, now), e = G.e; env.t = s - dt; env.day = (((e.day + (s - e.t - dt) / 840) % 1) + 1) % 1; env.windA = e.windA; env.hold = e.hold; if (!!e.on !== !!G.storm) { G.storm = e.on; e.on ? g.storm.start(1e6) : g.storm.stop(); } const was = env.storm; g.storm.update(dt, false, g.cam, !!g.inside); env.storm = was + (e.storm - was) * Math.min(1, dt * 2); return null;
    },
    sail(dt) {
      const v = g.me, L = G.L, s = G.ship.at(G.clock.t); if (!s) { v.pose(dt); return; } v.rudder = s[4]; v.sailNow = s[5]; v.sail = L.sail; v.steer = g.mode === 'helm' ? G.steer || 0 : L.steer; v.sinking = L.sinking && Math.max(L.sinking, v.sinking + (v.sinking ? dt : 0)); if (v.sinking > L.sinking + 1) v.sinking = L.sinking; v.water += (L.water - v.water) * Math.min(1, dt * 3); v.tear = L.tear; v.m.tear.value += (L.tear - v.m.tear.value) * Math.min(1, dt * 6); const down = !!(L.bits & 1); if (down !== v.anchor && now > (G.skip.anchor || 0)) { v.anchor = down; v.capSpin = down ? -6 : 4; if (dt) sfx.chain(); }
      v.m.holes.forEach((h, i) => { const o = !!(L.holes & 1 << i); if (o !== !!h.open && now > (G.skip['h' + i] || 0)) v.setHole(i, o); }); g.shot = L.shot; mirror(v, s, dt); v.sinking ||= 0;
      if (g.mode === 'helm' && L.wheel !== G.no) { if ((G.noW = (G.noW || 0) + dt) > 1.4) { G.noW = 0; g.leaveHelm(); g.toast('cwNoWheel', true); } } else G.noW = 0;
    },
    battle(dt) {
      const s = G.clock.t, F = g.foes; for (const [id, f] of G.foes) { if (f.off) { f.offT = (f.offT || 0) + dt; if (f.offT > 1.2 || f.sinking) { if (f.v) { f.v.drop(); F.splice(F.indexOf(f.v), 1); } G.foes.delete(id); } continue; } f.offT = 0; if (!f.v) { f.v = new g.Foe(g.scene, f.ty, f.tr.a[0].v[0], f.tr.a[0].v[1], ''); F.push(f.v); } const v = f.v, q = f.tr.at(s); v.sailNow = v.sail = q[4]; v.seen = !!(f.bits & 1); v.hunt = !!(f.bits & 4); v.tied = !!(f.bits & 8); v.hp = f.hp * v.d.hp; v.tear = f.tear; v.m.tear.value = f.tear; if (f.sinking) v.sinking = Math.max(f.sinking, v.sinking + dt * .5); if (f.bits & 2 && !v.prize) { v.prize = true; v.crew.taken(); for (const o of v.m.flags) { const c = o.children[0]; c.material = c.material.clone(); c.material.map = c.material.emissiveMap = flagTex('states'); } } mirror(v, q, dt); }
      playFight(dt); const T = g.life?.trader, tr = T && G.trader?.at(s); if (tr) { T.x = tr[0]; T.z = tr[1]; T.yaw = wrap(tr[2]); T.speed = tr[3]; T.sail = T.sailNow = tr[4]; }
      // floating cargo and the places to dig
      const ids = new Set(); for (const [id, x, z] of G.box || []) { ids.add(id); if (!G.crates.has(id) && now - (G.boxAt || 0) > .2) { G.boxAt = now; g.crate(x, z, 0); G.crates.set(id, g.crates[g.crates.length - 1]); } } for (const [id, c] of G.crates) if (!ids.has(id)) { if (c.m.parent) g.fx.glint(c.x, c.m.position.y, c.z); c.got = true; c.m.removeFromParent(); G.crates.delete(id); }
      const D = G.digs || [], K = D.map(d => d.x + ',' + d.z).join(';'); if (K !== G.digK && now - (G.digAt || 0) > .6) { G.digK = K; G.digAt = now; for (const m of [...g.marks]) g.unmark(m); for (const d of D) g.xmark({ x: d.x, z: d.z, done: false }); }
    },
    act(mode) {
      const v = g.me, m = v.m, L = G.L; if (mode === 'helm') return { k: 'aLeave', f: () => g.leaveHelm() }; if (mode === 'cannon') return { k: 'aLeave', f: () => g.leaveGun() };
      if (g.stand) { const z = G.z; return z?.pl.length === 4 && Math.hypot(P.x - z.pl[0], P.z - z.pl[1]) < 1.7 ? { k: 'aBack', f: () => cross(false) } : null; }
      if (mode === 'deck') {
        const z = G.z; if (z?.kind === 1 && (z.ph === 'fight' || z.ph === 'won') && z.pl.length === 4 && Math.hypot(P.x - z.pl[2], P.z - z.pl[3]) < 3.2) return { k: 'cwOver', f: () => cross(true) };
        const D = (o, r) => { const d = Math.hypot(P.x - o.x, P.z - o.z); return d < r && Math.abs(P.y - (o.y ?? P.y)) < 1 ? d : 9; }, l = [], used = i => [...mates.values()].some(q => q.c === 3 && q.gun === i); m.holes.forEach((h, i) => { if (h.open) l.push([D(h, 1.7) - .8, { k: 'aRepair', hold: 1.7, tick: .34, snd: sfx.hammer, f: () => { act('r', i); G.skip['h' + i] = now + 1.6; v.setHole(i, false); } }]); });
        if (v.water > .03) l.push([D(m.pump, 1.7) - .3, { k: 'aPump', hold: 99, tick: .85, snd: () => { sfx.pump(); v.pumpT = .9; act('p'); } }]); if (![...mates.values()].some(q => q.c === 2) && !(L.bits & 28)) l.push([D(m.helm, 1.9), { k: 'aWheel', f: () => g.takeHelm() }]); if (!(L.bits & 24)) l.push([D(m.capst, 1.9), { k: v.anchor ? 'aAnchorUp' : 'aAnchorDown', f: () => act('c') }]);
        m.cannons.forEach((c, i) => { if (!used(i)) l.push([D({ x: c.x - c.side * .7, z: c.z, y: c.y }, 1.35) + .1, { k: 'aCannon', f: () => g.takeGun(c) }]); }); l.sort((a, b) => a[0] - b[0]); return l[0] && l[0][0] < 3 ? l[0][1] : shore();
      }
      if (mode === 'land') {
        for (const q of g.marks) if (Math.hypot(q.dig.x - P.x, q.dig.z - P.z) < 2.3) return g.item !== 'spade' ? { k: 'aSpade', f: () => g.equip('spade') } : { k: 'aDig', hold: 3, tick: .6, snd: () => { sfx.dig(); g.fx.sand(q.dig.x, q.position.y, q.dig.z); g.hand.dig = 1; }, f: () => act('d') };
        for (const id of ['museum', 'house', 'inn']) { const a = g.mods[id]?.act?.('land'); if (a) return a; } const d = v.hullDist(P.x, P.z); if (v.sinking) return null; return d < (g.onJetty(P.x, P.z) ? 5 : 4) ? { k: 'aBoard', f: () => g.board() } : P.swim || d < 210 && g.nearestIsle(P.x, P.z).i.main !== true && g.edge(g.nearestIsle(P.x, P.z).i, P.x, P.z) > .8 ? { k: 'aRow', f: () => g.row(() => { if (G) g.board(); }) } : d > 130 || g.nearestIsle(P.x, P.z).i.main !== true ? { k: 'cwBack', f: () => g.row(() => { if (G) g.board(); }) } : null;
      }
      return null;
    }
  };
  /** Can a guest go ashore from here? */
  function shore() { const v = g.me; if (Math.abs(v.speed) > 1.6 || v.sinking || G.L.bits & 8) return null; if (g.atJetty()) return { k: 'aAshore', f: () => { const { JETTY, jettyPoint } = g, p = [-4, -2, 0, 2, 4].map(s => jettyPoint(JETTY.len - 1, s)).sort((a, b) => v.hullDist(...a) - v.hullDist(...b))[0]; g.land(...p, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); } }; const n = g.nearestIsle(v.x, v.z); return !n.i.main && n.d < 115 && v.anchor ? { k: 'aIsle', a: [n.i.name], f: () => g.row(() => { if (!G) return; const b = g.beach(n.i); g.land(b.x, b.z, b.yaw); }) } : null; }

  // ---------- the panel ----------
  const refresh = () => { if (g.isOpen() === 'crew') g.show('crew'); };
  const field = (label, v, max, f) => { const l = el('label', 'cwf'), i = el('input'); i.type = 'text'; i.value = v; i.maxLength = max; i.autocomplete = 'off'; i.spellcheck = false; i.setAttribute('autocapitalize', 'words'); i.addEventListener('keydown', e => e.stopPropagation()); i.oninput = () => f(i.value); l.append(el('span', '', t(label)), i); return [l, i]; };
  g.panels.crew = b => {
    const acts = (...l) => { const a = el('div', 'acts'); a.append(...l); return a; }; if (why) b.append(el('p', 'cww', t(why))); if (phase === 'busy' || phase === 'seek') { b.append(el('p', '', t(phase === 'busy' ? 'cwWait' : 'cwSeek')), acts(btn(t('cwStopB'), '', () => { ticket++; want = ''; stop(''); phase = why = ''; refresh(); }))); return; }
    if (phase !== 'on') {
      b.append(el('p', '', t('cwIntro'))); const [n] = field('cwName', C.name, 14, v => { C.name = word(v); g.store(); }); b.append(n); const r = el('div', 'row'), h = el('div', 'box'), j = el('div', 'box'); h.append(el('h3', '', t('cwH')), el('p', '', t('cwHT')), btn(t('cwHB'), 'red', () => host())); let typed = ''; const [c, i] = field('cwCodeL', '', 6, v => { typed = v; }); i.classList.add('cwc'); i.addEventListener('keydown', e => { if (e.key === 'Enter') join(typed); }); j.append(el('h3', '', t('cwJ')), c, btn(t('cwJB'), 'red', () => join(typed))); r.append(h, j); b.append(r, el('p', 'note', t('cwWho')), acts(around('share', btn(t('cwInvite'), 'blue')))); return;
    }
    if (role === 'h') { const x = el('div', 'box tale cwb'); x.append(el('p', '', t('cwGive')), el('p', 'cwcode', W.code), el('p', 'note', t('cwHow')), acts(around('share', btn(t('cwInvite'), 'blue')))); b.append(x); } else b.append(el('p', '', t('cwWith', G.cap)));
    const l = el('div', 'cwl'), row = (no, name, ...x) => { const d = el('div'), i = el('i'); i.style.background = MEN[no][1]; d.append(i, el('b', '', name), ...x); l.append(d); }; if (role === 'h') { row(0, `${C.name || t('cwCap')} (${t('cwMe')})`); for (const [id, m] of H.who) row(m.no, m.name, btn(t('cwKick'), '', () => { H.out.add(id); gone(id, m); refresh(); })); if (!H.who.size) l.append(el('p', 'note', t('cwAlone'))); } else { row(0, G.cap); row(G.no, `${C.name || t('cwMate')} (${t('cwMe')})`); for (const [no, m] of mates) if (no) row(no, m.name); } b.append(l);
    b.append(el('h3', '', t('cwTalk'))); const s = el('div', 'acts cws'); SAY.forEach((q, i) => s.append(btn(L2(q), '', () => { speak(i); g.hide(); }))); b.append(s); if (role === 'g') b.append(el('p', '', t('cwCan'))); b.append(acts(btn(t(role === 'h' ? 'cwEnd' : 'cwQuit'), '', () => { const h = role === 'h'; g.hide(); stop(h ? 'cwStop' : 'cwLeft'); })));
  };

  g.heard((k, warn) => { const i = NEWS.indexOf(k); if (i >= 0 && role === 'h') tellAll('T', i, warn ? 1 : 0); });
  g.armed = (h, on) => { if (on && !h.blade) { h.blade = g.model('sword', { steel: g.mat('blade') }); h.blade.traverse(o => o.layers.set(1)); g.inHand(h, h.blade); } if (h.blade) h.blade.visible = on; };
  return {
    texts: {
      crew: ['Sail together', 'Samen varen'], cwIntro: ['Two to four players on one ship. One steers, another fires the guns or closes a leak. What you earn, everybody gets.', 'Speel met twee, drie of vier spelers op één schip. De een stuurt, de ander schiet of dicht een lek. Wat je verdient, krijgt iedereen.'],
      cwName: ['Your name on board', 'Je naam aan boord'], cwH: ['I am the captain', 'Ik ben de kapitein'], cwHT: ['Friends come aboard your ship.', 'Vrienden komen bij jou aan boord.'], cwHB: ['Make a code', 'Maak een code'], cwJ: ['I want to join a ship', 'Ik kom aan boord'], cwCodeL: ['Code from the captain', 'Code van de kapitein'], cwJB: ['Go aboard', 'Aan boord'],
      cwWho: ['This works for people who are signed in to claude.ai and whom you have invited personally through Share. With only the public link it does not work.', 'Dit werkt voor mensen die zijn ingelogd op claude.ai en die jij persoonlijk hebt uitgenodigd via Delen. Met alleen de openbare link werkt het niet.'],
      cwNone: ['Playing together does not work here. Open the game on claude.ai while you are signed in. A friend has to be invited personally, through Share.', 'Samen spelen lukt hier niet. Open het spel op claude.ai terwijl je bent ingelogd. Een vriend moet persoonlijk zijn uitgenodigd, via Delen.'], cwFail: ['No connection. Try again in a moment.', 'Geen verbinding. Probeer het zo nog eens.'], cwWait: ['Making a connection...', 'Verbinding maken...'], cwSeek: ['Looking for the ship...', 'Het schip zoeken...'], cwStopB: ['Never mind', 'Laat maar'],
      cwNoShip: ['No ship with this code. Is the captain in the game, with the code on the screen?', 'Geen schip met deze code. Is de kapitein in het spel, met de code in beeld?'], cwFull: ['This ship is full', 'Dit schip is vol'], cwOld: ['One of you has an older version of the game. Refresh the page.', 'Een van jullie heeft een oudere versie van het spel. Ververs de pagina.'], cwCode4: ['The code has four letters', 'De code heeft vier letters'], cwBusy: ['First finish your fight', 'Maak eerst je gevecht af'],
      cwGone: ['The captain has left. You are back in Amsterdam', 'De kapitein is weg. Je bent terug in Amsterdam'], cwSent: ['The captain has put you ashore', 'De kapitein heeft je aan wal gezet'], cwLeft: ['Back on your own ship', 'Terug bij je eigen schip'], cwStop: ['You are sailing alone again', 'Je vaart weer alleen'],
      cwInvite: ['Invite a friend', 'Nodig een vriend uit'], cwGive: ['Give this code to your friend:', 'Geef deze code aan je vriend:'], cwHow: ['Your friend opens the game, chooses Sail together and types the code.', 'Je vriend opent het spel, kiest Samen varen en typt de code.'], cwWith: ['You are sailing with {0}.', 'Je vaart mee met {0}.'], cwAlone: ['Nobody else is on board yet.', 'Er is nog niemand anders aan boord.'], cwKick: ['Put ashore', 'Aan wal zetten'], cwMe: ['you', 'jij'], cwCap: ['Captain', 'Kapitein'], cwMate: ['Sailor', 'Matroos'],
      cwTalk: ['Call something', 'Roep iets'], cwCan: ['You can steer, fire, repair, pump, work the anchor and dig. Your own ship waits in Amsterdam.', 'Je kunt sturen, schieten, lekken dichten, pompen, ankeren en graven. Je eigen schip wacht in Amsterdam.'], cwEnd: ['Stop sailing together', 'Stop met samen varen'], cwQuit: ['Leave the ship', 'Ga van boord'], cwSays: ['{0}: {1}', '{0}: {1}'], cwYou: ['You: {0}', 'Jij: {0}'],
      cwCome: ['{0} comes on board', '{0} komt aan boord'], cwOff: ['{0} has gone ashore', '{0} is van boord'], cwAboard: ['Welcome on board, says {0}', 'Welkom aan boord, zegt {0}'], cwAway: ['{0} has fallen asleep at the wheel. Take over!', '{0} is even weg. Neem het roer over!'], cwNoWheel: ['The captain has the wheel', 'De kapitein heeft het roer'], cwTake: ['Take over the wheel', 'Neem het roer over'], cwNotNow: ['That can wait until you are back on your own ship', 'Dat kan weer als je terug bent op je eigen schip'], cwShare: ['Your share: +{0} guilders', 'Jouw deel: +{0} gulden'], cwDug: ['{0} dug something up!', '{0} heeft iets opgegraven!'], cwFound: ['Found: {0}', 'Gevonden: {0}'],
      cwBack: ['Back to the ship', 'Terug naar het schip'], cwGoal: ['You are sailing with {0}. Lend a hand', 'Je vaart mee met {0}. Help een handje'], cwGoalL: ['Ashore with {0}. The ship is waiting', 'Aan wal met {0}. Het schip wacht'], cwOver: ['Over the plank', 'De plank over'], cwPlank: ['{0} is boarding! Go over the plank and help', '{0} entert! Ga de plank over en help'], cwHelp: ['Help {0} fight', 'Help {0} vechten'], cwLeft2: ['Fight! Enemies left: {0}', 'Vecht mee! Vijanden over: {0}'], cwPause: ['The captain is looking something up', 'De kapitein zoekt iets op'], cwIn: ['The captain is indoors', 'De kapitein is binnen'], cwStill: ['Waiting for the captain...', 'Wachten op de kapitein...'], cwChip: ['Crew: {0}', 'Bemanning: {0}'], cwChipC: ['Code {0}', 'Code {0}'], cwOpen: ['With friends', 'Met vrienden']
    },
    css: `.cwf{display:grid;gap:4px;margin:8px 0 12px;font-weight:700}.cwf input{font:700 18px Figtree,system-ui,sans-serif;padding:10px 12px;border-radius:10px;border:2px solid var(--ink);background:#fff;color:var(--ink);width:min(260px,100%);user-select:text;-webkit-user-select:text}.cwf .cwc{text-transform:uppercase;letter-spacing:.24em;width:min(170px,100%)}.cww{background:#fbe3d6;border-left:5px solid var(--red);padding:9px 12px;border-radius:8px;font-weight:700}.cwcode{font:400 clamp(44px,11vw,64px) var(--slab);letter-spacing:.14em;margin:2px 0 6px;color:var(--red);user-select:text;-webkit-user-select:text}.cwl{display:grid;gap:8px;margin:12px 0 16px}.cwl>div{display:flex;align-items:center;gap:10px;min-height:40px}.cwl i{width:18px;height:18px;border-radius:50%;box-shadow:0 0 0 2px var(--ink);flex:none}.cwl b{flex:1;min-width:0;overflow-wrap:anywhere}.cws .btn{padding:9px 13px}.chip.cwk{cursor:pointer;font:inherit;font-weight:700;border:0}`,
    title(nav) { const b = el('button', '', t('crew')); b.dataset.t = 'crew'; b.onclick = () => g.show('crew'); nav.append(b); },
    menu(line) { line(t('crew'), btn(t(phase === 'on' ? 'cwChip' : 'cwOpen', 1 + (role === 'h' ? H.who.size : mates.size)), phase === 'on' ? 'blue' : '', () => g.show('crew'))); },
    always(dt) {
      if (!W) { if (chip) chip.hidden = true; return; } now = secs(); if (W.dead) { stop(reasonOf(W.dead)); return; } if (role === 'h' && phase === 'on') hostTick(dt); else if (role === 'g') guestTick(dt); if (!W) return; if (g.hand?.sword) { const u = g.hand.sword.userData.t; if (u < shut) swings++; shut = u; }
      if (phase === 'on') for (const m of mates.values()) m.update(dt); if (phase !== 'on') return; if (!chip) { chip = el('button', 'chip cwk'); chip.addEventListener('click', () => g.show('crew')); document.getElementById('slotR').prepend(chip); } const s = role === 'h' ? H.who.size ? t('cwChip', H.who.size + 1) : t('cwChipC', W.code) : G.clock.quiet(now) > 3 ? t('cwStill') : G.L.bits & 4 ? t('cwIn') : G.L.bits & 2 ? t('cwPause') : t('cwChip', mates.size + 1); if (s !== chipS) chip.textContent = chipS = s; chip.hidden = false;
    },
    steer: () => role === 'h' && H.man ? num(H.man.i[0], -1, 1) : null,
    act(mode) { if (role !== 'h' || !H.wheel || mode !== 'deck' || g.stand) return null; const h = g.me.m.helm; return Math.hypot(P.x - h.x, P.z - h.z) < 1.9 ? { k: 'cwTake', f: () => { for (const m of H.who.values()) m.off = true; H.wheel = 0; g.takeHelm(); } } : null; },
    fire(mode) {
      if (!G || phase !== 'on') return false; const v = g.me; if (mode === 'helm') { if (G.L.wheel === G.no) act('b', r2(g.orbit.yaw)); return true; } if (mode !== 'cannon') return false; const c = g.gun; if (c.load > 0) return true; if (G.L.shot <= 0) { g.toast('tNoShot', true); return true; } c.load = c.full = 2.4; c.kick = 1; const ay = g.aim.yaw, ap = g.aim.pitch; g.shoot(g.muzzle(v, c), v.yaw + c.side * Math.PI / 2 + ay, ap + .045 + v.roll * -c.side * .5, false); act('g', v.m.cannons.indexOf(c), r3(ay), r3(ap)); return true;
    },
    goal(at) { if (!G || phase !== 'on') return null; const z = G.z; if (z && z.ph === 'fight' && G.left) return G.hot ? at('cwLeft2', null, G.left) : z.kind === 1 && g.mode === 'deck' ? at('cwPlank', null, G.cap) : at('cwHelp', { x: z.kind === 1 ? g.me.x : z.men[0].x, z: z.kind === 1 ? g.me.z : z.men[0].z }, G.cap); return g.mode === 'land' ? at('cwGoalL', { x: g.me.x, z: g.me.z }, G.cap) : at('cwGoal', G.goal, G.cap); },
    marks() { const l = []; if (phase !== 'on') return l; for (const [no, m] of mates) if (m.c === 4 && m.to && g.mode !== 'helm') l.push({ x: m.to.x, z: m.to.z, c: ['#d8604a', '#6fa8dc', '#8fc08f', '#e0b060'][no] }); return l; },
    key(k) { if (k !== 'c' || g.isOpen()) return false; g.show('crew'); return true; },
    on(ev, a, b, c, d, e) {
      if (role !== 'h' || !H) return; if (ev === 'shoot') tellAll('s', d ? -1 : H.by || 0, r2(a.x), r2(a.y), r2(a.z), r3(wrap(b)), r3(c), e === 'chain' ? 1 : e === 'grape' ? 2 : 0);
      if (ev === 'struck') { const l = a.m.group.worldToLocal(b.clone()); tellAll('h', a === g.me ? 0 : fid(a), r2(l.x), r2(l.y), r2(l.z)); } if (ev === 'hand' || ev === 'paid') { const n = save.g - H.g; if (n > 0) tellAll('$', Math.min(2000, n), clamp(save.xp - H.xp, 0, 400)); H.g = save.g; H.xp = save.xp; }
    },
    host, join, stop, speak, get role() { return role; }, get phase() { return phase; }, get code() { return W?.code; }, get mates() { return mates; }, get H() { return H; }, get G() { return G; }, get why() { return why; }, C
  };
};
