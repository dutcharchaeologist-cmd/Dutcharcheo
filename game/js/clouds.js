// Clouds with real volume. A ray is marched through a layer of 3D noise for every direction of the sky dome.
// That is far too heavy for every frame, so 1/16 of the dome is refreshed each frame and finished domes fade into each other.
import * as THREE from '../vendor/three.module.min.js';

export const cloudU = { uC0: { value: null }, uC1: { value: null }, uCM: { value: 0 }, uCW: { value: null }, uCO: { value: new THREE.Vector4(0, 0, 0, 0) }, uCS: { value: 0 } };
/** GLSL: cshade(place in metres) = how much sun gets past the clouds there. Same weather map as the clouds themselves. */
export const cloudShade = `uniform sampler2D uCW; uniform vec4 uCO; uniform float uCS;
  float cshade(vec2 p){ vec2 q=p*.001+uCO.xy+uCO.zw; float c=texture2D(uCW,q*.0135).r*.66+texture2D(uCW,q*.052+.37).g*.34; return 1.-uCS*smoothstep(.485,.60,c+(texture2D(uCW,q*.31).b-.5)*.05); }`;
/** GLSL: cl(direction, lod) gives cloud colour (premultiplied) and cover. */
export const cloudFn = `uniform sampler2D uC0,uC1; uniform float uCM;
  vec4 cl(vec3 d,float lod){ vec2 u=d.xz/(1.+max(d.y,0.))*.49+.5; return mix(textureLod(uC0,u,lod),textureLod(uC1,u,lod),uCM); }`;

