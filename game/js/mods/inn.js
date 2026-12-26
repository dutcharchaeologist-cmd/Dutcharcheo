// The inn 't Vergulde Anker on the quay: a fire, guests who know things, a bowl of soup and a game of shuffleboard.
import { loadHome, putIn } from './home-models.js';
import { makeShuffle, TEXTS, CSS } from './shuffle.js';

const W = 10, D = 8, H = 3.1, DOOR = { a: -23.9, b: 10 };
/** What the guests tell. All of it is true in the game. */
const PIC = p => `<svg viewBox="0 0 120 120" fill="none" stroke="#1A1714" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`, ICON = {
  soup: PIC('<path d="M18 58h84q-4 40-42 40T18 58z" fill="#b5532f"/><ellipse cx="60" cy="58" rx="42" ry="10" fill="#e3b45c"/><path d="M44 40q-6-8 0-16M60 38q-6-8 0-16M76 40q-6-8 0-16" stroke="#8d7a5c"/>'),
  ear: PIC('<path d="M26 40h48q10 0 10 10v20q0 10-10 10H54L38 96V80H26q-10 0-10-10V50q0-10 10-10z" fill="#fbf3dc"/><path d="M34 54h32M34 66h22"/><path d="M92 40q10 20 0 40M102 32q15 28 0 56" stroke="#8d7a5c"/>'),
  disc: PIC('<ellipse cx="60" cy="70" rx="40" ry="17" fill="#8a5a1c"/><ellipse cx="60" cy="58" rx="40" ry="17" fill="#e0ae45"/><ellipse cx="60" cy="58" rx="22" ry="9" fill="#c98f30"/>')
};
const TALK = [
  ['Chain shot brings down a mast. The shipwright sells it. After that you can board her at your ease.', 'Kettingkogels halen een mast neer. De scheepsbouwer verkoopt ze. Daarna kun je rustig enteren.'],
  ['Somebody after you? In a storm they lose sight of you much sooner.', 'Zit er iemand achter je aan? In een storm raken ze je veel sneller kwijt.'],
  ['Brush a find free without scratching it, and the museum pays more.', 'Kwast een vondst vrij zonder krassen, dan betaalt het museum meer.'],
  ['The more there is to see in the museum, the more visitors come. And they leave money behind.', 'Hoe meer er in het museum te zien is, hoe meer bezoekers er komen. En die laten geld achter.'],
  ['A bag of grape shot over the deck, and there are fewer men waiting for you when you board.', 'Een zak schroot over het dek, en er staan minder mannen op je te wachten als je entert.'],
  ['Under the harbour wall? Mud. But on a quiet beach, there is more in the ground than you think.', 'Onder de kademuur? Modder. Maar op een stil strand zit er meer in de grond dan je denkt.'],
  ['My cousin sold his silver fork to the shipwright. Now he has better sails than the admiral.', 'Mijn neef verkocht zijn zilveren vork voor beter zeildoek. Nu loopt zijn schip harder dan dat van de admiraal.']
];

