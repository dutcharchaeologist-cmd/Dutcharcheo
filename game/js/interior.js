// Interior mapping: behind every window lies a room that does not exist as a model. For each pixel of glass the shader follows
// your line of sight into a box and works out whether you see the floor, a beam, the back wall or the table in between.
import * as THREE from '../vendor/three.module.min.js';
import { roomTex } from './art.js';

export const roomU = { uNightR: { value: 0 }, uDayR: { value: 1 } };
/** Finds every pane in a geometry and stores where each point lies within its own window. M = place of this mesh within its model. */
export function windows(g, M) {
  const P = g.attributes.position, N = g.attributes.normal, n = P.count, win = new Float32Array(n * 4), sd = new Float32Array(n), p = [], v = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(M), nn = [], up = Array.from({ length: n }, (_, i) => i), find = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, key = new Map();
  for (let i = 0; i < n; i++) { p.push(v.fromBufferAttribute(P, i).applyMatrix4(M).clone()); nn.push(new THREE.Vector3().fromBufferAttribute(N, i).applyMatrix3(nm).normalize()); const k = [v.x, v.y, v.z].map(q => Math.round(q * 200)).join(); if (key.has(k)) up[find(i)] = find(key.get(k)); else key.set(k, i); }
  const ix = g.index, T = ix ? ix.count / 3 : n / 3, at = i => ix ? ix.getX(i) : i; for (let t = 0; t < T; t++) { up[find(at(t * 3))] = find(at(t * 3 + 1)); up[find(at(t * 3 + 1))] = find(at(t * 3 + 2)); } const box = new Map(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (let t = 0; t < T; t++) { const [i, j, k] = [at(t * 3), at(t * 3 + 1), at(t * 3 + 2)], r = find(i), area = a.subVectors(p[j], p[i]).cross(b.subVectors(p[k], p[i])).length(); let o = box.get(r); if (!o) box.set(r, o = { best: 0, n: nn[i], v: [] }); const q = o.v.find(e => e.n.dot(nn[i]) > .98); if (q) q.a += area; else o.v.push({ n: nn[i], a: area }); }
  for (const o of box.values()) { o.v.sort((e, f) => f.a - e.a); o.n = o.v[0].n; o.u = c.set(0, 1, 0).cross(o.n).clone().normalize(); o.w = o.n.clone().cross(o.u); o.lo = [9e9, 9e9]; o.hi = [-9e9, -9e9]; } for (let i = 0; i < n; i++) { const o = box.get(find(i)); if (!o) continue; const s = p[i].dot(o.u), t = p[i].dot(o.w); o.lo = [Math.min(o.lo[0], s), Math.min(o.lo[1], t)]; o.hi = [Math.max(o.hi[0], s), Math.max(o.hi[1], t)]; }
  for (let i = 0; i < n; i++) { const o = box.get(find(i)), f = o ? nn[i].dot(o.n) : 0; if (Math.abs(f) < .9) continue; const cu = (o.lo[0] + o.hi[0]) / 2, cv = (o.lo[1] + o.hi[1]) / 2, s = f > 0 ? 1 : -1; win.set([(p[i].dot(o.u) - cu) * s, p[i].dot(o.w) - cv, (o.hi[0] - o.lo[0]) / 2, (o.hi[1] - o.lo[1]) / 2], i * 4); sd[i] = Math.abs(Math.sin(cu * 12.9 + cv * 78.2 + o.n.x * 37.7) * 43758.5) % 1; }
  g.setAttribute('win', new THREE.BufferAttribute(win, 4)); g.setAttribute('wseed', new THREE.BufferAttribute(sd, 1));
}
const ROOM = `uniform sampler2D tRoom; uniform float uNightR,uDayR; varying vec4 vWin; varying vec3 vRay; flat in float vSd;
  float h1(float x){ return fract(sin(x*91.7)*4375.85); }
  vec3 room(vec2 p,vec2 h,vec3 r,float s,float lod){ // lod: farther away = a coarser picture, otherwise it would sparkle
    float W=h.x+.7+1.1*h1(s), y0=-h.y-.80, y1=h.y+.42, D=2.4+1.8*h1(s+.3); r.z=max(r.z,.03);
    float tx=((r.x>0.?W:-W)-p.x)/(abs(r.x)<1e-4?1e-4:r.x), ty=((r.y>0.?y1:y0)-p.y)/(abs(r.y)<1e-4?1e-4:r.y), tz=D/r.z, t=min(tx,min(ty,tz)); vec3 q=vec3(p,0.)+r*t, c; float k=floor(h1(s+.7)*4.);
    if(t==tz){ vec2 u=vec2((q.x+W)/(2.*W),(q.y-y0)/(y1-y0)); c=textureLod(tRoom,vec2((k+clamp(u.x,.01,.99))*.25,.5+clamp(u.y,.01,.99)*.5),lod).rgb; }
    else if(t==ty){ if(r.y<0.){ float f=mod(floor(q.x*2.6+40.)+floor(q.z*2.6),2.); c=mix(vec3(.035,.035,.04),vec3(.62,.58,.50),f); } else c=mix(vec3(.10,.06,.035),vec3(.27,.18,.11),step(.30,fract(q.x*1.5))); }
    else { float y=q.y-y0; c=y<.95?vec3(.16,.09,.05)*(.8+.4*step(.08,fract(q.z*2.2))):vec3(.60,.55,.44); if(y<.16) c=mix(vec3(.75,.78,.80),vec3(.16,.28,.52),step(.5,fract(q.z*7.))*.5); }
    // something stands half way into the room
    float z=D*.52, s2=z/r.z; vec2 m=p+r.xy*s2; float far=1.; if(s2<t){ vec2 u=vec2((m.x-(h1(s+.11)-.5)*W*.7)/2.2+.5,(m.y-y0)/2.2); if(u.x>.01&&u.x<.99&&u.y>.0&&u.y<.99){ vec4 o=textureLod(tRoom,vec2((floor(h1(s+.5)*4.)+clamp(u.x,.01,.99))*.25,clamp(u.y,.01,.99)*.5),min(lod,3.)); if(o.a>.4){ c=o.rgb/max(o.a,.01); q=vec3(m,z); far=0.; } } }
    float day=(.10+.62*exp(-q.z*.62))*uDayR; float lit=step(h1(s+.9),.62), cd=distance(q,vec3((h1(s+.11)-.5)*W*.7,y0+1.25,D*.5)); vec3 warm=vec3(1.,.62,.29)*(1.6/(1.+cd*cd*1.1))*lit, o=c*(vec3(.92,.97,1.)*day+warm*(.10+uNightR*1.5)); return mix(o,vec3(1.,.74,.46)*dot(o,vec3(.34,.56,.10)),.42*uNightR); } // by candlelight colours grow softer
`;
export function glassMat() {
  const m = new THREE.MeshStandardMaterial({ color: '#0c1214', roughness: .07, metalness: 0, vertexColors: false }); m.customProgramCacheKey = () => 'room'; const U = { tRoom: { value: roomTex() }, ...roomU };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = 'attribute vec4 win; attribute float wseed; varying vec4 vWin; varying vec3 vRay; flat out float vSd;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      mat4 wM=modelMatrix;
      #ifdef USE_BATCHING
        wM=wM*batchingMatrix;
      #endif
      #ifdef USE_INSTANCING
        wM=wM*instanceMatrix;
      #endif
      vec4 gq=wM*vec4(transformed,1.); vec3 gn=normalize(mat3(wM)*normal), gu=normalize(cross(normalize(mat3(wM)*vec3(0.,1.,0.)),gn)), gv=cross(gn,gu), gd=gq.xyz-cameraPosition; vWin=win; vRay=vec3(dot(gd,gu),dot(gd,gv),dot(gd,-gn)); vSd=wseed;
      #if defined(USE_BATCHING) || defined(USE_INSTANCING)
        vSd+=fract(wM[3].x*.137+wM[3].z*.311); // every house its own rooms. Not for a ship: she moves, and her rooms would change all the time
      #endif
      `);
    s.fragmentShader = ROOM + s.fragmentShader.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      vec2 pane=(vWin.xy+vWin.zw)/vec2(.185,.215), pf=abs(fract(pane)-.5), pi=floor(pane); float lead=vWin.z>0.?smoothstep(.455,.475,max(pf.x,pf.y)):0.; vec2 tl=vec2(h1(pi.x*3.1+pi.y*7.7+vSd),h1(pi.x*5.3+pi.y*2.9+vSd))-.5; normal=normalize(normal+vec3(tl*.055,0.));`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nif(vWin.z>0.) totalEmissiveRadiance=room(vWin.xy,vWin.zw,normalize(vRay),vSd,clamp(log2(max(length(vRay)+2.,1.)*.16),0.,5.))*(1.-lead)*.80; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.045),lead);'); };
  return m;
}
