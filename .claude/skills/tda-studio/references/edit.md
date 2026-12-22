# STAGES 5, 7, 8: IMAGES, EDIT, RENDER

The engine draws everything in code on a 1920×1080 grid (4K is the same picture, sharper). You plan the video as `project.json`; the engine turns it into frames, sound and the final MP4. Same engine for the PC Render file and for rendering in the chat, so what you check here is exactly what the user gets.

## 1. Setup (once per chat, silently)
```bash
SK=$(dirname "$(find / -path '*viral-doc-studio/engine/engine.js' 2>/dev/null | head -1)")
mkdir -p work && cp -r "$SK" work/engine && cd work
pip install --break-system-packages -q pocketsphinx imageio-ffmpeg || pip install -q pocketsphinx imageio-ffmpeg
(cd engine && npm init -y >/dev/null 2>&1; npm i --silent @napi-rs/canvas)
```
Both come from the package stores, which work on every plan. Never download pictures from code: the user's browser does that (§2). If an install fails, keep going: `align.py` falls back to estimated timing (it says ESTIMATED and snaps sentences to the real pauses; tell the user the sync is estimated and check the stills extra carefully), and the Render file needs nothing installed at all. If the voiceover can't be read, ask for a 16-bit WAV export. If `npm` is missing, use route 1 only (the Render file) and render stills with Python is not needed: tell the user "I'll check the edit through the Render file preview" and still build the kit.

## 2. STAGE 5: the images (right after the script is approved)
The user's own browser downloads the pictures (Wikimedia blocks downloads from Claude's servers, so never download images from code). You plan and search, they click one button. Works on every plan, no settings to change.

### 2a. Plan the pictures (the hybrid rule)
- **About half the screen time is real archive pictures**, the other half Claude-made scenes (maps, timelines, boards, bars, transcripts, headlines, dates, counters, quotes). The hook (first 30 s) is ~70% real pictures, the ending ~60%.
- **Count: 3 pictures per minute of video** (10 min → ~30, 15 min → ~45). Each picture is used about twice (max 3), never twice within a minute; the second use looks different (close-up crop, pinned on a board, inside prints, behind a headline).
- Real pictures go where proof matters: the people (portraits), the places, the real documents, the big moments and their aftermath. Everything abstract (dates, numbers, sequences, connections, comparisons) is a Claude-made scene.
- **Never draw or fake** something that looks like a real photo or scan. Recreated headlines and transcripts use the REAL words and carry their honesty label.

### 2b. Find the right files (web search, free on every plan)
For each slot write what it must show, then make it findable:
- **People (required) and key documents:** web search `site:commons.wikimedia.org "<name>" portrait` (or the document title) and copy the exact file title (`File:Arthur Henry Rostron.jpg`) into `files`, with `kind: "portrait"` and a `query` as backup. Search words alone often return plaques, graves and houses for people (real test, Dec 2026: 3 of 12 slots missed, all of them people). Portrait slots skip plaques, graves, memorials and houses automatically.
- **Everything else:** a SHORT `query`, 2–4 words: subject + place (+ year). Commons search needs EVERY word to match, so one extra word can mean zero results (real test, Dec 2026: "Pompeii stable cart room" found nothing, "Pompeii stable" works). The page retries shorter versions by itself, but start short. For key places and objects, also add exact `files` from web search.
- **Always put the story's place or era in the query**, never a bare category: "Roman funerary inscription" returns stones from any century and city (real test: a 525 AD Christian stone for a 79 AD story); "Pompeii necropolis tomb" returns the right ones.
- **Plan spares:** add ~15% extra slots (other good angles of the main places and people), so a miss never leaves a hole.
- `count` 2 for most slots (two candidates, you pick when you see them), 1 when `files` is exact, 3 for hard ones.
- Name slots in story order: `03_rostron`, `07_carpathia_pier` (lowercase, no extension). The pictures arrive as `03_rostron__1.jpg`, `03_rostron__2.jpg`.
- `kind`: portrait · photo · place · document (documents download bigger for the zoom) · object.

