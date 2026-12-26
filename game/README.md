# Kaper

Een 3D-zeegame in de browser: kies een statenjacht, snauw of spiegelschip, vaar op de wind, vecht tegen kapers en graaf echte historische vondsten op. Engels en Nederlands, voor computer en telefoon.

## Spelen

```sh
cd game
npm start        # of: python3 -m http.server
```

Open daarna het adres dat verschijnt. Dubbelklikken op `index.html` werkt niet, omdat browsers losse modules dan blokkeren. De map kan zonder bouwstap op elke gewone webhosting.

## Wat staat waar

| Bestand | Inhoud |
| --- | --- |
| `js/data.js` | Schepen, eilanden, **vondsten met hun feiten**, rangen, prijzen en sets. Hier pas je de inhoud aan. |
| `js/i18n.js` | Alle teksten in het Engels en Nederlands |
| `js/pay.js` | De enige plek die over betalingen gaat. Staat in **testmodus** |
| `js/main.js` | Spelverloop, besturing en camera |
| `js/vessel.js` | Varen, lekken, zinken en de kapers |
| `js/sea.js`, `js/world.js`, `js/ships.js` | Zee en lucht, eilanden, schepen |
| `js/gfx.js`, `js/clouds.js`, `js/grass.js` | Belichting en nabewerking, wolken met volume, gras |
| `js/terrain.js`, `js/clipmap.js`, `js/ground.js` | Vorm van het land, het raster eronder en de grondsoorten erop |
| `js/city.js`, `js/wfc.js` | Amsterdam en de dorpen: wat waar staat |
| `js/interior.js` | Kamers achter de ramen |
| `js/atmosphere.js` | Kleur van lucht en zonlicht |
| `js/storm.js` | Onweer |
| `js/people.js` | Mensen: skelet, houdingen, bemanning, haven en je eigen lijf |
| `js/boarding.js` | Enteren: haken, plank, zwaardvechten, buit |
| `js/story.js` | Het verhaal met tien hoofdstukken en de vier zeegebieden |
| `js/fort.js` | Forten: bezetting, geschut op de hoeken, de bestorming en de schatkist |
| `js/cloth.js` | Zeilen en vlaggen als doek dat door de wind beweegt |
| `js/voronoi.js`, `js/fracture.js` | Hout dat breekt: gaten in de romp en splinters |
| `js/life.js` | Zeehonden, bruinvissen, koopvaarder, brand op verslagen schepen |
| `js/art.js` | Getekende zeilen, vlaggen, spiegels en vondsten |
| `js/audio.js` | Geluid, muziek en stemmen |
| `js/mods.js`, `js/mods/` | **Losse onderdelen** van het spel, elk in een eigen bestand. Gaat er een stuk, dan draait de rest door. Uitleg voor bouwers: `js/mods/README.md` |
| `js/room.js` | Kamers waar je in kunt lopen |
| `assets/` | Modellen en materialen uit Blender |
| `blender/` | De bron daarvan. `./build.sh` maakt alles opnieuw |

De rompvorm staat op twee plekken: `hullOf` in `js/ships.js` en `Hull` in `blender/ship_models.py`. Verander je de ene, verander dan ook de andere en werk `blender/ships.json` bij.

Deel je de game via een host die `.glb` niet aan iedereen geeft, zoals een openbare Claude-link? Draai dan `node blender/to_json.mjs <map>` en zet die `.json`-bestanden in `assets/` in plaats van de `.glb`-bestanden. Zet in `index.html` dan ook `<html lang="en" data-models="json">`, dan vraagt het spel niet eerst naar `.glb`.

## Ruwere of rustigere zee

Bovenaan `js/sea.js` staan de getallen:

- `SWELL`: de lange, hoge deining op open zee, in meters. Nu `2.1`; dat geeft golven tot zo'n 8 meter van dal tot top. `OPEN` zegt hoe ver uit de kust die begint.
- `ROUGH`: golfhoogte bij gewoon weer. Nu `.8`. Bijna vlak is `.5`, een stevige Noordzeewind is `1.75`.
- `LEE`: het beschutte water voor Amsterdam. Tot 60 meter van de steiger is het rustig, vanaf 330 meter is het open zee.

Schepen, schuim en geluid bewegen vanzelf mee. Kom je bij gewoon weer boven `1.75`, kijk dan of het dek van het statenjacht droog blijft. `ripple` in `env` regelt de kleine rimpels.

## Water, wind en breuk

