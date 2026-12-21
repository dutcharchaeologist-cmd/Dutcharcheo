---
name: tda-retention-reviewer
description: Review a draft documentary script for The Dutch Archaeologist line by line for retention risk before the voice-over is made - the first 30 seconds, open loops, payoff timing, sag zones, repeated rhetoric, unclear names and dates, and claims the source sheet does not support. Use after a first draft of Script-EN.txt exists, or when Jordy says "verbeter het script", "check de retentie", "waar haken kijkers af", or before generating the ElevenLabs voice-over.
---

# TDA Retention Reviewer

The script is the cheapest place to fix retention. This skill reviews a draft as a sceptical first-time viewer from outside the Netherlands who has never heard of the subject, and as an editor who knows the sources. It does not rewrite the whole script; it returns ranked, concrete fixes and an improved draft only of the lines it flags.

## Inputs

1. The draft (`script/Script-EN.txt` of the episode folder).
2. The source sheet (`research/Bronblad.md`) – every factual line must map to a claim number.
3. Title and thumbnail promise if chosen.
4. Speaking pace: measure from a previous real voice-over if available (V2: 1,586 words in 9:31 ≈ 167 wpm); otherwise use 160 wpm.

## Procedure

1. **Timestamp the draft.** Count words per paragraph, convert to time at the measured pace, and write the estimated timecode beside each paragraph.
2. **Run the cliff check (0:00–0:30).**
   - Does the first sentence show a concrete thing (object, act, number) rather than context?
   - Is the title/thumbnail promise confirmed within 15 seconds?
   - Is the central question stated and is it a question the film actually answers?
   - No greeting, channel intro, agenda or generic history lesson.
   - Score the opening line with `python3 ../yt-script/hookscore.py --hook "..."` and report the panel.
3. **Map the loops.** Build a table: question/promise · introduced at · answered at · gap length. Flag every loop left open longer than ~3 minutes without a partial payoff, every loop never closed, and every answer given before its question was felt.
4. **Find sag zones.** Mark any stretch over ~70 seconds without a new fact, choice, reversal, face or document. Mark background blocks that delay the story (explain only what the next decision needs).
5. **Midpoint.** Confirm a deliberate stakes-raise or reversal between 40% and 60% of runtime.
6. **Ear test.** Flag sentences over ~25 words, stacked clauses, two numbers in one sentence, Dutch names without a pronounceable cue on first mention, dates not written to be spoken, and any rhetorical question used more than twice.
7. **Truth test.** Flag every line that is not supported by a numbered claim in the source sheet, that states an estimate as a fact, that invents thought, emotion, dialogue, smell or weather, or that overstates the uncertainty. Retention never outranks accuracy.
8. **Ending.** Confirm callback to an image or object from the opening, one honest line about what remains uncertain, a story-specific comment question and one short subscribe invitation. Flag an abrupt last line.

## Deliverable

Write `research/Retentiereview.md` in the episode folder with:

- Estimated runtime and words per section.
- Hookscore panel for the opening line(s).
- Loop table.
- Ranked fix list (max 12), each: timecode · problem · why viewers leave · concrete replacement line or cut.
- Truth-test flags with claim numbers.

Then apply the fixes the user or the episode workflow accepts and record the change in the episode STATUS.md.

## Do NOT

- Do not add cliffhangers that the film does not pay off.
- Do not trade an uncertain fact for a punchier false one.
- Do not repeat the same "But what happened next?" device.
- Do not lengthen the film beyond ~12 minutes to fix a sag; cut instead.
