# Controleverslag · The Ship in the Dike · 21-12-2026

## Export: deliver/The-Ship-in-the-Dike.mp4
| Controle | Resultaat |
|---|---|
| Formaat (ffprobe) | H.264, 1920×1080, 24 fps, yuv420p · AAC 48 kHz stereo · faststart |
| Duur | 538,42 s (8:58), 12.923 frames |
| Bestandsgrootte | 839 MB |
| Decodeertest (ffmpeg → null, hele film) | geen fouten |
| Zwart beeld (blackdetect ≥ 0,4 s) | alleen 259,1–260,1 s: de bewuste zwarte stilte vóór "thud" (s66) |
| Stilstaand beeld (freezedetect ≥ 3 s) | geen |
| Luidheid (EBU R128, hele film) | −15,0 LUFS geïntegreerd · LRA 3,9 LU · true peak −1,4 dBTP (doel −16 tot −14 / ≤ −1) |
| Contactvel (1 beeld per 6 s) | bekeken: geen verkeerde shots, afgesneden tekst of dubbele fragmenten buiten de bewuste terugkeer naar de opening |

## Gevonden en hersteld tijdens deze controle
1. 0,5 s zwart bij 0:53: de Polygoon-kaart van 1957 begint met een fade-in. Bron-in gaat van 0,5 naar 1,1 s. Dat shot is apart gerenderd en framenauwkeurig ingevoegd; de frames ervoor en erna zijn identiek aan de volledige render.
2. Stil eindscherm (525–536 s): in de mix stopte de muziek waar de stem eindigde (sidechain-sleutel). Dat is opgelost met apad op de sleutel. De muziek loopt nu door tot het einde.
3. Het eindscherm-label en de grote "≈ 15 m" in s3 overlapten aan het eind. Het label staat nu hoger.

## Uitlegscènes (QC volgens CLAUDE-VISUALS)
- Stills op telefoonformaat, met tekst en met verborgen tekst: s3, s4, s8, s11, s14, s23, s25, s32, s35, s53, s60, s64, (66,4), s77, s86, s92, s118. Het inhoudelijke verschil blijft zichtbaar zonder tekst.
- Proefrenders van de gegenereerde video's: s3 (maatlijnen volgen de camerazoom), s18 en s64.
- hyperframes check: alleen bewuste overflow door camerazooms en "audio_none" (geluid via FFmpeg).

## Steekproeven, niet volledig gecontroleerd
- De mix is alleen gemeten (EBU R128, RMS per stem op meerdere punten, waaronder het einde), niet met het oor beluisterd. Een luistertest en een mono-telefoontest moeten nog gebeuren; doe die zelf voor publicatie.
- Synchronisatie van de laatste zin: SRT-cue "Tell me in the comments." eindigt op 524,42 s. Op het eindkaartje verschijnt "Tell me in the comments" op hetzelfde woord, gecontroleerd op de compositietijdlijn.
- Hoofdstuktijden: gemeten op de compositie. De export heeft dezelfde duur en geen verschuiving (finish.sh muxt vanaf 0).

## Rendercommando's
- `cd edit && python3 build_film.py --assets && python3 build_film.py`
- `cd edit/build && npx -y hyperframes@0.10.58 render . --fps 24 -o ../../render/graphics_v3.mp4`
- s13 opnieuw: `python3 build_film.py --from 53.2917 --to 54.7917` → render → concat (trim frames 0–1278 | patch | 1315–) → render/graphics_v3p.mp4
- `python3 edit/sound.py && bash edit/mix.sh` → audio/mix_final.wav
- `bash edit/finish.sh render/graphics_v3p.mp4 deliver/The-Ship-in-the-Dike.mp4`
