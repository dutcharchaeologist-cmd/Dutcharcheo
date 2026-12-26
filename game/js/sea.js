// Sky, light and water. seaHeight() is the same formula as the vertex shader, so ships float exactly on what you see.
import * as THREE from '../vendor/three.module.min.js';
import { ISLANDS } from './data.js';
import { noiseTex } from './art.js';
import { setRelief, CITY, JETTY } from './terrain.js';
import { loadGround } from './ground.js';
import { skyColour, sunColour, skyU, skyLookup, makeAtmosphere, adapt } from './atmosphere.js';
import { makeClouds, cloudU, cloudFn, cloudShade } from './clouds.js';

// Gerstner waves: every point of the surface travels in a circle, so water bunches up into sharp crests and long troughs.
// [direction x, z, length in m, height factor]
// The first NB are the swell: long, high hills of water that only exist on the open sea (height in metres x SWELL).
const NB = 3, W = [[1, .3, 128, 1], [.86, -.5, 91, .66], [.45, .9, 67, .42], [1, .3, 64, .92], [.8, -.5, 39, .60], [.45, .9, 24, .35], [-.3, 1, 14.5, .19], [1, -.9, 8.5, .10], [.9, .55, 17, .14], [.2, -1, 11, .09]].map(([x, z, l, a], i) => {
  const n = Math.hypot(x, z), k = 6.28318 / l; return { x: x / n, z: z / n, k, w: Math.sqrt(9.8 * k) * .82, a: i < NB ? a : a * .535, b: i < NB };
});
const STEEP = 1.5; // how far points move sideways; 0 = plain sine waves
// How rough it is: .5 = nearly flat, .8 = a breeze, 1.75 = a fresh North Sea wind. Everything (look, ships, sound) follows this number.
export const ROUGH = .8, STORMY = 2.1; // height of the waves in normal weather and in a storm. A storm throws ships about, but never damages them or slows them down
export const SWELL = 2.1, STORM_SWELL = 2.4, // height of the swell, and how many times higher it is in a storm
 OPEN = [30, 250]; // how far from any coast (m) the swell starts and is full
export const env = { look: [0, 1], mist: 0, hold: 0, swell: 0, high: SWELL, rough: ROUGH, ripple: .65, soft: [1.5, .5, 5], t: 0, amp: 1, windA: 2.2, windS: 1, day: .30, night: 0, sun: new THREE.Vector3(), storm: 0, flash: 0, boltDir: new THREE.Vector3(0, .2, 1) };

const isl = ISLANDS.map(i => ({ ...i, c: Math.cos(i.rot), s: Math.sin(i.rot) }));
let SM = 0; // metres to the nearest coast, set by shoreDist
export function shoreDist(x, z) { // 1 = coast, larger = further out (in island radii)
  let m = 81; SM = 1e9; for (const i of isl) { const dx = x - i.x, dz = z - i.z, u = (dx * i.c + dz * i.s) / i.rx, v = (-dx * i.s + dz * i.c) / i.rz; let d = u * u + v * v; if (i.main) { const q = 1 + (Math.sqrt(d) - 1) * i.rx / 50; d = q > 0 ? q * q : 0; } if (d < m) m = d; const w = (Math.sqrt(d) - 1) * (i.main ? 50 : Math.min(i.rx, i.rz)); if (w < SM) SM = w; } return Math.sqrt(m);
}
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const LEE = [60, 330, .30]; // sheltered water in front of Amsterdam: quiet up to 60 m from the jetty, open sea from 330 m
let CA = 0, CB = 0; // height here of the short waves and of the swell
const lay = (x, z) => { const d = Math.hypot(x - JETTY.x, z - JETTY.z), s = shoreDist(x, z); CA = env.amp * (.12 + .88 * ss(1, 1.9, s)) * (LEE[2] + (1 - LEE[2]) * ss(LEE[0], LEE[1], d)); CB = env.swell * ss(OPEN[0], OPEN[1], SM) * ss(LEE[0] + 30, LEE[1] + 170, d); };
const S3 = { x: 0, z: 0, h: 0, sx: 0, sz: 0, j: 1 };
/** The surface above rest point (x0, z0): sideways shift, height, slope and the Jacobian (below 1 = squeezed together). */
export function gerstner(x0, z0, A, B, full = false, t = env.t) {
  let dx = 0, dz = 0, h = 0, gx = 0, gz = 0, xx = 1, zz = 1, xz = 0; for (const w of W) { const f = w.k * (w.x * x0 + w.z * z0) - w.w * t, s = Math.sin(f), c = Math.cos(f), a = w.a * (w.b ? B : A), q = a * STEEP * c; dx += w.x * q; dz += w.z * q; h += a * s; if (full) { const g = a * w.k, p = g * STEEP * s; gx += w.x * g * c; gz += w.z * g * c; xx -= p * w.x * w.x; zz -= p * w.z * w.z; xz -= p * w.x * w.z; } }
  S3.x = dx; S3.z = dz; S3.h = h; if (full) { const j = S3.j = xx * zz - xz * xz, i = 1 / Math.max(.15, j); S3.sx = (zz * gx - xz * gz) * i; S3.sz = (xx * gz - xz * gx) * i; } return S3;
}
/** Water height at a place in the world. The points move sideways, so first look up which rest point has ended up here. */
export function seaHeight(x, z, steps = 3) { lay(x, z); const A = CA, B = CB; let a = x, b = z; for (let i = 0; i < steps; i++) { const g = gerstner(a, b, A, B); a = x - g.x; b = z - g.z; } return gerstner(a, b, A, B).h; }
/** Height, slope and Jacobian together. */
export function seaAt(x, z) { lay(x, z); const A = CA, B = CB; let a = x, b = z; for (let i = 0; i < 3; i++) { const g = gerstner(a, b, A, B); a = x - g.x; b = z - g.z; } return gerstner(a, b, A, B, true); }

