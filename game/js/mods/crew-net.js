// The wire between the players on one ship. claude.ai carries small messages between people who have the game open at the same moment (its `room`).
// Outside claude.ai, or with only the public link, there is no wire: open() then throws 'none'.
// Whatever comes in was made by somebody else's browser. It is never trusted: num, int, arr and word cut it to size, and nothing of it becomes HTML.

export const num = (v, a, b, d = 0) => typeof v === 'number' && Number.isFinite(v) ? Math.min(b, Math.max(a, v)) : d;
export const int = (v, a, b, d = 0) => Math.round(num(v, a, b, d));
export const arr = (v, n) => Array.isArray(v) ? v.slice(0, n) : [];
/** A name: letters, digits and a few signs, never long. */
export const word = (v, n = 14) => typeof v === 'string' ? v.slice(0, 80).normalize('NFC').replace(/[^\p{L}\p{N} .'-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, n) : '';

const LETTERS = 'BCDFGHJKLMNPRSTVWXZ'; // no vowels, so no words by accident
export const newCode = () => [...crypto.getRandomValues(new Uint32Array(4))].map(n => LETTERS[n % LETTERS.length]).join('');
export const cleanCode = s => String(s ?? '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 4);

let ask = null;
/** The room of claude.ai, or null. Asked for only when somebody wants to play together. It can take a minute before the answer is no. */
export const getRoom = () => ask ||= Promise.race([Promise.resolve().then(() => window.claude?.use?.('room')).catch(() => null), new Promise(r => setTimeout(r, 62000, null))]).then(r => { if (!r?.join) { ask = null; return null; } return r; });

export class Wire {
  static async open(code) { const room = await getRoom(); if (!room) throw new Error('none'); return new Wire(await room.join('kaper-' + code.toLowerCase()), code); }
  constructor(net, code) { this.net = net; this.code = code; this.dead = null; this.off = net.onPeers?.(() => {}, e => { this.dead = e?.code || 'gone'; }); }
  /** Everybody who is here: [{ id, me, d: what they say about themselves }] */
  list() { let l = null; try { l = this.net.peers(); } catch { /* the room has gone */ } return arr(l, 40).filter(p => p && typeof p.peer === 'string').map(p => ({ id: p.peer, me: p.sameTab === true, d: p.presence && typeof p.presence === 'object' ? p.presence : {} })); }
  /** What I say about myself. A field stays as it is until it is sent again; null takes it away. */
  send(patch) { try { Promise.resolve(this.net.presence(patch)).catch(() => {}); } catch { /* the room has gone */ } }
  get on() { try { return !this.dead && this.net.connected() !== false; } catch { return false; } }
  leave() { try { this.off?.(); Promise.resolve(this.net.leave()).catch(() => {}); } catch { /* already gone */ } }
}

const LATE = .17;
/** Plays the captain's clock back, a little late, so that it runs evenly even when messages come in fits and starts. */
export class Clock {
  constructor() { this.s = []; this.t = null; }
  /** A message with the captain's time t came in at `now` (seconds). False when it is old news. */
  add(t, now) { const s = this.s, l = s[s.length - 1]; if (l && t <= l.t) { if (l.t - t < 3) return false; s.length = 0; this.t = null; } s.push({ t, at: now }); while (s.length > 45 || (s.length > 2 && now - s[0].at > 3)) s.shift(); return true; }
  /** Seconds since the last news. */
  quiet(now) { const l = this.s[this.s.length - 1]; return l ? now - l.at : 99; }
  tick(dt, now) {
    const s = this.s, l = s[s.length - 1]; if (!l) return this.t ?? 0; const a = s[0], rate = l.at - a.at > .6 ? Math.min(1.1, Math.max(0, (l.t - a.t) / (l.at - a.at))) : 1; let best = -1e9; for (const q of s) best = Math.max(best, q.t + (now - q.at) * rate);
    const want = Math.min(best, l.t + .5) - LATE; if (this.t == null || Math.abs(want - this.t) > 1.2) return this.t = want; const next = this.t + dt * rate; return this.t = Math.max(this.t, next + (want - next) * Math.min(1, dt * 2)); // never backwards
  }
}

const TAU = Math.PI * 2, near = a => { a = (a + Math.PI) % TAU; return (a < 0 ? a + TAU : a) - Math.PI; };
/** The way of one ship: samples [x, z, yaw, speed, ...the rest], and where she was at any moment in between. */
export class Track {
  constructor() { this.a = []; }
  add(t, v) { const a = this.a, l = a[a.length - 1]; if (l && t <= l.t) return; if (l && Math.hypot(v[0] - l.v[0], v[1] - l.v[1]) > 40) a.length = 0; a.push({ t, v }); if (a.length > 14) a.shift(); }
  at(t) {
    const a = this.a; if (!a.length) return null; let i = a.length - 1; while (i > 0 && a[i].t > t) i--; const p = a[i], q = a[i + 1]; if (!q || t <= p.t) { // newer than the last news: sail on for a moment
      const o = p.v.slice(), h = Math.min(.5, Math.max(0, t - p.t)), b = a[i - 1], w = b ? near(p.v[2] - b.v[2]) / Math.max(.02, p.t - b.t) : 0; o[2] = p.v[2] + Math.min(.4, Math.max(-.4, w)) * h; o[0] += Math.sin(o[2]) * o[3] * h; o[1] += Math.cos(o[2]) * o[3] * h; return o; }
    const T = q.t - p.t, u = (t - p.t) / T, u2 = u * u, u3 = u2 * u, A = 2 * u3 - 3 * u2 + 1, B = (u3 - 2 * u2 + u) * T, C = 1 - A, D = (u3 - u2) * T, o = p.v.map((v, k) => v + (q.v[k] - v) * u); o[2] = p.v[2] + near(q.v[2] - p.v[2]) * u;
    for (const [k, f] of [[0, Math.sin], [1, Math.cos]]) o[k] = p.v[k] * A + f(p.v[2]) * p.v[3] * B + q.v[k] * C + f(q.v[2]) * q.v[3] * D; return o;
  }
}
