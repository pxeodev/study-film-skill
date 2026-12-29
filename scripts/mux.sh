#!/usr/bin/env bash
# Join seq/ and the audio into an MP4. Refuses missing or outdated frames and outdated audio.
#   mux.sh [film_dir=.] [audio=narration.m4a] [out=film.mp4]
set -euo pipefail
cd "${1:-.}"
audio=${2:-narration.m4a} out=${3:-film.mp4}
read -r want fps < <(python3 -c "import json;t=json.load(open('timing.json'));print(int(t['total']/1000*t['fps']+0.5),t['fps'])")
have=$(find seq -name 'f[0-9]*.png' | wc -l | tr -d ' ')
if [ "$have" -ne "$want" ]; then
  echo "Refusing to join: seq/ has $have frames, timing.json expects $want. Run the capture again." >&2
  exit 1
fi
changed=$(find . \( -path ./seq -o -path ./spot \) -prune -o \( -path ./index.html -o -path ./timing.json -o -name '*.js' -o -name '*.css' \) -newer seq/f000000.png -print)
if [ -n "$changed" ]; then
  echo "Refusing to join: changed after the capture: $changed. Run the capture again." >&2
  exit 1
fi
if [ timing.json -nt "$audio" ]; then
  echo "Refusing to join: $audio is older than timing.json. Build the timing or the mix again." >&2
  exit 1
fi
python3 - "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$audio")" <<'PY'
import json, sys
have, want = float(sys.argv[1]), json.load(open("timing.json"))["total"] / 1000
if abs(have - want) > 0.3:
    sys.exit(f"Refusing to join: the audio lasts {have:.1f}s, timing.json expects {want:.1f}s.")
PY
# Main profile, bt709 tags and 48 kHz stereo play in every player we tried. The defaults did not.
ffmpeg -v error -y -framerate "$fps" -i seq/f%06d.png -i "$audio" -map 0:v -map 1:a \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -profile:v main -level 4.0 -crf 18 -preset slow \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -ar 48000 -ac 2 -b:a 192k -shortest -movflags +faststart "$out"
echo "wrote $out ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")s)"
