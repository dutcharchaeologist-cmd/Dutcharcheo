// Game data. Every text has an English and a Dutch version.

export const SHIPS = {
  jacht: {
    cls: { en: 'Sloop', nl: 'Sloep-klasse' }, name: { en: 'Statenjacht', nl: 'Statenjacht' },
    blurb: {
      en: 'One mast, leeboards, quick to turn. The English word "yacht" comes from the Dutch "jacht".',
      nl: 'Eén mast, zwaarden aan de zijkant en heel wendbaar. Het Engelse woord "yacht" komt van ons "jacht".'
    },
    L: 17, B: 5.4, draft: 1.2, bul: 0.85, sternW: 0.74, taff: 0.75,
    zones: [{ z0: -8.5, z1: -3.2, y: 2.15 }, { z0: -3.2, z1: 8.5, y: 1.35 }],
    guns: 2, gunZ: [-1.6, 2.4], speed: 12.5, accel: 0.55, turn: 0.6, up: 0.62, hp: 5, holes: 4, crew: 1, cam: 25,
    stats: [3, 5, 1]
  },
  snauw: {
    cls: { en: 'Brigantine', nl: 'Brigantijn-klasse' }, name: { en: 'Snauw', nl: 'Snauw' },
    blurb: {
      en: 'Two masts and a privateer\'s favourite around the North Sea in the 1600s.',
      nl: 'Twee masten en in de 17e eeuw een geliefd kapersschip rond de Noordzee.'
    },
    L: 26, B: 7.2, draft: 1.8, bul: 0.95, sternW: 0.72, taff: 1.0,
    zones: [{ z0: -13, z1: -6, y: 3.45 }, { z0: -6, z1: 13, y: 2.15 }],
    guns: 3, gunZ: [-3.6, 0.6, 4.8], speed: 13.6, accel: 0.4, turn: 0.42, up: 0.42, hp: 9, holes: 6, crew: 2, cam: 36,
    stats: [5, 3, 3]
  },
  spiegel: {
    cls: { en: 'Galleon', nl: 'Galjoen-klasse' }, name: { en: 'Spiegelschip', nl: 'Spiegelschip' },
    blurb: {
      en: 'Three masts and a carved, painted stern. The class of De Ruyter\'s flagship De Zeven Provinciën.',
      nl: 'Drie masten en een beschilderde achterkant: de spiegel. De klasse van De Ruyters vlaggenschip De Zeven Provinciën.'
    },
    L: 38, B: 10, draft: 2.7, bul: 1.0, sternW: 0.68, taff: 1.5,
    zones: [{ z0: -19, z1: -13.2, y: 6.1 }, { z0: -13.2, z1: -6.5, y: 4.6 }, { z0: -6.5, z1: 12.4, y: 3.0 }, { z0: 12.4, z1: 19, y: 4.2 }],
    guns: 5, gunZ: [-4.6, -1.2, 2.2, 5.6, 9], speed: 12.2, accel: 0.3, turn: 0.29, up: 0.32, hp: 15, holes: 8, crew: 4, cam: 52,
    stats: [4, 1, 5]
  }
};

