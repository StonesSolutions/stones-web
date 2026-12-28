"""«El penthouse» · reel en PAPEL RECORTADO (STONES · STEP BY STEP) · 25.5 s · 1080×1920 · rejilla a 80 BPM (pulso 0.75 s).
Capas de papel cortadas a mano, con sombra y hoja de oro. Los objetos se animan «a doses» (12 poses por segundo, como stop-motion);
la cámara es multiplano: sol, ciudad lejana, ciudad cercana y primer plano se mueven a distinta velocidad.

GUION
  0.00–3.00  AZOTEA. Las piezas del penthouse caen en su lugar.  «Todos quieren / el penthouse / con alberca.»
  3.00–6.00  Lo que todos piden: tres etiquetas de papel — Tableros con IA · Automatizaciones · Reportes en vivo.
  6.00–6.90  La cámara baja por la torre hasta el suelo.
  6.90–10.5  Se abre el suelo: tres pilas.  «Pocos preguntan / por los cimientos.»  Cada pila recibe su nombre:
             Gente capacitada · Procesos claros · Datos limpios.
  10.5–12.2  Se raja «Procesos claros»; «Datos limpios» se rompe en tres y la torre se ladea. La cámara se abre; entra el puntal.
  12.2–15.0  «Sin cimientos, / lo de arriba / se viene abajo.»  La sombrilla resbala y cae; el agua de la alberca gotea.
  15.0–18.7  De vuelta al hoyo: se retira lo roto y entran las nueve fases de STEP BY STEP, una por una.  «En STONES empezamos / por abajo.»
  18.75–20.2 La torre se endereza; se va el puntal; la cámara se abre.
  20.25      «Primero, los cimientos. / Después, la alberca.»  Vuelven la sombrilla y el agua.
  22.00      Tarjeta: STONES · Método STEP BY STEP · www.stones.mx
Sonido: pendiente (la música la elige Raúl). Sale mudo para revisar la imagen.

  python3 reel.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel.py film                             video 9:16 y 4:5
"""
import os, sys, math, json, random, subprocess, time
import numpy as np, cv2
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 25.5
G, TW, X0, NF, FH = 1340, 280, 650, 9, 66
R = -NF * FH
PB = G + 236
XA, XB = X0 - 62, X0 + TW + 96
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
MAR, MAR2, J1, J2, J3, J4, J5 = '#EFEBDF', '#FBF8F0', '#0B4D39', '#0E6A4E', '#0A5842', '#05382A', '#032319'
T = dict(tag0=3.1, tags=[3.35, 4.1, 4.85], tags_out=5.8, baja0=6.0, baja1=6.9, tapa=6.95, t3=7.15, ptx=[8.0, 8.6, 9.2], grieta=10.5, cede=11.1, abre0=11.4, abre1=12.15,
         t4=12.3, som=12.7, gota=13.3, limpia=15.0, entra1=15.75, hil=15.8, t5=16.0, der=18.75, abre3=19.95, t6a=20.25, t6b=21.0, vuelve=21.4, cartela=22.0)
TH = [T['hil'] + 0.26 * k for k in range(9)]
FASES = ['Arranque de proyecto', 'Tiempo de preparación', 'Primera sesión «Kick Off»', 'Creación de base de datos', 'Pasos siguientes',
         'Sesiones de implementación', 'Validación de fases', 'Go Live', 'Soporte continuo']
ANIM = []


def an(id, t, tipo='cae', ox=0.0, oy=0.0, **k):
    ANIM.append(dict(id=id, t=t, tipo=tipo, ox=ox, oy=oy, **k))


capa = lambda cuerpo, dx=5, dy=9, bl=8, op=.42, corte='corte2': '<g style="filter:drop-shadow(%dpx %dpx %dpx rgba(0,12,8,%.2f))"><g filter="url(#%s)">%s</g></g>' % (dx, dy, bl, op, corte, cuerpo)
rect = lambda x, y, w, h, f, rx=0, ex='': '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" %s/>' % (x, y, w, h, rx, f, ex)
oculto = lambda id, cuerpo: '<g id="%s" style="visibility:hidden">%s</g>' % (id, cuerpo)
ondas = lambda y, a: 'M-700 %d ' % y + ' '.join('q40 %d 80 0' % (a if i % 2 else -a) for i in range(32))


