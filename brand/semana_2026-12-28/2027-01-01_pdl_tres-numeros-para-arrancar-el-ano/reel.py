"""«Tres números para arrancar el año» · reel en PLANO A LÍNEA, blanco y negro (PUNTA DE LANZA · Tips empresariales)
25.5 s · 1080×1920 · rejilla a 80 BPM. Papel negro, tinta blanca. La portada (hasta 1.65 s) es blanco y negro puro;
el color entra con el arranque: DORADO = lo que hay que mirar (agujas, reserva, sellos, remate); JADE = lo que está en orden.
Un tablero de instrumentos dibujado como plano técnico, con tres carátulas: VENTAS, COBRANZA y FLUJO.

GUION
  0.00–3.00  TABLERO con tres carátulas vacías, tres reportes sueltos debajo y un botón de arranque. Se trazan las marcas, el rayado y los
             reportes; caen los globos 1, 2, 3; se oprime el botón, parpadean los testigos y las tres agujas hacen el barrido de encendido.
             «Antes de las metas / de 2027, / tres números.»
  3.00–7.50  La cámara entra a la carátula 1. La aguja da la vuelta y deja el círculo partido en gajos: tres grandes (rayados) y doce chicos.
             La aguja visita cada gajo grande.  «1 · Ventas: / de dónde vinieron, / no solo cuánto.»   Rótulo: EJEMPLO · Por cliente
  7.50–12.0  Barrido a la carátula 2. Escala Vendido → Cobrado; la aguja sube. Se trazan las barras de antigüedad
             (Al corriente · 30 · 60 · 90 días); crecen las de 60 y 90 y la aguja se regresa.  «2 · Cobranza: / cuánto de lo vendido / ya es dinero.»
  12.0–16.5  Barrido a la carátula 3. Medidor tipo combustible (Vacía → Llena) con marcas de semanas; la aguja baja marca por marca.  Rótulo: EJEMPLO · Semanas de caja
             «3 · Flujo: / cuántas semanas / aguanta tu caja.»  Detalle: la aguja entra a la reserva y se prende el testigo.
  16.5–20.25 La cámara se abre: las tres carátulas vivas, con su placa (VENTAS · COBRANZA · FLUJO). Se repasa el contorno del tablero;
             los tres reportes se tachan y se borran; al entrar cobranza, sube la aguja de flujo y se apaga el testigo.
             «Un tablero, / no tres reportes.»
  20.25–25.5 Tres sellos y tres anotaciones sobre una línea base con marcas de nivel; cartela: PUNTA DE LANZA · Tips empresariales · www.stones.mx/blog
             «Anótalos hoy. / Esa es tu línea base.»
Sonido: ninguno (la música la elige Raúl).

  python3 reel.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel.py film                             video 9:16 y 4:5
"""
import os, sys, math, json, random, subprocess, time
import numpy as np, cv2
from PIL import ImageFont
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 25.5
INK, PAPEL, BL, NEG = '#F3F2EE', '#0B0B0B', '#FFFFFF', '#0B0B0B'
ORO, J1, J2, J3, MARFIL = '#D5B84F', '#12805E', '#0E6A4E', '#1DB888', '#F4F1E8'      # acentos: dorado = lo que hay que mirar; jade = lo que está en orden
T_PORTADA = 1.65                             # hasta aquí todo es blanco y negro (portada); el color entra con el arranque
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
LETRA = '/home/claude/animaciones/movimiento/letra.js'
NOMBRE = 'PUNTA DE LANZA - Tres numeros para arrancar el ano'
rnd = random.Random(11)

# ---------- geometría del mundo (pixeles de pantalla con la cámara en 540, 960 y escala 1) ----------
CY, CX = 880, [215, 540, 865]                # centros de las tres carátulas
RB, RF, RP = 148, 140, 114                   # bisel, carátula, pastel
PX0, PX1, PY0, PY1, RC = 50, 1030, CY - 168, CY + 222, 88      # tablero
YB = 1196                                    # línea base
KX, KY, KW = 100, 1240, 560                  # cartela
BX, BY = 846, 1358                           # botón de arranque
S_C, YC = 2.3, CY - 130 / 2.3                # acercamiento a una carátula (queda centrada en y = 1090 de pantalla)

# ---------- tiempos ----------
T1, T1B = 3.0, 3.75                          # entra a la carátula 1
TS0, TS1 = 3.85, 5.10                        # vuelta de la aguja que parte el círculo
T2, T2B = 7.5, 8.25                          # barrido a la 2
T3, T3B = 12.0, 12.75                        # barrido a la 3
TD0, TD1 = 15.55, 16.10                      # detalle: la reserva
T5, T5B = 16.5, 17.35                        # se abre
T6, TCAR = 20.25, 22.3
PASOS = [13.5 + .25 * k for k in range(7)]   # la aguja de flujo baja una marca (una semana) cada vez

CLS = {'rot': (13, 400, .12, True), 'pil': (13, 500, .16, True), 'plc': (28, 400, .22, True), 'pilg': (28, 500, .10, True),
       'eti': (28, 300, .12, True), 'val': (31, 400, .01, False)}
_F = {}


def ancho(s, cls):
    """Ancho real del texto en Poppins (para que el recorte que lo «escribe» no lo corte)."""
    px, peso, ls, may = CLS[cls]
    f = _F.get(peso) or _F.setdefault(peso, ImageFont.truetype(ASS + 'Poppins-%s.ttf' % {300: 'Light', 400: 'Regular', 500: 'Medium'}[peso], 200))
    s = s.upper() if may else s
    return f.getlength(s) * px / 200.0 + ls * px * len(s)


def rad(a): return math.radians(a)
def pt(cx, cy, r, a): return cx + r * math.sin(rad(a)), cy - r * math.cos(rad(a))       # a en grados: 0 = arriba, sentido horario


def arco(cx, cy, r, a0, a1):
    x0, y0 = pt(cx, cy, r, a0); x1, y1 = pt(cx, cy, r, a1)
    return 'M%.2f %.2f A%.2f %.2f 0 %d %d %.2f %.2f' % (x0, y0, r, r, 1 if abs(a1 - a0) > 180 else 0, 1 if a1 > a0 else 0, x1, y1)


def at(t=None, d=None, x=None, cls=''):
    """Atributos de animación: t = cuándo se traza, d = cuánto tarda, x = cuándo se borra."""
    s = ' class="ln%s%s"' % (' tr' if t is not None else '', (' ' + cls) if cls else '')
    if t is not None: s += ' data-t="%.3f"' % t
    if d is not None: s += ' data-d="%.3f"' % d
    if x is not None: s += ' data-x="%.3f"' % x
    return s


