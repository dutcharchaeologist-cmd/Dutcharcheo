// Ships. The hull shape is a formula, shared with blender/ship_models.py, so walking and hits match the model.
// Local axes: +z = bow, +x = port, +y = up.
import * as THREE from '../vendor/three.module.min.js';
import { SHIPS, COSMETICS } from './data.js';
import { holeFn } from './voronoi.js';
import { Cloth } from './cloth.js';
import { sailTex, flagTex, sternTex, holeTex } from './art.js';
import { model, mat, clothNormal } from './models.js';

const V3 = (x, y, z) => new THREE.Vector3(x, y, z), C = c => new THREE.Color(c);
const lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };

// Collects coloured shapes into one mesh, which keeps the number of draw calls low.
export class Paint {
  constructor() { this.p = []; this.n = []; this.c = []; this.u = []; }
  add(geo, col, m) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone(); if (m) g.applyMatrix4(m); const k = C(col), p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
    for (let i = 0; i < p.count; i++) { this.p.push(p.getX(i), p.getY(i), p.getZ(i)); this.n.push(n.getX(i), n.getY(i), n.getZ(i)); this.c.push(k.r, k.g, k.b); this.u.push(u ? u.getY(i) * 2 : 0, u ? u.getX(i) * .4 : 0); } return this;
  }
  at(geo, col, x, y, z, rx = 0, ry = 0, rz = 0, s = 1) { const m = new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), typeof s === 'number' ? V3(s, s, s) : V3(...s)); return this.add(geo, col, m); }
  box(w, h, d, col, ...a) { return this.at(new THREE.BoxGeometry(w, h, d), col, ...a); }
  cyl(r1, r2, h, col, ...a) { return this.at(new THREE.CylinderGeometry(r1, r2, h, 10), col, ...a); }
  ball(r, col, ...a) { return this.at(new THREE.SphereGeometry(r, 10, 8), col, ...a); }
  rod(a, b, r, col, r2 = r) { const d = b.clone().sub(a), l = d.length(); return this.add(new THREE.CylinderGeometry(r2, r, l, 7), col, new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(.5), new THREE.Quaternion().setFromUnitVectors(V3(0, 1, 0), d.normalize()), V3(1, 1, 1))); }
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); return g; }
  mesh(shadow = true) { const m = new THREE.Mesh(this.geometry(), PAINT); m.castShadow = shadow; m.receiveShadow = true; return m; }
}
export const PAINT = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: .95 });

// ---------- hull shape: used for the model, for walking on deck and for hit tests ----------
export function hullOf(type) {
  const d = SHIPS[type], Z = d.zones;
  const deckAt = z => { for (const q of Z) if (z < q.z1) return q.y; return Z[Z.length - 1].y; };
  const smoothDeck = z => { let y = Z[0].y; for (let i = 1; i < Z.length; i++) y = lerp(y, Z[i].y, ss((z - Z[i].z0 + 1.1) / 2.2)); return y; };
  const sheer = u => smoothDeck((u - .5) * d.L) + d.bul + .5 * Math.pow(clamp((u - .72) / .28, 0, 1), 2) * d.bul + .35 * Math.pow(clamp((.3 - u) / .3, 0, 1), 2) * d.bul;
  const plan = u => d.B / 2 * (u < .42 ? lerp(d.sternW, 1, ss(u / .42)) : 1) * (u > .52 ? Math.pow(Math.max(0, 1 - Math.pow((u - .52) / .48, 2.7)), .6) : 1);
  const pt = (u, y) => {
    const S = sheer(u), k = -d.draft, v = clamp((y - k) / (S - k), 0, 1), vm = (d.draft + .35) / (S + d.draft), stern = ss((.3 - u) / .3), bow = ss((u - .62) / .38);
    let w; if (v < vm) w = Math.pow(Math.sin(v / vm * Math.PI / 2), lerp(.5, 1.5, stern) + bow * .55); else w = 1 - lerp(.13, .24, stern) * Math.pow((v - vm) / (1 - vm), 1.5);
    return V3(plan(u) * w, y, (u - .5) * d.L - Math.pow(1 - v, 1.9) * d.L * .13 * bow - y * .1 * stern + stern * .0);
  };
  // half width of the hull at local z and height y (uses the station at deck level)
  const half = (z, y) => pt(clamp(z / d.L + .5, 0, 1), y).x;
  const mainZ = Z.find(q => q.z1 > 0 && q.z0 < 0) || Z[1], ramps = [];
  for (let i = 1; i < Z.length; i++) { const a = Z[i - 1], b = Z[i], dh = a.y - b.y, len = Math.abs(dh) * .95 + .3, zc = b.z0; const x = half(zc, Math.max(a.y, b.y)) * .56; for (const s of [-1, 1]) ramps.push(dh > 0 ? { x: s * x, z0: zc, z1: zc + len, y0: a.y, y1: b.y } : { x: s * x, z0: zc - len, z1: zc, y0: a.y, y1: b.y }); }
  const RW = type === 'jacht' ? .42 : .55;
  const walk = (x, z) => { for (const r of ramps) if (Math.abs(x - r.x) < RW && z >= r.z0 - .01 && z <= r.z1 + .01) return lerp(r.y0, r.y1, (z - r.z0) / (r.z1 - r.z0)); return deckAt(z); };
  return { d, deckAt, sheer, pt, half, ramps, RW, walk, mainY: mainZ.y, main: mainZ };
}

