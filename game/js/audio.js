// Every sound is synthesised; there are no audio files. The tune is an original shanty.
import { save } from './save.js';
let A = null, out, noiseB, surf, windG, rainG, musicT = 0, musicOn = false;
export function wake() {
  if (A) { A.resume?.().catch?.(() => {}); return; }
  try { A = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; }
  out = A.createGain(); out.gain.value = save.sound ? .8 : 0; const c = A.createDynamicsCompressor(); out.connect(c); c.connect(A.destination);
  noiseB = A.createBuffer(1, A.sampleRate * 3, A.sampleRate); const d = noiseB.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { l = l * .96 + (Math.random() * 2 - 1) * .04; d[i] = l * 5 + (Math.random() * 2 - 1) * .12; }
  surf = loop(420, .16); windG = loop(900, .03, 'bandpass'); rainG = loop(3200, 0, 'highpass'); A.resume?.().catch?.(() => {});
}
function loop(f, g, type = 'lowpass') { const s = A.createBufferSource(); s.buffer = noiseB; s.loop = true; const b = A.createBiquadFilter(); b.type = type; b.frequency.value = f; const v = A.createGain(); v.gain.value = g; s.connect(b); b.connect(v); v.connect(out); s.start(0, Math.random() * 2); return { b, v }; }
export function mute(on) { if (out) out.gain.setTargetAtTime(on ? 0 : .8, A.currentTime, .05); }
export function ambience(t, speed, shore, storm = 0) { if (!A) return; const n = A.currentTime; surf.v.gain.setTargetAtTime(.10 + .07 * Math.sin(t * .5) + speed * .010 + shore * .13 * (1 + Math.sin(t * .9)), n, .3); surf.b.frequency.setTargetAtTime(330 + speed * 34, n, .4); windG.v.gain.setTargetAtTime(.030 + speed * .004 + .012 * Math.sin(t * .31) + storm * (.10 + .05 * Math.sin(t * .83) + .03 * Math.sin(t * 2.1)), n, .5); windG.b.frequency.setTargetAtTime(900 + storm * (260 * Math.sin(t * .7) - 200), n, .6); rainG.v.gain.setTargetAtTime(storm * .16, n, .8); }
function burst(f0, f1, dur, g, type = 'lowpass', when = 0) { if (!A) return; const n = A.currentTime + when, s = A.createBufferSource(); s.buffer = noiseB; const b = A.createBiquadFilter(); b.type = type; b.frequency.setValueAtTime(f0, n); b.frequency.exponentialRampToValueAtTime(f1, n + dur); const v = A.createGain(); v.gain.setValueAtTime(g, n); v.gain.exponentialRampToValueAtTime(.001, n + dur); s.connect(b); b.connect(v); v.connect(out); s.start(n, Math.random() * 2, dur + .05); }
function tone(f0, f1, dur, g, type = 'sine', when = 0, att = .005) { if (!A) return; const n = A.currentTime + when, o = A.createOscillator(); o.type = type; o.frequency.setValueAtTime(f0, n); o.frequency.exponentialRampToValueAtTime(Math.max(1, f1), n + dur); const v = A.createGain(); v.gain.setValueAtTime(.0001, n); v.gain.linearRampToValueAtTime(g, n + att); v.gain.exponentialRampToValueAtTime(.001, n + dur); o.connect(v); v.connect(out); o.start(n); o.stop(n + dur + .05); }
export const sfx = {
  cannon: d => { const g = 1 / (1 + d * .018); burst(2600, 90, .9, 1.6 * g); tone(120, 34, .7, 1.1 * g); }, splash: d => burst(1800, 500, .5, .5 / (1 + d * .03)), hit: () => { burst(3200, 200, .4, 1.3); tone(190, 60, .3, .7, 'triangle'); },
  ready: () => { tone(300, 180, .09, .22, 'square'); burst(1400, 500, .1, .3); tone(210, 130, .12, .2, 'square', .1); },
  thunder: d => { const g = Math.max(.25, 1 - d / 1500); if (d < 650) burst(5200, 500, .35, .9 * g, 'highpass'); for (let i = 0; i < 6; i++) burst(260 - i * 22, 45, 1.3 + Math.random() * 1.3, (1.5 - i * .17) * g, 'lowpass', i * (.18 + Math.random() * .35)); tone(62, 26, 2.6, .55 * g); },
  slam: d => { const g = 1 / (1 + d * .02); burst(900, 160, .7, .55 * g); burst(3800, 1200, .9, .16 * g, 'highpass', .12); }, dig: () => burst(2400, 700, .28, .5, 'bandpass'), hammer: (d = 0) => { const g = 1 / (1 + d * d * .02); tone(420, 180, .08, .5 * g, 'square'); burst(1500, 600, .06, .5 * g); }, step: k => k === 'wood' ? (burst(420, 150, .09, .30), tone(120 + Math.random() * 30, 70, .06, .10, 'triangle')) : k === 'stone' ? burst(1500, 500, .05, .13, 'bandpass') : burst(2600, 900, .13, .10, 'bandpass'), swish: () => { burst(900, 3400, .16, .30, 'bandpass'); burst(3000, 700, .14, .14, 'bandpass', .10); }, draw: () => { burst(5200, 7600, .30, .10, 'highpass'); tone(2100, 2900, .35, .035, 'triangle'); }, rip: () => burst(1400, 3600, .28, .4, 'bandpass'), blow: d => burst(1800, 700, .35, .22 / (1 + d * .05), 'bandpass'), pump: () => burst(500, 1100, .35, .35, 'bandpass'), creak: () => tone(95 + Math.random() * 60, 80 + Math.random() * 70, .5, .035, 'sawtooth', 0, .15),
  coin: () => [1318, 1760, 2093].forEach((f, i) => tone(f, f, .35, .14, 'triangle', i * .07)), find: () => [523, 659, 784, 1047, 1319].forEach((f, i) => tone(f, f, .8, .16, 'triangle', i * .1)), click: () => tone(660, 500, .06, .12, 'triangle'),
  sail: () => { burst(700, 1800, .5, .28, 'bandpass'); burst(400, 200, .4, .3, 'lowpass', .25); }, chain: () => { for (let i = 0; i < 9; i++) tone(700 + Math.random() * 500, 300, .06, .10, 'square', i * .09); }, bell: () => { tone(1244, 1240, 1.6, .16); tone(2480, 2470, .9, .07); tone(1244, 1240, 1.6, .16, 'sine', .32); },
  gull: () => { for (let i = 0; i < 3; i++) tone(1500 + Math.random() * 200, 900, .22, .028, 'sawtooth', i * .27, .04); }
};
// D-dorian, 6/8
const TUNE = [[62, 2], [65, 1], [69, 2], [69, 1], [67, 1], [65, 1], [67, 1], [69, 3], [72, 2], [71, 1], [69, 2], [67, 1], [65, 1], [67, 1], [64, 1], [62, 3], [62, 2], [65, 1], [69, 2], [69, 1], [72, 1], [71, 1], [72, 1], [74, 3], [72, 2], [69, 1], [67, 2], [65, 1], [64, 1], [65, 1], [64, 1], [62, 3]];
const BASS = [38, 38, 43, 45, 41, 43, 45, 38, 38, 38, 41, 43, 41, 43, 45, 38];
export function music(on) { musicOn = on; if (on && A) musicT = Math.max(musicT, A.currentTime + .2); }
export function tickMusic() {
  if (!A || !musicOn || !save.sound || A.currentTime < musicT - .6) return; const u = .19, m = n => 440 * 2 ** ((n - 69) / 12); if (musicT < A.currentTime) musicT = A.currentTime + .1; let t = musicT - A.currentTime;
  for (const [n, d] of TUNE) { tone(m(n), m(n), d * u * 1.05, .055, 'sawtooth', t, .03); tone(m(n + 12) * 1.004, m(n + 12), d * u, .02, 'square', t, .03); t += d * u; }
  let b = musicT - A.currentTime; for (const n of BASS) { tone(m(n), m(n), u * 2.6, .10, 'triangle', b); burst(300, 90, .12, .18, 'lowpass', b); burst(2200, 1200, .05, .05, 'highpass', b + u * 2); b += u * 3; } musicT += BASS.length * 3 * u;
}
