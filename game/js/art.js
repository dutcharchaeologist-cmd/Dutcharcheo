// All artwork is drawn in code: sail cloth, flags, painted sterns and the finds.
import * as THREE from '../vendor/three.module.min.js';

const cache = new Map();
function tex(key, w, h, draw, o = {}) {
  if (cache.has(key)) return cache.get(key);
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const x = new THREE.CanvasTexture(c);
  x.colorSpace = o.data ? THREE.NoColorSpace : THREE.SRGBColorSpace; x.anisotropy = 4;
  if (o.flip === false) x.flipY = false; if (o.repeat) x.wrapS = x.wrapT = THREE.RepeatWrapping;
  cache.set(key, x); return x;
}
const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;

// ---------- emblems ----------
export function lion(g, x, y, s, col, line) {
  g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = col; g.strokeStyle = line || col; g.lineJoin = g.lineCap = 'round';
  const leg = (pts, w) => { g.lineWidth = w; g.strokeStyle = col; g.beginPath(); g.moveTo(pts[0], pts[1]); for (let i = 2; i < pts.length; i += 2) g.lineTo(pts[i], pts[i + 1]); g.stroke(); };
  // tail
  g.lineWidth = 5; g.strokeStyle = col; g.beginPath(); g.moveTo(-14, 26); g.bezierCurveTo(-52, 22, -44, -14, -28, -10); g.bezierCurveTo(-16, -6, -30, 8, -38, -4); g.bezierCurveTo(-46, -20, -40, -34, -34, -42); g.stroke();
  g.beginPath(); g.ellipse(-33, -46, 6, 10, .4, 0, 7); g.fill();
  // body, rampant
  g.beginPath(); g.moveTo(-20, 30); g.bezierCurveTo(-24, 8, -8, -6, -6, -24); g.lineTo(20, -22); g.bezierCurveTo(22, -2, 10, 12, 6, 32); g.closePath(); g.fill();
  leg([-12, 28, -20, 42, -10, 52, 0, 53], 10); leg([2, 28, 14, 36, 10, 50, 20, 52], 10);
  leg([14, -12, 32, -8, 38, -20], 8); leg([12, -20, 28, -26, 36, -40], 8);
  for (const [a, b] of [[0, 53], [20, 52], [38, -20], [36, -40]]) for (let i = -1; i < 2; i++) { g.beginPath(); g.ellipse(a + 5, b + i * 4, 5, 2, i * .4, 0, 7); g.fill(); }
  // mane and head
  g.beginPath(); for (let i = 0; i < 22; i++) { const a = i / 22 * 6.283, r = i % 2 ? 17 : 23; g.lineTo(4 + Math.cos(a) * r, -38 + Math.sin(a) * r); } g.closePath(); g.fill();
  g.beginPath(); g.ellipse(16, -40, 13, 9, .1, 0, 7); g.fill();
  if (line) { g.fillStyle = line; g.beginPath(); g.arc(14, -44, 2.4, 0, 7); g.fill(); g.strokeStyle = line; g.lineWidth = 2; g.beginPath(); g.moveTo(17, -34); g.lineTo(28, -36); g.stroke(); }
  // crown
  g.fillStyle = col; g.beginPath(); g.moveTo(-8, -58); g.lineTo(-10, -72); g.lineTo(-2, -64); g.lineTo(4, -75); g.lineTo(10, -64); g.lineTo(18, -72); g.lineTo(16, -58); g.closePath(); g.fill();
  g.restore();
}
/** A heron standing in the shallows, about 120 units high around the middle. */
export function heron(g, x, y, s, col, line) {
  g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = col; g.strokeStyle = col; g.lineCap = g.lineJoin = 'round'; const F = d => g.fill(new Path2D(d));
  S(2.8, 'M-6 18 L-7 40 L-4 62 M-4 62 l-8 2 M-4 62 l9 2'); S(2.8, 'M4 18 L12 36 L2 46 M2 46 l-6 1 M2 46 l1 6');
  F('M15 -8 Q22 8 8 19 Q-10 30 -44 33 Q-30 18 -25 5 Q-16 -14 4 -15 Z'); S(7, 'M9 -8 Q26 -20 14 -32 Q3 -43 11 -53'); F('M6 -57 Q13 -65 22 -59 L54 -51 L21 -51 Q11 -48 6 -53 Z'); S(2, 'M10 -60 Q-6 -66 -20 -56 M9 -57 Q-4 -60 -14 -51'); S(1.8, 'M14 -6 q5 9 1 17 M11 -4 q3 9 -1 17');
  g.strokeStyle = line; S(1.9, 'M8 -7 Q-12 -4 -36 28 M7 1 Q-9 5 -27 27 M5 9 Q-5 13 -17 25'); g.fillStyle = line; g.beginPath(); g.arc(17, -56, 1.7, 0, 7); g.fill(); g.restore();
  g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = col; S(2, 'M-34 66 q7 -5 14 0 t14 0 t14 0 t14 0 t14 0'); g.restore();

  function S(w, d) { g.lineWidth = w; g.stroke(new Path2D(d)); }
}
export function mill(g, x, y, s, body, sail) {
  g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = body; g.strokeStyle = sail; g.lineCap = 'butt';
  g.beginPath(); g.moveTo(-22, 54); g.lineTo(-12, -12); g.quadraticCurveTo(0, -30, 12, -12); g.lineTo(22, 54); g.closePath(); g.fill();
  g.fillRect(-32, 20, 64, 5); g.translate(0, -12); g.rotate(.5);
  for (let i = 0; i < 4; i++) { g.rotate(Math.PI / 2); g.lineWidth = 3.4; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -56); g.stroke(); g.lineWidth = 1.7; g.strokeRect(1, -54, 13, 42); for (let j = 1; j < 6; j++) { g.beginPath(); g.moveTo(1, -54 + j * 7); g.lineTo(14, -54 + j * 7); g.stroke(); } }
  g.restore();
}
function cross(g, x, y, s, col) { g.save(); g.translate(x, y); g.rotate(Math.PI / 4); g.fillStyle = col; g.fillRect(-s, -s / 4.4, s * 2, s / 2.2); g.fillRect(-s / 4.4, -s, s / 2.2, s * 2); g.restore(); }
function tulip(g, x, y, s, a, b, stem) {
  g.save(); g.translate(x, y); g.scale(s, s);
  if (stem) { g.strokeStyle = '#3f7a45'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, 10); g.quadraticCurveTo(3, 40, 0, stem); g.stroke(); g.fillStyle = '#3f7a45'; g.beginPath(); g.moveTo(0, stem); g.quadraticCurveTo(26, 40, 20, 12); g.quadraticCurveTo(6, 30, 0, stem); g.fill(); }
  g.fillStyle = a; g.beginPath(); g.moveTo(0, 16); g.bezierCurveTo(-28, 12, -24, -18, -18, -34); g.lineTo(-8, -18); g.lineTo(0, -38); g.lineTo(8, -18); g.lineTo(18, -34); g.bezierCurveTo(24, -18, 28, 12, 0, 16); g.fill();
  g.fillStyle = b; for (const k of [-1, 0, 1]) { g.beginPath(); g.moveTo(k * 4, 12); g.quadraticCurveTo(k * 18 - 3, -8, k * 13, -26); g.quadraticCurveTo(k * 15 + 4, -6, k * 4, 12); g.fill(); }
  g.restore();
}
function sun(g, x, y, r, c) { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 32; i++) { const a = i / 32 * 6.283, q = i % 2 ? r * 1.25 : r * 1.9; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); g.fill(); g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
function delftTile(g, x, y, s, k, blue) {
  g.save(); g.translate(x, y); g.fillStyle = '#eef2f6'; g.fillRect(0, 0, s, s); g.strokeStyle = 'rgba(31,79,163,.35)'; g.lineWidth = s / 60; g.strokeRect(0, 0, s, s);
  g.strokeStyle = g.fillStyle = blue; g.lineWidth = s / 22; g.lineCap = 'round';
  for (let i = 0; i < 4; i++) { g.save(); g.translate(s / 2, s / 2); g.rotate(i * Math.PI / 2); g.translate(-s / 2, -s / 2); g.beginPath(); g.arc(s * .05, s * .05, s * .13, 0, 1.6); g.stroke(); g.beginPath(); g.arc(s * .17, s * .17, s * .035, 0, 7); g.fill(); g.restore(); }
  g.translate(s / 2, s / 2); const q = s / 150;
  if (k % 4 === 0) mill(g, 0, 0, q * .72, blue, blue);
  else if (k % 4 === 1) { g.beginPath(); g.moveTo(-32 * q, 14 * q); g.quadraticCurveTo(0, 34 * q, 32 * q, 12 * q); g.lineTo(-32 * q, 14 * q); g.fill(); g.fillRect(-2 * q, -36 * q, 4 * q, 48 * q); g.beginPath(); g.moveTo(4 * q, -34 * q); g.quadraticCurveTo(34 * q, -14 * q, 4 * q, 8 * q); g.fill(); g.beginPath(); g.moveTo(-4 * q, -28 * q); g.lineTo(-24 * q, 6 * q); g.lineTo(-4 * q, 6 * q); g.fill(); }
  else if (k % 4 === 2) { for (let i = 0; i < 6; i++) { g.rotate(Math.PI / 3); g.beginPath(); g.ellipse(0, -20 * q, 9 * q, 15 * q, 0, 0, 7); g.globalAlpha = .75; g.fill(); } g.globalAlpha = 1; g.fillStyle = '#eef2f6'; g.beginPath(); g.arc(0, 0, 9 * q, 0, 7); g.fill(); }
  else tulip(g, 0, -4 * q, q * .9, blue, '#a9c1e6');
  g.restore();
}

