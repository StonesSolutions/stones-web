"""«Reglas de reabastecimiento» · reel en PAPEL RECORTADO (PUNTA DE LANZA · Tip Odoo) · 23.5 s · 1080×1920.
Un anaquel de almacén hecho de papel. Capas cortadas a mano, con sombra y fibra.
COLOR: el arranque (portada) y el problema van en blanco, negro y grises; el color llega con la solución:
hoja de oro para lo que hay que ver (el mínimo, el 3, las 7 piezas, «Odoo») y papel jade para lo que queda completo (el máximo, las cajas repuestas, el 10).
Los objetos se animan «a doses» (12 poses por segundo, como stop-motion); la cámara es multiplano: lámparas, anaqueles lejanos,
anaqueles cercanos y primer plano se mueven a distinta velocidad.

GUION
  0.00–3.00  ANAQUEL LLENO. Caen las últimas cajas, se cuelga el contador (10).  «¿Quién avisa / cuando se acaba?»  Se va la primera caja.
  3.00–6.00  «Se vende. / Nadie cuenta.»  Las cajas salen una por una; el contador de papel baja 9, 8, 7, 6, 5, 4.
  6.00–10.5  La cámara se pega al canto: se clava «MÍNIMO 3», barrido, se clava «MÁXIMO 10», se pega la etiqueta «Ejemplo».
             «Regla de / reabastecimiento: / un mínimo y un máximo / por producto.»
  10.5–14.6  «Al tocar el mínimo, / Odoo prepara / la compra.»  Sale la caja que deja 3; la banderita vibra y por la ranura
             sale sola la papeleta «Solicitud de cotización · 7 piezas» (Ejemplo).
  14.6–19.0  Cámara abierta. La papeleta se desprende; llega el carrito con 7 cajas que brincan a su lugar; el contador vuelve a 10.
             «Justo lo que falta / para el máximo.»
  19.0–23.5  «Que avise Odoo, / no el cliente.»  Tarjeta: PUNTA DE LANZA · Tip Odoo · www.stones.mx/blog. Se sigue vendiendo y el contador sigue contando.
Sonido: pendiente (la música la elige Raúl). Sale mudo.

  python3 reel.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel.py film                             video 9:16 y 4:5
  python3 reel.py portada [segundo]                portada 9x16 y 4x5 (arranque en blanco y negro, primer titular completo)
"""
import os, sys, math, json, random, subprocess, time
import numpy as np, cv2
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 23.5
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
# papeles: blancos, grises y negros
B0, B1, B2, G1, G2, G3, N1, N0 = '#FFFFFF', '#F4F3EF', '#E4E3DE', '#BDBDBD', '#8A8A8A', '#4A4A4A', '#1C1C1C', '#0B0B0B'
# acentos, entran con la solución: hoja de oro, papel jade (dos tonos y un brillo) y marfil
ORO, JA, JB, JC, MAR = 'url(#oro)', '#0E6A4E', '#12805E', '#1DB888', '#F4F1E8'
# grises de la mercancía de abajo (cuerpo, cinta)
CA, CAc, CB, CBc, CC, CCc = '#606060', '#767676', '#303030', '#474747', '#808080', '#9C9C9C'
# el anaquel
SY, CAN = 980, 44                                   # entrepaño protagonista: cara de arriba y alto del canto
S2, S3, PISO = 1300, 1520, 1566                     # entrepaños de abajo y piso
BW, BH, PITCH, BX0 = 66, 86, 80, 124                # caja, paso entre cajas y arranque de la fila
CX = [BX0 + PITCH * (i + .5) for i in range(10)]    # centro de cada lugar
XMIN, XMAX = BX0 + 3 * PITCH, BX0 + 10 * PITCH      # dónde se clavan las banderitas (después de la caja 3 y de la caja 10)
DX0, DX1, DY0, DY1 = 150, 350, 1016, 1136           # el contador que cuelga del canto
FUERA = 1240                                        # hasta dónde viajan las cajas que salen
T = dict(caen=[.08, .21, .33], disp=.75, t1=.10, t1x=2.95, t2=3.1, t2x=5.9, t3=6.05, t3x=10.65, fmin=6.67, fmax=8.17, ej=9.5,
         t4=10.8, t4x=14.75, toca=12.0, pap=12.25, rasga=14.9, t5=15.1, t5x=19.0, carro=15.35, brinca=16.25, lleno=18.17, carro_sale=18.33,
         t6=19.15, cartela=20.42)
SALEN = {10: 2.0, 9: 3.25, 8: 3.75, 7: 4.25, 6: 4.75, 5: 5.25, 4: 11.5}              # cuándo se va cada caja del principio
NSALEN = {10: 19.83, 9: 21.92}                                                     # y dos de las nuevas, al final: se sigue vendiendo
CAMK = [(0, 540, 1040, 1.16, 'none'), (2.0, 544, 1036, 1.20, 'none'), (3.0, 555, 1012, 1.30, 'power2.inOut'), (5.9, 480, 1010, 1.45, 'none'),
        (6.6, 460, 915, 1.80, 'power2.inOut'), (7.6, 466, 915, 1.86, 'none'), (8.2, 872, 915, 1.80, 'power2.inOut'), (8.9, 868, 915, 1.86, 'none'),
        (9.6, 560, 1005, 1.20, 'power2.inOut'), (10.6, 560, 1007, 1.24, 'none'), (11.2, 320, 1014, 1.50, 'power2.inOut'), (14.75, 320, 1016, 1.55, 'none'),
        (15.65, 540, 1068, 0.96, 'power3.inOut'), (19.1, 540, 1064, 0.98, 'none'), (DUR, 540, 1058, 1.02, 'none')]