### 2c. Build the Get Images file
Write `images_plan.json` (format: run `python3 engine/build_getimages.py` without arguments), then:
`python3 engine/build_getimages.py images_plan.json "Get Images - <short title>.html"` and send the file. Tell the user exactly:
> 🖼️ **Get your images (one click)**
> 1. Click the download arrow on the **Get Images** file (don't open it here in Claude: the preview can't download anything), then double-click it in your Downloads folder. If it opens as code, right-click it → Open with → Chrome or Edge.
> 2. Click **Download all images**. When the folder window opens, click **New folder**, name it (for example *My Documentary*, on your Desktop) and select it.
> 3. Wait until it says Done (about a minute). Your pictures are now in that folder, plus a file called **for_claude.zip**.
> 4. If a card says "Nothing free found", skip it, I'll put something else there.
> Then record your voiceover (next step) and save it **in the same folder**.
In other browsers the page gives two ZIP files instead of a folder (for_claude.zip + images.zip): keep both together.

### 2d. When the user uploads for_claude.zip (with the voiceover)
1. `python3 engine/review_images.py for_claude.zip` → puts the pictures in `images/` (same names as on their PC), writes `images/_sizes.json` (the real sizes on their PC, used automatically) and prints a summary.
2. **Open every `review/sheet_NN.jpg` and look.** For each slot pick the candidate that truly shows the right person, place, year or page. A wrong or weak candidate is simply not used.
3. A slot with nothing good → replace that moment with a Claude-made scene (timeline, board with the pictures you have, bars, transcript, map), or use another picture's second crop. Only ask the user for one more file if a main person has no portrait at all (give them the exact Commons link and the file name to save into their folder).
4. After the edit is final: `python3 engine/review_images.py credits project.json` → `credits.txt` (only the pictures used) for the description. Pictures marked "added by hand": ask the user where they come from before using them.

