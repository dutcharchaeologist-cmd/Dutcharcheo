# De wereld (gekozen stijl)

Een doorlopende camera over een oude kaart, zonder cuts. three.js rendert in Chromium (render.js), mont3.py legt tekst, korrel en bijschriften erover.

- Plaatsen staan in pixels van de Visscher-kaart (6568 x 5406); V(x, y) zet ze om.
- C is de camerareis, D bevat de voorwerpen die neervallen, met hun landingstijd.
- hoogte.png: echte hoogtedata van Australie, gebogen naar de kustlijn van de oude kaart. Hoogte is overdreven.
- three (npm, 0.180) staat hier niet bij. Beelden komen uit ../museumbeelden en ../overgangen. Voice-over en geluidseffecten staan bewust niet in deze openbare map.

## Hele video
De map film bevat de volledige versie: plan.js (draaiboek met voorwerpen, lijnen en camera), wereld.js, mont4.py (tekst en bijschriften), mixvol.py (geluid) en film.sh (rendert in stukken van 1200 beelden).
