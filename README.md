# stones-web

Recursos estáticos del sitio web de STONES Business Group (www.stones.mx), servidos por jsDelivr.

- `rt/d/` — secuencia renderizada de la sección «Tu negocio en tiempo real» para escritorio (16:9).
- `rt/m/` — la misma secuencia para celular (vertical).
- `frames.json` — esquinas de cada pantalla por cuadro para colocar encima las pantallas HTML en vivo.
- `video/` — video de la portada («Conoce STONES en un minuto») en 1080p para computadora, 540p para celular y su imagen de portada.

Uso (siempre fijado a un commit, para que el CDN guarde los archivos sin caducar):
`https://cdn.jsdelivr.net/gh/StonesSolutions/stones-web@<commit>/rt/d/0000.webp`

Versión publicada en la portada: `a110a9c397f03e1a26d7bad36217e25aa99fbda5`.
