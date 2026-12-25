// Game loop: input, camera, walking, digging, voyages and battles.
import * as THREE from '../vendor/three.module.min.js';
import { SHIPS, FINDS, RARITY, FOES } from './data.js';
import { t, L } from './i18n.js';
import { save, store } from './save.js';
import { makeSea, loadNature, env, seaHeight } from './sea.js';
import { makeGfx } from './gfx.js';
import { makeWorld, groundH, terrainH, isle, edge, nearestIsle, digSpot, onJetty, jettyPoint, JETTY, NPCS, solids } from './world.js';
import { Paint, tickFlags } from './ships.js';
import { load, has, model, mat } from './models.js';
import { Vessel, Foe, wrap, elevation, V0, G as GRAV } from './vessel.js';
import { Fx } from './fx.js';
import { $, initUI, show, hide, isOpen, toast, hud, purse, rankOf, texts } from './ui.js';
import { makeStorm } from './storm.js';
import * as snd from './audio.js';

const { sfx } = snd, V3 = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, rand = (a, b) => a + Math.random() * (b - a), pick = a => a[Math.random() * a.length | 0];
const touch = matchMedia('(pointer: coarse)').matches || new URLSearchParams(location.search).has('touch'), quality = save.gfx === 'high' || (save.gfx !== 'low' && !touch && !save.weak); document.documentElement.classList.toggle('touch', touch);
const bar = p => { $('loadbar').style.width = p + '%'; return new Promise(r => setTimeout(r, 16)); };

let R, scene, cam, gfx, storm, reefT = 0, sea, world, fx, me, captain, hand, lamp, foes = [], shots = [], crates = [], marks = [], queue = [];
let mode = 'title', view = { yaw: .4, pitch: -.05 }, orbit = { yaw: .5, pitch: .2, zoom: 1 }, P = { x: 0, y: 0, z: 0, vy: 0, swim: false, step: 0 }, gun = null, aim = { yaw: 0, pitch: .06 }, carry = null, shot = 40, hold = save.hold || [], prog = 0, act = null, holding = false, shake = 0, grace = 80, spawnT = 0, titleT = 0, shopLook = false, stockT = 0, edgeT = 0, near = '';
const keys = new Set(), stick = { x: 0, y: 0 }; let noDraw = false; const isT = /[?&]test/.test(location.search);

const G = { started: false, touch, voyage: save.voyage || null, get me() { return me; }, where: () => mode === 'land' ? P : me };

// ---------- setup ----------
async function boot() {
  $('loadtxt').textContent = t('loading'); await bar(10);
  try { R = new THREE.WebGLRenderer({ canvas: $('view'), antialias: !quality, powerPreference: 'high-performance' }); } catch { $('loadtxt').textContent = t('noGL'); return; }
  R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = quality ? .92 : 1.05; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(60, 1, .12, 4200); scene.add(cam); cam.layers.enable(1); size(); addEventListener('resize', size); await bar(12);
  await Promise.all([loadNature(), load(['gear', 'land', 'flora', save.ship], q => { $('loadbar').style.width = 12 + q * 50 + '%'; }, !quality)]);
  sea = makeSea(R, scene, quality); if (quality) { gfx = makeGfx(R, scene, sea); size(); } storm = makeStorm(scene, quality); env.day = .315; await bar(40); world = makeWorld(scene, quality); await bar(75); fx = new Fx(scene, quality ? 800 : 420);
  me = new Vessel(scene, save.ship, save.equip); moor(); me.sailNow = 1; captain = model('captain', { coat: mat('coat', '#7a2a1e') }); lamp = new THREE.PointLight('#ffc46b', 0, 22, 1.6); scene.add(lamp); seat(); makeHand(); await bar(90);
  initUI(G); if (G.voyage) markDigs(); input(); $('start').hidden = false; await bar(100); $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 700); last = performance.now(); requestAnimationFrame(loop);
  load(Object.keys(SHIPS).filter(k => k !== save.ship), null, !quality).catch(() => {}); // the other two ships arrive in the background
}
let ratio = Math.min(devicePixelRatio || 1, quality ? 1.5 : 1.4), slow = 0, drops = 0;
function size() { const w = innerWidth, h = innerHeight; R.setPixelRatio(ratio); R.setSize(w, h, false); gfx?.size(w * ratio, h * ratio); cam.aspect = w / h; cam.updateProjectionMatrix(); }
const berth = () => jettyPoint(JETTY.len + me.d.B / 2 + 1.5);
function moor() { const [x, z] = berth(); Object.assign(me, { x, z, yaw: wrap(Math.atan2(-JETTY.dz, JETTY.dx)), speed: 0, sail: 0, sailNow: 0, anchor: true, sinking: 0, water: 0, steer: 0, rudder: 0 }); me.pose(0); shot = maxShot(); }
const maxShot = () => 20 + SHIPS[save.ship].guns * 14;
function seat() { captain.position.set(0, me.m.helm.y, me.m.helm.z - .1); me.m.body.add(captain); }
function makeHand() { hand = new THREE.Group(); cam.add(hand); const spade = model('spade'); spade.position.set(.40, -.46, -.72); spade.rotation.set(-.5, .35, -.16); const chest = model('chest'); chest.position.set(0, -.66, -.86); chest.rotation.y = .08; hand.add(spade, chest); hand.traverse(o => { o.castShadow = o.receiveShadow = false; o.layers.set(1); }); hand.spade = spade; hand.chest = chest; }

// ---------- title, shop, ship changes ----------
G.start = () => { snd.wake(); snd.music(false); if (!G.started) { G.started = true; me.sail = 0; me.sailNow = Math.min(me.sailNow, .4); const [x, z] = jettyPoint(JETTY.len - 3); land(x, z, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); sfx.bell(); } mode = G.back || 'land'; G.back = null; $('start').hidden = true; $('hud').hidden = false; document.body.className = ''; seatVisible(); if (!save.seenHelp) { save.seenHelp = true; store(); show('help'); } else lock(); };
G.toTitle = () => { G.back = mode === 'cannon' ? 'deck' : mode; if (mode === 'cannon') leaveGun(); mode = 'title'; unlock(); texts(); $('start').hidden = false; $('hud').hidden = true; snd.music(true); };
G.newShip = async type => { if (!has(type)) { $('fade').className = 'on'; try { await load([type], null, !quality); } finally { $('fade').className = ''; } } const keep = { x: me.x, z: me.z, yaw: me.yaw }, started = G.started; me.drop(); me = new Vessel(scene, type, save.equip); if (started) { moor(); G.back = 'land'; const [x, z] = jettyPoint(JETTY.len - 3); land(x, z, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); mode = 'title'; } else { Object.assign(me, keep); moor(); } me.sailNow = .2; seat(); };
G.applyLook = look => { me.dress(look || save.equip); seat(); };
G.opened = k => { holding = false; act = null; unlock(); if (k === 'shop') { shopLook = true; orbit2.yaw = k === 'shop' ? 2.5 : .6; me.shopSail = me.sail; } };
G.closed = k => { if (k === 'shop') shopLook = false; if (mode !== 'title' && !isOpen()) lock(); };
const seatVisible = () => { captain.visible = mode === 'helm' || mode === 'title' || shopLook; };
const orbit2 = { yaw: 2.5 };

