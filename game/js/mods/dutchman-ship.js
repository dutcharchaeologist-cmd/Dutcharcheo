// The ship of the Flying Dutchman: the big ship of the game in a ghostly skin, with her crew, her fire, her mist and an empty boat.
// She is made when she is first seen and only moves when dutchman.js says so.

// One skin for everything on board. The wood keeps its own grain and shadow; what changes is that it lets the night through, that its edges catch a pale light,
// and that it can fall apart into mist (uGone 0..1). uWarm = 1: candle light instead of cold light, for the last meeting. All patterns are fixed to the ship.
const HEAD = `uniform float uGone,uWarm,uT,uGlow; uniform mat4 uInv; varying vec3 vGp;
  float gh(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float gn(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(gh(i),gh(i+vec3(1.,0.,0.)),f.x),mix(gh(i+vec3(0.,1.,0.)),gh(i+vec3(1.,1.,0.)),f.x),f.y),mix(mix(gh(i+vec3(0.,0.,1.)),gh(i+vec3(1.,0.,1.)),f.x),mix(gh(i+vec3(0.,1.,1.)),gh(i+vec3(1.,1.,1.)),f.x),f.y),f.z); }
  float going(vec3 p){ return gn(p*vec3(.7,.7,.45))*.6+gn(p*2.3)*.4-(uGone*1.3-.15); }\n`;
// sails: long rips from the foot upward, holes, and a few threads that still hang on. vMapUv.y = 1 at the yard, 0 at the foot
const RAGS = `float rq=vMapUv.x*9.+vSd*7., rn=gn(vec3(rq,vMapUv.y*1.3,vSd*3.)), rf=gn(vec3(vMapUv.x*34.,vMapUv.y*2.2,vSd*5.+3.)), foot=.05+uRag*(.42*rn*rn+.16*rf*rn);
  float hole=gn(vec3(vMapUv.x*4.6+vSd*3.,vMapUv.y*3.1,vSd*11.))*.72+rf*.28, thread=step(.86,fract(vMapUv.x*46.+vSd*3.+rf*.35)), tr=min(smoothstep(foot-.05,foot+.02,vMapUv.y)*2.,(mix(1.,.70,uRag)-hole)*9.);
  if(tr<.5&&(thread<.5||vMapUv.y<foot-.20*rn-.04)) discard;`;

