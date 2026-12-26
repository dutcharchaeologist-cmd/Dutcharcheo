#!/usr/bin/env node
/* In-chat renderer (the slower route) + stills checker. Same engine as the PC kit.
 * Commands:
 *   node node_render.js stills  <project.json> --images DIR --times 1,4.5,9 --out sheet.jpg [--each DIR]
 *   node node_render.js render  <project.json> --images DIR [--res 1080] [--chunk 20] [--budget 240] [--work DIR]
 *   node node_render.js finish  <project.json> --voice VO [--music M] [--sfx DIR] [--work DIR] --out final.mp4
 *   node node_render.js audio   <project.json> --voice VO [--music M] --out mix.wav
 *   node node_render.js thumb   <project.json> --images DIR --out thumb.png   (uses project.thumbnail)
 * render is resumable: run it again until it prints ALL CHUNKS DONE.
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), cp = require('child_process');
const HERE = __dirname, LIB = path.join(HERE, 'lib');

function arg(name, def) { const i = process.argv.indexOf('--' + name); return i > 0 ? process.argv[i + 1] : def; }
function has(name) { return process.argv.includes('--' + name); }
function ffmpegPath() {
  if (process.env.FFMPEG) return process.env.FFMPEG;
  try { cp.execFileSync('ffmpeg', ['-version'], { stdio: 'ignore' }); return 'ffmpeg'; } catch (e) {}
  try { return cp.execFileSync('python3', ['-c', 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())']).toString().trim(); } catch (e) {}
  console.error('No ffmpeg found. Run: pip install imageio-ffmpeg  (then try again)'); process.exit(2);
}
function loadCanvas() {
  try { return require('@napi-rs/canvas'); } catch (e) {
    console.error('Missing @napi-rs/canvas. Run: npm i --prefix ' + HERE + ' @napi-rs/canvas'); process.exit(2);
  }
}
function loadLibs() {
  globalThis.self = globalThis;
  for (const f of ['d3-array.min.js', 'd3-geo.min.js', 'topojson-client.min.js']) {
    const code = fs.readFileSync(path.join(LIB, f), 'utf8');
    vm.runInThisContext('(function(exports,module,define){' + code + '\n})(undefined,undefined,undefined)', { filename: f });
  }
  vm.runInThisContext(fs.readFileSync(path.join(HERE, 'engine.js'), 'utf8'), { filename: 'engine.js' });
  return { d3: globalThis.d3, topojson: globalThis.topojson, DocEngine: globalThis.DocEngine };
}
function registerFonts(GlobalFonts) {
  const F = path.join(LIB, 'fonts');
  const map = { DocSerif: ['eb-garamond-latin-400-normal', 'eb-garamond-latin-600-normal', 'eb-garamond-latin-700-normal'], DocSerifI: ['eb-garamond-latin-400-italic'], DocMono: ['courier-prime-latin-400-normal', 'courier-prime-latin-700-normal'], DocSans: ['inter-latin-500-normal', 'inter-latin-700-normal'], DocBold: ['anton-latin-400-normal'] };
  for (const [fam, files] of Object.entries(map)) for (const f of files) GlobalFonts.registerFromPath(path.join(F, f + '.woff2'), fam);
}
async function loadImages(canvasLib, project, dir) {
  const names = new Set();
  for (const s of project.scenes || []) { if (s.img) names.add(s.img); for (const it of s.items || []) if (it.img) names.add(it.img); }
  if (project.thumbnail && project.thumbnail.img) names.add(project.thumbnail.img);
  const out = {}, missing = [];
  for (const n of names) {
    const p = path.join(dir || '.', n);
    if (!fs.existsSync(p)) { missing.push(n); continue; }
    try { out[n] = await canvasLib.loadImage(fs.readFileSync(p)); } catch (e) { missing.push(n + ' (unreadable: ' + e.message + ')'); }
  }
  if (missing.length) console.log('MISSING IMAGES:\n  ' + missing.join('\n  '));
  return out;
}
function decodeAudio(ff, file) {
  const raw = cp.execFileSync(ff, ['-v', 'error', '-i', file, '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], { maxBuffer: 2 ** 31 });
  const f = new Float32Array(raw.buffer, raw.byteOffset, raw.length / 4); const n = f.length / 2;
  const L = new Float32Array(n), R = new Float32Array(n); for (let i = 0; i < n; i++) { L[i] = f[2 * i]; R[i] = f[2 * i + 1]; }
  return { L, R };
}
function writeWav(file, L, R, sr) {
  const n = L.length, buf = Buffer.alloc(44 + n * 4);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 4, 4); buf.write('WAVE', 8); buf.write('fmt ', 12); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22);
  buf.writeUInt32LE(sr, 24); buf.writeUInt32LE(sr * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(n * 4, 40);
  for (let i = 0; i < n; i++) { buf.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(L[i] * 32767))), 44 + i * 4); buf.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(R[i] * 32767))), 46 + i * 4); }
  fs.writeFileSync(file, buf);
}

async function main() {
  const cmd = process.argv[2], projFile = process.argv[3];
  if (!cmd || !projFile) { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 11).join('\n')); process.exit(1); }
  const project = JSON.parse(fs.readFileSync(projFile, 'utf8'));
  { const sz = path.join(arg('images', '.'), '_sizes.json'); if (!project.imageSizes && fs.existsSync(sz)) project.imageSizes = JSON.parse(fs.readFileSync(sz, 'utf8')); } // real sizes on the user's PC
  const work = arg('work', path.join(path.dirname(path.resolve(projFile)), 'render_work'));
  const ff = ffmpegPath();
  if (cmd === 'audio' || cmd === 'finish') {
    const { DocEngine } = loadLibs();
    const voice = arg('voice') ? decodeAudio(ff, arg('voice')) : null; const music = arg('music') ? decodeAudio(ff, arg('music')) : null;
    const bank = {}; // real sound-effect files listed in project.sfxFiles, looked up in --sfx DIR (default: next to the project)
    const sdir = arg('sfx', path.dirname(path.resolve(projFile)));
    for (const f of project.sfxFiles || []) { const nm = String(f.file).split(/[\\/]/).pop(); const fp = [path.join(sdir, f.file), path.join(sdir, nm)].find(x => fs.existsSync(x)); if (fp) bank[nm.toLowerCase()] = decodeAudio(ff, fp); else console.log('sound file not found (skipped): ' + f.file); }
    const dur = project.duration; const mix = DocEngine.mixAudio(project, voice, music, dur, bank);
    const wav = cmd === 'audio' ? arg('out', 'mix.wav') : path.join(work, 'mix.wav'); fs.mkdirSync(path.dirname(path.resolve(wav)), { recursive: true });
    writeWav(wav, mix.L, mix.R, mix.sampleRate); console.log('audio mix written: ' + wav);
    if (cmd === 'audio') return;
    const parts = fs.readdirSync(work).filter(f => /^part_\d+\.mp4$/.test(f)).sort();
    const need = Math.ceil(dur / Number(fs.readFileSync(path.join(work, 'chunk.txt'), 'utf8')));
    if (parts.length < need) { console.log(`Only ${parts.length}/${need} chunks rendered. Run render again first.`); process.exit(3); }
    fs.writeFileSync(path.join(work, 'list.txt'), parts.map(p => `file '${path.join(work, p)}'`).join('\n'));
    const out = arg('out', 'final.mp4');
    cp.execFileSync(ff, ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(work, 'list.txt'), '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: 'inherit' });
    console.log('FINAL VIDEO: ' + out); return;
  }
  const canvasLib = loadCanvas(); registerFonts(canvasLib.GlobalFonts);
  const { d3, topojson, DocEngine } = loadLibs();
  const world = JSON.parse(fs.readFileSync(path.join(LIB, 'countries-50m.json'), 'utf8'));
  const close = (project.scenes || []).some(sc => sc.type === 'map' && (sc.views || []).some(v => (v.span || 99) < 14)) || ((project.thumbnail || {}).map || {}).span < 14;
  const world10 = close && fs.existsSync(path.join(LIB, 'countries-10m.json')) ? JSON.parse(fs.readFileSync(path.join(LIB, 'countries-10m.json'), 'utf8')) : null;
  const images = await loadImages(canvasLib, project, arg('images', '.'));
  const eng = new DocEngine.Engine({ project, images, makeCanvas: (w, h) => canvasLib.createCanvas(w, h), d3, topojson, world, world10, Path2D: canvasLib.Path2D });
  eng.prepare();

  if (cmd === 'stills') {
    let times = String(arg('times', '')).split(',').filter(Boolean).map(Number);
    if (has('scenes')) times = project.scenes.map(s => +((s.start + s.end) / 2).toFixed(2));
    if (has('tags')) { times = []; for (const s of project.scenes) { for (const g of s.tags || []) times.push(+Math.min(s.end - 0.05, g.at + 0.9).toFixed(2)); for (const h of s.highlights || []) times.push(+Math.min(s.end - 0.05, h.at + (h.dur || 0.8) + 0.1).toFixed(2)); for (const it of s.items || []) if (it.at != null) times.push(+Math.min(s.end - 0.05, it.at + 0.7).toFixed(2)); } }
    if (!times.length) { console.log('Nothing to show: give --times, --scenes or --tags'); return; }
    const tw = 640, th = 360, cols = 4, rows = Math.ceil(times.length / cols);
    const sheet = canvasLib.createCanvas(tw * cols, th * rows), sc = sheet.getContext('2d'); sc.fillStyle = '#000'; sc.fillRect(0, 0, sheet.width, sheet.height);
    const frame = canvasLib.createCanvas(1920, 1080), fc = frame.getContext('2d');
    const each = arg('each');
    times.forEach((t, i) => {
      fc.setTransform(1, 0, 0, 1, 0, 0); eng.drawFrame(fc, t);
      if (each) { fs.mkdirSync(each, { recursive: true }); fs.writeFileSync(path.join(each, `still_${String(t).replace('.', '_')}.jpg`), frame.toBuffer('image/jpeg', 90)); }
      sc.drawImage(frame, (i % cols) * tw, Math.floor(i / cols) * th, tw, th);
      const lx = (i % cols) * tw + tw - 96, ly = Math.floor(i / cols) * th + th - 26; sc.fillStyle = 'rgba(0,0,0,0.7)'; sc.fillRect(lx, ly, 96, 26); sc.fillStyle = '#ff0'; sc.font = '18px DocSans'; sc.fillText(t.toFixed(2) + 's', lx + 8, ly + 19);
    });
    fs.writeFileSync(arg('out', 'stills.jpg'), sheet.toBuffer('image/jpeg', 85)); console.log('stills sheet: ' + arg('out', 'stills.jpg')); return;
  }
  if (cmd === 'thumb') {
    const c = canvasLib.createCanvas(1920, 1080), x = c.getContext('2d');
    const tp = Object.assign({}, project, { scenes: [Object.assign({ start: 0, end: 10, type: 'thumb' }, project.thumbnail || {})], captions: false, grain: 0.015 });
    const te = new DocEngine.Engine({ project: tp, images, makeCanvas: (w, h) => canvasLib.createCanvas(w, h), d3, topojson, world, world10, Path2D: canvasLib.Path2D }); te.prepare(); te.duration = 100;
    te.drawFrame(x, (project.thumbnail && project.thumbnail.t) || 5);
    const tout = arg('out', 'thumbnail.jpg'); fs.writeFileSync(tout, /\.png$/i.test(tout) ? c.toBuffer('image/png') : c.toBuffer('image/jpeg', 92)); console.log('thumbnail (1920x1080): ' + tout); return;
  }
  if (cmd === 'render') {
    const res = Number(arg('res', '1080')), Wd = res >= 2160 ? 3840 : 1920, Hd = res >= 2160 ? 2160 : 1080;
    const fps = project.fps || 30, chunk = Number(arg('chunk', '20')), budget = Number(arg('budget', '240'));
    fs.mkdirSync(work, { recursive: true }); fs.writeFileSync(path.join(work, 'chunk.txt'), String(chunk));
    const total = Math.ceil(project.duration / chunk); const t0 = Date.now();
    const canvas = canvasLib.createCanvas(Wd, Hd), ctx = canvas.getContext('2d');
    for (let c = 0; c < total; c++) {
      const out = path.join(work, `part_${String(c).padStart(4, '0')}.mp4`); if (fs.existsSync(out)) continue;
      if ((Date.now() - t0) / 1000 > budget) { console.log(`Time budget reached. Done ${c}/${total} chunks. Run the same command again to continue.`); return; }
      const a = c * chunk, b = Math.min(project.duration, (c + 1) * chunk), frames = Math.round((b - a) * fps);
      const tmp = out + '.tmp.mp4';
      const p = cp.spawn(ff, ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${Wd}x${Hd}`, '-r', String(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(fps), tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
      for (let f = 0; f < frames; f++) {
        const t = a + f / fps; ctx.setTransform(Wd / 1920, 0, 0, Hd / 1080, 0, 0); eng.drawFrame(ctx, t);
        const data = ctx.getImageData(0, 0, Wd, Hd).data;
        if (!p.stdin.write(Buffer.from(data.buffer, data.byteOffset, data.length))) await new Promise(r => p.stdin.once('drain', r));
      }
      p.stdin.end(); await new Promise((r, j) => p.on('close', code => code === 0 ? r() : j(new Error('ffmpeg failed ' + code))));
      fs.renameSync(tmp, out); console.log(`chunk ${c + 1}/${total} done (${a.toFixed(0)}-${b.toFixed(0)} s, ${((Date.now() - t0) / 1000).toFixed(0)} s elapsed)`);
    }
    console.log('ALL CHUNKS DONE'); return;
  }
  console.log('Unknown command ' + cmd);
}
main().catch(e => { console.error(e); process.exit(1); });