## 3. project.json
```json
{
 "title": "Hitler Took Rome. Why Not the Vatican?", "slug": "vatican_1943",
 "theme": "umber", "fps": 30, "duration": 612.5, "voice": "voice.mp3", "voiceDuration": 611.0,
 "captions": false, "grain": 0.045, "musicDb": -27, "sfxDb": -15, "drone": true,
 "scenes": [ { "type": "...", "start": 0, "end": 4.2, "...": "..." } ],
 "thumbnail": { "type": "photo", "img": "…", "tags": [ … ], "t": 5 }
}
```
- **All times are absolute seconds** of the final video, taken from `words.json` (`words[i].s` / `.e`, `sentences[j].s`). `duration` = last word end + 1.5 s.
- Scenes must be **back to back**: each `start` = previous `end`, first starts at 0, last ends at `duration`.
- `theme`: umber · navy · teal · ash · oxblood (never the same as the user's previous video; navy suits sea/war, teal archives/mysteries, ash disasters, oxblood crime/empires, umber everything).
- `trans` (on a scene, how it enters): `fade` (default, 0.5 s) · `cut` · `black` (dip to black, use for chapter cards) · `flash` (white flash, for a shock reveal; max 2 per video).

### Scene types (the shot vocabulary)
**photo**: a painting or photo with a slow camera move.
`{"type":"photo","start":..,"end":..,"img":"03_x.jpg","focus":[0.5,0.4],"move":"in","amount":0.07,"grade":"none","colorAt":12.3,"framed":false,"side":"center","circle":{"box":[x,y,rx,ry],"at":..}}`
- `focus` = the point that matters (0–1 of the image width/height): a face, the object. The camera keeps it in frame.
- `move`: in · out · left · right · up · down. `amount` 0.04–0.12.
- `grade`: none · bw · sepia. `colorAt`: time when a bw/sepia version blooms into the real colors (use on color paintings/colorized photos for a reveal; max 3 per video).
- `framed`: true shows the picture as a framed print over a blurred copy (automatic for portraits and small images). `side`: left/right/center for framed pictures (leave room for tags).
- `circle`: a red hand-drawn ellipse on screen (design pixels) at a word time. Only on framed/static-ish shots.
- `path` (big paintings and wide photos): the camera travels between details, full frame: `"path":[{"at":0,"focus":[0.3,0.35],"zoom":1.7},{"at":3.0,"focus":[0.7,0.6],"zoom":1.3,"dur":1.8}]` (`focus` 0–1 of the image, `zoom` 1–2.2, each stop starts at its `at` and travels for `dur`). Use it on the HOOK picture and on any painting held 5+ s: show the faces and details the voice is talking about, one per stop.
- `punch`: a quick zoom-in that lands on one spoken word (a number, a name, the twist): `"punch":{"at":12.4,"amount":0.08}`. Works on photo, map, prints. Max ~1 per 15 s, never two in a row.

**prints**: 1–4 photo prints dropping onto the table, each on its word.
`{"type":"prints","items":[{"img":"..","caption":"Brunswick dragoons, 1777","at":..}, ...]}` Captions short (max 32 characters), typed in caps.

**document**: a real scan flies in, zooms to the key lines, the yellow highlighter sweeps them while they're read.
`{"type":"document","img":"..","focus":[x0,y0,x1,y1],"zoomAt":..,"highlights":[{"rect":[x0,y0,x1,y1],"at":..,"dur":0.9}]}`
- All rects are 0–1 of the image. LOOK at the image to measure the line boxes; one rect per printed line. `focus` covers the highlighted lines plus a little margin.
- `zoomAt` ≈ 1 s after the scene starts; first highlight on the first quoted word.

**quote**: a typed transcription card, ONLY for a real quote when no scan is usable. `{"type":"quote","text":"..","label":"Transcription","source":"Letter from X to Y, 12 May 1940","highlights":[{"from":3,"to":7,"at":..}]}` (`from`/`to` are word indexes in `text`). Max 45 words.

**map**: vintage map with a camera that flies between views.
```json
{"type":"map","views":[{"at":..,"center":[lon,lat],"span":40},{"at":..,"center":[12.4,41.9],"span":9,"dur":2.5}],
 "fills":[{"country":["Germany","Austria"],"color":"red","at":..,"opacity":0.85,"until":..}],
 "outlines":[{"country":"Vatican","color":"gold","at":..}],
 "labels":[{"text":"Germany","lonlat":[10.4,51.2],"at":..,"size":62}],
 "points":[{"name":"Rome","lonlat":[12.5,41.9],"at":..,"pulse":true}],
 "routes":[{"coords":[[lon,lat],[lon,lat]],"at":..,"dur":1.6,"dashed":false,"arrow":true,"color":"red"}],
 "arrows":[{"from":[lon,lat],"to":[lon,lat],"at":..,"color":"red"}],
 "units":[{"coords":[[lon,lat],..],"at":..,"color":"red"}],
 "callout":{"lonlat":[12.45,41.9],"title":"Vatican City","sub":"0.44 km² · never entered","at":..,"dx":-260,"dy":-120}}
```
- `span` = degrees of longitude across the screen: world 300, Europe 40, a country 10–15, a region 6, a bay or coast 3–4. Minimum 2.5. Under 14 the detailed coastline (islands, bays) is used automatically. For a town or street use a point + callout, then cut to a photo.
- Points get readable names by default (44 px with a paper outline). Points close together: put their names on different sides (`labelLeft`, `"labelPos":"above"` or `"below"`) and smaller (`size` 34). Labels over the sea need `"light": true`. Check every map at its widest view: names must never touch.
- Country names must match the map list (e.g. "United Kingdom", "United States of America", "Bosnia and Herz.", "Czechia", "Macedonia"). The checker lists valid names when one is wrong.
- Borders are today's. For historical empires fill the modern countries that cover it AND add a note tag "Modern borders shown". Never draw invented borders.
- Colors: red (aggressor / main subject), blue (the other side), green (allies), gold (highlight), gray (neutral).
- Each map scene should have an event every 2–3 s (a fill, a label, a route, a point) while the voice explains.

**chapter**: `{"type":"chapter","num":"Chapter two","title":"The Public Faith","trans":"black"}` 3–5 s, on the spoken chapter line.
**date**: `{"type":"date","big":"5 FEB","sub":"1945 · Yalta"}` letters flip in. Use on time jumps (max ~1 per 2 min).
**counter**: `{"type":"counter","from":0,"to":844,"label":"lives lost","at":..,"dur":1.8}` a number rolling on a paper card.
**statement**: `{"type":"statement","text":"So where did everyone else go?","accentWords":[4,5]}` one line on dark (the question beat, a thesis). Max 12 words, max 1 per 2 minutes.
**title**: `{"type":"title","text":"..","sub":".."}` for the end card / title card.

### Claude-made scenes (no archive picture needed: they carry the other half of the video)
**timeline**: a line draws itself, dated events pop on their words, the newest in red. For sequences, countdowns, "in 48 hours…".
`{"type":"timeline","title":"The last 160 minutes","events":[{"date":"23:40","text":"Iceberg strikes","at":..},{"date":"00:45","text":"First lifeboat lowered","at":..}],"highlight":1}` 2–6 events, text max ~40 characters, 4–12 s.

**board**: an evidence board. Photos (real pictures) and paper notes pinned on their words, red string joining them, optional camera flight to one item. For "who knew what", connections, suspects, the cast of the story.
`{"type":"board","items":[{"img":"04_rostron__1.jpg","caption":"Capt. Rostron","at":..},{"text":"58 miles away","at":..}],"links":[{"from":0,"to":1,"at":..}],"zoom":{"item":1,"at":..}}` 1–5 items (notes max ~40 characters), 5–12 s. Counts as real-picture time for the items that are photos.

**transcript**: the real text of a telegram, letter or report typed out word by word (typewriter sound), with header lines and the yellow highlighter. Use when the scan is unreadable or missing. Labelled "Transcription of the original" automatically.
`{"type":"transcript","style":"telegram","header":"Marconigram","meta":["From: Carpathia","To: White Star Line, New York","18 April 1912"],"text":"<the real words, max 60>","wordTimes":[..],"highlights":[{"from":3,"to":7,"at":..}],"source":"Marconi log, 1912"}`
`style`: telegram · letter · report. `wordTimes` (optional) = the word start times from words.json when the voice reads the text aloud, so it types in sync.

**headline**: a newspaper front page recreated with the REAL headline words (look them up), optional real photo in it. Labelled "Recreation · real headline" automatically.
`{"type":"headline","paper":"The Evening World","date":"Monday, April 15, 1912","lines":["Titanic sinks","1,500 lost"],"sub":"..","img":"06_survivors__1.jpg","redLine":1,"at":..,"zoomAt":..}` 1–3 lines, 5–10 s. If a real scan of that front page exists, use **document** instead.

**bars**: 2–4 real numbers compared as growing bars with rolling counters. For "lifeboat seats vs people aboard", before/after, side A vs side B.
`{"type":"bars","title":"Seats in the lifeboats","items":[{"label":"People aboard","value":2224,"at":..},{"label":"Lifeboat seats","value":1178,"at":..,"highlight":true}],"source":"British Wreck Commissioner, 1912"}` Always a `source`.

### Tags (overlays on any scene: `"tags":[ ... ]`, times absolute, optional `"until"`)
- `{"type":"banner","text":"Where the story usually stops","at":..}` red serif caps box. 2–7 words, on the exact spoken phrase. Default bottom center (moves up by itself when a name tag shows); `"pos":"top"` or `"x","y"` to place it. Max 1 per ~20 s.
- `{"type":"name","text":"Gen. John Burgoyne","sub":"British commander","at":..}` lower left, the first time each person appears.
- `{"type":"datetag","text":"September 1943","sub":"Hitler's army takes Rome","at":..}` top left, on time/place jumps.
- `{"type":"stamp","text":"Denied","at":..,"x":1400,"y":300}` max 2 per video.
- `{"type":"doccard","kicker":"Exercise","text":"Soyuz-80","at":..,"stamp":{"text":"Just an exercise","at":..}}` a small paper card (right side), for a named plan, order or code word.
- `{"type":"counter","from":6,"to":18,"label":"divisions","at":..,"x":1560,"y":260,"scale":0.8}` a rolling number card on top of a map or photo.
- `{"type":"note","text":"Reconstruction","at":..}` small honesty label bottom right: "Reconstruction", "Positions are illustrative", "Modern borders shown", "Period illustration", "Colorized".

## 4. Planning rules (this is what makes it look pro)
1. **One scene per sentence** (split long sentences at a comma). Scene length 2.5–6 s for photo/prints/statement; maps and documents up to 12 s but with an event every 2–3 s.
2. **Something new every 2–5 seconds**: a cut, a tag, a highlight, a map event, a print dropping. Never 6+ seconds with nothing new.
3. **Visuals match the words exactly**: the person named → their portrait + name tag; the place → map flies there; the document quoted → the document with the highlighter on those words; a number → counter or banner.
4. **Hook mapping:** beat 1 (known fact) → strongest painting/photo with a `path` travelling across its details + datetag · beat 2 (the flip) → banner on the flip phrase · beat 3 (proof) → document highlight or counter · beat 4 (question) → statement or banner, and the open-loop object shown small (prints) · beat 5 → chapter card.
5. **Variety:** never 3 scenes of the same type in a row; at least one map per 2 minutes when places matter; mix full photos, framed prints, prints groups, documents, maps.
5b. **Hybrid balance (checked automatically):** about 45–60% of the screen time on real pictures (photo, prints, document, boards with photos), the hook ~70%, never more than ~15 s without a real picture, each picture max 3 uses and never again within ~1 minute. Between photos, use the Claude-made scenes for anything abstract: a sequence → timeline, connections → board, numbers → bars or counter, a message → transcript, the news → headline, a place → map.
6. **Faces:** never put a banner, name tag or stamp over a face. Use `side` or `focus` to leave room.
7. **Chapter cards** on every spoken chapter line, `trans:"black"`.
8. **The ending:** the last 2–3 scenes calm down (slower moves, `amount` 0.04), then a title card for the final line, ending ≥ 1.5 s after the last word.
9. **Honesty labels:** every reconstruction, illustration or modern-border map gets a `note` tag.

## 5. Check, look, fix (never skip)
```bash
python3 engine/check_project.py project.json --images images --words words.json
node engine/node_render.js stills project.json --images images --scenes --out sheet_scenes.jpg
node engine/node_render.js stills project.json --images images --tags --out sheet_tags.jpg
```
`--scenes` = one still in the middle of every scene, `--tags` = one still just after every tag/highlight lands. Open both sheets and look: cut text, overlaps, a banner on a face, an empty or black frame, a wrong image for the words, a map that's too zoomed. Fix and check again. For a closer look: `--times 12.5,13.2 --each stills/` writes full-size stills.

## 6. Render
- **PC route:** `python3 engine/build_kit.py project.json Render_<slug>.html` (about 1–2 MB; it reads `images/_sizes.json` by itself). The user clicks **Open folder** and picks their documentary folder: the Render file finds the pictures, the voiceover (by its length) and a file named music…, and saves the video and thumbnail into the same folder. Other browsers: pick the voiceover + images.zip by hand. Chrome or Edge. 1080p ≈ real time or faster, 4K slower.
- **Chat route:** `node engine/node_render.js render project.json --images images --chunk 20 --budget 240` repeatedly until `ALL CHUNKS DONE`, then `node engine/node_render.js finish project.json --voice voice.mp3 [--music "<their music file>"] [--sfx <folder with their sound files>] --out final.mp4`. Then verify: `ffprobe` duration, a contact sheet every 4 s, loudness (`ffmpeg -i final.mp4 -af ebur128 -f null -`, aim −15 to −13 LUFS).
- **Real music and sound files (optional, always offered, free is fine):** any files the user has the rights to use, from free libraries (YouTube Audio Library, Pixabay) or a paid one they already have. Never require a paid tool. set `"music": "<exact file name>"` and list real hits/whooshes/rumbles in `"sfxFiles": [{"file": "<exact file name>", "at": 0.05, "db": -11, "fade": 2}]` (db: hook hit −11, chapter hit −13, whoosh −19, rumble bed −22). Use them sparingly: the hook, chapter cards, big map flights, the end card. Add `"muteSynth": ["hit"]` when real hits replace the built-in ones. The user keeps the files anywhere in their folder with their original names.
- Sound is automatic: every animation gets its own soft sound (paper, pen, typewriter, stamp, highlighter, flip), ~15 dB under the voice, ducked while the voice talks. Music (optional, user's file) sits ~27 dB under and ducks harder; with no music a very soft ambience plays (set `"drone": false` to turn it off). The voice is never turned down. To make effects louder or softer for the whole video change `sfxDb` (−12 louder, −18 softer); music `musicDb`.
