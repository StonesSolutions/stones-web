# Animaciones de Stones / PUNTA DE LANZA

Piezas verticales (1080×1920, 30 fps, sin sonido) hechas en código, con la identidad de Stones Business Group:
jade #036D4C, oro #D5B84F, plata #A4A4A4, Poppins, cabecera de PUNTA DE LANZA y firma de Stones.

Motor y plantillas de origen: [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills)
de Artem Novitckii, licencia MIT (copia en `LICENSE-claude-animation-skills.txt`). Aquí solo viven las adaptaciones.

| Pieza | Sale de | Qué hace | Tiempo de render |
|---|---|---|---|
| `dato/` | `/graph` | Una línea o escalera se dibuja y un número cuenta con ella. Admite eje que no empieza en cero (con sus valores rotulados), nota y fuente. | ~15 s |
| `pasos/` | `/minimalistic-graphics` | Escalones de línea fina, un punto dorado los sube y remata la segunda frase. | ~20 s |
| `ruta/` | `/map-route` | Ciudad 3D clara; la ruta se dibuja, cae el pin y la cámara se abre. Textos en español. | ~2 min |

## Uso

```bash
git clone --depth 1 https://github.com/artemnovitckii/claude-animation-skills.git
cd claude-animation-skills/kit && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install   # three.js
mkdir -p vendor && npm pack gsap@3.12.5 && tar xzf gsap-3.12.5.tgz && cp package/dist/gsap.min.js vendor/
export ANIM_KIT=/ruta/a/claude-animation-skills/kit
export HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome      # cualquier Chrome instalado
python3 dato/build.py muestras/jornada-40-horas.dato.json            # video + hoja de contacto
python3 pasos/build.py muestras/step-by-step.pasos.json --snap 5.0   # solo un cuadro, para revisar
```

Campos comunes de la ficha: `seccion`, `tema` (`jade`, `negro`, `marfil`), `firma`, `url`, `hold`, `out`.
`ruta/template.html` se genera con `python3 ruta/adaptar.py` a partir de la plantilla original.
Versión 4:5 para feed: `ffmpeg -i pieza.mp4 -vf crop=1080:1350:0:190 -c:v libx264 -crf 18 -pix_fmt yuv420p pieza.4x5.mp4`.

## Reglas

- Solo datos reales y con fuente a la vista. Si un recorrido o una curva es de ejemplo, la pieza lo dice.
- La metodología se escribe «STEP BY STEP»; el blog, «PUNTA DE LANZA».
- El logotipo no se recolorea por partes: `pdl_linea_claro` sobre fondo oscuro, `pdl_linea_jade` sobre claro.
