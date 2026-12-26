// A stronger ship and a trade in herring, cheese and spices. Everything here is paid with guilders you earned yourself, never with real money.
// Prices: every place makes something cheaply and wants something else (PLACES); they wander slowly and move when you buy or sell a lot.
import { HAMLETS } from '../terrain.js';

const S = p => `<svg viewBox="0 0 120 120" fill="none" stroke="#1A1714" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
/** The goods: price in guilders, one / more of them in words, drawing, and one true line (sources in README). */
export const GOODS = {
  herring: { p: 9, one: ['barrel of herring', 'vat haring'], more: ['barrels of herring', 'vaten haring'], name: ['Herring', 'Haring'], i: S('<path d="M34 40h52l5 30-6 32H35l-6-32z" fill="#A3703F"/><path d="M31 56h58M31 86h58" stroke-width="5"/><ellipse cx="60" cy="40" rx="26" ry="8" fill="#5B4634"/><path d="M42 38q8-20 14-22 2 10-4 22zM62 39q0-22 8-30 6 12 0 30z" fill="#B9CAD3"/><path d="M52 24h.1M70 18h.1" stroke-width="5"/>'), fact: ['In 1624 the government of Holland called the herring fishery the gold mine of the country.', 'In 1624 noemde het landsbestuur de haringvisserij de goudmijn van het land.'] },
  cheese: { p: 11, one: ['cheese', 'kaas'], more: ['cheeses', 'kazen'], name: ['Cheese', 'Kaas'], i: S('<ellipse cx="60" cy="82" rx="42" ry="20" fill="#D9962E"/><path d="M18 66v16M102 66v16"/><ellipse cx="60" cy="64" rx="42" ry="20" fill="#F0B83A"/><path d="M60 64 40 47q12-5 28-3z" fill="#FBE3A0"/><path d="M84 66h.1M72 72h.1M44 70h.1" stroke-width="6"/>'), fact: ['The Italian Guicciardini already praised the sheep\'s cheese of Texel in 1567.', 'De Italiaan Guicciardini schreef in 1567 al over de schapenkaas van Texel.'] },
  salt: { p: 6, one: ['sack of salt', 'zak zout'], more: ['sacks of salt', 'zakken zout'], name: ['Salt', 'Zout'], i: S('<path d="M34 46q-14 26-8 50 34 12 68 0 6-24-8-50z" fill="#E4D6B4"/><path d="M34 46q26 12 52 0-6-10-12-16H46q-8 8-12 16z" fill="#CDB98D"/><path d="M44 34q16-14 32 0-4 8-16 8t-16-8z" fill="#fff"/><path d="M48 70h24M48 82h16" stroke-width="3"/>'), fact: ['Without salt no salted herring. It came by ship from Portugal, Spain and France.', 'Zonder zout geen zoute haring. Het kwam per schip uit Portugal, Spanje en Frankrijk.'] },
  grain: { p: 8, one: ['sack of grain', 'zak graan'], more: ['sacks of grain', 'zakken graan'], name: ['Grain', 'Graan'], i: S('<path d="M34 46q-14 26-8 50 34 12 68 0 6-24-8-50z" fill="#CFA766"/><path d="M34 46q26 12 52 0-6-10-12-16H46q-8 8-12 16z" fill="#B58A48"/><path d="M60 92V62M60 74q-10-2-11-12 10 1 11 12zM60 74q10-2 11-12-10 1-11 12zM60 86q-10-2-11-12 10 1 11 12zM60 86q10-2 11-12-10 1-11 12z" fill="#F0D27A" stroke-width="3"/>'), fact: ['Grain from the Baltic was called the "mother trade". Amsterdam grew rich on it.', 'De graanhandel op de Oostzee heette de moedernegotie. Amsterdam werd er rijk van.'] },
  timber: { p: 10, one: ['stack of timber', 'stapel hout'], more: ['stacks of timber', 'stapels hout'], name: ['Timber', 'Hout'], i: S('<path d="M16 74 78 50l26 12-62 26z" fill="#C48E54"/><path d="M42 88v12L16 86V74zM104 62v12l-62 26V88z" fill="#A3703F"/><path d="M22 58 84 34l20 9-62 25z" fill="#D9A566"/><path d="M42 68v10L22 68V58zM104 43v10L42 78V68z" fill="#B57F4B"/>'), fact: ['The palace on Dam Square stands on 13,659 wooden piles. The wood came from Norway.', 'Het paleis op de Dam staat op 13.659 houten palen. Het hout kwam uit Noorwegen.'] },
  cloth: { p: 21, one: ['bale of cloth', 'baal laken'], more: ['bales of cloth', 'balen laken'], name: ['Cloth', 'Laken'], i: S('<path d="M20 50h70v44H20z" fill="#8E2B20"/><path d="M20 72h70" stroke-width="3"/><path d="M90 50q12 4 12 22t-12 22" fill="#B23A2B"/><path d="M26 30h64q10 2 10 12t-10 10H26q-9-1-9-11t9-11z" fill="#27527F"/><ellipse cx="90" cy="41" rx="8" ry="10" fill="#4C78A6"/><path d="M46 50v44M66 50v44" stroke="#E7D3A0" stroke-width="3"/>'), fact: ['"Laken" is thick woollen cloth. The city of Leiden grew great with it.', 'Laken is dikke wollen stof. De stad Leiden werd er groot mee.'] },
  beer: { p: 7, one: ['barrel of beer', 'vat bier'], more: ['barrels of beer', 'vaten bier'], name: ['Beer', 'Bier'], i: S('<ellipse cx="60" cy="64" rx="42" ry="30" fill="#A3703F"/><path d="M36 40v48M84 40v48M50 35v58M70 35v58" stroke-width="3"/><path d="M34 40v48M86 40v48" stroke="#3E4549" stroke-width="6"/><path d="M60 88v8q0 6-7 6M54 90h12" stroke="#D8A53A" stroke-width="5"/>'), fact: ['Beer was a drink for all ranks of people. Much of it was thin and weak.', 'Bier was een drank voor rijk en arm. Veel bier was dun en slap.'] },
  spice: { p: 34, one: ['chest of spices', 'kist specerijen'], more: ['chests of spices', 'kisten specerijen'], name: ['Spices', 'Specerijen'], i: S('<path d="M20 58h80v40H20z" fill="#A3703F"/><path d="M20 58 30 28h72l-2 30z" fill="#8A5A31"/><path d="M26 58h30v18H26z" fill="#3A2C22"/><path d="M60 58h34v18H60z" fill="#B5652B"/><path d="M32 66h.1M40 70h.1M48 65h.1" stroke="#8D8579" stroke-width="7"/><path d="M66 70 88 62M68 74l22-7" stroke="#E0A060" stroke-width="4"/><path d="M56 88h8" stroke="#F0B83A" stroke-width="6"/>'), fact: ['Nutmeg came from the Banda Islands. In 1621 the VOC took them with great violence; most of the people there were killed or driven out.', 'Nootmuskaat kwam van de Banda-eilanden. De VOC veroverde die in 1621 met grof geweld; de meeste bewoners werden gedood of verdreven.'] }
};
/** What a place makes (cheap) and what it asks for (dear). [who stands there, coat, a line about the place] */
export const PLACES = {
  amsterdam: { make: ['salt', 'grain', 'spice', 'cloth'], want: ['herring', 'cheese'], who: ['guide', '#5a4632', .31, 1], say: ['Everything the world sells comes together here.', 'Hier komt alles samen wat er in de wereld te koop is.'] },
  texel: { make: ['cheese'], want: ['beer', 'cloth'], who: ['wright', '#6a5a3a', .22, 1], say: ['The great ships for the East lie at anchor off this island and take in water and food.', 'Voor dit eiland liggen de grote schepen naar de Oost voor anker. Ze halen hier water en eten.'] },
  wieringen: { make: ['cheese'], want: ['timber', 'salt'], who: ['woman2', null, .4, 2], say: ['Sheep enough on Wieringen, and fine horses too.', 'Schapen genoeg op Wieringen, en mooie paarden ook.'] },
  terschelling: { make: ['timber'], want: ['spice', 'grain'], who: ['sailor1', '#5b6a5a', .5, 1], say: ['What washes ashore from a wreck, we can always use.', 'Wat er van een wrak aanspoelt, kunnen wij altijd gebruiken.'] },
  ameland: { make: ['cheese', 'beer'], want: ['spice', 'cloth'], who: ['woman1', null, .7, 1], say: ['Nearly every family here has a man at sea.', 'Bijna elk gezin heeft hier iemand op zee.'] },
  urk: { make: ['herring'], want: ['beer', 'grain'], who: ['sailor2', '#4a5a66', .15, 1], say: ['We live from fishing here, and from nothing else.', 'Wij leven hier van de visserij, en van niets anders.'] },
  schokland: { make: ['herring'], want: ['timber', 'beer'], who: ['woman2', null, .9, 0], say: ['The sea eats our island. We always need wood for the sea wall.', 'De zee vreet aan ons eiland. Voor de zeewering is altijd hout nodig.'] },
  marken: { make: ['herring', 'timber'], want: ['cloth', 'salt'], who: ['guide', '#3f4a55', .55, 0], say: ['When the water comes, we stand dry on our mounds.', 'Als het water komt, staan wij droog op onze heuvels.'] }
};
/** What the shipwright can improve. what(n) = what n levels do. */
const UPS = [
  { id: 'speed', name: ['New sails', 'Nieuwe zeilen'], what: n => [`${n * 5}% faster`, `${n * 5}% sneller`], i: S('<path d="M58 14v92" stroke-width="6"/><path d="M62 22q40 18 0 62zM52 30 20 82h32z" fill="#F4EDDD"/><path d="M20 98h80q-6 12-18 12H38q-12 0-18-12z" fill="#A3703F"/>') },
  { id: 'turn', name: ['Larger rudder', 'Groter roer'], what: n => [`turns ${n * 8}% quicker`, `draait ${n * 8}% vlotter`], i: S('<circle cx="60" cy="60" r="30" stroke-width="8"/><circle cx="60" cy="60" r="8" fill="#A3703F"/><path d="M60 14v92M14 60h92M28 28l64 64M92 28 28 92"/>') },
  { id: 'reload', name: ['Trained gun crew', 'Geoefende kanonniers'], what: n => [`guns load ${n * 8}% quicker`, `kanonnen ${n * 8}% sneller geladen`], i: S('<path d="M18 58 92 40q8 0 10 10t-6 12L26 80q-10 0-12-10t4-12z" fill="#3E4549"/><circle cx="46" cy="88" r="14" fill="#A3703F"/><circle cx="78" cy="84" r="10" fill="#A3703F"/>') },
  { id: 'armor', name: ['Extra oak on the hull', 'Extra eiken huid'], what: n => [`${n * 10}% of the balls bounce off`, `${n * 10}% van de kogels ketst af`], i: S('<path d="M22 24q38 12 76 0v34q0 32-38 46-38-14-38-46z" fill="#A3703F"/><path d="M22 50q38 10 76 0M25 74q35 9 70 0M60 30v72" stroke-width="3"/>') },
  { id: 'fix', name: ['Carpenters and pumps', 'Timmerlui en pompen'], what: n => [`leaks closed ${n * 25}% quicker`, `lekken ${n * 25}% sneller dicht`], i: S('<path d="M30 98 74 46" stroke-width="12"/><path d="M30 98 74 46" stroke="#A3703F" stroke-width="6"/><path d="M58 30q14-14 32 0l14 16-14 14-12-14q-8-2-14-4z" fill="#74797A"/>') },
  { id: 'cargo', name: ['Larger hold', 'Groter ruim'], what: n => [`${n * 25}% more goods and ${n * 6} more balls`, `${n * 25}% meer lading en ${n * 6} kogels extra`], i: S('<path d="M20 46 60 28l40 18v44L60 108 20 90z" fill="#C48E54"/><path d="M20 46l40 18 40-18M60 64v44M40 37l40 18" stroke-width="3"/>') }
];
const COST = [120, 300, 700], CLASS = { jacht: 1, snauw: 1.6, spiegel: 2.4 }, HOLD = { jacht: 8, snauw: 16, spiegel: 28 }, STEP = 300;

export default g => {
  const { save, el, btn, pic, num, t, env, P } = g, T = save.trade ||= { cargo: {}, push: {}, t: 0 }, L2 = a => a[g.lang() === 'nl' ? 1 : 0]; T.cargo ||= {}; T.push ||= {}; save.up ||= {};
  const h01 = s => { let a = 2166136261; for (const c of s) a = Math.imul(a ^ c.charCodeAt(0), 16777619); a ^= a >>> 15; a = Math.imul(a, 2246822519); a ^= a >>> 13; return (a >>> 0) / 4294967296; }, wave = k => { const d = T.t / STEP, n = Math.floor(d), f = d - n, q = f * f * (3 - 2 * f); return (h01(k + n) * (1 - q) + h01(k + (n + 1)) * q) * 2 - 1; };
  const some = (id, n) => `${num(n)} ${L2(n === 1 ? GOODS[id].one : GOODS[id].more)}`, isleName = id => g.isle(id).name;
  const price = (pl, id) => { const W = PLACES[pl]; return GOODS[id].p * (W.make.includes(id) ? .68 : W.want.includes(id) ? 1.52 : 1) * (1 + .13 * wave(pl + id)) * (1 + (T.push[pl]?.[id] || 0)); }, buyP = (pl, id) => Math.max(1, Math.ceil(price(pl, id) * 1.05)), sellP = (pl, id) => Math.max(1, Math.floor(price(pl, id) * .95));
  const lvl = id => save.up[save.ship]?.[id] || 0, room = () => Math.round(HOLD[save.ship] * (1 + .25 * lvl('cargo'))), used = () => Object.values(T.cargo).reduce((s, c) => s + c.n, 0) + (T.order?.on ? T.order.n : 0), free = () => room() - used();
  const push = (pl, id, d) => { const o = T.push[pl] ||= {}; o[id] = g.clamp((o[id] || 0) + d, -.45, .6); };
  const buy = (pl, id) => { const p = buyP(pl, id); if (free() < 1) return 'full'; if (save.g < p) return 'poor'; save.g -= p; const c = T.cargo[id] ||= { n: 0, paid: 0 }; c.n++; c.paid += p; push(pl, id, .022); return true; };
  const sell = (pl, id) => { const c = T.cargo[id]; if (!c?.n) return 0; const p = sellP(pl, id), cost = c.paid / c.n; save.g += p; c.n--; c.paid -= cost; if (!c.n) delete T.cargo[id]; push(pl, id, -.026); T.made = (T.made || 0) + p - cost; return p; };
  /** The best known place to sell something, and what it pays there now. */
  const best = (id, not) => Object.keys(PLACES).filter(p => p !== not).map(p => [p, sellP(p, id)]).sort((a, b) => b[1] - a[1])[0];
  function fit() { const me = g.me, k = me.k; if (!k) return; k.speed = 1 + lvl('speed') * .05; k.turn = 1 + lvl('turn') * .08; k.reload = 1 - lvl('reload') * .08; k.armor = lvl('armor') * .10; k.fix = 1 + lvl('fix') * .25; k.shot = lvl('cargo') * 6; }

  // ----- the people who buy and sell, each with some goods around them -----
  const spots = [], stock = {}; let near = null, chip = null, chipT = 0, tick = 0;
  function build() {
    const D = [[0, -1], [1, 0], [0, 1], [-1, 0]], list = [['amsterdam', null]].concat(HAMLETS.map(h => [h.isle.id, h]).filter(([id]) => PLACES[id]));
    for (const [id, h] of list) {
      let x, z, ry, ax, az; if (!h) { [x, z] = g.jettyPoint(-17.2, 20.9); const [x2, z2] = g.jettyPoint(-12, 20.4); ry = Math.atan2(x2 - x, z2 - z); }
      else { const [ex, ey, es] = h.exit, [dx, dz] = D[es], a = ex + .5 + dx * .72 - dz * .36, b = ey + .5 + dz * .72 + dx * .36; [x, z] = h.at(a, b); [ax, az] = h.at(ex + .5 + dx * .72, ey + .5 + dz * .72); ry = Math.atan2(ax - x, az - z); }
      spots.push({ id, x, z, ry, y: g.groundH(x, z) }); g.solids.push({ x, z, r: .42 });
      const back = q => [x - Math.sin(ry) * q[1] + Math.cos(ry) * q[0], z - Math.cos(ry) * q[1] - Math.sin(ry) * q[0]]; for (const q of [[1.35, .3], [-1.3, .5], [.35, 1.25]]) { const [sx, sz] = back(q); g.solids.push({ x: sx, z: sz, r: .5 }); } spots.at(-1).back = back;
    }
  }
  /** Made when you come near for the first time: a person and what is sold here. */
  function people(s) {
    const W = PLACES[s.id], [kind, coat, seed, look] = W.who, G = s.g = new g.THREE.Group(), h = s.h = new g.Human(kind, { coat, seed, look, scale: 1.01 }); h.g.position.set(s.x, s.y, s.z); h.g.rotation.y = s.ry; G.add(h.g); g.scene.add(G); s.things = new g.THREE.Group(); G.add(s.things); goods(s);
  }
  function goods(s) {
    s.things.clear(); const real = g.has('good_herring'), W = PLACES[s.id], l = [...W.make, ...W.want.slice(0, 1)], fall = { herring: 'barrel', beer: 'barrel' }; s.real = real; [[1.35, .3], [-1.3, .5], [.35, 1.25], [-.75, 1.5]].forEach((q, i) => { const id = l[i % l.length], n = real ? 'good_' + id : fall[id] || 'crate'; if (!g.has(n) || (i === 3 && !g.quality)) return; const o = g.model(n), [x, z] = s.back(q); o.position.set(x, g.groundH(x, z) - .02, z); o.rotation.y = s.ry + (i - 1) * .5; s.things.add(o); });
  }

  // ----- orders on the board of the harbour master -----
  const offers = () => { const d = Math.floor(T.t / STEP), l = []; for (let i = 0; l.length < 2 && i < 9; i++) { const ids = Object.keys(PLACES).filter(p => p !== 'amsterdam'), to = ids[Math.floor(h01(`to${d}${i}`) * ids.length)], W = PLACES[to], id = W.want[Math.floor(h01(`g${d}${i}`) * W.want.length)], n = Math.max(3, Math.round(HOLD[save.ship] * (.4 + .35 * h01(`n${d}${i}`)))); if (l.some(o => o.to === to)) continue; const q = g.isle(to), far = Math.hypot(q.x - g.JETTY.x, q.z - g.JETTY.z); l.push({ id, to, n, pay: Math.round((45 + far * .075 + n * GOODS[id].p * .28) / 5) * 5 }); } return l; };
  const oText = o => t('tdOrderT', some(o.id, o.n), isleName(o.to));
  function deliver() { const o = T.order; T.order = null; g.pay(o.pay, 45); g.toast('tdDone', false, num(o.pay)); g.sfx.coin(); T.trips = (T.trips || 0) + 1; }

  // ----- the panel: one line per good, with minus and plus -----
  g.panels.trade = (b, pl = near?.id || 'amsterdam') => {
    const W = PLACES[pl], rows = []; b.append(el('p', '', L2(W.say))); if (T.order?.on && T.order.to === pl) { const x = el('div', 'box'); x.append(el('h3', '', t('tdBringH')), el('p', '', oText(T.order)), btn(`${t('tdGive')}: +${num(T.order.pay)}`, 'red', () => { deliver(); g.show('trade', pl); })); b.append(x); }
    const head = el('div', 'tdh'), hold = el('b'), win = el('span'); head.append(hold, win); b.append(head); const w = el('div', 'items'), fact = el('p', 'note'); b.append(w);
    const hot = (q, f) => { let a, r; const stop = () => { clearTimeout(a); clearInterval(r); }; q.type = 'button'; q.onpointerdown = e => { e.preventDefault(); f(); a = setTimeout(() => { r = setInterval(() => { if (!q.isConnected || q.disabled) stop(); else f(); }, 95); }, 380); }; for (const e of ['pointerup', 'pointerleave', 'pointercancel']) q.addEventListener(e, stop); q.onclick = e => { if (e.detail === 0) f(); }; return q; };
    const ids = Object.keys(GOODS).sort((a, c) => (W.make.includes(c) - W.make.includes(a)) || (W.want.includes(c) - W.want.includes(a)));
    for (const id of ids) {
      const G = GOODS[id], x = el('div', 'it td'), d = el('div'), hint = el('small'), pr = el('small', 'tdp'), n = el('b', 'tdn'), minus = hot(el('button', 'tdb', '−'), () => { const p = sell(pl, id); if (p) { g.sfx.coin(); draw(); } }), plus = hot(el('button', 'tdb', '+'), () => { const r = buy(pl, id); if (r === true) { g.sfx.click(); draw(); } else g.toast(r === 'full' ? 'tdFull' : 'tNoMoney', true); }), ic = el('button', 'tdi'); ic.type = 'button'; ic.append(pic(G.i)); ic.onclick = () => { fact.textContent = L2(G.fact); g.sfx.click(); }; ic.setAttribute('aria-label', L2(G.name)); minus.setAttribute('aria-label', `${t('tdSell')} ${L2(G.one)}`); plus.setAttribute('aria-label', `${t('tdBuy')} ${L2(G.one)}`);
      d.append(el('b', '', L2(G.name)), hint, pr); const q = el('div', 'tdq'); q.append(minus, n, plus); x.append(ic, d, q); w.append(x); rows.push({ id, x, hint, pr, n, minus, plus });
    }
    const all = btn(t('tdAll'), '', () => { let s = 0, c = 0; for (const id in { ...T.cargo }) { const p0 = T.cargo[id].paid; let q; while ((q = sell(pl, id))) s += q; c += p0; } if (s) { g.sfx.coin(); g.toast('tdSold', false, num(s), num(Math.round(s - c))); } draw(); }), a = el('div', 'acts'); a.append(all, btn(t('tdReady'), 'red', () => g.hide())); b.append(a, fact); fact.textContent = L2(GOODS[W.make[0]].fact);
    function draw() {
      hold.textContent = t('tdHold', used(), room()); win.textContent = `${num(save.g)} ${t('guilders')}`; g.purse(); g.keep(); all.disabled = !Object.keys(T.cargo).length;
      for (const r of rows) { const c = T.cargo[r.id], m = W.make.includes(r.id), v = W.want.includes(r.id), s = sellP(pl, r.id); r.x.classList.toggle('on', !!c); r.n.textContent = c?.n || 0; r.pr.textContent = t('tdPrice', buyP(pl, r.id), s); r.minus.disabled = !c; const [bp, bv] = best(r.id, pl); r.hint.textContent = c ? (s - c.paid / c.n >= 1 ? t('tdGain', num(Math.round((s - c.paid / c.n) * c.n))) : t('tdBetter', isleName(bp), bv)) : m ? t('tdCheap', isleName(bp), bv) : v ? t('tdWant') : ''; r.hint.className = c && s - c.paid / c.n >= 1 ? 'tdg' : m ? 'tdc' : v ? 'tdv' : ''; }
    } draw();
  };
  // ----- the shipyard -----
  g.shopTabs.push({ id: 'up', label: 'tdUp', draw(b) {
    b.append(el('p', '', t('tdUpT'))); const w = el('div', 'items'); for (const u of UPS) { const n = lvl(u.id), x = el('div', 'it' + (n === 3 ? ' on' : '')), i = el('i', 'tdi'), d = el('div'), pips = el('span', 'tdl'); i.append(pic(u.i)); for (let k = 0; k < 3; k++) pips.append(el('i', k < n ? 'on' : '')); d.append(el('b', '', L2(u.name)), el('small', '', n === 3 ? L2(u.what(3)) : (n ? `${L2(u.what(n))} → ` : '') + L2(u.what(n + 1))), pips); x.append(i, d); const c = Math.round(COST[n] * CLASS[save.ship] / 10) * 10; x.append(n === 3 ? el('span', '', t('tdMax')) : btn(num(c), save.g >= c ? 'red' : '', () => { if (!g.spend(c)) return; (save.up[save.ship] ||= {})[u.id] = n + 1; fit(); g.keep(); g.sfx.hammer(); g.after(.25, () => g.sfx.hammer()); g.toast('tdBuilt', false, L2(u.name)); g.show('shop'); })); w.append(x); } b.append(w, el('p', 'note', t('tdUpN')));
  } });

  return {
    texts: {
      trade: ['Trade', 'Handel'], tdTalk: ['Trade with the merchant', 'Handelen met de koopman'], tdBuy: ['Buy', 'Koop'], tdSell: ['Sell', 'Verkoop'], tdAll: ['Sell everything', 'Verkoop alles'], tdReady: ['Done', 'Klaar'], tdHold: ['Hold: {0} of {1}', 'Ruim: {0} van {1}'], tdPrice: ['buy {0} · sell {1}', 'kopen {0} · verkopen {1}'],
      tdCheap: ['Cheap here. {0} pays {1}', 'Hier goedkoop. {0} betaalt {1}'], tdWant: ['They ask for this here', 'Hier vragen ze erom'], tdGain: ['Now {0} profit', 'Nu {0} winst'], tdBetter: ['{0} pays more: {1}', '{0} betaalt meer: {1}'], tdFull: ['Your hold is full', 'Je ruim zit vol'], tdSold: ['Sold for {0} guilders, {1} profit', 'Verkocht voor {0} gulden, {1} winst'],
      tdUp: ['Improve', 'Verbeteren'], tdUpT: ['Make this ship stronger with the guilders you earned.', 'Maak dit schip sterker met de guldens die je hebt verdiend.'], tdUpN: ['Each ship has its own improvements. You cannot buy them with real money.', 'Elk schip heeft zijn eigen verbeteringen. Met echt geld kun je ze niet kopen.'], tdMax: ['Best', 'Beste'], tdBuilt: ['{0}: done!', '{0}: klaar!'],
      tdOrder: ['Carry cargo', 'Lading brengen'], tdOrderT: ['Bring {0} to {1}.', 'Breng {0} naar {1}.'], tdOrderN: ['The goods are already on the quay. They take up room in your hold.', 'De lading staat al klaar op de kade. Hij neemt ruimte in je ruim in.'], tdTake: ['Load it', 'Laden'], tdNoRoom: ['Not enough room in the hold', 'Niet genoeg plek in het ruim'], tdBringH: ['Your delivery', 'Je bestelling'], tdGive: ['Hand over', 'Afleveren'], tdDone: ['Delivered! {0} guilders', 'Afgeleverd! {0} gulden'], tdLoaded: ['Loaded. Set sail for {0}', 'Geladen. Zet koers naar {0}'],
      tdGo: ['Sail to {0} with the cargo', 'Vaar met de lading naar {0}'], tdBring: ['Bring the cargo to the merchant', 'Breng de lading naar de koopman'], tdLoot: ['Captured cargo: {0}', 'Buitgemaakte lading: {0}'], tdLost: ['Your cargo went down with the ship', 'Je lading is met het schip vergaan'], tdHint: ['You can trade now, and make your ship stronger at the shipwright', 'Je kunt nu handelen, en je schip sterker maken bij de scheepsbouwer']
    },
    css: '.tdh{display:flex;justify-content:space-between;gap:12px;font-weight:800;font-size:16px}.td{grid-template-columns:52px minmax(0,1fr) auto}.tdi{width:52px;height:52px;padding:3px;border-radius:8px;background:radial-gradient(circle at 50% 45%,#fff,var(--sand) 75%)!important;display:block}.tdi svg{width:100%;height:100%}.td small{display:block;line-height:1.3}.tdp{font-weight:700}.tdg{color:#1f6b35;font-weight:800}.tdc{color:#1f4fa3}.tdv{color:#9a3a12;font-weight:700}.tdq{display:flex;align-items:center;gap:6px}.tdn{min-width:30px;text-align:center;font-size:19px}.tdb{width:46px;height:46px;border-radius:10px;background:var(--gold);font:800 26px/1 var(--slab,serif);box-shadow:0 0 0 2px var(--ink);touch-action:none}.tdb:disabled{opacity:.35;box-shadow:none}.tdl{display:flex;gap:4px;margin-top:4px}.tdl i{width:22px!important;height:7px!important;border-radius:4px!important;background:#cfc3a4;box-shadow:none!important}.tdl i.on{background:#c4761a}.chip svg{width:22px;height:22px}',
    on(ev, a, how) {
      if (ev === 'start') { build(); fit(); } if (ev === 'ship') fit();
      if (ev === 'sunk' && used()) { T.cargo = {}; T.order = null; g.after(2.5, () => g.toast('tdLost', true)); g.keep(); }
      if (ev === 'foeDown' && !g.guest && Math.random() < .5) { const n = Math.min(free(), 2 + (Math.random() * 3 | 0) + (a?.type === 'spiegel' ? 3 : 0)); if (n > 0) { const l = Object.keys(GOODS), id = l[Math.random() * (l.length - (how === 'sunk' ? 2 : 0)) | 0]; const c = T.cargo[id] ||= { n: 0, paid: 0 }; c.n += n; g.after(4.5, () => g.toast('tdLoot', false, some(id, n))); g.keep(); } }
    },
    update(dt) {
      T.t += dt; if (g.inside) return; if ((tick -= dt) < 0) { tick = .5; for (const p in T.push) for (const id in T.push[p]) { T.push[p][id] *= Math.exp(-.5 / 420); if (Math.abs(T.push[p][id]) < .004) delete T.push[p][id]; }
        const c = g.cam.position; for (const s of spots) { const d = Math.hypot(c.x - s.x, c.z - s.z); if (d < 150 && !s.g) people(s); if (s.g) { s.g.visible = d < 170; if (!s.real && g.has('good_herring')) goods(s); } }
        if (save.g >= 150 && !T.hint && g.mode === 'land' && Math.hypot(P.x - g.JETTY.x, P.z - g.JETTY.z) < 60) { T.hint = 1; g.toast('tdHint'); g.keep(); } }
      near = null; if (g.mode === 'land') for (const s of spots) if (s.h) { const d = Math.hypot(P.x - s.x, P.z - s.z); if (d < 2.9) near = s; if (d < 60) { const by = d < 3.6; s.h.face(by ? Math.atan2(P.x - s.x, P.z - s.z) : s.ry, dt, 2.2); s.h.update(dt, by ? 'talk' : 'hips', d < 7 ? P : null); if (by && !s.met) g.snd.say('trade', { d, gap: 90 }); s.met = by; } }
      if ((chipT -= dt) < 0) { chipT = .4; const u = used(); if (!chip) { chip = el('div', 'chip'); chip.append(pic(UPS[5].i), el('span')); document.getElementById('slotR').append(chip); } chip.hidden = !u; chip.lastChild.textContent = `${u}/${room()}`; }
    },
    act(mode) { if (mode === 'land' && near && !g.carry) { const id = near.id; return { k: 'tdTalk', f: () => g.show('trade', id) }; } return null; },
    goal(at, sail) {
      const o = T.order; if (!o?.on || g.voyage || g.carry) return null; const s = spots.find(q => q.id === o.to), i = g.isle(o.to); if (!s) return null; const n = g.nearestIsle(g.me.x, g.me.z), there = n.i === i && n.d < 115;
      if (g.mode === 'land') return g.edge(i, P.x, P.z) < 2.2 ? at('tdBring', s) : null; return there ? at('oLand', s, i.name) : sail(s, 'tdGo', i.name);
    },
    marks: () => T.order?.on ? spots.filter(s => s.id === T.order.to).map(s => ({ x: s.x, z: s.z, c: '#7fd0e6' })) : [],
    chart(c, f, k) { const o = T.order; if (!o?.on) return; const s = spots.find(q => q.id === o.to); if (!s) return; const [x, y] = f(s.x, s.z); c.fillStyle = '#1f4fa3'; c.beginPath(); c.arc(x, y, 5 * k, 0, 7); c.fill(); },
    voyages(b) {
      const x = el('div', 'box'); x.append(el('h3', '', t('tdOrder'))); if (T.order?.on) { x.append(el('p', '', oText(T.order)), el('p', 'pay', `${t('vReward')}: ${num(T.order.pay)} ${t('guilders')}`)); const a = el('div', 'acts'); a.append(btn(t('vDrop'), '', () => { T.order = null; g.keep(); g.show('voyages'); })); x.append(a); }
      else { x.append(el('p', 'note', t('tdOrderN'))); for (const o of offers()) { const r = el('div', 'it'), i = el('i', 'tdi'); i.append(pic(GOODS[o.id].i)); const d = el('div'); d.append(el('b', '', oText(o)), el('small', '', `${t('vReward')}: ${num(o.pay)} ${t('guilders')}`)); r.append(i, d, btn(t('tdTake'), 'red', () => { if (free() < o.n) { g.toast('tdNoRoom', true); return; } T.order = { ...o, on: 1 }; g.keep(); g.hide(); g.toast('tdLoaded', false, isleName(o.to)); g.sfx.hammer(); })); x.append(r); } } b.append(x);
    },
    // for other parts and for tests
    rumour() { const l = Object.keys(PLACES).flatMap(p => PLACES[p].want.map(id => [p, id, sellP(p, id) / GOODS[id].p])).sort((a, b) => b[2] - a[2]), [p, id] = l[Math.random() * 3 | 0]; return { en: `They pay well for ${GOODS[id].name[0].toLowerCase()} on ${isleName(p)} at the moment.`, nl: `Op ${isleName(p)} betalen ze nu goed voor ${GOODS[id].name[1].toLowerCase()}.` }; },
    spots, buy, sell, buyP, sellP, used, room, free, offers, deliver, fit, T, lvl
  };
};
