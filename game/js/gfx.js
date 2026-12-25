// The picture after the 3D scene: reflections in the water, contact shadows, glow, light shafts and film-like colour.
// Only used at high quality. On phones the scene is drawn straight to the screen.
import * as THREE from '../vendor/three.module.min.js';
import { env } from './sea.js';
import { cloudU, cloudShade, cloudFn } from './clouds.js';

const HF = THREE.HalfFloatType, V2 = () => new THREE.Vector2(), VERT = 'varying vec2 vU; void main(){ vU=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
const depthFn = 'uniform sampler2D tD; uniform vec2 uNF; float lin(float d){ return uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x)); }';

export function makeGfx(R, scene, sea) {
  const tri = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3))), S = new THREE.Scene(), C = new THREE.Camera(); tri.frustumCulled = false; S.add(tri);
  const pass = (u, frag, o = {}) => { const m = new THREE.ShaderMaterial({ uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), vertexShader: VERT, fragmentShader: 'varying vec2 vU;' + frag, depthTest: false, depthWrite: false, blending: THREE.NoBlending, toneMapped: false, ...o }); return m; };
  const draw = (m, to) => { tri.material = m; R.setRenderTarget(to); R.render(S, C); };
  const rt = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: HF, depthBuffer: false, ...o });
  const main = rt({ depthBuffer: true, samples: 4 }); main.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
  const mirror = rt({ depthBuffer: true, samples: 2 }), aoA = rt({ type: THREE.UnsignedByteType }), aoB = rt({ type: THREE.UnsignedByteType }), rayA = rt(), rayB = rt(), down = [], up = []; for (let i = 0; i < 6; i++) { down.push(rt()); up.push(rt()); }
  const under = rt({ depthBuffer: true }); under.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); // what lies under water: seabed, hulls, piles (layer 2)
  const vol = rt(), volB = rt(); const on = { shafts: true, mirror: true, ao: true, rays: true, under: true }, uc = new THREE.PerspectiveCamera(); uc.layers.set(2);

  // contact shadows: how much of the space just above each point is blocked
  const ao = pass({ tD: main.depthTexture, uNF: V2(), uP: V2(), uPx: V2(), uSunV: new THREE.Vector3(), uCon: 1 }, `${depthFn} uniform vec2 uP,uPx; uniform vec3 uSunV; uniform float uCon;
    vec3 pos(vec2 u){ float z=lin(texture2D(tD,u).r); return vec3((u*2.-1.)*uP*z,z); }
    void main(){ vec3 p=pos(vU); if(p.z>260.){ gl_FragColor=vec4(1.); return; }
      // shadow of small things the shadow map misses: walk a short way towards the sun and see if something is in front
      float con=0.; if(uCon>.01&&p.z<90.){ vec3 L=vec3(uSunV.xy,-uSunV.z); float len=min(.55,.10+p.z*.022), j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))); for(int i=0;i<10;i++){ vec3 q=p+L*len*(float(i)+.35+j)/10.; if(q.z<.15) break; vec2 u=q.xy/(uP*q.z)*.5+.5; if(u.x<0.||u.x>1.||u.y<0.||u.y>1.) break; float d=q.z-lin(texture2D(tD,u).r); if(d>.012+p.z*.0022&&d<.32+p.z*.01){ con=1.-float(i)*.06; break; } } con*=1.-smoothstep(55.,90.,p.z); } vec3 r=pos(vU+vec2(uPx.x,0.)),l=pos(vU-vec2(uPx.x,0.)),t=pos(vU+vec2(0.,uPx.y)),b=pos(vU-vec2(0.,uPx.y));
      vec3 dx=abs(r.z-p.z)<abs(l.z-p.z)?r-p:p-l, dy=abs(t.z-p.z)<abs(b.z-p.z)?t-p:p-b; vec3 n=normalize(cross(dy,dx)); if(n.z>0.) n=-n;
      float R=min(1.5,p.z*.09), sr=R/(p.z*uP.y)*.5, ang=6.2832*fract(52.9829*fract(dot(floor(gl_FragCoord.xy),vec2(.06711,.00584)))), s=0.; const int N=14;
      for(int i=0;i<N;i++){ float a=(float(i)+.5)/float(N), q=ang+a*17.6; vec2 o=vec2(cos(q)*uP.y/uP.x,sin(q))*sqrt(a)*sr; vec3 v=pos(vU+o)-p; float d2=dot(v,v); s+=max(0.,dot(v,n)/sqrt(d2+.0001)-.08)*max(0.,1.-d2/(R*R)); }
      gl_FragColor=vec4(clamp(1.-s*2.9/float(N),0.,1.),1.-con*uCon,0.,1.); }`);
  const aoBlur = pass({ tD: main.depthTexture, uNF: V2(), t: null, uDir: V2() }, `${depthFn} uniform sampler2D t; uniform vec2 uDir; void main(){ float z=lin(texture2D(tD,vU).r), w=0.; vec2 s=vec2(0.); for(int i=-3;i<=3;i++){ vec2 u=vU+uDir*float(i); float q=max(0.,1.-abs(lin(texture2D(tD,u).r)-z)*3./(1.+z*.05)); s+=texture2D(t,u).rg*q; w+=q; } gl_FragColor=vec4(s/max(w,.001),0.,1.); }`);
  // glow: only light above white spreads, over six sizes
  const dn = pass({ t: null, uPx: V2(), uFirst: 0 }, `uniform sampler2D t; uniform vec2 uPx; uniform float uFirst; vec3 s(vec2 o){ vec3 c=min(texture2D(t,vU+o*uPx).rgb,vec3(60.)); if(uFirst>.5){ float l=max(c.r,max(c.g,c.b)); float k=clamp(l-.62,0.,.76); k=k*k/1.52; c*=max(k,l-1.)/max(l,.001)/(1.+l*.05); } return c; }
    void main(){ vec3 c=s(vec2(0.))*.125; c+=(s(vec2(-2.,2.))+s(vec2(2.,2.))+s(vec2(-2.,-2.))+s(vec2(2.,-2.)))*.03125; c+=(s(vec2(0.,2.))+s(vec2(-2.,0.))+s(vec2(2.,0.))+s(vec2(0.,-2.)))*.0625; c+=(s(vec2(-1.,1.))+s(vec2(1.,1.))+s(vec2(-1.,-1.))+s(vec2(1.,-1.)))*.125; gl_FragColor=vec4(c,1.); }`);
  const upM = pass({ t: null, tB: null, uPx: V2() }, `uniform sampler2D t,tB; uniform vec2 uPx; vec3 s(vec2 o){ return texture2D(t,vU+o*uPx).rgb; } void main(){ vec3 c=s(vec2(0.))*4.+(s(vec2(-1.,0.))+s(vec2(1.,0.))+s(vec2(0.,1.))+s(vec2(0.,-1.)))*2.+s(vec2(-1.,1.))+s(vec2(1.,1.))+s(vec2(-1.,-1.))+s(vec2(1.,-1.)); gl_FragColor=vec4(texture2D(tB,vU).rgb+c/16.*.82,1.); }`);
  // the eye gets used to light and dark: average brightness of the picture, followed slowly
  const eye = new THREE.WebGLRenderTarget(1, 1, { type: HF, depthBuffer: false, magFilter: THREE.NearestFilter, minFilter: THREE.NearestFilter }), lum = pass({ t: main.texture, uK: 1 }, 'uniform sampler2D t; uniform float uK; void main(){ float s=0., w=0.; for(int y=0;y<9;y++) for(int x=0;x<9;x++){ vec2 u=(vec2(float(x),float(y))+.5)/9.; vec3 c=min(texture2D(t,u).rgb,vec3(4.)); float q=1.2-length(u-.5); s+=log(max(dot(c,vec3(.2126,.7152,.0722)),.004))*q; w+=q; } gl_FragColor=vec4(s/w,0.,0.,uK); }'); lum.transparent = true; lum.blending = THREE.NormalBlending; let eyeT = -1;
  // light shafts: bright sky around the sun, smeared away from it, cut off by masts and sails
  const rayMask = pass({ tD: main.depthTexture, t: main.texture, uS: V2(), uA: 1 }, 'uniform sampler2D tD,t; uniform vec2 uS; uniform float uA; void main(){ float sky=step(.99999,texture2D(tD,vU).r); vec2 d=(vU-uS)*vec2(uA,1.); vec3 c=min(texture2D(t,vU).rgb,vec3(6.)); c*=.35+.9*smoothstep(.7,1.9,dot(c,vec3(.3,.6,.1))); gl_FragColor=vec4(c*sky*smoothstep(.75,.0,length(d)),1.); }');
  const ray = pass({ t: null, uS: V2(), uK: .9 }, 'uniform sampler2D t; uniform vec2 uS; uniform float uK; void main(){ vec2 d=(uS-vU)*uK/14.; float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))); vec2 u=vU+d*j; vec3 c=vec3(0.); float w=1., s=0.; for(int i=0;i<14;i++){ c+=texture2D(t,u).rgb*w; s+=w; w*=.93; u+=d; } gl_FragColor=vec4(c/s,1.); }');
  // crepuscular rays: walk along the line of sight through the haze and ask at every step whether a cloud keeps the sun away
  const volM = pass({ tD: main.depthTexture, uNF: V2(), uP: V2(), uCam: new THREE.Vector3(), uVM: new THREE.Matrix3(), uL: new THREE.Vector3(0, 1, 0) }, `${depthFn} uniform vec2 uP; uniform vec3 uCam,uL; uniform mat3 uVM; ${cloudShade} ${cloudFn}
    // beams: the clouds you see between a spot and the sun throw their shadow over that spot
    float gaps(vec3 w){ float s=0., k=0.; for(int i=0;i<14;i++){ float f=(float(i)+.5)/14.; f=.02+.90*f*f; vec3 d=normalize(mix(uL,w,f)); if(d.y<.012) break; float q=1.-f*.75; s+=exp(-cl(d,1.).a*3.6)*q; k+=q; } return s/max(k,1e-3); }
    void main(){ float z=min(lin(texture2D(tD,vU).r),1500.); vec3 v=vec3((vU*2.-1.)*uP,-1.), w=uVM*v; float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))), s=0., k=0.; const int N=26; for(int i=0;i<N;i++){ float t=z*pow((float(i)+j)/float(N),1.6); vec3 p=uCam+w*t; float a=exp(-max(p.y,0.)/170.)*(.35+t/900.); s+=cshade(p.xz-uL.xz/max(uL.y,.16)*p.y)*a; k+=a; } gl_FragColor=vec4(s/max(k,1e-4),gaps(normalize(w)),0.,1.); }`); Object.assign(volM.uniforms, cloudU);
  const volBlur = pass({ t: vol.texture, uPx: V2() }, 'uniform sampler2D t; uniform vec2 uPx; void main(){ vec2 s=vec2(0.); for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) s+=texture2D(t,vU+vec2(x,y)*uPx*1.3).rg; gl_FragColor=vec4(s/9.,0.,1.); }');
  const fin = pass({ tL: eye.texture, uBloom: .1, tV: volB.texture, uVol: 0, t: main.texture, tD: main.depthTexture, tAO: aoB.texture, tB: up[0].texture, tR: rayB.texture, uNF: V2(), uP: V2(), uRay: 0, uAO: 1, uT: 0, uPx: V2(), uSunV: new THREE.Vector3(), uUpV: new THREE.Vector3(), uSunC: null, uStorm: 0, uNight: 0 }, `${depthFn} uniform sampler2D t,tAO,tB,tR,tV,tL; uniform float uBloom; uniform vec2 uP,uPx; uniform float uVol,uRay,uAO,uT,uStorm,uNight; uniform vec3 uSunV,uSunC,uUpV;
    void main(){ vec3 c=texture2D(t,vU).rgb; vec3 bl=(texture2D(t,vU+vec2(uPx.x,0.)).rgb+texture2D(t,vU-vec2(uPx.x,0.)).rgb+texture2D(t,vU+vec2(0.,uPx.y)).rgb+texture2D(t,vU-vec2(0.,uPx.y)).rgb)*.25; c=max(c+clamp(c-bl,-.12,.12)*.38,0.);
      float dr=texture2D(tD,vU).r, z=lin(dr); if(uAO>.5&&dr<.99999){ vec2 oc=texture2D(tAO,vU).rg; float a=mix(1.,oc.r,1.-smoothstep(90.,240.,z)); c*=mix(vec3(a),vec3(1.),vec3(.12,.07,.03)*(1.-a)); c*=mix(vec3(.50,.55,.66),vec3(1.),oc.g); } // shade is cool, light is warm
      // sunlit haze between you and the distance
      vec3 vd=normalize(vec3((vU*2.-1.)*uP,-1.)); float g=max(dot(vd,uSunV),0.), hz=(1.-exp(-min(z,2600.)*.00055))*step(dr,.99999); vec2 vv=texture2D(tV,vU).rg; float cv=vv.r, av=0.; if(uVol>0.) for(int i=0;i<8;i++){ float a=float(i)*.785; av+=texture2D(tV,vU+vec2(cos(a)*.6,sin(a))*(.13+.08*mod(float(i),2.))).g*.125; } float beam=clamp((vv.g-av)*4.,-.6,1.2), shaft=mix(1.,max(0.,pow(smoothstep(.42,1.02,cv),1.6)*1.4+beam),uVol); c+=uSunC*(pow(g,8.)*.20+pow(g,2.)*.05)*hz*shaft*(1.-uStorm*.85)*(1.-uNight); c+=uSunC*uVol*(.10*pow(g,3.)*(shaft-.72)+.40*pow(g,2.)*beam*(1.-smoothstep(.05,.62,abs(dot(vd,uUpV)))))*(1.-uStorm*.8)*(1.-uNight);
      c+=texture2D(tB,vU).rgb*vec3(1.06,.98,.90)*uBloom+texture2D(tR,vU).rgb*uRay; c*=clamp(pow(mix(.27,.030,uNight)/exp(texture2D(tL,vec2(.5)).r),.30),mix(.76,.90,uNight),mix(1.20,1.15,uNight));
      vec2 v=vU-.5; c*=1.-dot(v,v)*(.62+uStorm*.25); gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      vec3 k=gl_FragColor.rgb; float l=dot(k,vec3(.299,.587,.114)); k=mix(vec3(l),k,1.13-uStorm*.18);
      k=mix(k,k*k*(3.-2.*k),.46); k+=.055*k*(1.-k)*(1.-smoothstep(0.,.45,l)); k=k*.985+.008; // contrast: an S-curve, black never quite empty
      k+=mix(vec3(-.004,.002,.009),vec3(.018,.006,-.014),l)*(1.-uNight*.5); // teal shadows, warm light
      // film grain: soft clumps instead of loose dots, strongest in the half-dark
      vec2 gp=gl_FragCoord.xy/1.35+vec2(fract(uT*7.13)*311.,fract(uT*5.71)*173.), gi=floor(gp), gf=smoothstep(0.,1.,fract(gp)); vec4 gn=fract(sin(vec4(dot(gi,vec2(12.9898,78.233)),dot(gi+vec2(1.,0.),vec2(12.9898,78.233)),dot(gi+vec2(0.,1.),vec2(12.9898,78.233)),dot(gi+1.,vec2(12.9898,78.233))))*43758.5453); float gr=mix(mix(gn.x,gn.y,gf.x),mix(gn.z,gn.w,gf.x),gf.y)-.5; k+=gr*mix(.044,.014,smoothstep(.10,.95,l))*(1.-uNight*.25)*vec3(1.,.96,1.06); gl_FragColor=vec4(k,1.); }`, { toneMapped: true });

  // ----- mirrored view of ships and islands, for the water -----
  const mc = new THREE.PerspectiveCamera(), P0 = new THREE.Vector3(), rot = new THREE.Matrix4(), look = new THREE.Vector3(), plane = new THREE.Plane(), cp = new THREE.Vector4(), q = new THREE.Vector4(), bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1), black = new THREE.Color(0);
  function reflectScene(cam) {
    P0.setFromMatrixPosition(cam.matrixWorld); const y0 = sea.U.uReflY.value; sea.U.uReflOn.value = on.mirror && P0.y - y0 > .1 ? 1 : 0; if (!sea.U.uReflOn.value) return; rot.extractRotation(cam.matrixWorld);
    look.set(0, 0, -1).applyMatrix4(rot); mc.position.set(P0.x, 2 * y0 - P0.y, P0.z); mc.up.set(0, 1, 0).applyMatrix4(rot); mc.up.y *= -1; look.y *= -1; look.add(mc.position); mc.lookAt(look); mc.near = cam.near; mc.far = 1400; mc.updateMatrixWorld(); mc.projectionMatrix.copy(cam.projectionMatrix);
    sea.U.uRM.value.copy(bias).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse);
    plane.set(new THREE.Vector3(0, 1, 0), .25 - y0).applyMatrix4(mc.matrixWorldInverse); cp.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant); const e = mc.projectionMatrix.elements; // cut off what is under water
    q.set((Math.sign(cp.x) + e[8]) / e[0], (Math.sign(cp.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); cp.multiplyScalar(2 / cp.dot(q)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1; e[14] = cp.w; mc.projectionMatrixInverse.copy(mc.projectionMatrix).invert();
    const a = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; R.setRenderTarget(mirror); R.setClearColor(black, 0); R.clear(); R.render(scene, mc); R.shadowMap.autoUpdate = a; sea.U.uRefl.value = mirror.texture;
  }

  function underScene(cam) { sea.U.uUnderOn.value = on.under ? 1 : 0; if (!on.under) return; cam.matrixWorld.decompose(uc.position, uc.quaternion, uc.scale); uc.updateMatrixWorld(); uc.projectionMatrix.copy(cam.projectionMatrix); uc.projectionMatrixInverse.copy(cam.projectionMatrixInverse); const a = R.shadowMap.autoUpdate, bg = scene.background; R.shadowMap.autoUpdate = false; R.setRenderTarget(under); R.setClearColor(black, 0); R.clear(); R.render(scene, uc); R.shadowMap.autoUpdate = a; sea.U.uUnder.value = under.texture; sea.U.uUnderD.value = under.depthTexture; sea.U.uView.value.set(cam.near, cam.far, 1 / w, 1 / h); }

  let w = 0, h = 0; const sv = new THREE.Vector3();
  return {
    on,
    size(W, H) { w = Math.max(2, W | 0); h = Math.max(2, H | 0); const f = (t, k) => t.setSize(Math.max(1, w / k | 0), Math.max(1, h / k | 0)); f(main, 1); f(mirror, 2); f(under, 2); f(aoA, 2); f(aoB, 2); f(rayA, 4); f(rayB, 4); f(vol, 4); f(volB, 4); for (let i = 0; i < 6; i++) { f(down[i], 2 << i); f(up[i], 2 << i); } },
    render(cam) {
      const ac = R.autoClear; R.autoClear = true; reflectScene(cam); underScene(cam); R.setClearColor(black, 1); R.setRenderTarget(main); R.render(scene, cam); R.autoClear = false;
      const tan = Math.tan(cam.fov * Math.PI / 360), nf = [cam.near, cam.far], P = [tan * cam.aspect, tan], px = (m, a, b) => m.uniforms.uPx.value.set(1 / a, 1 / b);
      fin.uniforms.uAO.value = on.ao ? 1 : 0; if (on.ao) { ao.uniforms.uNF.value.set(...nf); ao.uniforms.uP.value.set(...P); px(ao, w, h); ao.uniforms.uSunV.value.copy(env.sun).transformDirection(cam.matrixWorldInverse); ao.uniforms.uCon.value = Math.max(0, 1 - env.night * 1.2 - env.storm * .8) * Math.min(1, Math.max(0, env.sun.y * 9)); draw(ao, aoA); aoBlur.uniforms.uNF.value.set(...nf); aoBlur.uniforms.t.value = aoA.texture; aoBlur.uniforms.uDir.value.set(1.4 / aoA.width, 0); draw(aoBlur, aoB); aoBlur.uniforms.t.value = aoB.texture; aoBlur.uniforms.uDir.value.set(0, 1.4 / aoA.height); draw(aoBlur, aoA); fin.uniforms.tAO.value = aoA.texture; }
      { const dt = eyeT < 0 ? 9 : Math.abs(env.t - eyeT); eyeT = env.t; lum.uniforms.uK.value = Math.max(.02, 1 - Math.exp(-dt * 1.6)); draw(lum, eye); } let src = main; down.forEach((d, i) => { dn.uniforms.t.value = src.texture; dn.uniforms.uFirst.value = i ? 0 : 1; px(dn, src.width, src.height); draw(dn, d); src = d; }); let low = down[5]; for (let i = 4; i >= 0; i--) { upM.uniforms.t.value = low.texture; upM.uniforms.tB.value = down[i].texture; px(upM, low.width, low.height); draw(upM, up[i]); low = up[i]; }
      sv.copy(env.sun).transformDirection(cam.matrixWorldInverse); fin.uniforms.uSunV.value.copy(sv); fin.uniforms.uUpV.value.set(0, 1, 0).transformDirection(cam.matrixWorldInverse); const seen = -sv.z; let k = 0;
      if (on.rays && seen > .05 && env.night < .6) { const p = P0.copy(env.sun).multiplyScalar(2000).add(cam.position).project(cam), sx = p.x * .5 + .5, sy = p.y * .5 + .5; k = Math.min(1, (seen - .05) * 2.2) * (1 - env.storm * .95) * (1 - env.night) * Math.max(0, 1 - Math.max(0, Math.abs(p.x) - 1, Math.abs(p.y) - 1) * 1.2) * .30; if (k > .004) { rayMask.uniforms.uS.value.set(sx, sy); rayMask.uniforms.uA.value = w / h; draw(rayMask, rayA); ray.uniforms.uS.value.set(sx, sy); ray.uniforms.uK.value = .85; ray.uniforms.t.value = rayA.texture; draw(ray, rayB); ray.uniforms.uK.value = .16; ray.uniforms.t.value = rayB.texture; draw(ray, rayA); fin.uniforms.tR.value = rayA.texture; } }
      fin.uniforms.uVol.value = on.shafts && env.night < .8 ? 1 : 0; if (fin.uniforms.uVol.value) { const q = volM.uniforms; q.uNF.value.set(...nf); q.uP.value.set(...P); q.uCam.value.copy(cam.position); q.uVM.value.setFromMatrix4(cam.matrixWorld); q.uL.value.copy(env.sun); draw(volM, vol); px(volBlur, vol.width, vol.height); draw(volBlur, volB); }
      const u = fin.uniforms; u.uRay.value = k; u.uBloom.value = .070 + env.night * .10 + env.storm * .02; u.uNF.value.set(...nf); u.uP.value.set(...P); u.uPx.value.set(1 / w, 1 / h); u.uT.value = env.t; u.uSunC.value = sea.U.uSunC.value; u.uStorm.value = env.storm; u.uNight.value = env.night; draw(fin, null); R.autoClear = ac;
    }
  };
}
