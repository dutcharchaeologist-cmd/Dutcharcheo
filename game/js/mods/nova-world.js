// Nova Zembla, winter of 1596 to 1597, as a world of its own (like a room, see js/room.js): sky, sea, ice, snow, northern lights, the ship in the ice and the house of driftwood.
// All places are in metres from the middle: x = east, z = south, y = up from the sea.
import { AT, U as LU, coast, groundMaterial, height, now, rng, textures } from './nova-place.js';

const MATS = [['tinted', '#ffffff', null, .85], ['glazed', '#ffffff', null, .26], ['dyed', '#ffffff', 'cloth', .93, 0, .6], ['ember', '#ff5a1a', null, .8], ['flame', '#ffd27a', null, .5], ['metal', '#ffffff', null, .33, .7], ['birch', '#dcc090', 'waxwood', .42, 0, .3], ['find_print', '#eaeaea', 'find_print', 1, 0, 1],
  ['snow', '#dbe2ea', 'snow', .9, 0, 1], ['ice', '#dcebec', 'ice', .55, 0, .8], ['greywood', '#a39a8d', 'wood', .95, 0, 1], ['oldwood', '#977b5b', 'wood', .92, 0, 1], ['plank', '#8d6c4a', 'waxwood', .8, 0, .7], ['canvas', '#a8987c', 'cloth', .96, 0, .7], ['rock', '#b3afa9', 'earth', .92, 0, 1.3], ['nova', '#ffffff', 'nova', .95, 0, .8]];
/** How the light and the weather are. day = hour of the game (its sun and stars follow), sun = [compass direction, height] in radians. */
export const MOODS = {
  august: { day: .30, sun: [2.2, .30], sunI: 3.4, sunC: '#ffe2bd', hemi: 1.3, env: .55, zen: '#5f8fbe', hor: '#d9e2e6', fog: .0022, fogC: '#cfdbe2', snow: .12, blow: .1, stars: 0, aurora: 0 },
  september: { day: .28, sun: [2.6, .17], sunI: 3.0, sunC: '#ffcf9a', hemi: 1.15, env: .5, zen: '#547fb0', hor: '#eadfd3', fog: .0034, fogC: '#d5d9dd', snow: .55, blow: .45, stars: 0, aurora: 0 },
  dusk: { day: .245, sun: [3.0, .065], sunI: 1.9, sunC: '#ff9d5c', hemi: .85, env: .5, zen: '#33507e', hor: '#e8a878', fog: .0050, fogC: '#c79a8c', snow: .35, blow: .55, stars: .25, aurora: 0 },
  night: { day: .02, sun: [.4, .55], sunI: .9, sunC: '#a9c4ff', hemi: .55, env: .9, zen: '#050b1c', hor: '#16283f', fog: .0038, fogC: '#1a2a3e', snow: .2, blow: .3, stars: 1, aurora: 1 },
  dawn: { day: .10, sun: [0, .05], sunI: .75, sunC: '#ffb27a', hemi: .75, env: .9, zen: '#0b1836', hor: '#c98a5e', fog: .0030, fogC: '#5a5f78', snow: .05, blow: .15, stars: .7, aurora: .45 },
  june: { day: .34, sun: [3.6, .42], sunI: 3.9, sunC: '#fff0d4', hemi: 1.4, env: .6, zen: '#4f86bd', hor: '#dfe9ee', fog: .0016, fogC: '#d3e0e8', snow: 0, blow: 0, stars: 0, aurora: 0 }
};
let loading = null;
export const loadNova = g => loading ||= (MATS.forEach(m => g.defMat(...m)), g.load(['nova']).then(() => { for (const [n, c, k] of [['ember', '#ff4408', 1.6], ['flame', '#ffb040', 2.2]]) { const m = g.mat(n); m.emissive.set(c); m.emissiveIntensity = k; } g.mat('canvas').side = g.THREE.DoubleSide; return g.has('bh_walls'); }, () => { loading = null; return false; }));