// ---------- voyages ----------
let offers = null; G.offers = () => offers ||= [mkDig(1), mkDig(3), mkHunt()];
const DIG = ['vlieland', 'terschelling', 'ameland', 'schier', 'griend', 'wieringen', 'urk', 'schokland', 'marken'];
function mkDig(n) { const pool = n === 1 ? DIG.filter(i => ['vlieland', 'griend', 'wieringen', 'terschelling'].includes(i)) : [...DIG]; const a = []; while (a.length < n) { const id = pool.splice(Math.random() * pool.length | 0, 1)[0]; a.push(id); } const T = isle('texel'); a.sort((p, q) => Math.hypot(isle(p).x - T.x, isle(p).z - T.z) - Math.hypot(isle(q).x - T.x, isle(q).z - T.z)); return { lo: RARITY.common.pay, digs: a.map(id => ({ isle: id, ...digSpot(isle(id)), done: false })) }; }
function mkHunt() { const id = pick(['terschelling', 'ameland', 'urk', 'marken']), i = isle(id), r = rankOf(save.xp).xp, a = rand(0, 6.28); let x, z, n = 0; do { const q = a + n * .5; x = i.x + Math.cos(q) * 210; z = i.z + Math.sin(q) * 190; } while (nearestIsle(x, z).d < 70 && n++ < 12); return { pay: r > 1000 ? 650 : r > 300 ? 480 : 350, foe: { name: pick(FOES), isle: id, at: [x, z], type: r > 1000 ? 'spiegel' : r > 100 ? 'snauw' : 'jacht', done: false } }; }
const keep = () => { save.voyage = G.voyage; save.hold = hold; store(); };
G.takeVoyage = v => { G.voyage = v; offers = null; if (v.digs) markDigs(); else huntFoe(); sfx.bell(); keep(); };
G.dropVoyage = () => { if (G.voyage?.foe) foes.filter(f => f.hunt).forEach(f => { f.hunt = false; }); G.voyage = null; clearMarks(); keep(); };
const clearMarks = () => { marks.forEach(m => scene.remove(m)); marks = []; };
function markDigs() { clearMarks(); if (G.voyage.foe) { huntFoe(); return; } for (const d of G.voyage.digs) { if (d.done) continue; const p = new Paint(); for (const s of [1, -1]) for (let i = -4; i < 5; i++) p.box(.42, .05, .36, '#c22a1c', i * .27, .05 + Math.abs(i % 2) * .012, i * .27 * s, 0, s * -.785, 0); p.rod(V3(1.5, -.2, -1.2), V3(1.45, 2.1, -1.25), .035, '#7a5a3a').box(.62, .4, .03, '#c22a1c', 1.78, 1.85, -1.25); const m = p.mesh(); m.position.set(d.x, terrainH(d.x, d.z), d.z); const e = .8, gx = terrainH(d.x + e, d.z) - terrainH(d.x - e, d.z), gz = terrainH(d.x, d.z + e) - terrainH(d.x, d.z - e); m.rotation.set(Math.atan2(gz, 2 * e), 0, -Math.atan2(gx, 2 * e)); scene.add(m); m.dig = d; marks.push(m); } }
function huntFoe() { const f = G.voyage.foe; if (f.done || foes.some(q => q.hunt)) return; if (!has(f.type)) { setTimeout(() => G.voyage?.foe && huntFoe(), 800); return; } const q = new Foe(scene, f.type, ...f.at, f.name); q.hunt = true; foes.push(q); }
function rollFind() { const n = G.voyage?.digs?.length || 1, w = { common: n > 1 ? 40 : 62, rare: n > 1 ? 45 : 32, legend: n > 1 ? 15 : 6 }; let q = Math.random() * 100, r = 'common'; for (const k in w) { if (q < w[k]) { r = k; break; } q -= w[k]; } const all = FINDS.filter(f => f.r === r), fresh = all.filter(f => !save.finds[f.id] && !hold.includes(f.id)); return pick(fresh.length ? fresh : all); }
function gainXP(n) { const a = rankOf(save.xp); save.xp += n; const b = rankOf(save.xp); if (a !== b) { sfx.find(); toast('tRank', false, L(b)); } }
function handIn() { const ids = [...hold]; if (carry) ids.push(carry); hold.length = 0; carry = null; const res = ids.map(id => { const f = FINDS.find(q => q.id === id), r = RARITY[f.r], pay = Math.round(r.pay * (save.finds[id] ? 1 : 1.5)); save.finds[id] = (save.finds[id] || 0) + 1; save.g += pay; gainXP(r.xp); return { f, pay }; }); if (res.length) { sfx.coin(); purse(); } keep(); show('cabinet', res); }