// Positions follow the real chart (x = east, z = south); distances are squeezed.
export const ISLANDS = [
  { id: 'texel', name: 'Texel', x: -740, z: 0, rx: 118, rz: 74, rot: -0.5, h: 7, seed: 1.7, farm: true },
  { id: 'vlieland', name: 'Vlieland', x: -515, z: -370, rx: 96, rz: 40, rot: 0.45, h: 9, seed: 4.2 },
  { id: 'terschelling', name: 'Terschelling', x: -40, z: -615, rx: 134, rz: 46, rot: 0.22, h: 9, seed: 7.9, light: true },
  { id: 'ameland', name: 'Ameland', x: 540, z: -700, rx: 112, rz: 42, rot: 0.06, h: 8, seed: 11.3 },
  { id: 'schier', name: 'Schiermonnikoog', x: 1090, z: -755, rx: 88, rz: 42, rot: 0.1, h: 7, seed: 15.8 },
  { id: 'griend', name: 'Griend', x: -135, z: -350, rx: 40, rz: 32, rot: 0.8, h: 3, seed: 19.1 },
  { id: 'wieringen', name: 'Wieringen', x: -470, z: 245, rx: 72, rz: 48, rot: 0.3, h: 6, seed: 23.5, farm: true },
  { id: 'urk', name: 'Urk', x: 340, z: 685, rx: 50, rz: 42, rot: 0, h: 9, seed: 27.4, farm: true },
  { id: 'schokland', name: 'Schokland', x: 590, z: 770, rx: 32, rz: 76, rot: 0.1, h: 3.5, seed: 31.6, farm: true },
  { id: 'marken', name: 'Marken', x: -520, z: 720, rx: 54, rz: 46, rot: 0.5, h: 3.5, seed: 35.2, farm: true },
  // sandbanks with a fort on them. The names are real, the forts are invented. fort = how strong
  { id: 'engelsmanplaat', name: 'Engelsmanplaat', x: 825, z: -455, rx: 64, rz: 54, rot: 0.2, h: 3.5, seed: 39.7, fort: 1 },
  { id: 'breezand', name: 'Breezand', x: 430, z: 95, rx: 74, rz: 62, rot: -0.3, h: 4, seed: 43.3, fort: 2 },
  { id: 'rottum', name: 'Rottumeroog', x: 1270, z: -300, rx: 94, rz: 78, rot: 0.1, h: 5, seed: 47.9, fort: 3 },
  // the mainland of Holland, with Amsterdam on its shore. Keep it last: the erosion maps only cover the islands above.
  { id: 'amsterdam', name: 'Amsterdam', x: -1560, z: 560, rx: 680, rz: 900, rot: 0, h: 1.1, seed: 3.3, port: true, main: true }
];

// Four parts of the sea to free: so many privateers beaten there, and these forts taken.
export const ZONES = [
  { id: 'zuid', name: { en: 'Zuiderzee', nl: 'Zuiderzee' }, isles: ['marken', 'urk', 'schokland'], foes: 3, forts: [] },
  { id: 'west', name: { en: 'Western Wadden', nl: 'Westelijke Wadden' }, isles: ['texel', 'vlieland', 'wieringen', 'griend'], foes: 3, forts: [] },
  { id: 'mid', name: { en: 'Middle Wadden', nl: 'Middelste Wadden' }, isles: ['terschelling', 'ameland', 'breezand'], foes: 3, forts: ['breezand'] },
  { id: 'oost', name: { en: 'Eastern Wadden', nl: 'Oostelijke Wadden' }, isles: ['schier', 'engelsmanplaat', 'rottum'], foes: 3, forts: ['engelsmanplaat', 'rottum'] }
];

// Places where a wreck lies on the bottom. There the bottom is less deep: y = depth, r = size of the flat part (m).
export const WRECKS = [
  { id: 'reiger', x: 905, z: 215, y: -15, r: 34 },
  { id: 'palmhout', x: -610, z: 118, y: -9, r: 24 },
  { id: 'beurtschip', x: 455, z: 590, y: -8, r: 22 }
];

export const RARITY = {
  common: { en: 'Common', nl: 'Gewoon', w: 60, pay: 90, xp: 20, col: '#5E7F6A' },
  rare: { en: 'Rare', nl: 'Zeldzaam', w: 32, pay: 220, xp: 45, col: '#2D6CB5' },
  legend: { en: 'Legendary', nl: 'Legendarisch', w: 8, pay: 600, xp: 120, col: '#D98A12' }
};

