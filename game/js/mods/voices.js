// Who says what, and which music belongs to the moment. The lines are in assets/snd/say, in both languages (README tells how they were made).
export default g => {
  const { snd, sfx, save, env, P } = g, was = { anchor: true, holes: 0, wet: false, storm: false, foes: 0, far: false, empty: false, fight: null }; let hot = 0, herring = 20, greet = 0;
  const crew = (id, o) => snd.say(id, { d: 3 + Math.random() * 3, side: Math.random() * 1.6 - .8, ...o }), sw = k => g.btn(g.t(save[k] === false ? 'off' : 'on'), save[k] === false ? '' : 'blue', () => { save[k] = save[k] === false; g.keep(); g.show('menu'); });
  /** Where a sound comes from, seen from the player: [metres, -1 left .. 1 right]. */
  const from = (x, z) => { const dx = x - P.x, dz = z - P.z, d = Math.hypot(dx, dz); return { d, side: g.clamp((-Math.cos(g.view.yaw) * dx + Math.sin(g.view.yaw) * dz) / Math.max(d, .5), -1, 1) }; };
  const music = () => {
    if (g.mode === 'title') return 'harbour'; if (g.inside) return g.inside.music || null; const me = g.me, land = g.mode === 'land';
    if (g.fight || g.raid?.phase === 'fight' || g.foes.some(f => !f.sinking && !f.prize && Math.hypot(f.x - me.x, f.z - me.z) < 230)) hot = 7; if (hot > 0) return 'battle'; if (env.storm > .4) return null;
    return land && Math.hypot(P.x - g.JETTY.x, P.z - g.JETTY.z) < 170 ? 'harbour' : 'sea';
  };
  return {
    texts: { mMusic: ['Music', 'Muziek'], mVoice: ['Voices', 'Stemmen'] },
    menu: line => { line(g.t('mMusic'), sw('music')); line(g.t('mVoice'), sw('voices')); },
    fire: mode => { if (mode === 'helm' && g.me.m.cannons.some(c => !(c.load > 0))) crew('fire', { gap: 30, vol: .4 }); }, // softer than the guns, which come straight after it
    on(ev, a, b) {
      if (ev === 'ship') { was.holes = 0; was.anchor = true; } if (ev === 'fortDown') g.after(.6, () => sfx.cheer(6));
      if (ev === 'foeDown') { crew(b === 'sunk' ? 'sinks' : 'won', { gap: 5, now: true }); g.after(b === 'sunk' ? 1.7 : 2.4, () => sfx.cheer(5)); }
    },
    always(dt) { hot -= dt; snd.mood(g.tune('music', music())); },
    update(dt) {
      if (g.inside || g.guest) return; const me = g.me, land = g.mode === 'land', holes = me.m.holes.filter(h => h.open).length, isle = g.nearestIsle(me.x, me.z), empty = me.m.cannons.some(c => c.load > 0), foes = g.foes.filter(f => !f.sinking && !f.prize).length;
      if (!land) {
        if (was.anchor && !me.anchor) crew('anchor', { gap: 90 }); if (holes > was.holes) crew('hit', { gap: 24 }); else if (was.holes && !holes) crew('fixed', { gap: 25 });
        if (me.water > .35 && !was.wet) { was.wet = true; crew('water', { gap: 40, now: true }); } else if (me.water < .2) was.wet = false;
        if (env.storm > .25 && !was.storm) crew('storm', { gap: 90, now: true }); if (foes > was.foes) g.after(.8, () => crew('ship', { gap: 45, d: 9 }));
        if (isle.d > 260) was.far = true; else if (was.far && isle.d < 150) { was.far = false; if (env.night < .6) crew('land', { gap: 200, d: 9 }); }
        if (was.empty && !empty && foes) crew('loaded', { gap: 40 }); if (g.fight && !was.fight) { crew('board', { gap: 6, now: true }); const f = g.fight.foe; g.after(2.6, () => { if (g.fight) snd.say('foe' + (Math.random() < .5 ? 1 : 2), { gap: 20, ...from(f.x, f.z), d: 6 }); }); }
      } else { // the people in town
        greet -= dt; const x = P.x, z = P.z; for (const n of g.NPCS) { const q = from(n.x, n.z), here = q.d < 3.3; if (here && !n.met) snd.say(n.id + (n.id === 'cabinet' && (g.hold.length || g.carry) ? 1 : 1 + (Math.random() * 3 | 0)), { ...q, gap: 25 }); n.met = q.d < (n.met ? 6 : 3.3); }
        if (Math.hypot(x - g.JETTY.x, z - g.JETTY.z) < 60) {
          if (greet < 0) for (const h of g.world.harbour.all) { const p = h.g.position, q = from(p.x, p.z); if (q.d < 2.2 && !(h.scare > 0)) { snd.say(/woman/.test(h.kind) ? 'woman1' : 'man1', { ...q, gap: 18 }); greet = 22; break; } }
          if ((herring -= dt) < 0) { const [hx, hz] = g.jettyPoint(-19.5, 18.5), q = from(hx, hz); if (q.d < 32 && env.night < .3 && env.storm < .3) snd.say('herring', { ...q, gap: 40 }); herring = 45 + Math.random() * 60; }
        }
      }
      Object.assign(was, { anchor: me.anchor, holes, storm: env.storm > .15, foes, empty, fight: g.fight });
    }
  };
};
