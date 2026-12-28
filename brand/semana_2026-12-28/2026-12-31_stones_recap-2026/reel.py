"""«Así construimos el 2026» · reel en PAPEL RECORTADO (STONES · Recap 2026) · 32 s · 1080×1920 · 30 fps · mudo.
Una obra de papel: cada cifra del año es un piso que una grúa de papel trae colgado y asienta. La cámara sube con el edificio
(multiplano: sol, ciudad lejana, nubes, ciudad cercana, obra). Los objetos se animan «a doses» (12 poses por segundo); la cámara es continua.

GUION
  0.00–2.90  TERRENO. Cimientos de jade ya puestos; cae el zócalo, sube el mástil y se arma la grúa.  «Así construimos / el 2026.»
  2.90–5.75  PISO 1. Llega colgado y se asienta; se encienden las ventanas y gira el reloj.  «5,444 horas / con clientes.» · «680 jornadas»
  5.75–9.75  PISO 2. 52 casillas (semanas) se llenan una por una.  «265 días / de trabajo.» · «52 de 52 semanas»
  9.75–13.45 PISO 3. Suben cinco barras L M M J V (17, 25, 21, 21, 16 %); la del martes en hoja de oro.  «Día favorito: / martes.»
  13.45–18.75 PISO 4. Cinco letreros entran uno por uno.  «Lo que más sonó»
  18.75–23.30 PISO 5. 55 ventanas se encienden; 30 pasan a oro.  «55 empresas.» · «30 nuevas» · «94 proyectos» · «47 en Go-Live»
  23.30–26.60 PISO 6. Caen 14 marcadores de oro.  «14 estados.»
  26.60–32.00 AZOTEA. La grúa clava el asta, se despliega la bandera «2027», la grúa se guarda y la cámara se abre.
              «Gracias / por este 2026.» · «¡Feliz 2027!» · tarjeta: STONES · STONES BUSINESS GROUP · www.stones.mx

  python3 reel.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel.py film                             video 9:16 y 4:5
"""
import os, sys, math, json, random, subprocess, time
import numpy as np, cv2
from PIL import ImageFont
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 32.0
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
MAR, MAR2, J1, J2, J3, J4, J5 = '#EFEBDF', '#FBF8F0', '#0B4D39', '#0E6A4E', '#0A5842', '#05382A', '#032319'
JA, JB, AG, AG2, ORO = '#0F7355', '#12805E', '#1DB888', '#57D3AB', 'url(#oro)'

# ---------- el mundo ----------
G = 1340                                                       # nivel del suelo
XA, XB, PB = 336, 944, G + 176                                 # la excavación con los cimientos
BX0, BW = 380, 520; BX1, BXC = BX0 + BW, BX0 + BW // 2         # el edificio
HS = [190, 190, 262, 300, 190, 176]                            # alto de cada piso
TOP, _y = [], G - 26
for _h in HS:
    _y -= _h; TOP.append(_y)
BOT = [TOP[i] + HS[i] for i in range(6)]
POLE = 250; FTOP = TOP[5] - POLE                               # el asta de la bandera
MX, RT = 985, 345                                              # eje del mástil y radio del carro
JALT, TRY, SLH, LEN0 = 470, 28, 46, 66                         # la pluma va 470 arriba del piso que coloca
LEN1 = JALT - TRY - SLH
JY = TOP[0] - JALT
TOPL = TOP + [FTOP - 17]                                       # tope de cada carga (seis pisos y el asta)
CRY = [t - TOP[0] for t in TOPL]                               # cuánto ha trepado la grúa para cada carga

# ---------- los tiempos ----------
TG = [2.9, 6.3, 10.3, 14.0, 19.3, 23.85, 27.15]                # arranca el giro de la pluma con cada carga
LAND = [t + .92 for t in TG]                                   # la carga se asienta
SALE = [TG[k + 1] - .55 for k in range(6)]                     # la cámara deja el piso k y sube al siguiente
T = dict(zoc=.17, mast=.25, pluma=1.5, apice=1.67, contra=1.83, cab=2.0, carro=2.08, va=2.33,
         abre0=28.75, abre1=29.7, guarda=28.85, feliz=29.45, cartela=29.9, confeti=29.3)
PCT = [17, 25, 21, 21, 16]
TEMAS = ['Desarrollos a la medida', 'Ventas y cotizaciones', 'Facturación y CFDI', 'Reportes y tableros', 'Inventario']
ANIM = []
_F = {}


def ancho(s, size, peso='Medium'):
    f = _F.setdefault((size, peso), ImageFont.truetype(ASS + 'Poppins-%s.ttf' % peso, size))
    return f.getlength(s)


def an(id, t, tipo='cae', ox=0.0, oy=0.0, **k):
    ANIM.append(dict(id=id, t=round(t, 4), tipo=tipo, ox=ox, oy=oy, **k))


capa = lambda cuerpo, dx=5, dy=9, bl=8, op=.42, corte='corte2': '<g style="filter:drop-shadow(%dpx %dpx %dpx rgba(0,12,8,%.2f))"><g filter="url(#%s)">%s</g></g>' % (dx, dy, bl, op, corte, cuerpo)
rect = lambda x, y, w, h, f, rx=0, ex='': '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" %s/>' % (x, y, w, h, rx, f, ex)
oculto = lambda id, cuerpo: '<g id="%s" style="visibility:hidden">%s</g>' % (id, cuerpo)
ondas = lambda y, a: 'M-900 %d ' % y + ' '.join('q40 %d 80 0' % (a if i % 2 else -a) for i in range(36))
piso = lambda k, cuerpo: '<g id="piso%d" style="visibility:hidden"><g id="piso%d_in">%s</g></g>' % (k, k, cuerpo)
base = lambda k, color: capa(rect(BX0, TOP[k] + 6, BW, HS[k] - 6, color), 8, 12, 12, .5)
losa = lambda k, vuelo=16: capa(rect(BX0 - vuelo, TOP[k], BW + 2 * vuelo, 14, MAR2), 2, 4, 3, .32)


def perfil(y0, alto, paso, seed):
    """Silueta de ciudad: el borde rasgado arriba y, debajo, un relleno liso que nunca deja ver el fondo."""
    r = random.Random(seed); x = -900; d = 'M-900 %d' % (y0 + 260)
    while x < 2000:
        a = y0 - r.randint(0, alto); w = r.randint(paso, paso * 2)
        d += ' L%d %d L%d %d' % (x, a, x + w, a); x += w
    return d + ' L2000 %d Z' % (y0 + 260)


