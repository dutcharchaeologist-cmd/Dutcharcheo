// Panels, HUD and the chart. The game state comes in through `G` (see main.js).
import { SHIPS, ISLANDS, FINDS, RARITY, RANKS, COSMETICS, SETS, ZONES } from './data.js';
import { CH, PIECES, WRECK } from './story.js';
import { t, L, lang, num, eur, sec } from './i18n.js';
import { save, store, wipe } from './save.js';
import { ICON, UI, sailTex, flagTex, sternTex } from './art.js';
import { edge, isle, JETTY } from './world.js';
import { sfx, mute } from './audio.js';
import { buy, redeem, TEST_MODE, PUBLIC_KEY } from './pay.js';
import { each, first } from './mods.js';

export const $ = id => document.getElementById(id);
export const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
export const btn = (txt, cls, fn) => { const b = el('button', 'btn ' + (cls || ''), txt); b.type = 'button'; b.onclick = () => { sfx.click(); fn?.(b); }; return b; };
export const pic = html => { const d = document.createElement('template'); d.innerHTML = html; return d.content.firstElementChild; }; // only used with our own drawings
let G, open = null, tab = 'up', ask = null;

export const rankOf = xp => { let r = RANKS[0]; for (const q of RANKS) if (xp >= q.xp) r = q; return r; };
export const isOpen = () => open;

export function initUI(game) {
  G = game; $('blog').append(pic(UI.book)); $('bmap').append(pic(UI.map)); $('bmenu').append(pic(UI.menu)); $('pclose').append(pic(UI.x)); $('pup').append(pic(UI.up)); $('pdown').append(pic(UI.down)); $('pfire').prepend(pic(UI.fire)); $('pjump').append(pic(UI.jump)); $('pcut').append(pic(UI.sword)); $('pblock').append(pic(UI.shield)); $('life').prepend(pic(UI.heart)); for (const b of $('bar').children) { b.prepend(pic(UI[b.dataset.item])); b.setAttribute('aria-label', t(b.dataset.item)); }
  document.querySelectorAll('[data-open]').forEach(b => b.onclick = () => { sfx.click(); show(b.dataset.open); }); $('pclose').onclick = () => { sfx.click(); hide(); };
  document.querySelectorAll('[data-lang]').forEach(b => b.onclick = () => { save.lang = b.dataset.lang; store(); texts(); }); $('play').onclick = () => G.start();
  $('panel').addEventListener('pointerdown', e => { if (e.target === $('panel') && open !== 'sunk' && open !== 'found') hide(); }); texts();
}
export function texts() {
  document.documentElement.lang = lang(); document.querySelectorAll('[data-t]').forEach(e => { e.textContent = t(e.dataset.t); }); document.querySelectorAll('[data-lang]').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === lang()));
  $('play').textContent = t(G.started ? 'resume' : 'play'); const s = $('ships'); s.replaceChildren();
  for (const id in SHIPS) { const d = SHIPS[id], c = el('button', 'card'); c.type = 'button'; c.setAttribute('aria-pressed', save.ship === id); c.append(el('small', '', L(d.cls)), el('h2', '', L(d.name)), el('p', '', L(d.blurb))); const st = el('div', 'stat'); ['speed', 'turn', 'power'].forEach((k, i) => { const q = el('span', '', t(k)), b = el('i'); for (let n = 0; n < 5; n++) b.append(el('u', n < d.stats[i] ? 'on' : '')); q.append(b); st.append(q); }); c.append(st); c.onclick = () => { if (save.ship === id) return; sfx.sail(); save.ship = id; store(); G.newShip(id); texts(); }; s.append(c); }
  purse(); if (open) show(open);
}
export function purse() { const c = $('coins'); c.replaceChildren(pic(UI.coin), document.createTextNode(num(save.g))); $('rank').textContent = L(rankOf(save.xp)); }
// Messages: long enough to read, one after the other, below whatever stands at the top of the screen. A warning goes first.
const line = []; let shownT = null, toastT = 0; const pit = () => open && $('panel').className === 'pit';
function under(e) { // the first free place from the top
  if (open) return innerHeight - e.offsetHeight - 14 + 'px'; const W = innerWidth, half = Math.min(e.offsetWidth, W * .88) / 2 + 8, l = W / 2 - half, r = W / 2 + half; let y = 0; if (!$('hud').hidden) for (const q of [$('top'), $('goal'), $('ship'), $('guns'), $('life'), ...$('slotR').children, $('tools')]) { const b = q.getBoundingClientRect(); if (b.height && b.width && b.top < innerHeight * .46 && b.right > l && b.left < r) y = Math.max(y, b.bottom); } return Math.max(y + 9, 60) + 'px';
}
/** Its place again: something has appeared or gone at the top of the screen. */
const toastAt = () => { if (shownT) { const e = $('toast'), y = under(e); if (y !== e.style.top) e.style.top = y; } };
function nextToast() { const e = $('toast'), t0 = performance.now(); while (line.length && !line[0].warn && t0 - line[0].at > 9000) line.shift(); if (pit()) { e.className = ''; shownT = null; if (line.length) { clearTimeout(toastT); toastT = setTimeout(nextToast, 600); } return; } const q = shownT = line.shift() || null; if (!q) { e.className = ''; return; } e.textContent = q.s; e.className = 'on' + (q.warn ? ' warn' : ''); e.style.top = under(e); q.from = t0; clearTimeout(toastT); toastT = setTimeout(nextToast, q.ms * (line.length > 1 ? .7 : 1)); }
/** Something new begins: what was waiting to be said is no longer about here. */
toast.fresh = () => { line.length = 0; shownT = null; clearTimeout(toastT); $('toast').className = ''; };
export function toast(k, warn, ...a) {
  toast.heard?.(k, warn, a); const s = t(k, ...a), q = { s, warn: !!warn, at: performance.now(), ms: Math.min(9500, Math.max(3200, 1500 + 70 * s.length)) }; if (shownT?.s === s || line.some(o => o.s === s)) return;
  if (warn) { const c = shownT; line.unshift(q); if (c && q.at - c.from < c.ms * .55) line.splice(1, 0, c); clearTimeout(toastT); nextToast(); return; } line.push(q); if (line.length > 3) { const i = line.findIndex(o => !o.warn); line.splice(i < 0 ? 0 : i, 1); } if (!shownT) nextToast();
}

