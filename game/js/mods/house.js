// A house on the canal, as Vermeer painted such rooms: light from the left, a map on the wall and a woman with a letter.
// Cornelia has letters for people on the islands. Bring one, take the answer back to her.
import { loadHome, putIn } from './home-models.js';

const W = 7.6, D = 6.6, H = 3.35, DOOR = { a: -49.6, b: 11.4 };
/** Her letters: where to, what she says, what they answer, and what she pays. */
const MAIL = [
  ['terschelling', 130, ['"My brother Jan is a pilot on Terschelling. He never writes. Would you take him this?"', '"Mijn broer Jan is loods op Terschelling. Hij schrijft nooit. Wil je hem dit brengen?"'], ['Jan reads the letter twice. "Tell her I will be home for Saint Martin\'s. And that I hate writing."', 'Jan leest de brief twee keer. "Zeg haar dat ik met Sint-Maarten thuiskom. En dat ik een hekel heb aan schrijven."']],
  ['marken', 80, ['"My old teacher lives on Marken. He asked me for a book about the stars."', '"Mijn oude leermeester woont op Marken. Hij vroeg me om een boek over de sterren."'], ['"With pictures!" He is already turning the pages. "Tell her I shall not sleep tonight."', '"Met platen erin!" Hij bladert al. "Zeg haar dat ik vannacht niet slaap."']],
  ['ameland', 140, ['"My sister on Ameland is waiting for her husband. He should have been back from sea a month ago."', '"Mijn zus op Ameland wacht op haar man. Hij had een maand geleden terug moeten zijn van zee."'], ['She laughs and cries at once. "He is back! Since yesterday. Thin as a lath, but he is back."', 'Ze lacht en huilt tegelijk. "Hij is er! Sinds gisteren. Zo mager als een lat, maar hij is er."']],
  ['urk', 100, ['"I still owe money to the fisherman on Urk who brings our herring."', '"Ik ben de visser op Urk die onze haring brengt nog geld schuldig."'], ['"Fair is fair," he says. "Take this smoked eel for her. She has a growing boy in the house."', '"Eerlijk is eerlijk," zegt hij. "Neem deze gerookte paling voor haar mee. Ze heeft een jongen in de groei."']],
  ['schokland', 100, ['"My cousin on Schokland is getting married. She asks if she may borrow my blue dress."', '"Mijn nicht op Schokland gaat trouwen. Ze vraagt of ze mijn blauwe jurk mag lenen."'], ['"The blue one! I knew it." She holds it up against the light. "Tell her she must come and dance."', '"De blauwe! Ik wist het." Ze houdt hem tegen het licht. "Zeg haar dat ze moet komen dansen."']],
  ['texel', 90, ['"My husband is sailing to the East with the fleet off Texel. Please, bring him this before he leaves."', '"Mijn man vertrekt met de vloot bij Texel naar de Oost. Breng hem dit alsjeblieft, voor hij weg is."'], ['He holds the little packet for a while. "Her mother\'s ring. Tell her I will bring it back myself."', 'Hij houdt het pakje een tijdje vast. "De ring van haar moeder. Zeg haar dat ik hem zelf terugbreng."']]
];

