// The polar bear and the arctic fox of Nova Zembla: their coat, their bones and how they move. Not a part by itself: the story uses it.
//   import { loadBears, newBear, newFox, poseBear, poseFox } from './bear-moves.js';
//   await loadBears(g);                                  materials and assets/bear.glb
//   const b = newBear(g); g.scene.add(b.o);              b.o = the animal (nose towards +z, stands on y = 0), b.bones = its bones by name
//   const r = poseBear(b.bones, 'walk', time, 1.2);      every frame; time = any clock in seconds that runs on, speed in metres per second
//   b.o.position.y = ground + r.y;                       and move it forward by r.v * dt
// The bones do everything, also the height and the tilt of the body: r.y and r.pitch are what the game still has to add, and that is 0.
// The paws do not slide as long as the animal moves forward with r.v. Good speeds: bear walk 1.2 (0.6 to 2), run 7 (3.5 to 9); fox trot 1.5 (0.8 to 2.2).
// A change of kind may come at any moment: the old movement runs over into the new one by itself.
// The last argument is optional: { look, tilt, mouth } = turn the head towards something, in radians (look > 0 = to its left, tilt > 0 = up); mouth 0..1 = how far the bear opens its mouth (growl).
// r also has: steps = how many paws came down since the last call (for the sound of snow), up = 0..1 how far it stands upright, done = a pounce is over.
import { clone } from '../../vendor/SkeletonUtils.js';

const { sin, cos, PI, min, max, abs, sqrt, atan2, acos, hypot, exp } = Math, TAU = PI * 2;
const lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => min(b, max(a, x)), sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, frac = x => x - Math.floor(x);
/** Values at certain times, with soft transitions: key(t, [[0, 1], [2, 5]]). */
const key = (t, k) => { if (t <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (t < k[i][0]) return lerp(k[i - 1][1], k[i][1], sm(k[i - 1][0], k[i][0], t)); return k[k.length - 1][1]; };

// ---------- the coat ----------
// Fur is not a smooth skin: light creeps round the edge of the body and shines through the tips of the hair.
const LIGHT = `#include <lights_fragment_end>
#if NUM_DIR_LIGHTS > 0
{ vec3 L=directionalLights[0].direction; float nl=dot(normal,L), back=pow(max(dot(-geometryViewDir,L),0.),2.), rim=pow(1.-abs(dot(normal,geometryViewDir)),2.5);
reflectedLight.directDiffuse+=directionalLights[0].color*diffuseColor.rgb*RECIPROCAL_PI*(vec3(.20,.17,.13)*smoothstep(-.55,.15,nl)*(1.-smoothstep(.05,.7,nl))+vec3(.9,.8,.62)*rim*back*.55); }
#endif`;
function furry(m, card) {
  m.customProgramCacheKey = () => 'coat' + !!card;
  m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', LIGHT); if (card) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(vNormal);'); };
  m.needsUpdate = true;
}
export async function loadBears(g) {
  g.defMat('bearfur', '#ffffff', 'bearfur', .92, 0, .62); g.defMat('bearhair', '#ffffff', 'bearhair', .92, 0, .5); g.defMat('bearskin', '#ffffff', null, .28);
  if (!g.has('bear')) await g.load(['bear']);
  const h = g.mat('bearhair'); h.alphaTest = .38; h.alphaToCoverage = !!h.normalMap; h.side = g.THREE.DoubleSide; furry(h, true); furry(g.mat('bearfur')); // without a relief picture = the light version for phones, which has no smooth edges
}
/** A bear or a fox of its own, with its own bones (a normal copy would share them with every other one). */
function fresh(g, name, r) {
  let src = null; g.model(name).traverse(m => { if (!src && m.isSkinnedMesh) { src = m.skeleton.bones[0]; while (src && src.name !== name) src = src.parent; } });
  const o = new g.THREE.Group(), c = clone(src), bones = {}; o.add(c);
  c.traverse(m => { if (m.isBone) bones[m.name.replace(/^fox_/, '').replace(/_\d+$/, '')] = m; if (m.isMesh) { m.boundingSphere = new g.THREE.Sphere(new g.THREE.Vector3(0, r * .55, 0), r); if (m.userData.mat === 'bearhair') m.castShadow = false; } });
  return { o, bones };
}
/** Where the breath comes out: b.bones.head.localToWorld(new g.THREE.Vector3(...NOSE.bear)). */
export const NOSE = { bear: [0, -.16, .43], fox: [0, -.02, .125] };
export const newBear = g => fresh(g, 'bear', 2.3), newFox = g => fresh(g, 'fox', .95);

