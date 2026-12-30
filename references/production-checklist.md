# Production checklist

Work down the list. Do not start a section until the one above it is done.

## 1. Story

- [ ] The user picked the moment
- [ ] The start, the turn and the end are written down
- [ ] A stranger would find it interesting, and you can say why in one sentence

## 2. Ledger

- [ ] Every number, date and reason in the script has a row with a source you opened today
- [ ] Every "because", "so" and "by design" has a row too
- [ ] Every number the story depends on was recomputed by separate code
- [ ] Every number that applies to one setup or one date range says so
- [ ] Live figures were pulled again after the last script change
- [ ] Unsupported claims were cut or shown as unknown, not softened

## 3. Script

- [ ] `narration.txt` and `captions.txt` have the same number of lines, one per scene
- [ ] Numbers are spoken words in the first and figures in the second
- [ ] Read aloud, no line gets the answer "so what?"
- [ ] The wording was approved before any paid voice or video job

## 4. Voice

- [ ] One continuous take, split at the pauses
- [ ] Every clip was transcribed and matches its line
- [ ] The cadence report has no unexplained flag

## 5. Picture

- [ ] One focal point at a time; earlier elements leave when the next one arrives
- [ ] No caption repeats words that are already on screen
- [ ] Chart data is written by a script from the source file
- [ ] One frame per scene checked by eye (`capture.mjs --spot`), at full size and at phone size
- [ ] Watched once from start to finish in review mode, with sound

## 6. Review

- [ ] Every ledger source opened again and compared with the finished film
- [ ] No scene contradicts another scene
- [ ] A reviewer who has not seen the work watched it and said what they think happened
- [ ] No reviewer note removed part of the story without the author's agreement

## 7. Export

- [ ] `mux.sh` accepted the frame count
- [ ] The final MP4 was played from start to finish
- [ ] Thumbnail reads at 320x180; a vertical film has its own cover
- [ ] Pack: MP4, `captions.srt`, `captions.vtt`, thumbnail, title, short description, 5 to 8 tags

## 8. Privacy

- [ ] Every frame and every caption checked for the items in the skill's privacy section
- [ ] Title, description, thumbnail and file metadata checked too
- [ ] The author approved the upload