def nube(x, y, w, color):
    h = w * .26
    c = rect(x, y, w, h, color, h / 2) + '<circle cx="%.0f" cy="%.0f" r="%.0f" fill="%s"/><circle cx="%.0f" cy="%.0f" r="%.0f" fill="%s"/>' % (
        x + w * .32, y + h * .2, h * .62, color, x + w * .6, y, h * .84, color)
    return capa(c, 4, 8, 9, .3, 'corte')


# ---------- los seis pisos ----------
def piso1():
    """5,444 horas: un reloj de hoja de oro y cuatro ventanas que se encienden."""
    k = 0; t = TOP[k]; o = [base(k, MAR)]
    wy, wh, xs = t + 42, 112, (404, 484, 732, 812)
    o.append('<g filter="url(#corte2)">%s</g>' % ''.join(rect(x, wy, 64, wh, J1, 2) for x in xs))
    for i, x in enumerate(xs):
        o.append(oculto('v1_%d' % i, '<g filter="url(#corte2)">%s%s</g>' % (rect(x + 5, wy + 5, 54, wh - 10, AG, 2), rect(x + 5, wy + 5, 54, 24, AG2, 2))))
        an('v1_%d' % i, LAND[0] + .13 + .17 * i, 'sello', x + 32, wy + wh / 2)
    cx, cy = BXC, t + 100
    ticks = ''.join('<rect x="%.1f" y="%.1f" width="4" height="%d" fill="%s" transform="rotate(%d %d %d)"/>' % (cx - 2, cy - 52, 12 if a % 90 == 0 else 7, J1, a, cx, cy) for a in range(0, 360, 30))
    o.append(capa('<circle cx="%d" cy="%d" r="70" fill="url(#oro)"/>' % (cx, cy), 4, 6, 6, .45))
    o.append('<g filter="url(#corte2)"><circle cx="%d" cy="%d" r="57" fill="%s"/></g>%s' % (cx, cy, MAR2, ticks))
    o.append('<g id="hh">%s</g><g id="hm">%s</g><circle cx="%d" cy="%d" r="7" fill="url(#oro)"/>' % (rect(cx - 4, cy - 30, 8, 36, J1, 4), rect(cx - 3, cy - 47, 6, 54, J1, 3), cx, cy))
    o.append(losa(k))
    return piso(k, ''.join(o))


def piso2():
    """52 de 52 semanas: cuatro filas de trece casillas que se llenan una por una."""
    k = 1; t = TOP[k]; o = [base(k, JB)]
    x0, y0 = 398, t + 35
    o.append('<g filter="url(#corte2)">%s</g>' % ''.join(rect(x0 + 38 * c, y0 + 36 * r, 28, 26, J4, 2) for r in range(4) for c in range(13)))
    luz = []
    for i in range(52):
        r, c = divmod(i, 13); x, y = x0 + 38 * c, y0 + 36 * r
        luz.append('<rect id="s%d" x="%d" y="%d" width="28" height="26" rx="2" fill="%s" style="visibility:hidden"/>' % (i, x, y, MAR2))
        an('s%d' % i, LAND[1] + .11 + .029 * i, 'sello', x + 14, y + 13)
    o.append('<g style="filter:drop-shadow(2px 3px 2px rgba(0,12,8,.45))"><g filter="url(#corte2)">%s</g></g>' % ''.join(luz))
    o.append(losa(k))
    return piso(k, ''.join(o))


def piso3():
    """Día favorito: cinco barras L M M J V proporcionales a 17, 25, 21, 21 y 16 %; la del martes, en hoja de oro."""
    k = 2; t, b = TOP[k], BOT[k]; o = [base(k, MAR)]
    ox0, ox1, oy0, oy1 = 420, 860, t + 26, b - 50
    o.append('<g filter="url(#corte2)">%s</g>' % rect(ox0, oy0, ox1 - ox0, oy1 - oy0, J1, 2))
    o.append('<clipPath id="cv3"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath>' % (ox0, oy0 - 6, ox1 - ox0, oy1 - oy0 + 6))
    bars = []
    for i, p in enumerate(PCT):
        x, h = 442 + 84 * i, p * 5.6
        bars.append('<g id="bar%d" style="visibility:hidden">%s</g>' % (i, capa(rect(x, oy1 - h, 60, h + 40, ORO if i == 1 else MAR2, 3), 3, 4, 4, .5)))
        an('bar%d' % i, LAND[2] + .11 + .17 * i, 'sube', dy=h + 46, d=.42)
        o.append('<text x="%d" y="%d" class="bl" text-anchor="middle">%s</text>' % (x + 30, b - 15, 'LMMJV'[i]))
    o.append('<g clip-path="url(#cv3)">%s</g>' % ''.join(bars))
    o.append('<g filter="url(#corte2)">%s</g>' % rect(BX0 + 14, oy1, BW - 28, 5, MAR2))                          # el antepecho tapa el pie de las barras
    xm, ym = 442 + 84 + 30, oy1 - PCT[1] * 5.6
    o.append(oculto('p25', capa(rect(xm - 40, ym - 44, 80, 34, MAR2, 2) + '<path d="M%d %d l8 9 l8 -9 Z" fill="%s"/>' % (xm - 8, ym - 11, MAR2), 3, 4, 4, .5)
                    + '<text x="%d" y="%d" class="pc" text-anchor="middle">25 %%</text>' % (xm, ym - 19)))
    an('p25', LAND[2] + 1.2, 'cae', xm, ym - 10, alto=40, giro=-8)
    o.append(losa(k))
    return piso(k, ''.join(o))


def piso4():
    """Lo que más sonó: cinco letreros de papel que entran uno por uno."""
    k = 3; t, b = TOP[k], BOT[k]; o = [base(k, JA)]
    ox0, ox1, oy0, oy1 = 404, 876, t + 24, b - 14
    o.append('<g filter="url(#corte2)">%s</g>' % rect(ox0, oy0, ox1 - ox0, oy1 - oy0, J5, 2))
    o.append('<clipPath id="cv4"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath>' % (ox0, oy0, ox1 - ox0, oy1 - oy0))
    le = []
    for i, s in enumerate(TEMAS):
        y = oy0 + 9 + 50 * i
        le.append('<g id="le%d" style="visibility:hidden">%s<text x="468" y="%d" class="tg">%s</text></g>' % (
            i, capa(rect(414, y, 452, 42, MAR, 2) + rect(414, y, 40, 42, ORO, 2), 3, 4, 4, .5), y + 30, s))
        an('le%d' % i, LAND[3] + .25 + .6 * i, 'lado', dx=-540 if i % 2 == 0 else 540, d=.38)
    o.append('<g clip-path="url(#cv4)">%s</g>' % ''.join(le))
    o.append(losa(k))
    return piso(k, ''.join(o))


