// The place of the second story: Ice Harbour on the north-east point of Nova Zembla. Land, ice, icebergs, falling and drifting snow, a low sun and northern lights.
// It lies far outside the map (X0, Z0), so nobody can see it from the Wadden. Everything here is in metres from that middle: x = east, z = south.
// The land is a flat, bare headland with sea to the east and the south, as Dutch and Russian archaeologists found it in 1992 (L. Hacquebord, Arctic 48, 1995).
import { extra } from '../terrain.js';
import { groundU } from '../ground.js';

export const X0 = 170, Z0 = -4300;
/** Where things stand: the house, the ship in the ice, the beach with driftwood, the south shore, the place where the boats go into the water. */
export const AT = { house: [-40, 2], ship: [60, 10, .62], wood: [-20, -86], south: [-26, 88], edge: [118, 26] };

const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = (x, y) => { const a = Math.floor(x), b = Math.floor(y), u = x - a, v = y - b, U = u * u * (3 - 2 * u), V = v * v * (3 - 2 * v); return lerp(lerp(hash(a, b), hash(a + 1, b), U), lerp(hash(a, b + 1), hash(a + 1, b + 1), U), V); };
export const rng = s => { let a = Math.abs(Math.floor(s * 99991)) + 1; return () => (a = (a * 48271) % 2147483647) / 2147483647; };

/** Metres to the coast: above 0 on land, below 0 at sea. The headland has the sea in the east and in the south. */
export function coast(x, z) { const e = -6 + 10 * Math.sin(z * .021 + .6) + 5 * Math.sin(z * .053 + 2) + 2.2 * Math.sin(z * .14) - x, s = 92 + 9 * Math.sin(x * .026 + 1) + 4 * Math.sin(x * .071) - z, k = 26, h = clamp(.5 + .5 * (s - e) / k, 0, 1); return lerp(s, e, h) - k * h * (1 - h); }
/** How the place is now: fast = metres of ice that lies fast against the coast, snow 0..1 = how white the land is, drift = height of the snow against the house, press 0..1 = how high the ice is piled up around the ship. */
export const now = { fast: 150, snow: 1, drift: 0, press: 1, soft: false };
const edgeOfIce = (x, z) => now.fast + (noise(x * .035 + 7, z * .035) - .5) * 26 + (noise(x * .16, z * .16 + 3) - .5) * 7;
/** Height of land and ice; -30 = open water (or -1.1 when somebody may fall in and be pulled out). */
export function height(x, z) {
  const c = coast(x, z); let y;
  if (c > -1.5) { // land: a low beach, then flat, then the hills of the inland
    const t = c + 1.5, far = Math.hypot(Math.min(0, x + 60), Math.min(0, z + 40)), hill = ss(150, 760, far); y = .50 + Math.min(t * .055, 1.7) + ss(10, 90, t) * 1.1 + (noise(x * .045, z * .045) - .5) * ss(4, 26, t) * 1.5 + (noise(x * .013 + 4, z * .013) - .5) * ss(20, 90, t) * 3;
    if (hill > 0) { const r = 1 - Math.abs(noise(x * .0042 + 2, z * .0042) * 2 - 1), q = 1 - Math.abs(noise(x * .0105, z * .0105 + 5) * 2 - 1); y += hill * (r * r * 105 + q * q * 34 * r + noise(x * .03, z * .03) * 6); }
    const [hx, hz] = AT.house, d = Math.hypot(x - hx, z - hz); if (d < 22) y = lerp(2.62, y, ss(9, 22, d)); // level ground for the house
    if (now.drift) { const u = (x - hx) / 7.4, v = (z - hz) / 6.2, w = Math.hypot(u, v); y += now.drift * Math.exp(-(((w - 1) * 2.1) ** 2)) * (.55 + .45 * Math.sin(Math.atan2(v, u) * 1 + 2.2)) * ss(.72, 1.0, Math.max(Math.abs(u) * 1.42, Math.abs(v) * 1.62)); }
  } else if (-c < edgeOfIce(x, z)) { y = .52 + (noise(x * .06, z * .06) - .5) * .22 + Math.max(0, noise(x * .11 + 9, z * .11) - .62) * 1.1; const t = -c - 1.5; if (t < 7) y += Math.sin(t / 7 * Math.PI) * .5 * noise(x * .3, z * .3 + 8); } else return now.soft ? -1.1 : -30;
  return y;
}
const land = { x: X0, z: Z0, r: 1700, h: (x, z) => height(x - X0, z - Z0) + (floor ? floor(x - X0, z - Z0) : 0) }; let floor = null;

