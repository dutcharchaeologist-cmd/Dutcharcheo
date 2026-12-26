// Practical things: a test report (how well does it run on this device), and taking your progress along to another device.
import { around, full } from '../host.js';
const errors = new Map(); let t0 = 0;
const note = m => { m = String(m || 'unknown').slice(0, 240); if (/ResizeObserver|Script error\.?$/.test(m)) return; errors.set(m, (errors.get(m) || 0) + 1); if (errors.size > 24) errors.delete(errors.keys().next().value); };
addEventListener('error', e => { if (e.message) note(`${e.message} @${(e.filename || '').split('/').pop()}:${e.lineno}`); }); addEventListener('unhandledrejection', e => note('promise: ' + (e.reason?.message || e.reason)));

const b64 = a => { let s = ''; for (let i = 0; i < a.length; i += 8192) s += String.fromCharCode(...a.subarray(i, i + 8192)); return btoa(s).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, ''); }, un64 = s => Uint8Array.from(atob(s.replaceAll('-', '+').replaceAll('_', '/')), c => c.charCodeAt(0));
const squeeze = async (a, C) => new Uint8Array(await new Response(new Blob([a]).stream().pipeThrough(new C('deflate-raw'))).arrayBuffer()), sum = a => { let h = 2166136261; for (const x of a) h = Math.imul(h ^ x, 16777619); return (h >>> 0).toString(36).padStart(7, '0'); };
/** The whole save as text: KAPER1.<compressed>.<check>. */
export async function pack(save) { const a = await squeeze(new TextEncoder().encode(JSON.stringify(save)), CompressionStream); return `KAPER1.${b64(a)}.${sum(a)}`; }
/** And back. Throws when something is missing; only plain values of the right kind come through. */
export async function unpack(text, SHIPS) {
  const m = /KAPER1\.([\w-]+)\.([0-9a-z]{7})/.exec(text.replace(/\s+/g, '')); if (!m) throw new Error('no code'); const a = un64(m[1]); if (sum(a) !== m[2]) throw new Error('incomplete'); const s = JSON.parse(new TextDecoder().decode(await squeeze(a, DecompressionStream)));
  const num = (v, d) => Number.isFinite(v) ? Math.max(0, Math.min(1e7, v)) : d, strs = v => Array.isArray(v) ? v.filter(x => typeof x === 'string' && x.length < 40).slice(0, 200) : []; if (!s || typeof s !== 'object' || Array.isArray(s)) throw new Error('no save');
  s.g = num(s.g, 0); s.xp = num(s.xp, 0); s.finds = s.finds && typeof s.finds === 'object' ? s.finds : {}; if (!SHIPS[s.ship]) s.ship = 'jacht'; s.owned = strs(s.owned); s.sets = strs(s.sets); if (!s.equip || typeof s.equip !== 'object') delete s.equip; s.lang = s.lang === 'nl' ? 'nl' : 'en'; delete s.__proto__; return s;
}

