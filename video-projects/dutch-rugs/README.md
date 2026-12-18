# Why the Dutch Put Rugs on Their Tables — viral edit (HyperFrames)

Vertical 1080×1920 edit of the original reel: hook title + rug highlight, animated word-by-word captions,
punch-in zooms on key lines, chapter/title cards, a progress bar, flash cuts, a comment poll and a subscribe end card.

The footage is not in git (too large). To rebuild:

```bash
ffmpeg -i "<original reel>.mp4" -vf "scale=1080:1920:flags=lanczos" -r 30 -g 30 -c:v libx264 -crf 18 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart assets/source.mp4
npx hyperframes check
npx hyperframes render -o renders/dutch-rugs-viral.mp4 --quality delivery
```

`assets/transcript.json` holds the word timings used for `compositions/captions.html`.