// The sea and the X marks are fiction. The objects and the facts are real.
export const FINDS = [
  { id: 'pipe', r: 'common', year: '± 1650', name: { en: 'Clay pipe', nl: 'Kleipijp' },
    fact: {
      en: 'Clay pipes broke easily, so people threw them away by the thousands. The shape of the bowl kept changing, which lets archaeologists use a pipe to date the soil layer around it.',
      nl: 'Kleipijpen braken snel en werden met duizenden tegelijk weggegooid. De vorm van de kop veranderde steeds. Daarom kunnen archeologen met een pijp de grondlaag eromheen dateren.' } },
  { id: 'tile', r: 'common', year: '± 1660', name: { en: 'Delft blue tile', nl: 'Delfts blauwe tegel' },
    fact: {
      en: 'Dutch potters imitated blue and white porcelain from China. Tiles like this lined fireplaces and walls, where they kept out damp and dirt.',
      nl: 'Nederlandse pottenbakkers maakten het blauw-witte porselein uit China na. Zulke tegels zaten langs haarden en muren en hielden vocht en vuil tegen.' } },
  { id: 'comb', r: 'common', year: '± 800', name: { en: 'Antler comb', nl: 'Kam van gewei' },
    fact: {
      en: 'Combs like this turn up in terps, the man-made mounds people lived on along the northern coast before there were dikes.',
      nl: 'Zulke kammen komen tevoorschijn in terpen: de opgeworpen heuvels waarop mensen langs de noordkust woonden voordat er dijken waren.' } },
  { id: 'skate', r: 'common', year: '± 1200', name: { en: 'Bone skate', nl: 'Glis (benen schaats)' },
    fact: {
      en: 'Before iron skates, people tied animal bones under their shoes. Bone does not cut into ice, so they pushed themselves along with a pointed stick.',
      nl: 'Vóór de ijzeren schaats bonden mensen dierenbotten onder hun schoenen. Bot snijdt niet in het ijs, dus duwden ze zich vooruit met een prikstok.' } },
  { id: 'clog', r: 'rare', year: '± 1500', name: { en: 'Wooden shoe', nl: 'Klomp' },
    fact: {
      en: 'In Alkmaar, archaeologists pulled a clog of about 500 years old out of a cesspit. It was made of birch. Old clogs are rare, because worn-out ones usually ended up in the fire.',
      nl: 'In Alkmaar haalden archeologen een klomp van zo\'n 500 jaar oud uit een beerput. Hij was van berkenhout. Oude klompen zijn zeldzaam, want versleten exemplaren gingen meestal het vuur in.' } },
  { id: 'badge', r: 'rare', year: '± 1400', name: { en: 'Pilgrim badge', nl: 'Pelgrimsinsigne' },
    fact: {
      en: 'A cheap souvenir of lead and tin, pinned to a hat after a pilgrimage. Many were found in the drowned villages of Zeeland, where the wet clay preserved them.',
      nl: 'Een goedkoop souvenir van lood en tin, dat je na een bedevaart op je hoed speldde. Er zijn er veel gevonden in de verdronken dorpen van Zeeland, waar de natte klei ze bewaarde.' } },
  { id: 'jug', r: 'rare', year: '± 1650', name: { en: 'Bearded-man jug', nl: 'Baardmankruik' },
    fact: {
      en: 'These stoneware jugs with a bearded face came from the German Rhineland. They were shipped all over the world and turn up in Dutch shipwrecks as far away as Australia.',
      nl: 'Deze steengoed kruiken met een bebaard gezicht kwamen uit het Duitse Rijnland. Ze gingen de hele wereld over en liggen zelfs in Nederlandse scheepswrakken bij Australië.' } },
  { id: 'lion', r: 'rare', year: '1641', name: { en: 'Lion dollar', nl: 'Leeuwendaalder' },
    fact: {
      en: 'This silver coin travelled from the Baltic to the Levant and New Amsterdam. The word "dollar" is related to "daalder", the Dutch name for this kind of coin.',
      nl: 'Deze zilveren munt reisde van de Oostzee tot de Levant en Nieuw-Amsterdam. Het woord "dollar" is verwant aan "daalder".' } },
  { id: 'real', r: 'rare', year: '1628', name: { en: 'Piece of eight', nl: 'Spaanse mat' },
    fact: {
      en: 'In 1628 Piet Hein captured the Spanish silver fleet in the Bay of Matanzas, Cuba. The silver had been mined by forced labour in the Spanish colonies.',
      nl: 'In 1628 veroverde Piet Hein de Spaanse zilvervloot in de Baai van Matanzas, bij Cuba. Het zilver was onder dwang gedolven in de Spaanse koloniën.' } },
  { id: 'astro', r: 'legend', year: '± 1600', name: { en: 'Mariner\'s astrolabe', nl: 'Zeeastrolabium' },
    fact: {
      en: 'With this heavy brass ring a navigator measured the height of the sun to work out how far north or south he was. Only a little over a hundred are known, many of them from shipwrecks.',
      nl: 'Met deze zware koperen ring mat een stuurman de hoogte van de zon, om te weten hoe noordelijk of zuidelijk hij zat. Er zijn er maar iets meer dan honderd bekend, veel daarvan uit scheepswrakken.' } },
  { id: 'prints', r: 'legend', year: '1596', name: { en: 'Prints from Nova Zembla', nl: 'Prenten van Nova Zembla' },
    fact: {
      en: 'Willem Barentsz carried prints as trade goods and left them in his winter hut. They were found in 1871, frozen into solid blocks. A century later the Rijksmuseum separated the sheets.',
      nl: 'Willem Barentsz nam prenten mee als handelswaar en liet ze achter in het Behouden Huys. In 1871 werden ze gevonden, vastgevroren tot blokken. Een eeuw later haalde het Rijksmuseum de vellen van elkaar.' } },
  { id: 'dress', r: 'legend', year: '± 1650', name: { en: 'Silk dress from a wreck', nl: 'Zijden jurk uit een wrak' },
    fact: {
      en: 'In 2014 divers brought up a chest from a wreck near Texel. Inside was a silk dress that had survived some 360 years on the seabed. It is on show at Museum Kaap Skil. The wreck is protected: taking things from it is illegal.',
      nl: 'In 2014 haalden duikers een kist uit een wrak bij Texel. Daarin zat een zijden jurk die zo\'n 360 jaar op de zeebodem had overleefd. Je ziet hem in Museum Kaap Skil. Het wrak is beschermd: er iets uit meenemen is verboden.' } }
];

