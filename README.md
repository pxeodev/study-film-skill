# Study Film

A Claude Code skill that turns a coding session, an experiment or a research result into a short narrated video. Every claim in the film has a source.

<p align="center">
  <img src="https://img.shields.io/badge/Claude_Code-skill-D4A843?style=flat-square" alt="Claude Code skill">
  <img src="https://img.shields.io/badge/output-MP4_16:9_or_9:16-5CB87A?style=flat-square" alt="MP4 output, 16:9 or 9:16">
  <img src="https://img.shields.io/badge/narration-any_voice-9CA3AF?style=flat-square" alt="Works with any voice">
</p>

## Sample film

<table>
<tr>
<td width="50%">
<a href="examples/btc-after-extreme-fear.mp4"><img src="examples/btc-after-extreme-fear.png" alt="Still from the film: 90 days after extreme fear, the median BTC move was +13.4%. Click to play."></a>
<br>A short film testing whether extreme fear signals BTC bottoms.
</td>
<td width="50%">

### <del>"That looks like an edge."</del>

After extreme fear, BTC's typical 90-day move was +13.4%. But 11 random days match that about 1 time in 4, so the line was cut from the film.

[Read the study on shumi.ai](https://shumi.ai/studies/btc-after-extreme-fear)

Made with an earlier version of this workflow.
</td>
</tr>
</table>

## How it works

```
argument → ledger → script → voice → picture → review → MP4
```

1. **Argument.** The skill looks for a claim someone could dispute. Without one, there is no film.
2. **Ledger.** Every number and explanation gets a source before any scene is written. Claims without a source are cut.
3. **Script.** One file for the voice, one for the screen.
4. **Voice.** One continuous take, split at pauses. The recording sets the timing of every scene.
5. **Picture.** One HTML file. You review it in a browser with sound.
6. **Review.** Checked against the sources, then for internal consistency, then by someone who has not seen the work.
7. **Export.** Every frame is rendered separately, so picture and sound cannot drift out of sync.

## Install

```bash
git clone https://github.com/pxeodev/study-film-skill ~/.claude/skills/study-film
```

You need `ffmpeg`, Python 3.9+, Node 22+ and Chrome or Chromium. There are no Python or Node packages to install. Rendering requires an internet connection to load fonts.

Once installed, run `/study-film` or say "make a film from this session" in Claude Code.

## Try the example

The template is a complete 30-second film with placeholder figures. You need one voice recording of `narration.txt`, made with your own microphone, [ElevenLabs](https://try.elevenlabs.io/ots0dbiulx3y) (referral link) or another voice service.

```bash
SKILL=~/.claude/skills/study-film
cp -r $SKILL/template my-film && cd my-film
# save your recording here as take.mp3

$SKILL/scripts/split_take.py take.mp3 narration.txt clips   # one clip per line
$SKILL/scripts/build_timing.py .                            # timing and captions
open index.html                                             # Space plays, arrows jump
$SKILL/scripts/capture.mjs . --spot                         # check one frame per scene
$SKILL/scripts/capture.mjs .                                # render every frame
$SKILL/scripts/mux.sh .                                     # film.mp4
```

On Linux, use `xdg-open` instead of `open`.

## Files

| Path | What it does |
|---|---|
| `SKILL.md` | The process that Claude follows |
| `template/` | The example film: scenes, script, captions and ledger |
| `scripts/split_take.py` | Splits one voice take into one clip per line |
| `scripts/build_timing.py` | Writes timing, captions and a pace report |
| `scripts/capture.mjs` | Renders frames with headless Chrome |
| `scripts/mix_bed.sh` | Mixes quiet background music under the voice |
| `scripts/mux.sh` | Combines frames and audio, and rejects an incomplete or outdated render |
| `references/production-checklist.md` | Checks to run before publishing |

## Customisation

Colours and fonts are in the `:root` block at the top of `template/index.html`. The scenes are in the `SCENES` array in the same file.

For a vertical film, open `index.html?vertical` and pass `--vertical` to `capture.mjs`.

## Privacy

The skill checks frames, captions and upload text for secrets, personal data and internal details before export. It is a checklist, not a guarantee. Watch the film yourself before you publish it.

## Changes since the first version

- Scene lengths come from the recorded voice, not from estimates.
- Frame-by-frame rendering replaces real-time Playwright recording and the `?autoplay` mode.
- The template moved from `references/template.html` to `template/`.
- In-page sound effects were removed because frame-by-frame export cannot record them.

## License

MIT
