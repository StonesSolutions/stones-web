"""«El SPoC» · reel en PLANO A LÍNEA (PUNTA DE LANZA · Consejo del consultor · domingo 3 de enero de 2027) · 26.7 s · 1080×1920.
Diagrama de instalaciones: cinco áreas de la empresa y un consultor. Papel negro y tinta blanca; el color llega con la solución:
DORADO (#D5B84F) para lo más importante (nodo SPoC, línea única, la persona sola, «SPoC:» y «Una sola voz.», filete de la cartela) y
JADE (#1DB888 / #12805E) para lo que ya está en orden (líneas limpias, sobres que pasan, estaciones encendidas, fichas de las notas, palomitas).
El arranque (enredo y sobres atorados, hasta 7.7 s) es blanco, negro y grises: de ahí sale la portada (python3 reel.py portada).

GUION (tiempos reales del video)
  0.00–4.10  ENREDO, de cerca. Las líneas entre las cinco áreas y el consultor se trazan cruzadas y salen sobres por ellas.
             Toma A sobre las áreas (0–2.0), barrido (2.0–2.8) y toma B sobre el consultor.  «Cuando un proyecto / se atrasa, casi nunca / es por el sistema.»
  4.10–7.05  La cámara se mete al enredo: seis sobres se atoran a media línea y a cada uno le sale un signo de interrogación.  «Es porque nadie / tenía quién decidiera.»
  7.00–11.3  Se borra el enredo; la cámara se abre a la lámina completa. Se dibuja el nodo SPoC (relleno blanco), las cinco áreas se conectan
             a él y de él sale una sola línea al consultor. Los sobres ya pasan.  «SPoC: / punto único / de contacto.»
  11.3–15.85 DETALLE de la línea única: un sobre pasa por tres estaciones y cada una se activa con su dibujo
             (carpeta, sello con palomita, hoja firmada).  «Reúne la información. / Consigue las decisiones. / Valida cada entrega.»
  15.85–20.9 NOTAS de plano, con llamada desde el nodo.  «Elígelo así:»  1 Conoce la operación completa. · 2 Puede decidir. ·
             3 Tiene tiempo real en la agenda. · 4 Comunica hacia adentro.
  20.9–26.7  Toma abierta. Detalle ampliado del nodo: cinco cabezas alrededor de una mesa, tachadas; se borran y queda una sola persona con su voz.
             «Un comité no es / un punto de contacto. / Una persona. / Una sola voz.»  Cartela: PUNTA DE LANZA · Consejo del consultor · www.stones.mx/blog
La filmación guarda cada cuadro en disco (carpeta cuadros_<marca>) y reanuda si el navegador se cae; al final aplica el grano y codifica.
Sonido: sale mudo (la música la elige Raúl).

  python3 reel.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel.py film                             video 9:16 y 4:5
"""
import os, sys, math, json, random, subprocess, time
import numpy as np, cv2
from PIL import ImageFont
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 26.7
INK, PAPEL = '#F3F2EE', '#0B0B0B'
ORO, JADE, JADE2, JADE3, MARFIL, GRIS, GRIS2 = '#D5B84F', '#1DB888', '#12805E', '#0E6A4E', '#F4F1E8', '#8E8E8E', '#C4C4C4'    # el color llega con la solución
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
LETRA = '/home/claude/animaciones/movimiento/letra.js'
rnd = random.Random(11)

# ---------- la lámina ----------
AX0, AX1, AH = 100, 345, 68                                   # cajas de las áreas
AY = [750, 870, 990, 1110, 1230]
AREAS = ['VENTAS', 'ALMACÉN', 'COMPRAS', 'CONTABILIDAD', 'DIRECCIÓN']
SX, SY, SR = 514, 990, 64                                     # nodo SPoC
CX0, CX1, CH = 790, 980, 72                                   # caja del consultor
MX = [631, 684, 737]                                          # estaciones sobre la línea única
NOTAS = ['Conoce la operación completa.', 'Puede decidir.', 'Tiene tiempo real en la agenda.', 'Comunica hacia adentro.']
NY = [590, 648, 706, 764]
DX, DY, DR = 812, 1392, 118                                    # detalle ampliado

T = dict(emp0=4.1, emp1=4.6, borra=7.0, abre0=7.05, abre1=7.85, nodo=7.72, fan=8.3, unica=9.25, flu=9.6,
         pan0=2.0, pan1=2.8, baja0=11.3, baja1=12.0, m=[12.25, 13.35, 14.45], llega=16.25, t4out=15.85,
         not0=15.85, not1=16.55, notas=[16.7, 17.58, 18.46, 19.34], borra2=20.9,
         fin0=20.9, fin1=21.7, det=21.6, tacha=23.3, cambia=24.0, t6c=24.2, t6d=24.65, car=24.8)

_F = {}
def ancho(s, px, peso='Regular', ls=0.0):
    """Ancho real de un texto en Poppins (para que el recorte que lo escribe no lo corte)."""
    f = _F.get(peso) or _F.setdefault(peso, ImageFont.truetype(ASS + 'Poppins-%s.ttf' % peso, 200))
    return f.getlength(s) * px / 200.0 + ls * px * len(s)


def at(t=None, d=None, x=None, cls=''):
    """Atributos de animación: t = cuándo se traza, d = cuánto tarda, x = cuándo se borra. Sin t y con x: ya está dibujado y solo se borra."""
    s = ' class="ln%s%s"' % (' tr' if t is not None else (' bx' if x is not None else ''), (' ' + cls) if cls else '')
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


def P(dd, w=2.0, op=1.0, c=INK, t=None, d=None, x=None, fill='none', dash=None, id=None):
    return '<path %sd="%s" stroke="%s" style="--w:%.2f" opacity="%.2f" fill="%s"%s%s/>' % ('id="%s" ' % id if id else '', dd, c, w, op, fill, ' stroke-dasharray="%s"' % dash if dash else '', at(t, d, x))


def circ(cx, cy, r, w=2.0, op=1.0, t=None, d=None, x=None, fill='none', a0=-90, c=INK):
    """Círculo como trazo (para que se dibuje solo), empezando en el ángulo a0."""
    th = math.radians(a0)
    sx, sy, ex, ey = cx + r * math.cos(th), cy + r * math.sin(th), cx - r * math.cos(th), cy - r * math.sin(th)
    return P('M%.1f %.1f A%.1f %.1f 0 1 1 %.1f %.1f A%.1f %.1f 0 1 1 %.1f %.1f' % (sx, sy, r, r, ex, ey, r, r, sx, sy), w, op, c, t=t, d=d, x=x, fill=fill)