def L(x1, y1, x2, y2, w=2.0, op=1.0, c=INK, t=None, d=None, x=None, dash=None, over=0.0):
    """Línea con pulso de mano: un arco apenas perceptible y, si se pide, las puntas pasadas como en un croquis."""
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1.0
    if over:
        a, b = over * rnd.uniform(.5, 1.2), over * rnd.uniform(.5, 1.2)
        x1, y1, x2, y2 = x1 - dx / n * a, y1 - dy / n * a, x2 + dx / n * b, y2 + dy / n * b
    j = min(1.5, n * 0.004) * rnd.uniform(-1, 1)
    mx, my = (x1 + x2) / 2 - dy / n * j, (y1 + y2) / 2 + dx / n * j
    return '<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" stroke="%s" style="--w:%.2f" opacity="%.2f" fill="none"%s%s/>' % (
        x1, y1, mx, my, x2, y2, c, w, op, ' stroke-dasharray="%s"' % dash if dash else '', at(t, d, x))


def P(dd, w=2.0, op=1.0, c=INK, t=None, d=None, x=None, fill='none', dash=None):
    return '<path d="%s" stroke="%s" style="--w:%.2f" opacity="%.2f" fill="%s"%s%s/>' % (dd, c, w, op, fill, ' stroke-dasharray="%s"' % dash if dash else '', at(t, d, x))


def texto(x, y, s, cls, t=None, anchor='start', extra=''):
    """Texto del plano. Con t, se escribe de izquierda a derecha (recorte que crece)."""
    if t is None:
        return '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" %s>%s</text>' % (x, y, cls, anchor, extra, s)
    a = ancho(s, cls) + 6
    i = texto.n = getattr(texto, 'n', 0) + 1
    x0 = x if anchor == 'start' else (x - a if anchor == 'end' else x - a / 2)
    return ('<clipPath id="ct%d"><rect class="esc" data-t="%.3f" data-w="%.1f" x="%.1f" y="%.1f" width="0" height="64"/></clipPath>'
            '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" clip-path="url(#ct%d)" %s>%s</text>') % (i, t, a + 8, x0 - 4, y - 46, x, y, cls, anchor, i, extra, s)


def pop(x, y, cuerpo, t):
    """Pieza de acento (relleno blanco, letra negra) que entra de golpe, con un rebote corto."""
    return '<g transform="translate(%.1f %.1f)"><g class="pop" data-t="%.3f">%s</g></g>' % (x, y, t, cuerpo)


def globo(x, y, n, t, r=24, c=BL):
    return pop(x, y, '<circle r="%d" fill="%s"/><text class="bal" text-anchor="middle" y="10">%s</text>' % (r, c, n), t)


def pildora(x, y, t, cls='pil'):
    px = CLS[cls][0]; w = ancho('Ejemplo', cls) + px * 1.4; h = px * 1.7
    return pop(x, y, '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/><text class="%s" text-anchor="middle" x="%.1f" y="%.1f">Ejemplo</text>' % (
        -w / 2, -h / 2, w, h, px * .22, BL, cls, CLS[cls][2] * px / 2, px * .36), t), w


def rayado(cx, cy, R, dentro, ang, sp, t0, dur, w=.9, op=.5, d=.16, col=INK):
    """Rayado a `ang` grados dentro de la región `dentro(x, y)`; las líneas se trazan una tras otra."""
    ux, uy = math.cos(rad(ang)), -math.sin(rad(ang)); nx, ny = -uy, ux
    segs, c = [], -R
    while c <= R:
        ins = [s for s in np.arange(-R, R + .01, 1.0) if dentro(cx + nx * c + ux * s, cy + ny * c + uy * s)]
        if len(ins) > 3:
            a, b = ins[0] - 1, ins[-1] + 1
            segs.append((cx + nx * c + ux * a, cy + ny * c + uy * a, cx + nx * c + ux * b, cy + ny * c + uy * b))
        c += sp
    n = max(1, len(segs))
    return ''.join(L(x0, y0, x1, y1, w, op, c=col, t=t0 + dur * i / n, d=d) for i, (x0, y0, x1, y1) in enumerate(segs))


def t_vuelta(a):
    """Segundo en que la aguja de la carátula 1 pasa por el ángulo a (misma curva power1.inOut que el trazo)."""
    e = min(1.0, max(0.0, a / 360.0)); p = math.sqrt(e / 2) if e < .5 else 1 - math.sqrt((1 - e) / 2)
    return TS0 + p * (TS1 - TS0)


GAJOS = [(0, 105), (105, 180), (180, 240)]                    # tres clientes grandes
CHICOS = [14, 13, 12, 11, 11, 10, 10, 9, 8, 8, 7, 7]          # y doce chicos (120°)
SEP = 5.0                                                     # separación entre gajos


def pastel(cx):
    s, pul = [], []
    for j, (a0, a1) in enumerate(GAJOS):
        am = (a0 + a1) / 2.0; ox, oy = SEP * math.sin(rad(am)), -SEP * math.cos(rad(am))
        x0, y0 = pt(cx, CY, RP, a0); x1, y1 = pt(cx, CY, RP, a1)
        cuña = 'M%d %d L%.2f %.2f A%d %d 0 0 1 %.2f %.2f Z' % (cx, CY, x0, y0, RP, RP, x1, y1)
        den = lambda x, y, a0=a0, a1=a1: math.hypot(x - cx, y - CY) <= RP and a0 <= math.degrees(math.atan2(x - cx, CY - y)) % 360 <= a1
        ray = rayado(cx, CY, RP + 4, den, (45, 135, 45)[j], (6.5, 6.5, 6.5)[j], t_vuelta(a1) + .05, .42, w=1.0, op=.9, col=J3)
        r2 = RP / 2.0                                              # un arco grueso (radio a la mitad, grosor = radio) pinta el gajo al paso de la aguja
        barre = '<path class="tr" data-t="%.3f" data-d="%.3f" d="M%d %.1f A%.1f %.1f 0 1 1 %d %.1f A%.1f %.1f 0 1 1 %d %.1f" stroke="%s" stroke-width="%d" fill="none"/>' % (
            TS0, TS1 - TS0, cx, CY - r2, r2, r2, cx, CY + r2, r2, r2, cx, CY - r2, (J1, J2, J1)[j], RP)
        g = '<clipPath id="cw%d"><path d="%s"/></clipPath><g clip-path="url(#cw%d)">%s%s</g>' % (j, cuña, j, barre, ray)
        g += L(cx, CY, x0, y0, 2.2, t=max(TS0, t_vuelta(a0) - .03), d=.13) + P(arco(cx, CY, RP, a0, a1), 2.6, t=t_vuelta(a0), d=t_vuelta(a1) - t_vuelta(a0)) + L(x1, y1, cx, CY, 2.2, t=t_vuelta(a1), d=.13)
        s.append('<g id="gj%d"><g transform="translate(%.2f %.2f)">%s</g></g>' % (j, ox, oy, g))
        pul.append((ox / SEP, oy / SEP))
    ox, oy = SEP * math.sin(rad(300)), -SEP * math.cos(rad(300))
    g, a = '', 240
    for k, an in enumerate([0] + CHICOS):
        a += an; x1, y1 = pt(cx, CY, RP, a)
        g += L(cx, CY, x1, y1, 2.0 if k in (0, len(CHICOS)) else 1.2, t=t_vuelta(a) - .02, d=.1)
    g += P(arco(cx, CY, RP, 240, 360), 2.0, t=t_vuelta(240), d=t_vuelta(360) - t_vuelta(240))
    s.append('<g id="gj3"><g transform="translate(%.2f %.2f)">%s</g></g>' % (ox, oy, g))
    return ''.join(s), pul


