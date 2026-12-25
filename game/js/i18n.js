import { save } from './save.js';

const T = {
  tagline: ['An invented sea. Real finds.', 'Een verzonnen zee. Echte vondsten.'],
  play: ['Set sail', 'Uitvaren'], resume: ['Back to the ship', 'Terug naar het schip'],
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
  aAshore: ['Go ashore', 'Aan wal gaan'], aSwim: ['Swim ashore', 'Naar de wal zwemmen'], aBoard: ['Go aboard', 'Aan boord gaan'],
  aLocked: ['Open the treasure chest', 'Open de schatkist'], tLocked: ['Locked. Defeat everyone in the fort first', 'Op slot. Versla eerst iedereen in het fort'], tAlarm: ['Alarm! The guards have seen you', 'Alarm! De wacht heeft je gezien'], tFortWon: ['The fort is yours! Open the treasure chest', 'Het fort is van jou! Open de schatkist'], tFortFire: ['The fort opens fire! Sail close under the walls', 'Het fort schiet! Vaar tot vlak onder de muren'], tFortHint: ['Your men follow you. Go in through the gate', 'Je mannen volgen je. Ga door de poort naar binnen'], oFort: ['Defeat the garrison: {0} left', 'Versla de bezetting: nog {0}'],
  aClimb: ['Climb onto the quay', 'Klim op de kade'], aFlee: ['Hold to retreat to your ship', 'Houd vast: terugtrekken'], aBoardFoe: ['Throw the hooks and board', 'Gooi de haken en enter'], aLoot: ['Hold to open the chest', 'Houd vast: kist openen'], aBack: ['Back to your ship', 'Terug naar je schip'], tBoardHint: ['She is crippled. Come alongside to board her', 'Ze is lam geschoten. Kom langszij om te enteren'], tGrapple: ['Hooks away!', 'Haken uit!'], tFight: ['Draw your sword! Hold the right mouse button or F to parry', 'Trek je zwaard! Pareer met de rechtermuisknop of F'], tFightT: ['Draw your sword! Hold the shield to parry', 'Trek je zwaard! Houd het schild vast om te pareren'], tCaptain: ['Their captain joins the fight', 'Hun kapitein mengt zich in het gevecht'], tWon: ['The deck is yours! Open the chest', 'Het dek is van jou! Open de kist'], tPrize: ['Ship captured: +{0} guilders with ransom', 'Schip veroverd: +{0} gulden met losgeld'], tBeaten: ['Driven off! You wake up on your own deck', 'Teruggeslagen! Je komt bij op je eigen dek'], tFled: ['Lines cut. She gets away', 'Lijnen gekapt. Ze ontkomt'], tPrizeFriend: ['That ship is ours now', 'Dat schip is nu van ons'], oFight: ['Beat the crew: {0} to go', 'Versla de bemanning: nog {0}'], oLoot: ['Open the chest on deck', 'Open de kist op het dek'], oBack: ['Cross the plank to your ship', 'Ga over de plank naar je schip'], oThrow: ['Hold on, the ships are pulled together', 'Hou je vast, de schepen worden naar elkaar getrokken'], health: ['Health', 'Gezondheid'], kBlock: ['Parry', 'Pareren'], right: ['Right click', 'Rechts'],
  hBoard: ['Board a ship: shoot her crippled, sail alongside and press E. Watch their swords: when one goes up, parry. Right after a parry he is open. A captured ship pays more than a sunken one.', 'Enteren: schiet een schip lam, vaar langszij en druk op E. Let op hun zwaard: gaat het omhoog, pareer dan. Vlak daarna is hij open. Een veroverd schip levert meer op dan een gezonken schip.'],
  aSpade: ['Take your spade', 'Pak je schep'], sword: ['Sword', 'Zwaard'], spade: ['Spade', 'Schep'], windL: ['Wind', 'Wind'], tAutoOn: ['The crew handles the sails', 'De bemanning regelt de zeilen'], tAutoOff: ['You set the sails yourself', 'Je regelt zelf de zeilen'], tEasy: ['Easy, captain!', 'Rustig aan, schipper!'], kJump: ['Jump', 'Springen'], kItem: ['Sword / spade', 'Zwaard / schep'], kAuto: ['Crew handles the sails', 'Bemanning regelt de zeilen'], kHit: ['Fire / swing your sword', 'Vuren / uithalen met je zwaard'],
  aDig: ['Hold to dig', 'Houd vast: graven'], aTalkV: ['Ask for a voyage', 'Vraag om een reis'], aTalkS: ['Visit the shipyard', 'Bezoek de scheepswerf'],
  aTalkC: ['Hand in your finds', 'Lever je vondsten in'], aFire: ['Fire', 'Vuur'], aCab: ['Visit the cabinet', 'Bekijk het kabinet'],
  // toasts
  tAnchorFirst: ['Raise the anchor first', 'Licht eerst het anker'], tNeedAnchor: ['Drop the anchor before you leave the ship', 'Laat het anker vallen voordat je van boord gaat'],
  tAnchorUp: ['Anchor is up', 'Anker is op'], tAnchorDown: ['Anchor holds', 'Het anker houdt'], tHit: ['We are hit! Repair the leak', 'We zijn geraakt! Dicht het lek'],
  tGround: ['Aground! Steer clear of the shallows', 'Aan de grond! Blijf weg van het ondiepe water'], tGreet: ['{0} greets you', '{0} groet je'], tFriend: ['Hold your fire, that is a Dutch ship!', 'Niet schieten, dat is een Nederlands schip!'], tFixed: ['Leak repaired', 'Lek gedicht'], tSunkFoe: ['Privateer sunk! Pick up the cargo', 'Kaper gezonken! Pik de lading op'],
  tCargo: ['Cargo hauled in: +{0} guilders', 'Lading binnengehaald: +{0} gulden'], tSail: ['A sail! Dunkirk privateer', 'Zeil in zicht! Duinkerker kaper'],
  tCloser: ['Too far from shore', 'Te ver van de wal'], tNoShot: ['Out of shot. Restock in Amsterdam', 'Geen kogels meer. Vul aan in Amsterdam'], tDisturbed: ['The sand looks disturbed here', 'Het zand lijkt hier omgewoeld'],
  tStocked: ['Restocked: shot is full', 'Aangevuld: kogels zijn vol'], tRank: ['Promoted to {0}', 'Bevorderd tot {0}'], tEdge: ['Here the chart ends. Turn back', 'Hier houdt de kaart op. Keer om'],
  tVoyageDone: ['Voyage complete. Hand it in at Amsterdam', 'Reis voltooid. Lever hem in Amsterdam in'], tStowed: ['Find stowed aboard', 'Vondst aan boord gebracht'], tSwimBack: ['Swim back to your ship', 'Zwem terug naar je schip'],
  tMoor: ['Amsterdam: drop anchor to go ashore', 'Amsterdam: laat het anker vallen om aan wal te gaan'], tLandHere: ['{0}: drop anchor to go ashore', '{0}: laat het anker vallen om aan wal te gaan'], tNoMoney: ['Not enough guilders', 'Niet genoeg gulden'],
  tNewSet: ['{0} is yours', '{0} is van jou'], tStorm: ['Storm coming! Take in some sail', 'Storm op komst! Haal zeil weg'], tCalm: ['The storm is over', 'De storm is voorbij'], tReef: ['Too much sail! Water is coming in', 'Te veel zeil! Er slaat water naar binnen'],
  tBounty: ['Bounty earned: {0} guilders', 'Premie verdiend: {0} gulden'],
  // objectives
  oTalk: ['Walk down the jetty and ask for a voyage', 'Loop de steiger af en vraag om een reis'],
  oBoard: ['Go back aboard', 'Ga terug aan boord'], oAnchor: ['Raise the anchor at the capstan', 'Licht het anker bij de kaapstander'], oHelm: ['Take the helm at the stern', 'Neem het roer achterop'],
  oSailTo: ['Sail to {0}', 'Vaar naar {0}'], oLand: ['Anchor at {0} and go ashore', 'Ga bij {0} voor anker en aan wal'], oDig: ['Find the X on {0}', 'Zoek de X op {0}'],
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
  h1: ['Fetch a voyage in Amsterdam and go aboard.', 'Haal een reis in Amsterdam en ga aan boord.'], h2: ['Raise the anchor, take the helm and set the sails. With the wind behind you, you go fastest.', 'Licht het anker, neem het roer en hijs de zeilen. Met de wind mee ga je het snelst.'], h3: ['Anchor near the island, go ashore and dig at the X.', 'Ga bij het eiland voor anker, ga aan wal en graaf bij de X.'], h4: ['Under fire? Look to one side at the helm and fire a broadside, or aim a cannon yourself.', 'Onder vuur? Kijk aan het roer opzij en geef de volle laag, of richt zelf een kanon.'], h5: ['Repair leaks and pump the hold. Then bring your finds home to Amsterdam.', 'Dicht lekken en pomp het ruim leeg. Breng daarna je vondsten naar Amsterdam.'],
  hStorm: ['Storm coming? Take in half your sails, or the sea will wash into your hold. Privateers lose sight of you sooner.', 'Komt er storm? Haal de helft van je zeil weg, anders slaat het water je ruim in. Kapers raken je dan sneller kwijt.'],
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
export const L = o => o[save.lang] ?? o.en;
export const eur = n => new Intl.NumberFormat(save.lang === 'nl' ? 'nl-NL' : 'en-IE', { style: 'currency', currency: 'EUR' }).format(n);
export const sec = n => new Intl.NumberFormat(save.lang === 'nl' ? 'nl-NL' : 'en-GB', { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(n) + ' s';
export const num = n => new Intl.NumberFormat(save.lang === 'nl' ? 'nl-NL' : 'en-GB').format(Math.round(n));
