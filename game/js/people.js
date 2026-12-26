// People: a skeleton that is bent by code (no recorded animation), the crew of a ship and the life in the harbour.
// Every pose is a set of joint angles; hands can be sent to a point (a spoke of the wheel, the pump, a rammer).
import * as THREE from '../vendor/three.module.min.js';
import { person, model, mat, has } from './models.js';
import { env } from './sea.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, wrap = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; };
const sin = Math.sin, cos = Math.cos, soft = (t, s) => sin(t * .7 + s * 9) * .5 + sin(t * 1.13 + s * 4) * .3 + sin(t * 2.3 + s * 7) * .2;
const JOINTS = ['hips', 'spine', 'chest', 'head', 'armL', 'armR', 'foreL', 'foreR', 'handL', 'handR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR'];
const E = new THREE.Euler(0, 0, 0, 'YXZ'), Q = new THREE.Quaternion(), M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), A = V(0, 0, 0), B = V(0, 0, 0), C = V(0, 0, 0), D = V(0, 0, 0), ONE = V(1, 1, 1), W1 = V(0, 0, 0), W2 = V(0, 0, 0), QH = new THREE.Quaternion(), MB = new THREE.Matrix4();

// ---------- poses: f(p, t, h) fills p with angles; +x bends forward for the trunk and backward for arms and legs ----------
const POSE = {
  idle(p, t, h) { const w = sin(t * .23 + h.s * 9) > 0 ? 1 : -1, k = h.shift = lerp(h.shift || 0, w, .02); p.hips = [0, 0, k * .035]; p.spine = [.02 + soft(t, h.s) * .012, 0, -k * .03]; p.chest = [.02 + sin(t * 1.5 + h.s) * .012, soft(t * .5, h.s) * .08, -k * .02]; p.head = [soft(t * .6, h.s + 2) * .06, soft(t * .42, h.s + 1) * .5, 0]; p.armL = [.02 + soft(t, h.s) * .02, 0, .02]; p.armR = [.03 - soft(t, h.s) * .02, 0, -.02]; p.foreL = [-.10, 0, 0]; p.foreR = [-.14, 0, 0]; p.thighL = [k > 0 ? 0 : -.09, 0, .02 + k * .03]; p.thighR = [k > 0 ? -.09 : 0, 0, -.02 + k * .03]; p.shinL = [k > 0 ? 0 : .16, 0, 0]; p.shinR = [k > 0 ? .16 : 0, 0, 0]; p.x = k * .022; },
  hips(p, t, h) { POSE.idle(p, t, h); h.ik(p, 'R', -.19, h.H * .60, .02, -1, 0, -.6); if (h.s > .5) h.ik(p, 'L', .19, h.H * .60, .02, 1, 0, -.6); },
  talk(p, t, h) { POSE.idle(p, t, h); const k = Math.max(0, sin(t * .55 + h.s * 5)); p.armR = [-.35 * k + soft(t * 2, h.s) * .16 * k, 0, h.kind === 'scholar' ? -.02 - .08 * k : -.10]; p.foreR = [-.25 - k * 1.05 + soft(t * 2.6, h.s + 1) * .28 * k, 0, .10]; p.handR = [0, -.5 * k, 0]; p.head[0] += sin(t * 1.9 + h.s) * .05 * k; p.head[1] *= .3; },
  greet(p, t, h) { POSE.idle(p, t, h); p.head = [.10 + sin(t * 3) * .07, 0, 0]; },
  walk(p, t, h) {
    const f = h.ph, q = h.pace, a = .40 + q * .10, s = sin(f), c = cos(f), carry = !!h.load; p.hips = [.03, -s * .10, c * .025]; p.spine = [.04 + q * .04, s * .05, 0]; p.chest = [.02, s * .13, -c * .02]; p.head = [-.05, -s * .09 + soft(t * .5, h.s) * .12, 0];
    p.thighL = [-s * a - .07, 0, .01]; p.thighR = [s * a - .07, 0, -.01]; p.shinL = [.10 + .86 * Math.max(0, c) ** 1.4 + .10 * Math.max(0, -s), 0, 0]; p.shinR = [.10 + .86 * Math.max(0, -c) ** 1.4 + .10 * Math.max(0, s), 0, 0]; p.footL = [-.05 - .28 * Math.max(0, s) + .38 * Math.max(0, -s) * Math.max(0, c + .5), 0, 0]; p.footR = [-.05 - .28 * Math.max(0, -s) + .38 * Math.max(0, s) * Math.max(0, .5 - c), 0, 0];
    p.armL = [s * .34, 0, .02]; p.armR = [-s * .34, 0, -.02]; p.foreL = [-.22 - .18 * Math.max(0, -s), 0, 0]; p.foreR = [-.22 - .18 * Math.max(0, s), 0, 0]; p.y = -.012 - .030 * s * s; p.x = c * .015; if (carry) { p.spine[2] = -.05; h.ik(p, 'R', ...(h.hug || [-.20, h.H * .97, .10]), -1, -.35, .7); }
  },
  helm(p, t, h) { POSE.idle(p, t, h); p.hips = [0, 0, 0]; p.thighL = [-.05, 0, .10]; p.thighR = [-.05, 0, -.10]; p.shinL = p.shinR = [.08, 0, 0]; p.x = 0; const w = h.wheel; if (!w) return; const r = w.r, spoke = Math.PI / 4, hand = (lo, hi) => { let a = w.rot; while (a < lo) a += spoke; while (a > hi) a -= spoke; return a; }, l = hand(.15, .15 + spoke), q = hand(Math.PI - .15 - spoke, Math.PI - .15); h.ik(p, 'L', cos(l) * r, w.y + sin(l) * r, w.z - .085, 1, -.8, -.2); h.ik(p, 'R', cos(q) * r, w.y + sin(q) * r, w.z - .085, -1, -.8, -.2); p.spine = [.05, 0, 0]; p.chest = [.05, 0, (h.slow = lerp(h.slow || 0, w.turn, .05)) * .10]; p.head = [.0, soft(t * .4, h.s) * .35, 0]; },
  haul(p, t, h) { const c = t * 3.1 + h.s * 6, s = sin(c), lean = .5 + .5 * s; p.hips = [0, 0, 0]; p.y = -.05 - lean * .06; p.spine = [-.05 - lean * .16, 0, 0]; p.chest = [-.03 - lean * .08, s * .10, 0]; p.head = [-.30, 0, 0]; p.thighL = [-.42, 0, .06]; p.thighR = [.16 - lean * .10, 0, -.10]; p.shinL = [.40 + lean * .12, 0, 0]; p.shinR = [.28, 0, 0]; const up = (q) => h.H * (.80 + .34 * q); h.ik(p, 'L', .05, up(.5 + .5 * s), .34, 1, -.6, -.3); h.ik(p, 'R', -.05, up(.5 - .5 * s), .32, -1, -.6, -.3); h.rope = 1; },
  pump(p, t, h) { const T = h.tip, s = T ? clamp((h.H * .62 - T.y) / (h.H * .13), -1, 1) : sin(t * 7), k = .5 + .5 * s; p.y = -.06 - k * .10; p.spine = [.20 + k * .22, 0, 0]; p.chest = [.10 + k * .10, 0, 0]; p.head = [-.18, 0, 0]; p.thighL = [-.35 - k * .1, 0, .10]; p.thighR = [.05, 0, -.10]; p.shinL = [.42 + k * .12, 0, 0]; p.shinR = [.34 + k * .16, 0, 0]; h.ik(p, 'L', .07, T ? T.y : h.H * (.62 - s * .13), T ? T.z : .42, 1, -.3, -.4); h.ik(p, 'R', -.07, T ? T.y : h.H * (.62 - s * .13), T ? T.z : .42, -1, -.3, -.4); },
  ram(p, t, h) { const s = sin(t * 3.4 + h.s * 3), z = .16 + (.5 + .5 * s) * .30; p.hips = [0, -.45, 0]; p.y = -.08; p.spine = [.16 + s * .07, .10, 0]; p.chest = [.10, .10 + s * .10, 0]; p.head = [.10, .3, 0]; p.thighL = [-.50, 0, .06]; p.thighR = [.30, 0, -.08]; p.shinL = [.48, 0, 0]; p.shinR = [.30, 0, 0]; h.ik(p, 'L', .10, h.H * .56, z + .26, 1, -.7, 0); h.ik(p, 'R', -.12, h.H * .60, z - .06, -1, -.4, -.4); h.tool('rammer', p.L, p.R, 1.5, .55); },
  scrub(p, t, h) { const s = sin(t * 2.6 + h.s * 4); p.y = -.04; p.spine = [.30 + s * .04, s * .08, 0]; p.chest = [.14, s * .10, 0]; p.head = [.12, 0, 0]; p.thighL = [-.28, 0, .06]; p.thighR = [.10, 0, -.06]; p.shinL = [.26, 0, 0]; p.shinR = [.20, 0, 0]; h.ik(p, 'L', .10 + s * .10, h.H * .52, .44, 1, -.6, -.2); h.ik(p, 'R', -.02 + s * .05, h.H * .68, .30, -1, -.4, -.3); h.tool('broom', p.L, p.R, 1.5, .75); },
  hammer(p, t, h) { const c = (t * 1.5 + h.s * 5) % 1, up = c < .62 ? sin(c / .62 * Math.PI / 2) : 1 - Math.min(1, (c - .62) / .10); p.y = -.03; p.spine = [.18 - up * .08, 0, 0]; p.chest = [.12, -.12 + up * .16, 0]; p.head = [.26, 0, 0]; p.thighL = [-.24, 0, .06]; p.shinL = [.26, 0, 0]; p.thighR = [.08, 0, -.06]; p.shinR = [.12, 0, 0]; h.ik(p, 'R', -.14, h.H * (.56 + up * .26), .34 - up * .10, -1, -.2, -.6); h.ik(p, 'L', .12, h.H * .56, .36, 1, -.6, -.2); h.tool('hammer', p.R, null); },
  kneel(p, t, h) { POSE.hammer(p, t, h); p.y = -.40; p.thighL = [-1.45, 0, .10]; p.shinL = [1.62, 0, 0]; p.thighR = [.12, 0, -.06]; p.shinR = [1.55, 0, 0]; p.footR = [.6, 0, 0]; p.spine[0] = .10; const y = h.H * -.10; p.R.y += y - .12; p.L.y += y - .12; },
  lean(p, t, h) { p.y = -.02; p.spine = [.34, 0, 0]; p.chest = [.16, soft(t * .3, h.s) * .10, 0]; p.head = [-.38 + soft(t * .4, h.s) * .06, soft(t * .33, h.s + 1) * .6, 0]; p.thighL = [-.10, 0, .05]; p.thighR = [.12, 0, -.05]; p.shinL = [.10, 0, 0]; p.shinR = [.10, 0, 0]; h.ik(p, 'L', .24, h.H * .575, .36, 1, -.5, -.2); h.ik(p, 'R', -.24, h.H * .575, .36, -1, -.5, -.2); },
  look(p, t, h) { POSE.idle(p, t, h); p.head = [-.05, soft(t * .3, h.s) * .5, 0]; p.chest[1] = p.head[1] * .4; h.ik(p, 'R', -.075, h.H * .905, .165, -1, -.5, .2); },
  point(p, t, h) { POSE.idle(p, t, h); p.armR = [-1.42 + soft(t * .7, h.s) * .04, 0, -.10]; p.foreR = [-.10, 0, 0]; p.head = [-.05, 0, 0]; p.chest[1] = .14; },
  sit(p, t, h) { p.y = -h.H * .245; p.hips = [-.05, 0, 0]; p.spine = [.16 + soft(t * .5, h.s) * .02, 0, 0]; p.chest = [.12, soft(t * .4, h.s) * .06, 0]; p.head = [-.08, soft(t * .36, h.s) * .5, 0]; p.thighL = [-1.38, 0, .16]; p.thighR = [-1.42, 0, -.14]; p.shinL = [1.36, 0, 0]; p.shinR = [1.30, 0, 0]; h.ik(p, 'L', .15, h.H * .40, .36, 1, -.3, -.4); const k = Math.max(0, sin(t * .31 + h.s)) ** 6; h.ik(p, 'R', lerp(-.15, -.05, k), h.H * lerp(.40, .66, k), lerp(.36, .22, k), -1, -.5, -.2); },
  ears(p, t, h) { p.y = -.13; p.spine = [.22, 0, 0]; p.chest = [.16, 0, 0]; p.head = [.18, 0, 0]; p.thighL = [-.42, 0, .08]; p.thighR = [-.20, 0, -.08]; p.shinL = [.62, 0, 0]; p.shinR = [.52, 0, 0]; h.ik(p, 'L', .115, h.H * .82, .15, 1, .1, .2); h.ik(p, 'R', -.115, h.H * .82, .15, -1, .1, .2); },
  brace(p, t, h) { POSE.idle(p, t, h); p.y = -.06; p.x = 0; p.hips = [0, 0, 0]; p.spine = [.14 + soft(t * 2, h.s) * .05, 0, soft(t * 1.6, h.s + 1) * .06]; p.thighL = [-.18, 0, .20]; p.thighR = [-.10, 0, -.20]; p.shinL = [.34, 0, 0]; p.shinR = [.30, 0, 0]; p.head = [.10, soft(t, h.s) * .3, 0]; p.armL = [-.45, 0, .5]; p.armR = [-.30, 0, -.5]; p.foreL = p.foreR = [-.7, 0, 0]; },
  // sword fighting: right foot in front, h.fs = what he is doing, h.fu = how far (0..1), h.mv = speed
  fight(p, t, h) {
    const st = h.fs, u = h.fu, e = u * u * (3 - 2 * u), a = Math.min(1, Math.abs(h.mv || 0) / 1.5), s = sin(h.ph), c = cos(h.ph), b = sin(t * 2.3 + h.s * 6), H = h.H, at = (x, y, z) => [x, y * H, z], mix = (P, R, k) => P.map((v, i) => v + (R[i] - v) * k);
    const G = at(-.15, .70 + b * .008, .42), U = at(-.34, 1.04, .0), X = at(.22, .50, .42), Y = at(.0, .83, .36), Z = at(-.38, .58, .16); let hand = G, tw = 0, lean = .10;
    if (st === 'wind') { hand = mix(G, U, Math.min(1, e * 1.4)); tw = -.55 * e; lean = .02; } else if (st === 'cut') { const k = Math.min(1, u * 1.35); hand = mix(U, X, k); hand[2] += Math.sin(k * Math.PI) * .16; tw = -.55 + 1.15 * k; lean = .26; } else if (st === 'rest') { hand = mix(X, G, e); tw = .60 * (1 - e); lean = .26 - .16 * e; } else if (st === 'parry') { hand = Y; tw = .15; lean = -.04; } else if (st === 'stagger') { hand = Z; tw = -.25; lean = -.30 + .22 * e; }
    p.y = -.075 - .02 * a - (st === 'cut' ? .05 : 0); p.hips = [0, .38 + tw * .2, 0]; p.spine = [lean, tw * .4 - .10, 0]; p.chest = [.05, tw * .5 - .08, 0]; p.head = [-.05 - lean * .4, -.20 - tw * .7, 0]; const front = st === 'cut' ? -.62 : -.42;
    p.thighR = [front + s * .30 * a, 0, -.10]; p.shinR = [.46 + .45 * Math.max(0, -c) * a, 0, 0]; p.thighL = [.24 - s * .30 * a, 0, .12]; p.shinL = [.34 + .45 * Math.max(0, c) * a, 0, 0]; p.armL = [.30, 0, .55 + b * .04]; p.foreL = [-.85, 0, 0]; p.handR = [st === 'wind' ? .1 : .50, 0, 0]; h.ik(p, 'R', hand[0], hand[1], hand[2], -1, -.8, -.4);
  },
  watch(p, t, h) { POSE.idle(p, t, h); p.head = [-.02, soft(t * .5, h.s) * .3, 0]; h.ik(p, 'R', -.24, h.H * .60, .20, -1, -.4, -.5); h.ik(p, 'L', .20, h.H * .60, .02, 1, 0, -.6); },
  // Struck down: the knees give way, he falls backwards and lies still. h.die = seconds since, h.fall = which way his head and arms end up.
  dead(p, t, h) { const d = h.die || 0, e = (a, b) => { const x = clamp((d - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, a = e(0, .32), b = e(.18, .78), s = h.fall || 1, up = h.rest.hips.y; p.y = -.30 * a * (1 - b) - (up - .13) * b; p.hips = [-1.50 * b, s * .10 * b, s * .16 * b]; p.spine = [.22 * a * (1 - b) - .04 * b, 0, s * .08 * b]; p.chest = [.18 * a * (1 - b), s * .10 * b, 0]; p.head = [.35 * a * (1 - b) - .05 * b, s * .75 * b, s * .12 * b]; p.thighL = [-.75 * a * (1 - b) - .05 * b, 0, .16 * b]; p.thighR = [-.55 * a * (1 - b) - .55 * b, 0, -.24 * b]; p.shinL = [1.25 * a * (1 - b) + .08 * b, 0, 0]; p.shinR = [1.15 * a * (1 - b) + .95 * b, 0, 0]; p.footL = [.45 * b, 0, .2 * b]; p.footR = [.3 * b, 0, -.3 * b]; p.armL = [-.35 * a * (1 - b) + .05 * b, 0, (s > 0 ? 1.35 : .55) * b + .2 * a]; p.armR = [-.5 * a * (1 - b) + .08 * b, 0, -(s > 0 ? .5 : 1.4) * b - .2 * a]; p.foreL = [-.5 * a - .15 * b, 0, 0]; p.foreR = [-.6 * a + .1 * b, 0, 0]; },
  jump(p, t, h) { p.spine = [.10, 0, 0]; p.chest = [.06, 0, 0]; p.head = [-.08, 0, 0]; p.thighL = [-.95, 0, .06]; p.thighR = [-.30, 0, -.06]; p.shinL = [1.15, 0, 0]; p.shinR = [.85, 0, 0]; p.footL = [.35, 0, 0]; p.footR = [.45, 0, 0]; p.armL = [-.5, 0, .55]; p.armR = [-.35, 0, -.55]; p.foreL = p.foreR = [-.6, 0, 0]; },
  wave(p, t, h) { POSE.idle(p, t, h); p.armR = [-2.5, 0, -.35 + sin(t * 7) * .10]; p.foreR = [-.35, 0, sin(t * 7) * .42]; p.head[0] = -.06; },
  panic(p, t, h) { const s = sin(t * 9 + h.s * 5); POSE.walk(p, t, h); p.L = p.R = null; p.armL = [-2.5 + s * .3, 0, .5]; p.armR = [-2.5 - s * .3, 0, -.5]; p.foreL = [-.5 + s * .4, 0, 0]; p.foreR = [-.5 - s * .4, 0, 0]; p.head = [-.2, s * .3, 0]; }
};
let TOOLS;
function tool(n) {
  if (!TOOLS) { const cyl = (r, l, m, y = 0, r2 = r) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r2, r, l, 8).translate(0, y, 0), m); white(o); return o; }, wood = mat('spar'), dark = mat('iron'), g = (...a) => { const q = new THREE.Group(); q.add(...a); q.traverse(o => { if (o.isMesh) o.castShadow = true; o.layers.set(1); }); return q; };
    TOOLS = { rammer: g(cyl(.017, 2, wood), cyl(.052, .20, wood, .95)), broom: g(cyl(.014, 1.6, wood), cyl(.07, .20, mat('rope'), .78, .03)), hammer: g(cyl(.014, .36, wood, .08), (() => { const b = new THREE.Mesh(new THREE.BoxGeometry(.05, .05, .14).translate(0, .25, 0), dark); white(b); return b; })()) }; }
  return TOOLS[n].clone();
}
const white = o => o.geometry.setAttribute('color', new THREE.BufferAttribute(new Float32Array(o.geometry.attributes.position.count * 3).fill(1), 3));

