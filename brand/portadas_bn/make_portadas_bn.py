"""Portadas por seccion de «Punta de Lanza» en la linea de diagramas (v4).
Salida: portada_<slug>_1200x630.png (2400x1260 reales) y portada_<slug>_1080x1080.jpg (2160x2160 reales)."""
import math, os, subprocess, sys
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sbs_logo'))
import sbs_logo as SBS
import pdl_logo as PDL

JADE, GOLD, SILVER, INK, IVORY = '#036D4C', '#D5B84F', '#A4A4A4', '#0b0d0c', '#f6f5f1'
OUT = os.path.dirname(os.path.abspath(__file__))
TH = {
    'negro': dict(bgdef='<radialGradient id="g" cx="80%" cy="10%" r="95%"><stop offset="0" stop-color="#ffffff" stop-opacity=".13"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>',
                  bg=['#0a0a0a', 'url(#g)'], fg='#ffffff', sub='#8c8c8c', logo='#ffffff', logo2='#ffffff', line='#ffffff', lo='.34', solid='#8c8c8c', acc='#ffffff', kick='#ffffff', l2='#A4A4A4', knob='#0a0a0a', st0='#262626', st1='#c9c9c9', trazo='#ffffff'),
    'grafito': dict(bgdef='<radialGradient id="g" cx="12%" cy="0%" r="130%"><stop offset="0" stop-color="#565656"/><stop offset=".45" stop-color="#2a2a2a"/><stop offset="1" stop-color="#0d0d0d"/></radialGradient>',
                    bg=['url(#g)'], fg='#ffffff', sub='#c4c4c4', logo='#ffffff', logo2='#ffffff', line='#ffffff', lo='.46', solid='#ffffff', acc='#ffffff', kick='#ffffff', l2='#c9c9c9', knob='#111111', st0='#262626', st1='#c9c9c9', trazo='#ffffff'),
    'blanco': dict(bgdef='', bg=['#f6f6f4'], fg='#0a0a0a', sub='#6f6f6f', logo='#0a0a0a', logo2='#0a0a0a', line='#0a0a0a', lo='.42', solid='#0a0a0a', acc='#0a0a0a', kick='#0a0a0a', l2='#8a8a8a', knob='#ffffff', st0='#262626', st1='#c9c9c9', trazo='#0a0a0a'),
}


def S(T, w=1.6):
    return 'fill="none" stroke="%s" stroke-opacity="%s" stroke-width="%s"' % (T['line'], T['lo'], w)


def lerp_hex(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))


def pol(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def d_bienvenida(cx, cy, R, T):
    return [PDL.sello(cx, cy, 2 * R * 0.98, T['fg'], T['acc'])]


def d_tip(cx, cy, R, T):
    p = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" %s/>' % (cx - .84 * R, cy - .9 * R, 1.68 * R, 1.8 * R, .07 * R, S(T, 1.6))]
    h = .19 * R
    for i in range(5):
        y = cy - .62 * R + i * .31 * R
        p.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s" fill-opacity="%s"/>' % (cx - .62 * R, y - .028 * R, (.5, .36, .56, .42, .3)[i] * R, .056 * R, .028 * R, T['line'], '.75' if i == 2 else '.32'))
        x0 = cx + .22 * R
        if i == 2:
            p.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (x0, y - h / 2, .4 * R, h, h / 2, T['acc']))
            p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x0 + .4 * R - h / 2, y, h * .34, T['knob']))
        else:
            p.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" %s/>' % (x0, y - h / 2, .4 * R, h, h / 2, S(T, 1.6)))
            p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".55"/>' % (x0 + h / 2, y, h * .3, T['line']))
    return p


