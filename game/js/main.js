// Game loop: input, camera, walking, digging, voyages and battles.
import * as THREE from '../vendor/three.module.min.js';
import { SHIPS, FINDS, RARITY, FOES } from './data.js';
import { t, L } from './i18n.js';
import { save, store } from './save.js';
import { makeSea, loadNature, env, seaHeight, bob } from './sea.js';
import { makeGfx } from './gfx.js';
import { Story } from './story.js';
import { makeWorld, groundH, terrainH, isle, edge, nearestIsle, digSpot, onJetty, jettyPoint, JETTY, NPCS, solids } from './world.js';
import { Paint, tickFlags } from './ships.js';
import { Forts, Raid } from './fort.js';
import { FORTS } from './terrain.js';
import { load, loadFolk, FOLK, has, model, mat } from './models.js';
import { flagTex, loadArt } from './art.js';
import { Human, Self, steerer, landFloor, deckFloor, inHand, ELBOW } from './people.js';
import { makeLife } from './life.js';
import { Boarding } from './boarding.js';
import { Vessel, Foe, wrap, elevation, V0, G as GRAV } from './vessel.js';
import { Fx } from './fx.js';
import { Debris } from './fracture.js';
import { $, initUI, show, hide, isOpen, toast, hud, purse, rankOf, texts } from './ui.js';
import { makeStorm } from './storm.js';
import * as snd from './audio.js';

const { sfx } = snd, V3 = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, rand = (a, b) => a + Math.random() * (b - a), pick = a => a[Math.random() * a.length | 0];
const touch = matchMedia('(pointer: coarse)').matches || new URLSearchParams(location.search).has('touch'), quality = save.gfx === 'high' || (save.gfx !== 'low' && !touch && !save.weak); document.documentElement.classList.toggle('touch', touch);
const bar = p => { $('loadbar').style.width = p + '%'; return new Promise(r => setTimeout(r, 16)); };

let R, scene, cam, gfx, story, storm, sea, world, fx, forts, me, captain, self, life, debris, hand, lamp, foes = [], shots = [], crates = [], marks = [], queue = [];
let mode = 'title', view = { yaw: .4, pitch: -.05 }, orbit = { yaw: .5, pitch: .2, zoom: 1 }, P = { x: 0, y: 0, z: 0, vy: 0, swim: false, step: 0 }, gun = null, aim = { yaw: 0, pitch: .06 }, carry = null, shot = 40, hold = save.hold || [], prog = 0, act = null, holding = false, shake = 0, grace = 80, spawnT = 0, titleT = 0, shopLook = false, stockT = 0, edgeT = 0, near = '';
const keys = new Set(), stick = { x: 0, y: 0 }; let noDraw = false; const isT = /[?&]test/.test(location.search);

const G = { started: false, touch, voyage: save.voyage || null, get me() { return me; }, where: () => mode === 'land' ? P : me };

// ---------- setup ----------
async function boot() {
  $('loadtxt').textContent = t('loading'); await bar(10);
  try { R = new THREE.WebGLRenderer({ canvas: $('view'), antialias: !quality, powerPreference: 'high-performance' }); } catch { $('loadtxt').textContent = t('noGL'); return; }
  if (!quality) phoneLook();
  R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = quality ? .92 : 1.05; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(60, 1, .12, 4200); scene.add(cam); cam.layers.enable(1); size(); addEventListener('resize', size); await bar(12);
  Vessel.many = quality; let part = 0; const folkP = loadFolk(FOLK, !quality).then(() => { part = 1; });
  await Promise.all([folkP, loadArt(!quality), loadNature(!quality), load(['gear', 'land', 'city', 'town', 'fort', 'flora', 'animals', save.ship], q => { $('loadbar').style.width = 12 + q * 50 + '%'; }, !quality)]);
  sea = makeSea(R, scene, quality); if (quality) { gfx = makeGfx(R, scene, sea); size(); } storm = makeStorm(scene, quality); env.day = .315; await bar(40); world = makeWorld(scene, quality); await bar(75); fx = new Fx(scene, quality ? 16000 : 2400); const splint = mat('oak').clone(); splint.vertexColors = false; splint.color.set('#a9794a'); debris = new Debris(scene, splint, quality ? 420 : 140);
  me = new Vessel(scene, save.ship, save.equip); moor(); me.sailNow = 1; captain = new Human('captain', { coat: '#7a2a1e', seed: .4 }); lamp = new THREE.PointLight('#ffc46b', 0, 22, 1.6); scene.add(lamp); seat(); self = new Self(scene); life = makeLife(scene, fx, quality); makeHand(); forts = new Forts(scene, ctx, save); await bar(90);
  story = G.story = new Story({ scene, save, P, me: () => me, foes: () => foes, has, spawn: (ty, x, z, n) => { const f = new Foe(scene, ty, x, z, n); foes.push(f); return f; }, forts, storm, xmark, unmark: m => { scene.remove(m); marks = marks.filter(q => q !== m); }, show: (...a) => show(...a), toast: (...a) => toast(...a), sfx, fx, pay: (g, x) => { save.g += g; purse(); sfx.coin(); gainXP(x); }, keep: () => keep(), name: o => L(o), npc: id => NPCS.find(n => n.id === id), look: () => G.applyLook() });
  initUI(G); if (G.voyage) markDigs(); input(); $('start').hidden = false; await bar(100); $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 700); last = performance.now(); requestAnimationFrame(loop);
  load(Object.keys(SHIPS).filter(k => k !== save.ship), null, !quality).catch(() => {}); // the other two ships arrive in the background
}
let ratio = Math.min(devicePixelRatio || 1, quality ? 1.5 : 1.4), slow = 0, drops = 0;
function size() { const w = innerWidth, h = innerHeight; R.setPixelRatio(ratio); R.setSize(w, h, false); gfx?.size(w * ratio, h * ratio); cam.aspect = w / h; cam.updateProjectionMatrix(); }
const berth = () => jettyPoint(JETTY.len + me.d.B / 2 + 1.5);
function moor() { const [x, z] = berth(); Object.assign(me, { x, z, yaw: wrap(Math.atan2(-JETTY.dz, JETTY.dx)), speed: 0, sail: 0, sailNow: 0, anchor: true, sinking: 0, water: 0, steer: 0, rudder: 0 }); me.pose(0); shot = maxShot(); }
const maxShot = () => 20 + SHIPS[save.ship].guns * 14;
function seat() { captain.g.position.set(0, me.m.helm.y, me.m.helm.z - .1); me.m.body.add(captain.g); }
function makeHand() { hand = new THREE.Group(); cam.add(hand); const spade = model('spade'); spade.position.set(.40, -.46, -.72); spade.rotation.set(-.5, .35, -.16); const chest = model('chest'); chest.position.set(0, -.56, -.64); chest.rotation.y = .08; const grip = (o, x, y, z) => { const g = new THREE.Object3D(); g.position.set(x, y, z); o.add(g); return g; }; spade.scale.setScalar(.86); hand.rest = grip(spade, .0, .02, .05); hand.grips = [grip(spade, 0, -.32, .02), grip(spade, 0, -.58, .02)]; hand.hold = [grip(chest, -.36, .06, .10), grip(chest, .36, .06, .10)]; const sword = model('sword', { steel: mat('blade') }); hand.sword = sword; sword.userData.t = 1; spade.userData.k = .86; inHand(self.h, sword, 'R', .012); inHand(self.h, spade, 'R', -.30); for (const o of [sword, spade]) o.traverse(q => { q.layers.set(1); }); hand.stick = { p: V3(0, 0, 0), a: V3(0, 1, 0), p2: V3(0, 0, 0) }; hand.add(chest); hand.traverse(o => { o.castShadow = o.receiveShadow = false; o.layers.set(1); }); hand.spade = spade; hand.chest = chest; }

// ---------- what you hold: 1 = sword, 2 = spade ----------
let item = 'sword', swingN = 1; const free = () => mode === 'land' || mode === 'deck';
function equip(n) { if (n === item || !free()) return; item = n; hand.swap = 1; hand.sword.userData.t = 1; n === 'sword' ? sfx.draw() : sfx.creak(); }
function swing() {
  if (item !== 'sword' || carry || P.swim || hand.sword.userData.t < .85 || blocking) return; hand.sword.userData.t = 0; swingN = -swingN; sfx.swish();
  queue.push([.17, () => { if (stand && fight) { if (fight.cut(view.yaw)) shake = Math.max(shake, .12); return; } if (mode !== 'land') return; if (raid()?.cut(view.yaw)) { shake = Math.max(shake, .12); return; } const w = life.smash(P.x, P.z, view.yaw); if (w) { const y = w.y + .4, g = Math.round(rand(1, 5)) * 5; debris.burst({ x: w.x, y, z: w.z }, { x: Math.sin(view.yaw) * .6, y: .5, z: Math.cos(view.yaw) * .6 }, 16, 4.2, .72, .9); fx.wood({ x: w.x, y, z: w.z }, 9); sfx.cut(); sfx.hit(); shake = .25; save.g += g; purse(); keep(); toast('tCargo', false, g); fx.glint(w.x, w.y, w.z); return; }
    for (const h of world.harbour.all) { const q = h.g.position; if (Math.hypot(q.x - P.x, q.z - P.z) < 2.6) { h.scare = 1.6; toast('tEasy', true); } } }]);
}
function jump() { if (!free() || P.swim || P.hop > 0 || (mode === 'land' && P.y > groundH(P.x, P.z) + .06)) return; P.vy = 5.1; P.hop = mode === 'deck' ? .001 : 0; sfx.step('sand'); }

// ---------- title, shop, ship changes ----------
G.start = () => { snd.wake(); snd.music(false); if (!G.started) { G.started = true; me.sail = 0; me.sailNow = Math.min(me.sailNow, .4); const [x, z] = jettyPoint(JETTY.len - 3); land(x, z, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); sfx.bell(); } mode = G.back || 'land'; G.back = null; $('start').hidden = true; $('hud').hidden = false; document.body.className = ''; seatVisible(); if (!save.seenHelp) { save.seenHelp = true; store(); show('help'); } else lock(); };
G.toTitle = () => { G.back = mode === 'cannon' ? 'deck' : mode; if (mode === 'cannon') leaveGun(); mode = 'title'; unlock(); texts(); $('start').hidden = false; $('hud').hidden = true; snd.music(true); };
G.newShip = async type => { if (fight) cutLoose('fled'); crewBack(); if (!has(type)) { $('fade').className = 'on'; try { await load([type], null, !quality); } finally { $('fade').className = ''; } } const keep = { x: me.x, z: me.z, yaw: me.yaw }, started = G.started; me.drop(); me = new Vessel(scene, type, save.equip); if (started) { moor(); G.back = 'land'; const [x, z] = jettyPoint(JETTY.len - 3); land(x, z, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); mode = 'title'; } else { Object.assign(me, keep); moor(); } me.sailNow = .2; seat(); };
G.applyLook = look => { me.dress(look || save.equip); seat(); };
G.opened = k => { holding = false; act = null; unlock(); if (k === 'shop') { shopLook = true; orbit2.yaw = k === 'shop' ? 2.5 : .6; me.shopSail = me.sail; } };
G.closed = k => { if (k === 'shop') shopLook = false; if (mode !== 'title' && !isOpen()) lock(); };
const seatVisible = () => { captain.g.visible = mode === 'helm' || mode === 'title' || shopLook; };
const orbit2 = { yaw: 2.5 };

