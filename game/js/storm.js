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

  // ----- lightning: fractal. A straight line is broken in the middle, both halves again, seven times over; every break can grow a branch that does the same -----
  const BU = { uAge: { value: 9 }, uFade: { value: 0 } };
  const boltM = new THREE.ShaderMaterial({ uniforms: BU, transparent: true, side: THREE.DoubleSide, fog: false, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute vec3 side; attribute vec4 inf; varying vec2 vE; varying float vS,vW; void main(){ vE=vec2(inf.x,0.); vS=inf.y; vW=inf.z; gl_Position=projectionMatrix*viewMatrix*vec4(position+side*inf.x*inf.w,1.); }',
    fragmentShader: `uniform float uAge,uFade; varying vec2 vE; varying float vS,vW; void main(){ float d=abs(vE.x), tip=uAge*22.; if(vS>tip) discard; // the leader grows down first, then the whole channel lights up
      float core=smoothstep(.16,.05,d), halo=pow(max(0.,1.-d),3.); float front=smoothstep(tip-.10,tip,vS)*step(tip,1.); vec3 c=vec3(9.,10.,13.)*core+vec3(1.1,1.5,3.2)*halo*.55; gl_FragColor=vec4(c*(uFade*vW+front),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
  const bolt = new THREE.Mesh(new THREE.BufferGeometry(), boltM); bolt.frustumCulled = false; bolt.visible = false; bolt.layers.set(1); scene.add(bolt);
  const look = new THREE.Vector3(), V = (x, y, z) => new THREE.Vector3(x, y, z); let age = 9, pulses = [];
  function fractal(a, b, depth, rough, w, s0, s1, out) { // midpoint displacement
    if (!depth) { out.push([a, b, w, s0, s1]); return; } const L = a.distanceTo(b), m = a.clone().lerp(b, .42 + Math.random() * .16), r = () => (Math.random() - .5) * L * rough; m.x += r(); m.y += r() * .45; m.z += r(); const sm = (s0 + s1) / 2;
    if (depth > 2 && depth < 7 && Math.random() < .30 + w * .22) { const d = b.clone().sub(a).multiplyScalar(.55 + Math.random() * .75), t = m.clone().add(d); t.x += (Math.random() - .5) * L * 1.5; t.z += (Math.random() - .5) * L * 1.5; t.y -= L * .1; fractal(m, t, depth - 1, rough * 1.08, w * .42, sm, sm + (s1 - s0) * .7, out); }
    fractal(a, m, depth - 1, rough, w, s0, sm, out); fractal(m, b, depth - 1, rough, w, sm, s1, out);
  }
  function draw(cam, R) { // mostly where you are looking
    cam.getWorldDirection(look); const ahead = Math.random() < .7, a = ahead ? Math.atan2(look.x, look.z) + (Math.random() - .5) * 1.3 : Math.random() * 6.283, X = cam.position.x + Math.sin(a) * R, Z = cam.position.z + Math.cos(a) * R, seg = []; fractal(V(X + (Math.random() - .5) * R * .25, R * .50, Z + (Math.random() - .5) * R * .25), V(X, -1, Z), quality ? 8 : 6, .30, 1, 0, 1, seg);
    const pos = [], side = [], inf = [], dir = V(0, 0, 0), to = V(0, 0, 0); for (const [p, q, w, s0, s1] of seg) { dir.subVectors(q, p); to.subVectors(cam.position, p); const s = dir.clone().cross(to).normalize(), k = R * .0105 * (.30 + .70 * w), put = (v, e, u) => { pos.push(v.x, v.y, v.z); side.push(s.x, s.y, s.z); inf.push(e, u, .25 + .75 * w, k); }; put(p, -1, s0); put(p, 1, s0); put(q, 1, s1); put(p, -1, s0); put(q, 1, s1); put(q, -1, s1); }
    bolt.geometry.dispose(); const g = bolt.geometry = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('side', new THREE.Float32BufferAttribute(side, 3)); g.setAttribute('inf', new THREE.Float32BufferAttribute(inf, 4)); env.boltDir.set(Math.sin(a), .22, Math.cos(a)).normalize(); age = 0; pulses = [.05, .13 + Math.random() * .05, ...(Math.random() < .6 ? [.24 + Math.random() * .08] : [])];
  }

  return {
    get left() { return left; },
    /** Start a storm now, for a number of seconds (used by tests). */
    start(s = rand(LAST)) { left = s; },
    stop() { left = 0; wait = rand(CALM); },
    /** play = the player is sailing or walking, so time counts. indoors = no rain or lightning to be seen. Returns 'come' or 'gone' when the weather turns. */
    update(dt, play, cam, indoors = false) {
      let news = null; if (play) { if (left > 0) { left -= dt; if (left <= 0) { left = 0; wait = rand(CALM); news = 'gone'; } } else if ((wait -= dt) <= 0) { left = rand(LAST); news = 'come'; } }
      const want = left > 0 ? 1 : 0; env.storm = Math.min(1, Math.max(0, env.storm + Math.sign(want - env.storm) * Math.min(Math.abs(want - env.storm), dt / RAMP)));
      const s = env.storm, k = Math.max(0, (s - .25) / .75); rain.visible = k > .01 && !indoors;
      if (rain.visible) { U.uT.value = env.t % 1000; U.uC.value.copy(cam.position); U.uW.value.set(Math.sin(env.windA) * .42, Math.cos(env.windA) * .42); U.uA.value = k * .42; U.uCol.value.setScalar(.16 + .55 * (1 - env.night) + env.flash * .5); }
      if (s > .7 && !indoors && (strike -= dt) < 0) { strike = 5 + Math.random() * 9; const R = 420 + Math.random() * 900; draw(cam, R); flash = 1; shown = .55; setTimeout(() => sfx.thunder(R), R / .34); }
      flash = Math.max(0, flash - dt * 2.6); shown -= dt; age += dt; bolt.visible = shown > 0 && !indoors; BU.uAge.value = age; let glow = 0; for (const p of pulses) if (age > p) glow = Math.max(glow, Math.exp(-(age - p) * (still ? 5 : 16))); BU.uFade.value = glow; // two or three strokes through the same channel
      env.flash = still ? 0 : flash * flash * .85; // one soft flash per strike; none for people who prefer less motion
      return news;
    }
  };
}