def perfil(y0, alto, paso, seed, base=G + 320):
    r = random.Random(seed); x = -700; d = 'M-700 %d' % base
    while x < 1800:
        a = y0 - r.randint(0, alto); w = r.randint(paso, paso * 2)
        d += ' L%d %d L%d %d' % (x, a, x + w, a); x += w
    return d + ' L1800 %d Z' % base


def torre():
    t = [capa(rect(0, R, TW, -R + 30, MAR), 8, 12, 12, .5)]
    t.append('<g filter="url(#corte2)">%s</g>' % ''.join(rect(22, -(k + 1) * FH + 14, TW - 44, FH - 28, J1) for k in range(NF)))
    t.append(''.join(capa(rect(-12, -k * FH - 9, TW + 24, 12, MAR2), 2, 4, 3, .3) for k in range(NF)))
    # penthouse: cada pieza cae en su lugar
    P = [('p_losa', .12, capa(rect(-36, R - 12, TW + 72, 18, MAR2), 3, 5, 4, .35), 140, R - 3),
         ('p_pab', .34, capa(rect(6, R - 98, 124, 88, MAR) + rect(22, R - 78, 92, 50, J1), 4, 6, 6, .4), 68, R - 12),
         ('p_techo', .58, capa(rect(-8, R - 112, 152, 16, MAR2), 3, 5, 4, .35), 68, R - 104),
         ('p_borde', .84, capa(rect(150, R - 52, 156, 42, 'url(#oro)', 4), 4, 6, 6, .42), 228, R - 12),
         ('p_agua', 1.05, '<g filter="url(#corte2)">' + rect(160, R - 43, 136, 27, '#1DB888', 3) + rect(160, R - 43, 136, 7, '#57D3AB', 3) + '</g>', 228, R - 30),
         ('p_som', 1.3, capa('<path d="M236 %d Q276 %d 316 %d Z" fill="%s"/>' % (R - 92, R - 140, R - 92, MAR2) + rect(274.5, R - 94, 3.5, 44, '#B9973A'), 3, 5, 5, .45), 276, R - 52)]
    px = -26
    hojas = ''.join('<ellipse cx="30" cy="0" rx="34" ry="10" fill="%s" transform="translate(%d,%d) rotate(%d)"/>' % (f, px, R - 104, ang)
                    for ang, f in ((-168, J2), (-128, '#149068'), (-92, '#12805E'), (-52, '#149068'), (-12, J2), (22, '#12805E')))
    P.append(('p_palma', 1.55, capa('<path d="M%d %d q-9 -46 3 -92 l7 1 q-11 46 -2 91 Z" fill="#B9973A"/>' % (px - 2, R - 10) + hojas, 3, 5, 5, .42), px, R - 12))
    for id, tt, cuerpo, ox, oy in P:
        t.append(oculto(id, cuerpo)); an(id, tt, 'cae', ox, oy)
    t.append(oculto('gota', '<ellipse cx="312" cy="%d" rx="6" ry="9" fill="#1DB888"/>' % (R - 24)))
    return '<g id="torre"><g transform="translate(%d %d)">%s</g></g>' % (X0, G, ''.join(t))