// ---------- voyages ----------
let offers = null; G.offers = () => offers ||= [mkDig(1), mkDig(3), mkHunt()];
const DIG = ['texel', 'vlieland', 'terschelling', 'ameland', 'schier', 'griend', 'wieringen', 'urk', 'schokland', 'marken'];
function mkDig(n) { const pool = n === 1 ? DIG.filter(i => ['marken', 'wieringen', 'texel', 'griend'].includes(i)) : [...DIG]; const a = []; while (a.length < n) { const id = pool.splice(Math.random() * pool.length | 0, 1)[0]; a.push(id); } const T = isle('amsterdam'); a.sort((p, q) => Math.hypot(isle(p).x - T.x, isle(p).z - T.z) - Math.hypot(isle(q).x - T.x, isle(q).z - T.z)); return { lo: RARITY.common.pay, digs: a.map(id => ({ isle: id, ...digSpot(isle(id)), done: false })) }; }
function mkHunt() { const id = pick(['terschelling', 'ameland', 'urk', 'marken']), i = isle(id), r = rankOf(save.xp).xp, a = rand(0, 6.28); let x, z, n = 0; do { const q = a + n * .5; x = i.x + Math.cos(q) * 210; z = i.z + Math.sin(q) * 190; } while (nearestIsle(x, z).d < 70 && n++ < 12); return { pay: r > 1000 ? 650 : r > 300 ? 480 : 350, foe: { name: pick(FOES), isle: id, at: [x, z], type: r > 1000 ? 'spiegel' : r > 100 ? 'snauw' : 'jacht', done: false } }; }
const keep = () => { save.voyage = G.voyage; save.hold = hold; store(); };
G.takeVoyage = v => { G.voyage = v; offers = null; if (v.digs) markDigs(); else huntFoe(); sfx.bell(); keep(); };
G.dropVoyage = () => { if (G.voyage?.foe) foes.filter(f => f.hunt).forEach(f => { f.hunt = false; }); G.voyage = null; clearMarks(); keep(); };
const clearMarks = () => { marks = marks.filter(m => m.dig.story || scene.remove(m) === 0); };
/** A red X with a little flag on the ground. */
function xmark(d) { const p = new Paint(); for (const s of [1, -1]) for (let i = -4; i < 5; i++) p.box(.42, .05, .36, '#c22a1c', i * .27, .05 + Math.abs(i % 2) * .012, i * .27 * s, 0, s * -.785, 0); p.rod(V3(1.5, -.2, -1.2), V3(1.45, 2.1, -1.25), .035, '#7a5a3a').box(.62, .4, .03, '#c22a1c', 1.78, 1.85, -1.25); const m = p.mesh(); m.position.set(d.x, terrainH(d.x, d.z), d.z); const e = .8, gx = terrainH(d.x + e, d.z) - terrainH(d.x - e, d.z), gz = terrainH(d.x, d.z + e) - terrainH(d.x, d.z - e); m.rotation.set(Math.atan2(gz, 2 * e), 0, -Math.atan2(gx, 2 * e)); scene.add(m); m.dig = d; marks.push(m); return m; }
function markDigs() { clearMarks(); if (G.voyage.foe) { huntFoe(); return; } for (const d of G.voyage.digs) if (!d.done) xmark(d); }
function huntFoe() { const f = G.voyage.foe; if (f.done || foes.some(q => q.hunt)) return; if (!has(f.type)) { setTimeout(() => G.voyage?.foe && huntFoe(), 800); return; } const q = new Foe(scene, f.type, ...f.at, f.name); q.hunt = true; foes.push(q); }
function rollFind(n = G.voyage?.digs?.length || 1) { const w = { common: n > 1 ? 40 : 62, rare: n > 1 ? 45 : 32, legend: n > 1 ? 15 : 6 }; let q = Math.random() * 100, r = 'common'; for (const k in w) { if (q < w[k]) { r = k; break; } q -= w[k]; } const all = FINDS.filter(f => f.r === r), fresh = all.filter(f => !save.finds[f.id] && !hold.includes(f.id)); return pick(fresh.length ? fresh : all); }
function gainXP(n) { const a = rankOf(save.xp); save.xp += n; const b = rankOf(save.xp); if (a !== b) { sfx.find(); toast('tRank', false, L(b)); } }
function handIn() { const ids = [...hold]; if (carry) ids.push(carry); hold.length = 0; carry = null; const res = ids.map(id => { const f = FINDS.find(q => q.id === id), r = RARITY[f.r], pay = Math.round(r.pay * (save.finds[id] ? 1 : 1.5)); save.finds[id] = (save.finds[id] || 0) + 1; save.g += pay; gainXP(r.xp); return { f, pay }; }); if (res.length) { sfx.coin(); purse(); } keep(); show('cabinet', res); }

// ---------- moving between ship and shore ----------
function land(x, z, yaw) { mode = 'land'; P.x = x; P.z = z; P.vy = 0; P.y = Math.max(groundH(x, z), seaHeight(x, z) - .9); if (yaw != null) view.yaw = yaw; view.pitch = -.04; seatVisible(); }
function board() { crewBack(); const [lx] = me.toLocal(P.x, P.z), l = me.m.ladder[lx > 0 ? 0 : 1]; mode = 'deck'; P.x = l.x * .7; P.z = l.z; P.y = l.y; view.yaw = wrap(view.yaw - me.yaw); if (carry) { hold.push(carry); carry = null; keep(); toast('tStowed'); } sfx.creak(); }
const atJetty = () => { const [x, z] = jettyPoint(JETTY.len - 2.5); return me.hullDist(x, z) < 11; };
const crewBack = () => forts?.list.forEach(f => f.raid?.home());
// ---------- the sloop: ashore and back with one key ----------
const NEAR = 115; let sloop = null, rowing = false;
/** Where can you go ashore from here? The jetty of Amsterdam or an island; null when you are too far away. */
function landing() {
  if (fight || cross || rowing || me.sinking || Math.abs(me.speed) > 8.5) return null; const [x, z] = berth(); if (atJetty() || Math.hypot(me.x - x, me.z - z) < 125) return { home: true }; const n = nearestIsle(me.x, me.z); return !n.i.main && n.d < NEAR ? { i: n.i } : null;
}
/** The first dry spot on the way from the ship to the middle of the island, and where the sloop lies in the surf. */
function beach(i) { const L = Math.hypot(i.x - me.x, i.z - me.z), ux = (i.x - me.x) / L, uz = (i.z - me.z) / L; let wet = null; for (let q = 0; q < L; q += .5) { const x = me.x + ux * q, z = me.z + uz * q, h = groundH(x, z); if (h > -.15 && !wet) wet = [x, z]; if (h > .75 && !solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + .7)) return { x: x + ux * 1.4, z: z + uz * 1.4, wet: wet || [x, z], yaw: Math.atan2(ux, uz) }; } return { x: i.x, z: i.z, wet: wet || [i.x, i.z], yaw: 0 }; }
function row(f) { rowing = true; act = null; $('fade').className = 'on'; for (const q of [.02, .24, .46]) queue.push([q, () => sfx.splash(0)]); queue.push([.5, () => { rowing = false; f(); $('fade').className = ''; }]); }
function goAshore(L = landing()) {
  if (!L) { toast('tCloser', true); return; } if (mode === 'helm') leaveHelm(); if (!me.anchor) { me.anchor = true; me.capSpin = -6; sfx.chain(); } me.sail = 0; me.steer = 0;
  if (L.home) { const q = () => { const p = [-4, -2, 0, 2, 4].map(s => jettyPoint(JETTY.len - 1, s)).sort((a, b) => me.hullDist(...a) - me.hullDist(...b))[0]; land(...p, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); }; atJetty() ? q() : row(() => { moor(); q(); }); return; }
  row(() => { const b = beach(L.i); land(b.x, b.z, b.yaw); if (!sloop) { sloop = model('boat'); scene.add(sloop); } sloop.visible = true; sloop.position.set(b.wet[0], 0, b.wet[1]); sloop.rotation.y = b.yaw; const f = L.i.court; if (f?.raid && f.raid.phase !== 'won' && !f.raid.mates.length) { f.raid.bring(me.crew, f.lvl + (me.type === 'spiegel' ? 1 : 0), b.x, b.z); toast('tFortHint'); } });
}
/** Back to the ship. She waits at anchor; you step out at the wheel. */
function rowBack() { row(() => { board(); takeHelm(); if (sloop) sloop.visible = false; }); }
const canRow = () => { const d = me.hullDist(P.x, P.z); if (me.sinking || rowing || d > 210) return false; if (P.swim || (sloop?.visible && Math.hypot(sloop.position.x - P.x, sloop.position.z - P.z) < 7)) return true; const n = nearestIsle(P.x, P.z); return !n.i.main && edge(n.i, P.x, P.z) > .80; };
G.rescue = () => { if (fight) cutLoose('fled'); crewBack(); if (mode === 'cannon') leaveGun(); mode = 'deck'; P.x = 0; P.z = me.m.helm.z - .3; P.y = me.H.walk(0, P.z); if (carry) { hold.push(carry); carry = null; } if (me.grounded || nearestIsle(me.x, me.z).d < 6) moor(); seatVisible(); };
G.respawn = () => { if (fight) cutLoose('lost'); crewBack(); hold.length = 0; carry = null; keep(); const type = me.type; me.drop(); me = new Vessel(scene, type, save.equip); moor(); seat(); foes.forEach(f => { f.seen = false; }); const [x, z] = jettyPoint(JETTY.len - 6); land(x, z, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); grace = 40; };
const takeHelm = () => { mode = 'helm'; orbit.yaw = 0; orbit.pitch = .23; seatVisible(); sfx.creak(); };
const leaveHelm = () => { mode = 'deck'; me.steer = 0; P.x = 0; P.z = me.m.helm.z - .3; P.y = me.H.walk(P.x, P.z); view.yaw = wrap(orbit.yaw); view.pitch = -.05; seatVisible(); };
const takeGun = c => { mode = 'cannon'; gun = c; aim.yaw = 0; aim.pitch = .06; };
const leaveGun = () => { mode = 'deck'; P.x = gun.x - gun.side * 1.35; P.z = gun.z; P.y = gun.y; view.yaw = gun.side * Math.PI / 2; view.pitch = -.05; gun.mesh.rotation.set(0, 0, 0); gun = null; };

