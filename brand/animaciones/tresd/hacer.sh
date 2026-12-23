#!/usr/bin/env bash
# Corto 3D de PUNTA DE LANZA, por pasos. Cada paso cabe en un comando corto; «imagen» se repite hasta que diga «imagen completa».
#   hacer.sh <carpeta> voz [conservar|kokoro|mi-voz.m4a] [timbre] [velocidad]   audio/vo.wav + audio/vo.words.json; imprime los tiempos por palabra
#   hacer.sh <carpeta> cuadros 1.0,4.2,9.3     stills/t_*.png (720x1280) para revisar antes de generar el video
#   hacer.sh <carpeta> sonido                  audio/mix.wav (voz + musica + efectos de audio.py)
#   hacer.sh <carpeta> imagen [seg_por_tramo]  seg/tNN.mp4, dos tramos a la vez; retoma los que falten (TRAMOS=4 por llamada)
#   hacer.sh <carpeta> unir [nombre]           <nombre>.mp4 a 1080x1920 con sonido y <nombre>.ligero.mp4 para enviar
# Sin tarjeta grafica cada cuadro tarda 1 a 2.5 s (GL=swiftshader, que es el valor por defecto aqui). Con GPU: GL=gpu.
# Motor: /zach-d-films de claude-animation-skills (Artem Novitckii, MIT).
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$AQUI/../entorno.sh"
DIR="$(cd "${1:?uso: hacer.sh <carpeta> voz|cuadros|sonido|imagen|unir ...}" && pwd)"; PASO="${2:?falta el paso: voz, cuadros, sonido, imagen o unir}"
export GL="${GL:-swiftshader}"
cd "$DIR"; mkdir -p audio
[ -e node_modules ] || ln -sfn "$KIT/node_modules" node_modules
DUR="$(sed -nE 's/^export const DURATION = ([0-9.]+).*/\1/p' src/shots.js | head -1)"

case "$PASO" in
  voz)
    con_voz
    FUENTE="${3:-conservar}"; TIMBRE="${4:-em_alex}"; VEL="${5:-1.0}"
    case "$FUENTE" in
      conservar) [ -f audio/vo.wav ] || { "$PY" "$AQUI/../monitos/tools/voz_es.py" "$TIMBRE" "$VEL"; cp audio/vo_kokoro.wav audio/vo.wav; } ;;
      kokoro)    "$PY" "$AQUI/../monitos/tools/voz_es.py" "$TIMBRE" "$VEL"; cp audio/vo_kokoro.wav audio/vo.wav ;;
      *)         ffmpeg -v error -y -i "$FUENTE" -ac 1 -ar 44100 audio/vo.wav ;;
    esac
    ffmpeg -v error -y -i audio/vo.wav -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse" audio/vo_trim.wav && mv audio/vo_trim.wav audio/vo.wav
    "$PY" "$KIT/words.py" audio/vo.wav script.json
    echo "duracion de la voz: $(ffprobe -v error -show_entries format=duration -of csv=p=0 audio/vo.wav) s  ->  pon CAPTIONS, FIN_VOZ y los tiempos de los planos en src/shots.js"
    ;;
  cuadros)
    rm -rf stills; node render.mjs stills "${3:?tiempos separados por comas}" stills 2>&1 | grep -vE "GL Driver|GroupMarker"
    ;;
  sonido)
    con_voz; "$PY" audio.py
    ;;
  imagen)
    [ -n "$DUR" ] || { echo "no encuentro «export const DURATION = ...» en src/shots.js"; exit 1; }
    TRAMO="${3:-3.6}"; MAX="${TRAMOS:-4}"; mkdir -p seg
    N=$(python3 -c "import math; print(math.ceil(round($DUR / $TRAMO, 6)))")
    hechos=0; pids=()
    for ((i = 0; i < N; i++)); do
      f=$(printf 'seg/t%02d.mp4' "$i"); [ -s "$f" ] && continue
      [ "$hechos" -ge "$MAX" ] && break
      a=$(python3 -c "print(round($i * $TRAMO, 3))"); b=$(python3 -c "print(round(min(($i + 1) * $TRAMO, $DUR), 3))")
      ( node render.mjs video "${f%.mp4}.part.mp4" 30 "$a" "$b" > "${f%.mp4}.log" 2>&1 && mv "${f%.mp4}.part.mp4" "$f" ) & pids+=($!)
      hechos=$((hechos + 1))
      if [ "${#pids[@]}" -ge 2 ]; then for p in "${pids[@]}"; do wait "$p" || true; done; pids=(); fi
    done
    for p in "${pids[@]:-}"; do [ -n "$p" ] && { wait "$p" || true; }; done
    faltan=0; for ((i = 0; i < N; i++)); do [ -s "$(printf 'seg/t%02d.mp4' "$i")" ] || faltan=$((faltan + 1)); done
    [ "$faltan" -eq 0 ] && echo "imagen completa: $N tramos" || echo "faltan $faltan de $N tramos: repite el paso «imagen» (si uno falla siempre, ver seg/tNN.log)"
    ;;
  unir)
    NOMBRE="${3:-$(basename "$DIR")}"
    ls seg/t??.mp4 >/dev/null; for f in seg/t??.mp4; do echo "file '$PWD/$f'"; done > seg/lista.txt
    ffmpeg -v error -y -f concat -safe 0 -i seg/lista.txt -c copy seg/mudo.mp4
    SON=audio/mix.wav; [ -f "$SON" ] || SON=audio/vo.wav
    ffmpeg -v error -y -i seg/mudo.mp4 -i "$SON" -map 0:v -map 1:a -vf scale=1080:1920:flags=lanczos -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p \
      -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -movflags +faststart -shortest "$NOMBRE.part.mp4" && mv "$NOMBRE.part.mp4" "$NOMBRE.mp4"
    ffmpeg -v error -y -i "$NOMBRE.mp4" -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -c:a copy -movflags +faststart "$NOMBRE.ligero.part.mp4" && mv "$NOMBRE.ligero.part.mp4" "$NOMBRE.ligero.mp4"
    echo "listo: $DIR/$NOMBRE.mp4 y $NOMBRE.ligero.mp4 ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$NOMBRE.mp4") s)"
    ;;
  *) echo "paso desconocido: $PASO"; exit 1 ;;
esac