/** Small floating things (barrels, crates, splinters): pushed up by the water they displace, tilted by the slope. o = {x, z, y, vy, tx, tz} */
export function bob(o, dt, size = .5) { const w = seaAt(o.x, o.z), dip = Math.min(1.6, Math.max(-1, (w.h - o.y) / size)); o.vy = (o.vy || 0) + (dip * 11 - (dip > -1 ? (o.vy || 0) * 3.4 : 0)) * dt; o.y += o.vy * dt; const k = Math.min(1, dt * 5); o.tx = (o.tx || 0) + (Math.atan(w.sz) - (o.tx || 0)) * k; o.tz = (o.tz || 0) + (-Math.atan(w.sx) - (o.tz || 0)) * k; o.x += w.sx * -.22 * dt; o.z += w.sz * -.22 * dt; return w; }

// ---------- precomputed nature: ocean surface loop and cloud noise (see blender/nature.py) ----------
const pixels = async url => { const i = new Image(); i.src = url; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0); return g.getImageData(0, 0, i.width, i.height); };
function slices(im, n, cols) { const rows = im.height / n, out = new Uint8Array(n * n * 4 * cols * rows), w = im.width * 4; let o = 0; for (let s = 0; s < cols * rows; s++) for (let y = 0; y < n; y++) { const a = ((s / cols | 0) * n + y) * w + (s % cols) * n * 4; out.set(im.data.subarray(a, a + n * 4), o); o += n * 4; } return out; }
export const nature = {};
export async function loadNature(small) {
  const ground = loadGround(small);
  const base = new URL('../assets/tex/', import.meta.url), [e, o, c] = await Promise.all([pixels(new URL('erosion.webp', base).href), pixels(new URL('ocean.webp', base).href), pixels(new URL('cloud.webp', base).href)]); setRelief(e); await ground;
  const O = nature.ocean = new THREE.DataArrayTexture(slices(o, 256, 8), 256, 256, 32); O.wrapS = O.wrapT = THREE.RepeatWrapping; O.minFilter = THREE.LinearMipmapLinearFilter; O.magFilter = THREE.LinearFilter; O.generateMipmaps = true; O.anisotropy = 8; O.needsUpdate = true;
  const C = nature.cloud = new THREE.Data3DTexture(slices(c, 64, 8), 64, 64, 64); C.wrapS = C.wrapT = C.wrapR = THREE.RepeatWrapping; C.minFilter = C.magFilter = THREE.LinearFilter; C.needsUpdate = true;
}
/** GLSL: oc(position in tiles, time) = slope x, slope z, breaking foam. */
export const oceanFn = `precision highp sampler2DArray; uniform sampler2DArray uO;
  vec3 oc(vec2 u,float t){ float f=fract(t)*32., a=floor(f); return mix(texture(uO,vec3(u,a)).rgb,texture(uO,vec3(u,mod(a+1.,32.))).rgb,f-a)*vec3(3.2,3.2,1.)-vec3(1.6,1.6,0.); }`;

// time of day keyframes: elevation of the sun, zenith, horizon, sunlight, deep water, ambient
const K = [
  [-1, '#070d1c', '#131f33', '#5f7fb0', '#06131c', .62], [-.16, '#0f1c36', '#2b3a55', '#6f8cbc', '#081a26', .60], [-.02, '#2c4a78', '#e08a5c', '#ff8a4a', '#0c2a36', .55],
  [.12, '#3f72a8', '#f3c08a', '#ffbf78', '#0f363d', .82], [.35, '#2f6cab', '#cfd6d2', '#ffe9c4', '#0c3a42', .98], [1, '#2462a6', '#bcd6e2', '#fff4e0', '#0b3f49', 1.08]
].map(k => [k[0], ...k.slice(1, 5).map(c => new THREE.Color(c)), k[5]]);

