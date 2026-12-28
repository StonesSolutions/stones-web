#!/usr/bin/env bash
# Turnos de filmación: máximo 3 filmaciones a la vez en la misma máquina
# (con más, el sistema mata navegadores por falta de memoria).
# Uso, desde la carpeta de la pieza:   nohup bash <ruta>/filmar.sh > film.log 2>&1 &
# Espera su turno y corre  python3 reel.py film  (los argumentos extra se pasan tal cual).
while true; do
  for n in 1 2 3; do
    exec 9>"/tmp/stones_filmar_turno$n.lock"
    if flock -n 9; then
      echo "turno $n · $(date +%H:%M:%S)"
      nice -n 5 python3 reel.py film "$@"; rc=$?
      echo "fin rc=$rc · $(date +%H:%M:%S)"; exit $rc
    fi
    exec 9>&-
  done
  sleep 15
done
