// Dense grass around the camera. The land is divided in cells of 14 m; cells are planted when you come near.
import * as THREE from '../vendor/three.module.min.js';
import { env } from './sea.js';

const C = 14, REACH = 3, PER = 330;
export function makeGrass(scene, cover) {
  const v = [], n = [], c = [], end = []; for (let b = 0; b < 8; b++) { const a = b * 2.4 + .3, r = .02 + (b % 4) * .045, x = Math.cos(a) * r, z = Math.sin(a) * r, l = .22 + (b * 5 % 7) * .045, w = .011 + (b % 3) * .003, k = .05 + (b % 3) * .055, P = (q, s) => [x + Math.cos(a) * k * q * q * 1.7 - s * w * (1 - q * .85) * Math.sin(a), l * q * (1 - q * .1), z + Math.sin(a) * k * q * q * 1.7 + s * w * (1 - q * .85) * Math.cos(a)];
    for (const [q, s] of [[0, 1], [0, -1], [.5, 1], [.5, 1], [0, -1], [.5, -1], [.5, 1], [.5, -1], [1, 0]]) { v.push(...P(q, s)); n.push(Math.cos(a) * .25, 1, Math.sin(a) * .25); const t = (b * 3 % 5) * .02; c.push(.055 + q * .30 + t, .085 + q * .31 + t * .6, .025 + q * .10); end.push(q); } }
  const g = new THREE.BufferGeometry(); for (const [k, a, s] of [['position', v, 3], ['normal', n, 3], ['color', c, 3]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, s));
  const U = { uT: { value: 0 }, uC: { value: new THREE.Vector3() }, uW: { value: new THREE.Vector2() }, uG: { value: 1 } };
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: .82, envMapIntensity: .6 });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = 'uniform float uT,uG; uniform vec3 uC; uniform vec2 uW;\n' + s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed=position; vec4 ip=modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.); float dd=distance(ip.xz,uC.xz); transformed*=smoothstep(${(C * REACH).toFixed(1)},${(C * REACH * .66).toFixed(1)},dd);
    float gust=sin(dot(ip.xz,uW)*.22-uT*2.1)*.5+sin(dot(ip.xz,uW)*.6-uT*3.7+ip.x)*.25+.45, bend=gust*uG*position.y*position.y*1.5; transformed.xz+=uW*bend;`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal=vec3(normal);\n#ifdef USE_TANGENT\nvec3 objectTangent=vec3(tangent.xyz);\n#endif'); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(vNormal);'); }; // both sides of a blade catch the light
  const cells = new Map(), root = new THREE.Group(); root.layers.set(1); scene.add(root); const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), s3 = new THREE.Vector3();
  function plant(i, j) { let s = Math.abs(i * 73856093 ^ j * 19349663) % 2147483646 + 1; const r = () => (s = s * 48271 % 2147483647) / 2147483647, list = []; for (let k = 0; k < PER; k++) { const x = (i + r()) * C, z = (j + r()) * C, [y, a] = cover(x, z); if (a < .3 || r() > a * 1.15) continue; const z1 = .65 + r() * .75; list.push(M.compose(p.set(x, y - .02, z), Q.setFromAxisAngle(up, r() * 6.28), s3.set(z1 * 1.15, z1 * (.75 + r() * .7), z1 * 1.15)).clone()); }
    if (!list.length) return null; const o = new THREE.InstancedMesh(g, m, list.length); list.forEach((q, k) => o.setMatrixAt(k, q)); o.receiveShadow = true; o.layers.set(1); o.computeBoundingSphere(); root.add(o); return o; }
  return { update(cam) {
    U.uT.value = env.t; U.uC.value.copy(cam); U.uW.value.set(Math.sin(env.windA), Math.cos(env.windA)); U.uG.value = 1 + env.storm * 1.6; const a = Math.floor(cam.x / C), b = Math.floor(cam.z / C); let budget = cam.y < 30 ? 3 : 0, best = null, bd = 99;
    while (budget--) { best = null; bd = 99; for (let i = -REACH; i <= REACH; i++) for (let j = -REACH; j <= REACH; j++) { const d = Math.hypot(i, j); if (d <= REACH + .5 && d < bd && !cells.has((a + i) + ',' + (b + j))) { bd = d; best = [a + i, b + j]; } } if (!best) break; cells.set(best.join(), plant(...best)); }
    for (const [k, o] of cells) { const [i, j] = k.split(',').map(Number), d = Math.hypot(i - a, j - b); if (o) o.visible = d <= REACH + 1; if (d > REACH * 4) { if (o) { root.remove(o); o.dispose(); } cells.delete(k); } }
  } };
}