def mundo():
    fx = lambda i: X0 + 14 + i * 96
    f0, f1, AP = G + 12, PB - 10, 66
    o = []
    o.append(rect(XA - 30, G + 2, XB - XA + 60, PB - G + 70, J5))                                    # el hoyo
    # ---------- pilas ----------
    NOM = ['Gente capacitada', 'Procesos claros', 'Datos limpios']
    vtx = lambda i: '<text transform="translate(%.1f %.1f) rotate(-90)" text-anchor="middle" class="pv">%s</text>' % (fx(i) + AP / 2 + 6, (f0 + f1) / 2, NOM[i])
    for i in range(3):
        cuerpo = capa(rect(fx(i), f0, AP, f1 - f0, MAR), 4, 6, 6, .45) + oculto('ptx%d' % i, vtx(i))
        if i == 1:
            cuerpo += oculto('gr1', '<path d="M%d %d l-16 30 l20 28 l-24 36" stroke="%s" stroke-width="5" fill="none" stroke-linejoin="round"/>' % (fx(1) + 40, f0, J5))
            cuerpo += oculto('gr2', '<path d="M%d %d l14 26 l-12 40 l20 34 l-10 20" stroke="%s" stroke-width="5" fill="none" stroke-linejoin="round"/>' % (fx(1) + 20, f0 + 94, J5))
        o.append('<g id="pila%d">%s</g>' % (i, cuerpo))
        an('ptx%d' % i, T['ptx'][i], 'sello', fx(i) + AP / 2, (f0 + f1) / 2)
    # la pila de la derecha, en tres pedazos rasgados
    x0, x1, xm, hp = fx(2), fx(2) + AP, fx(2) + AP / 2, (f1 - f0) / 3.0
    y1, y2 = f0 + hp, f0 + 2 * hp
    cl = ['%d,%d %d,%d %d,%d %d,%d %d,%d' % (x0 - 9, f0 - 9, x1 + 9, f0 - 9, x1 + 9, y1 + 6, xm, y1 - 8, x0 - 9, y1 + 4),
          '%d,%d %d,%d %d,%d %d,%d %d,%d %d,%d' % (x0 - 9, y1 + 4, xm, y1 - 8, x1 + 9, y1 + 6, x1 + 9, y2 - 5, xm, y2 + 9, x0 - 9, y2 - 3),
          '%d,%d %d,%d %d,%d %d,%d %d,%d' % (x0 - 9, y2 - 3, xm, y2 + 9, x1 + 9, y2 - 5, x1 + 9, f1 + 9, x0 - 9, f1 + 9)]
    fin = [(84, 116, 47), (38, 54, -27), (2, 0, 5)]
    PZ = []
    for i in range(3):
        o.append('<clipPath id="cz%d"><polygon points="%s"/></clipPath>' % (i, cl[i]))
        o.append(oculto('pz%d' % i, '<g style="filter:drop-shadow(4px 6px 6px rgba(0,12,8,.45))"><g clip-path="url(#cz%d)"><g filter="url(#corte2)">%s</g>%s</g></g>' % (i, rect(x0, f0, AP, f1 - f0, MAR), vtx(2))))
        PZ.append(dict(id='pz%d' % i, ox=xm, oy=f0 + hp * (i + .5), dx=fin[i][0], dy=fin[i][1], r=fin[i][2], d=.5 - .06 * i))
    for j, (dx, dy, a, r) in enumerate(((-58, 150, 11, 40), (36, 168, 9, -70), (112, 176, 10, 100), (-26, 176, 7, 20), (128, 96, 6, 150), (66, 180, 6, -30))):
        o.append(oculto('cs%d' % j, capa('<path d="M%d %d l%d %d l%d %d Z" fill="%s"/>' % (xm - a, f0 + 30, a, -a - 4, a + 6, a - 2, MAR2), 2, 4, 3, .4)))
        PZ.append(dict(id='cs%d' % j, ox=xm, oy=f0 + 26, dx=dx, dy=dy, r=r, d=.42 + .04 * j))
    # ---------- las nueve hiladas: papel jade con pestaña de oro ----------
    hx0, hw, hh, paso = XA + 12, XB - XA - 24, 22, 25
    for k in range(9):
        y = PB - 6 - paso * (k + 1) + 1
        cuerpo = capa(rect(hx0, y, hw, hh, '#0F7355' if k % 2 == 0 else '#12805E', 1.5) + rect(hx0, y, 44, hh, 'url(#oro)', 1.5), 3, 4, 4, .5)
        cuerpo += '<text x="%.1f" y="%.1f" class="hn" text-anchor="middle">%02d</text><text x="%.1f" y="%.1f" class="hf">%s</text>' % (hx0 + 22, y + 16, k + 1, hx0 + 58, y + 16, FASES[k])
        o.append(oculto('hl%d' % k, cuerpo)); an('hl%d' % k, TH[k], 'lado', dx=-470, d=.34)
    o.append(torre())
    # ---------- puntal de hoja de oro ----------
    th = math.radians(3.2)
    qx, qy = X0 + TW * math.cos(th) + 250 * math.sin(th), G + TW * math.sin(th) - 250 * math.cos(th)
    o.append(oculto('puntal', capa('<path d="M1040 %d L1056 %d L%.0f %.0f L%.0f %.0f Z" fill="url(#oro)"/>' % (G + 4, G + 4, qx + 8, qy, qx - 4, qy + 6), 3, 6, 5, .4)))
    # ---------- la tapa del suelo y el suelo ----------
    o.append('<g id="tapa">%s</g>' % (rect(XA - 4, G + 2, XB - XA + 8, PB - G + 12, '#07442F') + '<path d="M%d %d H%d" stroke="#032319" stroke-width="2" opacity=".5"/>' % (XA + 30, G + 40, XB - 30)))
    o.append(capa('<path fill-rule="evenodd" d="%s L1800 2500 L-700 2500 Z M%d %d H%d V%d H%d Z" fill="%s"/>' % (ondas(G + 4, 5), XA, G - 30, XB, PB, XA, J4), 0, -6, 9, .5, 'corte'))
    o.append('<g filter="url(#corte)"><path d="%s" fill="none" stroke="#DCD6C4" stroke-width="3.5" opacity=".5" stroke-dasharray="%d 6000"/></g>' % (ondas(G + 4, 5), XA + 716))
    for yy, a, f in ((G + 320, 9, '#063526'), (G + 430, 12, '#042A1F'), (G + 525, 8, '#03201A')):
        o.append(capa('<path d="%s L1800 2500 L-700 2500 Z" fill="%s"/>' % (ondas(yy, a), f), 0, -7, 10, .5, 'corte'))
    # ---------- etiquetas: lo que todos piden ----------
    o.append(oculto('tag0', capa(rect(582, 414, 318, 32, J2, 2), 3, 5, 5, .4) + '<text x="598" y="436" class="th">Lo que todos piden</text>'))
    an('tag0', T['tag0'], 'cae', 592, 430, fuera=T['tags_out'])
    for i, s in enumerate(('Tableros con IA', 'Automatizaciones', 'Reportes en vivo')):
        y = 458 + 50 * i
        cuerpo = capa(rect(582, y, 356, 42, MAR, 2) + '<circle cx="606" cy="%d" r="13" fill="url(#oro)"/>' % (y + 21), 4, 6, 6, .42)
        cuerpo += '<text x="606" y="%d" class="tn" text-anchor="middle">%d</text><text x="632" y="%d" class="tg">%s</text>' % (y + 26, i + 1, y + 29, s)
        o.append(oculto('tag%d' % (i + 1), cuerpo)); an('tag%d' % (i + 1), T['tags'][i], 'cae', 592, y + 21, fuera=T['tags_out'] + .04 * (i + 1))
    # ---------- tarjeta final ----------
    cx, cy, cw, ch = 96, 936, 500, 292
    cuerpo = capa(rect(cx, cy, cw, ch, J2, 4) + rect(cx, cy, cw, 11, 'url(#oro)', 2), 6, 10, 10, .5)
    cuerpo += '<image href="file://%slogo_white.png" x="%d" y="%d" width="262"/>' % (ASS, cx + 30, cy + 46)
    cuerpo += '<text x="%d" y="%d" class="cv">STEP BY STEP</text>' % (cx + 30, cy + 172)
    cuerpo += '<path d="M%d %d H%d" stroke="%s" stroke-width="1.5" opacity=".45"/><text x="%d" y="%d" class="cu">www.stones.mx</text>' % (cx + 30, cy + 204, cx + cw - 30, MAR, cx + 30, cy + 252)
    o.append(oculto('cartela', cuerpo)); an('cartela', T['cartela'], 'cae', cx + 30, cy + 20, alto=70, giro=-4, d=.42)
    return ''.join(o), PZ


