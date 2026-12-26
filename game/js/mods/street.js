// Life on the quay: more people with something to do, a horse with a goods sledge, a dog that comes along, a cat, pigeons, a boat in the canal,
// a watchman after dark, and the tower that strikes the hour. Most people join the harbour crowd of js/people.js, which moves them.
// Places are given as [a, b]: a = metres from the water's edge (inland is negative), b = metres along the quay.
import { loadHome, putIn } from './home-models.js';
import { keg } from '../people.js';

const HORSE = [[-14.7, -30], [-14.7, 39], [-13.4, 41.4], [-11.9, 39], [-11.9, -30], [-13.3, -32.4]], PERCH = [[-9.6, 13.5], [-6.0, -30.5], [-8.2, 28.5]];

export default g => {
  const { THREE, env, P, clamp, lerp, wrap, sfx, jettyPoint, Human, groundH } = g, many = g.quality, rand = (a, b) => a + Math.random() * (b - a); let on = false, root = null, crowd = [], horse = null, dog = null, birds = null, boat = null, watch = null, hour = -1;
  const [mx, mz] = jettyPoint(-12, 4), at = (a, b) => { const [x, z] = jettyPoint(a, b); return new THREE.Vector3(x, groundH(x, z), z); }, yawTo = (a, b, a2, b2) => { const p = jettyPoint(a, b), q = jettyPoint(a2, b2); return Math.atan2(q[0] - p[0], q[1] - p[1]); };

  // ----- people -----
  /** way = [[a, b, what he does there, seconds, carries something, facing [a, b]]]. when: 'day', 'night' or nothing. */
  function person(kind, o, way, job = null) {
    const h = new Human(kind, o), p = at(way[0][0], way[0][1]); h.g.position.copy(p); h.floor = (x, z) => { const r = h.g.rotation.y, c = Math.cos(r), s = Math.sin(r); return groundH(p.x + (h.g.position.x - p.x) + x * c + z * s, p.z + (h.g.position.z - p.z) + z * c - x * s) - h.g.position.y; };
    if (way.length > 1) { h.way = way.map(([a, b, act, wait, load, f]) => { const q = at(a, b); return { x: q.x, z: q.z, act, wait: wait || 0, load, yaw: f ? yawTo(a, b, f[0], f[1]) : null }; }); h.n = 1; h.left = 0; h.act = h.job = 'walk'; } else { h.act = h.job = job || 'idle'; const f = way[0][5]; if (f) h.g.rotation.y = h.home = yawTo(way[0][0], way[0][1], f[0], f[1]); }
    h.when = o.when; g.world.harbour.group.add(h.g); g.world.harbour.all.push(h); crowd.push(h); return h;
  }
  const hold = (h, n, x, y, z, s = 1, ry = 0) => putIn(g, h.g, n, x, h.H * y, z, ry, s);
  function people() {
    // with a basket of fish to the stall
    const f = person('woman1', { seed: .41, look: 2, when: 'day' }, [[-4.5, 14], [-17.2, 11.4, 'talk', 9, 0, [-19.5, 12]], [-12.7, -10], [-12.7, -25], [-3.4, -28.5, 'look', 6, 0, [6, -28]], [-12.9, -25], [-12.9, 2]]); if (hold(f, 'basket_fish', 0, .485, .33, .72)) f.over = (p, h) => { const y = h.H; h.ik(p, 'L', .205, y * .565, .30, 1, -.5, -.4); h.ik(p, 'R', -.205, y * .565, .30, -1, -.5, -.4); p.spine = [-.05, 0, 0]; };
    // the milkmaid
    const m = person('woman2', { seed: .18, look: 0, when: 'day' }, [[-40, 1.8], [-16.2, 3.4], [-16.2, 9.6, 'idle', 6, 0, [-19, 10]], [-16.4, 31], [-20.4, 33, 'talk', 8, 0, [-24, 32]], [-16.3, 30.4], [-16.2, 4.2], [-40, 2.2, 'idle', 4]]); if (hold(m, 'yoke', 0, .77, -.035)) m.over = (p, h) => { const y = h.H; h.ik(p, 'L', .43, y * .64, .06, 1, -.3, -.5); h.ik(p, 'R', -.43, y * .64, .06, -1, -.3, -.5); };
    // a gentleman who looks at the ships
    person('scholar', { coat: '#2b2a30', seed: .63, look: 1 }, [[-12.4, -12], [-12.6, -24.5], [-1.6, -29.5, 'look', 14, 0, [9, -30]], [-12.8, -24.5], [-12.4, 9.8], [-8.8, 12.4], [-1.5, 15, 'look', 16, 0, [9, 15]], [-8.8, 12.6], [-12.4, 10]]);
    if (!many) return;
    // at the stalls: a keeper behind the table, and somebody who wants it cheaper
    person('woman2', { seed: .77, look: 2, when: 'day' }, [[-21.2, 13.2, , , , [-18, 13]]], 'hips'); person('sailor2', { coat: '#4a6a4a', seed: .29, look: 1, when: 'day' }, [[-17.5, 13.8, , , , [-20, 13]]], 'talk');
    const c = person('sailor1', { coat: '#a8763a', seed: .52, look: 1, when: 'day' }, [[-6.4, 30.5, 'idle', 3, 1], [-9.8, 12.5, , , 1], [-13.0, 9.5, , , 1], [-12.8, -26, , , 1], [-11.6, -31.5, 'idle', 4, 0], [-12.6, -26], [-13.0, 9.5], [-9.8, 12.5]]); c.cargo = keg(c);
    person('sailor2', { coat: '#7b7263', seed: .85, look: 2, when: 'day' }, [[-21.6, 26.2, , , , [-21.0, 27.5]]], 'talk'); person('guide', { coat: '#33505a', seed: .07, look: 1, when: 'day' }, [[-21.0, 27.4, , , , [-21.6, 26.2]]], 'talk'); person('woman1', { seed: .95, look: 1, when: 'day' }, [[-21.6, 37.2, , , , [-24, 37.2]]], 'scrub');
  }
  /** After dark the watchman goes round with his lantern. Now and then he turns his rattle. */
  function watchman() { const h = watch = person('guide', { coat: '#2a2f36', seed: .58, look: 0, when: 'night' }, [[-11.6, -31], [-12.4, -24], [-13.0, 8.8], [-9.8, 11, 'look', 5, 0, [6, 11]], [-10.2, 41, 'idle', 4], [-16.4, 40], [-16.2, 4, 'look', 6, 0, [-40, 0]], [-16.2, -31, 'idle', 3]]); hold(h, 'lantern_hand', -.36, .36, .20, 1); h.over = (p, q) => { q.ik(p, 'R', -.36, q.H * .575, .20, -1, -.6, -.3); }; }

  // ----- the horse with its sledge: in Amsterdam goods were dragged over the stones -----
  const FEET = [['f', .175, .98, .655, .25], ['f', -.175, .98, .655, .75], ['b', .165, 1.18, -.50, 0], ['b', -.165, 1.18, -.50, .5]], KNEE = { f: [-.495, -.060], b: [-.645, -.160] };
  function makeHorse() {
    if (!g.has('horse')) return; const G = new THREE.Group(); G.rotation.order = 'YXZ'; putIn(g, G, 'horse', 0, 0, 0); putIn(g, G, 'horse_harness', 0, 0, 0); const legs = FEET.map(([k, x, y, z, ph]) => { const U = new THREE.Group(), u = putIn(g, U, 'horse_leg_' + k, 0, 0, 0), S = new THREE.Group(); putIn(g, S, 'horse_shin_' + k, 0, 0, 0); S.position.set(0, ...KNEE[k]); U.add(S); if (x < 0) U.scale.x = -1; U.position.set(x, y, z); G.add(U); void u; return { U, S, k, ph }; }); const sled = new THREE.Group(); putIn(g, sled, 'sledge', 0, 0, 0); root.add(G, sled);
    const rope = new THREE.Mesh(new THREE.CylinderGeometry(.011, .011, 1, 5).translate(0, .5, 0), g.mat('rope')); rope.geometry.setAttribute('color', new THREE.BufferAttribute(new Float32Array(rope.geometry.attributes.position.count * 3).fill(1), 3)); root.add(rope); const p = at(...HORSE[0]), q = at(...HORSE[1]); G.position.copy(p); G.rotation.y = Math.atan2(q.x - p.x, q.z - p.z);
    const man = new Human('sailor2', { coat: '#6a5a3a', seed: .33, look: 0 }); man.floor = (x, z) => { const r = man.g.rotation.y, c = Math.cos(r), s = Math.sin(r), o = man.g.position; return groundH(o.x + x * c + z * s, o.z + z * c - x * s) - o.y; }; root.add(man.g); horse = { G, legs, sled, rope, man, n: 1, v: 0, ph: 0, tail: new THREE.Vector3(p.x - Math.sin(G.rotation.y) * 4.6, 0, p.z - Math.cos(G.rotation.y) * 4.6), sol: { x: p.x, z: p.z, r: .75 }, sol2: { x: p.x, z: p.z, r: .85 }, rest: 0 }; g.solids.push(horse.sol, horse.sol2);
  }
  const A = new THREE.Vector3(), B = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
  function drive(dt) {
    const H = horse, p = H.G.position, w = at(...HORSE[H.n]), dx = w.x - p.x, dz = w.z - p.z, d = Math.hypot(dx, dz), want = Math.atan2(dx, dz), turn = wrap(want - H.G.rotation.y), fx = Math.sin(H.G.rotation.y), fz = Math.cos(H.G.rotation.y); if (d < 1.2) H.n = (H.n + 1) % HORSE.length;
    // whoa: somebody is standing in the way
    const block = (x, z, r) => { const ex = x - p.x, ez = z - p.z, f = ex * fx + ez * fz, s = ex * fz - ez * fx; return f > .4 && f < 3.6 && Math.abs(s) < r; }; const stop = H.rest > 0 || (g.mode === 'land' && block(P.x, P.z, 1.15)) || g.world.harbour.all.some(h => h.g.visible && block(h.g.position.x, h.g.position.z, .95)); H.rest = Math.max(0, H.rest - dt); if (!H.rest && Math.random() < dt * .012) H.rest = rand(6, 14);
    H.v += clamp((stop ? 0 : 1.05) - H.v, -dt * 1.6, dt * .6); H.G.rotation.y += clamp(turn, -dt * .55, dt * .55) * Math.min(1, H.v); p.x += fx * H.v * dt; p.z += fz * H.v * dt; H.ph = (H.ph + H.v * dt / 1.62) % 1; const gy = groundH(p.x, p.z); p.y = gy + Math.sin(H.ph * 12.566) * .012 * H.v; H.G.rotation.x = Math.sin(H.ph * 12.566 + 1) * .008 * H.v;
    for (const l of H.legs) { const u = (H.ph + l.ph) % 1, st = .62, k = Math.min(1, H.v * 1.2); let a, b; if (u < st) { a = lerp(-.33, .31, u / st); b = 0; } else { const s = (u - st) / (1 - st), e = s * s * (3 - 2 * s); a = lerp(.31, -.33, e); b = Math.sin(s * Math.PI) * (l.k === 'f' ? .85 : .55); } l.U.rotation.x = a * k; l.S.rotation.x = b * k + (l.k === 'b' ? -a * .22 * k : 0); }
    // the sledge is pulled along by its ring and slides after it
    A.set(p.x - fx * 2.15, 0, p.z - fz * 2.15); B.copy(H.tail).sub(A).setY(0); if (B.lengthSq() < 1e-4) B.set(-fx, 0, -fz); B.setLength(2.0); H.tail.copy(A).add(B); H.sled.position.set(A.x, groundH(A.x, A.z) + .30, A.z); H.sled.rotation.y = Math.atan2(-B.x, -B.z); const hx = p.x - fx * 1.27, hz = p.z - fz * 1.27, hy = p.y + .62; H.rope.position.set(hx, hy, hz); B.set(A.x - hx, H.sled.position.y - hy, A.z - hz); H.rope.scale.y = B.length(); H.rope.quaternion.setFromUnitVectors(UP, B.normalize());
    const m = H.man, ax = p.x + fx * 1.25 + fz * .78, az = p.z + fz * 1.25 - fx * .78, go = m.go(ax, az, dt, Math.max(.35, H.v * 1.25)); m.g.position.y = groundH(m.g.position.x, m.g.position.z); if (H.v < .15) m.face(H.G.rotation.y, dt); m.update(dt, H.v > .15 && !go ? 'walk' : H.v > .15 ? 'walk' : 'idle', null, (q, h) => h.ik(q, 'R', -.42, h.H * .66, .18, -1, -.5, -.2)); H.sol.x = p.x + fx * .4; H.sol.z = p.z + fz * .4; H.sol2.x = A.x - Math.sin(H.sled.rotation.y) * 1.1; H.sol2.z = A.z - Math.cos(H.sled.rotation.y) * 1.1;
    for (const h of g.world.harbour.all) { if (!h.way) continue; const e = h.g.position; for (const o of [H.sol, H.sol2]) { const X = e.x - o.x, Z = e.z - o.z, d = Math.hypot(X, Z), r = o.r + .38; if (d < r && d > .01) { e.x = o.x + X / d * r; e.z = o.z + Z / d * r; } } } // people step aside for the horse
  }

  // ----- the dog: trots about, and walks along with you for a while -----
  function makeDog() { if (!g.has('dog')) return; const G = new THREE.Group(); G.rotation.order = 'YXZ'; putIn(g, G, 'dog', 0, 0, 0); const legs = [['dog_leg', .05, .13, 0], ['dog_leg', -.05, .13, .5], ['dog_leg_b', .05, -.20, .5], ['dog_leg_b', -.05, -.20, 0]].map(([n, x, z, ph]) => { const l = new THREE.Group(); putIn(g, l, n, 0, 0, 0); l.position.set(x, .234, z); if (x < 0) l.scale.x = -1; l.traverse(q => { q.castShadow = false; }); G.add(l); return { l, ph }; }); G.position.copy(at(-12.5, 7)); root.add(G); dog = { G, legs, v: 0, ph: 0, to: null, wait: 2, pal: 0, tired: 0 }; }
  function trot(dt) {
    const D = dog, p = D.G.position, you = g.mode === 'land' && !P.swim, dy = you ? Math.hypot(P.x - p.x, P.z - p.z) : 99; D.tired = Math.max(0, D.tired - dt); if (!D.pal && dy < 6 && !D.tired) { D.pal = rand(20, 40); } if (D.pal) { D.pal = Math.max(0, D.pal - dt); if (dy > 24) D.pal = 0; if (!D.pal) D.tired = rand(25, 60); }
    let tx, tz, v = 0; if (D.pal) { const yaw = g.view.yaw, s = Math.sin(yaw), c = Math.cos(yaw); tx = P.x - s * .9 + c * 1.15; tz = P.z - c * .9 - s * 1.15; const d = Math.hypot(tx - p.x, tz - p.z); v = d > .7 ? clamp(d * 1.1, .8, 5.4) : 0; } else { D.wait -= dt; if (D.wait < 0 && !D.to) D.to = at(rand(-20.5, -8.6), rand(-28, 40)); if (D.to) { tx = D.to.x; tz = D.to.z; if (Math.hypot(tx - p.x, tz - p.z) < .5) { D.to = null; D.wait = rand(3, 11); } else v = 1.5; } }
    D.dodge = (D.dodge || 0) - dt; if (v) { const w = Math.atan2(tx - p.x, tz - p.z) + (D.dodge > 0 ? D.side * 1.25 : 0), q = wrap(w - D.G.rotation.y); D.G.rotation.y += clamp(q, -dt * 5, dt * 5); if (Math.abs(q) > 1.4) v *= .35; } else if (dy < 3) D.G.rotation.y += clamp(wrap(Math.atan2(P.x - p.x, P.z - p.z) - D.G.rotation.y), -dt * 3, dt * 3);
    D.v = lerp(D.v, v, Math.min(1, dt * 6)); let nx = p.x + Math.sin(D.G.rotation.y) * D.v * dt, nz = p.z + Math.cos(D.G.rotation.y) * D.v * dt; for (const s of g.solids) { const X = nx - s.x, Z = nz - s.z, r = s.r + .25, d = X * X + Z * Z; if (d < r * r && d > 1e-6) { const k = r / Math.sqrt(d); nx = s.x + X * k; nz = s.z + Z * k; if (v && D.dodge < .25) { if (D.dodge < -1.2) D.side = X * Math.cos(D.G.rotation.y) - Z * Math.sin(D.G.rotation.y) >= 0 ? 1 : -1; D.dodge = .7; } if (D.to && Math.random() < dt * .4) D.to = null; } } p.x = nx; p.z = nz; const gy = groundH(p.x, p.z); if (gy < 1.2) { D.to = at(-12, 6); D.pal = 0; D.tired = 20; } p.y = gy; D.ph += D.v * dt / (D.v > 2.6 ? .95 : .62);
    const k = clamp(D.v, 0, 1), run = D.v > 2.8; for (const { l, ph } of D.legs) l.rotation.x = Math.sin((D.ph + (run ? (l.position.z > 0 ? .1 : .55) : ph)) * 6.283) * (run ? .75 : .46) * k; p.y += Math.abs(Math.sin(D.ph * 6.283)) * .018 * k; const wag = (D.pal && D.v < .4 ? 1 : .25) * Math.sin(env.t * 17) * .05; D.G.rotation.z = wag * .5; D.G.rotation.x = run ? Math.sin(D.ph * 6.283) * .07 : 0;
  }

  // ----- pigeons -----
  function makeBirds() {
    if (!g.has('pigeon')) return; const n = many ? 12 : 6, src = k => { let m = null; g.model(k).traverse(q => { if (q.isMesh) m = q; }); return m; }, b = src('pigeon'), w = src('pigeon_wing'); if (!b || !w) return; const make = m => { const o = new THREE.InstancedMesh(m.geometry, m.material, n); o.frustumCulled = false; o.castShadow = true; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); root.add(o); return o; }; b.updateWorldMatrix(true, false); w.updateWorldMatrix(true, false);
    birds = { body: make(b), L: make(w), R: make(w), mb: b.matrixWorld.clone(), mw: w.matrixWorld.clone(), spot: 0, l: Array.from({ length: n }, (_, i) => ({ p: at(PERCH[0][0] + Math.sin(i * 2.4) * (.6 + i * .16), PERCH[0][1] + Math.cos(i * 2.4) * (.6 + i * .16)), yaw: i * 1.7, s: i, fly: 0, peck: 0 })) };
  }
  const M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, 'YXZ'), S1 = new THREE.Vector3(1, 1, 1), S0 = new THREE.Vector3(1, 1, 1);
  function flock(dt) {
    const F = birds, scare = [g.mode === 'land' ? [P.x, P.z, 3.4] : null, horse && horse.v > .3 ? [horse.G.position.x, horse.G.position.z, 2.6] : null, dog && dog.v > .6 ? [dog.G.position.x, dog.G.position.z, 2.2] : null].filter(Boolean); if (F.l.some(b => !b.fly && scare.some(([x, z, r]) => Math.hypot(b.p.x - x, b.p.z - z) < r))) { F.spot = (F.spot + 1) % PERCH.length; let heard = false; for (const b of F.l) if (!b.fly) { b.fly = .001; b.wait = Math.random() * .35; b.from = b.p.clone(); const a = Math.random() * 6.28, r = Math.sqrt(Math.random()) * 2.4; b.to = at(PERCH[F.spot][0] + Math.cos(a) * r, PERCH[F.spot][1] + Math.sin(a) * r); b.T = rand(4.6, 6.4); b.h = rand(5, 9); b.side = rand(-7, 7); heard = true; } if (heard) flutter(); }
    F.l.forEach((b, i) => { let flap = 0, pitch = 0; if (b.fly) { if (b.wait > 0) b.wait -= dt; else b.fly += dt; const u = clamp(b.fly / b.T, 0, 1), e = u * u * (3 - 2 * u), dx = b.to.x - b.from.x, dz = b.to.z - b.from.z, L = Math.hypot(dx, dz) || 1, ox = b.p.x, oy = b.p.y, oz = b.p.z, s = Math.sin(u * Math.PI); b.p.set(lerp(b.from.x, b.to.x, e) + dz / L * s * b.side, lerp(b.from.y, b.to.y, e) + Math.pow(s, .8) * b.h, lerp(b.from.z, b.to.z, e) - dx / L * s * b.side); if (u > .01) { b.yaw = Math.atan2(b.p.x - ox, b.p.z - oz); pitch = clamp(-(b.p.y - oy) / Math.max(dt, .004) * .10, -.7, .5); } flap = u > .01 && u < 1 ? 1 : 0; if (u >= 1) b.fly = 0; } else { b.peck = (b.peck + dt * (.7 + (b.s % 3) * .2)) % 3; pitch = b.peck < .5 ? Math.sin(b.peck * 6.28) ** 2 * .75 : 0; if (Math.random() < dt * .35) b.turn = rand(-1.6, 1.6); if (b.turn) { const q = clamp(b.turn, -dt * 4, dt * 4); b.yaw += q; b.turn -= q; b.p.x += Math.sin(b.yaw) * dt * .22; b.p.z += Math.cos(b.yaw) * dt * .22; if (Math.abs(b.turn) < .02) b.turn = 0; } }
      Q.setFromEuler(E.set(pitch, b.yaw, 0)); M.compose(b.p, Q, S1); F.body.setMatrixAt(i, M2.multiplyMatrices(M, F.mb)); const a = flap ? Math.sin(env.t * 46 + b.s) * .95 + .25 : 0, k = flap ? 1 : .001; for (const [o, sx] of [[F.L, 1], [F.R, -1]]) { Q.setFromEuler(E.set(0, 0, a)); M2.compose(A.set(.04, .145, .03), Q, S0.set(k, k, k)); if (sx < 0) M2.premultiply(new THREE.Matrix4().makeScale(-1, 1, 1)); o.setMatrixAt(i, M2.premultiply(M).multiply(F.mw)); } }); for (const o of [F.body, F.L, F.R]) o.instanceMatrix.needsUpdate = true;
  }
  /** The clatter of a flock that takes off. */
  function flutter() { const q = g.snd.bus(); if (!q) return; const { A: C, out, noise } = q, n = C.currentTime; for (let i = 0; i < 26; i++) { const s = C.createBufferSource(), f = C.createBiquadFilter(), v = C.createGain(), t0 = n + i * .045 + Math.random() * .03; s.buffer = noise; f.type = 'bandpass'; f.frequency.value = rand(900, 2400); f.Q.value = 1.2; v.gain.setValueAtTime(0, t0); v.gain.linearRampToValueAtTime(.20 * (1 - i / 30), t0 + .008); v.gain.exponentialRampToValueAtTime(.0005, t0 + .055); s.connect(f); f.connect(v); v.connect(out); s.start(t0, Math.random()); s.stop(t0 + .08); } }

  // ----- a boat on its way through the canal -----
  function makeBoat() {
    const G = g.model('boat'); root.add(G); const h = new Human('sailor1', { coat: '#7b3a26', seed: .72, look: 2 }); h.g.position.set(0, .10, .12); h.g.rotation.y = Math.PI; G.add(h.g); const wood = new THREE.MeshStandardMaterial({ color: '#8a7150', roughness: .85 });
    const oars = [1, -1].map(s => { const o = new THREE.Group(), a = new THREE.Mesh(new THREE.CylinderGeometry(.024, .022, 2.2, 7).rotateZ(-Math.PI / 2).translate(.44, 0, 0), wood), b = new THREE.Mesh(new THREE.BoxGeometry(.56, .13, .016).translate(1.74, 0, 0), wood); a.castShadow = b.castShadow = true; o.add(a, b); o.position.set(s * .73, .80, -.30); G.add(o); return { o, s, hand: new THREE.Vector3(), way: new THREE.Vector3() }; });
    boat = { G, h, b: -100, dir: 1, oars, turn: new THREE.Quaternion(), X: new THREE.Vector3(1, 0, 0) };
  }
  function float(dt) {
    const o = boat; o.b += o.dir * dt * 1.05; if (Math.abs(o.b) > 108) { o.dir = -Math.sign(o.b); } const q = at(-58.6 + o.dir, o.b), r = yawTo(-60, o.b, -60, o.b + o.dir); o.G.rotation.y += clamp(wrap(r - o.G.rotation.y), -dt * .7, dt * .7); o.G.position.set(q.x, -.12 + Math.sin(env.t * .9) * .03, q.z); o.G.rotation.z = Math.sin(env.t * .8) * .02;
    // he pulls with the blades in the water, then pushes the handles down and away from him
    const pull = Math.sin(env.t * 1.9), wet = Math.cos(env.t * 1.9); for (const e of o.oars) { e.hand.set(e.s * .17, .96 + .06 * wet, -.30 + .22 * pull); e.way.copy(e.o.position).sub(e.hand).normalize(); e.o.quaternion.setFromUnitVectors(o.X, e.way).multiply(o.turn.setFromAxisAngle(o.X, (.5 - .5 * clamp(wet * 3, -1, 1)) * 1.35)); }
    o.h.update(dt, 'sit', null, (p, h) => { p.y = -h.H * .245; p.spine = [.14 - pull * .26, 0, 0]; p.chest = [.04 - pull * .10, 0, 0]; for (const e of o.oars) h.hold(p, e.s > 0 ? 'R' : 'L', new THREE.Vector3(-e.hand.x, e.hand.y - .10, .12 - e.hand.z), new THREE.Vector3(e.way.x, -e.way.y, e.way.z), -e.s * .6, -1, -.2); });
  }

  async function build() { on = true; root = new THREE.Group(); g.scene.add(root); await loadHome(g); people(); watchman(); makeHorse(); makeDog(); makeBirds(); if (many) makeBoat(); const c = at(-6.0, 37.0); const cat = putIn(g, root, 'cat', c.x, c.y + .84, c.z, yawTo(-6, 37, -14, 28)); if (cat) cat.userData.still = 1; for (const [n, a, b, ry, s] of [['basket_bread', -18.1, 17.2, .4, .9], ['barrow', -21.6, 22.2, 1.2, 1], ['hoop', -23.45, 13.4, .3, 1], ['basket_fish', -17.9, 11.6, 0, .9]]) { const q = at(a, b); putIn(g, root, n, q.x, q.y, q.z, ry, s); } }
  let shy = 0;
  return {
    on(ev) { if (ev === 'loaded' && !on) build(); },
    update(dt) {
      if (g.inside || !root) return; const c = g.cam.position, d = Math.hypot(c.x - mx, c.z - mz), near = d < 185; root.visible = near;
      // the tower strikes 3, 6, 9 and 12
      const h = Math.floor(env.day * 8); if (h !== hour) { if (hour >= 0 && d < 420) { const n = (h * 3 + 11) % 12 + 1; for (let i = 0; i < n; i++) g.after(i * 1.25, () => sfx.bell(30 + Math.hypot(g.cam.position.x - mx, g.cam.position.z - mz))); } hour = h; }
      if (!near) return; if ((shy -= dt) < 0) { shy = .6; const dark = env.night > .55, wet = env.storm > .45; for (const q of crowd) { const want = q.when === 'day' ? !dark && !wet : q.when === 'night' ? dark : !wet; if (want !== !q.off) { const e = q.g.position, far = Math.hypot(e.x - c.x, e.z - c.z) > 34, back = (e.x - c.x) * Math.sin(g.view.yaw) + (e.z - c.z) * Math.cos(g.view.yaw) < -2; if (far || back || q.off == null) q.off = !want; } } }
      if (horse && d < 130) drive(dt); if (dog && d < 110) { trot(dt); dog.G.visible = Math.hypot(c.x - dog.G.position.x, c.z - dog.G.position.z) < 48; } if (birds && d < 90) flock(dt); if (boat) { boat.G.visible = Math.hypot(c.x - boat.G.position.x, c.z - boat.G.position.z) < 120; float(dt); }
      if (watch && !watch.off && Math.random() < dt * .02 && Math.hypot(watch.g.position.x - c.x, watch.g.position.z - c.z) < 60) rattle();
    },
    get horse() { return horse; }, get dog() { return dog; }, get birds() { return birds; }, get crowd() { return crowd; }, get boat() { return boat; }, HORSE, PERCH, rattle
  };
  function rattle() { const q = g.snd.bus(); if (!q) return; const { A: C, out, noise } = q, n = C.currentTime, d = watch ? Math.hypot(watch.g.position.x - g.cam.position.x, watch.g.position.z - g.cam.position.z) : 10, v = .30 / (1 + d * .06); for (let i = 0; i < 34; i++) { const s = C.createBufferSource(), f = C.createBiquadFilter(), e = C.createGain(), t0 = n + i * .042; s.buffer = noise; f.type = 'bandpass'; f.frequency.value = 1700 + (i % 2) * 500; f.Q.value = 3; e.gain.setValueAtTime(v, t0); e.gain.exponentialRampToValueAtTime(.0005, t0 + .03); s.connect(f); f.connect(e); e.connect(out); s.start(t0, i * .01); s.stop(t0 + .04); } }
};