BARRAS = [('Al corriente', 104), ('30', 58), ('60', 30), ('90 días', 14)]


def cobranza(cx):
    s = [P(arco(cx, CY, 124, -90, 90), 1.2, .9, t=T2B - .1, d=.6)]
    k = 0
    for a in range(-90, 91, 6):
        if a % 30:
            x0, y0 = pt(cx, CY, 133, a); x1, y1 = pt(cx, CY, 140, a)
            s.append(L(x0, y0, x1, y1, 1.0, .85, t=T2B - .05 + .022 * k, d=.08)); k += 1
    s.append(texto(cx - 114, CY + 18, 'Vendido', 'rot', t=8.55)); s.append(texto(cx + 115, CY + 18, 'Cobrado', 'rot', t=8.75, anchor='end'))
    ex = cx + 8
    s.append(L(ex, CY + 29, ex, CY + 108, 1.4, t=9.2, d=.25))
    for r, (et, _) in enumerate(BARRAS):
        y = CY + 34 + 19 * r
        s.append(texto(cx + 1, y + 10.8, et, 'rot', t=9.3 + .2 * r, anchor='end'))
        s.append('<rect id="br%d" x="%.1f" y="%.1f" width="0" height="12" fill="%s"%s/>' % (r, ex, y, (J1, '#8A8A8A', '#BDBDBD', INK)[r], ' stroke="%s" stroke-width=".9"' % J3 if r == 0 else ''))
    # la marca donde estuvo la aguja antes de regresarse
    tx_, ty_ = pt(cx, CY, 111, 48); ax_, ay_ = pt(cx, CY, 123, 44.4); bx_, by_ = pt(cx, CY, 123, 51.6)
    s.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" class="ln ap" data-t="10.3" style="--w:1.4" stroke="%s" fill="none"/>' % (tx_, ty_, ax_, ay_, bx_, by_, INK))
    return ''.join(s)


