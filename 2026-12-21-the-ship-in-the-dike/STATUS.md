# STATUS · 2026-12-21 · The ship in the dike (1953)

## Beslissingen
- Onderwerp gekozen: De Twee Gebroeders, dijkdoorbraak Nieuwerkerk aan den IJssel, 1 feb 1953 (score 88, zie research/Kandidaten.md).
- Haak: de mythe van de jongen met zijn vinger in de dijk (Hans Brinker, 1865) bestond niet; dit schip wel.
- Scriptopbouw volgens skill youtube-script-writer; bij conflict gaat de skill voor CLAUDE.md (besluit Jordy, 21-12).
- Stem: ElevenLabs Jarnathan, voice_id c6SfcYrb2t09NHXiT80T (bevestigd via screenshot Jordy 21-12).
- Geen betaalde stemgeneratie zonder toestemming; geen vervangende stem.

## Beschikbaar gereedschap (gecontroleerd 21-12)
- FFmpeg/ffprobe, Node 22, Python 3, Chromium/Playwright.
- HyperFrames 0.10.58 CLI: proefrender V2 (20 s) geslaagd, 1280x720 24 fps.
- Nexlev: YouTube-zoek/details/reacties werken; eigen kanaalanalyse niet (free plan).
- ElevenLabs MCP verbonden (kost credits → toestemming nodig).
- Web: Nationaal Archief, Open Beelden, Delpher bereikbaar; Wikimedia Commons rate-limited.

## Bestanden
- research/Kandidaten.md – tien kandidaten, scores, marktsignalen.
- research/Bronblad.md – (in aanmaak)
- research/Beeldbronnen.csv, media/ – (in aanmaak)

## Controles
- (nog geen)

## Eerstvolgende handeling
- Bronblad en beeldindex afronden → drie openingen → beat sheet → Script-EN.txt en Voiceover-v4.txt.

## Update 21-12 — voice-over klaar
- ElevenLabs v4, Jarnathan (c6SfcYrb2t09NHXiT80T): uitspraakproef + 5 delen + 2 pickup-takes ≈ 4.537 credits.
- Transcriptiecontrole (faster-whisper small.en/medium.en) vond één betekenisomkering in deel 4 ("It was an account of lives saved"). Zin herschreven naar "It was never a count of lives saved." en take 1 ingelast (audio/pickup_p4_take1.mp3). Scripts bijgewerkt.
- audio/vo_master.wav: 524,30 s (8:44), 48 kHz mono, 0,9 s tussen scènes. Offsets: audio/vo_offsets.json. Woordtijdcodes: audio/words_master.json (1.502 woorden).
- Volgende stap: archiefbeelden (agent loopt), daarna shotlijst + Placement.csv op words_master.json, HyperFrames-test eerste 20 s.

## Update 21-12 — montage, visuele standaard, geluid, verpakking
### Beslissingen
- Nieuwe minimale visuele standaard (Referentie/TDA-Dijk-Visuals-V2) staat permanent in CLAUDE.md.
- Alle schematische shots zijn vervangen, met behoud van voice-over en timing:
  - s3, s53, (66,4): reconstructie van het schip (ship.png van Jordy) met maatlijnen die met de camera meebewegen.
  - s4, s14, s77: doorsnede van de dijk (land.png) met rivierpeil en helling. Peilen gelabeld als illustratief.
  - s8, s11, s23, s25, s118: echte hoogtekaarten uit het AHN (PDOK, CC0), met de onthulling "below sea level (NAP)". Geen NAP-minimum gebruikt als plaatselijke waterdiepte. "−6,7 m" komt uit de AHN-data van de Zuidplaspolder.
  - s60, s64: echte archieffoto's van Rilland-Bath (21-04-1953, CC0), met in beeld "comparable manoeuvre · not the Twee Gebroeders".
  - s32, s35, s92: de klokken staan nu op archieffoto's en Polygoon-film in plaats van op een egale achtergrond.
  - s86: het contrast "3,000,000 ≠ ?" staat op de hoogtekaart.
- Op elke reconstructie staat RECONSTRUCTION/ILLUSTRATION in beeld. Op de kaarten staat "MODERN DATA · LOCATIONS ONLY".
- Kanttekening: ship.png toont een schip met luiken. De echte Twee Gebroeders was een open motorvrachtschip. De opname geldt daarom alleen als illustratie. Een betere reconstructie vraagt betaalde image generation (toestemming nodig).
- Titel: "1953: The Morning a Ship Became a Dike" (yt-package 100/100). Thumbnailtekst: NOT A FINGER.