export const RANKS = [
  { xp: 0, en: 'Deckhand', nl: 'Matroos' }, { xp: 120, en: 'Boatswain', nl: 'Bootsman' },
  { xp: 320, en: 'Helmsman', nl: 'Stuurman' }, { xp: 700, en: 'Skipper', nl: 'Schipper' },
  { xp: 1300, en: 'Captain', nl: 'Kapitein' }, { xp: 2200, en: 'Vice-admiral', nl: 'Viceadmiraal' },
  { xp: 3600, en: 'Lieutenant-admiral', nl: 'Luitenant-admiraal' }
];

// Cosmetics only: nothing here makes a ship faster or stronger.
// g = price in guilders (earned by playing). set = only part of a paid set.
export const COSMETICS = {
  sail: [
    { id: 'plain', g: 0, en: 'Flax canvas', nl: 'Vlaslinnen' },
    { id: 'tan', g: 250, en: 'Tanned sails', nl: 'Getaande zeilen' },
    { id: 'tricolour', g: 450, en: 'Prince\'s stripes', nl: 'Prinsenbanen' },
    { id: 'mill', g: 700, en: 'Windmill', nl: 'Windmolen' },
    { id: 'heron', story: true, en: 'Golden heron', nl: 'Gouden reiger' },
    { id: 'delft', set: 'delft', en: 'Delft tiles', nl: 'Delfts tegelwerk' },
    { id: 'lion', set: 'provinces', en: 'Golden lion', nl: 'Gouden leeuw' },
    { id: 'tulip', set: 'tulip', en: 'Semper Augustus', nl: 'Semper Augustus' }
  ],
  flag: [
    { id: 'states', g: 0, en: 'States flag', nl: 'Statenvlag' },
    { id: 'prince', g: 150, en: 'Prince\'s flag', nl: 'Prinsenvlag' },
    { id: 'amsterdam', g: 300, en: 'Amsterdam', nl: 'Amsterdam' },
    { id: 'friesland', g: 300, en: 'Friesland', nl: 'Friesland' },
    { id: 'jack', set: 'provinces', en: 'Prince\'s jack', nl: 'Prinsengeus' }
  ],
  paint: [
    { id: 'green', g: 0, en: 'Dutch green', nl: 'Hollands groen', c: ['#2f5d46', '#d8a53a'] },
    { id: 'red', g: 200, en: 'Ox red', nl: 'Ossenbloed', c: ['#8e2b20', '#e0b04c'] },
    { id: 'blue', g: 200, en: 'Zuiderzee blue', nl: 'Zuiderzeeblauw', c: ['#27527f', '#e9dcb8'] },
    { id: 'black', g: 400, en: 'Privateer black', nl: 'Kaperzwart', c: ['#23201f', '#c8452d'] },
    { id: 'delft', set: 'delft', en: 'Delft white', nl: 'Delfts wit', c: ['#eef1f4', '#1f4fa3'] },
    { id: 'gold', set: 'provinces', en: 'Admiral\'s gold', nl: 'Admiraalsgoud', c: ['#7a1f1a', '#f0b83a'] },
    { id: 'tulip', set: 'tulip', en: 'Tulip pink', nl: 'Tulpenroze', c: ['#c9315a', '#fff1e0'] }
  ],
  stern: [
    { id: 'amsterdam', g: 0, en: 'Three crosses', nl: 'Drie kruisen' },
    { id: 'mill', g: 350, en: 'The mill', nl: 'De molen' },
    { id: 'sun', g: 500, en: 'The rising sun', nl: 'De opgaande zon' },
    { id: 'delft', set: 'delft', en: 'Delft tableau', nl: 'Tegeltableau' },
    { id: 'provinces', set: 'provinces', en: 'Seven provinces', nl: 'Zeven provinciën' },
    { id: 'tulip', set: 'tulip', en: 'Tulip vase', nl: 'Tulpenvaas' }
  ]
};

