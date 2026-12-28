"""«El penthouse» · reel en PLANO A LÍNEA, versión larga (STONES · STEP BY STEP) · 25.5 s · 1080×1920 · rejilla a 80 BPM.
Dibujo de arquitecto en 2D: trazo marfil y un solo acento de oro sobre papel jade. Una cámara recorre la lámina.

GUION
  0.00–3.00  AZOTEA. El penthouse se traza solo; el agua de la alberca, en oro, se mueve.  «Todos quieren / el penthouse / con alberca.»
  3.00–6.00  Lo que todos piden, anotado junto al penthouse: 1 Tableros con IA · 2 Automatizaciones · 3 Reportes en vivo.
  6.00–6.90  La cámara baja por el corte de la torre hasta los cimientos.
  6.90–10.5  CIMIENTOS: tres pilas.  «Pocos preguntan / por los cimientos.»  Cada pila recibe su nombre: Gente capacitada · Procesos claros · Datos limpios.
  10.5–12.15 Se agrieta «Procesos claros», cede «Datos limpios» y la torre se ladea. La cámara se abre a la lámina completa.
  12.15–15.0 Torre ladeada contra la plomada, puntal y detalle ampliado.  «Sin cimientos, / lo de arriba / se viene abajo.»
  15.0–18.75 Se borra lo roto; se dibujan las nueve fases de STEP BY STEP como hiladas.  «En STONES empezamos / por abajo.»
  18.75–20.25 La torre se endereza; la cámara se abre.
  20.40      «Primero, / los cimientos. / Después, / la alberca.»
  22.00      Cartela de plano: STONES · Método STEP BY STEP · Fases 09 · www.stones.mx
Sonido: pendiente (la música la elige Raúl). Sale mudo para revisar la imagen.

  python3 reel2.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel2.py film                             video 9:16 y 4:5
"""
import os, sys, math, json, random, subprocess, time
import numpy as np, cv2
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 25.5
G, TW, X0, NF, FH = 1340, 280, 650, 9, 66
R = -NF * FH
PB = G + 236                                                   # fondo de la excavación
INK, ORO, PAPEL = '#F4F1E8', '#D5B84F', '#06402F'
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
LETRA = '/home/claude/animaciones/movimiento/letra.js'
rnd = random.Random(5)
T_GRIETA, T_CEDE, T_ABRE, T_ANCHA, T_BORRA, T_HIL, T_DER, T_CAR = 10.5, 11.0, 11.4, 12.15, 15.0, 15.75, 18.75, 22.0
T_LISTA, T_BAJA0, T_BAJA1, T_FIN, T_PTX = 3.1, 6.0, 6.9, 20.25, [8.0, 8.6, 9.2]
TH = [T_HIL + 0.26 * k for k in range(9)]
FASES = ['Arranque de proyecto', 'Tiempo de preparación', 'Primera sesión «Kick Off»', 'Creación de base de datos', 'Pasos siguientes',
         'Sesiones de implementación', 'Validación de fases', 'Go Live', 'Soporte continuo']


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


def texto(x, y, s, cls, t=None, ancho=None, anchor='start', extra=''):
    """Texto del plano. Con t, se escribe de izquierda a derecha (recorte que crece)."""
    if t is None:
        return '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" %s>%s</text>' % (x, y, cls, anchor, extra, s)
    i = texto.n = getattr(texto, 'n', 0) + 1
    x0 = x if anchor == 'start' else (x - ancho if anchor == 'end' else x - ancho / 2)
    return ('<clipPath id="ct%d"><rect class="esc" data-t="%.3f" data-w="%.1f" x="%.1f" y="%.1f" width="0" height="60"/></clipPath>'
            '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" clip-path="url(#ct%d)" %s>%s</text>') % (i, t, ancho + 8, x0 - 4, y - 44, x, y, cls, anchor, i, extra, s)