def piso5():
    """55 empresas: 55 ventanas; 30 de ellas (las nuevas) pasan a hoja de oro."""
    k = 4; t = TOP[k]; o = [base(k, MAR)]
    x0, y0 = 415, t + 28
    pos = [(x0 + 42 * c, y0 + 31 * r) for r in range(5) for c in range(11)]
    o.append('<g filter="url(#corte2)">%s</g>' % ''.join(rect(x, y, 30, 22, J1, 2) for x, y in pos))
    r = random.Random(55); orden = list(range(55)); r.shuffle(orden)
    oro = sorted(r.sample(range(55), 30))
    luz = [None] * 55
    for j, i in enumerate(orden):
        x, y = pos[i]
        luz[i] = '<rect id="w5_%d" x="%d" y="%d" width="24" height="16" rx="1.5" fill="%s" style="visibility:hidden"/>' % (i, x + 3, y + 3, AG)
        an('w5_%d' % i, LAND[4] + .11 + .0125 * j, 'sello', x + 15, y + 11)
    o.append('<g filter="url(#corte2)">%s</g>' % ''.join(luz))
    oz = []
    for j, i in enumerate(oro):
        x, y = pos[i]
        oz.append('<rect id="o5_%d" x="%d" y="%d" width="30" height="22" rx="2" fill="url(#oro)" style="visibility:hidden"/>' % (j, x, y))
        an('o5_%d' % j, LAND[4] + .61 + .014 * j, 'sello', x + 15, y + 11)
    o.append('<g style="filter:drop-shadow(2px 3px 2px rgba(0,12,8,.45))"><g filter="url(#corte2)">%s</g></g>' % ''.join(oz))
    o.append(losa(k))
    return piso(k, ''.join(o)), [pos[i] for i in oro]


def piso6():
    """14 estados: catorce marcadores de hoja de oro. Encima, la losa de la azotea."""
    k = 5; t = TOP[k]; o = [base(k, JB)]
    o.append('<g filter="url(#corte2)">%s</g>' % rect(404, t + 34, 472, 116, J5, 2))
    o.append('<g filter="url(#corte2)">%s</g>' % rect(416, t + 136, 448, 6, MAR2, 2))
    tip = t + 134
    for i in range(14):
        cx = 432 + 32 * i
        pin = '<path d="M%d %d L%d %d A11.5 11.5 0 1 1 %d %d Z" fill="url(#oro)"/><circle cx="%d" cy="%d" r="4.2" fill="%s"/>' % (cx, tip, cx - 9.5, tip - 25, cx + 9.5, tip - 25, cx, tip - 31, J1)
        o.append(oculto('pin%d' % i, capa(pin, 2, 3, 3, .5)))
        an('pin%d' % i, LAND[5] + .13 + .083 * i, 'cae', cx, tip, alto=74, giro=-12 if i % 2 else 12, d=.3)
    o.append(capa(rect(BX0 - 30, t, BW + 60, 16, MAR2) + rect(BX0 - 30, t - 24, 26, 26, MAR2) + rect(BX1 + 4, t - 24, 26, 26, MAR2), 3, 5, 4, .35))
    return piso(k, ''.join(o))


def asta():
    """La última carga: el asta; ya clavada, se despliega la bandera «2027»."""
    x, y0 = BXC, FTOP
    o = [capa(rect(x - 4.5, y0, 9, POLE + 8, MAR2, 2), 3, 5, 5, .5) + capa('<circle cx="%d" cy="%d" r="10" fill="url(#oro)"/>' % (x, y0 - 8), 2, 3, 3, .5)]
    band = capa('<path d="M%d %d H%d l-30 55 l30 55 H%d Z" fill="%s"/>' % (x + 4, y0 + 6, x + 222, x + 4, MAR2), 4, 6, 6, .45)
    band += '<text x="%d" y="%d" class="fl" text-anchor="middle">2027</text>' % (x + 96, y0 + 85)
    o.append('<g id="band" style="visibility:hidden">%s</g>' % band)
    o.append(oculto('zoc', capa(rect(x - 24, TOP[5] - 11, 48, 13, MAR2, 2), 2, 3, 3, .4)))
    return '<g id="asta" style="visibility:hidden"><g id="asta_in">%s</g></g>' % ''.join(o)