// ---------- boarding ----------
let stand = null, fight = null, cross = null, blockT = 0, blocking = false; const standOn = () => stand || me; P.hp = 100;
/** The fort you are fighting in, if any. */
const raid = () => mode === 'land' && forts ? forts.now : null, hot = () => raid()?.phase === 'fight';
const plank = () => { const L = fight.land; return Math.hypot(P.x - L.x, P.z - L.z); };
/** A crippled enemy close alongside? */
function boardable() { if (fight || cross || me.sinking) return null; for (const f of foes) { if (f.sinking || f.prize || f.hp > f.d.hp * .7) continue; const [x, z] = me.toLocal(f.x, f.z); if (Math.abs(z) < (me.d.L + f.d.L) * .30 && Math.abs(x) < (me.d.B + f.d.B) / 2 + 11) return f; } return null; }
const ctx = { me: () => me, P, get view() { return view; }, toast: (...a) => toast(...a), sfx, spark: (p, n) => { for (let i = 0; i < n * fx.rich; i++) fx.add(p.x, p.y, p.z, rand(-3.4, 3.4), rand(-.5, 4), rand(-3.4, 3.4), rand(.18, .5), .055, .02, [6, 3.8, 1.3], 1, 9, .6); }, far: p => cam.position.distanceTo(p),
  ok: (S, x, z, y, px, pz) => S.fort ? Raid.ok(S.fort, x, z, y) : okDeck(S, x, z, px, pz, y, 0), ready: () => startCross(me, P, fight.foe, fight.land),
  fortWon: () => { toast('tFortWon'); sfx.find(); sfx.cheer(); },
  boom: (g, f) => { const p = V3(g.x, g.y, g.z); shoot(p, ...aimAt(p, me, .085), true); if (f.warned !== me) { f.warned = me; toast('tFortFire', true); } },
  won: () => { toast('tWon'); sfx.find(); sfx.cheer(); },
  hurt(dmg, dir) { // dir = where the blow comes from, on this deck
    if (P.hop > .35) return 'parry'; const face = Math.cos(dir - view.yaw); if (blocking && item === 'sword' && face > .15) { const q = blockT < .32; hand.kick = 1; shake = Math.max(shake, .18); return q ? 'perfect' : 'parry'; }
    P.hp -= dmg; P.calm = 0; shake = Math.max(shake, .45); sfx.cut(); const H = $('hurt'); H.className = 'on'; setTimeout(() => { H.className = ''; }, 90); if (P.hp <= 0) beaten(); return 'hit'; } };
function grapple(f) { if (mode === 'helm') leaveHelm(); if (carry) { hold.push(carry); carry = null; } item = 'sword'; ctx.scene = scene; me.sail = 0; for (const s of shots) s.life = 0; fight = new Boarding(ctx, f); sfx.grapple(); toast('tGrapple'); view.yaw = fight.sd * Math.PI / 2; view.pitch = -.04; keep(); }
function startCross(S1, a, S2, b) { cross = { t: 0, S1, a: { x: a.x, y: a.y, z: a.z }, S2, b, w0: S1.yaw + view.yaw }; mode = 'cross'; sfx.creak(); }
function crossing(dt) { // over the plank
  if (!cross) return; const c = cross, was = c.t; c.t += dt / 1.45; for (const q of [.2, .4, .6, .8]) if (was < q && c.t >= q) sfx.step('wood'); if (c.t < 1) return; cross = null; mode = 'deck'; stand = c.S2 === me ? null : c.S2; Object.assign(P, { x: c.b.x, y: c.b.y, z: c.b.z, base: c.b.y, hop: 0, vy: 0, land: 1 }); view.yaw = stand ? -fight.fs * Math.PI / 2 : wrap(c.w0 - me.yaw);
  if (stand) { fight.land_(); toast(touch ? 'tFightT' : 'tFight', true); sfx.draw(); } else cutLoose(fight.phase === 'won' ? 'won' : 'fled');
}
/** The lines are cut; the ships drift apart. */
function cutLoose(how) {
  if (!fight) return; const f = fight.foe, side = fight.sd; fight.end(how); fight = null; cross = null; if (stand) { stand = null; Object.assign(P, { x: 0, z: me.m.helm.z - .3 }); P.y = P.base = me.H.walk(P.x, P.z); if (mode === 'cross') mode = 'deck'; } grace = Math.max(grace, 28); f.seen = false; f.speed = 5; f.yaw = wrap(f.yaw + side * .12); for (let i = 1; i < 9; i++) queue.push([i * .12, () => { const c = Math.cos(me.yaw), s = Math.sin(me.yaw); f.x += c * side * .7; f.z -= s * side * .7; }]);
  if (how === 'won') { f.prize = true; story.foeDown(f); f.hunt = false; for (const g of f.m.flags) { const q = g.children[0]; q.material = q.material.clone(); q.material.map = q.material.emissiveMap = flagTex('states'); } } else if (how === 'fled') toast('tFled');
}
function beaten() { P.hp = 1; const lost = Math.min(25, save.g); save.g -= lost; purse(); $('fade').className = 'on'; sfx.drop(); queue.push([.45, () => { cutLoose('lost'); if (mode === 'land') { const R = raid(); if (R) { R.home(); R.reset(); } P.x = 0; P.z = me.m.helm.z - .3; P.y = P.base = me.H.walk(0, P.z); } mode = 'deck'; P.hp = 60; view.yaw = 0; view.pitch = -.05; toast('tBeaten', true); $('fade').className = ''; keep(); }]); }
function loot() {
  const f = fight.foe, base = { jacht: 190, snauw: 340, spiegel: 680 }[f.type], pay = base + 20 * fight.total + (f.hunt && G.voyage?.foe ? G.voyage.pay : 0); fight.looted = true; fight.chest.visible = false; const p = f.toWorld(fight.chest.position.x, fight.chest.position.y + .3, fight.chest.position.z); fx.glint(p.x, p.y, p.z); save.g += pay; purse(); sfx.coin(); gainXP({ jacht: 60, snauw: 95, spiegel: 160 }[f.type]); toast('tPrize', false, pay); if (f.hunt && G.voyage?.foe) { G.voyage = null; f.hunt = false; }
  if (f.type !== 'jacht' || Math.random() < .5) { const q = rollFind(); hold.push(q.id); queue.push([1.1, () => show('found', q)]); } keep();
}

/** The chest of a fort: gold, and nearly always something old. */
function lootFort(R) {
  const f = R.fort, K = forts.pay(f), c = f.chest.position; R.looted = true; f.gold.visible = true; save.forts[f.id] = Date.now(); story.fortDown(f.id); for (let i = 0; i < 3; i++) queue.push([.25 + i * .3, () => fx.glint(c.x, c.y + .8, c.z)]); sfx.coin(); sfx.find(); save.g += K.pay; purse(); gainXP(K.xp); toast('tPrize', false, K.pay); if (!carry) { const q = rollFind(3); carry = q.id; queue.push([1.5, () => show('found', q)]); } keep();
}
// ---------- what can I do here? ----------
const toShore = L => ({ k: L.home ? atJetty() ? 'aAshore' : 'aMoor' : 'aIsle', a: [L.i?.name], f: () => goAshore(L) });
function findAct() {
  if (mode === 'cross' || (fight && !stand)) return null; if (stand) { if (!fight) return null; const c = fight.chest.position; if (fight.phase === 'won' && !fight.looted && Math.hypot(P.x - c.x, P.z - c.z) < 1.9) return { k: 'aLoot', hold: 1.3, tick: .4, snd: sfx.creak, f: loot }; const back = () => startCross(stand, P, me, fight.back); return plank() > 1.5 ? null : fight.phase === 'won' ? { k: 'aBack', f: back } : { k: 'aFlee', hold: 1.1, tick: .5, snd: sfx.creak, f: back }; }
  const prey = mode === 'helm' || mode === 'deck' ? boardable() : null; if (prey) return { k: 'aBoardFoe', f: () => grapple(prey) };
  const sa = story.act(mode); if (sa) return sa;
  if (rowing) return null; if (mode === 'helm') { const L = !foes.some(f => f.seen && !f.sinking && !f.prize && Math.hypot(f.x - me.x, f.z - me.z) < 330) && landing(), go = { k: 'aLeave', f: leaveHelm }; return L ? { ...toShore(L), alt: go } : go; } if (mode === 'cannon') return { k: 'aLeave', f: leaveGun };
  if (mode === 'deck') { const D = (o, r) => { const d = Math.hypot(P.x - o.x, P.z - o.z); return d < r && Math.abs(P.y - (o.y ?? P.y)) < 1 ? d : 9; }, l = [];
    for (const h of me.m.holes) if (h.open) l.push([D(h, 1.7) - .8, { k: 'aRepair', hold: 1.7, tick: .34, snd: sfx.hammer, f: () => { me.setHole(me.m.holes.indexOf(h), false); toast('tFixed'); } }]);
    if (me.water > .03) l.push([D(me.m.pump, 1.7) - .3, { k: 'aPump', hold: 99, tick: .85, snd: () => { sfx.pump(); me.water = Math.max(0, me.water - .055); me.pumpT = .9; } }]);
    l.push([D(me.m.helm, 1.9), { k: 'aWheel', f: takeHelm }], [D(me.m.capst, 1.9), { k: me.anchor ? 'aAnchorUp' : 'aAnchorDown', f: () => { me.anchor = !me.anchor; me.capSpin = me.anchor ? -6 : 4; sfx.chain(); toast(me.anchor ? 'tAnchorDown' : 'tAnchorUp'); } }]);
    for (const c of me.m.cannons) l.push([D({ x: c.x - c.side * .7, z: c.z, y: c.y }, 1.35) + .1, { k: 'aCannon', f: () => takeGun(c) }]); for (const q of me.m.ladder) if (landing()) l.push([D(q, 1.5) + .05, { k: atJetty() ? 'aAshore' : 'aSwim', f: () => goAshore() }]);
    l.sort((a, b) => a[0] - b[0]); if (l[0][0] < 3) return l[0][1]; const L = landing(); return L ? toShore(L) : null; }
  if (mode === 'land') { const R = raid(); if (R && !R.looted) { const c = R.fort.chest.position; if (Math.hypot(P.x - c.x, P.z - c.z) < 2.3) return R.phase === 'won' ? { k: 'aLoot', hold: 1.6, tick: .4, snd: sfx.creak, f: () => lootFort(R) } : { k: 'aLocked', f: () => { sfx.chain(); toast('tLocked', true); } }; }
    for (const m of marks) if (!m.dig.done && Math.hypot(m.dig.x - P.x, m.dig.z - P.z) < 2.3 && !carry) return item !== 'spade' ? { k: 'aSpade', f: () => equip('spade') } : { k: 'aDig', hold: 3, tick: .6, snd: () => { sfx.dig(); fx.sand(m.dig.x, m.position.y, m.dig.z); hand.dig = 1; }, f: () => dug(m) };
    for (const n of NPCS) if (Math.hypot(n.x - P.x, n.z - P.z) < 2.9) return n.id === 'cabinet' ? { k: hold.length || carry ? 'aTalkC' : 'aCab', f: () => hold.length || carry ? handIn() : show('cabinet') } : { k: n.id === 'shop' ? 'aTalkS' : 'aTalkV', f: () => show(n.id === 'shop' ? 'shop' : 'voyages') };
    if (P.swim) { let best = null; for (let r = 1; r < 6.6 && !best; r += .5) for (let a = 0; a < 6.28; a += .4) { const x = P.x + Math.cos(a) * r, z = P.z + Math.sin(a) * r, h = groundH(x, z); if (h > 1.3 && h < 2.6 && !solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r + .4)) { best = [P.x + Math.cos(a) * (r + .6), P.z + Math.sin(a) * (r + .6)]; break; } } if (best && !(me.hullDist(P.x, P.z) < 4)) return { k: 'aClimb', f: () => { P.x = best[0]; P.z = best[1]; P.y = groundH(...best); P.swim = false; P.vy = 0; sfx.splash(0); } }; }
    if (!me.sinking && me.hullDist(P.x, P.z) < (onJetty(P.x, P.z) ? 5 : 4)) return { k: 'aBoard', f: board }; if (canRow()) return { k: 'aRow', f: rowBack }; }
  return null;
}
function dug(m) { m.dig.done = true; scene.remove(m); marks = marks.filter(q => q !== m); if (m.dig.story) { sfx.find(); fx.glint(m.dig.x, m.position.y, m.dig.z); story.dug(); return; } const f = rollFind(); carry = f.id; sfx.find(); fx.glint(m.dig.x, m.position.y, m.dig.z); if (G.voyage.digs.every(d => d.done)) { G.voyage = null; } keep(); setTimeout(() => show('found', f), 650); }
function doAct(dt) { const a = findAct(); if (!a || a.k !== act?.k) prog = 0; act = a; if (!a) return; if (!a.hold) return; if (holding) { const b = prog; prog += dt; if (Math.floor(prog / a.tick) !== Math.floor(b / a.tick) || !b) a.snd(); if (prog >= a.hold) { prog = 0; holding = false; a.f?.(); } } else prog = Math.max(0, prog - dt * 2); }
const pressAlt = () => { if (isOpen() || mode === 'title' || !act?.alt) return; const f = act.alt.f; act = null; f(); };
const pressAct = () => { if (isOpen() || mode === 'title') return; if (act && !act.hold) { act.f(); act = null; } else holding = true; };

