// What the land looks like: texture splatting. Six kinds of ground lie in one stack of pictures. Every spot gets a weight for each kind
// (height, slope, green, paths, where rain ran) and where two meet, the highest grains win, so sand lies between the cobbles.
import * as THREE from '../vendor/three.module.min.js';
import { nature, oceanFn } from './sea.js';
import { cloudU, cloudShade } from './clouds.js';
import { clipVert } from './clipmap.js';

export const KINDS = ['sand', 'grass', 'cobble', 'earth', 'moss', 'shell'], groundU = { uT: { value: 0 }, uSunK: { value: 1 }, uBox: { value: new THREE.Vector3(0, 0, 0) } };
export async function loadGround(small) {
  const base = new URL(`../assets/tex/${small ? '' : 'hd/'}`, import.meta.url), n = small ? 256 : 512, c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d', { willReadFrequently: true }), A = new Uint8Array(n * n * 4 * 6), B = new Uint8Array(n * n * 4 * 6);
  const get = async f => { const i = new Image(); i.src = new URL(f + '.webp', base).href; await i.decode(); return i; }, im = await Promise.all(KINDS.flatMap(k => [get(k), get(k + '_n')])), px = i => { g.drawImage(i, 0, 0, n, n); return g.getImageData(0, 0, n, n).data; };
  KINDS.forEach((k, l) => { const a = px(im[l * 2]).slice(), b = px(im[l * 2 + 1]), o = l * n * n * 4; for (let q = 0; q < n * n * 4; q += 4) { const h = (a[q] + a[q + 1] + a[q + 2]) / 3; A[o + q] = a[q]; A[o + q + 1] = a[q + 1]; A[o + q + 2] = a[q + 2]; A[o + q + 3] = h; B[o + q] = b[q]; B[o + q + 1] = b[q + 1]; B[o + q + 2] = b[q + 2]; B[o + q + 3] = 255 - h * .35; } });
  const mk = (d, srgb) => { const t = new THREE.DataArrayTexture(d, n, n, 6); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = small ? 2 : 10; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; }; groundU.uSA = { value: mk(A, true) }; groundU.uSB = { value: mk(B, false) };
}
const SPLAT = `precision highp sampler2DArray; uniform sampler2DArray uSA,uSB; uniform float uT,uSunK; uniform vec3 uBox; varying vec3 vSoil,vW; vec3 gN; float gR;
  const float SC[6]=float[6](.23,.42,.62,.34,.55,.75); const vec3 TI[6]=vec3[6](vec3(.86,.68,.42),vec3(.46,.50,.17),vec3(.64,.58,.50),vec3(.30,.205,.115),vec3(.40,.37,.17),vec3(.88,.80,.66)); const float RO[6]=float[6](.94,.92,.66,.90,.95,.80), BU[6]=float[6](.55,.75,1.15,.9,.9,1.);
  vec3 splat(vec2 p,float y,float slope){
    float m1=texture(uSA,vec3(p*.031,1.)).a, m2=texture(uSA,vec3(p.yx*.0113+.3,4.)).a, m3=texture(uSA,vec3(p*.0071+.7,1.)).a, g=vSoil.x, pc=max(vSoil.y,0.), ps=max(-vSoil.y,0.), gu=max(vSoil.z,0.), dr=max(-vSoil.z,0.);
    float w[6]; w[0]=(1.-g)*(1.-pc)*(1.-ps)+dr*.5; w[1]=g*(1.-gu*.35); w[2]=pc*2.6; w[3]=g*(smoothstep(.25,.8,gu)*.95+smoothstep(.20,.42,slope)*1.1+smoothstep(.60,.80,m1)*.55); w[4]=g*smoothstep(3.9,6.2,y+(m2-.5)*7.)*1.05; w[5]=ps*2.4+smoothstep(.28,.5,y)*(1.-smoothstep(.75,1.15,y))*smoothstep(.48,.72,m1)*.95*(1.-pc);
    vec4 a[6]; float top=0.; for(int i=0;i<6;i++){ a[i]=vec4(0.); if(w[i]<.03) continue; vec2 u=p*SC[i]; if(i==1||i==4) u=mat2(.83,.56,-.56,.83)*u; a[i]=texture(uSA,vec3(u,float(i))); w[i]+=a[i].a*.42; top=max(top,w[i]); }
    vec3 c=vec3(0.); float s=0.; gN=vec3(0.); gR=0.; for(int i=0;i<6;i++){ if(a[i].a==0.) continue; float b=max(0.,w[i]-top+.20); if(b<=0.) continue; vec2 u=p*SC[i]; if(i==1||i==4) u=mat2(.83,.56,-.56,.83)*u; vec4 n=texture(uSB,vec3(u,float(i))); vec3 k=a[i].rgb*TI[i]; if(i==0) k*=.72+.55*texture(uSA,vec3(p.yx*.031+.3,0.)).a; else k*=.66+.60*m3+.18*m1; c+=k*b*n.a; gN.xy+=(n.xy-.5)*vec2(1.,-1.)*BU[i]*b; gR+=RO[i]*b; s+=b; }
    gN/=s; gR/=s; c/=s; float wet=1.-smoothstep(.10,.85,y+(m1-.5)*.3); c*=mix(1.,.52,wet); gR=mix(gR,.38,wet*.75); return c; }
`;
/** clip = settings of the clipmap, or null for the plain far-away mesh (which leaves out what the clipmap already draws). */
export function groundMat(clip) {
  const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 }); m.customProgramCacheKey = () => 'ground' + (clip ? 'clip' : 'far');
  m.onBeforeCompile = sh => { Object.assign(sh.uniforms, groundU, cloudU, { uO: { value: nature.ocean } }, clip?.U); const v = clip && clipVert(clip);
    sh.vertexShader = clip ? v.head + '\n' + sh.vertexShader.replace('#include <beginnormal_vertex>', v.normal).replace('#include <begin_vertex>', v.begin) : 'attribute vec3 soil; varying vec3 vSoil,vW;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvSoil=soil; vW=(modelMatrix*vec4(transformed,1.)).xyz;');
    sh.fragmentShader = oceanFn + cloudShade + SPLAT + sh.fragmentShader.replace('#include <map_fragment>', `${clip ? '' : 'if(uBox.z>0.&&max(abs(vW.x-uBox.x),abs(vW.z-uBox.y))<uBox.z) discard;'}
      vec3 wN=normalize(cross(dFdx(vW),dFdy(vW))); diffuseColor.rgb=splat(vW.xz,vW.y,1.-abs(wN.y));
      if(vW.y<.35){ float dw=clamp(.2-vW.y,0.,6.); vec3 o1=oc(vW.xz/11.+.2,uT/6.4), o2=oc(vW.zx/7.3,uT/5.1+.4); float ca=pow(clamp(1.-abs(o1.x+o2.y)*.85,0.,1.),7.); diffuseColor.rgb*=mix(.62,1.,exp(-dw*2.))+min(ca,.55)*1.5*uSunK*smoothstep(0.,.5,dw)*exp(-dw*.45); }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;').replace('#include <normal_fragment_maps>', 'normal=normalize(normal+(viewMatrix*vec4(gN.x,0.,gN.y,0.)).xyz);').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directDiffuse*=cshade(vW.xz);'); };
  return m;
}