// ---------- moving between ship and shore ----------
function land(x, z, yaw) { mode = 'land'; P.x = x; P.z = z; P.vy = 0; P.y = Math.max(groundH(x, z), seaHeight(x, z) - .9); if (yaw != null) view.yaw = yaw; view.pitch = -.04; seatVisible(); }
function board() { const [lx] = me.toLocal(P.x, P.z), l = me.m.ladder[lx > 0 ? 0 : 1]; mode = 'deck'; P.x = l.x * .7; P.z = l.z; P.y = l.y; view.yaw = wrap(view.yaw - me.yaw); if (carry) { hold.push(carry); carry = null; keep(); toast('tStowed'); } sfx.creak(); }
const atJetty = () => { const [x, z] = jettyPoint(JETTY.len - 2.5); return me.hullDist(x, z) < 11; };
function ashore(l) { if (!me.anchor) { toast('tNeedAnchor', true); return; } if (atJetty()) { const q = [-4, -2, 0, 2, 4].map(s => jettyPoint(JETTY.len - 1, s)).sort((a, b) => me.hullDist(...a) - me.hullDist(...b))[0]; land(...q, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); return; } const w = me.toWorld(l.side * (me.d.B / 2 + 1.6), 0, l.z), i = nearestIsle(me.x, me.z); if (i.d > 95) { toast('tCloser', true); return; } land(w.x, w.z, Math.atan2(i.i.x - w.x, i.i.z - w.z)); fx.splash(w.x, w.z, .7); sfx.splash(0); }
G.rescue = () => { if (mode === 'cannon') leaveGun(); mode = 'deck'; P.x = 0; P.z = me.m.helm.z - .3; P.y = me.H.walk(0, P.z); if (carry) { hold.push(carry); carry = null; } if (me.grounded || nearestIsle(me.x, me.z).d < 6) moor(); seatVisible(); };
G.respawn = () => { hold.length = 0; carry = null; keep(); const type = me.type; me.drop(); me = new Vessel(scene, type, save.equip); moor(); seat(); foes.forEach(f => { f.seen = false; }); const [x, z] = jettyPoint(JETTY.len - 6); land(x, z, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); grace = 40; };
const takeHelm = () => { mode = 'helm'; orbit.yaw = 0; orbit.pitch = .23; seatVisible(); sfx.creak(); };
const leaveHelm = () => { mode = 'deck'; me.steer = 0; P.x = 0; P.z = me.m.helm.z - .3; P.y = me.H.walk(P.x, P.z); view.yaw = wrap(orbit.yaw); view.pitch = -.05; seatVisible(); };
const takeGun = c => { mode = 'cannon'; gun = c; aim.yaw = 0; aim.pitch = .06; };
const leaveGun = () => { mode = 'deck'; P.x = gun.x - gun.side * 1.35; P.z = gun.z; P.y = gun.y; view.yaw = gun.side * Math.PI / 2; view.pitch = -.05; gun.mesh.rotation.set(0, 0, 0); gun = null; };

// ---------- what can I do here? ----------
function findAct() {
  if (mode === 'helm') return { k: 'aLeave', f: leaveHelm }; if (mode === 'cannon') return { k: 'aLeave', f: leaveGun };
  if (mode === 'deck') { const D = (o, r) => { const d = Math.hypot(P.x - o.x, P.z - o.z); return d < r && Math.abs(P.y - (o.y ?? P.y)) < 1 ? d : 9; }, l = [];
    for (const h of me.m.holes) if (h.open) l.push([D(h, 1.7) - .8, { k: 'aRepair', hold: 1.7, tick: .34, snd: sfx.hammer, f: () => { me.setHole(me.m.holes.indexOf(h), false); toast('tFixed'); } }]);
    if (me.water > .03) l.push([D(me.m.pump, 1.7) - .3, { k: 'aPump', hold: 99, tick: .85, snd: () => { sfx.pump(); me.water = Math.max(0, me.water - .055); me.pumpT = .9; } }]);
    l.push([D(me.m.helm, 1.9), { k: 'aWheel', f: takeHelm }], [D(me.m.capst, 1.9), { k: me.anchor ? 'aAnchorUp' : 'aAnchorDown', f: () => { me.anchor = !me.anchor; me.capSpin = me.anchor ? -6 : 4; sfx.chain(); toast(me.anchor ? 'tAnchorDown' : 'tAnchorUp'); } }]);
    for (const c of me.m.cannons) l.push([D({ x: c.x - c.side * .7, z: c.z, y: c.y }, 1.35) + .1, { k: 'aCannon', f: () => takeGun(c) }]); for (const q of me.m.ladder) l.push([D(q, 1.5) + .05, { k: atJetty() ? 'aAshore' : 'aSwim', f: () => ashore(q) }]);
    l.sort((a, b) => a[0] - b[0]); return l[0][0] < 3 ? l[0][1] : null; }
  if (mode === 'land') { for (const m of marks) if (!m.dig.done && Math.hypot(m.dig.x - P.x, m.dig.z - P.z) < 2.3 && !carry) return { k: 'aDig', hold: 3, tick: .6, snd: () => { sfx.dig(); fx.sand(m.dig.x, m.position.y, m.dig.z); hand.dig = 1; }, f: () => dug(m) };
    for (const n of NPCS) if (Math.hypot(n.x - P.x, n.z - P.z) < 2.9) return n.id === 'cabinet' ? { k: hold.length || carry ? 'aTalkC' : 'aCab', f: () => hold.length || carry ? handIn() : show('cabinet') } : { k: n.id === 'shop' ? 'aTalkS' : 'aTalkV', f: () => show(n.id === 'shop' ? 'shop' : 'voyages') };
    if (!me.sinking && me.hullDist(P.x, P.z) < (onJetty(P.x, P.z) ? 5 : 4)) return { k: 'aBoard', f: board }; }
  return null;
}
function dug(m) { m.dig.done = true; scene.remove(m); marks = marks.filter(q => q !== m); const f = rollFind(); carry = f.id; sfx.find(); fx.glint(m.dig.x, m.position.y, m.dig.z); if (G.voyage.digs.every(d => d.done)) { G.voyage = null; } keep(); setTimeout(() => show('found', f), 650); }
function doAct(dt) { const a = findAct(); if (!a || a.k !== act?.k) prog = 0; act = a; if (!a) return; if (!a.hold) return; if (holding) { const b = prog; prog += dt; if (Math.floor(prog / a.tick) !== Math.floor(b / a.tick) || !b) a.snd(); if (prog >= a.hold) { prog = 0; holding = false; a.f?.(); } } else prog = Math.max(0, prog - dt * 2); }
const pressAct = () => { if (isOpen() || mode === 'title') return; if (act && !act.hold) { act.f(); act = null; } else holding = true; };

