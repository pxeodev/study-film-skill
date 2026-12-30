# Study Film

A Claude Code skill that makes a short narrated video from a coding session and cuts anything it can't back up.

<table>
<tr>
<td width="50%">
<a href="https://cdn.jsdelivr.net/gh/pxeodev/study-film-skill@main/examples/btc-after-extreme-fear.mp4"><img src="examples/btc-after-extreme-fear.png" alt="Still from the film: 90 days after extreme fear, the median BTC move was +13.4%. Click to play."></a>
<br>A short film testing whether extreme fear signals BTC bottoms.
</td>
<td width="50%">

### <del>"That looks like an edge."</del>

After extreme fear, BTC's typical 90-day move was +13.4%. But 11 random days match that about 1 time in 4. A reviewer asked for history only, so the line was cut.

[Read the study on shumi.ai](https://shumi.ai/studies/btc-after-extreme-fear)

Film from December 20, 2026, made with an earlier version of this workflow. The study updates daily.
</td>
</tr>
</table>

## Install

```bash
git clone https://github.com/pxeodev/study-film-skill ~/.claude/skills/study-film
```

## Use

> Make a film from this session.

Claude finds the interesting moments so you can pick one, then builds the video with your voice recording or text-to-speech service.

Needs `ffmpeg`, Python 3.9+, Node 22+ and Chrome. For the voice, [ElevenLabs](https://try.elevenlabs.io/ots0dbiulx3y) works well (referral link).

Agents: the full process is in [SKILL.md](SKILL.md).

MIT
