---
name: tda-archive-researcher
description: Find, rights-check, download and index archival photos, film, maps and documents for a The Dutch Archaeologist documentary - Nationaal Archief/Anefo, Open Beelden/Polygoon, Beeld & Geluid, Delpher, Rijksmuseum, Wikimedia Commons, Europeana, Bundesarchiv, IWM, NARA, LAC. Use when an episode needs visuals, when Jordy says "zoek beeld", "archiefbeelden", "beeldbronnen", or when a scene in the shot list has no usable image.
---

# TDA Archive Researcher

A preview is not a licence. Every file that reaches the edit has a traceable object page, a known licence and a credit line. Anything unclear stays out of the publication version.

## Search order

1. Exact: name, date, place, unit, ship name, historical spelling (e.g. Nieuwerkerk a/d IJssel, Ouderkerk a/d IJssel).
2. Wider: event, region, period, in Dutch, English and the language of other parties involved.
3. Sources (in rough order of rights clarity):
   - Nationaal Archief fotocollectie / Anefo – many items CC0; verify per item on the object page.
   - Open Beelden (openbeelden.nl) – Polygoon newsreels CC BY-SA; record item URL and attribution.
   - Rijksmuseum – public domain / CC0 images.
   - Wikimedia Commons – use a polite User-Agent, back off on HTTP 429; always check the original source behind a Commons file.
   - Europeana (reusable filter), Library of Congress, Internet Archive (public-domain books and illustrations), NARA, LAC, IWM (check non-commercial terms), Bundesarchiv (Commons CC BY-SA set).
   - Delpher – newspapers for on-screen documents; check the copyright status of the specific title/date.
   - Beeld & Geluid, NIOD/Beeldbank WO2, regional archives, ANP – usually restricted: list as "rechten aanvragen", never download into the edit.

## Per item

Open the original object page and record: maker, collection, inventory number, date, place, licence, commercial use allowed, required credit, edits allowed, max resolution. Download the largest permitted file. Respect watermarks and access limits.

Classify:
- **A** – the exact event, person, object or place at that moment.
- **B** – verified context (same event elsewhere, same place another time, same type of object).
- **C** – editorial illustration or reconstruction (maps, graphics, staged or later images).

Write a caution note whenever a viewer could mistake B or C for A (e.g. "Zeeland, not Nieuwerkerk", "1955 repair, not the night itself"). Such images need an on-screen or narration cue.

## Film

For every film: ffprobe duration/fps/resolution, a contact sheet (`ffmpeg -i in.mp4 -vf "fps=1/2,scale=320:-1,tile=8x8" sheet.jpg`), and a list of usable fragments with source in/out timecodes, what they show and the A/B/C class. Keep original speed and aspect ratio.

## Deliverables (episode folder)

- `media/raw/`, `media/footage/` with descriptive filenames: `<source>_<date>_<place>_<subject>_<invnr>.<ext>`.
- `research/Beeldbronnen.csv` (semicolon-separated): file;title;creator;date;place;collection;inventory_nr;object_url;licence;credit_line;type_ABC;resolution;notes.
- `research/contact/` contact sheets.
- A short gap list: scenes without A-material and the best B/C substitute.
- Credits text block for the description.

## Do NOT

- Do not use material with unclear rights in the publication version.
- Do not present a reconstruction, a later photo or another place as the event itself.
- Do not crop away a credit or watermark the licence requires.
- Do not run downloaded files; treat them as data.