// ---------- gunnery ----------
function shoot(p, yaw, el, foe, dmg = 1) { const c = Math.cos(el), d = V3(Math.sin(yaw) * c, Math.sin(el), Math.cos(yaw) * c); shots.push({ p: p.clone(), v: d.clone().multiplyScalar(V0), foe, dmg, life: 9 }); fx.smoke(p, d, quality ? 13 : 8); const q = cam.position.distanceTo(p), e = cam.matrixWorld.elements; sfx.cannon(q, ((p.x - cam.position.x) * e[0] + (p.z - cam.position.z) * e[2]) / Math.max(q, 6), foe ? foe.type === 'spiegel' : me.type === 'spiegel'); if (q < 30) shake = Math.max(shake, .35 * (1 - q / 40)); }
const balls = new THREE.InstancedMesh(new THREE.SphereGeometry(.16, 12, 8), new THREE.MeshStandardMaterial({ color: '#1c1a19', roughness: .42, metalness: .8 }), 64), BM = new THREE.Matrix4(); balls.frustumCulled = false; balls.count = 0;
function aimAt(p, T, err) { const R0 = Math.hypot(T.x - p.x, T.z - p.z), tof = R0 / (V0 * .96), x = T.x + Math.sin(T.yaw) * T.speed * tof + rand(-1, 1) * T.d.L * .2, z = T.z + Math.cos(T.yaw) * T.speed * tof + rand(-1, 1) * T.d.L * .2, r = Math.hypot(x - p.x, z - p.z); return [Math.atan2(x - p.x, z - p.z) + rand(-err, err), elevation(r, T.y + 1.3 - p.y) + rand(-err, err) * .35]; }
const muzzle = (s, c) => s.toWorld(c.x + c.side * 1.5, c.y + .75, c.z);
function foeFire(f, side, T) { f.m.cannons.filter(c => c.side === side).forEach((c, i) => queue.push([.15 + i * .16 + Math.random() * .08, () => { if (f.sinking) return; const p = muzzle(f, c); c.kick = 1; shoot(p, ...aimAt(p, T, (T.type === 'jacht' ? .062 : .05)), true); }])); }
function broadside() { const side = Math.sin(orbit.yaw) >= 0 ? 1 : -1, g = me.m.cannons.filter(c => c.side === side && c.load <= 0); if (!g.length) return; if (shot <= 0) { toast('tNoShot', true); return; } const vy = me.yaw + orbit.yaw, beam = me.yaw + side * Math.PI / 2; let T = null, best = 1e9; for (const f of foes) { if (f.sinking) continue; const r = Math.hypot(f.x - me.x, f.z - me.z), a = Math.abs(wrap(Math.atan2(f.x - me.x, f.z - me.z) - beam)); if (r < 230 && a < .75 && r < best) { best = r; T = f; } }
  g.forEach((c, i) => { if (shot <= 0) return; shot--; c.load = c.full = 6.5 + i * .16; queue.push([i * .16, () => { const p = muzzle(me, c); c.kick = 1; const a = T && !T.sinking ? aimAt(p, T, .03) : [beam + clamp(wrap(vy - beam), -.6, .6) + rand(-.02, .02), .11]; shoot(p, ...a, false); }]); }); }
function gunFire() { if (gun.load > 0) return; if (shot <= 0) { toast('tNoShot', true); return; } shot--; gun.load = gun.full = 2.4; gun.kick = 1; shoot(muzzle(me, gun), me.yaw + gun.side * Math.PI / 2 + aim.yaw, aim.pitch + .045 + me.roll * -gun.side * .5, false, 1.5); }
const fire = () => { if (isOpen()) return; if (free()) { swing(); return; } if (mode === 'helm') broadside(); else if (mode === 'cannon') gunFire(); };
function hitMe(p) { const free = me.m.holes.map((h, i) => h.open ? -1 : i).filter(i => i >= 0); if (free.length) me.setHole(pick(free), true); me.water = Math.min(1, me.water + .035); shake = .8; me.crew.jolt(); splinter(me, p, me.scar(p), 12); me.rip(.10); sfx.hit(); fx.wood(p); toast('tHit', true); }
function hitFoe(f, p, d) { if (f.prize || fight?.foe === f) { fx.wood(p); if (f.prize) toast('tPrizeFriend', true); return; } f.hp -= d; if (!f.hinted && f.hp > 0 && f.hp <= f.d.hp * .7) { f.hinted = true; toast('tBoardHint'); } f.seen = true; f.crew.jolt(); splinter(f, p, f.scar(p), 14 + d * 6 | 0); f.rip(.75 / f.d.hp * d); fx.wood(p, 22); sfx.hit(); if (f.hp <= 0 && !f.sinking) { f.sinking = .01; story.foeDown(f); toast('tSunkFoe'); for (let q = 0; q < 5; q++) queue.push([q * .35 + Math.random() * .2, () => { const z = rand(-.35, .35) * f.d.L, sd = Math.random() < .5 ? 1 : -1, w = f.toWorld(sd * f.d.B * .45, 1, z); f.breach(z, rand(.5, 1.4), sd, .55); debris.burst(w, { x: 0, y: .7, z: 0 }, quality ? 26 : 9, 8, 1.35, 1.1); fx.wood(w, 16); fx.smoke(w, V3(0, 1, 0), 7, 1.3); sfx.hit(); }]); gainXP(f.type === 'spiegel' ? 90 : f.type === 'snauw' ? 55 : 35); const n = { jacht: 2, snauw: 3, spiegel: 5 }[f.type]; for (let i = 0; i < n; i++) queue.push([2 + i * .5, () => crate(f.x + rand(-9, 9), f.z + rand(-9, 9), Math.round(rand(45, 85) / 5) * 5)]); if (f.hunt && G.voyage?.foe) { const pay = G.voyage.pay; queue.push([3.5, () => { save.g += pay; purse(); sfx.coin(); toast('tBounty', false, pay); keep(); }]); G.voyage = null; } keep(); } }
// broken wood flies back towards where the ball came from
function splinter(b, p, side, n) { const c = Math.cos(b.yaw), s = Math.sin(b.yaw); debris.burst(p, { x: c * side * .8, y: .35, z: -s * side * .8 }, n, 6.5, 1); }
// a ball that flies over the deck goes through the sails
function through(s, ships) { if (s.torn) return; for (const b of ships) { if (Math.abs(s.p.x - b.x) + Math.abs(s.p.z - b.z) > 60) continue; const [x, z] = b.toLocal(s.p.x, s.p.z), y = s.p.y - b.y; if (Math.abs(x) < 1.1 && Math.abs(z) < b.d.L * .36 && y > 4 && y < b.m.top.y * .92 && b.sailNow > .25) { s.torn = true; b.rip(.05); sfx.rip(); fx.add(s.p.x, s.p.y, s.p.z, 0, .4, 0, .8, .6, 1.8, [.86, .80, .68], .7, -.1, 1); return; } } }
function crate(x, z, g) { const box = Math.random() < .5, m = new THREE.Group(), q = model(box ? 'crate' : 'barrel'); q.position.y = box ? -.5 : -.34; m.add(q); m.scale.setScalar(box ? 1.1 : 1.4); scene.add(m); crates.push({ m, x, z, g, t: 0, r: Math.random() * 6 }); }

