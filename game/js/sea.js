// Sky, light and water. seaHeight() is the same formula as the vertex shader, so ships float exactly on what you see.
import * as THREE from '../vendor/three.module.min.js';
import { ISLANDS } from './data.js';
import { noiseTex, waterNormals } from './art.js';

const W = [[1, .3, 64, .95], [.8, -.5, 39, .62], [.45, .9, 24, .36], [-.3, 1, 14.5, .2], [1, -.9, 8.5, .1]].map(([x, z, l, a]) => {
  const n = Math.hypot(x, z), k = 6.28318 / l; return { x: x / n * k, z: z / n * k, w: Math.sqrt(9.8 * k) * .82, a };
});
// How rough it is: 1 = a breeze, 1.75 = a fresh North Sea wind. Everything (look, ships, sound) follows this number.
export const ROUGH = 1.75;
export const env = { t: 0, amp: 1, windA: 2.2, windS: 1, day: .30, night: 0, sun: new THREE.Vector3(), storm: 0, flash: 0, boltDir: new THREE.Vector3(0, .2, 1) };

const isl = ISLANDS.map(i => ({ ...i, c: Math.cos(i.rot), s: Math.sin(i.rot) }));
export function shoreDist(x, z) { // 1 = coast, larger = further out (in island radii)
  let m = 9; for (const i of isl) { const dx = x - i.x, dz = z - i.z, u = (dx * i.c + dz * i.s) / i.rx, v = (-dx * i.s + dz * i.c) / i.rz, d = u * u + v * v; if (d < m) m = d; } return Math.sqrt(m);
}
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export function seaHeight(x, z) {
  let h = 0; for (const w of W) h += w.a * (Math.exp(Math.sin(w.x * x + w.z * z - w.w * env.t) - 1) - .466) * 1.25;
  return h * env.amp * (.12 + .88 * ss(1, 1.9, shoreDist(x, z)));
}

// time of day keyframes: elevation of the sun, zenith, horizon, sunlight, deep water, ambient
const K = [
  [-1, '#070d1c', '#131f33', '#5f7fb0', '#06131c', .62], [-.16, '#0f1c36', '#2b3a55', '#6f8cbc', '#081a26', .60], [-.02, '#34507c', '#e08a5c', '#ff9a5c', '#0f2f3c', .55],
  [.12, '#4f7fae', '#f4c68a', '#ffc987', '#123c42', .85], [.35, '#3f78ae', '#dcd9c6', '#ffecc8', '#10454a', 1.0], [1, '#3270ae', '#cadde4', '#fff6e4', '#0f4c54', 1.1]
].map(k => [k[0], ...k.slice(1, 5).map(c => new THREE.Color(c)), k[5]]);