ANIM = []


def an(id, t, tipo='cae', ox=0.0, oy=0.0, **k):
    ANIM.append(dict(id=id, t=t, tipo=tipo, ox=ox, oy=oy, **k))


capa = lambda cuerpo, dx=5, dy=9, bl=8, op=.42, corte='corte2': '<g style="filter:drop-shadow(%dpx %dpx %dpx rgba(0,0,0,%.2f))"><g filter="url(#%s)">%s</g></g>' % (dx, dy, bl, op, corte, cuerpo)
rect = lambda x, y, w, h, f, rx=0, ex='': '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" %s/>' % (x, y, w, h, rx, f, ex)
oculto = lambda id, cuerpo: '<g id="%s" style="visibility:hidden">%s</g>' % (id, cuerpo)
ondas = lambda y, a: 'M-800 %d ' % y + ' '.join('q45 %d 90 0' % (a if i % 2 else -a) for i in range(32))


def caja(cx, base, w, h, f, cinta, marca=None, linea=None):
    """Una caja de papel: cuerpo, cinta al centro y, si se pide, su etiqueta."""
    x, y = cx - w / 2.0, base - h
    c = rect(x, y, w, h, f, 2) + rect(cx - w * .1, y, w * .2, h, cinta) + rect(x, y + h * .2, w, 2.5, linea or cinta)
    if marca:
        c += rect(x + 6, base - 20, 15, 11, marca) + rect(x + w - 22, base - 20, 3, 11, marca) + rect(x + w - 16, base - 20, 6, 11, marca) + rect(x + w - 8, base - 20, 2, 11, marca)
    return c


def rollo(cx, cy, r, f, f2):
    return '<circle cx="%d" cy="%d" r="%d" fill="%s"/><circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="3"/><circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (cx, cy, r, f, cx, cy, r * .62, f2, cx, cy, r * .3, f2)


def lejanos(seed, base, a0, a1):
    """Fila de anaqueles lejanos, de un solo papel (silueta)."""
    r = random.Random(seed); x = -820; d = ''
    while x < 1900:
        w = r.randint(230, 330); top = base - r.randint(a0, a1); n = r.randint(3, 4); paso = (base - top) / float(n)
        d += 'M%d %d h12 V%d h-12Z M%d %d h12 V%d h-12Z' % (x, top - 34, base, x + w - 12, top - 34, base)
        for k in range(n):
            y = top + paso * k
            d += 'M%d %d h%d v9 h%dZ' % (x - 6, y, w + 12, -(w + 12))
            xx = x + 18
            while xx < x + w - 60:
                bw = r.randint(28, 62); bh = r.randint(20, int(min(72, paso - 18)))
                if r.random() < .8: d += 'M%d %d h%d v%d h%dZ' % (xx, y - bh, bw, bh, -bw)
                xx += bw + r.randint(6, 20)
        x += w + r.randint(30, 80)
    return d


def bandera(id, px, texto, lado, ancho, papel=B0, letra='ban'):
    """Banderita de papel clavada en el canto: asta, alfiler y banderín (lado = 1 ondea a la derecha, −1 a la izquierda)."""
    y0, y1, ym = 790, 842, 816
    xa, xb = px + 2 * lado, px + (2 + ancho) * lado
    pend = '<path d="M%.1f %d L%.1f %d L%.1f %d L%.1f %d L%.1f %d Z" fill="%s"/>' % (xa, y0, xb, y0, xb - 16 * lado, ym, xb, y1, xa, y1, papel)
    tx = '<text x="%.1f" y="%d" class="%s" text-anchor="start">%s</text>' % (px + 16 * lado if lado > 0 else xb + 26, y1 - 15, letra, texto)
    cuerpo = capa(rect(px - 2.5, y0 - 6, 5, SY + 24 - y0 + 6, B0, 2), 2, 4, 3, .45)
    cuerpo += '<g id="p%s">%s%s</g>' % (id, capa(pend, 3, 5, 5, .45), tx)
    cuerpo += capa('<circle cx="%d" cy="%d" r="10" fill="url(#brillo)"/><circle cx="%d" cy="%d" r="3.2" fill="%s"/>' % (px, SY + 22, px - 3, SY + 19, B0), 2, 3, 3, .5)
    return oculto(id, cuerpo)


