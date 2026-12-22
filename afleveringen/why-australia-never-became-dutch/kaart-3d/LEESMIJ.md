# 3D-kaart (proef)

Reliëfkaart van Australië en Java met gloeiende randen, gemaakt in Blender.

1. Python 3.13 met `bpy==5.3.1 pillow fonttools brotli scipy`.
2. Hoogtetegels (zoom 5, x 24-30, y 15-20) als `tiles/<x>_<y>.png` van
   `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/5/<x>/<y>.png`.
3. `python prep.py` en daarna
   `python scene.py anim 960 16 2 "list(range(1,121,2))"`
   (map, breedte, samples, detailstap, beelden). Voor de eindversie: breedte 1920,
   meer samples en alle beelden.

Let op: hoogtes zijn sterk overdreven. De route Shark Bay - Bantam is een schets,
geen gereconstrueerde koers. Controleer voor publicatie de bronvermelding van de
hoogtedata (Terrain Tiles).

## Verfraaide scheepsscène
`schip-mooi.py` opent `templates/Atlas.blend` uit de skill en vervangt papier, hout, zeilen,
kaarslicht en reliëf (gemeten hoogtes). Pas bovenin de paden R en T aan.
`python schip-mooi.py film 1280 14 "list(range(1,289,2))"`. Zet “Illustrative model” in beeld.

## Reiskaart
De kaart met vaarlijn, schip en namen staat in de skill: `engine/reis.py`, `templates/reiskaart.json`
en `references/reiskaart.md`.