// too slow for this device? Give up the most expensive things first, one step at a time
/** Phones skip the steps after the 3D picture. They get the same contrast inside every material, and grain and dark corners as a light layer on top. */
function phoneLook() {
  THREE.ShaderChunk.colorspace_fragment += `\n#ifdef TONE_MAPPING\n{ vec3 k=clamp(gl_FragColor.rgb,0.,1.); float l=dot(k,vec3(.299,.587,.114)); k=mix(vec3(l),k,1.10); k=mix(k,k*k*(3.-2.*k),.34); gl_FragColor.rgb=k+mix(vec3(-.004,.002,.008),vec3(.014,.005,-.011),l); }\n#endif`;
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), d = g.createImageData(128, 128); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = Math.random() * 255; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); const o = document.createElement('div'); o.id = 'film'; o.style.setProperty('--grain', `url(${c.toDataURL()})`); $('view').after(o);
}
function ease() { const f = [() => { ratio = Math.min(ratio, 1); size(); }, () => { if (gfx) gfx.on.mirror = false; }, () => { if (gfx) gfx.on.under = gfx.on.shafts = false; }, () => { if (gfx) gfx.on.ao = false; }, () => { ratio = .85; size(); }, () => { if (gfx) gfx.on.rays = false; ratio = .7; size(); }, () => { if (gfx && save.gfx !== 'high') { save.weak = true; store(); } }][drops++]; f?.(); } // still slow: start in the fast mode next time
// ---------- per frame ----------
let last = 0; function loop(now) { requestAnimationFrame(loop); let dt = (now - last) / 1000; last = now; if (dt > .25) dt = .05; slow = lerp(slow, dt, .04); if (slow > .031 && !isT) { slow = .018; ease(); } step(Math.min(dt, .05)); }
function step(dt) {
  const paused = !!isOpen() || mode === 'title', news = storm.update(dt, !paused, cam); if (news) { toast(news === 'come' ? 'tStorm' : 'tCalm', news === 'come'); if (news === 'come') sfx.bell(); }
  env.hold += ((fight ? 1 : 0) - env.hold) * Math.min(1, dt * (fight ? .9 : .35)); sea.update(dt, cam, standOn().m.group.position, mode === 'land' ? (quality ? 62 : 34) : me.d.L * .9 + 6); tickFlags(env.t);
  for (let i = queue.length - 1; i >= 0; i--) { queue[i][0] -= dt; if (queue[i][0] <= 0) queue.splice(i, 1)[0][1](); }
  if (mode === 'title' || shopLook) { const s = me.sail; me.sail = 1; me.update(dt); me.sail = mode === 'title' && !G.started ? 1 : s; } else if (paused) me.update(dt * .0001); else {
    steerShip(dt); me.update(dt, { ground: v => { toast('tGround', true); shake = .5; sfx.hit(); if (v > 5) { const f = me.m.holes.findIndex(h => !h.open); if (f >= 0) me.setHole(f, true); } }, sunk: () => { if (fight) cutLoose('lost'); sfx.splash(0); if (mode === 'cannon') leaveGun(); setTimeout(() => { mode = 'land'; const [x, z] = jettyPoint(JETTY.len - 6); land(x, z); show('sunk'); }, 3600); }, fixed: () => toast('tFixed') });
    walk(dt); battle(dt); forts.update(dt, cam.position, P, mode === 'land', me); if (fight) fight.update(dt); crossing(dt); floating(dt); story.update(dt); doAct(dt); place(dt); }
  people(dt); if (!paused) life.update(dt, me, mode === 'land' ? P : me, foes, cam.position, { greet: n => { if (mode === 'land') return; toast('tGreet', false, n); sfx.bell(); } }); world.update(dt, cam.position, mode === 'land' ? { x: P.x, y: P.y + 1.62, z: P.z } : null); if (!paused) { debris.update(dt, (x, z, s) => fx.splash(x, z, s)); fx.spindrift(cam.position, dt); } Vessel.eye = cam.position; fx.update(dt, R.domElement.height / (2 * Math.tan(cam.fov * Math.PI / 360))); sea.ships([me, ...(life.trader ? [life.trader] : []), ...foes].filter(f => f.sinking < 5).sort((a, b) => Math.hypot(a.x - cam.position.x, a.z - cam.position.z) - Math.hypot(b.x - cam.position.x, b.z - cam.position.z))); camera(dt); body(dt); paint();
  snd.ambience(env.t, Math.abs(me.speed), clamp(1 - nearestIsle(cam.position.x, cam.position.z).d / 60, 0, 1), env.storm, env.night < .5 ? 1 : 0); snd.tickMusic(); if (!noDraw) sea.reflect(R); if (env.night < .5 && env.storm < .4 && Math.random() < dt * (nearestIsle(cam.position.x, cam.position.z).d < 90 ? .13 : .045)) sfx.gull(8 + Math.random() * 60); if (!noDraw) { R.info.autoReset = false; R.info.reset(); R.toneMappingExposure = (quality ? .92 : 1.05) * (1 + env.night * .75 + env.storm * .22 * (1 - env.night)); sea.clouds(dt); // the eye adapts to the dark
    gfx ? gfx.render(cam) : R.render(scene, cam); }
}
// your own body and footsteps
let stepN = 0, gait = 0, wasAt = [0, 0];
/** Where the hands should hold the sword or spade, from the camera to the world. */
function sticks() { const s = hand.stick, W = hand.matrixWorld, p = s.p.clone().applyMatrix4(W), a = s.a.clone().transformDirection(W); return { R: { p, a }, L: item === 'spade' ? { p: s.p2.clone().applyMatrix4(W), a } : null }; }
function body(dt) {
  const on = mode === 'land' || mode === 'deck', v = dt > 0 ? Math.min(6, Math.hypot(P.x - wasAt[0], P.z - wasAt[1]) / dt) : 0; wasAt = [P.x, P.z]; if (!on || P.swim) { self.hide(); return; } gait = lerp(gait, v, Math.min(1, dt * 10)); cam.updateMatrixWorld(true);
  self.update(dt, mode === 'deck' ? standOn().m.body : scene, P.x, P.y, P.z, view.yaw, gait, .10, carry ? hand.hold : null, P.hop > 0 || (mode === 'land' && P.air), mode === 'land' ? h => landFloor(h, groundH) : h => deckFloor(h, standOn().m), carry ? null : sticks());
  const n = Math.floor(P.step / Math.PI); if (n !== stepN) { stepN = n; if (gait > .8 && !isOpen()) { const a = (P.x - JETTY.x) * JETTY.dx + (P.z - JETTY.z) * JETTY.dz, b = Math.abs(-(P.x - JETTY.x) * JETTY.dz + (P.z - JETTY.z) * JETTY.dx); sfx.step(mode === 'deck' || onJetty(P.x, P.z) ? 'wood' : a < 0 && a > -46 && b < 3.4 ? 'stone' : 'sand'); } }
}
const threat = { x: 0, z: 0, alert: false };
function people(dt) { P.calm = (P.calm || 0) + dt; if (P.hp < 100 && P.calm > (hot() || (stand && fight?.left) ? 9 : 4)) P.hp = Math.min(100, P.hp + dt * (hot() || (stand && fight?.left) ? 2.5 : 7)); let f = null, r = 1e9; for (const q of foes) if (!q.sinking) { const d = Math.hypot(q.x - me.x, q.z - me.z); if (d < r) { r = d; f = q; } } if (f) Object.assign(threat, { x: f.x, z: f.z, alert: f.seen }); me.crew.update(dt, me, f && f.seen ? threat : null, cam.position, mode === 'deck' && !stand ? { x: P.x, y: P.y + 1.62, z: P.z } : null); for (const q of foes) q.crew.update(dt, q, q.seen ? { x: me.x, z: me.z, alert: true } : null, cam.position); if (captain.g.visible) { steerer(captain, me.m, me); captain.g.rotation.z = -me.roll * .7; captain.g.rotation.x = -me.pitch * .7; captain.update(dt, 'helm'); } }
function steerShip(dt) { const k = keys; autoSail(dt); if (mode === 'helm') { me.steer = clamp((k.has('d') || k.has('arrowright') ? 1 : 0) - (k.has('a') || k.has('arrowleft') ? 1 : 0) + stick.x * 1.25, -1, 1); if (k.has('w') || k.has('arrowup') || k.has('up')) setSail(dt); if (k.has('s') || k.has('arrowdown') || k.has('down')) setSail(-dt); if (stick.y < -.6) setSail(dt * .8); if (stick.y > .6) setSail(-dt * .8); } else me.steer = 0;
  const r = Math.hypot(me.x - 170, me.z - 140); if (r > 1560) { const q = (r - 1560) * .09 * dt; me.x -= (me.x - 170) / r * q * 10; me.z -= (me.z - 140) / r * q * 10; if ((edgeT -= dt) < 0) { edgeT = 9; toast('tEdge', true); } } }