// ---------- pictures made in code: noise that tiles, and the small relief of wind-blown snow ----------
function tile(n, f) { const g = (x, y) => hash(((x % f) + f) % f + f * 3.1, ((y % f) + f) % f + f * 1.7), o = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = i / n * f, y = j / n * f, a = Math.floor(x), b = Math.floor(y), u = x - a, v = y - b, U = u * u * (3 - 2 * u), V = v * v * (3 - 2 * v); o[j * n + i] = lerp(lerp(g(a, b), g(a + 1, b), U), lerp(g(a, b + 1), g(a + 1, b + 1), U), V); } return o; }
function textures(THREE, small) {
  const mk = (n, d) => { const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = small ? 2 : 8; t.needsUpdate = true; return t; };
  { const n = 256, d = new Uint8Array(n * n * 4), O = [4, 8, 16, 32, 64].map(f => tile(n, f)), G = tile(n, 128), C = 12, pt = (a, b) => { const A = ((a % C) + C) % C, B = ((b % C) + C) % C; return [a + hash(A, B + 40), b + hash(A + 70, B)]; };
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j * n + i; let s = 0, r = 0, w = .5, q = 0; O.forEach(o => { s += o[k] * w; r += (1 - Math.abs(o[k] * 2 - 1)) * w; q += w; w *= .5; }); const x = i / n * C, y = j / n * C, a = Math.floor(x), b = Math.floor(y); let f1 = 9, f2 = 9; for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) { const [px, py] = pt(a + u, b + v), e = Math.hypot(px - x, py - y); if (e < f1) { f2 = f1; f1 = e; } else if (e < f2) f2 = e; } d.set([s / q * 255, r / q * 255, G[k] * 255, clamp((f2 - f1) * 1.4, 0, 1) * 255], k * 4); }
    textures.noise = mk(n, d); }
  { const n = small ? 256 : 512, H = new Float32Array(n * n), d = new Uint8Array(n * n * 4), L = [[6, 1], [13, .55], [29, .30], [61, .16], [120, .09]].map(([f, w]) => [tile(n, f), w]); for (let k = 0; k < n * n; k++) { let s = 0; L.forEach(([o, w], i) => { s += (i < 2 ? 1 - Math.abs(o[k] * 2 - 1) : o[k]) * w; }); H[k] = s; }
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j * n + i, a = H[j * n + (i + 1) % n] - H[j * n + (i + n - 1) % n], b = H[((j + 1) % n) * n + i] - H[((j + n - 1) % n) * n + i], q = small ? 3.2 : 6.4; d.set([clamp(.5 - a * q, 0, 1) * 255, clamp(.5 - b * q, 0, 1) * 255, H[k] / 2.1 * 255, 255], k * 4); } textures.snow = mk(n, d); }
}

/** Numbers that every material of this place shares. */
export const U = { uNt: { value: 0 }, uSnow: { value: 1 }, uBlow: { value: 0 }, uWd: { value: null }, uSunD: { value: null }, uSunL: { value: null }, uFlat: { value: 0 }, tN: { value: null }, tS: { value: null }, uPath: { value: null } };
const COMMON = 'uniform float uNt,uSnow,uBlow,uFlat; uniform vec2 uWd; uniform vec3 uSunD,uSunL; uniform sampler2D tN,tS; vec3 h33(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }\n';
// Snow lets light in and gives it back blue: the edge of a shadow is soft. Loose crystals flash when they mirror the sun.
const GLOW = `#include <lights_fragment_end>
#if NUM_DIR_LIGHTS > 0
{ float nl=dot(normal,directionalLights[0].direction); reflectedLight.directDiffuse+=directionalLights[0].color*RECIPROCAL_PI*diffuseColor.rgb*vec3(.045,.10,.17)*smoothstep(-.55,.10,nl)*(1.-smoothstep(.0,.55,nl))*sK; }
#endif`;
const GLITTER = `if(sK>.05){ vec3 vv=cameraPosition-vW; float gd=length(vv); if(gd<34.){ vv/=gd; vec2 gq=vG*34.; vec3 gh=h33(vec3(floor(gq),7.)); vec2 gf=fract(gq)-.5; vec3 fn=normalize(vec3(gh.x-.5,.62,gh.y-.5)); float gl=smoothstep(.985,.9995,dot(fn,normalize(vv+uSunD)))*step(.55,gh.z)*smoothstep(.34,.10,length(gf)); outgoingLight+=uSunL*gl*2.6*sK*(1.-smoothstep(12.,34.,gd)); } }`;

