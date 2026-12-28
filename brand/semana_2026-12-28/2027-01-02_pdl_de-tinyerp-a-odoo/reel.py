"""«De TinyERP a Odoo» · reel en PAPEL RECORTADO (PUNTA DE LANZA · Dato curioso · sábado 2 de enero de 2027)
26.6 s · 1080×1920 · 30 fps · mudo · rejilla a 80 BPM (pulso 0.75 s).

Una marquesina de cine hecha de papel. Cada cambio de nombre es alguien cambiando las letras: caen unas y se colocan otras, una por una.
Los objetos se animan «a doses» (12 poses por segundo); la cámara es multiplano: luna, ciudad lejana, ciudad cercana, fachada y farol.

GUION
  0.00–3.00   LETRAS DE CERCA. La marquesina dice O-d-o-o.  «Odoo no siempre / se llamó Odoo.»  Entra la pértiga (la vara con la que se
              cambian las letras), tantea la primera y bota las cuatro, una por una.
  3.00–7.50   «2005 · TinyERP»  «Nació pequeño, / y así se llamaba.»  La pértiga sube T-i-n-y-E-R-P una por una (quedan chuecas y se
              acomodan); la cámara viaja de izquierda a derecha y se abre a la marquesina completa. Una letra se ladea y la enderezan.
  7.50–12.00  «2008 · OpenERP»  «“Tiny” no ayudaba / a venderle / a los grandes.»  Detalle: T-i-n-y tiemblan, la pértiga las bota
              y sube O-p-e-n. La cámara vuelve a la marquesina completa: OpenERP.
  12.00–18.00 «2014 · Odoo»  «Ya no era solo / un ERP: sitio web, / tienda en línea, / punto de venta.»  La pértiga barre las siete
              letras de un pase; caen y rebotan en la banqueta (la cámara se abre a la fachada); se colocan O-d-o-o; suben las cortinas,
              se abre la puerta y se cuelgan tres letreritos: Sitio web · Tienda en línea · Punto de venta.
  18.00–22.50 De vuelta a las letras.  «¿Y qué significa / Odoo?»  La pértiga las voltea una por una: el dorso está en blanco.
              «Oficialmente, nada.»  Las regresa.
  22.50–26.60 FACHADA ABIERTA.  «El nombre siguió / al producto.»  Fuente: blog y foro de ayuda de Odoo.
              Tarjeta de papel: PUNTA DE LANZA · Dato curioso · www.stones.mx/blog  (los focos parpadean juntos)
COLOR (actualización del 28 dic): la portada (0–1 s) es blanco y negro puro; el color entra con la historia.
  2005 TinyERP: todo gris, focos apagados.  2008 OpenERP: los focos se encienden en oro, uno tras otro.
  2014 Odoo: etiqueta de año en oro, fichas de papel jade con letra marfil, vitrinas iluminadas en dorado suave (y su luz en la banqueta),
  letreritos con pestaña jade.  Tiempo 5: el dorso de las fichas es hoja de oro; «nada.» en ficha dorada.  Remate: «producto.» en ficha jade;
  tarjeta con filete dorado.  Luna, estrellas y letras caídas se quedan en blanco, negro y gris.
Sonido: ninguno (la música la elige Raúl).

  python3 reel.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel.py mide                             cajas de los textos fijos (para revisar zona segura)
  python3 reel.py portada                          portada 9x16 y 4x5 en blanco y negro (cuadro del segundo 0.9)
  python3 reel.py film                             video 9:16 y 4:5
"""
import os, sys, math, json, random, re, subprocess, time
import numpy as np, cv2
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS
from PIL import ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 26.6
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
# papeles: blancos, grises y negros; el color (oro y jade) entra con la historia, una etapa a la vez
W0, W1, W2, G1, G2, G3, K1, K0 = '#FFFFFF', '#F3F3F3', '#E3E3E3', '#BDBDBD', '#8A8A8A', '#4A4A4A', '#1C1C1C', '#0B0B0B'
MURO, BAJO = '#626262', '#3D3D3D'                    # la fachada, dos pasos más clara: que haya aire
JADE, JADE2, MARFIL = '#0E6A4E', '#12805E', '#F4F1E8'   # acentos de la marca: jade = lo que ya está en orden; el oro (degradado «oro») = lo más importante
# la fachada
BX0, BX1, PAR, TOP, FAJA, GND = 150, 930, 775, 812, 1150, 1540
MX, MY, MW, MH = 196, 902, 688, 236                 # caja negra de la marquesina
TX, TY, TWD, THT = 228, 932, 624, 176               # tablero blanco
LW, LH, LY = 74, 104, 1020                           # cada letra: una ficha de papel negro
P7 = [294 + 82 * i for i in range(7)]
P4 = [405 + 90 * i for i in range(4)]
TIP = LY + LH / 2 - 8                                # altura de la punta de la pértiga cuando sostiene una ficha en su lugar
VY, VH = 1172, 150                                   # vitrinas, justo abajo de la marquesina
T = dict(apaga=2.75, prende=10.9167, cae0=2.0, tg1=3.2, t2=3.35, pon1=3.5, flojo=6.75, tg2=7.5, t3=7.7, tiembla=7.9, cae1=8.4, pon2=9.5,
         tg3=12.0, t4=12.1, cae2=12.4, pon3=13.75, per0=15.25, s0=15.45, puerta=15.9, s1=16.1, per2=16.55, s2=16.75,
         fin4=18.0, t5=18.3, v1=19.3, t5b=20.5, v2=21.4, fin5=22.5, t6=22.75, fuente=23.35, cartela=23.9)
PASO = 5 / 12.0                                      # una letra cada cinco poses
ANIM = []
ancho = lambda s, n, peso='Medium': ImageFont.truetype(ASS + 'Poppins-%s.ttf' % peso, n).getlength(s)


def an(id, t, tipo='cae', ox=0.0, oy=0.0, **k):
    ANIM.append(dict(id=id, t=t, tipo=tipo, ox=ox, oy=oy, **k))


capa = lambda cuerpo, dx=5, dy=9, bl=8, op=.45, corte='corte2': '<g style="filter:drop-shadow(%dpx %dpx %dpx rgba(0,0,0,%.2f))"><g filter="url(#%s)">%s</g></g>' % (dx, dy, bl, op, corte, cuerpo)
rect = lambda x, y, w, h, f, rx=0, ex='': '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" %s/>' % (x, y, w, h, rx, f, ex)
circ = lambda x, y, r, f, ex='': '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" %s/>' % (x, y, r, f, ex)
oculto = lambda id, cuerpo: '<g id="%s" style="visibility:hidden">%s</g>' % (id, cuerpo)
ondas = lambda y, a: 'M-700 %d ' % y + ' '.join('q40 %d 80 0' % (a if i % 2 else -a) for i in range(32))


