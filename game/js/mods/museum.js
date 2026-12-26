// The cabinet of curiosities in Amsterdam: a house you can walk into, with your finds in glass cases, visitors who pay to see them,
// your ship as a model and views of the town as paintings. The panel `look` shows one find from close by; other parts may open it too.
import { ICON } from '../art.js';
import { CH } from '../story.js';
import { Viewer } from '../viewer.js';
import { loadFinds, findModel, window3d, drawViews, VIEW_CSS } from './finds.js';

const MATS = [['goods', '#e8e8e8', 'goods', .78, 0, 1], ['castiron', '#d8d8dc', 'goods', .78, .35, 1], ['gilt', '#cf9a3c', 'goods', .70, .72, 1], ['cordred', '#a3162a', 'goods', .78, 0, 1], ['gunsteel', '#a3a6a9', 'goods', .62, .8, .12], ['brass', '#b98a3e', null, .36, .75], ['walnut', '#633a22', 'wood', .40, 0, .08],
  ['waxed', '#93623a', 'waxwood', .5, 0, .5], ['clothred', '#7f1a1c', 'cloth', .95, 0, 1], ['clothblue', '#1f3454', 'cloth', .95, 0, 1], ['clothraw', '#c4b08a', 'cloth', .95, 0, 1], ['velvet', '#6c0e17', 'cloth', .9, 0, .7], ['flint', '#6a5d50', null, .3], ['signpaint', '#e8dcc0', null, .75], ['glass_case', '#dff0ee', null, .05]];
let goods = null;
/** Trade goods, weapons and the furniture of the museum (assets/goods.glb). */
export const loadGoods = g => goods ||= (MATS.forEach(m => g.defMat(...m)), g.load(['goods']).then(() => { const m = g.mat('glass_case'); Object.assign(m, { transparent: true, opacity: .10, depthWrite: false, metalness: 0, roughness: .03, envMapIntensity: 1.6 }); return g.has('case_table'); }, () => { goods = null; return false; }));

/** What archaeologists learn from such a find, and where to see one. */
const MORE = {
  pipe: ['The bowls became larger as tobacco became cheaper. That is how you can date a pipe to within a few decades.', 'De koppen werden groter naarmate tabak goedkoper werd. Zo kun je een pijp op enkele tientallen jaren nauwkeurig dateren.'],
  tile: ['Tiles kept walls clean and dry. The ornaments in the corners tell roughly when one was made.', 'Tegels hielden muren schoon en droog. Aan de hoekversiering zie je ongeveer wanneer er een is gemaakt.'],
  comb: ['Such a comb is made of many small plates, because antler does not grow in one large flat piece.', 'Zo\'n kam bestaat uit veel losse plaatjes, want gewei groeit niet in één groot plat stuk.'],
  skate: ['The polish underneath shows that it was really used on the ice.', 'De glans aan de onderkant laat zien dat er echt mee over het ijs is gegleden.'],
  clog: ['Wood survives for centuries if it stays wet and no air gets to it.', 'Hout blijft eeuwen goed als het nat blijft en er geen lucht bij komt.'],
  badge: ['Pilgrims wore them on hat or cloak. Many turned up in the drowned land of Zeeland.', 'Pelgrims droegen ze op hoed of mantel. Er zijn er veel gevonden in het verdronken land van Zeeland.'],
  jug: ['They came down the Rhine from the German lands by the shipload.', 'Ze kwamen met schepen vol over de Rijn uit het Duitse land.'],
  lion: ['The name of the dollar comes from the "daalder", which in turn comes from the Joachimsthaler.', 'Het woord dollar komt van daalder, en dat weer van de Joachimsthaler.'],
  real: ['Pieces of eight were struck from American silver and accepted all over the world.', 'Spaanse matten werden geslagen van Amerikaans zilver en overal ter wereld aangenomen.'],
  astro: ['With it a mate measured the height of the sun, and from that how far north he was.', 'Hiermee mat een stuurman hoe hoog de zon stond, en daaruit hoe noordelijk hij was.'],
  prints: ['They were meant to be sold in China. The ice of Nova Zembla kept them for almost three centuries.', 'Ze waren bedoeld om te verkopen in China. Het ijs van Nova Zembla bewaarde ze bijna drie eeuwen.'],
  dress: ['Silk seldom survives in the sea. Here sand covered it quickly. The real one is in Museum Kaap Skil on Texel.', 'Zijde blijft zelden goed in zee. Hier dekte zand haar snel af. De echte ligt in Museum Kaap Skil op Texel.'],
  heron: ['An invented masterpiece from an invented ship. The rest of the cases show things that really exist.', 'Een verzonnen meesterwerk uit een verzonnen schip. In de andere vitrines ligt wat er echt bestaat.']
};
// where everything stands: [find, x, z, kind of case, turn, size in the case]
const W = 13, D = 9, SHOW = [
  ['pipe', -4.95, -3.86, 'case_table', 0, 1.3], ['tile', -4.35, -3.86, null, 0, 1.15], ['comb', -2.05, -3.86, 'case_table', 0, 1.3], ['skate', -1.35, -3.86, null, 0, 1.05], ['clog', 1.35, -3.86, 'case_table', 0, 1], ['badge', 2.02, -3.86, null, 0, 2.1], ['lion', 4.35, -3.86, 'case_table', 0, 2.3], ['real', 4.95, -3.86, null, 0, 2.3],
  ['jug', -2.75, .1, 'case_tall', .3, 1.1], ['astro', 2.75, .1, 'case_tall', -.3, 1.25], ['heron', 0, -.35, 'case_tall', 0, 1.15], ['prints', 5.75, .25, 'case_table', -Math.PI / 2, 1], ['dress', -5.45, 1.5, 'case_dress', Math.PI / 2, 1]
], DOOR = [-22.7, -10.35];

