# STAGE 4: THE SCRIPT (max retention, 0 AI slop)

Measured on the viral channels: narration 150–160 words a minute, sentences of 10–14 words, a named chapter every 3–5 minutes, the opening question paid off in the last minute. Write like a calm storyteller who knows something the viewer doesn't.

## 1. Before writing
Build the outline first and show it as a short table: chapter | title | the question it opens | the question it answers | minutes | words. Get a quick `ok`, then write.

## 2. The hook (first 60–75 seconds): 5 beats, always in this order
1. **The known fact (0–10 s).** One concrete sentence with a date, a place or a famous name. Example shape: "In 1943, Hitler's army took Rome."
2. **The flip (10–20 s).** "But…" and the part nobody tells: "But it never entered the smallest country inside it."
3. **Proof (20–45 s).** A real document line, a number, or a scale comparison the viewer can picture. Real and sourced only.
4. **The question + an open loop (45–70 s).** Ask the question the whole video answers. Plant one detail to come back to: "Remember that letter. We'll need it."
5. **The start line.** "To understand why, we have to go back to …" then Chapter one.
Never open with: "In today's video", "Have you ever wondered", "What if I told you", a greeting, a riddle, or the channel name. The first sentence must be understandable with no context.

**Rotate the opener type** (the Doc Pass tracks it, never the same twice in a row): known fact + "but" · "Imagine…" + scale · "This is X right now" · an exact moment (date + time) · a voiced real quote · "Look closely at this…".

## 3. The body
- **Chapters:** "Chapter one. <Title>." spoken at each start. Titles are short and intriguing (2–5 words), not labels ("The Promise in Writing", not "Background").
- **Each chapter** answers the last question and opens a new one in its first 2–3 sentences.
- **Re-hooks** every 60–90 seconds: "Here's the part most versions skip." · "And that's where it gets strange." · "Hold on to that, because it matters later." · "Here's the problem." (rotate; each at most twice).
- **Callbacks:** plant 2–3 details early and pay each one off later ("Remember that radio?").
- **Mid-video peak:** the strangest fact or biggest turn sits around the middle, introduced as "the strangest chapter of all" or similar.
- **Show, then tell:** every sentence must be something we can SHOW (a place, a person, a document, a map move, a number). If a sentence can't be shown, cut or rewrite it.
- **Numbers:** exact and sourced. Spell them the way they're read ("nineteen fourteen" is read from "1914", that's fine).

## 4. The ending (last 45–60 seconds): pick one, rotate them
1. **Pay the loop + the thesis line:** answer the opening question, then one memorable sentence ("A perfect answer to a question from 1934, asked in 1942.").
2. **The open verdict:** for unsolved stories: "Which do you believe? …" and nothing faked.
3. **The human line:** end on the people: what became of them, one image.
Then ONE question for the comments that follows from the story, and a short subscribe line in the channel's own words. Never a long outro.

## 5. Style rules
- 10–14 words per sentence on average; mix in some 4–6 word sentences for punch. No sentence over 28 words.
- Active voice, past tense for the story, present tense for "what this means".
- One idea per sentence. Plain words a 12-year-old knows, except names and terms (explain a term the first time).
- Max one rhetorical question in a row. Max 2 "Not X. Y." constructions per video.
- No em dashes in the narration (use a period or a comma). No semicolons.

## 6. SLOP BAN LIST (never in the narration)
delve, tapestry, testament, unravel, shrouded, enigma, enigmatic, little did they know, in a world where, buckle up, journey, realm, pivotal, intricate, embark, navigate, nestled, bustling, amidst, captivating, fascinating, intriguing, mysterious figure, forever changed, changed the course of history, the rest is history, a stark reminder, it's important to note, it's worth noting, in conclusion, ultimately, plays a crucial role, serves as, a symbol of, stands as, echoes, legacy lives on, game-changer, at the end of the day, needless to say, sent shockwaves, rocked the world, like never before, one thing is certain.
Also banned: three adjectives in a row, "not just X, but Y", starting 3 sentences in a row with the same word, "dive into".

## 7. Truth rules
- Every fact comes from the facts table (2 sources). Dates, numbers, names exactly as sourced.
- Quotes: only real quotes from a named source, read word for word. Mark them in the script with the source in the notes (not in the narration). Never invent dialogue or thoughts.
- Disputed points are said as disputed ("Some historians think…", "The records don't say").
- Unsolved stays unsolved. No accusations of people who were never charged.

## 8. Deliver the script like this
1. One line: title + length + word count.
2. The narration as plain paragraphs, chapter lines included ("Chapter one. The Promise in Writing."). No timestamps, no brackets, no notes inside it.
3. After it, separately: **Sources** (links), **On-screen documents** (which real lines get the highlighter), **Check before recording** (anything still uncertain).
4. Run the checker and fix until clean before showing:
   `python3 engine/script_check.py script.txt --minutes <target>`
5. `👉 Next: reply ok, or tell me what to change.`

## 9. Length math
Words = minutes × 150 (±5%). The checker prints the estimate. Too long → cut whole weak sentences, never the hook or the ending. Too short → add a real scene the story has (never padding).