def mundo():
    o = []
    # ---------- crucetas del fondo del anaquel ----------
    o.append('<g opacity=".8" filter="url(#corte2)">' + ''.join('<path d="M%d %d L%d %d" stroke="#323232" stroke-width="9" fill="none"/>' % p for p in
             ((98, SY + CAN, 982, S2), (982, SY + CAN, 98, S2), (98, S2 + 30, 982, S3), (982, S2 + 30, 98, S3))) + '</g>')
    # ---------- mercancía de los entrepaños de abajo (grises y negros) ----------
    M2 = [(190, 124, 150, CA, CAc), (306, 86, 108, CB, CBc), (575, 130, 140, CA, CAc), (702, 96, 196, CB, CBc), (818, 104, 118, CC, CCc), (912, 62, 172, CA, CAc)]
    for cx, w, h, f, c in M2:
        o.append(capa(caja(cx, S2, w, h, f, c), 4, 6, 6, .45))
    o.append(capa(caja(306, S2 - 108, 70, 54, CC, CCc), 3, 5, 5, .45))
    o.append(capa(rollo(404, S2 - 38, 38, '#9A9A9A', CA) + rollo(482, S2 - 38, 38, '#8C8C8C', CA), 4, 6, 6, .45) + capa(rollo(443, S2 - 104, 38, '#9A9A9A', CA), 4, 6, 6, .45))
    M3 = [(176, 150, 108, CB, CBc), (322, 110, 152, CA, CAc), (444, 98, 96, CC, CCc), (566, 124, 132, CB, CBc), (682, 84, 160, CA, CAc), (926, 58, 124, CB, CBc)]
    for cx, w, h, f, c in M3:
        o.append(capa(caja(cx, S3, w, h, f, c), 4, 6, 6, .45))
    o.append(capa(caja(170, S3 - 108, 104, 48, CA, CAc), 3, 5, 5, .45))
    o.append(capa(rollo(778, S3 - 36, 36, '#9A9A9A', CA) + rollo(852, S3 - 36, 36, '#8C8C8C', CA), 4, 6, 6, .45))
    # ---------- postes y entrepaños de abajo ----------
    for x in (84, 968):
        hoyos = ''.join(rect(x + 10, y, 8, 16, '#2C2C2C', 2) for y in range(792, PISO - 30, 40))
        o.append(capa(rect(x, 760, 28, PISO - 754, '#747474', 2) + rect(x - 9, PISO - 10, 46, 16, '#747474', 2), 5, 8, 8, .5) + hoyos)
    for y in (S2, S3):
        o.append(capa(rect(70, y, 940, 30, '#8E8E8E', 2) + rect(70, y, 940, 6, '#A8A8A8', 2), 4, 8, 7, .5))
    # ---------- las diez cajas del principio ----------
    CJ = []
    for i in range(10):
        f = (B1, B0, '#ECEBE6')[i % 3]
        cuerpo = capa(caja(CX[i], SY, BW, BH, f, '#D2D1CB', N1), 3, 5, 4, .5)
        if i >= 7:
            o.append(oculto('b%d' % (i + 1), cuerpo)); an('b%d' % (i + 1), T['caen'][i - 7], 'cae', CX[i], SY, alto=120, giro=(-7, 6, -5)[i - 7], d=.3)
        else:
            o.append('<g id="b%d">%s</g>' % (i + 1, cuerpo))
        CJ.append(dict(id='b%d' % (i + 1), cx=CX[i], sale=SALEN.get(i + 1)))
    # ---------- el entrepaño protagonista ----------
    o.append(capa(rect(70, SY, 940, CAN, '#A2A2A2', 2) + rect(70, SY, 940, 7, '#CACACA', 2), 5, 9, 8, .55))
    # ---------- la papeleta (sale por la ranura, detrás del contador) ----------
    px0, px1, py0, py1 = DX0 + 8, DX1 - 8, DY1 - 8, DY1 + 226
    zig = lambda y, s: ' '.join('L%.1f %.1f' % (px1 - (px1 - px0) * (k + 1) / 12.0, y + (s if k % 2 == 0 else 0)) for k in range(12))
    rr = random.Random(21)
    rasgado = ' '.join('L%.1f %.1f' % (px0 + (px1 - px0) * k / 16.0, py0 + rr.uniform(0, 7)) for k in range(1, 16))
    hoja_p = '<path d="M%d %d %s L%d %d L%d %d %s L%d %d Z" fill="%s"/>' % (px0, py0 + 3, rasgado, px1, py0 + 2, px1, py1, zig(py1, 8), px0, py0 + 3, B0)
    hoja_p += rect(px0, DY1 + 100, px1 - px0, 52, ORO)                                                       # la franja de oro: el número que hay que ver
    pm = (px0 + px1) / 2.0
    tx = ('<text x="%.1f" y="%d" class="p1" text-anchor="middle">Solicitud de</text><text x="%.1f" y="%d" class="p1" text-anchor="middle">cotización</text>'
          '<path d="M%d %d H%d" stroke="%s" stroke-width="2" stroke-dasharray="7 6"/>'
          '<text x="%.1f" y="%d" class="p2" text-anchor="middle">7 piezas</text>') % (pm, DY1 + 40, pm, DY1 + 70, px0 + 14, DY1 + 90, px1 - 14, G2, pm, DY1 + 138)
    tx += rect(pm - 56, DY1 + 160, 112, 36, N0, 3) + '<text x="%.1f" y="%d" class="pe" text-anchor="middle">Ejemplo</text>' % (pm, DY1 + 186)
    o.append('<clipPath id="ranura"><rect id="ranura_r" x="-3000" y="%d" width="7000" height="4000"/></clipPath><g clip-path="url(#ranura)">%s</g>' % (DY1 - 6, oculto('pap', capa(hoja_p, 4, 7, 6, .5) + tx)))
    # ---------- el contador de papel, colgado del canto ----------
    dm = (DX0 + DX1) / 2.0
    d = capa(rect(DX0 + 22, SY - 10, 16, 44, B2, 2) + rect(DX1 - 38, SY - 10, 16, 44, B2, 2), 2, 3, 3, .45)
    d += capa(rect(DX0, DY0, DX1 - DX0, DY1 - DY0, 'url(#brillo)', 5) + rect(DX0 + 4, DY1 - 15, DX1 - DX0 - 8, 7, '#000', 3), 5, 9, 8, .55)
    d += capa(rect(dm - 60, DY0 + 14, 120, 80, B2, 3), 2, 3, 3, .5)                                          # el bloc, debajo de las hojas
    CT = [(T['disp'] + .33, 10)] + [(SALEN[k] + .5, k - 1) for k in (10, 9, 8, 7, 6, 5)] + [(T['toca'], 3)]
    CT += [(T['brinca'] + .25 * k + .42, 4 + k) for k in range(7)] + [(NSALEN[10] + .5, 9), (NSALEN[9] + .5, 8)]
    for i, (tt, n) in enumerate(CT):
        papel, letra = (ORO, 'num') if n == 3 else ((JB, 'numm') if (n == 10 and i) else (B0, 'num'))               # el primer 10 (portada) sigue en blanco
        d += oculto('k%d' % i, capa(rect(dm - 60, DY0 + 14, 120, 80, papel, 3), 1, 2, 2, .45) + '<text x="%.1f" y="%d" class="%s" text-anchor="middle">%d</text>' % (dm, DY0 + 77, letra, n))
    d += capa(rect(dm - 36, DY0 + 6, 9, 20, G2, 3) + rect(dm + 27, DY0 + 6, 9, 20, G2, 3), 1, 2, 2, .5)       # las argollas
    o.append(oculto('disp', d)); an('disp', T['disp'], 'cae', dm, SY + 10, alto=90, giro=-5, d=.34)
    # ---------- etiqueta «Ejemplo», pegada en el canto ----------
    ex, ey = XMIN + 104, SY + 23
    o.append(oculto('ej', '<g transform="rotate(-3 %d %d)">%s<text x="%d" y="%d" class="ej" text-anchor="middle">Ejemplo</text></g>' % (
        ex, ey, capa(rect(ex - 74, ey - 26, 148, 52, B0, 3), 3, 5, 4, .5), ex, ey + 11)))
    an('ej', T['ej'], 'sello', ex, ey)
    # ---------- el carrito con las siete cajas que faltan ----------
    BED = 1492
    c = capa('<path d="M166 %d L150 1334 L162 1332 L180 %d Z" fill="%s"/>' % (BED + 4, BED + 4, G1) + rect(118, 1322, 62, 15, N1, 7), 4, 6, 6, .5)
    c += capa(rect(160, BED, 330, 14, G1, 3) + rect(186, BED + 14, 280, 10, G2, 2), 4, 6, 6, .5)
    for i, wx in enumerate((222, 432)):
        c += '<g id="rueda%d">%s</g>' % (i, capa('<circle cx="%d" cy="1544" r="26" fill="%s"/><circle cx="%d" cy="1544" r="9" fill="%s"/>' % (wx, N0, wx, B1)
                                                  + rect(wx - 22, 1542, 44, 4, G3) + rect(wx - 2, 1522, 4, 44, G3) + '<circle cx="%d" cy="1544" r="5" fill="%s"/>' % (wx, B0), 3, 5, 5, .5))
    o.append(oculto('carro', c))
    sitios = [(412, BED - BH), (338, BED - BH), (264, BED - BH), (449, BED), (375, BED), (301, BED), (227, BED)]   # de dónde sale cada caja nueva (lugares 4 a 10)
    NV, n = [], ''
    for k in (6, 5, 4, 3, 2, 1, 0):                                                                                # las de arriba se pintan encima
        i = 3 + k; id = 'n%d' % (i + 1)
        n += '<g id="%s">%s</g>' % (id, capa(caja(CX[i], SY, BW, BH, (JB, JA)[k % 2], (JA, JB)[k % 2], MAR, JC), 3, 5, 4, .5))
        NV.append(dict(id=id, cx=CX[i], dx=sitios[k][0] - CX[i], dy=sitios[k][1] - SY, t=T['brinca'] + .25 * k, sale=NSALEN.get(i + 1)))
    o.append(oculto('carga', n))
    # ---------- las banderitas ----------
    o.append(bandera('fmin', XMIN, 'MÍNIMO 3', 1, 202, ORO, 'ban') + bandera('fmax', XMAX, 'MÁXIMO 10', -1, 226, JB, 'banm'))
    # ---------- chispas de papel (cuando se toca el mínimo y cuando se llena) ----------
    CH = []
    for e, (cx, cy, tt) in enumerate(((XMIN, SY - 40, T['toca']), (XMAX, SY - 40, T['lleno']))):
        for j, ang in enumerate((-158, -118, -84, -47, -12, 24, 198)):
            a = math.radians(ang); r = (96, 70, 112, 82, 104, 74, 88)[j]; x, y = cx + 12 * math.cos(a), cy + 12 * math.sin(a)
            pieza = ('<path d="M%.0f %.0f l16 -7 l-5 17 Z" fill="%s"/>' % (x, y, ORO), rect(x - 6, y - 6, 12, 12, ORO, 1), rect(x - 9, y - 3, 18, 6, ORO, 1))[j % 3]
            o.append(oculto('ch%d_%d' % (e, j), capa(pieza, 1, 2, 2, .4)))
            CH.append(dict(id='ch%d_%d' % (e, j), t=tt, dx=r * math.cos(a), dy=r * math.sin(a), r=(-1) ** j * 120, ox=cx, oy=cy))
    # ---------- el piso ----------
    o.append(capa('<path d="%s L2100 2800 L-800 2800 Z" fill="%s"/>' % (ondas(PISO, 3), '#323232'), 0, -6, 9, .5, 'corte'))
    o.append('<g filter="url(#corte2)">' + ''.join(rect(x, PISO + 84, 96, 15, '#606060', 2) for x in range(-760, 1900, 168)) + '</g>')
    for yy, a, f in ((PISO + 170, 5, '#282828'), (PISO + 330, 7, '#1D1D1D')):
        o.append(capa('<path d="%s L2100 2800 L-800 2800 Z" fill="%s"/>' % (ondas(yy, a), f), 0, -7, 10, .5, 'corte'))
    # ---------- tarjeta final ----------
    cx, cy, cw, ch = 496, 1088, 480, 300
    cuerpo = capa(rect(cx, cy, cw, ch, 'url(#brillo2)', 4) + rect(cx, cy, cw, 11, ORO, 2), 6, 10, 10, .55)
    cuerpo += '<image href="file://%spdl_linea_claro.svg" x="%d" y="%d" width="420" height="78.3" style="filter:brightness(0) invert(1)"/>' % (ASS, cx + 24, cy + 40)
    cuerpo += '<text x="%d" y="%d" class="cv">Tip Odoo</text>' % (cx + 34, cy + 180)
    cuerpo += '<path d="M%d %d H%d" stroke="%s" stroke-width="1.5" opacity=".5"/><text x="%d" y="%d" class="cu">www.stones.mx/blog</text>' % (cx + 34, cy + 212, cx + cw - 34, B1, cx + 34, cy + 262)
    o.append(oculto('cartela', cuerpo)); an('cartela', T['cartela'], 'cae', cx + 30, cy + 20, alto=70, giro=-4, d=.42)
    return ''.join(o), CJ, NV, CT, CH