def grua():
    """Mástil de celosía que sale de detrás del suelo; pluma, contrapluma, ápice con tirantes de oro, cabina y carro."""
    y0, tramo = JY - 34, 530
    m = []
    for i in range(4):
        ya = y0 + i * tramo
        zig = 'M' + ' L'.join('%d %d' % (MX + (-21 if j % 2 == 0 else 21), ya + j * 38) for j in range(tramo // 38 + 2))
        m.append(capa(rect(MX - 26, ya, 9, tramo + 4, MAR) + rect(MX + 17, ya, 9, tramo + 4, MAR)
                      + '<path d="%s" stroke="%s" stroke-width="6" fill="none" stroke-linejoin="round"/>' % (zig, MAR), 5, 8, 8, .42))
    xa, xb = MX - 660, MX + 172
    zig = 'M' + ' L'.join('%d %d' % (xa + 12 + j * 34, JY - 12 + (24 if j % 2 else 0)) for j in range(int((xb - xa - 24) / 34) + 1))
    pluma = capa(rect(xa, JY - 16, xb - xa, 8, MAR) + rect(xa, JY + 8, xb - xa, 8, MAR) + '<path d="%s" stroke="%s" stroke-width="5" fill="none" stroke-linejoin="round"/>' % (zig, MAR)
                 + '<path d="M%d %d l-22 16 l22 16 Z" fill="%s"/>' % (xa, JY - 16, MAR), 5, 8, 8, .42)
    apice = ('<path d="M%d %d L%d %d M%d %d L%d %d" stroke="#C9A53F" stroke-width="3.5" fill="none"/>' % (MX, JY - 74, MX - 430, JY - 15, MX, JY - 74, MX + 150, JY - 15)
             + capa('<path d="M%d %d L%d %d L%d %d Z" fill="%s"/>' % (MX - 24, JY - 14, MX, JY - 82, MX + 24, JY - 14, MAR), 3, 5, 5, .4))
    contra = capa(rect(MX + 92, JY + 16, 32, 56, ORO, 2) + rect(MX + 130, JY + 16, 32, 56, ORO, 2), 4, 6, 6, .45)
    cab = capa(rect(MX - 88, JY + 18, 56, 46, MAR2, 3) + rect(MX - 80, JY + 25, 28, 22, J1, 2), 4, 6, 6, .45)
    carro = capa(rect(MX - RT - 26, JY + 15, 52, 13, ORO, 2) + '<circle cx="%d" cy="%d" r="5" fill="%s"/><circle cx="%d" cy="%d" r="5" fill="%s"/>' % (MX - RT - 16, JY + 15, MAR2, MX - RT + 16, JY + 15, MAR2), 2, 4, 4, .45)
    top = ''
    for id, tt, cuerpo, ox, oy, alto in (('g_pluma', T['pluma'], pluma, MX, JY, 70), ('g_apice', T['apice'], apice, MX, JY - 14, 50),
                                         ('g_contra', T['contra'], contra, MX + 127, JY + 16, 50), ('g_cab', T['cab'], cab, MX - 60, JY + 18, 46), ('g_carro', T['carro'], carro, MX - RT, JY + 15, 40)):
        top += oculto(id, cuerpo); an(id, tt, 'cae', ox, oy, alto=alto, giro=-4)
    return '<g id="grua">%s<g id="gtop">%s</g></g>' % (''.join(m), top)


def gancho():
    c = ('<line id="cable" x1="0" y1="0" x2="0" y2="%d" stroke="#C9A53F" stroke-width="4"/>'
         '<polyline id="eslinga" points="0,0 0,0 0,0" stroke="#C9A53F" stroke-width="4" fill="none" stroke-linejoin="round" style="visibility:hidden"/>'
         '<g id="bloque">%s</g>') % (LEN0, capa(rect(-12, -14, 24, 22, ORO, 3) + '<path d="M0 8 v8 a7 7 0 1 1 -7 -4" stroke="#C9A53F" stroke-width="4" fill="none" stroke-linecap="round"/>', 2, 3, 3, .45))
    return '<g id="gancho" style="visibility:hidden">%s</g>' % c


def mundo():
    o = [grua()]
    o.append(rect(XA - 30, G + 2, XB - XA + 60, PB - G + 70, J5))                                    # el hoyo
    # ---------- los cimientos de jade, ya puestos ----------
    hx0, hw = XA + 14, XB - XA - 28
    for k in range(5):
        y = PB - 8 - 32 * (k + 1)
        o.append(capa(rect(hx0, y, hw, 28, JA if k % 2 == 0 else JB, 1.5) + rect(hx0 if k % 2 == 0 else hx0 + hw - 46, y, 46, 28, ORO, 1.5), 3, 4, 4, .5))
    o.append(oculto('zocalo', capa(rect(BX0 - 26, G - 26, BW + 52, 34, '#149068', 2) + rect(BX0 - 26, G - 26, BW + 52, 7, ORO, 2), 5, 8, 8, .5)))
    an('zocalo', T['zoc'], 'cae', BXC, G - 10, alto=90, giro=-3, d=.38)
    p5, oros = piso5()
    o += [piso1(), piso2(), piso3(), piso4(), p5, piso6(), asta(), gancho()]
    # ---------- polvo de papel al asentar cada carga ----------
    r = random.Random(3); PV = []
    for k in range(7):
        yb = BOT[k] if k < 6 else TOP[5]
        for j in range(6):
            lado = -1 if j < 3 else 1
            x = (BX0 - 2 if lado < 0 else BX1 + 2) if k < 6 else BXC + lado * 10
            a = r.randint(6, 11); id = 'pv%d_%d' % (k, j)
            o.append('<path id="%s" d="M%d %d l%d %d l%d %d Z" fill="%s" style="visibility:hidden"/>' % (id, x - a, yb - 2, a, -a - 4, a + 6, a - 2, MAR2))
            PV.append(dict(id=id, k=k, ox=x, oy=yb - 4, dx=lado * r.randint(26, 86) * (1 if k < 6 else .6), dy=-r.randint(8, 46), r=lado * r.randint(60, 220), d=.34 + .04 * (j % 3)))
    # ---------- la tapa del suelo y el suelo ----------
    o.append('<clipPath id="noch"><path clip-rule="evenodd" d="M-900 -3000 H2000 V2700 H-900 Z M%d %d H%d V%d H%d Z"/></clipPath>' % (XA, G - 80, XB, G + 16, XA))
    o.append(capa('<g clip-path="url(#noch)"><path fill-rule="evenodd" d="%s L2000 2600 L-900 2600 Z M%d %d H%d V%d H%d Z" fill="%s"/></g>' % (ondas(G + 4, 5), XA, G + 12, XB, PB, XA, J4), 0, -6, 9, .5, 'corte'))
    o.append('<g filter="url(#corte)"><path d="%s" fill="none" stroke="#DCD6C4" stroke-width="3.5" opacity=".5" stroke-dasharray="%d 6000"/></g>' % (ondas(G + 4, 5), XA + 916))
    for yy, a, f in ((G + 320, 9, '#063526'), (G + 430, 12, '#042A1F'), (G + 525, 8, '#03201A')):
        o.append(capa('<path d="%s L2000 2600 L-900 2600 Z" fill="%s"/>' % (ondas(yy, a), f), 0, -7, 10, .5, 'corte'))
    return ''.join(o), PV, oros


def fijo():
    """Lo que va pegado a la pantalla: rótulos de papel bajo el titular, confeti y la tarjeta final."""
    o, y2, y1 = [], 548, 452

    def sub(id, x, y, s, size=44, tab=46, alto=72):
        w = tab + 18 + ancho(s, size) + 24
        o.append(oculto(id, capa(rect(x, y, w, alto, MAR, 2) + rect(x, y, tab, alto, ORO, 2), 4, 6, 6, .42)
                        + '<text x="%.1f" y="%d" class="st" style="font-size:%dpx">%s</text>' % (x + tab + 18, y + alto / 2 + size * .35, size, s)))
        return w
    sub('sg1', 100, y2, '680 jornadas'); an('sg1', LAND[0] + .78, 'cae', 124, y2 + 36, fuera=SALE[0], giro=-5)
    sub('sg2', 100, y2, '52 de 52 semanas'); an('sg2', LAND[1] + .78, 'cae', 124, y2 + 36, fuera=SALE[1], giro=-5)
    for i, s in enumerate(('30 nuevas', '94 proyectos', '47 en Go-Live')):
        y = y1 + 84 * i
        sub('sg5%d' % i, 100, y, s); an('sg5%d' % i, LAND[4] + .53 + .55 * i, 'cae', 124, y + 36, fuera=SALE[4] + .03 * i, giro=-5)
    # confeti de papel (solo del lado del edificio: nunca detrás de la letra)
    r = random.Random(27); CF = []; atras = []
    for i in range(46):
        cx = r.randint(668, 1066); w, h = r.randint(12, 22), r.randint(7, 13)
        pz = '<rect id="cf%d" x="%d" y="%d" width="%d" height="%d" rx="1" fill="%s" style="visibility:hidden"/>' % (i, cx - w / 2, -h / 2, w, h, r.choice((ORO, ORO, MAR2, AG2)))
        dx = r.randint(-70, 70)
        (atras if 760 < cx < 980 or 760 < cx + dx < 980 else o).append(pz)
        CF.append(dict(id='cf%d' % i, x=cx, t=round(T['confeti'] + r.uniform(0, 1.7), 3), d=round(r.uniform(1.4, 2.2), 2), r0=r.randint(-90, 90), r1=r.randint(240, 720) * r.choice((-1, 1)), dx=dx, y1=1550 + r.randint(0, 26)))
    # tarjeta final
    cx, cy, cw, ch = 100, 936, 500, 292
    c = capa(rect(cx, cy, cw, ch, J2, 4) + rect(cx, cy, cw, 11, ORO, 2), 6, 10, 10, .5)
    c += '<image href="file://%slogo_white.png" x="%d" y="%d" width="262"/>' % (ASS, cx + 30, cy + 46)
    c += '<text x="%d" y="%d" class="cv">STONES BUSINESS GROUP</text>' % (cx + 30, cy + 170)
    c += '<path d="M%d %d H%d" stroke="%s" stroke-width="1.5" opacity=".45"/><text x="%d" y="%d" class="cu">www.stones.mx</text>' % (cx + 30, cy + 204, cx + cw - 30, MAR, cx + 30, cy + 252)
    o.append(oculto('cartela', c)); an('cartela', T['cartela'], 'cae', cx + 30, cy + 20, alto=70, giro=-4, d=.42)
    return ''.join(o), CF, ''.join(atras)


def camaras():
    """Encuadres: cerca (cimientos) → medio (llega el piso) → detalle (lo que cuenta el piso) → … → abierto (el edificio entero)."""
    M = lambda k: TOPL[k] - 180
    K = [(0, 690, 1105, 1.42, 'none'), (.75, 690, 1096, 1.46, 'sine.inOut'), (1.5, 590, M(0), 1.0, 'power2.inOut')]
    DS = [1.42, 1.45, 1.5, 1.4, 1.3, 1.5]
    PAN = [(0, 0), (-22, 0), (0, 0), (0, -8), (-16, 0), (-30, 0)]                       # el detalle no es una toma fija: recorre el piso
    FIN = [(0, -4), (24, 0), (0, -4), (0, 14), (18, -3), (30, 0)]
    for k in range(6):
        c, s = (TOP[k] + BOT[k]) / 2.0, DS[k]
        K.append((LAND[k] + .1, 590, M(k) - 5, 1.012, 'none'))
        K.append((LAND[k] + .95, 640 + PAN[k][0], c - 190 / s + PAN[k][1], s, 'power2.inOut'))
        K.append((SALE[k], 640 + FIN[k][0], c - 190 / s + FIN[k][1], s + .045, 'none'))
        K.append((SALE[k] + .75, 590, M(k + 1), 1.0, 'power2.inOut'))
    K += [(T['abre0'], 590, M(6) - 5, 1.012, 'none'), (T['abre1'], 207, 340, .6, 'power2.inOut'), (DUR, 207, 335, .618, 'none')]
    S = [(0, 880, 1045, 1.08, 'none'), (1.5, 820, 930, 1.0, 'power2.inOut'), (SALE[5], 820, 922, 1.0, 'none'), (SALE[5] + .75, 720, 1120, 1.0, 'power2.inOut'),
         (T['abre0'], 720, 1117, 1.0, 'none'), (T['abre1'], 866, 700, .84, 'power2.inOut'), (DUR, 866, 692, .85, 'none')]
    return K, S


def pagina():
    svg, PV, oros = mundo()
    fij, CF, atras = fijo()
    CAMK, SUNK = camaras()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0B4D39}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif}