export function makeClouds(R, U, volume, weather, high) {
  const N = high ? 1024 : 512, TILES = 16, mk = () => new THREE.WebGLRenderTarget(N, N, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
  let prev = mk(), cur = mk(), work = mk(), tile = 0; const off = new THREE.Vector2(3.1, 7.7), light = { value: new THREE.Vector3() }, seed = { value: 0 }, lit = { value: 1 };
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, blending: THREE.NoBlending, defines: { STEPS: high ? 56 : 30, LSTEPS: high ? 6 : 4 },
    uniforms: { uN: { value: volume }, uW: { value: weather }, uSunC: U.uSunC, uZen: U.uZen, uHor: U.uHor, uStorm: U.uStorm, uOff: { value: off }, uL: light, uSeed: seed, uLit: lit, uH: { value: null }, uKeep: { value: 0 } },
    vertexShader: 'varying vec2 vU; void main(){ vU=position.xy; gl_Position=vec4(position.xy,0.,1.); }',
    fragmentShader: `precision highp sampler3D; varying vec2 vU; uniform sampler3D uN; uniform sampler2D uW; uniform vec3 uSunC,uZen,uHor,uL; uniform float uStorm,uSeed,uLit; uniform vec2 uOff; uniform sampler2D uH; uniform float uKeep;
      const float RP=70., H0=.95, H1=3.7; // kilometres: planet (small, so the layer curves down to the horizon), cloud base, cloud top
      float hit(float y,float h){ float b=RP*y; return -b+sqrt(b*b+h*h+2.*RP*h); }
      float cover(vec2 p){ return texture2D(uW,p*.0135).r*.66+texture2D(uW,p*.052+.37).g*.34; }
      float dens(vec3 p,float h,bool fine){
        vec2 q=p.xz+uOff; float c=cover(q), lo=mix(.485,.20,uStorm), k=clamp((c-lo)/mix(.17,.34,uStorm),0.,1.); if(k<=0.) return 0.;
        float top=mix(.16,1.,k*k*(3.-2.*k)); float prof=smoothstep(0.,.07,h)*(1.-smoothstep(top*.45,top,h));
        float s=texture(uN,vec3(q.x,h*1.5+.2,q.y)*vec3(.27,.46,.27)).r; float d=prof*(k*.85+.35)+s*1.15-.62*(1.-uStorm*.35); if(d<=0.) return 0.;
        if(fine){ vec3 e=texture(uN,vec3(q.x,p.y*1.3,q.y)*1.45+vec3(0.,uSeed*.0,0.)).rgb; float er=e.g*.62+e.b*.38; d-=(1.-er)*.46*(1.-smoothstep(.25,.95,d))*mix(1.,.6,h); }
        return clamp(d,0.,1.);
      }
      float hg(float c,float g){ return (1.-g*g)/pow(1.+g*g-2.*g*c,1.5)*.0796; }
      void main(){ vec2 e=vU/.98; float r2=dot(e,e); if(r2>1.06){ gl_FragColor=vec4(0.); return; } vec3 d=vec3(2.*e.x,1.-r2,2.*e.y)/(1.+r2); d.y=max(d.y,.004); d=normalize(d);
        float a=hit(d.y,H0), b=min(hit(d.y,H1),a+16.), dt=(b-a)/float(STEPS); float j=fract(52.9829*fract(dot(gl_FragCoord.xy+uSeed*5.588,vec2(.06711,.00584))));
        float T=1., tw=0., td=0.; vec3 C=vec3(0.); float mu=dot(d,uL), ph=mix(hg(mu,.72),hg(mu,-.18),.42)*6.2+.42;
        vec3 sunc=uSunC*uLit*2.15;
        for(int i=0;i<STEPS;i++){ float t=a+(float(i)+j)*dt; vec3 p=d*t; float alt=length(vec3(p.x,p.y+RP,p.z))-RP, h=(alt-H0)/(H1-H0); p.y=alt; float de=dens(p,h,true); if(de<=.003) continue;
          float od=0., st=.055; vec3 lp=p; for(int k=0;k<LSTEPS;k++){ lp+=uL*st; od+=dens(lp,(lp.y-H0)/(H1-H0),k<2)*st; st*=1.75; }
          float sh=max(exp(-od*13.),.34*exp(-od*2.6)), pw=1.-.75*exp(-de*5.); vec3 amb=mix(uHor*.42+uZen*.16,uZen*.62+uHor*.42,clamp(h*1.25,0.,1.))*mix(1.,.62,uStorm);
          vec3 L=sunc*sh*ph*pw+amb; float ex=exp(-de*dt*20.); vec3 S=mix(L,uHor*1.02,1.-exp(-max(t-3.,0.)*.055)); C+=T*(1.-ex)*S; td+=T*(1.-ex)*t; T*=ex; if(T<.012){ T=0.; break; } }
        float A=1.-T; float edge=smoothstep(.0,.045,d.y); vec4 o=vec4(C*mix(.55,1.,edge),A*mix(.55,1.,edge)); gl_FragColor=mix(o,texture2D(uH,vU*.5+.5),uKeep); }` });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); const tri = new THREE.Mesh(g, m); tri.frustumCulled = false; const s = new THREE.Scene(); s.add(tri); const c = new THREE.Camera();
  const part = (n, count) => { m.uniforms.uH.value = cur.texture; const h = N / TILES, ac = R.autoClear, old = R.getRenderTarget(); work.scissorTest = true; work.scissor.set(0, n * h, N, h * count); R.autoClear = false; R.setRenderTarget(work); R.render(s, c); R.setRenderTarget(old); R.autoClear = ac; };
  const turn = () => { [prev, cur, work] = [cur, work, prev]; cloudU.uC0.value = prev.texture; cloudU.uC1.value = cur.texture; seed.value = (seed.value + 1) % 64; };
  return {
    /** Refresh one strip. wind in km/s; sun or moon as the light. */
    update(dt, env, wind, all) {
      off.x -= wind.x * dt * .012; off.y -= wind.y * dt * .012; const moon = env.night > .5; light.value.set(moon ? -env.sun.x : env.sun.x, Math.max(moon ? -env.sun.y + .12 : env.sun.y, .05), moon ? -env.sun.z : env.sun.z).normalize(); lit.value = moon ? .16 : 1 - env.night * .9;
      const L = light.value, far = .95 / Math.max(L.y, .16); cloudU.uCW.value = weather; cloudU.uCO.value.set(off.x, off.y, L.x * far, L.z * far); cloudU.uCS.value = .50 * (1 - env.storm) * (1 - env.night);
      if (all) { for (let i = 0; i < 3; i++) { m.uniforms.uKeep.value = i / (i + 1); part(0, TILES); turn(); } tile = 0; cloudU.uCM.value = 1; return; }
      m.uniforms.uKeep.value = .55; part(tile, 1); tile++; /* old and new are averaged, which takes the grain out */
      if (tile >= TILES) { turn(); tile = 0; } cloudU.uCM.value = tile / TILES;
    }
  };
}
