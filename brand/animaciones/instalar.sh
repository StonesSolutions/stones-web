#!/usr/bin/env bash
# Prepara el motor de las animaciones de Stones. Una vez por sesion o computadora; se puede repetir sin riesgo.
#   bash instalar.sh          piezas rapidas (dato, pasos, ruta, capas) y la imagen de los reels
#   bash instalar.sh --voz    ademas la voz en espanol (Kokoro) y los tiempos por palabra (Parakeet v3, multilingue): ~1 GB de modelos
# El motor es claude-animation-skills de Artem Novitckii (MIT), fijado a la version con la que se probaron estas piezas.
# Se baja a ./motor/ (o usa el que indique ANIM_KIT). Necesita git, Node 18+, Python 3.9+ (3.10 a 3.13 para la voz), ffmpeg y un Chrome.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO=https://github.com/artemnovitckii/claude-animation-skills.git
VERSION=e225238a715e5533c0c8f1579eb159a2b849760a
di() { printf '\033[1m%s\033[0m\n' "$*"; }
for c in git node npm python3 ffmpeg; do command -v "$c" >/dev/null || { echo "falta $c"; exit 1; }; done

KIT="${ANIM_KIT:-}"
if [ -z "$KIT" ]; then
  for c in "$AQUI/motor/claude-animation-skills/kit" /home/claude/ext/claude-animation-skills/kit; do
    [ -f "$c/anim.py" ] && { KIT="$c"; break; }
  done
fi
if [ -z "$KIT" ]; then
  di "bajando el motor (claude-animation-skills @ ${VERSION:0:7})"
  mkdir -p "$AQUI/motor"
  git clone -q "$REPO" "$AQUI/motor/claude-animation-skills"
  git -C "$AQUI/motor/claude-animation-skills" -c advice.detachedHead=false checkout -q "$VERSION"
  KIT="$AQUI/motor/claude-animation-skills/kit"
fi
KIT="$(cd "$KIT" && pwd)"

if [ ! -d "$KIT/node_modules/three" ] || [ ! -d "$KIT/node_modules/playwright" ]; then
  di "instalando three.js y Playwright (sin bajar su navegador: se usa el Chrome instalado)"
  (cd "$KIT" && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --silent --no-audit --no-fund)
fi
if [ ! -s "$KIT/vendor/gsap.min.js" ]; then
  di "GSAP 3.12.5"
  mkdir -p "$KIT/vendor"; T="$(mktemp -d)"
  curl -fsL -m 30 -o "$T/gsap.min.js" https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js \
    || { (cd "$T" && npm pack --silent gsap@3.12.5 >/dev/null && tar xzf gsap-3.12.5.tgz && cp package/dist/gsap.min.js gsap.min.js); }   # cdnjs bloqueado: sale del paquete de npm
  cp "$T/gsap.min.js" "$KIT/vendor/gsap.min.js"; rm -rf "$T"
fi

CHROME="${CHROME:-}"
for c in /usr/bin/google-chrome /usr/bin/chromium /usr/bin/chromium-browser "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; do
  [ -z "$CHROME" ] && [ -x "$c" ] && CHROME="$c"
done
if [ -n "$CHROME" ]; then
  HYPERFRAMES_BROWSER_PATH="$CHROME" npx --yes hyperframes@0.8.34 telemetry disable >/dev/null 2>&1 || true   # tambien deja listo HyperFrames
else
  echo "aviso: no encontre Chrome ni Chromium. Instala uno o define CHROME y HYPERFRAMES_BROWSER_PATH con su ruta."
fi

# los cortos 3D importan three y playwright desde su propia carpeta
for d in "$AQUI"/tresd/*/; do [ -f "$d/render.mjs" ] && ln -sfn "$KIT/node_modules" "${d%/}/node_modules"; done

if [ "${1:-}" = "--voz" ]; then
  M="$KIT/models"; mkdir -p "$M"
  if [ ! -x "$KIT/.venv/bin/python" ]; then
    VPY=""
    for c in python3.13 python3.12 python3.11 python3.10 python3; do
      command -v "$c" >/dev/null && "$c" -c 'import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 13) else 1)' && { VPY="$c"; break; }
    done
    [ -n "$VPY" ] || { echo "la voz necesita Python 3.10 a 3.13"; exit 1; }
    di "entorno de la voz con $($VPY --version)"
    "$VPY" -m venv "$KIT/.venv"
  fi
  "$KIT/.venv/bin/python" -c 'import numpy, scipy, soundfile, kokoro_onnx, sherpa_onnx' 2>/dev/null \
    || "$KIT/.venv/bin/python" -m pip install -q --timeout 30 --retries 5 numpy scipy soundfile kokoro-onnx sherpa-onnx
  baja() { [ -s "$1" ] || { di "bajando $(basename "$1")"; curl -fL --retry 3 --connect-timeout 20 -o "$1.part" "$2" && mv "$1.part" "$1"; }; }
  K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
  baja "$M/kokoro-v1.0.onnx" "$K/kokoro-v1.0.onnx"
  baja "$M/voices-v1.0.bin" "$K/voices-v1.0.bin"
  P=sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8          # v3 entiende espanol; el v2 que instala el paquete original es solo ingles
  if [ ! -s "$M/$P/encoder.int8.onnx" ]; then
    baja "$M/$P.tar.bz2" "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$P.tar.bz2"
    tar xjf "$M/$P.tar.bz2" -C "$M" && rm -f "$M/$P.tar.bz2"
  fi
  for viejo in "$M"/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2*; do [ -d "$viejo" ] && mv "$viejo" "$M/ingles-$(basename "$viejo" | sed 's/sherpa-onnx-nemo-//')"; done
fi

di "listo"
echo "motor:  $KIT"
echo "chrome: ${CHROME:-(no encontrado)}"
[ -x "$KIT/.venv/bin/python" ] && [ -d "$KIT/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8" ] && echo "voz:    lista (Kokoro em_alex + Parakeet v3)" || echo "voz:    sin instalar (bash instalar.sh --voz)"