// ---------- gunnery ----------
function shoot(p, yaw, el, foe, dmg = 1) { const c = Math.cos(el), d = V3(Math.sin(yaw) * c, Math.sin(el), Math.cos(yaw) * c); const m = new THREE.Mesh(ball, ballM); m.position.copy(p); scene.add(m); shots.push({ m, p: p.clone(), v: d.clone().multiplyScalar(V0), foe, dmg, life: 9 }); fx.smoke(p, d, quality ? 13 : 8); const q = cam.position.distanceTo(p); sfx.cannon(q); if (q < 30) shake = Math.max(shake, .35 * (1 - q / 40)); }
const ball = new THREE.SphereGeometry(.16, 8, 6), ballM = new THREE.MeshBasicMaterial({ color: '#15110f' });
function aimAt(p, T, err) { const R0 = Math.hypot(T.x - p.x, T.z - p.z), tof = R0 / (V0 * .96), x = T.x + Math.sin(T.yaw) * T.speed * tof + rand(-1, 1) * T.d.L * .2, z = T.z + Math.cos(T.yaw) * T.speed * tof + rand(-1, 1) * T.d.L * .2, r = Math.hypot(x - p.x, z - p.z); return [Math.atan2(x - p.x, z - p.z) + rand(-err, err), elevation(r, T.y + 1.3 - p.y) + rand(-err, err) * .35]; }
const muzzle = (s, c) => s.toWorld(c.x + c.side * 1.5, c.y + .75, c.z);
function foeFire(f, side, T) { f.m.cannons.filter(c => c.side === side).forEach((c, i) => queue.push([.15 + i * .16 + Math.random() * .08, () => { if (f.sinking) return; const p = muzzle(f, c); c.kick = 1; shoot(p, ...aimAt(p, T, (T.type === 'jacht' ? .062 : .05)), true); }])); }
function broadside() { const side = Math.sin(orbit.yaw) >= 0 ? 1 : -1, g = me.m.cannons.filter(c => c.side === side && c.load <= 0); if (!g.length) return; if (shot <= 0) { toast('tNoShot', true); return; } const vy = me.yaw + orbit.yaw, beam = me.yaw + side * Math.PI / 2; let T = null, best = 1e9; for (const f of foes) { if (f.sinking) continue; const r = Math.hypot(f.x - me.x, f.z - me.z), a = Math.abs(wrap(Math.atan2(f.x - me.x, f.z - me.z) - beam)); if (r < 230 && a < .75 && r < best) { best = r; T = f; } }
  g.forEach((c, i) => { if (shot <= 0) return; shot--; c.load = c.full = 6.5 + i * .16; queue.push([i * .16, () => { const p = muzzle(me, c); c.kick = 1; const a = T && !T.sinking ? aimAt(p, T, .03) : [beam + clamp(wrap(vy - beam), -.6, .6) + rand(-.02, .02), .11]; shoot(p, ...a, false); }]); }); }
function gunFire() { if (gun.load > 0) return; if (shot <= 0) { toast('tNoShot', true); return; } shot--; gun.load = gun.full = 2.4; gun.kick = 1; shoot(muzzle(me, gun), me.yaw + gun.side * Math.PI / 2 + aim.yaw, aim.pitch + .045 + me.roll * -gun.side * .5, false, 1.5); }
const fire = () => { if (isOpen()) return; if (mode === 'helm') broadside(); else if (mode === 'cannon') gunFire(); };
function hitMe(p) { const free = me.m.holes.map((h, i) => h.open ? -1 : i).filter(i => i >= 0); if (free.length) me.setHole(pick(free), true); me.water = Math.min(1, me.water + .035); shake = .8; sfx.hit(); fx.wood(p); toast('tHit', true); }
function hitFoe(f, p, d) { f.hp -= d; f.seen = true; fx.wood(p, 22); sfx.hit(); if (f.hp <= 0 && !f.sinking) { f.sinking = .01; toast('tSunkFoe'); gainXP(f.type === 'spiegel' ? 90 : f.type === 'snauw' ? 55 : 35); const n = { jacht: 2, snauw: 3, spiegel: 5 }[f.type]; for (let i = 0; i < n; i++) queue.push([2 + i * .5, () => crate(f.x + rand(-9, 9), f.z + rand(-9, 9), Math.round(rand(45, 85) / 5) * 5)]); if (f.hunt && G.voyage?.foe) { const pay = G.voyage.pay; queue.push([3.5, () => { save.g += pay; purse(); sfx.coin(); toast('tBounty', false, pay); keep(); }]); G.voyage = null; } keep(); } }
function crate(x, z, g) { const box = Math.random() < .5, m = new THREE.Group(), q = model(box ? 'crate' : 'barrel'); q.position.y = box ? -.5 : -.34; m.add(q); m.scale.setScalar(box ? 1.1 : 1.4); scene.add(m); crates.push({ m, x, z, g, t: 0, r: Math.random() * 6 }); }

// too slow for this device? Give up the most expensive things first, one step at a time
function ease() { const f = [() => { ratio = Math.min(ratio, 1); size(); }, () => { if (gfx) gfx.on.mirror = false; }, () => { if (gfx) gfx.on.ao = false; }, () => { ratio = .85; size(); }, () => { if (gfx) gfx.on.rays = false; ratio = .7; size(); }, () => { if (gfx && save.gfx !== 'high') { save.weak = true; store(); } }][drops++]; f?.(); } // still slow: start in the fast mode next time
// ---------- per frame ----------
let last = 0; function loop(now) { requestAnimationFrame(loop); let dt = (now - last) / 1000; last = now; if (dt > .25) dt = .05; slow = lerp(slow, dt, .04); if (slow > .031 && !isT) { slow = .018; ease(); } step(Math.min(dt, .05)); }
function step(dt) {
  const paused = !!isOpen() || mode === 'title', news = storm.update(dt, !paused, cam); if (news) { toast(news === 'come' ? 'tStorm' : 'tCalm', news === 'come'); if (news === 'come') sfx.bell(); }
  sea.update(dt, cam, me.m.group.position, mode === 'land' ? (quality ? 62 : 34) : me.d.L * .9 + 6); tickFlags(env.t);
  for (let i = queue.length - 1; i >= 0; i--) { queue[i][0] -= dt; if (queue[i][0] <= 0) queue.splice(i, 1)[0][1](); }
  if (mode === 'title' || shopLook) { const s = me.sail; me.sail = 1; me.update(dt); me.sail = mode === 'title' && !G.started ? 1 : s; } else if (paused) me.update(dt * .0001); else {
    steerShip(dt); me.update(dt, { ground: v => { toast('tGround', true); shake = .5; sfx.hit(); if (v > 5) { const f = me.m.holes.findIndex(h => !h.open); if (f >= 0) me.setHole(f, true); } }, sunk: () => { sfx.splash(0); if (mode === 'cannon') leaveGun(); setTimeout(() => { mode = 'land'; const [x, z] = jettyPoint(JETTY.len - 6); land(x, z); show('sunk'); }, 3600); }, fixed: () => toast('tFixed') });
    walk(dt); battle(dt); loot(dt); doAct(dt); place(dt); }
  world.update(dt, cam.position); fx.update(dt, R.domElement.height / (2 * Math.tan(cam.fov * Math.PI / 360))); sea.ships([me, ...foes].filter(f => f.sinking < 5)); camera(dt); paint();
  snd.ambience(env.t, Math.abs(me.speed), clamp(1 - nearestIsle(cam.position.x, cam.position.z).d / 60, 0, 1), env.storm); snd.tickMusic(); if (!noDraw) sea.reflect(R); if (Math.random() < dt * .05) sfx.gull(); if (!noDraw) { R.info.autoReset = false; R.info.reset(); R.toneMappingExposure = (quality ? .92 : 1.05) * (1 + env.night * .75 + env.storm * .22 * (1 - env.night)); sea.clouds(dt); // the eye adapts to the dark
    gfx ? gfx.render(cam) : R.render(scene, cam); }
}
function steerShip(dt) { const k = keys; if (me.swamp && (reefT -= dt) < 0) { reefT = 11; toast('tReef', true); } if (mode === 'helm') { me.steer = clamp((k.has('d') || k.has('arrowright') ? 1 : 0) - (k.has('a') || k.has('arrowleft') ? 1 : 0) + stick.x * 1.25, -1, 1); if (k.has('w') || k.has('arrowup') || k.has('up')) setSail(dt); if (k.has('s') || k.has('arrowdown') || k.has('down')) setSail(-dt); if (stick.y < -.6) setSail(dt * .8); if (stick.y > .6) setSail(-dt * .8); } else me.steer = 0;
  const r = Math.hypot(me.x - 170, me.z - 140); if (r > 1560) { const q = (r - 1560) * .09 * dt; me.x -= (me.x - 170) / r * q * 10; me.z -= (me.z - 140) / r * q * 10; if ((edgeT -= dt) < 0) { edgeT = 9; toast('tEdge', true); } } }