// The hollow of a closed hand, measured on the model: where it is seen from the wrist (c) and which way a stick in it points (u).
const FIST = {}; for (const [S, k] of [['R', 1], ['L', -1]]) { const c = V(.0203 * k, -.0968, .0265), u = V(.097 * k, .047, .994).normalize(), w = c.clone().addScaledVector(u, -c.dot(u)).normalize(); const m = new THREE.Matrix4().makeBasis(w, u, w.clone().cross(u)); FIST[S] = { c, m: m.clone().setPosition(c), qi: new THREE.Quaternion().setFromRotationMatrix(m).invert() }; }
/** Puts a stick-like thing (its length along y, held at height y) in a hand, so the fingers close around it. */
export function inHand(h, thing, S = 'R', y = 0) { FIST[S].m.decompose(thing.position, thing.quaternion, thing.scale); thing.position.addScaledVector(V(0, 1, 0).applyQuaternion(thing.quaternion), -y * (thing.userData.k || 1)); thing.scale.setScalar(thing.userData.k || 1); h.b['hand' + S].add(thing); return thing; }
const BARE = new Map();
export class Human {
  constructor(name, o = {}) {
    this.g = new THREE.Group(); this.kind = name; this.s = o.seed ?? Math.random(); this.look = o.look ?? Math.floor(this.s * 97); this.body = person(name, o.coat, this.look); this.g.add(this.body); // look = which face, see LOOKS in models.js
    this.b = {}; this.rest = {}; this.body.traverse(q => { if (q.isBone) { this.b[q.name] = q; this.rest[q.name] = q.position.clone(); } q.layers.set(1); if (q.isSkinnedMesh) q.frustumCulled = false; });
    this.g.scale.setScalar(o.scale || 1); this.H = (this.rest.head.y + this.rest.chest.y + this.rest.spine.y + this.rest.hips.y) * 1.13; this.ph = this.s * 6; this.pace = 0; this.act = o.act || 'idle'; this.t = this.s * 50; this.lookK = 0; this.tools = {}; this.skip = 0; this.jolt = 0;
    this.up = { L: this.rest.foreL.clone(), R: this.rest.foreR.clone() }; this.lo = { L: this.rest.handL.clone(), R: this.rest.handR.clone() };
  }
  /** Inverse kinematics for the legs: each foot is put on the floor below it (slopes, steps, a rolling deck), the knee follows. floor(x, z) = height there, seen from this person. */
  feet(on, dt) {
    const b = this.b, r = this.rest, dy = this.dy ||= { L: 0, R: 0 }, F = {}; M.compose(b.hips.position, b.hips.quaternion, ONE);
    for (const S of ['L', 'R']) { const T = b['thigh' + S], K = b['shin' + S], f = A.copy(r['foot' + S]).applyQuaternion(K.quaternion).add(r['shin' + S]).applyQuaternion(T.quaternion).add(r['thigh' + S]).applyMatrix4(M); F[S] = f.clone(); const want = on ? clamp(this.floor(f.x, f.z), -.38, .42) : 0; dy[S] += (want - dy[S]) * Math.min(1, dt * 12); }
    const drop = Math.min(0, dy.L, dy.R); this.sink = (this.sink || 0) + (drop - (this.sink || 0)) * Math.min(1, dt * 10); if (Math.abs(dy.L) + Math.abs(dy.R) < .012) return; M.compose(C.copy(b.hips.position).setY(b.hips.position.y + this.sink), b.hips.quaternion, ONE); M2.copy(M).invert();
    for (const S of ['L', 'R']) { A.copy(F[S]).setY(F[S].y + dy[S]).applyMatrix4(M2).sub(r['thigh' + S]); const u = r['shin' + S], w = r['foot' + S], a = u.length(), c = w.length(); let d = A.length(); const m = (a + c) * .998; if (d > m) { A.multiplyScalar(m / d); d = m; } const ca = clamp((a * a + d * d - c * c) / (2 * a * d), -1, 1); B.set(0, .1, 1).transformDirection(M2); C.copy(A).divideScalar(d); B.addScaledVector(C, -B.dot(C)).normalize(); D.copy(C).multiplyScalar(a * ca).addScaledVector(B, a * Math.sqrt(1 - ca * ca)); b['thigh' + S].quaternion.setFromUnitVectors(C.copy(u).normalize(), B.copy(D).normalize()); B.copy(A).sub(C.copy(u).applyQuaternion(b['thigh' + S].quaternion)).applyQuaternion(Q.copy(b['thigh' + S].quaternion).invert()).normalize(); b['shin' + S].quaternion.setFromUnitVectors(C.copy(w).normalize(), B); }
    b.hips.position.y += this.sink; this.sunk = this.sink;
  }
  /** Somebody who falls does not sink into the floor: the lowest foot stays on it. */
  lift() { const b = this.b, r = this.rest; let y = 9; M.compose(b.hips.position, b.hips.quaternion, ONE); for (const S of ['L', 'R']) y = Math.min(y, A.copy(r['foot' + S]).applyQuaternion(b['shin' + S].quaternion).add(r['shin' + S]).applyQuaternion(b['thigh' + S].quaternion).add(r['thigh' + S]).applyMatrix4(M).y); if (y < .06) { this.sunk = .06 - y; b.hips.position.y += this.sunk; } }
  ik(p, S, x, y, z, ex, ey, ez) { const v = this['t' + S] ||= V(0, 0, 0); v.set(x, y, z); p[S] = v; const e = this['e' + S] ||= V(0, 0, 0); e.set(ex, ey, ez).normalize(); }
  /** Hold a stick at point v with its length along a (both seen from this person). The wrist and the turn of the hand follow from that. */
  hold(p, S, v, a, ex, ey, ez) { this.ik(p, S, v.x, v.y, v.z, ex, ey, ez); (p.hold ||= {})[S] = a; }
  tool(n, a, b, len, at) { this.using = [n, a, b, len, at]; }
  /** Another hat goes on, so your own has to go: the part of the clothes that hangs on the head only. Made once for every model. */
  bare(on = true) {
    this.body.traverse(m => {
      if (!m.isSkinnedMesh || m.userData.part !== 'folk') return; const full = m.userData.full ||= m.geometry; if (!on) { m.geometry = full; return; } let G = BARE.get(full);
      if (!G) { G = full.clone(); const I = G.index, SI = G.attributes.skinIndex, SW = G.attributes.skinWeight, hd = m.skeleton.bones.findIndex(b => b.name === 'head'), up = v => { let w = 0; for (let k = 0; k < 4; k++) if (SI.getComponent(v, k) === hd) w += SW.getComponent(v, k); return w > .6; }, L = []; for (let t = 0; t < I.count; t += 3) { const [a, b, c] = [I.getX(t), I.getX(t + 1), I.getX(t + 2)]; if (!(up(a) && up(b) && up(c))) L.push(a, b, c); } G.setIndex(L); BARE.set(full, G); } m.geometry = G;
    });
  }
  /** Straight walk of dt seconds towards a point in the parent's space; true on arrival. */
  go(x, z, dt, speed = 1.2, y = null) {
    const g = this.g.position, dx = x - g.x, dz = z - g.z, d = Math.hypot(dx, dz); if (d < .06) { this.pace = 0; return true; } const st = Math.min(d, speed * dt), want = Math.atan2(dx, dz), turn = wrap(want - this.g.rotation.y); this.g.rotation.y += clamp(turn, -dt * 5, dt * 5); const k = Math.abs(turn) > 1.2 ? .15 : 1;
    g.x += dx / d * st * k; g.z += dz / d * st * k; if (y != null) g.y = y; this.pace = clamp(speed - 1, 0, 1.4); this.ph += st * k * (speed > 2 ? 3.6 : 4.5) / (this.H * .58); return false;
  }
  face(yaw, dt, r = 4) { this.g.rotation.y += clamp(wrap(yaw - this.g.rotation.y), -dt * r, dt * r); }
  update(dt, act = this.act, look = null, over = null) { // look = point to watch, in the parent's space
    this.t += dt; const t = this.t, p = { x: 0, y: 0 }; this.using = null; this.rope = 0; (POSE[act] || POSE.idle)(p, t, this); over?.(p, this); this.act = act; const k = Math.min(1, dt * (act === 'walk' || act === 'panic' ? 13 : act === 'ears' ? 16 : 8));
    if (this.jolt > 0) { this.jolt = Math.max(0, this.jolt - dt * 1.6); const j = this.jolt; p.spine = [(p.spine?.[0] || 0) + sin(t * 13) * .30 * j, 0, (p.spine?.[2] || 0) + cos(t * 11 + this.s * 6) * .30 * j]; p.y -= .12 * j; }
    let ly = 0, lp = 0; if (look) { A.copy(look).sub(this.g.position); const yaw = wrap(Math.atan2(A.x, A.z) - this.g.rotation.y); if (Math.abs(yaw) < 1.9) { ly = clamp(yaw, -1.15, 1.15); lp = clamp(-Math.atan2(A.y - this.H * .93, Math.hypot(A.x, A.z)), -.5, .5); this.lookK = Math.min(1, this.lookK + dt * 1.8); } else this.lookK = Math.max(0, this.lookK - dt * 2); } else this.lookK = Math.max(0, this.lookK - dt * 2);
    this.ly = lerp(this.ly || 0, ly, Math.min(1, dt * 5)); this.lp = lerp(this.lp || 0, lp, Math.min(1, dt * 5)); const L = this.lookK, bones = this.b;
    if (L > 0) { const h = p.head || [0, 0, 0], c = p.chest || [0, 0, 0]; p.head = [lerp(h[0], this.lp, L), lerp(h[1], this.ly * .72, L), h[2]]; p.chest = [c[0], lerp(c[1], this.ly * .28, L), c[2]]; }
    for (const n of JOINTS) { if (n[0] !== 't' && p[n.slice(-1)] && (n.startsWith('arm') || n.startsWith('fore') || (p.hold?.[n.slice(-1)] && n.startsWith('hand')))) continue; const a = p[n]; Q.setFromEuler(a ? E.set(a[0], a[1], a[2], 'YXZ') : E.set(0, 0, 0, 'YXZ')); bones[n].quaternion.slerp(Q, k); }
    if (this.sunk) { bones.hips.position.y -= this.sunk; this.sunk = 0; } const r = this.rest.hips; bones.hips.position.x += (r.x + p.x - bones.hips.position.x) * k; bones.hips.position.y += (r.y + p.y - bones.hips.position.y) * k;
    // hands to a point: chest frame first, then a bend in the elbow
    if (p.L || p.R) { M.compose(bones.hips.position, bones.hips.quaternion, ONE); for (const n of ['spine', 'chest']) M.multiply(M2.compose(bones[n].position, bones[n].quaternion, ONE)); M2.copy(M).invert();
      for (const S of ['L', 'R']) { const T = p[S]; if (!T) continue; const ax = p.hold?.[S], arm = bones['arm' + S], fore = bones['fore' + S], u = this.up[S], w = this.lo[S], a = u.length(), b = w.length(), f = this['f' + S] ||= V(0, -.5, .8);
        for (let n = ax ? 3 : 1; n--;) { A.copy(T); if (ax) { W1.copy(f).addScaledVector(ax, -f.dot(ax)); if (W1.lengthSq() < 1e-4) W1.set(0, -1, 0).addScaledVector(ax, ax.y); W1.normalize(); QH.setFromRotationMatrix(MB.makeBasis(W1, ax, W2.crossVectors(W1, ax))).multiply(FIST[S].qi); A.sub(W2.copy(FIST[S].c).applyQuaternion(QH)); }
          A.applyMatrix4(M2).sub(this.rest['arm' + S]); let d = A.length(); const m = (a + b) * .995; if (d > m) { A.multiplyScalar(m / d); d = m; } if (d < Math.abs(a - b) + .03) { d = Math.abs(a - b) + .03; A.setLength(d); }
          const ca = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1); B.copy(this['e' + S]).transformDirection(M2); C.copy(A).divideScalar(d); B.addScaledVector(C, -B.dot(C)).normalize(); D.copy(C).multiplyScalar(a * ca).addScaledVector(B, a * Math.sqrt(1 - ca * ca)); if (ax) f.copy(A).sub(D).transformDirection(M); else break; }
        B.copy(D).normalize(); Q.setFromUnitVectors(C.copy(u).normalize(), B); arm.quaternion.slerp(Q, this.exact ? 1 : Math.min(1, k * 1.6)); B.copy(A).sub(C.copy(u).applyQuaternion(arm.quaternion)).applyQuaternion(Q.copy(arm.quaternion).invert()).normalize(); Q.setFromUnitVectors(C.copy(w).normalize(), B); fore.quaternion.slerp(Q, this.exact ? 1 : Math.min(1, k * 1.6));
        if (ax) { Q.setFromRotationMatrix(MB.extractRotation(M)).multiply(arm.quaternion).multiply(fore.quaternion).invert(); bones['hand' + S].quaternion.copy(Q.multiply(QH)); } } }
    if (act === 'dead') this.lift(); else if (this.floor) this.feet(act === 'jump' || act === 'panic' ? 0 : 1, dt);
    const U = this.using; for (const n in this.tools) this.tools[n].visible = U?.[0] === n; if (U) { const [n, a, b, len, at] = U; let o = this.tools[n]; if (!o) { o = this.tools[n] = tool(n); this.g.add(o); }
      if (b) { A.copy(a).sub(b).normalize(); o.quaternion.setFromUnitVectors(B.set(0, 1, 0), A); o.position.copy(a).addScaledVector(A, len * at * .5 - .1); o.position.y -= .06; } else { this.body.updateWorldMatrix(true, true); const h = bones.handR; M.copy(this.g.matrixWorld).invert().multiply(h.matrixWorld); o.position.setFromMatrixPosition(M).y -= .06; o.quaternion.setFromEuler(E.set(.9 - (a.y - this.H * .56) * 3.2, 0, 0)); } }
  }
}

