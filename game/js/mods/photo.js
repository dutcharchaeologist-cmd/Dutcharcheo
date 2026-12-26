// Photo mode. The world stands still, you go around it with the camera, choose the light and the shape, and keep the picture: upright for a reel, square or wide.
import { framed, use } from '../host.js';
/** [text, width, height] of the picture that is made. */
const SHAPES = [['phTall', 1080, 1920], ['phSquare', 1440, 1440], ['phWide', 1920, 1080]], POSES = ['hips', 'idle', 'wave', 'point', 'look', ''];

export default g => {
  const { THREE, env, el, btn, t, clamp, P } = g, V = new THREE.Vector3(); let S = null, doll = null, ui = null;
  const range = (label, v, a, b, f) => { const l = el('label', 'phr'), i = el('input'); i.type = 'range'; i.min = a; i.max = b; i.step = (b - a) / 200; i.value = v; i.oninput = () => f(+i.value); l.append(el('span', '', t(label)), i); return l; };

  /** What the camera looks at: the ship when you stand at the wheel, otherwise you. */
  function begin() {
    const v = g.me, land = g.mode === 'land', ship = !land && g.mode !== 'deck', W = land ? V.set(P.x, P.y + 1.15, P.z) : ship ? V.set(v.x, v.y + v.d.L * .24, v.z) : (g.stand || v).toWorld(P.x, P.y + 1.15, P.z, V), base = land ? 0 : (g.stand || v).yaw;
    S = { T: W.clone(), yaw: base + (ship ? 2.5 : g.view.yaw + .35), pitch: ship ? .10 : .06, dist: ship ? v.d.L * 1.5 : 3.6, min: ship ? v.d.L * .5 : 1.3, max: g.inside && !g.inside.open ? 5 : ship ? 160 : 40, ship, shape: innerWidth < innerHeight ? 0 : 2, pose: 0, name: true, t: env.t, fov0: g.cam.fov, day0: env.day, day: env.day, lift: 0, snap: 0, url: null }; const s = S; if (framed()) use('downloads').then(r => { s.keep = r?.save ? r : null; if (S === s && s.done && g.isOpen() === 'photo') g.show('photo', 'done'); });
  }
  function layout() { // the frame, with room for the buttons below it
    const W = innerWidth, H = innerHeight, [, w, h] = SHAPES[S.shape], low = ui.bar.offsetHeight + 14, k = Math.min((W - 16) / w, (H - low - 16) / h); S.fh = h * k; S.cy = 8 + (H - low - 8) / 2; Object.assign(ui.frame.style, { width: w * k + 'px', height: S.fh + 'px', left: (W - w * k) / 2 + 'px', top: S.cy - S.fh / 2 + 'px' });
  }
  function person(dt) {
    const on = S && !S.ship && POSES[S.pose]; if (!on) { if (doll) doll.g.visible = false; return; } doll ||= new g.Human('captain', { coat: '#7a2a1e', seed: .4, look: 0 }); const h = doll, deck = g.mode === 'deck', ship = g.stand || g.me, home = deck ? ship.m.body : g.scene; if (h.g.parent !== home) home.add(h.g); h.g.visible = true; h.g.position.set(P.x, P.y, P.z); S.face ??= S.yaw - (deck ? ship.yaw : 0); h.g.rotation.set(0, S.face, 0);
    if (g.save.nova?.hat && g.save.nova.cap !== false && g.has('hat_fox') && !h.cap) { h.cap = g.model('hat_fox'); h.cap.position.set(0, .115, .012); h.b.head.add(h.cap); } if (h.cap) { const w = g.save.nova.cap !== false; if (h.cap.visible !== w || h.worn == null) { h.worn = h.cap.visible = w; h.bare(w); } } const a = S.yaw, c = Math.cos(S.pitch) * S.dist; V.set(S.T.x + Math.sin(a) * c, S.T.y + 1, S.T.z + Math.cos(a) * c); h.update(Math.max(dt, .001), on, home === g.scene ? { x: V.x, y: V.y, z: V.z } : null);
  }
  /** The picture itself: one frame at its own size. */
  function snap(R) {
    const [, w, h] = SHAPES[S.shape], c = g.cam, fov = 2 * Math.atan(Math.tan(c.fov * Math.PI / 360) * S.fh / innerHeight) * 180 / Math.PI, k = document.createElement('canvas'), was = c.fov; k.width = w; k.height = h;
    try { R.setPixelRatio(1); R.setSize(w, h, false); g.gfx?.size(w, h); c.clearViewOffset(); c.aspect = w / h; c.fov = fov; c.updateProjectionMatrix(); for (let i = 0; i < 2; i++) { g.sea.clouds(.016); g.gfx ? g.gfx.render(c) : R.render(g.scene, c); } const x = k.getContext('2d'); x.drawImage(R.domElement, 0, 0, w, h); if (S.name) { const s = Math.min(w, h) * .052; x.font = `400 ${s}px "Alfa Slab One",Georgia,serif`; x.shadowColor = '#0009'; x.shadowBlur = s * .35; x.fillStyle = '#fff'; x.fillText('Kaper', s * .7, h - s * .8); } } finally { c.fov = was; dispatchEvent(new Event('resize')); }
    k.toBlob(b => { if (!b || !S) return; S.blob = b; S.url && URL.revokeObjectURL(S.url); S.url = URL.createObjectURL(b); S.data = k.toDataURL('image/jpeg', .9); g.show('photo', 'done'); }, 'image/jpeg', .93);
  }

  g.panels.photo = (b, page) => {
    if (page === 'done' && S?.url) {
      const w = el('div', 'phd'), i = el('img'), a = el('div', 'acts'), file = new File([S.blob], `kaper-${Date.now() % 1e6}.jpg`, { type: 'image/jpeg' }); i.src = S.data; i.alt = t('photo'); S.done = true; const hold = t(g.touch ? 'phHold' : 'phHoldC'), tip = el('p', 'note', hold), D = S.keep; let can = false;
      if (framed()) { if (D) { tip.textContent = ''; a.append(btn(t('phSave'), 'red', () => { D.save({ filename: file.name, data: file }).then(() => { tip.textContent = t('phSaved'); }, e => { if (e?.code !== 'declined') tip.textContent = hold; }); })); } } // claude.ai asks the player first; without that service there is only the picture itself
      else { const s = el('a', 'btn red', t('phSave')); s.href = S.url; s.download = file.name; a.append(s); try { can = !!navigator.canShare?.({ files: [file] }); } catch { /* no sharing here */ } }
      if (can) a.append(btn(t('phShare'), 'blue', () => navigator.share({ files: [file] }).catch(() => {}))); a.append(btn(t('phMore'), '', () => g.show('photo')), btn(t('close'), '', () => g.hide())); w.append(i, tip, a); b.append(w); ui = null; return;
    }
    if (!S) begin(); S.done = false; document.getElementById('hud').style.visibility = 'hidden'; const pad = el('div', 'php'), frame = el('div', 'phf'), bar = el('div', 'phb'), acts = el('div', 'acts'); ui = { frame, bar }; const shapes = SHAPES.map((q, i) => btn(t(q[0]), i === S.shape ? 'blue' : '', () => { S.shape = i; shapes.forEach((o, n) => { o.className = 'btn' + (n === i ? ' blue' : ''); }); layout(); }));
    const sl = el('div', 'phs'); if (!g.inside) sl.append(range('phLight', S.day, .20, .80, v => { S.day = v; })); sl.append(range('phNear', Math.log(S.dist), Math.log(S.min), Math.log(S.max), v => { S.dist = Math.exp(v); })); ui.near = sl.lastChild.lastChild; sl.append(range('phHigh', S.lift, -1, 1, v => { S.lift = v; })); acts.append(btn(t('phMake'), 'red', () => { S.snap = 1; }), ...shapes); if (!S.ship) acts.append(btn(t('phPose'), '', () => { S.pose = (S.pose + 1) % POSES.length; })); const n = btn(t('phName'), S.name ? 'blue' : '', () => { S.name = !S.name; n.className = 'btn' + (S.name ? ' blue' : ''); }); acts.append(n, btn(t('close'), '', () => g.hide())); bar.append(sl, acts); b.append(pad, frame, bar); layout();
    const at = new Map(); let gap = 0; pad.addEventListener('pointerdown', e => { at.set(e.pointerId, [e.clientX, e.clientY]); try { pad.setPointerCapture(e.pointerId); } catch { /* synthetic event */ } gap = 0; }); const far = () => { const [p, q] = [...at.values()]; return Math.hypot(p[0] - q[0], p[1] - q[1]); };
    pad.addEventListener('pointermove', e => { const o = at.get(e.pointerId); if (!o || !S) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; at.set(e.pointerId, [e.clientX, e.clientY]); if (at.size > 1) { const f = far(); if (gap) zoom(gap / Math.max(20, f)); gap = f; return; } S.yaw -= dx * .006; S.pitch = clamp(S.pitch + dy * .005, -.25, 1.35); }); for (const k of ['pointerup', 'pointercancel']) pad.addEventListener(k, e => { at.delete(e.pointerId); gap = 0; }); pad.addEventListener('wheel', e => { e.preventDefault(); zoom(1 + Math.sign(e.deltaY) * .08); }, { passive: false }); const zoom = k => { S.dist = clamp(S.dist * k, S.min, S.max); ui.near.value = Math.log(S.dist); };
  };
  g.panels.photo.cls = 'pit'; addEventListener('resize', () => { if (S && ui?.bar.isConnected && !S.busy) { S.busy = 1; layout(); S.busy = 0; } });

  return {
    texts: {
      photo: ['Make a photo', 'Foto maken'], phOpen: ['Open', 'Open'], phMake: ['Take the photo', 'Maak de foto'], phTall: ['Upright', 'Staand'], phSquare: ['Square', 'Vierkant'], phWide: ['Wide', 'Liggend'], phPose: ['Other pose', 'Andere houding'], phName: ['Name on it', 'Naam erop'], phLight: ['Light', 'Licht'], phNear: ['Distance', 'Afstand'], phHigh: ['Aim', 'Hoogte'],
      phSave: ['Save', 'Bewaar'], phShare: ['Share', 'Deel'], phMore: ['Another one', 'Nog een foto'], phSaved: ['Saved', 'Bewaard'], phHold: ['To keep it, press and hold the picture.', 'Bewaren? Houd je vinger op de foto.'], phHoldC: ['To keep it, right-click on the picture.', 'Bewaren? Klik met de rechtermuisknop op de foto.']
    },
    css: `.php{position:absolute;inset:0;touch-action:none;cursor:grab}.phf{position:absolute;box-shadow:0 0 0 9999px #04101acc,inset 0 0 0 2px #fff8;pointer-events:none}.phb{position:absolute;left:0;right:0;bottom:0;padding:8px calc(12px + var(--sr)) calc(10px + var(--sb)) calc(12px + var(--sl));display:grid;gap:8px;justify-items:center;background:#0d3038}.phb .acts{margin:0;justify-content:center;gap:9px}.phb .btn{padding:8px 12px;font-size:14px}.phs{display:flex;flex-wrap:wrap;gap:4px 18px;justify-content:center;width:100%}.phr{display:flex;align-items:center;gap:8px;color:#fff;font-weight:700;font-size:14px}.phr input{width:clamp(84px,20vw,190px);accent-color:var(--gold);height:26px}.phd{position:absolute;inset:0;overflow:auto;background:#0d3038;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:14px}.phd img{max-width:100%;max-height:calc(100% - 130px);border-radius:6px;box-shadow:0 0 0 4px #fff;-webkit-user-select:auto;user-select:auto;-webkit-touch-callout:default;touch-action:auto}.phd .note{color:#dfe9ea;margin:0}.phd a.btn{text-decoration:none;display:inline-flex;align-items:center}.phd .acts{justify-content:center;margin:0}@media(max-height:470px){.phs{gap:2px 14px}.phb{gap:5px;padding-top:5px}}`,
    menu(line) { if (g.G.started && !g.fight && g.mode !== 'cannon') line(t('photo'), btn(t('phOpen'), '', () => g.show('photo'))); },
    always(dt) { if (!S || g.isOpen() !== 'photo') return; env.t = S.t - dt; env.day = S.day - dt / 840; },
    cam(dt, c) {
      if (!S || g.isOpen() !== 'photo' || !ui) return; const p = Math.cos(S.pitch) * S.dist, y = S.T.y + S.lift * S.dist * .28, x0 = S.T.x + Math.sin(S.yaw) * p, z0 = S.T.z + Math.cos(S.yaw) * p; let h = S.T.y + Math.sin(S.pitch) * S.dist; if (!g.inside) h = Math.max(h, g.groundH(x0, z0) + .35, g.seaHeight(x0, z0) + .5); else { const R = g.inside, a = x0 - R.ox, b = z0 - R.oz; h = R.top ? Math.max(h, R.oy + Math.max(0, R.top(a, b)) + .35) : R.floorAt ? clamp(h, R.oy + R.floorAt(a, b) + .35, R.oy + R.deep - .5) : clamp(h, R.oy + .25, R.oy + (R.h || 3) - .2); } c.position.set(x0, h, z0); if (g.inside?.fit) { const [a, b] = g.inside.fit(x0, z0); c.position.x = a; c.position.z = b; }
      c.up.set(0, 1, 0); c.lookAt(S.T.x, y, S.T.z); if (Math.abs(c.fov - 42) > .05) { c.fov = 42; } c.setViewOffset(innerWidth, innerHeight, 0, innerHeight / 2 - S.cy, innerWidth, innerHeight); c.offs = true; c.updateProjectionMatrix(); c.updateMatrixWorld(true); person(dt);
    },
    draw(dt, R) { if (!S || g.isOpen() !== 'photo') return; g.self.hide(); if (g.hand) g.hand.visible = false; if (S.snap && ui) { S.snap = 0; snap(R); } },
    on(ev, a) { if (ev !== 'closed' || a !== 'photo' || !S) return; env.day = S.day0; g.cam.fov = S.fov0; g.cam.updateProjectionMatrix(); if (S.url) URL.revokeObjectURL(S.url); S = null; ui = null; if (doll) doll.g.visible = false; document.getElementById('hud').style.visibility = ''; },
    get S() { return S; }, SHAPES
  };
};