def mundo_svg():
    o = []
    # ---------- terreno, excavación, rayado ----------
    xa, xb = X0 - 62, X0 + TW + 96
    s = [L(-700, G, xa, G, 3), L(xb, G, 1800, G, 3), P('M%d %d L%d %d L%d %d L%d %d' % (xa, G, xa, PB, xb, PB, xb, G), 2.4)]
    hat = ''.join(L(x, G, x - 1100, G + 1100, 1.0, .26) for x in range(-700, 2900, 26))
    s.append('<clipPath id="suelo"><path clip-rule="evenodd" d="M-700 %d H1800 V2500 H-700 Z M%d %d H%d V%d H%d Z"/></clipPath><g clip-path="url(#suelo)">%s</g>' % (G + 2, xa - 2, G, xb + 2, PB + 2, xa - 2, hat))
    for (x, y, r) in ((120, G + 90, 9), (300, G + 200, 6), (470, G + 60, 5), (210, G + 330, 11), (520, G + 290, 7), (900, G + 340, 9), (1010, G + 420, 6), (700, G + 320, 6),
                      (420, G + 420, 8), (-150, G + 160, 8), (1250, G + 120, 9), (1180, G + 300, 6), (60, G + 470, 7), (830, G + 470, 9)):
        s.append('<circle cx="%d" cy="%d" r="%d" stroke="%s" class="ln" style="--w:1.1" fill="none" opacity=".4"/>' % (x, y, r, INK))
    for x in (56, 1024):
        s.append('<circle cx="%d" cy="%d" r="20" stroke="%s" class="ln" style="--w:1.6" fill="%s"/>%s' % (x, G, INK, PAPEL, texto(x, G + 8, 'A', 'mini', anchor='middle')))
    o.append('<g id="terreno">%s</g>' % ''.join(s))

    # ---------- cimientos: lo que hay al principio y lo que se rompe ----------
    fx = lambda i: X0 + 14 + i * 96
    f0, f1 = G + 10, PB - 10                                   # alto de las pilas
    vt = lambda i, n, t: '<text transform="translate(%.1f %.1f) rotate(-90)" text-anchor="middle" class="pv ap" data-t="%.2f">%s</text>' % (fx(i) + 37, (f0 + f1) / 2, t, n)
    c = [vt(0, 'Gente capacitada', T_PTX[0]), vt(1, 'Procesos claros', T_PTX[1]), P('M%d %d h64 V%d h-64 Z' % (fx(0), f0, f1), 2.2), L(fx(0) - 14, f1 + 4, fx(0) + 78, f1 + 4, 2.6),
         P('M%d %d h64 V%d h-64 Z' % (fx(1), f0, f1), 2.2), L(fx(1) - 14, f1 + 4, fx(1) + 78, f1 + 4, 2.6), L(fx(2) - 14, f1 + 4, fx(2) + 78, f1 + 4, 2.6)]
    c.append(P('M%d %d l-18 32 l22 28 l-26 36 l16 24 l-12 40 l20 34 l-10 22' % (fx(1) + 40, f0), 1.7, t=T_GRIETA, d=.3))
    c.append(P('M%d %d l-16 6 M%d %d l20 -4 M%d %d l-18 10' % (fx(1) + 22, f0 + 32, fx(1) + 44, f0 + 60, fx(1) + 18, f0 + 96), 1.1, .9, t=T_GRIETA + .22, d=.2))
    c.append('<g id="pilaR">%s</g>' % (P('M%d %d h64 V%d h-64 Z' % (fx(2), f0, f1), 2.2) + vt(2, 'Datos limpios', T_PTX[2])))
    tercio = (f1 - f0) / 3.0
    piezas = []
    fin = [(fx(2) + 30, f1 - 34, 6), (fx(2) + 62, f0 + 104, -24), (fx(2) + 128, f1 - 46, 43)]      # dónde acaba cada tercio (abajo, medio, arriba)
    for i in range(3):
        yc = f1 - tercio * (i + .5)
        piezas.append(dict(id='pz%d' % i, x0=fx(2) + 32, y0=yc, r0=0, x1=fin[i][0], y1=fin[i][1], r1=fin[i][2], d=.42 + .06 * i))
        c.append('<g id="pz%d" opacity="0">%s%s</g>' % (i, P('M-32 %.1f h64 v%.1f h-64 Z' % (-tercio / 2, tercio), 2.2, fill=PAPEL),
                                                          P('M%d %d l12 14 l-8 12' % (-6 + 8 * i, -18), 1.1, .9)))
    for j, (x1, y1, a, r1) in enumerate(((fx(2) + 2, f1 - 6, 9, 30), (fx(2) + 92, f1 - 8, 7, -50), (fx(2) + 162, f1 - 4, 8, 80), (fx(2) + 150, f1 - 90, 5, 140), (fx(1) + 80, f1 - 6, 6, -20), (fx(2) + 104, f0 + 150, 6, 60))):
        piezas.append(dict(id='cs%d' % j, x0=fx(2) + 30 + 6 * j, y0=f0 + 60 + 14 * j, r0=0, x1=x1, y1=y1, r1=r1, d=.38 + .05 * j))
        c.append('<g id="cs%d" opacity="0">%s</g>' % (j, P('M0 0 l%d %d l%d %d Z' % (a, -a - 4, a + 6, a - 2), 1.3, fill=PAPEL)))
    o.append('<g id="roto">%s</g>' % ''.join(c))

    # ---------- las nueve hiladas (fases de STEP BY STEP) ----------
    hx0, hx1, hh, paso = xa + 12, xb - 12, 24, 25
    h = []
    for k in range(9):
        y, t = PB - 6 - paso * (k + 1) + 1, TH[k]
        h.append('<g>%s<clipPath id="cg%d"><rect class="esc" data-t="%.3f" data-w="44" data-d=".16" x="%d" y="%d" width="0" height="%d"/></clipPath>'
                 '<rect x="%d" y="%d" width="44" height="%d" fill="%s" clip-path="url(#cg%d)"/>%s%s</g>' % (
                     P('M%d %d H%d V%d H%d Z' % (hx0, y, hx1, y + hh, hx0), 1.6, t=t, d=.24), k, t + .08, hx0, y, hh, hx0, y, hh, ORO, k,
                     texto(hx0 + 22, y + 17.5, '%02d' % (k + 1), 'hn', t=t + .14, ancho=30, anchor='middle'),
                     texto(hx0 + 58, y + 17.5, FASES[k], 'hf', t=t + .16, ancho=330)))
    o.append('<g id="hiladas">%s</g>' % ''.join(h))

    # ---------- la torre (gira alrededor de la esquina izquierda de su base) ----------
    t = []
    for x in (0, TW):
        t.append(L(x, 0, x, R - 4, 3, over=12))
    for k in range(NF + 1):
        y = -k * FH
        t.append(L(-16, y, TW + 16, y, 2.4, over=5)); t.append(L(-9, y - 7, TW + 9, y - 7, 1.1))
    for k in range(NF):
        y0, y1 = -k * FH - 7, -(k + 1) * FH
        for x in (35, 70, 105, 175, 210, 245):
            t.append(L(x, y0, x, y1, 1.0, .5))
        t.append(L(122, y0, 122, y1, 1.4, .9)); t.append(L(158, y0, 158, y1, 1.4, .9)); t.append(L(122, y0, 158, y1, .9, .5)); t.append(L(158, y0, 122, y1, .9, .5))
    for k, lado in ((2, -1), (4, -1), (6, -1), (3, 1), (5, 1), (7, 1)):
        y = -k * FH; xa_ = 0 if lado < 0 else TW; xb_ = xa_ + lado * 44
        t.append(P('M%d %d L%d %d L%d %d' % (xa_, y, xb_, y, xb_, y - 24), 1.8)); t.append(L(xa_, y - 24, xb_, y - 24, 1.0, .8))
        for i in range(1, 4):
            t.append(L(xa_ + lado * 11 * i, y, xa_ + lado * 11 * i, y - 24, .8, .6))
    for k in (3, 6, 9):
        y = -k * FH
        t.append(L(-64, y, -104, y, 1.0, .9)); t.append(P('M%d %d l-7 -11 l14 0 Z' % (-76, y), 1.0, .9)); t.append(texto(-112, y + 6, 'N+%d' % k, 'mini', anchor='end'))
    # penthouse: se traza en los primeros 1.6 s
    t.append(L(-34, R, TW + 34, R, 3, over=6)); t.append(L(-34, R - 8, TW + 34, R - 8, 1.2))
    t.append(L(-34, R - 36, 150, R - 36, 1.1, .8, t=.15, d=.4))
    for i, x in enumerate(range(-34, 151, 23)):
        t.append(L(x, R - 8, x, R - 36, .9, .7, t=.2 + .035 * i, d=.12))
    t.append(P('M14 %d L14 %d L124 %d L124 %d' % (R - 8, R - 76, R - 76, R - 8), 2.2, t=.3, d=.5)); t.append(L(-2, R - 80, 140, R - 80, 3, t=.62, d=.3, over=4))
    t.append(L(51, R - 8, 51, R - 76, 1.0, .7, t=.74, d=.15)); t.append(L(88, R - 8, 88, R - 76, 1.0, .7, t=.8, d=.15))
    t.append(L(69, R - 80, 69, R - 138, 1.2, t=.9, d=.2)); t.append(L(61, R - 118, 77, R - 118, 1.0, t=1.05, d=.08)); t.append(L(64, R - 128, 74, R - 128, 1.0, t=1.1, d=.08))
    t.append(L(140, R - 8, 140, R - 66, 1.3, t=1.0, d=.18)); t.append(P('M110 %d Q140 %d 170 %d Z' % (R - 62, R - 92, R - 62), 1.8, t=1.12, d=.3))
    t.append(P('M160 %d L160 %d L290 %d L290 %d' % (R - 40, R - 8, R - 8, R - 40), 2.4, t=.42, d=.5))
    ola = lambda y, a: 'M130 %d ' % y + ' '.join('q8 %d 16 0' % (a if i % 2 else -a) for i in range(14))
    t.append('<clipPath id="vaso"><rect x="162" y="%d" width="126" height="32"/></clipPath><g clip-path="url(#vaso)"><g id="olas" opacity="0">%s%s%s</g></g>' % (
        R - 40, P(ola(R - 33, 5), 2.8, 1, ORO), P(ola(R - 24, 4), 1.4, .85, ORO), P(ola(R - 16, 3), 1.2, .6, ORO)))
    t.append(P('M282 %d q0 -16 10 -16 M272 %d q0 -16 10 -16' % (R - 30, R - 30), 1.4, t=1.0, d=.25))
    px = TW + 22
    t.append(P('M%d %d q-8 -44 4 -86' % (px, R - 8), 2.0, t=1.15, d=.3))
    for i, (dx, dy, cx, cy) in enumerate(((-58, 4, -30, -34), (-44, -30, -18, -40), (52, 6, 30, -34), (44, -28, 18, -40), (-4, -52, -14, -30), (18, -48, 16, -26))):
        t.append(P('M%d %d q%d %d %d %d' % (px + 4, R - 94, cx, cy, dx, dy), 1.6, t=1.32 + .05 * i, d=.22))
    # llamada «Alberca»
    ax, ay = 226, R - 76
    t.append('<circle cx="%d" cy="%d" r="9" stroke="%s" class="ln ap" data-t="1.55" style="--w:2" fill="none"/>' % (ax, ay, INK))
    t.append(L(ax - 6, ay - 6, ax - 56, ay - 56, 1.6, t=1.62, d=.14)); t.append(L(ax - 56, ay - 56, ax - 236, ay - 56, 1.6, t=1.74, d=.22))
    t.append(texto(ax - 58, ay - 68, 'Alberca', 'rot', t=1.9, ancho=150, anchor='end'))
    o.append('<g id="torre"><g transform="translate(%d %d)">%s</g></g>' % (X0, G, ''.join(t)))

    # ---------- lo que todos piden (anotación del plano, junto al penthouse) ----------
    li = [texto(590, 424, 'Lo que todos piden', 'cap', t=T_LISTA, ancho=330), L(590, 437, 930, 437, 1.2, .8, t=T_LISTA + .05, d=.35)]
    for i, s_ in enumerate(('Tableros con IA', 'Automatizaciones', 'Reportes en vivo')):
        y, tt = 474 + 40 * i, 3.35 + .75 * i
        li.append('<circle cx="604" cy="%d" r="13" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.6" fill="none"/>' % (y - 8, INK, tt))
        li.append(texto(604, y - 3, str(i + 1), 'ln2', t=tt + .05, ancho=14, anchor='middle'))
        li.append(texto(632, y, s_, 'li', t=tt + .1, ancho=330))
    o.append('<g id="lista">%s</g>' % ''.join(li))

    # ---------- plomada, puntal ----------
    th = math.radians(3.2)
    cx, cy = X0 - R * math.sin(th), G + R * math.cos(th)                       # esquina de la azotea ya ladeada
    o.append('<g id="plomo"><clipPath id="cpl"><rect class="escy" data-t="11.53" data-h="%d" data-d=".5" x="%.0f" y="%.0f" width="60" height="0"/></clipPath>'
             '<g clip-path="url(#cpl)">%s%s</g>%s</g>' % (G - cy + 80, cx - 30, cy - 76, L(cx, cy - 74, cx, G - 34, 1.4, .9, dash='11 9'), P('M%.1f %d l-9 -20 l18 0 Z' % (cx, G - 12), 1.6),
                                                         '<g id="ang3" opacity="0">%s</g><g id="ang0" opacity="0">%s</g>' % (texto(cx - 14, cy - 86, '3°', 'rot', anchor='end'), texto(cx - 14, cy - 86, '0°', 'rot', anchor='end'))))
    qx, qy = X0 + TW * math.cos(th) + 250 * math.sin(th), G + TW * math.sin(th) - 250 * math.cos(th)
    o.append('<g id="puntal">%s%s%s</g>' % (L(1022, G, 1074, G, 4, t=11.65, d=.14, x=T_DER + .1), L(1046, G - 2, qx + 4, qy, 2.4, t=11.75, d=.34, x=T_DER), L(1034, G - 2, qx - 2, qy + 12, 1.1, .8, t=11.83, d=.34, x=T_DER)))

    # ---------- detalle ampliado de la grieta ----------
    dx_, dy_, dr = 318, 1010, 168
    d = ['<circle cx="%d" cy="%d" r="58" stroke="%s" class="ln ap" data-t="11.65" style="--w:1.8" fill="none" stroke-dasharray="9 7"/>' % (fx(2) + 34, G + 150, INK),
         L(fx(2) - 20, G + 128, dx_ + dr * .78, dy_ + dr * .62, 1.3, .9, t=11.71, d=.3)]
    det = P('M-40 -190 h150 v120 l-34 22 l40 30 v160 h-156 v-150 l30 -30 l-30 -26 Z', 3.0, t=12.17, d=.5)
    det += P('M60 -190 l-44 66 l52 54 l-70 84 l40 50 l-30 90 l46 60', 2.4, t=12.35, d=.45)
    det += P('M16 -124 l-40 10 M68 -70 l44 -6 M-2 14 l-46 22 M38 64 l52 14', 1.4, .9, t=12.65, d=.3)
    det += P('M126 30 l96 -44 l40 92 l-98 44 Z', 2.6, t=12.45, d=.4) + P('M150 -150 l70 26 l-22 60 l-70 -24 Z', 2.2, t=12.55, d=.35)
    det += ''.join(L(x, 170, x - 300, 470, 1.0, .3) for x in range(-200, 620, 26)) + L(-190, 170, 300, 170, 2.6, t=12.25, d=.3)
    d.append('<clipPath id="lupa"><circle cx="%d" cy="%d" r="%d"/></clipPath><circle cx="%d" cy="%d" r="%d" fill="%s" class="ap" data-t="11.95"/><g clip-path="url(#lupa)"><g class="ap" data-t="12.10" transform="translate(%d,%d)">%s</g></g>' % (
        dx_, dy_, dr, dx_, dy_, dr, PAPEL, dx_ - 40, dy_ + 6, det))
    d.append(P('M%d %d a%d %d 0 1 1 -0.1 0 Z' % (dx_, dy_ - dr, dr, dr), 3, t=11.93, d=.55))
    d.append(texto(dx_ - dr + 6, dy_ + dr + 58, 'Detalle 01', 'rot2', t=12.65, ancho=240) + texto(dx_ - dr + 6, dy_ + dr + 98, 'Datos limpios · esc. 1:5', 'mini2', t=12.77, ancho=440))
    o.append('<g id="detalle">%s</g>' % ''.join(d))

    # ---------- cartela ----------
    kx, ky, kw = 100, 968, 452
    filas = [(92, None, None), (62, 'Método', 'STEP BY STEP'), (62, 'Fases', '09'), (62, 'Plano', 'www.stones.mx')]
    k = [P('M%d %d h%d v%d h%d Z' % (kx, ky, kw, sum(f[0] for f in filas), -kw), 2.2, t=T_CAR, d=.7)]
    y = ky
    for i, (alto, eti, val) in enumerate(filas):
        if i:
            k.append(L(kx, y, kx + kw, y, 1.6, t=T_CAR + .25 + .1 * i, d=.3)); k.append(L(kx + 150, y, kx + 150, y + alto, 1.2, .9, t=T_CAR + .35 + .1 * i, d=.14))
            k.append(texto(kx + 20, y + 39, eti, 'eti', t=T_CAR + .5 + .12 * i, ancho=120)); k.append(texto(kx + 172, y + 42, val, 'val', t=T_CAR + .58 + .12 * i, ancho=270))
        else:
            k.append('<image id="logo" href="file://%slogo_white.png" x="%d" y="%d" width="210" opacity="0"/>' % (ASS, kx + 22, y + 22))
        y += alto
    o.append('<g id="cartela">%s</g>' % ''.join(k))
    return ''.join(o), piezas


