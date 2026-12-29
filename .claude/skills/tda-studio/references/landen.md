# Landen op naam
Voor een landkaart is de naam voldoende. Roep vanuit het project bijvoorbeeld aan

    /tda-studio Australië
    /tda-studio Maak een overzicht van Italië met uitgesproken reliëf.
    /tda-studio Maak een MP4 van 6 seconden van Nederland met laag reliëf.

Voer in de skillmap met Python 3.9 of nieuwer uit. Geef voor --out een absoluut pad naar een nieuwe werkmap in het videoproject. Gebruik zo nodig python3 of py -3.

    python engine/country.py "Australië" --out "/pad/naar/werkmap"
    python engine/country.py IT --look rugged --out "/pad/naar/werkmap"
    python engine/country.py NL --look low --seconds 6 --video --out "/pad/naar/werkmap"
    python engine/country.py --list
    python engine/country.py --check

Blender 4.3 is getest. Wanneer het programma buiten PATH staat, voeg --blender met het volledige pad naar het uitvoerbare bestand toe. FFmpeg is alleen nodig voor --video. Voorbeeld voor Windows met een lokaal geïnstalleerde Blender

    py -3 engine/country.py AU --out "C:\TDA\Kaarten" --blender "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe"

De submap per land bevat Map.blend met de cameratijdlijn, Map.png van halverwege en map.json met instellingen. Bij --video komen daar een reeks PNG's en een stille H.264-film bij. De renderer gebruikt de lokale CPU. Kies voor een snelle controle eerst --quality draft (768 × 432) en daarna een nieuwe uitvoermap voor --quality hd (1600 × 900). De standaardduur is 8 seconden op 24 fps. --seconds accepteert 2 t/m 60 hele seconden. Voor 1080p of 4K open je de scène en wijzig je de uitvoerresolutie. Kies in Blender het camera-icoon van de viewport of Numpad 0. De volledige animatie vergt een aparte render.

## Land, kadrering en terrein
- --scope main selecteert het grootste deel en nabijgelegen gebieden via een ruim kader. Afgelegen eilanden kunnen wegvallen. De selectie is geografisch en geen politieke definitie. Voor Indonesië en de Filipijnen gebruikt de module alle delen. --scope all plaatst alle polygonen van dezelfde datasetvermelding samen. Afzonderlijke gebiedsvermeldingen blijven afzonderlijk. Controleer bij verspreide gebieden of een aparte inzetkaart wenselijk is.
- --look auto kiest onder meer low voor Nederland en rugged voor Italië. low geeft lichte structuur, rugged versterkt de pieken en flat toont een vlakke, verhoogde plaat. De kust is afgeleid uit moderne geometrie. De binnenlandse heuvels zijn procedureel en ongeschikt voor wetenschappelijke of historische claims. Kies flat bij uitleg waarbij hoogte onterecht een rol zou spelen.
- De stijl gebruikt een donker tafelblad, een gegraveerde windroos en een dunne messing rand. De kaart is noordgericht met een kleine cameradraai. Het is een visuele projectie, geen navigatiekaart. Er is geen vaste kaartnaam in beeld. Voeg die later in de montagetaal toe.
- --list toont de 255 beschikbare landen en gebieden met namen en aanwezige codes. Kies bij ambiguïteit een ISO-code uit de lijst. Moderne staatsgrenzen kunnen betwist zijn. Controleer kleine eilanden, landsgrenzen en verre gebiedsdelen voordat de kaart gepubliceerd wordt.
- --check test de invoergeometrie en de beschikbare twee- en drielettercodes. De test rendert geen 255 films. De voorbeelden voor Australië, Nederland, Italië en Indonesië zijn wel in Blender gerenderd.
- Herkomst van de omtrekken is world-atlas countries-10m. De contour van Vaticaanstad gebruikt countries-50m omdat de andere contour bij het decoderen geen bruikbaar oppervlak heeft. De namenlijst is samengesteld uit world-atlas en Debian iso-codes, inclusief Nederlandse vertalingen, met licentieteksten in engine/lib. Gebruik voor een concrete historische situatie een apart geverifieerde kaart.
