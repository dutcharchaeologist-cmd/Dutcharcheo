// Where things come from: which museum pieces, which books, who made the sounds. In the menu, and at the bottom of the cabinet.
const R = 'Rijksmuseum, Amsterdam', M = 'The Metropolitan Museum of Art, New York';
/** [thing, where it is, number, remark] */
const THINGS = [
  [['Tile with a ship', 'Tegel met een schip'], R, 'BK-NM-11954'], [['Bearded-man jug', 'Baardmankruik'], R, 'BK-NM-10069'], [['Lion dollar', 'Leeuwendaalder'], R, 'KOG-MP-1-1558A', ['In the game another year is on the coin.', 'In het spel staat er een ander jaartal op.']], [['Piece of eight', 'Spaanse mat'], R, 'NG-1986-1-15', ['From the wreck of \'t Vliegend Hert. In the game another year is on the coin.', 'Uit het wrak van \'t Vliegend Hert. In het spel staat er een ander jaartal op.']],
  [['Prints from Nova Zembla', 'Prenten van Nova Zembla'], R, 'NG-2011-42-2'], [['Clay pipe', 'Kleipijp'], R, 'BK-NM-318, BK-NM-319'], [['Pistol', 'Pistool'], R, 'NG-2002-23-191-A'], [['Pilgrim\'s badge', 'Pelgrimsinsigne'], M, '466291'], [['Comb', 'Kam'], M, '465459'], [['Painting inside Cornelia\'s virginal: Salomon van Ruysdael, 1648', 'Schildering in het virginaal van Cornelia: Salomon van Ruysdael, 1648'], M, '437586'],
  [['Silk dress', 'Zijden jurk'], 'Museum Kaap Skil, Texel', '', ['After the dress from the Palmwood wreck.', 'Naar de jurk uit het palmhoutwrak.']], [['Child\'s clog', 'Klompje'], 'Alkmaar', '', ['After the clog from a cesspit at the Waagplein.', 'Naar het klompje uit een beerput bij het Waagplein.']]
];

export default g => {
  const { el, btn, t } = g, L2 = a => a[g.lang() === 'nl' ? 1 : 0];
  g.panels.credits = b => {
    const part = (k, ...l) => { const x = el('div', 'box'); x.append(el('h3', '', t(k)), ...l); b.append(x); }, p = k => el('p', '', t(k)); b.append(p('crMaker')); part('crReal', p('crReal1'), p('crReal2'), p('crReal3'));
    const u = el('ul', 'crl'); for (const [n, w, no, more] of THINGS) { const i = el('li'); i.append(el('b', '', L2(n)), document.createTextNode(` ${w}${no ? ', ' + no : ''}. ${more ? L2(more) : ''}`)); u.append(i); } part('crThings', u, p('crFree')); part('crBooks', p('crBooks1'), p('crBooks2')); part('crArt', p('crArt1'), p('crArt2')); const a = el('div', 'acts'); a.append(btn(t('close'), '', () => g.hide())); b.append(a);
  };
  return {
    texts: {
      credits: ['Sources', 'Bronnen'], crOpen: ['View', 'Bekijk'], crMaker: ['Kaper is a game by The Dutch Archaeologist.', 'Kaper is een spel van The Dutch Archaeologist.'],
      crReal: ['Real and made up', 'Echt en verzonnen'], crReal1: ['Made up: the map of this sea, the privateers, De Gouden Reiger and nearly all people you meet.', 'Verzonnen: de kaart van deze zee, de kapers, De Gouden Reiger en bijna alle mensen die je tegenkomt.'], crReal2: ['Made after real examples: the finds, the Palmwood wreck and the story of Nova Zembla. Loading a gun, digging and diving go much faster here than in real life.', 'Gemaakt naar echte voorbeelden: de vondsten, het palmhoutwrak en het verhaal van Nova Zembla. Een kanon laden, graven en duiken gaan hier veel sneller dan in het echt.'],
      crReal3: ['The Brandaris on Terschelling burns on an open fire here, as it did then. Only in 1837 did it get a light that turns.', 'De Brandaris op Terschelling brandt hier op een open vuur, zoals toen. Pas in 1837 kreeg hij een licht dat draait.'],
      crThings: ['The things, and where you can find the real ones', 'De voorwerpen, en waar de echte te vinden zijn'], crFree: ['The photographs of the Rijksmuseum and The Met that were used are free for everybody (CC0).', 'De gebruikte foto\'s van het Rijksmuseum en The Met zijn vrij voor iedereen (CC0).'],
      crBooks: ['Books and research', 'Boeken en onderzoek'], crBooks1: ['Nova Zembla: the diary of Gerrit de Veer (1598), read in the edition of the Hakluyt Society.', 'Nova Zembla: het dagboek van Gerrit de Veer (1598), gelezen in de uitgave van de Hakluyt Society.'], crBooks2: ['Palmwood wreck (Burgzand Noord 17): Cultural Heritage Agency of the Netherlands. Diving bell: after the one with which the guns of the Vasa were raised, Vasa Museum, Stockholm.', 'Palmhoutwrak (Burgzand Noord 17): Rijksdienst voor het Cultureel Erfgoed. Duikklok: naar de klok waarmee de kanonnen van de Vasa zijn bovengehaald, Vasamuseum, Stockholm.'],
      crArt: ['Pictures, sound and technique', 'Beeld, geluid en techniek'], crArt1: ['Ships, houses and things were modelled for this game in Blender. The bodies of the people come from MakeHuman (CC0). The faces are of people who do not exist.', 'Schepen, huizen en voorwerpen zijn voor dit spel gemaakt in Blender. De lichamen van de mensen komen uit MakeHuman (CC0). De gezichten zijn van mensen die niet bestaan.'], crArt2: ['Many textures, the sounds and the voices were made with AI (Higgsfield), the music with ElevenLabs. The 3D runs on three.js (MIT).', 'Veel materialen, de geluiden en de stemmen zijn gemaakt met AI (Higgsfield), de muziek met ElevenLabs. Het 3D-beeld draait op three.js (MIT).']
    },
    css: '.crl{margin:0 0 10px;padding-left:18px;display:grid;gap:5px}#panel .box .crl li{line-height:1.4}.lnk{all:unset;cursor:pointer;text-decoration:underline;font-weight:700;padding:6px 0}.lnk:focus-visible{outline:3px solid var(--gold)}',
    menu(line) { line(t('credits'), btn(t('crOpen'), '', () => g.show('credits'))); },
    cabinet(b) { queueMicrotask(() => { if (g.isOpen() !== 'cabinet') return; const p = el('p', 'note'), a = el('button', 'lnk', t('credits')); a.onclick = () => g.show('credits'); p.append(a); b.append(p); }); }
  };
};
