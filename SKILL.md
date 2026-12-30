---
name: study-film
description: Turn the interesting part of a coding session, experiment or research result into a short narrated video, with a source for every claim. Produces a claims ledger, a script, an HTML film rendered frame by frame, captions and an MP4, in 16:9 or 9:16. Use when the user says "make a study", "make a film", "create a video from this session", "study film", "/study" or "/film".
---

# Study film

A study film takes the part of a session where something interesting happened and tells it as a short story. The work happens in this order:

1. **Story**: find the moment worth watching.
2. **Ledger**: give every claim a source.
3. **Script**: write what is said and what is shown.
4. **Voice**: record it. The recording sets the timing.
5. **Picture**: build scenes on that timing.
6. **Review**: check against the sources, then against itself, then with fresh eyes.
7. **Export**: render every frame, then join picture and sound.

Steps 1, 2 and 6 decide whether the film is worth making. Do not write scenes before the ledger exists.

`references/production-checklist.md` is the same process as a checklist. Use it before you call a film finished.

## Setup

Needs `ffmpeg`, Python 3.9+, Node 22+ and Chrome or Chromium. There are no packages to install. The template loads its fonts from Google Fonts, so rendering needs an internet connection.

Copy `template/` to a new folder for each film. Keep it somewhere durable, not in a temporary directory. The template is a complete example film with invented figures. Replace all of its content.

```
my-film/
  ledger.md        every claim and its source
  narration.txt    what the voice says, one line per scene
  captions.txt     what the viewer reads, one line per scene
  index.html       the scenes
  clips/           n01.wav, n02.wav, ... one per line
```

In the commands below, `$SKILL` is the folder that holds this file.

## 1. Find the story

Read the whole session and look for the part worth watching. Good or bad does not matter. It has to be interesting to somebody who was not there:

- **A surprise**: something behaved in a way nobody expected.
- **A correction**: the user stopped the AI and changed its direction. Quote the user exactly as typed, if they agree to show it.
- **A discovery**: a number, a cause or a pattern that turned up on the way.
- **A dead end** that taught something.
- **A result**: something that works now and did not before.

Then write four lines:

- **Start**: what was the user trying to do?
- **Turn**: what happened that they did not expect?
- **End**: where did it land? It may be a failure, or still open.
- **Why watch**: what would a stranger tell a friend about it?

Offer the user two or three moments from the session, one sentence each, and let them pick. If nothing stands out, say so. Do not inflate a routine session into a film.

## 2. Build the ledger

Write one row in `ledger.md` for each claim the film will make.

- A source is a `file:line`, a query, a dataset, or a commit. A script, a handoff note or an earlier film is not a source. It only shows where somebody wrote the claim down.
- **Reasons need sources too.** Numbers get checked because they look checkable. Reasons feel obvious and get invented. Search the script for "because", "so", "by design" and "that is why". For each one, read the code or the study that proves it from start to finish.
- **Recompute every number the story depends on** with separate code, not by running the first script again.
- **Write down the scope.** A result for one configuration, one product or one date range must say so on screen.
- **Refresh live figures** each time the script changes. Old drafts and old recordings are snapshots.
- If two sources disagree, find out why. Do not pick the one that suits the story.

A claim without a source is cut, or the film says it is unknown. Do not soften it and keep it.

## 3. Write the script

Write two files with one line per scene:

- `narration.txt` is for the voice. Numbers are words, and difficult names are spelled so the voice says them correctly.
- `captions.txt` is for the eye. Numbers are figures, and names have their real spelling.

Never let spoken spelling reach the screen, the captions or the ledger.

**Every scene moves the story.** Read each line aloud and ask "so what?" If there is no answer, cut the line.

- Open with the surprise or its consequence. Do not open with background.
- Vary the rhythm. A script made only of fragments sounds like a machine imitating brevity.
- Say a number once, in the scene that needs it.
- After three or four scenes of data, give the viewer a turn or a pause.
- Interpretation is required and needs a source like any other claim. Prediction is not allowed.
- End where the session ended, or on what is still unknown. Do not end on a tally or a slogan.

**Write for two viewers.** The voice carries the story for somebody who does not know the field. The screen carries the proof for somebody who does. Put a plain verdict next to a technical figure, for example `n=11, too few to trust`. Do not add a glossary scene. If a term needs one, rewrite the line.

**Mistakes can be the story.** Show what went wrong, how it was noticed and what changed. Do not hide it, and do not stage it. Ask the user before you show a mistake that belongs to them or their team.

Get the user's approval of the wording before you spend money on voice or video.

## 4. Record the voice