const MOON = new THREE.Color('#3a5684');
export function makeSea(R, scene, high) {
  const noise = noiseTex(), black = new THREE.DataTexture(new Uint8Array(4), 1, 1); black.needsUpdate = true;
  const U = {
    uT: { value: 0 }, uAmp: { value: 1 }, uSun: { value: env.sun }, uZen: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uSunC: { value: new THREE.Color() }, uDeep: { value: new THREE.Color() },
    uNight: { value: 0 }, uMist: { value: 0 }, uStorm: { value: 0 }, uFlash: { value: 0 }, uBolt: { value: env.boltDir }, uFog: { value: .00078 }, uNoise: { value: noise }, uO: { value: nature.ocean }, uWind: { value: new THREE.Vector2() }, uC: { value: new THREE.Vector3() }, uSh: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 1, 0)) }, uSd: { value: Array.from({ length: 6 }, () => new THREE.Vector3(1, 1, 0)) },
    uIsl: { value: isl.map(i => new THREE.Vector4(i.x, i.z, i.rx, i.rz)) }, uRot: { value: isl.map(i => new THREE.Vector3(i.c, i.s, i.seed)) },
    uAdapt: { value: 1 }, uRip: { value: 1 }, uSwell: { value: 0 }, uReflY: { value: 0 }, uBnc: { value: new THREE.Vector4(0, 0, 0, 0) }, ...skyU, uFoam: { value: new THREE.Vector2(.66, .42) }, uUnder: { value: black }, uUnderD: { value: black }, uView: { value: new THREE.Vector4(.1, 1000, 1, 1) }, uUnderOn: { value: 0 }, uRefl: { value: black }, uRM: { value: new THREE.Matrix4() }, uReflOn: { value: 0 }, ...cloudU
  };
  const clouds = makeClouds(R, U, nature.cloud, noise, high);
  const skyFn = `
    uniform vec3 uSun,uZen,uHor,uSunC,uBolt; uniform float uNight,uStorm,uFlash,uAdapt; ${cloudFn} ${skyLookup}
    vec3 sky(vec3 d){ float h=max(d.y,0.); vec3 c=mix(uHor,uZen,1.-exp(-h*3.1)); vec3 air=scatter(d,uSun)*uAdapt; air=max(mix(vec3(dot(air,vec3(.2126,.7152,.0722))),air,1.14),0.); c=mix(air,c,clamp(max(uNight*1.05,uStorm*.92),0.,1.)); float s=max(dot(d,uSun),0.), low=1.-smoothstep(0.,.5,uSun.y); c+=uSunC*(pow(s,5.)*(.02+.06*low)+pow(s,40.)*(.08+.10*low)+pow(s,400.)*.6)*(1.-uNight*.8)*(1.-uStorm*.9)*(1.-.35*exp(-h*9.)); c+=vec3(.55,.62,.8)*uFlash*(.42+1.1*pow(max(dot(d,uBolt),0.),5.)); return c; }
    vec3 over(vec3 c,vec3 d,float lod){ vec4 k=cl(d,lod); return c*(1.-k.a)+k.rgb+vec3(.6,.67,.85)*uFlash*k.a*(.4+2.2*pow(max(dot(d,uBolt),0.),6.)); }`;

  // ----- sky -----
  const skyM = new THREE.ShaderMaterial({
    uniforms: U, side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
    fragmentShader: `varying vec3 vD; uniform vec3 uDeep; uniform vec4 uBnc; uniform float uMist; ${skyFn}
      void main(){ vec3 d=normalize(vD); vec3 c=sky(d); float hz=smoothstep(0.,.16,d.y);
        float s=dot(d,uSun); c+=uSunC*smoothstep(.99935,.99968,s)*${high ? '22.' : '3.'}*(1.-uNight)*(1.-uStorm);
        vec2 q=floor(d.xz/(d.y+.4)*240.); float st=fract(sin(dot(q,vec2(12.98,78.2)))*43758.5); c+=vec3(.9,.95,1.)*step(.9972,st)*uNight*hz*(1.-uStorm);
        float mo=dot(d,normalize(vec3(-uSun.x,-uSun.y+.12,-uSun.z))); c+=vec3(.85,.9,1.)*(smoothstep(.9994,.9997,mo)*1.8+pow(max(mo,0.),200.)*.25)*uNight*(1.-uStorm*.95);
        if(d.y>-.02) c=over(c,d,0.);
        c=mix(c,uHor,uMist*(1.-smoothstep(.04,.66,d.y)));
        if(d.y<0.) c=mix(c,mix(uDeep*1.6+uHor*.12,uBnc.rgb,uBnc.w),smoothstep(0.,-.12,d.y));
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 20), skyM); sky.frustumCulled = false; sky.renderOrder = -10; sky.layers.set(1); scene.add(sky);
  const envScene = new THREE.Scene(); envScene.add(new THREE.Mesh(sky.geometry, skyM)); let pm = null, rt = null, envT = -1, envS = 0; // reflections of the sky on wood and metal

  // ----- water: a polar grid that follows the camera, dense nearby -----
  const NR = high ? 172 : 104, NA = high ? 220 : 120, pos = [], idx = [];
  for (let r = 0; r < NR; r++) { const q = r / (NR - 1), Q = .6 + 14 * (Math.exp(5.28 * q) - 1); for (let a = 0; a < NA; a++) { const A = (a + (r % 2) * .5) / NA * 6.28318; pos.push(Math.cos(A) * Q, 0, Math.sin(A) * Q); } }
  pos.push(0, 0, 0); const mid = NR * NA;
  for (let a = 0; a < NA; a++) idx.push(mid, (a + 1) % NA, a);
  for (let r = 0; r < NR - 1; r++) for (let a = 0; a < NA; a++) { const b = (a + 1) % NA, i = r * NA; idx.push(i + a, i + b, i + NA + a, i + b, i + NA + b, i + NA + a); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  const f6 = v => v.toFixed(6), waves = `const int NW=${W.length}; const vec4 W[NW]=vec4[NW](${W.map(w => `vec4(${f6(w.x)},${f6(w.z)},${f6(w.k)},${f6(w.w)})`).join(',')}); const float WA[NW]=float[NW](${W.map(w => f6(w.a)).join(',')});
    // xyz = moved point, J = Jacobian of the sideways movement, g = slope of the surface
    vec3 gerstner(vec2 p,float A,float B,float t,out float J,out vec2 g){ vec2 d=vec2(0.),dh=vec2(0.); float h=0.,xx=1.,zz=1.,xz=0.; for(int i=0;i<NW;i++){ float f=W[i].z*dot(W[i].xy,p)-W[i].w*t, s=sin(f), c=cos(f), a=WA[i]*(i<${NB}?B:A), k=a*W[i].z, q=k*${STEEP.toFixed(3)}*s; d+=W[i].xy*a*${STEEP.toFixed(3)}*c; h+=a*s; dh+=W[i].xy*k*c; xx-=q*W[i].x*W[i].x; zz-=q*W[i].y*W[i].y; xz-=q*W[i].x*W[i].y; }
      J=xx*zz-xz*xz; g=vec2(zz*dh.x-xz*dh.y,xx*dh.y-xz*dh.x)/max(J,.15); return vec3(p.x+d.x,h,p.y+d.y); }`, N = isl.length;
  const shore = `uniform vec4 uIsl[${N}]; uniform vec3 uRot[${N}];
    float gSM; // metres to the nearest coast
    float shoreD(vec2 p){ float m=81.; gSM=1e6; for(int i=0;i<${N};i++){ vec2 d=p-uIsl[i].xy; vec2 q=vec2(d.x*uRot[i].x+d.y*uRot[i].y,-d.x*uRot[i].y+d.y*uRot[i].x)/uIsl[i].zw; float k=dot(q,q); if(uIsl[i].z>300.){ float e=max(0.,1.+(sqrt(k)-1.)*uIsl[i].z/50.); k=e*e; } gSM=min(gSM,(sqrt(k)-1.)*(uIsl[i].z>300.?50.:min(uIsl[i].z,uIsl[i].w))); m=min(m,k); } return sqrt(m); }
    const vec4 CB[${CITY.water.length}]=vec4[${CITY.water.length}](${CITY.water.map(w => `vec4(${w.slice(0, 4).map(v => v.toFixed(1)).join(',')})`).join(',')});
    // depth of the water in metres: the nearest shore counts, but harbour and canals are dug out
    float lee(vec2 p){ return mix(${LEE[2].toFixed(3)},1.,smoothstep(${LEE[0].toFixed(1)},${LEE[1].toFixed(1)},distance(p,vec2(${JETTY.x.toFixed(2)},${JETTY.z.toFixed(2)})))); }
    float swellAt(vec2 p){ return smoothstep(${OPEN[0].toFixed(1)},${OPEN[1].toFixed(1)},gSM)*smoothstep(${(LEE[0] + 30).toFixed(1)},${(LEE[1] + 170).toFixed(1)},distance(p,vec2(${JETTY.x.toFixed(2)},${JETTY.z.toFixed(2)}))); } // after shoreD
    float depthAt(vec2 p){ float m=1e9; vec2 b=vec2(9.); vec3 e=vec3(0.); for(int i=0;i<${N};i++){ vec2 d=p-uIsl[i].xy; vec2 q=vec2(d.x*uRot[i].x+d.y*uRot[i].y,-d.x*uRot[i].y+d.y*uRot[i].x)/uIsl[i].zw; float R=min(uIsl[i].z,uIsl[i].w), k=(length(q)-1.)*R; if(k<m){ m=k; b=q; e=vec3(R,uRot[i].z,0.); } }
      float a=atan(b.y,b.x), d=length(b)*(1.+(e.x>300.?.12:1.)*(.055*sin(3.*a+e.y)+.035*sin(5.*a+e.y*2.)+.02*sin(9.*a+e.y*3.))), h=(d-1.)*e.x*(d>1.?.30:.13); if(e.x>300.&&h<9.){ vec2 o=p-vec2(${JETTY.x.toFixed(2)},${JETTY.z.toFixed(2)}), J=vec2(${JETTY.dx.toFixed(5)},${JETTY.dz.toFixed(5)}), c=vec2(dot(o,J),-o.x*J.y+o.y*J.x); for(int i=0;i<${CITY.water.length};i++) if(c.x>CB[i].x-.4&&c.x<CB[i].y&&c.y>CB[i].z&&c.y<CB[i].w) h=max(h,2.6); } return h; }`;
  const mat = new THREE.ShaderMaterial({
    uniforms: U, transparent: true, premultipliedAlpha: true, defines: high ? { HIGH: 1 } : {},
    vertexShader: `uniform float uT,uAmp,uSwell; uniform vec3 uC; varying vec3 vP; varying vec2 vG; varying float vS,vH; varying vec3 vJ; ${waves} ${shore}
      void main(){ vec3 p=position; p.xz+=uC.xz; float s=shoreD(p.xz), far=1.-smoothstep(700.,1500.,length(position.xz)), at=uAmp*(.12+.88*smoothstep(1.,1.9,s))*lee(p.xz)*far, bt=uSwell*swellAt(p.xz)*(1.-smoothstep(1100.,2100.,length(position.xz))); float J0,J1,J2; vec2 g,g1; vec3 q=gerstner(p.xz,at,bt,uT,J0,g);
        // foam stays behind for a moment: also look how squeezed this water was a little earlier
        gerstner(p.xz,at,bt,uT-.55,J1,g1); gerstner(p.xz,at,bt,uT-1.25,J2,g1); vJ=vec3(J0,J1,J2);
        vG=g; vP=q; vS=s; vH=q.y; gl_Position=projectionMatrix*viewMatrix*vec4(q,1.); }`,
    fragmentShader: `uniform float uT,uFog,uAmp,uReflOn,uRip,uReflY; uniform vec2 uFoam; uniform vec2 uWind; uniform vec4 uSh[6]; uniform vec3 uSd[6]; uniform vec3 uDeep; uniform sampler2D uNoise,uRefl; uniform mat4 uRM; varying vec3 vP; varying vec2 vG; varying float vS,vH; varying vec3 vJ;
      #ifdef HIGH
        uniform sampler2D uUnder,uUnderD; uniform vec4 uView; uniform float uUnderOn;
        float ulin(float d){ return uView.x*uView.y/(uView.y-d*(uView.y-uView.x)); }
      #endif
      ${oceanFn} ${shore} ${skyFn} ${cloudShade}
      void main(){ vec3 V=cameraPosition-vP; float dist=length(V); V/=dist; vec2 p=vP.xz;
        float dark=0., rim=0.; for(int i=0;i<6;i++){ if(uSd[i].z<-.5) continue; vec2 q=p-uSh[i].xy; q=vec2(q.x*uSh[i].z-q.y*uSh[i].w,q.x*uSh[i].w+q.y*uSh[i].z)/uSd[i].xy;
          if(uSd[i].z<1.5){ float u=q.y*.485+.5, w=(u<.42?mix(.72,1.,smoothstep(0.,.42,u)):1.)*(u>.52?pow(max(0.,1.-pow((u-.52)/.48,2.7)),.6):1.); if(u>.03&&u<.9&&abs(q.x)<w*.86) discard; }
          vec2 a=abs(q); float e=pow(a.x*a.x*a.x+a.y*a.y*a.y,.3333), sp=uSd[i].z>1.5?.2:uSd[i].z; dark=max(dark,1.-smoothstep(.95,2.0,e)); rim=max(rim,(1.-smoothstep(.98,1.14+.34*sp,e))*(.45+.55*sp)); }
        // three layers of the computed ocean, turned with the wind and at different sizes so nothing repeats
        float near=1./(1.+dist*.011), calm=mix(.42,1.,smoothstep(1.,1.7,vS))*mix(.45,1.,lee(p))*clamp(uAmp*.55,.12,1.2)*uRip; vec2 wd=normalize(uWind), q=vec2(dot(p,wd),dot(p,vec2(-wd.y,wd.x)));
        vec3 a=oc(q/21.,uT/6.4), b=oc(vec2(q.x*.94-q.y*.34,q.x*.34+q.y*.94)/6.3+.37,uT/4.1), c0=oc(vec2(q.x*.97+q.y*.24,-q.x*.24+q.y*.97)/83.+.71,uT/12.);
        vec2 sl=(a.xy*.62+c0.xy*.60+b.xy*.52*smoothstep(.12,.75,near))*calm; sl=sl.x*wd+sl.y*vec2(-wd.y,wd.x); vec2 gr=vG+sl*(.35+.65*near); vec3 n=normalize(vec3(-gr.x,1.,-gr.y));
        float rough=mix(.27,.075,near), nv=max(dot(n,V),.001); if(dot(n,V)<0.) nv=.02;
        float F=.02+.98*pow(1.-nv,5.*exp(-2.69*rough))/(1.+22.7*pow(rough,1.5)); vec3 Rf=reflect(-V,n); Rf.y=abs(Rf.y)+.015+rough*.12; Rf=normalize(Rf);
        vec3 refl=over(sky(Rf),Rf,${high ? '4.3' : '3.4'}+rough*7.); // blurred: sharp clouds in every ripple make the sea look restless
        float day=1.-uNight*.8;
        #ifdef HIGH
          if(uReflOn>.5){ vec4 s=uRM*vec4(vP.x,uReflY+(vP.y-uReflY)*.35,vP.z,1.); vec2 uv=s.xy/s.w+sl*vec2(.055,.10)*(.35+near)+vG*vec2(.02,.035); vec4 m=texture2D(uRefl,clamp(uv,.002,.998)); refl=mix(refl,min(m.rgb,vec3(1.5)),m.a*.88); }
        #endif
        float depth=depthAt(p)+vH*.6; float cs=cshade(p); vec3 sunL=uSunC*day*(1.-uStorm*.5)*cs;
        // colour of the water itself: light that goes in, scatters and comes out through the crests
        float sss=1.5*min(max(vH+.35,0.),1.7)*pow(max(dot(uSun,-V),0.),4.)*pow(.5-.5*dot(uSun,n),3.)*(1.-uNight), up=.22*pow(nv,2.)+.10*max(dot(n,uSun),0.);
        vec3 scat=vec3(.030,.205,.185); vec3 body=uDeep*(.50+.35*max(dot(n,uSun),0.))*(.35+.65*day)+scat*sunL*(sss*2.4+up*.62)+scat*uHor*.10*day; body*=1.+.28*clamp(vH*.3,-1.,1.); body+=scat*(uHor*.60+sunL*.50)*day*smoothstep(.6,4.2,vH)*(.55+.45*pow(1.-nv,2.)); /* crests let light through, troughs are dark */ float sh=exp(-max(depth,0.)*.55); body=mix(body,vec3(.16,.42,.38)*(uHor*.35+sunL*.55),sh*.8);
        body*=1.-dark*.38; vec3 H=normalize(uSun+V); float nh=max(dot(n,H),0.), a2=pow(rough,4.)*.55+.00006, D=a2/(3.1416*pow(nh*nh*(a2-1.)+1.,2.)); vec3 spec=uSunC*min(D*.035,${high ? '26.' : '3.'})*(1.-uNight)*(1.-uStorm*.93)*step(0.,uSun.y+.05)*cs*cs;
        vec3 M=normalize(vec3(-uSun.x,-uSun.y+.12,-uSun.z)); float mh=max(dot(n,normalize(M+V)),0.); spec+=vec3(.5,.6,.8)*pow(mh,240.)*.9*uNight*(1.-uStorm*.9); spec+=vec3(.5,.58,.75)*uFlash*pow(max(dot(Rf,uBolt),0.),14.)*.9;
        // foam: where the computed waves break, on tall crests, along hulls and on the beach
        float fl=texture2D(uNoise,p*.013-wd*uT*.004).r, fine=texture2D(uNoise,p*.21+wd*uT*.012).b, lace=smoothstep(.30,.78,fine*.55+b.z*.9+a.z*.35);
        // Jacobian foam: J < 1 means the surface is folding over itself. The big waves (vJ, now and just before) times the small computed ones (a.z, c0.z)
        float J=vJ.x-(a.z*.34+c0.z*.30)*calm, fold=smoothstep(uFoam.x,uFoam.y,J), old=max(.80*smoothstep(uFoam.x,uFoam.y,vJ.y-a.z*.22),.52*smoothstep(uFoam.x,uFoam.y,vJ.z-c0.z*.20));
        float brk=clamp(max(fold,old*smoothstep(.25,.7,fine*.6+b.z*.5+fl*.35))+(fl-.55)*.35*max(fold,old),0.,1.)*calm*smoothstep(1.02,1.5,vS);
        float streak=smoothstep(.60,.82,texture2D(uNoise,vec2(q.y*.11,q.x*.011-uT*.01)).b*.8+fl*.26)*(.10+.42*uStorm)*smoothstep(1.2,1.8,vS);
        float roll=sin(depth*2.1+uT*.95+fl*6.)*.5+.5, beach=(1.-smoothstep(.35,2.3,depth))*smoothstep(.52,.95,roll*.75+fine*.42)+(1.-smoothstep(.0,.30,depth))*.65;
        float foam=clamp(max(max(brk*mix(.45,1.,lace),streak*lace),max(rim*smoothstep(.22,.60,fine+rim*.35),beach*mix(.4,1.,lace))),0.,1.)*(.35+.65*near); vec3 fc=(uHor*.34+uZen*.12+uSunC*.62*max(dot(n,uSun)*.6+.4,0.)*(1.-uStorm*.35))*(.25+.75*day)+.02+uFlash*.35;
        // depth absorption: red light is gone after a few metres, green and blue get further
        const vec3 ABS=vec3(.62,.155,.20); float path=max(depth,0.)/max(V.y*.75+.25,.28), deep=smoothstep(1.55,1.75,vS); vec3 Tr=exp(-ABS*path)*(1.-deep); float A=1.-dot(Tr,vec3(.3333)); vec3 c;
        #ifdef HIGH
          if(uUnderOn>.5){ vec2 su=gl_FragCoord.xy*uView.zw; float me=1./gl_FragCoord.w, d0=texture2D(uUnderD,su).r, bend=clamp((ulin(d0)-me)*.35,0.,1.); vec2 ru=su+(sl*.030+vG*.018)*bend/(1.+me*.03); float d1=texture2D(uUnderD,ru).r; if(ulin(d1)<me){ ru=su; d1=d0; } // never show what sticks out of the water
            vec4 un=texture2D(uUnder,clamp(ru,.001,.999)); float way=max(0.,ulin(d1)-me)*dist/me; way=d1>.99999?400.:way; Tr=exp(-ABS*way)*un.a*mix(1.,1.-smoothstep(1.18,1.38,vS),smoothstep(2.,5.,way)); A=1.; body=mix(body,scat*(uHor*.55+sunL*.62)*1.9,.55*(1.-exp(-3./max(way,.1)))*(1.-deep)); c=(body*(1.-Tr)+un.rgb*Tr)*(1.-F)+refl*F+spec; }
          else
        #endif
        c=body*(1.-Tr)*(1.-F)+refl*F+spec; float al=max(A,F); c=mix(c,fc,foam*.92); al=max(al,foam*.92);
        float fog=1.-exp(-pow(dist*uFog,1.7)); vec3 fd=normalize(vec3(-V.x,.015,-V.z)); c=mix(c,sky(fd),fog); al=max(al,fog); float edge=smoothstep(-.12,.03,depth);
        #ifdef HIGH
          edge=uUnderOn>.5?1.:edge;
        #endif
        al*=edge; gl_FragColor=vec4(c*edge,al);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  const water = new THREE.Mesh(g, mat); water.frustumCulled = false; water.renderOrder = 1; water.layers.set(1); scene.add(water);

  // ----- light -----
  const sun = new THREE.DirectionalLight(0xffffff, 2), hemi = new THREE.HemisphereLight(0xffffff, 0x4a5a50, 1);
  sun.castShadow = true; sun.shadow.mapSize.setScalar(high ? 4096 : 1024); sun.shadow.bias = -.0005; sun.shadow.normalBias = high ? .035 : .06; sun.shadow.radius = high ? 2.2 : 1;
  const sc = sun.shadow.camera; sc.near = 10; sc.far = 260; scene.add(sun, sun.target, hemi); sun.layers.enable(2); hemi.layers.enable(2); scene.fog = new THREE.FogExp2(0xffffff, .00085);
  const c1 = new THREE.Color(), c2 = new THREE.Color(), grey = new THREE.Color('#8f8b7c');
  const SZ = new THREE.Color('#29333d'), SH = new THREE.Color('#6c7a80'), SS = new THREE.Color('#8c979b'), SD = new THREE.Color('#0b262c'); // storm: zenith, horizon, light, deep water
  let span = 0, first = true, land = 0, envL = 0, envY = 9, tick = 0; const air = makeAtmosphere(R, env.sun), aZ = new THREE.Color(), aH = new THREE.Color(), aS = new THREE.Color(), aT = new THREE.Color(), one = { x: 0, y: 0, z: 0 };
  return {
    sky, water, sun, hemi, U,
    reflect(R) { const gap = env.t < envT ? 1e9 : env.t - envT, turn = Math.abs(env.storm - envS) > .12 || Math.abs(land - envL) > .3 || Math.abs(env.sun.y - envY) > .07; if (envT >= 0 && gap < (turn ? (high ? .6 : 3) : high ? 8 : 45)) return; if (env.flash > .02) return; envT = env.t; envS = env.storm; envL = land; envY = env.sun.y; air(); pm ||= new THREE.PMREMGenerator(R); const n = pm.fromScene(envScene, 0, .1, 50, { size: high ? 128 : 64 }); scene.environment = n.texture; rt?.dispose(); rt = n; },
    clouds(dt, all) { air(); clouds.update(dt, env, U.uWind.value, all || first); first = false; },
    ships(list) { for (let i = 0; i < 6; i++) { const b = list[i], d = U.uSd.value[i]; if (!b) { d.z = -1; continue; } U.uSh.value[i].set(b.x, b.z, Math.cos(b.yaw), Math.sin(b.yaw)); d.set(b.d.B * .47, b.d.L * .485, Math.min(1, Math.abs(b.speed) / 11) + (b.sinking ? 2 : 0)); } },
    update(dt, cam, focus, size) {
      env.t += dt; env.day = (env.day + dt / 840) % 1;
      const a = (env.day - .25) * 6.28318; env.sun.set(Math.cos(a) * .82, Math.sin(a) * .9 + .06, .46).normalize();
      const e = env.sun.y; let i = 0; while (i < K.length - 2 && e > K[i + 1][0]) i++; const A = K[i], B = K[i + 1], q = Math.min(1, Math.max(0, (e - A[0]) / (B[0] - A[0])));
      U.uZen.value.copy(A[1]).lerp(B[1], q); U.uHor.value.copy(A[2]).lerp(B[2], q); U.uSunC.value.copy(A[3]).lerp(B[3], q); U.uDeep.value.copy(A[4]).lerp(B[4], q);
      env.night = U.uNight.value = 1 - ss(-.14, .04, e); const amb = A[5] + (B[5] - A[5]) * q, S = env.storm;
      env.windA += dt * .012 * Math.sin(env.t * .021); env.windS = 1 + .16 * Math.sin(env.t * .05) ; const wild = S * (1 - .82 * env.hold); /* two ships tied together lie in each other's lee */ env.amp = (env.rough + (STORMY - env.rough) * wild) * (1 + .14 * (1 - S) * Math.sin(env.t * .023) + .06 * Math.sin(env.t * .11));
      // colours from the scattering of sunlight; the hand-picked ones only take over at night
      const ad = U.uAdapt.value = adapt(e), day = 1 - env.night; if ((tick -= dt) <= 0 || !tick) { tick = .4; skyColour({ x: 0, y: 1, z: 0 }, env.sun, aZ); aH.setRGB(0, 0, 0); for (let q = 0; q < 4; q++) { const a = Math.atan2(env.sun.z, env.sun.x) + q * 1.5708 + .5; one.x = Math.cos(a) * .996; one.y = .09; one.z = Math.sin(a) * .996; aH.add(skyColour(one, env.sun, aT)); } aH.multiplyScalar(.25); sunColour(e, aS); }
      U.uZen.value.lerp(c1.copy(aZ).multiplyScalar(ad), day * .75); U.uHor.value.lerp(c1.copy(aH).multiplyScalar(ad), day * .75); U.uSunC.value.lerp(c1.copy(aS).multiplyScalar(1.10), day * .8);
      // over land the light that comes up from below is sand and grass, not sea
      land += ((shoreDist(cam.position.x, cam.position.z) < 1.02 ? 1 : 0) - land) * Math.min(1, dt * 1.5); { const k = .22 + .55 * Math.max(0, e); U.uBnc.value.set(U.uSunC.value.r * k * .62 + U.uHor.value.r * .14, U.uSunC.value.g * k * .55 + U.uHor.value.g * .14, U.uSunC.value.b * k * .38 + U.uHor.value.b * .12, land * .9); }
      const lit = 1 - env.night * .82; U.uStorm.value = S; U.uFlash.value = env.flash; U.uMist.value = env.mist || 0; U.uFog.value = .00078 + S * .00105; U.uZen.value.lerp(c1.copy(SZ).multiplyScalar(lit), S * .88); U.uHor.value.lerp(c1.copy(SH).multiplyScalar(lit), S * .86); U.uSunC.value.lerp(c1.copy(SS).multiplyScalar(lit), S * .85); U.uDeep.value.lerp(c1.copy(SD).multiplyScalar(lit), S * .7);
      U.uT.value = env.t; env.swell = env.high * (1 + .10 * Math.sin(env.t * .031 + 1) + wild * (STORM_SWELL - 1)); U.uSwell.value = env.swell; U.uReflY.value += (seaHeight(focus.x, focus.z) - U.uReflY.value) * Math.min(1, dt * 3 + (dt ? 0 : 1)); U.uAmp.value = env.amp; U.uRip.value = env.ripple; U.uWind.value.set(Math.sin(env.windA), Math.cos(env.windA)); U.uC.value.copy(cam.position);
      sky.position.copy(cam.position);
      const dir = c1.copy(U.uSunC.value); sun.color.copy(dir); sun.intensity = 3.9 * (1 - env.night * .72) * (1 - S * .72);
      const L = env.night > .55 ? [-env.sun.x, Math.abs(env.sun.y) + .3, -env.sun.z] : [env.sun.x, Math.max(e, .14), env.sun.z], n = Math.hypot(...L);
      sun.target.position.copy(focus); sun.position.set(focus.x + L[0] / n * 130, focus.y + L[1] / n * 130, focus.z + L[2] / n * 130);
      if (span !== size) { span = size; sc.left = sc.bottom = -size; sc.right = sc.top = size; sc.updateProjectionMatrix(); }
      // nearly all soft light by day comes from the picture of the surroundings; at night the moon needs some help
      hemi.color.copy(U.uZen.value).lerp(U.uHor.value, .80); hemi.groundColor.copy(U.uHor.value).multiply(grey); hemi.color.lerp(MOON, env.night * .6); hemi.groundColor.lerp(MOON, env.night * .4); hemi.intensity = (env.soft[1] + env.night * env.soft[2] * (high ? 1 : .12)) * amb * (1 + S * .3) + env.flash * 3.2; scene.environmentIntensity = env.soft[0] * (1 + env.night * (high ? .5 : -.35)) + S * .45; scene.fog.density = .00085 + S * .00125;
      scene.fog.color.copy(c2.copy(U.uHor.value).lerp(U.uZen.value, .06));
    }
  };
}
