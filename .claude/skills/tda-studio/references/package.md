# STAGE 9: PACKAGING (thumbnail, title, description, tags)

## 1. Titles (3 options, mark one ⭐)
- Use the title formulas from references/ideas.md §3, built on THIS video's famous name + angle.
- 45–70 characters. Famous name in the first 5 words. A real number or a question when it fits.
- The title promises exactly what the video pays off. No "SHOCKING", no ALL CAPS words, no emojis.
- The three options use three different formulas. Write why the ⭐ one wins in one line.

## 2. Thumbnail (2 options, rendered by the engine)
How the viral documentary thumbnails are built (studied Dec 2026): ONE strong real image (a face, the famous object or a map with a red route), a **heavy condensed headline in white boxes with ONE red word**, sometimes a small dark sub-line ("WHAT HISTORY LEFT OUT · 1777–1783"), and one pointer: a red hand-drawn circle on a face, a red arrow, or a yellow box. The headline is NOT the title: it adds the tension the title doesn't say, in 2–5 words per line, max 2 lines.

Pick 2 of these 4 layouts (different from the user's last video):
1. **Map + portrait**: map with a red route/fill on the left, the main person on the right, headline bottom left.
2. **Circle the face**: one photo or painting, a red circle around the person who matters, headline bottom left.
3. **Split + band**: two images side by side (the place/event | the person), a white band at the bottom with black text and one red word.
4. **Big word**: one giant word at the top (the famous name, serif or bold), a painting or photo, plus a yellow box or red arrow on the key detail. No other text.

Spec (`project.json` → `"thumbnail"`; all positions in 1920×1080 pixels; `*word*` = red):
```json
"thumbnail": {
  "img": "05_painting.jpg", "grade": "none", "focus": [0.5, 0.35],
  "img2": "06_portrait.jpg", "grade2": "bw", "focus2": [0.5, 0.35],
  "map": {"center": [14, 47.5], "span": 26, "fills": [...], "routes": [{"coords": [[lon,lat],[lon,lat]], "at": 0, "dur": 0.1, "width": 9}], "points": [...]},
  "portrait": {"img": "06_portrait.jpg", "side": "right", "width": 860, "focus": [0.5, 0.3], "grade": "none"},
  "headline": {"lines": ["5,900 SURRENDERED", "FEW CAME *HOME*"], "sub": "What history left out · 1777–1783", "size": 150, "pos": "bottom-left", "style": "box"},
  "bigword": {"text": "VATICAN", "font": "serif", "size": 280, "y": 30},
  "marks": [{"type": "circle", "x": 1420, "y": 330, "rx": 190, "ry": 215},
            {"type": "arrow", "from": [1500, 720], "to": [1080, 720], "size": 80},
            {"type": "box", "x": 620, "y": 560, "w": 420, "h": 330, "color": "gold"},
            {"type": "label", "text": "250,000 YEARS AGO", "x": 40, "y": 40}]
}
```
Use only the keys a layout needs (map OR img OR img + img2; portrait optional). `headline.style`: `box` (white boxes, default) or `band` (white band across the bottom, for the split layout).

Make it, LOOK at it, fix positions, repeat:
`node engine/node_render.js thumb project.json --images images --out thumb_A.jpg`
Rules: never put text or an arrow over a face; the circle sits exactly on the face (render, look, move it); the headline must be readable at phone size (shrink the image to 320 px wide and check); only true claims; no fake view counts or logos. Show both options, the user picks, keep the pick in project.json (the Render file's **Save thumbnail** button then makes it at 1920×1080).

## 3. Description
```
<2 lines: the hook question + what the viewer will learn. No spoilers of the answer.>

<CHAPTERS, from the chapter scenes' start times, the first one at 0:00>
0:00 <Intro title>
1:12 <Chapter one title>
...

Sources:
- <source title>: <link>
...

Images: <author / archive, license> for each CC BY image; "Public domain" archives listed once.
Narration: <the user's voice, or "AI voice" if a voice tool was used>.

<2-3 hashtags>
```
Timestamps: mm:ss of each chapter scene's `start`. At least 3 chapters, each at least 10 s apart (YouTube's rule).

## 4. Tags (12–15)
The famous name, the event, the year, the place, the people, the angle as people search it ("what happened to …", "why didn't …"), "history documentary", the era ("ww2 history", "18th century"), and 2–3 close topics.

## 5. Pinned comment
The ending's question, in one line, plus one detail that didn't fit in the video (true and sourced).

## 6. Upload checklist (give it to the user)
1. Upload the MP4, add the thumbnail, title, description, tags.
2. "Altered or synthetic content": answer honestly (an AI narrator voice of a real-sounding person may need Yes; archive images and code-made maps don't).
3. Add an end screen to their best related video.
4. Same upload time every week. One documentary a week beats three rushed ones.