export function makeWorld(g) {
  const { THREE, env, clamp, lerp, quality: many } = g, group = new THREE.Group(), ox = -26000, oz = 2400, oy = 60; group.position.set(ox, oy, oz); group.visible = false; const C = s => new THREE.Color(s), ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  textures(THREE, !many); LU.tN.value = textures.noise; LU.tS.value = textures.snow; LU.uWd.value = new THREE.Vector2(.83, .55); LU.uSunD.value = new THREE.Vector3(0, 1, 0); LU.uSunL.value = new THREE.Color(); const SU = { uZen: { value: C('#5f8fbe') }, uHor: { value: C('#d9e2e6') }, uSunD: LU.uSunD, uSunC: { value: C('#fff') }, uStar: { value: 0 }, uAur: { value: 0 }, uT: LU.uNt, uMir: { value: 0 }, uFogK: { value: .002 }, uFogC: { value: C('#cfdbe2') } };

  // ----- land and fast ice -----
  const n = many ? 200 : 112, GEO = new THREE.PlaneGeometry(2, 2, n, n).rotateX(-Math.PI / 2), XY = Float32Array.from(GEO.attributes.position.array), K = new Float32Array((n + 1) * (n + 1) * 4), paths = []; GEO.setAttribute('k', new THREE.BufferAttribute(K, 4)); const ground = new THREE.Mesh(GEO, groundMaterial(THREE, many)); ground.receiveShadow = true; ground.frustumCulled = false; group.add(ground); const MX = -14, MZ = 4;
  /** Builds the shape again, after `now` has changed. path = [[x, z], ...] trodden snow. */
  function shape(path) {
    if (path) { paths.length = 0; paths.push(...path); } const p = GEO.attributes.position; for (let i = 0; i < p.count; i++) { const u = XY[i * 3], v = XY[i * 3 + 2], m = Math.max(Math.abs(u), Math.abs(v)), r = m < 1e-4 ? 0 : (m * 96 + Math.pow(m, 4.2) * 760) / m, x = MX + u * r, z = MZ + v * r, h = height(x, z); let t = 0; for (let q = 0; q < paths.length - 1; q++) { const [a, b] = paths[q], [c, d] = paths[q + 1], e = c - a, f = d - b, k = clamp(((x - a) * e + (z - b) * f) / (e * e + f * f), 0, 1); t = Math.max(t, 1 - ss(.7, 1.9, Math.hypot(x - a - e * k, z - b - f * k))); } p.setXYZ(i, x, Math.max(h, -1.5) - t * .07, z); K.set([coast(x, z) > -1.5 ? 1 : 0, 0, now.snow - .5, t], i * 4); } p.needsUpdate = GEO.attributes.k.needsUpdate = true; GEO.computeVertexNormals();
  }

  // ----- sky: a gradient, sun or moon, stars, and curtains of northern lights -----
  const NOISE = 'float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1.,0.)),f.x),mix(h2(i+vec2(0.,1.)),h2(i+vec2(1.,1.)),f.x),f.y); }';
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 40, 24), new THREE.ShaderMaterial({ uniforms: SU, side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
    fragmentShader: `uniform vec3 uZen,uHor,uSunD,uSunC; uniform float uStar,uAur,uT,uMir; varying vec3 vD; ${NOISE}
      void main(){ vec3 d=normalize(vD); float h=max(d.y,0.); vec3 c=mix(uHor,uZen,1.-exp(-h*3.6)); float s=max(dot(d,uSunD),0.); c+=uSunC*(pow(s,6.)*.10+pow(s,60.)*.22)*exp(-h*1.4)*(1.-uStar*.55); c+=uSunC*smoothstep(.99965,.99985,s)*(1.-uMir)*(uStar>.6?1.2:9.);
        // streaks of high cloud
        float cl=n2(d.xz/(h+.12)*vec2(1.1,3.2)+uT*.004)*.6+n2(d.xz/(h+.12)*vec2(2.6,7.))*.4; c=mix(c,uHor*1.04+uSunC*.05,smoothstep(.52,.82,cl)*.42*smoothstep(.02,.22,h)*(1.-uStar*.8));
        vec2 q=floor(d.xz/(d.y+.4)*230.); float st=fract(sin(dot(q,vec2(12.98,78.2)))*43758.5); c+=vec3(.9,.95,1.)*step(.9966,st)*uStar*smoothstep(.02,.2,d.y)*(.7+.3*sin(uT*3.+st*900.));
        if(uAur>.01&&d.y>.02){ vec2 a=d.xz/(d.y+.10); vec3 g=vec3(0.); for(int i=0;i<3;i++){ float f=float(i), w=a.y*.9+f*1.3+sin(a.x*1.1+uT*.09+f*2.)*.55+n2(vec2(a.x*1.4+f*7.,uT*.05))*.8; float b=exp(-pow(abs(w-1.2-f*.55)*2.7,2.)); float ray=.55+.45*n2(vec2(a.x*9.+f*31.,uT*.55)); g+=mix(vec3(.10,.95,.45),vec3(.45,.20,.75),smoothstep(.18,.72,d.y+f*.05))*b*ray*(.6+.4*sin(uT*.21+f*2.1)); } c+=g*uAur*.62*smoothstep(.03,.18,d.y)*smoothstep(1.02,.55,d.y); }
        // the sun that should not be there yet: squeezed flat into bars of light
        if(uMir>.01){ float az=atan(d.x*uSunD.z-d.z*uSunD.x,d.x*uSunD.x+d.z*uSunD.z), el=d.y; float w=.030+.004*sin(el*900.+uT*.8); float bars=smoothstep(.15,.5,sin(el*620.+.8+sin(uT*.35)*.6)*.5+.5); float in1=smoothstep(w,w*.86,abs(az))*smoothstep(-.001,.0015,el)*smoothstep(.0215,.0185,el); c+=vec3(9.,3.4,.9)*in1*bars*uMir; c+=vec3(.95,.42,.14)*exp(-pow(az*4.2,2.)-el*16.)*uMir*.85; }
        if(d.y<0.) c=mix(uHor,uHor*.8,smoothstep(0.,-.2,d.y)); gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); sky.frustumCulled = false; sky.renderOrder = -10; group.add(sky);

  // ----- open water: dark, nearly still, with the sky in it -----
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(2800, 2800, 1, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ uniforms: SU, fog: false, vertexShader: 'varying vec3 vW; void main(){ vW=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }',
    fragmentShader: `uniform vec3 uZen,uHor,uSunD,uSunC,uFogC; uniform float uT,uFogK; varying vec3 vW; ${NOISE} void main(){ vec3 v=vW-cameraPosition; float ds=length(v); v/=ds; vec2 p=vW.xz; vec2 s=vec2(0.); vec2 d=vec2(.8,.6); float f=.7,a=.040; for(int i=0;i<6;i++){ s+=d*cos(dot(p,d)*f+uT*(.7+f*.35)+float(i))*a*f; d=mat2(.36,-.93,.93,.36)*d; f*=1.74; a*=.55; } s*=1./(1.+ds*.02); vec3 N=normalize(vec3(-s.x,1.,-s.y)), R=reflect(v,N); R.y=abs(R.y); float fr=.03+.97*pow(1.-max(dot(-v,N),0.),5.); vec3 sk=mix(uHor,uZen,1.-exp(-R.y*3.6)); vec3 c=mix(vec3(.012,.055,.068)*(.35+dot(uHor,vec3(.33))*.9),sk,fr); c+=uSunC*pow(max(dot(R,uSunD),0.),260.)*2.2; c=mix(c,uFogC,1.-exp(-pow(ds*uFogK,1.6))); gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); sea.position.y = 0; sea.renderOrder = 2; group.add(sea); // after the lid that keeps the water out of the open boat, see nova.js

  // ----- falling and drifting snow -----
  const nS = many ? 2600 : 900, SG = new THREE.BufferGeometry(); SG.setAttribute('position', new THREE.Float32BufferAttribute(Array.from({ length: nS * 3 }, () => Math.random()), 3)); const flakeU = { uT: LU.uNt, uK: { value: 0 }, uC: { value: C('#ffffff') } }, flakes = new THREE.Points(SG, new THREE.ShaderMaterial({ uniforms: flakeU, transparent: true, depthWrite: false, fog: false, vertexShader: `uniform float uT,uK; varying float vA; void main(){ vec3 B=vec3(26.,15.,26.), p=position*B; p+=vec3(uT*(2.4+position.y*1.6)+sin(uT*.8+position.z*40.)*.5,-uT*(1.1+position.x*.8),uT*1.5+cos(uT*.7+position.x*37.)*.5); p=mod(p-cameraPosition+B*.5,B)-B*.5; float d=length(p); vA=smoothstep(13.,5.,d)*smoothstep(.5,1.6,d)*step(position.z,uK); gl_Position=projectionMatrix*viewMatrix*vec4(p+cameraPosition,1.); gl_PointSize=(1.4+position.y*2.1)*${(innerHeight / 700 * (many ? 1.6 : 1.25)).toFixed(2)}*3./max(1.,d*.55); }`, fragmentShader: `uniform vec3 uC; varying float vA; void main(){ float a=smoothstep(.5,.12,length(gl_PointCoord-.5))*vA; if(a<.01) discard; gl_FragColor=vec4(uC,a*.85);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); flakes.frustumCulled = false; flakes.renderOrder = 8; group.add(flakes);

  // ----- what stands there -----
  const put = (n, x, z, ry = 0, s = 1, y = null, to = group) => { if (!g.has(n)) return null; const m = g.model(n); m.position.set(x, y ?? Math.max(height(x, z), 0), z); m.rotation.y = ry; m.scale.setScalar(s); m.traverse(q => { if (q.isMesh) q.castShadow = q.receiveShadow = true; }); to.add(m); return m; };
  const house = new THREE.Group(), [hx, hz] = AT.house; house.position.set(hx, 2.62, hz); house.rotation.y = 0; group.add(house); const parts = {}; let stage = -1, deep = 0;
  /** 0 = nothing yet, 1 = frame, 2 = walls, 3 = roof. drift = buried in snow. */
  function setHouse(k, drift = 0) { stage = k; deep = drift; for (const [n, on] of [['bh_frame', k >= 1], ['bh_walls', k >= 2], ['bh_roof', k >= 3], ['bh_drift', drift && k >= 3]]) { if (on && !parts[n]) parts[n] = put(n, 0, 0, 0, 1, 0, house); if (parts[n]) parts[n].visible = !!on; } }
  /** The ship: a real one from the game, with her crew, but she does not sail. */
  let ship = null; function makeShip() { const type = g.has('snauw') ? 'snauw' : 'jacht', v = new g.Vessel(group, type, { sail: 'plain', flag: 'states', paint: 'black', stern: 'amsterdam' }); v.wake?.drop(); v.sail = v.sailNow = 0; v.anchor = true; v.speed = 0; ship = { v, up: 0, roll: 0, pitch: 0, ring: put('ice_ship', AT.ship[0], AT.ship[1], AT.ship[2], 1, .4) }; v.x = AT.ship[0]; v.z = AT.ship[1]; v.yaw = AT.ship[2]; v.pose(0); return ship; }
  function poseShip(dt) { const s = ship, v = s.v, m = v.m.group; if (!v.furled) { v.furled = 1; for (let i = 0; i < 12; i++) v.pose(.05); } m.position.set(v.x, s.up + (s.free ? Math.sin(env.t * .7) * .06 : 0), v.z); m.rotation.set(s.pitch, v.yaw, s.roll + (s.free ? Math.sin(env.t * .55) * .012 : 0), 'YXZ'); if (s.ring) s.ring.visible = !s.free; }

  // ----- floes -----
  const floes = []; const FL = ['floe1', 'floe2', 'floe3', 'floe4'], size = {}; function floe(k, x, z, r, yaw = 0) { const n = FL[k % 4]; if (!g.has(n)) return null; if (!size[n]) { const b = new THREE.Box3().setFromObject(g.model(n)); size[n] = [(b.max.x - b.min.x) / 2, (b.max.z - b.min.z) / 2]; } const [a, b] = size[n], s = r / Math.max(a, b), m = put(n, x, z, yaw, s, 0); const f = { m, x, z, x0: x, z0: z, r, a: a * s, b: b * s, yaw, vx: 0, vz: 0, p: k * 1.7 + x, y: 0, dip: 0, top: .30 * s }; floes.push(f); return f; }
  /** The height of a floe under this place, or null. */
  const onFloe = (x, z) => { let b = null; for (const f of floes) { const dx = x - f.x, dz = z - f.z, c = Math.cos(f.yaw), s = Math.sin(f.yaw), u = dx * c - dz * s, v = dx * s + dz * c; if ((u / (f.a * .93)) ** 2 + (v / (f.b * .93)) ** 2 < 1 && (!b || f.y > b.y)) b = f; } return b; };
  const clearFloes = () => { for (const f of floes) f.m.removeFromParent(); floes.length = 0; };

  // ----- people -----
  const folk = []; const COATS = ['#4a3a2c', '#39434c', '#5a4030', '#33402f', '#3f3550', '#6a5138']; function man(k, x, z, yaw, job = 'idle', o = {}) { const h = new g.Human(['sailor1', 'sailor2', 'sailor1', 'wright', 'sailor2', 'sailor1'][k % 6], { coat: COATS[k % 6], seed: (k * .37 + .2) % 1, look: k % 3, ...o }); h.g.position.set(x, 0, z); h.g.rotation.y = yaw; h.job = job; h.k = k; h.floor = (u, v) => { const r = h.g.rotation.y, c = Math.cos(r), s = Math.sin(r), p = h.g.position; return h.on ? 0 : top(p.x + u * c + v * s, p.z + v * c - u * s) - p.y; }; const hat = g.has('hat_fox') && o.hat !== false ? g.model('hat_fox') : null; if (hat) { h.b.head.add(hat); hat.position.set(0, .115, .012); h.bare(); } group.add(h.g); folk.push(h); return h; }
  const top = (x, z) => { const f = onFloe(x, z), h = height(x, z); return f && f.top + f.y > h ? f.top + f.y : h; };
  const clearFolk = () => { for (const h of folk) { h.g.traverse(o => o.skeleton?.dispose()); h.g.removeFromParent(); } folk.length = 0; };

  // ----- light -----
  let mood = null, M = null; const cur = {}; const NUM = ['sunI', 'hemi', 'env', 'fog', 'snow', 'blow', 'stars', 'aurora'], COL = ['sunC', 'zen', 'hor', 'fogC'];
  function setMood(k, slow = 0) { mood = MOODS[k]; M = k; cur.t = slow; if (!slow || !cur.on) { for (const n of NUM) cur[n] = mood[n]; for (const n of COL) (cur[n] ||= C('#fff')).set(mood[n]); cur.sun = [...mood.sun]; cur.day = mood.day; cur.on = 1; cur.t = 0; } }
  const HC = C('#cfe0f2'), GC = C('#dfe6ee'), tmp = C('#fff');
  const world = {
    id: 'nova', open: true, jump: true, group, ox, oy, oz, span: many ? 34 : 24, spots: [], solids: [], yaw: 0, start: [0, 0], AT, now, ground: (x, z) => oy + Math.max(-2, world.hop ?? top(x - ox, z - oz)), at: (x, z) => [ox + x, oz + z], fit: (x, z) => [x, z],
    top, height, coast, shape, put, floe, floes, onFloe, clearFloes, man, folk, clearFolk, setHouse, get stage() { return stage; }, makeShip, get ship() { return ship; }, setMood, get mood() { return M; }, SU, house, clamp, lerp, rng,
    light(scene, S, lamp) {
      const dt = world.dt || .016, k = cur.t ? Math.min(1, dt / cur.t * 2.2) : 1; if (mood) { for (const n of NUM) cur[n] = lerp(cur[n], mood[n], k); for (const n of COL) cur[n].lerp(tmp.set(mood[n]), k); cur.sun[0] = lerp(cur.sun[0], mood.sun[0], k); cur.sun[1] = lerp(cur.sun[1], mood.sun[1], k); env.day = cur.day = mood.day; }
      const [az, el] = cur.sun, D = LU.uSunD.value.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)); S.sun.position.set(g.P.x + D.x * 130, g.P.y + D.y * 130, g.P.z + D.z * 130); S.sun.target.position.set(g.P.x, g.P.y, g.P.z); S.sun.color.copy(cur.sunC); S.sun.intensity = cur.sunI; S.hemi.color.copy(HC).lerp(cur.zen, .35); S.hemi.groundColor.copy(GC).lerp(cur.hor, .4); S.hemi.intensity = cur.hemi; scene.environmentIntensity = cur.env; scene.fog.density = cur.fog; scene.fog.color.copy(cur.fogC); LU.uNt.value = env.t % 5000; LU.uSnow.value = now.snow; LU.uBlow.value = cur.blow; LU.uSunL.value.copy(cur.sunC).multiplyScalar(cur.sunI * .5); SU.uZen.value.copy(cur.zen); SU.uHor.value.copy(cur.hor); SU.uSunC.value.copy(cur.sunC); SU.uStar.value = cur.stars; SU.uAur.value = cur.aurora; SU.uFogK.value = cur.fog * 1.05; SU.uFogC.value.copy(cur.fogC); flakeU.uK.value = cur.snow; flakeU.uC.value.copy(cur.hor).lerp(tmp.set('#ffffff'), .5).multiplyScalar(cur.stars > .5 ? .55 : 1); lamp.color.set('#ffb468'); lamp.intensity = world.torch || 0; lamp.position.set(g.cam.position.x + Math.sin(g.view.yaw) * .7, g.cam.position.y + .15, g.cam.position.z + Math.cos(g.view.yaw) * .7);
    },
    act: () => null, goal: at => world.goalAt?.(at) || at('nova', null),
    update(dt) {
      world.dt = dt; const T = env.t; if (ship) { poseShip(dt); ship.v.crew?.update(dt, ship.v, null, { x: g.cam.position.x - ox, z: g.cam.position.z - oz }); }
      for (const f of floes) { f.y = Math.sin(T * .55 + f.p) * .035 - f.dip; f.dip += ((f.load ? .07 : 0) - f.dip) * Math.min(1, dt * 3); f.load = 0; f.m.position.set(f.x, f.y, f.z); f.m.rotation.set(Math.sin(T * .43 + f.p) * .010, f.yaw, Math.cos(T * .39 + f.p) * .010, 'YXZ'); }
      const you = { x: g.P.x - ox, y: g.P.y + 1.5 - oy, z: g.P.z - oz }; for (const h of folk) { const p = h.g.position; if (!h.on) p.y = Math.max(top(p.x, p.z), -.2); const d = Math.hypot(p.x - you.x, p.z - you.z); if (h.go2) { const [x, z, v] = h.go2; if (h.go(x, z, dt, v || 1.3)) { h.go2 = null; h.then?.(); } else { h.update(dt, 'walk', null, h.over); continue; } } if (h.yaw != null) h.face(h.yaw, dt, 2); h.update(dt, h.job, d < 5 ? you : null, h.over); }
      world.tick?.(dt, you);
    }
  };
  // rocks, a cairn and ridges of pressed ice, the same in every chapter
  const R = rng(4.2); for (let i = 0; i < (many ? 26 : 12); i++) { const a = R() * 6.28, r = 26 + R() * 90, x = hx - 20 + Math.cos(a) * r, z = hz + Math.sin(a) * r; if (coast(x, z) > 6 && Math.hypot(x - hx, z - hz) > 14) put(i % 2 ? 'rock_snow1' : 'rock_snow2', x, z, R() * 6, .7 + R() * 1.1, height(x, z) - .08); } put('cairn', hx + 10, hz - 13, .4); world.ridges = []; for (const [x, z, r, s] of [[34, -22, .4, 1], [44, 34, 1.4, 1.1], [22, 40, 2.4, .8], [84, -8, .9, 1.2], [26, -44, 2, .9]]) { const m = put((x * 7 | 0) % 2 ? 'ice_ridge1' : 'ice_ridge2', x, z, r, s); if (m) world.ridges.push(m); }
  for (const [x, z, s, r] of [[150, -160, 1.5, .3], [260, 60, 2.2, 1.9], [90, 240, 1.7, 4], [-60, 330, 2.6, 2.2]]) put('berg', x, z, r, s, 0); return world;
}