def flujo(cx):
    s = ['<path class="tr" data-t="12.95" data-d=".34" d="%s" stroke="%s" stroke-width="24" fill="none"/>' % (arco(cx, CY, 112, -45, 75), J1),      # rango sano: se pinta cuando la aguja sube
         P(arco(cx, CY, 124, -75, 75), 1.2, .9, t=T3B - .1, d=.55)]
    for k, a in enumerate(range(-75, 76, 15)):
        x0, y0 = pt(cx, CY, 114, a); x1, y1 = pt(cx, CY, 140, a)
        s.append(L(x0, y0, x1, y1, 1.9, t=T3B - .05 + .04 * k, d=.1))
    for k, a in enumerate(np.arange(-67.5, 68, 15)):
        x0, y0 = pt(cx, CY, 132, a); x1, y1 = pt(cx, CY, 140, a)
        s.append(L(x0, y0, x1, y1, 1.0, .75, t=T3B + .1 + .04 * k, d=.08))
    # reserva: las dos últimas semanas, rayadas
    (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = pt(cx, CY, 100, -75), pt(cx, CY, 100, -45), pt(cx, CY, 124, -45), pt(cx, CY, 124, -75)
    banda = 'M%.2f %.2f A100 100 0 0 1 %.2f %.2f L%.2f %.2f A124 124 0 0 0 %.2f %.2f Z' % (ax, ay, bx, by, cx_, cy_, dx, dy)
    den = lambda x, y: 100 <= math.hypot(x - cx, y - CY) <= 124 and -75 <= math.degrees(math.atan2(x - cx, CY - y)) <= -45
    s.append('<path d="%s" fill="%s" opacity=".2" class="ap" data-t="13.05"/><clipPath id="cres"><path d="%s"/></clipPath><g clip-path="url(#cres)">%s</g>%s' % (
        banda, ORO, banda, rayado(cx, CY, 126, den, 45, 5.0, 13.05, .35, w=1.0, op=.95, d=.12, col=ORO), P(banda, 1.6, c=ORO, t=12.95, d=.4)))
    s.append(texto(cx - 114, CY - 8, 'Vacía', 'rot', t=12.95)); s.append(texto(cx + 115, CY - 8, 'Llena', 'rot', t=13.1, anchor='end'))
    # la caja (donde un medidor de gasolina lleva la bomba) y el testigo de reserva
    s.append('<circle cx="%d" cy="%d" r="15" stroke="%s" class="ln ap" data-t="13.2" style="--w:1.6" fill="none"/><text x="%d" y="%d" class="mon ap" data-t="13.26" text-anchor="middle">$</text>' % (cx, CY + 64, INK, cx, CY + 70))
    s.append('<circle cx="%d" cy="%d" r="9" stroke="%s" class="ln ap" data-t="13.32" style="--w:1.5" fill="none"/><circle id="testigo" cx="%d" cy="%d" r="5.6" fill="%s" opacity="0"/>' % (cx - 58, CY + 36, ORO, cx - 58, CY + 36, ORO))
    return ''.join(s)


def reporte(i, x, y, ang, t):
    """Un reporte suelto: hoja con la esquina doblada, renglones y su grafiquita. Se dibuja, se tacha y se borra."""
    X = 19.25 + .1 * i
    s = [P('M-82 -108 H52 L82 -78 V108 H-82 Z', 1.7, .95, t=t, d=.45, x=X), P('M52 -108 V-78 H82', 1.3, .9, t=t + .3, d=.12, x=X)]
    for k, w in enumerate((92, 118, 70)):
        s.append(L(-62, -66 + 17 * k, -62 + w, -66 + 17 * k, 1.3, .75, t=t + .2 + .06 * k, d=.14, x=X))
    if i == 0:
        s.append(P('M0 6 a34 34 0 1 1 -0.1 0 Z', 1.5, t=t + .35, d=.3, x=X)); s.append(L(0, 40, 0, 6, 1.2, t=t + .5, d=.08, x=X)); s.append(L(0, 40, 30, 56, 1.2, t=t + .55, d=.08, x=X)); s.append(L(0, 40, -26, 62, 1.2, t=t + .6, d=.08, x=X))
    elif i == 1:
        for k, w in enumerate((84, 50, 34, 22)):
            s.append(P('M-44 %d h%d v11 h-%d Z' % (2 + 19 * k, w, w), 1.4, t=t + .35 + .06 * k, d=.16, x=X))
    else:
        s.append(P('M-40 62 A40 40 0 0 1 40 62', 1.6, t=t + .35, d=.25, x=X)); s.append(L(0, 62, -24, 34, 1.6, t=t + .5, d=.1, x=X)); s.append(L(-46, 62, 46, 62, 1.1, .8, t=t + .45, d=.12, x=X))
    s.append(L(-64, -90, 64, 90, 3.6, t=18.5 + .13 * i, d=.14, x=X + .04)); s.append(L(64, -90, -64, 90, 3.6, t=18.6 + .13 * i, d=.14, x=X + .08))
    return '<g transform="translate(%d %d) rotate(%.1f) scale(.9)">%s</g>' % (x, y, ang, ''.join(s))


def boton():
    """Botón de arranque (lo que enciende el tablero): se oprime y las agujas hacen su barrido."""
    s = ['<circle cx="%d" cy="%d" r="92" stroke="%s" class="ln" style="--w:2.4" fill="none"/><circle cx="%d" cy="%d" r="80" stroke="%s" class="ln" style="--w:1.0" fill="none" opacity=".8"/>' % (BX, BY, INK, BX, BY, INK)]
    for k, a in enumerate(range(0, 360, 12)):
        x0, y0 = pt(BX, BY, 83.5, a); x1, y1 = pt(BX, BY, 88.5, a)
        s.append(L(x0, y0, x1, y1, .9, .55, t=.3 + .02 * k, d=.06))
    s.append('<circle cx="%d" cy="%d" r="5.4" stroke="%s" class="ln" style="--w:1.1" fill="none"/><circle id="led" cx="%d" cy="%d" r="3.6" fill="%s" opacity="0"/>' % (BX, BY - 70.5, INK, BX, BY - 70.5, ORO))
    cara = '<circle r="60" stroke="%s" class="ln" style="--w:2.0" fill="%s"/>' % (INK, PAPEL) + P(arco(0, 0, 25, 32, 328), 3.4) + L(0, -37, 0, -11, 3.4)
    s.append('<g transform="translate(%d %d)"><g id="btn">%s</g></g>' % (BX, BY, cara))
    s.append('<circle id="onda" cx="%d" cy="%d" r="92" stroke="%s" class="ln" style="--w:2.6" fill="none" opacity="0"/>' % (BX, BY, ORO))
    return '<g id="arranque">%s</g>' % ''.join(s)


def garabato(x0, y0, w, semilla, t, d=.5):
    """Anotación a mano (una cifra que no se enseña): bucles de letra cursiva."""
    n = 5; tm = 2 * math.pi * n; a = w / tm; pts = []
    for k in range(int(tm / .2) + 1):
        th = k * .2; amp = 8.5 + 3.5 * math.sin(th * .41 + semilla * 1.7)
        pts.append((x0 + a * th - 6.2 * math.sin(th), y0 - amp * (1 - math.cos(th))))
    pts.append((x0 + w + 12, y0 - 3))
    return P('M%.1f %.1f ' % pts[0] + ' '.join('L%.1f %.1f' % p for p in pts[1:]), 2.2, t=t, d=d)


def mundo_svg():
    o = []
    # ---------- el tablero ----------
    def cont(i=0):
        a, b, c, d, r = PX0 + i, PX1 - i, PY0 + i, PY1 - i, RC - i * .6
        return 'M%.1f %.1f V%.1f Q%.1f %.1f %.1f %.1f H%.1f Q%.1f %.1f %.1f %.1f V%.1f Z' % (a, d, c + r, a, c, a + r, c, b - r, b, c, b, c + r, d)
    s = [P(cont(), 9.0, c=J1, t=17.5, d=.95), P(cont(), 2.6), P(cont(9), 1.0, .6, t=.05, d=1.3)]       # el primero es el repaso en jade: «un tablero»
    # labio inferior, rayado como corte
    s.append(P('M%d %d V%d H%d V%d' % (PX0 + 14, PY1, PY1 + 16, PX1 - 14, PY1), 1.6))
    xs = list(range(PX0 + 18, PX1 - 28, 14))
    for k, x in enumerate(xs):
        s.append(L(x, PY1 + 16, x + 16, PY1, .9, .45, t=.08 + 1.3 * k / len(xs), d=.1))
    for k, x in enumerate((PX0 + 30, PX1 - 30)):
        s.append('<circle cx="%d" cy="%d" r="7" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.3" fill="none"/>' % (x, PY1 - 28, INK, .9 + .15 * k) + L(x - 5, PY1 - 23, x + 5, PY1 - 33, 1.0, .9, t=1.0 + .15 * k, d=.08))
    # ejes (línea de centros) entre carátulas
    ej = L(26, CY, CX[0] - 144, CY, .9, .6, dash='14 5 3 5') + L(CX[0] + 144, CY, CX[1] - 144, CY, .9, .6, dash='14 5 3 5') + L(CX[1] + 144, CY, CX[2] - 144, CY, .9, .6, dash='14 5 3 5') + L(CX[2] + 144, CY, 1054, CY, .9, .6, dash='14 5 3 5')
    s.append('<clipPath id="cej"><rect class="esc" data-t="0.70" data-w="1060" data-d="0.85" x="10" y="%d" width="0" height="20"/></clipPath><g clip-path="url(#cej)">%s</g>' % (CY - 10, ej))
    # testigos entre carátulas
    n = 0
    for g in (0, 1):
        xm = (CX[g] + CX[g + 1]) / 2.0
        for k in (-1, 0, 1):
            s.append('<circle cx="%.1f" cy="%d" r="6.5" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.2" fill="none"/><circle id="lm%d" cx="%.1f" cy="%d" r="3.8" fill="%s" opacity="0"/>' % (
                xm + 22 * k, CY + 132, INK, .7 + .06 * n, n, xm + 22 * k, CY + 132, ORO)); n += 1
    o.append('<g id="tablero">%s</g>' % ''.join(s))

    # ---------- las tres carátulas ----------
    pas, pul = pastel(CX[0])
    cuerpos = [pas, cobranza(CX[1]), flujo(CX[2])]
    for i, cx in enumerate(CX):
        d = ['<circle cx="%d" cy="%d" r="%d" stroke="%s" class="ln" style="--w:2.6" fill="none"/><circle cx="%d" cy="%d" r="%d" stroke="%s" class="ln" style="--w:1.1" fill="none" opacity=".85"/>' % (cx, CY, RB, INK, cx, CY, RF, INK)]
        for k in range(12):
            x0, y0 = pt(cx, CY, 126, k * 30); x1, y1 = pt(cx, CY, 140, k * 30)
            d.append(L(x0, y0, x1, y1, 1.6, t=.12 + .3 * i + .04 * k, d=.12))
        d.append(cuerpos[i])
        d.append('<g id="ag%d"><path d="M%.1f %d L%d %d L%.1f %d L%d %d Z" fill="%s"/></g>' % (i, cx - 4.2, CY, cx, CY - 116, cx + 4.2, CY, cx, CY + 22, INK))
        d.append('<circle cx="%d" cy="%d" r="8" stroke="%s" class="ln" style="--w:1.8" fill="%s"/><circle cx="%d" cy="%d" r="2.2" fill="%s"/>' % (cx, CY, INK, PAPEL, cx, CY, INK))
        d.append(globo(cx, CY - 176, i + 1, .85 + .2 * i))
        o.append('<g id="d%d">%s</g>' % (i, ''.join(d)))

    # ---------- rótulos de cada acercamiento (EJEMPLO + qué se está viendo) ----------
    for i, (cap, t) in enumerate((('Por cliente', 5.2), ('Cartera por antigüedad', 10.0), ('Semanas de caja', 13.6))):
        pil, pw = pildora(0, 0, t)
        cw = ancho(cap, 'rot'); x0 = CX[i] - (pw + 12 + cw) / 2.0
        o.append('<g id="an%d"><g transform="translate(%.1f %d)">%s</g>%s</g>' % (i, x0 + pw / 2, CY + 166, pil, texto(x0 + pw + 12, CY + 170.7, cap, 'rot', t=t + .12)))

    # ---------- placas con el nombre de cada instrumento (cuando la cámara se abre) ----------
    pl = []
    for i, (cx, n_) in enumerate(zip(CX, ('Ventas', 'Cobranza', 'Flujo'))):
        w = ancho(n_, 'plc') + 34
        pl.append('<rect class="esc" data-t="%.2f" data-w="%.1f" data-d=".26" x="%.1f" y="%d" width="0" height="40" rx="4" fill="%s"/>' % (16.95 + .15 * i, w, cx - w / 2 - 3, CY + 167, J2))
        pl.append(texto(cx, CY + 197, n_, 'plc', t=17.08 + .15 * i, anchor='middle'))
    o.append('<g id="placas">%s</g>' % ''.join(pl))
    pil, pw = pildora(0, 0, 17.9, 'pilg')
    o.append('<g id="ejg"><g transform="translate(%.1f 640)">%s</g>%s<circle cx="952" cy="%d" r="3" fill="%s" class="ap" data-t="18.12"/></g>' % (978 - pw / 2, pil, L(952, 664, 952, PY0 + 1, 1.2, .9, t=18.0, d=.15), PY0 + 1, INK))

    # ---------- tres reportes sueltos ----------
    o.append('<g id="reportes">%s</g>' % ''.join(reporte(i, x, y, a, .05 + .16 * i) for i, (x, y, a) in enumerate(((185, 1352, -7), (380, 1364, 5), (575, 1348, -4)))))
    o.append(boton())

    # ---------- anotaciones y línea base ----------
    b = []
    for i, cx in enumerate(CX):
        b.append(globo(cx - 66, YB - 30, i + 1, 20.5 + .22 * i, r=20, c=ORO)); b.append(garabato(cx - 36, YB - 14, 96, i + 1, 20.62 + .22 * i))
    b.append(L(70, YB, 1010, YB, 3.4, t=21.45, d=.7))
    for x in (86, 994):
        b.append(P('M%d %d l-9 -15 l18 0 Z' % (x, YB - 3), 1.5, t=22.0, d=.2))
    for cx in CX:
        b.append(L(cx - 86, YB, cx - 86, YB + 9, 1.4, t=22.05, d=.08)); b.append(L(cx + 78, YB, cx + 78, YB + 9, 1.4, t=22.1, d=.08))
    o.append('<g id="base">%s</g>' % ''.join(b))

    # ---------- cartela ----------
    filas = [(108, None, None), (64, 'Sección', 'Tips empresariales'), (64, 'Blog', 'www.stones.mx/blog')]
    col = 196
    k = [P('M%d %d h%d v%d h%d Z' % (KX, KY, KW, sum(f[0] for f in filas), -KW), 2.2, t=TCAR, d=.7), L(KX, KY - 11, KX + KW, KY - 11, 3.4, c=ORO, t=TCAR + .7, d=.5)]
    y = KY
    for i, (alto, eti, val) in enumerate(filas):
        if i:
            k.append(L(KX, y, KX + KW, y, 1.6, t=TCAR + .25 + .1 * i, d=.3)); k.append(L(KX + col, y, KX + col, y + alto, 1.2, .9, t=TCAR + .35 + .1 * i, d=.14))
            k.append(texto(KX + 20, y + 42, eti, 'eti', t=TCAR + .5 + .14 * i)); k.append(texto(KX + col + 20, y + 43, val, 'val', t=TCAR + .58 + .14 * i))
        else:
            k.append('<image id="logo" href="file://%spdl_linea_claro.svg" x="%d" y="%d" width="400" height="74.6" style="filter:brightness(0) invert(1)" opacity="0"/>' % (ASS, KX + 18, y + 17))
        y += alto
    o.append('<g id="cartela">%s</g>' % ''.join(k))
    return ''.join(o), pul


def guion():
    """Todo lo que se mueve con número: cámara, agujas, barras, pulsos."""
    cam = [dict(t=0, x=540, y=960, s=1.0), dict(t=T1, x=540, y=956, s=1.045, e='sine.inOut'),
           dict(t=T1B, x=CX[0] - 4, y=YC, s=S_C, e='power2.inOut'), dict(t=T2, x=CX[0] + 4, y=YC + 2, s=S_C + .025, e='sine.inOut'),
           dict(t=T2B, x=CX[1] - 4, y=YC, s=S_C, e='power3.inOut'), dict(t=T3, x=CX[1] + 4, y=YC + 2, s=S_C + .025, e='sine.inOut'),
           dict(t=T3B, x=CX[2] + 25, y=YC, s=S_C, e='power3.inOut'), dict(t=TD0, x=CX[2] + 31, y=YC + 1.5, s=S_C + .02, e='sine.inOut'),   # corrida a la derecha: se ve dónde acaba el tablero y no asoma el rótulo de la carátula 2
           dict(t=TD1, x=CX[2] - 78, y=CY - 50, s=4.2, e='power2.inOut'), dict(t=T5, x=CX[2] - 79, y=CY - 50.5, s=4.3, e='sine.out'),
           dict(t=T5B, x=540, y=962, s=1.0, e='power3.inOut'), dict(t=T6, x=540, y=958, s=1.028, e='sine.inOut'),
           dict(t=T6 + .95, x=540, y=960, s=1.0, e='sine.inOut'), dict(t=DUR, x=540, y=957, s=1.022, e='sine.inOut')]
    ang = []                                                    # (aguja, t0, dur, desde, hasta, curva)
    for i in range(3):                                          # barrido de encendido
        ang += [(i, 1.92 + .07 * i, .45, -120, 120, 'power2.inOut'), (i, 2.37 + .07 * i, .42, 120, -120, 'power2.inOut')]
    A, B, C_ = 52.5, 142.5, 210.0
    ang += [(0, 3.45, .36, -120, 0, 'power2.inOut'), (0, TS0, TS1 - TS0, 0, 360, 'power1.inOut'), (0, TS1, .36, 360, 360 + A, 'back.out(1.6)'),
            (0, 6.05, .38, 360 + A, 360 + B, 'back.out(1.5)'), (0, 6.7, .38, 360 + B, 360 + C_, 'back.out(1.5)'),
            (0, 17.7, .5, 360 + C_, 720 + A, 'power2.inOut'), (0, 18.75, .4, 720 + A, 720 + B, 'back.out(1.5)'), (0, 19.6, .4, 720 + B, 720 + C_, 'back.out(1.5)'),
            (0, 21.7, .5, 720 + C_, 1080 + A, 'power2.inOut'), (0, 23.0, .4, 1080 + A, 1080 + B, 'back.out(1.5)'), (0, 24.2, .4, 1080 + B, 1080 + C_, 'back.out(1.5)')]
    ang += [(1, 8.5, .7, -120, 48, 'back.out(1.25)'), (1, 10.3, 1.0, 48, -8, 'power2.inOut'), (1, 17.45, .5, -8, 5, 'sine.inOut'), (1, 17.95, .55, 5, -8, 'sine.inOut'), (1, 19.0, .8, -8, 30, 'power2.inOut'), (1, 23.4, .7, 30, 38, 'sine.inOut')]
    ang += [(2, 12.9, .5, -120, 75, 'back.out(1.2)')]
    a = 75
    for t in PASOS + [15.9, 16.2]:
        ang.append((2, t, .13, a, a - 15, 'back.out(2.2)')); a -= 15
    for t in (19.2, 19.4, 19.6, 19.8):
        ang.append((2, t, .13, a, a + 15, 'back.out(2.2)')); a += 15
    ang.append((2, 23.8, .13, a, a - 15, 'back.out(2.2)'))
    jit = [(1, 9.2, DUR, 1.3), (2, 13.4, DUR, .7), (0, 7.1, T2, .8), (0, 20.0, 21.7, .8), (0, 24.6, DUR, .8)]       # (aguja, desde, hasta, grados)
    bar = [(r, 9.4 + .2 * r, .34, 0, w, 'power2.out') for r, (_, w) in enumerate(BARRAS)]
    bar += [(2, 10.35, .9, 30, 62, 'power1.inOut'), (3, 10.45, .88, 14, 52, 'power1.inOut'),
            (2, 19.0, .8, 62, 38, 'power2.inOut'), (3, 19.05, .8, 52, 22, 'power2.inOut'), (0, 19.1, .7, 104, 112, 'power2.inOut')]
    pulso = [(0, TS1 + .2), (1, 6.25), (2, 6.9), (0, 18.05), (1, 19.0), (2, 19.85), (0, 22.05), (1, 23.25), (2, 24.45)]            # (gajo, segundo)
    return dict(cam=cam, ang=ang, jit=jit, bar=bar, pulso=pulso)


def pagina():
    svg, pul = mundo_svg()
    K = guion(); K.update(cx=CX, cy=CY, pul=pul, dur=DUR, T1=T1, T2=T2, T3=T3, TD0=TD0, T5=T5, T6=T6, TCAR=TCAR)
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0B0B0B}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif;font-weight:300;color:#F3F2EE;-webkit-font-smoothing:antialiased}
#papel{position:absolute;inset:0;background:radial-gradient(ellipse 95% 72% at 50% 45%,#262626 0%,#191919 45%,#0E0E0E 88%)}
svg{position:absolute;left:0;top:0}
.ln{stroke-width:calc(var(--w)*var(--k,1)*1.25px);stroke-linecap:round;stroke-linejoin:round}
svg text{font-family:Poppins;fill:#F3F2EE}
.rot{font-size:13px;letter-spacing:.12em;font-weight:400;text-transform:uppercase}
.pil{font-size:13px;letter-spacing:.16em;font-weight:500;text-transform:uppercase;fill:#0B0B0B}
.pilg{font-size:28px;letter-spacing:.10em;font-weight:500;text-transform:uppercase;fill:#0B0B0B}
.bal{font-size:28px;font-weight:500;fill:#0B0B0B}
.plc{font-size:28px;letter-spacing:.22em;font-weight:500;text-transform:uppercase;fill:#F4F1E8}
.mon{font-size:17px;font-weight:500}
.eti{font-size:28px;letter-spacing:.12em;font-weight:300;text-transform:uppercase;opacity:.62}.val{font-size:31px;letter-spacing:.01em;font-weight:400}
em{font-style:normal;font-weight:500}
em.f{position:relative;display:inline-block;z-index:0;color:#0B0B0B}em.f.m{margin-left:.12em}
em.f .fb{position:absolute;left:-.14em;right:-.14em;top:.1em;bottom:.03em;border-radius:.05em;z-index:-1;transform-origin:0 50%;transform:scaleX(0);background:#D5B84F}
em.f.jade{color:#F4F1E8}em.f.jade .fb{background:#12805E}
.h{position:absolute;left:100px;top:330px;font-size:90px;line-height:1.07;letter-spacing:-.037em;visibility:hidden}
.h span.b{display:block}
.h.c{font-size:80px}
#marco{position:absolute;inset:34px;border:1.5px solid rgba(243,242,238,.2)}
'''
    js = '''
const K=@@K@@;
const C={x:540,y:960,s:1.0,sh:0}, A={a0:-120,a1:-120,a2:-120}, J={j0:0,j1:0,j2:0};
const cam=document.getElementById('cam'), ag=[0,1,2].map(i=>document.getElementById('ag'+i));
function aplica(){
  cam.setAttribute('transform','translate('+(540-C.x*C.s)+' '+(960-(C.y+C.sh)*C.s)+') scale('+C.s+')');
  cam.style.setProperty('--k', Math.pow(C.s,-0.5));
  ag.forEach((el,i)=>el.setAttribute('transform','rotate('+(A['a'+i]+J['j'+i])+' '+K.cx[i]+' '+K.cy+')'));
}
const tl=M.tl;
// trazos que se dibujan solos (y, si llevan data-x, se borran)
document.querySelectorAll('.tr').forEach(el=>{
  const Lg=el.getTotalLength(), t=parseFloat(el.dataset.t), d=parseFloat(el.dataset.d||Math.min(.5,Math.max(.12,Lg/900)));
  el.style.strokeDasharray=Lg+' '+(Lg+4); el.style.strokeDashoffset=Lg; el.style.visibility='hidden';
  tl.set(el,{visibility:'visible'},t); tl.to(el,{strokeDashoffset:0,duration:d,ease:'power1.inOut'},t);
  if(el.dataset.x){ const x=parseFloat(el.dataset.x); tl.to(el,{strokeDashoffset:Lg,duration:.25,ease:'power2.in'},x); tl.set(el,{visibility:'hidden'},x+.26); }
});
document.querySelectorAll('.ap').forEach(el=>{ const o=parseFloat(el.getAttribute('opacity')||1); gsap.set(el,{opacity:0}); tl.to(el,{opacity:o,duration:.18,ease:'power2.out'},parseFloat(el.dataset.t)); });
document.querySelectorAll('.esc').forEach(el=>{ tl.to(el,{attr:{width:parseFloat(el.dataset.w)},duration:parseFloat(el.dataset.d||.3),ease:'power1.inOut'},parseFloat(el.dataset.t)); });
document.querySelectorAll('.pop').forEach(el=>{ const t=parseFloat(el.dataset.t); gsap.set(el,{opacity:0,scale:.45,svgOrigin:'0 0'});
  tl.to(el,{opacity:1,duration:.1,ease:'power2.out'},t); tl.to(el,{scale:1,duration:.34,ease:'back.out(2.4)'},t); });
// cámara
const golpe=(t,a)=>{tl.to(C,{sh:-a,duration:.045,ease:'power2.out'},t); tl.to(C,{sh:0,duration:.34,ease:'power4.out'},t+.045);};
K.cam.forEach((q,i)=>{ if(!i) return; const p=K.cam[i-1];
  tl.fromTo(C,{x:p.x,y:p.y,s:p.s},{x:q.x,y:q.y,s:q.s,duration:q.t-p.t,ease:q.e,immediateRender:false},p.t); });
// agujas
K.ang.forEach(([i,t,d,a,b,e])=>{ const f={},g={duration:d,ease:e,immediateRender:false}; f['a'+i]=a; g['a'+i]=b; tl.fromTo(A,f,g,t); });
K.jit.forEach(([i,t0,t1,amp])=>{ const n=Math.max(1,Math.round((t1-t0)/.1333)), f={},g={duration:.1333,ease:'sine.inOut',repeat:n-1,yoyo:true,immediateRender:false}, z={};
  f['j'+i]=-amp; g['j'+i]=amp; z['j'+i]=0; tl.fromTo(J,f,g,t0); tl.set(J,z,t0+n*.1333+.001); });
// testigos: encendido del tablero y reserva de caja
tl.fromTo('#btn',{scale:1},{scale:.9,duration:.09,ease:'power2.in',svgOrigin:'0 0',immediateRender:false},1.72);
tl.fromTo('#btn',{scale:.9},{scale:1,duration:.36,ease:'back.out(2.6)',svgOrigin:'0 0',immediateRender:false},1.81);
tl.fromTo('#onda',{attr:{r:92},opacity:.9},{attr:{r:156},opacity:0,duration:.6,ease:'power2.out',immediateRender:false},1.8);
tl.set('#led',{opacity:1},1.81); golpe(1.8,2.5);
for(let n=0;n<6;n++){ tl.set('#lm'+n,{opacity:1},1.9+.06*n); tl.set('#lm'+n,{opacity:0},2.72+.02*n); }
for(let t=15.95;t<19.4;t+=.3){ tl.set('#testigo',{opacity:1},t); tl.set('#testigo',{opacity:0},t+.17); }
golpe(15.95,3);
// barras de antigüedad
K.bar.forEach(([r,t,d,a,b,e])=>{ tl.fromTo('#br'+r,{attr:{width:a}},{attr:{width:b},duration:d,ease:e,immediateRender:false},t); });
// los gajos grandes se asoman cuando la aguja los señala
K.pulso.forEach(([j,t])=>{ const u=K.pul[j]; tl.fromTo('#gj'+j,{x:0,y:0},{x:u[0]*7,y:u[1]*7,duration:.2,ease:'power2.out',immediateRender:false},t); tl.fromTo('#gj'+j,{x:u[0]*7,y:u[1]*7},{x:0,y:0,duration:.5,ease:'power2.inOut',immediateRender:false},t+.2); });
// los rótulos de cada acercamiento se van con la cámara
tl.to('#an0',{autoAlpha:0,duration:.16,ease:'power2.in'},K.T2-.12); tl.to('#an1',{autoAlpha:0,duration:.16,ease:'power2.in'},K.T3-.12); tl.to('#an2',{autoAlpha:0,duration:.16,ease:'power2.in'},K.TD0-.1);
golpe(18.5,4); golpe(18.76,3);
tl.to('#logo',{opacity:1,duration:.3},K.TCAR+.35);
// titulares (fijos a la pantalla)
const f1=M.porPalabra('#t1',0.10); M.quieto('#t1',f1+0.05,2.9); M.sale('#t1',K.T1+.03,{dur:.15});
// fichas de los titulares: una frase resaltada por titular. La de «tres números.» nace blanca (portada) y se vuelve dorada con el arranque.
const ficha=(id,t)=>tl.fromTo(id+' .fb',{scaleX:0},{scaleX:1,duration:.24,ease:'power2.out',transformOrigin:'0% 50%',immediateRender:false},t);
ficha('#f1',.50);                                   // la letra de la ficha es negra: la ficha la descubre al pasar
tl.fromTo('#f1 .fb',{backgroundColor:'#FFFFFF'},{backgroundColor:'#D5B84F',duration:.3,ease:'power1.inOut',immediateRender:false},1.84);
ficha('#f5',17.26);
ficha('#f6',K.T6+1.08);
// las agujas se vuelven doradas cuando el tablero enciende
[0,1,2].forEach(i=>tl.fromTo('#ag'+i+' path',{fill:'#F3F2EE'},{fill:'#D5B84F',duration:.28,ease:'power1.inOut',immediateRender:false},1.9+.07*i));
M.tinta('#t2',3.5,{espera:.12,cada:.07}); M.quieto('#t2',4.4,7.2); M.sale('#t2',7.42,{dur:.16});
M.tinta('#t3',8.0,{espera:.12,cada:.07}); M.quieto('#t3',8.9,11.7); M.sale('#t3',11.92,{dur:.16});
M.tinta('#t4',12.5,{espera:.12,cada:.07}); M.quieto('#t4',13.4,15.3); M.sale('#t4',15.5,{dur:.16});
M.tinta('#t5',17.2,{espera:.12,cada:.1}); M.quieto('#t5',18.0,20.0); M.sale('#t5',K.T6-.03,{dur:.16});
M.linea('#t6a',K.T6+.2,{dur:.2}); M.linea('#t6b',K.T6+1.05,{dur:.2}); M.quieto('#t6',K.T6+1.4,K.dur);
M.listo(K.dur);
window.setT = t => { M.tl.time(Math.max(0, t), false); aplica(); };
window.setT(0);
'''.replace('@@K@@', json.dumps(K))
    rej = ('<pattern id="r40" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="%s" stroke-width="1" opacity=".055"/></pattern>'
           '<pattern id="r200" width="200" height="200" patternUnits="userSpaceOnUse"><path d="M200 0H0V200" fill="none" stroke="%s" stroke-width="1.4" opacity=".10"/></pattern>' % (INK, INK))
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body><div id="papel"></div>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + rej + '</defs><g id="cam">'
         '<rect x="-1000" y="-600" width="3200" height="3400" fill="url(#r40)"/><rect x="-1000" y="-600" width="3200" height="3400" fill="url(#r200)"/>' + svg + '</g></svg>'
         '<div id="marco"></div>'
         '<div class="h" id="t1">Antes de las metas<br>de 2027,<br><em class="f" id="f1"><span class="fb" style="background:#FFFFFF"></span>tres números.</em></div>'
         '<div class="h c" id="t2"><em>1 · Ventas:</em><br>de dónde vinieron,<br>no solo cuánto.</div>'
         '<div class="h c" id="t3"><em>2 · Cobranza:</em><br>cuánto de lo vendido<br>ya es dinero.</div>'
         '<div class="h c" id="t4"><em>3 · Flujo:</em><br>cuántas semanas<br>aguanta tu caja.</div>'
         '<div class="h" id="t5"><em class="f jade" id="f5"><span class="fb"></span>Un tablero,</em><br>no tres reportes.</div>'
         '<div class="h" id="t6" style="visibility:visible"><span class="b" id="t6a">Anótalos hoy.</span><span class="b" id="t6b">Esa es tu <em class="f m" id="f6"><span class="fb"></span>línea base.</em></span></div>'
         '<script>' + open(GSAP).read() + '</script><script>' + open(LETRA).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'plano.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


def muestras(t):
    """Cuántas muestras se promedian en el cuadro (desenfoque de movimiento en los viajes de cámara) y hacia dónde barre."""
    if T2 + .06 <= t < T2B - .05 or T3 + .06 <= t < T3B - .05: return 16, 'h'
    if T1 + .06 <= t < T1B - .05 or T5 + .06 <= t < T5B - .06: return 12, ''
    if TD0 + .05 <= t < TD1 - .05: return 8, ''
    return 1, ''


def filma(html, salida=None, cuadros=None, carpeta=None):
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=2.0)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb', '--disable-background-networking', '--disable-sync', '--disable-component-update', '--no-first-run', '--disable-default-apps'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.goto('file://' + html); pg.wait_for_timeout(600); pg.evaluate('document.fonts.ready')
        pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')

        def foto(t):
            pg.evaluate('setT(%f)' % t)
            return cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg', quality=93), np.uint8), cv2.IMREAD_COLOR)

        def cuadro(n):
            t = n / FPS; k, eje = muestras(t)
            if k == 1:
                im = foto(t)
            else:
                acc = np.zeros((H, W, 3), np.float32)
                for j in range(k):
                    cv2.accumulate(foto(t + (j + .5) / k * 0.6 / FPS), acc)
                im = cv2.convertScaleAbs(acc, alpha=1.0 / k)
                im = cv2.GaussianBlur(im, (0, 0), sigmaX=3.2 if eje == 'h' else 1.2, sigmaY=0.6 if eje == 'h' else 1.2)   # funde las muestras del barrido
            return ac.grano(im, n)
        if cuadros:
            os.makedirs(carpeta, exist_ok=True); rutas = []
            for t in sorted(cuadros):
                r = os.path.join(carpeta, 'c_%s.jpg' % ('%06.3f' % t).replace('.', '_')); cv2.imwrite(r, cuadro(int(round(t * FPS))), [cv2.IMWRITE_JPEG_QUALITY, 90]); rutas.append(r)
            b.close(); return rutas
        t0 = time.time(); tmp = salida[:-4] + '.tmp.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17',
                               '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        N = int(round(DUR * FPS))
        for n in range(N):
            ff.stdin.write(cv2.cvtColor(cuadro(n), cv2.COLOR_BGR2RGB).tobytes())
            if n % 60 == 0: print('cuadro %d de %d · %.0f s' % (n, N, time.time() - t0), flush=True)
        ff.stdin.close(); rc = ff.wait(); b.close()
        if rc == 0: os.replace(tmp, salida)
        print('filmado rc=%d en %.0f s' % (rc, time.time() - t0), flush=True)


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6))))
    elif sys.argv[1] == 'portada':
        r = filma(html, cuadros=[T_PORTADA], carpeta=os.path.join(AQUI, 'rev'))[0]
        im = cv2.imread(r)
        cv2.imwrite(os.path.join(AQUI, 'portada 9x16.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite(os.path.join(AQUI, 'portada 4x5.jpg'), im[285:1635], [cv2.IMWRITE_JPEG_QUALITY, 95])
        cr = im.astype(np.int16).max(axis=2) - im.astype(np.int16).min(axis=2)
        print('portada en %.2f s · diferencia máxima entre canales: %d (0 = gris puro) · pixeles con más de 14: %d' % (T_PORTADA, cr.max(), int((cr > 14).sum())))
    elif sys.argv[1] == 'film':
        final = os.path.join(AQUI, NOMBRE + ' - reel 9x16.mp4')
        filma(html, final)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, NOMBRE + ' - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vf', 'crop=1080:1350:0:285', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final, flush=True)