def pagina():
    svg, PZ = mundo()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0B4D39}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif}
svg{position:absolute;left:0;top:0}
svg text{font-family:Poppins;font-weight:500}
.pv{font-size:17px;letter-spacing:.06em;text-transform:uppercase;fill:#0B4D39}
.hn{font-size:14px;fill:#0B4D39;letter-spacing:.04em}.hf{font-size:14.5px;letter-spacing:.12em;text-transform:uppercase;fill:#FBF8F0}
.th{font-size:15px;letter-spacing:.2em;text-transform:uppercase;fill:#EFEBDF}
.tg{font-size:22px;letter-spacing:.1em;text-transform:uppercase;fill:#0B4D39}.tn{font-size:15px;fill:#0B4D39}
.ce{font-size:17px;letter-spacing:.22em;text-transform:uppercase;fill:#EFEBDF;opacity:.7;font-weight:400}.cv{font-size:38px;letter-spacing:.05em;fill:#FBF8F0}.cu{font-size:33px;letter-spacing:.03em;fill:#FBF8F0;font-weight:400}
.tit{position:absolute;left:98px;font-weight:500;font-size:86px;line-height:1.13;letter-spacing:-.03em;color:#F3EFE4;filter:drop-shadow(4px 7px 5px rgba(0,12,8,.5))}
.tit.b{font-size:78px;line-height:1.14}.tit.c{font-size:68px;line-height:1.2}
.tit .w{display:inline-block;visibility:hidden;white-space:pre}
.tit .oro{background:linear-gradient(135deg,#F2DC92 0%,#D5B84F 30%,#B08C2E 52%,#E8CF78 74%,#C9A53F 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
'''
    defs = ('<linearGradient id="oro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F2DC92"/><stop offset=".28" stop-color="#D5B84F"/><stop offset=".5" stop-color="#B08C2E"/><stop offset=".72" stop-color="#E8CF78"/><stop offset="1" stop-color="#A9872C"/></linearGradient>'
            '<radialGradient id="fondo" cx=".45" cy=".4" r=".85"><stop offset="0" stop-color="#126B50"/><stop offset=".55" stop-color="#0B4D39"/><stop offset="1" stop-color="#062C21"/></radialGradient>'
            '<filter id="corte" x="-6%" y="-6%" width="112%" height="112%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="8"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>'
            '<filter id="corte2" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="4.5"/></filter>'
            '<filter id="fibra" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9 .35" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .32 -.06"/></filter>'
            '<filter id="mota" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .2 -.05"/></filter>')
    sol = capa('<circle cx="850" cy="752" r="204" fill="url(#oro)"/>', 4, 8, 10, .35, 'corte')
    lejos = capa('<path d="%s" fill="%s"/>' % (perfil(1150, 150, 46, 4), J2), 4, 7, 9, .38, 'corte')
    cerca = capa('<path d="%s" fill="%s"/>' % (perfil(1250, 90, 60, 9), J3), 5, 9, 10, .45, 'corte')

    def tit(id, cls, top, lineas):
        h = []
        for ln in lineas:
            h.append(' '.join('<span class="w%s">%s</span>' % (' oro' if p.startswith('*') else '', p.lstrip('*')) for p in ln.split(' ')))
        return '<div class="tit %s" id="%s" style="top:%dpx">%s</div>' % (cls, id, top, '<br>'.join(h))
    titulos = (tit('t1', '', 326, ['Todos quieren', 'el penthouse', 'con alberca.'])
               + tit('t3', 'b', 1336, ['Pocos preguntan', 'por los cimientos.'])
               + tit('t4', 'b', 326, ['Sin cimientos,', 'lo de arriba', 'se viene abajo.'])
               + tit('t5', 'b', 1336, ['En STONES empezamos', '*por *abajo.'])
               + tit('t6', 'b', 326, ['Primero,', 'los cimientos.', 'Después,', 'la alberca.']))
    js = '''
const CAM={x:800,y:700,s:2.0}, OBJ={rot:0,sh:0};
const A=%(anim)s, PZ=%(pz)s, T=%(t)s;
const capas=[...document.querySelectorAll('.capa')], torre=document.getElementById('torre');
function aplica(){
  capas.forEach(c=>{ const dx=parseFloat(c.dataset.dx), dy=parseFloat(c.dataset.dy), ds=parseFloat(c.dataset.ds);
    const cx=540+(CAM.x-540)*dx, cy=960+(CAM.y+OBJ.sh-960)*dy, s=1+(CAM.s-1)*ds;
    c.setAttribute('transform','translate('+(540-cx*s)+' '+(960-cy*s)+') scale('+s+')'); });
  torre.setAttribute('transform','rotate('+OBJ.rot+' %(x0)d %(g)d)');
}
const tl=gsap.timeline({paused:true}), tc=gsap.timeline({paused:true});
const el=id=>document.getElementById(id);
A.forEach(a=>{ const e=el(a.id), o=a.ox+' '+a.oy;
  tl.set(e,{visibility:'visible'},a.t);
  if(a.tipo=='cae')   tl.fromTo(e,{y:-(a.alto||46),rotation:(a.giro||-6),svgOrigin:o},{y:0,rotation:0,duration:a.d||.34,ease:'back.out(2.2)',immediateRender:false},a.t);
  if(a.tipo=='lado')  tl.fromTo(e,{x:a.dx},{x:0,duration:a.d||.34,ease:'power3.out',immediateRender:false},a.t);
  if(a.tipo=='sello') tl.fromTo(e,{scale:1.22,svgOrigin:o},{scale:1,duration:.17,ease:'power2.out',immediateRender:false},a.t);
  if(a.fuera!=null){ tl.to(e,{y:70,rotation:9,svgOrigin:o,duration:.17,ease:'power2.in'},a.fuera); tl.set(e,{visibility:'hidden'},a.fuera+.17); }
});
// títulos: las palabras se colocan una por una
const pon=(id,t,cada)=>{ [...document.querySelectorAll('#'+id+' .w')].forEach((w,i)=>{ const tt=t+i*(cada||.085);
  tl.set(w,{visibility:'visible'},tt); tl.fromTo(w,{y:-18,rotation:-4},{y:0,rotation:0,duration:.25,ease:'back.out(2.6)',immediateRender:false},tt); }); };
const quita=(id,t)=>{ const w=document.querySelectorAll('#'+id+' .w'); tl.to(w,{y:26,rotation:3,duration:.16,ease:'power2.in',stagger:.015},t-.18); tl.set(w,{visibility:'hidden'},t+.08); };
pon('t1',0.10); quita('t1',3.0);
pon('t3',T.t3); quita('t3',T.abre0+.05);
pon('t4',T.t4); quita('t4',T.limpia);
pon('t5',T.t5); quita('t5',T.der+.1);
const w6=[...document.querySelectorAll('#t6 .w')];
w6.forEach((w,i)=>{ const tt=(i<3?T.t6a:T.t6b)+(i<3?i:i-3)*.09; tl.set(w,{visibility:'visible'},tt); tl.fromTo(w,{y:-18,rotation:-4},{y:0,rotation:0,duration:.25,ease:'back.out(2.6)',immediateRender:false},tt); });
// la tapa del suelo se desliza y deja ver los cimientos
tl.to('#tapa',{y:%(alto)d,duration:.42,ease:'power2.inOut'},T.tapa); tl.set('#tapa',{visibility:'hidden'},T.tapa+.45);
// se raja una pila; otra se rompe y la torre se ladea
const golpe=(t,a)=>{ tl.to(OBJ,{sh:-a,duration:.08,ease:'none'},t); tl.to(OBJ,{sh:0,duration:.25,ease:'power3.out'},t+.08); };
tl.set('#gr1',{visibility:'visible'},T.grieta); tl.set('#gr2',{visibility:'visible'},T.grieta+.17); golpe(T.grieta,5);
tl.set('#pila2',{autoAlpha:0},T.cede); golpe(T.cede,10); golpe(T.cede+.5,5);
PZ.forEach(p=>{ const e=el(p.id); tl.set(e,{visibility:'visible'},T.cede); tl.to(e,{x:p.dx,y:p.dy,rotation:p.r,svgOrigin:p.ox+' '+p.oy,duration:p.d,ease:'power2.in'},T.cede); });
tl.to(OBJ,{rot:3.8,duration:.5,ease:'power2.in'},T.cede); tl.to(OBJ,{rot:3.2,duration:.42,ease:'power3.out'},T.cede+.5);
tl.set('#puntal',{visibility:'visible'},T.cede+.75); tl.fromTo('#puntal',{x:120,y:14,rotation:14,svgOrigin:'1048 %(g)d'},{x:0,y:0,rotation:0,duration:.34,ease:'back.out(1.8)',immediateRender:false},T.cede+.75);
// lo de arriba se viene abajo: la sombrilla resbala y cae; el agua gotea
tl.to('#p_som',{x:66,rotation:8,svgOrigin:'276 %(rs)d',duration:.34,ease:'power1.in'},T.som);
tl.to('#p_som',{x:150,y:640,rotation:205,svgOrigin:'276 %(rs)d',duration:.66,ease:'power2.in'},T.som+.34);
tl.to('#p_agua',{x:14,duration:.17,ease:'none'},T.som+.1);
tl.set('#gota',{visibility:'visible'},T.gota); tl.to('#gota',{y:610,duration:.58,ease:'power2.in'},T.gota); tl.set('#gota',{visibility:'hidden'},T.gota+.6);
// se retira lo roto
['#pila0','#pila1'].concat(PZ.map(p=>'#'+p.id)).forEach((s,i)=>{ tl.to(s,{y:'+=330',duration:.42,ease:'power2.in'},T.limpia+.03*i); tl.set(s,{autoAlpha:0},T.limpia+.5+.03*i); });
tl.set('#p_som',{visibility:'hidden'},T.limpia+.3);
// la torre se endereza sobre sus hiladas; se va el puntal
tl.to(OBJ,{rot:0,duration:.92,ease:'back.out(1.6)'},T.der);
tl.to('#puntal',{x:110,y:26,rotation:24,svgOrigin:'1048 %(g)d',duration:.3,ease:'power2.in'},T.der+.1); tl.set('#puntal',{visibility:'hidden'},T.der+.42);
// después, la alberca: vuelven la sombrilla y el agua
tl.set('#p_agua',{x:0},T.vuelve);
tl.set('#p_som',{x:0,y:0,rotation:0,visibility:'visible'},T.vuelve+.17); tl.fromTo('#p_som',{y:-46,rotation:-6,svgOrigin:'276 %(rs)d'},{y:0,rotation:0,duration:.34,ease:'back.out(2.2)',immediateRender:false},T.vuelve+.17);
tl.set({}, {}, %(dur).3f);
// cámara multiplano (continua)
const seg=(t0,t1,b,e)=>tc.to(CAM,Object.assign({duration:t1-t0,ease:e},b),t0);
seg(T.baja0,T.baja1,{x:800,y:1384,s:1.9},'power2.inOut');
seg(T.abre0,T.abre1,{x:520,y:880,s:.92},'power3.inOut');
seg(T.limpia,T.entra1,{x:806,y:1404,s:1.75},'power2.inOut');
seg(T.der,T.abre3,{x:520,y:880,s:.92},'power2.inOut');
tc.set({}, {}, %(dur).3f);
window.setT = t => { const q=Math.floor(t*12+1e-4)/12; tl.time(Math.max(0,q),false); tc.time(Math.max(0,t),false); aplica();
  return q.toFixed(4)+'|'+CAM.x.toFixed(2)+'|'+CAM.y.toFixed(2)+'|'+CAM.s.toFixed(4); };
window.setT(0);
''' % dict(anim=json.dumps(ANIM), pz=json.dumps(PZ), t=json.dumps(T), x0=X0, g=G, alto=PB - G + 60, rs=R - 52, dur=DUR)
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + defs + '</defs><rect width="1080" height="1920" fill="url(#fondo)"/>'
         '<g class="capa" data-dx=".2" data-dy=".8" data-ds=".4">' + sol + '</g>'
         '<g class="capa" data-dx=".5" data-dy=".86" data-ds=".55">' + lejos + '</g>'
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
        print('filmado rc=%d en %.0f s · %d cuadros distintos' % (rc, time.time() - t0, memo['n']))


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6))))
    else:
        final = os.path.join(AQUI, 'STONES - El penthouse - papel recortado - reel 9x16.mp4')
        filma(html, final)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, 'STONES - El penthouse - papel recortado - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vf', 'crop=1080:1350:0:285', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final)
