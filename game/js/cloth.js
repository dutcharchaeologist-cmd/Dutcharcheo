// Cloth: sails and flags as a net of points. Wind pushes on every patch, threads keep their length, the corners are tied to the ship.
// Position based (Verlet): cheap enough to run for every ship nearby.
import * as THREE from '../vendor/three.module.min.js';

const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export class Cloth {
  /** geo = grid of (cols+1) x (rows+1) points. pin(i, j) = true for points that are tied. o: mass, slack = extra cloth, stiff = rounds per step */
  constructor(geo, cols, rows, pin, o = {}) {
    const n = (cols + 1) * (rows + 1); Object.assign(this, { geo, cols, rows, n, drag: o.drag ?? .985, push: o.push ?? 1, heavy: o.heavy ?? 1, rounds: o.rounds ?? 4, acc: 0 }); this.rest = Float32Array.from(geo.attributes.position.array); this.p = Float32Array.from(this.rest); this.q = Float32Array.from(this.rest); this.free = new Uint8Array(n); this.home = new Float32Array(this.rest);
    for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) this.free[j * (cols + 1) + i] = pin(i, j) ? 0 : 1;
    const L = [], w = cols + 1, add = (a, b, k, kind) => { const x = this.rest, d = Math.hypot(x[a * 3] - x[b * 3], x[a * 3 + 1] - x[b * 3 + 1], x[a * 3 + 2] - x[b * 3 + 2]); L.push(a, b, d * (1 + (o.slack || 0)), k, kind); };
    for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) { const a = j * w + i; if (i < cols) add(a, a + 1, 1, 0); if (j < rows) add(a, a + w, 1, 1); if (i < cols && j < rows) { add(a, a + w + 1, .45, 2); add(a + 1, a + w, .45, 2); } if (i < cols - 1) add(a, a + 2, .10, 0); if (j < rows - 1) add(a, a + 2 * w, .10, 1); }
    this.links = new Float32Array(L); this.nor = geo.attributes.normal || new THREE.BufferAttribute(new Float32Array(n * 3), 3); geo.setAttribute('normal', this.nor); geo.attributes.position.setUsage(THREE.DynamicDrawUsage); this.nor.setUsage(THREE.DynamicDrawUsage); this.f = new Float32Array(n * 3);
  }
  /** wind and down are directions in the space of the cloth, wind in m/s. len = how much of the height is let out (furling). */
  step(dt, wx, wy, wz, gx, gy, gz, len = 1) {
    this.acc = Math.min(.05, this.acc + dt); const H = 1 / 60; let did = false; while (this.acc >= H) { this.acc -= H; this.sub(H, wx, wy, wz, gx, gy, gz, len); did = true; } if (did) this.finish();
  }
  sub(h, wx, wy, wz, gx, gy, gz, len) {
    const { p, q, f, free, n, cols, rows, links: L, home } = this, w = cols + 1, h2 = h * h, G = 9.8 * this.heavy * .55; f.fill(0);
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const a = (j * w + i) * 3, b = a + 3, c = a + w * 3, d = c + 3; // pressure on one patch, along its normal
      const ux = p[d] - p[a], uy = p[d + 1] - p[a + 1], uz = p[d + 2] - p[a + 2], vx = p[b] - p[c], vy = p[b + 1] - p[c + 1], vz = p[b + 2] - p[c + 2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      const mx = (p[a] - q[a] + p[d] - q[d]) * .5 / h, my = (p[a + 1] - q[a + 1] + p[d + 1] - q[d + 1]) * .5 / h, mz = (p[a + 2] - q[a + 2] + p[d + 2] - q[d + 2]) * .5 / h, rx = wx - mx, ry = wy - my, rz = wz - mz, k = clamp((rx * nx + ry * ny + rz * nz) * 1.5 * this.push, -34, 34);
      const X = nx * k + rx * .10 * this.push, Y = ny * k + ry * .10 * this.push, Z = nz * k + rz * .10 * this.push; for (const e of [a, b, c, d]) { f[e] += X * .25; f[e + 1] += Y * .25; f[e + 2] += Z * .25; } }
    for (let i = 0; i < n; i++) { const a = i * 3; if (!free[i]) { p[a] = q[a] = home[a]; p[a + 1] = q[a + 1] = home[a + 1]; p[a + 2] = q[a + 2] = home[a + 2]; continue; } for (let k = 0; k < 3; k++) { const v = clamp((p[a + k] - q[a + k]) * this.drag, -.6, .6); q[a + k] = p[a + k]; p[a + k] += v + (f[a + k] + (k ? k > 1 ? gz : gy : gx) * G) * h2; } }
    for (let r = 0; r < this.rounds; r++) for (let i = 0; i < L.length; i += 5) { const a = L[i] * 3, b = L[i + 1] * 3, fa = free[L[i]], fb = free[L[i + 1]], s = fa + fb; if (!s) continue; const kind = L[i + 4], want = L[i + 2] * (kind === 1 ? len : kind === 2 ? .5 + .5 * len : 1), x = p[b] - p[a], y = p[b + 1] - p[a + 1], z = p[b + 2] - p[a + 2], d = Math.hypot(x, y, z) || 1e-6; if (kind === 2 && d < want) continue; const m = (d - want) / d * L[i + 3] / s; if (fa) { p[a] += x * m; p[a + 1] += y * m; p[a + 2] += z * m; } if (fb) { p[b] -= x * m; p[b + 1] -= y * m; p[b + 2] -= z * m; } }
  }
  finish() {
    const { p, cols, rows, nor } = this, w = cols + 1, N = nor.array; this.geo.attributes.position.array.set(p); for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) { const a = (j * w + Math.max(0, i - 1)) * 3, b = (j * w + Math.min(cols, i + 1)) * 3, c = (Math.max(0, j - 1) * w + i) * 3, d = (Math.min(rows, j + 1) * w + i) * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[d], vy = p[c + 1] - p[d + 1], vz = p[c + 2] - p[d + 2], o = (j * w + i) * 3, x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1; N[o] = x / l; N[o + 1] = y / l; N[o + 2] = z / l; }
    this.geo.attributes.position.needsUpdate = nor.needsUpdate = true;
  }
  sane() { for (let i = 0; i < this.p.length; i += 37) if (!(Math.abs(this.p[i]) < 200)) { this.p.set(this.rest); this.q.set(this.rest); return false; } return true; }
}