export default g => {
  const { THREE, save, el, btn, t, P, env } = g, M = save.museum ||= { seen: 0, box: 0 }, L2 = a => a[g.lang() === 'nl' ? 1 : 0], have = id => id === 'heron' ? !!save.story && save.story.n >= CH.length : !!save.finds[id], count = () => g.FINDS.filter(f => save.finds[f.id]).length + (have('heron') ? 1 : 0), info = id => g.FINDS.find(f => f.id === id);
  let room = null, sign = null, dx = 0, dz = 0, dy = 0, step = 0, folk = [], things = {}, boat = null, boatOf = '', busy = false, art = 0, frames = [];

  // ----- paintings: views of the town in this game, as if painted -----
  /** Every spot takes the colour of the calmest corner around it (a Kuwahara filter): that gives strokes of a brush. Then varnish and fine cracks. */
  function paintLike(c, seed) {
    const w = c.width, h = c.height, x = c.getContext('2d', { willReadFrequently: true }), S = x.getImageData(0, 0, w, h), s = S.data, O = x.createImageData(w, h), o = O.data, r = 3;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { let best = 1e9, R = 0, G = 0, B = 0; for (let q = 0; q < 4; q++) { const x0 = q & 1 ? i : i - r, y0 = q & 2 ? j : j - r; let a = 0, b = 0, d = 0, l = 0, l2 = 0, n = 0; for (let v = 0; v <= r; v++) for (let u = 0; u <= r; u++) { const X = Math.min(w - 1, Math.max(0, x0 + u)), Y = Math.min(h - 1, Math.max(0, y0 + v)), k = (Y * w + X) * 4, y = s[k] * .3 + s[k + 1] * .59 + s[k + 2] * .11; a += s[k]; b += s[k + 1]; d += s[k + 2]; l += y; l2 += y * y; n++; } const V = l2 / n - (l / n) ** 2; if (V < best) { best = V; R = a / n; G = b / n; B = d / n; } } const k = (j * w + i) * 4, vg = 1 - .42 * (((i / w - .5) ** 2 + (j / h - .5) ** 2) * 2), gr = R * .3 + G * .59 + B * .11, m = .78; o[k] = Math.min(255, (gr + (R - gr) * m) * 1.02 * vg + 6); o[k + 1] = (gr + (G - gr) * m) * .92 * vg + 3; o[k + 2] = (gr + (B - gr) * m) * .74 * vg; o[k + 3] = 255; }
    x.putImageData(O, 0, 0); let a = seed * 9301; const rnd = () => (a = (a * 9301 + 49297) % 233280) / 233280; x.lineWidth = .5; for (let n = 0; n < 60; n++) { x.strokeStyle = `rgba(30,18,8,${.10 + rnd() * .16})`; x.beginPath(); let X = rnd() * w, Y = rnd() * h; x.moveTo(X, Y); for (let q = 0; q < 6; q++) { X += (rnd() - .5) * 26; Y += (rnd() - .5) * 26; x.lineTo(X, Y); } x.stroke(); } return c;
  }
  const VIEWS = [[[14, 30, 4.6], [-14, 58, 9], 46], [[-3, -38, 3.4], [-15, 40, 5], 40], [[-50.5, -34, 3.6], [-92, -28, 16], 50], [[20, -44, 5], [4, -96, 4.6], 38]];
  function painting(i) {
    const [a, b, f] = VIEWS[i], w = g.quality ? 512 : 320, h = Math.round(w * .7), cam = new THREE.PerspectiveCamera(f, w / h, .3, 1500), p = q => { const [x, z] = g.jettyPoint(q[0], q[1]); return [x, q[2], z]; }; cam.position.set(...p(a)); cam.lookAt(...p(b)); cam.updateMatrixWorld(); const c = document.createElement('canvas'); c.width = w; c.height = h;
    const full = g.R.getDrawingBufferSize(new THREE.Vector2()), k = Math.min(1, full.x / w, full.y / h), W1 = Math.floor(w * k), H1 = Math.floor(h * k), hid = [g.self.h.g].filter(o => o.visible); for (const o of hid) o.visible = false; Viewer.prototype.shot.call({ back: '#8fb4d0', exposure: 1 }, g.R, g.scene, cam, W1, H1, full); for (const o of hid) o.visible = true; c.getContext('2d').drawImage(g.R.domElement, 0, full.y - H1, W1, H1, 0, 0, w, h); paintLike(c, i + 1);
    const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshStandardMaterial({ map: T, roughness: .42 });
  }

  // ----- the house in the row: sign and door -----
  function outside() {
    [dx, dz] = g.jettyPoint(...DOOR); dy = g.groundH(dx, dz); const [wx, wz] = g.jettyPoint(-23.95, DOOR[1] + 1.55), c = document.createElement('canvas'); c.width = 384; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#1f3a34'; x.fillRect(0, 0, 384, 256); x.strokeStyle = '#d8a53a'; x.lineWidth = 9; x.beginPath(); x.ellipse(192, 128, 176, 112, 0, 0, 7); x.stroke(); x.fillStyle = '#f1dfae'; x.textAlign = 'center'; x.font = '400 50px "Alfa Slab One", Georgia, serif'; x.fillText('Rariteiten', 192, 112); x.font = 'italic 600 30px Georgia, serif'; x.fillText('anno 1651', 192, 160); x.beginPath(); x.ellipse(192, 200, 26, 9, 0, 0, 7); x.stroke();
    const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace; T.flipY = false; sign = new THREE.Group(); if (g.has('sign_round')) { const m = g.model('sign_round', { signpaint: new THREE.MeshStandardMaterial({ map: T, roughness: .6 }) }); m.position.set(wx, dy + 3.05, wz); m.rotation.y = Math.atan2(g.JETTY.dx, g.JETTY.dz); sign.add(m); }
    if (g.has('sign_lamp')) { const [lx, lz] = g.jettyPoint(-23.95, DOOR[1] - 1.35), m = g.model('sign_lamp'); m.position.set(lx, dy + 2.75, lz); m.rotation.y = Math.atan2(g.JETTY.dx, g.JETTY.dz); sign.add(m); } g.scene.add(sign);
  }

  // ----- the room -----
  function build() {
    const r = room = new g.Room(g, { id: 'museum', w: W, d: D, h: 3.9, door: 4.1, floor: 'marble', dado: .92, beams: 1.65, bright: 1.05, sun: [.5, .62, -.75], lamp: [0, 3.1, .4], windows: [-4.65, -1.7, 1.7, 4.65].map(at => ({ side: 'N', at, y: 1.55, w: 1.25, h: 1.75 })).concat([{ side: 'W', at: -1.3, y: 1.35, w: 1.2, h: 1.9 }]) });
    const put = (n, x, y, z, ry = 0, s = 1) => { if (!g.has(n)) return null; const o = g.model(n); o.position.set(x, y, z); o.rotation.y = ry; o.scale.setScalar(s); r.group.add(o); return o; }, cases = [];
    for (const [id, x, z, k, ry, s] of SHOW) {
      if (k) { const cx = k === 'case_table' && !ry ? x + (SHOW.find(q => q[1] > x && Math.abs(q[1] - x) < .8 && q[2] === z)?.[1] - x || 0) / 2 : x; put(k, cx, 0, z, ry); const gl = put(k + '_glass', cx, 0, z, ry); if (gl) { gl.renderOrder = 5; gl.traverse(m => { m.castShadow = false; m.renderOrder = 5; }); } const q = { case_table: [1.4, .65], case_tall: [.62, .62], case_dress: [1.1, 1.1] }[k]; r.block(cx, z, ry && k === 'case_table' ? q[1] : q[0], ry && k === 'case_table' ? q[0] : q[1]); cases.push([cx, z]); }
      const y = k === 'case_dress' ? .18 : k === 'case_tall' ? 1.0 : .86, side = ry ? [Math.sin(ry), Math.cos(ry)] : id === 'heron' || k === 'case_tall' ? [0, 1] : [0, 1], tall = k === 'case_tall', T = things[id] = { id, x, y, z, ry, s, g: new THREE.Group() }; T.g.position.set(x, y, z); T.g.rotation.y = ry; r.group.add(T.g); if (id !== 'dress') { const c = put('cushion', 0, 0, 0); if (c) { c.removeFromParent(); T.g.add(c); } } const lb = put('label', 0, 0, 0); if (lb) { lb.removeFromParent(); lb.position.set(0, id === 'dress' ? .02 : .004, id === 'dress' ? .46 : .235); T.g.add(lb); }
      const on = () => have(id), a = () => [id === 'heron' ? t('muHeron') : g.L(info(id).name)]; for (const [ox, oz] of tall ? [[0, .95], [0, -.95], [.95, 0], [-.95, 0]] : [[side[0] * (k === 'case_dress' ? 1.15 : .85), side[1] * (k === 'case_dress' ? 1.15 : .85)]]) { r.spot(x + ox, z + oz, .78, 'muLook', () => inspect(id), { on, a }); r.spot(x + ox, z + oz, .62, 'muWhat', () => g.toast(id === 'heron' ? 'muNoHeron' : 'muNo_' + info(id).r, false), { on: () => !have(id) }); }
    }
    if (g.has('rope_post')) for (const [x, z, ry] of [[-.75, .45, 0], [.75, .45, -Math.PI / 2], [.75, -1.15, Math.PI], [-.75, -1.15, Math.PI / 2]]) put('rope_post', x, 0, z, ry, .9);
    put('box_money', 5.75, 0, 3.75, 0); r.block(5.75, 3.75, .4, .4); r.spot(5.4, 3.3, 1.05, 'muMoney', () => { const n = Math.floor(M.box); M.box -= n; g.pay(n); g.toast('muPaid', false, n); }, { on: () => M.box >= 1, a: () => [Math.floor(M.box)] });
    // paintings: [x, z, turn, width]
    for (const [i, x, z, ry, w] of [[0, -3.3, D / 2 - .035, Math.PI, 1.75], [1, -.6, D / 2 - .035, Math.PI, 1.45], [2, 2.0, D / 2 - .035, Math.PI, 1.35], [3, W / 2 - .035, -2.3, -Math.PI / 2, 1.35]]) { const o = new THREE.Group(); o.position.set(x, 2.25, z); o.rotation.y = ry; const f = g.has('frame') ? g.model('frame') : null; if (f) { f.scale.setScalar(w); const b = new THREE.Box3().setFromObject(f); f.position.y = -(b.min.y + b.max.y) / 2; o.add(f); } const p = new THREE.Mesh(new THREE.PlaneGeometry(w, w * .7), new THREE.MeshStandardMaterial({ color: '#3a3026', roughness: .5 })); p.position.z = -.018 * w; o.add(p); r.group.add(o); frames.push([i, p]); }
    r.done(); r.yaw = Math.PI; r.tick = inUpdate; r.goal = at => at('muGoal', null, count(), g.FINDS.length + 1); r.entered = () => { M.seen = count(); fill(); people(); g.keep(); };
  }
  /** Puts every find you handed in on its cushion, and a card with a question mark where one is missing. */
  function fill() {
    for (const id in things) { const T = things[id], on = have(id); if (T.on === on) continue; T.on = on; T.o?.removeFromParent(); const base = id === 'dress' ? 0 : .055; if (on) { const m = T.o = findModel(g, id); if (!m) { T.on = null; continue; } m.position.y = base; m.scale.multiplyScalar(T.s); m.traverse(q => { if (q.isMesh) q.castShadow = q.receiveShadow = true; }); T.g.add(m); } else { T.o = new THREE.Mesh(new THREE.PlaneGeometry(.12, .16), card()); T.o.position.set(0, base + (id === 'dress' ? .9 : .075), 0); T.o.rotation.x = id === 'dress' ? 0 : -.42; if (id === 'dress') T.o.scale.setScalar(2.4); T.g.add(T.o); } }
    if (boatOf !== save.ship && g.has(save.ship)) { boat?.removeFromParent(); boatOf = save.ship; boat = new THREE.Group(); const m = g.model(save.ship, { stern: g.mat('paint'), sail: g.mat('white') }), b = new THREE.Box3().setFromObject(m), s = b.getSize(new THREE.Vector3()), k = 1.5 / s.z; m.scale.setScalar(k); m.position.set(0, -(b.min.y + s.y) * k, 0); boat.add(m); for (const z of [-.42, .42]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, .9, 5), g.mat('iron')); c.position.set(0, .02, z); boat.add(c); } boat.position.set(-3.6, 3.6, -.9); boat.rotation.y = 1.05; room.group.add(boat); }
  }
  let cardM = null; function card() { if (cardM) return cardM; const c = document.createElement('canvas'); c.width = 96; c.height = 128; const x = c.getContext('2d'); x.fillStyle = '#efe4c8'; x.fillRect(0, 0, 96, 128); x.strokeStyle = '#8a6a3a'; x.lineWidth = 4; x.strokeRect(7, 7, 82, 114); x.fillStyle = '#6b4a2a'; x.font = '700 78px Georgia, serif'; x.textAlign = 'center'; x.fillText('?', 48, 92); const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace; cardM = new THREE.MeshStandardMaterial({ map: T, roughness: .9, side: THREE.DoubleSide }); cardM.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', 'diffuseColor*=texture2D(map,gl_FrontFacing?vMapUv:vec2(1.-vMapUv.x,vMapUv.y));'); }; return cardM; } // readable from behind too

  // ----- visitors walk along a grid of corners and stop to look -----
  const GX = [-4.0, -1.4, 1.4, 4.25], GZ = [-2.55, 2.35], LOOK = [['walk', -4.65, -3.9], ['walk', -1.7, -3.9], ['walk', 1.7, -3.9], ['walk', 4.65, -3.9], ['walk', -5.4, 1.5], ['walk', -2.75, .1], ['walk', 2.75, .1], ['walk', 5.75, .25]];
  function people() {
    const n = Math.min(g.quality ? 6 : 2, 1 + Math.floor(count() / 2)); while (folk.length < n) { const i = folk.length, h = new g.Human(['woman1', 'guide', 'woman2', 'sailor2', 'scholar', 'wright'][i], { coat: ['#5a4a3a', '#4a5a6a', '#6a4a3a'][i % 3], seed: .17 + i * .163, look: 1 + i % 2, scale: .98 + (i % 3) * .02 }); h.n = [1, 4, 6, 2, 5, 0][i]; h.g.position.set(GX[h.n % 4], 0, GZ[h.n >> 2]); h.left = 2 + i * 2.3; h.g.rotation.y = i * 2; room.group.add(h.g); folk.push(h); }
  }
  function inUpdate(dt) {
    const px = P.x - room.ox, pz = P.z - room.oz; for (const h of folk) { const p = h.g.position, d = Math.hypot(px - p.x, pz - p.z); let act = 'walk'; if (h.left > 0) { h.left -= dt; const q = LOOK[h.n]; h.face(Math.atan2(q[1] - p.x, q[2] - p.z), dt, 2.2); act = h.pose ||= ['idle', 'look', 'hips', 'lean'][Math.random() * 3 | 0]; if (h.left <= 0) { const c = h.n % 4, r = h.n >> 2, o = []; if (c > 0) o.push(h.n - 1); if (c < 3 && h.n !== 6) o.push(h.n + 1); if (h.n !== 3) o.push(r ? c : c + 4); h.n = o[Math.random() * o.length | 0]; h.pose = null; } } else if (d < 1) { act = 'idle'; h.face(Math.atan2(px - p.x, pz - p.z), dt, 2); } else if (folk.some(o => o !== h && Math.hypot(o.g.position.x - p.x, o.g.position.z - p.z) < .7 && o.left <= 0 && o.s < h.s)) act = 'idle'; else if (h.go(GX[h.n % 4] + (h.s - .5) * .5, GZ[h.n >> 2] + (h.s - .5) * .4, dt, .85)) h.left = 5 + Math.random() * 9; h.update(dt, act, d < 2.2 ? { x: px, y: 0, z: pz } : null); }
    if (boat) boat.rotation.z = Math.sin(env.t * .6) * .012;
  }

  // ----- one find from close by -----
  function inspect(id) { g.show('look', id); g.sfx.click(); }
  g.panels.look = (b, id) => {
    const f = info(id), x = el('div', 'big lk'), d = el('div'); if (f) { const q = el('span', 'tag', g.L(g.RARITY[f.r])); q.style.setProperty('--c', g.RARITY[f.r].col); d.append(q, el('h3', '', g.L(f.name)), el('p', 'pay', f.year), el('p', '', g.L(f.fact))); const c = save.dig?.best?.[id]; if (c) d.append(el('p', 'pay', '★'.repeat(c) + '☆'.repeat(5 - c))); } else d.append(el('h3', '', t('muHeron'))); d.append(el('p', '', L2(MORE[id]))); x.append(window3d(g, id, f ? g.pic(ICON[id]) : null), d); b.append(x); const a = el('div', 'acts'); a.append(btn(t('muBack'), 'red', () => g.hide())); b.append(a, el('p', 'note', t(g.touch ? 'muTurnT' : 'muTurn')));
  };

  function enter() {
    if (busy) return; busy = true; const go = () => { busy = false; if (g.mode !== 'land' || g.inside) return; if (!room) build(); fill(); room.start = [4.1, D / 2 - 1.1]; g.goIn(room); };
    if (g.has('case_table') && g.has('find_pipe')) go(); else { g.toast('muWait'); Promise.all([loadGoods(g), loadFinds(g)]).then(l => { if (l.every(Boolean)) go(); else { busy = false; g.toast('muLater', true); } }); }
  }
  return {
    texts: {
      look: ['Your find', 'Je vondst'], museum: ['Museum', 'Museum'], muIn: ['Go into the museum', 'Het museum in'], muLook: ['Look at: {0}', 'Bekijk: {0}'], muWhat: ['Still empty', 'Nog leeg'], muGoal: ['Your finds: {0} of {1}', 'Jouw vondsten: {0} van {1}'], muHeron: ['The golden heron', 'De gouden reiger'], muBack: ['Back', 'Terug'], muTurnT: ['Drag to turn it.', 'Sleep om te draaien.'], muTurn: ['Drag to turn it. Scroll to come closer.', 'Sleep om te draaien. Scroll om dichterbij te komen.'],
      muMoney: ['Collect the entrance fees ({0})', 'Haal het entreegeld op ({0})'], muPaid: ['Entrance fees: {0} guilders', 'Entreegeld: {0} gulden'], muNo_common: ['Not found yet. These lie on nearly every island: dig where the X is.', 'Nog niet gevonden. Deze liggen op bijna elk eiland: graaf bij het kruis.'], muNo_rare: ['Not found yet. This one is rare: keep digging, or take a chest from a fort.', 'Nog niet gevonden. Deze is zeldzaam: blijf graven, of pak een kist uit een fort.'], muNo_legend: ['Not found yet. A legend: few people ever see one.', 'Nog niet gevonden. Een legende: weinig mensen zien er ooit een.'], muNoHeron: ['The place of honour waits for the golden heron. Follow the story.', 'De ereplaats wacht op de gouden reiger. Volg het verhaal.'],
      muHint: ['Your find is in a glass case now. Look in the house with the sign "Rariteiten".', 'Je vondst ligt nu in een vitrine. Kijk in het huis met het bord "Rariteiten".'], muWait: ['One moment, the door opens', 'Eén moment, de deur gaat open'], muLater: ['The museum is closed for a moment. Try again soon.', 'Het museum is even dicht. Probeer het zo weer.']
    },
    css: VIEW_CSS + '.lk{align-items:start;grid-template-columns:minmax(170px,390px) minmax(0,1fr)}@media(max-width:560px){.lk{grid-template-columns:1fr}.lk .v3{aspect-ratio:1.25}}',
    picture: f => window3d(g, f.id, g.pic(ICON[f.id])),
    draw: dt => { drawViews(g, dt); if (room && !g.inside && art < VIEWS.length && Math.hypot(P.x - dx, P.z - dz) < 26 && g.mode === 'land' && env.night < .35 && env.storm < .2 && (step += dt) > .7) { step = 0; const [i, p] = frames[art++]; try { p.material = painting(i); } catch (e) { console.warn('painting', e); } } },
    on(ev, a) {
      if (ev === 'loaded') { loadGoods(g).then(ok => { if (ok) outside(); }); loadFinds(g); } if (ev === 'hand' && !M.told) { M.told = 1; g.after(4, () => g.toast('muHint')); }
    },
    update(dt) { M.box = Math.min(300, M.box + count() * .8 * dt / 60); if (g.inside || g.mode !== 'land') return; const d = Math.hypot(P.x - dx, P.z - dz); if (sign) sign.visible = d < 260; if (!room && d < 30 && g.has('case_table') && g.has('find_pipe')) build(); },
    act: mode => mode === 'land' && dx && !g.carry && Math.hypot(P.x - dx, P.z - dz) < 1.9 ? { k: 'muIn', f: enter } : null,
    get OUT() { const [x, z] = g.jettyPoint(...DOOR); return { x, z }; }, inspect, enter, get room() { return room; }, have, count, things, M
  };
};