def d_caso(cx, cy, R, T):
    fs = R * .058
    by = cy + .72 * R
    p = ['<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" %s/>' % (cx - .92 * R, cy - .82 * R, cx - .92 * R, by, cx + .96 * R, by, S(T, 1.6))]
    pts = [(-.92, .40), (-.72, .47), (-.52, .38), (-.30, .46), (-.06, .42)]
    p.append('<polyline points="%s" fill="none" stroke="%s" stroke-opacity="%s" stroke-width="2.4" stroke-linejoin="round"/>' % (' '.join('%.1f,%.1f' % (cx + a * R, cy + b * R) for a, b in pts), T['line'], '.6'))
    x0, y0, x1, y1 = cx - .06 * R, cy + .42 * R, cx + .88 * R, cy - .62 * R
    curve = 'M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f' % (x0, y0, x0 + .36 * R, y0, x1 - .34 * R, y1 + .22 * R, x1, y1)
    p.append('<path d="%s L%.1f,%.1f L%.1f,%.1f Z" fill="%s" fill-opacity=".16"/>' % (curve, x1, by, x0, by, T['solid']))
    p.append('<path d="%s" fill="none" stroke="%s" stroke-width="3.4" stroke-linecap="round"/>' % (curve, T['fg']))
    p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.8" stroke-dasharray="4 6"/>' % (x0, cy - .82 * R, x0, by, T['acc']))
    p.append('<text x="%.1f" y="%.1f" font-size="%.1f" font-weight="600" letter-spacing="%.1f" fill="%s">GO-LIVE</text>' % (x0 + .05 * R, cy - .74 * R, fs, fs * .32, T['acc']))
    p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x1, y1, R * .05, T['acc']))
    p.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="%.1f" font-weight="600" letter-spacing="%.1f" fill="%s">ANTES</text>' % (cx - .5 * R, by + fs * 1.9, fs, fs * .32, T['sub']))
    p.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="%.1f" font-weight="600" letter-spacing="%.1f" fill="%s">DESPUÉS</text>' % (cx + .44 * R, by + fs * 1.9, fs, fs * .32, T['sub']))
    return p


def d_fiscal(cx, cy, R, T):
    p = []
    s, g = .235 * R, .042 * R
    x0, y0 = cx - (7 * s + 6 * g) / 2, cy - .9 * R
    mark = {(1, 2): T['solid'], (2, 5): T['acc'], (3, 1): T['solid']}
    for r in range(5):
        for c in range(7):
            x, y = x0 + c * (s + g), y0 + r * (s + g)
            if (r, c) in mark:
                p.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (x, y, s, s, .03 * R, mark[(r, c)]))
            else:
                p.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" %s/>' % (x, y, s, s, .03 * R, S(T, 1.3)))
    fs = R * .068
    p.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="%.1f" font-weight="600" letter-spacing="%.1f" fill="%s">SAT  ·  IMSS  ·  LFT</text>' % (cx, cy + .86 * R, fs, fs * .42, T['fg']))
    return p


def d_preg(cx, cy, R, T):
    rx, lx, fs = cx - .72 * R, cx + .1 * R, R * .064
    p = []
    labs = ['PRECIO', 'TIEMPOS', 'LICENCIAS', 'PARTNER']
    for i, lab in enumerate(labs):
        ly = cy + (-.66 + i * .44) * R
        p.append('<path d="M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f" %s/>' % (rx + .17 * R, cy, cx - .26 * R, cy, cx - .3 * R, ly, lx - .06 * R, ly, S(T, 1.8)))
        p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (lx, ly, R * .058, T['acc'] if i == 1 else T['solid']))
        p.append('<text x="%.1f" y="%.1f" font-size="%.1f" font-weight="600" letter-spacing="%.1f" fill="%s">%s</text>' % (lx + .13 * R, ly + fs * .36, fs, fs * .3, T['fg'], lab))
    p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="2.2"/>' % (rx, cy, R * .17, T['fg']))
    p.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-family="Poppins" font-weight="300" font-size="%.1f" fill="%s">?</text>' % (rx, cy + R * .075, R * .22, T['fg']))
    return p


