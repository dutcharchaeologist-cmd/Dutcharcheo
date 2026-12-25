// Thunderstorms: when they come, the rain, the lightning and the thunder.
// env.storm runs from 0 (fair) to 1 (full storm). Sky, sea, ships and sound all follow that number.
import * as THREE from '../vendor/three.module.min.js';
import { env } from './sea.js';
import { sfx } from './audio.js';

const FIRST = [150, 210], CALM = [270, 480], LAST = [95, 130], RAMP = 18; // seconds of sailing time
const rand = ([a, b]) => a + Math.random() * (b - a);
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

export function makeStorm(scene, quality) {
  let wait = rand(FIRST), left = 0, strike = 5, flash = 0, shown = 0;

  // ----- rain: streaks in a box that travels with the camera, one draw call -----
  const n = quality ? 2600 : 1000, pos = [], end = []; for (let i = 0; i < n; i++) { const p = [Math.random(), Math.random(), Math.random()]; pos.push(...p, ...p); end.push(0, 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('end', new THREE.Float32BufferAttribute(end, 1));
  const U = { uT: { value: 0 }, uC: { value: new THREE.Vector3() }, uW: { value: new THREE.Vector2() }, uA: { value: 0 }, uCol: { value: new THREE.Color() } };
  const rain = new THREE.LineSegments(g, new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false,
    vertexShader: `attribute float end; uniform float uT; uniform vec3 uC; uniform vec2 uW; varying float vA;
      void main(){ vec3 B=vec3(34.,24.,34.), v=vec3(uW.x,-1.,uW.y); float sp=21.+fract(position.x*37.)*6.;
        vec3 p=position*B+v*sp*uT; p=mod(p-uC+B*.5,B)-B*.5; float d=length(p); p+=uC-v*end*(.45+fract(position.z*53.)*.5); vA=(1.-end*.7)*smoothstep(17.,7.,d)*smoothstep(.6,2.2,d); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: 'uniform float uA; uniform vec3 uCol; varying float vA; void main(){ gl_FragColor=vec4(uCol,vA*uA);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }));
  rain.frustumCulled = false; rain.renderOrder = 6; rain.visible = false; rain.layers.set(1); scene.add(rain);

  // ----- lightning bolt: a jagged ribbon with side branches, new shape for every strike -----
  const boltM = new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 5.6, 7), transparent: true, side: THREE.DoubleSide, fog: false, depthWrite: false, blending: THREE.AdditiveBlending });
  const bolt = new THREE.Mesh(new THREE.BufferGeometry(), boltM); bolt.frustumCulled = false; bolt.visible = false; bolt.layers.set(1); scene.add(bolt);
  const look = new THREE.Vector3();
  function draw(cam, R) { // mostly where you are looking
    cam.getWorldDirection(look); const ahead = Math.random() < .7, a = ahead ? Math.atan2(look.x, look.z) + (Math.random() - .5) * 1.3 : Math.random() * 6.283, X = cam.position.x + Math.sin(a) * R, Z = cam.position.z + Math.cos(a) * R, rx = Math.cos(a), rz = -Math.sin(a), v = [];
    const arm = (x, y, dx, steps, w) => { for (let i = 0; i < steps && y > -2; i++) { const x2 = x + dx + (Math.random() - .5) * R * .05, y2 = y - R * (.018 + Math.random() * .022), w2 = w * .95; const q = (o, h, s) => v.push(X + rx * (o + s), h, Z + rz * (o + s)); q(x, y, -w); q(x, y, w); q(x2, y2, -w2); q(x, y, w); q(x2, y2, w2); q(x2, y2, -w2); if (w > R * .0012 && Math.random() < .22) arm(x2, y2, (Math.random() < .5 ? -1 : 1) * R * .024, 5, w * .4); x = x2; y = y2; w = w2; } };
    arm(0, R * .46, 0, 40, R * .0022); bolt.geometry.dispose(); bolt.geometry = new THREE.BufferGeometry(); bolt.geometry.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); env.boltDir.set(Math.sin(a), .22, Math.cos(a)).normalize();
  }

  return {
    get left() { return left; },
    /** Start a storm now, for a number of seconds (used by tests). */
    start(s = rand(LAST)) { left = s; },
    stop() { left = 0; wait = rand(CALM); },
    /** play = the player is sailing or walking, so time counts. Returns 'come' or 'gone' when the weather turns. */
    update(dt, play, cam) {
      let news = null; if (play) { if (left > 0) { left -= dt; if (left <= 0) { left = 0; wait = rand(CALM); news = 'gone'; } } else if ((wait -= dt) <= 0) { left = rand(LAST); news = 'come'; } }
      const want = left > 0 ? 1 : 0; env.storm = Math.min(1, Math.max(0, env.storm + Math.sign(want - env.storm) * Math.min(Math.abs(want - env.storm), dt / RAMP)));
      const s = env.storm, k = Math.max(0, (s - .25) / .75); rain.visible = k > .01;
      if (rain.visible) { U.uT.value = env.t % 1000; U.uC.value.copy(cam.position); U.uW.value.set(Math.sin(env.windA) * .42, Math.cos(env.windA) * .42); U.uA.value = k * .42; U.uCol.value.setScalar(.16 + .55 * (1 - env.night) + env.flash * .5); }
      if (s > .7 && (strike -= dt) < 0) { strike = 5 + Math.random() * 9; const R = 420 + Math.random() * 900; draw(cam, R); flash = 1; shown = .32; setTimeout(() => sfx.thunder(R), R / .34); }
      flash = Math.max(0, flash - dt * 2.6); shown -= dt; bolt.visible = shown > 0; boltM.opacity = Math.min(1, Math.max(0, shown) * 6);
      env.flash = still ? 0 : flash * flash * .85; // one soft flash per strike; none for people who prefer less motion
      return news;
    }
  };
}
