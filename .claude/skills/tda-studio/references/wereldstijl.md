# Wereldstijl: één doorlopende camera over een oude kaart

Gekozen en goedgekeurd door de maker bij "Why Australia Never Became Dutch" (december 2026). Dit is de standaardstijl voor nieuwe lange video's, tenzij de maker iets anders vraagt. Het uitgewerkte voorbeeld staat in `afleveringen/why-australia-never-became-dutch/`.

## De stijl in woorden van de maker
> The whole video is ONE continuous camera move over one big world: a map, a desk, a board, whatever fits the story. Nothing cuts and no slides change. The camera glides, pushes in on details, pulls back to travel, and dives in again. Motion must feel smooth and filmed. Every start and stop eases in and out. The camera never stops dead: during holds it keeps drifting slowly in the direction it's about to go. Add subtle handheld movement, motion blur on fast moves, film grain, a soft glow and a vignette. Real photos and documents drop onto the world as physical objects (prints, papers, clippings), placed where the story happens.

Schilderijen, prenten en foto's moeten eruit springen: ze komen omhoog van tafel, krijgen een eigen lamp en echte kleuren, de omgeving wordt donkerder. Lijsten zijn donker hout met een gouden rand.

## Vaste regie van de maker (24 december 2026, hoogste voorrang)
Eén doorlopende camera is het herkenningsteken van The Dutch Archaeologist. Dit geldt voor elke lange video en gaat voor op andere aanwijzingen.

- Geen knip, geen sprong, geen overvloeier, geen losse B-roll, geen diavoorstelling, geen losse beeldvullende plaatjes. Alles ligt in dezelfde wereld en de camera reist er echt naartoe.
- Afwisseling komt uit hoogte, kijkhoek, camerapad, licht, beweging in de wereld, voorgrond en achtergrond, en wisseling van schaal. Niet uit knippen.
- Overgangen binnen de wereld: een vlakke kaart rijst op tot landschap; een miniatuurschip wordt groot als de camera er laag langs vliegt; een schilderij wordt een plek waar de camera in gaat; de camera kan een miniatuurstad in en keert vanzelf terug naar de kaarttafel.
- Rustige camera: geen overdreven snelheid, niet steeds draaien. Bij belangrijke momenten mag de camera bijna stilstaan.
- Verre reizen: eerst omhoog, dan reizen, dan weer zakken. Meet het met `snelheid.mjs` (zie de Japan-aflevering): na de opening hooguit ongeveer 3 schermbreedtes per seconde, draaien hooguit ongeveer 15 graden per seconde.
- De opening, de vertelling, de timing en de opbouw van een goedgekeurde film blijven staan. Verbeter de wereld eromheen.
- Controleer vóór het rekenen dat de hele film één ononderbroken camerareis is (één camerapad, geen dubbele tijden), en na het rekenen dat er geen harde beeldsprongen in zitten.

## Volgorde, met de momenten waarop de maker kiest
1. Onderwerp, belofte en bronnen. Bronnentabel met rechten. **Maker keurt het idee goed.**
2. Script in het Engels volgens references/script.md. **Maker keurt het script goed.**
3. Voice-over met de eigen stem van de maker in Higgsfield ("Voice-over", ElevenLabs v4). Noem vooraf de kosten in credits en vraag toestemming. Laat lastige namen horen. **Maker keurt de stem goed.** Haal daarna de tijd per woord uit de opname (`voice/woorden.json`: [woord, begin, eind]).
4. Wereld kiezen: een echte oude kaart (of bureau, prikbord) die bij het verhaal past, uit een museum en vrij van rechten. Hoge resolutie, minstens 6000 pixels breed. Echte museumbeelden zoeken met engine/find_media.py; per beeld rechten en bron noteren.
5. Opening van ongeveer een minuut maken. **Eerst de opening laten zien, pas daarna de rest.**
6. Hele film als proefversie op 1280x720. Zelf nakijken en foutjes herstellen, dan sturen. **Maker keurt de film goed.**
7. Definitieve versie in Full HD, daarna zo nodig naar 4K.
8. Losse bestanden voor de muziek: film zonder muziek, losse stem, losse geluiden, lijst met sfeerwisselingen en stiltes. De maker kiest de muziek zelf. Maak geen muziek tenzij daarom gevraagd wordt.
9. Thumbnail met vidIQ-onderzoek, drie voorstellen. Niets op het kanaal zetten zonder uitdrukkelijke toestemming.

