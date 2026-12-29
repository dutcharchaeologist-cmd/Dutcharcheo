/* Viral Doc Studio engine (by Money Degree).
 * One drawing + audio engine shared by the PC render kit (browser) and the in-chat renderer (node).
 * Everything is drawn on a 1920x1080 design grid; the host scales the context for 4K.
 * All times in a project are ABSOLUTE seconds on the video timeline.
 */
(function (root) {
  'use strict';
  const W = 1920, H = 1080;
  const SERIF = 'DocSerif', MONO = 'DocMono', SANS = 'DocSans', BOLD = 'DocBold';

  // ---------- small helpers ----------
  const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = {
    lin: t => t,
    out: t => 1 - Math.pow(1 - t, 3),
    in: t => t * t * t,
    io: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    sine: t => -(Math.cos(Math.PI * t) - 1) / 2,
    back: t => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
    expo: t => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t)),
  };
  const prog = (t, at, dur) => clamp((t - at) / Math.max(1e-6, dur));
  function rng(seed) { // mulberry32
    let a = (seed >>> 0) || 1;
    return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function hashStr(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }

  // ---------- themes (variety: every video picks a different one) ----------
  const THEMES = {
    tda: { bg: '#071824', bg2: '#153544', sea: '#163947', seaDeep: '#091922', land: '#d8c8a9', landDark: '#ad9874', ink: '#372c20', accent: '#d6a559', banner: '#143348', paper: '#f2ecde', text: '#fcf2dc', grade: [242,229,206], gradeA: 0.02 },
    umber:    { bg: '#17120e', bg2: '#2a2018', sea: '#22384a', seaDeep: '#172736', land: '#cdb98e', landDark: '#a8946a', ink: '#3b2a1a', accent: '#a3201b', banner: '#8f1a17', paper: '#efe6d2', text: '#f3ead8', grade: [255, 236, 205], gradeA: 0.06 },
    navy:     { bg: '#0d151f', bg2: '#16283a', sea: '#1d3753', seaDeep: '#12253a', land: '#c4b892', landDark: '#9d916d', ink: '#2a2a2a', accent: '#b3261e', banner: '#9c1f1a', paper: '#ece6d6', text: '#eef1f4', grade: [214, 228, 255], gradeA: 0.05 },
    teal:     { bg: '#0f1c1c', bg2: '#1b3030', sea: '#21403f', seaDeep: '#152d2d', land: '#b9b796', landDark: '#929172', ink: '#273028', accent: '#c0392b', banner: '#a52a20', paper: '#ebe7d8', text: '#eef0ea', grade: [222, 245, 236], gradeA: 0.05 },
    ash:      { bg: '#141414', bg2: '#262423', sea: '#2c3237', seaDeep: '#1e2226', land: '#c2baa8', landDark: '#9a9383', ink: '#2b2826', accent: '#a61e1e', banner: '#901818', paper: '#e9e5dc', text: '#efedea', grade: [240, 236, 230], gradeA: 0.04 },
    oxblood:  { bg: '#1a0f0f', bg2: '#2c1a18', sea: '#263848', seaDeep: '#1a2733', land: '#d2bf98', landDark: '#ab9873', ink: '#3a2420', accent: '#b02a22', banner: '#7f1714', paper: '#f0e5d0', text: '#f5ebdd', grade: [255, 226, 210], gradeA: 0.06 },
  };
  const COLORS = { red: '#b3261e', blue: '#2f5d8c', green: '#4a7a4c', gold: '#d9a441', gray: '#7d7a72', black: '#1c1c1c', white: '#f1ede3', purple: '#6a4a7c', orange: '#c8692c' };
  const colorOf = (c, th) => (c === 'accent' ? th.accent : COLORS[c] || c || th.accent);

  // ---------- text helpers ----------
  function setFont(ctx, weight, size, family, italic) { ctx.font = `${italic ? 400 : weight} ${Math.round(size)}px ${italic ? family + 'I' : family}`; }
  function spacedWidth(ctx, text, sp) { let w = 0; for (const ch of text) w += ctx.measureText(ch).width + sp; return w - sp; }
  function spacedText(ctx, text, x, y, sp, align) { // manual letter spacing (works in every canvas)
    if (!sp) { ctx.textAlign = align || 'left'; ctx.fillText(text, x, y); return ctx.measureText(text).width; }
    const w = spacedWidth(ctx, text, sp); let cx = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
    ctx.textAlign = 'left';
    for (const ch of text) { ctx.fillText(ch, cx, y); cx += ctx.measureText(ch).width + sp; }
    return w;
  }
  function fitSize(ctx, text, weight, family, size, maxW, sp = 0, min = 14) {
    let s = size; setFont(ctx, weight, s, family);
    while (s > min && spacedWidth(ctx, text, sp * s / size) > maxW) { s -= 1; setFont(ctx, weight, s, family); }
    return s;
  }
  function wrap(ctx, text, maxW) {
    const words = String(text).split(/\s+/); const lines = []; let cur = '';
    for (const w of words) { const t = cur ? cur + ' ' + w : w; if (ctx.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; }
    if (cur) lines.push(cur); return lines;
  }
  function roundRect(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }

  // ======================================================================
  class Engine {
    /** opts: { project, images:{name:drawable}, makeCanvas(w,h), d3, topojson, world (topojson object) } */
    constructor(opts) {
      this.p = opts.project; this.images = opts.images || {}; this.mk = opts.makeCanvas;
      this.d3 = opts.d3; this.topo = opts.topojson; this.world = opts.world; this.world10 = opts.world10 || null; this.P2D = opts.Path2D || root.Path2D;
      this.th = Object.assign({}, THEMES[this.p.theme] || THEMES.tda, this.p.themeOverride || {});
      this.seed = hashStr(this.p.title || 'doc');
      this.scenes = (this.p.scenes || []).slice().sort((a, b) => a.start - b.start);
      this.duration = this.p.duration || (this.scenes.length ? this.scenes[this.scenes.length - 1].end : 10);
      this.cache = {};
      this._prepared = false;
    }

    prepare() {
      if (this._prepared) return; this._prepared = true;
      const th = this.th, r = rng(this.seed);
      // textured dark background (desk / archive box)
      const bg = this.mk(W, H), b = bg.getContext('2d');
      const g = b.createRadialGradient(W * 0.5, H * 0.45, 100, W * 0.5, H * 0.5, W * 0.75);
      g.addColorStop(0, th.bg2); g.addColorStop(1, th.bg); b.fillStyle = g; b.fillRect(0, 0, W, H);
      this._mottle(b, W, H, r, 0.10, 520); this.bg = bg;
      // paper texture tile
      const pt = this.mk(512, 512), pc = pt.getContext('2d'); pc.fillStyle = th.paper; pc.fillRect(0, 0, 512, 512); this._mottle(pc, 512, 512, r, 0.07, 140); this.paperTex = pt;
      // map relief/paper texture (moves with the map)
      const lt = this.mk(1024, 1024), lc = lt.getContext('2d'); lc.fillStyle = '#808080'; lc.fillRect(0, 0, 1024, 1024); this._mottle(lc, 1024, 1024, r, 0.5, 260, true); this.landTex = lt;
      // grain frames (drawn at half size, scaled up)
      this.grain = [];
      for (let k = 0; k < 4; k++) {
        const c = this.mk(960, 540), x = c.getContext('2d'), id = x.createImageData(960, 540), d = id.data, rr = rng(this.seed + k * 977);
        for (let i = 0; i < d.length; i += 4) { const v = 128 + (rr() - 0.5) * 120; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255; }
        x.putImageData(id, 0, 0); this.grain.push(c);
      }
      // vignette
      const vg = this.mk(W, H), v = vg.getContext('2d');
      const vgr = v.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.62); vgr.addColorStop(0, 'rgba(0,0,0,0)'); vgr.addColorStop(1, 'rgba(0,0,0,0.55)');
      v.fillStyle = vgr; v.fillRect(0, 0, W, H); this.vignette = vg;
      // map data
      if (this.world && this.topo) {
        const obj = this.world.objects.countries;
        this.countries = this.topo.feature(this.world, obj).features;
        this.byName = {}; for (const f of this.countries) this.byName[(f.properties.name || '').toLowerCase()] = f;
        this.land = this.topo.merge(this.world, obj.geometries);
        this.borders = this.topo.mesh(this.world, obj, (a, b2) => a !== b2);
        const gb = g => this.d3.geoBounds(g);
        this.landParts = this.land.coordinates.map(c => ({ c, b: gb({ type: 'Polygon', coordinates: c }) }));
        this.borderParts = this.borders.coordinates.map(c => ({ c, b: gb({ type: 'LineString', coordinates: c }) }));
        this.grat = this.d3.geoGraticule10();
      }
    }

    _mottle(ctx, w, h, r, strength, blobs, gray) {
      // soft value-noise blotches + fine speckle, no external assets
      ctx.save();
      for (let i = 0; i < blobs; i++) {
        const x = r() * w, y = r() * h, rad = (0.02 + r() * 0.12) * Math.max(w, h), dark = r() < 0.5;
        const gg = ctx.createRadialGradient(x, y, 0, x, y, rad);
        const a = strength * (0.15 + r() * 0.35);
        gg.addColorStop(0, dark ? `rgba(0,0,0,${a})` : `rgba(255,255,255,${a * (gray ? 1 : 0.5)})`); gg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = gg; ctx.fillRect(x - rad, y - rad, rad * 2, rad * 2);
      }
      const id = ctx.getImageData(0, 0, w, h), d = id.data;
      for (let i = 0; i < d.length; i += 4) { const n = (r() - 0.5) * 18 * (gray ? 2 : 1); d[i] += n; d[i + 1] += n; d[i + 2] += n; }
      ctx.putImageData(id, 0, 0); ctx.restore();
    }


    // detailed coastline (1:10m) for close zooms, built the first time it's needed
    fine() {
      if (this._fine !== undefined) return this._fine;
      if (!this.world10 || !this.topo) return (this._fine = null);
      const obj = this.world10.objects.countries, d3 = this.d3, gb = g => d3.geoBounds(g);
      // a shape whose rings run the wrong way covers the whole globe except itself: turn it the right way round
      const fixPoly = c => (d3.geoArea({ type: 'Polygon', coordinates: c }) > 2 * Math.PI ? c.map(r => r.slice().reverse()) : c);
      const land = this.topo.merge(this.world10, obj.geometries), borders = this.topo.mesh(this.world10, obj, (a, b2) => a !== b2);
      const byName = {}; for (const f of this.topo.feature(this.world10, obj).features) {
        const g = f.geometry; if (g && g.type === 'Polygon') g.coordinates = fixPoly(g.coordinates); else if (g && g.type === 'MultiPolygon') g.coordinates = g.coordinates.map(fixPoly);
        byName[(f.properties.name || '').toLowerCase()] = f; }
      return (this._fine = { byName, landParts: land.coordinates.map(fixPoly).map(c => ({ c, b: gb({ type: 'Polygon', coordinates: c }) })), borderParts: borders.coordinates.map(c => ({ c, b: gb({ type: 'LineString', coordinates: c }) })) });
    }

    // only the parts of the map that are on screen are projected (fast at 4K)
    viewBox(proj) {
      const a = proj.invert([-200, -200]), b = proj.invert([W + 200, H + 200]);
      return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])];
    }
    static hit(bb, vb) { const [[w, s2], [e, n]] = bb; if (w > e) return true; return !(e < vb[0] || w > vb[2] || n < vb[1] || s2 > vb[3]); }
    mapPaths(proj, fine) {
      const vb = this.viewBox(proj), gp = this.d3.geoPath(proj), P2 = this.P2D, src = fine || this;
      const land = { type: 'MultiPolygon', coordinates: src.landParts.filter(x => Engine.hit(x.b, vb)).map(x => x.c) };
      const bor = { type: 'MultiLineString', coordinates: src.borderParts.filter(x => Engine.hit(x.b, vb)).map(x => x.c) };
      return { land: new P2(gp(land) || ''), borders: new P2(gp(bor) || ''), grat: new P2(gp(this.grat) || '') };
    }
    countryPath(proj, name, fine) {
      const f = (fine && fine.byName[String(name).toLowerCase()]) || this.byName[String(name).toLowerCase()]; if (!f) return null;
      return new this.P2D(this.d3.geoPath(proj)(f) || '');
    }

    // ---- image cache: graded / blurred copies made once ----
    img(name) { const im = this.images[name]; return im || null; }
    imgSize(im) { return [im.naturalWidth || im.width, im.naturalHeight || im.height]; }
    graded(name, mode) {
      const key = name + '|' + mode; if (this.cache[key]) return this.cache[key];
      const im = this.img(name); if (!im) return null;
      if (!mode || mode === 'none' || mode === 'color') { this.cache[key] = im; return im; }
      const [iw, ih] = this.imgSize(im); const s = Math.min(1, 3840 / iw); const w = Math.round(iw * s), h = Math.round(ih * s);
      const c = this.mk(w, h), x = c.getContext('2d'); x.drawImage(im, 0, 0, w, h);
      const id = x.getImageData(0, 0, w, h), d = id.data;
      for (let i = 0; i < d.length; i += 4) {
        const l = 0.3 * d[i] + 0.59 * d[i + 1] + 0.11 * d[i + 2];
        if (mode === 'bw') { const v = (l - 128) * 1.08 + 128; d[i] = d[i + 1] = d[i + 2] = v; }
        else { d[i] = l * 1.07 + 8; d[i + 1] = l * 0.96 + 4; d[i + 2] = l * 0.78; } // sepia
      }
      x.putImageData(id, 0, 0); this.cache[key] = c; return c;
    }
    blurred(name) {
      const key = name + '|blur'; if (this.cache[key]) return this.cache[key];
      const im = this.img(name); if (!im) return null;
      let src = im, [w, h] = this.imgSize(im);
      while (w > 48) { const nw = Math.max(24, Math.round(w / 2)), nh = Math.max(14, Math.round(h / 2)); const c = this.mk(nw, nh); c.getContext('2d').drawImage(src, 0, 0, nw, nh); src = c; w = nw; h = nh; }
      const out = this.mk(480, 270), o = out.getContext('2d'); o.imageSmoothingQuality = 'high';
      const [iw, ih] = [w, h]; const s = Math.max(480 / iw, 270 / ih); o.drawImage(src, (480 - iw * s) / 2, (270 - ih * s) / 2, iw * s, ih * s);
      this.cache[key] = out; return out;
    }

    // ======================================================================
    // FRAME
    drawFrame(ctx, t) {
      if (!this._prepared) this.prepare();
      const th = this.th;
      ctx.save();
      ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
      // active scenes with transitions
      const list = this.scenes;
      for (let i = 0; i < list.length; i++) {
        const s = list[i], next = list[i + 1];
        const tr = (next && next.trans) || 'fade';
        const tdur = tr === 'cut' ? 0 : tr === 'black' ? 0.5 : tr === 'flash' ? 0.3 : (next && next.transDur) || 0.5;
        const visibleEnd = next ? next.start + (tr === 'black' ? 0 : tdur) : s.end + 1;
        if (t < s.start - 1e-6 || t > visibleEnd) continue;
        const mytr = s.trans || 'fade', mydur = mytr === 'cut' ? 0 : mytr === 'black' ? 0.5 : mytr === 'flash' ? 0.3 : (s.transDur || 0.5);
        let alpha = 1;
        if (i > 0 && (mytr === 'fade') && mydur > 0) alpha = ease.sine(prog(t, s.start, mydur));
        ctx.save(); ctx.globalAlpha = alpha;
        this.drawScene(ctx, s, t);
        ctx.restore();
        // dip to black around a 'black' transition into the next scene
        if (next && tr === 'black') { const a = prog(t, next.start - 0.28, 0.28); if (a > 0 && t <= next.start) { ctx.fillStyle = `rgba(0,0,0,${a})`; ctx.fillRect(0, 0, W, H); } }
        if (i > 0 && mytr === 'black') { const a = 1 - prog(t, s.start, 0.3); if (a > 0) { ctx.fillStyle = `rgba(0,0,0,${a})`; ctx.fillRect(0, 0, W, H); } }
        if (i > 0 && mytr === 'flash') { const a = 1 - prog(t, s.start, 0.3); if (a > 0) { ctx.fillStyle = `rgba(255,250,238,${a * 0.85})`; ctx.fillRect(0, 0, W, H); } }
      }
      // captions (optional)
      if (this.p.captions) this.drawCaptions(ctx, t);
      // finish: grade, grain, vignette, fade in / out
      ctx.globalAlpha = th.gradeA; ctx.fillStyle = `rgb(${th.grade.join(',')})`; ctx.globalCompositeOperation = 'multiply'; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
      ctx.drawImage(this.vignette, 0, 0);
      const gi = Math.floor(t * 12) % 4; ctx.globalAlpha = this.p.grain == null ? 0.045 : this.p.grain; ctx.globalCompositeOperation = 'overlay';
      ctx.drawImage(this.grain[gi], 0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
      const fin = 1 - prog(t, 0, 0.5), fout = prog(t, this.duration - 0.8, 0.8);
      const f = Math.max(fin, fout); if (f > 0) { ctx.fillStyle = `rgba(0,0,0,${f})`; ctx.fillRect(0, 0, W, H); }
      ctx.restore();
    }

    drawScene(ctx, s, t) {
      const lt = t - s.start, dur = Math.max(0.5, s.end - s.start);
      switch (s.type) {
        case 'photo': this.scPhoto(ctx, s, t, lt, dur); break;
        case 'prints': this.scPrints(ctx, s, t, lt, dur); break;
        case 'document': this.scDocument(ctx, s, t, lt, dur); break;
        case 'quote': this.scQuote(ctx, s, t, lt, dur); break;
        case 'map': this.scMap(ctx, s, t, lt, dur); break;
        case 'chapter': this.scChapter(ctx, s, t, lt, dur); break;
        case 'date': this.scDate(ctx, s, t, lt, dur); break;
        case 'counter': this.scCounterScene(ctx, s, t, lt, dur); break;
        case 'title': this.scTitle(ctx, s, t, lt, dur); break;
        case 'statement': this.scStatement(ctx, s, t, lt, dur); break;
        case 'timeline': this.scTimeline(ctx, s, t, lt, dur); break;
        case 'board': this.scBoard(ctx, s, t, lt, dur); break;
        case 'transcript': this.scTranscript(ctx, s, t, lt, dur); break;
        case 'headline': this.scHeadline(ctx, s, t, lt, dur); break;
        case 'bars': this.scBars(ctx, s, t, lt, dur); break;
        case 'thumb': this.scThumb(ctx, s); break;
        default: ctx.drawImage(this.bg, 0, 0);
      }
      if (s.tags) for (const g of s.tags) this.drawTag(ctx, g, t, s);
    }

    // camera helper: slow push for the whole scene (never static)
    camera(ctx, lt, dur, s, focus) {
      const mv = s.move || 'in', amt = s.amount == null ? 0.09 : s.amount;
      const pz = this.punch(s, s.start + lt); if (pz !== 1) { const px = focus ? focus[0] * W : W / 2, py = focus ? focus[1] * H : H / 2; ctx.translate(px, py); ctx.scale(pz, pz); ctx.translate(-px, -py); }
      const u = ease.sine(clamp(lt / (dur + 0.6)));
      let z = 1, dx = 0, dy = 0;
      if (mv === 'in') z = 1 + amt * u; else if (mv === 'out') z = 1 + amt * (1 - u);
      else if (mv === 'left') { z = 1 + amt; dx = lerp(1, -1, u) * amt * W * 0.42; }
      else if (mv === 'right') { z = 1 + amt; dx = lerp(-1, 1, u) * amt * W * 0.42; }
      else if (mv === 'up') { z = 1 + amt; dy = lerp(1, -1, u) * amt * H * 0.42; }
      else if (mv === 'down') { z = 1 + amt; dy = lerp(-1, 1, u) * amt * H * 0.42; }
      const fx = focus ? focus[0] * W : W / 2, fy = focus ? focus[1] * H : H / 2;
      ctx.translate(fx + dx, fy + dy); ctx.scale(z, z); ctx.translate(-fx, -fy);
    }

    // quick zoom punch on a spoken word: "punch": {"at": 12.4, "amount": 0.08} (or a list of them)
    punch(s, t) { let z = 1; for (const pu of [].concat(s.punch || [])) { const p = ease.out(prog(t, pu.at, pu.dur || 0.35)); z *= 1 + (pu.amount == null ? 0.08 : pu.amount) * p; } return z; }

    // camera path across a big painting or photo: "path": [{"at": 0, "focus": [0.3, 0.4], "zoom": 1.6}, {"at": 3.2, "focus": [0.7, 0.5], "zoom": 1.25}]
    pathCam(s, t) {
      const ks = s.path; let a = ks[0], b = null, u = 0;
      for (let i = 1; i < ks.length; i++) if (t >= ks[i].at) { const d = ks[i].dur || 1.4; if (t < ks[i].at + d) { a = ks[i - 1]; b = ks[i]; u = ease.io((t - ks[i].at) / d); break; } a = ks[i]; }
      const fa = a.focus || [0.5, 0.5], za = a.zoom || 1.2; if (!b) return { f: fa, z: za };
      const fb = b.focus || [0.5, 0.5], zb = b.zoom || 1.2; return { f: [lerp(fa[0], fb[0], u), lerp(fa[1], fb[1], u)], z: lerp(za, zb, u) };
    }

    // ---------------- PHOTO ----------------
    scPhoto(ctx, s, t, lt, dur) {
      const im0 = this.img(s.img);
      if (!im0) return this.missing(ctx, s.img);
      if (s.path && s.path.length && !s.framed) { // pan across details, filling the frame
        const [iw, ih] = this.imgSize(im0), sc = Math.max(W / iw, H / ih), w = iw * sc, h = ih * sc, x = (W - w) / 2, y = (H - h) / 2;
        const c = this.pathCam(s, t), z = Math.max(1, c.z * (1 + 0.025 * ease.sine(clamp(lt / (dur + 0.6))))) * this.punch(s, t);
        const cx = clamp(x + c.f[0] * w, x + W / (2 * z), x + w - W / (2 * z)), cy = clamp(y + c.f[1] * h, y + H / (2 * z), y + h - H / (2 * z));
        ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy);
        const grade = s.grade || 'none'; ctx.drawImage(this.graded(s.img, grade), x, y, w, h);
        if (s.colorAt != null && grade !== 'none') { ctx.globalAlpha = ease.sine(prog(t, s.colorAt, 1.2)); ctx.drawImage(im0, x, y, w, h); ctx.globalAlpha = 1; }
        ctx.restore(); if (s.circle) this.drawCircleMark(ctx, s.circle, t); return;
      }
      const [iw, ih] = this.imgSize(im0); const ar = iw / ih;
      const known = this.p.imageSizes && this.p.imageSizes[s.img]; // real size on the user's PC (Claude may work from smaller review copies)
      const framed = s.framed != null ? s.framed : (ar < 1.25 || (known ? known[0] : iw) < 1100);
      const grade = s.grade || 'none';
      ctx.save();
      if (!framed) {
        this.camera(ctx, lt, dur, s, s.focus);
        const sc = Math.max(W / iw, H / ih), w = iw * sc, h = ih * sc;
        const fx = s.focus ? s.focus[0] : 0.5, fy = s.focus ? s.focus[1] : 0.5;
        const x = clamp(W / 2 - fx * w, W - w, 0), y = clamp(H / 2 - fy * h, H - h, 0);
        ctx.drawImage(this.graded(s.img, grade), x, y, w, h);
        if (s.colorAt != null && grade !== 'none') { ctx.globalAlpha = ease.sine(prog(t, s.colorAt, 1.2)); ctx.drawImage(im0, x, y, w, h); ctx.globalAlpha = 1; }
      } else {
        // blurred, darkened copy behind + framed print in the middle
        const bl = this.blurred(s.img); ctx.drawImage(bl, -40, -40, W + 80, H + 80);
        ctx.fillStyle = 'rgba(0,0,0,0.55)'; ctx.fillRect(0, 0, W, H);
        this.camera(ctx, lt, dur, s, null);
        const maxH = 820, maxW = 1300; const sc = Math.min(maxH / ih, maxW / iw); const w = iw * sc, h = ih * sc;
        const cx = (s.side === 'left' ? W * 0.36 : s.side === 'right' ? W * 0.64 : W / 2), x = cx - w / 2, y = H / 2 - h / 2;
        ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 18;
        ctx.fillStyle = '#e9e2d0'; ctx.fillRect(x - 10, y - 10, w + 20, h + 20);
        ctx.shadowColor = 'transparent';
        ctx.drawImage(this.graded(s.img, grade), x, y, w, h);
        if (s.colorAt != null && grade !== 'none') { ctx.globalAlpha = ease.sine(prog(t, s.colorAt, 1.2)); ctx.drawImage(im0, x, y, w, h); ctx.globalAlpha = 1; }
        ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 2; ctx.strokeRect(x, y, w, h);
      }
      ctx.restore();
      if (s.circle) this.drawCircleMark(ctx, s.circle, t);
    }

    drawCircleMark(ctx, c, t) { // red hand-drawn ellipse on a screen point [x,y,rx,ry] (design px)
      const p = ease.out(prog(t, c.at, c.dur || 0.55)); if (p <= 0) return;
      const [x, y, rx, ry] = c.box; const r = rng(hashStr(String(c.at)));
      ctx.save(); ctx.strokeStyle = colorOf(c.color || 'accent', this.th); ctx.lineWidth = 6; ctx.lineCap = 'round';
      ctx.beginPath(); const N = 80, end = Math.floor(N * 1.12 * p);
      for (let i = 0; i <= end; i++) { const a = -Math.PI / 2 + (i / N) * Math.PI * 2; const wob = 1 + Math.sin(i * 0.4 + r() * 0.2) * 0.02 + (i / N) * 0.04; const px = x + Math.cos(a) * rx * wob, py = y + Math.sin(a) * ry * wob; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
      ctx.stroke(); ctx.restore();
    }

    // ---------------- PRINTS (photo cards dropping on the table) ----------------
    scPrints(ctx, s, t, lt, dur) {
      ctx.save(); ctx.drawImage(this.bg, 0, 0);
      this.camera(ctx, lt, dur, Object.assign({ move: 'in', amount: 0.05 }, s), null);
      const items = s.items || []; const n = items.length; const r = rng(hashStr(s.start + 'p'));
      const slots = {
        1: [[0.5, 0.48, 0.0]], 2: [[0.33, 0.47, -3], [0.67, 0.52, 3]],
        3: [[0.21, 0.46, -3.5], [0.5, 0.53, 2], [0.79, 0.45, -2]],
        4: [[0.24, 0.36, -3], [0.55, 0.33, 2], [0.32, 0.72, 2.5], [0.7, 0.7, -2.5]],
      }[Math.min(4, Math.max(1, n))];
      const maxH = n <= 1 ? 720 : n === 2 ? 560 : n === 3 ? 440 : 360, maxW = n <= 1 ? 1200 : n === 2 ? 760 : n === 3 ? 470 : 520;
      items.slice(0, 4).forEach((it, i) => {
        const p = prog(t, it.at != null ? it.at : s.start + i * 0.8, 0.55); if (p <= 0) return;
        const im = this.img(it.img); const [sx, sy, rot] = slots[i];
        let iw = 4, ih = 3; if (im) [iw, ih] = this.imgSize(im);
        const sc = Math.min(maxH / ih, maxW / iw), w = iw * sc, h = ih * sc;
        const bpad = 16, cap = it.caption ? 54 : 16;
        const e = ease.back(p), dropS = lerp(1.12, 1, e), dy = lerp(-50, 0, ease.out(p));
        ctx.save(); ctx.globalAlpha = clamp(p * 3);
        ctx.translate(sx * W, sy * H + dy); ctx.rotate(((rot + (r() - 0.5)) * Math.PI) / 180); ctx.scale(dropS, dropS);
        ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 14 * (1 - p * 0.4);
        ctx.fillStyle = '#efe9dc'; ctx.fillRect(-w / 2 - bpad, -h / 2 - bpad, w + bpad * 2, h + bpad + cap);
        ctx.shadowColor = 'transparent';
        if (im) ctx.drawImage(this.graded(it.img, it.grade || s.grade || 'none'), -w / 2, -h / 2, w, h); else { ctx.fillStyle = '#555'; ctx.fillRect(-w / 2, -h / 2, w, h); }
        if (it.caption) {
          ctx.fillStyle = '#2b2620'; const capS = fitSize(ctx, it.caption.toUpperCase(), 700, MONO, 24, w - 10, 1.5, 13);
          setFont(ctx, 700, capS, MONO); ctx.textBaseline = 'middle';
          spacedText(ctx, it.caption.toUpperCase(), 0, h / 2 + cap / 2 - 2, 1.5 * capS / 24, 'center');
        }
        ctx.restore();
      });
      ctx.restore();
    }

    // ---------------- DOCUMENT (real scan, zoom + highlighter) ----------------
    scDocument(ctx, s, t, lt, dur) {
      ctx.save(); ctx.drawImage(this.bg, 0, 0);
      const im = this.img(s.img); if (!im) { ctx.restore(); return this.missing(ctx, s.img); }
      const [iw, ih] = this.imgSize(im);
      const base = Math.min(880 / ih, 1500 / iw); // page fits the frame
      const enter = ease.out(prog(lt, 0, 0.9));
      const zAt = s.zoomAt != null ? s.zoomAt - s.start : 1.1;
      const zp = ease.io(prog(lt, zAt, 1.5));
      // target: focus rect fills ~1500px width
      const f = s.focus || [0.08, 0.3, 0.92, 0.55];
      const fw = (f[2] - f[0]) * iw, fh = (f[3] - f[1]) * ih;
      const zoomScale = Math.min(1560 / fw, 760 / fh);
      const sc = lerp(base, Math.max(base, zoomScale), zp);
      const fcx = lerp(0.5, (f[0] + f[2]) / 2, zp) * iw, fcy = lerp(0.5, (f[1] + f[3]) / 2, zp) * ih;
      const drift = ease.sine(clamp(lt / (dur + 0.5))) * 0.04; // keeps moving after the zoom
      const S = sc * (1 + drift);
      ctx.translate(W / 2, H / 2 + lerp(60, 0, enter)); ctx.rotate(lerp(-2.5, -0.6, enter) * (1 - zp) * Math.PI / 180);
      ctx.scale(S, S); ctx.translate(-fcx, -fcy);
      ctx.globalAlpha = clamp(enter * 1.6);
      ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 40 / S; ctx.shadowOffsetY = 16 / S;
      ctx.fillStyle = '#ddd5c2'; ctx.fillRect(-4 / S, -4 / S, iw + 8 / S, ih + 8 / S); ctx.shadowColor = 'transparent';
      ctx.drawImage(this.graded(s.img, s.grade || 'none'), 0, 0, iw, ih);
      // highlighter strokes
      ctx.globalCompositeOperation = 'multiply';
      for (const hl of s.highlights || []) {
        const p = ease.io(prog(t, hl.at, hl.dur || 0.8)); if (p <= 0) continue;
        const [x0, y0, x1, y1] = hl.rect; const x = x0 * iw, y = y0 * ih, w = (x1 - x0) * iw, h = (y1 - y0) * ih;
        ctx.fillStyle = hl.color || 'rgba(246,212,72,0.78)';
        ctx.beginPath(); ctx.moveTo(x - h * 0.15, y + h * 0.08); ctx.lineTo(x + w * p, y); ctx.lineTo(x + w * p + h * 0.1, y + h); ctx.lineTo(x - h * 0.1, y + h * 0.95); ctx.closePath(); ctx.fill();
      }
      ctx.globalCompositeOperation = 'source-over';
      ctx.restore();
    }

    // ---------------- QUOTE (typed transcription when no scan exists) ----------------
    scQuote(ctx, s, t, lt, dur) {
      ctx.save(); ctx.drawImage(this.bg, 0, 0);
      this.camera(ctx, lt, dur, Object.assign({ move: 'in', amount: 0.05 }, s), null);
      const enter = ease.out(prog(lt, 0, 0.8));
      const pw = 1240; setFont(ctx, 400, 40, MONO); const lines = wrap(ctx, s.text, pw - 160); const lh = 58;
      const ph = 210 + lines.length * lh;
      ctx.translate(W / 2, H / 2 + lerp(50, 0, enter)); ctx.rotate(-0.8 * Math.PI / 180); ctx.globalAlpha = clamp(enter * 1.5);
      ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 36; ctx.shadowOffsetY = 14;
      ctx.drawImage(this.paperTex, -pw / 2, -ph / 2, pw, ph); ctx.shadowColor = 'transparent';
      ctx.fillStyle = '#5a4b3a'; setFont(ctx, 700, 20, MONO); ctx.textBaseline = 'alphabetic';
      spacedText(ctx, (s.label || 'TRANSCRIPTION').toUpperCase(), -pw / 2 + 80, -ph / 2 + 70, 3, 'left');
      // words + highlight synced
      const words = s.text.split(/\s+/); const hls = s.highlights || []; let wi = 0;
      setFont(ctx, 400, 40, MONO);
      lines.forEach((ln, li) => {
        let x = -pw / 2 + 80; const y = -ph / 2 + 140 + li * lh;
        for (const w of ln.split(' ')) {
          const ww = ctx.measureText(w + ' ').width;
          for (const h of hls) if (wi >= h.from && wi <= h.to) {
            const p = ease.io(prog(t, h.at + (wi - h.from) * (h.dur || 0.9) / Math.max(1, h.to - h.from + 1), 0.25));
            if (p > 0) { ctx.fillStyle = 'rgba(240,200,60,0.6)'; ctx.fillRect(x - 4, y - 34, ctx.measureText(w).width * p + 8, 46); }
          }
          ctx.fillStyle = '#231d16'; ctx.fillText(w, x, y); x += ww; wi++;
        }
      });
      if (s.source) { ctx.fillStyle = '#6b5a45'; setFont(ctx, 400, 26, SERIF, true); ctx.textAlign = 'right'; ctx.fillText('— ' + s.source, pw / 2 - 80, ph / 2 - 50); }
      ctx.restore();
    }

    // ---------------- MAP ----------------
    projAt(views, t) {
      // views: [{at, center:[lon,lat], span (degrees of width), dur}]
      let v0 = views[0], v1 = null, u = 0;
      for (let i = 1; i < views.length; i++) { if (t >= views[i].at) { const d = views[i].dur || 2.4; if (t < views[i].at + d) { v0 = views[i - 1]; v1 = views[i]; u = ease.io((t - views[i].at) / d); } else v0 = views[i]; } }
      let span = v0.span, c = v0.center;
      if (v1) {
        span = Math.exp(lerp(Math.log(v0.span), Math.log(v1.span), u));
        let w = u; if (Math.abs(v0.span - v1.span) / Math.max(v0.span, v1.span) > 0.15) w = clamp((1 / span - 1 / v0.span) / (1 / v1.span - 1 / v0.span));
        c = [lerp(v0.center[0], v1.center[0], w), lerp(v0.center[1], v1.center[1], w)];
      }
      span = Math.max(span, 2.5); const k = W / (span * Math.PI / 180);
      return { proj: this.d3.geoMercator().center(c).scale(k).translate([W / 2, H / 2]).precision(0), k, span };
    }

    scMap(ctx, s, t, lt, dur) {
      const th = this.th, d3 = this.d3;
      if (!this.land) { ctx.drawImage(this.bg, 0, 0); return; }
      const views = (s.views && s.views.length) ? s.views : [{ at: s.start, center: [10, 50], span: 40 }];
      const breathe = 1 + 0.035 * ease.sine(clamp(lt / (dur + 0.5))); // slow push, never static
      const { proj, k, span } = this.projAt(views, t); proj.scale(proj.scale() * breathe * this.punch(s, t));
      const fine = span < 14 ? this.fine() : null; const P = this.mapPaths(proj, fine);
      ctx.save();
      const sg = ctx.createLinearGradient(0, 0, 0, H); sg.addColorStop(0, th.sea); sg.addColorStop(1, th.seaDeep); ctx.fillStyle = sg; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = 'rgba(255,255,255,0.05)'; ctx.lineWidth = 1; ctx.stroke(P.grat);
      ctx.lineJoin = 'round'; for (const [lw, a] of [[46, 0.035], [30, 0.05], [18, 0.07], [8, 0.1]]) { ctx.strokeStyle = `rgba(235,240,245,${a})`; ctx.lineWidth = lw; ctx.stroke(P.land); } // old-map water lines along the coast
      ctx.fillStyle = th.land; ctx.fill(P.land);
      ctx.save(); ctx.clip(P.land);
      for (const fl of s.fills || []) {
        let p = ease.out(prog(t, fl.at, fl.dur || 0.8)); if (fl.until != null) p *= 1 - prog(t, fl.until, 0.6); if (p <= 0) continue;
        for (const nm of [].concat(fl.country)) {
          const fp = this.countryPath(proj, nm, fine); if (!fp) continue;
          ctx.globalAlpha = p * (fl.opacity || 0.85); ctx.fillStyle = colorOf(fl.color || 'red', th); ctx.fill(fp);
          if (fl.outline) { ctx.globalAlpha = p; ctx.strokeStyle = colorOf(fl.outline, th); ctx.lineWidth = 4; ctx.stroke(fp); }
        }
        ctx.globalAlpha = 1;
      }
      const anchor = proj([0, 45]); const ts = clamp(k / 2500, 0.5, 2) * 1024;
      ctx.globalAlpha = 0.45; ctx.globalCompositeOperation = 'overlay';
      const ox = ((anchor[0] % ts) + ts) % ts - ts, oy = ((anchor[1] % ts) + ts) % ts - ts;
      for (let x = ox; x < W; x += ts) for (let y = oy; y < H; y += ts) ctx.drawImage(this.landTex, x, y, ts, ts);
      ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
      ctx.restore();
      ctx.strokeStyle = th.ink; ctx.globalAlpha = 0.55; ctx.lineWidth = 1.3; ctx.stroke(P.borders);
      ctx.globalAlpha = 0.75; ctx.lineWidth = 1.6; ctx.stroke(P.land); ctx.globalAlpha = 1;
      for (const hl of s.outlines || []) {
        const p = ease.out(prog(t, hl.at, 0.8)); if (p <= 0) continue; const fp = this.countryPath(proj, hl.country, fine); if (!fp) continue;
        ctx.save(); ctx.strokeStyle = colorOf(hl.color || 'gold', th); ctx.globalAlpha = p * 0.35; ctx.lineWidth = 12; ctx.stroke(fp);
        ctx.globalAlpha = p; ctx.lineWidth = 3.5; ctx.stroke(fp); ctx.restore();
      }
      // routes and arrows
      for (const r of s.routes || []) this.drawRoute(ctx, proj, r, t);
      for (const a of s.arrows || []) this.drawRoute(ctx, proj, Object.assign({ arrow: true, curve: 0.18 }, a, { coords: [a.from, a.to] }), t);
      // unit markers
      for (const u of s.units || []) this.drawUnits(ctx, proj, u, t);
      // labels
      for (const lb of s.labels || []) {
        const p = ease.out(prog(t, lb.at, 0.7)); if (p <= 0) continue; const pt = proj(lb.lonlat); if (!pt) continue;
        const size = lb.size || 62; ctx.save(); ctx.globalAlpha = p; ctx.textBaseline = 'middle';
        setFont(ctx, 700, size, SERIF); ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = 8;
        ctx.fillStyle = lb.color ? colorOf(lb.color, th) : (lb.light ? '#f2ead8' : '#3a2c1d');
        spacedText(ctx, String(lb.text).toUpperCase(), pt[0], pt[1], size * 0.14, 'center'); ctx.restore();
      }
      // points
      for (const pnt of s.points || []) {
        const p = ease.back(prog(t, pnt.at, 0.5)); if (p <= 0) continue; const pt = proj(pnt.lonlat); if (!pt) continue;
        ctx.save(); ctx.fillStyle = colorOf(pnt.color || 'accent', th); ctx.strokeStyle = '#f4ecdc'; ctx.lineWidth = 3;
        ctx.shadowColor = 'rgba(0,0,0,0.4)'; ctx.shadowBlur = 8; ctx.beginPath(); ctx.arc(pt[0], pt[1], 13 * p, 0, Math.PI * 2); ctx.fill(); ctx.shadowColor = 'transparent'; ctx.lineWidth = 3.5; ctx.stroke();
        if (pnt.pulse) { const q = ((t - pnt.at) % 1.6) / 1.6; ctx.globalAlpha = 1 - q; ctx.beginPath(); ctx.arc(pt[0], pt[1], 13 + q * 46, 0, Math.PI * 2); ctx.strokeStyle = colorOf(pnt.color || 'accent', th); ctx.stroke(); ctx.globalAlpha = 1; }
        if (pnt.name) { const fs = pnt.size || 44; setFont(ctx, 700, fs, SERIF); ctx.textBaseline = 'middle'; ctx.globalAlpha = clamp(p);
          const up = pnt.labelPos === 'above', dn = pnt.labelPos === 'below', ty = pt[1] + (up ? -fs * 0.85 : dn ? fs * 0.85 : 0), tx = (up || dn) ? pt[0] : pt[0] + (pnt.labelLeft ? -24 : 24);
          ctx.textAlign = (up || dn) ? 'center' : pnt.labelLeft ? 'right' : 'left'; ctx.lineJoin = 'round'; ctx.lineWidth = fs * 0.22; ctx.strokeStyle = 'rgba(240,230,208,0.92)'; ctx.strokeText(pnt.name, tx, ty); ctx.fillStyle = '#24190f'; ctx.fillText(pnt.name, tx, ty); }
        ctx.restore();
      }
      // callout box
      if (s.callout) this.drawCallout(ctx, proj, s.callout, t);
      ctx.restore();
    }

    drawRoute(ctx, proj, r, t) {
      const p = ease.io(prog(t, r.at, r.dur || 1.6)); if (p <= 0) return;
      const d3 = this.d3; const pts = [];
      const cs = r.coords; for (let i = 0; i < cs.length - 1; i++) { const ip = d3.geoInterpolate(cs[i], cs[i + 1]); for (let j = 0; j < 24; j++) pts.push(proj(ip(j / 24))); }
      pts.push(proj(cs[cs.length - 1]));
      if (r.curve && pts.length > 2) { // bend straight arrows a little
        const a = pts[0], b = pts[pts.length - 1], nx = -(b[1] - a[1]), ny = b[0] - a[0];
        for (let i = 0; i < pts.length; i++) { const u = i / (pts.length - 1), k = Math.sin(Math.PI * u) * r.curve; pts[i] = [pts[i][0] + nx * k, pts[i][1] + ny * k]; }
      }
      let total = 0; const segs = []; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); segs.push(l); total += l; }
      const want = total * p; let acc = 0;
      ctx.save(); ctx.strokeStyle = colorOf(r.color || 'accent', this.th); ctx.lineWidth = r.width || 5; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      if (r.dashed) ctx.setLineDash([14, 12]);
      ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = 6;
      ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); let end = pts[0], prev = pts[0];
      for (let i = 1; i < pts.length; i++) {
        if (acc + segs[i - 1] >= want) { const u = (want - acc) / (segs[i - 1] || 1); end = [lerp(pts[i - 1][0], pts[i][0], u), lerp(pts[i - 1][1], pts[i][1], u)]; prev = pts[i - 1]; ctx.lineTo(end[0], end[1]); break; }
        acc += segs[i - 1]; ctx.lineTo(pts[i][0], pts[i][1]); prev = pts[i - 1]; end = pts[i];
      }
      ctx.stroke(); ctx.setLineDash([]);
      if (r.arrow && p > 0.05) { const ang = Math.atan2(end[1] - prev[1], end[0] - prev[0]); const s2 = 22; ctx.fillStyle = ctx.strokeStyle;
        ctx.beginPath(); ctx.moveTo(end[0] + Math.cos(ang) * s2 * 0.6, end[1] + Math.sin(ang) * s2 * 0.6); ctx.lineTo(end[0] + Math.cos(ang + 2.5) * s2, end[1] + Math.sin(ang + 2.5) * s2); ctx.lineTo(end[0] + Math.cos(ang - 2.5) * s2, end[1] + Math.sin(ang - 2.5) * s2); ctx.closePath(); ctx.fill(); }
      ctx.restore();
    }

    drawUnits(ctx, proj, u, t) {
      const th = this.th; const col = colorOf(u.color || 'accent', th);
      u.coords.forEach((c, i) => {
        const p = ease.back(prog(t, u.at + i * (u.stagger == null ? 0.08 : u.stagger), 0.35)); if (p <= 0) return; const pt = proj(c); if (!pt) return;
        const w = 34 * p, h = 22 * p; ctx.save(); ctx.translate(pt[0], pt[1]);
        ctx.fillStyle = 'rgba(244,236,220,0.92)'; ctx.strokeStyle = col; ctx.lineWidth = 2.5; ctx.fillRect(-w / 2, -h / 2, w, h); ctx.strokeRect(-w / 2, -h / 2, w, h);
        ctx.beginPath(); ctx.ellipse(0, 0, w * 0.3, h * 0.26, 0, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
      });
    }

    drawCallout(ctx, proj, c, t) {
      const p = ease.out(prog(t, c.at, 0.6)); if (p <= 0) return; const pt = proj(c.lonlat); if (!pt) return;
      const th = this.th; const bx = pt[0] + (c.dx == null ? -260 : c.dx), by = pt[1] + (c.dy == null ? -120 : c.dy);
      setFont(ctx, 700, 38, SERIF); const w1 = ctx.measureText(c.title).width; setFont(ctx, 400, 26, SERIF, true); const w2 = c.sub ? ctx.measureText(c.sub).width : 0;
      const bw = Math.max(w1, w2) + 48, bh = c.sub ? 104 : 66;
      ctx.save(); ctx.globalAlpha = p;
      ctx.strokeStyle = '#f2ead8'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(pt[0], pt[1]); ctx.lineTo(bx + bw / 2, by + bh / 2); ctx.stroke();
      ctx.fillStyle = 'rgba(18,14,10,0.88)'; ctx.fillRect(bx, by, bw * ease.out(p), bh);
      ctx.fillStyle = '#f4ecdc'; ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left'; setFont(ctx, 700, 38, SERIF); ctx.fillText(c.title, bx + 24, by + 48);
      if (c.sub) { setFont(ctx, 400, 26, SERIF, true); ctx.fillStyle = '#cfc4ad'; ctx.fillText(c.sub, bx + 24, by + 84); }
      ctx.restore();
    }

    // ---------------- CARDS ----------------
    scChapter(ctx, s, t, lt, dur) {
      const th = this.th; ctx.save(); ctx.drawImage(this.bg, 0, 0);
      const z = 1 + 0.04 * ease.sine(clamp(lt / (dur + 0.5))); ctx.translate(W / 2, H / 2); ctx.scale(z, z);
      const a1 = ease.out(prog(lt, 0.05, 0.5)), a2 = ease.out(prog(lt, 0.2, 0.7));
      ctx.textBaseline = 'middle'; ctx.fillStyle = th.accent; ctx.globalAlpha = a1;
      setFont(ctx, 700, 30, SANS); spacedText(ctx, (s.num || 'CHAPTER ONE').toUpperCase(), 0, -96, 9, 'center');
      ctx.strokeStyle = 'rgba(243,234,216,0.5)'; ctx.lineWidth = 1.5; const rl = 260 * a1; ctx.beginPath(); ctx.moveTo(-rl, -50); ctx.lineTo(rl, -50); ctx.stroke();
      ctx.globalAlpha = a2; ctx.fillStyle = th.text; const ts = fitSize(ctx, s.title || '', 600, SERIF, 104, 1600, 0, 40); setFont(ctx, 600, ts, SERIF);
      ctx.textAlign = 'center'; ctx.fillText(s.title || '', 0, 40 + (1 - a2) * 20);
      ctx.restore();
    }

    scDate(ctx, s, t, lt, dur) {
      const th = this.th; ctx.save(); ctx.drawImage(this.bg, 0, 0);
      const z = 1 + 0.05 * ease.sine(clamp(lt / (dur + 0.5))); ctx.translate(W / 2, H / 2); ctx.scale(z, z);
      const big = String(s.big || ''), sub = String(s.sub || '');
      setFont(ctx, 700, 210, SERIF); ctx.textBaseline = 'middle';
      // flip-in letters one by one
      const sp = 14; const tw = spacedWidth(ctx, big, sp); let x = -tw / 2;
      [...big].forEach((ch, i) => { const p = ease.back(prog(lt, 0.15 + i * 0.07, 0.45)); const cw = ctx.measureText(ch).width; if (p > 0) { ctx.save(); ctx.translate(x + cw / 2, -40); ctx.scale(1, clamp(p, 0, 1.2)); ctx.globalAlpha = clamp(p); ctx.fillStyle = th.text; ctx.textAlign = 'center'; ctx.fillText(ch, 0, 0); ctx.restore(); } x += cw + sp; });
      const a = ease.out(prog(lt, 0.5 + big.length * 0.07, 0.6)); ctx.globalAlpha = a; ctx.fillStyle = th.accent; setFont(ctx, 700, 50, MONO);
      spacedText(ctx, sub.toUpperCase(), 0, 120, 8, 'center');
      ctx.restore();
    }

    scCounterScene(ctx, s, t, lt, dur) {
      ctx.save(); ctx.drawImage(this.bg, 0, 0); const z = 1 + 0.05 * ease.sine(clamp(lt / (dur + 0.5))); ctx.translate(W / 2, H / 2); ctx.scale(z, z);
      this.counterCard(ctx, s, t, 0, 0, 1.4); ctx.restore();
    }

    counterCard(ctx, c, t, cx, cy, sc) {
      const th = this.th; const at = c.at != null ? c.at : c.start;
      const p = ease.out(prog(t, at, 0.45)); if (p <= 0) return;
      const run = ease.out(prog(t, at + 0.2, c.dur || 1.8)); const val = Math.round(lerp(c.from || 0, c.to || 0, run));
      const txt = (c.prefix || '') + val.toLocaleString('en-US') + (c.suffix || '');
      ctx.save(); ctx.translate(cx, cy); ctx.scale(sc * lerp(0.9, 1, p), sc * lerp(0.9, 1, p)); ctx.globalAlpha = clamp(p * 1.5); ctx.rotate(-1 * Math.PI / 180);
      setFont(ctx, 700, 120, SERIF); const nw = Math.max(ctx.measureText((c.prefix || '') + (c.to || 0).toLocaleString('en-US') + (c.suffix || '')).width, 200);
      const bw = nw + 120, bh = c.label ? 250 : 190;
      ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 12; ctx.drawImage(this.paperTex, -bw / 2, -bh / 2, bw, bh); ctx.shadowColor = 'transparent';
      ctx.fillStyle = th.accent; ctx.textBaseline = 'middle'; ctx.textAlign = 'center'; ctx.fillText(txt, 0, c.label ? -30 : 0);
      if (c.label) { ctx.fillStyle = '#3a2c1d'; setFont(ctx, 700, 34, SERIF); spacedText(ctx, c.label.toUpperCase(), 0, 70, 5, 'center'); }
      ctx.restore();
    }

    scTitle(ctx, s, t, lt, dur) {
      const th = this.th; ctx.save(); ctx.drawImage(this.bg, 0, 0);
      const z = 1 + 0.04 * ease.sine(clamp(lt / (dur + 0.5))); ctx.translate(W / 2, H / 2); ctx.scale(z, z);
      const a = ease.out(prog(lt, 0.2, 1.0)); ctx.globalAlpha = a; ctx.fillStyle = th.text; ctx.textBaseline = 'middle';
      const ts = fitSize(ctx, s.text || '', 600, SERIF, 96, 1600, 0, 40); setFont(ctx, 600, ts, SERIF); ctx.textAlign = 'center'; ctx.fillText(s.text || '', 0, -20);
      if (s.sub) { ctx.globalAlpha = ease.out(prog(lt, 0.7, 0.8)); ctx.fillStyle = th.accent; setFont(ctx, 700, 28, SANS); spacedText(ctx, s.sub.toUpperCase(), 0, 70, 7, 'center'); }
      ctx.restore();
    }

    scStatement(ctx, s, t, lt, dur) { // one big line of text (a thesis / a question), word by word
      const th = this.th; ctx.save(); ctx.drawImage(this.bg, 0, 0);
      const z = 1 + 0.04 * ease.sine(clamp(lt / (dur + 0.5))); ctx.translate(W / 2, H / 2); ctx.scale(z, z);
      setFont(ctx, 500, s.size || 92, SERIF); const lines = wrap(ctx, s.text || '', 1500); const lh = (s.size || 92) * 1.22;
      let wi = 0; const words = (s.text || '').split(/\s+/); const per = s.wordTimes || null;
      lines.forEach((ln, li) => {
        const y = (li - (lines.length - 1) / 2) * lh; const lw = ctx.measureText(ln).width; let x = -lw / 2;
        for (const w of ln.split(' ')) { const at = per ? per[wi] : s.start + 0.2 + wi * 0.12; const p = ease.out(prog(t, at, 0.4));
          ctx.globalAlpha = p; ctx.fillStyle = (s.accentWords || []).includes(wi) ? th.accent : th.text; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(w, x, y + (1 - p) * 14); x += ctx.measureText(w + ' ').width; wi++; }
      });
      ctx.restore();
    }

    // ---------------- CLAUDE-MADE SCENES (no archive image needed) ----------------
    // small honesty label used by recreations (same look as the 'note' tag)
    honesty(ctx, text, t, at) {
      if (!text) return; ctx.save(); ctx.globalAlpha = ease.out(prog(t, at, 0.6)) * 0.85; setFont(ctx, 700, 20, SANS);
      ctx.fillStyle = 'rgba(243,234,216,0.8)'; ctx.textBaseline = 'alphabetic'; spacedText(ctx, String(text).toUpperCase(), W - 110, H - 70, 2.5, 'right'); ctx.restore();
    }

    // TIMELINE: a line draws itself, dated events pop on their words, the newest one in the accent color
    scTimeline(ctx, s, t, lt, dur) {
      const th = this.th; ctx.save(); ctx.drawImage(this.bg, 0, 0);
      this.camera(ctx, lt, dur, Object.assign({ move: 'in', amount: 0.04 }, s), null);
      const ev = (s.events || []).slice(0, 6), n = Math.max(1, ev.length);
      const x0 = 190, x1 = W - 190, y = s.title ? 590 : 550, sp = (x1 - x0) / n;
      const xs = ev.map((e, i) => x0 + sp * (i + 0.5));
      if (s.title) { ctx.globalAlpha = ease.out(prog(lt, 0.1, 0.6)); ctx.fillStyle = th.accent; setFont(ctx, 700, 30, SANS); ctx.textBaseline = 'middle'; spacedText(ctx, s.title.toUpperCase(), W / 2, 150, 8, 'center'); ctx.globalAlpha = 1; }
      // base line, then the accent line growing to the newest event
      const base = ease.out(prog(lt, 0, 0.9));
      ctx.strokeStyle = 'rgba(243,234,216,0.32)'; ctx.lineWidth = 4; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(lerp(x0, x1, base), y); ctx.stroke();
      let reach = x0;
      ev.forEach((e, i) => { const at = e.at != null ? e.at : s.start + 0.6 + i * 0.9; const p = ease.io(prog(t, at - 0.35, 0.5)); if (p > 0) reach = lerp(i ? xs[i - 1] : x0, xs[i], p); });
      if (reach > x0) { ctx.strokeStyle = th.accent; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(reach, y); ctx.stroke(); }
      let newest = -1; ev.forEach((e, i) => { if (t >= (e.at != null ? e.at : s.start + 0.6 + i * 0.9)) newest = i; });
      const lw = Math.min(440, sp * 2 - 40), DS = 52, TS = 34, TL = 42;
      ev.forEach((e, i) => {
        const at = e.at != null ? e.at : s.start + 0.6 + i * 0.9; const p = prog(t, at, 0.45); if (p <= 0) return;
        const up = i % 2 === 0, x = xs[i], act = i === newest || i === s.highlight;
        ctx.save(); ctx.globalAlpha = clamp(p * 2);
        const r = 15 * ease.back(p); ctx.fillStyle = act ? th.accent : th.text; ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = th.bg; ctx.lineWidth = 4; ctx.stroke();
        const tick = 70 * ease.out(p); ctx.strokeStyle = 'rgba(243,234,216,0.45)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, y + (up ? -22 : 22)); ctx.lineTo(x, y + (up ? -22 - tick : 22 + tick)); ctx.stroke();
        const q = ease.out(prog(t, at + 0.1, 0.5)); ctx.globalAlpha = q; ctx.textAlign = 'center';
        setFont(ctx, 600, DS, SERIF); const ds = fitSize(ctx, String(e.date || ''), 600, SERIF, DS, lw, 0, 24); setFont(ctx, 600, ds, SERIF);
        ctx.fillStyle = act ? th.accent : th.text; ctx.textBaseline = 'alphabetic';
        setFont(ctx, 500, TS, SANS); const lines = wrap(ctx, String(e.text || ''), lw).slice(0, 3);
        if (up) { let yy = y - 120 - lines.length * TL; setFont(ctx, 600, ds, SERIF); ctx.fillText(String(e.date || ''), x, yy + (1 - q) * 12); setFont(ctx, 500, TS, SANS); ctx.fillStyle = 'rgba(243,234,216,0.88)'; lines.forEach((l, k) => ctx.fillText(l, x, yy + 52 + k * TL)); }
        else { let yy = y + 150; setFont(ctx, 600, ds, SERIF); ctx.fillText(String(e.date || ''), x, yy - (1 - q) * 12); setFont(ctx, 500, TS, SANS); ctx.fillStyle = 'rgba(243,234,216,0.88)'; lines.forEach((l, k) => ctx.fillText(l, x, yy + 52 + k * TL)); }
        ctx.restore();
      });
      ctx.restore();
    }

    // BOARD: an evidence board, photos and notes pinned on their words, red string joining them
    scBoard(ctx, s, t, lt, dur) {
      const th = this.th; ctx.save(); ctx.drawImage(this.bg, 0, 0); ctx.fillStyle = 'rgba(70,45,25,0.32)'; ctx.fillRect(0, 0, W, H);
      const items = (s.items || []).slice(0, 5), n = Math.max(1, items.length);
      const slots = {
        1: [[0.5, 0.5, -1]], 2: [[0.3, 0.5, -3], [0.7, 0.52, 3]], 3: [[0.2, 0.47, -4], [0.5, 0.56, 2], [0.8, 0.46, -2.5]],
        4: [[0.21, 0.34, -3], [0.53, 0.31, 2], [0.31, 0.73, 2.5], [0.75, 0.69, -3]],
        5: [[0.17, 0.33, -3], [0.48, 0.28, 2], [0.8, 0.35, -2.5], [0.31, 0.74, 2], [0.67, 0.74, -3]],
      }[n];
      const box = n <= 2 ? [560, 440] : n === 3 ? [440, 360] : [360, 280];
      // camera: slow push, optionally flies to one item
      const zf = s.zoom; let zp = 0, zx = W / 2, zy = H / 2;
      if (zf && items[zf.item] != null) { zp = ease.io(prog(t, zf.at, 1.3)); zx = slots[zf.item][0] * W; zy = slots[zf.item][1] * H; }
      const push = 1 + 0.04 * ease.sine(clamp(lt / (dur + 0.6))), z = push * lerp(1, zf && zf.scale ? zf.scale : 1.4, zp);
      ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-lerp(W / 2, zx, zp), -lerp(H / 2, zy, zp));
      const pins = [];
      items.forEach((it, i) => {
        const at = it.at != null ? it.at : s.start + 0.3 + i * 0.8; const p = prog(t, at, 0.5); const [sx, sy, rot] = slots[i];
        const cx = sx * W, cy = sy * H; let w, h, cap = 0;
        const im = it.img ? this.img(it.img) : null;
        if (it.img) { let iw = 4, ih = 3; if (im) [iw, ih] = this.imgSize(im); const sc = Math.min(box[1] / ih, box[0] / iw); w = iw * sc; h = ih * sc; cap = it.caption ? 50 : 14; }
        else { w = box[0] * (n <= 2 ? 0.95 : 1.05); h = box[1] * (n <= 2 ? 0.62 : 0.78); }
        const top = cy - h / 2 - 14; pins.push([cx, top + 2, p > 0]);
        if (p <= 0) return;
        const e = ease.back(p); ctx.save(); ctx.globalAlpha = clamp(p * 3); ctx.translate(cx, cy + lerp(-30, 0, ease.out(p))); ctx.rotate(rot * Math.PI / 180); ctx.scale(lerp(1.1, 1, e), lerp(1.1, 1, e));
        ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 26; ctx.shadowOffsetY = 12;
        if (it.img) {
          ctx.fillStyle = '#efe9dc'; ctx.fillRect(-w / 2 - 14, -h / 2 - 14, w + 28, h + 14 + cap); ctx.shadowColor = 'transparent';
          if (im) ctx.drawImage(this.graded(it.img, it.grade || 'none'), -w / 2, -h / 2, w, h); else { ctx.fillStyle = '#555'; ctx.fillRect(-w / 2, -h / 2, w, h); }
          if (it.caption) { ctx.fillStyle = '#2b2620'; const cs = fitSize(ctx, it.caption.toUpperCase(), 700, MONO, 22, w - 10, 1.5, 12); setFont(ctx, 700, cs, MONO); ctx.textBaseline = 'middle'; spacedText(ctx, it.caption.toUpperCase(), 0, h / 2 + cap / 2 - 4, 1.5 * cs / 22, 'center'); }
        } else {
          ctx.drawImage(this.paperTex, -w / 2, -h / 2, w, h); ctx.shadowColor = 'transparent';
          ctx.fillStyle = '#231d16'; let fs = n <= 2 ? 62 : n === 3 ? 52 : 44, lines; // as big as the card allows
          for (; fs > 26; fs -= 2) { setFont(ctx, 600, fs, SERIF); lines = wrap(ctx, String(it.text || ''), w - 56); if (lines.length * fs * 1.22 <= h - 40 && lines.every(l => ctx.measureText(l).width <= w - 50)) break; }
          setFont(ctx, 600, fs, SERIF); lines = lines.slice(0, 5); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          lines.forEach((l, k) => ctx.fillText(l, 0, (k - (lines.length - 1) / 2) * fs * 1.25));
        }
        ctx.restore();
      });
      // red string between pins (drawn over the cards, like a real board)
      for (const lk of s.links || []) {
        const a = pins[lk.from], b = pins[lk.to]; if (!a || !b || !a[2] || !b[2]) continue;
        const p = ease.io(prog(t, lk.at, lk.dur || 0.7)); if (p <= 0) continue;
        const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 + 40; ctx.strokeStyle = '#b3261e'; ctx.lineWidth = 4; ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 6; ctx.beginPath();
        for (let k = 0; k <= 40 * p; k++) { const u = k / 40, x = (1 - u) * (1 - u) * a[0] + 2 * (1 - u) * u * mx + u * u * b[0], y = (1 - u) * (1 - u) * a[1] + 2 * (1 - u) * u * my + u * u * b[1]; k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
        ctx.stroke(); ctx.shadowColor = 'transparent';
      }
      for (const [x, y, on] of pins) if (on) { ctx.fillStyle = '#9e1b16'; ctx.beginPath(); ctx.arc(x, y, 11, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = 'rgba(255,220,210,0.7)'; ctx.beginPath(); ctx.arc(x - 3, y - 3, 3.5, 0, Math.PI * 2); ctx.fill(); }
      ctx.restore();
    }

    // TRANSCRIPT: a real message typed out word by word on paper (telegram, letter, report)
    scTranscript(ctx, s, t, lt, dur) {
      const th = this.th, style = s.style || 'telegram'; ctx.save(); ctx.drawImage(this.bg, 0, 0);
      this.camera(ctx, lt, dur, Object.assign({ move: 'in', amount: 0.05 }, s), null);
      const enter = ease.out(prog(lt, 0, 0.8));
      const body = String(s.text || ''), words = body.split(/\s+/).filter(Boolean);
      const bodyFont = style === 'letter' ? [400, 48, SERIF] : [400, 44, MONO];
      const pw = 1440; setFont(ctx, ...bodyFont); const lines = wrap(ctx, body, pw - 180); const lh = style === 'letter' ? 70 : 64;
      const meta = (s.meta || []).slice(0, 3), headH = (s.header ? 90 : 30) + meta.length * 44;
      const ph = Math.min(1000, 120 + headH + lines.length * lh + 60);
      ctx.translate(W / 2, H / 2 + lerp(60, 0, enter)); ctx.rotate(-0.7 * Math.PI / 180); ctx.globalAlpha = clamp(enter * 1.5);
      ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 36; ctx.shadowOffsetY = 14; ctx.drawImage(this.paperTex, -pw / 2, -ph / 2, pw, ph); ctx.shadowColor = 'transparent';
      if (style === 'telegram') { ctx.fillStyle = 'rgba(255,236,170,0.16)'; ctx.fillRect(-pw / 2, -ph / 2, pw, ph); }
      let y = -ph / 2 + 70; const lx = -pw / 2 + 90;
      if (s.header) { ctx.fillStyle = '#3a2c1d'; setFont(ctx, 700, 30, style === 'letter' ? SERIF : MONO); ctx.textBaseline = 'alphabetic'; spacedText(ctx, s.header.toUpperCase(), 0, y + 10, 5, 'center');
        ctx.strokeStyle = 'rgba(58,44,29,0.6)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(lx, y + 34); ctx.lineTo(-lx, y + 34); ctx.moveTo(lx, y + 41); ctx.lineTo(-lx, y + 41); ctx.stroke(); y += 90; }
      ctx.fillStyle = '#5a4b3a'; setFont(ctx, 400, 30, MONO); ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
      meta.forEach(m => { ctx.fillText(String(m), lx, y); y += 44; }); y += meta.length ? 30 : 10;
      // typing: per-word times (from words.json) or spread evenly
      const t0 = s.typeAt != null ? s.typeAt : s.start + 0.8, td = s.typeDur || Math.max(1, dur - 1.6);
      const wt = i => (s.wordTimes && s.wordTimes[i] != null ? s.wordTimes[i] : t0 + td * i / Math.max(1, words.length));
      setFont(ctx, ...bodyFont); let wi = 0; let caret = null;
      lines.forEach((ln, li) => {
        let x = lx; const yy = y + li * lh;
        for (const w of ln.split(' ')) {
          const ww = ctx.measureText(w + ' ').width, shown = t >= wt(wi);
          for (const h of s.highlights || []) if (wi >= h.from && wi <= h.to) { const p = ease.io(prog(t, h.at + (wi - h.from) * (h.dur || 0.9) / Math.max(1, h.to - h.from + 1), 0.25)); if (p > 0 && shown) { ctx.fillStyle = 'rgba(240,200,60,0.6)'; ctx.fillRect(x - 4, yy - 40, ctx.measureText(w).width * p + 8, 54); } }
          if (shown) { ctx.fillStyle = '#231d16'; ctx.fillText(w, x, yy); caret = [x + ctx.measureText(w).width + 6, yy]; }
          x += ww; wi++;
        }
      });
      if (caret && t < wt(words.length - 1) + 0.8 && Math.floor(t * 3) % 2 === 0) { ctx.fillStyle = '#231d16'; ctx.fillRect(caret[0], caret[1] - 38, 4, 46); }
      if (s.source) { ctx.fillStyle = '#6b5a45'; setFont(ctx, 400, 26, SERIF, true); ctx.textAlign = 'right'; ctx.fillText('— ' + s.source, pw / 2 - 80, ph / 2 - 40); }
      ctx.restore();
      this.honesty(ctx, s.label == null ? 'Transcription of the original' : s.label, t, s.start + 0.6);
    }

    // HEADLINE: a newspaper front page recreated with the REAL headline words (labelled "Recreation")
    scHeadline(ctx, s, t, lt, dur) {
      const th = this.th; ctx.save(); ctx.drawImage(this.bg, 0, 0);
      const enter = ease.out(prog(lt, 0, 0.9)), zp = ease.io(prog(lt, s.zoomAt != null ? s.zoomAt - s.start : 1.6, 1.6));
      const pw = 1240, ph = 1500, sc = lerp(0.68, 1.02, zp) * (1 + 0.03 * ease.sine(clamp(lt / (dur + 0.5))));
      ctx.translate(W / 2, H / 2 + lerp(80, 0, enter)); ctx.rotate(lerp(-4, -1, enter) * (1 - zp * 0.7) * Math.PI / 180); ctx.scale(sc, sc);
      ctx.translate(0, -lerp(ph / 2, 430, zp)); ctx.globalAlpha = clamp(enter * 1.6);
      ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 16; ctx.fillStyle = '#e6dfcd'; ctx.fillRect(-pw / 2, 0, pw, ph); ctx.shadowColor = 'transparent';
      ctx.globalAlpha = clamp(enter * 1.6) * 0.5; ctx.drawImage(this.paperTex, -pw / 2, 0, pw, ph); ctx.globalAlpha = clamp(enter * 1.6);
      const ink = '#1d1a16'; let y = 70; ctx.fillStyle = ink; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
      const mast = String(s.paper || 'The Daily News'); const ms = fitSize(ctx, mast, 700, SERIF, 110, pw - 120, 0, 40); setFont(ctx, 700, ms, SERIF); ctx.fillText(mast, 0, y + ms * 0.8); y += ms + 10;
      ctx.strokeStyle = ink; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-pw / 2 + 50, y); ctx.lineTo(pw / 2 - 50, y); ctx.stroke();
      setFont(ctx, 700, 22, MONO); spacedText(ctx, String(s.date || '').toUpperCase(), 0, y + 32, 3, 'center');
      ctx.beginPath(); ctx.moveTo(-pw / 2 + 50, y + 48); ctx.lineTo(pw / 2 - 50, y + 48); ctx.moveTo(-pw / 2 + 50, y + 54); ctx.lineTo(pw / 2 - 50, y + 54); ctx.stroke(); y += 80;
      const hls = (s.lines || []).slice(0, 3); ctx.textAlign = 'center';
      hls.forEach((l, i) => {
        const at = s.at != null ? s.at + i * 0.45 : s.start + 0.9 + i * 0.45; const p = prog(t, at, 0.3); const txt = String(l).toUpperCase();
        const hs = fitSize(ctx, txt, 400, BOLD, 190, pw - 110, 0, 50); setFont(ctx, 400, hs, BOLD);
        if (p > 0) { ctx.save(); ctx.translate(0, y + hs * 0.86); const z = lerp(1.25, 1, ease.out(p)); ctx.scale(z, z); ctx.globalAlpha *= clamp(p * 2.5); ctx.fillStyle = i === s.redLine ? th.accent : ink; ctx.fillText(txt, 0, 0); ctx.restore(); }
        y += hs * 1.02;
      });
      if (s.sub) { const p = ease.out(prog(t, (s.at != null ? s.at : s.start + 0.9) + hls.length * 0.45 + 0.2, 0.5)); ctx.globalAlpha *= p; setFont(ctx, 600, 40, SERIF); ctx.textAlign = 'center'; const sl = wrap(ctx, String(s.sub).toUpperCase(), pw - 160).slice(0, 2); sl.forEach((l, k) => ctx.fillText(l, 0, y + 50 + k * 50)); y += 30 + sl.length * 50; ctx.globalAlpha = clamp(enter * 1.6); }
      // columns of filler lines (never fake readable text) + optional real photo in the middle columns
      y += 50; const cols = 4, cw = (pw - 140) / cols, r = rng(hashStr(mast + (s.date || '')));
      const im = s.img ? this.img(s.img) : null; let photo = null;
      if (im) { const [iw, ih] = this.imgSize(im); const w = cw * 2 - 20, h = Math.min(520, w * ih / iw); photo = [-pw / 2 + 70 + cw, y, w, h]; ctx.drawImage(this.graded(s.img, 'bw'), photo[0], photo[1], w, h); ctx.strokeStyle = ink; ctx.lineWidth = 2; ctx.strokeRect(photo[0], photo[1], w, h); }
      ctx.fillStyle = 'rgba(29,26,22,0.38)';
      for (let c = 0; c < cols; c++) { const cx0 = -pw / 2 + 70 + c * cw; let yy = y; if (photo && (c === 1 || c === 2)) yy = photo[1] + photo[3] + 24;
        while (yy < ph - 60) { const len = (cw - 26) * (0.75 + r() * 0.25); ctx.fillRect(cx0, yy, r() < 0.08 ? len * 0.4 : len, 7); yy += r() < 0.07 ? 30 : 17; }
        if (c < cols - 1) { ctx.fillStyle = 'rgba(29,26,22,0.5)'; ctx.fillRect(cx0 + cw - 13, y, 1.5, ph - y - 60); ctx.fillStyle = 'rgba(29,26,22,0.38)'; } }
      ctx.restore();
      this.honesty(ctx, s.label == null ? 'Recreation · real headline' : s.label, t, s.start + 0.8);
    }

    // BARS: a quick visual comparison of real numbers (2-4 bars growing on their words)
    scBars(ctx, s, t, lt, dur) {
      const th = this.th; ctx.save(); ctx.drawImage(this.bg, 0, 0);
      this.camera(ctx, lt, dur, Object.assign({ move: 'in', amount: 0.04 }, s), null);
      const items = (s.items || []).slice(0, 4), n = Math.max(1, items.length), max = Math.max(1, ...items.map(i => Math.abs(i.value || 0)));
      if (s.title) { ctx.globalAlpha = ease.out(prog(lt, 0.1, 0.6)); ctx.fillStyle = th.text; const ts = fitSize(ctx, s.title, 600, SERIF, 64, 1500, 0, 30); setFont(ctx, 600, ts, SERIF); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(s.title, W / 2, 180); ctx.globalAlpha = 1; }
      const top = s.title ? 320 : 260, gap = n <= 2 ? 230 : n === 3 ? 180 : 150, x0 = 230, full = W - x0 - 560;
      items.forEach((it, i) => {
        const at = it.at != null ? it.at : s.start + 0.5 + i * 0.9; const p = ease.out(prog(t, at, 0.4)); if (p <= 0) return;
        const g = ease.io(prog(t, at + 0.15, it.dur || 1.3)), y = top + i * gap, hl = it.highlight || i === s.highlight;
        ctx.globalAlpha = p; ctx.fillStyle = 'rgba(243,234,216,0.85)'; setFont(ctx, 600, 38, SANS); ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.fillText(String(it.label || ''), x0, y);
        const bw = Math.max(6, full * Math.abs(it.value || 0) / max * g); ctx.fillStyle = hl ? th.accent : 'rgba(243,234,216,0.55)'; ctx.fillRect(x0, y + 22, bw, 62);
        const val = Math.round(lerp(0, it.value || 0, g)); ctx.fillStyle = hl ? th.accent : th.text; setFont(ctx, 700, 60, SERIF); ctx.textBaseline = 'middle';
        ctx.fillText((it.prefix || '') + val.toLocaleString('en-US') + (it.suffix || ''), x0 + bw + 26, y + 55);
      });
      ctx.globalAlpha = 1; if (s.source) { ctx.fillStyle = 'rgba(243,234,216,0.65)'; setFont(ctx, 400, 26, SERIF, true); ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; ctx.fillText('Source: ' + s.source, W / 2, H - 120); }
      ctx.restore();
    }


    // ---------------- THUMBNAIL (static, built like the viral doc thumbnails) ----------------
    coverImg(ctx, name, grade, focus, x, y, w, h) {
      const im = this.img(name); if (!im) { ctx.fillStyle = '#333'; ctx.fillRect(x, y, w, h); return; }
      const [iw, ih] = this.imgSize(im); const sc = Math.max(w / iw, h / ih), dw = iw * sc, dh = ih * sc;
      const fx = focus ? focus[0] : 0.5, fy = focus ? focus[1] : 0.4;
      const dx = clamp(x + w / 2 - fx * dw, x + w - dw, x), dy = clamp(y + h / 2 - fy * dh, y + h - dh, y);
      ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip(); ctx.drawImage(this.graded(name, grade || 'none'), dx, dy, dw, dh); ctx.restore();
    }
    scThumb(ctx, s) {
      const th = this.th; ctx.save();
      // 1) base: a full image, two images side by side, or a map
      if (s.map) this.scMap(ctx, Object.assign({ start: 0, end: 10 }, s.map, { views: [{ at: 0, center: s.map.center, span: s.map.span }] }), 9, 9, 10);
      else if (s.img2) { const bh = s.headline && s.headline.style === 'band' ? 800 : H; this.coverImg(ctx, s.img, s.grade, s.focus, 0, 0, W / 2 - 4, bh); this.coverImg(ctx, s.img2, s.grade2 || s.grade, s.focus2, W / 2 + 4, 0, W / 2 - 4, bh); ctx.fillStyle = '#000'; ctx.fillRect(W / 2 - 4, 0, 8, bh); }
      else if (s.img) this.coverImg(ctx, s.img, s.grade, s.focus, 0, 0, W, H);
      else ctx.drawImage(this.bg, 0, 0);
      // 2) optional portrait on one side, feathered into the base
      if (s.portrait) {
        const pr = s.portrait, side = pr.side || 'right', pw = pr.width || 860;
        const c = this.mk(pw, H), x = c.getContext('2d'); this.coverImg(x, pr.img, pr.grade, pr.focus, 0, 0, pw, H);
        x.globalCompositeOperation = 'destination-in'; const g = x.createLinearGradient(side === 'right' ? 0 : pw, 0, side === 'right' ? 220 : pw - 220, 0);
        g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,1)'); x.fillStyle = g; x.fillRect(0, 0, pw, H);
        ctx.drawImage(c, side === 'right' ? W - pw : 0, 0);
      }
      // 3) contrast under the headline
      const hl = s.headline;
      if (hl && hl.style !== 'band') { const g = ctx.createLinearGradient(0, H * 0.45, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.55)'); ctx.fillStyle = g; ctx.fillRect(0, H * 0.45, hl.pos === 'bottom' ? W : W * 0.7, H * 0.55); }
      // 4) marks: hand-drawn circle, arrow, box, small label
      for (const m of s.marks || []) {
        const col = colorOf(m.color || (m.type === 'box' ? 'gold' : 'red'), th);
        ctx.save(); ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
        if (m.type === 'circle') { ctx.lineWidth = m.width || 12; ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 10; ctx.beginPath();
          for (let i = 0; i <= 74; i++) { const a = -Math.PI / 2 + (i / 64) * Math.PI * 2, wob = 1 + (i / 64) * 0.05 + Math.sin(i * 0.5) * 0.015; const px = m.x + Math.cos(a) * m.rx * wob, py = m.y + Math.sin(a) * (m.ry || m.rx) * wob; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.stroke(); }
        else if (m.type === 'halo') { ctx.globalAlpha = m.opacity || 0.9; ctx.beginPath(); ctx.arc(m.x, m.y, m.r, 0, Math.PI * 2); ctx.fill(); }
        else if (m.type === 'box') { ctx.lineWidth = m.width || 12; ctx.shadowColor = 'rgba(0,0,0,0.4)'; ctx.shadowBlur = 10; ctx.strokeRect(m.x, m.y, m.w, m.h); }
        else if (m.type === 'arrow') { const [x0, y0] = m.from, [x1, y1] = m.to, a = Math.atan2(y1 - y0, x1 - x0), hw = m.size || 60, sw = (m.size || 60) * 0.42;
          ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 12; const bx = x1 - Math.cos(a) * hw, by = y1 - Math.sin(a) * hw, nx = -Math.sin(a), ny = Math.cos(a);
          ctx.beginPath(); ctx.moveTo(x0 + nx * sw / 2, y0 + ny * sw / 2); ctx.lineTo(bx + nx * sw / 2, by + ny * sw / 2); ctx.lineTo(bx + nx * hw * 0.75, by + ny * hw * 0.75); ctx.lineTo(x1, y1);
          ctx.lineTo(bx - nx * hw * 0.75, by - ny * hw * 0.75); ctx.lineTo(bx - nx * sw / 2, by - ny * sw / 2); ctx.lineTo(x0 - nx * sw / 2, y0 - ny * sw / 2); ctx.closePath(); ctx.fill(); }
        else if (m.type === 'label') { setFont(ctx, 400, m.size || 52, BOLD); const tw = ctx.measureText(m.text).width; ctx.fillRect(m.x, m.y, tw + 36, (m.size || 52) * 1.35); ctx.fillStyle = '#fff'; ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.fillText(m.text, m.x + 18, m.y + (m.size || 52) * 0.7); }
        ctx.restore();
      }
      // 5) the headline: 1-3 short lines, *word* = red
      if (hl) this.thumbHeadline(ctx, hl);
      if (s.bigword) { const b = s.bigword; const fam = b.font === 'serif' ? SERIF : BOLD; const sz = fitSize(ctx, b.text, b.font === 'serif' ? 700 : 400, fam, b.size || 280, b.maxW || 1780, 0, 60);
        setFont(ctx, b.font === 'serif' ? 700 : 400, sz, fam); ctx.textBaseline = 'top'; ctx.textAlign = b.align || 'center'; ctx.fillStyle = b.color ? colorOf(b.color, th) : '#fff'; ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 24;
        ctx.fillText(b.text, b.align === 'left' ? 70 : b.align === 'right' ? W - 70 : W / 2, b.y == null ? 40 : b.y); ctx.shadowColor = 'transparent'; }
      ctx.restore();
    }
    thumbHeadline(ctx, hl) {
      const lines = hl.lines || []; const pos = hl.pos || 'bottom-left';
      if (hl.style === 'band') { // white band across the bottom, black text
        ctx.fillStyle = '#fff'; ctx.fillRect(0, 800, W, 280); const txt = lines.join(' ');
        const sz = fitSize(ctx, txt.replace(/\*/g, ''), 400, BOLD, 220, 1800, 0, 60); setFont(ctx, 400, sz, BOLD); ctx.textBaseline = 'middle';
        this.richLine(ctx, txt, W / 2, 940, 'center', '#111'); return;
      }
      const maxW = pos === 'bottom' ? 1700 : 1060; const sizes = lines.map(l => { const z = fitSize(ctx, l.replace(/\*/g, ''), 400, BOLD, hl.size || 150, maxW - 50, 0, 50); return z; });
      const size = Math.min(...sizes); setFont(ctx, 400, size, BOLD); const lh = size * 1.12, pad = size * 0.16;
      const subH = hl.sub ? size * 0.42 : 0; let y = H - 60 - subH - (hl.sub ? 16 : 0) - lines.length * lh;
      for (const l of lines) {
        const plain = l.replace(/\*/g, ''); const tw = ctx.measureText(plain).width; const x = pos === 'bottom' ? W / 2 - tw / 2 - pad : 60;
        ctx.fillStyle = '#fff'; ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 18; ctx.fillRect(x, y, tw + pad * 2, lh - 8); ctx.shadowColor = 'transparent';
        ctx.textBaseline = 'middle'; this.richLine(ctx, l, x + pad, y + lh / 2 - 2, 'left', '#111'); y += lh;
      }
      if (hl.sub) { setFont(ctx, 700, subH * 0.8, SANS); const sw = spacedWidth(ctx, hl.sub.toUpperCase(), 3); const x = pos === 'bottom' ? W / 2 - sw / 2 - 18 : 60;
        ctx.fillStyle = 'rgba(0,0,0,0.82)'; ctx.fillRect(x, y + 6, sw + 36, subH + 14); ctx.fillStyle = '#fff'; ctx.textBaseline = 'middle'; spacedText(ctx, hl.sub.toUpperCase(), x + 18, y + 6 + (subH + 14) / 2, 3, 'left'); }
    }
    richLine(ctx, line, x, y, align, base) { // "*word*" parts in red
      const parts = line.split('*'); const total = ctx.measureText(line.replace(/\*/g, '')).width; let cx = align === 'center' ? x - total / 2 : x; ctx.textAlign = 'left';
      parts.forEach((pt, i) => { ctx.fillStyle = i % 2 ? '#c4161c' : base; ctx.fillText(pt, cx, y); cx += ctx.measureText(pt).width; });
    }

    // ---------------- TAGS / OVERLAYS (on any scene) ----------------
    drawTag(ctx, g, t, s) {
      const th = this.th; if (t < g.at) return; if (g.until != null && t > g.until + 0.5) return;
      const out = g.until != null ? 1 - prog(t, g.until, 0.4) : 1;
      ctx.save(); ctx.globalAlpha = out;
      if (g.type === 'banner') { // red box, serif caps, wipes in
        const p = ease.out(prog(t, g.at, 0.5)); const text = String(g.text).toUpperCase();
        const size = fitSize(ctx, text, 600, SERIF, g.size || 40, 1500, 3, 20); setFont(ctx, 600, size, SERIF);
        const tw = spacedWidth(ctx, text, 3 * size / 40), bw = tw + 56, bh = size * 1.55;
        const nameOn = (s.tags || []).some(o => o.type === 'name' && t >= o.at && (o.until == null || t <= o.until));
        const cx = g.x != null ? g.x : W / 2, cy = g.y != null ? g.y : (g.pos === 'top' ? 150 : nameOn ? H - 300 : H - 170);
        const cxx = clamp(cx, 70 + bw / 2, W - 70 - bw / 2);
        ctx.save(); ctx.beginPath(); ctx.rect(cxx - bw / 2, cy - bh / 2 - 4, bw * p, bh + 8); ctx.clip();
        ctx.fillStyle = th.banner; ctx.shadowColor = 'rgba(0,0,0,0.4)'; ctx.shadowBlur = 14; ctx.fillRect(cxx - bw / 2, cy - bh / 2, bw, bh); ctx.shadowColor = 'transparent';
        ctx.strokeStyle = 'rgba(255,235,210,0.35)'; ctx.lineWidth = 1.5; ctx.strokeRect(cxx - bw / 2 + 5, cy - bh / 2 + 5, bw - 10, bh - 10);
        ctx.fillStyle = '#f6ecdc'; ctx.textBaseline = 'middle'; spacedText(ctx, text, cxx, cy + 2, 3 * size / 40, 'center'); ctx.restore();
      } else if (g.type === 'name') { // lower-left name tag
        const p = ease.out(prog(t, g.at, 0.4)), q = prog(t, g.at + 0.2, 0.6);
        const x = 120, y = H - 190; const gpan = ctx.createRadialGradient(140, H - 60, 40, 140, H - 60, 760); gpan.addColorStop(0, 'rgba(0,0,0,0.62)'); gpan.addColorStop(1, 'rgba(0,0,0,0)'); ctx.save(); ctx.globalAlpha = out * p; ctx.fillStyle = gpan; ctx.fillRect(0, H - 820, 900, 820); ctx.restore();
        ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 10; ctx.fillStyle = th.text; ctx.fillRect(x, y - 6, 4, 92 * p);
        ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left'; setFont(ctx, 700, 44, SANS);
        const nm = String(g.text); ctx.fillText(nm.slice(0, Math.ceil(nm.length * q)), x + 24, y + 38);
        if (g.sub) { ctx.globalAlpha = out * ease.out(prog(t, g.at + 0.5, 0.5)); setFont(ctx, 500, 26, SANS); ctx.fillStyle = 'rgba(243,234,216,0.75)'; ctx.fillText(g.sub, x + 24, y + 78); }
      } else if (g.type === 'datetag') { // top-left date with red mark
        const p = ease.out(prog(t, g.at, 0.5)); const x = 110, y = 96; const gpan = ctx.createRadialGradient(140, 60, 40, 140, 60, 700); gpan.addColorStop(0, 'rgba(0,0,0,0.55)'); gpan.addColorStop(1, 'rgba(0,0,0,0)'); ctx.save(); ctx.globalAlpha = out * p; ctx.fillStyle = gpan; ctx.fillRect(0, 0, 860, 760); ctx.restore(); ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 8;
        ctx.fillStyle = th.accent; ctx.fillRect(x, y - 30, 8, 72 * p);
        ctx.fillStyle = th.text; ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left'; setFont(ctx, 600, 42, SERIF); ctx.globalAlpha = out * p; ctx.fillText(g.text, x + 26, y + 6);
        if (g.sub) { setFont(ctx, 400, 28, SERIF, true); ctx.fillStyle = 'rgba(243,234,216,0.8)'; ctx.fillText(g.sub, x + 26, y + 44); }
      } else if (g.type === 'stamp') {
        const p = prog(t, g.at, 0.3); const e = ease.back(p); const text = String(g.text).toUpperCase();
        const cx = g.x != null ? g.x : W * 0.68, cy = g.y != null ? g.y : H * 0.3; setFont(ctx, 700, g.size || 56, MONO);
        const tw = spacedWidth(ctx, text, 4); ctx.translate(cx, cy); ctx.rotate((g.rot == null ? -8 : g.rot) * Math.PI / 180); const z = lerp(1.8, 1, e); ctx.scale(z, z);
        ctx.globalAlpha = out * clamp(p * 2) * 0.92; ctx.strokeStyle = colorOf(g.color || 'accent', th); ctx.fillStyle = ctx.strokeStyle; ctx.lineWidth = 6;
        ctx.strokeRect(-tw / 2 - 30, -50, tw + 60, 100); ctx.lineWidth = 2; ctx.strokeRect(-tw / 2 - 20, -40, tw + 40, 80);
        ctx.textBaseline = 'middle'; spacedText(ctx, text, 0, 4, 4, 'center');
      } else if (g.type === 'note') { // small honesty label (reconstruction / illustrative)
        ctx.globalAlpha = out * ease.out(prog(t, g.at, 0.6)) * 0.85; setFont(ctx, 700, 20, SANS); ctx.fillStyle = 'rgba(243,234,216,0.8)'; ctx.textBaseline = 'alphabetic';
        spacedText(ctx, String(g.text).toUpperCase(), W - 110, H - 70, 2.5, 'right');
      } else if (g.type === 'counter') {
        this.counterCard(ctx, g, t, g.x != null ? g.x : W - 360, g.y != null ? g.y : 260, g.scale || 0.8);
      } else if (g.type === 'doccard') { // small paper card with title + typed lines (+ optional stamp)
        const p = ease.out(prog(t, g.at, 0.5)); const x = g.x != null ? g.x : W - 420, y = g.y != null ? g.y : 330;
        ctx.translate(x, y + lerp(-60, 0, p)); ctx.rotate(-3 * Math.PI / 180); ctx.globalAlpha = out * clamp(p * 1.5);
        ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 26; ctx.shadowOffsetY = 12; ctx.drawImage(this.paperTex, -160, -210, 320, 420); ctx.shadowColor = 'transparent';
        ctx.fillStyle = '#2d241a'; ctx.textBaseline = 'middle'; setFont(ctx, 700, 22, MONO); spacedText(ctx, String(g.kicker || '').toUpperCase(), 0, -165, 2, 'center');
        ctx.fillStyle = th.accent; const ts = fitSize(ctx, String(g.text).toUpperCase(), 700, SERIF, 40, 270, 1, 18); setFont(ctx, 700, ts, SERIF); spacedText(ctx, String(g.text).toUpperCase(), 0, -122, 1, 'center');
        ctx.strokeStyle = 'rgba(45,36,26,0.55)'; ctx.lineWidth = 3; const r = rng(hashStr(g.text));
        for (let i = 0; i < 7; i++) { const yy = -70 + i * 34, len = 200 + r() * 60; ctx.beginPath(); ctx.moveTo(-125, yy); ctx.lineTo(-125 + len * clamp(p * 1.5 - i * 0.08), yy); ctx.stroke(); }
        if (g.stamp && t >= g.stamp.at) { const sp = ease.back(prog(t, g.stamp.at, 0.3)); ctx.save(); ctx.translate(10, 150); ctx.rotate(-9 * Math.PI / 180); const z = lerp(1.7, 1, sp); ctx.scale(z, z);
          setFont(ctx, 700, 24, MONO); const st = String(g.stamp.text).toUpperCase(); const sw = spacedWidth(ctx, st, 2); ctx.globalAlpha *= clamp(sp * 2); ctx.strokeStyle = th.accent; ctx.fillStyle = th.accent; ctx.lineWidth = 3;
          ctx.strokeRect(-sw / 2 - 14, -24, sw + 28, 48); spacedText(ctx, st, 0, 2, 2, 'center'); ctx.restore(); }
      }
      ctx.restore();
    }

    drawCaptions(ctx, t) {
      const words = this.p.words || []; if (!words.length) return;
      if (!this._capGroups) { // groups of up to 8 words, split at sentence ends
        const gs = []; let cur = [];
        for (const w of words) { cur.push(w); if (cur.length >= 8 || /[.!?]$/.test(w.w)) { gs.push(cur); cur = []; } }
        if (cur.length) gs.push(cur); this._capGroups = gs.map(g => ({ s: g[0].s, e: g[g.length - 1].e, text: g.map(x => x.w).join(' ') }));
      }
      const g = this._capGroups.find(x => t >= x.s - 0.05 && t <= x.e + 0.25); if (!g) return;
      ctx.save(); setFont(ctx, 500, 38, SERIF); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineWidth = 6; ctx.strokeStyle = 'rgba(0,0,0,0.6)'; ctx.fillStyle = '#f3ead8';
      ctx.strokeText(g.text, W / 2, H - 64); ctx.fillText(g.text, W / 2, H - 64); ctx.restore();
    }

    missing(ctx, name) {
      ctx.drawImage(this.bg, 0, 0); ctx.save(); ctx.fillStyle = '#f3ead8'; setFont(ctx, 700, 40, SANS); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('MISSING IMAGE: ' + name, W / 2, H / 2); ctx.restore();
    }
  }

  // ======================================================================
  // AUDIO: synth sound effects + optional music + voice, mixed under the voice.
  const SR = 48000;
  function noiseGen(seed) { const r = rng(seed); return () => r() * 2 - 1; }
  function addTo(bufL, bufR, sig, at, gain, pan) {
    const i0 = Math.round(at * SR); const gl = gain * (pan == null ? 1 : Math.min(1, 1 - pan)), gr = gain * (pan == null ? 1 : Math.min(1, 1 + pan));
    for (let i = 0; i < sig.length; i++) { const j = i0 + i; if (j < 0 || j >= bufL.length) continue; bufL[j] += sig[i] * gl; bufR[j] += sig[i] * gr; }
  }
  function lp(sig, fc) { const a = Math.exp(-2 * Math.PI * fc / SR); let y = 0; for (let i = 0; i < sig.length; i++) { y = (1 - a) * sig[i] + a * y; sig[i] = y; } return sig; }
  function hp(sig, fc) { const a = Math.exp(-2 * Math.PI * fc / SR); let y = 0, x1 = 0; for (let i = 0; i < sig.length; i++) { const x = sig[i]; y = a * (y + x - x1); x1 = x; sig[i] = y; } return sig; }
  function bp(sig, f0, q) { // biquad band-pass
    const w0 = 2 * Math.PI * f0 / SR, al = Math.sin(w0) / (2 * q), b0 = al, b2 = -al, a0 = 1 + al, a1 = -2 * Math.cos(w0), a2 = 1 - al;
    let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < sig.length; i++) { const x = sig[i]; const y = (b0 * x + b2 * x2 - a1 * y1 - a2 * y2) / a0; x2 = x1; x1 = x; y2 = y1; y1 = y; sig[i] = y; } return sig;
  }
  function norm(sig, peak) { let m = 1e-9; for (const v of sig) m = Math.max(m, Math.abs(v)); const g = peak / m; for (let i = 0; i < sig.length; i++) sig[i] *= g; return sig; }
  const SFX = {
    whoosh(seed, dur = 0.7) { const n = Math.round(dur * SR), s = new Float32Array(n), ng = noiseGen(seed); for (let i = 0; i < n; i++) { const u = i / n; s[i] = ng() * Math.pow(Math.sin(Math.PI * u), 2.2); } lp(s, 1400); hp(s, 120); return norm(s, 0.6); },
    paper(seed) { const n = Math.round(0.22 * SR), s = new Float32Array(n), ng = noiseGen(seed); for (let i = 0; i < n; i++) { const u = i / n; s[i] = ng() * Math.exp(-u * 9) * (0.6 + 0.4 * Math.sin(u * 90)); } hp(s, 900); lp(s, 7000); const th = new Float32Array(n); for (let i = 0; i < n; i++) th[i] = Math.sin(2 * Math.PI * 95 * i / SR) * Math.exp(-i / (0.05 * SR)) * 0.5; for (let i = 0; i < n; i++) s[i] = s[i] * 0.8 + th[i]; return norm(s, 0.55); },
    click(seed) { const n = Math.round(0.045 * SR), s = new Float32Array(n), ng = noiseGen(seed); for (let i = 0; i < n; i++) s[i] = ng() * Math.exp(-i / (0.004 * SR)) + Math.sin(2 * Math.PI * 1900 * i / SR) * Math.exp(-i / (0.006 * SR)) * 0.4; hp(s, 600); return norm(s, 0.45); },
    marker(seed, dur = 0.8) { const n = Math.round(dur * SR), s = new Float32Array(n), ng = noiseGen(seed); for (let i = 0; i < n; i++) { const u = i / n; s[i] = ng() * Math.min(1, u * 12) * Math.min(1, (1 - u) * 8) * (0.7 + 0.3 * Math.sin(u * 40)); } bp(s, 2600, 1.4); return norm(s, 0.32); },
    pen(seed, dur = 1.4) { const n = Math.round(dur * SR), s = new Float32Array(n), ng = noiseGen(seed), r = rng(seed + 3); let env = 0.5; for (let i = 0; i < n; i++) { if (i % 900 === 0) env = 0.35 + r() * 0.65; const u = i / n; s[i] = ng() * env * Math.min(1, u * 10) * Math.min(1, (1 - u) * 10); } bp(s, 3400, 1.0); return norm(s, 0.22); },
    stamp(seed) { const n = Math.round(0.45 * SR), s = new Float32Array(n), ng = noiseGen(seed); for (let i = 0; i < n; i++) { const tt = i / SR; s[i] = Math.sin(2 * Math.PI * (70 - 30 * tt) * tt) * Math.exp(-tt * 14) + ng() * Math.exp(-tt * 60) * 0.5; } lp(s, 2500); return norm(s, 0.8); },
    hit(seed) { const n = Math.round(1.4 * SR), s = new Float32Array(n), ng = noiseGen(seed); for (let i = 0; i < n; i++) { const tt = i / SR; s[i] = Math.sin(2 * Math.PI * 48 * tt) * Math.exp(-tt * 3.2) + Math.sin(2 * Math.PI * 96 * tt) * Math.exp(-tt * 5) * 0.3 + ng() * Math.exp(-tt * 30) * 0.15; } lp(s, 900); return norm(s, 0.75); },
    tick(seed) { const n = Math.round(0.03 * SR), s = new Float32Array(n); for (let i = 0; i < n; i++) s[i] = Math.sin(2 * Math.PI * 1300 * i / SR) * Math.exp(-i / (0.004 * SR)); return norm(s, 0.3); },
    flip(seed) { const n = Math.round(0.09 * SR), s = new Float32Array(n), ng = noiseGen(seed); for (let i = 0; i < n; i++) s[i] = ng() * Math.exp(-i / (0.012 * SR)); bp(s, 1800, 0.9); return norm(s, 0.45); },
  };

  /** collect sound events from the project (every animation gets its sound; camera moves are silent) */
  function sfxEvents(project) {
    const ev = []; const sc = (project.scenes || []).slice().sort((a, b) => a.start - b.start);
    sc.forEach((s, i) => {
      if (i > 0 && s.trans !== 'cut') ev.push({ k: s.trans === 'black' ? 'hit' : 'whoosh', at: s.start - 0.25, g: s.trans === 'black' ? 0.4 : 0.3 });
      if (s.type === 'prints') (s.items || []).forEach((it, j) => ev.push({ k: 'paper', at: it.at != null ? it.at : s.start + j * 0.8, g: 0.7 }));
      if (s.type === 'document') { ev.push({ k: 'paper', at: s.start + 0.05, g: 0.6 }); (s.highlights || []).forEach(h => ev.push({ k: 'marker', at: h.at, g: 0.8, d: h.dur || 0.8 })); }
      if (s.type === 'quote') { ev.push({ k: 'paper', at: s.start + 0.05, g: 0.6 }); (s.highlights || []).forEach(h => ev.push({ k: 'marker', at: h.at, g: 0.7, d: h.dur || 0.9 })); }
      if (s.type === 'map') { (s.routes || []).concat(s.arrows || []).forEach(r => ev.push({ k: 'pen', at: r.at, g: 0.8, d: r.dur || 1.6 })); (s.units || []).forEach(u => u.coords.forEach((c, j) => { if (j % 2 === 0) ev.push({ k: 'tick', at: u.at + j * (u.stagger == null ? 0.08 : u.stagger), g: 0.5 }); }));
        (s.points || []).forEach(p => ev.push({ k: 'click', at: p.at, g: 0.5 })); if (s.callout) ev.push({ k: 'click', at: s.callout.at, g: 0.6 }); }
      if (s.type === 'date') { [...String(s.big || '')].forEach((ch, j) => ev.push({ k: 'flip', at: s.start + 0.15 + j * 0.07, g: 0.55 })); }
      if (s.type === 'chapter') ev.push({ k: 'hit', at: s.start + 0.2, g: 0.35 });
      if (s.type === 'counter') ev.push({ k: 'paper', at: s.start, g: 0.5 });
      if (s.type === 'timeline') { ev.push({ k: 'pen', at: s.start + 0.05, g: 0.45, d: 0.9 }); (s.events || []).forEach((e, j) => ev.push({ k: 'click', at: e.at != null ? e.at : s.start + 0.6 + j * 0.9, g: 0.6 })); }
      if (s.type === 'board') { (s.items || []).forEach((it, j) => ev.push({ k: 'paper', at: it.at != null ? it.at : s.start + 0.3 + j * 0.8, g: 0.65 })); (s.links || []).forEach(l => ev.push({ k: 'pen', at: l.at, g: 0.6, d: l.dur || 0.7 })); }
      if (s.type === 'transcript') { ev.push({ k: 'paper', at: s.start + 0.05, g: 0.6 }); const ws = String(s.text || '').split(/\s+/).filter(Boolean), t0 = s.typeAt != null ? s.typeAt : s.start + 0.8, td = s.typeDur || Math.max(1, s.end - s.start - 1.6);
        ws.forEach((w, j) => { const at = s.wordTimes && s.wordTimes[j] != null ? s.wordTimes[j] : t0 + td * j / Math.max(1, ws.length); ev.push({ k: s.style === 'letter' ? 'flip' : 'click', at, g: s.style === 'letter' ? 0.2 : 0.3 }); });
        (s.highlights || []).forEach(h => ev.push({ k: 'marker', at: h.at, g: 0.7, d: h.dur || 0.9 })); }
      if (s.type === 'headline') { ev.push({ k: 'paper', at: s.start + 0.05, g: 0.7 }); (s.lines || []).forEach((l, j) => ev.push({ k: 'stamp', at: (s.at != null ? s.at : s.start + 0.9) + j * 0.45 + 0.05, g: 0.4 })); }
      if (s.type === 'bars') { ev.push({ k: 'paper', at: s.start + 0.05, g: 0.45 }); (s.items || []).forEach((it, j) => { const at = it.at != null ? it.at : s.start + 0.5 + j * 0.9, d = it.dur || 1.3; ev.push({ k: 'click', at, g: 0.5 }); for (let x = 0.15; x < d; x += 0.16) ev.push({ k: 'tick', at: at + 0.15 + x, g: 0.25 }); }); }
      if (s.circle) ev.push({ k: 'pen', at: s.circle.at, g: 0.8, d: s.circle.dur || 0.55 });
      for (const g of s.tags || []) {
        if (g.type === 'banner') ev.push({ k: 'paper', at: g.at, g: 0.45 });
        else if (g.type === 'name' || g.type === 'datetag') { const n = Math.min(10, String(g.text).length); for (let j = 0; j < n; j += 2) ev.push({ k: 'click', at: g.at + 0.2 + j * 0.05, g: 0.35 }); }
        else if (g.type === 'stamp') ev.push({ k: 'stamp', at: g.at + 0.08, g: 0.6 });
        else if (g.type === 'doccard') { ev.push({ k: 'paper', at: g.at, g: 0.6 }); if (g.stamp) ev.push({ k: 'stamp', at: g.stamp.at + 0.08, g: 0.8 }); }
        else if (g.type === 'counter') { ev.push({ k: 'paper', at: g.at, g: 0.5 }); }
      }
      if (s.type === 'counter' || (s.tags || []).some(g => g.type === 'counter')) {
        const cs = s.type === 'counter' ? [Object.assign({ at: s.start }, s)] : s.tags.filter(g => g.type === 'counter');
        cs.forEach(c => { const d = c.dur || 1.8; for (let x = 0; x < d; x += 0.11) ev.push({ k: 'tick', at: c.at + 0.2 + x * x / d, g: 0.35 }); });
      }
    });
    for (const e of project.sfx || []) ev.push(e); // extra hand-placed sounds
    const mute = new Set(project.muteSynth || []); // e.g. ["hit"] when real impact files replace the built-in ones
    return mute.size ? ev.filter(e => !mute.has(e.k)) : ev;
  }

  /** voice: {L,R} Float32 at 48k (or null); music: {L,R} or null. returns {L,R} final mix */
  function mixAudio(project, voice, music, durationSec, bank) { // bank: {fileName: {L,R}} for project.sfxFiles
    const N = Math.ceil(durationSec * SR); const L = new Float32Array(N), R = new Float32Array(N);
    const vOff = Math.round((project.voiceOffset || 0) * SR);
    // 1) voice, normalized so its spoken parts sit near -16 dBFS RMS
    const env = new Float32Array(Math.ceil(N / 480) + 1); // 10 ms envelope of the voice
    if (voice) {
      let ss = 0, cnt = 0; const blk = 2400;
      for (let i = 0; i + blk < voice.L.length; i += blk) { let e = 0; for (let j = 0; j < blk; j++) e += voice.L[i + j] * voice.L[i + j]; e /= blk; if (e > 1e-5) { ss += e; cnt++; } }
      const rms = Math.sqrt(ss / Math.max(1, cnt)) || 0.1; const vg = Math.min(8, Math.pow(10, -16 / 20) / rms);
      for (let i = 0; i < voice.L.length; i++) { const j = i + vOff; if (j >= N) break; L[j] += voice.L[i] * vg; R[j] += voice.R[i] * vg; }
      for (let b = 0; b < env.length; b++) { let e = 0; const i0 = b * 480; for (let j = 0; j < 480 && i0 + j < N; j++) e = Math.max(e, Math.abs(L[i0 + j])); env[b] = e; }
    }
    // smooth envelope -> "voice is talking" 0..1 (attack 60 ms, release 450 ms)
    const talk = new Float32Array(env.length); let st = 0;
    for (let b = 0; b < env.length; b++) { const on = env[b] > 0.02 ? 1 : 0; st = on > st ? st + (1 - st) * 0.17 : st * 0.978; talk[b] = st; }
    const talkAt = i => talk[Math.min(talk.length - 1, (i / 480) | 0)];
    // 2) music (optional): loop, fade, ducked hard under the voice
    const mL = new Float32Array(N), mR = new Float32Array(N);
    if (music && music.L.length > SR) {
      let ss = 0, cnt = 0; for (let i = 0; i < music.L.length; i += 7) { ss += music.L[i] * music.L[i]; cnt++; }
      const mr = Math.sqrt(ss / cnt) || 0.1; const base = Math.pow(10, (project.musicDb == null ? -27 : project.musicDb) / 20) / mr;
      const xf = Math.round(2 * SR), len = music.L.length;
      for (let i = 0; i < N; i++) { let k = i % (len - xf); let a = music.L[k], b = music.R[k];
        if (i >= len - xf && k < xf) { const u = k / xf, k2 = k + len - xf; a = a * u + music.L[k2] * (1 - u); b = b * u + music.R[k2] * (1 - u); }
        const fade = Math.min(1, i / (3 * SR), (N - i) / (3 * SR)); const duck = 1 - 0.55 * talkAt(i); mL[i] = a * base * fade * duck; mR[i] = b * base * fade * duck; }
    } else if (project.drone !== false) { // no music given: a very soft drone bed instead
      const ng = noiseGen(7); let n1 = 0; const f = [55, 82.4, 110];
      for (let i = 0; i < N; i++) { const tt = i / SR; const lfo = 0.6 + 0.4 * Math.sin(2 * Math.PI * 0.05 * tt);
        let v = Math.sin(2 * Math.PI * f[0] * tt) * 0.5 + Math.sin(2 * Math.PI * f[1] * tt + 1) * 0.3 * lfo + Math.sin(2 * Math.PI * f[2] * tt * 1.002) * 0.15; n1 = n1 * 0.995 + ng() * 0.005; v += n1 * 2;
        const fade = Math.min(1, i / (4 * SR), (N - i) / (3 * SR)); const g = 0.03 * fade * (1 - 0.4 * talkAt(i)); mL[i] = v * g; mR[i] = v * g * 0.96; }
    }
    // 3) sound effects, ~14 dB under the voice, lightly ducked while he talks
    const sL = new Float32Array(N), sR = new Float32Array(N); const sfxGain = Math.pow(10, (project.sfxDb == null ? -16 : project.sfxDb) / 20);
    let seed = 11; const cacheK = {};
    for (const e of sfxEvents(project)) {
      if (e.at < 0.6 || e.at > durationSec - 1.2) continue; // nothing in the first/last moments
      const fn = SFX[e.k]; if (!fn) continue; seed++;
      const key = e.k + '|' + (e.d || 0) + '|' + (seed % 6); const sig = cacheK[key] || (cacheK[key] = fn(seed % 6 + 1, e.d));
      addTo(sL, sR, sig, e.at, (e.g || 0.5) * sfxGain * 3.2, ((seed * 37) % 7 - 3) * 0.06);
    }
    // 3b) real sound-effect files (cinematic hits, whooshes, rumbles): "sfxFiles": [{"file": "sfx_hook_boom.wav", "at": 0.05, "db": -12, "fade": 2}]
    const base = n => String(n || '').split(/[\\/]/).pop().toLowerCase();
    for (const f of project.sfxFiles || []) {
      const b = bank && (bank[base(f.file)] || bank[f.file]); if (!b) continue;
      let pk = 1e-6; for (let i = 0; i < b.L.length; i += 3) pk = Math.max(pk, Math.abs(b.L[i]), Math.abs(b.R[i]));
      const g = 0.9 / pk * Math.pow(10, (f.db == null ? -14 : f.db) / 20), i0 = Math.round(f.at * SR), n = b.L.length;
      const fadeN = Math.round((f.fade == null ? 0.4 : f.fade) * SR), maxN = f.dur ? Math.round(f.dur * SR) : n;
      for (let i = 0; i < Math.min(n, maxN); i++) { const j = i0 + i; if (j < 0 || j >= N) continue; const fo = Math.min(1, (Math.min(n, maxN) - i) / Math.max(1, fadeN)); sL[j] += b.L[i] * g * fo; sR[j] += b.R[i] * g * fo; }
    }
    for (let i = 0; i < N; i++) { const d = 1 - 0.3 * talkAt(i); L[i] += mL[i] + sL[i] * d; R[i] += mR[i] + sR[i] * d; }
    // 4) gentle limiter at -1 dBFS
    const ceil = Math.pow(10, -1 / 20); let gr = 1;
    for (let i = 0; i < N; i++) { const pk = Math.max(Math.abs(L[i]), Math.abs(R[i])); const need = pk > ceil ? ceil / pk : 1; gr = need < gr ? need : gr + (1 - gr) * 0.0005; L[i] *= gr; R[i] *= gr; }
    return { L, R, sampleRate: SR };
  }

  root.DocEngine = { Engine, mixAudio, sfxEvents, THEMES, W, H, SR, ease, version: '1.0.0' };
})(typeof window !== 'undefined' ? window : globalThis);