def d_sbs(cx, cy, R, T):
    C, Wd, Tt, Hh, N = 0.8660254, 5.0, 2.2, 1.0, 5
    Sx = 1.9 * R / 13.86
    ox, oy = cx + 2.6 * Sx, cy - 1.5 * Sx

    def iso(x, y, z):
        return (ox + (x - y) * C * Sx, oy + (x + y) * 0.5 * Sx - z * Sx)

    def poly(pts, fill):
        return '<polygon points="%s" fill="%s" stroke="rgba(255,255,255,.32)" stroke-width="1.2" stroke-linejoin="round"/>' % (' '.join('%.1f,%.1f' % iso(*q) for q in pts), fill)

    p = []
    for i in range(N - 1, -1, -1):
        y0, y1, z = (N - 1 - i) * Tt, (N - i) * Tt, (i + 1) * Hh
        top = lerp_hex(T['st0'], T['st1'], i / (N - 1.0))
        p.append(poly([(Wd, y0, 0), (Wd, y1, 0), (Wd, y1, z), (Wd, y0, z)], lerp_hex(top, '#000000', .66)))
        p.append(poly([(0, y0, z), (Wd, y0, z), (Wd, y1, z), (0, y1, z)], top))
        p.append(poly([(0, y1, z - Hh), (Wd, y1, z - Hh), (Wd, y1, z), (0, y1, z)], lerp_hex(top, '#000000', .40)))
        bx, by = iso(0.42, y0 + 1.55, z)
        p.append('<text transform="matrix(%.4f 0.5 %.4f 0.5 %.1f %.1f)" font-family="Poppins" font-weight="300" font-size="%.1f" fill="%s" fill-opacity=".92">%02d</text>' % (C, -C, bx, by, .82 * Sx, '#0a0a0a' if i >= 3 else '#ffffff', i + 1))
    xg = Wd * 0.74
    pts = [(xg, N * Tt + 1.0, 0), (xg, N * Tt, 0)]
    for i in range(N):
        y0, y1, z = (N - 1 - i) * Tt, (N - i) * Tt, (i + 1) * Hh
        pts += [(xg, y1, z), (xg, y0, z)]
    pts[-1] = (xg, 0.95, N * Hh)
    p.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>' % (' '.join('%.1f,%.1f' % iso(*q) for q in pts), T['trazo']))
    ex, ey = iso(*pts[-1])
    p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>' % (ex, ey, ex, ey - 1.6 * Sx, T['trazo']))
    p.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (ex, ey - 1.6 * Sx, ex + .78 * Sx, ey - 1.32 * Sx, ex, ey - 1.05 * Sx, T['trazo']))
    return p


def d_dato(cx, cy, R, T):
    p, d = [], .19 * R
    x0, y0 = cx - 4.5 * d, cy - 4.5 * d
    for k in range(100):
        x, y = x0 + (k % 10) * d, y0 + (k // 10) * d
        if k < 27:
            p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, .058 * R, T['acc']))
        else:
            p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" %s/>' % (x, y, .052 * R, S(T, 1.5)))
    return p


def d_consejo(cx, cy, R, T):
    sx, sy = cx + .18 * R, cy - .14 * R
    p = []
    for k in range(7):
        rx = R * (.13 + .125 * k)
        p.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" transform="rotate(%.1f %.1f %.1f)" %s/>' % (sx - k * .028 * R, sy + k * .03 * R, rx, rx * (.74 + .02 * k), -22 + k * 4, sx, sy, S(T, 1.4)))
    a, b, c = (cx - .5 * R, cy + .46 * R), (cx - .12 * R, cy + .3 * R), (cx + .04 * R, cy + .02 * R)
    path = 'M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f T%.1f,%.1f T%.1f,%.1f T%.1f,%.1f' % (cx - .9 * R, cy + .82 * R, cx - .78 * R, cy + .5 * R, a[0], a[1], b[0], b[1], c[0], c[1], sx, sy)
    p.append('<path d="%s" fill="none" stroke="%s" stroke-width="2.6" stroke-dasharray="2 8" stroke-linecap="round"/>' % (path, T['acc']))
    for q in ((cx - .9 * R, cy + .82 * R), a, b):
        p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (q[0], q[1], R * .04, T['solid']))
    p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>' % (sx, sy, sx, sy - .34 * R, T['acc']))
    p.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (sx, sy - .34 * R, sx + .17 * R, sy - .28 * R, sx, sy - .22 * R, T['acc']))
    p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (sx, sy, R * .035, T['acc']))
    return p


def d_tips(cx, cy, R, T):
    gx, gy, r = cx, cy + .3 * R, .88 * R
    a0, a1 = pol(gx, gy, r, 180), pol(gx, gy, r, 360)
    p = ['<path d="M%.1f,%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f" %s/>' % (a0[0], a0[1], r, r, a1[0], a1[1], S(T, 2))]
    for k in range(13):
        deg = 180 + k * 15
        b0, b1 = pol(gx, gy, r - (.13 if k % 3 == 0 else .07) * R, deg), pol(gx, gy, r - .02 * R, deg)
        p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-opacity="%s" stroke-width="1.6"/>' % (b0[0], b0[1], b1[0], b1[1], T['line'], T['lo']))
    end = 180 + .7 * 180
    r2 = r - .24 * R
    c0, c1 = pol(gx, gy, r2, 180), pol(gx, gy, r2, end)
    p.append('<path d="M%.1f,%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>' % (c0[0], c0[1], r2, r2, c1[0], c1[1], T['solid'], .07 * R))
    n1 = pol(gx, gy, r - .16 * R, end)
    p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3.6" stroke-linecap="round"/>' % (gx, gy, n1[0], n1[1], T['acc']))
    p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (gx, gy, .06 * R, T['acc']))
    for i in range(3):
        x = cx - .8 * R + i * .58 * R
        p.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s" fill-opacity=".28"/>' % (x, cy + .62 * R, .44 * R, .045 * R, .022 * R, T['line']))
        p.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (x, cy + .62 * R, (.3, .18, .36)[i] * R, .045 * R, .022 * R, T['acc'] if i == 2 else T['solid']))
    return p


