// The story "De Gouden Reiger" and the four parts of the sea that you can free from privateers.
// The ship, the chart and Zwarte Geert are invented. The places and the lines under "fact" are real.
// A new chapter is one line in CH. type: dig (an X on an island), foe (a ship), talk, fort, search (a wreck) or home (Amsterdam).
import * as THREE from '../vendor/three.module.min.js';
import { model } from './models.js';
import { Human } from './people.js';
import { isle, digSpot, groundH, nearestIsle } from './world.js';
import { bob, seaHeight } from './sea.js';
import { ZONES } from './data.js';

export const WRECK = { x: 905, z: 215 };
export const CH = [
  { id: 'marken', type: 'dig', isle: 'marken', piece: 1, pay: 150, h: { en: 'The cook of Marken', nl: 'De kok van Marken' },
    p: { en: 'The cook of De Gouden Reiger came from Marken. He buried his piece of the chart near home. Sail there and dig it up.', nl: 'De kok van De Gouden Reiger kwam van Marken. Hij begroef zijn stuk van de kaart vlak bij huis. Vaar erheen en graaf het op.' },
    d: { en: 'A tin box, and in it a strip of parchment. The first piece of the chart! On the back it says: "The carpenter lives on Wieringen."', nl: 'Een blikken doos, met daarin een reep perkament. Het eerste stuk van de kaart! Achterop staat: "De timmerman woont op Wieringen."' },
    fact: { en: 'The houses on Marken stood on low mounds and later on poles, because the sea regularly flooded the island.', nl: 'De huizen op Marken stonden op lage heuvels en later op palen, omdat de zee het eiland geregeld overspoelde.' } },
  { id: 'wieringen', type: 'dig', isle: 'wieringen', piece: 2, pay: 200, h: { en: 'The carpenter of Wieringen', nl: 'De timmerman van Wieringen' },
    p: { en: 'The ship\'s carpenter hid his piece on Wieringen. Look for the X, and be quick: someone else has been asking questions there.', nl: 'De scheepstimmerman verstopte zijn stuk op Wieringen. Zoek het kruis, en wees snel: iemand anders heeft daar ook vragen gesteld.' },
    d: { en: 'The second piece! But there are fresh footprints around the pit. Farmers saw a small ship leave for Griend. The skipper calls himself Lange Pier.', nl: 'Het tweede stuk! Maar rond de kuil staan verse voetstappen. Boeren zagen een klein schip naar Griend vertrekken. De schipper noemt zich Lange Pier.' },
    fact: { en: 'Wieringen really had a buried treasure: in 1996 a Viking silver hoard was found there, at Westerklief.', nl: 'Op Wieringen lag echt een schat: in 1996 werd daar bij Westerklief een zilverschat uit de tijd van de Vikingen gevonden.' } },
  { id: 'pier', type: 'foe', isle: 'griend', ship: 'jacht', name: 'Lange Pier', piece: 3, pay: 300, h: { en: 'Lange Pier', nl: 'Lange Pier' },
    p: { en: 'Lange Pier has the third piece and is cruising near Griend. Sink his ship, or shoot her lame and board her.', nl: 'Lange Pier heeft het derde stuk en vaart rond bij Griend. Breng zijn schip tot zinken, of schiet het lam en enter het.' },
    d: { en: 'The third piece is yours. Lange Pier gives up more than that: he works for Zwarte Geert, who wants the treasure for himself. "Ask old Sybren on Urk. He was on board that night."', nl: 'Het derde stuk is van jou. Lange Pier vertelt nog meer: hij werkt voor Zwarte Geert, die de schat voor zichzelf wil. "Vraag het de oude Sybren op Urk. Die was er die nacht bij."' },
    fact: { en: 'Griend once had a walled settlement with a monastery. After the flood of 1287 only a few houses were left. Today it is an island for birds.', nl: 'Op Griend lag ooit een ommuurde nederzetting met een klooster. Na de vloed van 1287 stonden er nog maar een paar huizen. Nu is het een vogeleiland.' } },
  { id: 'sybren', type: 'talk', isle: 'urk', pay: 150, h: { en: 'Old Sybren', nl: 'De oude Sybren' },
    p: { en: 'Sybren is the brother of the harbour master of Amsterdam and the last man alive who sailed on De Gouden Reiger. You will find him on Urk.', nl: 'Sybren is de broer van de havenmeester van Amsterdam en de laatste die nog leeft van de bemanning van De Gouden Reiger. Je vindt hem op Urk.' },
    d: { en: '"She went down in one night, storm from the north-west. The skipper tore the chart into five and gave each of us a piece. The last two were stolen by Geert. He keeps them in his forts: Engelsmanplaat and Breezand."', nl: '"Ze ging in één nacht ten onder, storm uit het noordwesten. De schipper scheurde de kaart in vijven en gaf ieder een stuk. De laatste twee heeft Geert gestolen. Hij bewaart ze in zijn forten: Engelsmanplaat en Breezand."' },
    fact: { en: 'Urk was an island until 1939. Then a dike connected it to the mainland.', nl: 'Urk was een eiland tot 1939. Toen kwam er een dijk naar het vasteland.' } },
  { id: 'engels', type: 'fort', isle: 'engelsmanplaat', piece: 4, pay: 350, h: { en: 'The fort on the sandbank', nl: 'Het fort op de zandplaat' },
    p: { en: 'Geert\'s smallest fort stands on Engelsmanplaat. Beat the guards and open the chest. Your crew comes along.', nl: 'Geerts kleinste fort staat op Engelsmanplaat. Versla de wacht en open de schatkist. Je bemanning gaat mee.' },
    d: { en: 'Under the gold lies the fourth piece. You can already read a name on the chart: "Middelgronden".', nl: 'Onder het goud ligt het vierde stuk. Je kunt al een naam lezen op de kaart: "Middelgronden".' },
    fact: { en: 'Engelsmanplaat is a real sandbank between Ameland and Schiermonnikoog. There is no fort, but there is a hut on poles.', nl: 'Engelsmanplaat is een echte zandplaat tussen Ameland en Schiermonnikoog. Er staat geen fort, wel een huisje op palen.' } },
  { id: 'breezand', type: 'fort', isle: 'breezand', piece: 5, pay: 450, h: { en: 'The last piece', nl: 'Het laatste stuk' },
    p: { en: 'The last piece is in the fort on Breezand. There are more guards here, and they are better with a sword.', nl: 'Het laatste stuk ligt in het fort op Breezand. Hier staan meer soldaten, en ze zijn beter met een zwaard.' },
    d: { en: 'The chart is complete! De Gouden Reiger lies in open water, east of Breezand. The shipyard gives you a diving bell.', nl: 'De kaart is compleet! De Gouden Reiger ligt in open water, ten oosten van Breezand. Van de werf krijg je een duikklok mee.' },
    fact: { en: 'Breezand was a shallow in the Zuiderzee. Today the Afsluitdijk crosses it.', nl: 'Breezand was een ondiepte in de Zuiderzee. Nu loopt de Afsluitdijk eroverheen.' } },
  { id: 'wrak', type: 'search', pay: 400, h: { en: 'The wreck', nl: 'Het wrak' },
    p: { en: 'Sail to the circle on the chart and look for driftwood. Cold, warm, hot: your crew tells you how close you are. Then stop the ship and lower the diving bell.', nl: 'Vaar naar de cirkel op de kaart en zoek naar drijvend hout. Koud, warm, heet: je bemanning zegt hoe dichtbij je bent. Leg dan het schip stil en laat de duikklok zakken.' },
    d: { en: 'The diver comes up with the ship\'s bell: "De Gouden Reiger, 1651". But the treasure room is empty. In the mud lies a black glove. Geert was here first, and in the north a storm is rising.', nl: 'De duiker komt boven met de scheepsbel: "De Gouden Reiger, 1651". Maar de schatkamer is leeg. In de modder ligt een zwarte handschoen. Geert was je voor, en in het noorden steekt een storm op.' },
    fact: { en: 'This really worked: in the 1660s divers in a bell brought up more than fifty cannons from the Swedish wreck Vasa.', nl: 'Dit werkte echt: in de jaren 1660 haalden duikers met zo\'n klok meer dan vijftig kanonnen uit het Zweedse wrak Vasa.' } },
  { id: 'storm', type: 'foe', isle: 'rottum', ship: 'big', name: 'Zwarte Geert', storm: true, pay: 700, h: { en: 'Zwarte Geert', nl: 'Zwarte Geert' },
    p: { en: 'Geert\'s own ship lies off Rottumeroog, and the storm is on its way. Fill up your shot in Amsterdam first. Then fight.', nl: 'Geerts eigen schip ligt bij Rottumeroog, en de storm komt eraan. Vul eerst je kogels aan in Amsterdam. En dan vechten.' },
    d: { en: 'Geert\'s ship is beaten, but he jumped into a rowing boat. He has locked himself in his fort on Rottumeroog, with the treasure.', nl: 'Geerts schip is verslagen, maar hij sprong in een sloep. Hij heeft zich opgesloten in zijn fort op Rottumeroog, met de schat.' },
    fact: { en: 'Privateers were pirates with permission: they had a letter from their government to attack enemy ships.', nl: 'Kapers waren zeerovers met toestemming: ze hadden een brief van hun regering om vijandelijke schepen aan te vallen.' } },
  { id: 'geert', type: 'fort', isle: 'rottum', boss: true, pay: 900, h: { en: 'The fort of Rottumeroog', nl: 'Het fort van Rottumeroog' },
    p: { en: 'The strongest fort in the Wadden. Geert himself is waiting in the courtyard. Parry, wait for your chance and strike.', nl: 'Het sterkste fort van de Wadden. Geert wacht je zelf op, op de binnenplaats. Pareer, wacht op je kans en sla toe.' },
    d: { en: 'It is over for Geert. In the chest a golden heron gleams, with ruby eyes. Bring her home, to Amsterdam.', nl: 'Het is voorbij met Geert. In de kist blinkt een gouden reiger, met ogen van robijn. Breng haar thuis, naar Amsterdam.' },
    fact: { en: 'Rottumeroog is real. Nobody lives there anymore, and visitors are not allowed: nature is left in peace.', nl: 'Rottumeroog bestaat echt. Er woont niemand meer en bezoekers mogen er niet komen: de natuur krijgt er rust.' } },
  { id: 'thuis', type: 'home', isle: 'amsterdam', pay: 2500, h: { en: 'Home', nl: 'Naar huis' },
    p: { en: 'Bring the golden heron to the harbour master in Amsterdam.', nl: 'Breng de gouden reiger naar de havenmeester in Amsterdam.' },
    d: { en: 'All the bells of Amsterdam are ringing. The golden heron gets a place of honour in the cabinet, and from now on you may carry her on your sails. The story is over, but the sea is not free yet.', nl: 'Alle klokken van Amsterdam luiden. De gouden reiger krijgt een ereplaats in het kabinet, en jij mag haar voortaan op je zeilen voeren. Het verhaal is uit, maar de zee is nog niet vrij.' },
    fact: { en: 'Did you find something old yourself? In the Netherlands you have to report archaeological finds. That is how everyone learns from them.', nl: 'Heb je zelf iets ouds gevonden? In Nederland moet je een archeologische vondst melden. Zo leert iedereen ervan.' } }
];
export const PIECES = 5;
/** Which part of the sea is this? The one of the closest island. */
export const zoneAt = (x, z) => { let b = null, d = 1e9; for (const q of ZONES) for (const id of q.isles) { const i = isle(id), e = Math.hypot(i.x - x, i.z - z); if (e < d) { d = e; b = q; } } return b; };