export function hide() { const was = open; if (!open) return; open = null; ask = null; $('panel').hidden = true; document.body.classList.remove('shopping'); if (was === 'shop') G.applyLook(); G.closed(was); toastAt(); }
export function show(k, arg) {
  if (G?.refuse?.(k)) return; const first = open !== k; open = k; const b = $('pbody'); $('panel').hidden = false; $('panel').className = k === 'shop' ? 'side' : panels[k].cls || ''; document.body.classList.toggle('shopping', k === 'shop'); $('ptitle').textContent = t({ found: 'fFound', sunk: 'sunk' }[k] || k); $('pclose').hidden = k === 'sunk'; $('pclose').setAttribute('aria-label', t('close')); const y = b.scrollTop; b.replaceChildren(); panels[k](b, arg); b.scrollTop = first ? 0 : y; if (first) { G.opened(k); $('sheet').focus({ preventScroll: true }); }
  if (first) { const q = $('sheet'); q.style.pointerEvents = 'none'; setTimeout(() => { q.style.pointerEvents = ''; }, panels[k].wait || 300); if (shownT) pit() ? nextToast() : toastAt(); } // the finger that opened it is still on the screen
}

/** Extra tabs in the shipyard: { id, label = text key, draw(b) }. */
export const shopTabs = [];
let lastFind = null;
/** The panels: name(b, arg) fills the sheet b. Parts may add their own; the title is the text with the same name. */
export const panels = {
  help(b) {
    const o = el('ol', 'how'); for (let i = 1; i < 6; i++) o.append(el('li', '', t('h' + i))); b.append(o, el('p', 'fact', t('hStorm')), el('p', 'fact red', t('hBoard')));
    if (!G.touch) { const k = el('div', 'keys'); for (const [keys, x] of [[['W', 'A', 'S', 'D'], 'kMove'], [[t('mouse')], 'kLook'], [['E'], 'kAct'], [[t('click')], 'kHit'], [[lang() === 'nl' ? 'Spatie' : 'Space'], 'kJump'], [[t('right'), 'F'], 'kBlock'], [['1', '2'], 'kItem'], [['W', 'S'], 'kSail'], [['T'], 'kAuto'], [['M'], 'kMap'], [['L'], 'kLog']]) { const d = el('div'); keys.forEach(q => d.append(el('kbd', '', q))); d.append(el('span', '', t(x))); k.append(d); } b.append(k); }
    else { const k = el('div', 'keys'); for (const [i, x] of [['stick', 'kStick'], [UI.up, 'kMore'], [UI.down, 'kLess'], [UI.fire, 'kFire'], [UI.jump, 'kJump'], [UI.sword, 'kCut'], [UI.shield, 'kBlock'], ['AUTO', 'kAuto'], [UI.map, 'kMap'], [UI.book, 'kLog']]) { const d = el('div'), q = el('kbd', i === 'stick' ? 'kst' : i === 'AUTO' ? '' : 'kic'); if (i === 'AUTO') q.textContent = i; else if (i !== 'stick') q.append(pic(i)); d.append(q, el('span', '', t(x))); k.append(d); } b.append(k, el('p', 'note', t('kDrag'))); }
    const a = el('div', 'acts'); a.append(btn(t(G.started ? 'resume' : 'play'), 'red', () => { hide(); if (!G.started) G.start(); })); b.append(a);
  },
  menu(b) {
    const l = el('div', 'list'), line = (a, ...c) => { const d = el('div', 'line'); d.append(el('b', '', a)); const q = el('div', 'acts'); q.append(...c); d.append(q); l.append(d); };
    line(t('mSound'), btn(t(save.sound ? 'on' : 'off'), save.sound ? 'blue' : '', () => { save.sound = !save.sound; mute(!save.sound); store(); show('menu'); }));
    line(t('mLang'), ...['en', 'nl'].map(k => btn(k === 'en' ? 'English' : 'Nederlands', lang() === k ? 'blue' : '', () => { save.lang = k; store(); texts(); }))); line(t('mGfx'), ...[['auto', 'gAuto'], ['low', 'gLow'], ['high', 'gHigh']].map(([k, x]) => btn(t(x), (save.gfx || 'auto') === k ? 'blue' : '', () => { if ((save.gfx || 'auto') === k) return; save.gfx = k; save.weak = false; store(); location.reload(); }))); each('menu', line); b.append(l, el('p', 'note', t('mGfxNote')));
    const a = el('div', 'acts'); a.append(btn(t('help'), '', () => show('help')), btn(t('cabinet'), '', () => show('cabinet')), btn(t('shop'), '', () => show('shop'))); if (G.started) a.append(btn(t('mRescue'), '', () => { hide(); G.rescue(); }), btn(t('mShip'), '', () => { hide(); G.toTitle(); })); b.append(a, el('p', 'note', t('mSave')));
    const w = el('div', 'acts'); w.append(btn(t(ask === 'wipe' ? 'mSure' : 'mReset'), ask === 'wipe' ? 'red' : '', () => { if (ask !== 'wipe') { ask = 'wipe'; show('menu'); return; } G.freeze(); wipe(); location.reload(); })); b.append(w);
  },
  story(b, was) {
    const S = G.story, n = S.S?.n ?? -1, c = S.ch, box = (title, cls = '') => { const x = el('div', 'box ' + cls); x.append(el('h3', '', title)); b.append(x); return x; };
    if (n < 0) { const x = box(t('story'), 'tale'); x.append(el('p', '', t('sIntro'))); const a = el('div', 'acts'); a.append(btn(t('sBegin'), 'red', () => { S.begin(); show('story'); })); x.append(a); }
    if (was) { const x = box(`${t('sDone', CH.indexOf(was) + 1)}: ${L(was.h)}`, 'tale'); x.append(el('p', '', L(was.d)), el('p', 'pay', `+ ${num(was.pay)} ${t('guilders')}`)); if (was.fact) { const f = el('p', 'fact'); f.append(el('b', '', t('sReal') + ': '), document.createTextNode(L(was.fact))); x.append(f); } }
    if (n >= 0 && n < CH.length || was?.piece) { const r = el('div', 'torn'); r.append(tornMap(S.pieces, was?.piece)); r.append(el('p', 'note', t('sMap', S.pieces, PIECES))); b.append(r); }
    if (c) { const x = box(`${t('sChap', n + 1, CH.length)}: ${L(c.h)}`); x.append(el('p', '', L(c.p))); if (c.type === 'dig' && G.started) x.append(digMap({ isle: c.isle, ...S.S.spot })); const a = el('div', 'acts'); a.append(btn(t('sGo'), 'red', hide)); x.append(a); }
    if (S.over && !was) box(t('story'), 'tale').append(el('p', '', t('sEnd')));
    const z = box(t('sZones')); z.append(el('p', '', t('sZonesT'))); for (const q of ZONES) { const v = S.zone(q), d = el('div', 'zone' + (v.free ? ' ok' : '')), f = Math.min(v.f, q.foes), bar = el('i'), u = el('u'); u.style.width = (f + v.k.length) / (q.foes + q.forts.length) * 100 + '%'; bar.append(u); d.append(el('b', '', L(q.name)), bar, el('span', '', v.free ? t('sFree') : t('sZoneN', f, q.foes) + (q.forts.length ? ', ' + t('sZoneK', v.k.length, q.forts.length) : ''))); z.append(d); }
    if (n > 0) { const l = box(t('sPast')); CH.slice(0, n).forEach((q, i) => { const e = el('details'); e.append(el('summary', '', `${i + 1}. ${L(q.h)}`), el('p', '', L(q.d))); if (q.fact) { const f = el('p', 'fact'); f.append(el('b', '', t('sReal') + ': '), document.createTextNode(L(q.fact))); e.append(f); } l.append(e); }); }
    b.append(el('p', 'note', t('sFiction')));
  },
  voyages(b) {
    if (!G.story.over) { const S = G.story, c = S.ch, x = el('div', 'box tale'); x.append(el('h3', '', c ? `${t('sChap', S.S.n + 1, CH.length)}: ${L(c.h)}` : t('story')), el('p', '', c ? L(c.p) : t('sIntro'))); const a = el('div', 'acts'); a.append(c ? btn(t('sLog'), '', () => show('story')) : btn(t('sBegin'), 'red', () => { S.begin(); show('story'); })); x.append(a); b.append(x); }
    each('voyages', b); if (G.voyage) { const v = G.voyage, x = el('div', 'box'); x.append(el('h3', '', t('vActive')), el('p', '', vText(v))); const a = el('div', 'acts'); a.append(btn(t('vDrop'), '', () => { G.dropVoyage(); show('voyages'); })); x.append(a); b.append(x); if (v.digs) b.append(digMaps(v)); return; }
    b.append(el('p', '', t('vIntro'))); const r = el('div', 'row'); for (const v of G.offers()) { const x = el('div', 'box'); if (v.digs) x.append(digMap(v.digs[0], 300)); else x.append(chart(300, 200, v.foe.isle)); x.append(el('h3', '', t({ 1: 'vDig1', 3: 'vDig3' }[v.digs?.length] || 'vHunt')), el('p', '', vText(v)), el('p', 'pay', v.digs ? `${t('vReward')}: ${num(v.lo)}+ ${t('guilders')} ${t('perFind')}` : `${t('vReward')}: ${num(v.pay)} ${t('guilders')}`), btn(t('vTake'), 'red', () => { G.takeVoyage(v); hide(); })); r.append(x); } b.append(r);
  },
  found(b, f) { if (f) lastFind = f; b.append(findBig(lastFind)); const a = el('div', 'acts'); a.append(btn(t('fCarry'), 'red', hide)); b.append(a, el('p', 'note', t('fReal'))); },
  cabinet(b, res) {
    if (res?.length) { const s = res.reduce((a, r) => a + r.pay, 0), x = el('div', 'box'); x.append(el('h3', '', `${t('cPaid')}: ${num(s)} ${t('guilders')}`)); const g = el('div', 'finds'); res.forEach(r => g.append(findSmall(r.f))); x.append(g); b.append(x); } else if (res) b.append(el('p', '', t('cNothing')));
    each('cabinet', b, res); b.append(el('p', '', t('cIntro', Object.keys(save.finds).length, FINDS.length))); const g = el('div', 'finds'); for (const f of FINDS) g.append(save.finds[f.id] ? findSmall(f, () => { lastFind = f; b.replaceChildren(findBig(f)); const a = el('div', 'acts'); a.append(btn(t('cabinet'), '', () => show('cabinet'))); b.append(a, el('p', 'note', t('fReal'))); b.scrollTop = 0; }) : unknown(f)); b.append(g);
  },
  sunk(b) { b.append(el('p', '', t('sunkText'))); const a = el('div', 'acts'); a.append(btn(t('sunkGo'), 'red', () => { G.respawn(); hide(); })); b.append(a); },
  map(b) { const m = el('div', 'map'); m.append(chart(1000, 640)); b.append(m); if (G.voyage?.digs) b.append(digMaps(G.voyage)); b.append(el('p', 'note', t('mapNote'))); },
  shop(b) {
    if (ask === 'code') { const x = el('div', 'box'), i = el('textarea', 'code'), m = el('p', 'pay'); i.rows = 4; i.spellcheck = false; const a = el('div', 'acts'); a.append(btn(t('pCodeOk'), 'red', async () => { const id = await redeem(i.value), s = SETS.find(q => q.id === id); if (!s) { m.textContent = t('pCodeBad'); return; } grant(s); ask = null; show('shop'); }), btn(t('pNo'), '', () => { ask = null; show('shop'); })); x.append(el('h3', '', t('pCode')), el('p', '', t('pCodeT')), i, m, a); b.append(x); return; }
    if (ask && ask !== 'wipe') { const s = ask, x = el('div', 'box'); x.append(el('h3', '', t('pTitle')), el('p', '', `${L(s.name)}: ${eur(s.eur)}`), el('p', '', t(TEST_MODE ? 'pText' : 'pTextL'))); const a = el('div', 'acts'); a.append(btn(t('pGo'), 'red', async q => { q.disabled = true; try { const r = await buy(s); if (r.ok) grant(s); ask = r.code ? 'code' : null; } catch { ask = null; toast('pFail', true); } show('shop'); }), btn(t('pNo'), '', () => { ask = null; show('shop'); })); x.append(a); b.append(x); return; }
    if (tab === 'up' && !shopTabs.some(q => q.id === 'up')) tab = 'sets'; const w = el('div', 'tabs'); for (const [k, x] of [...shopTabs.map(q => [q.id, q.label]), ['sets', 'sSets'], ['sail', 'sSail'], ['paint', 'sPaint'], ['stern', 'sStern'], ['flag', 'sFlag']]) { const q = el('button', '', t(x)); q.type = 'button'; q.setAttribute('aria-pressed', tab === k); q.onclick = () => { tab = k; G.applyLook(); show('shop'); }; w.append(q); } b.append(w);
    const own = shopTabs.find(q => q.id === tab); if (own) { own.draw(b); return; }
    if (tab === 'sets') for (const s of SETS) { const x = el('div', 'set'); x.style.setProperty('--c', s.col); x.append(el('h3', '', L(s.name)), el('p', '', L(s.text))); const a = el('div', 'acts'), own = save.sets.includes(s.id); a.append(btn(t(own ? 'sUse' : 'sTry'), '', () => { if (own) { Object.assign(save.equip, s.items); store(); } G.applyLook({ ...save.equip, ...s.items }); })); if (own) a.append(el('span', '', t('sOwned'))); else a.append(btn(`${t('sBuy')} ${eur(s.eur)}`, '', () => { ask = s; G.applyLook({ ...save.equip, ...s.items }); show('shop'); })); x.append(a); b.append(x); }
    else { const g = el('div', 'items'); for (const i of COSMETICS[tab]) { const key = `${tab}:${i.id}`, own = save.owned.includes(key), on = save.equip[tab] === i.id, x = el('div', 'it' + (on ? ' on' : '')), set = SETS.find(s => s.id === i.set); const im = document.createElement(tab === 'paint' ? 'i' : 'img'); if (tab === 'paint') im.style.background = `linear-gradient(${i.c[0]} 62%,${i.c[1]} 62% 78%,#a3703f 78%)`; else { im.alt = ''; im.src = thumb(tab, i.id); } im.onclick = () => G.applyLook({ ...save.equip, [tab]: i.id }); const d = el('div'); d.append(el('b', '', L(i)), el('small', '', on ? t('sUsed') : own ? t('sOwned') : set ? t('sInSet', L(set.name)) : i.story ? t('sStory') : `${num(i.g)} ${t('guilders')}`)); x.append(im, d);
      if (on) x.append(el('span')); else if (own) x.append(btn(t('sUse'), '', () => { save.equip[tab] = i.id; store(); G.applyLook(); show('shop'); })); else if (set || i.story) x.append(btn(t('sTry'), '', () => G.applyLook({ ...save.equip, [tab]: i.id }))); else x.append(btn(t('sBuy'), 'red', () => { if (save.g < i.g) { toast('tNoMoney', true); G.applyLook({ ...save.equip, [tab]: i.id }); return; } save.g -= i.g; save.owned.push(key); save.equip[tab] = i.id; store(); purse(); sfx.coin(); G.applyLook(); show('shop'); })); g.append(x); } b.append(g); }
    if (tab === 'sets' && PUBLIC_KEY) { const a = el('div', 'acts'); a.append(btn(t('pCode'), '', () => { ask = 'code'; show('shop'); })); b.append(a); } b.append(el('p', 'note', t('sNote')));
  }
};
function grant(s) { if (!save.sets.includes(s.id)) save.sets.push(s.id); for (const k in s.items) { const q = `${k}:${s.items[k]}`; if (!save.owned.includes(q)) save.owned.push(q); } Object.assign(save.equip, s.items); store(); G.applyLook(); sfx.find(); toast('tNewSet', false, L(s.name)); }
const thumbs = {}; function thumb(k, id) { return thumbs[k + id] ||= (() => { const s = { sail: () => sailTex(id, true), flag: () => flagTex(id), stern: () => sternTex(id, COSMETICS.paint.find(p => p.id === (['delft', 'tulip'].includes(id) ? id : id === 'provinces' ? 'gold' : 'green')).c) }[k]().image, c = document.createElement('canvas'); c.width = c.height = 116; const g = c.getContext('2d'), q = k === 'stern' ? [s.width * .22, 0, s.height, s.height] : k === 'flag' ? [s.width * .17, 0, s.height, s.height] : [0, 0, s.width, s.height]; g.drawImage(s, ...q, 0, 0, 116, 116); return c.toDataURL(); })(); }
const tag = f => { const e = el('span', 'tag', L(RARITY[f.r])); e.style.setProperty('--c', RARITY[f.r].col); return e; };
export function findSmall(f, fn) { const c = el(fn ? 'button' : 'div', 'f'); c.append(pic(ICON[f.id]), el('b', '', L(f.name)), el('span', '', f.year)); if (fn) c.onclick = () => { sfx.click(); fn(); }; return c; }
function unknown(f) { const c = el('div', 'f no'); c.append(pic(ICON[f.id]), el('b', '', '?'), el('span', '', t('cUnknown'))); return c; }
export function findBig(f) { const x = el('div', 'big'), d = el('div'); d.append(tag(f), el('h3', '', L(f.name)), el('p', 'pay', f.year), el('p', '', L(f.fact))); x.append(first('picture', f) || pic(ICON[f.id]), d); return x; }
export const vText = v => v.digs ? (v.digs.length > 1 ? t('vDig3t', v.digs.map(d => isle(d.isle).name).join(', ')) : t('vDig1t', isle(v.digs[0].isle).name)) : t('vHuntt', v.foe.name, isle(v.foe.isle).name);