### Bestanden
- edit/shots.py (100 shots), edit/build_film.py (HyperFrames/GSAP-generator), edit/film.css, edit/relief.py (AHN-reliëf), edit/sound.py (originele muziek en SFX), edit/mix.sh, edit/finish.sh, edit/make_srt.py.
- edit/Shotlijst.csv, edit/Placement.csv.
- deliver/The-Ship-in-the-Dike.en.srt, deliver/Thumbnail-A.jpg, deliver/Thumbnail-B.jpg, deliver/YouTube-pakket.md (titels, beschrijving, hoofdstukken, credits, vastgezette reactie).

### Controles
- QC per uitlegscène: stills op telefoonformaat, met tekst en met verborgen tekst. Na correcties OK (zie Controleverslag).
- hyperframes check: alleen de bewuste overflow door de camerazooms, plus "audio_none" (geluid komt via FFmpeg).
- Mix: −15,0 LUFS geïntegreerd, −1,5 dBTP, LRA 3,8.

### Eerstvolgende handeling
- Volledige render render/graphics_v2.mp4 afronden → edit/finish.sh → deliver/The-Ship-in-the-Dike.mp4 → eindcontrole.

## Update 21-12 — Higgsfield-reconstructies (akkoord Jordy, ≈ 111 credits)
- Stills: 6× seedream_5_5, 2K 16:9, samen 6 credits. Gekozen: s1a (open schip, edit van ship.png met dezelfde compositie), s2b (indraaien), s3a (nacht).
- Video: 3× seedance_2_6, 720p, 5 s, zonder audio, 3 × 35 = 105 credits. Opgeschaald naar 1080p met lanczos. 1080p direct uit Higgsfield kostte 80 per video en viel buiten het akkoord.
- Totaal besteed: ≈ 111 credits, zoals geraamd.
- Inbouw:
  - s3: v1_aerial, met maatlijnen die de camera-zoom van de video volgen (annzoom).
  - s18: v3_night (vervangt het Polygoon-fragment van Schouwen, dat een andere plek toonde).
  - s64: v2_swing.
  - s53 en (66,4) gebruiken nu de still s1a als recon_ship. De oude versie met luiken staat in media/recon/recon_ship_v1_hatches.png.
- De onjuistheid in ship.png (luiken) is opgelost.
- Alles staat in Beeldbronnen.csv als type C, met job-id's. Prompts staan in edit/Higgsfield-prompts.md.
- Volgende stap: render graphics_v3 → finish.sh → eindcontrole.

## Update 21-12 — export klaar
- deliver/The-Ship-in-the-Dike.mp4 is geëxporteerd en gecontroleerd: 8:58, −15,0 LUFS, −1,4 dBTP. Zie deliver/Controleverslag.md.
- Het bestand (839 MB) staat niet in git (.gitignore). Het is alleen in deze sessie lokaal aanwezig, of opnieuw te maken met de rendercommando's.
- Eerstvolgende handeling (Jordy):
  - MP4 bekijken en beluisteren, ook in mono op een telefoon.
  - Titel en thumbnail kiezen.
  - Uploaden met "Altered or synthetic content = Yes".
  - Publiceren gebeurt niet zonder Jordy's toestemming.
- Thumbnail B gekozen door Jordy (21-12).

## Update 21-12 — privé op YouTube (op verzoek van Jordy)
- Ingepland via Metricool (merk The Dutch Archeologist, post 479317751) voor 21-12 22:20 Amsterdam.
  - Zichtbaarheid **PRIVATE**. Gemarkeerd als AI-inhoud. Niet voor kinderen. Categorie Education.
- Geüpload bestand: kijkkopie 1080p, 4,9 Mbit/s, 346 MB. De master (839 MB) was te groot voor de tijdelijke hosting (HTTP 413).
- De gekozen thumbnail B moet Jordy zelf in YouTube Studio instellen.
- Tijdelijke kopie: Higgsfield media c3a73f8f, alleen gebruikt als bron voor Metricool. Metricool heeft het bestand zelf overgenomen.

## Update 22-12 — privé upload staat online
- Metricool meldt PUBLISHED. YouTube-id wLr32ws3PSs (https://www.youtube.com/watch?v=wLr32ws3PSs), zichtbaarheid privé. Jordy heeft bevestigd dat de video online staat.
- Nog door Jordy te doen in YouTube Studio:
  - Thumbnail B instellen.
  - Ondertitels deliver/The-Ship-in-the-Dike.en.srt uploaden.
  - Controleren dat hoofdstukken en het AI-label zichtbaar zijn.
  - Na openbaar maken: de vastgezette reactie plaatsen.
- Openbaar maken alleen met Jordy's toestemming. Overweeg de master (hogere bitrate) als nieuwe upload voor de openbare versie, want YouTube staat niet toe het bestand te vervangen.
