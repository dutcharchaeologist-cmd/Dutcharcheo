# Atlas • Blender 4.3
Open templates/Atlas.blend en kies cameraweergave. Speel frames 1–288 af bij 24 fps. Het bestand bevat een volledig bewerkbare 3D-opstelling met tegenlicht, een papieren kaart, verhoogd Australië, een windroos en een gestileerde driemaster. De bestanden 1.png, 144.png en 288.png in de voorbeeldmap zijn losse rendercontroles.

| Frame | Regie |
|---|---|
| 1 | Laag schuin zicht op het schip. De masten zijn het focuspunt. |
| 144 | Het kader wordt ruimer. De kust verschijnt rechts en het schip blijft links. |
| 288 | Een overzicht van een deel van de westkust. Snij hier door naar de kaart van Java en Australië. |

Selecteer Miniature om het hele schip te verplaatsen. De camera heeft eigen keyframes voor de scherpstelafstand. Werk die na een koerswijziging ook bij. De belichting blijft staan. De kaart bevat decoratieve tekst en Shark Bay als oriëntatiepunt. Plaats definitieve labels in montage. Voor een bredere historische scène zijn een geverifieerd scheepsmodel, een onderbouwde route en historische plaatsnamen nodig. De ondergrond gebruikt de moderne contour uit world-atlas countries-50m. De rand is verhoogd met een messing tussenlaag. Geen hoogtemodel, historische bronkaart of exacte replica van de Eendracht.

Opnieuw bouwen vanuit de skillmap in een nieuwe uitvoermap
    blender -b -P engine/atlas.py -- NIEUWE_MAP
Deze opdracht maakt de scène opnieuw en rendert drie testbeelden. Werk in een andere map om eigen aanpassingen te behouden. Volledige beeldreeks renderen met Blender en omzetten met FFmpeg vanuit de skillmap
    blender -b templates/Atlas.blend -o //frames/atlas_#### -F PNG -a
    ffmpeg -framerate 24 -start_number 1 -i templates/frames/atlas_%04d.png -c:v libx264 -pix_fmt yuv420p -movflags +faststart atlas.mp4
De proef staat op 1600 × 900 en 48 samples. Kies voor een eindrender 1920 × 1080 of hoger en verhoog de samples. Gebruik ruisonderdrukking als de lokale Blender-versie die ondersteunt. Het resultaat is zonder geluid. Controleer de schaal vóór het invoegen in de basisfilm.

## Regie voor versie 1.2
Maak de overstap van de fysieke schotel naar het silhouet van het schip. Volg het schip even op masthoogte. De camera trekt terug zodat het land zichtbaar wordt. Houd de lichtbron rechtsachter. Geef pas op de volgende overzichtskaart de volledige route aan. Vermijd in de maquette pins, neon en flitsen.

Het object Sculpted relief gebruikt procedurele ruis en verhoogde stroken. Die vorm is artistiek, zonder meetwaarden. Gebruik de scène met het onderschrift “Illustrative model” en vermijd uitspraken over terrein op basis van deze beelden. De Latijnse tekst is decoratief. De windroos geeft de kijkrichting op de kaart aan. De opgegeven schaal van het schip is symbolisch.

De meegeleverde scène bevat het ingepakte lettertype Liberation Serif Italic. Het bouwscript kiest bij ontbrekende lokale lettertypen het standaardlettertype van Blender. De eerder opgeslagen scène blijft dan ongewijzigd zolang je naar een andere map exporteert.