def perfil(y0, alto, paso, seed, luz, base=GND + 320):
    """Silueta de ciudad recortada y sus ventanitas encendidas."""
    r = random.Random(seed); x = -700; d = 'M-700 %d' % base; v = []
    while x < 1800:
        a = y0 - r.randint(0, alto); w = r.randint(paso, paso * 2)
        d += ' L%d %d L%d %d' % (x, a, x + w, a)
        for _ in range(r.randint(0, 3)):
            v.append(rect(x + r.randint(8, max(9, w - 16)), a + r.randint(16, 150), 7, 9, luz, 0, 'opacity="%.2f"' % r.uniform(.35, .8)))
        x += w
    return '<path d="%s L1800 %d Z" fill="%%s"/>' % (d, base), ''.join(v)


# ---------- las letras ----------
LETRAS = []


def piso(x, ang, sube=0):
    """Dónde descansa en la banqueta una ficha caída con ese giro (su esquina más baja toca el suelo)."""
    a = math.radians(ang)
    return x, GND + 14 - (LW / 2 * abs(math.sin(a)) + LH / 2 * abs(math.cos(a))) - sube, ang


def letras():
    # A · «Odoo» del principio: la pértiga las bota y se pierden abajo del cuadro
    for i, ch in enumerate('Odoo'):
        LETRAS.append(dict(id='a%d' % i, ch=ch, hx=P4[i], t_in=None, t_out=T['cae0'] + .2 * i, lx=(-46, 30, -24, 52)[i], ly=760, lr=(-150, 120, 200, -170)[i], s=(1, -1, 1, -1)[i], fuera=1))
    # B · «TinyERP»
    suelo = [piso(214, -78), piso(292, 108), piso(356, -66), piso(417, 10), piso(728, 70), piso(800, -102), piso(868, 84)]
    for i, ch in enumerate('TinyERP'):
        x, y, r = suelo[i]
        LETRAS.append(dict(id='b%d' % i, ch=ch, hx=P7[i], t_in=T['pon1'] + i * PASO, t_out=(T['cae1'] + .2 * i) if i < 4 else (T['cae2'] + .1 * i), desde=340,
                           lx=x - P7[i], ly=y - LY, lr=r + (360 if r < 0 else -360) * (1 if i % 2 else 0), s=1 if i % 2 else -1))
    # C · «Open»
    suelo = [piso(486, 74), piso(560, -112), piso(612, 96), piso(662, -8)]
    for i, ch in enumerate('Open'):
        x, y, r = suelo[i]
        LETRAS.append(dict(id='c%d' % i, ch=ch, hx=P7[i], t_in=T['pon2'] + i * PASO, t_out=T['cae2'] + .1 * i, desde=300, lx=x - P7[i], ly=y - LY, lr=r + (-360 if i % 2 else 0), s=-1 if i % 2 else 1))
    # D · «Odoo» definitivo: se queda, y la pértiga lo voltea en el tiempo 5
    for i, ch in enumerate('Odoo'):
        LETRAS.append(dict(id='d%d' % i, ch=ch, hx=P4[i], t_in=T['pon3'] + i / 3.0, t_out=None, desde=940, s=(1, -1, -1, 1)[i], v1=T['v1'] + .25 * i, v2=T['v2'] + .2 * i))
    o = []
    for k, L in enumerate(LETRAS):
        u = 190 * (k + 1)
        jade = 'v1' in L
        cara = ('<g class="cara"><g transform="translate(%d 0)"><g filter="url(#corte2)">%s</g></g><text x="0" y="23" class="%s" text-anchor="middle">%s</text></g>'
                % (-u, rect(u - LW / 2, -LH / 2, LW, LH, 'url(#jade)' if jade else 'url(#neg)', 3), 'lt ltj' if jade else 'lt', L['ch']))
        dorso = ('<g class="dorso" style="visibility:hidden"><g transform="translate(%d 0)"><g filter="url(#corte2)">%s%s%s</g></g></g>'
                 % (-u, rect(u - LW / 2, -LH / 2, LW, LH, 'url(#oro)', 3), rect(u - 15, -LH / 2 + 9, 30, 7, '#A9872C', 2), rect(u - 15, LH / 2 - 16, 30, 7, '#A9872C', 2))) if jade else ''
        o.append('<g transform="translate(%d %d)"><g style="filter:drop-shadow(4px 7px 5px rgba(0,0,0,.5))"><g id="%s"%s>%s%s</g></g></g>'
                 % (L['hx'], LY, L['id'], '' if L['t_in'] is None else ' style="visibility:hidden"', cara, dorso))
    return ''.join(o)