CATS = [
    ('bienvenida', 'BIENVENIDA', 'Nace PUNTA DE LANZA,', 'el blog de STONES.', 'negro', d_bienvenida),
    ('tip-odoo', 'TIP ODOO', 'Saca más provecho', 'a tu Odoo.', 'blanco', d_tip),
    ('caso-de-exito', 'CASO DE ÉXITO', 'Casos reales,', 'resultados reales.', 'grafito', d_caso),
    ('fiscal-laboral', 'FISCAL Y LABORAL', 'Lo que tu empresa', 'debe saber.', 'negro', d_fiscal),
    ('preguntas-frecuentes', 'PREGUNTAS FRECUENTES', 'Las dudas de', 'todos los días.', 'blanco', d_preg),
    ('metodologia-sbs', 'METODOLOGÍA STEP BY STEP', 'Así implementamos', 'en STONES.', 'negro', d_sbs),
    ('dato-curioso', 'DATO CURIOSO', 'Datos que cambian', 'cómo ves tu negocio.', 'grafito', d_dato),
    ('consejo-consultor', 'CONSEJO DEL CONSULTOR', 'Recomendaciones', 'desde la trinchera.', 'negro', d_consejo),
    ('tips-empresariales', 'TIPS EMPRESARIALES', 'Decidir con', 'información al minuto.', 'blanco', d_tips),
]


def cover(slug, eye, l1, l2, theme, draw, sq):
    T = TH[theme]
    if sq:
        # margen lateral amplio: la cuadricula del perfil de Instagram recorta ~135 px por lado
        W, H, box, m, k = 1080, 1080, (540, 425, 268), 150, 1.25
        ym, ye, y1, y2, yf = 112, 800, 872, 938, 1006
    else:
        W, H, box, m, k = 1200, 630, (902, 316, 208), 64, 1.0
        ym, ye, y1, y2, yf = 76, 264, 328, 382, 574
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Montserrat, Poppins, sans-serif">' % (W, H, W, H),
         '<defs>%s</defs>' % T['bgdef']]
    for b in T['bg']:
        p.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, b))
    p.append(PDL.linea_izq(m, ym - 2 * k, 14.5 * k, T['logo'], T['logo2'])[0])
    p += draw(box[0], box[1], box[2], T)
    p.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.2"/>' % (m, ye - 4.5 * k, m + 34 * k, ye - 4.5 * k, T['kick']))
    p.append('<text x="%.1f" y="%d" font-size="%.1f" font-weight="600" letter-spacing="%.1f" fill="%s">%s</text>' % (m + 46 * k, ye, 12.5 * k, 4.5 * k, T['kick'], eye))
    p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="%.1f" fill="%s">%s</text>' % (m - 2, y1, 42 * k, T['fg'], l1))
    p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="%.1f" fill="%s">%s</text>' % (m - 2, y2, 42 * k, T['l2'], l2))
    p.append('<text x="%d" y="%d" font-size="%.1f" font-weight="500" letter-spacing="%.1f" fill="%s">STONES BUSINESS GROUP</text>' % (m, yf, 10 * k, 4 * k, T['sub']))
    p.append('</svg>')
    svg = os.path.join(OUT, 'svg_%s_%s.svg' % (slug, 'sq' if sq else 'l'))
    with open(svg, 'w', encoding='utf-8') as f:
        f.write('\n'.join(p))
    if sq:
        tmp = os.path.join(OUT, '_tmp.png')
        subprocess.run(['rsvg-convert', '-w', '2160', svg, '-o', tmp], check=True)
        Image.open(tmp).convert('RGB').save(os.path.join(OUT, 'portada_%s_1080x1080.jpg' % slug), 'JPEG', quality=93, subsampling=0)
        os.remove(tmp)
    else:
        subprocess.run(['rsvg-convert', '-w', '2400', svg, '-o', os.path.join(OUT, 'portada_%s_1200x630.png' % slug)], check=True)


for c in CATS:
    cover(*c, sq=False)
    cover(*c, sq=True)
print('ok', len(CATS))
