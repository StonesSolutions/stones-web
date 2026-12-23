# Animaciones de Stones / PUNTA DE LANZA

Piezas verticales (1080×1920, 30 fps) hechas en código, con la identidad de Stones Business Group:
jade #036D4C, oro #D5B84F, plata #A4A4A4, Poppins, cabecera de PUNTA DE LANZA y firma de Stones.

Motor y plantillas de origen: [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills)
de Artem Novitckii, licencia MIT (copia en `LICENSE-claude-animation-skills.txt`). Aquí viven las adaptaciones;
`instalar.sh` baja el motor en la versión con la que se probaron (`e225238`, 14 dic 2026).

| Pieza | Sale de | Qué hace | Tarda* |
|---|---|---|---|
| `dato/` | `/graph` | Una línea o escalera se dibuja y un número cuenta con ella. Eje que puede no empezar en cero (rotulado), nota y fuente. | ~15 s |
| `pasos/` | `/minimalistic-graphics` | Escalones de línea fina; un punto dorado los sube y remata la frase. | ~20 s |
| `ruta/` | `/map-route` | Ciudad 3D clara; la ruta se dibuja, cae el pin y la cámara se abre. Textos en español. | ~2 min |
| `capas/` | `/breakdown` | Seis placas 3D que se separan capa por capa, cada una con su rótulo. | ~1.5 min |
| `monitos/` | `/stick-figure` | Reel 2D de personajes de palito con voz en español, subtítulos, música y efectos. | ~3.5 min (31 s) |
| `tresd/` | `/zach-d-films` | Corto 3D con personaje, voz en español y subtítulos. | ~5.5 min (14 s) |

\* 2 núcleos, sin tarjeta gráfica. Las cuatro primeras no llevan sonido.

## Uso

```bash
bash instalar.sh            # motor, three.js, Playwright y GSAP; usa el Chrome instalado
bash instalar.sh --voz      # además voz Kokoro en español y tiempos por palabra (Parakeet v3): ~1 GB
python3 dato/build.py muestras/jornada-40-horas.dato.json            # video + hoja de contacto
python3 pasos/build.py muestras/step-by-step.pasos.json --snap 5.0   # solo un cuadro, para revisar
bash monitos/hacer.sh monitos/reportes kokoro                        # reel de monitos completo
bash tresd/hacer.sh tresd/hoja-de-calculo voz kokoro                 # corto 3D, por pasos: voz, cuadros, sonido, imagen, unir
```

Campos comunes de la ficha: `seccion`, `tema` (`jade`, `negro`, `marfil`), `firma`, `url`, `hold`, `out`; los propios de
cada pieza están en el encabezado de su `build.py`. Cómo escribir un reel o un corto: `REELS.md`.
Versión 4:5 para feed: `ffmpeg -i pieza.mp4 -vf crop=1080:1350:0:190 -c:v libx264 -crf 18 -pix_fmt yuv420p pieza.4x5.mp4`.

## Reglas

- Solo datos reales y con fuente a la vista. Si un recorrido o una curva es de ejemplo, la pieza lo dice.
- La metodología se escribe «STEP BY STEP»; el blog, «PUNTA DE LANZA».
- El logotipo no se recolorea por partes: `pdl_linea_claro` sobre fondo oscuro, `pdl_linea_jade` sobre claro.
- La voz de los reels es sintética (Kokoro, `em_alex`); `hacer.sh` también acepta una grabación propia.