// Example prices. Change them here; js/pay.js decides how payment works.
export const SETS = [
  { id: 'provinces', eur: 4.99, col: '#8c1f18', name: { en: 'The Seven Provinces', nl: 'De Zeven Provinciën' },
    items: { sail: 'lion', flag: 'jack', paint: 'gold', stern: 'provinces' },
    text: { en: 'Golden lion on the sails, seven coats of arms on the stern.', nl: 'Gouden leeuw in het zeil, zeven wapens op de spiegel.' } },
  { id: 'delft', eur: 3.99, col: '#1f4fa3', name: { en: 'Delft Blue', nl: 'Delfts Blauw' },
    items: { sail: 'delft', paint: 'delft', stern: 'delft' },
    text: { en: 'Your whole ship as a piece of Delftware.', nl: 'Je hele schip als een stuk Delfts aardewerk.' } },
  { id: 'tulip', eur: 2.99, col: '#c9315a', name: { en: 'Tulip Mania', nl: 'Tulpenmanie' },
    items: { sail: 'tulip', paint: 'tulip', stern: 'tulip' },
    text: { en: 'Flamed like the Semper Augustus, the famous striped tulip.', nl: 'Gevlamd als de Semper Augustus, de beroemde gestreepte tulp.' } }
];

export const FOES = ['Jan met de Haak', 'De Zwarte Smid', 'Kapitein Roest', 'Lange Pier', 'De Rode Duivel', 'Kreupele Klaas', 'De Weduwe', 'Boze Baart'];