// ---------- sails ----------
let flax = null; /** Weathered sailcloth that lies over every design. Load it before the first ship is built. */
export async function loadArt(small) { const i = new Image(); i.src = new URL(`../assets/tex/${small ? '' : 'hd/'}sail.webp`, import.meta.url).href; try { await i.decode(); flax = i; } catch { /* the drawn seams are used */ } }
export const sailTex = (id, emblem) => tex(`sail-${id}-${emblem ? 1 : 0}`, flax ? flax.width : 512, flax ? flax.width : 512, (g, W, H) => {
  const w = 512, h = 512; g.scale(W / 512, H / 512);
  const r = rnd(77);
  const base = { plain: '#f1e7d0', tan: '#a4583a', tricolour: '#efe6cf', mill: '#ece2ca', delft: '#eef2f6', lion: '#8c1f18', tulip: '#fff3e6', foe: '#3a3533', heron: '#24455f' }[id];
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  if (id === 'tricolour') { ['#e8762b', '#f3ecdb', '#2c5a9c'].forEach((c, i) => { g.fillStyle = c; g.fillRect(0, i * h / 3, w, h / 3 + 1); }); }
  if (id === 'delft') { let k = 0; const s = w / 4; for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) delftTile(g, x * s, y * s, s, k++ + y, '#1f4fa3'); }
  if (id === 'tulip') for (let i = 0; i < 26; i++) { g.fillStyle = i % 3 ? '#c9315a' : '#e2678a'; const x = r() * w, a = 14 + r() * 26, top = r() * h * .55; g.beginPath(); g.moveTo(x - a, h); g.bezierCurveTo(x - a * .4, h * .7, x + a, h * .55, x + (r() - .5) * 40, top); g.bezierCurveTo(x + a * 1.4, h * .6, x + a * .2, h * .8, x + a, h); g.fill(); }
  if (emblem) {
    if (id === 'mill') mill(g, w / 2, h / 2 + 10, 2.7, '#2d6cb5', '#2d6cb5');
    if (id === 'lion') lion(g, w / 2 + 6, h / 2 + 18, 2.9, '#f2bd45', '#8c1f18');
    if (id === 'heron') heron(g, w / 2, h / 2 + 14, 2.7, '#eebb55', '#24455f');
    if (id === 'foe') { g.fillStyle = '#b8b0a0'; cross(g, w / 2, h / 2, 130, '#8f2a22'); }
  } else if (id === 'heron') { g.fillStyle = '#eebb55'; g.fillRect(0, h * .80, w, 12); g.fillRect(0, h * .85, w, 5); } else if (id === 'lion') { g.fillStyle = '#f2bd45'; g.fillRect(0, h * .82, w, 14); g.fillRect(0, h * .1, w, 14); }
  if (flax) { g.globalCompositeOperation = 'multiply'; g.drawImage(flax, 0, 0, w, h); g.globalCompositeOperation = 'source-over'; return; }
  // cloth: vertical seams, reef bands, light grime
  for (let x = 0; x <= w; x += w / 9) { g.fillStyle = 'rgba(60,40,20,.20)'; g.fillRect(x, 0, 2, h); g.fillStyle = 'rgba(255,255,255,.14)'; g.fillRect(x + 2, 0, 3, h); }
  for (const y of [.14, .3]) { g.fillStyle = 'rgba(60,40,20,.16)'; g.fillRect(0, h * y, w, 3); for (let x = 14; x < w; x += 28) { g.fillStyle = 'rgba(70,50,30,.55)'; g.fillRect(x, h * y, 2, 16); } }
  for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(${r() > .5 ? '255,250,235' : '80,55,30'},${r() * .05})`; g.fillRect(r() * w, r() * h, 10 + r() * 90, 1 + r() * 26); }
  const e = g.createLinearGradient(0, 0, 0, h); e.addColorStop(0, 'rgba(50,35,20,.22)'); e.addColorStop(.12, 'rgba(0,0,0,0)'); e.addColorStop(1, 'rgba(50,35,20,.10)'); g.fillStyle = e; g.fillRect(0, 0, w, h);
});

// ---------- flags ----------
export const flagTex = id => tex(`flag-${id}`, 384, 256, (g, w, h) => {
  const bars = a => a.forEach((c, i) => { g.fillStyle = c; g.fillRect(0, i * h / a.length, w, h / a.length + 1); });
  if (id === 'states') bars(['#b8232b', '#f7f3ea', '#234a92']);
  if (id === 'prince') bars(['#ef7d1a', '#f7f3ea', '#3a72b8']);
  if (id === 'amsterdam') { bars(['#d3202b', '#1b1816', '#d3202b']); for (let i = 0; i < 3; i++) cross(g, w / 2 + (i - 1) * 74, h / 2, 26, '#fff'); }
  if (id === 'friesland') { g.fillStyle = '#23519e'; g.fillRect(0, 0, w, h); g.save(); g.translate(w / 2, h / 2); g.rotate(-Math.PI / 4.6); g.fillStyle = '#fff'; for (let i = -1; i < 2; i++) g.fillRect(-400, i * 88 - 21, 800, 42); g.fillStyle = '#cf2030'; for (const [x, y] of [[-105, 0], [0, 0], [105, 0], [-52, -88], [52, -88], [-52, 88], [52, 88]]) { g.save(); g.translate(x, y); g.rotate(Math.PI / 4.6); g.beginPath(); g.moveTo(0, 17); g.bezierCurveTo(-26, 0, -16, -20, 0, -8); g.bezierCurveTo(16, -20, 26, 0, 0, 17); g.fill(); g.restore(); } g.restore(); }
  if (id === 'jack') { const c = ['#ef7d1a', '#f7f3ea', '#234a92']; g.save(); g.translate(w / 2, h / 2); for (let i = 0; i < 24; i++) { g.fillStyle = c[i % 3]; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(i / 24 * 6.2832) * 400, Math.sin(i / 24 * 6.2832) * 400); g.lineTo(Math.cos((i + 1.05) / 24 * 6.2832) * 400, Math.sin((i + 1.05) / 24 * 6.2832) * 400); g.fill(); } g.restore(); }
  if (id === 'burgundy') { g.fillStyle = '#efe8d8'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a3231f'; g.lineWidth = 26; for (const a of [0, 1]) { g.beginPath(); g.moveTo(w * .06, h * (a ? .94 : .06)); g.lineTo(w * .94, h * (a ? .06 : .94)); g.stroke(); for (let i = 1; i < 9; i++) { const q = .06 + i * .098, x = w * q, y = h * (a ? 1 - q : q); g.save(); g.translate(x, y); g.fillStyle = '#a3231f'; g.fillRect(-9, -25, 18, 50); g.restore(); } } }
  g.fillStyle = 'rgba(40,25,10,.18)'; g.fillRect(0, 0, 10, h);
});

// ---------- painted stern ----------
export const sternTex = (id, paint) => tex(`stern-${id}-${paint.join()}`, 768, 432, (g, w, h) => {
  const [c, gold] = paint;
  g.fillStyle = c; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(0,0,0,.22)'; for (let y = 0; y < h; y += 36) g.fillRect(0, y, w, 2.5);
  // tableau in the upper half
  g.save(); const cx = 0, cy = 0; g.translate(w / 2, h * .57); g.scale(1.62, 1.62);
  if (id === 'amsterdam') {
    lion(g, cx - 128, cy + 14, 1.15, gold, c); g.save(); g.translate(cx + 128, cy + 14); g.scale(-1, 1); lion(g, 0, 0, 1.15, gold, c); g.restore();
    g.fillStyle = gold; g.beginPath(); g.moveTo(cx - 62, cy - 74); g.lineTo(cx + 62, cy - 74); g.lineTo(cx + 62, cy + 30); g.quadraticCurveTo(cx + 50, cy + 78, cx, cy + 96); g.quadraticCurveTo(cx - 50, cy + 78, cx - 62, cy + 30); g.fill();
    g.fillStyle = '#c41f2a'; g.beginPath(); g.moveTo(cx - 54, cy - 66); g.lineTo(cx + 54, cy - 66); g.lineTo(cx + 54, cy + 28); g.quadraticCurveTo(cx + 44, cy + 70, cx, cy + 86); g.quadraticCurveTo(cx - 44, cy + 70, cx - 54, cy + 28); g.fill();
    g.fillStyle = '#171412'; g.fillRect(cx - 20, cy - 66, 40, 146); for (let i = 0; i < 3; i++) cross(g, cx, cy - 40 + i * 42, 17, '#fff');
  }
  if (id === 'mill') { const s = g.createLinearGradient(0, cy - 110, 0, cy + 90); s.addColorStop(0, '#7fb0d6'); s.addColorStop(1, '#f6dfae'); g.fillStyle = gold; g.fillRect(cx - 158, cy - 104, 316, 196); g.fillStyle = s; g.fillRect(cx - 148, cy - 94, 296, 176); g.fillStyle = '#5b8a4a'; g.fillRect(cx - 148, cy + 44, 296, 38); g.fillStyle = '#6fa6cc'; g.fillRect(cx - 148, cy + 56, 296, 12); mill(g, cx, cy - 2, 1.35, '#6b4a30', '#33241a'); }
  if (id === 'sun') { sun(g, cx, cy + 10, 48, gold); g.fillStyle = c; g.beginPath(); g.arc(cx - 16, cy + 2, 5, 0, 7); g.arc(cx + 16, cy + 2, 5, 0, 7); g.fill(); g.strokeStyle = c; g.lineWidth = 4; g.beginPath(); g.arc(cx, cy + 14, 18, .4, 2.7); g.stroke(); }
  if (id === 'delft') { const s = 92; for (let y = 0; y < 2; y++) for (let x = 0; x < 4; x++) delftTile(g, cx - s * 2 + x * s, cy - s + y * s, s, x + y * 3, '#1f4fa3'); g.strokeStyle = '#1f4fa3'; g.lineWidth = 8; g.strokeRect(cx - s * 2, cy - s, s * 4, s * 2); }
  if (id === 'provinces') {
    lion(g, cx + 2, cy + 6, 1.35, gold, c);
    const sh = [['#23519e', '#fff'], ['#c41f2a', '#fff'], ['#f0b83a', '#c41f2a'], ['#eee', '#23519e'], ['#3a7a45', '#fff'], ['#c41f2a', '#f0b83a'], ['#23519e', '#f0b83a']];
    sh.forEach(([a, b], i) => { const q = Math.PI * (1.08 - i * 1.16 / 6), x = cx + Math.cos(q) * 178, y = cy + 62 - Math.sin(q) * 134; g.fillStyle = gold; g.beginPath(); g.moveTo(x - 25, y - 28); g.lineTo(x + 25, y - 28); g.lineTo(x + 25, y + 8); g.quadraticCurveTo(x + 18, y + 26, x, y + 34); g.quadraticCurveTo(x - 18, y + 26, x - 25, y + 8); g.fill(); g.fillStyle = a; g.fillRect(x - 20, y - 23, 40, 32); g.fillStyle = b; if (i % 3 === 0) g.fillRect(x - 20, y - 10, 40, 8); else if (i % 3 === 1) g.fillRect(x - 4, y - 23, 8, 32); else { g.beginPath(); g.arc(x, y - 7, 9, 0, 7); g.fill(); } });
  }
  if (id === 'tulip') { for (const [x, y, s] of [[-84, 14, 1.0], [84, 14, 1.0], [-44, -26, 1.15], [44, -26, 1.15], [0, -50, 1.35]]) tulip(g, cx + x, cy + y, s, '#fff1e0', '#c9315a', (92 - y) / s); g.fillStyle = gold; g.beginPath(); g.moveTo(cx - 34, cy + 62); g.lineTo(cx + 34, cy + 62); g.quadraticCurveTo(cx + 44, cy + 92, cx + 20, cy + 122); g.lineTo(cx - 20, cy + 122); g.quadraticCurveTo(cx - 44, cy + 92, cx - 34, cy + 62); g.fill(); }
  g.restore();
}, { flip: false });

// ---------- wood, noise, glow ----------
export const signTex = id => tex('sign-' + id, 256, 192, (g, w, h) => { const c = { voyage: '#27527f', cabinet: '#8e2b20', shop: '#2f5d46' }[id]; g.fillStyle = c; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(0,0,0,.18)'; for (let y = 0; y < h; y += 38) g.fillRect(0, y, w, 2); g.strokeStyle = '#e9b13c'; g.lineWidth = 9; g.strokeRect(9, 9, w - 18, h - 18); g.fillStyle = g.strokeStyle = '#f7efdc'; g.lineWidth = 9; g.lineCap = g.lineJoin = 'round'; g.translate(w / 2, h / 2);
  if (id === 'voyage') { g.beginPath(); g.moveTo(-56, 26); g.quadraticCurveTo(0, 62, 58, 22); g.lineTo(-56, 26); g.fill(); g.fillRect(-3, -62, 6, 84); g.beginPath(); g.moveTo(8, -58); g.quadraticCurveTo(58, -26, 8, 14); g.fill(); g.beginPath(); g.moveTo(-8, -48); g.lineTo(-46, 14); g.lineTo(-8, 14); g.fill(); }
  if (id === 'cabinet') { g.beginPath(); g.moveTo(-20, -52); g.lineTo(20, -52); g.lineTo(15, -30); g.bezierCurveTo(56, -14, 50, 40, 24, 56); g.lineTo(-24, 56); g.bezierCurveTo(-50, 40, -56, -14, -15, -30); g.fill(); g.beginPath(); g.arc(34, -8, 26, -1.3, 1.5); g.stroke(); g.strokeStyle = c; g.lineWidth = 6; g.beginPath(); g.moveTo(-34, 8); g.lineTo(34, 8); g.moveTo(-34, 24); g.lineTo(34, 24); g.stroke(); }
  if (id === 'shop') { g.rotate(.7); g.fillRect(-6, -50, 12, 108); g.fillRect(-34, -58, 68, 26); g.rotate(-1.4); g.fillRect(-6, -56, 12, 114); g.fillStyle = '#e9b13c'; g.fillRect(-9, 22, 18, 38); } }, { flip: false });
export const twigTex = kind => tex('twig-' + kind, 256, 256, (g, w) => { // a twig full of leaves; seen edge to edge it reads as a crown
  const r = rnd(kind === 'berry' ? 71 : 37), n = kind === 'berry' ? 150 : 125; g.translate(w / 2, w / 2); g.lineCap = 'round';
  for (let i = 0; i < 9; i++) { const a = r() * 6.28; g.strokeStyle = '#4b3a28'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(Math.cos(a) * 50, Math.sin(a) * 50, Math.cos(a + .3) * 96, Math.sin(a + .3) * 96); g.stroke(); }
  for (let i = 0; i < n; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 112, v = .55 + .6 * i / n + r() * .2, L = kind === 'berry' ? 13 + r() * 8 : 12 + r() * 9, W = kind === 'berry' ? 2.6 : 6 + r() * 2; g.save(); g.translate(Math.cos(a) * d, Math.sin(a) * d); g.rotate(a + (r() - .5) * 2.4); const c = kind === 'berry' ? [118, 134, 98] : [96 + r() * 26, 122, 52]; g.fillStyle = `rgb(${c.map(x => Math.min(255, x * v) | 0).join()})`; g.beginPath(); g.moveTo(-L, 0); g.quadraticCurveTo(0, -W * 1.5, L, 0); g.quadraticCurveTo(0, W * 1.5, -L, 0); g.fill(); g.strokeStyle = 'rgba(230,240,190,.22)'; g.lineWidth = 1; g.beginPath(); g.moveTo(-L, 0); g.lineTo(L, 0); g.stroke(); g.restore(); }
  if (kind === 'berry') for (let i = 0; i < 46; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 96, x = Math.cos(a) * d, y = Math.sin(a) * d; g.fillStyle = '#c9570f'; g.beginPath(); g.arc(x, y, 4.4, 0, 7); g.fill(); g.fillStyle = '#f6a44a'; g.beginPath(); g.arc(x - 1.2, y - 1.3, 1.7, 0, 7); g.fill(); }
}, { flip: false });
export const puffTex = () => tex('puff', 128, 128, (g, w) => { const r = rnd(9); for (let i = 0; i < 26; i++) { const a = r() * 6.28, d = r() * 30, x = 64 + Math.cos(a) * d, y = 64 + Math.sin(a) * d, s = 14 + r() * 18, q = g.createRadialGradient(x, y, 0, x, y, s); q.addColorStop(0, 'rgba(255,255,255,.32)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, w, w); } });
export const foamTex = () => tex('foam', 256, 512, (g, w, h) => { // soft lace: a veil of fine bubbles with holes in it, thicker in the middle; seamless from top to bottom
  let s = 7; const r = () => (s = s * 48271 % 2147483647) / 2147483647, blob = (x, y, q, a) => { for (const o of [-h, 0, h]) { if (y + o < -q || y + o > h + q) continue; const k = g.createRadialGradient(x, y + o, 0, x, y + o, q); k.addColorStop(0, `rgba(255,255,255,${a})`); k.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = k; g.fillRect(x - q, y + o - q, q * 2, q * 2); } }, mid = () => w / 2 + (r() + r() + r() - 1.5) * w * .30;
  g.clearRect(0, 0, w, h); for (let i = 0; i < 90; i++) blob(mid(), r() * h, 18 + r() * 34, .12); for (let i = 0; i < 1500; i++) blob(mid(), r() * h, 2 + r() * 6, .10 + r() * .28);
  g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 260; i++) blob(r() * w, r() * h, 5 + r() * 13, .55); g.globalCompositeOperation = 'source-over'; for (let i = 0; i < 700; i++) blob(mid(), r() * h, 1 + r() * 2.4, .35);
}, { repeat: true });
export const holeTex = () => tex('hole', 128, 128, (g) => { const r = rnd(33); g.translate(64, 64); g.fillStyle = '#c9a271'; g.beginPath(); for (let i = 0; i < 22; i++) { const a = i / 22 * 6.283, d = i % 2 ? 62 : 34 + r() * 14; g.lineTo(Math.cos(a) * d, Math.sin(a) * d); } g.fill(); g.fillStyle = '#0d1a20'; g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, d = i % 2 ? 40 : 26 + r() * 10; g.lineTo(Math.cos(a) * d, Math.sin(a) * d); } g.fill(); });

// tileable noise: rgb = three octave sets for clouds and foam
export function noiseTex() {
  const n = 256, d = new Uint8Array(n * n * 4);
  const layer = (f, seed) => { const g = []; const r = rnd(seed); for (let i = 0; i < f * f; i++) g.push(r()); return (x, y) => { const u = x / n * f, v = y / n * f, a = u | 0, b = v | 0, s = u - a, q = v - b, S = s * s * (3 - 2 * s), Q = q * q * (3 - 2 * q), G = (i, j) => g[(j % f) * f + (i % f)]; return (G(a, b) * (1 - S) + G(a + 1, b) * S) * (1 - Q) + (G(a, b + 1) * (1 - S) + G(a + 1, b + 1) * S) * Q; }; };
  const mk = s => { const L = [4, 8, 16, 32, 64].map((f, i) => layer(f, s + i * 13)); return (x, y) => L.reduce((a, l, i) => a + l(x, y) * Math.pow(.5, i + 1), 0) / .97; };
  const A = mk(101), B = mk(202), C = layer(64, 303), D = layer(32, 404);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = (y * n + x) * 4; d[i] = A(x, y) * 255; d[i + 1] = B(x, y) * 255; d[i + 2] = (C(x, y) * .55 + D(x, y) * .45) * 255; d[i + 3] = 255; }
  const x = new THREE.DataTexture(d, n, n); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.minFilter = THREE.LinearMipmapLinearFilter; x.magFilter = THREE.LinearFilter; x.generateMipmaps = true; x.needsUpdate = true; return x;
}
export function waterNormals() {
  const n = 256, d = new Uint8Array(n * n * 4), W = []; const r = rnd(8);
  for (let i = 0; i < 26; i++) { const a = (r() - .5) * 2.6, f = 2 + (r() * r() * 22 | 0); W.push([Math.round(Math.cos(a) * f), Math.round(Math.sin(a) * f), r() * 6.28, 1 / (f + 1.5)]); }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let dx = 0, dy = 0; for (const [u, v, p, a] of W) { const q = 6.2832 * (u * x + v * y) / n + p, c = Math.exp(Math.sin(q) - 1) * Math.cos(q) * a; dx += c * u; dy += c * v; } const i = (y * n + x) * 4; d[i] = Math.max(0, Math.min(255, 128 + dx * 34)); d[i + 1] = Math.max(0, Math.min(255, 128 + dy * 34)); d[i + 2] = 255; d[i + 3] = 255; }
  const x = new THREE.DataTexture(d, n, n); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.minFilter = THREE.LinearMipmapLinearFilter; x.magFilter = THREE.LinearFilter; x.generateMipmaps = true; x.needsUpdate = true; return x;
}

// ---------- finds as SVG ----------
const S = (b, v = '0 0 120 120') => `<svg viewBox="${v}" aria-hidden="true" stroke="#1A1714" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round" fill="none">${b}</svg>`;
export const ICON = {
  pipe: S('<path d="M14 88 78 62" stroke-width="13"/><path d="M14 88 78 62" stroke="#F4EDDD" stroke-width="7"/><path d="M74 66q-6-26 6-40l24 8q2 28-18 38z" fill="#F4EDDD"/><ellipse cx="92" cy="30" rx="12.5" ry="5.5" transform="rotate(18 92 30)" fill="#5B4634"/><path d="M82 72l-2 9" stroke-width="6"/><path d="M77 52q12 6 26 2" stroke-width="2"/>'),
  tile: S('<rect x="18" y="18" width="84" height="84" rx="3" fill="#F1F5F8"/><g stroke="#1F4FA3"><path d="M24 40q14-2 16-16M80 24q2 14 16 16M96 80q-14 2-16 16M40 96q-2-14-16-16"/><path d="M42 72q18 12 38-1l-5-1H42z" fill="#1F4FA3"/><path d="M60 68V38M63 40q15 10 0 24zM57 44 45 64h12z" fill="#1F4FA3"/><path d="M36 84h48" stroke-width="2"/></g><path d="m84 102 6-15 12-5" stroke-width="2.5"/>'),
  comb: S('<path d="M22 34h76l4 22H18z" fill="#DDBF8C"/><path d="M18 56h84v8H18z" fill="#C79F66"/><path d="M22 64v28M30 64v30M38 64v30M46 64v30M54 64v18M62 64v30M70 64v30M78 64v30M86 64v30M96 64v26" stroke="#1A1714" stroke-width="5.5"/><path d="M22 64v28M30 64v30M38 64v30M46 64v30M54 64v18M62 64v30M70 64v30M78 64v30M86 64v30M96 64v26" stroke="#DDBF8C" stroke-width="2.6"/><g stroke-width="2"><circle cx="36" cy="45" r="4.5"/><circle cx="60" cy="45" r="4.5"/><circle cx="84" cy="45" r="4.5"/></g>'),
  skate: S('<path d="M12 74q-2-12 10-12 10-6 18 2h40q8-10 18-6 12 2 10 14-2 10-14 10H26q-12 2-14-8z" fill="#EADDBF"/><path d="M20 84h76" stroke="#B59E74" stroke-width="4"/><circle cx="24" cy="72" r="4" fill="#1A1714"/><circle cx="96" cy="70" r="4" fill="#1A1714"/><path d="M36 62q24-46 48 0" stroke="#7A5232" stroke-width="5"/><path d="M36 62q24-46 48 0" stroke-dasharray="3 7" stroke-width="2"/>'),
  clog: S('<path d="M10 78q-2-18 10-22 18-4 30 2l14-18q12-10 28-6 14 4 18 24 2 22-6 26-30 8-78 4-14-2-16-10z" fill="#CFA468"/><path d="M56 60q4-20 22-22 18 0 26 12-20 20-48 10z" fill="#5C3F25"/><path d="M12 78q46 12 96 2M22 62q12-3 24 1" stroke-width="2"/>'),
  badge: S('<path d="M60 14q16 6 18 22 16 4 18 22 0 30-36 50-36-20-36-50 2-18 18-22 2-16 18-22z" fill="#B9BEC2"/><path d="M60 32c6 0 9 5 8 11l10 34H42l10-34c-1-6 2-11 8-11z" fill="#E3E7E9"/><circle cx="60" cy="42" r="5" fill="#8D9499"/><path d="M46 88h28M30 58h6M84 58h6M60 20v5" stroke-width="2.5"/><circle cx="26" cy="38" r="5"/><circle cx="94" cy="38" r="5"/>'),
  jug: S('<path d="M48 12h26l-3 22q24 12 24 40 0 26-16 34H42q-17-8-17-34 0-28 26-40z" fill="#B47A48"/><path d="M74 20q22 0 20 20-2 12-10 12" stroke-width="7"/><path d="M74 20q22 0 20 20-2 12-10 12" stroke="#B47A48" stroke-width="2"/><path d="M46 38q14-6 28 0 0 34-14 40-14-6-14-40z" fill="#DDA76B"/><path d="M50 46h7M64 46h7M60 48v7M54 60h13" stroke-width="2.6"/><path d="M50 64l3 8M57 65l1 11M64 65l-1 11M71 64l-3 8" stroke-width="2"/><circle cx="60" cy="92" r="8" fill="#DDA76B"/>'),
  lion: S('<path d="M60 12q28-2 40 22 14 26-2 50-16 24-42 23-30-1-42-28-10-26 6-48 14-18 40-19z" fill="#CDD2D4"/><circle cx="60" cy="60" r="37" stroke-dasharray="2 5" stroke-width="2.5"/><g transform="translate(58 64) scale(.52)" fill="#7F878C" stroke="none"><path d="M-20 30C-24 8-8-6-6-24L20-22C22-2 10 12 6 32z"/><circle cx="6" cy="-38" r="21"/><path d="M-12 26l-12 18 14 10h14l-6-8 2-14zM4 28l12 10-4 14h16l-4-20-14-10zM14-14l22 6 8-12-8-4-6 6-14-4zM12-24l18-4 10-16-8-4-8 12-14 4z"/></g><path d="M44 76q-20 0-12-22 4-8 0-16" stroke="#7F878C" stroke-width="4"/>'),
  real: S('<path d="M34 18 82 14l24 30-6 42-30 20-44-8-14-34z" fill="#C6CBCD"/><path d="M60 24v72M24 60h72" stroke-width="7"/><path d="M60 24v72M24 60h72" stroke="#EEF1F2" stroke-width="2"/><path d="M36 36h14v14H36zM72 74h12v12H72z" fill="#8D969B" stroke-width="2.2"/><path d="M70 50V36q7-8 14 0v14M36 84q0-12 7-14 7 2 7 14z" fill="#8D969B" stroke-width="2.2"/>'),
  astro: S('<circle cx="60" cy="66" r="42" fill="#D9A441"/><path d="M60 66m-30 0a30 30 0 1 0 60 0 30 30 0 1 0-60 0" fill="#FFF8E8"/><path d="M56 30h8v72h-8zM24 62h72v8H24z" fill="#D9A441"/><path d="M32 92 88 40" stroke-width="10"/><path d="M32 92 88 40" stroke="#F0C567" stroke-width="4.5"/><circle cx="60" cy="66" r="7" fill="#A9741F"/><circle cx="60" cy="15" r="8" stroke-width="4"/><path d="M28 48l5 3M38 36l4 5M92 48l-5 3M82 36l-4 5" stroke-width="2.4"/>'),
  prints: S('<path d="M22 34 78 20l22 66-58 18z" fill="#CDBB93"/><path d="M18 28 76 18l18 68-58 14z" fill="#E4D6B2"/><path d="M14 24 72 14l14 70-60 10z" fill="#F7EED7"/><path d="M24 32l42-7 9 44-43 7z" fill="#EADFC2" stroke-width="2"/><path d="M34 66q6-20 14-14 2-14 10-14 8 2 6 14 8 0 8 10M44 40l5 4M52 58l6-2" stroke-width="2.2"/><path d="M88 96q10-2 14-12M94 104q12-2 16-14" stroke="#7FB4D6"/>'),
  dress: S('<path d="M46 16q14 8 28 0l6 12 20 12-8 16-14-6 2 12q16 24 22 46H18q6-22 22-46l2-12-14 6-8-16 20-12z" fill="#A9743E"/><path d="M42 50h36M60 24v26" stroke-width="2.4"/><path d="M42 62Q30 84 28 108M60 62v46M78 62q12 22 14 46" stroke="#7E5227" stroke-width="2.6"/><g fill="#F0D9A6" stroke-width="1.6"><circle cx="48" cy="84" r="4"/><circle cx="72" cy="84" r="4"/><circle cx="42" cy="99" r="4"/><circle cx="78" cy="99" r="4"/><circle cx="53" cy="70" r="3"/><circle cx="67" cy="70" r="3"/></g>')
};
const U = b => `<svg viewBox="0 0 32 32" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round">${b}</svg>`;
export const UI = {
  book: U('<path d="M16 8Q10 4 4 6v20q6-2 12 2 6-4 12-2V6q-6-2-12 2zM16 8v20M8 12h4M8 17h4M20 12h4M20 17h4"/>'),
  map: U('<path d="M4 8l8-3 8 3 8-3v19l-8 3-8-3-8 3zM12 5v19M20 8v19"/>'), menu: U('<path d="M5 9h22M5 16h22M5 23h22"/>'), x: U('<path d="M7 7l18 18M25 7 7 25"/>'),
  sail: U('<path d="M16 4v24M18 6q10 6 0 14M14 9 6 20h8M6 25h20"/>'), cab: U('<path d="M5 5h22v22H5zM5 16h22M16 5v22M10 10h1M21 10h1M10 21h1M21 21h1"/>'),
  coin: U('<circle cx="16" cy="16" r="11" fill="#F0B83A"/><path d="M16 10v12M12.500 13h5a2.500 2.500 0 0 1 0 5h-5" stroke-width="2.2"/>'), up: U('<path d="M16 26V7M8 14l8-8 8 8"/>'), down: U('<path d="M16 6v19M8 18l8 8 8-8"/>'),
  fire: U('<circle cx="12" cy="20" r="7.5" fill="currentColor"/><path d="M18 14q3-7 9-6M24 3l1 3M29 9l-3-1"/>'), hand: U('<path d="M9 17V9a2 2 0 0 1 4 0v6V6a2 2 0 0 1 4 0v9-7a2 2 0 0 1 4 0v8-4a2 2 0 0 1 4 0v8q0 8-9 8-6 0-9-6l-3-6q2-2 5 1z"/>'),
  shield: U('<path d="M16 4l10 3v9q0 8-10 12Q6 24 6 16V7zM16 4v24M6 14h20"/>'), heart: U('<path d="M16 27Q4 18 4 11a6 6 0 0 1 12-2 6 6 0 0 1 12 2q0 7-12 16z" fill="#d9361f"/>'),
  sword: U('<path d="M28 4 13 19M28 4l-2 7L15 21M9 15l8 8M12 20l-6 6M4 24l4 4"/>'), spade: U('<path d="M20 4l8 8-7 6q-5 1-7-1t0-7zM15 17 5 27M3 25l4 4"/>'), jump: U('<path d="M16 22V6M9 12l7-7 7 7M6 27h20"/>'),
  voyage: U('<path d="M7 5h18v22H7zM11 11h10M11 16h6M18 20l5 5M23 20l-5 5"/>')
};

// ----- rooms behind the windows: four back walls (top row) and four things standing in the room (bottom row, see-through) -----
export const roomTex = () => tex('rooms', 1024, 512, (g, W, H) => {
  const q = 256, R = (c, x, y, w, h) => { g.fillStyle = c; g.fillRect(x, y, w, h); }, frame = (x, y, w, h, c) => { R('#2a1a0e', x - 7, y - 7, w + 14, h + 14); R('#b98a3c', x - 4, y - 4, w + 8, h + 8); R(c, x, y, w, h); }; g.clearRect(0, 0, W, H);
  for (let i = 0; i < 4; i++) { const X = i * q; R(['#cbbf9f', '#bfb79c', '#8f7f5e', '#c7bea6'][i], X, 0, q, q); g.fillStyle = '#0000000d'; for (let k = 0; k < 40; k++) g.fillRect(X + (k * 97 % 230), k * 53 % 240, 26, 16); R('#5a3a20', X, 176, q, 80); g.fillStyle = '#3c2614'; for (let k = 0; k < 6; k++) g.fillRect(X + k * 43, 176, 3, 80); R('#6d4a2a', X, 172, q, 7); for (let k = 0; k < 16; k++) { R('#e9ecee', X + k * 16 + 1, 240, 14, 14); g.fillStyle = '#4a6fa8'; g.fillRect(X + k * 16 + 5, 244, 6, 6); } }
  // 0: map of the seven provinces and a painting; 1: great cupboard with china; 2: hearth with tiles; 3: box bed
  frame(26, 34, 118, 92, '#d9c48e'); g.fillStyle = '#7f9a86'; g.beginPath(); g.moveTo(60, 44); g.lineTo(120, 50); g.lineTo(126, 100); g.lineTo(84, 118); g.lineTo(50, 90); g.fill(); g.strokeStyle = '#7a4a2a'; g.lineWidth = 2; g.stroke(); frame(182, 52, 46, 58, '#33463a'); R('#c9a27a', 198, 66, 14, 18); R('#e8e2d0', 193, 84, 24, 10);
  R('#4a2c16', 306, 40, 148, 200); R('#6a4222', 312, 48, 136, 186); for (const x of [320, 384]) { R('#3a2211', x, 60, 56, 74); R('#7a4e2a', x + 6, 66, 44, 62); R('#3a2211', x, 146, 56, 78); R('#7a4e2a', x + 6, 152, 44, 66); } for (const [x, h] of [[322, 24], [350, 32], [380, 36], [410, 30], [436, 24]]) { g.fillStyle = '#e8edf2'; g.beginPath(); g.ellipse(x, 40 - h / 2, 8, h / 2, 0, 0, 7); g.fill(); g.fillStyle = '#3d63a6'; g.fillRect(x - 6, 36 - h / 2, 12, 4); }
  R('#2b1c12', 560, 60, 160, 16); R('#d8d2c2', 572, 76, 136, 164); for (let y = 0; y < 8; y++) for (let x = 0; x < 7; x++) { R('#eef1f3', 573 + x * 19.4, 78 + y * 20, 17, 18); g.fillStyle = '#5377ad'; g.fillRect(579 + x * 19.4, 84 + y * 20, 6, 6); } R('#120b08', 600, 130, 80, 110); const f = g.createRadialGradient(640, 228, 3, 640, 220, 46); f.addColorStop(0, '#ffd27a'); f.addColorStop(.4, '#e0702a'); f.addColorStop(1, '#e0702a00'); g.fillStyle = f; g.fillRect(600, 150, 80, 90);
  R('#4e3219', 800, 56, 180, 184); R('#1c100a', 816, 72, 148, 150); R('#7c2f26', 816, 72, 40, 150); R('#7c2f26', 930, 72, 34, 150); R('#e9e2d2', 846, 168, 96, 40); R('#b8c1c6', 846, 190, 96, 32); R('#4e3219', 800, 218, 180, 22);
  // things in the room
  const table = (x, w, c) => { g.fillStyle = c; g.beginPath(); g.moveTo(x, 410); g.lineTo(x + w, 410); g.lineTo(x + w + 6, 470); g.lineTo(x - 6, 470); g.fill(); for (let k = 0; k < 9; k++) { g.fillStyle = k % 2 ? '#d7a64a' : '#23385e'; g.fillRect(x + k * w / 9, 418 + (k % 3) * 9, w / 11, 6); } R('#3a2211', x + 8, 470, 8, 38); R('#3a2211', x + w - 16, 470, 8, 38); }, candle = x => { R('#c79a45', x - 6, 402, 12, 8); R('#c79a45', x - 1.5, 388, 3, 14); R('#f1ead6', x - 2.5, 370, 5, 18); const k = g.createRadialGradient(x, 364, 1, x, 364, 16); k.addColorStop(0, '#fff3c4'); k.addColorStop(1, '#ffc46b00'); g.fillStyle = k; g.fillRect(x - 16, 348, 32, 32); };
  table(70, 120, '#8e2b20'); candle(120); R('#e6e0cd', 150, 398, 22, 12);
  { const x = 384; g.fillStyle = '#2f4a6a'; g.beginPath(); g.moveTo(x - 20, 392); g.lineTo(x + 20, 392); g.lineTo(x + 42, 508); g.lineTo(x - 42, 508); g.fill(); g.fillStyle = '#d9a441'; g.beginPath(); g.moveTo(x - 20, 350); g.lineTo(x + 20, 350); g.lineTo(x + 22, 396); g.lineTo(x - 22, 396); g.fill(); g.fillStyle = '#e2ab86'; g.beginPath(); g.ellipse(x, 330, 12, 16, 0, 0, 7); g.fill(); g.fillStyle = '#f0ead9'; g.beginPath(); g.ellipse(x, 322, 16, 15, 0, 0, 7); g.fill(); g.fillStyle = '#e2ab86'; g.beginPath(); g.ellipse(x + 2, 332, 9, 12, 0, 0, 7); g.fill(); R('#f0ead9', x - 24, 346, 48, 10); }
  for (const x of [566, 660]) { R('#4a2c16', x, 380, 8, 128); R('#4a2c16', x + 44, 380, 8, 128); R('#7c2f26', x + 2, 384, 48, 34); R('#5b371c', x - 2, 440, 56, 10); }
  table(830, 130, '#d8cfba'); candle(930); g.fillStyle = '#a9b9c4'; g.beginPath(); g.ellipse(870, 396, 12, 15, 0, 0, 7); g.fill();
}, { wrap: false });