export default g => {
  const { el, btn, t, num, save } = g; let run = null, last = null, chip = null, seen = null;
  const copy = async (box, b) => { let ok = false; try { await navigator.clipboard.writeText(box.value); ok = true; } catch { box.focus(); box.select(); try { ok = document.execCommand('copy'); } catch { /* the player can copy by hand */ } } b.textContent = t(ok ? 'svCopied' : 'svByHand'); };
  const area = (v, ro) => { const x = el('textarea', 'svt'); x.value = v; x.readOnly = !!ro; x.spellcheck = false; x.rows = ro ? 9 : 5; x.setAttribute('autocapitalize', 'off'); if (ro) x.onclick = () => x.select(); return x; };
  function gpu() { try { const c = g.R.getContext(), e = c.getExtension('WEBGL_debug_renderer_info'); return c.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : c.RENDERER); } catch { return '?'; } }
  /** Counts the real time between frames for twelve seconds while you play. */
  function measure() { g.hide(); run = { t: 0, f: [], from: performance.now() }; chip ||= el('div', 'chip'); document.getElementById('slotR').append(chip); let p = 0; const tick = n => { if (!run) return; if (p) run.f.push(n - p); p = n; const s = (n - run.from) / 1000; chip.textContent = t('svBusy', Math.max(0, Math.ceil(12 - s))); if (s < 12) requestAnimationFrame(tick); else { const f = run.f.slice(3).sort((a, b) => a - b); run = null; chip.remove(); last = report(f); g.show('report'); } }; requestAnimationFrame(tick); }
  function report(f) {
    const n = Math.max(1, f.length), avg = f.reduce((s, x) => s + x, 0) / n, slow = f[Math.floor(n * .95)] || avg, fps = 1000 / avg, I = g.R.info, gl = g.R.getDrawingBufferSize(new g.THREE.Vector2()), mb = performance.getEntriesByType?.('resource').reduce((s, r) => s + (r.transferSize || r.encodedBodySize || 0), 0) / 1e6;
    const word = fps >= 45 ? 'svFine' : fps >= 27 ? 'svOk' : 'svSlow', d = new Date();
    const L = ['KAPER', `${d.toISOString().slice(0, 16).replace('T', ' ')} UTC`, `${fps.toFixed(0)} frames/s, slowest 5%: ${(1000 / slow).toFixed(0)}`, `${gl.x}x${gl.y} (screen ${screen.width}x${screen.height} @${devicePixelRatio}), quality ${save.gfx}/${g.quality ? 'high' : 'low'}`, `GPU ${gpu()}`, `${navigator.userAgent}`, `cores ${navigator.hardwareConcurrency || '?'}, memory ${navigator.deviceMemory || '?'} GB, touch ${g.touch ? 'yes' : 'no'}`, `started in ${(t0 / 1000).toFixed(1)} s, ${mb ? mb.toFixed(0) + ' MB loaded' : ''}`, `drawn: ${I.render.calls} calls, ${(I.render.triangles / 1000).toFixed(0)}k triangles, ${I.memory.textures} textures`, `where: ${g.inside?.id || g.mode}, ship ${save.ship}, storm ${g.env.storm.toFixed(1)}, night ${g.env.night.toFixed(1)}`, `parts: ${Object.keys(g.mods).join(' ')}`];
    if (g.broken.length) L.push('SWITCHED OFF: ' + g.broken.join(' | ')); L.push(errors.size ? 'ERRORS:' : 'no errors', ...[...errors].map(([m, c]) => `${c}x ${m}`)); return { word, fps, text: L.join('\n') };
  }
  g.panels.report = b => {
    b.append(el('p', '', t(last ? last.word : 'svIntro', last ? last.fps.toFixed(0) : 0))); const a = el('div', 'acts'); if (last) { const x = area(last.text, true), c = btn(t('svCopy'), 'red', () => copy(x, c)); b.append(x); a.append(c); if (last.word !== 'svFine' && save.gfx !== 'low') a.append(btn(t('svLow'), '', () => { save.gfx = 'low'; g.keep(); location.reload(); })); }
    if (last) a.append(around('comment', btn(t('svComment'), 'blue'))); a.append(btn(t(last ? 'svAgain' : 'svStart'), last ? '' : 'red', measure)); b.append(a, el('p', 'note', t('svNote')));
  };
  g.panels.move = b => {
    b.append(el('p', '', t('svMove'))); const x = el('div', 'box'); x.append(el('h3', '', t('svOut')), el('p', '', t('svOutT'))); const o = area('', true); o.hidden = true; const m = btn(t('svMake'), 'red', async () => { if (o.hidden) { o.value = await pack(save); o.hidden = false; m.textContent = t('svCopy'); } else copy(o, m); }); x.append(o, m); b.append(x);
    const y = el('div', 'box'), i = area(''), msg = el('p', 'pay'); i.placeholder = 'KAPER1...'; seen = null; const k = btn(t('svRead'), 'red', async () => { if (seen) { for (const q in save) delete save[q]; Object.assign(save, seen); g.store(); g.G.freeze(); location.reload(); return; } try { const s = await unpack(i.value, g.SHIPS); seen = s; msg.textContent = t('svFound', num(s.g), Object.keys(s.finds).length, g.L(g.SHIPS[s.ship].name)); k.textContent = t('svYes'); } catch { msg.textContent = t('svBad'); } }); i.oninput = () => { seen = null; msg.textContent = ''; k.textContent = t('svRead'); };
    y.append(el('h3', '', t('svIn')), el('p', '', t('svInT')), i, msg, k); b.append(y);
  };
  for (const e of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(e, () => { if (g.isOpen() === 'menu') g.show('menu'); });
  return {
    texts: {
      svFull: ['Full screen', 'Volledig scherm'], svShare: ['Show it to a friend', 'Laat het een vriend zien'], svShareB: ['Share', 'Delen'], svComment: ['Leave a comment here', 'Zet een reactie bij het spel'],
      report: ['Test report', 'Testverslag'], svReport: ['Does it run well?', 'Loopt het goed?'], svOpen: ['Test report', 'Testverslag'], svIntro: ['Play on for twelve seconds while the game measures how smoothly it runs on this device. Best at sea or in town.', 'Speel twaalf seconden door terwijl het spel meet hoe soepel het op dit apparaat loopt. Het best op zee of in de stad.'], svStart: ['Measure', 'Meten'], svAgain: ['Measure again', 'Opnieuw meten'], svBusy: ['Measuring... {0}', 'Meten... {0}'],
      svFine: ['It runs smoothly here: {0} pictures a second.', 'Het loopt hier soepel: {0} beelden per seconde.'], svOk: ['It runs all right here: {0} pictures a second.', 'Het loopt hier redelijk: {0} beelden per seconde.'], svSlow: ['It stutters here: {0} pictures a second. "Fast" will help.', 'Het hapert hier: {0} beelden per seconde. "Snel" helpt.'], svLow: ['Set to Fast', 'Zet op Snel'], svCopy: ['Copy', 'Kopiëren'], svCopied: ['Copied', 'Gekopieerd'], svByHand: ['Select and copy it', 'Selecteer en kopieer het'],
      svNote: ['Copy the report and send it to the maker of the game. It holds your device and browser, no name. Nothing is sent by itself.', 'Kopieer het verslag en stuur het naar de maker van het spel. Er staat in welk apparaat en welke browser je hebt, geen naam. Er wordt niets vanzelf verstuurd.'],
      move: ['Take your progress along', 'Voortgang meenemen'], svSave: ['Another device?', 'Ander apparaat?'], svMoveB: ['Take progress along', 'Voortgang meenemen'], svMove: ['Your progress is kept in this browser. With a code you go on playing on another device.', 'Je voortgang staat in deze browser. Met een code speel je op een ander apparaat verder.'],
      svOut: ['From this device', 'Van dit apparaat'], svOutT: ['Make a code and send it to yourself, for instance by mail.', 'Maak een code en stuur die naar jezelf, bijvoorbeeld per mail.'], svMake: ['Make a code', 'Maak een code'], svIn: ['To this device', 'Naar dit apparaat'], svInT: ['Paste the code here. It replaces the progress on this device.', 'Plak hier de code. Die vervangt de voortgang op dit apparaat.'], svRead: ['Check the code', 'Code nakijken'], svFound: ['Found: {0} guilders, finds: {1}, ship: {2}.', 'Gevonden: {0} gulden, vondsten: {1}, schip: {2}.'], svYes: ['Yes, replace', 'Ja, vervangen'], svBad: ['This code is not complete. Copy all of it.', 'Deze code klopt niet. Kopieer hem helemaal.']
    },
    css: '.line:has(claude-share[hidden]),.acts:has(>claude-share[hidden]:only-child){display:none}claude-share,claude-comment{display:inline-block}.svt{width:100%;box-sizing:border-box;font:13px/1.45 ui-monospace,Menlo,Consolas,monospace;padding:10px;border-radius:9px;border:2px solid var(--ink);background:#fff;color:var(--ink);resize:vertical;overflow-wrap:anywhere;user-select:text;-webkit-user-select:text}',
    title() { t0 = performance.now(); },
    menu(line) { if (full.can()) line(t('svFull'), btn(t(full.on() ? 'on' : 'off'), full.on() ? 'blue' : '', () => full.set(!full.on()))); line(t('svShare'), around('share', btn(t('svShareB'), ''))); line(t('svReport'), btn(t('svOpen'), '', () => g.show('report'))); line(t('svSave'), btn(t('svMoveB'), '', () => g.show('move'))); },
    pack: () => pack(save), unpack: s => unpack(s, g.SHIPS), report, measure, errors
  };
};