// ---------- bones ----------
// A pose is one list of numbers, so that two poses can be mixed: root x y z, pitch yaw roll | spine1 | spine2 | neck | head (pitch yaw roll each) | jaw | tail1, tail2 (pitch yaw) | four legs.
// A leg: paw x y z away from where it stands at rest, pitch and yaw of the paw, k = 0 on the ground .. 1 hanging loose with the angles a1 a2 a3, o = away from the body.
const S1 = 6, S2 = 9, NK = 12, HD = 15, JW = 18, TL = 19, LG = 23, LN = 10, SIZE = LG + 4 * LN;
const put = (o, i, ...v) => { for (let k = 0; k < v.length; k++) o[i + k] = v[k]; };
const LEGS = ['FL', 'FR', 'BL', 'BR'], sideOf = l => l % 2 ? -1 : 1;
const known = new WeakMap();
function begin(bones, spec) {
  const root = bones.root, V = root.position.constructor, Q = root.quaternion.constructor, v = () => new V(), s = { V, Q, rest: {}, legs: [], kind: null, t: null, tk: 0, ph: 0, a: new Float64Array(SIZE), b: new Float64Array(SIZE), out: new Float64Array(SIZE), from: null, mix: 1, mixT: .3, spec, tmp: Array.from({ length: 8 }, v), q: Array.from({ length: 8 }, () => new Q()), clock: 0, r: { y: 0, pitch: 0, v: 0, steps: 0, up: 0, done: false }, down: [1, 1, 1, 1], old: null, look: 0, tilt: 0, mouth: 0 };
  for (const n in bones) s.rest[n] = bones[n].position.clone();
  const at = n => { const p = v(); for (let b = bones[n]; b && s.rest[b.name.replace(/^fox_/, '').replace(/_\d+$/, '')]; b = b.parent) p.add(s.rest[b.name.replace(/^fox_/, '').replace(/_\d+$/, '')]); return p; };
  LEGS.forEach((n, l) => { const f = l < 2 ? spec.front : spec.hind, j1 = at(`leg${n}1`), j2 = at(`leg${n}2`), j3 = spec.paw ? at(`leg${n}3`) : new V(j2.x, 0, f.toe), a = j2.clone().sub(j1), b = j3.clone().sub(j2), C = a.y * b.y + a.z * b.z, D = a.z * b.y - a.y * b.z; s.legs.push({ n: [1, 2, 3].map(i => bones[`leg${n}${i}`]), j1: s.rest[`leg${n}1`], a, b, R: hypot(C, D), f0: atan2(D, C), la: a.length(), lb: b.length(), ankle: j3, toe: spec.paw ? new V(j3.x, 0, f.toe) : j3, heel: spec.paw ? new V(j3.x, 0, f.heel) : j3, front: l < 2 }); });
  known.set(root, s); return s;
}
function solve(bones, s, o) {
  const [vA, vS, vD, vV, vT] = s.tmp, [qP, q1, q2, q3, qF, qR] = s.q, turn = (b, i) => b && b.rotation.set(o[i], o[i + 1], o[i + 2], 'YXZ'), R = s.rest, X = s.X ||= new s.V(1, 0, 0), Y = s.Y ||= new s.V(0, 1, 0), Zz = s.Z ||= new s.V(0, 0, 1);
  bones.root.position.set(R.root.x + o[0], R.root.y + o[1], R.root.z + o[2]); turn(bones.root, 3); const sp = bones.spine1 || bones.spine; turn(sp, S1); turn(bones.spine2, S2); turn(bones.neck, NK); turn(bones.head, HD); if (bones.jaw) bones.jaw.rotation.x = o[JW];
  if (bones.tail1) { bones.tail1.rotation.set(o[TL], o[TL + 1], 0, 'YXZ'); bones.tail2.rotation.set(o[TL + 2], o[TL + 3], 0, 'YXZ'); }
  for (let l = 0; l < 4; l++) {
    const g = s.legs[l], i = LG + l * LN, px = o[i], py = o[i + 1], pz = o[i + 2], pp = o[i + 3], pw = o[i + 4], k = o[i + 5]; if (g.front) { const slide = s.spec.paw ? clamp(pz * .13, -.055, .055) * (1 - k) : 0; vS.set(g.j1.x, g.j1.y - abs(slide) * .25, g.j1.z + slide); } else vS.copy(g.j1); g.n[0].position.copy(vS);
    // where the shoulder or the hip is now, and how the body under it is turned
    if (g.front) { if (bones.spine2) { vS.applyQuaternion(bones.spine2.quaternion).add(R.spine2); qP.copy(bones.spine2.quaternion); } else qP.identity(); vS.applyQuaternion(sp.quaternion).add(sp.position); qP.premultiply(sp.quaternion); } else qP.identity();
    vS.applyQuaternion(bones.root.quaternion).add(bones.root.position); qP.premultiply(bones.root.quaternion);
    // the paw rolls over its toes, or over its heel when the toes are up
    qF.setFromAxisAngle(Y, pw).multiply(q3.setFromAxisAngle(X, pp)); const hub = pp > 0 ? g.toe : g.heel; vA.copy(g.ankle).sub(hub).applyQuaternion(qF).add(hub); vA.x += px; vA.y += py; vA.z += pz;
    vD.copy(vA).sub(vS).applyQuaternion(q3.copy(qP).invert()); const d = clamp(vD.length(), abs(g.la - g.lb) * 1.05, (g.la + g.lb) * .9985), c = clamp((d * d - g.la * g.la - g.lb * g.lb - 2 * g.a.x * g.b.x) / (2 * g.R), -1, 1), bend = g.f0 - Math.sign(g.f0) * acos(c); q2.setFromAxisAngle(X, bend); vV.copy(g.b).applyQuaternion(q2).add(g.a).normalize(); q1.setFromUnitVectors(vV, vD.normalize());
    qR.copy(qP).multiply(q1).multiply(q2).invert().multiply(qF); // keeps the paw flat
    if (k > 0) { const sd = sideOf(l); q3.setFromAxisAngle(Zz, sd * o[i + 9]).multiply(qF.setFromAxisAngle(X, o[i + 6])); q1.slerp(q3, k); q2.slerp(qF.setFromAxisAngle(X, o[i + 7]), k); qR.slerp(qF.setFromAxisAngle(X, o[i + 8]), k); }
    g.n[0].quaternion.copy(q1); g.n[1].quaternion.copy(q2); if (g.n[2]) g.n[2].quaternion.copy(qR);
  }
}
/** One paw in a step. p = 0..1, on the ground until `duty`, S = how far it goes back meanwhile. Gives z, height, pitch of the paw. */
const F3 = [0, 0, 0];
function step(p, duty, S, lift, off, curl) {
  if (p < duty) { const q = p / duty; F3[0] = S * (.5 - q); F3[1] = 0; F3[2] = off * sm(.66, 1.12, q) * 1.35; return F3; }
  const q = (p - duty) / (1 - duty), m = -S * (1 - duty) / duty, q2 = q * q, q3 = q2 * q; F3[0] = -S / 2 * (2 * q3 - 3 * q2 + 1) + m * (q3 - 2 * q2 + q) + S / 2 * (3 * q2 - 2 * q3) + m * (q3 - q2); F3[1] = lift * sin(PI * min(1, q * 1.02)) ** 1.15 * (1 - .25 * q); const top = off * 1.35 * sm(.66, 1.12, 1); F3[2] = key(q, [[0, top], [.28, curl], [.78, -.16], [1, 0]]); return F3;
}
const legOf = (o, l, x, y, z, p, w = 0, k = 0, a1 = 0, a2 = 0, a3 = 0, out = 0) => put(o, LG + l * LN, x, y, z, p, w, k, a1, a2, a3, out);