// ---------- crew ----------
const COATS = ['#2f5a86', '#87301f', '#4a6a4a', '#a8763a', '#5c4a66', '#7b7263', '#33505a'], FOE = ['#3b3330', '#5a2f28', '#2c3a3a', '#544430', '#3a2a20'];
export const deckFloor = (h, m0) => (x, z) => { const m = h.deck || m0, g = h.g, p = g.position, c = cos(g.rotation.y), n = sin(g.rotation.y), k = g.scale.y; return (m.H.walk(p.x + (x * c + z * n) * k, p.z + (z * c - x * n) * k) - p.y) / k - x * sin(g.rotation.z) + z * sin(g.rotation.x); };
export const landFloor = (h, ground) => (x, z) => { const g = h.g, p = g.position, c = cos(g.rotation.y), n = sin(g.rotation.y); return ground(p.x + x * c + z * n, p.z + z * c - x * n) - p.y; };
const ROPE = new THREE.CylinderGeometry(.013, .013, 1, 6).translate(0, .5, 0); let ropeM = null;
export class Crew {
  constructor(m, foe, many, cap = foe ? '#5a1f1c' : null) {
    this.m = m; this.foe = foe; this.men = []; const n = { jacht: 2, snauw: many ? 4 : 2, spiegel: many ? 7 : 4 }[m.type]; if (!has('sailor1')) { this.late = [m, foe, many, cap]; return; }
    for (let i = 0; i < n; i++) { const h = new Human(i % 2 ? 'sailor2' : 'sailor1', { coat: (foe ? FOE : COATS)[i % (foe ? 5 : 7)], seed: (i * .618 + .13) % 1, scale: .97 + (i * 7 % 5) * .015 }); h.i = i; const [x, z] = this.spot(i, n); h.g.position.set(x, this.y(x, z), z); h.wait = 2 + i * 2.3; h.job = null; m.body.add(h.g); h.floor = deckFloor(h, m); this.men.push(h); }
    if (cap) { const h = this.cap = new Human('captain', { coat: cap, look: foe ? 1 : 0 }); h.g.position.set(0, m.helm.y, m.helm.z - .1); m.body.add(h.g); }
  }
  y(x, z) { return this.m.H.walk(x, z); }
  /** Your men sail her home: one of them takes the wheel. */
  taken() { this.tamed = true; const h = this.guard = new Human('sailor1', { coat: '#2f5a86' }); h.g.position.set(0, this.m.helm.y, this.m.helm.z - .1); this.m.body.add(h.g); if (this.cap && !this.cap.die) this.cap.g.visible = false; }
  spot(i, n) { const { H, d } = this.m, z = lerp(H.main.z0 + 1.6, Math.min(H.main.z1, d.L / 2) - (this.m.type === 'jacht' ? 5.4 : 6), n > 1 ? i / (n - 1) : .6); return [(i % 2 ? -1 : 1) * H.half(z, H.mainY) * .46, z]; }
  /** From a place on deck to what they are staring at. */
  aim(v, x, z) { const [lx, lz] = v.toLocal(this.gaze.x, this.gaze.z); return [lx - x, lz - z]; }
  /** What should this sailor do now? [pose, x, z, facing] */
  pick(h, v, hot) {
    const m = this.m, H = m.H, holes = m.holes.filter(q => q.open), i = h.i;
    if (!this.foe && holes[i]) { const q = holes[i]; return ['kneel', q.x - q.side * .15, q.z, q.side * Math.PI / 2, 'fix' + m.holes.indexOf(q)]; }
    if (!this.foe && v.water > .04 && i === this.men.length - 1) return ['pump', m.pump.x - .1, m.pump.z + .22, Math.PI, 'pump'];
    if (this.gaze) { const [lx] = v.toLocal(this.gaze.x, this.gaze.z), s = Math.abs(lx) < 3 ? (h.gz ||= 1) : lx > 0 ? 1 : -1, z = lerp(H.main.z0 + 1.6, Math.min(H.main.z1, m.d.L / 2) - 5.4, this.men.length > 1 ? i / (this.men.length - 1) : .6); h.gz = s; let zz = z; for (const c of m.cannons) if (Math.abs(c.z - zz) < .9) zz = c.z + 1.25; return [i % 3 ? 'look' : 'point', s * (H.half(zz, H.mainY + .4) - .72), zz, Math.atan2(...this.aim(v, s * H.half(zz, H.mainY) * .6, zz)), 'gaze' + s]; } // something out there: everybody to the rail
    const guns = m.cannons.filter(c => c.load > 0 || hot === c.side), g = guns.length ? guns[i % guns.length] : null; if (g && i < guns.length * 2) { const gx = g.x - g.side * .95, flat = q => Math.abs(this.y(gx, g.z + q * .62) - this.y(gx, g.z)) < .2; let s = i >= guns.length ? 1 : -1; if (!flat(s) && flat(-s)) s = -s; return [g.load > .5 || (this.foe && hot && sin(h.t * .5) > 0) ? 'ram' : 'brace', g.x - g.side * .95, g.z + s * .62, g.side * Math.PI / 2 + s * .25, 'gun' + m.cannons.indexOf(g) + s]; }
    if (Math.abs(v.sail - v.sailNow) > .06) { const [x, z] = this.spot(i, this.men.length); const T = m.top, q = Math.abs(z - T.z) < 1.1 ? T.z + (z < T.z ? -1.3 : 1.3) : z; return ['haul', x * .55, q, Math.atan2(-x * .55, T.z - q), 'haul']; }
    if (env.storm > .5 && !v.anchor) { const [x, z] = this.spot(i, this.men.length); return ['brace', x, z, 0, 'storm']; } // they hold on tight
    if (h.job && h.wait > 0) return null; h.wait = 9 + Math.random() * 16; const [x, z] = this.spot((i + (Math.random() * 3 | 0)) % (this.men.length + 1), this.men.length + 1), a = ['lean', 'scrub', 'look', 'hips', 'talk', 'idle', 'scrub', 'lean'][Math.random() * 8 | 0], s = x > 0 ? 1 : -1; if (a === 'lean' || a === 'look') { let zz = z; for (const c of m.cannons) if (Math.abs(c.z - zz) < .9) zz = c.z + 1.25; return [a, s * (H.half(zz, H.mainY + .4) - .52), zz, s * Math.PI / 2, 'idle' + Math.random()]; } return [a, x, z, a === 'scrub' ? Math.random() * 6 : Math.random() * 1.5 - .7, 'idle' + Math.random()];
  }
  /** The rope a sailor hauls on: down from the mast, through both his hands, to the deck at his feet. */
  line(h) {
    if (!h.rope) { if (h.line) h.line.visible = false; return; } const m = this.m.body; if (!h.line) { ropeM ||= new THREE.MeshStandardMaterial({ color: '#b49a6c', roughness: .95 }); h.line = new THREE.Group(); for (let i = 0; i < 3; i++) { const q = new THREE.Mesh(ROPE, ropeM); q.layers.set(1); q.castShadow = true; h.line.add(q); } m.add(h.line); }
    h.line.visible = h.g.visible; const T = this.m.top, hands = ['L', 'R'].map(S => { const b = h.b['hand' + S]; b.updateWorldMatrix(true, false); return m.worldToLocal(FIST[S].c.clone().applyMatrix4(b.matrixWorld)); }).sort((a, b) => b.y - a.y), P = [V(T.x, T.y * .72, T.z), ...hands, V(.08, .02, .40).applyQuaternion(h.g.quaternion).add(h.g.position)];
    h.line.children.forEach((q, i) => { D.copy(P[i]).sub(P[i + 1]); const n = Math.max(.01, D.length()); q.position.copy(P[i + 1]); q.quaternion.setFromUnitVectors(B.set(0, 1, 0), D.divideScalar(n)); q.scale.set(1, n, 1); });
  }
  /** you = {x, z} of the player on this deck: sailors step aside */
  update(dt, v, focus, cam, you = null) {
    if (this.late && has('sailor1')) { Object.assign(this, new Crew(...this.late)); this.late = null; } if (!this.men.length) return;
    const far = Math.hypot(v.x - cam.x, v.z - cam.z), vis = far < 260; for (const h of this.men) { h.g.visible = vis && !h.out; if (h.line && (!vis || h.away)) h.line.visible = false; } if (this.cap) this.cap.g.visible = vis; if (!vis || this.busy) return; // busy = boarding.js moves them
    if (this.tamed && !v.sinking) { this.guard?.update(dt, 'helm'); return; } this.acc = (this.acc || 0) + dt; if (far > 90 && this.acc < .09) return; dt = Math.min(.1, this.acc); this.acc = 0;
    const kick = Math.max(...this.m.cannons.map(c => c.kick)); if (kick > .9) this.boom = .55; this.boom = Math.max(0, (this.boom || 0) - dt); const roll = -v.roll * .75, pit = -v.pitch * .75;
    let hot = 0; if (focus && !v.sinking) { const [lx, lz] = v.toLocal(focus.x, focus.z); if (Math.hypot(lx, lz) < 230 && focus.alert) hot = lx > 0 ? 1 : -1; }
    for (const h of this.men) {
      if (h.away) continue;
      if (v.sinking) { h.ph += dt * 9; h.update(dt, 'panic'); this.line(h); continue; } h.wait -= dt; const j = this.pick(h, v, hot); if (j && j[4] !== h.job?.[4]) h.job = j; else if (j && h.job) h.job[0] = j[0]; const J = h.job; let act = 'idle';
      if (J) { const hurry = /^(gun|fix|pump|haul)/.test(J[4]); const there = h.go(J[1], J[2], dt, hurry ? 2.3 : 1.05); h.g.position.y = this.y(h.g.position.x, h.g.position.z); if (there) { if (this.gaze && J[4].startsWith('gaze')) J[3] = j?.[3] ?? J[3]; h.face(J[3], dt); act = J[0]; } else act = 'walk'; } if (this.boom > 0 && J && J[4].startsWith('gun')) act = 'ears'; else if (this.hail > 0 && J && J[4].startsWith('idle')) act = 'wave';
      let look = null; if (you) { const g = h.g.position, dx = g.x - you.x, dz = g.z - you.z, d = Math.hypot(dx, dz); if (d < 1.05) { const w = this.m.H.half(g.z, this.m.H.mainY + .3) - .5, q = (1.05 - d) * Math.min(1, dt * 7); g.x = clamp(g.x + (d > .01 ? dx / d : 1) * q, -w, w); g.z += (d > .01 ? dz / d : 0) * q; } if (d < 4 && act !== 'ram') look = you; }
      h.g.rotation.z = roll * cos(h.g.rotation.y) + pit * sin(h.g.rotation.y); h.g.rotation.x = pit * cos(h.g.rotation.y) - roll * sin(h.g.rotation.y);
      if (act === 'pump') { v.pumpT = .9; h.g.updateWorldMatrix(true, false); h.tip = h.g.worldToLocal(this.m.lever.localToWorld(V(0, .13, .92))); h.tip.z -= .06; } h.grab = act === 'pump' ? Math.min(1, (h.grab || 0) + dt * 2.5) : 0; h.exact = h.grab === 1; h.update(dt, act, look); this.line(h);
    }
    this.hail = Math.max(0, (this.hail || 0) - dt);
    if (this.cap) { steerer(this.cap, this.m, v); this.cap.g.rotation.z = roll; this.cap.g.rotation.x = pit; this.cap.update(dt, v.sinking ? 'panic' : 'helm'); }
  }
  jolt() { for (const h of [...this.men, this.cap]) if (h) h.jolt = 1; }
}
/** Your own body: seen when you look down, with hands on the spade or the chest. The head is left out of view but still casts a shadow. */
export const ELBOW = [1, -.9, -.35]; // which way your own elbows point
export class Self {
  constructor(scene) {
    const h = this.h = new Human('captain', { coat: '#7a2a1e', seed: .4, look: 0 }); this.scene = scene; h.exact = true; h.g.visible = false; scene.add(h.g);
    h.body.traverse(m => { if (!m.isMesh) return; const src = m.material, part = m.userData.part, mt = m.material = src.clone(); if (part === 'strand' || part === 'eye') { mt.colorWrite = mt.depthWrite = false; return; } m.geometry.computeBoundingBox(); }); let lo = 1e9, hi = -1e9; h.body.traverse(m => { if (m.isMesh) { m.geometry.computeBoundingBox(); lo = Math.min(lo, m.geometry.boundingBox.min.y); hi = Math.max(hi, m.geometry.boundingBox.max.y); } });
    // wide cuffs right in front of your eyes would hide your own hands: pull them in around the wrist
    h.body.traverse(m => { const part = m.userData.part; if (!m.isSkinnedMesh || (part !== 'folk' && part !== 'coat')) return; const g = m.geometry = m.geometry.clone(), P = g.attributes.position, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, N = new Float32Array(P.count * 3), B = m.skeleton.bones, I = m.skeleton.boneInverses, q = V(0, 0, 0), d = V(0, 0, 0), bk = { L: null, R: null }, wide = part === 'folk' ? .002 : -.003;
      for (const S of ['L', 'R']) { const f = B.findIndex(b => b.name === 'fore' + S), to = I[f].clone().multiply(m.bindMatrix); bk[S] = { f, h: B.findIndex(b => b.name === 'hand' + S), to, back: to.clone().invert(), ax: h.lo[S].clone().normalize(), L: h.lo[S].length() }; }
      for (let i = 0; i < P.count; i++) { q.fromBufferAttribute(P, i); for (const S of ['L', 'R']) { const k = bk[S]; let w = 0; for (let c = 0; c < 4; c++) if (si.getComponent(i, c) === k.f || si.getComponent(i, c) === k.h) w += sw.getComponent(i, c); if (w < .5) continue; q.applyMatrix4(k.to); const t = q.dot(k.ax) / k.L; if (t > .15) { d.copy(q).addScaledVector(k.ax, -t * k.L); const r = d.length(), m2 = lerp(.054, .034, clamp(t, 0, 1)) + wide; if (r > m2) q.addScaledVector(d, m2 / r - 1); } q.applyMatrix4(k.back); break; } N.set([q.x, q.y, q.z], i * 3); }
      g.setAttribute('position', new THREE.BufferAttribute(N, 3)); g.computeBoundingBox(); });
    const cut = lerp(lo, hi, .755); h.body.traverse(m => { if (!m.isMesh || !m.material.colorWrite) return; const old = m.material.onBeforeCompile; m.material.onBeforeCompile = s => { old?.(s); s.vertexShader = 'varying float vRy;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRy=position.y;'); s.fragmentShader = 'varying float vRy;\n' + s.fragmentShader.replace('#include <map_fragment>', `if(vRy>${cut.toFixed(5)}) discard;\n#include <map_fragment>`); }; m.material.customProgramCacheKey = () => 'self' + m.userData.part; });
  }
  /** parent = scene or ship, grips = [left, right] objects in the camera to hold (or null) */
  update(dt, parent, x, y, z, yaw, moving, back, grips, air = false, floor = null, sticks = null) {
    if (sticks?.L) back += .16; const h = this.h, g = h.g; g.visible = true; if (g.parent !== parent) parent.add(g); g.position.set(x - sin(yaw) * back, y, z - cos(yaw) * back); g.rotation.set(0, yaw, 0); if (moving > .05) { h.ph += moving * dt * 7.2; h.pace = .5; } g.updateWorldMatrix(true, false); M.copy(g.matrixWorld).invert(); // the wrist stops a hand's length before the thing it holds
    const pts = grips?.map((o, i) => { if (!o) return null; const q = o.getWorldPosition(new THREE.Vector3()).applyMatrix4(M); A.set(i ? -.2 : .2, h.H * .80, 0).sub(q).setLength(.085); return q.add(A); });
const turn = v => v.clone().transformDirection(M); h.floor = floor && !air ? floor(h) : null;
    h.update(dt, air ? 'jump' : moving > .05 ? 'walk' : 'idle', null, p => { p.spine = [.02, 0, 0]; p.chest = sticks?.L ? [.10, -.45, 0] : [.02, 0, 0]; p.hips = [0, 0, 0]; for (const [n, S, s] of [[0, 'L', 1], [1, 'R', -1]]) { if (sticks?.[S]) h.hold(p, S, sticks[S].p.clone().applyMatrix4(M), turn(sticks[S].a), s * ELBOW[0], ELBOW[1], ELBOW[2]); else if (pts?.[n]) h.ik(p, S, pts[n].x, pts[n].y, pts[n].z, s, -.7, -.3); } });
  }
  hide() { this.h.g.visible = false; }
}
/** Hands of the helmsman follow the spokes. */
export function steerer(h, m, v) { const s = m.tm.scale.x; h.wheel = { r: .40 * s, y: 1.02 * s, z: .6, rot: v.rudder * 3.4, turn: v.steer }; }

