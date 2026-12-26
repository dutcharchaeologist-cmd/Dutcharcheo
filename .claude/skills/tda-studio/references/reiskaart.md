# Reiskaart • engine/reis.py
Bouwt uit één JSON-bestand een 3D-kaart met gemeten hoogtes, vaarlijnen, varende VOC-schepen en plaatsnamen.

    blender -b --factory-startup -P engine/reis.py -- /pad/kaart.json --out /pad/uitvoer --still 1.5 6.5 11.5
    blender -b --factory-startup -P engine/reis.py -- /pad/kaart.json --out /pad/uitvoer --video --quality hd

Getest met de Blender 5.3-module voor Python, niet met het losse programma Blender 4.3. Maak eerst stilstaande beelden (--still, in seconden) en bekijk ze. Uitvoer: Kaart.blend, kaart-info.json en stills of frames/. --step 2 rendert om het andere beeld voor een snelle proef. De eerste keer is internet nodig voor de hoogtetegels, daarna staan ze in ~/.cache/tda-hoogte.

## Instellingen
- bbox: west, zuid, oost, noord. Neem ruimte rond het onderwerp; de rand loopt weg in het tafelblad.
- highlight: landen die omhoogkomen en gloeien (naam uit country.py --list), eventueel met bbox voor één eiland. Dit zijn moderne staten. Licht voor een historische kaart alleen gebieden uit waarvan de rand een kust is, tenzij moderne grenzen bedoeld zijn.
- places: name, lon, lat, at (seconde), offset, align, size, angle, marker. Een naam op licht land wordt donker. Gebruik \n voor twee regels.
- routes: points als [lon, lat], start en end in seconden, stops met point (telt vanaf 0) en pause, ship, ship_size, status.
- camera: t, look [lon, lat], dist, tilt (graden vanaf loodrecht), turn. Zonder camera volgt een rustige standaardbeweging.
- relief_height en relief_min_range regelen de hoogte. Vlak land blijft standaard vlak.

## Feitelijke grenzen
- Hoogtes: Terrain Tiles (AWS Open Data). Controleer de verplichte bronvermelding voor publicatie. De hoogte is overdreven; de factor staat in kaart-info.json. Meld dat bij uitleg over terrein.
- De hoogtes en kusten zijn modern. Nederland toont dus polders en Flevoland, geen zeventiende-eeuws landschap. De kustdata sluit het IJsselmeer niet uit van het land. Gebruik deze kaart niet voor uitspraken over de Zuiderzee.
- De vaarlijn is een vloeiende lijn door de opgegeven punten, geen logboek. Zet “Approximate route” in beeld. routes_over_land in kaart-info.json waarschuwt als de lijn land raakt.
- Controleer spelling en jaartal van elke historische naam op een kaart of document uit die tijd. De namen in templates/reiskaart.json zijn voorstellen die nog gecontroleerd moeten worden.
- Het schip is een symbolisch model, geen replica. De schaal klopt niet. Zet “Illustrative model” in beeld.

## Het VOC-schip hergebruiken
templates/Schip.blend bevat VOC-schip en VOC-vlag (wappert vanzelf). Beide zijn in elke Blender-scène te laden via File > Append > Object. engine/reis.py doet dit automatisch. Boeg wijst naar +X, kiel op z = 0.

    blender -b --factory-startup -P engine/voc_schip.py -- NIEUW.blend --vlag prinsen --test MAP --shot achter

- --vlag prinsen geeft oranje-wit-blauw, passend bij het begin van de zeventiende eeuw. --vlag rwb geeft rood-wit-blauw voor latere verhalen. Controleer de vlag per periode.
- Houtsnijwerk, eikenhout en zeildoek in engine/schip-texturen zijn met AI gemaakt (Higgsfield). De versiering is bedacht en geen afbeelding van een bestaand schip.
- Het model past bij een groot retourschip uit het begin van de zeventiende eeuw. Gebruik het niet ongewijzigd voor een jacht of een achttiende-eeuws schip.

## Overgangen
engine/waterverf.py (waterverf op oud papier), engine/duik.py (oude kaart wordt 3D-kaart) engine/kaarsfilm.py (kaars uit, ander jaar) en engine/zwenk.py (zelfde schip loopt over in een andere film) lezen een JSON-plan. Kies per video hooguit drie of vier soorten en herhaal ze. Laat echte foto's onbewerkt en scherp. Voorbeelden staan in de aflevering why-australia-never-became-dutch, map overgangen.