// ---------- charts ----------
const outline = (i, k = 1) => { const p = []; for (let a = 0; a < 72; a++) { const q = a / 72 * 6.283; let r = 1, x, z; for (let n = 0; n < 4; n++) { const u = Math.cos(q) * i.rx * r, v = Math.sin(q) * i.rz * r; x = i.x + u * i.c - v * i.s; z = i.z + u * i.s + v * i.c; r *= k / edge(i, x, z); } p.push([x, z]); } return p; };
const paper = (g, w, h) => { g.fillStyle = '#ecdcb4'; g.fillRect(0, 0, w, h); for (let i = 0; i < w * h / 900; i++) { g.fillStyle = `rgba(110,75,30,${Math.random() * .05})`; g.beginPath(); g.arc(Math.random() * w, Math.random() * h, Math.random() * 26, 0, 7); g.fill(); } };
const path = (g, p, f) => { g.beginPath(); p.forEach(q => g.lineTo(...f(...q))); g.closePath(); };
const xMark = (g, x, y, s) => { g.strokeStyle = '#c4261a'; g.lineWidth = s * .42; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - s, y - s); g.lineTo(x + s, y + s); g.moveTo(x + s, y - s); g.lineTo(x - s, y + s); g.stroke(); };
function chart(w, h, focus) {
  const c = el('canvas'); c.width = w * 2; c.height = h * 2; const g = c.getContext('2d'); g.scale(2, 2); paper(g, w, h); const B = focus ? (() => { const i = isle(focus); return { x: i.x, z: i.z, s: w / 700 }; })() : { x: 170, z: 165, s: Math.min(w / 2400, h / 2290) }, f = (x, z) => [w / 2 + (x - B.x) * B.s, h / 2 + (z - B.z) * B.s], big = !focus;
  const [ox, oy] = f(-1010, 730), O = focus ? [w * .85, h * .85] : [w * .87, h * .80]; g.strokeStyle = 'rgba(120,80,30,.20)'; g.lineWidth = 1; for (let i = 0; i < 32; i++) { const a = i / 32 * 6.283; g.beginPath(); g.moveTo(...O); g.lineTo(O[0] + Math.cos(a) * 2000, O[1] + Math.sin(a) * 2000); g.stroke(); }
  for (const i of ISLANDS) { for (const [k, a] of [[1.5, .10], [1.25, .18]]) { path(g, outline(i, k), f); g.fillStyle = `rgba(70,120,130,${a})`; g.fill(); } path(g, outline(i), f); g.fillStyle = i.main ? '#cdc48d' : '#d9c58c'; g.fill(); g.strokeStyle = '#4a3216'; g.lineWidth = big ? 1.6 : 2; g.stroke(); g.fillStyle = '#3a2510'; g.font = `400 ${big ? 17 : 15}px "Alfa Slab One",Georgia,serif`; g.textAlign = 'center'; if (i.main) { const [x, y] = f(-960, 560); g.textAlign = 'right'; g.fillText(i.name, x - 8, y - 14); g.fillStyle = '#a3271a'; for (let k = 0; k < 9; k++) g.fillRect(x - 6 - (k % 3) * 9, y - 6 + (k / 3 | 0) * 10, 7, 7); g.fillStyle = '#3a2510'; if (big) { g.save(); g.globalAlpha = .75; g.font = '400 24px "Alfa Slab One",Georgia,serif'; g.textAlign = 'left'; const [u, v] = f(-1000, 930); g.fillText('HOLLAND', Math.max(24, u - 60), v); g.restore(); } g.textAlign = 'center'; continue; } const [x, y] = f(i.x, i.z + Math.max(i.rz, i.rx * Math.abs(i.s) + i.rz * Math.abs(i.c)) + (big ? 44 : 24)); g.fillText(i.name, x, y + 8); }
  if (big) { const R = 52; for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283 - 1.5708, r = i % 4 === 0 ? R : i % 2 ? R * .45 : R * .7, d = .2; for (const s of [1, -1]) { g.fillStyle = s > 0 ? '#1f3f5c' : '#c23b22'; g.beginPath(); g.moveTo(...O); g.lineTo(O[0] + Math.cos(a + s * d) * R * .28, O[1] + Math.sin(a + s * d) * R * .28); g.lineTo(O[0] + Math.cos(a) * r, O[1] + Math.sin(a) * r); g.fill(); } } g.fillStyle = '#3a2510'; g.fillText('N', O[0], O[1] - R - 9);
    for (const d of G.voyage?.digs || []) if (!d.done) xMark(g, ...f(isle(d.isle).x, isle(d.isle).z), 9); for (const z of ZONES) if (G.story?.zone(z).free) for (const id of z.isles) { const i = isle(id), [x, y] = f(i.x, i.z); g.fillStyle = '#4a3216'; g.fillRect(x - 1, y - 24, 2.4, 24); ['#c8372a', '#f4efe2', '#2d5fa8'].forEach((c, k) => { g.fillStyle = c; g.fillRect(x + 1.4, y - 24 + k * 4.4, 18, 4.4); }); }
    each('chart', g, f, w / 560); const st = G.story?.spot; if (st) { const [x, y] = f(st.x, st.z); g.strokeStyle = '#1a1714'; if (st.r) { g.setLineDash([7, 6]); g.lineWidth = 2.5; g.beginPath(); g.arc(x, y, st.r * B.s, 0, 7); g.stroke(); g.setLineDash([]); } g.fillStyle = '#f0b83a'; g.lineWidth = 2.2; g.beginPath(); for (let i = 0; i < 10; i++) { const a = i * .6283 - 1.5708, r = i % 2 ? 6 : 14; g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke(); }
    if (G.voyage?.foe && !G.voyage.foe.done) { const [x, y] = f(...G.voyage.foe.at); g.strokeStyle = '#1a1714'; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 15, 0, 7); g.stroke(); xMark(g, x, y, 6); }
    const s = G.me; if (s) { const [x, y] = f(s.x, s.z); g.save(); g.translate(x, y); g.rotate(Math.PI - s.yaw); g.fillStyle = '#d9361f'; g.strokeStyle = '#1a1714'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(0, -15); g.quadraticCurveTo(9, -4, 6, 11); g.lineTo(-6, 11); g.quadraticCurveTo(-9, -4, 0, -15); g.fill(); g.stroke(); g.restore(); g.fillStyle = '#1a1714'; g.font = '800 14px Figtree,sans-serif'; g.fillText(t('ship'), x, y - 21); }
    g.strokeStyle = '#4a3216'; g.lineWidth = 3; g.strokeRect(9, 9, w - 18, h - 18); g.lineWidth = 1; g.strokeRect(15, 15, w - 30, h - 30); }
  return c;
}
function digMap(d, w = 220) { const i = isle(d.isle), h = w * .8, c = el('canvas'); c.width = w * 2; c.height = h * 2; const g = c.getContext('2d'); g.scale(2, 2); paper(g, w, h); const o = outline(i, 1.12), xs = o.map(p => p[0]), zs = o.map(p => p[1]), a = Math.min(...xs), b = Math.max(...xs), e = Math.min(...zs), q = Math.max(...zs), s = Math.min((w - 24) / (b - a), (h - 44) / (q - e)), f = (x, z) => [w / 2 + (x - (a + b) / 2) * s, h / 2 + 11 + (z - (e + q) / 2) * s]; path(g, outline(i, 1.12), f); g.fillStyle = 'rgba(70,120,130,.2)'; g.fill(); path(g, outline(i), f); g.fillStyle = '#d9c58c'; g.fill(); g.strokeStyle = '#4a3216'; g.lineWidth = 2; g.stroke(); for (const k of [.72, .45]) { path(g, outline(i, k), f); g.strokeStyle = 'rgba(74,50,22,.35)'; g.lineWidth = 1.2; g.setLineDash([4, 4]); g.stroke(); } g.setLineDash([]); g.fillStyle = '#3a2510'; g.font = '400 16px "Alfa Slab One",Georgia,serif'; g.textAlign = 'center'; g.fillText(i.name, w / 2, 22); xMark(g, ...f(d.x, d.z), 7); if (d.done) { g.fillStyle = '#ecdcb4aa'; g.fillRect(0, 0, w, h); }
  const p = G.where?.(); if (p && edge(i, p.x, p.z) < 1.9) { const [x, y] = f(p.x, p.z); g.fillStyle = '#2d6cb5'; g.strokeStyle = '#fff'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#1a1714'; g.font = '800 13px Figtree,sans-serif'; g.fillText(t('here'), x, y - 10); } return c; }
const nearD = (x, y, f) => Math.min(...[...ISLANDS.map(i => [i.x, i.z]), [WRECK.x, WRECK.z], [880, 120]].map(p => { const [a, b] = f(...p); return Math.hypot(a - x, b - y); }));
/** The skipper's chart, torn in five. The last pieces are still missing; fresh = the piece that was just found. */
function tornMap(n, fresh) {
  const w = 720, h = 250, c = el('canvas'); c.width = w * 2; c.height = h * 2; const g = c.getContext('2d'); g.scale(2, 2); const src = document.createElement('canvas'); src.width = c.width; src.height = c.height; const q = src.getContext('2d'); q.scale(2, 2); paper(q, w, h); const s = w / 1560, f = (x, z) => [w / 2 + (x - 660) * s, h / 2 + (z - 20) * s];
  q.fillStyle = 'rgba(74,50,22,.5)'; q.font = '11px Georgia,serif'; q.textAlign = 'center'; for (let i = 0; i < 46; i++) { const x = (i * 97.3) % w, y = (i * 61.7 + (i % 5) * 13) % h; if (nearD(x, y, f) > 26) q.fillText(2 + (i * 5) % 17, x, y); } // depths in fathoms
  for (const i of ISLANDS) { if (i.main) continue; for (const [k, a] of [[1.4, .12], [1, 1]]) { path(q, outline(i, k), f); q.fillStyle = k > 1 ? `rgba(70,120,130,${a})` : '#d3bf86'; q.fill(); } q.strokeStyle = '#4a3216'; q.lineWidth = 1.8; q.stroke(); q.fillStyle = '#3a2510'; q.font = '400 13px "Alfa Slab One",Georgia,serif'; q.textAlign = 'center'; q.fillText(i.name, ...f(i.x, i.z + i.rz + 42)); }
  q.setLineDash([6, 6]); q.strokeStyle = '#a3271a'; q.lineWidth = 2.4; q.beginPath(); [[-110, 130], [90, 225], [300, 240], [520, 215], [720, 245], [WRECK.x, WRECK.z]].forEach(p => q.lineTo(...f(...p))); q.stroke(); q.setLineDash([]); xMark(q, ...f(WRECK.x, WRECK.z), 9); q.fillStyle = '#3a2510'; q.font = 'italic 14px Georgia,serif'; q.fillText('Middelgronden', ...f(880, 120));
  const edgeX = i => i === 0 || i === PIECES ? null : k => i * w / PIECES + Math.sin(k * 1.9 + i * 4) * 7 + Math.sin(k * .7 + i) * 9, side = (i, y, d) => { const e = edgeX(i); return (e ? e(y / 14) : i ? w - 3 : 3) + d; };
  for (let i = 0; i < PIECES; i++) { g.beginPath(); for (let y = 4; y <= h - 4; y += 7) g.lineTo(side(i, y, 3), y); for (let y = h - 4; y >= 4; y -= 7) g.lineTo(side(i + 1, y, -3), y); g.closePath(); if (i < n) { g.save(); g.shadowColor = i + 1 === fresh ? '#f0b83a' : 'rgba(30,18,6,.55)'; g.shadowBlur = i + 1 === fresh ? 26 : 9; g.shadowOffsetY = 3; g.fillStyle = '#e8d7ac'; g.fill(); g.restore(); g.save(); g.clip(); g.drawImage(src, 0, 0, w, h); g.restore(); g.strokeStyle = 'rgba(90,60,24,.7)'; g.lineWidth = 1.4; g.stroke(); } else { g.fillStyle = 'rgba(60,40,20,.10)'; g.fill(); g.setLineDash([5, 6]); g.strokeStyle = 'rgba(60,40,20,.45)'; g.lineWidth = 1.5; g.stroke(); g.setLineDash([]); g.fillStyle = 'rgba(60,40,20,.45)'; g.font = '400 34px "Alfa Slab One",Georgia,serif'; g.textAlign = 'center'; g.fillText('?', (i + .5) * w / PIECES, h / 2 + 12); } }
  return c;
}
function digMaps(v) { const r = el('div', 'digs'); v.digs.forEach(d => r.append(digMap(d))); return r; }

// ---------- HUD ----------
const side = (id, k, g, on) => { // one row of cannons: each bar fills up while that gun is being loaded
  const e = $(id); e.className = 'side' + (on ? ' on' : '') + (g.t > 0 ? '' : ' ok'); e.children[0].textContent = t(k); e.children[2].textContent = g.t > 0 ? sec(g.t) : t('ready'); const b = e.children[1]; while (b.children.length < g.bars.length) b.append(el('i')); while (b.children.length > g.bars.length) b.lastChild.remove(); g.bars.forEach((p, i) => b.children[i].style.setProperty('--p', p * 100 + '%'));
};
function guns(g, helm) {
  $('guns').hidden = !g.show; if (g.show) { side('gport', 'port', g[1], helm && g.look > 0); side('gstar', 'star', g[-1], helm && g.look < 0); }
  const r = g.gun || (helm ? { t: g[g.look].t, p: Math.min(...g[g.look].bars) } : null), wait = r && r.t > 0; $('pfire').style.setProperty('--p', (r ? r.p : 1) * 360 + 'deg'); $('pfire').classList.toggle('wait', !!wait); $('ptime').textContent = wait ? Math.ceil(r.t) : '';
  $('ring').hidden = !g.gun || g.gun.t <= 0; if (g.gun?.t > 0) { $('ringarc').style.strokeDashoffset = 100 - g.gun.p * 100; $('ringtxt').textContent = `${t('reload')} ${sec(g.gun.t)}`; }
}
// ----- the round instrument: your ship, where the wind comes from, and in red where you can hardly sail -----
const NS = 'http://www.w3.org/2000/svg', polar = (r, d) => { const a = d * Math.PI / 180; return [Math.sin(a) * r, -Math.cos(a) * r]; };
{ const g = $('ticks'); for (let d = 0; d < 360; d += 7.5) { const big = d % 30 === 0, l = document.createElementNS(NS, 'line'), [x1, y1] = polar(43.5, d), [x2, y2] = polar(big ? 37.5 : 40.5, d); for (const [k, v] of Object.entries({ x1, y1, x2, y2 })) l.setAttribute(k, v.toFixed(2)); if (big) l.setAttribute('class', 'b'); g.append(l); } for (let d = 90; d < 360; d += 90) { const p = document.createElementNS(NS, 'path'); p.setAttribute('d', 'M-2.4-39 2.4-39 0-31z'); p.setAttribute('transform', `rotate(${d})`); g.append(p); } const [a, b] = polar(43.5, -38), [c, d] = polar(43.5, 38); $('nogo').setAttribute('d', `M${a.toFixed(2)} ${b.toFixed(2)}A43.5 43.5 0 0 1 ${c.toFixed(2)} ${d.toFixed(2)}`); }
let shownKn = 0;
function dial(s) {
  $('windarrow').setAttribute('transform', `rotate(${s.wind + 180})`); $('nogo').setAttribute('transform', `rotate(${s.wind + 180})`); $('trail').style.opacity = Math.min(1, s.kn / 5); shownKn += (s.kn - shownKn) * .35; const f = n => sec(n).slice(0, -2);
  $('knots').textContent = f(Math.max(0, shownKn)); $('windkn').textContent = Math.round(s.windKn); $('sailpc').textContent = Math.round(s.sail * 100) + '%'; const a = $('auto'); a.setAttribute('aria-pressed', s.auto); $('ship').hidden = !s.sea; $('rowwater').hidden = !(s.water > .005 || s.leaks);
  $('bar').hidden = !s.item; if (s.item) for (const b of $('bar').children) b.setAttribute('aria-pressed', b.dataset.item === s.item); $('pjump').hidden = !s.jump; $('pcut').hidden = !s.item; $('pblock').hidden = !s.fight; $('life').hidden = !(s.fight || s.hp < 99.5); $('lifebar').style.width = Math.max(0, s.hp) + '%'; $('life').className = s.hp < 35 ? 'low' : '';
}
const cc = $('compass').getContext('2d');
export function hud(s) {
  const w = 720, h = 84, W = 2.1; cc.clearRect(0, 0, w, h); cc.fillStyle = 'rgba(13,48,56,.72)'; cc.beginPath(); cc.roundRect(0, 12, w, 54, 14); cc.fill(); const px = b => { let d = b - s.bearing; d = Math.atan2(Math.sin(d), Math.cos(d)); return Math.abs(d) < W / 2 ? w / 2 + d / W * w : null; }; cc.textAlign = 'center'; const names = lang() === 'nl' ? ['N', 'NO', 'O', 'ZO', 'Z', 'ZW', 'W', 'NW'] : ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
  for (let i = 0; i < 48; i++) { const x = px(i / 48 * 6.2832); if (x == null || x < 14 || x > w - 14) continue; cc.fillStyle = '#fff'; if (i % 6 === 0) { cc.font = `400 ${i % 12 ? 21 : 30}px "Alfa Slab One",serif`; cc.fillText(names[i / 6], x, 50); } else cc.fillRect(x - 1, 34, 2, i % 3 ? 7 : 13); }
  for (const m of s.marks) { let x = px(m.b); if (x == null) { const d = Math.atan2(Math.sin(m.b - s.bearing), Math.cos(m.b - s.bearing)); x = d < 0 ? 16 : w - 16; } x = Math.max(16, Math.min(w - 16, x)); cc.fillStyle = m.c; cc.strokeStyle = '#1a1714'; cc.lineWidth = 4; cc.beginPath(); cc.moveTo(x, 62); cc.lineTo(x - 12, 82); cc.lineTo(x + 12, 82); cc.closePath(); cc.stroke(); cc.fill(); }
  cc.fillStyle = '#f0b83a'; cc.fillRect(w / 2 - 2, 6, 4, 14);
  $('goal').textContent = s.goal + (s.dist ? ` (${s.dist}\u00a0m)` : ''); dial(s);
  $('waterbar').style.width = s.water * 100 + '%'; $('rowwater').className = s.water > .35 || s.leaks ? 'bad' : ''; $('shot').textContent = s.shot; $('hold').textContent = s.hold; $('rowhold').hidden = !s.hold; $('cross').className = s.aim ? 'aim' : ''; $('cross').hidden = s.helm;
  $('act2').hidden = !s.act2; if (s.act2) $('act2').lastElementChild.textContent = s.act2; const a = $('act'); a.hidden = !s.act; if (s.act) { $('acttxt').textContent = s.act; $('actbar').style.width = (s.prog || 0) * 100 + '%'; } $('pup').hidden = $('pdown').hidden = !(s.helm || s.deep); $('pfire').hidden = !(s.helm || s.aim); guns(s.guns, s.helm); toastAt();
}