/** The snow, the bare gravel between it, and the ice that lies fast. */
function groundMaterial(THREE, high) {
  const m = new THREE.MeshStandardMaterial({ roughness: .9, metalness: 0 }); m.customProgramCacheKey = () => 'nvground' + high;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, { uSA: groundU.uSA, uSB: groundU.uSB }); s.vertexShader = 'attribute vec4 k; varying vec4 vK; varying vec3 vW; varying vec2 vG;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvK=k; vW=(modelMatrix*vec4(transformed,1.)).xyz; vG=transformed.xz;');
    s.fragmentShader = 'precision highp sampler2DArray; uniform sampler2DArray uSA,uSB; varying vec4 vK; varying vec3 vW; varying vec2 vG; vec3 gN; float gR,sK;\n' + COMMON + s.fragmentShader.replace('#include <map_fragment>', `
      vec2 p=vG; vec3 wN=normalize(cross(dFdx(vW),dFdy(vW))); float slope=1.-abs(wN.y), sea=1.-vK.x;
      vec4 a=texture2D(tN,p*.0045), b=texture2D(tN,p*.021+.37), c=texture2D(tN,p*.13+.1);
      vec2 q=vec2(dot(p,uWd),dot(p,vec2(-uWd.y,uWd.x))); vec4 s1=texture2D(tS,q*vec2(.052,.115)), s2=texture2D(tS,p*.31), s3=texture2D(tS,p*1.7);
      // how deep the snow is here: less on slopes, on tops and where the wind sweeps
      float cov=uSnow*2.1-.86+(a.r-.5)*1.5+(b.r-.5)*1.15+(c.r-.5)*.40-slope*(3.2-uSnow*2.)+vK.z*.6; cov=mix(cov,.42+(b.g-.45)*1.7+(a.r-.5)*1.1+uSnow*.35,sea); cov=max(cov-vK.w*.25,vK.w*(.2+uSnow*.3)-.1); sK=smoothstep(.0,.20,cov+(s2.b-.45)*.22);
      vec3 snow=vec3(.86,.90,.945)*(.90+.12*b.r+.07*(s1.b-.4)); snow=mix(snow,snow*vec3(.93,.95,.975),vK.w*.8); gN=vec3((s1.xy-.5)*1.05+(s2.xy-.5)*.55+(s3.xy-.5)*.30,0.); gR=.86;
      vec3 low; vec3 lN; float lR;
      if(sea<.5){ // gravel and flat stones, grey and rust brown
        vec3 e1=texture(uSA,vec3(p*.37,3.)).rgb, e2=texture(uSA,vec3(p.yx*.83,5.)).rgb; float k=dot(e1,vec3(.33)), k2=dot(e2,vec3(.33)); low=mix(vec3(.20,.185,.17),vec3(.33,.27,.21),smoothstep(.35,.65,b.r))*(.42+1.15*k)*(.62+.62*k2); vec4 n1=texture(uSB,vec3(p*.37,3.)), n2=texture(uSB,vec3(p.yx*.83,5.)); lN=vec3((n1.xy-.5)*1.1+(n2.xy-.5)*.9,0.); lR=.92; low*=mix(1.,.62,1.-smoothstep(.5,1.0,vW.y)); }
      else { // bare ice, swept clean: dark and blue, with white cracks in it
        vec4 cr=texture2D(tN,p*.061+(c.rg-.5)*.03); float ck=(1.-smoothstep(.0,.045,cr.a))*.8+(1.-smoothstep(.0,.020,texture2D(tN,p*.17+.4).a))*.45; low=mix(vec3(.085,.175,.215),vec3(.26,.40,.45),b.r*.8+c.r*.3-.2); low=mix(low,vec3(.62,.74,.79),min(ck,1.)*.75); lN=vec3((s2.xy-.5)*.10,0.); lR=.16+.25*c.r; }
      float wetK=1.-smoothstep(.02,.44,vW.y); low=mix(low,vec3(.10,.33,.36),wetK*sea); // the green foot of the ice at the water
      diffuseColor.rgb=mix(low,snow,sK); gN=mix(lN,gN,sK); gR=mix(lR,gR,sK); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.42,.45),wetK*sea*.75);
      // snow that creeps over the ground like smoke
      if(uBlow>.01){ vec2 w=q*vec2(.045,.36); float v1=texture2D(tN,w-vec2(uNt*.30,0.)).r, v2=texture2D(tN,w*2.3-vec2(uNt*.52,.3)).r, v=smoothstep(.50,.78,v1*.62+v2*.44)*uBlow; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.93,.95,.98),v*.62); gN*=1.-v*.7; sK=max(sK,v); }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;').replace('#include <normal_fragment_maps>', 'normal=normalize(normal+(viewMatrix*vec4(gN.x,0.,gN.y,0.)).xyz);').replace('#include <lights_fragment_end>', GLOW).replace('#include <opaque_fragment>', GLITTER + '\n#include <opaque_fragment>');
  }; return m;
}
/** Floes, blocks and icebergs. Snow lies on what faces up; the sides are blue, and greener towards the water. Works for one mesh and for many copies. */
export function iceMaterial(THREE, o = {}) {
  const m = new THREE.MeshStandardMaterial({ roughness: .5, metalness: 0, vertexColors: true }), berg = o.berg ? 1 : 0; m.customProgramCacheKey = () => 'nvice' + berg;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); s.vertexShader = 'varying vec3 vW,vL,vN0; varying float vSd; varying vec2 vG;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec4 iw=vec4(transformed,1.); vec3 in0=normal; vSd=0.; vec3 sc=vec3(1.);
      #ifdef USE_INSTANCING
        iw=instanceMatrix*iw; sc=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz)); in0=mat3(instanceMatrix)*(normal/(sc*sc)); vSd=fract(sc.x*7.31+sc.y*3.17);
      #endif
      vL=transformed*sc+vSd*31.; vG=vL.xz; vW=(modelMatrix*iw).xyz; vN0=normalize(mat3(modelMatrix)*in0);`);
    s.fragmentShader = 'varying vec3 vW,vL,vN0; varying float vSd; varying vec2 vG; float sK; vec3 gN; float gR,gT;\n' + COMMON + s.fragmentShader.replace('#include <color_fragment>', `
      vec3 wn=normalize(vN0); vec4 a=texture2D(tN,vL.xz*.045+vSd), b=texture2D(tN,vL.xz*.21), sd=texture2D(tN,vec2(vL.x+vL.z,vL.y*2.6)*${berg ? '.030' : '.16'}), s2=texture2D(tS,vL.xz*.29), s3=texture2D(tS,vec2(vL.x+vL.z*.7,vL.y)*${berg ? '.10' : '.55'}); float ao=vColor.r;
      sK=smoothstep(.48,.72,wn.y+(b.r-.5)*.30+(uSnow-.6)*.18)*smoothstep(.10,.34,vW.y+(b.r-.5)*.16);
      vec3 blue=mix(vec3(.30,.60,.70),vec3(.62,.80,.86),smoothstep(.28,.72,sd.r)*.8+.2*b.r); ${berg ? 'blue=mix(blue,vec3(.80,.89,.93),smoothstep(.35,.75,a.r+sd.g*.3)); blue=mix(blue,vec3(.13,.46,.66),(1.-smoothstep(.0,.05,sd.a))*.7);' : ''}
      float w=1.-smoothstep(-.10,.30,vW.y); blue=mix(blue,vec3(.09,.42,.44),w*.85); float deep=clamp(-vW.y*.8,0.,1.); blue=mix(blue,vec3(.05,.34,.37),deep);
      diffuseColor.rgb=mix(blue*mix(vec3(.36,.60,.74),vec3(1.),ao),vec3(.87,.905,.945)*(.88+.14*a.r)*mix(vec3(.62,.74,.86),vec3(1.),ao),sK); gN=mix(vec3((s3.xy-.5)*.8,0.),vec3((s2.xy-.5)*1.0,0.),sK); gR=mix(mix(.34,.14,w),.86,sK); gT=(1.-sK)*(.35+.65*(1.-ao));`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;').replace('#include <normal_fragment_maps>', 'normal=normalize(normal+(viewMatrix*vec4(gN.x,gN.y*(1.-sK)*.6,gN.y*sK,0.)).xyz*.8);')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        #if NUM_DIR_LIGHTS > 0
        { float nl=dot(normal,directionalLights[0].direction), bk=pow(max(dot(-geometryViewDir,directionalLights[0].direction),0.),3.); reflectedLight.directDiffuse+=directionalLights[0].color*RECIPROCAL_PI*(diffuseColor.rgb*vec3(.05,.11,.17)*smoothstep(-.55,.10,nl)*(1.-smoothstep(.0,.55,nl))+vec3(.03,.17,.20)*gT*(.35+bk*1.3)); }
        #endif`).replace('#include <opaque_fragment>', GLITTER + '\n#include <opaque_fragment>');
  }; return m;
}

