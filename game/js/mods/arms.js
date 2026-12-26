// Chain shot against masts and sails, grape shot against a crowded deck, and a flintlock pistol for close by.
// Round shot stays as it was. Chain and grape are limited: the shipwright sells them, and a captured ship has some.
import { loadGoods } from './museum.js';

const S0 = p => `<svg viewBox="0 0 120 120" fill="none" stroke="#1A1714" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
const KINDS = {
  round: { i: S0('<circle cx="60" cy="62" r="34" fill="#4a5054"/><path d="M42 50q7-12 20-13" stroke="#aab4b8" stroke-width="6"/>'), name: ['Round shot', 'Kogel'], text: ['Goes through the hull. The best way to sink a ship.', 'Gaat door de romp. Zo breng je een schip tot zinken.'] },
  chain: { i: S0('<path d="M44 44a21 21 0 1 0-29 29z" fill="#4a5054"/><path d="M76 76a21 21 0 1 0 29-29z" fill="#4a5054"/><path d="M46 60l8 4M60 60l6 6M70 66l6 2" stroke="#8d9599" stroke-width="9"/><path d="M42 57l38 14" stroke-width="3"/>'), name: ['Chain shot', 'Kettingkogel'], cost: 45, n: 6, text: ['Two half balls on a chain. In flight they swing apart and tear sails and rigging. Hit a few times and the mast comes down.', 'Twee halve kogels aan een ketting. In de lucht slaan ze uit elkaar en scheuren zeilen en touwen kapot. Raak een paar keer en de mast gaat om.'] },
  grape: { i: S0('<path d="M36 46h48l8 46q-32 14-64 0z" fill="#cdb98d"/><path d="M42 46q18-22 36 0" fill="#cdb98d"/><g fill="#4a5054" stroke-width="3"><circle cx="48" cy="66" r="9"/><circle cx="68" cy="62" r="9"/><circle cx="58" cy="82" r="9"/><circle cx="78" cy="80" r="9"/></g><path d="M46 44h28" stroke="#8a5a31" stroke-width="7"/>'), name: ['Grape shot', 'Schroot'], cost: 40, n: 6, text: ['A canvas bag full of small balls, for close by. Fewer men are left when you board.', 'Een linnen zak vol kleine kogels, voor dichtbij. Dan staan er minder mannen als je entert.'] }
};
/** The masts of every ship: how far forward, and how high. The first one is the main mast. */
export const MASTS = { jacht: [[.9, 13.2]], snauw: [[-2.6, 19.5], [6.3, 17.5]], spiegel: [[-.6, 27.5], [11, 24], [-11.3, 17.5]] };
const NEED = { jacht: 3, snauw: 4, spiegel: 6 }, SOLID = new Set(['oak', 'bottom', 'dark', 'paint', 'gold', 'inner', 'red', 'white', 'deck', 'stern', 'glass', 'zp_spiegel', 'zp_band']);

const HULLM = new Set(['oak', 'dark', 'paint', 'gold', 'inner', 'red', 'white', 'deck']);

export default g => {
  const { THREE, save, el, btn, pic, t, sfx, fx, env, P, clamp, lerp } = g, A = save.arms ||= { chain: 6, grape: 4, kind: 'round' }, L2 = a => a[g.lang() === 'nl' ? 1 : 0], ss = x => x * x * (3 - 2 * x); let sel = null, was = '', flying = new Map(), pool = [], falls = [], down = [], tip = 0;

  // ----- which shot goes into the guns -----
  function pickKind(k) { A.kind = k; sfx.click(); draw(); g.keep(); }
  const next = () => { const l = ['round', 'chain', 'grape'].filter(k => k === 'round' || A[k] > 0); pickKind(l[(l.indexOf(A.kind) + 1) % l.length]); };
  function draw() { if (!sel) { sel = el('button', 'ammo'); sel.type = 'button'; sel.id = 'ammo'; sel.append(el('i'), el('b'), el('kbd', '', 'X')); sel.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); next(); }); document.getElementById('hud').append(sel); } const k = KINDS[A.kind]; sel.firstChild.replaceChildren(pic(k.i)); sel.children[1].textContent = A.kind === 'round' ? '' : A[A.kind]; sel.setAttribute('aria-label', L2(k.name)); sel.title = L2(k.name); }

  // ----- a chain shot in the air: two half balls that whirl -----
  function whirl(s) { if (!g.has('arm_chain')) return; let o = flying.get(s); if (!o) { o = pool.pop() || (() => { const m = new THREE.Group(), c = g.model('arm_chain'); c.scale.setScalar(2.1); m.add(c); return m; })(); o.spin = Math.random() * 6; flying.set(s, o); g.scene.add(o); } o.position.copy(s.p); o.spin += .55; o.rotation.set(.35, Math.atan2(s.v.x, s.v.z), o.spin, 'YXZ'); }

  /** A chain shot goes through the rigging. */
  function rigging(f, p) {
    f.rig = (f.rig || 0) + 1; f.seen = true; f.rip(.18); f.k.speed = Math.max(.42, 1 - f.rig * .12); sfx.rip(); if (g.quality) g.after(.08, () => sfx.rip()); for (let i = 0; i < 9; i++) fx.add(p.x, p.y, p.z, (Math.random() - .5) * 3, Math.random() * 2, (Math.random() - .5) * 3, 1 + Math.random(), .5, 1.6, [.86, .80, .68], .75, -.4, 1); f.crew?.jolt?.();
    if (f.rig >= NEED[f.type] && !f.fallen) dismast(f, p); else if (f.rig === 1) g.toast('arRig');
  }
  /** The mast breaks off above the deck and goes overboard with its sails: everything of the ship that stands above the break is drawn twice, once cut away and once on a hinge. */
  function dismast(f, p) {
    const m = f.m, body = m.body, [mz, hgt] = MASTS[f.type][0], one = MASTS[f.type].length === 1, y0 = m.H.deckAt(mz) + 2.3, half = one ? 99 : Math.abs(MASTS[f.type][1][0] - mz) / 2; f.fallen = true; body.updateWorldMatrix(true, true); const inv = new THREE.Matrix4().copy(body.matrixWorld).invert(), U = { uCut: { value: new THREE.Vector4(mz, y0, half, 1) } };
    const piv = new THREE.Group(); piv.position.set(0, y0, mz); body.add(piv); const cut = (src, to, keep) => { const M = src.clone(); M.onBeforeCompile = (s, r) => { src.onBeforeCompile?.(s, r); Object.assign(s.uniforms, U, { uTo: { value: to } }); s.vertexShader = 'uniform mat4 uTo; varying vec3 vCut;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvCut=(uTo*vec4(transformed,1.)).xyz;'); s.fragmentShader = 'uniform vec4 uCut; varying vec3 vCut;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\n{ float jag=.35*sin(vCut.x*23.)+.25*sin(vCut.z*31.+1.); bool up=vCut.y>uCut.y+jag*.5&&abs(vCut.z-uCut.x)<uCut.z; if(${keep ? '!up' : 'up'}) discard; }`); }; M.customProgramCacheKey = () => (src.customProgramCacheKey?.() || '') + 'cut' + keep; return M; };
    crop(f, inv, piv, mz, y0);
    const parts = []; m.group.traverse(q => { if (!q.isMesh || q.isSkinnedMesh || SOLID.has(q.userData.mat) || !q.userData.mat) return; let o = q; while (o && o !== body) o = o.parent; if (!o) return; const b = m.sails.some(s => s.m === q) || m.flags.some(s => s.children.includes(q)); if (!b) parts.push(q); });
    for (const q of parts) { const inBrace = m.braces.some(b => { let o = q; while (o) { if (o === b.g) return true; o = o.parent; } return false; }); if (inBrace) continue; const to = new THREE.Matrix4().multiplyMatrices(inv, q.matrixWorld), c = new THREE.Mesh(q.geometry, cut(q.material, to, true)); q.material = cut(q.material, to, false); c.castShadow = q.castShadow; c.frustumCulled = false; const L = new THREE.Matrix4().makeTranslation(0, -y0, -mz).multiply(to); L.decompose(c.position, c.quaternion, c.scale); piv.add(c); }
    for (const b of m.braces) { const o = b.g; if (Math.abs(o.position.z - mz) < 1.9 && o.position.y > y0 - 1 || (one && o.position.z < 3)) { o.position.y -= y0; o.position.z -= mz; piv.add(o); } else if (one || (o.position.lengthSq() < .01 && f.type === 'snauw' && mz > 3)) o.visible = false; } for (const s of m.flags) if (s.position.y > y0 && Math.abs(s.position.z - mz) < 3) { s.position.y -= y0; s.position.z -= mz; piv.add(s); }
    const [lx] = f.toLocal(g.me.x, g.me.z); falls.push({ f, piv, t: 0, side: lx > 0 ? -1 : 1, wet: false }); f.k.speed = .10; f.tear = Math.max(f.tear || 0, .6); f.hp = Math.min(f.hp, f.d.hp * .7); const w = f.toWorld(0, y0, mz); g.debris.burst({ x: w.x, y: w.y, z: w.z }, { x: 0, y: .8, z: 0 }, 26, 6, 1.2, 1); fx.wood({ x: w.x, y: w.y, z: w.z }, 22); sfx.hit(); g.after(.25, () => sfx.hit()); g.after(.6, () => sfx.creak()); g.toast('arMast'); g.gainXP(12); g.snd.say('won', { gap: 30, d: 6, now: false }); g.after(1.9, () => sfx.cheer(5));
  }
  /** The crow's nest belongs to the model of the hull: those triangles move over to the falling mast. */
  function crop(f, inv, piv, mz, y0) {
    const v = new THREE.Vector3(), L = []; f.m.group.traverse(q => { if (q.isMesh && !q.isSkinnedMesh && !q.isInstancedMesh && HULLM.has(q.userData.mat) && q.geometry.index) L.push(q); });
    for (const q of L) { const to = new THREE.Matrix4().multiplyMatrices(inv, q.matrixWorld), P = q.geometry.attributes.position, I = q.geometry.index, up = new Uint8Array(P.count); let any = 0; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(to); if (v.y > y0 + 1.5 && Math.abs(v.z - mz) < 2.6 && Math.abs(v.x) < 2.4) { up[i] = 1; any++; } } if (!any) continue;
      const A = [], B = []; for (let i = 0; i < I.count; i += 3) { const a = I.getX(i), b = I.getX(i + 1), c = I.getX(i + 2); (up[a] && up[b] && up[c] ? A : B).push(a, b, c); } const part = l => { const o = new THREE.BufferGeometry(); for (const n in q.geometry.attributes) o.setAttribute(n, q.geometry.attributes[n]); o.setIndex(l); o.boundingSphere = q.geometry.boundingSphere; return o; };
      const c = new THREE.Mesh(part(A), q.material); c.castShadow = true; c.frustumCulled = false; new THREE.Matrix4().makeTranslation(0, -y0, -mz).multiply(to).decompose(c.position, c.quaternion, c.scale); piv.add(c); q.geometry = part(B); }
  }
  /** Small balls sweep the deck: now and then a man falls and the rest take cover. */
  function sweep(f, p) { f.grape = (f.grape || 0) + 1; f.seen = true; fx.wood({ x: p.x, y: p.y, z: p.z }, 3); if (f.grape % 3 === 1) sfx.dig?.(); f.crew?.jolt?.(); const l = f.crew?.men; if (l && f.grape % 5 === 0 && l.length > Math.max(1, Math.ceil((f.men0 ||= l.length) * .45)) && !g.fight) { const h = l.pop(); down.push({ h, t: 0 }); if (f.grape === 5) g.toast('arSwept'); } }

  // ----- the pistol -----
  const FI = .62, READY = [.17, -.17, -.44, -(Math.PI / 2 - FI), .03, .02], gun = { load: 0, kick: 0, cock: null }; let made = false;
  function make() {
    made = true; const wrap = new THREE.Group(), inn = g.model('arm_pistol'); inn.rotation.set(-FI, Math.PI, 0); const turn = new THREE.Group(); turn.add(inn); wrap.add(turn); gun.turn = turn; if (g.has('arm_cock')) { gun.cock = g.model('arm_cock'); gun.cock.position.set(-.0236, .0880, -.0320); inn.add(gun.cock); }
    g.addItem({ id: 'pistol', key: '3', icon: '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M3 11h20l4-2v5H16l-2 3-5 1-4 9H1l3-12z" fill="#b57f4b" stroke="#1a1714" stroke-width="2" stroke-linejoin="round"/><path d="M8 10h19" stroke="#c3cbd0" stroke-width="3.4"/><path d="M12 10V6l3 2" stroke="#1a1714" stroke-width="2" fill="none"/></svg>', thing: wrap, grip: 0, at: hold, fire, draw: () => sfx.ready?.() });
  }
  /** Where the hand is: ready, kicked up by the shot, or low and tilted while loading. */
  function hold(dt) {
    gun.kick = Math.max(0, gun.kick - dt * 3.4); const u = gun.load > 0 ? 1 - gun.load / 4 : 1, w = u < 1 ? ss(clamp(u / .16, 0, 1)) * (1 - ss(clamp((u - .84) / .16, 0, 1))) : 0, k = gun.kick * gun.kick, ram = w > .8 ? Math.sin(u * 46) * .012 : 0; const o = READY.slice(); if (g.cam.aspect < 1) { o[0] += .085; o[1] -= .05; o[2] -= .07; } o[0] = lerp(o[0], .02, w); o[1] = lerp(o[1] + k * .05, -.23 + ram, w); o[2] = lerp(o[2] + k * .12, -.40, w); o[3] = lerp(o[3] + k * .75, -.35, w); o[5] = lerp(o[5], .55, w); if (gun.cock) gun.cock.rotation.x = gun.load > .7 ? .73 : 0; return o;
  }
  function fire() {
    if (gun.load > 0 || g.carry || P.swim || g.inside || g.blocking) { if (gun.load > 0) sfx.click(); return; } gun.load = 4; gun.kick = 1; const c = g.cam, d = new THREE.Vector3(), o = new THREE.Vector3(); c.getWorldDirection(d); c.getWorldPosition(o); const m = o.clone().addScaledVector(d, .75); m.y -= .10; fx.smoke(m, d, g.quality ? 9 : 5, .55); fx.add(m.x, m.y, m.z, d.x * 2, d.y * 2, d.z * 2, .09, .5, .7, [1, .78, .35], .95, 0, 2); sfx.pistol(); g.shake(.16); g.after(.02, () => hit(o, d));
    for (const h of g.world.harbour.all) if (g.mode === 'land' && Math.hypot(h.g.position.x - P.x, h.g.position.z - P.z) < 16) h.scare = 2.4; if (g.mode === 'land' && Math.hypot(P.x - g.JETTY.x, P.z - g.JETTY.z) < 90) g.toast('arTown', true);
  }
  /** A pistol shot of somebody at P in this fight. True when it hits. mine = you fired it yourself, otherwise a friend on board. */
  function strike(F, P, yaw, pitch, mine) {
    const sl = Math.tan(clamp(pitch, -1.2, 1.2)), sx = Math.sin(yaw), cz = Math.cos(yaw); let b = null, m = 34; for (const e of F.men) { if (e.st === 'dead') continue; const q = e.h.g.position, dx = q.x - P.x, dz = q.z - P.z, a = dx * sx + dz * cz, side = Math.abs(dx * cz - dz * sx), y = P.y + 1.58 + sl * a - q.y; if (a > .3 && a < m && side < .40 + a * .016 && y > -.1 && y < 2.05) { m = a; b = e; } }
      if (b) { if (b.st === 'watch' || b.st === 'hold') F.set(b, 'guard'); b.hp -= 1; F.wound(b, P, mine); sfx.cut(m); return true; } return false;
  }
  /** Who stands in the line of fire? The fights work in the space of the deck, so the line is taken in that space too. */
  function hit(o, d) {
    if (g.guest) { g.guest.pistol?.(g.view.yaw, g.view.pitch); return; } const F = g.fight && g.stand ? g.fight : g.raid; if (F && (F.phase === 'fight' || F.phase === 'quiet') && strike(F, P, g.view.yaw, g.view.pitch, true)) return;
    for (let a = 1; a < 60; a += .6) { const x = o.x + d.x * a, y = o.y + d.y * a - a * a * .0012, z = o.z + d.z * a; if (g.solids.some(s => Math.hypot(s.x - x, s.z - z) < s.r) && y < g.groundH(x, z) + 4) { fx.sand(x, y, z); return; } const gy = g.groundH(x, z), w = g.seaHeight(x, z); if (y < gy) { fx.sand(x, gy, z); return; } if (y < w) { fx.splash(x, z, .25); return; } }
  }

  // ----- what the shipwright sells -----
  g.shopTabs.push({ id: 'arms', label: 'arTab', draw(b) {
    b.append(el('p', '', t('arIntro'))); const w = el('div', 'items'); for (const k of ['chain', 'grape', 'round']) { const K = KINDS[k], x = el('div', 'it td'), i = el('i', 'tdi'), d = el('div'); i.append(pic(K.i)); d.append(el('b', '', L2(K.name)), el('small', '', L2(K.text))); if (K.cost) d.append(el('small', 'tdp', t('arHave', A[k]))); x.append(i, d); x.append(K.cost ? btn(`${K.cost}`, save.g >= K.cost && A[k] < 30 ? 'red' : '', () => { if (A[k] >= 30) { g.toast('arFull', true); return; } if (!g.spend(K.cost)) return; A[k] = Math.min(30, A[k] + K.n); sfx.coin(); g.keep(); draw(); g.show('shop'); }) : el('span', '', t('arFree'))); w.append(x); } b.append(w, el('p', 'note', t('arNote')));
  } });

  return {
    texts: {
      arTab: ['Ammunition', 'Munitie'], arIntro: ['Three kinds of shot, each for its own moment. Choose with the button next to the guns or with X.', 'Drie soorten schot, elk voor zijn eigen moment. Kies met de knop naast de kanonnen of met X.'], arHave: ['On board: {0}', 'Aan boord: {0}'], arFree: ['Always on board', 'Altijd aan boord'], arFull: ['There is no more room for these', 'Hier is geen plek meer voor'],
      arNote: ['In real life loading a gun took minutes: sponge, powder, wad, ball, ram and aim. Here it goes quicker.', 'In het echt duurde het laden van een kanon minuten: schoonvegen, kruit, prop, kogel, aanstampen en richten. Hier gaat het sneller.'], arTip: ['Try chain shot against his sails: button next to the guns, or X', 'Probeer kettingkogels tegen zijn zeilen: knop naast de kanonnen, of X'], arTipT: ['Try chain shot against his sails: tap the ball next to the guns', 'Probeer kettingkogels tegen zijn zeilen: tik op de kogel naast de kanonnen'], arPistolT: ['Your pistol: tap it. One shot, then loading takes four seconds', 'Je pistool: tik erop. Eén schot, dan vier seconden laden'], arEmpty: ['Used up. Round shot again.', 'Op. Weer gewone kogels.'],
      arRig: ['Hit! His sails tear', 'Raak! Zijn zeilen scheuren'], arMast: ['The mast goes overboard! Now you can board her', 'De mast gaat overboord! Nu kun je enteren'], arSwept: ['They dive for cover', 'Ze duiken weg'], arTown: ['Do not shoot in the town!', 'Niet schieten in de stad!'], arPistol: ['Your pistol: key 3 or tap it. One shot, then loading takes four seconds', 'Je pistool: toets 3 of tik erop. Eén schot, dan vier seconden laden'], arLoot: ['Captured: {0} chain shot, {1} grape shot', 'Buit: {0} kettingkogels, {1} zakken schroot']
    },
    css: `#ammo{position:absolute;left:calc(max(50%,486px) + 194px);bottom:calc(16px + var(--sb));display:flex;align-items:center;gap:6px;min-height:50px;padding:4px 11px 4px 7px;border-radius:12px;background:#0d3038d9;color:#fff;box-shadow:0 0 0 2px var(--gold);font-weight:800;font-size:17px;pointer-events:auto;touch-action:none}#ammo[hidden]{display:none}#ammo i{width:36px;height:36px;border-radius:9px;background:radial-gradient(circle at 50% 45%,#fff,#d8c9a4 80%);display:block}#ammo svg{width:36px;height:36px}#ammo kbd{font:800 12px var(--txt);opacity:.75}#ammo b:empty{display:none}.touch #ammo kbd{display:none}.touch #ammo{left:auto;right:calc(112px + var(--sr));bottom:calc(34px + var(--sb));min-height:48px}
#prl{position:absolute;left:50%;top:50%;width:46px;height:46px;margin:-23px;border-radius:50%;background:conic-gradient(var(--gold) var(--v,0%),#0006 0);-webkit-mask:radial-gradient(closest-side,#0000 76%,#000 78%);mask:radial-gradient(closest-side,#0000 76%,#000 78%);pointer-events:none}#prl[hidden]{display:none}@media(max-height:560px){.touch #ammo{right:calc(180px + var(--sr));bottom:calc(24px + var(--sb))}}`,
    on(ev, f, how) {
      if (ev === 'loaded') loadGoods(g).then(ok => { if (ok && g.has('arm_pistol') && !made) make(); });
      if (ev === 'foeDown' && how === 'taken') { const a = 2 + (Math.random() * 3 | 0), b = 1 + (Math.random() * 3 | 0); A.chain = Math.min(30, A.chain + a); A.grape = Math.min(30, A.grape + b); g.after(7, () => g.toast('arLoot', false, a, b)); draw(); g.keep(); }
    },
    ammo() { const k = A.kind; if (k === 'round') return null; if (A[k] <= 0) { A.kind = 'round'; g.toast('arEmpty'); draw(); return null; } A[k]--; g.shot = g.shot + 1; draw(); return k === 'chain' ? { kind: 'chain', dmg: 0, up: 7.5 } : { kind: 'grape', dmg: .1, n: 9, spread: .034 }; },
    ball(f, p, s) { if (s?.kind === 'chain') { rigging(f, p); return true; } if (s?.kind === 'grape') { sweep(f, p); return true; } return null; },
    shot(s) { if (s.kind !== 'chain' || s.foe) return null; whirl(s); for (const f of g.foes) { if (f.sinking || f.prize) continue; const [x, z] = f.toLocal(s.p.x, s.p.z), y = s.p.y - f.y; if (Math.abs(x) < 1.7 && Math.abs(z) < f.d.L * .42 && y > 2.2 && y < f.m.top.y * .96) { rigging(f, s.p); return true; } } return null; },
    key: k => { if (k === 'x' && (g.mode === 'helm' || g.mode === 'cannon')) { next(); return true; } return null; },
    update(dt) {
      for (const [s, o] of flying) if (s.life <= 0 || !g.shots.includes(s)) { o.removeFromParent(); pool.push(o); flying.delete(s); }
      const show = (g.mode === 'helm' || g.mode === 'cannon') && !g.guest; if (!sel) draw(); if (sel.hidden === show) sel.hidden = !show; gun.load = Math.max(0, gun.load - dt); if (gun.load > 0 && gun.load - dt <= 0) sfx.ready?.();
      let r = document.getElementById('prl'); if (!r) { r = el('div'); r.id = 'prl'; r.hidden = true; document.getElementById('hud').append(r); } const on = g.item === 'pistol' && gun.load > 0 && !g.inside; if (r.hidden === on) r.hidden = !on; if (on) r.style.setProperty('--v', Math.round((1 - gun.load / 4) * 100) + '%');
      if (!A.tip && g.foes.some(f => f.seen && !f.sinking && Math.hypot(f.x - g.me.x, f.z - g.me.z) < 170) && g.mode === 'helm') { A.tip = 1; g.after(3, () => g.toast(g.touch ? 'arTipT' : 'arTip')); g.keep(); } if (made && !A.tip2 && (g.stand || g.raid)) { A.tip2 = 1; g.after(7, () => { if (g.fight?.phase === 'fight' || g.raid?.phase === 'fight') g.toast(g.touch ? 'arPistolT' : 'arPistol'); }); g.keep(); }
      for (const q of falls) { q.t += dt; const u = Math.min(1, q.t / 2.6), a = u * u * (1.6 - .6 * u) * 1.86, dip = q.t > 2.6 ? Math.sin(q.t * 1.3) * .03 : 0; q.piv.rotation.z = q.side * -(a + dip); q.piv.position.y = q.piv.position.y; if (!q.wet && u > .86) { q.wet = true; const w = q.f.toWorld(q.side * 9, 0, 0); fx.splash(w.x, w.z, 2.2); sfx.splash(20); g.shake(.12); } if (q.t > 60 || q.f.dead) q.out = true; } falls = falls.filter(q => { if (q.out) q.piv.removeFromParent(); return !q.out; });
      for (const q of down) { q.t += dt; q.h.die = Math.min(1, (q.h.die || 0) + dt / .9); q.h.update(dt, 'dead'); if (q.t > 9) q.h.g.visible = false; } down = down.filter(q => q.t < 9.2);
    },
    A, gun, strike, dismast, rigging, sweep, pickKind, get made() { return made; }, make, falls: () => falls
  };
};