function setSail(d) { const a = me.sail; if (d > 0 && me.anchor) { if (!me.warned) { me.warned = true; toast('tAnchorFirst', true); setTimeout(() => { me.warned = false; }, 2500); } return; } me.sail = clamp(me.sail + d * .75, 0, 1); if ((a === 0 && me.sail > 0) || (a > 0 && me.sail === 0)) sfx.sail(); }
function walk(dt) {
  let f = 0, s = 0; const k = keys; if (mode === 'deck' || mode === 'land') { f = (k.has('w') || k.has('arrowup') ? 1 : 0) - (k.has('s') || k.has('arrowdown') ? 1 : 0) - stick.y; s = (k.has('d') || k.has('arrowright') ? 1 : 0) - (k.has('a') || k.has('arrowleft') ? 1 : 0) + stick.x; } const n = Math.hypot(f, s); if (n > 1) { f /= n; s /= n; } if (holding && act?.hold) f = s = 0;
  const sy = Math.sin(view.yaw), cy = Math.cos(view.yaw), run = k.has('shift') || (touch && n > .92) ? 1.55 : 1;
  if (mode === 'deck') { const v = 4.1 * run * dt, dx = (sy * f - cy * s) * v, dz = (cy * f + sy * s) * v, ok = (x, z) => { const y = me.H.walk(x, z); if (Math.abs(y - P.y) > .5 || Math.abs(z) > me.d.L / 2 - 1 || Math.abs(x) > me.H.half(z, y + .1) - .42) return false; for (const [a, b, r] of posts()) if (Math.hypot(x - a, z - b) < r && Math.hypot(P.x - a, P.z - b) > Math.hypot(x - a, z - b)) return false; return true; }; if (ok(P.x + dx, P.z)) P.x += dx; if (ok(P.x, P.z + dz)) P.z += dz; P.y = lerp(P.y, me.H.walk(P.x, P.z), Math.min(1, dt * 14)); P.step += n * v * 1.6; }
  if (mode === 'land') { const w = seaHeight(P.x, P.z), v = (P.swim ? 4.6 : 5.0 * run) * dt, dx = (sy * f - cy * s) * v, dz = (cy * f + sy * s) * v; let x = P.x + dx, z = P.z + dz; for (const o of solids) { const a = x - o.x, b = z - o.z, d = Math.hypot(a, b), r = o.r + .35; if (d < r && d > .001) { x = o.x + a / d * r; z = o.z + b / d * r; } } const h0 = groundH(P.x, P.z), h1 = groundH(x, z); if (!(h1 - h0 > 1.0 && !P.swim && h1 - P.y > .9)) { if (P.swim && onJetty(x, z) && !onJetty(P.x, P.z) && me.hullDist(x, z) > 0) { /* climb the jetty ladder */ } if (me.hullDist(x, z) > .3 || onJetty(x, z) || me.hullDist(P.x, P.z) <= .3) { P.x = x; P.z = z; } } const g = groundH(P.x, P.z); P.swim = g < w - 1.15; if (P.swim) { P.y = lerp(P.y, w - 1.28, Math.min(1, dt * 6)); P.vy = 0; } else { P.vy -= 18 * dt; P.y += P.vy * dt; if (P.y <= g) { P.y = P.y < g - .02 ? lerp(P.y, g, Math.min(1, dt * 16)) : g; P.vy = 0; if (k.has(' ')) P.vy = 5.6; } } P.step += n * v * 1.5; }
}
const POSTS = { jacht: [[0, .9, .5]], snauw: [[0, 6.3, .6], [0, -2.6, .6]], spiegel: [[0, 11, .75], [0, -.6, .8], [0, -11.3, .6]] }; let postCache = null;
function posts() { if (postCache?.m !== me.m) { postCache = { m: me.m, l: [...POSTS[me.type], [0, me.m.capst.z + 1.3, .75], [0, me.m.helm.z + .75, .62], ...me.m.cannons.map(c => [c.x, c.z, .62])] }; } return postCache.l; }
function battle(dt) {
  const T = isle('texel'), home = Math.hypot(me.x - T.x, me.z - T.z) < 270; grace -= dt; const safe = home || grace > 0 || (mode === 'land' && me.anchor);
  if ((spawnT -= dt) < 0) { spawnT = 14; if (foes.length < (quality ? 4 : 3) && has('snauw') && has('jacht') && has('spiegel')) for (let n = 0; n < 20; n++) { const a = rand(0, 6.28), r = rand(300, 1350), x = 170 + Math.cos(a) * r, z = 140 + Math.sin(a) * r; if (Math.hypot(x - me.x, z - me.z) < 420 || Math.hypot(x - T.x, z - T.z) < 480 || nearestIsle(x, z).d < 60) continue; const q = save.xp > 700 ? .2 : save.xp > 200 ? .08 : 0, k = Math.random(); foes.push(new Foe(scene, k < q ? 'spiegel' : k < .5 ? 'snauw' : 'jacht', x, z, pick(FOES))); break; } }
  for (const f of foes) { f.think(dt, me, safe || foes.some(o => o !== f && o.seen && !o.sinking && !f.hunt), foeFire); if (f.first && mode !== 'land') { toast('tSail', true); sfx.bell(); } f.first = false; f.update(dt); const dx = f.x - me.x, dz = f.z - me.z, d = Math.hypot(dx, dz), m = (f.d.B + me.d.B) / 2 + 5; if (d < m && !f.sinking) { const q = (m - d) * dt * 3; f.x += dx / d * q; f.z += dz / d * q; me.x -= dx / d * q; me.z -= dz / d * q; } if (f.dead || (!f.hunt && d > 1500)) { f.drop(); f.gone = true; } } foes = foes.filter(f => !f.gone);
  for (const s of shots) { s.life -= dt; for (let i = 0; i < 2; i++) { s.v.y -= GRAV * dt / 2; s.p.addScaledVector(s.v, dt / 2); if (s.foe) { if (!me.sinking && me.hitTest(s.p)) { hitMe(s.p); s.life = 0; break; } } else { const f = foes.find(q => !q.sinking && q.hitTest(s.p)); if (f) { hitFoe(f, s.p, s.dmg); s.life = 0; break; } } } s.m.position.copy(s.p); if (s.life > 0 && s.p.y < seaHeight(s.p.x, s.p.z)) { fx.splash(s.p.x, s.p.z); sfx.splash(cam.position.distanceTo(s.p)); s.life = 0; } else if (s.life > 0 && s.p.y < terrainH(s.p.x, s.p.z)) { fx.sand(s.p.x, s.p.y, s.p.z); s.life = 0; } if (s.life <= 0) scene.remove(s.m); } shots = shots.filter(s => s.life > 0);
  for (const b of [me, ...foes]) if (b.slam && b.speed > 3) { const d = cam.position.distanceTo(b.m.group.position); if (d < 160) { fx.bow(b, clamp(b.speed / 9, .4, 1.3)); if (d < 70) sfx.slam(d); if (b === me && mode !== 'land') shake = Math.max(shake, .16); } }
  if (me.speed > 4 && Math.random() < dt * me.speed * 1.6) { const a = me.toWorld(rand(-1, 1) * me.d.B * .22, 0, me.d.L * .44); fx.add(a.x, seaHeight(a.x, a.z) + .2, a.z, rand(-2, 2), rand(1.5, 3.8), rand(-2, 2), .8, .6, 1.8, [.92, .97, 1], .5, 8, .4); }
}
function loot(dt) { for (const c of crates) { c.t += dt; c.m.position.set(c.x, seaHeight(c.x, c.z) + .1 - Math.max(0, c.t - 110) * .1, c.z); c.m.rotation.set(Math.sin(env.t + c.r) * .25, c.r, Math.cos(env.t * .8 + c.r) * .25); if (me.hullDist(c.x, c.z) < 3.2 || (mode === 'land' && Math.hypot(P.x - c.x, P.z - c.z) < 2)) { c.got = true; save.g += c.g; purse(); keep(); sfx.coin(); toast('tCargo', false, c.g); fx.glint(c.x, c.m.position.y, c.z); } if (c.got || c.t > 125) scene.remove(c.m); } crates = crates.filter(c => !c.got && c.t < 125); }
function place() { const n = nearestIsle(me.x, me.z), id = n.d < 85 ? n.i.id : ''; if (id && id !== near && mode === 'helm') toast(id === 'texel' ? 'tMoor' : 'tLandHere', false, n.i.name); near = id; if (atJetty() && me.anchor && shot < maxShot()) { shot = maxShot(); toast('tStocked'); } if (mode === 'land') { const m = marks.find(q => Math.hypot(q.dig.x - P.x, q.dig.z - P.z) < 14); if (m && !m.told) { m.told = true; toast('tDisturbed'); } } }