- **Golven** (`js/sea.js`): Gerstner-golven, zeven bij elkaar. `seaHeight()` rekent precies hetzelfde uit als de videokaart, dus schepen drijven op wat je ziet. `ROUGH` is de ruwheid, `STEEP` hoe scherp de toppen zijn.
- **Schuim**: waar de Jacobiaan laat zien dat het water over zichzelf vouwt. Het blijft even staan.
- **Diepte**: licht dooft uit volgens de wet van Beer-Lambert, rood het eerst. In de mooie stand kijk je door het water naar de bodem (laag 2 in `js/gfx.js`).
- **Drijven** (`float()` in `js/vessel.js`): de romp is verdeeld in 15 kolommen die elk omhoog worden gedrukt.
- **Doek** (`js/cloth.js`): alleen in de mooie stand. Telefoons krijgen de eenvoudige zeilen.
- **Breuk**: `breach()` maakt een gat in de romp, `Debris.burst()` laat splinters vliegen.
- **Deeltjes** (`js/fx.js`): rook, spat en vuur worden op de videokaart berekend.
- **Bliksem** (`js/storm.js`): een lijn die zichzelf steeds opnieuw breekt en vertakt.
- **Volgcamera**: `chaseCam()` in `js/main.js`.

## Amsterdam en het land

De thuishaven is Amsterdam, op het vasteland, rond 1650. Grachten, kades en bruggen staan als maten in `CITY` en `BRIDGES` in `js/terrain.js`. Welke huizen, torens en kramen er staan, regelt `js/city.js`; de modellen komen uit `blender/amsterdam.py`. De plattegrond is vrij: de Montelbaanstoren en de Westertoren stonden in het echt niet zo dicht bij elkaar.

- **Erosie** (`blender/erosion.mjs`): regendruppels slijten vooraf geulen in de duinen. Draai het script opnieuw als je een eiland verplaatst of van vorm verandert.
- **Clipmap** (`js/clipmap.js`): fijne grond bij je voeten, steeds grover naar de horizon.
- **Grondsoorten** (`js/ground.js`): zand, gras, keien, aarde, mos en schelpen lopen in elkaar over.
- **Dorpen** (`js/wfc.js`): Wave Function Collapse legt paden, huizen, tuinen en hooibergen zo neer dat elke deur op een pad uitkomt. Een ander getal in `HAMLETS` geeft een ander dorp.
- **Ramen** (`js/interior.js`): de kamer erachter is geen model maar een berekening per beeldpunt.
- **Lucht** (`js/atmosphere.js`): blauw en avondrood volgen uit hoe lucht zonlicht verstrooit (Rayleigh en Mie).
- **Omgevingslicht**: zacht licht komt uit een beeld van lucht, zee en land rondom (`reflect()` in `js/sea.js`). Sterkte: `env.soft`.
- **Stralen door de wolken**: `volM` in `js/gfx.js`, alleen in de mooie stand.

## Enteren

Een schip met 70% of minder over kun je enteren als je er langszij ligt (`boardable()` in `js/main.js`). Bovenaan `js/boarding.js` staan drie regels met cijfers voor matrozen, kapitein en je eigen mannen: hoeveel ze kunnen hebben, hoe hard ze raken en hoe lang hun waarschuwing duurt. Wie verliest valt en blijft liggen (`die()` in `js/boarding.js`); er is geen bloed. De beloning staat in `loot()`.

## Het verhaal en de zee bevrijden

`js/story.js` bevat het verhaal *De Gouden Reiger*. Elk hoofdstuk is één blok in de lijst `CH`, met een tekst vooraf (`p`), een tekst na afloop (`d`) en een echt feit (`fact`). Het soort hoofdstuk staat bij `type`: `dig` (graven), `foe` (zeeslag), `talk` (praten), `fort` (fort innemen), `search` (wrak zoeken met de duikklok) of `home`. Het schip, de forten en Zwarte Geert zijn verzonnen; de feiten zijn echt.

De vier zeegebieden staan bij `ZONES` in `js/data.js`: hoeveel kapers je er moet verslaan en welke forten erbij horen. In een vrij gebied komen vier van de vijf kapers niet meer terug. Het logboek open je met L of met het boekje rechtsboven.

## Aan wal en terug

