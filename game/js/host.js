// What the place where the game is shown can do for it: full screen, inviting people, keeping a file.
// On claude.ai that goes through `window.claude.use(name)`, anywhere else through the browser itself. Everything here may be missing: then the button is missing too.
const asked = new Map(), D = document;
/** A service of claude.ai, or null. It can take a minute before the answer is no. A no is asked again the next time. */
export const use = n => { let p = asked.get(n); if (!p) asked.set(n, p = Promise.race([Promise.resolve().then(() => window.claude?.use?.(n)).catch(() => null), new Promise(r => setTimeout(r, 62000, null))]).then(r => { if (!r) asked.delete(n); return r || null; })); return p; };
/** Does claude.ai show this page? Then it may not save a file or open a share sheet by itself. */
export const framed = () => typeof window.claude?.use === 'function';
/** A button of ours that opens something of claude.ai: 'share' or 'comment'. The tag shows itself as soon as that is possible, and stays hidden where it is not. */
export const around = (kind, b) => { const e = document.createElement('claude-' + kind); e.hidden = true; e.append(b); return e; };
/** The whole screen for the game. Only from a click. */
export const full = {
  can: () => !!(D.fullscreenEnabled || D.webkitFullscreenEnabled), on: () => !!(D.fullscreenElement || D.webkitFullscreenElement),
  set(v) { const E = D.documentElement, f = v ? E.requestFullscreen || E.webkitRequestFullscreen : D.exitFullscreen || D.webkitExitFullscreen; try { return Promise.resolve(f?.call(v ? E : D)).catch(() => {}); } catch { return Promise.resolve(); } }
};