def pagina():
    svg, CJ, NV, CT, CH = mundo()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#1C1C1C}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif}
svg{position:absolute;left:0;top:0}
svg text{font-family:Poppins;font-weight:500}
.ban{font-size:31px;letter-spacing:.04em;fill:#0B0B0B}.banm{font-size:31px;letter-spacing:.04em;fill:#F4F1E8}
.ej{font-size:31px;letter-spacing:.01em;fill:#0B0B0B}
.num{font-size:64px;letter-spacing:-.02em;fill:#0B0B0B}.numm{font-size:64px;letter-spacing:-.02em;fill:#F4F1E8}
.p1{font-size:24px;fill:#0B0B0B}.p2{font-size:38px;letter-spacing:-.01em;fill:#0B0B0B}.pe{font-size:22px;letter-spacing:.04em;fill:#FFFFFF}
.cv{font-size:42px;letter-spacing:.02em;fill:#FFFFFF}.cu{font-size:33px;letter-spacing:.02em;fill:#FFFFFF;font-weight:400}
.tit{position:absolute;left:100px;font-weight:500;font-size:86px;line-height:1.13;letter-spacing:-.03em;color:#F4F3EF;filter:drop-shadow(4px 7px 5px rgba(0,0,0,.55))}
.tit.b{font-size:78px;line-height:1.14}.tit.c{font-size:68px;line-height:1.17}
.tit .w{display:inline-block;visibility:hidden;white-space:pre}
.tit .chip{display:inline-block;background:linear-gradient(135deg,#F2DC92 0%,#D5B84F 30%,#B08C2E 52%,#E8CF78 74%,#C9A53F 100%);color:#0B0B0B;padding:0 .13em;margin:0 -.02em;border-radius:5px;line-height:1.08;transform:rotate(-1.5deg)}
.tit .chip.jade{background:linear-gradient(135deg,#12805E 0%,#0E6A4E 100%);color:#F4F1E8}
'''
    defs = ('<linearGradient id="oro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F2DC92"/><stop offset=".28" stop-color="#D5B84F"/><stop offset=".5" stop-color="#B08C2E"/><stop offset=".72" stop-color="#E8CF78"/><stop offset="1" stop-color="#A9872C"/></linearGradient>'
            '<linearGradient id="brillo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3A3A3A"/><stop offset=".3" stop-color="#101010"/><stop offset=".5" stop-color="#050505"/><stop offset=".72" stop-color="#2A2A2A"/><stop offset="1" stop-color="#080808"/></linearGradient>'
            '<linearGradient id="brillo2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2C2C2C"/><stop offset=".4" stop-color="#121212"/><stop offset=".7" stop-color="#1E1E1E"/><stop offset="1" stop-color="#0B0B0B"/></linearGradient>'
            '<radialGradient id="fondo" cx=".45" cy=".4" r=".85"><stop offset="0" stop-color="#606060"/><stop offset=".55" stop-color="#444444"/><stop offset="1" stop-color="#222222"/></radialGradient>'
            '<filter id="corte" x="-6%" y="-6%" width="112%" height="112%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="8"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>'
            '<filter id="corte2" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="4.5"/></filter>'
            '<filter id="fibra" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9 .35" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .32 -.06"/></filter>'
            '<filter id="mota" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .2 -.05"/></filter>')
    # lámparas de almacén (papel blanco puro), anaqueles lejanos y cercanos
    lamp = ''
    for i, (x, y) in enumerate(((150, 236), (560, 196), (960, 250))):
        lamp += '<g id="lamp%d">%s%s</g>' % (i, '<path d="M%d %d L%d %d L%d %d L%d %d Z" fill="#FFFFFF" opacity=".05"/>' % (x - 46, y, x + 46, y, x + 420, y + 1900, x - 420, y + 1900),
                                             capa(rect(x - 2, -1200, 4, y + 1200 - 54, G3) + '<path d="M%d %d l24 -56 h52 l24 56 Z" fill="%s"/><path d="M%d %d a17 13 0 0 0 34 0Z" fill="%s"/>' % (x - 50, y, B1, x - 17, y, B0), 4, 7, 8, .4))
    lejos = capa('<path d="%s" fill="%s"/>' % (lejanos(4, 1420, 640, 800), '#565656'), 4, 7, 9, .38, 'corte')
    cerca = capa('<path d="%s" fill="%s"/>' % (lejanos(11, 1500, 520, 640), '#4A4A4A'), 5, 9, 10, .45, 'corte')

    def tit(id, cls, top, lineas):
        h = []
        for ln in lineas:
            ps = []
            for p in ln.split(' '):
                if p[0] in '*+':                                 # * ficha de oro con letra negra · + ficha jade con letra marfil
                    q = p[1:]; cola = ''
                    while q and q[-1] in '.,:;?!': cola = q[-1] + cola; q = q[:-1]
                    ps.append('<span class="w"><span class="chip%s">%s</span>%s</span>' % (' jade' if p[0] == '+' else '', q, cola))
                else:
                    ps.append('<span class="w">%s</span>' % p)
            h.append(' '.join(ps))
        return '<div class="tit %s" id="%s" style="top:%dpx">%s</div>' % (cls, id, top, '<br>'.join(h))
    titulos = (tit('t1', '', 326, ['¿Quién avisa', 'cuando se acaba?'])
               + tit('t2', '', 326, ['Se vende.', 'Nadie cuenta.'])
               + tit('t3', 'c', 326, ['Regla de', 'reabastecimiento:', 'un *mínimo y un +máximo', 'por producto.'])
               + tit('t4', 'b', 326, ['Al tocar el *mínimo,', 'Odoo prepara', 'la compra.'])
               + tit('t5', 'b', 326, ['Justo lo que falta', 'para el +máximo.'])
               + tit('t6', '', 326, ['Que avise *Odoo,', 'no el cliente.']))
    js = '''
const CK=%(ck)s, CAM={x:CK[0][1],y:CK[0][2],s:CK[0][3]}, OBJ={sh:0};
const A=%(anim)s, T=%(t)s, CJ=%(cj)s, NV=%(nv)s, CT=%(ct)s, CH=%(ch)s, DUR=%(dur).3f;
const capas=[...document.querySelectorAll('.capa')];
function aplica(){
  capas.forEach(c=>{ const dx=parseFloat(c.dataset.dx), dy=parseFloat(c.dataset.dy), ds=parseFloat(c.dataset.ds);
    const cx=540+(CAM.x-540)*dx, cy=960+(CAM.y+OBJ.sh-960)*dy, s=1+(CAM.s-1)*ds;
    c.setAttribute('transform','translate('+(540-cx*s)+' '+(960-cy*s)+') scale('+s+')'); });
}
const tl=gsap.timeline({paused:true}), tc=gsap.timeline({paused:true});
const el=id=>document.getElementById(id);
A.forEach(a=>{ const e=el(a.id), o=a.ox+' '+a.oy;
  tl.set(e,{visibility:'visible'},a.t);
  if(a.tipo=='cae')   tl.fromTo(e,{y:-(a.alto||46),rotation:(a.giro||-6),svgOrigin:o},{y:0,rotation:0,duration:a.d||.34,ease:'back.out(2.2)',immediateRender:false},a.t);
  if(a.tipo=='lado')  tl.fromTo(e,{x:a.dx},{x:0,duration:a.d||.34,ease:'power3.out',immediateRender:false},a.t);
  if(a.tipo=='sello') tl.fromTo(e,{scale:1.5,rotation:7,svgOrigin:o},{scale:1,rotation:0,duration:.17,ease:'power2.out',immediateRender:false},a.t);
  if(a.fuera!=null){ tl.to(e,{y:70,rotation:9,svgOrigin:o,duration:.17,ease:'power2.in'},a.fuera); tl.set(e,{visibility:'hidden'},a.fuera+.17); }
});
// títulos: las palabras se colocan una por una
const pon=(id,t,cada)=>{ [...document.querySelectorAll('#'+id+' .w')].forEach((w,i)=>{ const tt=t+i*(cada||.085);
  tl.set(w,{visibility:'visible'},tt); tl.fromTo(w,{y:-18,rotation:-4},{y:0,rotation:0,duration:.25,ease:'back.out(2.6)',immediateRender:false},tt); }); };
const quita=(id,t)=>{ const w=document.querySelectorAll('#'+id+' .w'); tl.to(w,{y:26,rotation:3,duration:.16,ease:'power2.in',stagger:.015},t-.18); tl.set(w,{visibility:'hidden'},t+.08); };
pon('t1',T.t1); quita('t1',T.t1x);
pon('t2',T.t2); quita('t2',T.t2x);
pon('t3',T.t3,.07); quita('t3',T.t3x);
pon('t4',T.t4); quita('t4',T.t4x);
pon('t5',T.t5); quita('t5',T.t5x);
pon('t6',T.t6);
const golpe=(t,a)=>{ tl.to(OBJ,{sh:-a,duration:.08,ease:'none'},t); tl.to(OBJ,{sh:0,duration:.25,ease:'power3.out'},t+.08); };
golpe(T.caen[0]+.25,3); golpe(T.caen[1]+.25,3); golpe(T.caen[2]+.25,4);
// una caja se va: titubea, se levanta y sale de cuadro
const sale=(id,t,cx)=>{ const e=el(id), o=cx+' %(sy)d';
  tl.to(e,{rotation:-4,svgOrigin:o,duration:.083,ease:'none'},t-.17);
  tl.to(e,{rotation:3,svgOrigin:o,duration:.083,ease:'none'},t-.083);
  tl.to(e,{y:-40,rotation:-6,svgOrigin:o,duration:.17,ease:'power2.out'},t);
  tl.to(e,{x:%(fuera)d-cx,y:-34,rotation:12,svgOrigin:o,duration:.42,ease:'power2.in'},t+.17);
  tl.set(e,{visibility:'hidden'},t+.6); };
CJ.forEach(c=>{ if(c.sale!=null) sale(c.id,c.sale,c.cx); });
// el contador de papel: cada número es una hoja que se voltea
CT.forEach((c,i)=>{ const e=el('k'+i); tl.set(e,{visibility:'visible'},c[0]);
  tl.fromTo(e,{scaleY:.06,svgOrigin:'%(dm).1f %(ky)d'},{scaleY:1,duration:.17,ease:'back.out(2.4)',immediateRender:false},c[0]);
  if(i) tl.set(el('k'+(i-1)),{visibility:'hidden'},c[0]+.17); });
// las banderitas se clavan en el canto y se quedan ondeando
const clava=(id,t,px,lado,dx)=>{ const e=el(id), o=px+' %(pin)d', p=el('p'+id), op=px+' 816';
  tl.set(e,{visibility:'visible'},t);
  tl.fromTo(e,{x:dx,y:-28,rotation:11,svgOrigin:o},{x:0,y:-28,rotation:-4,duration:.42,ease:'power2.out',immediateRender:false},t);
  tl.to(e,{y:0,rotation:0,svgOrigin:o,duration:.083,ease:'power2.in'},t+.42);
  [-7,5,-3,1.5,0].forEach((r,i)=>tl.to(e,{rotation:r*lado,svgOrigin:o,duration:.083,ease:'sine.inOut'},t+.5+.083*i));
  golpe(t+.5,7);
  tl.to(p,{skewY:2.4*lado,svgOrigin:op,duration:.25,ease:'sine.inOut'},t+1.0);
  tl.fromTo(p,{skewY:2.4*lado},{skewY:-2.4*lado,svgOrigin:op,duration:.5,ease:'sine.inOut',yoyo:true,repeat:Math.ceil((DUR-t)/.5),immediateRender:false},t+1.25); };
const vibra=(id,t,px,lado)=>{ const e=el(id), o=px+' %(pin)d'; [-10,8,-6,4,-2,0].forEach((r,i)=>tl.to(e,{rotation:r*lado,svgOrigin:o,duration:.083,ease:'sine.inOut'},t+.083*i)); };
clava('fmin',T.fmin,%(xmin)d,1,560); clava('fmax',T.fmax,%(xmax)d,-1,480);
// al tocar el mínimo: chispas, la banderita vibra, el contador se sacude y sale la papeleta
CH.forEach(c=>{ const e=el(c.id), o=c.ox+' '+c.oy; tl.set(e,{visibility:'visible'},c.t);
  tl.fromTo(e,{x:0,y:0,rotation:0,scale:.6,svgOrigin:o},{x:c.dx,y:c.dy,rotation:c.r,scale:1.5,duration:.33,ease:'power2.out',immediateRender:false},c.t); tl.set(e,{visibility:'hidden'},c.t+.42); });
vibra('fmin',T.toca,%(xmin)d,1); golpe(T.toca,6);
[-3,2.5,-1.5,0].forEach((r,i)=>tl.to('#disp',{rotation:r,svgOrigin:'%(dm).1f %(sy)d',duration:.083,ease:'sine.inOut'},T.toca+.17+.083*i));
tl.set('#pap',{visibility:'visible'},T.pap); gsap.set('#pap',{y:-240});
[-192,-144,-96,-48,0].forEach((y,i)=>tl.to('#pap',{y:y,duration:.1,ease:'power1.out'},T.pap+.17*i));
[2.2,-1.8,1.4,-1.1,.9,-.7,.5,-.3,0].forEach((r,i)=>tl.to('#pap',{rotation:r,svgOrigin:'%(dm).1f %(py)d',duration:.21,ease:'sine.inOut'},T.pap+.8+.21*i));
// la papeleta se desprende y sale hacia el proveedor
tl.to('#pap',{y:18,duration:.083,ease:'power2.out'},T.rasga-.083); tl.set('#ranura_r',{attr:{y:-3000,height:9000}},T.rasga);
tl.to('#pap',{x:-900,y:240,rotation:-32,svgOrigin:'%(dm).1f %(py)d',duration:.5,ease:'power2.in'},T.rasga); tl.set('#pap',{visibility:'hidden'},T.rasga+.55);
// el carrito llega con las siete cajas que faltan; brincan a su lugar una por una
tl.set(['#carro','#carga'],{visibility:'visible'},T.carro-.02);
tl.fromTo(['#carro','#carga'],{x:-760},{x:0,duration:.75,ease:'back.out(1.1)',immediateRender:false},T.carro);
[222,432].forEach((wx,i)=>{ const r=el('rueda'+i), o=wx+' 1544';
  tl.fromTo(r,{rotation:-1675,svgOrigin:o},{rotation:0,duration:.75,ease:'back.out(1.1)',immediateRender:false},T.carro);
  tl.to(r,{rotation:-1830,svgOrigin:o,duration:.62,ease:'power2.in'},T.carro_sale); });
NV.forEach(n=>{ const e=el(n.id), o=n.cx+' %(sy)d';
  gsap.set(e,{x:n.dx,y:n.dy,svgOrigin:o});
  tl.to(e,{rotation:-6,svgOrigin:o,duration:.083,ease:'none'},n.t-.083);
  tl.to(e,{x:0,rotation:0,svgOrigin:o,duration:.42,ease:'power1.inOut'},n.t);
  tl.to(e,{y:-36,duration:.30,ease:'power2.out'},n.t);
  tl.to(e,{y:0,duration:.12,ease:'power2.in'},n.t+.30);
  tl.to(e,{scaleY:.84,scaleX:1.07,svgOrigin:o,duration:.06,ease:'none'},n.t+.42); golpe(n.t+.42,2);
  tl.to(e,{scaleY:1,scaleX:1,svgOrigin:o,duration:.17,ease:'back.out(3)'},n.t+.48);
  if(n.sale!=null) sale(n.id,n.sale,n.cx); });
vibra('fmax',T.lleno,%(xmax)d,-1); golpe(T.lleno,5);
tl.to('#carro',{x:-820,duration:.62,ease:'power2.in'},T.carro_sale); tl.set('#carro',{visibility:'hidden'},T.carro_sale+.66);
// las lámparas se mecen
[0,1,2].forEach(i=>{ const L=el('lamp'+i), x=[150,560,960][i];
  tl.fromTo(L,{rotation:[-.7,.6,-.5][i],svgOrigin:x+' -1200'},{rotation:[.7,-.6,.5][i],duration:1.25+.2*i,ease:'sine.inOut',yoyo:true,repeat:24},0); });
tl.set({}, {}, DUR);
// cámara multiplano (continua)
CK.forEach((k,i)=>{ if(i) tc.to(CAM,{x:k[1],y:k[2],s:k[3],duration:k[0]-CK[i-1][0],ease:k[4]},CK[i-1][0]); });
tc.set({}, {}, DUR);
window.setT = t => { const q=Math.floor(t*12+1e-4)/12; tl.time(Math.max(0,q),false); tc.time(Math.max(0,t),false); aplica();
  return q.toFixed(4)+'|'+CAM.x.toFixed(2)+'|'+CAM.y.toFixed(2)+'|'+CAM.s.toFixed(4); };
window.setT(0);
''' % dict(anim=json.dumps(ANIM), t=json.dumps(T), cj=json.dumps(CJ), nv=json.dumps(NV), ct=json.dumps(CT), ch=json.dumps(CH), ck=json.dumps(CAMK), dur=DUR,
           sy=SY, fuera=FUERA, dm=(DX0 + DX1) / 2.0, ky=DY0 + 14, pin=SY + 22, xmin=XMIN, xmax=XMAX, py=DY1 - 8, pc=DY1 + 110)
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + defs + '</defs><rect width="1080" height="1920" fill="url(#fondo)"/>'
         '<g class="capa" data-dx=".5" data-dy=".86" data-ds=".55">' + lejos + '</g>'
         '<g class="capa" data-dx=".3" data-dy=".25" data-ds=".25">' + lamp + '</g>'
         '<g class="capa" data-dx=".75" data-dy=".93" data-ds=".78">' + cerca + '</g>'
         '<g class="capa" data-dx="1" data-dy="1" data-ds="1">' + svg + '</g></svg>'
         + titulos +
         '<svg width="1080" height="1920" style="pointer-events:none"><defs>' + defs + '</defs><rect width="1080" height="1920" filter="url(#fibra)" style="mix-blend-mode:multiply"/>'
         '<rect width="1080" height="1920" filter="url(#mota)" style="mix-blend-mode:soft-light"/></svg>'
         '<script>' + open(GSAP).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'papel.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


def filma(html, salida=None, cuadros=None, carpeta=None):
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=1.6)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.goto('file://' + html); pg.wait_for_timeout(700); pg.evaluate('document.fonts.ready')
        pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')
        memo = {'k': None, 'im': None, 'n': 0}

        def cuadro(n):
            k = pg.evaluate('setT(%f)' % (n / FPS))
            if k != memo['k']:                                   # cámara quieta y misma pose: el cuadro es el mismo (se reutiliza)
                memo['im'] = cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg', quality=94), np.uint8), cv2.IMREAD_COLOR); memo['k'] = k; memo['n'] += 1
            return ac.grano(memo['im'], n)
        if cuadros and carpeta is None:                          # cuadros sin comprimir (para la portada)
            ims = [cuadro(int(round(t * FPS))).copy() for t in sorted(cuadros)]; b.close(); return ims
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
        print('filmado rc=%d en %.0f s · %d cuadros distintos' % (rc, time.time() - t0, memo['n']), flush=True)


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6))))
    elif sys.argv[1] == 'portada':
        t = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
        im = filma(html, cuadros=[t])[0]
        croma = int(np.abs(im[:, :, 0].astype(int) - im[:, :, 2].astype(int)).max())
        im = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)      # la portada va en gris puro
        cv2.imwrite(os.path.join(AQUI, 'portada 9x16.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
        cv2.imwrite(os.path.join(AQUI, 'portada 4x5.jpg'), im[285:1635], [cv2.IMWRITE_JPEG_QUALITY, 95])
        print('portada en %.2f s · diferencia máxima entre canales antes de pasarla a gris: %d de 255' % (t, croma))
    else:
        final = os.path.join(AQUI, 'PUNTA DE LANZA - Reglas de reabastecimiento - reel 9x16.mp4')
        filma(html, final)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, 'PUNTA DE LANZA - Reglas de reabastecimiento - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vf', 'crop=1080:1350:0:285', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final, flush=True)