def pagina():
    svg, piezas = mundo_svg()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#06402F}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif;font-weight:300;color:#F4F1E8;-webkit-font-smoothing:antialiased}
#papel{position:absolute;inset:0;background:radial-gradient(ellipse 90% 70% at 50% 42%,#0C5E45 0%,#06402F 58%,#03261C 100%)}
svg{position:absolute;left:0;top:0}
.ln{stroke-width:calc(var(--w)*var(--k,1)*1.25px);stroke-linecap:round;stroke-linejoin:round}
svg text{font-family:Poppins;fill:#F4F1E8}
.mini{font-size:12.5px;letter-spacing:.14em;font-weight:400}.mini2{font-size:23px;letter-spacing:.14em;font-weight:400;text-transform:uppercase;opacity:.8}
.rot{font-size:15px;letter-spacing:.2em;font-weight:400;text-transform:uppercase}.rot2{font-size:28px;letter-spacing:.2em;font-weight:400;text-transform:uppercase}
.cap{font-size:16px;letter-spacing:.26em;font-weight:400;text-transform:uppercase}.cap2{font-size:22px;letter-spacing:.26em;font-weight:400}
.hn{font-size:15px;font-weight:500;letter-spacing:.04em;fill:#06402F}.hf{font-size:15.5px;letter-spacing:.13em;font-weight:400;text-transform:uppercase}
.li{font-size:24px;letter-spacing:.14em;font-weight:400;text-transform:uppercase}.ln2{font-size:13px;font-weight:500}.pv{font-size:15px;letter-spacing:.1em;font-weight:400;text-transform:uppercase}
.eti{font-size:19px;letter-spacing:.2em;text-transform:uppercase;opacity:.66}.val{font-size:29px;letter-spacing:.04em;font-weight:400}
em{font-style:normal;color:#D5B84F}
.h{position:absolute;left:100px;top:330px;font-size:90px;line-height:1.07;letter-spacing:-.037em;visibility:hidden}
.h span.b{display:block}
.h.ab{top:1338px;font-size:80px}.h.c{font-size:84px}
#marco{position:absolute;inset:34px;border:1.5px solid rgba(244,241,232,.2)}
'''
    js = '''
const C={x:800,y:700,s:2.0,sh:0,rot:0};
const PZ=%(piezas)s;
const cam=document.getElementById('cam'), torre=document.getElementById('torre');
PZ.forEach(p=>{p.el=document.getElementById(p.id); p.x=p.x0; p.y=p.y0; p.r=p.r0;});
function aplica(){
  cam.setAttribute('transform','translate('+(540-C.x*C.s)+' '+(960-(C.y+C.sh)*C.s)+') scale('+C.s+')');
  cam.style.setProperty('--k', Math.pow(C.s,-0.5));
  torre.setAttribute('transform','rotate('+C.rot+' %(x0)d %(g)d)');
  PZ.forEach(p=>p.el.setAttribute('transform','translate('+p.x+' '+p.y+') rotate('+p.r+')'));
}
const tl=M.tl;
// trazos que se dibujan solos
document.querySelectorAll('.tr').forEach(el=>{
  const Lg=el.getTotalLength(), t=parseFloat(el.dataset.t), d=parseFloat(el.dataset.d||Math.min(.5,Math.max(.12,Lg/900)));
  el.style.strokeDasharray=Lg+' '+(Lg+4); el.style.strokeDashoffset=Lg; el.style.visibility='hidden';
  tl.set(el,{visibility:'visible'},t); tl.to(el,{strokeDashoffset:0,duration:d,ease:'power1.inOut'},t);
  if(el.dataset.x) tl.to(el,{strokeDashoffset:Lg,duration:.25,ease:'power2.in'},parseFloat(el.dataset.x));
});
document.querySelectorAll('.ap').forEach(el=>{ gsap.set(el,{opacity:0}); tl.to(el,{opacity:1,duration:.18,ease:'power2.out'},parseFloat(el.dataset.t)); });
document.querySelectorAll('.esc').forEach(el=>{ tl.to(el,{attr:{width:parseFloat(el.dataset.w)},duration:parseFloat(el.dataset.d||.3),ease:'power1.inOut'},parseFloat(el.dataset.t)); });
document.querySelectorAll('.escy').forEach(el=>{ tl.to(el,{attr:{height:parseFloat(el.dataset.h)},duration:parseFloat(el.dataset.d||.4),ease:'power1.inOut'},parseFloat(el.dataset.t)); });
// agua
tl.to('#olas',{opacity:1,duration:.3},0.95); tl.fromTo('#olas',{x:0},{x:-32,duration:1.1,ease:'none',repeat:24},0);
// cámara
const seg=(t0,t1,a,b,e)=>tl.fromTo(C,a,Object.assign({duration:t1-t0,ease:e,immediateRender:false},b),t0);
seg(0,3.0,{x:800,y:700,s:2.0},{x:800,y:708,s:2.1},'sine.inOut');
seg(3.0,%(baja0).3f,{x:800,y:708,s:2.1},{x:800,y:712,s:2.16},'sine.inOut');
seg(%(baja0).3f,%(baja1).3f,{x:800,y:712,s:2.16},{x:800,y:1384,s:1.9},'power2.inOut');
seg(%(baja1).3f,%(abre).3f,{x:800,y:1384,s:1.9},{x:800,y:1392,s:2.0},'sine.inOut');
seg(%(abre).3f,%(ancha).3f,{x:800,y:1392,s:2.0},{x:540,y:960,s:1.0},'power3.inOut');
seg(%(ancha).3f,%(borra).3f,{x:540,y:960,s:1.0},{x:540,y:966,s:1.035},'sine.inOut');
seg(%(borra).3f,%(hil).3f,{x:540,y:966,s:1.035},{x:806,y:1404,s:1.72},'power2.inOut');
seg(%(hil).3f,%(der).3f,{x:806,y:1404,s:1.72},{x:806,y:1408,s:1.8},'sine.inOut');
seg(%(der).3f,%(fin).3f,{x:806,y:1408,s:1.8},{x:540,y:960,s:1.0},'power2.inOut');
seg(%(fin).3f,%(dur).3f,{x:540,y:960,s:1.0},{x:540,y:963,s:1.028},'sine.inOut');
tl.to('#lista',{opacity:0,duration:.2,ease:'power2.in'},%(baja0).3f-.2);
// la grieta sacude; la pila cede y la torre se ladea
const golpe=(t,a)=>{tl.to(C,{sh:-a,duration:.045,ease:'power2.out'},t); tl.to(C,{sh:0,duration:.34,ease:'power4.out'},t+.045);};
golpe(%(grieta).3f,5); golpe(%(cede).3f,11); golpe(%(cede).3f+.42,6);
tl.set('#pilaR',{opacity:0},%(cede).3f);
PZ.forEach(p=>{ tl.set(p.el,{opacity:1},%(cede).3f); tl.to(p,{x:p.x1,y:p.y1,duration:p.d,ease:'power2.in'},%(cede).3f); tl.to(p,{r:p.r1,duration:p.d,ease:'power1.in'},%(cede).3f); });
tl.to(C,{rot:3.75,duration:.46,ease:'power2.in'},%(cede).3f); tl.to(C,{rot:3.2,duration:.5,ease:'power3.out'},%(cede).3f+.46);
tl.to('#ang3',{opacity:1,duration:.2},%(ancha).3f-.1);
// se borra lo roto
tl.to(['#roto','#detalle'],{opacity:0,duration:.28,ease:'power2.in'},%(borra).3f);
// la torre se endereza sobre sus hiladas
tl.to(C,{rot:0,duration:.95,ease:'back.out(1.5)'},%(der).3f);
tl.to('#ang3',{opacity:0,duration:.12},%(der).3f+.55); tl.to('#ang0',{opacity:1,duration:.15},%(der).3f+.6);
tl.to('#plomo',{opacity:0,duration:.4},%(der).3f+1.5);
tl.to('#logo',{opacity:1,duration:.3},%(car).3f+.3);
// titulares (fijos a la pantalla)
const f1=M.porPalabra('#t1',0.10); M.quieto('#t1',f1+0.05,2.95); M.corta('#t1',3.0);
M.tinta('#t2',%(baja1).3f+0.2,{espera:.12,cada:.1}); M.quieto('#t2',%(baja1).3f+0.9,%(abre).3f-0.2); M.sale('#t2',%(abre).3f+0.05,{dur:.16});
M.tinta('#t4',%(ancha).3f-0.05,{espera:.12,cada:.09}); M.quieto('#t4',%(ancha).3f+0.9,%(borra).3f-0.2); M.sale('#t4',%(borra).3f,{dur:.16});
M.tinta('#t5',%(hil).3f+0.25,{espera:.1,cada:.09}); M.quieto('#t5',%(hil).3f+1.0,%(der).3f-0.2); M.sale('#t5',%(der).3f+0.05,{dur:.16});
M.linea('#t6a',%(fin).3f+0.15,{dur:.2}); M.linea('#t6b',%(fin).3f+0.37,{dur:.2}); M.linea('#t6c',%(fin).3f+0.9,{dur:.2}); M.linea('#t6d',%(fin).3f+1.12,{dur:.2}); M.quieto('#t6',%(fin).3f+1.5,%(dur).3f);
M.listo(%(dur).3f);
window.setT = t => { M.tl.time(Math.max(0, t), false); aplica(); };
window.setT(0);
''' % dict(piezas=json.dumps(piezas), x0=X0, g=G, abre=T_ABRE, ancha=T_ANCHA, borra=T_BORRA, hil=T_HIL, der=T_DER, car=T_CAR, dur=DUR, grieta=T_GRIETA, cede=T_CEDE, baja0=T_BAJA0, baja1=T_BAJA1, fin=T_FIN)
    rej = ('<pattern id="r40" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="%s" stroke-width="1" opacity=".045"/></pattern>'
           '<pattern id="r200" width="200" height="200" patternUnits="userSpaceOnUse"><path d="M200 0H0V200" fill="none" stroke="%s" stroke-width="1.4" opacity=".085"/></pattern>' % (INK, INK))
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body><div id="papel"></div>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + rej + '</defs><g id="cam">'
         '<rect x="-1000" y="-600" width="3200" height="3400" fill="url(#r40)"/><rect x="-1000" y="-600" width="3200" height="3400" fill="url(#r200)"/>' + svg + '</g></svg>'
         '<div id="marco"></div>'
         '<div class="h" id="t1">Todos quieren<br>el penthouse<br>con alberca.</div>'
         '<div class="h ab" id="t2">Pocos preguntan<br>por los cimientos.</div>'
         '<div class="h c" id="t4">Sin cimientos,<br>lo de arriba<br>se viene abajo.</div>'
         '<div class="h ab" id="t5">En STONES empezamos<br><em>por abajo.</em></div>'
         '<div class="h c" id="t6" style="visibility:visible"><span class="b" id="t6a">Primero,</span><span class="b" id="t6b">los cimientos.</span><span class="b" id="t6c">Después,</span><span class="b" id="t6d">la alberca.</span></div>'
         '<script>' + open(GSAP).read() + '</script><script>' + open(LETRA).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'plano2.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


def muestras(t):
    if T_BAJA0 + .05 <= t < T_BAJA1 - .04: return 16
    if T_ABRE + .08 <= t < T_ANCHA - .04 or T_BORRA + .08 <= t < T_HIL - .04: return 12
    if T_DER + .15 <= t < T_FIN - .1: return 8
    return 1


def filma(html, salida=None, cuadros=None, carpeta=None):
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=2.0)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.goto('file://' + html); pg.wait_for_timeout(600); pg.evaluate('document.fonts.ready')
        pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')

        def foto(t):
            pg.evaluate('setT(%f)' % t)
            return cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg', quality=93), np.uint8), cv2.IMREAD_COLOR)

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
        if cuadros:
            os.makedirs(carpeta, exist_ok=True); rutas = []
            for t in sorted(cuadros):
                r = os.path.join(carpeta, 'c_%s.jpg' % ('%06.3f' % t).replace('.', '_')); cv2.imwrite(r, cuadro(int(round(t * FPS))), [cv2.IMWRITE_JPEG_QUALITY, 90]); rutas.append(r)
            b.close(); return rutas
        t0 = time.time(); tmp = salida[:-4] + '.tmp.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17',
                               '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        for n in range(int(round(DUR * FPS))):
            ff.stdin.write(cv2.cvtColor(cuadro(n), cv2.COLOR_BGR2RGB).tobytes())
        ff.stdin.close(); rc = ff.wait(); b.close()
        if rc == 0: os.replace(tmp, salida)
        print('filmado rc=%d en %.0f s' % (rc, time.time() - t0))


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6))))
    else:
        final = os.path.join(AQUI, 'STONES - El penthouse - plano a linea - version larga - reel 9x16.mp4')
        filma(html, final)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, 'STONES - El penthouse - plano a linea - version larga - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vf', 'crop=1080:1350:0:285', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final)
