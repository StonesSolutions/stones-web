# Reels con voz: monitos (2D) y corto 3D

Los dos se escriben plano por plano en JavaScript. Parte siempre de una copia del ejemplo, que ya trae la marca, la voz en español y el cierre.

## Antes de dibujar

1. **Guion**: `script.json` es una lista de frases cortas, una idea por frase. La voz dice unas 3 palabras por segundo: 9 frases ≈ 29 s; 5 frases ≈ 12 s. Estructura que funciona: gancho en pregunta → problema → por qué pasa → la solución → remate.
2. **Voz y tiempos primero**: los planos se cortan sobre los tiempos reales de cada palabra, así que la voz se genera antes de dibujar.
3. **Pronunciación**: `pronuncia.json` junto al guion cambia cómo se dice una palabra sin tocar el subtítulo: `{"Odoo": "Odú", "STEP BY STEP": "estep bai estep", "CFDI": "ce efe de i"}`.
4. **Voz propia**: en lugar de `kokoro`, pasa la ruta de una grabación (`.m4a`, `.mp3`, `.wav`) leída con el mismo guion.

Voces en español de Kokoro: `em_alex` (la usada), `ef_dora`, `em_santa`. Velocidad 1.0.

## Monitos (2D, 1080×1920)

Carpeta de un reel: `script.json`, `captions.json` (reemplazos de subtítulo, normalmente `{}`), `audio.py` (música y efectos), `web/` (`shots.js` = los planos; `oficina.js` = utilería; `marca.js` = cabecera y cierre; `lib.js`, `chars.js`, `main.js` = motor).

```bash
cp -r monitos/reportes monitos/mi-reel && rm -rf monitos/mi-reel/audio
# edita script.json
SOLO_VOZ=1 bash monitos/hacer.sh monitos/mi-reel kokoro     # voz + tiempos por palabra (los imprime)
# escribe web/shots.js con esos tiempos y las señales de audio.py
bash monitos/hacer.sh monitos/mi-reel                       # todo: ~3.5 min para 31 s con 2 procesos
SOLO_AUDIO=1 bash monitos/hacer.sh monitos/mi-reel          # solo remezcla el sonido (~15 s)
```

Para revisar cuadros sin generar todo, desde la carpeta del reel (deja `stills/s_*.jpg`):
`source ../../entorno.sh && node ../tools/render.js stills 1.5,5.0,13.5`

**Un plano**: `SHOTS.push({ start, end, tr: 'whip' | undefined, draw(ctx, lt, t) { … } })`. `lt` = segundos desde que empezó el plano, `t` = tiempo global. El lienzo mide 1080×1920; el piso suele ir en y≈1100–1500. `tr: 'whip'` barre al plano siguiente. El primer plano empieza en 0 y cada uno empieza donde termina el anterior.

**Constantes que hay que actualizar**: `FIN_VOZ` en `shots.js` (segundo en que termina la voz; después entra la tarjeta de cierre) y `TAIL` en `marca.js` y `audio.py` (2.0 s de cierre).

**Personajes**: `drawStick(ctx, C(JEFA, { x, y, s, … }))`. Ya definidos: `JEFA` (oscuro), `VENTAS` (oro), `ALMACEN` (plata), `CONTA` (jade), todos sin sombrero. Opciones: `x`, `y` (pies), `s` (alto en px), `flip`, `lean`, `bob`, `squash`, `headTilt`, `armLen`, `arms` y `legs` (ángulos), `shadow`, `prop`, `alpha` y `face: { eyes, look: [x, y], mouth, blink, browUp, browOne }`. Ojos usados en el ejemplo: `normal`, `happy`, `half`, `squint`; bocas: `smile`, `o`, `flat`, `frown`, `grin`, `smirk`, `teeth` (el resto está en `drawFace` de `chars.js`). `habla(t)` alterna la boca mientras alguien habla.

**Utilería de oficina** (`oficina.js`, colores de marca `JADE`, `JADE_O`, `ORO`, `PLATA`, `MARFIL`, `PISO`, `MADERA`): `pared`, `ventana`, `escritorio`, `monitor`, `tarjeta` (cifra grande), `hoja`, `hojaCalc` (hoja de cálculo con cifra y nombre), `caja`, `estante`, `pizarron`, `mesaJunta`, `calendario`, `rotulo` (píldora de texto), `baseDatos` (cilindro jade), `nodo` (círculo con icono: `ICONO`), `flecha` (se dibuja con progreso `p`), `palomita`, `oscurece`, `applyCam(ctx, cam, profundidad)` para paralaje.