Binnen 115 meter van een eiland (`NEAR` in `js/main.js`) verschijnt de knop *Aan wal op …*, ook aan het roer. Het anker gaat dan vanzelf uit en de sloep brengt je naar het strand (`goAshore()` en `beach()`). Vanaf het strand roei je met één knop terug en sta je weer aan het roer (`rowBack()`). Bij Amsterdam leg je op dezelfde manier aan. Wie zeil zet, laat de bemanning vanzelf het anker lichten. Is er een tweede keuze, zoals het roer loslaten, dan staat die erboven, onder de toets R.

## Forten

Op Engelsmanplaat, Breezand en Rottumeroog staat een fort. De eilanden bestaan, de forten zijn verzonnen. Het geschut op de hoeken schiet op je schip tussen 62 en 215 meter. Pas als de hele bezetting verslagen is gaat de schatkist open. Aantal soldaten, moeilijkheid en buit staan in `LEVEL` in `js/fort.js`; na 25 minuten staat er een nieuwe bezetting. Een extra fort is één regel met `fort: 1`, `2` of `3` bij de eilanden in `js/data.js`.

## Het grote schip

Het grote schip is gebouwd naar *De Zeven Provinciën* (1665): leeuwen met het wapen van de Republiek, de wapens van de zeven provincies, vijf lantaarns, zeven ramen en twee rijen geschut met rode luiken. Romplengte en aantal kanonnen zijn verkleind om het speelbaar te houden, dus het is geen exacte replica. Het snijwerk is een plaat met hoogtekaart (`blender/photo/zp_*.webp`) die in `ship_models.py` echt reliëf wordt. Bij een andere spiegel uit de winkel verdwijnt het snijwerk en komt de geschilderde spiegel tevoorschijn.

## Materialen

Steen, hout, dakpannen, keien, riet, gras, zand, aarde, pleister en zeildoek komen van platen die met AI (Higgsfield) zijn gemaakt en in `blender/photo/` staan. `blender/photo.py` maakt ze naadloos, haalt het licht eruit en rekent reliëf en glans uit.

## Mensen

`blender/people.py` maakt acht personages. De lichamen komen uit het vrije basismodel van MakeHuman (CC0, dus vrij te gebruiken, ook commercieel). De kleding valt met een stofsimulatie en wordt samen met de plooien in één afbeelding per persoon gebakken. Beweging is niet opgenomen: `js/people.js` buigt de gewrichten en stuurt de handen naar het wiel, de pomp of het gereedschap. Een personage toevoegen doe je onderaan in `who()`.

Gezichten en kleding komen van platen die met AI (Higgsfield) zijn gemaakt en in `blender/photo/folk/` staan. Het zijn verzonnen mensen. `folk_views.py` legt elk figuur van alle kanten vast, `folk_photo.py` zet de plaat terug op het model en vult plekken in die geen camera zag. Jassen van matrozen blijven kleurloos, want het spel verft ze zelf.

Elk figuur heeft een of twee andere gezichten, samen twintig verschillende mensen. `folk_faces.py` maakt daar een doorzichtig plakvel van (`assets/tex/folk/<naam>-b.webp`), met meteen andere kleuren voor muts, rok of jas. Welk gezicht iemand krijgt, staat in `LOOKS` in `js/models.js`.

`folk_mend.py` herstelt daarna wat fout ging, rechtstreeks in de bestanden van de game. Op de platen hangen de armen omlaag, dus handen en mouwen stonden ook op de kleren erachter geschilderd. Daar komt stof van vlak ernaast voor in de plaats, in elke kleur kleding. Handpalmen, vingertoppen en de binnenkant van mouwen, die geen camera zag, krijgen huid en stof van de delen die wel te zien waren. Riemen, schorten en jaspanden zitten niet meer aan de armen vast, en de armen van de vrouwen hangen iets wijder, zodat hun handen op de rok liggen en niet erin. Jaspanden en het schort van de timmerman lopen mee met de benen. De kleurvarianten worden per kledingstuk geverfd: het hele jak één kleur, de hele rok een andere. Een model wordt één keer hersteld. Maak je later nieuwe platen, draai dan na `folk_photo.py` en `folk_faces.py` `python folk_mend.py <naam> ../assets again`.

## Beeldkwaliteit

In het menu kies je Automatisch, Snel of Mooi. Automatisch is Mooi op een computer en Snel op een telefoon. Haalt een computer het niet, dan zet de game stap voor stap zware onderdelen uit (`ease` in `js/main.js`).

## Filmbeeld