export function makeSea(scene, quality) {
  const noise = noiseTex(), nrm = waterNormals();
  const U = {
    uT: { value: 0 }, uAmp: { value: 1 }, uSun: { value: env.sun }, uZen: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uSunC: { value: new THREE.Color() }, uDeep: { value: new THREE.Color() },
    uNight: { value: 0 }, uStorm: { value: 0 }, uFlash: { value: 0 }, uBolt: { value: env.boltDir }, uFog: { value: .00078 }, uNoise: { value: noise }, uNrm: { value: nrm }, uWind: { value: new THREE.Vector2() }, uC: { value: new THREE.Vector3() }, uSh: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 1, 0)) }, uSd: { value: Array.from({ length: 6 }, () => new THREE.Vector3(1, 1, 0)) },
    uIsl: { value: isl.map(i => new THREE.Vector4(i.x, i.z, i.rx, i.rz)) }, uRot: { value: isl.map(i => new THREE.Vector2(i.c, i.s)) }
  };
  const skyFn = `
    uniform vec3 uSun,uZen,uHor,uSunC,uBolt; uniform float uNight,uStorm,uFlash;
    vec3 sky(vec3 d){ float h=max(d.y,0.); vec3 c=mix(uHor,uZen,1.-exp(-h*3.4)); float s=max(dot(d,uSun),0.); c+=uSunC*(pow(s,6.)*.16+pow(s,60.)*.35)*(1.-uNight*.7)*(1.-uStorm*.9); c+=vec3(.55,.62,.8)*uFlash*(.42+1.1*pow(max(dot(d,uBolt),0.),5.)); return c; }`;

  // ----- sky -----
  const skyM = new THREE.ShaderMaterial({
    uniforms: U, side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
    fragmentShader: `varying vec3 vD; uniform float uT; uniform sampler2D uNoise; uniform vec2 uWind; uniform vec3 uDeep; ${skyFn}
      float cl(vec2 p){ return texture2D(uNoise,p).r*.68+texture2D(uNoise,p*2.7+.31).g*.32; }
      void main(){ vec3 d=normalize(vD); vec3 c=sky(d);
        float s=dot(d,uSun); c+=uSunC*smoothstep(.9993,.9997,s)*3.*(1.-uNight)*(1.-uStorm);
        if(d.y>-.02){
          float y=max(d.y,0.)+.15; vec2 p=d.xz/y*.085-uWind*uT*.0003;
          float n=cl(p), n2=cl(p*2.1+.17+uWind*uT*.0002), den=n*.74+n2*.26; float a=smoothstep(.47-.26*uStorm,.60-.20*uStorm,den);
          vec2 sd=normalize(uSun.xz+.001)*.016; float lit=clamp((den-(cl(p+sd)*.74+cl((p+sd)*2.1+.17+uWind*uT*.0002)*.26))*7.+.60,0.,1.);
          float core=smoothstep(.56,.74,den);
          vec3 hi=mix(uHor,vec3(1.),.35)*.55+uSunC*.62, lo=uZen*.55+uHor*.30; vec3 shade=mix(lo,hi,clamp(lit*(1.-core*.45)+(1.-core)*.18,0.,1.)); shade=mix(shade,uZen*1.7+.012,uNight); shade=mix(shade,(uZen*.55+uHor*.55)*(.42+1.15*clamp(1.15-den*1.35+lit*.18,0.,1.)),uStorm*.9); shade+=vec3(.6,.67,.85)*uFlash*(.55+1.9*pow(max(dot(d,uBolt),0.),6.))*(.35+den);
          float hz=smoothstep(.0,.10,d.y); c=mix(c,shade,a*mix(.25,.96,hz)*smoothstep(-.01,.04,d.y));
          vec2 q=floor(d.xz/(d.y+.4)*240.); float st=fract(sin(dot(q,vec2(12.98,78.2)))*43758.5); c+=vec3(.9,.95,1.)*step(.9972,st)*uNight*(1.-a)*hz*(1.-uStorm);
          float mo=dot(d,normalize(vec3(-uSun.x,-uSun.y+.12,-uSun.z))); c+=vec3(.85,.9,1.)*(smoothstep(.9994,.9997,mo)+pow(max(mo,0.),200.)*.25)*uNight*(1.-a*.8)*(1.-uStorm*.95);
        }
        if(d.y<0.) c=mix(c,uDeep*1.6+uHor*.12,smoothstep(0.,-.12,d.y));
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 20), skyM); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);

  const envScene = new THREE.Scene(); envScene.add(new THREE.Mesh(sky.geometry, skyM)); let pm = null, rt = null, envT = -1, envS = 0; // reflections of the sky on wood and metal

  // ----- water: a polar grid that follows the camera, dense nearby -----
  const NR = quality ? 120 : 84, NA = quality ? 176 : 120, pos = [], idx = [];
  for (let r = 0; r < NR; r++) { const q = r / (NR - 1), R = 1.2 + 150 * q * q * 1.02 + 2600 * Math.pow(q, 7); for (let a = 0; a < NA; a++) { const A = (a + (r % 2) * .5) / NA * 6.28318; pos.push(Math.cos(A) * R, 0, Math.sin(A) * R); } }
  pos.push(0, 0, 0); const mid = NR * NA;
  for (let a = 0; a < NA; a++) idx.push(mid, (a + 1) % NA, a);
  for (let r = 0; r < NR - 1; r++) for (let a = 0; a < NA; a++) { const b = (a + 1) % NA, i = r * NA; idx.push(i + a, i + b, i + NA + a, i + b, i + NA + b, i + NA + a); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  const waves = `const vec4 W[5]=vec4[5](${W.map(w => `vec4(${w.x.toFixed(6)},${w.z.toFixed(6)},${w.w.toFixed(6)},${w.a.toFixed(4)})`).join(',')});`;
  const N = isl.length;
  const shore = `uniform vec4 uIsl[${N}]; uniform vec2 uRot[${N}];
    float shoreD(vec2 p){ float m=81.; for(int i=0;i<${N};i++){ vec2 d=p-uIsl[i].xy; vec2 q=vec2(d.x*uRot[i].x+d.y*uRot[i].y,-d.x*uRot[i].y+d.y*uRot[i].x)/uIsl[i].zw; m=min(m,dot(q,q)); } return sqrt(m); }`;
  const mat = new THREE.ShaderMaterial({
    uniforms: U, transparent: false,
    vertexShader: `uniform float uT,uAmp; uniform vec3 uC; varying vec3 vP; varying vec2 vG; varying float vS,vH; ${waves} ${shore}
      void main(){ vec3 p=position; p.xz+=uC.xz; float s=shoreD(p.xz), at=uAmp*(.12+.88*smoothstep(1.,1.9,s)); float far=1.-smoothstep(700.,1500.,length(position.xz)); float h=0.; vec2 dg=vec2(0.);
        for(int i=0;i<5;i++){ float f=W[i].x*p.x+W[i].y*p.z-W[i].z*uT; float e=exp(sin(f)-1.); h+=W[i].w*(e-.466)*1.25; dg+=W[i].w*1.25*e*cos(f)*W[i].xy; }
        p.y=h*at*far; vG=dg*at; vP=p; vS=s; vH=h*at; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: `uniform float uT,uFog; uniform vec2 uWind; uniform vec4 uSh[6]; uniform vec3 uSd[6]; uniform vec3 uDeep; uniform sampler2D uNoise,uNrm; varying vec3 vP; varying vec2 vG; varying float vS,vH; ${skyFn}
      void main(){ vec3 V=cameraPosition-vP; float dist=length(V); V/=dist; vec2 p=vP.xz;
        float fade=1./(1.+dist*.012);
        vec2 n1=texture2D(uNrm,p*.043+vec2(uT*.018,uT*.007)).xy-.502, n2=texture2D(uNrm,p.yx*.0147-vec2(uT*.009,-uT*.012)).xy-.502, n3=texture2D(uNrm,p*.16+vec2(-uT*.04,uT*.05)).xy-.502;
        vec2 gr=vG+(n1*1.15+n2*1.05+n3*1.35*fade)*(.25+.75*fade); vec3 n=normalize(vec3(-gr.x,1.,-gr.y));
        float nv=max(dot(n,V),0.), F=.03+.80*pow(1.-max(nv,.10+.16*(1.-fade)),4.6); vec3 R=reflect(-V,n); R.y=abs(R.y)+.10+.22*(1.-fade); vec3 refl=sky(normalize(R));
        float day=1.-uNight*.8; float sh=1.-smoothstep(1.,1.75,vS);
        vec3 body=mix(uDeep*.8,uDeep*1.35+vec3(.02,.075,.06)*day,clamp(vH*.45+.35,0.,1.)); body=mix(body,vec3(.30,.52,.44)*(.25+.75*day)*mix(vec3(1.),uSunC,.35),sh*sh*.85);
        float sss=pow(max(dot(V,-normalize(uSun+n*.4)),0.),3.)*max(vH,0.); body+=vec3(.05,.32,.26)*sss*day*.55;
        body*=.55+.6*max(dot(n,uSun),0.)*day+.1;
        vec3 c=mix(body,refl,clamp(F,0.,.92));
        float sp=max(dot(normalize(R),uSun),0.); c+=uSunC*(pow(sp,420.)*2.6+pow(sp,60.)*.16)*(1.-uNight)*(1.-uStorm*.93);
        vec3 M=normalize(vec3(-uSun.x,-uSun.y+.12,-uSun.z)); c+=vec3(.5,.6,.8)*pow(max(dot(normalize(R),M),0.),120.)*.7*uNight*(1.-uStorm*.9); c+=vec3(.5,.58,.75)*uFlash*pow(max(dot(normalize(R),uBolt),0.),14.)*.9;
        float fn=texture2D(uNoise,p*.055+vec2(uT*.006,0.)).b, fl=texture2D(uNoise,p*.017-vec2(0.,uT*.004)).r;
        float st=dot(p,normalize(uWind)), cr=dot(p,normalize(vec2(-uWind.y,uWind.x))); float sk=texture2D(uNoise,vec2(cr*.11,st*.012-uT*.01)).b;
        float crest=smoothstep(.95,1.9,vH+length(vG)*.85)*smoothstep(.46,.66,fn*.72+fl*.34); crest=max(crest,smoothstep(.60,.80,sk*.8+fl*.25)*smoothstep(-.1,1.1,vH)*(.38+.34*uStorm)*(1.-sh));
        float band=sin((vS*20.)+uT*.9+fl*7.)*.5+.5; float surf=(1.-smoothstep(1.03,1.24,vS))*smoothstep(.45,.95,band*.7+fn*.5);
        float dark=0., rim=0.; for(int i=0;i<6;i++){ if(uSd[i].z<-.5) continue; vec2 q=p-uSh[i].xy; q=vec2(q.x*uSh[i].z-q.y*uSh[i].w,q.x*uSh[i].w+q.y*uSh[i].z)/uSd[i].xy;
          if(uSd[i].z<1.5){ float u=q.y*.485+.5, w=(u<.42?mix(.72,1.,smoothstep(0.,.42,u)):1.)*(u>.52?pow(max(0.,1.-pow((u-.52)/.48,2.7)),.6):1.); if(u>.03&&u<.9&&abs(q.x)<w*.86) discard; } vec2 a=abs(q); float e=pow(a.x*a.x*a.x+a.y*a.y*a.y,.3333);
          dark=max(dark,1.-smoothstep(.95,2.0,e)); float sp=uSd[i].z>1.5?.2:uSd[i].z; float wd=.12+.18*sp; rim=max(rim,(1.-smoothstep(1.02,1.05+wd*(.5+fn),e))*smoothstep(.25,.62,fn+sp*.25)); }
        c*=1.-dark*.42; float foam=clamp(rim*.95+crest*.75*(.25+.75*fade)+surf*.85,0.,1.); vec3 fc=(uHor*.45+uSunC*.5)*(.25+.75*day)+.06; c=mix(c,fc,foam*.85);
        float fog=1.-exp(-pow(dist*uFog,1.7)); c=mix(c,sky(normalize(vec3(-V.x,.012,-V.z))),fog);
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  const water = new THREE.Mesh(g, mat); water.frustumCulled = false; scene.add(water);

  // ----- light -----
  const sun = new THREE.DirectionalLight(0xffffff, 2), hemi = new THREE.HemisphereLight(0xffffff, 0x4a5a50, 1);
  sun.castShadow = true; sun.shadow.mapSize.setScalar(quality ? 2048 : 1024); sun.shadow.bias = -.0006; sun.shadow.normalBias = .06;
  const sc = sun.shadow.camera; sc.near = 10; sc.far = 260; scene.add(sun, sun.target, hemi); scene.fog = new THREE.FogExp2(0xffffff, .00085);
  const c1 = new THREE.Color(), c2 = new THREE.Color(), grey = new THREE.Color('#8f8b7c');
  const SZ = new THREE.Color('#29333d'), SH = new THREE.Color('#6c7a80'), SS = new THREE.Color('#8c979b'), SD = new THREE.Color('#0d2a30'); // storm: zenith, horizon, light, deep water
  let span = 0;
  return {
    sky, water, sun, U,
    reflect(R) { const gap = env.t - envT, turn = Math.abs(env.storm - envS) > .12; if (envT >= 0 && gap < (turn ? (quality ? .6 : 3) : quality ? 12 : 45)) return; if (env.flash > .02) return; envT = env.t; envS = env.storm; pm ||= new THREE.PMREMGenerator(R); const n = pm.fromScene(envScene, 0, .1, 50, { size: 64 }); scene.environment = n.texture; rt?.dispose(); rt = n; },
    ships(list) { for (let i = 0; i < 6; i++) { const b = list[i], d = U.uSd.value[i]; if (!b) { d.z = -1; continue; } U.uSh.value[i].set(b.x, b.z, Math.cos(b.yaw), Math.sin(b.yaw)); d.set(b.d.B * .47, b.d.L * .485, Math.min(1, Math.abs(b.speed) / 11) + (b.sinking ? 2 : 0)); } },
    update(dt, cam, focus, size) {
      env.t += dt; env.day = (env.day + dt / 840) % 1;
      const a = (env.day - .25) * 6.28318; env.sun.set(Math.cos(a) * .82, Math.sin(a) * .9 + .06, .46).normalize();
      const e = env.sun.y; let i = 0; while (i < K.length - 2 && e > K[i + 1][0]) i++; const A = K[i], B = K[i + 1], q = Math.min(1, Math.max(0, (e - A[0]) / (B[0] - A[0])));
      U.uZen.value.copy(A[1]).lerp(B[1], q); U.uHor.value.copy(A[2]).lerp(B[2], q); U.uSunC.value.copy(A[3]).lerp(B[3], q); U.uDeep.value.copy(A[4]).lerp(B[4], q);
      env.night = U.uNight.value = 1 - ss(-.14, .04, e); const amb = A[5] + (B[5] - A[5]) * q;
      env.windA += dt * .012 * Math.sin(env.t * .021); const S = env.storm; env.windS = 1 + .16 * Math.sin(env.t * .05) + S * .28; env.amp = ROUGH * (1 + .20 * (1 - S) * Math.sin(env.t * .023) + .08 * Math.sin(env.t * .11) + S * .34);
      const lit = 1 - env.night * .82; U.uStorm.value = S; U.uFlash.value = env.flash; U.uFog.value = .00078 + S * .00105; U.uZen.value.lerp(c1.copy(SZ).multiplyScalar(lit), S * .88); U.uHor.value.lerp(c1.copy(SH).multiplyScalar(lit), S * .86); U.uSunC.value.lerp(c1.copy(SS).multiplyScalar(lit), S * .85); U.uDeep.value.lerp(c1.copy(SD).multiplyScalar(lit), S * .7);
      U.uT.value = env.t; U.uAmp.value = env.amp; U.uWind.value.set(Math.sin(env.windA), Math.cos(env.windA)); U.uC.value.copy(cam.position);
      sky.position.copy(cam.position);
      const dir = c1.copy(U.uSunC.value); sun.color.copy(dir); sun.intensity = 3.3 * (1 - env.night * .72) * (1 - S * .72);
      const L = env.night > .55 ? [-env.sun.x, Math.abs(env.sun.y) + .3, -env.sun.z] : [env.sun.x, Math.max(e, .14), env.sun.z], n = Math.hypot(...L);
      sun.target.position.copy(focus); sun.position.set(focus.x + L[0] / n * 130, focus.y + L[1] / n * 130, focus.z + L[2] / n * 130);
      if (span !== size) { span = size; sc.left = sc.bottom = -size; sc.right = sc.top = size; sc.updateProjectionMatrix(); }
      hemi.color.copy(U.uZen.value).lerp(U.uHor.value, .55); hemi.groundColor.copy(U.uHor.value).multiply(grey); hemi.intensity = 1.9 * amb * (1 + S * .15) + env.flash * 3.2; scene.environmentIntensity = .95 + S * .15; scene.fog.density = .00085 + S * .00125;
      scene.fog.color.copy(c2.copy(U.uHor.value).lerp(U.uZen.value, .06));
    }
  };
}
