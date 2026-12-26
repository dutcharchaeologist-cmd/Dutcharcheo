// Shuffleboard on the long table in the inn. Hold to let the meter run, let go to push; the closer to the far edge, the more it counts, but over the edge is nothing.
// Adriaen van Ostade drew men playing such a game in an inn around 1677 (Rijksmuseum). Nobody can lose money here: the innkeeper gives the winner something.
import { putIn } from './home-models.js';

const X = 3.75, Z0 = 2.65, L = 4.2, B = .305, R = .035, Y = .8205, SLOW = .85, START = .26, LINES = [.56, .42, .28, .14]; // LINES: metres from the far edge where 1, 2, 3 and 4 points begin
/** How far a push of strength p (0..1) carries. The last part of the meter is stretched, because that is where it matters. */
const reach = p => p < .42 ? 1.0 + p / .42 * 2.05 : 3.05 + (p - .42) / .58 * 1.12, back = d => d < 3.05 ? (d - 1) / 2.05 * .42 : .42 + (d - 3.05) / 1.12 * .58;
const points = d => { if (d.off || d.u > L) return 0; const q = L - d.u; for (let i = 3; i >= 0; i--) if (q < LINES[i] && (i === 3 || q >= LINES[i + 1])) return i + 1; return 0; };
const MEN = [['Klaas', 'sailor1', '#4a6a4a', .22, .66], ['Trijn', 'woman1', null, .45, .42], ['Jacob', 'sailor2', '#33505a', .7, .26]]; // the last number = how far off he may be, in metres