export default g => {
  const { THREE, env, save, el, btn, t, sfx, P, lerp, clamp, jettyPoint } = g, D0 = save.inn ||= { won: 0, heard: 0 }, L2 = a => a[g.lang() === 'nl' ? 1 : 0]; let room = null, folk = [], fires = [], keeper = null, near = false, sign = null, order = [], mug = null, ate = 0, building = null, game = null;
  const [dx, dz] = jettyPoint(DOOR.a + .9, DOOR.b), OUT = { x: dx, z: dz };

  // ----- what is on their lips today -----
  function rumour() {
    const M = g.mods, live = [M.trade, M.dutchman, M.nova, M.dive, M.house].filter(m => m?.rumour).map(m => { const r = m.rumour(); return r && [r.en, r.nl]; }).filter(Boolean); D0.heard++; if (D0.heard % 2 && live.length) return live[(D0.heard >> 1) % live.length]; if (!order.length) order = TALK.map((_, i) => i).sort(() => Math.random() - .5); return TALK[order.pop()];
  }
  g.panels.inn = (b, say) => {
    b.append(el('p', 'inq', say ? `"${say}"` : t('inHello'))); const w = el('div', 'items'), row = (i, k, note, label, f, c = '') => { const x = el('div', 'it td'), n = el('i', 'tdi'), d = el('div'); n.append(g.pic(ICON[i])); d.append(el('b', '', t(k)), el('small', '', t(note))); x.append(n, d, btn(label, c, f)); w.append(x); };
    row('soup', 'inSoup', 'inSoupN', '3', () => { if (!g.spend(3)) return; ate = 6; P.hp = 100; sfx.coin(); g.after(.6, () => sfx.click()); g.keep(); g.show('inn', t('inEaten')); }, save.g >= 3 ? 'red' : ''); row('ear', 'inHear', 'inHearN', t('inHearB'), () => g.show('inn', L2(rumour())), 'blue'); row('disc', 'inPlay', 'inPlayN', t('inPlayB'), () => { g.hide(); play(); }, 'blue'); b.append(w, el('p', 'note', t('inFiction')));
  };
  function play() { game ||= makeShuffle(g, room, D0); game.start(); }

  // ----- the room -----
  /** Small flames: pictures that always face you. s = size, n = how many. */
  function burn(parent, x, y, z, s, n, wide) { const T = fireTex(); for (let i = 0; i < n; i++) { const q = new THREE.Sprite(T); q.center.set(.5, .06); q.position.set(x + (n > 1 ? (i / (n - 1) - .5) * wide : 0), y, z + Math.sin(i * 5) * .05); q.userData = { s: s * (.7 + .3 * Math.sin(i * 2.4 + 1)), p: i * 2.1 }; q.renderOrder = 4; parent.add(q); fires.push(q); } }
  let FT = null; function fireTex() { if (FT) return FT; const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d'); x.globalCompositeOperation = 'lighter'; const blob = (a, b, r, sx, col) => { x.save(); x.translate(a, b); x.scale(sx, 1); const o = x.createRadialGradient(0, 0, 0, 0, 0, r); o.addColorStop(0, col); o.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = o; x.fillRect(-200, -200, 400, 400); x.restore(); }; blob(32, 92, 34, .62, 'rgba(255,120,30,.85)'); blob(32, 74, 52, .30, 'rgba(255,110,20,.75)'); blob(26, 60, 42, .14, 'rgba(255,90,10,.6)'); blob(39, 66, 40, .13, 'rgba(255,90,10,.6)'); blob(32, 98, 20, .6, 'rgba(255,225,140,.95)'); blob(32, 104, 12, .7, 'rgba(255,255,230,.9)'); FT = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false }); FT.color.setRGB(2.2, 1.7, 1.3); return FT; }
  function sit(kind, o, x, z, ry, job) { const h = new g.Human(kind, o); h.g.position.set(x, 0, z); h.g.rotation.y = h.ry = ry; h.job = job; room.group.add(h.g); folk.push(h); if (/drink|listen/.test(job)) { const m = g.has('mug') && g.model('mug'); if (m) { m.scale.setScalar(.9); g.inHand(h, m, 'R', .07); h.mug = m; } } return h; }
  function build() {
    const many = g.quality, r = room = new g.Room(g, { id: 'inn', w: W, d: D, h: H, door: .7, floor: 'clay', wall: 'plaster', panel: 'timber', dado: .95, beams: 1.4, bright: .8, sun: [-.35, .62, .75], lamp: [-2.9, 2.0, -.7], warm: '#ffb066', windows: [{ side: 'S', at: -2.9, y: 1.1, w: 1.25, h: 1.45 }, { side: 'S', at: -1.1, y: 1.1, w: 1.25, h: 1.45 }, { side: 'S', at: 2.9, y: 1.1, w: 1.15, h: 1.45 }] });
    const put = (n, x, y, z, ry, s) => putIn(g, r.group, n, x, y, z, ry, s), lit = (x, y, z) => { put('candle', x, y, z); put('flame', x, y + .283, z, 0, 1.1); };
    // fireplace on the left, the counter at the back, the long board game on the right
    put('hearth', -W / 2 + .37, 0, -.7, Math.PI / 2); r.block(-W / 2 + .37, -.7, .8, 2.3); put('logs', -W / 2 + .30, .16, -.7, Math.PI / 2, 1.05); burn(r.group, -W / 2 + .33, .26, -.7, .62, many ? 5 : 3, 0); for (let i = 0; i < fires.length; i++) fires[i].position.set(-W / 2 + .33 + Math.sin(i * 5) * .05, .27, -.7 + (i / (fires.length - 1) - .5) * .56);
    put('inn_bar', 1.5, 0, -2.45); r.block(1.5, -2.45, 2.6, .62); put('inn_shelf', .8, 1.35, -D / 2 + .02); put('inn_shelf', 2.45, 1.35, -D / 2 + .02); put('inn_barrels', 4.3, 0, -3.4, -Math.PI / 2 + 1.57); r.block(4.3, -3.4, 1.25, .9);
    put('shuffle', 3.75, 0, .55, Math.PI / 2); r.block(3.75, .55, .7, 4.2);
    for (const [x, z, ry] of [[-2.0, -2.5, 0], [-2.1, 1.9, 0]]) { put('inn_table', x, 0, z, ry); r.block(x, z, 1.8, .8); for (const s of [-1, 1]) { put('inn_bench', x, 0, z + s * .66, ry); r.block(x, z + s * .66, 1.6, .28); } } put('inn_stool', -3.35, 0, 1.75, .3); put('inn_stool', .45, 0, -1.7, .6); put('inn_stool', 2.5, 0, -1.65, 1.6);
    lit(-1.7, .76, -2.5); lit(-2.4, .76, 1.9); lit(2.55, 1.05, -2.4); put('jug_small', -2.3, .76, -2.35, 1); put('bread', -1.35, .76, 1.8, .4); put('mug', -2.6, .76, 2.05, 2); put('bowl_soup', -1.75, .76, 1.75, 1); put('mug', -1.45, .76, -2.35, .5); put('chandelier', -1.7, H - .1, -.35); for (let i = 0; i < 6; i++) put('flame', -1.7 + .41 * Math.cos(i * Math.PI / 3), H - .8, -.35 - .41 * Math.sin(i * Math.PI / 3)); put('foot_warmer', -3.2, 0, .55, .4); put('basket_bread', 4.35, .0, 3.35, 0, .9); put('broom', W / 2 - .12, .02, -2.2, 1.2);
    // the people
    keeper = sit('wright', { coat: '#7a4a2c', seed: .31, scale: 1.0, look: 1 }, 1.35, -3.15, 0, 'keep'); sit('sailor1', { coat: '#2f5a86', seed: .12, look: 1 }, -2.45, -3.12, 0, 'drink'); sit('sailor2', { coat: '#87301f', seed: .55, look: 2 }, -1.6, -1.86, Math.PI, 'listen'); if (many) { sit('woman1', { seed: .8, look: 2 }, -1.45, -3.14, 0, 'laugh'); sit('guide', { coat: '#4a5a3a', seed: .27, look: 1 }, -2.55, 2.58, Math.PI, 'drink'); }
    const f = sit('sailor2', { coat: '#5c4a66', seed: .91, look: 1 }, -3.6, .62, Math.PI * .62, 'fiddle'); if (g.has('fiddle')) { f.vi = new THREE.Group(); const v = g.model('fiddle'), b = g.model('bow'); f.vi.add(v); f.vi.position.set(.115, f.H * .815, .115); f.vi.rotation.order = 'YXZ'; f.vi.rotation.set(1.42, .55, 0); v.rotation.y = .35; f.g.add(f.vi); f.bow = b; f.g.add(b); }
    r.spot(1.5, -1.75, 1.05, 'inTalk', () => g.show('inn')); r.spot(-2.0, -1.45, .9, 'inHear', () => hear(folk[2])); r.spot(-2.1, 1.0, .9, 'inHear', () => hear(folk[4] || folk[1])); r.spot(3.75, 3.1, 1.0, 'inPlay', play); r.spot(2.95, 1.2, .8, 'inPlay', play);
    r.music = 'tavern-dance'; r.goal = at => at(game?.on ? 'shGoal' : 'inGoal', null); r.entered = () => { if (!D0.been) { D0.been = 1; g.keep(); } g.after(1.1, () => g.snd.say('inn', { gap: 20 })); }; r.yaw = Math.PI; r.tick = tick; r.done();
  }
  const hear = h => { h.lean = 4; g.show('inn', L2(rumour())); };

  // ----- how they sit, drink and play -----
  const SEAT = h => p => { p.y = -h.H * .245; };
  function tick(dt) {
    const T = env.t, ox = room.ox, oz = room.oz, you = { x: P.x - ox, y: P.y - room.oy + 1.5, z: P.z - oz }; g.lamp.intensity *= 1 + .07 * Math.sin(T * 11) * Math.sin(T * 4.3) + .05 * Math.sin(T * 23); g.snd.bed('tavern', .30); g.snd.bed('fire', .22 * clamp(1.4 - Math.hypot(you.x + 4.4, you.z + .7) / 5, .25, 1));
    for (const q of fires) { const u = q.userData, f = .78 + .22 * Math.sin(T * 9 + u.p) * Math.sin(T * 5.3 + u.p * 1.7) + .08 * Math.sin(T * 21 + u.p); q.scale.set(u.s * .62 * (1.25 - f * .3), u.s * f * 1.35, 1); }
    ate = Math.max(0, ate - dt); for (const h of folk) {
      const d = Math.hypot(you.x - h.g.position.x, you.z - h.g.position.z), look = d < 2.6 ? you : null; h.lean = Math.max(0, (h.lean || 0) - dt); if (h.job === 'keep') { const by = d < 2.6; h.face(by ? Math.atan2(you.x - h.g.position.x, you.z - h.g.position.z) : Math.sin(T * .2) * .8, dt, 2); h.update(dt, by ? 'talk' : 'idle', look || null, (p, q) => { if (!by) { q.ik(p, 'L', .20, q.H * .63, .30, 1, -.2, -.4); q.ik(p, 'R', -.16 + Math.sin(T * 2.2) * .12, q.H * .64, .33 + Math.cos(T * 2.2) * .04, -1, -.2, -.4); p.spine = [.10, 0, 0]; } }); continue; }
      if (h.job === 'fiddle') { h.update(dt, 'sit', null, (p, q) => { const s = Math.sin(T * 5.6 + Math.sin(T * 1.4) * 1.1), y = q.H; p.y = -.02; p.thighL = p.thighR = p.shinL = p.shinR = null; p.footL = p.footR = null; p.hips = [0, Math.sin(T * 1.4) * .06, Math.sin(T * 2.8) * .03]; p.spine = [.04, 0, Math.sin(T * 1.4) * .04]; p.chest = [.02, -.10, 0]; p.head = [.22, .42, .16]; q.ik(p, 'L', .345, y * .80, .455, .7, -1, .1); q.ik(p, 'R', -.13 - s * .10, y * .765 - s * .012, .40 - s * .05, -1, -.55, -.1); }); if (h.bow) { const s = Math.sin(T * 5.6 + Math.sin(T * 1.4) * 1.1), y = h.H; h.bow.position.set(-.13 - s * .10, y * .765 - s * .012 + .035, .42 - s * .05); h.bow.lookAt(0, 0, 0); h.bow.rotation.set(0, 0, -1.36); h.bow.rotation.y = .42; } continue; }
      const c = (T * .11 + h.s * 3) % 1, up = h.job === 'drink' || h.job === 'listen' ? Math.max(0, Math.sin((c - .55) / .22 * Math.PI)) * (c > .55 && c < .77 ? 1 : 0) : 0; h.sip = lerp(h.sip || 0, up, Math.min(1, dt * 5));
      h.update(dt, 'sit', look || (h.lean ? you : null), (p, q) => { const y = q.H, u = h.sip, talk = Math.max(0, Math.sin(T * .7 + q.s * 9)); if (h.mug) q.ik(p, 'R', lerp(-.20, -.055, u), lerp(y * .50, y * .815, u), lerp(.44, .20, u), -1, -.5, -.2); else { q.ik(p, 'R', -.18, y * .50 + talk * .14, .40, -1, -.4, -.2); } q.ik(p, 'L', .20, y * .485 + (h.job === 'laugh' ? talk * .10 : 0), .40, 1, -.5, -.2); p.head = [-.05 - u * .35 + (h.job === 'laugh' ? talk * -.10 : 0), Math.sin(T * .43 + q.s * 7) * .45 * (1 - u), 0]; });
    }
    game?.tick(dt);
  }

  // ----- outside: the sign, light behind the windows, and the noise that comes through the door -----
  function outside() { if (sign || !g.has('good_sign')) return; sign = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(.07, .8, .62), g.mat('dark')), a = board(), y = g.groundH(OUT.x, OUT.z); void m; const S = g.has('sign_round') ? g.model('sign_round') : null; if (S) { S.traverse(q => { if (q.isMesh && q.userData.mat === 'signpaint') q.material = a; }); sign.add(S); } const [sx, sz] = jettyPoint(DOOR.a, DOOR.b + 1.55), F = Math.atan2(g.JETTY.dx, g.JETTY.dz); sign.position.set(sx, y + 3.25, sz); sign.rotation.y = F; g.scene.add(sign); }
  /** The painted sign: a golden anchor on red. */
  function board() { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#6e1a16'; x.fillRect(0, 0, 256, 256); x.strokeStyle = '#e0ae45'; x.lineWidth = 9; x.beginPath(); x.arc(128, 128, 112, 0, 7); x.stroke(); x.lineWidth = 17; x.lineCap = 'round'; x.beginPath(); x.moveTo(128, 82); x.lineTo(128, 196); x.moveTo(92, 104); x.lineTo(164, 104); x.moveTo(70, 150); x.quadraticCurveTo(82, 200, 128, 198); x.quadraticCurveTo(174, 200, 186, 150); x.stroke(); x.beginPath(); x.arc(128, 64, 15, 0, 7); x.stroke(); x.fillStyle = '#e0ae45'; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(128 + s * 74, 144); x.lineTo(128 + s * 42, 156); x.lineTo(128 + s * 66, 176); x.fill(); } const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace; T.anisotropy = 4; T.flipY = false; return new THREE.MeshStandardMaterial({ map: T, roughness: .55 }); }
  async function enter() { if (building) return; building = true; const ok = await loadHome(g); building = null; if (!ok) { g.toast('muLater', true); return; } if (!room) build(); g.goIn(room); }

  return {
    texts: {
      ...TEXTS, inn: ['The Gilded Anchor', '\'t Vergulde Anker'], inFiction: ['This inn and its guests are made up.', 'Deze herberg en de gasten zijn verzonnen.'], inEnter: ['Go into the inn', 'Ga de herberg in'], inTalk: ['Talk to the innkeeper', 'Praat met de waard'], inHear: ['Listen to the guests', 'Luister naar de gasten'], inPlay: ['Play shuffleboard', 'Speel schuiftafel'], inGoal: ['Have some soup, listen to the guests or play a game', 'Eet een kom soep, luister naar de gasten of speel een spel'],
      inHello: ['"Welcome! Sit down, sit down. The soup is hot."', '"Welkom! Ga zitten, ga zitten. De soep is heet."'], inSoup: ['Soup with bread', 'Soep met brood'], inSoupN: ['You are full of strength again', 'Je bent weer helemaal op krachten'], inEaten: ['That does you good. Another bowl?', 'Dat doet je goed. Nog een kom?'], inHearN: ['Somebody always knows something', 'Er is altijd wel iemand die iets weet'], inHearB: ['Listen', 'Luister'], inPlayN: ['Against one of the sailors, for honour and a few guilders', 'Tegen een van de matrozen, om de eer en een paar gulden'], inPlayB: ['Play', 'Speel'],
      inHint: ['Fancy some soup? The inn is the red house on the quay, with the anchor', 'Trek in soep? De herberg is het rode huis aan de kade, met het anker']
    },
    css: '#panel .inq{font-style:italic;font-size:1.08em;border-left:4px solid var(--gold);padding:2px 0 2px 14px;margin:4px 0 14px}' + CSS,
    on(ev, id) { if (ev === 'inside' && id !== 'inn') g.snd.bed('tavern', 0); if (ev === 'loaded') { loadHome(g); g.after(1, outside); } if (ev === 'outside') { g.snd.bed('tavern', 0); g.snd.bed('fire', 0); game?.stop(); } if (ev === 'ashore') g.after(2, outside); },
    update(dt) { if (g.inside) return; const d = g.mode === 'land' ? Math.hypot(P.x - OUT.x, P.z - OUT.z) : 99; near = d < 2.1; if (d < 30) { g.snd.bed('tavern', .11 * clamp(1.15 - d / 22, 0, 1)); outside(); } else if (mug !== 0) { mug = 0; g.snd.bed('tavern', 0); } if (d < 30) mug = 1; if (sign) sign.visible = Math.hypot(g.cam.position.x - OUT.x, g.cam.position.z - OUT.z) < 220; if (P.hp < 55 && d < 60 && !D0.hint && !g.raid) { D0.hint = 1; g.toast('inHint'); g.keep(); } },
    act(mode) { return mode === 'land' && near && !g.carry ? { k: 'inEnter', f: enter } : null; },
    always: dt => game?.always(dt), cam: (dt, c) => game?.cam(dt, c), key: k => game?.key(k) || null,
    // for tests
    enter, get room() { return room; }, get game() { return game; }, play, rumour, OUT, get folk() { return folk; }
  };
};