// ---------- shapes of ice ----------
const tint = (g, f) => { const p = g.attributes.position, c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) c.fill(f(p.getX(i), p.getY(i), p.getZ(i)), i * 3, i * 3 + 3); g.setAttribute('color', new c.constructor.THREE.BufferAttribute(c, 3)); return g; };
/** A floe: a broken plate with a raised rim, straight breaks and a foot under water. Radius 1, height in metres (0 = the water). */
function floe(THREE, seed, many) {
  const r = rng(seed), nc = 5 + (r() * 4 | 0), cs = Array.from({ length: nc }, (_, i) => ({ a: (i + .15 + r() * .7) / nc * 6.2832, r: .80 + r() * .24 })), R = a => { a = (a % 6.2832 + 6.2832) % 6.2832; let i = 0; while (i < nc && cs[i].a < a) i++; const p = cs[(i + nc - 1) % nc], q = cs[i % nc], a0 = p.a - (i === 0 ? 6.2832 : 0), a1 = q.a + (i === nc ? 6.2832 : 0), x0 = Math.cos(a0) * p.r, y0 = Math.sin(a0) * p.r, x1 = Math.cos(a1) * q.r, y1 = Math.sin(a1) * q.r, c = Math.cos(a), s = Math.sin(a), d = c * (y1 - y0) - s * (x1 - x0); return Math.min(1.08, Math.abs((x0 * (y1 - y0) - y0 * (x1 - x0)) / (Math.abs(d) < 1e-4 ? 1e-4 : d))); };
  const N = many ? 34 : 18, pos = [], nor = [], col = [], tri = (a, b, c, na, nb, nc2, k) => { for (const [v, n] of [[a, na], [b, nb], [c, nc2]]) { pos.push(...v); nor.push(...n); col.push(k, k, k); } }, f = (i, k, y, o = 0) => { const a = i / N * 6.2832, q = R(a) * (k + o * (hash(i % N, seed * 9) - .5)); return [Math.cos(a) * q, y, Math.sin(a) * q]; };
  const cr = (a, b, c) => { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1; return n.map(q => q / l); }, UP = [0, 1, 0];
  const top = [[0, .34], [.45, .35], [.80, .37], [.93, .47], [.985, .40]], side = [[.985, .40, 0], [1, .24, .03], [.985, .02, .05], [1.05, -.22, .05], [1.02, -.62, .08], [.70, -1.05, .10], [0, -1.12, 0]], bump = (x, z) => (noise(x * 3 + seed * 5, z * 3) - .5) * .16;
  for (let i = 0; i < N; i++) for (let j = 0; j < top.length - 1; j++) { const A = f(i, top[j][0], top[j][1]), B = f(i + 1, top[j][0], top[j][1]), C = f(i + 1, top[j + 1][0], top[j + 1][1]), D = f(i, top[j + 1][0], top[j + 1][1]); for (const v of [A, B, C, D]) if (j < 3 || v !== C && v !== D) v[1] += bump(v[0], v[2]) * (Math.hypot(v[0], v[2]) < .9 ? 1 : .4); const n = j < 2 ? UP : null, k = 1; if (j) tri(A, C, B, n || cr(A, C, B), n || cr(A, C, B), n || cr(A, C, B), k); tri(A, D, C, n || cr(A, D, C), n || cr(A, D, C), n || cr(A, D, C), k); }
  for (let i = 0; i < N; i++) for (let j = 0; j < side.length - 1; j++) { const s0 = side[j], s1 = side[j + 1], A = f(i, s0[0], s0[1], s0[2]), B = f(i + 1, s0[0], s0[1], s0[2]), C = f(i + 1, s1[0], s1[1], s1[2]), D = f(i, s1[0], s1[1], s1[2]), k = clamp(.95 - (.4 - s1[1]) * .75, .25, 1); const n1 = cr(A, C, B), n2 = cr(A, D, C); tri(A, C, B, n1, n1, n1, k); if (j < side.length - 2) tri(A, D, C, n2, n2, n2, k); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.userData.R = R; return g;
}
