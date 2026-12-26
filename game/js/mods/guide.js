// The town guide: what there is to do, how far you are, and an arrow to every door. In the menu, and once by itself for players who come back to a town that has grown.
const EDITION = 2; // raise this when there is something new to show
export default g => {
  const { el, btn, t, save, P } = g, D = save.guide ||= { seen: 0, tip: 0 }, M = g.mods; let to = null, quiet = 0;
  const npc = id => g.NPCS.find(n => n.id === id), quay = (a, b) => { const [x, z] = g.jettyPoint(a, b); return { x, z }; };
  /** [name of the texts, where, how far you are] */
  const TOWN = [
    ['Voyage', () => npc('voyage'), () => g.story?.over ? t('gdDone') : ''], ['Shop', () => npc('shop')], ['Trade', () => M.trade && quay(-17.2, 20.9)], ['Museum', () => M.museum && M.museum.OUT, () => t('gdOf', Object.keys(save.finds).length, g.FINDS.length)],
    ['Nova', () => M.nova && M.nova.SPOT, () => M.nova.D.n >= 7 ? t('gdDone') : t('gdOf', M.nova.D.n, 7)], ['House', () => M.house && M.house.OUT], ['Inn', () => M.inn && M.inn.OUT], ['Ghost', () => M.dutchman?.D.st === 2 && M.dutchman.OLD]
  ];
  const lead = (k, o) => { to = { x: o.x, z: o.z, k }; g.hide(); g.toast('gdGo', false, t('gd' + k)); };
  g.panels.guide = b => {
    const ashore = g.mode === 'land' && !g.inside && !g.guest && g.nearestIsle(P.x, P.z).i.main; b.append(el('p', '', t('gdIntro'))); const w = el('div', 'items');
    const row = (k, more, ...x) => { const i = el('div', 'it nvi'), d = el('div'); d.append(el('b', '', t('gd' + k)), el('small', '', t('gd' + k + 'T'))); if (more) d.append(el('small', 'gdn', more)); i.append(d, ...x); w.append(i); };
    for (const [k, at, far] of TOWN) { const o = at(); if (o) row(k, far?.(), ashore ? btn(t('gdWay'), '', () => lead(k, o)) : ''); }
    if (M.dutchman && M.dutchman.D.st !== 2) row('Night', M.dutchman.D.st >= 4 ? t('gdDone') : ''); if (M.dive) row('Dive', t('gdOf', Object.keys(M.dive.D.ask || {}).length, 3), btn(t('gdLook'), '', () => g.show('cabinet'))); if (M.crew) row('Crew', '', btn(t('gdLook'), '', () => g.show('crew'))); b.append(w); if (!ashore) b.append(el('p', 'note', t('gdSea')));
  };
  return {
    texts: {
      guide: ['What is there to do?', 'Wat is er te doen?'], gdIntro: ['Choose something, and the compass shows you the way.', 'Kies iets, dan wijst het kompas je de weg.'], gdSea: ['Go ashore in Amsterdam to be shown the way.', 'Ga aan wal in Amsterdam, dan wijst het kompas je de weg.'], gdWay: ['Show the way', 'Wijs de weg'], gdLook: ['View', 'Bekijk'], gdOf: ['{0} of {1}', '{0} van {1}'], gdDone: ['Done', 'Gehaald'], gdGo: ['Follow the yellow arrow: {0}', 'Volg de gele pijl: {0}'], gdGoal: ['Go to: {0}', 'Ga naar: {0}'], gdTip: ['There is more to do in Amsterdam. Look in the menu', 'In Amsterdam is nog veel meer te doen. Kijk in het menu'],
      gdVoyage: ['Harbour master', 'Havenmeester'], gdVoyageT: ['Voyages, and the story of De Gouden Reiger', 'Reizen, en het verhaal van De Gouden Reiger'], gdShop: ['Shipyard', 'Scheepswerf'], gdShopT: ['Other ships, other sails, a stronger hull', 'Andere schepen, andere zeilen, een sterkere romp'], gdTrade: ['Merchant', 'Koopman'], gdTradeT: ['Buy goods cheaply, sell them on an island', 'Koop goedkoop in, verkoop op een eiland'], gdMuseum: ['Museum', 'Museum'], gdMuseumT: ['Your finds in glass cases', 'Jouw vondsten in vitrines'],
      gdNova: ['Map maker', 'Kaartenmaker'], gdNovaT: ['Spend the winter on Nova Zembla with Willem Barentsz', 'Overwinter op Nova Zembla met Willem Barentsz'], gdHouse: ['Cornelia\'s house', 'Het huis van Cornelia'], gdHouseT: ['Deliver letters to the islands', 'Bezorg brieven op de eilanden'], gdInn: ['Inn', 'Herberg'], gdInnT: ['Soup, rumours and a game of shuffleboard', 'Soep, geruchten en een potje sjoelen'], gdGhost: ['Aaltje, by the water', 'Aaltje, aan het water'], gdGhostT: ['She waits for a ship that never comes home', 'Ze wacht op een schip dat nooit thuiskomt'],
      gdNight: ['Far out at sea, at night', 'Ver op zee, in de nacht'], gdNightT: ['They say a ship sails there, straight against the wind', 'Ze zeggen dat daar een schip vaart, recht tegen de wind in'], gdDive: ['Diving to wrecks', 'Duiken naar wrakken'], gdDiveT: ['Look for a cask with a red flag at sea', 'Zoek op zee een ton met een rode vlag'], gdCrew: ['Sail together', 'Samen varen'], gdCrewT: ['With friends on one ship', 'Met vrienden op één schip']
    },
    css: '.nvi{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:10px}.nvi small{display:block}.gdn{font-weight:800;color:#8a3a1c}',
    on(ev, a) { if (ev === 'start' && D.seen < EDITION) { const back = save.xp > 0 || Object.keys(save.finds).length > 0; D.seen = EDITION; g.keep(); if (back) g.after(1.4, () => { if (!g.isOpen() && !g.guest) g.show('guide'); }); } if (ev === 'ashore' && a === 'amsterdam' && !D.tip && save.xp > 0) { D.tip = 1; g.keep(); g.after(5, () => { if (!g.isOpen() && g.mode === 'land') g.toast('gdTip'); }); } },
    update(dt) { if (!to || g.inside) return; const d = Math.hypot(P.x - to.x, P.z - to.z); if (g.mode !== 'land' || g.guest) { if ((quiet += dt) > 2) to = null; } else { quiet = 0; if (d < 3.4) to = null; } },
    goal: at => to && g.mode === 'land' ? at('gdGoal', to, t('gd' + to.k)) : null,
    menu(line) { line(t('guide'), btn(t('gdLook'), 'blue', () => g.show('guide'))); },
    get to() { return to; }, D, TOWN
  };
};