// ---------- harbour ----------
/** A small barrel lying on the right shoulder, pointing the way he walks, with his hand over it. */
export function keg(h) {
  const b = model('barrel'), k = new THREE.Group(), box = new THREE.Box3(), at = V(0, 0, 0), sh = V(0, 0, 0); b.scale.setScalar(.50); b.updateMatrixWorld(true); box.setFromObject(b); b.position.sub(box.getCenter(at)); const r = (box.max.x - box.min.x) / 2; k.add(b);
  h.g.updateWorldMatrix(true, true); h.b.armR.getWorldPosition(sh); h.g.worldToLocal(sh); const y = sh.y + r + .045, x = sh.x * 1.12; k.position.set(x, y, .03); k.rotation.set(Math.PI / 2 - .10, 0, 0); h.g.add(k); k.updateWorldMatrix(true, true); h.b.chest.attach(k); b.traverse(o => o.layers.set(1)); h.hug = [x - .03, y + r * .42, .16]; return k;
}
/** side(a, b) gives a point: a metres along the jetty line (negative = into town), b to the side. */
export function makeHarbour(scene, side, many, ground) {
  const all = [], group = new THREE.Group(); scene.add(group); const put = (n, coat, a, b, turn, act, o = {}) => { const [x, z] = side(a, b), [x2, z2] = side(a + cos(turn), b + sin(turn)), h = new Human(n, { coat, ...o }); h.g.position.set(x, ground(x, z), z); h.g.rotation.y = Math.atan2(x2 - x, z2 - z); h.home = h.g.rotation.y; h.act = h.job = act; h.floor = landFloor(h, ground); if (act === 'sit') h.floor = null; group.add(h.g); all.push(h); return h; };
  const walk = (h, pts) => { h.way = pts.map(q => { const [x, z] = side(q[0], q[1]); return { x, z, act: q[2], wait: q[3] || 0, load: q[4], face: q[5] }; }); h.n = 0; h.left = 0; return h; };
  // two neighbours talking, and people with something to do
  put('woman1', null, -12.4, 1.2, 1.4, 'talk', { seed: .2 }); put('woman2', null, -12.2, 2.35, -1.75, 'talk', { seed: .75 }); put('sailor1', '#8a7a5e', -2.2, -14.2, -2.3, 'hammer', { seed: .4 }); put('sailor2', '#5a4a3a', 40.6, -4.0, -1.2, 'sit', { seed: .6 }).seat = 1;
  { const c = walk(put('sailor1', '#2f5a86', 34, 1.0, 0, 'walk', { seed: .1 }), [[41, 1.3, 'idle', 3, 1], [2, 1.0, null, 0, 1], [-1.5, -4.2, 'idle', 3, 0], [2, 1.0, null, 0, 0]]), b = keg(c); c.cargo = b; }
  walk(put('woman1', null, -26, 1.9, 0, 'walk', { seed: .9 }), [[-9, .4, 'idle', 4], [12, .9, 'look', 8], [-9, -.4, null, 0], [-33, .6, 'hips', 6]]);
  if (many) {
    walk(put('sailor2', '#7b3a26', 10, -1.0, 0, 'walk', { seed: .35 }), [[30, -1.1, 'lean', 12, 0, -1.57], [-6, -1.0, 'hips', 6], [-28, -1.0, 'look', 5], [-6, -1.2, null, 0]]);
    walk(put('woman2', null, -20, -1.6, 0, 'walk', { seed: .5 }), [[-31, -1.6, 'idle', 5], [-16, -2.2, null, 0], [-3, 2.8, 'talk', 7], [-16, 1.6, null, 0]]);
    walk(put('guide', null, -24, 0, 0, 'walk', { seed: .66 }), [[-12, -2.4, 'talk', 9], [-24, .4, null, 0], [-36, 0, 'idle', 7], [-24, -.6, null, 0]]);
  }
  const seat = all.find(h => h.seat); if (seat) { const c = model('crate'); c.position.copy(seat.g.position).addScaledVector(V(sin(seat.g.rotation.y), 0, cos(seat.g.rotation.y)), -.10); c.scale.setScalar(.56); c.rotation.y = seat.g.rotation.y + .2; group.add(c); }
  return { all, group,
    /** you = {x, y, z} of the player on land, or null */
    update(dt, cam, you) {
      const f = side(0, 0), near = Math.hypot(cam.x - f[0], cam.z - f[1]) < 190; group.visible = near; if (!near) return;
      for (const h of all) {
        const g = h.g.position, d = Math.hypot(g.x - cam.x, g.z - cam.z); const seen = d < 6 || (g.x - cam.x) * env.look[0] + (g.z - cam.z) * env.look[1] > d * .40 - 1.5; h.g.visible = d < 170 && !h.off && seen; /* people behind you are not drawn */ h.acc = (h.acc || 0) + dt; if (h.off || (d > 60 && h.acc < .08)) continue; const q = Math.min(.1, h.acc); h.acc = 0; const by = you ? Math.hypot(you.x - g.x, you.z - g.z) : 99, look = by < 6.5 ? you : null; let act = h.job;
        if (h.way) { const w = h.way[h.n]; if (h.left > 0) { h.left -= q; act = w.act || 'idle'; if (w.yaw != null) h.face(w.yaw, q, 2.5); else if (w.face != null) { const [x2, z2] = side(cos(w.face), sin(w.face)); h.face(Math.atan2(x2 - f[0], z2 - f[1]), q, 2.5); } if (h.left <= 0) h.n = (h.n + 1) % h.way.length; } else if (by < 1.7) { act = 'greet'; h.face(Math.atan2(you.x - g.x, you.z - g.z), q, 2.5); } else { act = 'walk'; h.load = w.load; if (h.go(w.x, w.z, q, 1.08 + h.s * .25)) { if (w.wait) h.left = w.wait * (.8 + Math.random() * .5); else h.n = (h.n + 1) % h.way.length; } g.y = ground(g.x, g.z); } if (h.cargo) h.cargo.visible = !!h.way[h.n].load; }
        else if (h.job === 'talk' && by < 2.4) act = 'greet'; if (h.scare > 0) { h.scare -= q; act = 'ears'; } h.update(q, act, look, h.over);
      }
    } };
}