// ---------- camera ----------
const Q = new THREE.Quaternion(), Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), QI = new THREE.Quaternion(), E = new THREE.Euler(), cp = V3(0, 0, 0), ct = V3(0, 0, 0); let snapCam = true, fov = 60, wasMode = '';
function shipView(p, yaw, pitch, k) { me.m.group.updateMatrixWorld(); me.toWorld(p.x, p.y, p.z, cam.position); Q1.setFromEuler(E.set(0, me.yaw, 0, 'YXZ')); Q2.copy(me.m.group.quaternion).multiply(Q.copy(Q1).invert()); Q.copy(QI).slerp(Q2, k); cam.quaternion.copy(Q).multiply(Q1).multiply(Q2.setFromEuler(E.set(pitch, yaw + Math.PI, 0, 'YXZ'))); }
function camera(dt) {
  shake = Math.max(0, shake - dt * 1.8); let F = 62; const w = innerWidth, h = innerHeight, tall = w < 760; hand.visible = false; captain.visible = mode === 'helm' || mode === 'title' || shopLook;
  if (mode === 'title' || shopLook) { if (!drag) (shopLook ? orbit2.yaw += dt * .10 : titleT += dt); const d = me.d, a = shopLook ? me.yaw + orbit2.yaw : me.yaw + 2.72 + Math.sin(titleT * .07) * .55 + orbit2.drag, r = d.L * (shopLook ? 1.12 : 1.02) * (tall ? 1.35 : 1) + 7, y = me.y; cp.set(me.x + Math.sin(a) * r, y + d.L * (shopLook ? .30 : .17) + 2.4, me.z + Math.cos(a) * r); ct.set(me.x, y + d.L * .31 + 1, me.z); cam.position.copy(cp); cam.position.y = Math.max(cam.position.y, seaHeight(cp.x, cp.z) + 1.4, groundH(cp.x, cp.z) + 2); cam.lookAt(ct); F = 46; if (shopLook) tall ? cam.setViewOffset(w, h, 0, h * .24, w, h) : cam.setViewOffset(w, h, w * .17, 0, w, h); else tall ? cam.setViewOffset(w, h, 0, h * .06, w, h) : cam.setViewOffset(w, h, -w * .15, h * .20, w, h); if (!cam.offs) cam.offs = true; }
  else { if (cam.offs) { cam.clearViewOffset(); cam.offs = false; }
    if (mode === 'helm') { const d = me.d, r = d.cam * orbit.zoom * (tall ? 1.18 : 1), a = me.yaw + orbit.yaw, c = Math.cos(orbit.pitch); cp.set(me.x - Math.sin(a) * c * r, me.y + d.L * .30 + Math.sin(orbit.pitch) * r, me.z - Math.cos(a) * c * r); cp.y = Math.max(cp.y, seaHeight(cp.x, cp.z) + 1.2, terrainH(cp.x, cp.z) + 1.5); ct.set(me.x + Math.sin(a) * d.L * .3, me.y + d.L * .27, me.z + Math.cos(a) * d.L * .3); if (wasMode !== 'helm') cam.position.copy(cp); else cam.position.lerp(cp, Math.min(1, dt * 9)); cam.lookAt(ct); F = 58 + clamp(me.speed, 0, 14) * .7; }
    if (mode === 'deck') shipView({ x: P.x, y: P.y + 1.66 + Math.sin(P.step * 2) * .035, z: P.z }, view.yaw, view.pitch, .5);
    if (mode === 'cannon') { const b = gun.side * Math.PI / 2; gun.mesh.rotation.set(-aim.pitch, aim.yaw, 0, 'YXZ'); shipView({ x: gun.x - gun.side * (1.75 - gun.kick * .1), y: gun.y + 1.42, z: gun.z - Math.sin(aim.yaw) * 1.2 }, b + aim.yaw, aim.pitch - .06, .5); F = 52; }
    if (mode === 'land') { cam.position.set(P.x, P.y + 1.66 + (P.swim ? 0 : Math.sin(P.step * 2) * .04), P.z); if (P.swim) cam.position.y = Math.max(cam.position.y, seaHeight(P.x, P.z) + .3); cam.quaternion.setFromEuler(E.set(view.pitch, view.yaw + Math.PI, 0, 'YXZ')); hand.visible = !P.swim; hand.chest.visible = !!carry; hand.spade.visible = !carry; hand.dig = Math.max(0, (hand.dig || 0) - dt * 2.2); hand.position.set((tall ? -.2 : 0) + Math.sin(P.step) * .012, Math.abs(Math.cos(P.step)) * .012 - Math.sin(hand.dig * 3.1) * .18, -Math.sin(hand.dig * 3.1) * .22); hand.spade.rotation.x = -.5 - Math.sin(hand.dig * 3.1) * .8; } }
  wasMode = mode; if (shake > 0) { cam.position.x += rand(-1, 1) * shake * .12; cam.position.y += rand(-1, 1) * shake * .12; } if (tall) F += 8; if (Math.abs(fov - F) > .05) { fov = lerp(fov, F, Math.min(1, dt * 5)); cam.fov = fov; cam.updateProjectionMatrix(); }
  if (mode === 'land') lamp.position.copy(cam.position); else me.toWorld(0, me.m.helm.y + 2.6, me.m.helm.z, lamp.position); lamp.intensity = Math.max(env.night, env.storm * .45) * (mode === 'land' ? 26 : 60);
}