/** AUTO: the crew sets as much sail as is wise. Little near the shore, all of it at sea. */
function autoSail(dt) { if (!save.auto || fight || me.anchor || me.sinking) return; const n = nearestIsle(me.x, me.z).d, want = n < 38 ? .4 : n < 80 ? .7 : 1, a = me.sail; if (Math.abs(want - a) < .01) return; me.sail = a + clamp(want - a, -dt * .4, dt * .4); if (!a) sfx.sail(); }
function toggleAuto(on = !save.auto) { if (on === !!save.auto) return; save.auto = on; store(); toast(on ? 'tAutoOn' : 'tAutoOff'); if (on && mode === 'helm' && me.anchor && !me.sinking) weigh(); }
/** The crew raises the anchor as soon as you set sail. */
function weigh() { me.anchor = false; me.capSpin = 4; sfx.chain(); toast('tAnchorUp'); }
function setSail(d) { if (fight) return; if (save.auto) toggleAuto(false); const a = me.sail; if (d > 0 && me.anchor) weigh(); me.sail = clamp(me.sail + d * .75, 0, 1); if ((a === 0 && me.sail > 0) || (a > 0 && me.sail === 0)) sfx.sail(); }
function walk(dt) {
  let f = 0, s = 0; const k = keys; if (mode === 'deck' || mode === 'land') { f = (k.has('w') || k.has('arrowup') ? 1 : 0) - (k.has('s') || k.has('arrowdown') ? 1 : 0) - stick.y; s = (k.has('d') || k.has('arrowright') ? 1 : 0) - (k.has('a') || k.has('arrowleft') ? 1 : 0) + stick.x; } const n = Math.hypot(f, s); if (n > 1) { f /= n; s /= n; } if (holding && act?.hold) f = s = 0;
  const sy = Math.sin(view.yaw), cy = Math.cos(view.yaw), run = k.has('shift') || (touch && n > .92) ? 1.55 : 1;
  if (mode === 'deck') { const v = 4.1 * (blocking ? .5 : run) * dt, dx = (sy * f - cy * s) * v, dz = (cy * f + sy * s) * v, S = standOn(), ok = (x, z) => okDeck(S, x, z, P.x, P.z, P.y, P.hop || 0); if (ok(P.x + dx, P.z)) P.x += dx; if (ok(P.x, P.z + dz)) P.z += dz; if (P.hop > 0) { P.vy -= 14 * dt; P.hop = Math.max(0, P.hop + P.vy * dt); if (!P.hop) { P.vy = 0; P.land = 1; sfx.step('wood'); } } P.base = lerp(P.base ?? P.y, S.H.walk(P.x, P.z), Math.min(1, dt * 14)); if (Math.abs(P.base - P.y) > 3) P.base = P.y; P.y = P.base + (P.hop || 0); if (!P.hop) P.step += n * v * 1.6; } else { P.hop = 0; P.base = null; }
  if (mode === 'land') { const w = seaHeight(P.x, P.z), v = (P.swim ? 4.6 : 5.0 * run) * dt, dx = (sy * f - cy * s) * v, dz = (cy * f + sy * s) * v; let x = P.x + dx, z = P.z + dz; for (const o of solids) { const a = x - o.x, b = z - o.z, d = Math.hypot(a, b), r = o.r + .35; if (d < r && d > .001) { x = o.x + a / d * r; z = o.z + b / d * r; } } const h0 = groundH(P.x, P.z), h1 = groundH(x, z); if (!(h1 - h0 > 1.0 && !P.swim && h1 - P.y > .9)) { if (P.swim && onJetty(x, z) && !onJetty(P.x, P.z) && me.hullDist(x, z) > 0) { /* climb the jetty ladder */ } if (me.hullDist(x, z) > .3 || onJetty(x, z) || me.hullDist(P.x, P.z) <= .3) { P.x = x; P.z = z; } } const g = groundH(P.x, P.z); P.swim = g < w - 1.15; if (P.swim) { P.y = lerp(P.y, w - 1.28, Math.min(1, dt * 6)); P.vy = 0; } else { P.vy -= 14 * dt; P.y += P.vy * dt; P.air = P.y > g + .05 && P.vy > -9; if (P.y <= g) { P.y = P.y < g - .02 ? lerp(P.y, g, Math.min(1, dt * 16)) : g; if (P.vy < -3) { P.land = 1; sfx.step(onJetty(P.x, P.z) ? 'wood' : 'sand'); } P.vy = 0; if (k.has(' ')) jump(); } } P.step += n * v * 1.5; }
}
const POSTS = { jacht: [[0, .9, .5]], snauw: [[0, 6.3, .6], [0, -2.6, .6]], spiegel: [[0, 11, .75], [0, -.6, .8], [0, -11.3, .6]] }; const postCache = new WeakMap();
function posts(S) { let l = postCache.get(S.m); if (!l) postCache.set(S.m, l = [...POSTS[S.type], [0, S.m.capst.z + 1.3, .75], [0, S.m.helm.z + .75, .62], ...S.m.cannons.map(c => [c.x, c.z, .62])]); return l; }
/** May someone at (px, pz) step to (x, z) on ship S? */
function okDeck(S, x, z, px, pz, y0, hop) { const y = S.H.walk(x, z); if (y - y0 > .5 || y0 - hop - y > .5 + hop || Math.abs(z) > S.d.L / 2 - 1 || Math.abs(x) > S.H.half(z, y + .1) - .42) return false; for (const [a, b, r] of posts(S)) if (Math.hypot(x - a, z - b) < r && Math.hypot(px - a, pz - b) > Math.hypot(x - a, z - b)) return false; return true; }
function battle(dt) {
  const T = isle('amsterdam'), home = Math.hypot(me.x - JETTY.x, me.z - JETTY.z) < 290; grace -= dt; const safe = home || grace > 0 || !!fight || (mode === 'land' && me.anchor);
  if ((spawnT -= dt) < 0) { spawnT = 14; if (foes.length < (quality ? 4 : 3) && has('snauw') && has('jacht') && has('spiegel')) for (let n = 0; n < 20; n++) { const a = rand(0, 6.28), r = rand(300, 1350), x = 170 + Math.cos(a) * r, z = 140 + Math.sin(a) * r; if (Math.hypot(x - me.x, z - me.z) < 420 || Math.hypot(x - JETTY.x, z - JETTY.z) < 480 || nearestIsle(x, z).d < 60 || (story.isFree(x, z) && Math.random() < .8)) continue; const q = save.xp > 700 ? .2 : save.xp > 200 ? .08 : 0, k = Math.random(); foes.push(new Foe(scene, k < q ? 'spiegel' : k < .5 ? 'snauw' : 'jacht', x, z, pick(FOES))); break; } }
  for (const f of foes) { if (fight?.foe === f) { f.update(dt); continue; } f.think(dt, me, safe || foes.some(o => o !== f && o.seen && !o.sinking && !f.hunt && !f.story), foeFire); if (f.first && mode !== 'land') { toast('tSail', true); sfx.bell(); } f.first = false; f.update(dt); const dx = f.x - me.x, dz = f.z - me.z, d = Math.hypot(dx, dz), m = (f.d.B + me.d.B) / 2 + 5; if (d < m && !f.sinking) { const q = (m - d) * dt * 3; f.x += dx / d * q; f.z += dz / d * q; me.x -= dx / d * q; me.z -= dz / d * q; } if (f.dead || (!f.hunt && !f.story && d > 1500)) { f.drop(); f.gone = true; } } foes = foes.filter(f => !f.gone);
  for (const s of shots) { s.life -= dt; for (let i = 0; i < 2; i++) { s.v.y -= GRAV * dt / 2; s.p.addScaledVector(s.v, dt / 2); through(s, s.foe ? [me] : foes); if (s.foe) { if (!me.sinking && me.hitTest(s.p)) { hitMe(s.p); s.life = 0; break; } } else { const f = foes.find(q => !q.sinking && q.hitTest(s.p)); if (f) { hitFoe(f, s.p, s.dmg); s.life = 0; break; } const q = life.trader; if (q?.hitTest(s.p)) { fx.wood(s.p); sfx.hit(); q.crew.jolt(); toast('tFriend', true); s.life = 0; break; } } } if (s.life > 0 && s.p.y < seaHeight(s.p.x, s.p.z)) { fx.splash(s.p.x, s.p.z); sfx.splash(cam.position.distanceTo(s.p)); s.life = 0; } else if (s.life > 0 && s.p.y < terrainH(s.p.x, s.p.z)) { fx.sand(s.p.x, s.p.y, s.p.z); s.life = 0; } } shots = shots.filter(s => s.life > 0); if (!balls.parent) scene.add(balls); balls.count = Math.min(64, shots.length); for (let i = 0; i < balls.count; i++) balls.setMatrixAt(i, BM.makeTranslation(shots[i].p)); balls.instanceMatrix.needsUpdate = true;
  for (const b of [me, ...foes]) if (b.slam && b.speed > 3) { const d = cam.position.distanceTo(b.m.group.position); if (d < 160) { fx.bow(b, clamp(b.speed / 9, .4, 1.3)); if (d < 70) sfx.slam(d); if (b === me && mode !== 'land') shake = Math.max(shake, .16); } }
  if (me.speed > 4 && Math.random() < dt * me.speed * 1.6) { const a = me.toWorld(rand(-1, 1) * me.d.B * .22, 0, me.d.L * .44); fx.add(a.x, seaHeight(a.x, a.z) + .2, a.z, rand(-2, 2), rand(1.5, 3.8), rand(-2, 2), .8, .6, 1.8, [.92, .97, 1], .5, 8, .4); }
}
function floating(dt) { for (const c of crates) { c.t += dt; if (c.y == null) c.y = seaHeight(c.x, c.z) - .5; bob(c, dt, .45); c.m.position.set(c.x, c.y + .12 - Math.max(0, c.t - 110) * .1, c.z); c.m.rotation.set(c.tx + Math.sin(env.t + c.r) * .12, c.r, c.tz + Math.cos(env.t * .8 + c.r) * .12); if (me.hullDist(c.x, c.z) < 3.2 || (mode === 'land' && Math.hypot(P.x - c.x, P.z - c.z) < 2)) { c.got = true; save.g += c.g; purse(); keep(); sfx.coin(); toast('tCargo', false, c.g); fx.glint(c.x, c.m.position.y, c.z); debris.burst(c.m.position, { x: 0, y: .6, z: 0 }, 11, 3.2, .62, 1); sfx.hit(); } if (c.got || c.t > 125) scene.remove(c.m); } crates = crates.filter(c => !c.got && c.t < 125); }
function place(dt) { if (sloop?.visible) { const q = sloop.position; q.y = Math.max(groundH(q.x, q.z) + .02, seaHeight(q.x, q.z) - .12); sloop.rotation.z = Math.sin(env.t * 1.1) * .05; if (mode !== 'land' && !rowing) sloop.visible = false; } const n = nearestIsle(me.x, me.z), id = n.d < 85 ? n.i.id : ''; if (id && id !== near && mode === 'helm') toast(id === 'amsterdam' ? 'tMoor' : 'tLandHere', false, n.i.name); near = id; if (me.tear > 0) { me.rip(-dt * .006 * me.d.crew); if ((atJetty() && me.anchor) || (!me.tear && !me.leaks)) me.mend(); } if (atJetty() && me.anchor && shot < maxShot()) { shot = maxShot(); toast('tStocked'); } if (mode === 'land') { const m = marks.find(q => Math.hypot(q.dig.x - P.x, q.dig.z - P.z) < 14); if (m && !m.told) { m.told = true; toast('tDisturbed'); } } }

