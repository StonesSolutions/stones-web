# Semana del 28 de diciembre de 2026 al 3 de enero de 2027: reels y plantillas

Reels verticales animados (1080×1920, 30 cuadros por segundo) de la semana, producidos el 28 de diciembre de 2026, y las dos plantillas con las que se hicieron: **plano a línea** y **papel recortado**.

**Nada está programado ni publicado: falta la autorización de Raúl.** Todos los videos están **mudos**: sin música y sin voz.

| Carpeta | Marca · sección | Gráfica | Duración |
| --- | --- | --- | --- |
| `2026-12-28_pdl_reglas-de-reabastecimiento` | PUNTA DE LANZA · Tip Odoo | Papel recortado | 23.5 s |
| `2026-12-28_stones_el-penthouse` | STONES | Dos versiones: papel recortado y plano a línea | 25.5 s |
| `2026-12-29_pdl_caso-tipo-renta-de-equipo` | PUNTA DE LANZA · Caso de éxito (caso tipo) | Plano a línea | 24.9 s |
| `2026-12-30_pdl_cierre-de-ano-en-odoo` | PUNTA DE LANZA · Fiscal y laboral | Papel recortado | 26.0 s |
| `2026-12-31_pdl_cuanto-tarda-implementar-odoo` | PUNTA DE LANZA · Preguntas frecuentes | Plano a línea | 25.5 s |
| `2026-12-31_stones_recap-2026` | STONES · Recap 2026 | Papel recortado | 32.0 s |
| `2027-01-01_pdl_tres-numeros-para-arrancar-el-ano` | PUNTA DE LANZA · Tips empresariales | Plano a línea | 25.5 s |
| `2027-01-02_pdl_de-tinyerp-a-odoo` | PUNTA DE LANZA · Dato curioso | Papel recortado | 26.6 s |
| `2027-01-02_stones_preguntale-a-tu-odoo` | STONES | Plano a línea | 25.5 s |
| `2027-01-03_pdl_el-spoc` | PUNTA DE LANZA · Consejo del consultor | Plano a línea | 26.7 s |

En cada carpeta:

- `reel-9x16.mp4`: el reel tal como se le mandó a Raúl. «El penthouse» trae dos, `reel-9x16_papel-recortado.mp4` y `reel-9x16_plano-a-linea.mp4`; Raúl no ha elegido cuál sale.
- `portada-9x16.jpg` y `portada-4x5.jpg` (solo PUNTA DE LANZA): la portada en blanco y negro, tomada del arranque del reel.
- `reel.py`: el programa que genera esa pieza. Las fuentes de «El penthouse» son las plantillas.

Los recortes 4:5 de los videos no se subieron por peso; `python3 reel.py film` los vuelve a generar junto con el 9:16.

## Color

- **STONES:** jade y dorado, con marfil.
- **PUNTA DE LANZA:** la portada y el arranque van en blanco y negro (es lo que se ve en la cuadrícula del perfil). Dentro del reel entra la paleta como acento: dorado `#D5B84F` para lo más importante de la pieza, jade (`#0E6A4E` y `#12805E` en superficies, `#1DB888` en líneas finas sobre negro) para lo que ya quedó en orden, y marfil para la letra sobre jade. El problema se cuenta en grises y el color llega con la solución. El logotipo de PUNTA DE LANZA va entero en blanco.

## Datos

- Las cifras del Recap 2026 se leyeron del Odoo de STONES el 24 de diciembre de 2026.
- El caso del martes es un caso tipo, sin datos de un cliente real, y la pieza lo dice.
- Los números de ejemplo (mínimo 3 y máximo 10, las carátulas del viernes) llevan la etiqueta «Ejemplo» en pantalla.
- La historia de TinyERP, OpenERP y Odoo sale de la edición del blog, con fuente en el blog y el foro de ayuda de Odoo.
- El día de la producción no se volvió a comprobar contra una fuente en vivo cómo funcionan en Odoo las reglas de reabastecimiento y la fecha de bloqueo, ni los nombres de las nueve fases de STEP BY STEP (se tomaron de los documentos del proyecto).

## Plantillas

