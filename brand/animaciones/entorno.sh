# Se carga con «source» desde los hacer.sh: encuentra el motor, el Python de la voz y el Chrome.
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KIT="${ANIM_KIT:-}"
if [ -z "$KIT" ]; then
  for c in "$RAIZ/motor/claude-animation-skills/kit" /home/claude/ext/claude-animation-skills/kit; do
    [ -f "$c/anim.py" ] && { KIT="$(cd "$c" && pwd)"; break; }
  done
fi
[ -n "$KIT" ] && [ -f "$KIT/anim.py" ] || { echo "no encuentro el motor: corre primero  bash $RAIZ/instalar.sh"; exit 1; }
PY="$KIT/.venv/bin/python"
if [ -z "${CHROME:-}" ]; then
  for c in /usr/bin/google-chrome /usr/bin/chromium /usr/bin/chromium-browser "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; do
    [ -x "$c" ] && { CHROME="$c"; break; }
  done
fi
export ANIM_KIT="$KIT" NODE_PATH="$KIT/node_modules" CHROME="${CHROME:-}"
con_voz() { [ -x "$PY" ] || { echo "falta la voz: bash $RAIZ/instalar.sh --voz"; exit 1; }; }