// ---------- camera ----------
const Q = new THREE.Quaternion(), Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), QI = new THREE.Quaternion(), E = new THREE.Euler(), cp = V3(0, 0, 0), ct = V3(0, 0, 0); let snapCam = true, fov = 60, wasMode = '';
function shipView(p, yaw, pitch, k, S = me) { S.m.group.updateMatrixWorld(); S.toWorld(p.x, p.y, p.z, cam.position); Q1.setFromEuler(E.set(0, S.yaw, 0, 'YXZ')); Q2.copy(S.m.group.quaternion).multiply(Q.copy(Q1).invert()); Q.copy(QI).slerp(Q2, k); cam.quaternion.copy(Q).multiply(Q1).multiply(Q2.setFromEuler(E.set(pitch, yaw + Math.PI, 0, 'YXZ'))); }
// Chase camera: hangs behind the ship on springs. She turns first and the camera comes after, it falls back when she speeds up,
// looks into the bend, does not bob along with every wave and never dives into the sea or an island.
const chase = { p: V3(0, 0, 0), v: V3(0, 0, 0), yaw: 0, vy: 0, side: 0, roll: 0 };
function chaseCam(dt, tall) {
  const d = me.d, C = chase, first = wasMode !== 'helm' || Math.hypot(C.p.x - me.x, C.p.z - me.z) > 60; if (first) { C.p.set(me.x, me.y, me.z); C.v.set(0, 0, 0); C.yaw = me.yaw; C.vy = C.side = 0; }
  const n = Math.max(1, Math.ceil(dt / .012)), h = dt / n, W = 6.5, wy = 1.7; for (let i = 0; i < n; i++) { C.v.x += ((me.x - C.p.x) * W * W - C.v.x * 2 * W) * h; C.v.z += ((me.z - C.p.z) * W * W - C.v.z * 2 * W) * h; C.v.y += ((me.y - C.p.y) * wy * wy - C.v.y * 2 * wy) * h; C.p.addScaledVector(C.v, h); C.vy += (wrap(me.yaw - C.yaw) * 9 - C.vy * 6) * h; C.yaw = wrap(C.yaw + C.vy * h); }
  const sp = clamp(me.speed / d.speed, 0, 1.2), a = C.yaw + orbit.yaw, c = Math.cos(orbit.pitch); C.side = lerp(C.side, me.rudder, Math.min(1, dt * 1.6)); let r = d.cam * orbit.zoom * (tall ? 1.18 : 1) * (.95 + .08 * sp);
  const px = Math.cos(me.yaw) * -C.side * d.L * .16, pz = -Math.sin(me.yaw) * -C.side * d.L * .16; ct.set(C.p.x + Math.sin(a) * d.L * (.26 + .10 * sp) + px, C.p.y + d.L * .27, C.p.z + Math.cos(a) * d.L * (.26 + .10 * sp) + pz);
  for (let i = 0; i < 8; i++) { cp.set(C.p.x - Math.sin(a) * c * r, C.p.y + d.L * .30 + Math.sin(orbit.pitch) * r, C.p.z - Math.cos(a) * c * r); if (terrainH(cp.x, cp.z) + 1.6 < cp.y || r < d.L * .7) break; r *= .88; }
  cp.y = Math.max(cp.y, seaHeight(cp.x, cp.z) + 2.2, terrainH(cp.x, cp.z) + 1.6); cam.position.copy(cp); cam.lookAt(ct); C.roll = lerp(C.roll, me.roll * .12 + C.side * .018, Math.min(1, dt * 2)); cam.rotateZ(C.roll); return 57 + sp * 11;
}
const key3 = (k, a) => { for (let i = 1; i < a.length; i++) if (k <= a[i][0]) { const [t0, ...p] = a[i - 1], [t1, ...q] = a[i], u = (k - t0) / (t1 - t0), e = u * u * (3 - 2 * u); return p.map((v, n) => v + (q[n] - v) * e); } return a[a.length - 1].slice(1); };
// one swing: [moment, x, y, z, rotation x, y, z]. First a cut from the right, then one from the left.
const REST = [.25, -.21, -.46, -.62, -.25, .30], CUTS = { 1: [[0, ...REST], [.22, .33, -.04, -.36, .25, -.35, -.75], [.52, -.06, -.28, -.52, -1.45, .25, 1.05], [.66, -.14, -.34, -.44, -1.60, .3, 1.35], [1, ...REST]], [-1]: [[0, ...REST], [.24, -.08, -.08, -.40, -.1, .5, 1.25], [.54, .26, -.26, -.52, -1.40, -.2, -.70], [.68, .36, -.32, -.42, -1.55, -.3, -1.0], [1, ...REST]] };
const CARRY = [.19, -.23, -.275, -1.05, .1, .68], DIGP = [.15, -.20, -.42, -2.05, 0, .35]; // spade: carried in two hands, and with the blade in the ground
const GUARD = [.10, -.15, -.42, -.18, .15, 1.15];
function holdItem(dt, tall) { blockT = blocking ? blockT + dt : 0; hand.guard = lerp(hand.guard || 0, blocking && item === 'sword' ? 1 : 0, Math.min(1, dt * 16)); hand.kick = Math.max(0, (hand.kick || 0) - dt * 5);
  hand.visible = !P.swim; const A = item === 'spade' && !carry, B = item === 'sword' && !carry; hand.chest.visible = !!carry; hand.spade.visible = A; hand.sword.visible = B; hand.swap = Math.max(0, (hand.swap || 0) - dt * 3.6); hand.dig = Math.max(0, (hand.dig || 0) - dt * 2.2);
  const dk = hand.digK = lerp(hand.digK || 0, act?.k === 'aDig' && holding ? 1 : 0, Math.min(1, dt * 7)), push = Math.sin(hand.dig * 3.1), air = P.hop > 0 || (mode === 'land' && P.air) ? 1 : 0; hand.lift = lerp(hand.lift || 0, air, Math.min(1, dt * 8));
  hand.position.set((tall ? -.2 : 0) * (1 - dk) + Math.sin(P.step) * .012, Math.abs(Math.cos(P.step)) * .012 - (dk < .5 ? 0 : push * .20) - hand.swap * .5 + hand.lift * .05, 0);
  const st = hand.stick, set = (x, y, z, rx, ry, rz) => { st.p.set(x, y, z); st.a.set(0, 1, 0).applyEuler(E.set(rx, ry, rz, 'XYZ')); E.order = 'YXZ'; };
  if (A) { set(...CARRY.map((v, i) => lerp(v, DIGP[i] - (i === 3 ? push * .35 : 0), dk))); st.p2.copy(st.p).addScaledVector(st.a, .22 + .08 * dk); } // second hand further down the shaft
  if (B) { const u = hand.sword.userData; u.t = Math.min(1, u.t + dt / .46); const gd = hand.guard, k = (u.t < 1 ? key3(u.t, CUTS[swingN]) : REST).map((v, i) => v + (GUARD[i] - v) * (u.t < 1 ? 0 : gd)); k[2] += hand.kick * .10; set(...k); }
}
function camera(dt) {
  shake = Math.max(0, shake - dt * 1.8); let F = 62; const w = innerWidth, h = innerHeight, tall = w < 760; hand.visible = false; captain.g.visible = mode === 'helm' || mode === 'title' || shopLook;
  if (mode === 'title' || shopLook) { if (!drag) (shopLook ? orbit2.yaw += dt * .10 : titleT += dt); const d = me.d, a = shopLook ? me.yaw + orbit2.yaw : me.yaw + 2.72 + Math.sin(titleT * .07) * .55 + orbit2.drag, r = d.L * (shopLook ? 1.12 : 1.02) * (tall ? 1.35 : 1) + 7, y = me.y; cp.set(me.x + Math.sin(a) * r, y + d.L * (shopLook ? .30 : .17) + 2.4, me.z + Math.cos(a) * r); ct.set(me.x, y + d.L * .31 + 1, me.z); cam.position.copy(cp); cam.position.y = Math.max(cam.position.y, seaHeight(cp.x, cp.z) + 1.4, groundH(cp.x, cp.z) + 2); cam.lookAt(ct); F = 46; if (shopLook) tall ? cam.setViewOffset(w, h, 0, h * .24, w, h) : cam.setViewOffset(w, h, w * .17, 0, w, h); else tall ? cam.setViewOffset(w, h, 0, h * .06, w, h) : cam.setViewOffset(w, h, -w * .15, h * .20, w, h); if (!cam.offs) cam.offs = true; }
  else { if (cam.offs) { cam.clearViewOffset(); cam.offs = false; }
    if (mode === 'helm') F = chaseCam(dt, tall);
    P.land = Math.max(0, (P.land || 0) - dt * 4.5); const dip = Math.sin(Math.min(1, P.land) * Math.PI) * .11; if (mode === 'deck') { shipView({ x: P.x, y: P.y + 1.66 - dip + Math.sin(P.step * 2) * .035, z: P.z }, view.yaw, view.pitch, .5, standOn()); holdItem(dt, tall); }
    if (mode === 'cross' && cross) { const c = cross, k = clamp(c.t, 0, 1), e = k * k * (3 - 2 * k), a = c.S1.toWorld(c.a.x, c.a.y + 1.66, c.a.z, cp), b = c.S2.toWorld(c.b.x, c.b.y + 1.66, c.b.z, ct); cam.position.lerpVectors(a, b, e); cam.position.y += Math.sin(k * Math.PI) * .75 + Math.abs(Math.sin(k * 12)) * .05; const w1 = c.S2 === me ? c.w0 : c.S2.yaw - fight.fs * Math.PI / 2; cam.quaternion.setFromEuler(E.set(-.10, c.w0 + wrap(w1 - c.w0) * e + Math.PI, 0, 'YXZ')); }
    if (mode === 'cannon') { const b = gun.side * Math.PI / 2; gun.mesh.rotation.set(-aim.pitch, aim.yaw, 0, 'YXZ'); shipView({ x: gun.x - gun.side * (1.75 - gun.kick * .1), y: gun.y + 1.42, z: gun.z - Math.sin(aim.yaw) * 1.2 }, b + aim.yaw, aim.pitch - .06, .5); F = 52; }
    if (mode === 'land') { cam.position.set(P.x, P.y + 1.66 - dip + (P.swim ? 0 : Math.sin(P.step * 2) * .04), P.z); if (P.swim) cam.position.y = Math.max(cam.position.y, seaHeight(P.x, P.z) + .3); cam.quaternion.setFromEuler(E.set(view.pitch, view.yaw + Math.PI, 0, 'YXZ')); holdItem(dt, tall); } }
  wasMode = mode; if (shake > 0) { cam.position.x += rand(-1, 1) * shake * .12; cam.position.y += rand(-1, 1) * shake * .12; } if (tall) F += 8; if (Math.abs(fov - F) > .05) { fov = lerp(fov, F, Math.min(1, dt * 5)); cam.fov = fov; cam.updateProjectionMatrix(); }
  if (mode === 'land') lamp.position.set(cam.position.x + Math.sin(view.yaw) * .9, cam.position.y + 1.7, cam.position.z + Math.cos(view.yaw) * .9); else me.toWorld(0, me.m.helm.y + 2.6, me.m.helm.z, lamp.position); lamp.intensity = Math.max(env.night, env.storm * .45) * (mode === 'land' ? 17 : 60);
}

// ---------- HUD ----------
let hudT = 0; const bearing = (x, z) => { const a = mode === 'land' ? P : me; return Math.atan2(x - a.x, -(z - a.z)); };
function goal() {
  const v = G.voyage, aboard = mode !== 'land', at = (k, o, ...a) => ({ s: t(k, ...a), o }), shipO = !aboard && sloop?.visible ? { x: sloop.position.x, z: sloop.position.z } : { x: me.x, z: me.z }, npc = id => NPCS.find(n => n.id === id), T = isle('amsterdam');
  if (fight) return fight.phase === 'won' ? at(fight.looted ? 'oBack' : 'oLoot', null) : stand ? at('oFight', null, fight.left) : at('oThrow', null);
  { const R = raid(); if (R && (R.phase === 'fight' || (R.phase === 'won' && !R.looted))) return R.phase === 'fight' ? at('oFort', null, R.left) : at('oLoot', { x: R.fort.chest.position.x, z: R.fort.chest.position.z }); }
  const sail = (o, k, name) => mode !== 'helm' ? at('oHelm', o) : me.anchor ? at('oAnchor', o) : at(k, o, name); const target = v?.digs?.filter(d => !d.done).sort((a, b) => Math.hypot(a.x - me.x, a.z - me.z) - Math.hypot(b.x - me.x, b.z - me.z))[0];
  if (carry && mode === 'land' && edge(T, P.x, P.z) > 1.7) return at('oBoard', shipO);
  if (target) { const i = isle(target.isle); if (!aboard) return edge(i, P.x, P.z) < 2.1 ? at('oDig', target, i.name) : at('oBoard', shipO); return nearestIsle(me.x, me.z).i === i && nearestIsle(me.x, me.z).d < NEAR ? at('oLand', target, i.name) : sail(target, 'oSailTo', i.name); }
  const tale = !v && story.ch; if ((hold.length || carry) && !(tale && !(mode === 'land' && edge(T, P.x, P.z) < 1.9))) { if (!aboard) return edge(T, P.x, P.z) < 1.9 ? at('oHand', npc('cabinet')) : at('oBoard', shipO); const [x, z] = jettyPoint(JETTY.len); return atJetty() && me.anchor ? at('oLand', { x, z }, 'Amsterdam') : sail({ x, z }, 'oReturn'); }
  if (v?.foe) { const f = foes.find(q => q.hunt), o = f ? { x: f.x, z: f.z } : { x: v.foe.at[0], z: v.foe.at[1] }; return aboard ? sail(o, 'oHunt', v.foe.name) : at('oBoard', shipO); }
  if (tale) { // the story shows the way when you have no other voyage
    const c = story.ch, o = story.spot, i = c.isle && isle(c.isle), here = i && nearestIsle(me.x, me.z).i === i && nearestIsle(me.x, me.z).d < NEAR;
    if (c.type === 'home') { const [x, z] = jettyPoint(JETTY.len); return !aboard ? edge(T, P.x, P.z) < 1.9 ? at('oHeron', npc('voyage')) : at('oBoard', shipO) : atJetty() && me.anchor ? at('oLand', { x, z }, i.name) : sail({ x, z }, 'oSailTo', i.name); }
    if (!aboard) return c.type !== 'foe' && c.type !== 'search' && edge(i, P.x, P.z) < 2.3 ? at({ dig: 'oDig', talk: 'oTalkF', fort: 'oStorm' }[c.type], o, i.name) : at('oBoard', shipO);
    if (c.type === 'foe') return sail(o, 'oHunt', c.name); if (c.type === 'search') { const d = story.dist(); return d > 215 ? sail(o, 'oWreck') : at(d < 26 ? Math.abs(me.speed) < 2.4 ? 'oBell' : 'oSlow' : d < 62 ? 'oHot' : d < 120 ? 'oWarm' : 'oCold', null); }
    return here ? at('oLand', o, i.name) : sail(o, 'oSailTo', i.name);
  }
  const ask = save.story ? 'oTalk' : 'oTalkR'; if (!aboard && edge(T, P.x, P.z) < 1.9) return at(ask, npc('voyage')); return aboard && save.story && !(atJetty() && me.anchor) ? at('oFree', npc('voyage')) : at(ask, npc('voyage'));
}
const wasLoading = { 1: false, '-1': false };
function gunState() { // reload progress per side, for the HUD
  const o = { look: Math.sin(orbit.yaw) >= 0 ? 1 : -1 }; for (const s of [1, -1]) { const l = me.m.cannons.filter(c => c.side === s), t = Math.max(...l.map(c => c.load)); o[s] = { t, bars: l.map(c => c.load > 0 ? 1 - c.load / (c.full || 1) : 1) }; if (wasLoading[s] && t <= 0 && mode !== 'land') sfx.ready(); wasLoading[s] = t > 0; }
  if (gun) o.gun = { t: gun.load, p: gun.load > 0 ? 1 - gun.load / (gun.full || 1) : 1 }; o.show = mode === 'helm' || mode === 'cannon' || (mode === 'deck' && (o[1].t > 0 || o[-1].t > 0)); return o;
}
function paint() {
  if ((hudT -= 1) > 0 || $('hud').hidden) return; hudT = 3; const g = goal(), a = mode === 'land' ? P : me, vy = mode === 'land' ? view.yaw : mode === 'helm' ? me.yaw + orbit.yaw : mode === 'cannon' ? me.yaw + gun.side * Math.PI / 2 + aim.yaw : standOn().yaw + view.yaw, m = [];
  if (mode === 'land') m.push({ b: bearing(me.x, me.z), c: '#ffffff' }); for (const f of foes) if (!f.sinking && !f.prize && Math.hypot(f.x - a.x, f.z - a.z) < 380) m.push({ b: bearing(f.x, f.z), c: '#e8412a' }); if (g.o) m.push({ b: bearing(g.o.x, g.o.z), c: '#f0b83a' });
  hud({ bearing: Math.PI - vy, marks: m, goal: g.s, dist: g.o ? Math.round(Math.hypot(g.o.x - a.x, g.o.z - a.z) / 5) * 5 : 0, wind: (me.yaw - env.windA) * 57.2958, wf: me.wind(), sail: me.sail, water: me.water, leaks: me.leaks, shot, hold: hold.length + (carry ? 1 : 0), aim: mode === 'cannon', helm: mode === 'helm', guns: gunState(), sea: mode !== 'land' && !stand, kn: Math.abs(me.speed) * .75, windKn: 18.5 * env.windS, auto: !!save.auto, item: free() && !carry ? item : null, hp: P.hp, fight: !!stand || hot(), act: isOpen() ? null : act && t(act.k, ...(act.a || [])), act2: isOpen() ? null : act?.alt && t(act.alt.k), prog: act?.hold && act.hold < 50 ? prog / act.hold : 0 });
}