export class Story {
  /** o: scene, save, P, me(), foes(), spawn(type, x, z, name), has(type), forts, storm, xmark(dig), unmark(m), show, toast, sfx, fx, pay(gold, xp), keep, name(o), npc(id) */
  constructor(o) { Object.assign(this, o); this.save.zones ||= {}; this.soon = []; this.bits = []; this.enter(); }
  get S() { return this.save.story; }
  get on() { return !!this.S && this.S.n < CH.length; }
  get over() { return !!this.S && this.S.n >= CH.length; }
  get ch() { return this.on ? CH[this.S.n] : null; }
  get pieces() { return this.S ? CH.slice(0, this.S.n).filter(c => c.piece).length : 0; }
  begin() { if (this.S) return; this.save.story = { n: 0 }; this.enter(); this.keep(); this.sfx.bell(); }
  after(t, f) { this.soon.push([t, f]); }
  clear() { if (this.mark) this.unmark(this.mark); this.mark = null; if (this.man) this.man.g.removeFromParent(); this.man = null; for (const b of this.bits) this.scene.remove(b.m); this.bits = []; for (const f of this.foes()) f.story = false; this.foe = null; this.told = false; if (this.bell) { this.scene.remove(this.bell.g); this.bell = null; } }
  /** Puts everything for this chapter in the world. */
  enter() {
    this.clear(); const c = this.ch; if (!c) return; const S = this.S;
    if (c.type === 'dig') { S.spot ||= digSpot(isle(c.isle)); this.mark = this.xmark({ isle: c.isle, x: S.spot.x, z: S.spot.z, done: false, story: true }); }
    if (c.type === 'talk') { S.spot ||= digSpot(isle(c.isle)); const h = this.man = new Human('guide', { seed: .8, look: 0 }); h.g.position.set(S.spot.x, groundH(S.spot.x, S.spot.z), S.spot.z); this.scene.add(h.g); }
    if (c.type === 'fort') { if (!S.armed) { S.armed = true; this.forts.arm(c.isle); } }
    if (c.type === 'search') for (let i = 0; i < 7; i++) { const m = model('wrakhout'), a = i * 2.4, r = 5 + i * 2.6; m.scale.setScalar(.8 + (i % 3) * .22); this.scene.add(m); this.bits.push({ m, x: WRECK.x + Math.cos(a) * r, z: WRECK.z + Math.sin(a) * r, y: 0, r: a }); }
  }
  /** Where to go: for the chart and the goal line. r = a circle to search in. */
  get spot() { const c = this.ch; if (!c) return null; if (c.type === 'search') return { x: WRECK.x + 55, z: WRECK.z - 40, r: 150 }; if (c.type === 'foe') return this.foe ? { x: this.foe.x, z: this.foe.z } : this.sea(isle(c.isle)); if (this.S.spot) return this.S.spot; const i = isle(c.isle); return c.type === 'home' ? null : { x: i.x, z: i.z }; }
  sea(i) { for (let n = 0; n < 24; n++) { const a = n * .62 + 2.2, x = i.x + Math.cos(a) * (i.rx + 105), z = i.z + Math.sin(a) * (i.rz + 105); if (nearestIsle(x, z).d > 78) return { x, z }; } return { x: i.x, z: i.z + i.rz + 130 }; }
  dist() { const m = this.me(); return Math.hypot(m.x - WRECK.x, m.z - WRECK.z); }
  update(dt) {
    for (const q of [...this.soon]) if ((q[0] -= dt) <= 0) { this.soon.splice(this.soon.indexOf(q), 1); q[1](); }
    const c = this.ch; if (!c) return; const me = this.me();
    if (c.type === 'foe' && !this.busy) { if (this.foe?.gone) this.foe = null; if (!this.foe) { const type = c.ship === 'big' ? { jacht: 'snauw', snauw: 'spiegel', spiegel: 'spiegel' }[me.type] : c.ship; if (this.has(type)) { const at = this.sea(isle(c.isle)), f = this.foe = this.spawn(type, at.x, at.z, c.name); f.story = true; if (c.ship === 'big') f.hp = Math.round(f.d.hp * { jacht: .7, snauw: .7, spiegel: 1 }[me.type]); } } else if (c.storm && !this.told && Math.hypot(me.x - this.foe.x, me.z - this.foe.z) < 480) { this.told = true; if (!this.storm.left) this.storm.start(170); this.after(3.6, () => this.toast('tGeertSea', true)); } }
    if (c.boss && !this.told && this.forts.now?.fort.id === c.isle && this.forts.now.phase === 'fight') { this.told = true; this.after(2.6, () => this.toast('tGeert', true)); }
    if (this.man) { const h = this.man, p = h.g.position, d = Math.hypot(this.P.x - p.x, this.P.z - p.z); h.g.visible = d < 400; if (d < 60) { if (d < 9) h.face(Math.atan2(this.P.x - p.x, this.P.z - p.z), dt, 3); h.update(dt, 'idle', d < 9 ? { x: this.P.x, y: this.P.y + 1.6, z: this.P.z } : null); } }
    for (const b of this.bits) { bob(b, dt, .5); b.m.position.set(b.x, b.y, b.z); b.m.rotation.set(b.tx || 0, b.r, b.tz || 0); }
    if (this.bell) this.dive(dt);
  }
  /** What can you do here? mode = helm, deck or land. slow = the ship lies nearly still. */
  act(mode) {
    const c = this.ch; if (!c || this.busy) return null; const me = this.me(), P = this.P;
    if (c.type === 'talk' && mode === 'land' && Math.hypot(P.x - this.man.g.position.x, P.z - this.man.g.position.z) < 2.9) return { k: 'aTalkF', f: () => this.done() };
    if (c.type === 'search' && mode !== 'land' && !this.bell && this.dist() < 26 && Math.abs(me.speed) < 2.4) return { k: 'aBell', hold: 1.6, tick: .4, snd: this.sfx.chain, f: () => this.lower() };
    if (c.type === 'home' && mode === 'land') { const n = this.npc('voyage'); if (Math.hypot(n.x - P.x, n.z - P.z) < 2.9) return { k: 'aHeron', f: () => this.done() }; }
    return null;
  }
  lower() { const g = new THREE.Group(), m = model('duikklok'), r = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, 1, 5), new THREE.MeshStandardMaterial({ color: '#6b543a', roughness: 1 })); g.add(m, r); this.scene.add(g); this.bell = { g, m, r, t: 0, bub: 0 }; this.me().sail = 0; this.toast('tBell'); }
  dive(dt) { // down in 3 seconds, 3 on the bottom, 3 up again
    const b = this.bell, me = this.me(); b.t += dt; const k = b.t < 3 ? b.t / 3 : b.t < 6 ? 1 : 1 - (b.t - 6) / 3, w = me.toWorld(me.d.B / 2 + 1.9, 0, 0), s = seaHeight(w.x, w.z), y = s + 2.6 - 7.5 * k * k * (3 - 2 * k), top = s + 6.5; me.sail = 0; b.m.position.set(w.x, y, w.z); b.r.position.set(w.x, (y + 2.2 + top) / 2, w.z); b.r.scale.y = Math.max(.1, top - y - 2.2);
    if ((b.bub -= dt) < 0) { b.bub = .45; if (k > .4) this.fx.splash(w.x + Math.random() - .5, w.z + Math.random() - .5, .35); if (k < 1) this.sfx.chain(); } if (b.t >= 9) { this.scene.remove(b.g); this.bell = null; this.done(); }
  }
  // ----- the game tells the story what happened -----
  dug() { this.busy = true; this.mark = null; this.after(.8, () => this.done()); }
  /** A ship was sunk or taken. */
  foeDown(f) { if (f.counted) return; f.counted = true; if (f.story) { f.story = false; this.busy = true; this.after(3.2, () => this.done()); } const z = zoneAt(f.x, f.z), q = this.zone(z); if (q.free) return; q.f++; this.check(z, 4.4); }
  /** The chest of a fort was opened. */
  fortDown(id) { if (this.ch?.type === 'fort' && this.ch.isle === id && !this.busy) { this.busy = true; this.after(2.6, () => this.done()); } const z = ZONES.find(q => q.forts.includes(id)); if (!z) return; const q = this.zone(z); if (!q.k.includes(id)) q.k.push(id); if (!q.free) this.check(z, 4.4); }
  done() {
    const c = this.ch; this.busy = false; if (!c) return; const S = this.S; S.n++; delete S.spot; delete S.armed; this.pay(c.pay, 40 + S.n * 12); if (this.over) { if (!this.save.owned.includes('sail:heron')) this.save.owned.push('sail:heron'); this.save.equip.sail = 'heron'; this.look(); this.sfx.cheer(); this.after(.5, () => this.sfx.bell()); } this.sfx.find(); this.enter(); this.keep(); this.show('story', c);
  }
  // ----- the four parts of the sea -----
  zone(z) { return this.save.zones[z.id] ||= { f: 0, k: [] }; }
  isFree(x, z) { return !!this.zone(zoneAt(x, z)).free; }
  check(z, t) { const q = this.zone(z), left = Math.max(0, z.foes - q.f), forts = z.forts.filter(k => !q.k.includes(k)).length; if (left || forts) { this.after(t, () => this.toast(left ? 'tZone' : 'tZoneF', false, this.name(z.name), left || forts)); this.keep(); return; } q.free = true; this.after(t, () => { this.pay(500, 90); this.sfx.cheer(); this.toast('tFree', false, this.name(z.name)); if (ZONES.every(a => this.zone(a).free)) this.after(4, () => { this.pay(2000, 300); this.sfx.find(); this.toast('tAllFree'); this.keep(); }); this.keep(); }); this.keep(); }
}
