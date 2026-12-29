# De wereld van de Indonesië-film
Eén doorlopende camerabeweging over de zeekaart van Blaeu (1635, Rijksmuseum). De archipel is opnieuw getekend in zijn echte vorm en heeft gemeten hoogtes.

- `film/kaarti.py` tekent de kaart: de eilanden in echte vorm, de kompaslijnen van de oude kaart doorgetrokken, namen in de spelling van de kaart.
- `film/wereld.js` is de 3D-wereld (tafel, kaart, reliëf, licht, camera, diepte en bewegingsonscherpte).
- `film/helden.js` bevat de nagebouwde voorwerpen: duizend pionnen die Java vullen, de hoed van 1641, de meetlat van 350 jaar, de naamkaartjes die omklappen en de schooldeur.
- `film/plan.js` is het draaiboek: waar alles ligt, wanneer het gebeurt en hoe de camera reist.
- `tafel/teksti.py` en `tafel/monti.py` leggen de woorden, bronregels, korrel en het vignet over het beeld.

De echte stukken (scans uit musea en bibliotheken), de voice-over en de gerekende beelden staan niet in deze openbare map. De lijst van stukken staat in `../beelden.csv`.

## Hele film (24 december 2026)

De hele film is één doorlopende camerareis van 790 seconden over dezelfde tafel. Wat erbij kwam na de tweede proef:

- Het Plakaatboek ligt als boek op tafel en klapt open bij de verordening van 1641; de regels over de hoed en over het Portugees lichten op.
- Honderd pionnen op de plattegrond van Batavia (1681) vallen uiteen in drie groepen.
- De deur gaat in 1864 op een kier; rond 1900 wachten er pionnen voor; in 1950 en 1957 gaat hij weer dicht.
- De volkstelling ligt als boek op tafel; drie staven laten het analfabetisme rond 1940 zien.
- In 1957 schuiven 46 pionnen naar het schip, en het schip vaart weg. In 1596 komen er vier schepen terug.
- Woordkaartjes met leenwoorden dwarrelen neer in de Javazee; vier voorwerpen krijgen een naamkaartje.
- De kaart van Suriname ligt aan de andere kant van de tafel, met een echte ansichtkaart uit Paramaribo.
- Korte latjes naast de lange meetlat laten zien hoe kort het bestuur in Atjeh, Zuid-Bali en Zuid-Celebes duurde.

Vellen met geschreven regels zijn nagemaakt en staan in beeld als "Illustrative sheet". Nederlandse citaten staan er letterlijk op, met de Engelse weergave eronder en "translation ours". Engelse regels zonder aanhalingstekens zijn onze eigen weergave.

Rekenen: `film_hd.sh` (Full HD, in stukken van 600 beelden, gaat na een herstart verder). Geluid: `tafel/mixfilm.py` met `tafel/geluidi.py`. Geen muziek: die kiest de maker zelf. De geluiden komen uit de bibliotheek van Epidemic Sound en staan niet in deze map.