// ---------- HUD ----------
let hudT = 0; const bearing = (x, z) => { const a = mode === 'land' ? P : me; return Math.atan2(x - a.x, -(z - a.z)); };
function goal() {
  const v = G.voyage, aboard = mode !== 'land', at = (k, o, ...a) => ({ s: t(k, ...a), o }), shipO = { x: me.x, z: me.z }, npc = id => NPCS.find(n => n.id === id), T = isle('texel');
  const sail = (o, k, name) => me.anchor ? at('oAnchor', o) : mode !== 'helm' ? at('oHelm', o) : at(k, o, name); const target = v?.digs?.filter(d => !d.done).sort((a, b) => Math.hypot(a.x - me.x, a.z - me.z) - Math.hypot(b.x - me.x, b.z - me.z))[0];
  if (carry && mode === 'land' && edge(T, P.x, P.z) > 1.7) return at('oBoard', shipO);
  if (target) { const i = isle(target.isle); if (!aboard) return edge(i, P.x, P.z) < 2.1 ? at('oDig', target, i.name) : at('oBoard', shipO); return nearestIsle(me.x, me.z).i === i && nearestIsle(me.x, me.z).d < 80 ? at('oLand', target, i.name) : sail(target, 'oSailTo', i.name); }
  if (hold.length || carry) { if (!aboard) return edge(T, P.x, P.z) < 1.9 ? at('oHand', npc('cabinet')) : at('oBoard', shipO); const [x, z] = jettyPoint(JETTY.len); return atJetty() && me.anchor ? at('oLand', { x, z }, 'Texel') : sail({ x, z }, 'oReturn'); }
  if (v?.foe) { const f = foes.find(q => q.hunt), o = f ? { x: f.x, z: f.z } : { x: v.foe.at[0], z: v.foe.at[1] }; return aboard ? sail(o, 'oHunt', v.foe.name) : at('oBoard', shipO); }
  if (!aboard && edge(T, P.x, P.z) < 1.9) return at('oTalk', npc('voyage')); return aboard && !(atJetty() && me.anchor) ? at('oFree', npc('voyage')) : at('oTalk', npc('voyage'));
}
const wasLoading = { 1: false, '-1': false };
function gunState() { // reload progress per side, for the HUD
  const o = { look: Math.sin(orbit.yaw) >= 0 ? 1 : -1 }; for (const s of [1, -1]) { const l = me.m.cannons.filter(c => c.side === s), t = Math.max(...l.map(c => c.load)); o[s] = { t, bars: l.map(c => c.load > 0 ? 1 - c.load / (c.full || 1) : 1) }; if (wasLoading[s] && t <= 0 && mode !== 'land') sfx.ready(); wasLoading[s] = t > 0; }
  if (gun) o.gun = { t: gun.load, p: gun.load > 0 ? 1 - gun.load / (gun.full || 1) : 1 }; o.show = mode === 'helm' || mode === 'cannon' || (mode === 'deck' && (o[1].t > 0 || o[-1].t > 0)); return o;
}
function paint() {
  if ((hudT -= 1) > 0 || $('hud').hidden) return; hudT = 3; const g = goal(), a = mode === 'land' ? P : me, vy = mode === 'land' ? view.yaw : mode === 'helm' ? me.yaw + orbit.yaw : mode === 'cannon' ? me.yaw + gun.side * Math.PI / 2 + aim.yaw : me.yaw + view.yaw, m = [];
  if (mode === 'land') m.push({ b: bearing(me.x, me.z), c: '#ffffff' }); for (const f of foes) if (!f.sinking && Math.hypot(f.x - a.x, f.z - a.z) < 380) m.push({ b: bearing(f.x, f.z), c: '#e8412a' }); if (g.o) m.push({ b: bearing(g.o.x, g.o.z), c: '#f0b83a' });
  hud({ bearing: Math.PI - vy, marks: m, goal: g.s, dist: g.o ? Math.round(Math.hypot(g.o.x - a.x, g.o.z - a.z) / 5) * 5 : 0, wind: (me.yaw - env.windA) * 57.2958, wf: me.wind(), sail: me.sail, water: me.water, leaks: me.leaks, shot, hold: hold.length + (carry ? 1 : 0), aim: mode === 'cannon', helm: mode === 'helm', guns: gunState(), swamp: me.swamp, act: isOpen() ? null : act && t(act.k), prog: act?.hold && act.hold < 50 ? prog / act.hold : 0 });
}