## Klaarzetten
`bash engine/wereld/start.sh /absoluut/pad/werkmap` maakt de werkmap. Daarna nog toevoegen:
- `wereld/film/node_modules/three` (three 0.180: `npm i three@0.180` in wereld/film)
- `wereld/film/tex/`: kaart.jpg, papier.png, hoogte.png, leeg0 t/m leeg2.jpg en de beelden uit plan.js
- `map3d/v/bin/python`: Python met numpy, scipy en pillow (of pas `P=` aan in film_hd.sh)
- `voice/` met de voice-over en `tafel/snd/` met de geluiden

Stem, geluidseffecten en stockbeelden horen nooit in de openbare repository.

De meegeleverde plan.js is de complete Australië-film als voorbeeld. **Hergebruik de techniek, niet de film.** Elke aflevering krijgt een eigen wereld, eigen voorwerpen en een eigen motief.

## Wat pas je aan per video
| Bestand | Wat |
|---|---|
| plan.js `TIJD` | lengte in seconden |
| plan.js `DR` | voorwerpen: `prent` (los vel), `doek` (schilderij met lijst), `blad` (papier waarop tekst wordt geschreven), `munt`, `film` (bewegend beeld), `naam` (plaatsnaam), met plek op de kaart en landingstijd |
| plan.js `LJ` | routes over de kaart |
| plan.js `CAM` | camerareis: tijd, plek, hoogte, afstand, draai, kanteling, rol |
| plan.js `FOC` | wanneer welk beeld naar voren komt en hoe sterk |
| mont4.py en mont_hd.py | grote woorden en bronregels onderin |
| wereld.js | eerste minuut (`C`, `val(...)`), licht per scène (`licht`), scheepsroutes (`SP`), kaartmaat, reliëfgebied (`RG`). Dit deel is voor Australië geschreven en moet per video opnieuw |
| mixvol.py | geluiden op tijd (mixlos.py maakt stem en geluiden apart) |

## Geleerde lessen
- Papier dat van hoog valt kan voor de camera langs gaan en het beeld zwart maken. Is de camera dichtbij, gebruik dan `zij:1`: het schuift van opzij in beeld.
- Een vel papier mag niet lang leeg blijven terwijl de stem praat. Laat om de paar seconden iets verschijnen.
- Munten of voorwerpen onder een nieuw vel: geef ze `weg:` met de tijd waarop ze bedekt zijn, anders steken ze erdoor.
- Komt een beeld omhoog, dan moet de camera meebewegen, anders valt de bovenkant buiten beeld.
- Zet "Illustrative document/model" bij alles wat geen echt stuk is. Noem een vertaler alleen bij echte citaten.
- Controleer altijd: overzichtsplaat van de hele film, zwarte beelden (blackdetect), sprongen tussen beelden, tekst over tekst, geluid.
- Alleen de geraakte beelden opnieuw maken scheelt uren.
- De machine kan herstarten. `bash wereld/film/hervat_hd.sh` gaat verder waar het bleef. Plan zelf een controle in.
- Schilderijen laten leven doe je zelf met `engine/wereld/leef.py` (water golft, schepen drijven, wolkenschaduw, langzame camera). Een AI-clip met het schilderij als beginbeeld bewoog bij de proef bijna niet en veranderde details (grotere vlaggen, vagere huisjes, een extra wolk). Kun je een clip zelf niet zien bewegen, meet dan het verschil tussen beelden voordat je hem opstuurt.
- De kaart moet kloppen. Bij de Japan-film keurde de maker een bonte oude kaart af waarop het land niet te herkennen was. Neem een rustige zeekaart, zet hem om naar bruin en teken het land er in zijn echte vorm op, met gemeten hoogtes die omhoogkomen zoals Australië. Trek de kompaslijnen door het nieuwe vlak heen. Voorbeeld: `afleveringen/japan-banned-every-european/wereld/film/kaartj.py`. Zet in beeld dat het land opnieuw getekend is.
- Een bestand groter dan 500 MB kan niet naar de maker gestuurd worden. Maak voor het opsturen een versie van ongeveer 6 Mbit per seconde en zeg dat erbij.
- Rekentijd in Full HD: zet lampen en kaarsen die ver buiten beeld staan uit (`visible=false`), en gebruik bij snelle bewegingen minder monsters voor de onscherpte per deelopname. Bij de Japan-film scheelde dat ruim een derde, zonder zichtbaar verschil. Meet eerst drie beelden voordat je een nacht laat rekenen.
- Zware rekenklussen naast een lopende render gaan traag. Reken met vier keer zo lang.
- Tijdsduur bij tien minuten film: proefversie ongeveer 3 uur, Full HD ongeveer 6 tot 9 uur.

## Zo praat je met de maker
Eenvoudig Nederlands, geen vaktaal. Laat snel iets zien, eerst een klein stukje. Betaalde stappen altijd eerst vragen, met het aantal credits.
