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