Any text-to-speech service works. [ElevenLabs](https://try.elevenlabs.io/ots0dbiulx3y) gives the most natural results for this format. Use a free voice for drafts. Do not trust its timing: two voices read the same line at different speeds.

1. Audition two or three voices on your real lines, not on the service's sample text.
2. Generate the whole script as **one continuous take**. Line-by-line generation resets the delivery at every line.
3. Split the take at its pauses, then transcribe every clip with any speech-to-text tool and compare it with its line. Voices skip words and misread numbers.
4. Build the timing. This also writes the caption files and reports lines that are too fast, too slow or too long.

```bash
$SKILL/scripts/split_take.py take.mp3 narration.txt clips
$SKILL/scripts/build_timing.py .
```

If a line fails the report, change the line first and the voice settings second. Measure the length after any change of speed. On some expressive models, a higher speed setting adds pauses and makes the take longer.

The limits in the report are starting points. When you have a film whose pace you like, measure it and use its numbers.

**Music** is optional. Keep it quiet and without sound effects on every reveal:

```bash
$SKILL/scripts/mix_bed.sh narration.m4a bed.mp3 mix.m4a
```

Use music that you have the right to publish.

## 5. Build the picture

Edit the `SCENES` array in `index.html`. The comment above it explains the fields. Scene lengths come from `timing.js`, so never type a duration.

`render(t)` draws the film at any millisecond and depends on nothing else. Keep it that way: no CSS transitions, no timers, no `Date.now()`, no `Math.random()`. This is what makes the export exact.

**One focal point at a time.** A viewer is not studying a page. Each element arrives when it matters and leaves when the next one arrives. Use `out` and `slot` for this. A terminal, a list or a chart may build up line by line, because it is one element.

- One idea per scene. If a line takes more than two seconds to read, split it.
- If the scene already shows the words, set `caption: false`.
- Show the baseline first, let it sit, then show the result.
- A script writes chart data from the source file. Do not type a series by hand.
- Colour carries meaning: one accent, plus failure, warning and success. Set them in `:root`.
- Nothing smaller than 24px on the 1920x1080 stage.

**Review it in a browser.** Open `index.html`. Space plays and pauses with sound, and the arrow keys jump between scenes. Then check one frame per scene:

```bash
$SKILL/scripts/capture.mjs . --spot
$SKILL/scripts/capture.mjs . --at 1200,8000    # exact milliseconds
```

Look at every image in `spot/` yourself before you show the film to anybody. Clipped labels and overflowing text are cheap to fix here.

## 6. Review

Do these in order. The first one finds the expensive errors.

**Against the sources.** Open every source in the ledger again and compare it with the finished film. Do not work from memory or from the ledger text. A film can agree with itself completely and still be wrong.

**Against itself.**
- Numbers, dates, names and rules are the same in every scene.
- No scene contradicts another. Watch the strongest scene most closely, because nobody wants to cut it.
- A sentence about one part of a product is not phrased as a fact about the whole product.
- The title and thumbnail show the main moment, not a side detail.

**With fresh eyes.** Give the film to a person or an agent who has not seen the work. Ask what happened in it, what they did not believe and where they got lost. Fix readability with framing, size and pace. If a note would remove part of the story, ask the author first.

## 7. Export

```bash
$SKILL/scripts/capture.mjs .                   # every frame into seq/
$SKILL/scripts/mux.sh . mix.m4a film.mp4       # or narration.m4a without music
```

After every change to a clip or a line, run `build_timing.py`, `mix_bed.sh` if you use music, and the full capture again, in that order. After a change to the picture only, capture again. `mux.sh` refuses missing frames, frames older than the film's code, and audio that does not match the timing. It does not notice a changed image file. Do not run two captures into the same folder.

Play the MP4 from start to finish before you deliver it.

**Pack**
- `film.mp4`, `captions.srt` and `captions.vtt`
- A thumbnail at 1280x720 with one contrast and few words. Check it at 320x180.
- A short title, a description written for a person, and 5 to 8 tags

Do not upload or post anything unless the user asks for it.

## Vertical films (9:16)

A short is a different cut, not a cropped film. Aim for 30 to 45 seconds, and stay under 60.

- **Start with the verdict**, in the first two seconds. Then explain it.
- Give it its own folder and its own shorter script.
- Stack columns instead of shrinking them, and leave room for labels at the edges.
- Keep everything that matters in the **top 63%** and away from the right edge. The platform covers the rest with its own buttons and text. The template already does this.
- Make a separate 1080x1920 cover with the headline in the upper third.

Open `index.html?vertical` to review it, and add `--vertical` to `capture.mjs`.

## Privacy

A film is a publication. People pause it and read every line. Before export, check each frame, the captions and the upload text for:

- Keys, tokens, environment values, private URLs, internal hostnames and account IDs
- Names, emails, messages or data of customers and colleagues
- Home folder paths, usernames, browser tabs and notifications
- Unreleased features, internal thresholds, prompts, prices and strategy rules
- Names of vendors or partners that are not public
- Branch names, commit hashes and file paths from a **private** repository

Rebuild a terminal as text instead of recording a real screen. Redact with a solid block, not a blur. If you are not sure about an item, leave it out and ask the user.

`ledger.md` often contains private paths. Do not publish it with the film.