export function makeGhost(g) {
  const { THREE, env, Vessel, Human, mat, wrap, clamp, lerp, quality } = g, U = { uGone: { value: 1 }, uWarm: { value: 0 }, uT: { value: 0 }, uGlow: { value: 1 }, uRag: { value: 1 }, uInv: { value: new THREE.Matrix4() } }, skins = new Map(), pre = new Map();
  /** src = the material it replaces. o: a = [thinnest, thickest], tint, light = own light, sail, side */
  function dress(m, o) {
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, U); s.vertexShader = (o.sail ? 'attribute float sd; varying float vSd;\n' : '') + 'uniform mat4 uInv; varying vec3 vGp;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>\nvGp=(uInv*modelMatrix*vec4(transformed,1.)).xyz;${o.sail ? ' vSd=sd;' : ''}`);
      s.fragmentShader = HEAD + (o.sail ? 'uniform float uRag; varying float vSd;\n' : '') + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>\nfloat ge=going(vGp); if(ge<0.) discard;\n${o.sail ? RAGS : ''}`)
        .replace('#include <opaque_fragment>', `{ float gv=abs(dot(normalize(normal),normalize(vViewPosition))), rim=pow(1.-gv,2.4), mk=gn(vGp*.22+vec3(0.,-uT*.06,uT*.04))*.65+gn(vGp*.9+vec3(uT*.05,-uT*.12,0.))*.35;
          vec3 glow=mix(vec3(.30,.86,.78),vec3(1.,.70,.36),uWarm); float L=dot(outgoingLight,vec3(.30,.59,.11));
          outgoingLight=mix(vec3(L),outgoingLight,mix(.30,.75,uWarm))*mix(vec3(.60,.98,.94),vec3(1.10,.94,.74),uWarm)*1.5; outgoingLight+=glow*(rim*.42+.030)*(.55+.9*mk)*uGlow+glow*${(o.light || 0).toFixed(3)};
          outgoingLight+=glow*1.8*smoothstep(.10,0.,ge)*step(.03,uGone); float a=mix(${o.a[0].toFixed(3)},${o.a[1].toFixed(3)},mk)+rim*.40; a*=mix(.20,1.,smoothstep(-.6,3.2,vGp.y+(mk-.5)*2.4)); a*=1.-smoothstep(.35,1.,uGone)*.8;
          #ifdef USE_FOG
            a*=1.-.35*(1.-exp(-fogDensity*fogDensity*vFogDepth*vFogDepth));
          #endif
          diffuseColor.a=clamp(a,0.,1.); }
          #include <opaque_fragment>`); };
    const k = 'ghost' + (o.sail ? 'S' : '') + o.a.join() + (o.light || 0); m.customProgramCacheKey = () => k; return m;
  }
  function skin(src, o) {
    const k = src.uuid + (o.sail ? 's' : ''); if (skins.has(k)) return skins.get(k); const m = new THREE.MeshStandardMaterial({ map: src.map || null, normalMap: src.normalMap || null, roughnessMap: src.roughnessMap || null, color: o.tint || '#9fb0ae', roughness: .9, metalness: 0, vertexColors: !!src.vertexColors, side: o.sail ? THREE.DoubleSide : src.side ?? THREE.FrontSide, transparent: true, depthWrite: false, emissive: o.emissive || '#000000', emissiveMap: o.emissive && src.emissiveMap || null, emissiveIntensity: 1, alphaTest: src.alphaTest || 0 });
    if (src.normalScale) m.normalScale.copy(src.normalScale); skins.set(k, dress(m, { a: [.40, .78], ...o })); return m;
  }
  /** Drawn first and invisible: it fills in the depth, so that you see one side of her and not all planks at once. */
  function mask(o) {
    const k = (o.sail ? 's' : '') + (o.side ?? 0) + (o.map ? o.map.uuid : ''); if (pre.has(k)) return pre.get(k); const m = new THREE.MeshBasicMaterial({ colorWrite: false, transparent: true, side: o.side ?? THREE.FrontSide, map: o.map || null, alphaTest: o.map && !o.sail ? .4 : 0 }), sail = o.sail;
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = (sail ? 'attribute float sd; varying float vSd;\n' : '') + 'uniform mat4 uInv; varying vec3 vGp;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>\nvGp=(uInv*modelMatrix*vec4(transformed,1.)).xyz;${sail ? ' vSd=sd;' : ''}`); s.fragmentShader = HEAD + (sail ? 'uniform float uRag; varying float vSd;\n' : '') + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>\nif(going(vGp)<0.) discard;\n${sail ? RAGS : ''}`); }; m.customProgramCacheKey = () => 'ghostmask' + !!sail; pre.set(k, m); return m;
  }
  /** Gives a mesh its ghostly skin, plus the invisible twin that is drawn just before it. */
  function haunt(q, o = {}) {
    const src = q.material; q.castShadow = q.receiveShadow = false; q.layers.set(o.layer ?? 0); q.material = skin(src, o); q.renderOrder = 4; q.frustumCulled = false; if (o.thin) return;
    const c = q.isSkinnedMesh ? new THREE.SkinnedMesh(q.geometry, null) : new THREE.Mesh(q.geometry, null); if (q.isSkinnedMesh) c.bind(q.skeleton, q.bindMatrix); c.material = mask({ sail: o.sail, side: q.material.side, map: o.sail || src.alphaTest ? src.map : null }); c.renderOrder = 3; c.frustumCulled = false; c.layers.set(o.layer ?? 0); c.position.copy(q.position); c.quaternion.copy(q.quaternion); c.scale.copy(q.scale); q.parent.add(c); return c;
  }
  const LOOK = { glass: { a: [.7, .9], light: .5, tint: '#20302c' }, lamp: { a: [.8, 1], light: 1.6, tint: '#dff6ee' }, gold: { tint: '#7f9c88' }, zp_band: { tint: '#8fa79c' }, deck: { tint: '#a9b6b2' }, iron: { tint: '#6f7f80' }, white: { tint: '#b6c6c2' } };

  // ----- the ship. She sails on a wind of her own, whatever the weather does -----
  class Ghost extends Vessel {
    pose(dt) { const a = env.windA, w = env.windS; env.windA = this.yaw + Math.sin(env.t * .13) * .22; env.windS = this.gale ?? .85; super.pose(dt); env.windA = a; env.windS = w; }
  }
  const type = g.has('spiegel') ? 'spiegel' : 'snauw', v = new Ghost(g.scene, type, { sail: 'plain', flag: 'states', paint: 'black', stern: 'sun' }); Object.assign(v, { anchor: false, sail: 1, sailNow: 1, speed: 6 }); v.wake.drop(); v.crew.busy = true; U.uInv = v.m.hurt.uInv; const m = v.m, root = m.group;
  { let n = 0; const list = []; root.traverse(q => { if (q.isMesh || q.isLine) list.push(q); }); const sails = new Set(m.sails.map(a => a.m)), flags = new Set(m.flags.map(f => f.children[0])), men = new Set(); for (const h of v.crew.men) h.g.traverse(q => { if (q.isMesh) men.add(q); }); for (const h of m.holes) h.mesh.removeFromParent();
    for (const q of list) { if (!q.parent) continue; if (q.isLine) { q.material = new THREE.LineBasicMaterial({ color: '#5f7f7a', transparent: true, opacity: .35 }); q.renderOrder = 4; continue; }
      if (sails.has(q) || flags.has(q)) { n++; q.geometry.setAttribute('sd', new THREE.BufferAttribute(new Float32Array(q.geometry.attributes.position.count).fill((n * .618) % 1), 1)); haunt(q, { sail: true, a: [.42, .74], tint: '#b9c8c2', light: .012 }); continue; }
      if (men.has(q)) { haunt(q, { a: [.45, .80], tint: '#9fb6b0', light: .02, layer: 1 }); continue; } haunt(q, LOOK[q.userData.mat] || {}); } }
  // the captain at the wheel
  const cap = new Human('captain', { coat: '#3a4a4e', seed: .7 }); cap.g.position.set(0, m.helm.y, m.helm.z - .1); m.body.add(cap.g); { const l = []; cap.g.traverse(q => { if (q.isMesh) l.push(q); }); for (const q of l) haunt(q, { a: [.45, .80], tint: '#9fb6b0', light: .02, layer: 1 }); }
  root.visible = false;

  // ----- the boat that comes over with nobody in it -----
  const boat = g.model('boat'); { const l = []; boat.traverse(q => { if (q.isMesh) l.push(q); }); for (const q of l) haunt(q, { a: [.6, .9], tint: '#a9bab4', light: .02 }); } boat.visible = false; g.scene.add(boat);

  const S = {
    v, U, type, boat, root, L: v.d.L, B: v.d.B, side: 1, turn: 0, want: 1, rate: .3, wave: false, skins, cap,
    get x() { return v.x; }, get z() { return v.z; }, get yaw() { return v.yaw; }, get gone() { return U.uGone.value; }, get seen() { return root.visible && U.uGone.value < .8; },
    /** Out of nowhere, somewhere else. */
    place(x, z, yaw, speed = 6) { Object.assign(v, { x, z, yaw, speed, by: null }); S.turn = 0; root.visible = true; U.uGone.value = 1; v.pose(0); S.line(); },
    /** out = true: she falls apart, false: she takes shape. s = in how many seconds. */
    fade(out, s = 3) { S.want = out ? 1 : 0; S.rate = 1 / s; }, hide() { root.visible = boat.visible = false; U.uGone.value = 1; S.want = 1; },
    /** The crew lines up on the side where you are. */
    line() { const me = g.me, [lx] = v.toLocal(me.x, me.z), s = S.side = lx >= 0 ? 1 : -1, H = v.H, n = v.crew.men.length; v.crew.men.forEach((h, i) => { const z = lerp(H.main.z0 + 2, Math.min(H.main.z1, v.d.L / 2) - 4, n > 1 ? i / (n - 1) : .5) + Math.sin(i * 5) * .7, x = s * (H.half(z, H.mainY + .4) - .62); h.g.position.set(x, H.walk(x, z), z); h.g.rotation.y = s * Math.PI / 2; }); },
    /** Sail towards a heading at a speed, in slow bends as befits a big ship. */
    steer(dt, yaw, speed, quick = 1) { const w = clamp(wrap(yaw - v.yaw) * .8, -.17 * quick, .17 * quick); S.turn += (w - S.turn) * Math.min(1, dt * .9); v.yaw = wrap(v.yaw + S.turn * dt); v.rudder = clamp(-S.turn * 4, -1, 1); v.steer = v.rudder; v.speed += clamp(speed - v.speed, -dt * 1.3, dt * .9); v.x += Math.sin(v.yaw) * v.speed * dt; v.z += Math.cos(v.yaw) * v.speed * dt; },
    update(dt) {
      if (!root.visible) return; U.uT.value = env.t % 1000; const q = U.uGone; q.value = clamp(q.value + clamp(S.want - q.value, -dt * S.rate, dt * S.rate), 0, 1); if (q.value >= 1 && S.want === 1 && !boat.visible) { root.visible = false; return; }
      v.pose(dt); const me = g.me, d = Math.hypot(v.x - g.cam.position.x, v.z - g.cam.position.z); if (d > 170) return; const [lx, lz] = v.toLocal(g.cam.position.x, g.cam.position.z), eye = S.eye ||= g.V3(0, 0, 0); eye.set(lx, g.cam.position.y - v.y, lz); const roll = -v.roll * .75, pit = -v.pitch * .75;
      for (const h of v.crew.men) { const r = h.g.rotation; h.face(Math.atan2(lx - h.g.position.x, lz - h.g.position.z), dt, .6); r.z = roll * Math.cos(r.y) + pit * Math.sin(r.y); r.x = pit * Math.cos(r.y) - roll * Math.sin(r.y); h.update(dt, S.wave && h.s > .3 ? 'wave' : 'idle', eye); }
      g.steerer(cap, m, v); cap.g.rotation.z = roll; cap.g.rotation.x = pit; cap.update(dt, S.wave ? 'wave' : 'helm', S.wave ? eye : null);
    },
    drop() { v.drop(); boat.removeFromParent(); for (const q of [...skins.values(), ...pre.values()]) q.dispose(); }
  };
  return S;
}
