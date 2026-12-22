# Overgangen voor deze aflevering

Elke overgang heeft een plan (.json). Tekst, jaartal, beeld en tempo pas je daar aan. Het script maakt losse beelden; ffmpeg maakt er een film van.

    python .claude/skills/tda-studio/engine/waterverf.py 0-waterverf.json UITMAP
    ffmpeg -framerate 24 -i UITMAP/%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p uit.mp4

| Plan | Script | Wat je ziet |
|---|---|---|
| 0-waterverf | waterverf.py | Een nieuw jaar: beeld vloeit als waterverf uit over oud papier |
| 1-duik | duik.py | Duik in de oude kaart, die verandert in de 3D-kaart |
| 2-schip | zwenk.py | Het schip bij kaarslicht vaart de route op de 3D-kaart op |
| 3-kaars | kaarsfilm.py | Kaars gaat uit en brandt weer in een ander jaar |
| 4-schotel | waterverf.py | De schotel blijft staan, slot en opening vallen over elkaar |

Beelden:
- schotel.jpg: Rijksmuseum NG-NM-825, publiek domein.
- visscher-wereldkaart.jpg: Orbis terrarum nova et accuratissima tabula, Nicolaes Visscher, Rijksmuseum RP-P-OB-70.337, publiek domein. Datering museum: 1643-1709. Niet presenteren als kaart uit 1616.
- In de duik wordt de oude kust in de laatste seconden vervormd zodat hij op de moderne kust past. Dat is een beeldeffect.
- kaart.mp4, kaars-licht.png en kaars-donker.png: eigen Blender-beelden.

## Opening
opening.json is de montage van de eerste 53 seconden (waterverf.py). De tijden horen bij de tijdelijke stem van deel 1. Na de definitieve stem moeten van, tot, eind, fade en tijden opnieuw worden gelegd.