def icono(i, cx, cy):
    """Recortes dentro de cada vitrina: una página web, una bolsa de compra y una caja registradora."""
    if i == 0:
        x, y = cx - 72, cy - 52
        c = rect(x, y, 144, 104, K1, 6) + rect(x + 8, y + 24, 128, 72, W0, 2) + ''.join(circ(x + 15 + 14 * j, y + 12, 4.2, f) for j, f in enumerate((W1, G1, G2)))
        c += rect(x + 16, y + 32, 50, 56, G1, 2) + rect(x + 76, y + 34, 52, 7, K1, 2) + rect(x + 76, y + 48, 40, 7, G2, 2) + rect(x + 76, y + 62, 46, 7, G2, 2) + rect(x + 76, y + 78, 34, 11, K0, 3)
        return capa(c, 3, 5, 5, .4)
    if i == 1:
        c = '<path d="M%d %d h84 l9 104 h-102 Z" fill="%s"/>' % (cx - 42, cy - 40, K0)
        c += '<path d="M%d %d q0 -44 22 -44 q22 0 22 44" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round"/>' % (cx - 22, cy - 36, K0)
        c += circ(cx - 22, cy - 22, 5, W1) + circ(cx + 22, cy - 22, 5, W1) + rect(cx - 24, cy + 6, 48, 30, W1, 2) + rect(cx - 16, cy + 15, 32, 5, K1, 2) + rect(cx - 16, cy + 25, 20, 5, G2, 2)
        return capa(c, 3, 5, 5, .4)
    x, y = cx - 62, cy - 56
    c = rect(x + 22, y, 30, 44, W0, 1) + ''.join(rect(x + 27, y + 9 + 9 * j, 20 - 5 * (j % 2), 3.5, G2) for j in range(3))
    c += rect(x + 92, y + 20, 7, 30, K0) + rect(x + 66, y + 2, 58, 30, K0, 3) + rect(x + 71, y + 7, 48, 20, W1, 2) + rect(x + 96, y + 13, 18, 8, K1, 1)
    c += '<path d="M%d %d h96 l10 34 h-116 Z" fill="%s"/>' % (x + 14, y + 38, K1) + ''.join(circ(x + 34 + 15 * (j % 5), y + 50 + 12 * (j // 5), 4, W1) for j in range(10))
    c += rect(x, y + 72, 124, 40, K0, 3) + rect(x + 10, y + 82, 104, 6, G3, 2) + circ(x + 62, y + 98, 5, W1)
    return capa(c, 3, 5, 5, .4)


def mundo():
    o = []
    # ---------- banqueta y calle (detrás de todo lo que cae) ----------
    calle = capa('<path d="%s L1800 2600 L-700 2600 Z" fill="%s"/>' % (ondas(GND + 2, 3), '#9C9C9C'), 0, -5, 8, .45, 'corte')
    calle += rect(-700, GND + 30, 2500, 16, '#5A5A5A')
    for yy, a, f in ((GND + 44, 5, '#2E2E2E'), (GND + 190, 10, '#242424'), (GND + 330, 8, '#1A1A1A')):
        calle += capa('<path d="%s L1800 2600 L-700 2600 Z" fill="%s"/>' % (ondas(yy, a), f), 0, -7, 10, .5, 'corte')
        if yy == GND + 44:
            calle += '<g filter="url(#corte2)">%s</g>' % ''.join(rect(x, GND + 112, 96, 9, '#565656', 2) for x in range(-640, 1800, 204))
    # la luz de cada vitrina cae sobre la banqueta cuando se enciende
    for i, cx in enumerate((295, 540, 785)):
        calle += oculto('luz%d' % i, '<g filter="url(#corte)"><path d="M%d %d H%d L%d %d H%d Z" fill="#E8CF78" opacity=".17"/></g>' % (cx - 104, GND + 3, cx + 104, cx + 176, GND + 178, cx - 176))
    # ---------- el edificio ----------
    e = [capa(rect(400, PAR, 280, TOP - PAR + 10, MURO) + rect(390, PAR, 300, 11, W2, 1), 5, 8, 8, .45)]
    e.append(capa(rect(BX0, TOP, BX1 - BX0, GND - TOP + 20, MURO), 9, 12, 14, .5, 'corte'))
    e.append(capa(rect(BX0 - 12, TOP, BX1 - BX0 + 24, 13, W2, 1), 3, 5, 5, .4))
    e.append('<g filter="url(#corte2)">%s</g>' % ''.join(rect(x, 838, 9, 52, '#787878', 2) for x in range(196, 890, 38) if abs(x + 4 - 540) > 112))
    e.append(capa(rect(BX0, TOP + 13, 30, GND - TOP, '#767676') + rect(BX1 - 30, TOP + 13, 30, GND - TOP, '#767676'), 3, 4, 5, .35))
    # abanico de papel sobre la marquesina
    cx, cy, r = 540, 904, 84
    cu = []
    for j in range(9):
        a0, a1 = math.radians(180 + 20 * j), math.radians(200 + 20 * j)
        cu.append('<path d="M%d %d L%.1f %.1f A%d %d 0 0 1 %.1f %.1f Z" fill="%s"/>' % (cx, cy, cx + r * math.cos(a0), cy + r * math.sin(a0), r, r, cx + r * math.cos(a1), cy + r * math.sin(a1), W2 if j % 2 == 0 else '#8C8C8C'))
    e.append(capa(''.join(cu), 3, 5, 6, .45)); e.append(capa('<path d="M%d %d a30 30 0 0 1 60 0 Z" fill="%s"/>' % (cx - 30, cy, K1), 2, 3, 4, .4))
    # planta baja: dos vitrinas con cortina y, al centro, una puerta de dos hojas
    e.append(rect(BX0 + 30, FAJA, BX1 - BX0 - 60, GND - FAJA + 4, BAJO)); e.append(capa(rect(BX0, FAJA, BX1 - BX0, 11, '#8E8E8E'), 2, 4, 4, .4))
    vw = 220
    for i, x in ((0, 185), (2, 675)):
        e.append(capa(rect(x - 9, VY - 9, vw + 18, VH + 18, W2, 2), 3, 5, 5, .4) + rect(x, VY, vw, VH, '#4A4A4A') + oculto('int%d' % i, rect(x, VY, vw, VH, 'url(#luzoro)') + icono(i, x + vw / 2, VY + VH / 2 + 2)))
        lam = ''.join(rect(x, VY + 13 * j + 9, vw, 2.2, '#585858') for j in range(11))
        e.append('<clipPath id="cv%d">%s</clipPath><g clip-path="url(#cv%d)"><g id="per%d">%s%s%s</g></g>' % (i, rect(x, VY, vw, VH, '#000'), i, i, rect(x, VY - 4, vw, VH + 4, '#7C7C7C'), lam, rect(x, VY + VH - 13, vw, 13, '#989898')))
        e.append(capa(rect(x - 16, VY + VH + 9, vw + 32, 11, G1, 1), 2, 4, 4, .4))
        e.append('<g filter="url(#corte2)">%s</g>' % (rect(x + 4, 1470, vw - 8, 56, '#313131', 2) + rect(x + 14, 1480, vw - 28, 36, BAJO, 2)))
    dx, dw, dh = 446, 188, GND - VY
    e.append(capa(rect(dx - 9, VY - 9, dw + 18, dh + 9, W2, 2), 3, 5, 5, .4) + rect(dx, VY, dw, dh, '#4A4A4A') + oculto('int1', rect(dx, VY, dw, dh, 'url(#luzoro)') + rect(dx, VY + VH + 14, dw, dh - VH - 14, '#4A4A4A')
             + rect(dx + 24, GND - 34, dw - 48, 34, '#6A6A6A', 2) + icono(1, dx + dw / 2, VY + VH / 2 + 12)))
    hoja_ = lambda x, m: (rect(x, VY, dw / 2, dh, K0) + rect(x + 10, VY + 12, dw / 2 - 20, 132, K1, 2) + rect(x + 10, VY + 196, dw / 2 - 20, dh - 208, K1, 2)
                          + circ(x + dw / 4, VY + 76, 24, G1) + circ(x + dw / 4, VY + 76, 17, W1) + rect(x + (dw / 2 - 17 if m else 9), VY + 214, 8, 46, W2, 3))
    e.append('<clipPath id="cp">%s</clipPath><g clip-path="url(#cp)"><g id="hojaL">%s</g><g id="hojaR">%s</g></g>' % (rect(dx, VY, dw, dh, '#000'), hoja_(dx, 1), hoja_(dx + dw / 2, 0)))
    e.append(capa(rect(dx - 9, VY + VH + 9, dw + 18, 11, G1, 1), 2, 4, 4, .4))
    o.append(''.join(e)); o.append(calle)
    # ---------- la marquesina ----------
    m = [capa(rect(MX, MY, MW, MH, 'url(#neg)', 5), 10, 16, 16, .6), rect(MX + 18, MY + MH, MW - 36, 12, '#3A3A3A'),
         '<g filter="url(#corte2)">%s</g>' % rect(TX, TY, TWD, THT, 'url(#luz)', 2), rect(TX, TY, TWD, 9, '#000', 0, 'opacity=".10"'),
         rect(TX, LY - LH / 2 - 9, TWD, 4.5, G1), rect(TX, LY + LH / 2 + 5, TWD, 4.5, G1)]
    foc = [(214 + 652 / 18.0 * i, MY + 15) for i in range(19)] + [(MX + MW - 16, 951 + 34.5 * i) for i in range(5)]
    foc += [(866 - 652 / 18.0 * i, MY + MH - 15) for i in range(19)] + [(MX + 16, 1089 - 34.5 * i) for i in range(5)]
    m.append(''.join('<circle class="foco" cx="%.1f" cy="%.1f" r="6.4" fill="#6A6A6A"/>' % p for p in foc))
    o.append(''.join(m)); o.append(letras())
    # ---------- tres letreritos de papel que se cuelgan abajo de cada vitrina ----------
    ROT = (('Sitio', 'web'), ('Tienda', 'en línea'), ('Punto', 'de venta'))
    bw = max(ancho(x, 34) for par in ROT for x in par) + 50
    for i, ((l1, l2), cxs) in enumerate(zip(ROT, (295, 540, 785))):
        y = VY + VH + 30
        c = ''.join('<path d="M%.1f %d V%d" stroke="%s" stroke-width="2.4"/>' % (xx, VY + VH + 16, y + 8, G1) for xx in (cxs - bw / 2 + 22, cxs + bw / 2 - 22))
        c += capa(rect(cxs - bw / 2, y, bw, 104, W0, 2) + rect(cxs - bw / 2, y, bw, 15, JADE2, 2), 4, 6, 6, .55) + '<text x="%d" y="%d" class="sg" text-anchor="middle">%s</text><text x="%d" y="%d" class="sg" text-anchor="middle">%s</text>' % (cxs, y + 51, l1, cxs, y + 90, l2)
        o.append(oculto('s%d' % i, c))
    # ---------- la pértiga: con ella se ponen, se botan y se voltean las letras ----------
    pt = rect(-5.5, 6, 11, 1700, G1, 3) + rect(-5.5, 150, 11, 84, G3, 2) + rect(-19, -7, 38, 17, K1, 3) + rect(-19, -7, 9, 26, K1, 2) + rect(10, -7, 9, 26, K1, 2) + circ(0, 2, 3.4, W1)
    o.append('<g id="pertiga">%s</g>' % capa(pt, 5, 8, 6, .5))
    # ---------- tarjeta final: papel negro, logotipo entero en blanco ----------
    logo = open(ASS + 'pdl_linea_claro.svg', encoding='utf-8').read()
    logo = re.sub(r'fill="#[0-9A-Fa-f]{6}"', 'fill="#FFFFFF"', logo[logo.index('>') + 1:logo.rindex('</svg>')])
    kx, ky, kw, kh = 190, 1300, 700, 288
    c = capa(rect(kx, ky, kw, kh, 'url(#neg)', 4) + rect(kx, ky, kw, 16, 'url(#oro)', 2), 8, 12, 12, .65)
    c += '<svg x="%d" y="%d" width="540" height="%.1f" viewBox="0 0 750.7 140">%s</svg>' % (kx + 28, ky + 36, 540 * 140 / 750.7, logo)
    c += '<text x="%d" y="%d" class="cs">Dato curioso</text>' % (kx + 50, ky + 192)
    c += '<path d="M%d %d H%d" stroke="%s" stroke-width="1.6" opacity=".5"/><text x="%d" y="%d" class="cu">www.stones.mx/blog</text>' % (kx + 50, ky + 214, kx + kw - 50, W1, kx + 50, ky + 258)
    o.append(oculto('cartela', c)); an('cartela', T['cartela'], 'cae', kx + 60, ky + 20, alto=96, giro=-5, d=.42)
    return ''.join(o)


def pagina():
    svg = mundo()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0B0B0B}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif}
svg{position:absolute;left:0;top:0}
svg text{font-family:Poppins;font-weight:500}
.lt{font-size:64px;fill:#F5F5F5}.ltj{fill:#F4F1E8}
.sg{font-size:34px;fill:#0B0B0B;letter-spacing:.005em}
.cs{font-size:37px;fill:#FFFFFF;letter-spacing:.02em}.cu{font-size:37px;fill:#F4F3EF;font-weight:400;letter-spacing:.02em}
.tit{position:absolute;left:100px;font-weight:500;font-size:86px;line-height:1.13;letter-spacing:-.03em;color:#F7F7F7;filter:drop-shadow(4px 7px 5px rgba(0,0,0,.6))}
.tit.b{font-size:78px;line-height:1.14}.tit.c{font-size:68px;line-height:1.17}
.tit .w{display:inline-block;visibility:hidden;white-space:pre;position:relative}
.tit .w.chip{color:#0B0B0B;padding:0 .13em;margin:0 .02em 0 0}
.tit .w.chip::before{content:'';position:absolute;left:0;right:0;top:.12em;bottom:.07em;background:#FFFFFF;filter:url(#corte2);z-index:-1}
.tit .w.chip.oro::before{background:linear-gradient(135deg,#F2DC92 0%,#D5B84F 30%,#B08C2E 52%,#E8CF78 74%,#C9A53F 100%)}
.tit .w.chip.jade{color:#F4F1E8}.tit .w.chip.jade::before{background:linear-gradient(135deg,#12805E 0%,#0E6A4E 100%)}
.tag{position:absolute;left:100px;top:326px;height:64px;line-height:65px;padding:0 24px;font-weight:500;font-size:41px;letter-spacing:.01em;color:#0B0B0B;white-space:pre;visibility:hidden;filter:drop-shadow(4px 7px 5px rgba(0,0,0,.55))}
.tag::before{content:'';position:absolute;inset:0;background:#FFFFFF;filter:url(#corte2);z-index:-1}
#tg3::before{background:linear-gradient(135deg,#F2DC92 0%,#D5B84F 30%,#B08C2E 52%,#E8CF78 74%,#C9A53F 100%)}
.fuente{position:absolute;left:104px;top:550px;font-weight:400;font-size:30px;letter-spacing:.01em;color:#EDEDED;visibility:hidden;filter:drop-shadow(2px 4px 3px rgba(0,0,0,.6))}
'''
    defs = ('<linearGradient id="neg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2A2A2A"/><stop offset=".45" stop-color="#121212"/><stop offset="1" stop-color="#0B0B0B"/></linearGradient>'
            '<linearGradient id="luz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#ECECEC"/></linearGradient>'
            '<linearGradient id="luna" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#DADADA"/></linearGradient>'
            '<radialGradient id="fondo" cx=".42" cy=".4" r=".9"><stop offset="0" stop-color="#4E4E4E"/><stop offset=".5" stop-color="#343434"/><stop offset="1" stop-color="#191919"/></radialGradient>'
            '<linearGradient id="oro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F2DC92"/><stop offset=".28" stop-color="#D5B84F"/><stop offset=".5" stop-color="#B08C2E"/><stop offset=".72" stop-color="#E8CF78"/><stop offset="1" stop-color="#A9872C"/></linearGradient>'
            '<linearGradient id="jade" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#12805E"/><stop offset=".55" stop-color="#0E6A4E"/><stop offset="1" stop-color="#0E6A4E"/></linearGradient>'
            '<linearGradient id="luzoro" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3E2A6"/><stop offset="1" stop-color="#E4CB72"/></linearGradient>'
            '<filter id="corte" x="-6%" y="-6%" width="112%" height="112%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="8"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>'
            '<filter id="corte2" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="4.5"/></filter>'
            '<filter id="fibra" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9 .35" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .34 -.06"/></filter>'
            '<filter id="mota" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .2 -.05"/></filter>')
    rs = random.Random(21)
    luna = ''.join(circ(rs.randint(-80, 1160), rs.randint(40, 285), rs.choice((2.6, 3.2, 4.2)), W2, 'opacity="%.2f"' % rs.uniform(.45, .9)) for _ in range(16))
    luna += capa('<circle cx="955" cy="560" r="118" fill="url(#luna)"/>', 4, 8, 10, .4, 'corte')
    p1, v1 = perfil(1190, 240, 46, 4, G1); p2, v2 = perfil(1350, 150, 60, 9, W2)
    lejos = capa(p1 % '#505050', 4, 7, 9, .4, 'corte') + v1
    cerca = capa(p2 % '#3C3C3C', 5, 9, 10, .5, 'corte') + v2
    farol = capa(rect(72, 1070, 15, 560, K0, 3) + rect(58, 1600, 43, 40, K0, 3) + rect(64, 1062, 31, 12, K0, 2), 6, 9, 9, .5) + capa(circ(79.5, 1032, 30, W0), 4, 6, 7, .45)

    def tit(id, cls, top, lineas):
        h = []
        for ln in lineas:
            h.append(' '.join('<span class="w%s">%s</span>' % ({'*': ' chip', '+': ' chip oro', '~': ' chip jade'}.get(p[0], ''), p.lstrip('*+~')) for p in ln.split(' ')))
        return '<div class="tit %s" id="%s" style="top:%dpx">%s</div>' % (cls, id, top, '<br>'.join(h))
    titulos = (tit('t1', '', 326, ['Odoo no siempre', 'se llamó *Odoo.'])
               + tit('t2', 'b', 410, ['Nació *pequeño,', 'y así se llamaba.'])
               + tit('t3', 'b', 410, ['*“Tiny” no ayudaba', 'a venderle', 'a los grandes.'])
               + tit('t4', 'c', 410, ['Ya no era solo', 'un ERP: sitio web,', 'tienda en línea,', 'punto de venta.'])
               + tit('t5', 'b', 326, ['¿Y qué significa', 'Odoo?', 'Oficialmente, +nada.'])
               + tit('t6', '', 326, ['El nombre siguió', 'al ~producto.'])
               + '<div class="tag" id="tg1">2005 · TinyERP</div><div class="tag" id="tg2">2008 · OpenERP</div><div class="tag" id="tg3">2014 · Odoo</div>'
               + '<div class="fuente" id="fu">Fuente: blog y foro de ayuda de Odoo</div>')
    js = '''
const CAM={x:540,y:905,s:2.2}, PV={x:620,y:1480};
const A=%(anim)s, LT=%(letras)s, T=%(t)s, TIP=%(tip).1f;
const capas=[...document.querySelectorAll('.capa')], focos=[...document.querySelectorAll('.foco')], pertiga=document.getElementById('pertiga');
function aplica(q){
  capas.forEach(c=>{ const dx=parseFloat(c.dataset.dx), dy=parseFloat(c.dataset.dy), ds=parseFloat(c.dataset.ds);
    const cx=540+(CAM.x-540)*dx, cy=960+(CAM.y-960)*dy, s=1+(CAM.s-1)*ds;
    c.setAttribute('transform','translate('+(540-cx*s)+' '+(960-cy*s)+') scale('+s+')'); });
  const f=Math.floor(q*4+1e-4)%%3, remate=(q>=T.cartela+.5 && q<T.cartela+1.5);
  focos.forEach((b,i)=>{ let c, r=6;
    if(q<T.apaga){ const on=(i%%3==f); c=on?'#FFFFFF':'#6E6E6E'; r=on?7.4:6; }                                   // portada: focos blancos que corren
    else if(q<T.apaga+.34){ c=(Math.floor((q-T.apaga)*12+1e-4)%%2==0)?'#9A9A9A':'#5C5C5C'; }                      // parpadean y se apagan
    else if(q<T.prende+i*.0125){ c='#5C5C5C'; }                                                                  // 2005: apagados
    else { const on=remate?(Math.floor((q-T.cartela-.5)*6+1e-4)%%2==0):(i%%3==f); c=on?'#F7E7AA':'#C9A53F'; r=on?7.8:6.3; }   // 2008 en adelante: oro
    b.setAttribute('fill',c); b.setAttribute('r',r); });
  // la pértiga se sostiene desde abajo del cuadro: gira alrededor de una mano que no se ve
  pertiga.setAttribute('transform','translate('+PV.x.toFixed(2)+' '+PV.y.toFixed(2)+') rotate('+((PV.x-540)*0.036).toFixed(3)+')');
}
const tl=gsap.timeline({paused:true}), tc=gsap.timeline({paused:true}), tp=gsap.timeline({paused:true});
const el=id=>document.getElementById(id);
A.forEach(a=>{ const e=el(a.id), o=a.ox+' '+a.oy;
  tl.set(e,{visibility:'visible'},a.t);
  if(a.tipo=='cae')   tl.fromTo(e,{y:-(a.alto||46),rotation:(a.giro||-6),svgOrigin:o},{y:0,rotation:0,duration:a.d||.34,ease:'back.out(2.2)',immediateRender:false},a.t);
});
// ---------- la pértiga: lista de posiciones de su punta (se ordena y se encadena al final) ----------
const PK=[];
const pv=(t,x,y,d,e)=>PK.push({t:t,x:x,y:y,d:d||.1,e:e||'power2.out'});
// ---------- las letras: suben en la pértiga, quedan chuecas y se acomodan; las botan, caen girando y rebotan ----------
function coloca(L,t){ const e=el(L.id), s=L.s, h=L.desde||340, d=h>600?.25:.2;
  tl.set(e,{visibility:'visible'},t);
  tl.fromTo(e,{y:h,x:s*14,rotation:-s*10,svgOrigin:'0 0'},{y:5,x:s*3,rotation:s*8,duration:d,ease:'power3.out',immediateRender:false},t);
  tl.to(e,{rotation:-s*3,y:0,x:0,duration:.09,ease:'power2.out'},t+.33);
  tl.to(e,{rotation:0,duration:.08,ease:'power2.out'},t+.5);
  pv(t-.03,L.hx+s*14,TIP+h,.03,'none'); pv(t,L.hx+s*3,TIP+5,d,'power3.out'); pv(t+.25,L.hx-s*2,TIP+54,.08,'power2.in');
}
function tira(L,t,sinGolpe){ const e=el(L.id), s=L.s, d=L.fuera?.46:.5;
  if(!sinGolpe){ pv(t-.29,L.hx-s*20,TIP+58,.09); pv(t-.2,L.hx-s*14,TIP+6,.05); pv(t-.1,L.hx-s*6,TIP+62,.09); }       // un golpecito desde abajo
  tl.to(e,{rotation:s*11,y:-5,x:s*3,svgOrigin:'0 0',duration:.09,ease:'power2.out'},t-.17);     // brinca y queda colgando de una esquina
  tl.to(e,{y:L.ly,duration:d,ease:'power2.in'},t);
  tl.to(e,{x:L.lx*.78,duration:d,ease:'none'},t);
  tl.to(e,{rotation:L.lr-s*36,duration:d,ease:'power1.in'},t);
  if(L.fuera){ tl.set(e,{visibility:'hidden'},t+d+.05); return; }
  tl.to(e,{y:L.ly-66,duration:.14,ease:'power2.out'},t+d); tl.to(e,{y:L.ly,duration:.12,ease:'power2.in'},t+d+.14);   // rebota en la banqueta
  tl.to(e,{y:L.ly-18,duration:.08,ease:'power2.out'},t+d+.26); tl.to(e,{y:L.ly,duration:.08,ease:'power2.in'},t+d+.34);
  tl.to(e,{x:L.lx,duration:.42,ease:'power1.out'},t+d); tl.to(e,{rotation:L.lr,duration:.42,ease:'power2.out'},t+d);
}
function voltea(L,t,dorso){ const e=el(L.id);
  pv(t-.2,L.hx-10,TIP+56,.08); pv(t-.1,L.hx-3,TIP+6,.05); pv(t+.02,L.hx,TIP+58,.1);
  tl.to(e,{scaleX:.06,y:-9,duration:.12,ease:'power2.in'},t);
  tl.set(e.querySelector('.cara'),{visibility:dorso?'hidden':'inherit'},t+.125); tl.set(e.querySelector('.dorso'),{visibility:dorso?'inherit':'hidden'},t+.125);
  tl.to(e,{scaleX:1,y:0,duration:.2,ease:'back.out(2.4)'},t+.125);
  tl.fromTo(e,{rotation:dorso?6:-6},{rotation:0,duration:.26,ease:'back.out(3)',immediateRender:false},t+.125);
}
const tiembla=(id,t,a)=>{ const e=el(id); [a,-a,a*.6,0].forEach((r,i)=>tl.to(e,{rotation:r,svgOrigin:'0 0',duration:.07,ease:'none'},t+i*.0834)); };
const porSerie=c=>LT.filter(L=>L.id[0]==c);
// tiempo 1 · la pértiga entra, tantea la primera letra y bota las cuatro
pv(1.0,392,TIP+84,.36,'power2.out'); pv(1.4,398,TIP+10,.06); pv(1.48,396,TIP+70,.1); tiembla('a0',1.4167,5);
porSerie('a').forEach(L=>tira(L,L.t_out)); pv(2.72,650,1560,.3,'power2.in');
// tiempo 2 · se colocan T-i-n-y-E-R-P; una se ladea y la pértiga vuelve a enderezarla
porSerie('b').forEach(L=>coloca(L,L.t_in)); pv(6.45,700,1560,.25,'power2.in'); pv(6.72,470,1760,.1,'none');
tl.to(el('b2'),{rotation:-8,y:5,svgOrigin:'0 0',duration:.09,ease:'power2.in'},T.flojo);
pv(T.flojo+.2,446,TIP+70,.22,'power2.out'); pv(T.flojo+.44,452,TIP+8,.05); pv(T.flojo+.52,452,TIP+60,.1); pv(T.flojo+.66,330,TIP+96,.2,'power2.inOut');
tl.to(el('b2'),{rotation:2,y:0,duration:.07,ease:'power2.out'},T.flojo+.46); tl.to(el('b2'),{rotation:0,duration:.08},T.flojo+.6);
// tiempo 3 · «Tiny» tiembla; la pértiga bota T-i-n-y y sube O-p-e-n
[0,1,2,3].forEach(i=>tiembla('b'+i,T.tiembla+.02*i,i%%2?-4:4)); pv(T.tiembla-.25,268,TIP+74,.3,'power2.inOut');
porSerie('b').slice(0,4).forEach(L=>tira(L,L.t_out)); pv(T.cae1+.72,470,1460,.22,'power2.in');
porSerie('c').forEach(L=>coloca(L,L.t_in)); pv(T.pon2+3*%(paso).5f+.62,560,1800,.3,'power2.in');
// tiempo 4 · la pértiga barre las siete de un solo pase; luego sube O-d-o-o
pv(T.cae2-.42,226,TIP+60,.2,'power2.out'); pv(T.cae2-.2,246,TIP+12,.04); pv(T.cae2-.16,850,TIP+12,.8,'none'); pv(T.cae2+.66,940,2100,.3,'power2.in');
porSerie('b').slice(4).concat(porSerie('c')).forEach(L=>tira(L,L.t_out,true));
porSerie('d').forEach(L=>coloca(L,L.t_in)); pv(T.pon3+1+.62,700,2300,.32,'power2.in');
// tiempo 5 · la pértiga voltea las cuatro para buscarles el significado al dorso; no hay nada; las regresa
pv(T.v1-.6,372,TIP+76,.32,'power2.out');
porSerie('d').forEach(L=>voltea(L,L.v1,true));
pv(T.v1+1.0,620,TIP+72,.2,'power2.inOut'); pv(T.t5b+.25,634,TIP+62,.12,'sine.inOut'); pv(T.t5b+.42,612,TIP+74,.12,'sine.inOut'); pv(T.v2-.42,392,TIP+64,.2,'power2.inOut');
porSerie('d').forEach(L=>voltea(L,L.v2,false)); pv(T.v2+.75,640,1500,.25,'power2.in'); pv(T.fin5+.05,640,2400,.2,'power2.in');
// la tarjeta cae sobre la banqueta: las fichas caídas brincan
LT.forEach((L,i)=>{ if(L.t_out!=null && !L.fuera){ const e=el(L.id), a=10+(i%%3)*7; tl.to(e,{y:L.ly-a,duration:.09,ease:'power2.out'},T.cartela+.3); tl.to(e,{y:L.ly,duration:.12,ease:'power2.in'},T.cartela+.39); } });
// …y las dos de las orillas salen despedidas a los lados
[['b0',-66,-22],['b6',66,18]].forEach(p=>{ const L=LT.find(k=>k.id==p[0]), e=el(p[0]); L.lx+=p[1]; L.lr+=p[2];
  tl.to(e,{x:L.lx,rotation:L.lr,duration:.3,ease:'power2.out'},T.cartela+.3); });
{ const P=LT.find(L=>L.id=='b6'), e=el('b6'); tl.to(e,{rotation:92,x:P.lx+10,y:P.ly+2,duration:.17,ease:'power2.in'},T.cartela+1.55); tl.to(e,{rotation:87,duration:.08,ease:'power2.out'},T.cartela+1.72); tl.to(e,{rotation:90,duration:.07,ease:'power2.in'},T.cartela+1.8); }
// encadena la pértiga (un tramo no pisa al siguiente)
PK.sort((a,b)=>a.t-b.t);
PK.forEach((k,i)=>{ const d=Math.max(.01,Math.min(k.d,(i+1<PK.length?PK[i+1].t:1e9)-k.t)); tp.to(PV,{x:k.x,y:k.y,duration:d,ease:k.e},k.t); });
tp.set({}, {}, %(dur).3f);
// tiempo 4 · suben las cortinas, se abre la puerta, cae la luz sobre la banqueta y se cuelga cada letrerito
tl.to('#per0',{y:-(%(vh)d+8),duration:.4,ease:'power2.inOut'},T.per0); tl.to('#per2',{y:-(%(vh)d+8),duration:.4,ease:'power2.inOut'},T.per2);
tl.to('#hojaL',{x:-96,duration:.38,ease:'power2.inOut'},T.puerta); tl.to('#hojaR',{x:96,duration:.38,ease:'power2.inOut'},T.puerta);
[['luz0',T.per0+.2],['luz1',T.puerta+.2],['luz2',T.per2+.2],['int0',T.per0-.02],['int1',T.puerta-.02],['int2',T.per2-.02]].forEach(p=>tl.set('#'+p[0],{visibility:'visible'},p[1]));
const cuelga=(id,t,ox)=>{ const e=el(id), o=ox+' %(cuelga)d';
  tl.set(e,{visibility:'visible'},t);
  tl.fromTo(e,{y:-64,rotation:-8,svgOrigin:o},{y:0,rotation:5,duration:.25,ease:'back.out(1.8)',immediateRender:false},t);
  tl.to(e,{rotation:-3,duration:.21,ease:'sine.inOut'},t+.25); tl.to(e,{rotation:1.6,duration:.21,ease:'sine.inOut'},t+.46); tl.to(e,{rotation:0,duration:.2,ease:'sine.out'},t+.67); };
cuelga('s0',T.s0,295); cuelga('s1',T.s1,540); cuelga('s2',T.s2,785);
// ---------- titulares: las palabras se colocan una por una ----------
const pon=(id,t,cada,i0,i1)=>{ [...document.querySelectorAll('#'+id+' .w')].slice(i0||0,i1).forEach((w,i)=>{ const tt=t+i*(cada||.085);
  tl.set(w,{visibility:'visible'},tt); tl.fromTo(w,{y:-18,rotation:-4},{y:0,rotation:0,duration:.25,ease:'back.out(2.6)',immediateRender:false},tt); }); };
const quita=(id,t)=>{ const w=document.querySelectorAll('#'+id+' .w'); tl.to(w,{y:26,rotation:3,duration:.16,ease:'power2.in',stagger:.012},t-.18); tl.set(w,{visibility:'hidden'},t+.08); };
const ponTag=(id,t)=>{ tl.set('#'+id,{visibility:'visible'},t); tl.fromTo('#'+id,{y:-44,rotation:-6},{y:0,rotation:0,duration:.3,ease:'back.out(2.4)',immediateRender:false},t); };
const quitaTag=(id,t)=>{ tl.to('#'+id,{y:64,rotation:8,duration:.16,ease:'power2.in'},t-.17); tl.set('#'+id,{visibility:'hidden'},t); };
pon('t1',0.05,.06); quita('t1',3.12);
ponTag('tg1',T.tg1); pon('t2',T.t2); quita('t2',T.tg2-.05); quitaTag('tg1',T.tg2);
ponTag('tg2',T.tg2+.05); pon('t3',T.t3); quita('t3',T.tg3-.05); quitaTag('tg2',T.tg3);
ponTag('tg3',T.tg3+.05); pon('t4',T.t4,.06); quita('t4',T.fin4+.1); quitaTag('tg3',T.fin4+.12);
pon('t5',T.t5,.085,0,4); pon('t5',T.t5b,.12,4,6); quita('t5',T.fin5);
pon('t6',T.t6);
tl.set('#fu',{visibility:'visible'},T.fuente); tl.fromTo('#fu',{y:-14,rotation:-2},{y:0,rotation:0,duration:.25,ease:'back.out(2.6)',immediateRender:false},T.fuente);
tl.set({}, {}, %(dur).3f);
// ---------- cámara multiplano (continua): letras de cerca · marquesina completa · fachada abierta ----------
const DOSES=[];
const seg=(t0,t1,b,e)=>{ tc.to(CAM,Object.assign({duration:t1-t0,ease:e},b),t0); if(e=='sine.inOut') DOSES.push([t0,t1]); };
seg(0,2.0,{x:540,y:906,s:2.32},'sine.inOut');
seg(2.0,2.85,{x:540,y:926,s:2.3},'power1.inOut');
seg(2.85,3.5,{x:428,y:915,s:2.2},'power2.inOut');
seg(3.5,6.3,{x:652,y:915,s:2.2},'power1.inOut');
seg(6.3,7.15,{x:540,y:950,s:1.42},'power2.inOut');
seg(7.15,7.5,{x:540,y:951,s:1.44},'sine.inOut');
seg(7.5,8.2,{x:428,y:880,s:2.4},'power2.inOut');
seg(8.2,11.0,{x:442,y:882,s:2.46},'sine.inOut');
seg(11.0,11.8,{x:540,y:950,s:1.45},'power2.inOut');
seg(11.8,12.2,{x:540,y:951,s:1.47},'sine.inOut');
seg(12.2,13.3,{x:540,y:971,s:1.07},'power2.inOut');
seg(13.3,18.0,{x:540,y:970,s:1.10},'sine.inOut');
seg(18.0,18.9,{x:540,y:905,s:2.3},'power2.inOut');
seg(18.9,22.5,{x:540,y:906,s:2.38},'sine.inOut');
seg(22.5,23.4,{x:540,y:1010,s:.92},'power2.inOut');
seg(23.4,%(dur).3f,{x:540,y:1014,s:.935},'sine.inOut');
tc.set({}, {}, %(dur).3f);
window.setT = t => { const q=Math.floor(t*12+1e-4)/12; tl.time(Math.max(0,q),false); tp.time(Math.max(0,q),false);
  tc.time(Math.max(0, DOSES.some(d=>t>=d[0]&&t<d[1]) ? q : t),false); aplica(q);
  return q.toFixed(4)+'|'+CAM.x.toFixed(2)+'|'+CAM.y.toFixed(2)+'|'+CAM.s.toFixed(4); };
window.setT(0);
''' % dict(anim=json.dumps(ANIM), letras=json.dumps(LETRAS), t=json.dumps(T), dur=DUR, tip=TIP, paso=PASO, vh=VH, cuelga=VY + VH + 16)
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + defs + '</defs><rect width="1080" height="1920" fill="url(#fondo)"/>'
         '<g class="capa" data-dx=".2" data-dy=".8" data-ds=".4">' + luna + '</g>'
         '<g class="capa" data-dx=".5" data-dy=".86" data-ds=".55">' + lejos + '</g>'
         '<g class="capa" data-dx=".75" data-dy=".93" data-ds=".78">' + cerca + '</g>'
         '<g class="capa" data-dx="1" data-dy="1" data-ds="1">' + svg + '</g>'
         '<g class="capa" data-dx="1.18" data-dy="1.04" data-ds="1.18">' + farol + '</g></svg>'
         + titulos +
         '<svg width="1080" height="1920" style="pointer-events:none"><rect width="1080" height="1920" filter="url(#fibra)" style="mix-blend-mode:multiply"/>'
         '<rect width="1080" height="1920" filter="url(#mota)" style="mix-blend-mode:soft-light"/></svg>'
         '<script>' + open(GSAP).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'papel.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


def filma(html, salida=None, cuadros=None, carpeta=None, mide=False, calidad=90):
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=1.6)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb', '--disable-background-networking', '--disable-sync', '--disable-component-update', '--no-first-run', '--disable-default-apps', '--disable-features=OptimizationHints,MediaRouter', '--proxy-server=127.0.0.1:9', '--disable-domain-reliability', '--metrics-recording-only'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.goto('file://' + html); pg.wait_for_timeout(700); pg.evaluate('document.fonts.ready')
        pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')
        if mide:                                                  # cajas de los textos fijos, con todas sus palabras puestas
            for t, ids in ((2.5, ['t1']), (7.0, ['tg1', 't2']), (11.5, ['tg2', 't3']), (17.5, ['tg3', 't4', 's0', 's1', 's2']), (22.0, ['t5']), (26.2, ['t6', 'fu', 'cartela'])):
                pg.evaluate('setT(%f)' % t)
                for i in ids:
                    print('%5.1f s  %-8s' % (t, i), pg.evaluate('''(()=>{const e=document.getElementById('%s'); const k=e.querySelectorAll('.w, text'); let a=[1e9,1e9,-1e9,-1e9];
                        (k.length?[...k]:[e]).forEach(w=>{const r=w.getBoundingClientRect(); a=[Math.min(a[0],r.left),Math.min(a[1],r.top),Math.max(a[2],r.right),Math.max(a[3],r.bottom)];});
                        const f=k.length&&k[0].tagName=='text'?parseFloat(getComputedStyle(k[0]).fontSize)*CAM.s:0; return a.map(v=>Math.round(v)).join(' ')+(f?'  letra en pantalla '+f.toFixed(1)+' px':'');})()''' % i))
            b.close(); return
        memo = {'k': None, 'im': None, 'n': 0}

        def cuadro(n):
            k = pg.evaluate('setT(%f)' % (n / FPS))
            if k != memo['k']:                                   # cámara quieta y misma pose: el cuadro es el mismo (se reutiliza)
                memo['im'] = cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg', quality=94), np.uint8), cv2.IMREAD_COLOR); memo['k'] = k; memo['n'] += 1
            return ac.grano(memo['im'], n)
        if cuadros:
            os.makedirs(carpeta, exist_ok=True); rutas = []
            for t in sorted(cuadros):
                r = os.path.join(carpeta, 'c_%s.jpg' % ('%06.3f' % t).replace('.', '_')); cv2.imwrite(r, cuadro(int(round(t * FPS))), [cv2.IMWRITE_JPEG_QUALITY, calidad]); rutas.append(r)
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
        print('filmado rc=%d en %.0f s · %d cuadros distintos' % (rc, time.time() - t0, memo['n']))


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6))))
    elif sys.argv[1] == 'serie':
        t0, t1 = float(sys.argv[2]), float(sys.argv[3]); paso = float(os.environ.get('CADA', 1 / 12.0))
        ts = [round(t0 + paso * i, 4) for i in range(int((t1 - t0) / paso + 1.001))]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[4] if len(sys.argv) > 4 else 's')), alto=int(os.environ.get('ALTO', 480)), por_fila=int(os.environ.get('FILA', 8))))
    elif sys.argv[1] == 'portada':
        r = filma(html, cuadros=[0.9], carpeta=os.path.join(AQUI, 'rev'), calidad=97)[0]
        im = cv2.imread(r); b, g, rr = [im[:, :, i].astype(int) for i in range(3)]
        print('portada · diferencia máxima entre canales antes de pasar a gris: %d niveles' % max(abs(b - g).max(), abs(g - rr).max(), abs(b - rr).max()))
        gris = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)                      # sin color, garantizado
        cv2.imwrite(os.path.join(AQUI, 'portada 9x16.jpg'), gris, [cv2.IMWRITE_JPEG_QUALITY, 95])
        cv2.imwrite(os.path.join(AQUI, 'portada 4x5.jpg'), gris[285:1635], [cv2.IMWRITE_JPEG_QUALITY, 95])
        print('portada 9x16.jpg', gris.shape, '· portada 4x5.jpg', gris[285:1635].shape)
    elif sys.argv[1] == 'mide':
        filma(html, mide=True)
    else:
        os.makedirs(os.path.join(AQUI, 'maestro'), exist_ok=True)
        maestro = os.path.join(AQUI, 'maestro', 'maestro_916_crf14.mp4')                 # se filma una vez; de aquí salen las dos entregas
        filma(html, maestro)
        cod = ['-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart']
        for nombre, extra in (('PUNTA DE LANZA - De TinyERP a Odoo - reel 9x16.mp4', ['-crf', '20']), ('PUNTA DE LANZA - De TinyERP a Odoo - feed 4x5.mp4', ['-vf', 'crop=1080:1350:0:285', '-crf', '21'])):
            tmp = os.path.join(AQUI, 'x.tmp.mp4')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', maestro] + extra + ['-c:v', 'libx264', '-preset', 'slow'] + cod + [tmp], check=True)
            os.replace(tmp, os.path.join(AQUI, nombre)); print('listo', nombre)
