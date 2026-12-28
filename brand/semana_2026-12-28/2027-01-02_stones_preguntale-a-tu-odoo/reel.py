"""«Pregúntale a tu Odoo» · reel en PLANO A LÍNEA (STONES) · 25.5 s · 1080×1920 · rejilla a 80 BPM (pulso 0.75 s).
Dibujo de arquitecto en 2D: trazo marfil y un solo acento de oro sobre papel jade. Dos láminas: el escritorio en alzado (A)
y, dentro de la pantalla, el diagrama de instalaciones por donde viaja la pregunta (B). La cámara entra y sale del monitor.

GUION
  0.00–3.75  ESCRITORIO, de noche. La pila de hojas crece, el reporte no termina de cargar, el reloj marca las 9.
             «Nueve de la noche. / El reporte todavía / no sale.»
  3.75–8.10  La cámara se acerca al monitor: se borra la hoja de cálculo, se traza la barra y se teclea la pregunta.
             «¿Y si solo se lo / preguntaras a tu Odoo?»
  8.10–12.0  La cámara entra a la pantalla. De la barra salen tuberías a tres bloques: VENTAS · COBRANZA · INVENTARIO.
             Pulsos de oro van, leen los renglones y vuelven.  «La IA consulta / tus datos.»
  12.0–16.5  La cámara baja con la respuesta: se trazan tres tarjetas, cada una rotulada «Ejemplo».  «Y responde / en segundos.»
  16.5–19.2  Se teclea «¿Qué se está acabando?»; se resalta la tarjeta de INVENTARIO.  «Pregunta con / tus palabras.»
  19.2–20.7  La cámara sale de la pantalla; la pila de hojas se borra.
  20.4–25.5  «En STONES conectamos / tu Odoo con IA.»  Cartela: STONES · Inteligencia artificial en tu Odoo · www.stones.mx
Sale mudo (la música la elige Raúl).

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
INK, ORO, PAPEL, HUECO = '#F4F1E8', '#D5B84F', '#06402F', '#053527'
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
LETRA = '/home/claude/animaciones/movimiento/letra.js'
rnd = random.Random(11)

# ---------- lámina A: el escritorio ----------
G, DY = 1580, 1250                                             # piso y cubierta del escritorio
MX, MY, MW, MH = 226, 866, 516, 318                            # monitor (marco)
SX, SY, SW, SH = MX + 13, MY + 13, MW - 26, MH - 26            # pantalla
MCX, MCY = MX + MW / 2.0, MY + MH / 2.0
PILA_X, N_HOJAS, N_INI = 831, 34, 6
RX, RY, RR = 872, 744, 70                                      # reloj

# ---------- tiempos ----------
T = dict(viaja0=3.75, viaja1=4.5, tabla_x=3.9, barra=4.3, tec1=5.0, envia1=7.55, entra0=8.1, entra1=8.9, tubos=8.7, bloques=8.95, cota=9.7,
         ida=10.0, scan=10.62, vuelta=11.3, llega=11.92, baja0=12.0, baja1=12.75, cards=[12.7, 13.75, 14.8], borra1=16.5, tec2=16.85, envia2=17.92,
         resalta=18.45, sale0=19.35, sale1=20.1, pila_x=20.1, cartela=21.05)
CPS1, CPS2 = 19.0, 22.0
Q1 = ['¿Cuánto vendimos esta semana', 'y quién nos debe?']
Q2 = '¿Qué se está acabando?'

# ---------- letra del plano: clase → (px, peso, espaciado em, mayúsculas, opacidad) ----------
EST = {
    'rot': (30, 400, .20, True, 1.0),       # llamada del reloj
    'q': (38, 400, 0.0, False, 1.0),        # lo que se teclea
    'qi': (36, 400, 0.0, False, 1.0),       # signo de la barra
    'bl': (28, 400, .14, True, 1.0),        # rótulo de bloque
    'cota': (28, 400, .26, True, 1.0),      # cota «Tu Odoo»
    'cl': (28, 400, .18, True, 1.0),        # rótulo de tarjeta
    'fl': (28, 400, .16, True, 1.0),        # «Consulta» / «Respuesta»
    'ia': (31, 500, .05, True, 1.0),        # nodo IA
    'ej': (28, 400, .12, True, 1.0),        # «Ejemplo»
    'c1': (34, 300, .01, False, .92),       # renglón 1 de tarjeta
    'c2': (42, 400, 0.0, False, 1.0),       # renglón 2 de tarjeta
    'ab': (30, 400, .04, False, 1.0),       # A / B
    'val': (34, 400, .04, False, 1.0),      # cartela
}
PESO = {300: 'Light', 400: 'Regular', 500: 'Medium'}


def fuente(peso, _c={}):
    if peso not in _c: _c[peso] = ImageFont.truetype(ASS + 'Poppins-%s.ttf' % PESO[peso], 100)
    return _c[peso]


def ancho_de(s, cls):
    px, peso, tr, up = EST[cls][:4]
    if up: s = s.upper()
    return (fuente(peso).getlength(s) / 100.0 + tr * len(s)) * px


esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def at(t=None, d=None, x=None, cls='', xd=None):
    """Atributos de animación: t = cuándo se traza, d = cuánto tarda, x = cuándo se borra (xd = cuánto tarda en borrarse)."""
    s = ' class="ln%s%s"' % (' tr' if (t is not None or x is not None) else '', (' ' + cls) if cls else '')
    if t is not None: s += ' data-t="%.3f"' % t
    if d is not None: s += ' data-d="%.3f"' % d
    if x is not None: s += ' data-x="%.3f"' % x
    if xd is not None: s += ' data-xd="%.3f"' % xd
    return s


def L(x1, y1, x2, y2, w=2.0, op=1.0, c=INK, t=None, d=None, x=None, dash=None, over=0.0, cls='', xd=None):
    """Línea con pulso de mano: un arco apenas perceptible y, si se pide, las puntas pasadas como en un croquis."""
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1.0
    if over:
        a, b = over * rnd.uniform(.5, 1.2), over * rnd.uniform(.5, 1.2)
        x1, y1, x2, y2 = x1 - dx / n * a, y1 - dy / n * a, x2 + dx / n * b, y2 + dy / n * b
    j = min(1.5, n * 0.004) * rnd.uniform(-1, 1)
    mx, my = (x1 + x2) / 2 - dy / n * j, (y1 + y2) / 2 + dx / n * j
    return '<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" stroke="%s" style="--w:%.2f" opacity="%.2f" fill="none"%s%s/>' % (
        x1, y1, mx, my, x2, y2, c, w, op, ' stroke-dasharray="%s"' % dash if dash else '', at(t, d, x, cls, xd))


def P(dd, w=2.0, op=1.0, c=INK, t=None, d=None, x=None, fill='none', dash=None, cls='', xd=None, extra=''):
    return '<path d="%s" stroke="%s" style="--w:%.2f" opacity="%.2f" fill="%s"%s%s %s/>' % (dd, c, w, op, fill, ' stroke-dasharray="%s"' % dash if dash else '', at(t, d, x, cls, xd), extra)


def rrect(x, y, w, h, r):
    return 'M%.1f %.1f H%.1f Q%.1f %.1f %.1f %.1f V%.1f Q%.1f %.1f %.1f %.1f H%.1f Q%.1f %.1f %.1f %.1f V%.1f Q%.1f %.1f %.1f %.1f Z' % (
        x + r, y, x + w - r, x + w, y, x + w, y + r, y + h - r, x + w, y + h, x + w - r, y + h, x + r, x, y + h, x, y + h - r, y + r, x, y, x + r, y)


def texto(x, y, s, cls, t=None, anchor='start', extra='', ap=None, d=None):
    """Texto del plano. Con t, se escribe de izquierda a derecha (recorte que crece); con ap, aparece."""
    px = EST[cls][0]
    c = cls
    if ap is not None: c += ' ap'; extra += ' data-t="%.3f"' % ap
    if t is None:
        return '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" %s>%s</text>' % (x, y, c, anchor, extra, esc(s))
    i = texto.n = getattr(texto, 'n', 0) + 1
    an = ancho_de(s, cls) + 12
    x0 = x if anchor == 'start' else (x - an if anchor == 'end' else x - an / 2)
    dd = d or max(.22, min(.5, an / 900.0))
    return ('<clipPath id="ct%d"><rect class="esc" data-t="%.3f" data-w="%.1f" data-d="%.2f" x="%.1f" y="%.1f" width="0" height="%.1f"/></clipPath>'
            '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" clip-path="url(#ct%d)" %s>%s</text>') % (i, t, an, dd, x0 - 6, y - px * 1.15, px * 1.6, x, y, c, anchor, i, extra, esc(s))


def teclea(grupo, x, y, s, cls, t0, cps):
    """Texto que se teclea: cada letra con su x (medida con la fuente) y su instante. Devuelve el SVG y la ruta del cursor."""
    px, peso, tr = EST[cls][:3]
    f = fuente(peso)
    sp, car = [], []
    for i, ch in enumerate(s):
        ti = t0 + i / cps
        if ch != ' ':
            sp.append('<tspan x="%.1f" class="tc" data-t="%.3f" data-g="%s">%s</tspan>' % (x + (f.getlength(s[:i]) / 100.0 + tr * i) * px, ti, grupo, esc(ch)))
        car.append((round(ti, 3), round(x + (f.getlength(s[:i + 1]) / 100.0 + tr * (i + 1)) * px + 3, 1), y - px * .9))
    return '<text y="%.1f" class="%s">%s</text>' % (y, cls, ''.join(sp)), car


def tubo(d, t=None, dur=None, x=None):
    """Tubería a doble línea: el mismo eje trazado dos veces (contorno y hueco)."""
    return P(d, 13, t=t, d=dur, x=x, cls='tb'), P(d, 9.8, c=HUECO, t=t, d=dur, x=x, cls='tb')


def pulso(d, t, dur=.6, rev=False, w=5.2, largo=64):
    return '<path d="%s" class="ln pu" stroke="%s" style="--w:%.1f" fill="none" data-t="%.3f" data-d="%.3f" data-s="%d"%s/>' % (d, ORO, w, t, dur, largo, ' data-r="1"' if rev else '')


# =====================================================================================================================
def bola(cx, cy, r, x=None):
    """Hoja hecha bola: polígono irregular con dos dobleces."""
    pts = []
    for k in range(9):
        a = math.radians(k * 40 + rnd.uniform(-9, 9)); rr = r * rnd.uniform(.74, 1.08)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d = 'M' + ' L'.join('%.1f %.1f' % p for p in pts) + ' Z'
    return P(d, 1.4, fill=PAPEL, x=x, xd=.22) + P('M%.1f %.1f L%.1f %.1f L%.1f %.1f M%.1f %.1f L%.1f %.1f' % (pts[1] + (cx + r * .1, cy - r * .1) + pts[5] + (cx + r * .1, cy - r * .1) + pts[7]), .9, .7, x=x, xd=.18)


def mundo_a():
    """El escritorio de un director, de noche, en alzado."""
    o, hojas = [], []
    # ---------- piso, rayado, zoclo ----------
    s = [L(-700, G, 1800, G, 3), L(-700, G - 34, 1800, G - 34, 1.0, .4)]
    hat = ''.join(L(x, G, x - 1100, G + 1100, 1.0, .26) for x in range(-700, 2900, 26))
    s.append('<clipPath id="suelo"><rect x="-700" y="%d" width="2500" height="1200"/></clipPath><g clip-path="url(#suelo)">%s</g>' % (G + 2, hat))
    for (x, y, r) in ((120, G + 90, 9), (300, G + 200, 6), (470, G + 60, 5), (210, G + 300, 11), (520, G + 250, 7), (900, G + 280, 9), (1010, G + 120, 6), (700, G + 170, 6), (820, G + 70, 7)):
        s.append('<circle cx="%d" cy="%d" r="%d" stroke="%s" class="ln" style="--w:1.1" fill="none" opacity=".4"/>' % (x, y, r, INK))
    o.append('<g id="piso">%s</g>' % ''.join(s))

    # ---------- bajo el escritorio: el cesto con los intentos (se borra al final, junto con la pila) ----------
    tb = T['pila_x'] + .3
    c = [P('M800 1474 L812 %d H880 L892 1474 Z' % G, 2.0, x=tb + .1, xd=.3), L(793, 1474, 899, 1474, 2.8, x=tb + .1, xd=.2)]
    for x in (824, 846, 868): c.append(L(x - (846 - x) * .2, 1484, x, G - 7, .9, .55, x=tb + .1, xd=.2))
    c += [bola(826, 1461, 15, tb), bola(860, 1454, 18, tb + .03), bola(879, 1466, 11, tb + .06), bola(744, G - 15, 15, tb + .09), bola(706, G - 11, 11, tb + .12)]
    o.append('<g id="cesto">%s</g>' % ''.join(c))

    # ---------- escritorio ----------
    d = [L(96, DY, 984, DY, 3, over=9), L(96, DY + 14, 984, DY + 14, 1.6, over=4), L(96, DY, 96, DY + 14, 2.2), L(984, DY, 984, DY + 14, 2.2)]
    d += [L(178, DY + 14, 178, DY + 46, 1.3), L(902, DY + 14, 902, DY + 46, 1.3), L(178, DY + 46, 902, DY + 46, 1.6)]
    d += [P('M236 %d H470 V%d H236 Z' % (DY + 20, DY + 40), 1.0, .8), L(336, DY + 30, 370, DY + 30, 2.2)]                    # cajón
    for xa, xb, xc, xd_ in ((150, 140, 178, 162), (930, 940, 902, 918)):
        d += [L(xa, DY + 14, xb, G, 2.4), L(xc, DY + 46, xd_, G, 2.4), L(min(xb, xd_) - 8, G, max(xb, xd_) + 8, G, 3.4)]
    o.append('<g id="mesa">%s</g>' % ''.join(d))

    # ---------- monitor, teclado y ratón ----------
    m = [P(rrect(MX, MY, MW, MH, 12), 2.8), P(rrect(SX, SY, SW, SH, 4), 1.2, .85)]
    m += [L(MCX - 14, MY + MH, MCX - 14, DY - 16, 1.8), L(MCX + 14, MY + MH, MCX + 14, DY - 16, 1.8), P('M%d %d L%d %d H%d L%d %d' % (MCX - 74, DY, MCX - 58, DY - 16, MCX + 58, MCX + 74, DY), 2.2)]
    m.append('<circle cx="%.1f" cy="%.1f" r="2.2" fill="%s" opacity=".85"/>' % (MCX, MY + MH - 6.5, INK))
    m.append(P('M%d %d H%d L%d %d H%d Z' % (MCX - 86, DY - 10, MCX + 86, MCX + 91, DY, MCX - 91), 1.6, fill=PAPEL))
    m += [L(x, DY - 8.5, x, DY - 4.5, .8, .7) for x in range(int(MCX) - 74, int(MCX) + 80, 13)]
    m.append(P('M%d %d q2 -11 14 -11 q12 0 14 11 Z' % (MCX + 112, DY), 1.5, fill=PAPEL))
    q = Q1[0] + ' ' + Q1[1]
    for i, ch in enumerate(q):
        an = 42 if ch == ' ' else 9
        x = MCX - an / 2.0 if ch == ' ' else MCX - 74 + 13 * rnd.randrange(12) + 2
        m.append('<rect class="tk" data-t="%.3f" x="%.1f" y="%.1f" width="%d" height="5" fill="%s" opacity="0"/>' % (T['tec1'] + i / CPS1, x, DY - 9, an, ORO))
    m.append('<rect class="tk" data-t="%.3f" data-d=".16" x="%.1f" y="%.1f" width="20" height="5" fill="%s" opacity="0"/>' % (T['envia1'] - .03, MCX + 62, DY - 9, ORO))
    o.append('<g id="monitor">%s</g>' % ''.join(m))

    # ---------- taza con vapor ----------
    z = [P('M140 1204 V1240 Q140 1250 150 1250 H172 Q182 1250 182 1240 V1204 Z', 1.8), P('M140 1212 q-16 0 -16 12 q0 12 16 12', 1.5), L(136, 1204, 186, 1204, 1.6)]
    for i, x in enumerate((152, 170)):
        z.append('<path d="M%d 1194 q-9 -12 0 -24 q9 -12 0 -24 q-9 -12 0 -24" class="ln vapor" stroke="%s" style="--w:1.3" fill="none" opacity=".7" data-f="%d"/>' % (x, INK, i))
    o.append('<g id="taza">%s</g>' % ''.join(z))

    # ---------- lámpara (la única luz: oro) ----------
    bx, by = 944, DY - 12
    ex, ey = 974, 1008                                         # codo
    jx, jy = 850, 884                                          # articulación de la pantalla
    dn = math.hypot(-.22, .975); ux, uy = -.22 / dn, .975 / dn  # hacia dónde alumbra
    nx, ny = uy, -ux

    def brazo(x1, y1, x2, y2):
        n = math.hypot(x2 - x1, y2 - y1); px, py = -(y2 - y1) / n * 3.6, (x2 - x1) / n * 3.6
        return L(x1 + px, y1 + py, x2 + px, y2 + py, 1.7) + L(x1 - px, y1 - py, x2 - px, y2 - py, 1.7)
    a1 = (jx + 6 * ux + 12 * nx, jy + 6 * uy + 12 * ny); a2 = (jx + 6 * ux - 12 * nx, jy + 6 * uy - 12 * ny)
    b1 = (jx + 54 * ux + 37 * nx, jy + 54 * uy + 37 * ny); b2 = (jx + 54 * ux - 37 * nx, jy + 54 * uy - 37 * ny)
    xl, yl, xr, yr = b2[0], b2[1], b1[0], b1[1]
    luz = ['<path d="M%.1f %.1f L%.1f %d L%.1f %d L%.1f %.1f Z" fill="%s" opacity=".10"/>' % (xl, yl, 764, DY, 900, DY, xr, yr, ORO)]
    luz += [L(xl, yl, 764, DY, 1.4, .95, c=ORO, dash='3 9'), L(xr, yr, 900, DY, 1.4, .95, c=ORO, dash='3 9')]
    for k in (.25, .5, .75):
        qx, qy = xl + (xr - xl) * k, yl + (yr - yl) * k
        luz.append(L(qx + 8 * ux, qy + 8 * uy, 764 + 136 * k, DY, 1.0, .55, c=ORO, dash='2 12'))
    lm = [P('M%d %d L%d %d H%d L%d %d' % (bx - 36, DY, bx - 28, by, bx + 28, bx + 36, DY), 2.2), brazo(bx, by, ex, ey), brazo(ex, ey, jx, jy)]
    lm.append('<circle cx="%d" cy="%d" r="7.5" stroke="%s" class="ln" style="--w:1.8" fill="%s"/><circle cx="%d" cy="%d" r="6" stroke="%s" class="ln" style="--w:1.8" fill="%s"/>' % (ex, ey, INK, PAPEL, jx, jy, INK, PAPEL))
    lm.append(P('M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z' % (a1[0], a1[1], b1[0], b1[1], b2[0], b2[1], a2[0], a2[1]), 2.2, fill=PAPEL))
    lm.append(P('M%.1f %.1f Q%.1f %.1f %.1f %.1f' % (b1[0] - 16 * nx, b1[1] - 16 * ny, (b1[0] + b2[0]) / 2 + 17 * ux, (b1[1] + b2[1]) / 2 + 17 * uy, b2[0] + 16 * nx, b2[1] + 16 * ny), 1.6, c=ORO))
    # ---------- la pila de hojas que crece ----------
    hs, y = [], DY - 1.0
    for i in range(N_HOJAS):
        gr = rnd.choice((4.6, 4.6, 5.0, 5.4, 8.0)) if i else 5.0
        an = rnd.uniform(118, 136); cx = PILA_X + rnd.uniform(-10, 10); r = rnd.uniform(-1.3, 1.3)
        y -= gr + .8
        cuerpo = P('M%.1f %.1f H%.1f V%.1f H%.1f Z' % (-an / 2, 0, an / 2, gr, -an / 2), 1.15, fill=PAPEL)
        if gr > 7: cuerpo += L(an / 2 - 30, 0, an / 2 - 30, gr, .9, .8) + L(an / 2 - 16, 0, an / 2 - 16, gr, .9, .8)          # una carpeta, de vez en cuando
        hs.append('<g transform="translate(%.1f %.1f) rotate(%.2f)"><g id="hj%d">%s</g></g>' % (cx, y, r, i, cuerpo))
        hojas.append(dict(id='hj%d' % i, t=None if i < N_INI else round(.22 + (i - N_INI) * (3.6 / (N_HOJAS - N_INI)), 3), r=round(rnd.uniform(-9, 9), 1)))
    o.append('<g id="pila">%s</g>' % ''.join(hs))

    o.append('<g id="lampara"><g id="luz">%s</g>%s</g>' % (''.join(luz), ''.join(lm)))


    # ---------- reloj de pared: las 9 ----------
    r = ['<circle cx="%d" cy="%d" r="%d" stroke="%s" class="ln" style="--w:2.6" fill="none"/><circle cx="%d" cy="%d" r="%d" stroke="%s" class="ln" style="--w:1" fill="none" opacity=".8"/>' % (RX, RY, RR, INK, RX, RY, RR - 7, INK)]
    for k in range(12):
        a = math.radians(k * 30); c_, s_ = math.sin(a), -math.cos(a); gr = k % 3 == 0
        r.append(L(RX + c_ * (RR - (22 if gr else 16)), RY + s_ * (RR - (22 if gr else 16)), RX + c_ * (RR - 11), RY + s_ * (RR - 11), 2.2 if gr else 1.1, 1 if gr else .8))
    r.append(L(RX, RY, RX - 36, RY, 3.4)); r.append(L(RX, RY, RX, RY - 49, 2.2))
    r.append('<g id="segundero">%s</g>' % L(RX, RY + 13, RX, RY - 54, 1.0, c=ORO))
    r.append('<circle cx="%d" cy="%d" r="4" fill="%s"/>' % (RX, RY, INK))
    # llamada «21:00 h», sobre el reloj
    ys = RY - RR - 20
    r.append(L(RX, RY - RR - 3, RX, ys, 1.4, t=.8, d=.1)); r.append(L(RX - 86, ys, RX + 86, ys, 1.5, t=.88, d=.24))
    r.append(texto(RX + 3, ys - 13, '21:00 h', 'rot', t=1.05, anchor='middle'))
    o.append('<g id="reloj">%s</g>' % ''.join(r))

    # ---------- detalle ampliado: el reporte sigue cargando (se borra cuando la cámara se va al monitor) ----------
    lx, ly, lr, tl_ = 262, 742, 88, .45
    dt = ['<circle cx="%.1f" cy="%.1f" r="62" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.6" fill="none" stroke-dasharray="8 7"/>' % (MCX, MCY, INK, tl_),
          L(MCX - 46, MCY - 42, lx + lr * .62, ly + lr * .79, 1.3, .9, t=tl_ + .08, d=.3)]
    fila = ''.join(L(lx - 120, ly + yy, lx + 120, ly + yy, 1.2, .5) for yy in (-64, -22, 22, 64)) + L(lx - 34, ly - 110, lx - 34, ly + 110, 1.2, .5) + L(lx + 58, ly - 110, lx + 58, ly + 110, 1.2, .5)
    fila += L(lx - 24, ly - 43, lx + 30, ly - 43, 3.0, .55) + L(lx - 110, ly, lx - 60, ly, 3.0, .55) + L(lx + 68, ly + 43, lx + 104, ly + 43, 3.0, .55)
    dt.append('<clipPath id="lupa"><circle cx="%d" cy="%d" r="%d"/></clipPath><circle cx="%d" cy="%d" r="%d" fill="%s" class="ap" data-t="%.2f"/><g clip-path="url(#lupa)"><g class="ap" data-t="%.2f">%s'
              '<circle cx="%d" cy="%d" r="52" fill="%s"/><g id="lupaSpin">%s</g></g></g>' % (lx, ly, lr, lx, ly, lr, PAPEL, tl_ + .3, tl_ + .42, fila, lx, ly, PAPEL, P('M%d %d a36 36 0 1 1 -36 36' % (lx, ly - 36), 5.0, c=ORO)))
    dt.append(P('M%d %d a%d %d 0 1 1 -0.1 0 Z' % (lx, ly - lr, lr, lr), 2.8, t=tl_ + .26, d=.5))
    dt.append(texto(lx + lr + 22, ly + 11, 'Cargando…', 'rot', t=tl_ + .7))
    o.append('<g id="detalle">%s</g>' % ''.join(dt))

    # ---------- cartela, bajo el escritorio ----------
    kx, ky, kw, tc = 200, 1322, 680, T['cartela']
    filas = (88, 64, 64)
    k = [P('M%d %d h%d v%d h%d Z' % (kx, ky, kw, sum(filas), -kw), 2.4, t=tc, d=.7), P('M%d %d h%d v%d h%d Z' % (kx + 7, ky + 7, kw - 14, sum(filas) - 14, -kw + 14), .9, .6, t=tc + .2, d=.7)]
    k += [L(kx + 7, ky + 88, kx + kw - 7, ky + 88, 1.5, t=tc + .4, d=.3), L(kx + 7, ky + 152, kx + kw - 7, ky + 152, 1.5, t=tc + .52, d=.3)]
    k.append('<image id="logo" href="file://%slogo_white.png" x="%d" y="%d" width="262" opacity="0"/>' % (ASS, kx + 28, ky + 25))
    k.append('<rect x="%d" y="%d" width="74" height="74" fill="%s" class="ap" data-t="%.2f"/>' % (kx + kw - 81, ky + 7, ORO, tc + .7))
    k.append('<g id="flechaK">%s</g>' % P('M%d %d h34 M%d %d l14 14 l-14 14' % (kx + kw - 61, ky + 44, kx + kw - 41, ky + 30), 2.6, c=PAPEL, t=tc + .85, d=.25))
    k.append(texto(kx + 28, ky + 88 + 44, 'Inteligencia artificial en tu Odoo', 'val', t=tc + .75))
    k.append(texto(kx + 28, ky + 152 + 43, 'www.stones.mx', 'val', t=tc + 1.05))
    o.append('<g id="cartela">%s</g>' % ''.join(k))
    return ''.join(o), hojas


# =====================================================================================================================
BX0, BX1, BY0, BY1 = 100, 980, 340, 500                        # la barra para preguntar
BLK = [(100, 'Ventas'), (404, 'Cobranza'), (708, 'Inventario')]   # bloques: x, rótulo
BLY0, BLY1, BLW = -330, -30, 272
MAN, VAL, NIA = 222, 132, 281                                  # colector, válvulas y nodo IA (alturas)
CY = [550, 772, 994]                                           # tarjetas
CH = 204
CAM3, CAM4 = -30, 904                                          # altura de cámara en el encuadre de los bloques y en el de las tarjetas
RIS = (236, 540, 844)                                          # ejes de las tres bajantes


def mundo_b():
    """Lo que pasa dentro de la pantalla: barra, tuberías, bloques y tarjetas."""
    o, car = [], []
    # ---------- al principio: la hoja de cálculo que no termina de cargar (se borra cuando se manda la pregunta) ----------
    tx = T['envia1'] + .06
    X0, X1, Y0, Y1, NR = 112, 968, 176, 664, 7
    col = [X0, 356, 560, 764, X1]
    tb = []
    for r in range(NR + 1):
        y = Y0 + (Y1 - Y0) * r / float(NR); g = r in (0, 1, NR)
        tb.append(L(X0, y, X1, y, 2.0 if g else 1.1, .95 if g else .6, x=tx + .025 * r, xd=.24))
    for i, c in enumerate(col):
        tb.append(L(c, Y0, c, Y1, 2.0 if i in (0, 4) else 1.1, .95 if i in (0, 4) else .6, x=tx + .03 * i, xd=.24))
    for r in range(NR):
        y = Y0 + (Y1 - Y0) * (r + .5) / float(NR)
        for c in range(4):
            if r == 0: tb.append(L(col[c] + 22, y, col[c] + 22 + (120, 90, 104, 70)[c], y, 4.2, .9, x=tx + .04 * c, xd=.2))
            elif rnd.random() < (.8 if r < 3 else .3): tb.append(L(col[c] + 22, y, col[c] + 22 + rnd.uniform(44, 140), y, 2.4, .5, x=tx + .02 * (r + c), xd=.2))
    sp = '<g id="carga"><circle cx="540" cy="420" r="104" fill="%s" stroke="%s" class="ln" style="--w:1.4"/><g id="spin">%s</g></g>' % (PAPEL, INK, P('M540 350 a70 70 0 1 1 -70 70', 6))
    o.append('<g id="tabla">%s%s</g>' % (''.join(tb), sp))

    # ---------- tuberías (debajo de todo lo demás) ----------
    RUTA = ['M540 %d V%d H%d Q%d %d %d %d V%d' % (BY0, MAN, RIS[0] + 16, RIS[0], MAN, RIS[0], MAN - 16, BLY1), 'M540 %d V%d' % (BY0, BLY1),
            'M540 %d V%d H%d Q%d %d %d %d V%d' % (BY0, MAN, RIS[2] - 16, RIS[2], MAN, RIS[2], MAN - 16, BLY1)]
    STUB = ['M540 %d V%d' % (BY1, CY[0]), 'M540 %d V%d' % (CY[0] + CH, CY[1]), 'M540 %d V%d' % (CY[1] + CH, CY[2])]
    tt = T['tubos']
    fu, de = [], []
    for i, d in enumerate(RUTA):
        a, b = tubo(d, t=tt, dur=(.62, .45, .62)[i]); fu.append(a); de.append(b)
    br = []                                                    # bridas
    for x in RIS:
        br += [L(x - 13, MAN - 34, x + 13, MAN - 34, 2.0, t=tt + .5, d=.08), L(x - 13, MAN - 40, x + 13, MAN - 40, 2.0, t=tt + .52, d=.08),
               L(x - 13, BLY1 + 26, x + 13, BLY1 + 26, 2.0, t=tt + .6, d=.08), L(x - 13, BLY1 + 32, x + 13, BLY1 + 32, 2.0, t=tt + .62, d=.08)]
    for x in (388, 692): br += [L(x - 3, MAN - 13, x - 3, MAN + 13, 2.0, t=tt + .45, d=.08), L(x + 3, MAN - 13, x + 3, MAN + 13, 2.0, t=tt + .47, d=.08)]
    o.append('<g id="tubosA">%s%s%s</g>' % (''.join(fu), ''.join(de), ''.join(br)))
    fu, de = [], []
    ts = [T['baja0'] + .35, T['cards'][1] - .22, T['cards'][2] - .22]
    for i, d in enumerate(STUB):
        a, b = tubo(d, t=ts[i], dur=.16); fu.append(a); de.append(b)
    o.append('<g id="tubosS">%s%s</g>' % (''.join(fu), ''.join(de)))
    pu = []
    for i, d in enumerate(RUTA):
        pu.append(pulso(d, T['ida'] + .09 * i, .6)); pu.append(pulso(d, T['vuelta'] + .09 * i, .6, rev=True))
        pu.append(pulso(d, T['ida'] + .22 + .09 * i, .6, largo=18)); pu.append(pulso(d, T['vuelta'] + .22 + .09 * i, .6, rev=True, largo=18))
    pu.append(pulso(RUTA[2], T['envia2'] + .04, .27)); pu.append(pulso(RUTA[2], T['envia2'] + .29, .25, rev=True))
    for i, d in enumerate(STUB):
        pu.append(pulso(d, ts[i] + .12, .2, largo=30)); pu.append(pulso(d, T['envia2'] + .4 + .06 * i, .13, largo=30))
    o.append('<g id="pulsos">%s</g>' % ''.join(pu))
    # válvulas
    v = []
    for i, x in enumerate(RIS):
        v.append('<g class="ap" data-t="%.2f">%s%s<g id="vh%d">%s</g></g>' % (tt + .5 + .08 * i, P('M%d %d H%d L%d %d H%d Z' % (x - 17, VAL - 19, x + 17, x - 17, VAL + 19, x + 17), 2.0, fill=PAPEL),
                                                                            L(x + 2, VAL, x + 42, VAL, 1.8), i, L(x + 42, VAL - 14, x + 42, VAL + 14, 3.2)))
    # «Consulta» sube, «Respuesta» baja
    for ident, s_, xc, arr in (('lbC', 'Consulta', 388, 'M%.1f 42 l9.5 -19 l9.5 19 Z'), ('lbR', 'Respuesta', 692, 'M%.1f 23 l9.5 19 l9.5 -19 Z')):
        w = ancho_de(s_, 'fl'); x0 = xc - (w + 30) / 2.0
        v.append('<g id="%s" opacity="0"><path id="%sa" d="%s" fill="%s"/>%s</g>' % (ident, ident, arr % x0, ORO, texto(x0 + 30, 43, s_, 'fl')))
    o.append('<g id="valvulas">%s</g>' % ''.join(v))
    # nodo IA: lo que mueve la pregunta por la tubería
    n = ['<circle id="iaR" cx="540" cy="%d" r="34" fill="none" stroke="%s" class="ln" style="--w:2.2" opacity="0"/>' % (NIA, ORO),
         '<circle cx="540" cy="%d" r="34" fill="%s" class="ap" data-t="%.2f"/>' % (NIA, PAPEL, tt + .28),
         '<circle id="iaO" cx="540" cy="%d" r="34" fill="%s" opacity="0"/>' % (NIA, ORO),
         P('M540 %d a34 34 0 1 1 -0.1 0 Z' % (NIA - 34), 2.8, c=ORO, t=tt + .28, d=.4),
         texto(541.5, NIA + 11, 'IA', 'ia', anchor='middle', ap=tt + .55, extra='id="iaT"')]
    o.append('<g id="ia">%s</g>' % ''.join(n))

    # ---------- la barra ----------
    tb_ = T['barra']
    b = ['<path d="%s" fill="%s" class="ap" data-t="%.2f"/>' % (rrect(BX0, BY0, BX1 - BX0, BY1 - BY0, 30), PAPEL, tb_ + .3),
         P(rrect(BX0, BY0, BX1 - BX0, BY1 - BY0, 30), 2.8, t=tb_, d=.6), P(rrect(BX0, BY0, BX1 - BX0, BY1 - BY0, 30), 4.2, c=ORO, extra='id="barraOro"', op=0)]
    b.append('<circle cx="158" cy="420" r="27" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.8" fill="none"/>' % (INK, tb_ + .3) + texto(158, 433, '?', 'qi', anchor='middle', ap=tb_ + .36))
    b.append('<circle id="envO" cx="916" cy="420" r="38" fill="%s" opacity="0"/><circle cx="916" cy="420" r="38" stroke="%s" class="ln ap" data-t="%.2f" style="--w:2" fill="none"/>' % (ORO, INK, tb_ + .42))
    b.append('<g id="envF">%s</g>' % P('M901 420 H931 M918 407 L931 420 L918 433', 2.6, t=tb_ + .5, d=.2))
    b.append('<circle id="envA" cx="916" cy="420" r="38" stroke="%s" class="ln" style="--w:2.4" fill="none" opacity="0"/>' % ORO)
    s1, c1 = teclea('q1', 206, 409, Q1[0], 'q', T['tec1'], CPS1)
    s2, c2 = teclea('q1', 206, 461, Q1[1], 'q', T['tec1'] + (len(Q1[0]) + 1) / CPS1, CPS1)
    s3, c3 = teclea('q2', 206, 434, Q2, 'q', T['tec2'], CPS2)
    car = [(tb_ + .55, 206, 409 - 34.2)] + c1 + c2 + [(T['borra1'] + .32, 206, 434 - 34.2)] + c3
    b.append(s1 + s2 + s3 + '<rect id="cursor" x="206" y="375" width="3.6" height="44" fill="%s" opacity="0"/>' % ORO)
    o.append('<g id="barra">%s</g>' % ''.join(b))

    # ---------- los tres bloques: tu Odoo ----------
    bl = []
    for i, (x, nom) in enumerate(BLK):
        t0 = T['bloques'] + .14 * i; cx = x + BLW // 2
        g = [P('M%d %d H%d V%d H%d V%d H%d' % (cx, BLY1, x, BLY0, x + BLW, BLY1, cx), 2.8, t=t0, d=.6)]
        g.append(P('M%d %d H%d V%d H%d Z' % (x + 7, BLY0 + 7, x + BLW - 7, BLY1 - 7, x + 7), .9, .55, t=t0 + .15, d=.6))
        g.append(L(x + 7, BLY0 + 60, x + BLW - 7, BLY0 + 60, 1.4, t=t0 + .3, d=.25))
        g.append(texto(cx + 2, BLY0 + 43, nom, 'bl', t=t0 + .36, anchor='middle'))
        ti, iy = t0 + .5, BLY0 + 80
        if i == 0:      # nota de venta
            g.append(P('M%d %d h48 v62 l-6 -6 l-6 6 l-6 -6 l-6 6 l-6 -6 l-6 6 l-6 -6 l-6 6 Z' % (cx - 24, iy), 1.8, t=ti, d=.4) + P('M%d %d h30 M%d %d h30 M%d %d h19' % (cx - 15, iy + 14, cx - 15, iy + 26, cx - 15, iy + 38), 1.3, .9, t=ti + .2, d=.25))
        elif i == 1:    # moneda
            g.append(P('M%d %d a31 31 0 1 1 -0.1 0 Z' % (cx, iy), 1.8, t=ti, d=.4) + P('M%d %d q-10 -9 -19 -1 q-6 9 9 13 q15 4 9 15 q-10 9 -21 -1 M%d %d v50' % (cx + 10, iy + 22, cx, iy + 6), 1.6, t=ti + .2, d=.3))
        else:           # cajas
            g.append(P('M%d %d h31 v29 h-31 Z M%d %d h31 v29 h-31 Z M%d %d h31 v29 h-31 Z' % (cx - 31, iy + 33, cx, iy + 33, cx - 15, iy + 4), 1.8, t=ti, d=.5) + P('M%d %d v9 M%d %d v9 M%d %d v9' % (cx - 15, iy + 33, cx + 16, iy + 33, cx, iy + 4), 1.3, .9, t=ti + .3, d=.2))
        for r_ in range(4):
            yy = BLY0 + 182 + 27 * r_
            ln = (176, 128, 160, 104)[(r_ + i) % 4]
            g.append('<rect x="%d" y="%.1f" width="12" height="12" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.3" fill="none"/>' % (x + 30, yy - 6, INK, t0 + .55 + .05 * r_))
            g.append('<rect x="%d" y="%.1f" width="12" height="12" fill="%s" class="ap" data-t="%.2f" data-x="%.2f"/>' % (x + 30, yy - 6, ORO, T['scan'] + .09 * i + .11 * r_ + .1, T['baja1'] + .3))
            g.append(L(x + 56, yy, x + 56 + ln, yy, 2.2, .7, t=t0 + .58 + .05 * r_, d=.2))
        g.append('<rect id="sc%d" x="%d" y="%d" width="%d" height="3" fill="%s" opacity="0"/>' % (i, x + 14, BLY0 + 160, BLW - 28, ORO))
        g.append(L(cx - 22, BLY1 + 7, cx + 22, BLY1 + 7, 2.6, t=t0 + .55, d=.1))
        bl.append('<g id="blq%d">%s</g>' % (i, ''.join(g)))
    # cota «Tu Odoo»
    yc, tc = BLY0 - 40, T['cota']
    an = ancho_de('Tu Odoo', 'cota')
    c = [L(BX0, yc - 20, BX0, BLY0 - 8, 1.1, .8, t=tc, d=.15), L(BX1, yc - 20, BX1, BLY0 - 8, 1.1, .8, t=tc, d=.15),
         L(BX0, yc, 540 - an / 2 - 22, yc, 1.3, t=tc + .1, d=.3), L(BX1, yc, 540 + an / 2 + 14, yc, 1.3, t=tc + .1, d=.3),
         L(BX0 - 9, yc + 9, BX0 + 9, yc - 9, 2.0, t=tc + .08, d=.1), L(BX1 - 9, yc + 9, BX1 + 9, yc - 9, 2.0, t=tc + .08, d=.1),
         texto(540 + 4, yc + 10, 'Tu Odoo', 'cota', t=tc + .3, anchor='middle')]
    o.append('<g id="bloques">%s<g id="cota">%s</g></g>' % (''.join(bl), ''.join(c)))

    # ---------- las tres tarjetas de respuesta ----------
    for k_ in range(3):
        y0, t0 = CY[k_], T['cards'][k_]
        g = [P('M540 %d H%d Q%d %d %d %d V%d Q%d %d %d %d H%d Q%d %d %d %d V%d Q%d %d %d %d Z' % (
            y0, BX1 - 10, BX1, y0, BX1, y0 + 10, y0 + CH - 10, BX1, y0 + CH, BX1 - 10, y0 + CH, BX0 + 10, BX0, y0 + CH, BX0, y0 + CH - 10, y0 + 10, BX0, y0, BX0 + 10, y0), 2.6, t=t0, d=.6)]
        g.append(L(BX0, y0 + 58, BX1, y0 + 58, 1.3, .9, t=t0 + .22, d=.3))
        g.append(texto(128, y0 + 40, BLK[k_][1], 'cl', t=t0 + .26))
        g.append(P(rrect(786, y0 + 10, 170, 38, 19), 1.5, t=t0 + .32, d=.3) + texto(871 + 2, y0 + 39, 'Ejemplo', 'ej', t=t0 + .42, anchor='middle'))
        if k_ == 0:
            g.append(texto(128, y0 + 143, 'Esta semana:', 'c1', t=t0 + .45))
            yb = y0 + 181
            g.append(L(516, yb, 952, yb, 1.6, t=t0 + .45, d=.3))
            for j, hh in enumerate((50, 68, 42, 84, 102, 76, 32)):
                xb = 530 + j * 59
                g.append('<rect class="barra" data-t="%.2f" data-h="%d" x="%d" y="%d" width="42" height="0" fill="%s"/>' % (t0 + .55 + .07 * j, hh, xb, yb, ORO))
                g.append(L(xb + 21, yb + 4, xb + 21, yb + 11, 1.2, .8, t=t0 + .5 + .04 * j, d=.08))
        elif k_ == 1:
            g.append(texto(128, y0 + 113, 'Quién debe más:', 'c1', t=t0 + .45))
            g.append(texto(128, y0 + 171, 'Cliente A · Cliente B', 'c2', t=t0 + .7))
            for j, (lt, ln) in enumerate((('A', 252), ('B', 150))):
                yy = y0 + 106 + 52 * j
                g.append(texto(620, yy + 11, lt, 'ab', ap=t0 + .8 + .12 * j))
                g.append('<rect class="barrax" data-t="%.2f" data-w="%d" x="660" y="%d" width="0" height="20" fill="%s"/>' % (t0 + .85 + .12 * j, ln, yy - 10, ORO))
                g.append(L(660, yy - 16, 660, yy + 16, 1.3, .9, t=t0 + .78 + .12 * j, d=.1))
        else:
            g.append(texto(128, y0 + 113, 'Por agotarse:', 'c1', t=t0 + .45))
            g.append(texto(128, y0 + 171, '4 productos', 'c2', t=t0 + .7, extra='id="cuatro"'))
            for j in range(4):
                xb, yb, tj = 588 + j * 92, y0 + 82, t0 + .75 + .1 * j
                g.append(P('M%d %d h74 v74 h-74 Z' % (xb, yb + 14), 1.8, t=tj, d=.25) + P('M%d %d l10 -14 h54 l10 14' % (xb, yb + 14), 1.4, .9, t=tj + .12, d=.18))
                g.append('<rect class="ap nivel" data-t="%.2f" x="%d" y="%d" width="62" height="9" fill="%s"/>' % (tj + .25, xb + 6, yb + 73, ORO))
                g.append(L(xb + 6, yb + 34, xb + 68, yb + 34, 1.0, .5, t=tj + .2, d=.12))
        o.append('<g id="card%d">%s</g>' % (k_, ''.join(g)))
    # resalte de la tarjeta de inventario
    y0 = CY[2]
    o.append(P(rrect(BX0 - 9, y0 - 9, BX1 - BX0 + 18, CH + 18, 17), 3.6, c=ORO, t=T['resalta'], d=.6, extra='id="resalte"'))
    return ''.join(o), car


# =====================================================================================================================
def pagina():
    svg_a, hojas = mundo_a()
    svg_b, car = mundo_b()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in PESO.items())
    est = ''.join('.%s{font-size:%gpx;font-weight:%d;letter-spacing:%gem;%sopacity:%g}' % (k, v[0], v[1], v[2], 'text-transform:uppercase;' if v[3] else '', v[4]) for k, v in EST.items())
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#06402F}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif;font-weight:300;color:#F4F1E8;-webkit-font-smoothing:antialiased}
#papel{position:absolute;inset:0;background:radial-gradient(ellipse 90% 70% at 50% 42%,#0C5E45 0%,#06402F 58%,#03261C 100%)}
svg{position:absolute;left:0;top:0}
.ln{stroke-width:calc(var(--w)*var(--k,1)*1.25px);stroke-linecap:round;stroke-linejoin:round}
.tb{stroke-linecap:butt}
svg text{font-family:Poppins;fill:#F4F1E8}
''' + est + '''
em{font-style:normal;color:#D5B84F}
.h{position:absolute;left:100px;top:330px;font-size:86px;line-height:1.07;letter-spacing:-.037em;visibility:hidden}
.h.m{font-size:76px}.h.g{font-size:90px}.h.ab{top:1338px;font-size:80px}
#marco{position:absolute;inset:34px;border:1.5px solid rgba(244,241,232,.2)}
'''
    # cursor: quieto mientras se teclea, parpadea cuando espera
    escribe = [(T['tec1'], T['tec1'] + (len(Q1[0]) + len(Q1[1]) + 1) / CPS1 + .1), (T['borra1'], T['tec2'] + len(Q2) / CPS2 + .1)]
    parp, t = [], T['barra'] + .55
    while t < DUR:
        parp.append((round(t, 3), 1)); parp.append((round(t + .3, 3), 0)); t += .52
    parp = [p for p in parp if not any(a - .3 <= p[0] <= b for a, b in escribe)]
    datos = dict(T=T, hojas=hojas, car=car, parp=parp, escribe=escribe, dur=DUR, mcx=MCX, mcy=MCY, sx=SX, sy=SY, sw=SW, sh=SH, rx=RX, ry=RY, nh=N_HOJAS,
                 blk=[b[0] for b in BLK], bly0=BLY0, bly1=BLY1, blw=BLW, ris=RIS, val=VAL, nia=NIA, cam3=CAM3, cam4=CAM4)
    js = 'const D=' + json.dumps(datos) + ';\n' + r'''
const T=D.T, tl=M.tl, $=id=>document.getElementById(id);
const CA={x:540,y:962,ls:0}, CB={x:540,y:420,ls:Math.log(.93)}, K={bx:540,by:420,es:.5,sh:0,l1:.72,l2:1.25};
const camA=$('camA'), camB=$('camB'), clipR=$('pantR');
const suave=x=>{x=Math.max(0,Math.min(1,x)); return x*x*(3-2*x);};
function aplica(){
  const sA=Math.exp(CA.ls), sB=Math.exp(CB.ls);
  const a=1-suave((CA.ls-K.l1)/(K.l2-K.l1));                                         // 1 = lo de la pantalla va pegado al monitor · 0 = cámara libre dentro
  const pax=540+(D.mcx-CA.x)*sA, pay=960+(D.mcy-CA.y)*sA, pbx=540+(K.bx-CB.x)*sB, pby=960+(K.by-CB.y+K.sh)*sB;
  const px=a*pax+(1-a)*pbx, py=a*pay+(1-a)*pby, e=Math.exp(a*Math.log(K.es*sA)+(1-a)*CB.ls);
  const oA=1-suave((CA.ls-1.25)/0.7);                                         // el marco del monitor se funde entre 3.5× y 7×
  camA.style.display=oA<0.004?'none':''; camA.style.opacity=oA;
  if(oA>=0.004){ camA.setAttribute('transform','translate('+(px-D.mcx*sA)+' '+(py-D.mcy*sA)+') scale('+sA+')'); camA.style.setProperty('--k',Math.pow(sA,-0.5)); }
  camB.setAttribute('transform','translate('+(px-K.bx*e)+' '+(py-K.by*e)+') scale('+e+')');
  camB.style.setProperty('--k',Math.pow(e,-0.5));
  clipR.setAttribute('x',px+(D.sx-D.mcx)*sA); clipR.setAttribute('y',py+(D.sy-D.mcy)*sA); clipR.setAttribute('width',D.sw*sA); clipR.setAttribute('height',D.sh*sA);
}
// ---- trazos que se dibujan solos (y se borran) ----
document.querySelectorAll('.tr').forEach(el=>{
  const Lg=el.getTotalLength();
  el.style.strokeDasharray=Lg+' '+(Lg+6);
  if(el.dataset.t!==undefined){ const t=+el.dataset.t, d=+(el.dataset.d||Math.min(.5,Math.max(.12,Lg/900)));
    el.style.strokeDashoffset=Lg; el.style.visibility='hidden'; tl.set(el,{visibility:'visible'},t); tl.to(el,{strokeDashoffset:0,duration:d,ease:'power1.inOut'},t); }
  if(el.dataset.x!==undefined){ const x=+el.dataset.x, xd=+(el.dataset.xd||.25); tl.to(el,{strokeDashoffset:Lg,duration:xd,ease:'power2.in'},x); tl.set(el,{visibility:'hidden'},x+xd); }
});
document.querySelectorAll('.ap').forEach(el=>{ const o=+(getComputedStyle(el).opacity||1); gsap.set(el,{opacity:0}); tl.to(el,{opacity:o,duration:.18,ease:'power2.out'},+el.dataset.t);
  if(el.dataset.x!==undefined) tl.to(el,{opacity:0,duration:.3,ease:'power2.in'},+el.dataset.x); });
document.querySelectorAll('.esc').forEach(el=>{ tl.to(el,{attr:{width:+el.dataset.w},duration:+(el.dataset.d||.3),ease:'power1.inOut'},+el.dataset.t); });
document.querySelectorAll('.barra').forEach(el=>{ const h=+el.dataset.h, y=+el.getAttribute('y'); tl.to(el,{attr:{height:h,y:y-h},duration:.34,ease:'back.out(1.6)'},+el.dataset.t); });
document.querySelectorAll('.barrax').forEach(el=>{ tl.to(el,{attr:{width:+el.dataset.w},duration:.4,ease:'power3.out'},+el.dataset.t); });
// ---- pulsos de oro por las tuberías ----
document.querySelectorAll('.pu').forEach(el=>{ const Lg=el.getTotalLength(), s=+el.dataset.s, t=+el.dataset.t, d=+el.dataset.d, r=el.dataset.r;
  el.style.strokeDasharray=s+' '+(Lg+s+20); el.style.visibility='hidden';
  tl.set(el,{visibility:'visible'},t); tl.fromTo(el,{strokeDashoffset:r?-Lg:s},{strokeDashoffset:r?s:-Lg,duration:d,ease:'sine.inOut',immediateRender:false},t); tl.set(el,{visibility:'hidden'},t+d); });
// ---- letras que se teclean y cursor ----
const tc=[...document.querySelectorAll('.tc')];
tc.forEach(el=>{ el.style.visibility='hidden'; tl.set(el,{visibility:'visible'},+el.dataset.t); });
tc.filter(e=>e.dataset.g=='q1').reverse().forEach((el,i,a)=>tl.set(el,{visibility:'hidden'},T.borra1+.3*i/a.length));
document.querySelectorAll('.tk').forEach(el=>{ const t=+el.dataset.t; tl.set(el,{opacity:1},t); tl.set(el,{opacity:0},t+(+(el.dataset.d||.075))); });
const cur=$('cursor');
D.car.forEach(c=>tl.set(cur,{attr:{x:c[1],y:c[2]}},c[0]));
D.parp.forEach(p=>tl.set(cur,{opacity:p[1]},p[0]));
D.escribe.forEach(e=>{ tl.set(cur,{opacity:1},e[0]-.3); });
// ---- lámina A: escritorio ----
D.hojas.forEach(h=>{ const el=$(h.id); if(h.t===null) return; gsap.set(el,{opacity:0});
  tl.fromTo(el,{y:-34,x:h.r*1.6,rotation:h.r,opacity:0},{y:0,x:0,rotation:0,opacity:1,duration:.2,ease:'power2.in',immediateRender:false},h.t); });
for(let i=0;i<D.nh;i++){ const j=D.nh-1-i; tl.to($('hj'+j),{x:(i%2?-1:1)*(40+6*(i%5)),y:-30-4*(i%4),rotation:(i%2?-1:1)*14,opacity:0,duration:.2,ease:'power2.in'},T.pila_x+.017*i); }
for(let i=1;i<=Math.floor(D.dur/.5);i++) tl.to('#segundero',{rotation:6*i,svgOrigin:D.rx+' '+D.ry,duration:.13,ease:'back.out(3)'},i*.5);
document.querySelectorAll('.vapor').forEach(el=>{ el.style.strokeDasharray='22 50'; tl.fromTo(el,{strokeDashoffset:(+el.dataset.f)*30},{strokeDashoffset:(+el.dataset.f)*30-72*14,duration:D.dur,ease:'none'},0); });
tl.fromTo('#luz',{opacity:1},{opacity:.25,duration:.05,immediateRender:false},.14); tl.to('#luz',{opacity:1,duration:.06},.22); tl.to('#luz',{opacity:.4,duration:.04},.34); tl.to('#luz',{opacity:1,duration:.1},.4);
tl.to('#luz',{opacity:.72,duration:1.1,ease:'sine.inOut',yoyo:true,repeat:21},.8);
tl.to('#logo',{opacity:1,duration:.35},T.cartela+.45);
tl.fromTo('#flechaK',{x:0},{x:7,duration:.42,ease:'sine.inOut',yoyo:true,repeat:7,immediateRender:false},T.cartela+1.6);
tl.fromTo('#lupaSpin',{rotation:0},{rotation:360*5.5,svgOrigin:'262 742',duration:T.viaja0,ease:'none'},0);
tl.to('#detalle',{opacity:0,duration:.22,ease:'power2.in'},T.viaja0-.3);
// ---- lámina B: la pantalla ----
tl.fromTo('#spin',{rotation:0},{rotation:360*5,svgOrigin:'540 420',duration:T.tabla_x+.3,ease:'none'},0);
tl.to('#carga',{opacity:0,duration:.25,ease:'power2.in'},T.tabla_x); tl.to('#tabla',{opacity:.3,duration:.4,ease:'power2.out'},T.tabla_x+.1);
const destello=t=>{ tl.fromTo('#barraOro',{opacity:0},{opacity:1,duration:.07,immediateRender:false},t); tl.to('#barraOro',{opacity:0,duration:.55,ease:'power2.out'},t+.07); };
const envia=t=>{ tl.fromTo('#envO',{opacity:0},{opacity:1,duration:.06,immediateRender:false},t); tl.to('#envF path',{stroke:'#06402F',duration:.06},t);
  tl.fromTo('#envA',{opacity:1,attr:{r:38}},{opacity:0,attr:{r:86},duration:.5,ease:'power2.out',immediateRender:false},t);
  tl.to('#envO',{opacity:0,duration:.5,ease:'power2.in'},t+.55); tl.to('#envF path',{stroke:'#F4F1E8',duration:.4},t+.6); destello(t+.02); };
envia(T.envia1); envia(T.envia2); destello(T.llega);
const dispara=t=>{ tl.fromTo('#iaO',{opacity:0},{opacity:1,duration:.06,immediateRender:false},t); tl.to('#iaO',{opacity:0,duration:.4,ease:'power2.out'},t+.1);
  tl.to('#iaT',{fill:'#06402F',duration:.05},t); tl.to('#iaT',{fill:'#F4F1E8',duration:.3},t+.16);
  tl.fromTo('#iaR',{opacity:1,attr:{r:34}},{opacity:0,attr:{r:78},duration:.55,ease:'power2.out',immediateRender:false},t); };
dispara(T.ida+.1); dispara(T.vuelta+.42); dispara(T.envia2+.08); dispara(T.envia2+.46);
D.ris.forEach((x,i)=>{
  tl.to('#vh'+i,{rotation:90,svgOrigin:(x+42)+' '+D.val,duration:.26,ease:'back.out(2.4)'},T.ida+.24+.09*i);
  const sc='#sc'+i, t=T.scan+.09*i; tl.set(sc,{opacity:1},t); tl.fromTo(sc,{attr:{y:D.bly0+160}},{attr:{y:D.bly0+278},duration:.52,ease:'sine.inOut',immediateRender:false},t); tl.to(sc,{opacity:0,duration:.12},t+.52);
});
tl.to('#lbC',{opacity:1,duration:.15},T.ida+.05); tl.fromTo('#lbCa',{y:5},{y:-5,duration:.22,ease:'sine.inOut',yoyo:true,repeat:5,immediateRender:false},T.ida+.05);
tl.to('#lbC',{opacity:.32,duration:.25},T.vuelta-.1);
tl.to('#lbR',{opacity:1,duration:.15},T.vuelta); tl.fromTo('#lbRa',{y:-5},{y:5,duration:.22,ease:'sine.inOut',yoyo:true,repeat:3,immediateRender:false},T.vuelta);
tl.to(['#lbC','#lbR'],{opacity:0,duration:.2},T.baja0+.1);
tl.to(['#tubosA','#valvulas','#ia','#bloques'],{opacity:0,duration:.2,ease:'power2.in'},T.sale0+.12);
// se resalta la tarjeta de inventario
tl.to(['#card0','#card1'],{opacity:.3,duration:.35,ease:'power2.out'},T.resalta);
tl.to('#cuatro',{fill:'#D5B84F',duration:.3},T.resalta+.25);
tl.to('.nivel',{opacity:.25,duration:.16,yoyo:true,repeat:5,stagger:.06},T.resalta+.3);
// ---- cámaras ----
const seg=(o,t0,t1,a,b,e)=>{ const f=Object.assign({},a), g=Object.assign({},b); if('s' in f){f.ls=Math.log(f.s); delete f.s;} if('s' in g){g.ls=Math.log(g.s); delete g.s;}
  tl.fromTo(o,f,Object.assign({duration:t1-t0,ease:e,immediateRender:false},g),t0); };
seg(CA,0,T.viaja0,{x:540,y:962,s:1.0},{x:540,y:968,s:1.045},'sine.inOut');
seg(CA,T.viaja0,T.viaja1,{x:540,y:968,s:1.045},{x:D.mcx,y:1003,s:1.8},'power2.inOut');
seg(CA,T.viaja1,T.entra0,{x:D.mcx,y:1003,s:1.8},{x:D.mcx,y:1006,s:1.87},'sine.inOut');
seg(CA,T.entra0,T.entra1,{x:D.mcx,y:1006,s:1.87},{x:D.mcx,y:D.mcy,s:12},'power2.in');
seg(CA,T.sale0,T.sale1,{x:D.mcx,y:D.mcy,s:12},{x:540,y:1010,s:1.0},'power2.out');
seg(CA,T.sale1,D.dur,{x:540,y:1010,s:1.0},{x:540,y:1016,s:1.03},'sine.in');
seg(CB,T.entra0,T.entra1,{x:540,y:420,s:.93},{x:540,y:D.cam3,s:1.0},'power2.inOut');
seg(CB,T.entra1,T.baja0,{x:540,y:D.cam3,s:1.0},{x:540,y:D.cam3+6,s:1.03},'sine.inOut');
seg(CB,T.baja0,T.baja1,{x:540,y:D.cam3+6,s:1.03},{x:540,y:D.cam4,s:1.0},'power2.inOut');
seg(CB,T.baja1,T.resalta,{x:540,y:D.cam4,s:1.0},{x:540,y:D.cam4+2,s:1.02},'sine.inOut');
seg(CB,T.resalta,T.sale0,{x:540,y:D.cam4+2,s:1.02},{x:540,y:D.cam4+6,s:1.035},'sine.inOut');
seg(CB,T.sale0,T.sale1,{x:540,y:D.cam4+6,s:1.035},{x:540,y:D.cam4,s:1.0},'power2.out');
tl.set(K,{by:769,es:.31,l1:1.0,l2:1.6},T.baja1+1);
// ---- titulares (fijos a la pantalla) ----
const f1=M.porPalabra('#t1',0.10); M.quieto('#t1',f1+0.05,T.viaja0-.2); M.sale('#t1',T.viaja0+.05,{dur:.16});
M.tinta('#t2',T.viaja1-.1,{espera:.12,cada:.09}); M.quieto('#t2',T.viaja1+.9,T.entra0-.2); M.sale('#t2',T.entra0+.05,{dur:.16});
M.tinta('#t3',T.entra1+.05,{espera:.12,cada:.1}); M.quieto('#t3',T.entra1+.8,T.baja0-.2); M.sale('#t3',T.baja0+.05,{dur:.16});
M.tinta('#t4',T.baja1+.05,{espera:.12,cada:.1}); M.quieto('#t4',T.baja1+.8,T.borra1-.2); M.sale('#t4',T.borra1+.05,{dur:.16});
M.tinta('#t5',T.borra1+.15,{espera:.12,cada:.1}); M.quieto('#t5',T.borra1+.9,T.sale0-.2); M.sale('#t5',T.sale0+.05,{dur:.16});
M.linea('#t6a',T.sale1+.35,{dur:.2}); M.linea('#t6b',T.sale1+.62,{dur:.2}); M.quieto('#t6',T.sale1+1,D.dur);
M.listo(D.dur);
window.setT = t => { M.tl.time(Math.max(0, t), false); aplica(); };
window.setT(0);
'''
    rej = ('<pattern id="r40" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="%s" stroke-width="1" opacity=".045"/></pattern>'
           '<pattern id="r200" width="200" height="200" patternUnits="userSpaceOnUse"><path d="M200 0H0V200" fill="none" stroke="%s" stroke-width="1.4" opacity=".085"/></pattern>' % (INK, INK))
    defs = rej + ('<clipPath id="sinPant"><path clip-rule="evenodd" d="M-1000 -600 H2200 V2800 H-1000 Z M%d %d H%d V%d H%d Z"/></clipPath>' % (SX, SY, SX + SW, SY + SH, SX)
                  + '<clipPath id="pant"><rect id="pantR" x="0" y="0" width="10" height="10" rx="0"/></clipPath>')
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body><div id="papel"></div>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + defs + '</defs>'
         '<g id="camA"><g clip-path="url(#sinPant)"><rect x="-1000" y="-600" width="3200" height="3400" fill="url(#r40)"/><rect x="-1000" y="-600" width="3200" height="3400" fill="url(#r200)"/></g>' + svg_a + '</g>'
         '<g clip-path="url(#pant)"><g id="camB"><rect x="-2600" y="-2600" width="6300" height="6600" fill="%s" opacity=".03"/>'
         '<rect x="-2600" y="-2600" width="6300" height="6600" fill="url(#r40)"/><rect x="-2600" y="-2600" width="6300" height="6600" fill="url(#r200)"/>' % INK + svg_b + '</g></g></svg>'
         '<div id="marco"></div>'
         '<div class="h" id="t1">Nueve de la noche.<br>El reporte todavía<br>no sale.</div>'
         '<div class="h m" id="t2">¿Y si solo se lo<br>preguntaras a tu Odoo?</div>'
         '<div class="h g" id="t3">La IA consulta<br>tus datos.</div>'
         '<div class="h ab" id="t4">Y responde<br>en segundos.</div>'
         '<div class="h ab" id="t5">Pregunta con<br>tus palabras.</div>'
         '<div class="h m" id="t6" style="visibility:visible"><span id="t6a" style="display:block">En STONES conectamos</span><span id="t6b" style="display:block">tu Odoo <em>con IA.</em></span></div>'
         '<script>' + open(GSAP).read() + '</script><script>' + open(LETRA).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'plano.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


def muestras(t):
    """Cuántas muestras se promedian en el cuadro (desenfoque de movimiento en los viajes de cámara)."""
    if T['entra0'] + .1 <= t < T['entra1'] - .02: return 14
    if T['baja0'] + .08 <= t < T['baja1'] - .05: return 16
    if T['sale0'] + .02 <= t < T['sale1'] - .12: return 14
    if T['viaja0'] + .12 <= t < T['viaja1'] - .1: return 8
    return 1


def filma(html, salida=None, cuadros=None, carpeta=None):
    """Filma con Chrome. Si el navegador se cae (la máquina es compartida y la memoria se acaba), se reabre y se sigue en el mismo cuadro."""
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=2.0)
    with sync_playwright() as pw:
        st = {}

        def abre():
            st['b'] = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb', '--disable-background-networking', '--disable-sync',
                                                                                         '--disable-component-update', '--no-first-run', '--disable-default-apps'])
            pg = st['b'].new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
            pg.on('console', lambda m: print('consola:', m.text) if m.type in ('error', 'warning') else None)
            pg.on('pageerror', lambda e: print('ERROR de página:', e))
            pg.goto('file://' + html); pg.wait_for_timeout(600); pg.evaluate('document.fonts.ready')
            pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')
            st['pg'] = pg

        def cierra():
            try: st['b'].close()
            except Exception: pass

        def foto(t):
            st['pg'].evaluate('setT(%f)' % t)
            return cv2.imdecode(np.frombuffer(st['pg'].screenshot(type='jpeg', quality=93), np.uint8), cv2.IMREAD_COLOR)

        def cuadro(n):
            t = n / FPS; k = muestras(t)
            if k == 1:
                im = foto(t)
            else:
                acc = np.zeros((H, W, 3), np.float32)
                for j in range(k):
                    cv2.accumulate(foto(t + (j + .5) / k * 0.6 / FPS), acc)
                im = cv2.convertScaleAbs(acc, alpha=1.0 / k)
                im = cv2.GaussianBlur(im, (0, 0), sigmaX=0.6 if k >= 16 else 1.2, sigmaY=3.2 if k >= 16 else 1.2)   # funde las muestras del barrido
            return ac.grano(im, n)

        def seguro(n):
            for intento in range(10):
                try:
                    return cuadro(n)
                except Exception as e:
                    print('cuadro %d: se cayó el navegador (%s); se reabre' % (n, str(e).strip()[:70]), flush=True)
                    cierra(); time.sleep(4 + 5 * intento)
                    try: abre()
                    except Exception as e2: print('  no abrió: %s' % str(e2).strip()[:70], flush=True)
            raise RuntimeError('no se pudo filmar el cuadro %d' % n)
        abre()
        if cuadros:
            os.makedirs(carpeta, exist_ok=True); rutas = []
            for t in sorted(cuadros):
                r = os.path.join(carpeta, 'c_%s.jpg' % ('%06.3f' % t).replace('.', '_')); cv2.imwrite(r, seguro(int(round(t * FPS))), [cv2.IMWRITE_JPEG_QUALITY, 90]); rutas.append(r)
            cierra(); return rutas
        t0 = time.time(); tmp = salida[:-4] + '.tmp.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17',
                               '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        N = int(round(DUR * FPS))
        for n in range(N):
            ff.stdin.write(cv2.cvtColor(seguro(n), cv2.COLOR_BGR2RGB).tobytes())
            if n % 45 == 0: print('cuadro %d/%d · %.0f s' % (n, N, time.time() - t0), flush=True)
        ff.stdin.close(); rc = ff.wait(); cierra()
        if rc == 0: os.replace(tmp, salida)
        print('filmado rc=%d en %.0f s' % (rc, time.time() - t0), flush=True)


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6))))
    else:
        final = os.path.join(AQUI, 'STONES - Preguntale a tu Odoo - reel 9x16.mp4')
        filma(html, final)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, 'STONES - Preguntale a tu Odoo - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vf', 'crop=1080:1350:0:285', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final)