function grid(rows, cols, fn, uv) { // fn(i,j) -> Vector3
  const p = [], t = [], ix = []; for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) { const v = fn(i / cols, j / rows); p.push(v.x, v.y, v.z); const q = uv ? uv(i / cols, j / rows, v) : [i / cols, 1 - j / rows]; t.push(q[0], q[1]); }
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const a = j * (cols + 1) + i, b = a + cols + 1; ix.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(t, 2)); g.setIndex(ix); g.computeVertexNormals(); return g;
}
const flagU = { value: 0 };
export const tickFlags = t => { flagU.value = t; };
function flagMat(map) {
  const m = new THREE.MeshLambertMaterial({ map, side: THREE.DoubleSide, emissive: '#fff', emissiveMap: map, emissiveIntensity: .32 }); m.onBeforeCompile = s => { s.uniforms.uT = flagU; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position; float q=uv.x; transformed.x+=sin(q*7.-uT*6.)*.13*q*length(vec2(position.z,.3)); transformed.y+=sin(q*4.-uT*4.)*.05*q-q*q*.12;'); }; return m;
}

// linen lets light through: seen against the sun a sail glows
const THROUGH = `#include <lights_fragment_end>
#if NUM_DIR_LIGHTS > 0
reflectedLight.directDiffuse+=directionalLights[0].color*diffuseColor.rgb*RECIPROCAL_PI*vec3(.58,.50,.38)*max(dot(-normal,directionalLights[0].direction),0.);
#endif`;
let WEAVE; const weave = () => WEAVE ||= (() => { const t = clothNormal().clone(); t.repeat.set(5, 5); t.needsUpdate = true; return t; })();
// shot holes in the sails: more and bigger as uTear goes from 0 to 1
const TORN = `#include <map_fragment>
vec2 tq=vMapUv*vec2(4.,5.), ti=floor(tq), tf=fract(tq)-.5; float th=fract(sin(dot(ti,vec2(12.98,78.23)))*43758.5), tr=(uTear*1.25-th)*.40; tf+=(vec2(fract(th*17.),fract(th*31.))-.5)*.4;
if(tr>0.){ float ta=th*6.28, tw=atan(tf.y,tf.x); vec2 tg=mat2(cos(ta),-sin(ta),sin(ta),cos(ta))*tf; float td=length(tg*vec2(1.5,.75))+.035*sin(tw*2.+th*20.)+.022*sin(tw*5.+th*50.)+.010*sin(tw*13.+th*9.); if(td<tr) discard; diffuseColor.rgb*=mix(.42,1.,smoothstep(tr,tr+.06,td)); }`;
const HULL = new Set(['oak', 'bottom', 'dark', 'paint', 'gold', 'inner', 'red', 'white']);
// Holes in the hull: the same Voronoi cells as the splinters that fly off. Above deck you look through them, below it is dark inside.
function breakable(base, U) {
  const m = base.clone(), first = base.onBeforeCompile; m.onBeforeCompile = s => { first?.(s); Object.assign(s.uniforms, U); s.vertexShader = 'uniform mat4 uInv; varying vec3 vShip;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvShip=(uInv*modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = `uniform vec4 uHo[12]; uniform float uDeck,uSide; varying vec3 vShip; ${holeFn}\n` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      if(abs(vShip.x)>uSide) for(int i=0;i<12;i++){ vec4 h=uHo[i]; if(h.z==0.||h.z*vShip.x<0.) continue; h.z=abs(h.z); vec2 c=hole(vShip.zy,h); float far=distance(vShip.zy,h.xy)/h.z;
        if(c.x>0.){ if(vShip.y>uDeck) discard; diffuseColor.rgb*=.035+.10*smoothstep(.06,.0,c.y)*step(.6,far); } else if(far<2.1){ float q=1.-smoothstep(.0,.030,c.y); diffuseColor.rgb*=1.-.75*q*smoothstep(2.1,1.2,far); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.42,.27,.15),smoothstep(1.55,1.0,far)*.55*(1.-q)); } }`); };
  const key = base.customProgramCacheKey(); m.customProgramCacheKey = () => 'broken' + key; return m;
}
/** Puts a ship together: the Blender model plus everything that moves (sails, yards, flags, guns, crew). */
export function buildShip(type, look, foe = false, cloth = false) {
  const H = hullOf(type), { d, sheer, half } = H, Lh = d.L / 2, group = new THREE.Group(), body = new THREE.Group(); group.add(body);
  const zeven = type === 'spiegel' && !foe && ['amsterdam', 'provinces'].includes(look.stern); // the big ship is built after De Zeven Provincien
  const pc = foe ? ['#2c2523', '#8a3a28'] : type === 'spiegel' && look.paint === 'green' ? ['#24425f', '#d8a53a'] : COSMETICS.paint.find(p => p.id === look.paint).c, [col, gold] = pc, delft = look.paint === 'delft' && !foe, k = d.B / 10, my = H.mainY;
  const sternM = new THREE.MeshStandardMaterial({ map: sternTex(foe ? 'sun' : look.stern, pc), roughness: .55, vertexColors: true, emissive: '#fff', emissiveMap: sternTex(foe ? 'sun' : look.stern, pc), emissiveIntensity: .08 });
  const skin = { paint: mat('paint', col), gold: gold === '#e9dcb8' || gold === '#fff1e0' ? mat('white', gold) : delft ? mat('paint', '#2a5fc0') : mat('gold', gold), stern: sternM };
  if (delft) Object.assign(skin, { oak: mat('oak', '#e9eef2'), dark: mat('dark', '#1f4fa3'), inner: mat('inner', '#dfe6ec'), red: mat('red', '#1f4fa3') }); if (foe) Object.assign(skin, { oak: mat('oak', '#8a5d3a'), inner: mat('inner', '#6b3a28') });
  const hull = model(type, skin), hurt = { uHo: { value: Array.from({ length: 12 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uInv: { value: new THREE.Matrix4() }, uDeck: { value: my + .16 }, uSide: { value: d.B * .26 } }, own = new Map();
  hull.traverse(m => { if (!m.isMesh) return; if (m.userData.mat === 'zp_spiegel') m.visible = type === 'spiegel' && zeven; if (m.userData.mat === 'stern' && zeven) m.visible = false; m.layers.enable(2); if (!HULL.has(m.userData.mat)) return; const b = m.material; if (!own.has(b)) own.set(b, breakable(b, hurt)); m.material = own.get(b); }); body.add(hull);

  // ----- cannon -----
  const cannons = []; for (const z of d.gunZ) for (const s of [1, -1]) { const hx = half(z, my + .55), c = model('cannon'), piv = new THREE.Group(); c.scale.setScalar(type === 'jacht' ? .82 : 1); piv.position.set(s * (hx - (type === 'jacht' ? .78 : .9)), my, z); piv.rotation.y = s * Math.PI / 2; piv.add(c); body.add(piv); cannons.push({ side: s, x: piv.position.x, y: my, z, mesh: c, piv, load: 0, kick: 0 }); }

  // ----- things you can work with -----
  const helmZ = type === 'jacht' ? -5.4 : type === 'snauw' ? -8.4 : -9.2, helmY = H.deckAt(helmZ), ws = type === 'jacht' ? .86 : 1, stand = model('wheelstand'), tm = model('wheel'); stand.scale.setScalar(ws); tm.scale.setScalar(ws); stand.position.set(0, helmY, helmZ + .5); tm.position.set(0, helmY + 1.02 * ws, helmZ + .5); body.add(stand, tm);
  const capZ = type === 'jacht' ? 4.6 : type === 'snauw' ? 7.6 : 10.8, capY = H.deckAt(capZ), cap = model('capstan'); cap.position.set(0, capY, capZ); if (type === 'jacht') cap.scale.setScalar(.8); body.add(cap);
  const pumpZ = type === 'jacht' ? -.9 : type === 'snauw' ? -2.2 : -3, pumpX = type === 'jacht' ? -.95 : -1.3, lever = model('lever'); lever.position.set(pumpX, my + 1.22, pumpZ); body.add(lever);

  // ----- sails and yards -----
  SPAR ||= mat('spar'); const sails = [], braces = [], flags = [], spar = (list) => { const p = new Paint(); list.forEach(a => p.rod(...a)); const m = p.mesh(); m.material = SPAR; return m; };
  const sid = foe ? 'foe' : look.sail, sm = e => new THREE.MeshStandardMaterial({ map: sailTex(sid, e), side: THREE.DoubleSide, roughness: .93, metalness: 0, normalMap: weave(), normalScale: new THREE.Vector2(.55, .55), emissive: '#fff', emissiveMap: sailTex(sid, e), emissiveIntensity: .06 }), tear = { value: 0 }, torn = m => { m.onBeforeCompile = s => { s.uniforms.uTear = tear; s.fragmentShader = 'uniform float uTear;\n' + s.fragmentShader.replace('#include <map_fragment>', TORN).replace('#include <lights_fragment_end>', THROUGH); }; return m; }, mE = torn(sm(true)), mP = torn(sm(false));
  const mast = (z, hgt, rk = 0) => { const y = H.deckAt(z) - .5; return { z, y, top: V3(0, y + hgt, z - hgt * rk), at: q => V3(0, y + hgt * q, z - hgt * rk * q) }; };
  const square = (m, q, wt, wb, h, e) => { const p = m.at(q), b = new THREE.Group(); b.position.copy(p); b.position.z += .28 * k + .14; b.add(spar([1, -1].map(s => [V3(s * (wt / 2 + .5), 0, 0), V3(0, .05, 0), .05 * k + .03, '#fff', .115 * k + .035])));
    const g = grid(12, 14, (i, j) => { const x = (i * 2 - 1), w = lerp(wt, wb, j) / 2, arc = j * (1 - x * x) * .07; return V3(-x * w, -(j - arc) * h, (1 - Math.pow(Math.abs(x), 2.2)) * Math.sin(Math.min(1, j * 1.08) * Math.PI * .86 + .12) + .025 * Math.sin(i * 56) * (1 - j)); }); const s = new THREE.Mesh(g, e ? mE : mP); s.position.z = .12; s.castShadow = s.receiveShadow = true; b.add(s);
    const pts = []; for (const x of [1, -1]) pts.push(0, 1.6 * k + 1, -.1, x * wt * .46, 0, 0, 0, 1.6 * k + 1, -.1, x * wt * .24, 0, 0); b.add(lines(pts)); body.add(b); sails.push({ m: s, b: h * .2, sq: true }); braces.push({ g: b, k: 1 }); return b; };
  const fore = (o, a, e2, t2, bl, e) => { const b = new THREE.Group(); b.position.copy(o); const g = grid(12, 12, (i, j) => { const y0 = lerp(a[0][0], a[1][0], i), z0 = lerp(a[0][1], a[1][1], i), y1 = lerp(a[3][0], a[2][0], i), z1 = lerp(a[3][1], a[2][1], i); return V3(Math.sin(i * Math.PI * .9 + .1) * Math.sin(j * Math.PI * .8 + .25), lerp(y0, y1, j), lerp(z0, z1, j)); }); const s = new THREE.Mesh(g, e ? mE : mP); s.castShadow = s.receiveShadow = true; b.add(s); body.add(b); sails.push({ m: s, b: bl, sq: false, top: a[0][0] }); braces.push({ g: b, k: e2, fa: true, jib: t2 }); return b; };
  const flag = (id, x, y, z, w, h) => { const g = new THREE.PlaneGeometry(w, h, 18, 5); g.rotateY(Math.PI / 2); g.translate(0, 0, -w / 2); const m = new THREE.Mesh(g, flagMat(flagTex(id))), piv = new THREE.Group(); m.castShadow = true; piv.position.set(x, y, z); piv.add(m); body.add(piv); flags.push(piv); };
  const fid = foe ? 'burgundy' : look.flag, S0 = sheer(0), ta = d.taff, rake0 = -Lh - S0 * .1 - .04; let top;
  if (type === 'jacht') {
    const m = mast(.9, 13.2); top = m.top; const o = V3(0, m.at(.2).y, m.z - .22), H1 = 7.0; fore(o, [[H1, 0], [H1 + 2.9, -4.4], [.25, -5.9], [0, 0]], 1, 0, 1.0, true).add(spar([[V3(0, 0, 0), V3(0, .25, -6.1), .08, '#fff'], [V3(0, H1, 0), V3(0, H1 + 3.0, -4.6), .07, '#fff', .045]]));
    const bs = V3(0, sheer(1) + 1.0, Lh + 3.4), f = m.at(.80); fore(V3(0, 0, 0), [[f.y, f.z + .2], [f.y, f.z + .25], [sheer(.9) + .7, 2.2], [bs.y + .15, bs.z - .2]], .15, 1, .8, false);
    flag(fid, 0, m.top.y - .75, m.top.z, 2.6, 1.3); flag(fid, 0, S0 + ta + 1.55, rake0 - .5, 2.4, 1.6);
  } else if (type === 'snauw') {
    const a = mast(6.3, 17.5), b = mast(-2.6, 19.5, .015); top = b.top; for (const [m, w] of [[a, .92], [b, 1]]) { square(m, .52, 8.8 * w, 9.4 * w, 6.4, m === b); square(m, .83, 6.2 * w, 8.6 * w, 5.0, m === a); }
    const o = V3(0, b.at(.16).y, b.z - .3); fore(o, [[5.2, -.1], [7.2, -4.4], [1.3, -5.6], [.8, -.1]], 1, 0, .9, false).add(spar([[V3(0, 5.2, 0), V3(0, 7.3, -4.6), .07, '#fff', .045]]));
    const bs = V3(0, sheer(1) + 2.2, Lh + 6), f = a.at(.72); fore(V3(0, 0, 0), [[f.y, f.z + .3], [f.y, f.z + .35], [sheer(.93) + 1.2, Lh - 2.6], [bs.y - .2, bs.z - .8]], .12, 1, 1, false);
    flag(fid, 0, b.top.y - .85, b.top.z, 3.6, 1.6); flag(fid, 0, S0 + ta + 2.25, rake0 - .7, 3.4, 2.2);
  } else {
    const a = mast(11, 24), b = mast(-.6, 27.5, .01), c = mast(-11.3, 17.5, .03); top = b.top;
    for (const [m, w] of [[a, .9], [b, 1]]) { square(m, .46, 13 * w, 13.6 * w, 8.2, m === b); square(m, .765, 9.4 * w, 12.4 * w, 7.4, m === a); square(m, .95, 5.6 * w, 8.4 * w, 4.0, false); }
    square(c, .88, 5.2, 6.6, 4.4, false); const o = V3(0, c.at(.1).y, c.z - .3); fore(o, [[4.0, 3.4], [10.5, -4.6], [1.3, -5.4], [2.6, 1.6]], 1, 0, 1.1, false).add(spar([[V3(0, 2.6, 4.9), V3(0, 11.2, -5.5), .1, '#fff', .05]])); square({ at: () => V3(0, sheer(1) + 2.3, Lh + 5.2) }, 0, 7, 7.4, 3.6, false);
    flag(fid, 0, b.top.y - 1.05, b.top.z, 5.2, 2.0); flag(fid, 0, a.top.y - .75, a.top.z, 3.4, 1.4); flag(fid, 0, S0 + ta + 3.0, rake0 - 1, 6.6, 4.2); const sp = V3(0, sheer(1) - .8, Lh - 2.5).lerp(V3(0, sheer(1) + 4.6, Lh + 9.5), .90); flag(foe ? 'burgundy' : 'jack', 0, sp.y + 3.55, sp.z - .2, 2.3, 1.4); flag(foe ? 'burgundy' : 'jack', 0, c.top.y - .7, c.top.z, 2.8, 1.1);
  }

  // ----- cloth: sails and flags become nets of points that the wind can push -----
  if (cloth) {
    for (const a of sails) { const g = a.m.geometry, p = g.attributes.position; for (let i = 0; i < p.count; i++) a.sq ? p.setZ(i, p.getZ(i) * .10) : p.setX(i, p.getX(i) * .02); a.m.scale.set(1, 1, 1); a.cl = new Cloth(g, 14, 12, a.sq ? (i, j) => j === 0 || (j === 12 && (i === 0 || i === 14)) : (i, j) => i === 0 || j === 0 || (i === 12 && j === 12), { slack: a.sq ? .035 : .022, push: 1.5, drag: .965, heavy: .7, rounds: 5 }); if (!a.sq) { a.cl = new Cloth(g, 12, 12, (i, j) => i === 0 || j === 0 || (i === 12 && j === 12), { slack: .022, push: 1.5, drag: .965, heavy: .7, rounds: 5 }); } a.m.frustumCulled = false; }
    for (const f of flags) { const m = f.children[0]; m.material = new THREE.MeshStandardMaterial({ map: m.material.map, side: THREE.DoubleSide, roughness: .9, normalMap: weave(), normalScale: new THREE.Vector2(.4, .4), emissive: '#fff', emissiveMap: m.material.map, emissiveIntensity: .05 }); m.material.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', THROUGH); }; m.frustumCulled = false; f.cl = new Cloth(m.geometry, 18, 5, i => i === 0, { slack: .004, push: 1.15, drag: .992, heavy: .42, rounds: 4 }); }
  }

  // ----- leaks: spots on the inside of the bulwark -----
  const holes = [], hm = new THREE.MeshBasicMaterial({ map: holeTex(), transparent: true, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  const gap = d.gunZ.length > 1 ? (d.gunZ[1] - d.gunZ[0]) / 2 : 1; for (let i = 0; i < d.holes; i++) { const s = i % 2 ? 1 : -1, z = d.gunZ[(i >> 1) % d.guns] + (i >> 1 >= d.guns ? -gap : gap) * .98, y = my + .42, x = s * (half(z, y) - .32); const m = new THREE.Mesh(new THREE.PlaneGeometry(.95, .8), hm); m.position.set(x, y, z); m.rotation.y = s * Math.PI / 2; m.visible = false; m.renderOrder = 3; body.add(m); holes.push({ x: x - s * .5, y: my, z, side: s, mesh: m, open: false }); }

  return { group, body, H, type, d, sails, braces, flags, cannons, holes, tear, hurt, tm, cap, lever, stern: { material: sternM }, top,
    helm: { x: 0, y: helmY, z: helmZ }, capst: { x: 0, y: capY, z: capZ + (type === 'jacht' ? -1.1 : -1.4) }, pump: { x: pumpX + .1, y: my, z: pumpZ + 1.05 },
    ladder: [1, -1].map(s => ({ x: s * (half(H.main.z0 + .9, my) - .75), y: my, z: H.main.z0 + (type === 'jacht' ? 3.6 : 1.1), side: s })) };
}
let SPAR; const LINE = new THREE.LineBasicMaterial({ color: '#4a3826' });
function lines(p) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); return new THREE.LineSegments(g, LINE); }