export function makeShuffle(g, room, save) {
  const { THREE, el, btn, t, clamp, lerp } = g, rand = (a, b) => a + Math.random() * (b - a); let S = null, ui = null, man = null, line = null, hiss = null;
  const mine = () => S.d.filter(d => d.who === 0).reduce((s, d) => s + points(d), 0), his = () => S.d.filter(d => d.who === 1).reduce((s, d) => s + points(d), 0);

  // ----- sound -----
  function slide(v) { const Q = g.snd.bus(); if (!Q) return; if (!hiss) { const { A, out, noise } = Q, n = A.createBufferSource(), f = A.createBiquadFilter(), q = A.createGain(); n.buffer = noise; n.loop = true; f.type = 'bandpass'; f.frequency.value = 1500; f.Q.value = .7; q.gain.value = 0; n.connect(f); f.connect(q); q.connect(out); n.start(); hiss = { n, f, q, A }; } hiss.q.gain.setTargetAtTime(Math.min(.16, v * .07), hiss.A.currentTime, .03); hiss.f.frequency.setTargetAtTime(900 + v * 500, hiss.A.currentTime, .05); }
  function tock(k) { const Q = g.snd.bus(); if (!Q || k < .02) return; const { A, out } = Q, n = A.currentTime; for (const [f, v] of [[1900, .30], [3150, .16], [820, .22]]) { const o = A.createOscillator(), q = A.createGain(); o.frequency.value = f * (1 + Math.random() * .03); q.gain.setValueAtTime(Math.min(1, k * 1.6) * v, n); q.gain.exponentialRampToValueAtTime(.0005, n + .09 + 60 / f); o.connect(q); q.connect(out); o.start(n); o.stop(n + .25); } }

  // ----- the game -----
  function disc(who) { const o = putIn(g, room.group, who ? 'disc_b' : 'disc_a', 0, 0, 0) || new THREE.Mesh(new THREE.CylinderGeometry(R, R, .022, 20), g.mat(who ? 'iron' : 'gold')); if (!o.parent) room.group.add(o); const d = { o, who, u: START, v: 0, du: 0, dv: 0, y: 0, vy: 0, a: Math.random() * 6 }; S.d.push(d); put(d); return d; }
  const put = d => { d.o.position.set(X + d.v, Y + d.y, Z0 - d.u); d.o.rotation.y = d.a; };
  function next() { // whose turn is it? The loser of the last game begins
    const n = S.d.length; if (n >= 8) { S.ph = 'count'; S.w = 1.1; return; } const who = (n + (save.last || 0)) % 2; S.cur = disc(who); S.p = 0; S.up = 1; S.held = false; S.aim = 0; S.ph = who ? 'think' : 'aim'; S.w = rand(1.0, 1.7); draw();
  }
  function push(d, D, ang) { const v = Math.sqrt(2 * SLOW * D); d.du = v * Math.cos(ang); d.dv = v * Math.sin(ang); S.ph = 'slide'; S.w = .7; g.sfx.click(); draw(); }
  function think() { // he goes for the far edge, or knocks your best one off
    const M = MEN[S.k], n = () => (Math.random() + Math.random() + Math.random() - 1.5) / 1.5, best = S.d.filter(d => !d.who && points(d) >= 3 && d !== S.cur).sort((a, b) => points(b) - points(a))[0]; let D, a; if (best && Math.random() < .55) { D = best.u - START + .42; a = Math.atan2(best.v - S.cur.v, best.u - START); } else { D = L - START - rand(.05, .30); a = (rand(-.16, .16) - S.cur.v) / 3.9; } push(S.cur, clamp(D + n() * M[4], 1, 4.3), a + n() * M[4] * .06);
  }
  function step(dt) {
    let fast = 0; const live = S.d.filter(d => !d.off); for (const d of live) { const v = Math.hypot(d.du, d.dv); if (v > 0) { const k = Math.max(0, v - SLOW * dt) / v; d.du *= k; d.dv *= k; d.u += d.du * dt; d.v += d.dv * dt; d.a += dt * v * 1.1; fast = Math.max(fast, v * k); if (Math.abs(d.v) > B - R) { d.v = Math.sign(d.v) * (B - R); d.dv *= -.5; tock(Math.abs(d.dv) * .5); } if (d.u > L) { d.off = 1; d.vy = 0; } if (d.u < R) { d.u = R; d.du = 0; } } }
    for (let i = 0; i < live.length; i++) for (let j = i + 1; j < live.length; j++) { const a = live[i], b = live[j], x = b.u - a.u, y = b.v - a.v, q = Math.hypot(x, y); if (q >= 2 * R || q < 1e-5 || a.off || b.off) continue; const nx = x / q, ny = y / q, rel = (a.du - b.du) * nx + (a.dv - b.dv) * ny, o = (2 * R - q) / 2; a.u -= nx * o; a.v -= ny * o; b.u += nx * o; b.v += ny * o; if (rel > 0) { const m = rel * .92; a.du -= nx * m; a.dv -= ny * m; b.du += nx * m; b.dv += ny * m; tock(rel); } }
    for (const d of S.d) { if (d.off && d.y > -.80) { d.vy -= 9.8 * dt; d.y = Math.max(-.80, d.y + d.vy * dt); d.u += Math.max(d.du, .25) * dt * (d.y > -.79 ? 1 : 0); d.o.rotation.x -= dt * 5; if (d.y <= -.80) { d.o.rotation.x = 0; g.sfx.step('wood'); } } put(d); } slide(fast); return fast;
  }
  function finish() {
    const a = mine(), b = his(), won = a > b; S.ph = 'end'; S.res = [a, b]; if (won) { const pay = [10, 15, 20][S.k]; save.won++; save.last = 1; save.level = Math.min(MEN.length - 1, S.k + 1); S.pay = pay; g.pay(pay, 15); g.sfx.cheer(2); } else { if (b > a) save.last = 0; g.sfx.bell(.3); } g.keep(); draw();
  }

  // ----- the picture on top -----
  g.panels.shuffle = b => {
    const w = el('div', 'shw'), pad = el('div', 'shp'), top = el('div', 'sht'), sc = el('div', 'shs'), msg = el('p', 'shm'), bar = el('div', 'shb'), run = el('i'), card = el('div', 'shc'); for (let i = 0; i < 4; i++) { const q = el('span', 'z' + (i + 1), String(i + 1)), y0 = back(L - START - LINES[i]), y1 = i < 3 ? back(L - START - LINES[i + 1]) : back(L - START); q.style.bottom = y0 * 100 + '%'; q.style.height = (y1 - y0) * 100 + '%'; bar.append(q); } bar.append(run); top.append(sc, btn(t('shStop'), '', () => stop())); w.append(pad, top, msg, bar, card); b.append(w); ui = { sc, msg, bar, run, card };
    pad.onpointerdown = e => { e.preventDefault(); try { pad.setPointerCapture(e.pointerId); } catch { /* not every pointer can be captured */ } S.x0 = e.clientX; S.a0 = e.pointerType === 'mouse' ? null : S.aim; hold(); }; pad.onpointermove = e => { if (S.ph !== 'aim') return; const k = e.clientX / innerWidth - .5; S.aim = clamp(S.a0 == null || !S.held ? k * .5 : S.a0 + (e.clientX - S.x0) / innerWidth * .34, -.085, .085); }; pad.onpointerup = pad.onpointercancel = let_; draw();
  };
  g.panels.shuffle.cls = 'pit'; g.panels.shuffle.keys = true;
  const hold = () => { if (S?.ph === 'aim' && !S.held) { S.held = true; S.p = 0; S.up = 1; } }, let_ = () => { if (S?.ph === 'aim' && S.held) { S.held = false; push(S.cur, reach(S.p), S.aim); } };
  function draw() {
    if (!ui || !S) return; const n = MEN[S.k][0], left = w => 4 - S.d.filter(d => d.who === w && (d !== S.cur || S.ph === 'slide' || S.ph === 'count' || S.ph === 'end')).length; ui.sc.replaceChildren(...[[t('shYou'), mine(), 0], [n, his(), 1]].map(([a, p, w]) => { const x = el('div', 'w' + w); x.append(el('span', '', a), el('b', '', String(p)), el('em', '', '●'.repeat(Math.max(0, left(w))))); return x; }));
    ui.msg.textContent = S.ph === 'aim' ? t(S.d.length < 3 ? 'shHow' : 'shYour') : S.ph === 'think' ? t('shHis', n) : ''; ui.msg.hidden = !ui.msg.textContent; ui.bar.hidden = S.ph !== 'aim'; ui.card.hidden = S.ph !== 'end'; if (S.ph === 'end') { const [a, b] = S.res; ui.card.replaceChildren(el('h3', '', t(a > b ? 'shWon' : a < b ? 'shLost' : 'shTie', n)), el('p', '', `${a} – ${b}`), ...(S.pay ? [el('p', 'pay', t('shPay', S.pay))] : []), el('p', 'note', t('shTrue')), (() => { const q = el('div', 'acts'); q.append(btn(t('shAgain'), 'red', () => start()), btn(t('shStop'), '', () => stop())); return q; })()); }
  }
  function start() {
    clear(); const k = Math.min(save.level || 0, MEN.length - 1); S = { d: [], k, ph: 'aim', cu: 0, on: true }; const [, kind, coat, seed] = MEN[k]; if (!man || man.k !== k) { man?.g.removeFromParent(); man = new g.Human(kind, { coat, seed, look: 1 }); man.k = k; room.group.add(man.g); } man.g.visible = true; man.g.position.set(X - .80, 0, 1.95); man.g.rotation.y = Math.PI;
    if (!line) { line = new THREE.Mesh(new THREE.PlaneGeometry(.012, 1.5).rotateX(-Math.PI / 2).translate(0, 0, -.75), new THREE.MeshBasicMaterial({ color: '#ffd98a', transparent: true, opacity: .5, depthWrite: false, fog: false })); line.renderOrder = 5; room.group.add(line); } [g.P.x, g.P.z] = room.at(X, 3.4); document.getElementById('hud').style.visibility = 'hidden'; next(); if (g.isOpen() !== 'shuffle') g.show('shuffle'); else draw();
  }
  function clear() { for (const d of S?.d || []) d.o.removeFromParent(); }
  function stop() { if (!S) return; clear(); S = null; document.getElementById('hud').style.visibility = ''; if (line) line.visible = false; if (man) man.g.visible = false; if (hiss) { hiss.q.gain.value = 0; hiss.n.stop(); hiss = null; } if (g.isOpen() === 'shuffle') g.hide(); }

  let busy = false; const tmp = new THREE.Vector3();
  return {
    get on() { return !!S; }, get S() { return S; }, start, stop, hold, let: let_, points, reach, back, LINES,
    /** Goes on while the panel is open and the rest of the game waits. */
    always(dt) {
      if (!S) return; if (g.isOpen() !== 'shuffle') { if (!busy) { busy = true; stop(); busy = false; } return; } room.tick(dt); if (S.ph === 'aim') { if (S.held) { S.p += S.up * dt * (.62 + S.k * .06); if (S.p >= 1) { S.p = 1; S.up = -1; } if (S.p <= 0) { S.p = 0; S.up = 1; } } ui.run.style.height = S.p * 100 + '%'; }
      if (S.ph === 'think' && (S.w -= dt) < 0) think(); if (S.ph === 'slide') { let f = 0; for (let i = 0; i < 4; i++) f = step(dt / 4); if (f === 0 && !S.d.some(d => d.off && d.y > -.79)) { if (S.shown !== S.d.length) { S.shown = S.d.length; draw(); } if ((S.w -= dt) < 0) next(); } } if (S?.ph === 'count' && (S.w -= dt) < 0) finish();
      if (!S) return; line.visible = S.ph === 'aim'; if (line.visible) { line.position.set(X + S.cur.v, Y + .004, Z0 - START - R); line.rotation.y = -S.aim; }
      const T = g.env.t, turn = S.ph === 'think'; man.update(dt, 'idle', turn ? tmp.set(X, .8, Z0 - 3) : null, (p, h) => { if (!turn && !(S.ph === 'slide' && S.cur?.who && S.w > .2 && S.cur.u < .8)) return; const k = S.cur, u = Math.min(.55, k.u); h.ik(p, 'R', -(.80 + k.v), .86, u - (Z0 - 1.95), -1, .3, -.4); p.spine = [.26, -.10, 0]; p.chest = [.16, -.12, 0]; void T; }); man.face(turn || S.ph === 'slide' ? Math.PI : Math.PI * .72, dt, 2);
    },
    tick() {},
    cam(dt, c) { if (!S) return; const f = S.ph === 'slide' || S.ph === 'count' || S.ph === 'end' ? Math.max(...S.d.map(d => S.ph === 'slide' ? d === S.cur ? Math.min(L, d.u) : 0 : L * .86)) : 0; S.cu = lerp(S.cu, f, Math.min(1, dt * (f > S.cu ? 2.6 : 2.2))); const tall = clamp(1.25 / c.aspect, 1, 2.1), u = S.cu; c.position.set(room.ox + X + .02, room.oy + lerp(2.02, 1.72, u / L) + (tall - 1) * .55, room.oz + Z0 + .86 - u * .70 + (tall - 1) * .34); c.up.set(0, 1, 0); c.lookAt(room.ox + X, room.oy + .72, room.oz + Z0 - 1.45 - u * .56); c.fov = 50 + (tall - 1) * 9; c.updateProjectionMatrix(); c.updateMatrixWorld(true); },
    key(k) { if (!S) return false; if (k === ' ' || k === 'enter' || k === 'e') { S.held ? let_() : S.ph === 'end' ? start() : hold(); return true; } if (S.ph === 'aim' && (k === 'arrowleft' || k === 'a' || k === 'arrowright' || k === 'd')) { S.aim = clamp(S.aim + (k === 'arrowleft' || k === 'a' ? -.008 : .008), -.085, .085); return true; } return false; }
  };
}
export const TEXTS = {
  shuffle: ['Shuffleboard', 'Schuiftafel'], shGoal: ['Push your discs as far as you dare', 'Schuif je schijven zo ver als je durft'], shHow: ['Hold to let the meter run, let go to push. Move sideways to aim', 'Houd vast: de meter loopt. Laat los: je schuift. Beweeg opzij om te mikken'], shYour: ['Your turn', 'Jij bent'], shHis: ['{0} takes aim', '{0} mikt'], shYou: ['You', 'Jij'], shStop: ['Stop', 'Stoppen'], shAgain: ['Once more', 'Nog een keer'],
  shWon: ['You win!', 'Gewonnen!'], shLost: ['{0} wins', '{0} wint'], shTie: ['A draw', 'Gelijkspel'], shPay: ['The innkeeper gives you {0} guilders', 'De waard geeft je {0} gulden'], shTrue: ['True: around 1677 Adriaen van Ostade drew men playing a game like this outside a tavern, under a long roof. The drawing belongs to the Rijksmuseum.', 'Echt waar: rond 1677 tekende Adriaen van Ostade mannen die zo\'n spel spelen, buiten bij een herberg, onder een lang afdak. De tekening is van het Rijksmuseum.']
};
export const CSS = `.shw{position:absolute;inset:0;touch-action:none;user-select:none}.shp{position:absolute;inset:0;touch-action:none;cursor:pointer}.sht{position:absolute;left:calc(10px + var(--sl,0px));right:calc(10px + var(--sr,0px));top:calc(10px + var(--st,0px));display:flex;justify-content:space-between;align-items:flex-start;gap:10px;pointer-events:none}.sht button{pointer-events:auto}.shs{display:flex;gap:8px}.shs>div{background:#0d3038e0;color:#fff;border-radius:12px;padding:7px 13px;display:grid;grid-template-columns:auto auto;column-gap:12px;align-items:baseline}.shs b{font:800 24px var(--txt);text-align:right}.shs em{grid-column:1/3;font-style:normal;letter-spacing:3px;font-size:13px;height:16px;color:#e7b955}.shs .w1 em{color:#9fb0b6}.shm{position:absolute;left:50%;top:calc(84px + var(--st,0px));transform:translateX(-50%);background:#0d3038e0;color:#fff;border-radius:12px;padding:9px 15px;margin:0;max-width:min(440px,80vw);text-align:center;pointer-events:none}.shb{position:absolute;right:calc(18px + var(--sr,0px));top:50%;transform:translateY(-46%);width:46px;height:min(58vh,380px);border-radius:12px;background:#0d3038e0;box-shadow:0 0 0 2px #f7edd3;overflow:hidden;pointer-events:none}.shb i{position:absolute;left:0;right:0;bottom:0;background:#f7edd366;border-top:4px solid #fff}.shb span{position:absolute;left:0;right:0;display:grid;place-items:center;font:800 13px var(--txt);color:#1a1714;border-top:1px solid #1a171455}.shb .z1{background:#7f9d5c}.shb .z2{background:#b8ad4c}.shb .z3{background:#e0a03c}.shb .z4{background:#e2643a}.shc{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:var(--paper,#f7edd3);color:#1a1714;border-radius:16px;box-shadow:0 0 0 3px #1a1714,6px 6px 0 #1a1714;padding:18px 22px;width:min(380px,86vw);text-align:center}.shc h3{margin:0 0 6px;font-size:26px}.shc p{margin:6px 0}.shc>p:nth-of-type(1){font:800 30px var(--txt)}.shc .acts{justify-content:center}`;