svg{position:absolute;left:0;top:0}
svg text{font-family:Poppins;font-weight:500}
.bl{font-size:26px;fill:#0B4D39;letter-spacing:.02em}.pc{font-size:23px;fill:#0B4D39}
.tg{font-size:24px;letter-spacing:.1em;text-transform:uppercase;fill:#0B4D39}
.st{fill:#0B4D39;letter-spacing:-.005em}
.fl{font-size:66px;fill:#0B4D39;letter-spacing:.01em}
.cv{font-size:30px;letter-spacing:.06em;fill:#FBF8F0}.cu{font-size:33px;letter-spacing:.03em;fill:#FBF8F0;font-weight:400}
.tit{position:absolute;left:100px;font-weight:500;font-size:86px;line-height:1.13;letter-spacing:-.03em;color:#F3EFE4;filter:drop-shadow(4px 7px 5px rgba(0,12,8,.5))}
.tit.a{font-size:80px}.tit.b{font-size:78px;line-height:1.14}
.tit .w{display:inline-block;visibility:hidden;white-space:pre}
.tit .oro{background:linear-gradient(135deg,#F2DC92 0%,#D5B84F 30%,#B08C2E 52%,#E8CF78 74%,#C9A53F 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
'''
    defs = ('<linearGradient id="oro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F2DC92"/><stop offset=".28" stop-color="#D5B84F"/><stop offset=".5" stop-color="#B08C2E"/><stop offset=".72" stop-color="#E8CF78"/><stop offset="1" stop-color="#A9872C"/></linearGradient>'
            '<radialGradient id="fondo" cx=".45" cy=".4" r=".85"><stop offset="0" stop-color="#126B50"/><stop offset=".55" stop-color="#0B4D39"/><stop offset="1" stop-color="#062C21"/></radialGradient>'
            '<filter id="corte" x="-6%" y="-6%" width="112%" height="112%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="8"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>'
            '<filter id="corte2" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="4.5"/></filter>'
            '<filter id="fibra" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9 .35" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .32 -.06"/></filter>'
            '<filter id="mota" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .2 -.05"/></filter>')
    sol = capa('<circle cx="0" cy="0" r="204" fill="url(#oro)"/>', 4, 8, 10, .35, 'corte')
    lejos = capa('<path d="%s" fill="%s"/>' % (perfil(1150, 150, 46, 4), J2), 4, 7, 9, .38, 'corte') + rect(-900, 1380, 2900, 2400, J2)
    cerca = capa('<path d="%s" fill="%s"/>' % (perfil(1250, 90, 60, 9), J3), 5, 9, 10, .45, 'corte') + rect(-900, 1480, 2900, 2400, J3)
    nub_a = ''.join('<g class="nube" data-v="%d">%s</g>' % (v, nube(x, y, w, c)) for x, y, w, c, v in NUBES_A)
    nub_b = ''.join('<g class="nube" data-v="%d">%s</g>' % (v, nube(x, y, w, c)) for x, y, w, c, v in NUBES_B)

    def tit(id, cls, top, lineas):
        h = []
        for ln in lineas:
            h.append(' '.join('<span class="w%s">%s</span>' % (' oro' if p.startswith('*') else '', p.lstrip('*')) for p in ln.split(' ')))
        return '<div class="tit %s" id="%s" style="top:%dpx">%s</div>' % (cls, id, top, '<br>'.join(h))
    titulos = (tit('t1', 'a', 326, ['Así construimos', 'el *2026.'])
               + tit('t2', '', 326, ['*5,444 horas', 'con clientes.'])
               + tit('t3', '', 326, ['*265 días', 'de trabajo.'])
               + tit('t4', '', 326, ['Día favorito:', '*martes.'])
               + tit('t5', 'b', 326, ['Lo que más sonó'])
               + tit('t6', '', 326, ['*55 empresas.'])
               + tit('t7', '', 326, ['*14 estados.'])
               + tit('t8', 'b', 326, ['Gracias', 'por este 2026.', '*¡Feliz *2027!']))
    js = JS
    for a, b in (('__ANIM__', json.dumps(ANIM)), ('__T__', json.dumps(T)), ('__TG__', json.dumps(TG)), ('__LAND__', json.dumps(LAND)), ('__SALE__', json.dumps(SALE)), ('__CRY__', json.dumps(CRY)),
                 ('__LD__', json.dumps([dict(id='piso%d' % k, x=BXC, top=TOP[k], bot=BOT[k], hw=214, att=1) for k in range(6)] + [dict(id='asta', x=BXC, top=FTOP - 17, bot=TOP[5] + 8, hw=0, att=1)])),
                 ('__PV__', json.dumps(PV)), ('__CF__', json.dumps(CF)), ('__CAMK__', json.dumps(CAMK)), ('__SUNK__', json.dumps(SUNK)), ('__OROS__', json.dumps(oros)),
                 ('__MX__', str(MX)), ('__RT__', str(RT)), ('__JY__', str(JY)), ('__TRY__', str(TRY)), ('__SLH__', str(SLH)), ('__LEN0__', str(LEN0)), ('__LEN1__', str(LEN1)),
                 ('__DUR__', '%.3f' % DUR), ('__RELOJ__', '%d %d' % (BXC, TOP[0] + 100)), ('__BAND__', '%d %d' % (BXC + 4, FTOP + 61)), ('__BXC__', str(BXC)), ('__ROOF__', str(TOP[5])),
                 ('__BARM__', '%d %d' % (442 + 84 + 30, BOT[2] - 50)), ('__Y05__', str(TOP[4] + 28))):
        js = js.replace(a, b)
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + defs + '</defs><rect width="1080" height="1920" fill="url(#fondo)"/>'
         '<g id="sol">' + sol + '</g>'
         '<g class="capa" data-dx=".3" data-dy=".3" data-ds=".45">' + nub_a + '</g>'
         '<g class="capa" data-dx=".5" data-dy=".35" data-ds=".55">' + lejos + '</g>'
         '<g class="capa" data-dx=".6" data-dy=".5" data-ds=".65">' + nub_b + '</g>'
         '<g class="capa" data-dx=".75" data-dy=".6" data-ds=".78">' + cerca + '</g>'
         '<g>' + atras + '</g>'
         '<g class="capa" data-dx="1" data-dy="1" data-ds="1">' + svg + '</g>'
         + fij + '</svg>'
         + titulos +
         '<svg width="1080" height="1920" style="pointer-events:none"><defs>' + defs + '</defs><rect width="1080" height="1920" filter="url(#fibra)" style="mix-blend-mode:multiply"/>'
         '<rect width="1080" height="1920" filter="url(#mota)" style="mix-blend-mode:soft-light"/></svg>'
         '<script>' + open(GSAP).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'papel.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


# nubes de papel: (x, y, ancho, color, deriva en px a lo largo del reel) en las coordenadas de su capa
NUBES_A = [(830, 150, 230, '#11775A', 25), (-270, 860, 260, '#11775A', 240)]
NUBES_B = [(840, 420, 300, '#16835F', 40), (870, -40, 260, '#16835F', 30), (-300, 800, 340, '#16835F', 260), (900, -420, 280, '#16835F', 30)]

JS = r'''
const CAM={x:690,y:1105,s:1.42}, OBJ={sh:0,nx:0}, SUN={x:880,y:1045,s:1.08};
const MX=__MX__, RT=__RT__, JY=__JY__, TRY=__TRY__, SLH=__SLH__, LEN0=__LEN0__, LEN1=__LEN1__;
const CR={y:770,sx:1,len:LEN0,sw:0,sl:0,hw:214};
const A=__ANIM__, T=__T__, TG=__TG__, LAND=__LAND__, SALE=__SALE__, CRY=__CRY__, LD=__LD__, PV=__PV__, CF=__CF__, CAMK=__CAMK__, SUNK=__SUNK__;
const el=id=>document.getElementById(id);
const capas=[...document.querySelectorAll('.capa')], nubes=[...document.querySelectorAll('.nube')];
const sol=el('sol'), grua=el('grua'), gtop=el('gtop'), gancho=el('gancho'), cable=el('cable'), bloque=el('bloque'), esl=el('eslinga');
LD.forEach(L=>{ L.el=el(L.id); });
function aplica(){
  capas.forEach(c=>{ const dx=parseFloat(c.dataset.dx), dy=parseFloat(c.dataset.dy), ds=parseFloat(c.dataset.ds);
    const cx=540+(CAM.x-540)*dx, cy=960+(CAM.y+OBJ.sh-960)*dy, s=1+(CAM.s-1)*ds;
    c.setAttribute('transform','translate('+(540-cx*s)+' '+(960-cy*s)+') scale('+s+')'); });
  sol.setAttribute('transform','translate('+SUN.x+' '+SUN.y+') scale('+SUN.s+')');
  nubes.forEach(n=>n.setAttribute('transform','translate('+(OBJ.nx*parseFloat(n.dataset.v))+' 0)'));
  grua.setAttribute('transform','translate(0 '+CR.y+')');
  gtop.setAttribute('transform','translate('+MX+' 0) scale('+CR.sx+' 1) translate('+(-MX)+' 0)');
  const tx=MX-RT*CR.sx, ty=JY+TRY+CR.y, b='translate('+tx+' '+ty+') rotate('+CR.sw+')';
  gancho.setAttribute('transform',b);
  cable.setAttribute('y2',CR.len); bloque.setAttribute('transform','translate(0 '+CR.len+')');
  esl.setAttribute('points',(-CR.hw)+','+(CR.len+SLH)+' 0,'+(CR.len+8)+' '+CR.hw+','+(CR.len+SLH));
  esl.style.visibility = CR.sl>0.5 ? 'inherit' : 'hidden';
  LD.forEach(L=>{ L.el.setAttribute('transform', L.att>0.5 ? b+' translate('+(-L.x)+' '+(CR.len+SLH-L.top)+')' : ''); });
}
const tl=gsap.timeline({paused:true}), tc=gsap.timeline({paused:true});
A.forEach(a=>{ const e=el(a.id), o=a.ox+' '+a.oy;
  tl.set(e,{visibility:'visible'},a.t);
  if(a.tipo=='cae')   tl.fromTo(e,{y:-(a.alto||46),rotation:(a.giro||-6),svgOrigin:o},{y:0,rotation:0,duration:a.d||.34,ease:'back.out(2.2)',immediateRender:false},a.t);
  if(a.tipo=='lado')  tl.fromTo(e,{x:a.dx},{x:0,duration:a.d||.34,ease:'power3.out',immediateRender:false},a.t);
  if(a.tipo=='sube')  tl.fromTo(e,{y:a.dy},{y:0,duration:a.d||.4,ease:'back.out(1.5)',immediateRender:false},a.t);
  if(a.tipo=='sello') tl.fromTo(e,{scale:1.3,svgOrigin:o},{scale:1,duration:.17,ease:'power2.out',immediateRender:false},a.t);
  if(a.fuera!=null){ tl.to(e,{y:70,rotation:9,svgOrigin:o,duration:.17,ease:'power2.in'},a.fuera); tl.set(e,{visibility:'hidden'},a.fuera+.17); }
});
// títulos: las palabras se colocan una por una
const pon=(id,t,cada,sel)=>{ [...document.querySelectorAll('#'+id+' .w')].filter((w,i)=>!sel||sel(i)).forEach((w,i)=>{ const tt=t+i*(cada||.085);
  tl.set(w,{visibility:'visible'},tt); tl.fromTo(w,{y:-18,rotation:-4},{y:0,rotation:0,duration:.25,ease:'back.out(2.6)',immediateRender:false},tt); }); };
const quita=(id,t)=>{ const w=document.querySelectorAll('#'+id+' .w'); tl.to(w,{y:26,rotation:3,duration:.16,ease:'power2.in',stagger:.015},t-.18); tl.set(w,{visibility:'hidden'},t+.08); };
pon('t1',0.10); quita('t1',TG[0]-.05);
pon('t2',TG[0]+.07);
for(let k=0;k<5;k++){ quita('t'+(k+2),SALE[k]); pon('t'+(k+3),SALE[k]+.15); }
quita('t7',SALE[5]);
pon('t8',SALE[5]+.15,.085,i=>i<4); pon('t8',T.feliz,.1,i=>i>=4);
// golpe: la cámara acusa el peso
const golpe=(t,a)=>{ tl.to(OBJ,{sh:-a,duration:.08,ease:'none'},t); tl.to(OBJ,{sh:0,duration:.25,ease:'power3.out'},t+.08); };
// ---------- la grúa: sube el mástil, se arma y se va por la primera carga ----------
tl.to(CR,{y:0,duration:.92,ease:'power2.out'},T.mast);
tl.set('#gancho',{visibility:'visible'},T.carro+.08);
tl.to(CR,{sx:-1,duration:.42,ease:'power2.inOut'},T.va);
// ---------- cada carga llega colgada, se mece, baja y se asienta ----------
LD.forEach((L,k)=>{ const t=TG[k], a=LAND[k];
  tl.set(L.el,{visibility:'visible'},t); tl.set(CR,{sl:1,hw:L.hw},t);
  tl.to(CR,{sx:1,duration:.5,ease:'power2.inOut'},t);
  tl.to(CR,{sw:-7,duration:.25,ease:'sine.out'},t); tl.to(CR,{sw:5,duration:.25,ease:'sine.inOut'},t+.25); tl.to(CR,{sw:-2.5,duration:.25,ease:'sine.inOut'},t+.5); tl.to(CR,{sw:0,duration:.17,ease:'sine.inOut'},t+.75);
  tl.to(CR,{len:LEN1,duration:.42,ease:'power2.in'},t+.5);
  tl.set(L,{att:0},a); tl.set(CR,{sl:0},a);
  golpe(a,k<6?10:7);
  tl.fromTo('#'+L.id+'_in',{scaleY:k<6?.93:.96,svgOrigin:L.x+' '+L.bot},{scaleY:1,duration:.3,ease:'back.out(3)',immediateRender:false},a);
  tl.to(CR,{len:LEN0,duration:.3,ease:'power2.out'},a+.12);
  tl.to(CR,{sx:-1,duration:.45,ease:'power2.inOut'},a+.3);
  if(k<6) tl.to(CR,{y:CRY[k+1],duration:.5,ease:'power2.inOut'},a+.75);
});
PV.forEach(p=>{ const e=el(p.id), a=LAND[p.k];
  tl.set(e,{visibility:'visible'},a); tl.fromTo(e,{x:0,y:0,rotation:0,svgOrigin:p.ox+' '+p.oy},{x:p.dx,y:p.dy,rotation:p.r,duration:p.d,ease:'power2.out',immediateRender:false},a);
  tl.to(e,{y:p.dy+30,duration:.17,ease:'power1.in'},a+p.d); tl.set(e,{visibility:'hidden'},a+p.d+.17); });
// ---------- piso 1: el reloj corre (5,444 horas) y luego marca el paso ----------
const RJ='__RELOJ__';
tl.to('#hm',{rotation:1440,svgOrigin:RJ,duration:1.6,ease:'power2.out'},LAND[0]+.1); tl.to('#hh',{rotation:120,svgOrigin:RJ,duration:1.6,ease:'power2.out'},LAND[0]+.1);
for(let i=0;i<3;i++) tl.to('#hm',{rotation:'+=30',svgOrigin:RJ,duration:.09,ease:'power2.out'},LAND[0]+1.85+i*.42);
// ---------- piso 2: al completar las 52, una ola recorre las casillas ----------
for(let i=0;i<52;i++){ const c=i%13, r=Math.floor(i/13), e=el('s'+i), o=(+e.getAttribute('x')+14)+' '+(+e.getAttribute('y')+13); tl.fromTo(e,{scale:1,svgOrigin:o},{scale:.72,svgOrigin:o,duration:.085,ease:'power1.inOut',yoyo:true,repeat:1,immediateRender:false},LAND[1]+1.78+c*.045+r*.02); }
// ---------- piso 3: la barra del martes da un brinco ----------
tl.to('#bar1',{y:-9,duration:.12,ease:'power2.out',yoyo:true,repeat:1},LAND[2]+1.72); tl.to('#p25',{y:-9,duration:.12,ease:'power2.out',yoyo:true,repeat:1},LAND[2]+1.72);
// ---------- piso 4: al final, las pestañas de oro de los letreros responden una tras otra ----------
for(let i=0;i<5;i++) tl.to('#le'+i,{x:i%2?-9:9,duration:.1,ease:'power2.out',yoyo:true,repeat:1},LAND[3]+3.2+i*.09);
// ---------- piso 5: una ola cruza las 55 ventanas ----------
{ const OR=__OROS__, y05=__Y05__, ola=(e,x,y)=>{ const o=(x+15)+' '+(y+11), d=((x-415)/42+(y-y05)/31)*.045;
    tl.fromTo(e,{scale:1,svgOrigin:o},{scale:.5,svgOrigin:o,duration:.1,ease:'power1.inOut',yoyo:true,repeat:1,immediateRender:false},LAND[4]+2.1+d); };
  for(let i=0;i<55;i++){ const e=el('w5_'+i); ola(e,+e.getAttribute('x')-3,+e.getAttribute('y')-3); }
  OR.forEach((p,j)=>ola(el('o5_'+j),p[0],p[1])); }
// ---------- azotea: se clava el asta, se despliega la bandera y ondea ----------
const BD='__BAND__', af=LAND[6];
tl.set('#zoc',{visibility:'visible'},af); tl.fromTo('#zoc',{scale:1.3,svgOrigin:'__BXC__ __ROOF__'},{scale:1,duration:.17,ease:'power2.out',immediateRender:false},af);
tl.set('#band',{visibility:'visible'},af+.13); tl.fromTo('#band',{scaleX:.04,svgOrigin:BD},{scaleX:1,duration:.45,ease:'back.out(1.8)',immediateRender:false},af+.13);
tl.fromTo('#band',{skewY:0},{skewY:3.2,svgOrigin:BD,duration:.34,ease:'sine.inOut',yoyo:true,repeat:11,immediateRender:false},af+.6);
// la grúa se guarda detrás del suelo: obra terminada
tl.to(CR,{y:950,duration:.9,ease:'power2.in'},T.guarda);
// confeti de papel
CF.forEach(c=>{ const e=el(c.id); tl.set(e,{visibility:'visible'},c.t);
  tl.fromTo(e,{y:-40,x:0,rotation:c.r0,svgOrigin:c.x+' 0'},{y:c.y1,x:c.dx,rotation:c.r1,duration:c.d,ease:'none',immediateRender:false},c.t); });
tl.set({}, {}, __DUR__);
// ---------- cámara multiplano y sol (continuos) ----------
for(let i=1;i<CAMK.length;i++){ const a=CAMK[i-1], b=CAMK[i]; tc.to(CAM,{x:b[1],y:b[2],s:b[3],duration:b[0]-a[0],ease:b[4]},a[0]); }
for(let i=1;i<SUNK.length;i++){ const a=SUNK[i-1], b=SUNK[i]; tc.to(SUN,{x:b[1],y:b[2],s:b[3],duration:b[0]-a[0],ease:b[4]},a[0]); }
tc.to(OBJ,{nx:1,duration:__DUR__,ease:'none'},0);
tc.set({}, {}, __DUR__);
window.setT = t => { const q=Math.floor(t*12+1e-4)/12; tl.time(Math.max(0,q),false); tc.time(Math.max(0,t),false); aplica();
  return q.toFixed(4)+'|'+CAM.x.toFixed(2)+'|'+CAM.y.toFixed(2)+'|'+CAM.s.toFixed(4)+'|'+SUN.y.toFixed(2)+'|'+OBJ.nx.toFixed(4); };
window.setT(0);
'''


def filma(html, salida=None, cuadros=None, carpeta=None):
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=1.6)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--no-first-run', '--disable-default-apps', '--disable-extensions'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto('file://' + html); pg.wait_for_timeout(700); pg.evaluate('document.fonts.ready')
        pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')
        for e in errs: print('ERROR JS:', e)
        memo = {'k': None, 'im': None, 'n': 0}

        def cuadro(n):
            k = pg.evaluate('setT(%f)' % (n / FPS))
            if k != memo['k']:                                   # cámara quieta y misma pose: el cuadro es el mismo (se reutiliza)
                memo['im'] = cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg', quality=94), np.uint8), cv2.IMREAD_COLOR); memo['k'] = k; memo['n'] += 1
            return ac.grano(memo['im'], n)
        if cuadros:
            os.makedirs(carpeta, exist_ok=True); rutas = []
            for t in sorted(cuadros):
                r = os.path.join(carpeta, 'c_%s.jpg' % ('%06.3f' % t).replace('.', '_')); cv2.imwrite(r, cuadro(int(round(t * FPS))), [cv2.IMWRITE_JPEG_QUALITY, 90]); rutas.append(r)
            b.close(); return rutas
        t0 = time.time(); tmp = salida[:-4] + '.tmp.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20',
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
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), alto=int(os.environ.get('ALTO', 640)), por_fila=int(os.environ.get('FILA', 6))))
    else:
        final = os.path.join(AQUI, 'STONES - Recap 2026 - reel 9x16.mp4')
        filma(html, final)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, 'STONES - Recap 2026 - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vf', 'crop=1080:1350:0:285', '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final, flush=True)