- `plantillas/papel/reel.py`: papel recortado. Capas de papel con sombra, borde irregular y hoja de oro; objetos animados a 12 poses por segundo y cámara multiplano continua.
- `plantillas/plano/reel2.py`: plano a línea, versión larga (25.5 s), la que sirvió de base para la semana. `reel.py` es la versión corta (16.5 s) y `hacer2.py` genera `reel2.py` a partir de ella.

Para hacer una pieza nueva: copia la plantilla de su gráfica a una carpeta propia con el nombre `reel.py` y reescribe los tiempos, el dibujo del mundo, los titulares y la coreografía. Conserva la mecánica de filmación.

```
python3 reel.py snap 0.5,2.9,6.0 a     # cuadros de revisión en rev_a.jpg
python3 reel.py film                   # video 9:16 y su recorte 4:5
python3 reel.py portada                # portadas en blanco y negro (piezas de PUNTA DE LANZA)
```

### Qué necesitan para correr

Las rutas dentro de los programas son las de la sesión donde se produjeron:

- El kit de la skill `animaciones-stones` copiado en `/home/claude/animaciones` (usan `movimiento/camara.py`, `movimiento/letra.js` y `assets/` con Poppins y los logotipos).
- GSAP 3 en `/home/claude/animaciones/movimiento/node_modules` (`npm install gsap` dentro de `movimiento/`).
- `camara_sobre.patch` aplicado a `movimiento/camara.py`: sin él, la filmación falla cuando la página es totalmente opaca, porque la captura llega sin canal alfa.
- Chrome en `/usr/bin/google-chrome`, Playwright para Python, ffmpeg, numpy y OpenCV.

`filmar.sh` reparte turnos para no filmar más de tres piezas a la vez; con más, el sistema mata navegadores por falta de memoria. Una filmación tarda de 3 a 10 minutos en una máquina de 2 núcleos.

### Cómo están hechas

- Las dos: una página HTML con un SVG grande; `window.setT(t)` pone la línea de tiempo de GSAP en el segundo `t`; Python filma con Chrome y ffmpeg. Las coordenadas del mundo son pixeles de pantalla cuando la cámara está en (540, 960) con escala 1. Rejilla de ritmo a 80 pulsos por minuto: pulso de 0.75 s y compás de 3 s.
- Papel: `capa()` da a cada pieza su sombra y su borde irregular (filtros `corte` y `corte2`); `oculto()` y `an(id, t, tipo, …)` registran las entradas (`'cae'`, `'lado'`, `'sello'`; `fuera=` para retirarla). Capas con paralaje: `<g class="capa" data-dx data-dy data-ds>`. Dos líneas de tiempo: `tl` para los objetos y `tc` para la cámara. Titulares con `tit()`, `pon()` y `quita()`.
- Plano: `L()` línea con pulso de mano, `P()` trazo libre, `texto()` texto que se escribe; clases `.tr` (el trazo se dibuja en `data-t` durante `data-d` y se borra en `data-x`), `.ap` (aparece) y `.esc` / `.escy` (recorte que crece). Cámara `C{x,y,s}` con `seg(t0, t1, desde, hasta, curva)`; el grosor de línea compensa el zoom. Titulares con `letra.js`. `muestras(t)` da desenfoque de movimiento en los barridos.

### Reglas de encuadre y letra

- Texto importante entre y = 320 y y = 1500, y entre x = 100 y x = 980. Todo el texto debe caber en el recorte 4:5 (franja de y = 285 a 1635).
- Nada que deba leerse por debajo de 28 px en pantalla.
- Nada quieto más de 0.75 s; al menos tres encuadres distintos por pieza.

### Tropiezos ya vistos

- En GSAP, un `fromTo` colocado más adelante en la línea de tiempo necesita `immediateRender:false`.
- Para ocultar un grupo cuyos hijos se mostraron por separado se usa `autoAlpha:0`, no `visibility`.
- En la plantilla de plano, los `id` del SVG no pueden llamarse `t1` a `t6`: chocan con los titulares.
- Un texto tecleado con `texto(…, ancho=)` se corta si `ancho` es menor que el texto.
- El logotipo de PUNTA DE LANZA trae una punta dorada: para dejarlo blanco, el filtro `brightness(0) invert(1)` va en un envoltorio, porque la animación de entrada pisa el filtro del propio elemento.