// ---------- the bear ----------
const BEAR = { paw: true, front: { toe: .520, heel: .235 }, hind: { toe: -.495, heel: -.845 } };
const breath = (o, t, k = 1) => { const b = sin(t * 1.5) * k; o[S2] += -.008 * b; o[1] += .003 * b; o[NK] += .012 * b; };
const bearKinds = {
  stand(o, s, t) { // weight from one side to the other, the head hangs a little and looks about slowly
    const w = sin(t * .37) * .6 + sin(t * .23 + 1) * .4, h = sin(t * .31 + .6); put(o, 0, w * .018, -.012, 0, .0, 0, w * .014); put(o, NK, -.13 + .05 * sin(t * .27), .10 * h, 0); put(o, HD, .06 + .03 * sin(t * .43 + 2), .10 * h + .05 * sin(t * .53), .03 * h); for (let l = 0; l < 4; l++) legOf(o, l, 0, 0, l === 0 ? .06 : l === 3 ? .07 : l === 2 ? -.05 : -.03, 0); breath(o, t);
  },
  walk(o, s, t, v) { // hind left, front left, hind right, front right; the head swings low, the paws come down turned in under the body
    const p = s.ph, a = clamp(v / 1.2, .35, 1.25), S = s.S; for (let l = 0; l < 4; l++) { const F = l < 2, c = step(frac(p - [.23, .73, 0, .5][l]), s.duty, S, F ? .105 : .080, F ? .62 : .55, F ? 1.15 : .75), sd = sideOf(l); legOf(o, l, -sd * (F ? .040 : .025) * a + sd * c[1] * .30, c[1], c[0] + (F ? .02 : .05), c[2], -sd * .05); }
    const w = p * TAU; put(o, 0, .016 * sin(w + .5), -.040 + .011 * cos(2 * w + .6), 0, .012 * sin(2 * w), .035 * a * sin(w + .3), .034 * a * sin(w + .9)); put(o, S1, .0, -.050 * a * sin(w + .3), -.018 * sin(w + .9)); put(o, S2, .010 * sin(2 * w + 1), -.045 * a * sin(w + .1), -.026 * a * sin(w + .4)); put(o, NK, .47 + .035 * sin(2 * w + 1.9), .085 * a * sin(w - .5), 0); put(o, HD, -.12 - .030 * sin(2 * w + 1.4), .060 * sin(w - .9), .045 * a * sin(w - .4)); breath(o, t, .7);
  },
  run(o, s, t, v) { // gallop: both hind paws, then both front paws, then a moment gathered in the air
    const p = s.ph, S = s.S, a = clamp(v / 7, .5, 1.2), w = p * TAU, up = cos(w - 1.15), fold = cos(w + .45); for (let l = 0; l < 4; l++) { const F = l < 2, c = step(frac(p - [.44, .56, 0, .10][l]), s.duty, S, F ? .24 : .19, F ? .80 : .85, F ? 1.35 : 1.05), sd = sideOf(l); legOf(o, l, -sd * .035 + sd * c[1] * .06, c[1], c[0] + (F ? .04 : .12), c[2], 0); }
    put(o, 0, 0, -.065 - .050 * up * a + .02 * fold, 0, -.115 * up * a - .09 * fold * a, .02 * sin(w), .025 * sin(w)); put(o, S1, .150 * fold * a, 0, 0); put(o, S2, .085 * fold * a, 0, 0); put(o, NK, .09 + .085 * up * a - .10 * fold * a, 0, 0); put(o, HD, -.03 + .05 * up - .06 * fold, .03 * sin(w), 0); o[JW] = .14 + .05 * fold;
  },
  sniff(o, s, t) { // neck stretched, nose in the wind, short pulls of air, slowly from one side to the other
    const u = s.tk, on = sm(0, .9, u), puff = sm(.1, .6, sin(u * 1.1)) * sin(u * 15), h = sin(u * .55) * .75 + sin(u * .31 + 1) * .25; put(o, 0, sin(u * .3) * .012, -.006, .02, -.030 * on, 0, 0); put(o, S1, -.02 * on, 0, 0); put(o, S2, -.06 * on, .05 * h, 0); put(o, NK, -.36 * on + .012 * puff, .22 * h, 0); put(o, HD, (.02 + .06 * sin(u * .8)) * on - .022 * puff, .20 * h, .05 * h); for (let l = 0; l < 4; l++) legOf(o, l, 0, 0, l === 0 ? .07 : l === 3 ? .08 : l === 2 ? -.06 : -.02, 0); breath(o, t);
  },
  rear(o, s, t) { // sits back, pushes off, stands upright with hanging paws and keeps its balance
    const u = s.tk, sit = key(u, [[0, 0], [.55, 1], [.95, .75], [1.65, 0]]), up = key(u, [[.42, 0], [1.75, 1]]), bal = up * sm(1.4, 2.4, u), a = sin(u * 1.3) * bal, b = sin(u * .83 + 1) * bal, hang = sm(.62, 1.25, u);
    put(o, 0, .02 * b, -.20 * sit + key(u, [[.5, 0], [1.75, .105]]) + .008 * a, -.10 * sit - .11 * up + .012 * a, -.16 * sit - 1.07 * up + .022 * a, .05 * b, .02 * b); put(o, S1, -.10 * sit - .13 * up + .012 * a, .04 * b, 0); put(o, S2, -.06 * sit - .10 * up, .05 * b, 0); put(o, NK, -.10 * sit + .25 * up - .03 * a, .06 * b, 0); put(o, HD, .10 * sit + .74 * up + .04 * sin(u * .9) * bal, .10 * sin(u * .6) * bal, .04 * b); o[JW] = .10 * bal * sm(.3, .9, sin(u * .7));
    for (let l = 0; l < 2; l++) { const q = sin(u * 1.3 + l * 2.2) * bal; legOf(o, l, 0, .10 * sm(.55, .9, u), -.05 * sit, .7 * sm(.5, .9, u), 0, hang, key(u, [[.6, -.25], [1.15, .10], [1.75, 1.06]]) + .07 * q, key(u, [[.6, -.3], [1.15, -.95], [1.75, -.62]]) + .06 * q, key(u, [[.6, .7], [1.2, 1.1], [1.75, .85]]) + .08 * q, .04); }
    for (let l = 2; l < 4; l++) legOf(o, l, sideOf(l) * .045 * up, 0, l === 2 ? .05 : -.06, 0, sideOf(l) * .12 * up);
  }
};
// ---------- the fox ----------
const FOX = { paw: false, front: { toe: .112 }, hind: { toe: -.178 } };
const swish = (o, t, a = 1) => put(o, TL, .06 * sin(t * .9), .10 * a * sin(t * 1.1), .05 * sin(t * .9 - .8), .16 * a * sin(t * 1.1 - .9));
const foxKinds = {
  stand(o, s, t) { const h = sm(-.2, .2, sin(t * .5)) * 2 - 1, k = sm(-.3, .1, sin(t * .23 + 2)); put(o, 0, 0, -.004, 0, 0, 0, 0); put(o, NK, -.12 + .10 * k, .22 * h, 0); put(o, HD, .10 * k, .28 * h, .06 * h); for (let l = 0; l < 4; l++) legOf(o, l, 0, 0, l === 0 ? .010 : l === 3 ? .012 : -.006, 0); swish(o, t, .7); o[S1] += -.012 * sin(t * 3.1); },
  trot(o, s, t, v) { // the paws come down in pairs, crosswise
    const p = s.ph, w = p * TAU; for (let l = 0; l < 4; l++) { const c = step(frac(p - [0, .5, .5, 0][l]), s.duty, s.S, l < 2 ? .048 : .040, 0, 0), sd = sideOf(l); legOf(o, l, -sd * .010, c[1], c[0] + (l < 2 ? 0 : .012), 0); }
    put(o, 0, 0, -.010 + .009 * cos(2 * w + 2.4), 0, .012 * sin(2 * w), .03 * sin(w), .02 * sin(w)); put(o, S1, 0, -.05 * sin(w), 0); put(o, NK, .05 + .02 * sin(2 * w), .02 * sin(w), 0); put(o, HD, .02 - .02 * sin(2 * w), 0, 0); put(o, TL, .10 + .05 * sin(2 * w), .05 * sin(w), .05 * sin(2 * w - .7), .09 * sin(w - .7));
  },
  pounce(o, s, t) { // listens, jumps high with a round back and dives nose first into the snow, on a mouse
    const u = s.tk, T0 = .95, T1 = T0 + .62, fly = u > T0 && u < T1 ? (u - T0) / (T1 - T0) : u >= T1 ? 1 : 0, y = 4.905 * .62 * .62 * fly * (1 - fly), low = key(u, [[0, 0], [.55, 1], [.84, 1.15], [T0, -.25], [T1, 0]]), dig = key(u, [[T1 - .06, 0], [T1 + .05, 1], [T1 + .75, 1], [T1 + 1.25, 0]]), wig = dig * sin(u * 21) * .5, air = sm(T0 - .05, T0 + .08, u) * (1 - sm(T1 - .04, T1 + .05, u));
    put(o, 0, 0, y - .040 * low + .060 * dig, -.012 * low, key(u, [[0, 0], [.7, .04], [T0, -.62], [T0 + .30, -.05], [T1, .74], [T1 + .75, .66], [T1 + 1.25, 0]]), .05 * wig, .03 * wig); put(o, S1, key(u, [[0, 0], [T0, -.12], [T0 + .34, .42], [T1, .22], [T1 + 1.25, 0]]), .05 * wig, 0); put(o, NK, key(u, [[0, -.1], [.55, -.22], [T0, .05], [T1, -.10], [T1 + 1.25, -.05]]), .12 * sin(u * 2.4) * (1 - air) * (1 - dig) + .1 * wig, 0); put(o, HD, key(u, [[0, .05], [.55, .55], [T0, .35], [T1, -.05], [T1 + .8, .1], [T1 + 1.25, 0]]), .1 * wig, .16 * sin(u * 3.1) * (1 - air) * (1 - dig)); put(o, TL, key(u, [[0, 0], [.6, .18], [T0, .25], [T0 + .3, -.35], [T1, -.75], [T1 + .8, -.6], [T1 + 1.25, 0]]), .2 * sin(u * 9) * low * .3, key(u, [[0, 0], [T0, .1], [T1, -.3], [T1 + 1.25, 0]]), .1 * wig);
    for (let l = 0; l < 2; l++) legOf(o, l, 0, .0, .015 * dig + .01, 0, 0, max(air, dig * .85), key(u, [[T0, -.9], [T0 + .3, -.55], [T1, -.95], [T1 + .8, -.85]]) + .12 * wig * sideOf(l), key(u, [[T0, .8], [T0 + .3, 1.35], [T1, .25], [T1 + .8, .35]]), 0);
    for (let l = 2; l < 4; l++) legOf(o, l, 0, 0, .02 * low - .01 * dig, 0, 0, air, key(u, [[T0, .85], [T0 + .3, .15], [T1, -.35]]), key(u, [[T0, -.55], [T0 + .3, -.95], [T1, -.15]]), 0); if (u > T1 + 1.3) s.r.done = true;
  }
};
/** How a step belongs to a speed: length of the stride, the part of it on the ground, how far the paw goes back meanwhile. */
const PACE = { walk: v => [.92 + .30 * v, .66], run: v => [1.15 + .30 * v, clamp(.44 - .020 * v, .26, .40)], trot: v => [.28 + .165 * v, .40] };
function pose(bones, spec, kinds, kind, t, speed, opt) {
  const s = known.get(bones.root) || begin(bones, spec), K = kinds[kind] ? kind : 'stand', dt = s.t == null ? 0 : clamp(t - s.t, 0, .25); s.t = t; s.clock += dt; const r = s.r; r.done = false;
  if (K !== s.kind) { if (s.kind) { s.from = s.kind; s.a.set(s.out); s.mix = 0; s.mixT = s.kind === 'rear' ? .75 : K === 'rear' ? .25 : s.kind === 'run' ? .5 : .38; } s.kind = K; s.tk = 0; } else s.tk += dt;
  const v = PACE[K] ? max(.05, speed || 0) : 0; if (v) { const [L, duty] = PACE[K](v); s.duty = duty; s.S = L * duty; s.ph = frac(s.ph + dt * v / L); }
  const o = s.b; o.fill(0); kinds[K](o, s, s.clock, v);
  // head towards something
  const e = 1 - exp(-dt * 4); s.look += (clamp(opt?.look || 0, -1.35, 1.35) - s.look) * e; s.tilt += (clamp(opt?.tilt || 0, -.6, .6) - s.tilt) * e; s.mouth += (clamp(opt?.mouth || 0, 0, 1) - s.mouth) * (1 - exp(-dt * 9)); o[JW] = max(o[JW], s.mouth * .52); o[HD] -= s.mouth * .10; if (abs(s.look) + abs(s.tilt) > .001) { const f = opt && K !== 'run' ? .25 : 1; o[NK + 1] = o[NK + 1] * f + s.look * .50; o[HD + 1] = o[HD + 1] * f + s.look * .42; if (bones.spine2) o[S2 + 1] += s.look * .10; o[NK] -= s.tilt * .55; o[HD] -= s.tilt * .45; }
  if (s.mix < 1) { s.mix = min(1, s.mix + dt / s.mixT); const w = s.from === 'rear' ? s.mix ** 1.8 * (2.8 - 1.8 * s.mix) : sm(0, 1, s.mix); for (let i = 0; i < SIZE; i++) s.out[i] = lerp(s.a[i], o[i], w); } else s.out.set(o);
  solve(bones, s, s.out); r.steps = 0; for (let l = 0; l < 4; l++) { const i = LG + l * LN, d = s.out[i + 1] < .006 && s.out[i + 5] < .5 ? 1 : 0; if (d && !s.down[l]) r.steps++; s.down[l] = d; }
  r.v = v || (K === 'pounce' && s.tk > .95 && s.tk < 1.57 ? 1.35 : 0); r.up = clamp(-s.out[3], 0, 1); return r;
}
/** kind: 'stand', 'walk', 'run', 'sniff', 'rear' */
export const poseBear = (bones, kind, t, speed = 0, opt) => pose(bones, BEAR, bearKinds, kind, t, speed, opt);
/** kind: 'stand', 'trot', 'pounce' (3 seconds; after that r.done, choose another kind) */
export const poseFox = (bones, kind, t, speed = 0, opt) => pose(bones, FOX, foxKinds, kind, t, speed, opt);