// ---------- input ----------
let drag = null; orbit2.drag = 0; const canvas = $('view'); let locked = false;
function lock() { if (touch || mode === 'title' || isT) return; try { const p = canvas.requestPointerLock?.(); p?.catch?.(() => {}); } catch { /* fall back to dragging */ } }
function unlock() { if (document.pointerLockElement) document.exitPointerLock(); keys.clear(); }
function look(dx, dy, k = 1) { const s = .0023 * k; if (mode === 'helm') { orbit.yaw = wrap(orbit.yaw - dx * s * 1.15); orbit.pitch = clamp(orbit.pitch + dy * s, -.12, 1.15); } else if (mode === 'cannon') { aim.yaw = clamp(aim.yaw - dx * s * .7, -.65, .65); aim.pitch = clamp(aim.pitch - dy * s * .7, -.12, .42); } else if (mode === 'title' || shopLook) { orbit2.yaw -= dx * s * 2; orbit2.drag -= dx * s; } else { view.yaw = wrap(view.yaw - dx * s); view.pitch = clamp(view.pitch - dy * s, -1.35, 1.3); } }
function input() {
  document.addEventListener('pointerlockchange', () => { locked = document.pointerLockElement === canvas; });
  addEventListener('keydown', e => { const k = e.key.toLowerCase(); if (['arrowup', 'arrowdown', 'arrowleft', 'arrowright', ' '].includes(k) && !isOpen() && mode !== 'title') e.preventDefault(); if (k === 'escape' && isOpen() && isOpen() !== 'sunk') { hide(); return; } if (e.repeat || mode === 'title') return; if (k === 'm') { if (isOpen() === 'map') hide(); else if (!isOpen()) show('map'); return; } if (isOpen()) return; keys.add(k); if (k === 'e') pressAct(); if (k === ' ' && (mode === 'helm' || mode === 'cannon')) fire(); });
  addEventListener('keyup', e => { const k = e.key.toLowerCase(); keys.delete(k); if (k === 'e') holding = false; }); addEventListener('blur', () => { keys.clear(); holding = false; });
  document.addEventListener('mousemove', e => { if (locked) look(e.movementX, e.movementY); });
  canvas.addEventListener('pointerdown', e => { snd.wake(); if (mode === 'title') snd.music(true); drag = { id: e.pointerId, x: e.clientX, y: e.clientY, m: 0 }; try { canvas.setPointerCapture(e.pointerId); } catch { /* synthetic event */ } if (!touch && mode !== 'title' && !isOpen()) { if (locked) fire(); else lock(); } });
  canvas.addEventListener('pointermove', e => { if (!drag || drag.id !== e.pointerId || locked) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; drag.m += Math.abs(dx) + Math.abs(dy); look(-dx * (touch ? -1 : -1), dy, touch ? 2.1 : 1.6); });
  const up = e => { if (drag?.id === e.pointerId) { if (!touch && !locked && drag.m < 5 && mode !== 'title' && !isOpen()) fire(); drag = null; } }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('contextmenu', e => e.preventDefault());
  canvas.addEventListener('wheel', e => { orbit.zoom = clamp(orbit.zoom * (1 + Math.sign(e.deltaY) * .08), .55, 1.8); }, { passive: true });
  const A = $('act'); A.addEventListener('pointerdown', e => { e.preventDefault(); snd.wake(); pressAct(); }); for (const k of ['pointerup', 'pointercancel', 'pointerleave']) A.addEventListener(k, () => { holding = false; });
  const S = $('stick'), nub = S.firstElementChild; let sid = null; const mv = e => { if (e.pointerId !== sid) return; const r = S.getBoundingClientRect(); let x = (e.clientX - r.left - r.width / 2) / (r.width / 2), y = (e.clientY - r.top - r.height / 2) / (r.height / 2); const n = Math.hypot(x, y); if (n > 1) { x /= n; y /= n; } stick.x = Math.abs(x) < .12 ? 0 : x; stick.y = Math.abs(y) < .12 ? 0 : y; nub.style.transform = `translate(${x * 38}px,${y * 38}px)`; }; S.addEventListener('pointerdown', e => { sid = e.pointerId; try { S.setPointerCapture(sid); } catch { /* synthetic event */ } mv(e); }); S.addEventListener('pointermove', mv); for (const k of ['pointerup', 'pointercancel']) S.addEventListener(k, e => { if (e.pointerId !== sid) return; sid = null; stick.x = stick.y = 0; nub.style.transform = ''; });
  for (const [id, k] of [['pup', 'up'], ['pdown', 'down']]) { const b = $(id); b.addEventListener('pointerdown', e => { e.preventDefault(); keys.add(k); }); for (const q of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(q, () => keys.delete(k)); } $('pfire').addEventListener('pointerdown', e => { e.preventDefault(); fire(); });
  addEventListener('pagehide', keep);
}
if (isT) window.T = { G, env, step, get s() { return { mode, P, me, foes, shots, hold, carry, shot, view, orbit, act, crates, marks, aim, gun }; }, set: o => { if ('noDraw' in o) noDraw = o.noDraw; if (o.shot != null) shot = o.shot; if (o.mode) mode = o.mode; if (o.view) Object.assign(view, o.view); if (o.orbit) Object.assign(orbit, o.orbit); if (o.P) Object.assign(P, o.P); if (o.grace != null) grace = o.grace; if (o.hold) hold = o.hold; }, land, board, walkTo: a => { const [x, z] = jettyPoint(a); land(x, z, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); }, takeHelm, takeGun, pressAct, fire, addFoe: (ty, x, z) => { const f = new Foe(scene, ty, x, z, 'Test'); foes.push(f); return f; }, dug, npc: id => { const n = NPCS.find(q => q.id === id); land(n.x + 1, n.z + 1, 0); }, save, get storm() { return storm; }, gfx: () => gfx, ease, ready: () => ['jacht', 'snauw', 'spiegel'].every(has), clouds: () => sea.clouds(0, true), info: () => R.info.render, scene, get cam() { return cam; } };
boot().catch(e => { console.error(e); const l = $('loadtxt'); if (l) l.textContent = t('loadFail'); });
