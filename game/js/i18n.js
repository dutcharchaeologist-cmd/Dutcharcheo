import { save } from './save.js';

const T = {
  tagline: ['An invented sea. Real finds.', 'Een verzonnen zee. Echte vondsten.'],
  play: ['Set sail', 'Uitvaren'], resume: ['Back to the ship', 'Terug naar het schip'],
  story: ['De Gouden Reiger', 'De Gouden Reiger'], aTalkF: ['Talk to old Sybren', 'Praat met de oude Sybren'], aHeron: ['Hand over the golden heron', 'Geef de gouden reiger'], aBell: ['Hold to lower the diving bell', 'Houd vast: duikklok laten zakken'],
  oTalkR: ['Ask the harbour master about De Gouden Reiger', 'Vraag de havenmeester naar De Gouden Reiger'], oTalkF: ['Look for old Sybren on {0}', 'Zoek de oude Sybren op {0}'], oStorm: ['Storm the fort on {0}', 'Bestorm het fort op {0}'], oWreck: ['Sail to the circle on the chart', 'Vaar naar de cirkel op de kaart'], oHeron: ['Bring the golden heron to the harbour master', 'Breng de gouden reiger naar de havenmeester'],
  oCold: ['Look for the wreck: cold', 'Zoek het wrak: koud'], oWarm: ['Look for the wreck: warm', 'Zoek het wrak: warm'], oHot: ['Look for the wreck: hot!', 'Zoek het wrak: heet!'], oSlow: ['You are above the wreck. Stop the ship', 'Je ligt boven het wrak. Leg het schip stil'], oBell: ['Lower the diving bell', 'Laat de duikklok zakken'],
  tBell: ['The diving bell goes down…', 'De duikklok gaat naar beneden…'], tGeertSea: ['There is Zwarte Geert, in the middle of the storm!', 'Daar is Zwarte Geert, midden in de storm!'], tGeert: ['Zwarte Geert: "Come and get your heron!"', 'Zwarte Geert: "Kom je reiger maar halen!"'],
  tZone: ['{0}: {1} more privateers to go', '{0}: nog {1} kapers te gaan'], tZoneF: ['{0}: only the forts are left ({1})', '{0}: alleen de forten nog ({1})'], tFree: ['{0} is free! The merchants thank you', '{0} is vrij! De kooplieden bedanken je'], tAllFree: ['The whole sea is free. You are a hero of the Republic', 'De hele zee is vrij. Je bent een held van de Republiek'],
  sIntro: ['In 1651 De Gouden Reiger sank on her way home from the East, with a golden heron on board. The skipper tore his chart into five pieces. Find them all, and find the wreck before Zwarte Geert does.', 'In 1651 verging De Gouden Reiger op de thuisreis uit de Oost, met een gouden reiger aan boord. De schipper scheurde zijn kaart in vijf stukken. Zoek ze alle vijf, en vind het wrak voordat Zwarte Geert dat doet.'], sBegin: ['Begin the story', 'Begin het verhaal'], sGo: ['Continue', 'Verder'], sLog: ['Open the logbook', 'Open het logboek'],
  sChap: ['Chapter {0} of {1}', 'Hoofdstuk {0} van {1}'], sDone: ['Chapter {0} done', 'Hoofdstuk {0} gehaald'], sNext: ['What now', 'Wat nu'], sMap: ['Pieces of the chart: {0} of {1}', 'Stukken van de kaart: {0} van {1}'], sReal: ['Really true', 'Echt waar'], sPast: ['Done so far', 'Al gehaald'], sZones: ['Free the sea', 'Bevrijd de zee'], sZonesT: ['Beat privateers and take their forts. Where the sea is free, few of them dare to return.', 'Versla kapers en neem hun forten in. Waar de zee vrij is, durven er weinig terug te komen.'], sFree: ['Free', 'Vrij'], sZoneN: ['{0} of {1} privateers', '{0} van {1} kapers'], sZoneK: ['{0} of {1} forts', '{0} van {1} forten'], sEnd: ['The story is finished. The Gouden Reiger rests, and the heron is home.', 'Het verhaal is uit. De Gouden Reiger rust, en de reiger is thuis.'], sFiction: ['The ship, the forts and Zwarte Geert are invented. The islands are real.', 'Het schip, de forten en Zwarte Geert zijn verzonnen. De eilanden zijn echt.'], sStory: ['Reward for the story', 'Beloning van het verhaal'], kLog: ['Logbook', 'Logboek'],
  aRow: ['Row back to your ship', 'Roei terug naar je schip'], aIsle: ['Go ashore on {0}', 'Aan wal op {0}'], aMoor: ['Moor in Amsterdam', 'Aanleggen in Amsterdam'],
  aOut: ['Go outside', 'Naar buiten'],
  shop: ['Shipyard', 'Scheepswerf'], cabinet: ['Cabinet of finds', 'Rariteitenkabinet'], map: ['Sea chart', 'Zeekaart'],
  voyages: ['Voyages', 'Reizen'], menu: ['Menu', 'Menu'], help: ['How to play', 'Uitleg'], close: ['Close', 'Sluiten'],
  speed: ['Speed', 'Snelheid'], turn: ['Turning', 'Wendbaarheid'], power: ['Firepower', 'Vuurkracht'],
  loading: ['Rigging the ship…', 'Het schip wordt opgetuigd…'],
  loadFail: ['Loading failed. Refresh the page to try again.', 'Laden is mislukt. Ververs de pagina om het opnieuw te proberen.'],
  noGL: ['This browser cannot show 3D graphics (WebGL). Try another browser or device.', 'Deze browser kan geen 3D-beelden tonen (WebGL). Probeer een andere browser of een ander apparaat.'],
  // HUD
  sail: ['Sail', 'Zeil'], anchorDown: ['At anchor', 'Voor anker'], water: ['Water in the hold', 'Water in het ruim'], leaks: ['Leaks', 'Lekken'],
  shot: ['Shot', 'Kogels'], wind: ['Wind', 'Wind'], aboard: ['Finds aboard', 'Vondsten aan boord'], reload: ['Reloading', 'Herladen'], port: ['Port', 'Bakboord'], star: ['Starboard', 'Stuurboord'], ready: ['Ready', 'Klaar'], guilders: ['guilders', 'gulden'],
  // actions
  aWheel: ['Take the wheel', 'Neem het roer'], aLeave: ['Let go', 'Loslaten'],
  aAnchorUp: ['Raise the anchor', 'Licht het anker'], aAnchorDown: ['Drop the anchor', 'Laat het anker vallen'],
  aCannon: ['Man the cannon', 'Bemen het kanon'], aRepair: ['Hold to repair', 'Houd vast: repareren'], aPump: ['Hold to pump', 'Houd vast: pompen'],
  aAshore: ['Go ashore', 'Aan wal gaan'], aSwim: ['Take the sloop ashore', 'Met de sloep aan wal'], aBoard: ['Go aboard', 'Aan boord gaan'],
  aLocked: ['Open the treasure chest', 'Open de schatkist'], tLocked: ['Locked. Defeat everyone in the fort first', 'Op slot. Versla eerst iedereen in het fort'], tAlarm: ['Alarm! The guards have seen you', 'Alarm! De wacht heeft je gezien'], tFortWon: ['The fort is yours! Open the treasure chest', 'Het fort is van jou! Open de schatkist'], tFortFire: ['The fort opens fire! Sail close under the walls', 'Het fort schiet! Vaar tot vlak onder de muren'], tFortHint: ['Your men follow you. Go in through the gate', 'Je mannen volgen je. Ga door de poort naar binnen'], oFort: ['Defeat the garrison: {0} left', 'Versla de bezetting: nog {0}'],
  aClimb: ['Climb onto the quay', 'Klim op de kade'], aFlee: ['Hold to retreat to your ship', 'Houd vast: terugtrekken'], aBoardFoe: ['Throw the hooks and board', 'Gooi de haken en enter'], aLoot: ['Hold to open the chest', 'Houd vast: kist openen'], aBack: ['Back to your ship', 'Terug naar je schip'], tBoardHint: ['She is crippled. Come alongside to board her', 'Ze is lam geschoten. Kom langszij om te enteren'], tGrapple: ['Hooks away!', 'Haken uit!'], tFight: ['Draw your sword! Hold the right mouse button or F to parry', 'Trek je zwaard! Pareer met de rechtermuisknop of F'], tFightT: ['Draw your sword! Hold the shield to parry', 'Trek je zwaard! Houd het schild vast om te pareren'], tCaptain: ['Their captain joins the fight', 'Hun kapitein mengt zich in het gevecht'], tWon: ['The deck is yours! Open the chest', 'Het dek is van jou! Open de kist'], tPrize: ['Ship captured: +{0} guilders with ransom', 'Schip veroverd: +{0} gulden met losgeld'], tBeaten: ['Driven off! You wake up on your own deck', 'Teruggeslagen! Je komt bij op je eigen dek'], tFled: ['Lines cut. She gets away', 'Lijnen gekapt. Ze ontkomt'], tPrizeFriend: ['That ship is ours now', 'Dat schip is nu van ons'], oFight: ['Beat the crew: {0} to go', 'Versla de bemanning: nog {0}'], oLoot: ['Open the chest on deck', 'Open de kist op het dek'], oBack: ['Cross the plank to your ship', 'Ga over de plank naar je schip'], oThrow: ['Hold on, the ships are pulled together', 'Hou je vast, de schepen worden naar elkaar getrokken'], health: ['Health', 'Gezondheid'], kBlock: ['Parry', 'Pareren'], right: ['Right click', 'Rechts'],
  hBoard: ['Board a ship: shoot her crippled, sail alongside and press E. Watch their swords: when one goes up, parry. Right after a parry he is open. A captured ship pays more than a sunken one.', 'Enteren: schiet een schip lam, vaar langszij en druk op E. Let op hun zwaard: gaat het omhoog, pareer dan. Vlak daarna is hij open. Een veroverd schip levert meer op dan een gezonken schip.'],
  aSpade: ['Take your spade', 'Pak je schep'], sword: ['Sword', 'Zwaard'], spade: ['Spade', 'Schep'], windL: ['Wind', 'Wind'], tAutoOn: ['The crew handles the sails', 'De bemanning regelt de zeilen'], tAutoOff: ['You set the sails yourself', 'Je regelt zelf de zeilen'], tEasy: ['Easy, captain!', 'Rustig aan, schipper!'], kJump: ['Jump', 'Springen'], kItem: ['Sword / spade', 'Zwaard / schep'], kAuto: ['Crew handles the sails', 'Bemanning regelt de zeilen'], kHit: ['Fire / swing your sword', 'Vuren / uithalen met je zwaard'],
  aDig: ['Hold to dig', 'Houd vast: graven'], aTalkV: ['Ask for a voyage', 'Vraag om een reis'], aTalkS: ['Visit the shipyard', 'Bezoek de scheepswerf'],
  aTalkC: ['Hand in your finds', 'Lever je vondsten in'], aFire: ['Fire', 'Vuur'], aCab: ['Visit the cabinet', 'Bekijk het kabinet'],
  // toasts
  tNeedAnchor: ['Drop the anchor before you leave the ship', 'Laat het anker vallen voordat je van boord gaat'],
  tAnchorUp: ['Anchor is up', 'Anker is op'], tAnchorDown: ['Anchor holds', 'Het anker houdt'], tHit: ['We are hit! Repair the leak', 'We zijn geraakt! Dicht het lek'],
  tGround: ['Aground! Steer clear of the shallows', 'Aan de grond! Blijf weg van het ondiepe water'], tGreet: ['{0} greets you', '{0} groet je'], tFriend: ['Hold your fire, that is a Dutch ship!', 'Niet schieten, dat is een Nederlands schip!'], tFixed: ['Leak repaired', 'Lek gedicht'], tSunkFoe: ['Privateer sunk! Pick up the cargo', 'Kaper gezonken! Pik de lading op'],
  tCargo: ['Cargo hauled in: +{0} guilders', 'Lading binnengehaald: +{0} gulden'], tSail: ['A sail! Dunkirk privateer', 'Zeil in zicht! Duinkerker kaper'],
  tCloser: ['Too far from shore', 'Te ver van de wal'], tNoShot: ['Out of shot. Restock in Amsterdam', 'Geen kogels meer. Vul aan in Amsterdam'], tDisturbed: ['The sand looks disturbed here', 'Het zand lijkt hier omgewoeld'],
  tStocked: ['Restocked: shot is full', 'Aangevuld: kogels zijn vol'], tRank: ['Promoted to {0}', 'Bevorderd tot {0}'], tEdge: ['Here the chart ends. Turn back', 'Hier houdt de kaart op. Keer om'],
  tVoyageDone: ['Voyage complete. Hand it in at Amsterdam', 'Reis voltooid. Lever hem in Amsterdam in'], tStowed: ['Find stowed aboard', 'Vondst aan boord gebracht'], tSwimBack: ['Swim back to your ship', 'Zwem terug naar je schip'],
  tMoor: ['Amsterdam: you can moor here', 'Amsterdam: hier kun je aanleggen'], tLandHere: ['{0}: you can go ashore here', '{0}: hier kun je aan wal'], tNoMoney: ['Not enough guilders', 'Niet genoeg gulden'],
  tNewSet: ['{0} is yours', '{0} is van jou'], tStorm: ['A storm is coming!', 'Er komt een storm!'], tCalm: ['The storm is over', 'De storm is voorbij'],
  tBounty: ['Bounty earned: {0} guilders', 'Premie verdiend: {0} gulden'],
  // objectives
  oTalk: ['Walk down the jetty and ask for a voyage', 'Loop de steiger af en vraag om een reis'],
  oBoard: ['Go back to your ship', 'Ga terug naar je schip'], oAnchor: ['Set sail, the crew raises the anchor', 'Hijs de zeilen, de bemanning licht het anker'], oHelm: ['Take the helm at the stern', 'Neem het roer achterop'],
  oSailTo: ['Sail to {0}', 'Vaar naar {0}'], oLand: ['Go ashore on {0}', 'Ga aan wal op {0}'], oDig: ['Find the X on {0}', 'Zoek de X op {0}'],
  oHunt: ['Sink the ship of {0}', 'Breng het schip van {0} tot zinken'], oReturn: ['Bring your finds to Amsterdam', 'Breng je vondsten naar Amsterdam'], oHand: ['Hand in your finds at the cabinet', 'Lever je vondsten in bij het kabinet'], oFree: ['Sail freely, or fetch a voyage in Amsterdam', 'Vaar vrij rond, of haal een reis in Amsterdam'],
  // voyages
  vIntro: ['Choose one voyage. Finds are only yours once you bring them back to Amsterdam.', 'Kies één reis. Vondsten zijn pas van jou als je ze terugbrengt naar Amsterdam.'],
  vDig1: ['One X', 'Eén kruis'], vDig3: ['Three crosses', 'Drie kruisen'], vHunt: ['Privateer hunt', 'Kaperjacht'],
  vDig1t: ['A short trip. Dig up one find on {0}.', 'Een korte reis. Graaf één vondst op, op {0}.'], vDig3t: ['Dig on {0}. More chance of something rare.', 'Graaf op {0}. Meer kans op iets zeldzaams.'],
  vHuntt: ['{0} raids fishing boats near {1}. Sink the ship.', '{0} overvalt vissers bij {1}. Breng het schip tot zinken.'],
  vTake: ['Take this voyage', 'Neem deze reis'], vActive: ['Current voyage', 'Huidige reis'], vDrop: ['Give up this voyage', 'Geef deze reis op'], vReward: ['Reward', 'Beloning'], perFind: ['per find', 'per vondst'],
  // finds
  fFound: ['You found', 'Gevonden'], fNew: ['New in your cabinet once you reach Amsterdam', 'Nieuw in je kabinet zodra je in Amsterdam bent'], fCarry: ['Carry it to the ship', 'Breng naar het schip'],
  fReal: ['Found something yourself? Leave it where it is and report it to the municipality or the national heritage agency.', 'Zelf iets gevonden? Laat het liggen en meld het bij de gemeente of de Rijksdienst voor het Cultureel Erfgoed.'],
  cIntro: ['{0} of {1} finds. The sea is invented, these objects are real.', '{0} van {1} vondsten. De zee is verzonnen, deze voorwerpen zijn echt.'], cUnknown: ['Not found yet', 'Nog niet gevonden'], cHanded: ['Handed in', 'Ingeleverd'], cPaid: ['Finder\'s fee', 'Vindersloon'], cNothing: ['You have no finds aboard. Fetch a voyage first.', 'Je hebt geen vondsten bij je. Haal eerst een reis op.'],
  cFrom: ['Year', 'Jaar'],
  // sink
  sunk: ['Your ship has sunk', 'Je schip is gezonken'], sunkText: ['Pump or drown, sailors said. You wash ashore in Amsterdam and get a new ship. Finds that were still aboard are lost.', 'Pompen of verzuipen, zeiden zeelui. Je spoelt aan in Amsterdam en krijgt een nieuw schip. Vondsten die nog aan boord waren, ben je kwijt.'], sunkGo: ['Start again in Amsterdam', 'Opnieuw beginnen in Amsterdam'],
  // shop
  sSets: ['Sets', 'Sets'], sSail: ['Sails', 'Zeilen'], sFlag: ['Flags', 'Vlaggen'], sPaint: ['Hull', 'Romp'], sStern: ['Stern', 'Spiegel'],
  sNote: ['Everything here only changes how your ship looks. No loot boxes, no advantage in battle.', 'Alles hier verandert alleen het uiterlijk van je schip. Geen lootboxen, geen voordeel in gevechten.'],
  sUse: ['Use', 'Gebruik'], sUsed: ['In use', 'In gebruik'], sBuy: ['Buy', 'Koop'], sInSet: ['Part of {0}', 'Onderdeel van {0}'], sOwned: ['Yours', 'Van jou'], sTry: ['Try on', 'Passen'],
  pTitle: ['Test payment', 'Testbetaling'], pText: ['This is a test version. No money is charged and you do not enter payment details. In the real game this is where checkout opens.', 'Dit is een testversie. Er wordt niets afgeschreven en je vult geen betaalgegevens in. In de echte game opent hier de afrekenpagina.'], pGo: ['Unlock for free (test)', 'Gratis ontgrendelen (test)'], pNo: ['Cancel', 'Annuleren'],
  // menu
  mRescue: ['Stuck? Return to your ship', 'Vast? Terug naar je schip'], mSound: ['Sound', 'Geluid'], mGfx: ['Graphics', 'Beeldkwaliteit'], gAuto: ['Automatic', 'Automatisch'], gLow: ['Fast', 'Snel'], gHigh: ['Beautiful', 'Mooi'], mGfxNote: ['The game restarts when you change this. Your progress is kept.', 'De game start opnieuw als je dit wijzigt. Je voortgang blijft bewaard.'], mLang: ['Language', 'Taal'], mShip: ['Choose another ship', 'Ander schip kiezen'], mReset: ['Erase progress', 'Voortgang wissen'], mSure: ['Tap again to erase', 'Tik nog eens om te wissen'], on: ['On', 'Aan'], off: ['Off', 'Uit'], mSave: ['Your progress is saved in this browser only.', 'Je voortgang wordt alleen in deze browser bewaard.'],
  // help
  h1: ['Fetch a voyage in Amsterdam and go aboard.', 'Haal een reis in Amsterdam en ga aan boord.'], h2: ['Take the helm and set sail: the crew raises the anchor. With the wind behind you, you go fastest.', 'Neem het roer en hijs de zeilen: de bemanning licht het anker. Met de wind mee ga je het snelst.'], h3: ['Sail close to an island and go ashore. The sloop takes you there and back. Dig at the X.', 'Vaar dicht naar een eiland en ga aan wal. De sloep brengt je heen en terug. Graaf bij de X.'], h4: ['Under fire? Look to one side at the helm and fire a broadside, or aim a cannon yourself.', 'Onder vuur? Kijk aan het roer opzij en geef de volle laag, of richt zelf een kanon.'], h5: ['Repair leaks and pump the hold. Then bring your finds home to Amsterdam.', 'Dicht lekken en pomp het ruim leeg. Breng daarna je vondsten naar Amsterdam.'],
  hStorm: ['Storm? Hold on tight: the waves get as high as a house. But your ship can take it, so just sail on. Privateers lose sight of you sooner.', 'Storm? Houd je vast: de golven worden zo hoog als een huis. Maar je schip kan ertegen, dus vaar gewoon door. Kapers raken je sneller kwijt.'],
  kMove: ['Walk / steer', 'Lopen / sturen'], kLook: ['Look around', 'Rondkijken'], kAct: ['Action (hold or press)', 'Actie (indrukken of vasthouden)'], kFire: ['Fire', 'Vuren'], kSail: ['More / less sail', 'Meer / minder zeil'], kMap: ['Sea chart', 'Zeekaart'], mouse: ['Mouse', 'Muis'], click: ['Click', 'Klik'],
  here: ['You', 'Jij'], ship: ['Your ship', 'Je schip'], mapNote: ['Real islands, squeezed distances. Red cross: dig here.', 'Echte eilanden, ingekorte afstanden. Rood kruis: hier graven.']
};

export const lang = () => save.lang;
export const t = (k, ...a) => {
  const e = T[k]; if (!e) return k;
  let s = e[save.lang === 'nl' ? 1 : 0];
  a.forEach((v, i) => { s = s.replace(`{${i}}`, v); });
  return s;
};
/** More texts, from the extra parts: { key: ['English', 'Nederlands'] }. {0}, {1} are filled in. */
export const addTexts = o => Object.assign(T, o);
export const L = o => o[save.lang] ?? o.en;
export const eur = n => new Intl.NumberFormat(save.lang === 'nl' ? 'nl-NL' : 'en-IE', { style: 'currency', currency: 'EUR' }).format(n);
export const sec = n => new Intl.NumberFormat(save.lang === 'nl' ? 'nl-NL' : 'en-GB', { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(n) + ' s';
export const num = n => new Intl.NumberFormat(save.lang === 'nl' ? 'nl-NL' : 'en-GB').format(Math.round(n));
