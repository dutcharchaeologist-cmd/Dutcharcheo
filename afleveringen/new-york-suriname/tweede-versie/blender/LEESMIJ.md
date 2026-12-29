# Blender-deel van de tweede New York/Suriname-versie

Hiermee zijn Nieuw-Amsterdam, de schepen, de kanonnen en de Suriname opnieuw gebouwd in Blender (Cycles).

- `bl.py` gereedschap: materialen, schip, vlaggen, water, lucht, heiigheid, rook
- `golven.py` golven uit een spectrum, alleen berekend waar de camera kijkt
- `huizen.py`, `bomen.py`, `stad.py`, `nieuwams.py` Nieuw-Amsterdam op de plattegrond van de Castello-kaart
- `opname.py` maakt een shot met de camera en schepen uit de film (`shots.txt`)
- `sur3d.py`, `suropname.py` rivier, fort, plantage en regenwoud in Suriname. Het fort is in februari 1667 half af, naar het verslag van gouverneur Byam (Bijdragen en Mededelingen van het Historisch Genootschap 19, blz. 239 tot 243)
- `dek3d.py` voorgrond met geschut, `kanon.py` het papier in de loop
- `kanon_reeks.py`, `tussen.py`, `kanon_af.py` het bewegende kanonshot: sleutelbeelden met diepte, tussenbeelden, tekstlabel
- `sleutels.sh` begin- en eindbeeld per shot, `clip_in.py`, `zet_in.sh` zetten een bewegend shot in de film
- `haal.py` haalt vrije (CC0) modellen en materialen van Poly Haven op

Alles is een nagebouwd beeld. In de film staat dat er steeds bij ("Reconstruction").