export default g => {
  const { THREE, env, save, el, btn, t, sfx, P, lerp, clamp, jettyPoint, num } = g, S = save.house ||= { n: 0, wait: 0, job: null }, L2 = a => a[g.lang() === 'nl' ? 1 : 0]; let room = null, lady = null, maid = null, letter = null, near = false, busy = false, target = null, tick2 = 0; const [ox, oz] = jettyPoint(DOOR.a, DOOR.b), OUT = { x: ox, z: oz };
  const mail = () => MAIL[(S.job?.i ?? S.n) % MAIL.length], spotOf = id => g.mods.trade?.spots?.find(s => s.id === id) || null, name = id => g.isle(id)?.name || id;

  // ----- her letters -----
  g.panels.house = (b, page) => {
    const m = mail(), J = S.job, acts = (...l) => { const a = el('div', 'acts'); a.append(...l); b.append(a); }, bye = (c = '') => btn(t('close'), c, () => g.hide());
    if (page === 'answer') { b.append(el('p', '', L2(m[3])), el('p', 'note', t('hoBack'))); acts(bye('red')); return; }
    if (J?.on === 2) { const pay = m[1]; b.append(el('p', '', t('hoThanks')), el('p', 'inq', L2(m[3])), el('p', 'pay', `${t('vReward')}: ${num(pay)} ${t('guilders')}`)); acts(btn(t('hoTake'), 'red', () => { S.job = null; S.n++; S.wait = 240; g.hide(); g.pay(pay, 40); g.keep(); })); return; }
    if (J) { b.append(el('p', 'inq', L2(m[2])), el('p', '', t('hoGo', name(m[0])))); acts(bye('red'), btn(t('vDrop'), '', () => { S.job = null; g.keep(); g.show('house'); })); return; }
    if (S.wait > 0) { b.append(el('p', 'inq', t('hoLater'))); } else { b.append(el('p', 'inq', L2(m[2])), el('p', 'pay', `${name(m[0])}. ${t('vReward')}: ${num(m[1])} ${t('guilders')}`)); acts(btn(t('hoYes'), 'red', () => { S.job = { i: S.n % MAIL.length, on: 1 }; g.keep(); g.hide(); g.toast('hoGot', false, name(m[0])); sfx.click(); }), bye()); }
    b.append(el('p', 'note', t('hoTrue')));
  };

  // ----- the room -----
  /** The map on the wall shows the sea of this game, drawn like an old chart. */
  function chart() {
    const c = document.createElement('canvas'), w = c.width = 1024, h = c.height = 730, x = c.getContext('2d'); x.fillStyle = '#e6d3a3'; x.fillRect(0, 0, w, h); for (let i = 0; i < 500; i++) { x.fillStyle = `rgba(110,74,30,${Math.random() * .05})`; const r = 4 + Math.random() * 40; x.beginPath(); x.ellipse(Math.random() * w, Math.random() * h, r, r * .7, 0, 0, 7); x.fill(); }
    const I = g.ISLANDS.filter(i => !i.far), f = (X, Z) => [w * .5 + (X - 60) * .47, h * .53 + (Z - 110) * .47]; for (const i of I) { const p = []; for (let a = 0; a < 90; a++) { const q = a / 90 * 6.283; let r = 1, X, Z; for (let n = 0; n < 4; n++) { const u = Math.cos(q) * i.rx * r, v = Math.sin(q) * i.rz * r; X = i.x + u * i.c - v * i.s; Z = i.z + u * i.s + v * i.c; r /= Math.max(.05, g.edge(i, X, Z)); } p.push(f(X, Z)); } x.beginPath(); p.forEach(q => x.lineTo(...q)); x.closePath(); x.fillStyle = i.main ? '#b9b27a' : '#cdb06e'; x.fill(); x.lineWidth = 9; x.strokeStyle = 'rgba(66,120,130,.35)'; x.stroke(); x.lineWidth = 2.4; x.strokeStyle = '#3a2510'; x.stroke(); x.fillStyle = '#3a2510'; x.font = '700 25px Georgia,serif'; x.textAlign = 'center'; if (!i.main) x.fillText(i.name, ...f(i.x, i.z + i.rz + 62)); }
    x.strokeStyle = 'rgba(90,50,20,.25)'; x.lineWidth = 1; for (let i = 0; i < 32; i++) { const a = i / 32 * 6.283; x.beginPath(); x.moveTo(w * .80, h * .76); x.lineTo(w * .80 + Math.cos(a) * 1400, h * .76 + Math.sin(a) * 1400); x.stroke(); } x.fillStyle = '#7a2a18'; x.font = '700 38px Georgia,serif'; x.textAlign = 'center'; x.fillText('ZVYDER ZEE ende de WADDEN', w / 2, 58); x.strokeStyle = '#5a3a16'; x.lineWidth = 10; x.strokeRect(12, 12, w - 24, h - 24); x.lineWidth = 2; x.strokeRect(26, 26, w - 52, h - 52);
    const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace; T.flipY = false; T.anisotropy = 8; return new THREE.MeshStandardMaterial({ map: T, roughness: .92, vertexColors: true });
  }
  function build() {
    const r = room = new g.Room(g, { id: 'house', w: W, d: D, h: H, door: 2.35, floor: 'marble', wall: 'plaster', panel: 'timber', dado: 0, beams: 1.25, bright: 1.05, sun: [-.80, .50, -.10], lamp: [-.2, 2.7, -.3], windows: [{ side: 'W', at: -1.75, y: 1.0, w: 1.35, h: 1.85 }, { side: 'W', at: .35, y: 1.0, w: 1.35, h: 1.85 }] }), put = (...a) => putIn(g, r.group, ...a), hw = W / 2, hd = D / 2;
    put('box_bed', 2.30, 0, -hd + .62); r.block(2.30, -hd + .62, 2.2, 1.2); put('kast', hw - .40, 0, .72, -Math.PI / 2); r.block(hw - .40, .72, .8, 1.7); put('virginal', hw - .46, 0, -1.10, -Math.PI / 2); r.block(hw - .46, -1.10, .7, 1.4); put('mirror', hw - .02, 1.62, -1.10, -Math.PI / 2);
    put('table_carpet', -2.05, 0, -1.55, .04); r.block(-2.05, -1.55, 1.6, 1.15); put('chair_spanish', -.62, 0, -1.35, -Math.PI / 2 - .25); r.block(-.62, -1.35, .4, .4); put('chair_spanish', -hw + .34, 0, 1.75, Math.PI / 2 + .1); r.block(-hw + .34, 1.75, .4, .4); const map = g.has('map_wall') && g.model('map_wall', { wallmap: chart() }); if (map) { map.position.set(-1.55, 1.42, -hd + .02); r.group.add(map); }
    put('curtain_green', -hw + .10, .72, -.70, Math.PI / 2); put('cradle', .35, 0, -2.45, -.35); r.block(.35, -2.45, .7, .5); put('foot_warmer', -hw + .75, 0, 1.45, .8); put('broom', hw - .12, .02, 2.35, -1.2); put('basket_bread', .72, 0, 2.85, .3, .8);
    for (const [n, x0, z0, dx, dz, ry] of [[7, -hw + .52, -hd + .005, 1.04, 0, 0], [6, -hw + .005, -hd + .52, 0, 1.04, Math.PI / 2], [6, hw - .005, -hd + .52, 0, 1.04, -Math.PI / 2]]) for (let i = 0; i < n; i++) put('skirt_tiles', x0 + dx * i, 0, z0 + dz * i, ry);
    lady = new g.Human('woman2', { seed: .52, look: 2, scale: 1.0 }); lady.g.position.set(-1.55, 0, -.42); lady.g.rotation.y = lady.ry = -Math.PI / 2 - .10; r.group.add(lady.g); if (g.has('letter')) { letter = g.model('letter'); letter.scale.setScalar(1.35); lady.g.add(letter); } if (g.quality) { maid = new g.Human('woman1', { seed: .34, look: 1, scale: .98 }); maid.g.position.set(1.7, 0, -.95); maid.g.rotation.y = 1.2; r.group.add(maid.g); }
    r.spot(-1.0, .35, 1.25, 'hoTalk', () => g.show('house')); r.spot(-1.55, -.42, 1.3, 'hoTalk', () => g.show('house')); r.spot(hw - 1.15, -1.10, .8, 'hoPlay', tune); r.spot(-1.0, -2.2, .9, 'hoMap', () => g.show('map')); r.yaw = Math.PI + .55; r.goal = at => at(S.job?.on === 2 ? 'hoG3' : 'hoG0', null); r.entered = () => { if (!S.been) { S.been = 1; g.keep(); } if (!S.job && S.wait <= 0) g.after(1.4, () => g.snd.say('letter', { gap: 30 })); }; r.tick = tick; r.done();
  }
  /** A few notes on the virginal: the beginning of a tune by Sweelinck's time, a different phrase every time. */
  let phrase = 0; function tune() { const B = g.snd.bus(); if (!B) return; const { A, out } = B, n0 = A.currentTime + .05, N = [[0, 2, 4, 5, 7, 5, 4, 2, 0], [7, 5, 4, 7, 9, 7, 5, 4, 2], [0, 4, 7, 12, 11, 7, 9, 5, 7], [12, 11, 9, 7, 5, 4, 2, 4, 0]][phrase++ % 4]; N.forEach((s, i) => { for (const [q, v] of [[0, .12], [i % 4 === 0 ? -12 : 99, .09]]) { if (q > 50) continue; const f = 261.6 * 2 ** ((s + q) / 12), at = n0 + i * .27, e = A.createGain(), o = A.createOscillator(), o2 = A.createOscillator(), h = A.createBiquadFilter(); o.type = 'sawtooth'; o2.type = 'square'; o.frequency.value = f; o2.frequency.value = f * 2.001; h.type = 'highpass'; h.frequency.value = 420; e.gain.setValueAtTime(0, at); e.gain.linearRampToValueAtTime(v, at + .004); e.gain.exponentialRampToValueAtTime(.0004, at + 1.1); o.connect(h); o2.connect(h); h.connect(e); e.connect(out); o.start(at); o2.start(at); o.stop(at + 1.2); o2.stop(at + 1.2); } }); }
  function tick(dt) {
    const T = env.t, you = { x: P.x - room.ox, y: P.y - room.oy + 1.5, z: P.z - room.oz }, d = Math.hypot(you.x - lady.g.position.x, you.z - lady.g.position.z), by = d < 1.9; lady.k = lerp(lady.k || 0, by ? 1 : 0, Math.min(1, dt * 3)); const k = lady.k;
    lady.face(by ? Math.atan2(you.x - lady.g.position.x, you.z - lady.g.position.z) : lady.ry, dt, 1.4); lady.update(dt, 'idle', by ? you : null, (p, h) => { const y = h.H; h.ik(p, 'L', .085, lerp(y * .705, y * .60, k), lerp(.27, .24, k), 1, -.7, -.2); h.ik(p, 'R', -.085, lerp(y * .705, y * .60, k), lerp(.27, .24, k), -1, -.7, -.2); if (!by) p.head = [.34 + Math.sin(T * .3) * .03, Math.sin(T * .5) * .06, 0]; }); if (letter) { letter.position.set(0, lerp(lady.H * .725, lady.H * .615, k) + .01, lerp(.315, .28, k)); letter.rotation.set(lerp(.85, .35, k), 0, 0); }
    if (maid) { const e = Math.hypot(you.x - maid.g.position.x, you.z - maid.g.position.z); maid.t0 = (maid.t0 || 0) + dt; const [a, b] = [[1.7, -.95], [.25, .95], [.95, -1.15]][Math.floor(maid.t0 / 11) % 3]; if (e < 1.0) maid.update(dt, 'greet', you); else if (maid.go(a, b, dt, .8)) maid.update(dt, 'scrub'); else maid.update(dt, 'walk'); }
  }
  async function enter() { if (busy) return; busy = true; const ok = await loadHome(g); busy = false; if (!ok) { g.toast('muLater', true); return; } if (!room) build(); g.goIn(room); }

  return {
    texts: {
      house: ['Cornelia\'s house', 'Het huis van Cornelia'], hoEnter: ['Knock and go in', 'Klop aan en ga naar binnen'], hoTalk: ['Talk to Cornelia', 'Praat met Cornelia'], hoPlay: ['Play the virginal', 'Speel op het virginaal'], hoMap: ['Look at the map', 'Bekijk de kaart'], hoG0: ['Cornelia is reading by the window', 'Cornelia leest bij het raam'], hoG3: ['Give Cornelia the answer', 'Geef Cornelia het antwoord'],
      hoYes: ['I will bring it', 'Ik breng het'], hoGot: ['The letter is safe in your coat. On to {0}', 'De brief zit veilig in je jas. Op naar {0}'], hoGo: ['Bring it to {0} and come back with the answer.', 'Breng het naar {0} en kom terug met het antwoord.'], hoLater: ['"Thank you, I have nothing to send at the moment. Do come by again later!"', '"Dank je, ik heb nu even niets te versturen. Kom later nog eens langs!"'], hoThanks: ['Cornelia puts down her letter. "And? What did they say?"', 'Cornelia legt haar brief neer. "En? Wat zeiden ze?"'], hoTake: ['Tell her', 'Vertel het haar'], hoBack: ['Take the answer back to Cornelia, on the canal in Amsterdam.', 'Breng het antwoord terug naar Cornelia, aan de gracht in Amsterdam.'], hoGive: ['Hand over the letter', 'Geef de brief af'],
      hoG1: ['Bring Cornelia\'s letter to {0}', 'Breng de brief van Cornelia naar {0}'], hoG1b: ['Hand over Cornelia\'s letter', 'Geef de brief van Cornelia af'], hoG2: ['Take the answer to Cornelia, on the canal behind the harbour', 'Breng het antwoord naar Cornelia, aan de gracht achter de haven'], hoHome: ['Take the answer back to Amsterdam', 'Breng het antwoord naar Amsterdam'], hoHint: ['The door by the canal is ajar. Somebody is looking for a messenger', 'De deur aan de gracht staat op een kier. Iemand zoekt een bode'],
      hoTrue: ['Johannes Vermeer painted a woman reading a letter in a room like this, around 1663. The painting hangs in the Rijksmuseum. Cornelia and her letters are made up.', 'Johannes Vermeer schilderde rond 1663 een vrouw die in zo\'n kamer een brief leest. Het schilderij hangt in het Rijksmuseum. Cornelia en haar brieven zijn verzonnen.']
    },
    css: '#panel .inq{font-style:italic;font-size:1.08em;border-left:4px solid var(--gold);padding:2px 0 2px 14px;margin:4px 0 14px}',
    update(dt) {
      if (g.inside) return; if (S.wait > 0) S.wait = Math.max(0, S.wait - dt); const land = g.mode === 'land', d = land ? Math.hypot(P.x - OUT.x, P.z - OUT.z) : 99; near = d < 2.2; if (d < 12 && !S.hint && !S.been) { S.hint = 1; g.toast('hoHint'); g.keep(); }
      if ((tick2 -= dt) < 0) { tick2 = .3; target = S.job?.on === 1 ? spotOf(mail()[0]) : null; }
    },
    act(mode) {
      if (mode !== 'land' || g.carry) return null; if (near) return { k: 'hoEnter', f: enter };
      if (target && Math.hypot(P.x - target.x, P.z - target.z) < 2.9) return { k: 'hoGive', f: () => { S.job.on = 2; target = null; g.keep(); sfx.click(); g.show('house', 'answer'); } }; return null;
    },
    goal(at, sail) {
      const J = S.job; if (!J || g.voyage || g.carry) return null; const n = g.nearestIsle(g.me.x, g.me.z);
      if (J.on === 1) { const s = spotOf(mail()[0]), i = g.isle(mail()[0]); if (!s) return null; if (g.mode === 'land') return g.edge(i, P.x, P.z) < 2.2 ? at('hoG1b', s) : null; return n.i === i && n.d < 115 ? at('oLand', s, i.name) : sail(s, 'hoG1', i.name); }
      if (g.mode === 'land' && g.edge(g.isle('amsterdam'), P.x, P.z) < 1.9) return at('hoG2', OUT); if (g.mode === 'land') return null; return n.i.id === 'amsterdam' && n.d < 60 ? at('hoG2', OUT) : sail(OUT, 'hoHome');
    },
    marks: () => S.job?.on === 2 ? [{ x: OUT.x, z: OUT.z, c: '#ffd98a' }] : target ? [{ x: target.x, z: target.z, c: '#ffd98a' }] : [],
    chart(c, f, k) { const s = S.job?.on === 1 && spotOf(mail()[0]); if (!s) return; const [x, y] = f(s.x, s.z); c.fillStyle = '#e0a03c'; c.strokeStyle = '#1a1714'; c.lineWidth = 2; c.beginPath(); c.rect(x - 7 * k, y - 5 * k, 14 * k, 10 * k); c.fill(); c.stroke(); },
    rumour: () => S.been ? null : { en: 'Cornelia on the canal is always looking for somebody to bring her letters.', nl: 'Cornelia aan de gracht zoekt altijd iemand die haar brieven wegbrengt.' },
    S, MAIL, OUT, enter, get room() { return room; }, get lady() { return lady; }
  };
};