// ---------- input ----------
let drag = null; orbit2.drag = 0; const canvas = $('view'); let locked = false;
function lock() { if (touch || mode === 'title' || isT) return; try { const p = canvas.requestPointerLock?.(); p?.catch?.(() => {}); } catch { /* fall back to dragging */ } }
function unlock() { if (document.pointerLockElement) document.exitPointerLock(); keys.clear(); }
function look(dx, dy, k = 1) { const s = .0023 * k; if (mode === 'helm') { orbit.yaw = wrap(orbit.yaw - dx * s * 1.15); orbit.pitch = clamp(orbit.pitch + dy * s, -.12, 1.15); } else if (mode === 'cannon') { aim.yaw = clamp(aim.yaw - dx * s * .7, -.65, .65); aim.pitch = clamp(aim.pitch - dy * s * .7, -.12, .42); } else if (mode === 'title' || shopLook) { orbit2.yaw -= dx * s * 2; orbit2.drag -= dx * s; } else { view.yaw = wrap(view.yaw - dx * s); view.pitch = clamp(view.pitch - dy * s, -1.35, 1.3); } }
function input() {
  document.addEventListener('pointerlockchange', () => { locked = document.pointerLockElement === canvas; });
  addEventListener('keydown', e => { const k = e.key.toLowerCase(); if (['arrowup', 'arrowdown', 'arrowleft', 'arrowright', ' '].includes(k) && !isOpen() && mode !== 'title') e.preventDefault(); if (k === 'escape' && isOpen() && isOpen() !== 'sunk') { hide(); return; } if (e.repeat || mode === 'title') return; for (const [q, p] of [['m', 'map'], ['l', 'story']]) if (k === q) { if (isOpen() === p) hide(); else if (!isOpen()) show(p); return; } if (isOpen()) return; keys.add(k); if (k === 'e') pressAct(); if (k === 'r') pressAlt(); if (k === ' ') { if (mode === 'helm' || mode === 'cannon') fire(); else jump(); } if (k === 'f') blocking = true; if (k === '1') equip('sword'); if (k === '2') equip('spade'); if (k === 'q') equip(item === 'sword' ? 'spade' : 'sword'); if (k === 't' && mode !== 'land') toggleAuto(); });
  addEventListener('keyup', e => { const k = e.key.toLowerCase(); keys.delete(k); if (k === 'f') blocking = false; if (k === 'e') holding = false; }); addEventListener('blur', () => { keys.clear(); holding = blocking = false; }); addEventListener('mousedown', e => { if (e.button === 2 && free()) blocking = true; }); addEventListener('mouseup', e => { if (e.button === 2) blocking = false; });
  document.addEventListener('mousemove', e => { if (locked) look(e.movementX, e.movementY); });
  canvas.addEventListener('pointerdown', e => { snd.wake(); if (e.button === 2) return; if (mode === 'title') snd.music(true); drag = { id: e.pointerId, x: e.clientX, y: e.clientY, m: 0 }; try { canvas.setPointerCapture(e.pointerId); } catch { /* synthetic event */ } if (!touch && mode !== 'title' && !isOpen()) { if (locked) fire(); else lock(); } });
  canvas.addEventListener('pointermove', e => { if (!drag || drag.id !== e.pointerId || locked) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; drag.m += Math.abs(dx) + Math.abs(dy); look(-dx * (touch ? -1 : -1), dy, touch ? 2.1 : 1.6); });
  const up = e => { if (drag?.id === e.pointerId) { if (!touch && !locked && drag.m < 5 && mode !== 'title' && !isOpen()) fire(); drag = null; } }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('contextmenu', e => e.preventDefault());
  for (const b of $('bar').children) b.addEventListener('pointerdown', e => { e.preventDefault(); equip(b.dataset.item); }); $('auto').addEventListener('click', () => toggleAuto()); $('pblock').addEventListener('pointerdown', e => { e.preventDefault(); if (item !== 'sword') equip('sword'); blocking = true; }); for (const q of ['pointerup', 'pointercancel', 'pointerleave']) $('pblock').addEventListener(q, () => { blocking = false; }); $('pjump').addEventListener('pointerdown', e => { e.preventDefault(); jump(); }); $('pcut').addEventListener('pointerdown', e => { e.preventDefault(); if (item !== 'sword') equip('sword'); else swing(); });
  canvas.addEventListener('wheel', e => { if (free()) { if (Math.abs(e.deltaY) > 8 && !(hand.swap > .2)) equip(item === 'sword' ? 'spade' : 'sword'); return; } orbit.zoom = clamp(orbit.zoom * (1 + Math.sign(e.deltaY) * .08), .55, 1.8); }, { passive: true });
  $('act2').addEventListener('pointerdown', e => { e.preventDefault(); pressAlt(); }); const A = $('act'); A.addEventListener('pointerdown', e => { e.preventDefault(); snd.wake(); pressAct(); }); for (const k of ['pointerup', 'pointercancel', 'pointerleave']) A.addEventListener(k, () => { holding = false; });
  const S = $('stick'), nub = S.firstElementChild; let sid = null; const mv = e => { if (e.pointerId !== sid) return; const r = S.getBoundingClientRect(); let x = (e.clientX - r.left - r.width / 2) / (r.width / 2), y = (e.clientY - r.top - r.height / 2) / (r.height / 2); const n = Math.hypot(x, y); if (n > 1) { x /= n; y /= n; } stick.x = Math.abs(x) < .12 ? 0 : x; stick.y = Math.abs(y) < .12 ? 0 : y; nub.style.transform = `translate(${x * 38}px,${y * 38}px)`; }; S.addEventListener('pointerdown', e => { sid = e.pointerId; try { S.setPointerCapture(sid); } catch { /* synthetic event */ } mv(e); }); S.addEventListener('pointermove', mv); for (const k of ['pointerup', 'pointercancel']) S.addEventListener(k, e => { if (e.pointerId !== sid) return; sid = null; stick.x = stick.y = 0; nub.style.transform = ''; });
  for (const [id, k] of [['pup', 'up'], ['pdown', 'down']]) { const b = $(id); b.addEventListener('pointerdown', e => { e.preventDefault(); keys.add(k); }); for (const q of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(q, () => keys.delete(k)); } $('pfire').addEventListener('pointerdown', e => { e.preventDefault(); fire(); });
  addEventListener('pagehide', keep);
}
if (isT) window.T = { story: () => story, landing, goAshore, rowBack, get sloop() { return sloop; }, pressAlt, isOpen, forts: () => forts, raid, get scene() { return scene; }, G, env, step, get s() { return { mode, P, me, foes, shots, hold, carry, shot, view, orbit, act, crates, marks, aim, gun }; }, set: o => { if ('noDraw' in o) noDraw = o.noDraw; if (o.shot != null) shot = o.shot; if (o.mode) mode = o.mode; if (o.view) Object.assign(view, o.view); if (o.orbit) Object.assign(orbit, o.orbit); if (o.P) Object.assign(P, o.P); if (o.grace != null) grace = o.grace; if (o.hold) hold = o.hold; }, land, board, walkTo: a => { const [x, z] = jettyPoint(a); land(x, z, wrap(Math.atan2(-JETTY.dx, -JETTY.dz))); }, takeHelm, takeGun, pressAct, fire, addFoe: (ty, x, z) => { const f = new Foe(scene, ty, x, z, 'Test'); foes.push(f); return f; }, dug, npc: id => { const n = NPCS.find(q => q.id === id); land(n.x + 1, n.z + 1, 0); }, save, get storm() { return storm; }, gfx: () => gfx, ease, fx: () => fx, keys, hitFoe, fight: () => fight, grapple, boardable, block: b => { blocking = b; }, stand: () => stand, foes: () => foes, equip, swing, jump, toggleAuto, item: () => item, debris: () => debris, hand: () => hand, view: () => cam, life: () => life, self: () => self, harbour: () => world.harbour, npcs: () => NPCS, ready: () => ['jacht', 'snauw', 'spiegel'].every(has), clouds: () => sea.clouds(0, true), info: () => R.info.render, get cam() { return cam; } };
boot().catch(e => { console.error(e); const l = $('loadtxt'); if (l) l.textContent = t('loadFail'); });
