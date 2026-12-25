// The sky as physics: sunlight crosses the air and is scattered. Blue bounces off air molecules most (Rayleigh), so the sky is blue
// and a low sun is red: its light has lost the blue on the long way through. Haze near the ground scatters forward (Mie).
import * as THREE from '../vendor/three.module.min.js';

const RE = 6360, RA = 6420, HR = 8, HM = 1.2, BR = [5.802e-3, 13.558e-3, 33.1e-3], BM = 5.2e-3, OZ = [.65e-3, 1.881e-3, .085e-3], G = .78, GAIN = 13, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const exit = (h, mu, R) => { const b = h * mu, c = h * h - R * R, d = b * b - c; return d < 0 ? -1 : -b + Math.sqrt(d); }, dens = h => [Math.exp(-h / HR), Math.exp(-h / HM), Math.max(0, 1 - Math.abs(h - 25) / 15)];
function through(h, mu, out) { // how much sunlight is left after crossing the air from height h towards an angle
  const g = h * h * (1 - mu * mu); if (mu < 0 && g < RE * RE) { out[0] = out[1] = out[2] = 0; return out; } const L = exit(h, mu, RA), n = 12, dt = L / n; let r = 0, m = 0, o = 0; for (let i = 0; i < n; i++) { const t = (i + .5) * dt, y = Math.sqrt(h * h + t * t + 2 * h * t * mu) - RE, d = dens(Math.max(0, y)); r += d[0] * dt; m += d[1] * dt; o += d[2] * dt; } for (let c = 0; c < 3; c++) out[c] = Math.exp(-(r * BR[c] + m * BM * 1.1 + o * OZ[c])); return out;
}
const T = [0, 0, 0];
/** Colour of the sky in one direction, on the processor (for fog, water and lamps). d and s are unit vectors {x, y, z}. */
export function skyColour(d, s, out) {
  const h0 = RE + .05, mu = Math.max(d.y, .015), nu = d.x * s.x + d.y * s.y + d.z * s.z, L = exit(h0, mu, RA), n = 18, pr = .0597 * (1 + nu * nu), pm = .0796 * (1 - G * G) * 1.5 * (1 + nu * nu) / ((2 + G * G) * (1 + G * G - 2 * G * nu) ** 1.5); let r = 0, m = 0, o = 0, t0 = 0; const c = [0, 0, 0];
  for (let i = 0; i < n; i++) { const t1 = L * ((i + 1) / n) ** 2, t = (t0 + t1) / 2, dt = t1 - t0; t0 = t1; const h = Math.sqrt(h0 * h0 + t * t + 2 * h0 * t * mu), y = h - RE, q = dens(y), ms = (h0 * s.y + t * nu) / h; r += q[0] * dt; m += q[1] * dt; o += q[2] * dt; through(h, ms, T); const soft = clamp((ms + .12) / .3, 0, 1); for (let k = 0; k < 3; k++) { const a = Math.exp(-(r * BR[k] + m * BM * 1.1 + o * OZ[k])); c[k] += a * dt * (T[k] * (BR[k] * q[0] * pr + BM * q[1] * pm) + soft * .024 * (BR[k] * q[0] + BM * q[1])); } }
  return out.setRGB(c[0] * GAIN, c[1] * GAIN, c[2] * GAIN);
}
/** Colour of direct sunlight at this height of the sun, 1 = above the air. */
export function sunColour(y, out) { through(RE + .05, Math.max(y, -.04), T); return out.setRGB(T[0], T[1], T[2]); }

export const skyU = { uSkyL: { value: null } };
/** GLSL: scatter(direction) reads the picture made below. */
export const skyLookup = `uniform sampler2D uSkyL; vec3 scatter(vec3 d,vec3 s){ vec2 a=d.xz/max(length(d.xz),1e-4), b=s.xz/max(length(s.xz),1e-4); return texture2D(uSkyL,vec2(acos(clamp(dot(a,b),-.9999,.9999))/3.14159,sqrt(clamp(asin(clamp(d.y,0.,1.))/1.5708,0.,1.)))).rgb; }`;
/** The eye opens up when the sun is low. */
export const adapt = y => 1 + 1.7 * (1 - clamp((y + .06) / .42, 0, 1)) ** 1.5;
/** The same sum for all directions at once, drawn into a small picture: across = angle to the sun, up = height. */
export function makeAtmosphere(R, sun) {
  const rt = new THREE.WebGLRenderTarget(160, 96, { type: THREE.HalfFloatType, depthBuffer: false, magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter }), f = v => v.toExponential(6), v3 = a => `vec3(${a.map(f).join(',')})`;
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, blending: THREE.NoBlending, uniforms: { uY: { value: 0 } }, vertexShader: 'varying vec2 vU; void main(){ vU=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }',
    fragmentShader: `varying vec2 vU; uniform float uY; const float RE=${RE}.,RA=${RA}.; const vec3 BR=${v3(BR)}, OZ=${v3(OZ)}; const float BM=${f(BM)}, G=${G};
      vec3 dn(float h){ return vec3(exp(-h/${HR}.),exp(-h/${HM}),max(0.,1.-abs(h-25.)/15.)); } float ex(float h,float mu){ float b=h*mu; return -b+sqrt(max(0.,b*b-h*h+RA*RA)); } vec3 ab(vec3 o){ return exp(-(o.x*BR+o.y*BM*1.1+o.z*OZ)); }
      vec3 thr(float h,float mu){ if(mu<0.&&h*h*(1.-mu*mu)<RE*RE) return vec3(0.); float dt=ex(h,mu)/12.; vec3 o=vec3(0.); for(int i=0;i<12;i++){ float t=(float(i)+.5)*dt; o+=dn(max(0.,sqrt(h*h+t*t+2.*h*t*mu)-RE))*dt; } return ab(o); }
      void main(){ float az=vU.x*3.14159, el=vU.y*vU.y*1.5708; vec3 d=vec3(cos(el)*cos(az),sin(el),cos(el)*sin(az)); float c=sqrt(max(0.,1.-uY*uY)); vec3 s=vec3(c,uY,0.); float h0=RE+.05, mu=max(d.y,.006), nu=dot(d,s), L=ex(h0,mu), pr=.0597*(1.+nu*nu), pm=.0796*(1.-G*G)*1.5*(1.+nu*nu)/((2.+G*G)*pow(1.+G*G-2.*G*nu,1.5)), t0=0.; vec3 o=vec3(0.), k=vec3(0.);
        for(int i=0;i<28;i++){ float t1=L*pow(float(i+1)/28.,2.), t=(t0+t1)*.5, dt=t1-t0; t0=t1; float h=sqrt(h0*h0+t*t+2.*h0*t*mu), ms=(h0*s.y+t*nu)/h; vec3 q=dn(h-RE); o+=q*dt; float soft=clamp((ms+.12)/.3,0.,1.); k+=ab(o)*dt*(thr(h,ms)*(BR*q.x*pr+BM*q.y*pm)+soft*.024*(BR*q.x+BM*q.y)); } gl_FragColor=vec4(k*${f(GAIN)},1.); }` });
  const S = new THREE.Scene(), tri = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)), m), C = new THREE.Camera(); tri.frustumCulled = false; S.add(tri); skyU.uSkyL.value = rt.texture; let last = 9;
  return () => { if (Math.abs(sun.y - last) < .003) return; last = m.uniforms.uY.value = sun.y; const o = R.getRenderTarget(); R.setRenderTarget(rt); R.render(S, C); R.setRenderTarget(o); };
}
