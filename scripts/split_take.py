#!/usr/bin/env python3
"""Split one continuous narration take into one clip per line: clips/n01.wav, n02.wav, ...

    split_take.py take.mp3 narration.txt [clips] [--noise -35] [--min-pause 0.18]

Record the whole script in one take, because line-by-line takes reset the delivery every time.
Each cut goes to the pause nearest to where that line should end, judged by its share of the
characters. That is an estimate: transcribe every clip and compare it with its line.
"""
import argparse, pathlib, re, subprocess, sys

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("take"); p.add_argument("script"); p.add_argument("out", nargs="?", default="clips")
p.add_argument("--noise", type=float, default=-35, help="silence threshold in dB")
p.add_argument("--min-pause", type=float, default=0.18, help="shortest pause in seconds")
a = p.parse_args()

out = pathlib.Path(a.out)
if list(out.glob("n[0-9][0-9].*")):
    sys.exit(f"{out}/ already holds clips. Move them or name another folder.")
lines = [l.strip() for l in open(a.script, encoding="utf-8") if l.strip()]
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.take]))
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.take, "-af", f"silencedetect=noise={a.noise}dB:d={a.min_pause}", "-f", "null", "-"],
                     capture_output=True, text=True, check=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
pauses = [(max(0.0, s), e) for s, e in zip(starts, ends + [total])]
first = pauses[0][1] if pauses and pauses[0][0] < 0.05 else 0.0
last = pauses[-1][0] if pauses and pauses[-1][1] > total - 0.05 else total
inner = [(s, e) for s, e in pauses if s > first and e < last]
if len(inner) < len(lines) - 1:
    sys.exit(f"{len(lines)} lines need {len(lines) - 1} pauses, found {len(inner)}. Try a higher --noise or a lower --min-pause.")

# Choose len(lines)-1 pauses, in order, with the smallest total distance from the expected ends.
chars, seen, want = sum(map(len, lines)), 0, []
for l in lines[:-1]:
    seen += len(l)
    want.append(first + (last - first) * seen / chars)
best = [(0.0, [])] + [None] * len(want)
for k, (s, e) in enumerate(inner):
    for j in range(min(len(want), k + 1), 0, -1):
        if best[j - 1] is not None:
            cost = best[j - 1][0] + abs((s + e) / 2 - want[j - 1])
            if best[j] is None or cost < best[j][0]:
                best[j] = (cost, best[j - 1][1] + [k])
cuts = [inner[k] for k in best[-1][1]]

out.mkdir(parents=True, exist_ok=True)
begin = [first] + [e for _, e in cuts]
finish = [s for s, _ in cuts] + [last]
for i, (b, f, l) in enumerate(zip(begin, finish, lines), 1):
    b, f = max(0.0, b - 0.03), min(total, f + 0.08)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.take, "-ss", f"{b:.3f}", "-to", f"{f:.3f}",
                    "-ar", "48000", str(out / f"n{i:02d}.wav")], check=True)
    print(f"n{i:02d}  {b:7.2f}s to {f:7.2f}s  {l[:60]}")
print("\nNow transcribe each clip and compare it with its line.")