**Animar**: `kf(lt, [[t0, v0], [t1, v1, backOut]])` interpola entre claves; `clamp`, `lerp`, `inv`, `rng(semilla)`, `shake`/`handheld(t)` para cámara en mano; `text(ctx, str, x, y, tamaño, color)`.

**Sonido** (`audio.py`): `place(sfx, efecto, segundo, volumen)`. Efectos: `whoosh`, `pop(f)`, `thud`, `tick`, `chime(f)`, `sparkle_sfx`, `boing`, `scribble`, `clang`, `riser`. Pon un `whoosh` 0.2 s antes de cada corte y un sonido en cada cosa que aparece. La música es un pizzicato sobrio en do mayor a 96 pulsos; se agacha sola bajo la voz.

## Corto 3D (720×1280, se entrega a 1080×1920)

Carpeta de un corto: `script.json`, `src/shots.js` (planos, subtítulos y utilería), `index.html` (subtítulos, cabecera, tarjeta de cierre), `audio.py`, `render.mjs`; el resto de `src/` es el motor.

```bash
cp -r tresd/hoja-de-calculo tresd/mi-corto && rm -rf tresd/mi-corto/audio tresd/mi-corto/node_modules
# edita script.json
bash tresd/hacer.sh tresd/mi-corto voz kokoro           # voz + tiempos por palabra
# escribe src/shots.js: CAPTIONS, FIN_VOZ, DURATION, FADES y los planos
bash tresd/hacer.sh tresd/mi-corto cuadros 1.0,4.2,9.3  # mira un cuadro de cada plano antes de generar
bash tresd/hacer.sh tresd/mi-corto sonido
bash tresd/hacer.sh tresd/mi-corto imagen               # repítelo hasta «imagen completa» (4 tramos de 3.6 s por llamada, ~5 min)
bash tresd/hacer.sh tresd/mi-corto unir mi-corto        # mi-corto.mp4 y mi-corto.ligero.mp4
```

Si cambias un plano después de generar, borra solo los tramos `seg/tNN.mp4` que lo cubren y repite `imagen` y `unir`.

**`src/shots.js` exporta**: `DURATION` (voz + ~2.2 s de cierre), `CIERRE` (cuándo entra la tarjeta final), `CAPTIONS` (`[inicio, 'texto', fin?]`, 1 a 3 palabras, sin puntos ni comas), `FADES` (`[entra, negro, negro, sale]`), `SHOTS` (`{ start, end, build }`).

**Un plano**: `function plano({ makeStage }) { const scene = estudio(makeStage, { shadowSize: 3 }); … return { scene, camera, update(t) { …; return { dof: { focus, aperture, maxblur }, bloom }; } }; }`. `t` es el tiempo desde que empezó el plano. Unidades en metros; el piso es y = 0.

**Ya hecho en el ejemplo**: `estudio()` (cielo jade, piso claro, sombras jade oscuro), `persona()` (camisa jade, pantalón oscuro), poses `STAND` y `SUSTO`, `mezcla(a, b, t)` entre poses, `manosEnCadera(h)`, `texHoja()` (textura de hoja de cálculo), `mesa()` (tablero que se rompe en V), `archivo(i)` (bloque de color de marca con hoja al frente), `base()` (plataforma jade con filete dorado), `cae(lt, t0, alto, dur)` (caída con rebote).

**Motor** (`anim.js`): `cam(fov)`, `place(camara, posición, mira)`, `kf`, `lerp`, `smooth`, `easeIn`, `easeOut`, `easeInOut`, `range(t, a, b)`, `shake(t, amplitud, semilla)`, `ikArm`. Personaje: `h.setPose({ articulación: [x, y, z] })` con `lSh`, `rSh`, `lEl`, `rEl`, `lHip`, `rHip`, `lAn`, `rAn`, `chest`, `neck`, `head`; `h.setMouth(0..1)`; `h.root` para moverlo y girarlo. `sparks()` en `props.js` da chispas o polvo. Los objetos se arman con mallas de three.js (`BoxGeometry`, `CylinderGeometry`, `TorusGeometry`) y `castShadow`.

**Encuadre**: los subtítulos van a 968 px de 1280; deja libre esa franja y la cabecera de arriba a la izquierda. Antes del cierre, deja el último plano quieto medio segundo.

**Tiempos aquí** (2 núcleos, sin tarjeta gráfica): 1 a 2.5 s por cuadro; 14 s de corto ≈ 5.5 min con dos tramos a la vez.
