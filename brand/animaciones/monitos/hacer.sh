#!/usr/bin/env bash
# Arma un reel de monitos de principio a fin: voz -> tiempos por palabra -> musica y efectos -> imagen -> <reel>/<nombre>.mp4
#   hacer.sh <carpeta-del-reel> [conservar | kokoro | ruta/a/mi-voz.m4a] [voz] [velocidad]
#   SOLO_VOZ=1 hacer.sh <reel> kokoro    solo la voz y los tiempos por palabra (primer paso de un reel nuevo)
#   SOLO_AUDIO=1 hacer.sh <reel>         remezcla el sonido sin volver a dibujar
# Adaptado de engine/make.sh de claude-animation-skills (Artem Novitckii, MIT): voz y subtitulos en espanol, Chrome del sistema.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$AQUI/../entorno.sh"
ENGINE="$KIT/../skills/stick-figure/engine"
DIR="$(cd "${1:?uso: hacer.sh <carpeta-del-reel> [conservar|kokoro|archivo] [voz] [velocidad]}" && pwd)"
VOZ="${2:-conservar}"; TIMBRE="${3:-em_alex}"; VEL="${4:-1.0}"
WORKERS="${WORKERS:-2}"
con_voz
NAME="$(basename "$DIR")"
cd "$DIR"; mkdir -p audio

echo "== voz: $VOZ"
case "$VOZ" in
  conservar) [ -f audio/vo.wav ] || { "$PY" "$AQUI/tools/voz_es.py" "$TIMBRE" "$VEL"; cp audio/vo_kokoro.wav audio/vo.wav; } ;;
  kokoro)    "$PY" "$AQUI/tools/voz_es.py" "$TIMBRE" "$VEL"; cp audio/vo_kokoro.wav audio/vo.wav ;;
  *)         ffmpeg -v error -y -i "$VOZ" -ac 1 -ar 44100 audio/vo.wav ;;
esac
ffmpeg -v error -y -i audio/vo.wav -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse" audio/vo_trim.wav && mv audio/vo_trim.wav audio/vo.wav

echo "== tiempos por palabra"
"$PY" "$ENGINE/tools/align.py" audio/vo.wav
if [ "${SOLO_VOZ:-0}" = "1" ]; then      # reel nuevo: primero la voz y sus tiempos; con ellos se escriben web/shots.js y audio.py
  python3 -c "
import json
for w in json.load(open('audio/words_new.json')): print(f\"{w['w']}@{w['s']:.2f}\", end=chr(10) if w['w'][-1] in '.?!' else ' ')
print()"
  echo "voz: $(ffprobe -v error -show_entries format=duration -of csv=p=0 audio/vo.wav) s"; exit 0
fi

echo "== musica y efectos"
"$PY" audio.py

if [ "${SOLO_AUDIO:-0}" != "1" ] || [ ! -f silent.mp4 ]; then
  echo "== dibujando los planos con $WORKERS procesos"
  rm -rf seg; mkdir -p seg
  N=$(grep -c "SHOTS.push" web/shots.js)
  pids=()
  for ((w = 0; w < WORKERS; w++)); do
    ids=""; for ((i = w; i < N; i += WORKERS)); do ids="${ids:+$ids,}$i"; done
    [ -n "$ids" ] && { node "$AQUI/tools/render.js" segments "$ids" > "seg/log$w.txt" 2>&1 & pids+=($!); }
  done
  for p in "${pids[@]}"; do wait "$p"; done
  [ "$(ls seg/shot_??.mp4 | wc -l)" -eq "$N" ] || { echo "fallo un plano: ver $DIR/seg/log*.txt"; exit 1; }
  for f in seg/shot_??.mp4; do echo "file '$PWD/$f'"; done > seg/list.txt
  ffmpeg -v error -y -f concat -safe 0 -i seg/list.txt -c copy silent.mp4
fi

echo "== mezcla final"
ffmpeg -v error -y -i silent.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy \
  -af "alimiter=limit=0.8:attack=2:release=60,loudnorm=I=-14:TP=-1.5:LRA=9" \
  -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$NAME.part.mp4"
mv "$NAME.part.mp4" "$NAME.mp4"
echo "listo: $DIR/$NAME.mp4"
