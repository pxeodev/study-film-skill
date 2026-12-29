#!/usr/bin/env bash
# Put a quiet music bed under the narration. The bed drops further while the voice speaks.
#   mix_bed.sh narration.m4a bed.mp3 mix.m4a [bed_lufs=-31]
set -euo pipefail
[ $# -ge 3 ] || { sed -n '2,3p' "$0"; exit 2; }
voice=$1 bed=$2 out=$3 lufs=${4:--31}
len=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$voice")
fade=$(awk "BEGIN{print ($len > 2.5) ? $len - 2.5 : 0}")
ffmpeg -v error -y -i "$voice" -stream_loop -1 -i "$bed" -filter_complex "
  [1:a]atrim=0:$len,loudnorm=I=$lufs:TP=-8,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=1,afade=t=out:st=$fade:d=2.5[bed];
  [0:a]aresample=48000,aformat=channel_layouts=stereo,asplit[key][voice];
  [bed][key]sidechaincompress=threshold=0.03:ratio=4:attack=40:release=700[ducked];
  [voice][ducked]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]" \
  -map '[out]' -t "$len" -ac 2 -c:a aac -b:a 192k "$out"
echo "wrote $out"
