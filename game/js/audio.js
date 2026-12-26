// Recordings made for this game (assets/snd, see README and tools/sounds.py). Small noises, and whatever has not been loaded yet, are synthesised.
import { save } from './save.js';
let A = null, out, noiseB, surf, windG, rainG;
export function wake() {
  if (A) { A.resume?.().catch?.(() => {}); return; }
  try { A = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; }
  out = A.createGain(); out.gain.value = save.sound ? .8 : 0; const c = A.createDynamicsCompressor(); out.connect(c); c.connect(A.destination);
  noiseB = A.createBuffer(1, A.sampleRate * 3, A.sampleRate); const d = noiseB.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { l = l * .96 + (Math.random() * 2 - 1) * .04; d[i] = l * 5 + (Math.random() * 2 - 1) * .12; }
  for (const n of ['cannon1', 'cannon2', 'cannon3', 'sword-hit', 'sword-clash', 'sword-whoosh', 'gull1', 'gull2', 'step-stone1', 'step-stone2', 'step-stone3', 'step-stone4']) get(n); setTimeout(() => ['thunder', 'bell', 'cheer', 'pistol'].forEach(get), 7000);
  surf = loop(420, .16); windG = loop(900, .03, 'bandpass'); rainG = loop(3200, 0, 'highpass'); A.resume?.().catch?.(() => {});
}
function loop(f, g, type = 'lowpass') { const s = A.createBufferSource(); s.buffer = noiseB; s.loop = true; const b = A.createBiquadFilter(); b.type = type; b.frequency.value = f; const v = A.createGain(); v.gain.value = g; s.connect(b); b.connect(v); v.connect(out); s.start(0, Math.random() * 2); return { b, v }; }
/** For parts that make their own sounds: the audio context, the master volume and three seconds of soft noise. null = no sound yet. */
export const bus = () => A && { A, out, noise: noiseB };
export function mute(on) { if (out) out.gain.setTargetAtTime(on ? 0 : .8, A.currentTime, .05); }
const asked = {};
/** Loads a recording once. Resolves to null if it is not there; then a synthetic sound takes its place. */
export function get(n) { return asked[n] ||= fetch(new URL(`../assets/snd/${n}.mp3`, import.meta.url)).then(r => r.ok ? r.arrayBuffer() : Promise.reject()).then(b => A.decodeAudioData(b)).then(b => snds[n] = b).catch(() => null); }
// Sounds that go on and on, with their length in seconds: the recording repeats itself from .1 s to .1 s + this (see tools/sounds.py).
const LOOPS = { gulls: 7.7, storm: 7.5, rain: 5, waves: 6.5, creak: 5.9, tavern: 8.5, fire: 5, under: 5.6 }, beds = {};
/** Lets a loop sound at this volume, 0 = off. It starts and stops by itself. */
export function bed(n, vol, soft = .8, rate = 1) {
  if (!A) return; const t = A.currentTime; let b = beds[n]; if (!b) { if (vol < .004) return; if (!snds[n]) { get(n); return; } const s = A.createBufferSource(), v = A.createGain(); s.buffer = snds[n]; s.loop = true; s.loopStart = .1; s.loopEnd = .1 + LOOPS[n]; s.playbackRate.value = rate; v.gain.value = 0; s.connect(v); v.connect(out); s.start(0, .1 + Math.random() * (LOOPS[n] - .2)); b = beds[n] = { s, v, off: 0 }; }
  b.v.gain.setTargetAtTime(vol, t, soft); if (vol >= .004) b.off = 0; else if (!b.off) b.off = t + soft * 5; else if (t > b.off) { b.s.stop(); b.v.disconnect(); delete beds[n]; }
}
/** What a place of its own (Nova Zembla) asks for: { storm, waves, creak }. Empty it when you leave. */
export const extra = {};
/** Sea, wind, rain, the gulls near the coast and the creaking of the ship (ship = 1 on board). day = 0 at night. */
export function ambience(t, speed, shore, storm = 0, day = 1, ship = 0, indoors = false) {
  if (!A) return; const n = A.currentTime, q = indoors ? .12 : 1, w = (snds.waves ? .35 : 1) * q; bed('gulls', (.02 + shore * .13) * day * (1 - storm)); bed('waves', Math.max((.16 + shore * .16 + .05 * Math.sin(t * .5)) * (1 - storm * .6) * q, extra.waves || 0)); bed('creak', Math.max(ship * (.05 + Math.min(.10, speed * .006) + storm * .14), extra.creak || 0)); bed('storm', Math.max(storm * .5, extra.storm || 0)); bed('rain', storm * .26);
  surf.v.gain.setTargetAtTime((.10 + .07 * Math.sin(t * .5) + shore * .13 * (1 + Math.sin(t * .9))) * w + speed * .010, n, .3); surf.b.frequency.setTargetAtTime(330 + speed * 34, n, .4); windG.v.gain.setTargetAtTime((.030 + speed * .004 + .012 * Math.sin(t * .31)) * q + storm * (snds.storm ? .02 : 1) * (.10 + .05 * Math.sin(t * .83) + .03 * Math.sin(t * 2.1)), n, .5); windG.b.frequency.setTargetAtTime(900 + storm * (260 * Math.sin(t * .7) - 200), n, .6); rainG.v.gain.setTargetAtTime(snds.rain ? 0 : storm * .16, n, .8);
}
function burst(f0, f1, dur, g, type = 'lowpass', when = 0) { if (!A) return; const n = A.currentTime + when, s = A.createBufferSource(); s.buffer = noiseB; const b = A.createBiquadFilter(); b.type = type; b.frequency.setValueAtTime(f0, n); b.frequency.exponentialRampToValueAtTime(f1, n + dur); const v = A.createGain(); v.gain.setValueAtTime(g, n); v.gain.exponentialRampToValueAtTime(.001, n + dur); s.connect(b); b.connect(v); v.connect(out); s.start(n, Math.random() * 2, dur + .05); }
function tone(f0, f1, dur, g, type = 'sine', when = 0, att = .005) { if (!A) return; const n = A.currentTime + when, o = A.createOscillator(); o.type = type; o.frequency.setValueAtTime(f0, n); o.frequency.exponentialRampToValueAtTime(Math.max(1, f1), n + dur); const v = A.createGain(); v.gain.setValueAtTime(.0001, n); v.gain.linearRampToValueAtTime(g, n + att); v.gain.exponentialRampToValueAtTime(.001, n + dur); o.connect(v); v.connect(out); o.start(n); o.stop(n + dur + .05); }
const snds = {}, LOUD = [1.05, .66, .62]; let firing = [], roar = -9, air = null, foot = 0;
/** Play a recording. d = metres away, side = -1 left .. 1 right. */
function play(n, g = 1, rate = 1, d = 0, side = 0, when = 0, cut = 16000) {
  const b = snds[n]; if (!A || !b) return null; const s = A.createBufferSource(), f = A.createBiquadFilter(), v = A.createGain(), p = A.createStereoPanner?.(), at = A.currentTime + when; s.buffer = b; s.playbackRate.value = rate; f.type = 'lowpass'; f.frequency.value = Math.min(18000, Math.max(420, cut)); v.gain.value = g;
  s.connect(f); f.connect(v); if (p) { p.pan.value = Math.max(-.85, Math.min(.85, side * Math.min(1, d / 25))); v.connect(p); p.connect(out); } else v.connect(out); s.start(at); return { v, at, end: at + b.duration / rate };
}
/** A shot. heavy = big ship. Far away it is softer, duller and later: sound does 340 m/s. */
function gun(d, side = 0, heavy = false) {
  const n = A.currentTime; firing = firing.filter(t => t > n); if (firing.length > 7) return true; const long = snds.cannon3 && n - roar > 3.5 && (heavy || d > 140 ? Math.random() < .7 : Math.random() < .18), k = long ? 2 : (d > 60 || heavy ? Math.random() < .75 : Math.random() < .5) ? 1 : 0, rate = (heavy ? .84 : 1) * (.92 + Math.random() * .16);
  const s = play('cannon' + (k + 1), LOUD[k] * 1.15 / (1 + d * .012) / (1 + firing.length * .16), rate, d, side, Math.min(1.2, d / 340), 15000 * Math.exp(-d / 95)); if (!s) return false; if (long) roar = n; firing.push(s.at + (s.end - s.at) * .5); return true;
}
/** The blade met something: the whoosh through the air breaks off. */
const landed = d => { if (air && d < 4 && A.currentTime - air.at < .4) air.v.gain.setTargetAtTime(0, A.currentTime, .015); air = null; };
/** For tests: which recordings are loaded and how many shots are sounding. */
export const gunState = () => ({ loaded: Object.fromEntries(Object.entries(snds).map(([k, b]) => [k, +b.duration.toFixed(2)])), firing: firing.length, on: A?.state });
export const listen = () => { const n = A.createAnalyser(); n.fftSize = 2048; out.connect(n); const b = new Float32Array(2048); return () => { n.getFloatTimeDomainData(b); return Math.sqrt(b.reduce((s, x) => s + x * x, 0) / 2048); }; };
export const sfx = {
  cannon: (d, side, heavy) => { if (!A || gun(d, side, heavy)) return; const g = 1 / (1 + d * .018); burst(2600, 90, .9, 1.6 * g); tone(120, 34, .7, 1.1 * g); }, splash: d => burst(1800, 500, .5, .5 / (1 + d * .03)), hit: () => { burst(3200, 200, .4, 1.3); tone(190, 60, .3, .7, 'triangle'); },
  ready: () => { tone(300, 180, .09, .22, 'square'); burst(1400, 500, .1, .3); tone(210, 130, .12, .2, 'square', .1); },
  thunder: d => { const g = Math.max(.25, 1 - d / 1500); if (play('thunder', g * 1.1, .86 + Math.random() * .24, d, Math.random() * 2 - 1, 0, 16000 * Math.exp(-d / 420))) return; if (d < 650) burst(5200, 500, .35, .9 * g, 'highpass'); for (let i = 0; i < 6; i++) burst(260 - i * 22, 45, 1.3 + Math.random() * 1.3, (1.5 - i * .17) * g, 'lowpass', i * (.18 + Math.random() * .35)); tone(62, 26, 2.6, .55 * g); },
  slam: d => { const g = 1 / (1 + d * .02); burst(900, 160, .7, .55 * g); burst(3800, 1200, .9, .16 * g, 'highpass', .12); }, dig: () => burst(2400, 700, .28, .5, 'bandpass'), hammer: (d = 0) => { const g = 1 / (1 + d * d * .02); tone(420, 180, .08, .5 * g, 'square'); burst(1500, 600, .06, .5 * g); }, step: k => k === 'wood' ? (burst(420, 150, .09, .30), tone(120 + Math.random() * 30, 70, .06, .10, 'triangle')) : k === 'stone' ? play('step-stone' + (1 + (foot = (foot + 1 + (Math.random() * 2 | 0)) % 4)), .34, .9 + Math.random() * .2) || burst(1500, 500, .05, .13, 'bandpass') : burst(2600, 900, .13, .10, 'bandpass'), clang: (d = 0) => { landed(d); if (play('sword-clash', .80 / (1 + d * .06), .92 + Math.random() * .18, d)) return;  const g = 1 / (1 + d * .06), f = 1700 + Math.random() * 900; tone(f, f * .985, .45, .16 * g, 'triangle'); tone(f * 2.76, f * 2.7, .22, .08 * g, 'square'); tone(f * 5.4, f * 5.2, .10, .04 * g); burst(6200, 3800, .07, .5 * g, 'highpass'); }, thud: (d = 0) => { burst(420, 90, .20, .9 / (1 + d * .08)); tone(130, 55, .18, .5, 'triangle'); }, drop: () => { tone(2300, 2250, .25, .08, 'triangle'); tone(3100, 3000, .2, .05, 'triangle', .11); burst(900, 300, .12, .3, 'lowpass', .05); }, grapple: () => { burst(700, 2600, .35, .4, 'bandpass'); burst(1500, 500, .12, .6, 'lowpass', .62); tone(520, 300, .10, .25, 'square', .64); }, cheer: () => { for (let i = 0; i < 7; i++) { const f = 170 + Math.random() * 130; tone(f, f * 1.25, .5 + Math.random() * .3, .05, 'sawtooth', Math.random() * .25, .08); } burst(900, 1500, .7, .12, 'bandpass'); }, cut: (d = 0) => { landed(d); if (!play('sword-hit', 1.1 / (1 + d * .06), .9 + Math.random() * .2, d)) { burst(420, 90, .20, .9 / (1 + d * .06)); tone(130, 55, .18, .5, 'triangle'); } },
  swish: (d = 0) => { const s = play('sword-whoosh', .85 / (1 + d * .10), .92 + Math.random() * .2, d); if (s) { if (!d) air = s; return; }  burst(900, 3400, .16, .30, 'bandpass'); burst(3000, 700, .14, .14, 'bandpass', .10); }, draw: () => { burst(5200, 7600, .30, .10, 'highpass'); tone(2100, 2900, .35, .035, 'triangle'); }, rip: () => burst(1400, 3600, .28, .4, 'bandpass'), blow: d => burst(1800, 700, .35, .22 / (1 + d * .05), 'bandpass'), pump: () => burst(500, 1100, .35, .35, 'bandpass'), creak: () => tone(95 + Math.random() * 60, 80 + Math.random() * 70, .5, .035, 'sawtooth', 0, .15),
  coin: () => [1318, 1760, 2093].forEach((f, i) => tone(f, f, .35, .14, 'triangle', i * .07)), find: () => [523, 659, 784, 1047, 1319].forEach((f, i) => tone(f, f, .8, .16, 'triangle', i * .1)), click: () => tone(660, 500, .06, .12, 'triangle'),
  sail: () => { burst(700, 1800, .5, .28, 'bandpass'); burst(400, 200, .4, .3, 'lowpass', .25); }, chain: () => { for (let i = 0; i < 9; i++) tone(700 + Math.random() * 500, 300, .06, .10, 'square', i * .09); }, bell: (d = 0) => { if (d) { play('bell', .8 / (1 + d * .006), 1, d, 0, 0, 14000 * Math.exp(-d / 260)); return; } tone(1244, 1240, 1.6, .16); tone(2480, 2470, .9, .07); tone(1244, 1240, 1.6, .16, 'sine', .32); },
  gull: (d = 25) => { if (play('gull' + (1 + Math.random() * 2 | 0), .34 / (1 + d * .022), .92 + Math.random() * .2, d, Math.random() * 2 - 1, 0, 14000 * Math.exp(-d / 120))) return; for (let i = 0; i < 3; i++) tone(1500 + Math.random() * 200, 900, .22, .028, 'sawtooth', i * .27, .04); }
};
/** The other new recordings: a crew that cheers and a pistol. */
Object.assign(sfx, { cheer: (d = 4) => play('cheer', .7 / (1 + d * .02), .96 + Math.random() * .08, d), pistol: (d = 0, side = 0) => { if (!play('pistol', .95 / (1 + d * .03), .95 + Math.random() * .1, d, side, d / 340, 16000 * Math.exp(-d / 90))) { burst(3600, 300, .25, .9 / (1 + d * .03)); tone(180, 60, .18, .5 / (1 + d * .03)); } } });