Alle stappen na het 3D-beeld staan in `js/gfx.js`: gloed (`uBloom`), contrast (de S-curve bij `// contrast`), filmkorrel (`// film grain`), schaduw onder kleine dingen en het oog dat aan licht en donker went. Slijtage op muren en hout staat in `WEAR` in `js/models.js`. Telefoons slaan die stappen over en krijgen contrast, korrel en donkere hoeken via `phoneLook()` in `js/main.js`; gloed zit daar niet bij.

## Geluid

Bijna alle opnames in `assets/snd/` zijn in december 2026 nieuw gemaakt met AI, via het Higgsfield-account van The Dutch Archaeologist. Er zit geen geluid meer in van Myinstants of van onbekende makers. `js/audio.js` speelt ze af en maakt kleine geluidjes zelf. Een schot klinkt verder weg zachter, doffer en later.

| Bestand | Inhoud | Gemaakt met |
| --- | --- | --- |
| `cannon1` t/m `3` | Kanonschoten | [SoundBible 909](https://soundbible.com/909-Cannon.html) van de Amerikaanse National Park Service (publiek domein), met daaronder een diepe dreun uit Mirelo SFX 2.0 |
| `sword-*`, `gull1`, `gull2`, `thunder`, `bell`, `cheer`, `pistol`, `step-stone*` | Losse geluiden | Mirelo SFX 2.0 |
| `gulls`, `waves`, `storm`, `rain`, `creak`, `tavern`, `fire`, `under` | Geluiden die doorlopen | Mirelo SFX 2.0 |
| `music-harbour`, `music-sea`, `music-battle`, `music-tavern-dance` | Muziek | ElevenLabs Music 2.5 |
| `say/nl-*`, `say/en-*` | Gesproken zinnen | Eleven v4, kant-en-klare stemmen |

`tools/sounds.py` knipt en mengt de ruwe opnames, zodat een geluid zonder hoorbare naad doorloopt. Wie wanneer iets zegt en welke muziek erbij hoort, staat in `js/mods/voices.js`. In het menu kun je muziek en stemmen los uitzetten.

Mag je hiermee geld verdienen? Volgens de voorwaarden van [Higgsfield](https://higgsfield.ai/terms-of-use-agreement) mag je alles wat je daar maakt commercieel gebruiken, zolang je ook de regels van de maker van het model volgt. Voor muziek zegt [ElevenLabs](https://elevenlabs.io/music-terms): in een gratis spel mag het, en in een spel waarin je iets verkoopt ook, zolang dat spel minder dan 500.000 dollar heeft opgeleverd en al je spellen samen minder dan 1 miljoen per jaar. Nagekeken op 26 december 2026; kijk het opnieuw na voordat je gaat verkopen.

Let bij een nieuw geluid op kleine luidsprekers: een telefoon laat onder de 300 Hz bijna niets horen. Een kanonschot heeft dus ook een harde knal nodig, niet alleen een diepe dreun.

Wil je een ander geluid, vervang dan het bestand en houd de naam gelijk. Bij een geluid dat doorloopt hoort ook de lengte in `LOOPS` in `js/audio.js`.

## Storm

In `js/storm.js` staat hoe vaak en hoe lang het stormt (`FIRST`, `CALM` en `LAST`, in seconden speeltijd). In een storm worden de golven huizenhoog en slingert het schip hard, maar een storm kost je niets: geen water in het ruim, geen schade en geen vaartverlies. De open zee is 30 meter diep (`DEEP` in `js/terrain.js`), dieper dan het diepste golfdal; anders zie je de bodem. De golfhoogte regel je in `js/sea.js` met `STORMY` (korte golven) en `STORM_SWELL` (hoeveel keer zo hoog de deining wordt).

## Een vondst toevoegen

Voeg in `js/data.js` een regel toe aan `FINDS` en in `js/art.js` een tekening aan `ICON` met dezelfde `id`. De rest gaat vanzelf.

## Museum en opgraven

`js/mods/museum.js` is de rariteitenkamer op de kade: elke vondst krijgt een eigen vitrine, en bezoekers betalen entree. `js/mods/dig.js` maakt van graven echt werk: grond weghalen, de vondst schoonmaken zonder hem te beschadigen, en raden hoe oud hij is. De 3D-vondsten worden geladen in `js/mods/finds.js`.

## De stad

- `js/mods/inn.js`: de herberg, met soep, geruchten en sjoelen (`js/mods/shuffle.js`, alleen om de eer).
- `js/mods/house.js`: het grachtenhuis van Cornelia. Zij geeft je brieven mee voor de eilanden.
- `js/mods/street.js`: paard en slee, hond, duiven, een schuit, de nachtwacht en de torenklok.

## De Vliegende Hollander

`js/mods/dutchman.js` (verhaal) en `dutchman-ship.js` (schip en mist). Hij verschijnt af en toe bij storm of nacht op open zee en kan je niets doen. Er zijn drie ontmoetingen.

## Duiken naar wrakken

`js/mods/dive.js` en `dive-site.js`. Bij een ton met een rode vlag kun je duiken. Je neemt niets mee: je tekent wat er ligt, en de tekening wordt uit de 3D-modellen zelf gemaakt. Wat er ligt, wat erbij verteld wordt en de vraag aan het eind staan in `SITES`. Drie wrakken: het palmhoutwrak bij Texel (naar een echt wrak, Burgzand Noord 17), een beurtschip bij Urk (een voorbeeld van wat er in de Zuiderzee veel is gevonden) en De Gouden Reiger (verzonnen, pas na het verhaal).

## Nova Zembla

`js/mods/nova.js` (de zeven hoofdstukken), `nova-world.js` (de wereld) en `nova-place.js` (het land). De kaartenmaker op de kade vertelt het verhaal en je speelt het zelf. Wat onder "Echt gebeurd" staat, komt uit het dagboek van Gerrit de Veer (1598); alleen de kaartenmaker is verzonnen. De tijd van je eigen reis staat stil zolang je in het verhaal bent.

## Samen varen

`js/mods/crew.js` (het spel) en `crew-net.js` (de verbinding). Tot vier spelers op één schip. De kapitein maakt een code van vier letters, de anderen typen die in. Het spel van de kapitein beslist over schip, zee, vijanden en geld. De anderen zien zijn wereld en sturen door wat zij doen: sturen, schieten, lekken dichten, pompen, ankeren, graven en meevechten. Hun eigen schip en voortgang blijven zolang apart staan.

De verbinding loopt via claude.ai en werkt alleen voor mensen die zijn ingelogd en persoonlijk zijn uitgenodigd via Delen. Zet je het spel op een eigen website, dan is daar iets anders voor nodig: alleen `crew-net.js` hoeft dan te veranderen. Alles wat van een ander binnenkomt wordt gecontroleerd (`num`, `int`, `arr`, `word`) en komt nooit als HTML op de bladzijde.

Wat de pagina op claude.ai mag, staat bij het spel zelf ingesteld: `room` (samen varen), `downloads` (een foto bewaren) en `ui` (de knoppen Delen en Reactie staan in het spel in plaats van in een balk erboven). In de code regelt `js/host.js` dat. Kan iets ergens niet, dan is de knop er ook niet.

## Foto maken

`js/mods/photo.js`, in het menu. Het spel staat stil en je draait met de camera om je schip of om jezelf heen. Je kiest het licht en de vorm: staand (1080 x 1920, voor Reels en TikTok), vierkant of liggend. De foto is een JPEG die je kunt bewaren of delen.

## De stadsgids

`js/mods/guide.js`: het lijstje "Wat is er te doen?" met een pijl naar elke deur. Komt er iets nieuws bij, zet het dan in `TOWN` en verhoog `EDITION`; wie al eerder speelde, krijgt de gids dan één keer vanzelf te zien.

## Handel en een sterker schip

`js/mods/trade.js`. Elke plaats maakt iets goedkoop en vraagt om iets anders (`PLACES`). Prijzen schommelen langzaam en bewegen mee als je veel koopt of verkoopt. Prijzen, goederen en feiten staan in `GOODS`, de verbeteringen aan het schip in `UPS`. Alles gaat met verdiende guldens. Zinkt je schip, dan ben je de lading kwijt.

De feiten zijn nagezocht: haring als goudmijn (1624, [R. Unger](https://en.wikipedia.org/wiki/Herring_buss)), kaas van Texel (Guicciardini, 1567, [Slow Food](https://www.fondazioneslowfood.com/en/slow-food-presidia/texel-sheep-cheese/)), 13.659 palen ([Paleis op de Dam](https://paleisamsterdam.nl/ontdek/een-nieuw-stadhuis-voor-amsterdam)), Leids laken ([Museum De Lakenhal](https://lakenhal.nl/en/story/leiden-cloth)) en de verovering van de Banda-eilanden in 1621 ([Wikipedia](https://en.wikipedia.org/wiki/Governorate_of_the_Banda_Islands)). Waar de koopman om vraagt is door ons bedacht, maar past bij de plaats: Urk leefde van de visserij en Schokland had hout nodig voor de zeewering.

## Testverslag en voortgang meenemen

`js/mods/service.js`. In het menu meet **Testverslag** twaalf seconden hoe soepel het spel loopt en zet dat met het apparaat en eventuele fouten in een tekst die je kunt kopiëren. Er wordt niets vanzelf verstuurd. **Voortgang meenemen** maakt een code waarmee je op een ander apparaat verder speelt.

## Echte betalingen

Nu ontgrendelt "Koop" een set gratis, met een melding dat het een test is. Alles in de winkel is alleen uiterlijk: geen lootboxen en geen voordeel in gevechten.

Verkopen kan zonder eigen server, met aankoopcodes die alleen jij kunt maken:

1. `node tools/codes.mjs key` maakt één keer een sleutelpaar. Zet de openbare sleutel in `PUBLIC_KEY` in `js/pay.js`. De geheime sleutel blijft op je computer: maak een reservekopie en deel hem nooit.
2. `node tools/codes.mjs make delft 500 > delft.txt` maakt 500 codes voor een set. Je webwinkel stuurt elke koper er één, bijvoorbeeld met een app voor digitale producten.
3. Zet het adres van elk product in `CHECKOUT` en zet `TEST_MODE` op `false`.

Het spel controleert of een code echt van jou komt. Het ziet niet of iemand zijn code aan een vriend geeft; daarvoor zijn accounts en een server nodig. Regel ook voorwaarden, btw en de regels voor verkoop aan minderjarigen.

## Bronnen en licentie

In het spel staat dit onder Menu, Bronnen (`js/mods/credits.js`).

| Wat | Voorbeeld | Licentie |
| --- | --- | --- |
| Tegel | [Rijksmuseum BK-NM-11954](https://data.rijksmuseum.nl/200141217), 1664 | Foto gebruikt, CC0 |
| Leeuwendaalder | [Rijksmuseum KOG-MP-1-1558A](https://data.rijksmuseum.nl/20094627), 1663. Jaartal veranderd in 1641 | Foto gebruikt, CC0 |
| Spaanse mat | [Rijksmuseum NG-1986-1-15](https://data.rijksmuseum.nl/20047846), uit 't Vliegend Hert. Jaartal veranderd in 1628 | Foto gebruikt, CC0 |
| Baardmankruik | [Rijksmuseum BK-NM-10069](https://data.rijksmuseum.nl/200107305) | Foto gebruikt, CC0 |
| Prenten van Nova Zembla | [Rijksmuseum NG-2011-42-2](https://data.rijksmuseum.nl/200651150) | Foto gebruikt, CC0 |
| Pelgrimsinsigne | [The Met 466291](https://www.metmuseum.org/art/collection/search/466291) | Foto gebruikt, publiek domein |
| Kam | [The Met 465459](https://www.metmuseum.org/art/collection/search/465459) | Foto gebruikt, publiek domein |
| Schildering in het virginaal | [The Met 437586](https://www.metmuseum.org/art/collection/search/437586), Salomon van Ruysdael, 1648 | Foto gebruikt, publiek domein |
| Pijp, pistool | Rijksmuseum BK-NM-318 en 319, [NG-2002-23-191-A](https://www.rijksmuseum.nl/en/collection/NG-2002-23-191-A) | Alleen vorm en maten |
| Jurk, klompje | Museum Kaap Skil (palmhoutwrak), Alkmaar (Waagplein) | Alleen beschrijvingen |
| Nova Zembla | Gerrit de Veer, 1598, in de uitgave van de Hakluyt Society (1876), [Project Gutenberg 64257](https://www.gutenberg.org/ebooks/64257) | Publiek domein |
| Palmhoutwrak | [BZN 17, Rijksdienst voor het Cultureel Erfgoed](https://mass.cultureelerfgoed.nl/burgzand-noord-17-bzn-17) | Alleen feiten |
| Duikklok | [Vasamuseet](https://www.vasamuseet.se/) | Alleen feiten |
| Lichamen van de mensen | MakeHuman | CC0 |

De wrakken, het huis op Nova Zembla en de spullen daarin zijn gemaakt naar beschrijvingen, niet nagetekend van foto's of opgravingstekeningen. Laat een vakgenoot er eens naar kijken voordat je ze precies noemt.

three.js staat in `vendor/` (MIT, zie `vendor/THREE-LICENSE.txt`).
