#!/bin/bash
# render.sh [pasta=tokyo-drift]: mistura -> loudnorm -> render HyperFrames -> H.264/AAC. Sufixo -final se existir voz.
set -e
L="$(cd "$(dirname "$0")/.." && pwd)"; N=${1:-tokyo-drift}; cd "$L/$N"
HF="npx --yes hyperframes@0.8.138"; command -v hyperframes >/dev/null && HF=hyperframes   # versao validada: 0.8.138
PY="${PYTHON:-$L/.venv/bin/python}"; [ -x "$PY" ] || PY=python3
"$PY" "$L/_engine/mix.py" $N
mkdir -p audio; ffmpeg -y -loglevel error -i work/mix-raw.wav -af loudnorm=I=-14:TP=-2:LRA=11 -ar 48000 audio/mix.wav
$HF render . --output work/master.mp4 --quality high --fps 30 --quiet >/dev/null
if ls audio/vo/*.wav >/dev/null 2>&1; then B=$(basename $N); OUT=$B-final.mp4; else B=$(basename $N); OUT=$B-preview-sem-voz.mp4; fi
ffmpeg -y -loglevel error -i work/master.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 20 -maxrate 6000k -bufsize 12000k -pix_fmt yuv420p -profile:v high -c:a aac -b:a 128k -ar 48000 -shortest -movflags +faststart "$OUT"
rm -f work/master.mp4 work/mix-raw.wav
echo "$N $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $OUT) -> $OUT"