// ----- music: [volume, goes on without a pause]. Calm music plays once and then leaves room for the sea. -----
const TRACKS = { harbour: [.26], sea: [.26], battle: [.30, 1], 'tavern-dance': [.20, 1] }; let want = null, last = null, cur = null, rest = 0;
/** Which music belongs to this moment: harbour, sea, battle, tavern-dance, or null for silence. */
export function mood(n) { want = save.music === false || !TRACKS[n] ? null : n; }
const fade = (c, t) => { const n = A.currentTime, g = c.v.gain; g.cancelScheduledValues(n); g.setValueAtTime(g.value, n); g.linearRampToValueAtTime(0, n + t); c.s.stop(n + t + .1); if (c.n !== want) { delete snds['music-' + c.n]; delete asked['music-' + c.n]; } };
export function tickMusic() {
  if (!A) return; const n = A.currentTime; if (want !== last) { last = want; if (TRACKS[want]?.[1]) rest = 0; } if (cur && cur.n !== want) { fade(cur, want === 'battle' ? .9 : 3); rest = cur.calm && !TRACKS[want]?.[1] ? n + 25 : 0; cur = null; } if (!want) return; const [vol, on] = TRACKS[want], k = 'music-' + want, b = snds[k]; if (cur && n > cur.end - 3) { const c = cur; cur = null; fade(c, 3); rest = on ? 0 : n + 50 + Math.random() * 60; }
  if (cur || n < rest) return; if (!b) { get(k); return; } const s = A.createBufferSource(), v = A.createGain(); s.buffer = b; v.gain.setValueAtTime(0, n); v.gain.linearRampToValueAtTime(vol, n + (on ? .8 : 2.5)); s.connect(v); v.connect(out); s.start(n); cur = { n: want, s, v, end: n + b.duration, calm: !on };
}

// ----- voices -----
let mouth = 0; const said = {};
/** Somebody says a line: assets/snd/say/<language>-<id>.mp3. d = metres away, side = -1 left .. 1 right, gap = seconds before the same line may be heard again. now = also when somebody else is talking. */
export async function say(id, { d = 0, side = 0, vol = .85, gap = 40, now = false } = {}) {
  if (!A || !save.sound || save.voices === false) return false; const n = A.currentTime; if ((n < mouth && !now) || n - (said[id] ?? -999) < gap) return false; said[id] = n; mouth = n + 1; const f = `say/${save.lang}-${id}`, b = await get(f); if (!b) return false; mouth = A.currentTime + b.duration + .4; return !!play(f, vol / (1 + d * .05), 1, d, side, 0, 16000 * Math.exp(-d / 110));
}
/** For tests: what sounds now. */
export const sounding = () => ({ beds: Object.fromEntries(Object.entries(beds).map(([k, b]) => [k, +b.v.gain.value.toFixed(3)])), music: cur?.n || null, want, said: { ...said } });
