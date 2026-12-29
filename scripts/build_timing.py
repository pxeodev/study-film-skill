#!/usr/bin/env python3
"""Turn narration clips into the film's clock.

    build_timing.py [film_dir] [--clips clips] [--lead 0.4] [--gap 0.4] [--tail 2.5]

Reads   clips/n01.*, n02.*, ...   narration.txt (spoken form)   captions.txt (figures)
Writes  timing.json  timing.js  narration.m4a  captions.srt  captions.vtt
Then prints a cadence report. Run it again after any change to a clip or a line.
"""
import argparse, json, pathlib, subprocess, sys

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("film", nargs="?", default=".")
p.add_argument("--clips", default="clips")
p.add_argument("--lead", type=float, default=0.4, help="silence before the first line")
p.add_argument("--gap", type=float, default=0.4, help="silence after each line")
p.add_argument("--tail", type=float, default=2.5, help="hold on the last scene")
p.add_argument("--fps", type=int, default=30)
p.add_argument("--max-wps", type=float, default=4.2, help="flag a line read faster than this, in words per second")
p.add_argument("--min-wps", type=float, default=2.2, help="flag a line read slower than this")
p.add_argument("--max-scene", type=float, default=11, help="flag a line longer than this, in seconds")
a = p.parse_args()

film = pathlib.Path(a.film)
clips = sorted((film / a.clips).glob("n[0-9][0-9].*"))
def read(name): return [l.strip() for l in open(film / name, encoding="utf-8") if l.strip()]
spoken, shown = read("narration.txt"), read("captions.txt")
if not clips or not len(clips) == len(spoken) == len(shown):
    sys.exit(f"Counts must match: {len(clips)} clips, {len(spoken)} narration lines, {len(shown)} captions.")
def probe(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]))
durs = [probe(c) for c in clips]

scenes, t = [], a.lead
for d, c in zip(durs, shown):
    # The picture changes just before the voice starts.
    scenes.append({"start": round(max(0, t - 0.15) * 1000), "voice": round(t * 1000), "voiceEnd": round((t + d) * 1000), "caption": c})
    t += d + a.gap
scenes[0]["start"] = 0
total = round((t - a.gap + a.tail) * 1000)
for i, s in enumerate(scenes):
    s["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else total
timing = {"total": total, "fps": a.fps, "scenes": scenes}
(film / "timing.json").write_text(json.dumps(timing, indent=1, ensure_ascii=False), encoding="utf-8")
(film / "timing.js").write_text("window.TIMING=" + json.dumps(timing, ensure_ascii=False) + ";\n", encoding="utf-8")

inputs, graph = [], []
for i, (c, s) in enumerate(zip(clips, scenes)):
    inputs += ["-i", str(c)]
    graph.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={s['voice']}:all=1[a{i}]")
graph.append("".join(f"[a{i}]" for i in range(len(clips))) +
             f"amix=inputs={len(clips)}:normalize=0,apad=whole_dur={total / 1000},atrim=0:{total / 1000}[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(graph), "-map", "[out]",
                "-c:a", "aac", "-b:a", "192k", str(film / "narration.m4a")], check=True)

def stamp(ms, sep): return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{sep}{ms % 1000:03d}"
def cues(sep): return "\n".join(f"{i}\n{stamp(s['voice'], sep)} --> {stamp(s['voiceEnd'], sep)}\n{s['caption']}\n" for i, s in enumerate(scenes, 1))
(film / "captions.srt").write_text(cues(","), encoding="utf-8")
(film / "captions.vtt").write_text("WEBVTT\n\n" + cues("."), encoding="utf-8")

print("line   start    voice  words/s")
for i, (s, d, l) in enumerate(zip(scenes, durs, spoken), 1):
    wps = len(l.split()) / d
    flags = [m for hit, m in [(wps > a.max_wps, "FAST"), (wps < a.min_wps, "SLOW"), (d > a.max_scene, "LONG: split it")] if hit]
    print(f"n{i:02d}  {s['voice'] / 1000:6.1f}s  {d:6.2f}s  {wps:5.2f}  {'  '.join(flags)}")
print(f"total {total / 1000:.1f}s, {int(total / 1000 * a.fps + 0.5)} frames at {a.fps} fps")