def texto(x, y, s, cls, t=None, ancho=None, anchor='start', extra='', d=None):
    """Texto del plano. Con t, se escribe de izquierda a derecha (recorte que crece)."""
    if t is None:
        return '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" %s>%s</text>' % (x, y, cls, anchor, extra, s)
    i = texto.n = getattr(texto, 'n', 0) + 1
    x0 = x if anchor == 'start' else (x - ancho if anchor == 'end' else x - ancho / 2)
    return ('<clipPath id="ct%d"><rect class="esc" data-t="%.3f" data-w="%.1f" %sx="%.1f" y="%.1f" width="0" height="60"/></clipPath>'
            '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" clip-path="url(#ct%d)" %s>%s</text>') % (
                i, t, ancho + 8, 'data-d="%.2f" ' % d if d else '', x0 - 4, y - 44, x, y, cls, anchor, i, extra, s)


def cr(pts):
    """Curva suave (Catmull-Rom) por los puntos: el cable que da vueltas."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    d = 'M%.1f %.1f' % pts[0]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        d += ' C%.1f %.1f %.1f %.1f %.1f %.1f' % (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0, p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0, p2[0], p2[1])
    return d


# el enredo: (id, puntos, segundo en que se traza [None = ya está al empezar], duración)
ENREDO = [
    ('a', [(345, 744), (452, 790), (566, 880), (502, 1010), (612, 1110), (722, 1046), (790, 1004)], None, 0),
    ('d', [(345, 1104), (404, 1000), (472, 860), (600, 1010), (690, 1200), (770, 1110), (790, 1016)], None, 0),
    ('g', [(345, 878), (447, 1030), (404, 1190), (345, 1222)], None, 0),
    ('h', [(345, 758), (414, 850), (472, 950), (345, 984)], None, 0),
    ('f', [(345, 750), (522, 826), (582, 1000), (480, 1150), (345, 1118)], 0.20, .75),
    ('b', [(345, 864), (422, 950), (540, 780), (682, 806), (640, 960), (730, 930), (790, 978)], 0.55, 1.0),
    ('j', [(345, 872), (484, 888), (522, 1060), (402, 1124), (345, 1110)], 0.95, .7),
    ('c', [(345, 992), (432, 1090), (520, 1215), (642, 1160), (580, 960), (700, 870), (760, 950), (790, 966)], 1.30, 1.1),
    ('e', [(345, 1230), (462, 1262), (560, 1090), (450, 930), (620, 846), (742, 1000), (790, 992)], 1.75, 1.1),
    ('i', [(345, 1000), (500, 1066), (542, 1232), (430, 1272), (345, 1238)], 2.15, .8),
    ('k', [(836, 954), (818, 840), (700, 790), (560, 806), (440, 770), (345, 746)], 2.55, .95),
    ('l', [(850, 1026), (838, 1170), (720, 1250), (600, 1262), (480, 1200), (345, 1116)], 3.05, 1.0),
    ('m', [(345, 880), (520, 962), (660, 900), (700, 1010), (620, 1076), (560, 985), (680, 958), (790, 984)], 4.75, 1.0),
    ('n', [(345, 1220), (432, 1150), (640, 1210), (730, 880), (560, 826), (345, 762)], 5.55, 1.0),
]
# sobres que se atoran: (línea, segundo en que sale, segundo en que se atora, en qué parte de la línea)
ATORADOS = [('a', 0.0, 4.60, .50), ('b', 1.5, 4.95, .70), ('e', 2.8, 5.30, .62), ('c', 2.3, 5.65, .52), ('k', 3.3, 6.00, .42), ('i', 3.0, 6.30, .42)]


def sobre(id, jade=False):
    """Sobre. Los que se atoran van en tinta; los que ya pasan, en jade."""
    f, s1, s2 = (JADE2, JADE, MARFIL) if jade else (PAPEL, INK, INK)
    return ('<g id="%s" opacity="0"><path d="M-14 -9.5 h28 v19 h-28 Z" fill="%s" stroke="%s" class="ln" style="--w:1.7"/>'
            '<path d="M-14 -9.5 L0 2 L14 -9.5" fill="none" stroke="%s" class="ln" style="--w:1.3"/></g>') % (id, f, s1, s2)


def caja(x0, y0, x1, y1, w=2.5, extra=''):
    return ('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x0, y0, x1 - x0, y1 - y0, PAPEL) + extra
            + L(x0, y0, x1, y0, w, over=4) + L(x1, y0, x1, y1, w, over=4) + L(x1, y1, x0, y1, w, over=4) + L(x0, y1, x0, y0, w, over=4))


def mundo_svg():
    o, V = [], []
    # ---------- marcas de registro de la lámina ----------
    reg = ''
    for (x, y) in ((80, 692), (1000, 692), (80, 1286), (1000, 1286)):
        reg += L(x - 12, y, x + 12, y, 1.0, .5) + L(x, y - 12, x, y + 12, 1.0, .5)
    o.append('<g id="registro">%s</g>' % reg)

    # ---------- el enredo ----------
    e = []
    for n, (id, pts, t, d) in enumerate(ENREDO):
        fino = id in 'ghfjin'                                                                             # entre áreas: más delgadas; hacia el consultor: más gruesas
        e.append(P(cr(pts), 1.25 if fino else 1.9, .82 if fino else .95, t=t, d=d or None, x=T['borra'] + .018 * n, id='e_' + id))
    o.append('<g id="enredo">%s</g>' % ''.join(e))

    # ---------- las líneas limpias: cinco al SPoC y una sola al consultor ----------
    c, rutas = [], []
    for i, y in enumerate(AY):
        x1 = AX1 + 30
        dx, dy = x1 - SX, y - SY
        n = math.hypot(dx, dy)
        px, py = SX + dx / n * (SR + 4), SY + dy / n * (SR + 4)
        c.append(P('M%d %d L%d %d L%.1f %.1f' % (AX1, y, x1, y, px, py), 2.6, c=JADE, t=T['fan'] + .15 * i, d=.34))
        rutas.append('<path id="r_in%d" d="M%d %d L%d %d L%d %d" fill="none" stroke="none"/>' % (i, AX1 - 16, y, x1, y, SX, SY))
        V.append(dict(id='in%d' % i, ruta='r_in%d' % i))
    c.append(L(SX + SR, SY, CX0, SY, 3.8, c=ORO, t=T['unica'], d=.42))
    c.append(P('M%d %d l-14 -8 v16 Z' % (CX0 - 1, SY), 1.6, c=ORO, t=T['unica'] + .36, d=.16, fill=ORO))
    rutas.append('<path id="r_out" d="M%d %d L%d %d" fill="none" stroke="none"/>' % (SX, SY, CX0 + 16, SY))
    o.append('<g id="limpio">%s</g>' % ''.join(c))
    for j in range(5): V.append(dict(id='out%d' % j, ruta='r_out'))
    V.append(dict(id='ent', ruta='r_out'))

    # ---------- las tres estaciones de la línea única, cada una con su dibujo ----------
    m = []
    for k, x in enumerate(MX):
        tm = T['m'][k]
        arriba = k != 1
        m.append('<circle cx="%d" cy="%d" r="20" fill="%s" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.1" stroke-opacity=".55"/>' % (x, SY, PAPEL, INK, T['baja1'] - .12 + .06 * k))
        m.append(circ(x, SY, 20, 3.0, c=JADE, t=tm, d=.3))
        m.append('<circle cx="%d" cy="%d" r="6.5" fill="%s" class="ap" data-t="%.2f"/>' % (x, SY, JADE, tm + .05))          # encendida
        m.append(texto(x, SY + (42 if arriba else -29), str(k + 1), 'mk ap" data-t="%.2f' % (tm + .1), anchor='middle'))
        y0, y1 = (SY - 22, SY - 44) if arriba else (SY + 22, SY + 44)
        m.append(L(x, y0, x, y1, 1.6, c=JADE, t=tm + .1, d=.12))
    # 1 · carpeta (reúne la información)
    cx, cy, t0 = MX[0], SY - 72, T['m'][0] + .2
    m.append(P('M%d %d h20 l6 7 h32 v34 h-58 Z' % (cx - 29, cy - 18), 2.2, c=JADE, t=t0, d=.5))
    m.append(P('M%d %d v-12 h30 v12' % (cx - 8, cy - 11), 1.6, c=JADE, t=t0 + .3, d=.25) + L(cx - 2, cy - 17, cx + 16, cy - 17, 1.1, .9, JADE, t=t0 + .5, d=.1))
    m.append(L(cx - 29, cy - 2, cx + 29, cy - 2, 1.3, .95, JADE, t=t0 + .42, d=.2))
    # 2 · sello con palomita (consigue las decisiones): cae de golpe
    cx, cy = MX[1], SY + 72
    m.append('<g id="sello" opacity="0">%s%s%s</g>' % (circ(cx, cy, 26, 2.6, c=JADE), circ(cx, cy, 19.5, 1.1, .8, c=JADE), P('M%d %d l8 9 l14 -19' % (cx - 11, cy + 1), 3.2, c=JADE)))
    # 3 · hoja firmada (valida cada entrega)
    cx, cy, t0 = MX[2], SY - 72, T['m'][2] + .2
    m.append(P('M%d %d h27 l13 13 v39 h-40 Z' % (cx - 20, cy - 26), 2.2, c=JADE, t=t0, d=.36) + P('M%d %d v13 h13' % (cx + 7, cy - 26), 1.4, c=JADE, t=t0 + .22, d=.12))
    m.append(L(cx - 12, cy - 9, cx + 4, cy - 9, 1.2, .9, JADE, t=t0 + .28, d=.08) + L(cx - 12, cy - 1, cx + 12, cy - 1, 1.2, .9, JADE, t=t0 + .34, d=.08))
    m.append(P('M%d %d q3 -12 7 -3 q3 8 6 -3 q3 -8 6 1 q2 4 8 -2' % (cx - 13, cy + 17), 1.9, c=JADE, t=t0 + .44, d=.36) + L(cx - 14, cy + 21, cx + 14, cy + 21, 1.0, .8, JADE, t=t0 + .4, d=.1))
    m.append(P('M%d %d l6 7 l12 -15' % (CX1 - 32, SY - CH / 2 - 23), 3.0, c=JADE, t=T['llega'] + .05, d=.22))                       # palomita de recibido en el consultor
    o.append('<g id="marcas">%s</g>' % ''.join(m))

    # ---------- rutas (invisibles) y sobres ----------
    o.append('<g id="rutas">%s</g>' % ''.join(rutas))
    s = []
    for n, (id, t0, t1, p) in enumerate(ATORADOS):
        V.insert(n, dict(id='at%d' % n, ruta='e_' + id, t0=t0, t1=t1, ps=p))
    for v in V: s.append(sobre(v['id'], jade='ps' not in v))
    o.append('<g id="sobres">%s</g>' % ''.join(s))
    o.append('<g id="dudas">%s</g>' % ''.join('<text id="q%d" class="q" text-anchor="middle" style="opacity:0">?</text><text id="qq%d" class="q q2" text-anchor="middle" style="opacity:0">?</text>' % (n, n) for n in range(len(ATORADOS))))

    # ---------- las cinco áreas ----------
    a = []
    for i, (y, nom) in enumerate(zip(AY, AREAS)):
        a.append(caja(AX0, y - AH // 2, AX1, y + AH // 2, extra='<rect id="aj%d" x="%d" y="%d" width="%d" height="%d" fill="%s" style="opacity:0"/>' % (i, AX0, y - AH // 2, AX1 - AX0, AH, JADE3)))   # al final, el área queda en jade
        a.append(L(AX0 + 10, y - AH // 2 + 3, AX0 + 10, y + AH // 2 - 3, .9, .6))
        a.append(texto(AX0 + 25, y + 9, nom, 'lab'))
        a.append(texto(AX0 + 2, y - AH // 2 - 9, 'A%d' % (i + 1), 'mini'))
        a.append('<circle cx="%d" cy="%d" r="5.5" fill="%s" stroke="%s" class="ln" style="--w:1.6"/>' % (AX1, y, PAPEL, INK))
        a.append('<circle cx="%d" cy="%d" r="6" fill="%s" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.6"/>' % (AX1, y, JADE, JADE, T['fan'] + .15 * i))   # ya conectada: jade
    o.append('<g id="areas">%s</g>' % ''.join(a))

    # ---------- el consultor (doble línea: viene de fuera) ----------
    k = caja(CX0, SY - CH // 2, CX1, SY + CH // 2, 2.4)
    k += P('M%d %d H%d V%d H%d Z' % (CX0 + 5, SY - CH // 2 + 5, CX1 - 5, SY + CH // 2 - 5, CX0 + 5), 1.0, .7)
    k += texto((CX0 + CX1) / 2 + 1, SY + 9, 'CONSULTOR', 'lab', anchor='middle') + texto(CX0 + 2, SY - CH // 2 - 9, 'C1', 'mini')
    o.append('<g id="consultor">%s</g>' % k)

    # ---------- el nodo SPoC: dorado, lo más importante de la lámina ----------
    n = circ(SX, SY, SR + 10, 1.4, .95, t=T['nodo'], d=.4, c=ORO) + circ(SX, SY, SR, 2.4, t=T['nodo'] + .08, d=.34, a0=180, c=ORO)
    n += '<circle id="spf" cx="%d" cy="%d" r="%d" fill="%s"/>' % (SX, SY, SR, ORO)
    n += '<text id="spt" x="%d" y="%.1f" class="spoc" text-anchor="middle" opacity="0">SPoC</text>' % (SX, SY + 10.5)
    o.append('<g id="spoc">%s</g>' % n)
    o.append('<g id="pulsos"></g>')

    # ---------- notas de plano: cómo elegirlo (llamada desde el nodo) ----------
    nx = SX - 27
    q = [L(nx, SY - math.sqrt((SR + 10) ** 2 - 27 ** 2), nx, NY[0] - 9, 1.4, .9, t=T['not1'] - .2, d=.42)]
    for i, (y, s_) in enumerate(zip(NY, NOTAS)):
        tt = T['notas'][i]
        q.append(L(nx, y - 9, nx + 19, y - 9, 1.4, .9, t=tt, d=.1))
        q.append('<circle id="fn%d" cx="%d" cy="%d" r="14.5" fill="%s" style="opacity:0"/>' % (i, nx + 33, y - 9, JADE2))                          # ficha jade
        q.append(texto(nx + 33, y - 3.4, str(i + 1), 'nn ap" data-t="%.2f' % (tt + .12), anchor='middle'))
        q.append(texto(nx + 58, y, s_, 'nt', t=tt + .16, ancho=ancho(s_, 26, 'Regular', .01) + 6, d=.45))
    o.append('<g id="notas">%s</g>' % ''.join(q))

    # ---------- detalle ampliado del nodo: un comité (tachado) y, después, una sola persona ----------
    td = T['det']
    d = ['<circle cx="%d" cy="%d" r="%d" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.5" fill="none" stroke-dasharray="9 7"/>' % (SX, SY, SR + 22, INK, td)]
    ang = math.atan2(DY - SY, DX - SX)
    d.append(L(SX + (SR + 22) * math.cos(ang), SY + (SR + 22) * math.sin(ang), DX - DR * math.cos(ang), DY - DR * math.sin(ang), 1.3, .9, t=td + .08, d=.32))
    xb = T['cambia']
    com = P('M%d %d a48 20 0 1 0 96 0 a48 20 0 1 0 -96 0' % (DX - 48, DY + 18), 2.2, c=GRIS, t=td + .84, d=.26, x=xb)
    for j, (hx, hy) in enumerate(((DX - 70, DY - 14), (DX - 37, DY - 48), (DX, DY - 60), (DX + 37, DY - 48), (DX + 70, DY - 14))):
        tj = td + .95 + .1 * j
        com += circ(hx, hy, 13, 2.0, t=tj, d=.16, x=xb + .02 * j, c=GRIS)
        com += P('M%d %d q1 -16 17 -16 q16 0 17 16' % (hx - 17, hy + 31), 2.0, c=GRIS, t=tj + .08, d=.14, x=xb + .02 * j)
        for q_ in (-1, 0, 1):                                                                              # cada quien habla: rayitas de voz
            a_ = math.radians(-90 + 28 * q_ + (j - 2) * 14)
            com += L(hx + 20 * math.cos(a_), hy + 20 * math.sin(a_), hx + 29 * math.cos(a_), hy + 29 * math.sin(a_), 1.1, .9, GRIS, t=tj + .16 + .03 * (q_ + 1), d=.06, x=xb)
    tx = T['tacha']
    com += L(DX - 79, DY - 79, DX + 79, DY + 79, 3.8, 1, GRIS2, t=tx, d=.15, x=xb) + L(DX + 79, DY - 79, DX - 79, DY + 79, 3.8, 1, GRIS2, t=tx + .2, d=.15, x=xb)
    t1 = T['t6c']
    una = circ(DX, DY - 26, 27, 3.0, t=t1, d=.3, c=ORO) + P('M%d %d q2 -60 60 -60 q58 0 60 60' % (DX - 60, DY + 76), 3.0, c=ORO, t=t1 + .22, d=.34)
    una += P('M%d %d q13 17 0 34' % (DX + 43, DY - 43), 2.4, c=ORO, t=T['t6d'], d=.14) + P('M%d %d q23 29 0 58' % (DX + 60, DY - 55), 2.4, c=ORO, t=T['t6d'] + .12, d=.16)
    d.append('<clipPath id="lupa"><circle cx="%d" cy="%d" r="%d"/></clipPath><circle cx="%d" cy="%d" r="%d" fill="%s" class="ap" data-t="%.2f"/><circle id="dj" cx="%d" cy="%d" r="%d" fill="%s" style="opacity:0"/><g clip-path="url(#lupa)">%s%s</g>' % (
        DX, DY, DR, DX, DY, DR, PAPEL, td + .72, DX, DY, DR, JADE3, com, una))
    d.append(circ(DX, DY, DR, 2.8, t=td + .3, d=.5, a0=math.degrees(ang) + 180))
    d.append(texto(980, DY - DR - 12, 'Detalle 01', 'rot2', t=td + .85, ancho=ancho('DETALLE 01', 22, 'Regular', .2) + 4, anchor='end'))
    o.append('<g id="detalle">%s</g>' % ''.join(d))

    # ---------- cartela ----------
    kx, ky, kw, tc = 100, 1304, 490, T['car']
    filas = [(84, None, None), (56, 'Sección', 'Consejo del consultor'), (56, 'Blog', 'www.stones.mx/blog')]
    k = [P('M%d %d h%d v%d h%d Z' % (kx, ky, kw, sum(f[0] for f in filas), -kw), 2.2, t=tc, d=.7)]
    k.append('<clipPath id="cfil"><rect class="esc" data-t="%.2f" data-w="%d" data-d=".55" x="%d" y="%d" width="0" height="12"/></clipPath>'
             '<rect x="%d" y="%d" width="%d" height="7" fill="%s" clip-path="url(#cfil)"/>' % (tc + .2, kw + 4, kx - 2, ky - 2, kx - 1, ky - 1, kw + 2, ORO))        # filete dorado
    y = ky
    for i, (alto, eti, val) in enumerate(filas):
        if i:
            k.append(L(kx, y, kx + kw, y, 1.6, t=tc + .25 + .1 * i, d=.3)); k.append(L(kx + 132, y, kx + 132, y + alto, 1.2, .9, t=tc + .35 + .1 * i, d=.14))
            k.append(texto(kx + 18, y + 36, eti, 'eti', t=tc + .5 + .12 * i, ancho=110)); k.append(texto(kx + 150, y + 38.5, val, 'val', t=tc + .58 + .12 * i, ancho=ancho(val, 29, 'Regular', .02) + 6, d=.4))
        else:
            k.append('<image id="logo" href="file://%spdl_linea_claro.svg" x="%d" y="%d" width="310" height="57.8" opacity="0" style="filter:brightness(0) invert(1)"/>' % (ASS, kx + 16, y + 13))
        y += alto
    o.append('<g id="cartela">%s</g>' % ''.join(k))
    return ''.join(o), V


def pagina():
    svg, V = mundo_svg()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0B0B0B}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif;font-weight:300;color:#F3F2EE;-webkit-font-smoothing:antialiased}
#papel{position:absolute;inset:0;background:radial-gradient(ellipse 95% 72% at 50% 48%,#222222 0%,#161616 55%,#0B0B0B 100%)}
svg{position:absolute;left:0;top:0}
.ln{stroke-width:calc(var(--w)*var(--k,1)*1.25px);stroke-linecap:round;stroke-linejoin:round}
svg text{font-family:Poppins;fill:#F3F2EE}
.mini{font-size:12.5px;letter-spacing:.14em;font-weight:400;opacity:.75}
.lab{font-size:25px;letter-spacing:.1em;font-weight:400}
.spoc{font-size:31px;letter-spacing:.01em;font-weight:500;fill:#0B0B0B}
.q{font-size:38px;font-weight:400}.q2{font-size:25px}
.mk{font-size:13.5px;font-weight:500;letter-spacing:.04em}
.nn{font-size:15.5px;font-weight:500;fill:#F4F1E8}.nt{font-size:26px;letter-spacing:.01em;font-weight:400}
.rot2{font-size:22px;letter-spacing:.2em;font-weight:400;text-transform:uppercase}
.eti{font-size:19px;letter-spacing:.2em;text-transform:uppercase;opacity:.66}.val{font-size:29px;letter-spacing:.02em;font-weight:400}
.h{position:absolute;left:100px;top:322px;font-size:80px;line-height:1.07;letter-spacing:-.037em;visibility:hidden}
.h span.b{display:block}
.ficha{display:inline-block;background:#D5B84F;color:#0B0B0B;font-weight:400;line-height:1.04;padding:.01em .17em .05em;border-radius:.04em}
#t3a .ficha{margin-bottom:.1em}#t6d .ficha{margin-top:.1em}
.h em.j{font-style:normal;font-weight:400;color:#1DB888}
.h.n{top:330px;font-size:86px}.h.g{top:330px;font-size:92px}.h.m{top:1186px;font-size:72px;line-height:1.1}
#marco{position:absolute;inset:34px;border:1.5px solid rgba(243,242,238,.2)}
'''
    js = '''
const INK='__INK__', ORO='__ORO__', JADE='__JADE__', T=__T__, V=__V__;
const C={x:390,y:910,s:1.62,sh:0};
const cam=document.getElementById('cam'), el=id=>document.getElementById(id);
V.forEach(v=>{ v.el=el(v.id); v.path=el(v.ruta); v.len=v.path.getTotalLength(); v.p=0; v.o=0; v.r=0; });
function aplica(){
  cam.setAttribute('transform','translate('+(540-C.x*C.s)+' '+(960-(C.y+C.sh)*C.s)+') scale('+C.s+')');
  cam.style.setProperty('--k', Math.pow(C.s,-0.5));
  const ke=Math.min(1.6,Math.max(1,1.9/C.s));                                  // en toma abierta los sobres crecen para que se vean pasar
  V.forEach(v=>{ const pt=v.path.getPointAtLength(v.len*Math.min(1,Math.max(0,v.p)));
    v.el.setAttribute('transform','translate('+pt.x.toFixed(2)+' '+pt.y.toFixed(2)+') rotate('+v.r.toFixed(2)+') scale('+ke.toFixed(3)+')'); v.el.setAttribute('opacity',v.o.toFixed(3)); });
}
const tl=M.tl;
// trazos que se dibujan solos (y se borran en data-x)
document.querySelectorAll('.tr').forEach(e=>{
  const Lg=e.getTotalLength(), t=parseFloat(e.dataset.t), d=parseFloat(e.dataset.d||Math.min(.5,Math.max(.12,Lg/900)));
  e.style.strokeDasharray=Lg+' '+(Lg+4); e.style.strokeDashoffset=Lg; e.style.visibility='hidden';
  tl.set(e,{visibility:'visible'},t); tl.to(e,{strokeDashoffset:0,duration:d,ease:'power1.inOut'},t);
  if(e.dataset.x){ tl.to(e,{strokeDashoffset:Lg,duration:.28,ease:'power2.in'},parseFloat(e.dataset.x)); tl.set(e,{visibility:'hidden'},parseFloat(e.dataset.x)+.28); }
});
// trazos que ya estaban al empezar y solo se borran
document.querySelectorAll('.bx').forEach(e=>{ const Lg=e.getTotalLength(); e.style.strokeDasharray=Lg+' '+(Lg+4); e.style.strokeDashoffset=0;
  tl.to(e,{strokeDashoffset:Lg,duration:.28,ease:'power2.in'},parseFloat(e.dataset.x)); tl.set(e,{visibility:'hidden'},parseFloat(e.dataset.x)+.28); });
document.querySelectorAll('.ap').forEach(e=>{ gsap.set(e,{opacity:0}); tl.to(e,{opacity:1,duration:.18,ease:'power2.out'},parseFloat(e.dataset.t)); });
document.querySelectorAll('.esc').forEach(e=>{ tl.to(e,{attr:{width:parseFloat(e.dataset.w)},duration:parseFloat(e.dataset.d||.3),ease:'power1.inOut'},parseFloat(e.dataset.t)); });
// anillos de pulso
const NS='http://www.w3.org/2000/svg', gp=el('pulsos');
const anillo=(cx,cy,r0,r1,t,d,w,col)=>{ const c=document.createElementNS(NS,'circle'); c.setAttribute('cx',cx); c.setAttribute('cy',cy); c.setAttribute('r',r0); c.setAttribute('fill','none'); c.setAttribute('stroke',col||INK);
  c.setAttribute('class','ln'); c.style.setProperty('--w',w||1.6); c.style.opacity=0; gp.appendChild(c);
  tl.fromTo(c,{attr:{r:r0},opacity:.95},{attr:{r:r1},opacity:0,duration:d||.55,ease:'power2.out',immediateRender:false},t); };
const golpe=(t,a)=>{ tl.to(C,{sh:-a,duration:.045,ease:'power2.out'},t); tl.to(C,{sh:0,duration:.34,ease:'power4.out'},t+.045); };
// sobres: viajan por una ruta
const viaja=(v,t,d,p0,p1,e)=>{ tl.set(v,{o:1},t); tl.fromTo(v,{p:p0},{p:p1,duration:d,ease:e||'power1.inOut',immediateRender:false},t); };
const vid=id=>V.find(v=>v.id==id);

// ---------- 1 y 2 · el enredo: los sobres salen, avanzan despacio y se atoran ----------
V.filter(v=>v.ps!=null).forEach((v,i)=>{
  const p0=(v.t0<=0? .16 : .03);
  if(v.t0<=0){ v.o=1; v.p=p0; } else tl.set(v,{o:1},v.t0);
  tl.fromTo(v,{p:p0},{p:v.ps,duration:v.t1-v.t0,ease:'sine.out',immediateRender:false},v.t0);
  tl.to(v,{p:v.ps-.014,duration:.16,ease:'power2.out'},v.t1); tl.to(v,{r:(i%2?9:-9),duration:.16,ease:'back.out(3)'},v.t1);
  tl.fromTo(v,{p:v.ps-.014},{p:v.ps-.004,duration:.12,ease:'sine.inOut',yoyo:true,repeat:7,repeatDelay:.3,immediateRender:false},v.t1+.34);
  tl.to(v,{o:0,duration:.2,ease:'power2.in'},T.borra);
  const pt=v.path.getPointAtLength(v.len*(v.ps-.014)), q=el('q'+i), q2=el('qq'+i);
  q.setAttribute('x',pt.x+3); q.setAttribute('y',pt.y-22); q2.setAttribute('x',pt.x+30); q2.setAttribute('y',pt.y-34);
  tl.fromTo(q,{opacity:0,scale:.4,svgOrigin:(pt.x+3)+' '+(pt.y-30)},{opacity:1,scale:1,duration:.2,ease:'back.out(2.6)',immediateRender:false},v.t1+.12);
  if(i%2==0) tl.fromTo(q2,{opacity:0,scale:.4,svgOrigin:(pt.x+30)+' '+(pt.y-40)},{opacity:.8,scale:1,duration:.2,ease:'back.out(2.6)',immediateRender:false},Math.min(v.t1+.7,T.borra-.3));
  tl.to([q,q2],{opacity:0,duration:.2,ease:'power2.in'},T.borra);
});

__PUL__.forEach(p=>anillo(p[0],p[1],6,24,p[2],.42,1.2,p[3]));                      // cada línea que llega a una terminal da un pulso

// ---------- 3 · el nodo SPoC ----------
gsap.set('#spf',{scale:0,svgOrigin:'__SX__ __SY__'});
tl.to('#spf',{scale:1,duration:.34,ease:'back.out(1.7)'},T.nodo+.36);
tl.to('#spt',{opacity:1,duration:.16},T.nodo+.56);
anillo(__SX__,__SY__,74,150,T.nodo+.44,.65,2.2,ORO); anillo(__SX__,__SY__,74,112,T.nodo+.6,.6,1.4,ORO); golpe(T.nodo+.5,5);
const IN=[0,1,2,3,4].map(i=>vid('in'+i)), OUT=[0,1,2,3,4].map(i=>vid('out'+i));
// los sobres ya pasan: de cada área al SPoC y, en fila, por la línea única
const entra=(t,cada)=>IN.forEach((v,i)=>{ viaja(v,t+(cada||.13)*i,.52,0,1,'power1.inOut'); tl.set(v,{o:0},t+(cada||.13)*i+.52); anillo(__SX__,__SY__,74,100,t+(cada||.13)*i+.44,.4,1.1,ORO); });
const sale=(j,t,d)=>{ const v=OUT[j]; viaja(v,t,d||.7,0,1,'power1.inOut'); tl.set(v,{o:0},t+(d||.7)); anillo(__CX0__,__SY__,8,34,t+(d||.7)-.06,.4,1.3,JADE); };
const regresa=(t)=>IN.forEach((v,i)=>{ viaja(v,t+.07*i,.55,1,0,'power1.inOut'); tl.set(v,{o:0},t+.07*i+.55); });
entra(T.flu); sale(0,T.flu+.55); sale(1,T.flu+.9); sale(2,T.flu+1.25); sale(3,T.flu+1.6); sale(4,T.flu+1.95,.6);
entra(T.flu+1.1,.09);

// ---------- 4 · la línea única: un sobre pasa por tres estaciones ----------
const ent=vid('ent'), PM=__PM__;
viaja(ent,T.baja1-.08,T.m[0]-T.baja1+.08,.12,PM[0],'power2.out');
tl.to(ent,{p:PM[1],duration:.36,ease:'power2.inOut'},T.m[1]-.36);
tl.to(ent,{p:PM[2],duration:.36,ease:'power2.inOut'},T.m[2]-.36);
tl.to(ent,{p:1,duration:T.llega-15.45,ease:'power1.inOut'},15.45); tl.set(ent,{o:0},T.llega);
[0,1,2].forEach(k=>anillo(__MX__[k],__SY__,22,46,15.08+.12*k,.45,1.5,JADE));               // las tres estaciones, cumplidas
T.m.forEach((t,k)=>{ anillo(__MX__[k],__SY__,22,52,t,.55,1.9,JADE); anillo(__MX__[k],__SY__,22,38,t+.12,.5,1.3,JADE); });
tl.set('#sello',{opacity:1},T.m[1]+.3);
tl.fromTo('#sello',{scale:1.5,rotation:-10,svgOrigin:'__MX1__ __SELY__'},{scale:1,rotation:-6,duration:.14,ease:'power3.in',immediateRender:false},T.m[1]+.3);
golpe(T.m[1]+.44,5); anillo(__MX1__,__SELY__,28,50,T.m[1]+.44,.45,1.5,JADE);
anillo(__CX0__,__SY__,10,44,T.llega,.5,1.9,JADE);

// ---------- 5 · notas: mientras se escriben, la lámina sigue viva ----------
entra(T.notas[0]+.1,.08);
sale(0,T.notas[1]+.05,.8); anillo(__SX__,__SY__,74,112,T.notas[1],.5,1.5,ORO);
sale(1,T.notas[2]+.0,.8); entra(T.notas[2]+.35,.08);
regresa(T.notas[3]+.1); anillo(__SX__,__SY__,74,124,T.notas[3]+.05,.55,1.7,ORO); sale(2,T.notas[3]+.75,.7);
T.notas.forEach((t,i)=>{ tl.fromTo('#fn'+i,{opacity:0,scale:.3,svgOrigin:(__NX__+33)+' '+(__NY__[i]-9)},{opacity:1,scale:1,duration:.22,ease:'back.out(2.4)',immediateRender:false},t+.05); });   // fichas jade
tl.to('#notas',{opacity:0,duration:.25,ease:'power2.in'},T.borra2);

// ---------- 6 · remate ----------
golpe(T.tacha,4); golpe(T.tacha+.2,7);
anillo(__SX__,__SY__,74,140,T.t6d,.7,2.2,ORO); anillo(__SX__,__SY__,74,110,T.t6d+.18,.6,1.4,ORO); anillo(__DXX__,__DYY__,40,112,T.t6d+.05,.6,1.6,ORO);
tl.to(['#t6a','#t6b'],{opacity:.6,duration:.35,ease:'power1.inOut'},T.t6c);                    // el problema se queda en gris; el remate, en color
tl.to('#dj',{opacity:1,duration:.4,ease:'power1.inOut'},T.t6c+.05);                                 // la persona sola, dorada sobre jade
regresa(T.t6d+.08);                                                                       // una sola voz llega a las cinco áreas, que quedan en jade
__AY__.forEach((y,i)=>tl.fromTo('#aj'+i,{opacity:1,scaleX:0,svgOrigin:'__AX1__ '+y},{scaleX:1,duration:.34,ease:'power2.out',immediateRender:false},T.t6d+.08+.07*i+.4));
sale(3,T.t6d+.15,.75); entra(T.t6d+1.05,.1); sale(4,T.t6d+1.0,.75); sale(0,T.t6d+1.5,.7);
tl.to('#logo',{opacity:1,duration:.3},T.car+.3);

// ---------- cámara ----------
const seg=(t0,t1,a,b,e)=>tl.fromTo(C,a,Object.assign({duration:t1-t0,ease:e,immediateRender:false},b),t0);
seg(0,T.pan0,{x:390,y:910,s:1.62},{x:398,y:910,s:1.62},'sine.inOut');
seg(T.pan0,T.pan1,{x:398,y:910,s:1.62},{x:698,y:910,s:1.62},'power2.inOut');
seg(T.pan1,T.emp0,{x:698,y:910,s:1.62},{x:704,y:910,s:1.62},'sine.inOut');
seg(T.emp0,T.emp1,{x:704,y:910,s:1.62},{x:568,y:905,s:2.46},'power2.inOut');
seg(T.emp1,T.borra,{x:568,y:905,s:2.46},{x:567,y:902,s:2.54},'sine.inOut');
seg(T.abre0,T.abre1,{x:567,y:902,s:2.54},{x:540,y:960,s:1.0},'power3.inOut');
seg(T.abre1,T.baja0,{x:540,y:960,s:1.0},{x:547,y:935,s:1.07},'sine.inOut');
seg(T.baja0,T.baja1,{x:547,y:935,s:1.07},{x:612,y:1043,s:2.9},'power2.inOut');
seg(T.baja1,T.t4out,{x:612,y:1043,s:2.9},{x:610,y:1045,s:3.0},'sine.inOut');
seg(T.not0,T.not1,{x:610,y:1045,s:3.0},{x:697,y:843,s:1.62},'power2.inOut');
seg(T.not1,T.fin0,{x:697,y:843,s:1.62},{x:697,y:856,s:1.62},'sine.inOut');
seg(T.fin0,T.fin1,{x:697,y:856,s:1.62},{x:540,y:950,s:1.0},'power2.inOut');
seg(T.fin1,__DUR__,{x:540,y:950,s:1.0},{x:540,y:951,s:1.01},'sine.inOut');

// ---------- titulares (fijos a la pantalla) ----------
const f1=M.porPalabra('#t1',0.08,{cada:.06});  M.corta('#t1',T.emp0);
M.tinta('#t2',T.emp1-.15,{espera:.12,cada:.1}); M.sale('#t2',T.borra+.05,{dur:.16});
M.linea('#t3a',T.nodo+.36,{dur:.2}); M.tinta('#t3b',T.nodo+.62,{espera:.1,cada:.1}); M.sale('#t3',T.baja0+.02,{dur:.16});
M.linea('#t4a',T.m[0]-.05,{dur:.2}); M.linea('#t4b',T.m[1]-.05,{dur:.2}); M.linea('#t4c',T.m[2]-.05,{dur:.2}); M.sale('#t4',T.t4out+.02,{dur:.16});
M.porPalabra('#t5',T.not1-.2,{cada:.09}); M.sale('#t5',T.borra2+.05,{dur:.16});
M.linea('#t6a',T.fin1-.1,{dur:.2}); M.linea('#t6b',T.fin1+.14,{dur:.2}); M.linea('#t6c',T.t6c,{dur:.2}); M.linea('#t6d',T.t6d,{dur:.2});
M.listo(__DUR__);
window.setT = t => { M.tl.time(Math.max(0, t), false); aplica(); };
window.setT(0);
'''
    pm = [(x - SX) / float(CX0 + 16 - SX) for x in MX]
    pul = [[p[-1][0], p[-1][1], t + d, INK] for (_, p, t, d) in ENREDO if t is not None and t + d < T['emp0']] + [[AX1, y, T['fan'] + .15 * i, JADE] for i, y in enumerate(AY)]
    for a, b in (('__INK__', INK), ('__ORO__', ORO), ('__JADE__', JADE), ('__NX__', str(SX - 27)), ('__AY__', json.dumps(AY)), ('__AX1__', str(AX1)), ('__NY__', json.dumps(NY)), ('__DXX__', str(DX)), ('__DYY__', str(DY)), ('__T__', json.dumps(T)), ('__V__', json.dumps(V)), ('__PM__', json.dumps(pm)), ('__PUL__', json.dumps(pul)), ('__MX__', json.dumps(MX)), ('__MX1__', str(MX[1])), ('__SELY__', str(SY + 72)),
                 ('__SX__', str(SX)), ('__SY__', str(SY)), ('__CX0__', str(CX0)), ('__DUR__', '%.3f' % DUR)):
        js = js.replace(a, b)
    rej = ('<pattern id="r40" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="%s" stroke-width="1" opacity=".045"/></pattern>'
           '<pattern id="r200" width="200" height="200" patternUnits="userSpaceOnUse"><path d="M200 0H0V200" fill="none" stroke="%s" stroke-width="1.4" opacity=".085"/></pattern>' % (INK, INK))
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body><div id="papel"></div>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + rej + '</defs><g id="cam">'
         '<rect x="-1000" y="-600" width="3200" height="3400" fill="url(#r40)"/><rect x="-1000" y="-600" width="3200" height="3400" fill="url(#r200)"/>' + svg + '</g></svg>'
         '<div id="marco"></div>'
         '<div class="h" id="t1">Cuando un proyecto<br>se atrasa, casi nunca<br>es por el sistema.</div>'
         '<div class="h n" id="t2">Es porque nadie<br>tenía quién decidiera.</div>'
         '<div class="h g" id="t3" style="visibility:visible"><span class="b" id="t3a"><span class="ficha">SPoC:</span></span><span class="b" id="t3b">punto único<br>de contacto.</span></div>'
         '<div class="h m" id="t4" style="visibility:visible"><span class="b" id="t4a"><em class="j">Reúne</em> la información.</span><span class="b" id="t4b"><em class="j">Consigue</em> las decisiones.</span><span class="b" id="t4c"><em class="j">Valida</em> cada entrega.</span></div>'
         '<div class="h g" id="t5">Elígelo así:</div>'
         '<div class="h" id="t6" style="visibility:visible"><span class="b" id="t6a">Un comité no es</span><span class="b" id="t6b">un punto de contacto.</span><span class="b" id="t6c">Una persona.</span><span class="b" id="t6d"><span class="ficha">Una sola voz.</span></span></div>'
         '<script>' + open(GSAP).read() + '</script><script>' + open(LETRA).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'plano.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


def muestras(t):
    """Desenfoque de movimiento en los barridos de cámara (cuántas exposiciones se funden en el cuadro)."""
    if T['abre0'] + .1 <= t < T['abre1'] - .06 or T['baja0'] + .08 <= t < T['baja1'] - .06: return 12
    if T['fin0'] + .1 <= t < T['fin1'] - .08: return 10
    if T['emp0'] + .06 <= t < T['emp1'] - .05 or T['not0'] + .08 <= t < T['not1'] - .06: return 8
    if T['pan0'] + .12 <= t < T['pan1'] - .12: return 6
    return 1


def filma(html, salida=None, cuadros=None, carpeta=None):
    """Filma a disco, cuadro por cuadro (sin grano), y reanuda si el navegador se cae; al final aplica el grano y codifica."""
    import hashlib, shutil
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=2.0)
    N = int(round(DUR * FPS))

    def abre(pw):
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        errores = []
        pg.on('pageerror', lambda e: errores.append(str(e)))
        pg.goto('file://' + html); pg.wait_for_timeout(600); pg.evaluate('document.fonts.ready')
        pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')
        if errores: print('ERROR JS:', errores[:3], flush=True)
        return b, pg

    def toma(pg, n):
        """El cuadro n sin grano, como JPEG."""
        t = n / FPS; k = muestras(t)
        if k == 1:
            pg.evaluate('setT(%f)' % t)
            return pg.screenshot(type='jpeg', quality=93)
        acc = np.zeros((H, W, 3), np.float32)
        for j in range(k):
            pg.evaluate('setT(%f)' % (t + (j + .5) / k * 0.6 / FPS))
            cv2.accumulate(cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg', quality=93), np.uint8), cv2.IMREAD_COLOR), acc)
        im = cv2.GaussianBlur(cv2.convertScaleAbs(acc, alpha=1.0 / k), (0, 0), sigmaX=1.2, sigmaY=1.2)       # funde las muestras del barrido
        return cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 97])[1].tobytes()

    con_grano = lambda data, n: ac.grano(cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR), n)
    if cuadros:
        os.makedirs(carpeta, exist_ok=True); rutas = []
        with sync_playwright() as pw:
            b, pg = abre(pw)
            for t in sorted(cuadros):
                n = int(round(t * FPS))
                r = os.path.join(carpeta, 'c_%s.jpg' % ('%06.3f' % t).replace('.', '_')); cv2.imwrite(r, con_grano(toma(pg, n), n), [cv2.IMWRITE_JPEG_QUALITY, 90]); rutas.append(r)
            b.close()
        return rutas
    t0 = time.time()
    marca = hashlib.md5(open(html, 'rb').read() + open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:10]
    dirc = os.path.join(AQUI, 'cuadros_' + marca)
    for d in os.listdir(AQUI):                                                                       # cuadros de una versión anterior: fuera
        if d.startswith('cuadros_') and d != 'cuadros_' + marca: shutil.rmtree(os.path.join(AQUI, d), ignore_errors=True)
    os.makedirs(dirc, exist_ok=True)
    ruta = lambda n: os.path.join(dirc, '%05d.jpg' % n)
    faltan = [n for n in range(N) if not os.path.exists(ruta(n))]
    print('faltan %d de %d cuadros' % (len(faltan), N), flush=True)
    caidas = 0
    while faltan:
        try:
            with sync_playwright() as pw:
                b, pg = abre(pw)
                for n in list(faltan):
                    data = toma(pg, n)
                    open(ruta(n) + '.tmp', 'wb').write(data); os.replace(ruta(n) + '.tmp', ruta(n)); faltan.remove(n)
                    if n % 60 == 0: print('cuadro %d de %d · %.0f s' % (n, N, time.time() - t0), flush=True)
                b.close()
        except Exception as e:
            caidas += 1
            print('se cayó el navegador (%s) · reintento %d · faltan %d' % (str(e).splitlines()[0][:90], caidas, len(faltan)), flush=True)
            if caidas > 60: raise
            time.sleep(8)
    tmp = salida[:-4] + '.tmp.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17',
                           '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for n in range(N):
        ff.stdin.write(cv2.cvtColor(con_grano(open(ruta(n), 'rb').read(), n), cv2.COLOR_BGR2RGB).tobytes())
    ff.stdin.close(); rc = ff.wait()
    if rc == 0: os.replace(tmp, salida)
    print('filmado rc=%d en %.0f s · %d caídas del navegador' % (rc, time.time() - t0, caidas), flush=True)


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'portada':                                                                         # portada en blanco y negro: arranque con el primer titular completo
        r = filma(html, cuadros=[float(sys.argv[2]) if len(sys.argv) > 2 else 1.9], carpeta=os.path.join(AQUI, 'rev'))[0]
        g = cv2.cvtColor(cv2.imread(r), cv2.COLOR_BGR2GRAY); im = cv2.merge([g, g, g])
        cv2.imwrite(os.path.join(AQUI, 'portada 9x16.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 94]); cv2.imwrite(os.path.join(AQUI, 'portada 4x5.jpg'), im[285:1635], [cv2.IMWRITE_JPEG_QUALITY, 94])
        print('portadas listas')
    elif sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6))))
    else:
        final = os.path.join(AQUI, 'PUNTA DE LANZA - El SPoC - reel 9x16.mp4')
        filma(html, final)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, 'PUNTA DE LANZA - El SPoC - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vf', 'crop=1080:1350:0:285', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final, flush=True)
