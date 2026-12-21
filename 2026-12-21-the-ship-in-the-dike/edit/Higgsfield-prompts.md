# Higgsfield: reconstructieprompts en kostenraming

**Status:** voorstel. Er is niets gegenereerd. Generatie gebeurt pas na akkoord van Jordy.

**Kostenraming** (gemeten met de Higgsfield-estimate op 21-12-2026; saldo: 1.466 credits, Ultra)

| # | Scène | Stap | Model (auto) | Credits |
|---|---|---|---|---|
| 1 | Open barge in de doorbraak, bovenaanzicht (vervangt ship.png) | 2 stills-varianten, 16:9 | seedream_5_5 | 2 |
| 2 | Het indraaien | 2 stills-varianten | seedream_5_5 | 2 |
| 3 | Nacht op de Groenendijk | 2 stills-varianten | seedream_5_5 | 2 |
| 1–3 | Gekozen still → 5 s bewegend water en camera | 3 × 5 s video | seedance_2_6 | 3 × 35 = 105 |
| | **Totaal** | | | **≈ 111 credits** |

Alleen stills kost ≈ 6 credits. Een herkansing per scène kost ongeveer 2 credits per still en 35 per video extra.

## Inhoudelijke randvoorwaarden (uit het Bronblad)

Deze gegevens komen uit het Bronblad:
- Twee Gebroeders: open motorvrachtschip, gebouwd in 1903.
  - Net onder 18 m lang, 3,30 m breed, motor van 15 pk.
  - Geen luikenkap, klein stuurhuis achter.
  - Lading: kolenas en glas.
- Breach: ongeveer 15 m breed. Groenendijk: onverharde grasdijk, de kruin was verzakt.
- Tijdstip:
  - De doorbraak was om 05.30 uur.
  - Het indraaien gebeurde in de ochtend van 1 februari 1953. Het was toen nog schemerig of grijs daglicht.
  - De nachtscène speelt rond 04.00 uur: water over de kruin, een kerkklok, ongeveer honderd mariniers en zandzakken.
- Niet tonen: herkenbare gezichten van echte personen (Evegroen, Heuvelman, Vogelaar), moderne objecten, en verzonnen details die het verhaal sturen.
- In beeld komt altijd "RECONSTRUCTION · ILLUSTRATIVE · NOT AN ARCHIVE IMAGE". In de beschrijving staat het als digitale reconstructie.

## 1 · Open barge in de doorbraak (bovenaanzicht, zelfde compositie als ship.png)
Gebruik: s3, s53, (66,4). De maatlijnen blijven gelijk als de compositie overeenkomt.
Referentie: upload ship.png als compositie- en stijlreferentie (image-to-image of edit).

```text
Photorealistic historical reconstruction, high aerial three-quarter top-down view, dawn on 1 February 1953, the Hollandse IJssel river in the Netherlands. A small riveted steel Dutch motor barge, about 18 metres long and 3.3 metres wide, built in 1903, with an OPEN cargo hold (no hatch covers, no tarpaulin roof), a low gunwale and a small wooden wheelhouse at the stern. The barge lies broadside across a roughly 15-metre-wide breach in an unpaved grass river dike. Brown storm water churns and spills around the hull into the low polder behind. Small figures in 1950s dark work coats and caps stand on the dike crest with sandbags, faces not visible. Overcast grey-blue dawn light, wind-driven spray, wet clay and trampled grass, realistic shadows. Cinematic documentary still, muted petrol, grass green and warm earth tones, one amber accent in the sky, subtle film grain, no text, no modern objects.
```

## 2 · Het indraaien
Gebruik: s60–s64, naast of na de Rilland-archieffoto's.

```text
Photorealistic historical reconstruction, low angle from the river side, grey dawn on 1 February 1953, Netherlands. A small open riveted steel motor barge from 1903 (about 18 m, open hold, small stern wheelhouse) is mid-turn: its bow pressed against a grass river dike a few metres from a breach, its stern swinging around in the current towards the gap like a lock gate closing. A rope runs from the bow up to a group of men on the dike crest. A small wooden rowing boat is tied alongside. White water boils at the stern from the propeller. Two larger dark cargo ships lie further out on the river. Storm clouds, rain, spray, wet reflections, realistic scale. Cinematic documentary still, muted petrol and earth tones, film grain, faces not recognisable, no text, no modern objects.
```

## 3 · Nacht op de Groenendijk
Gebruik: s20–s30 (de nacht vóór de doorbraak). Als achtergrond voor de klok 22:30 kan ook de echte foto blijven staan.

```text
Photorealistic historical reconstruction, night of 31 January to 1 February 1953, around four in the morning, a narrow unpaved grass river dike in South Holland. Storm-driven river water spills over the low crest and cuts into the inner slope. Dozens of men in 1950s coats and caps, some in military greatcoats, pass sandbags hand to hand by the light of a few hand lanterns and torch beams. Rain sweeps through the beams. Behind the dike the dark polder lies far below the water level, with a few lit farm windows and a church tower in silhouette. Cold blue night grading, warm lantern light, wet clay and grass textures, realistic shadows. Cinematic documentary still, film grain, faces in shadow and not recognisable, no text, no modern objects.
```

## Video (image-to-video, 5 s per gekozen still)
```text
Very slow cinematic push-in, storm water moving and splashing realistically, rain and spray drifting, lantern light flickering slightly. Keep the ship, dike and people exactly as in the image; no new objects, no camera shake, no morphing.
```

## Verwerking na generatie
- Download de bestanden naar media/recon/. Noteer model, prompt, seed en datum in research/Beeldbronnen.csv met type C.
- Leg de maatlijnen in build_film.py opnieuw op de nieuwe compositie (bij scène 1) en controleer ze op telefoonformaat, met en zonder tekst.
- De afbeeldingen zijn reconstructie en nooit archiefbeeld. Ze krijgen een label in beeld en in de beschrijving.
