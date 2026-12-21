"""Muestras de diagramas editoriales «Stone by stone» (vector, 2400x1350)."""
import math, random, subprocess, os

W, H = 2400, 1350
JADE, GOLD, SILVER, INK, IVORY = '#036D4C', '#D5B84F', '#A4A4A4', '#0b0d0c', '#f6f5f1'
OUT = os.path.dirname(os.path.abspath(__file__))


def lerp_hex(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))


def head(extra_defs=''):
    return ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Montserrat, Poppins, sans-serif">' % (W, H, W, H),
            '<defs>' + extra_defs + '</defs>']


def masthead(fig, titulo, color, sub, rule):
    return [
        '<text x="140" y="150" font-size="22" font-weight="600" letter-spacing="9" fill="%s">STONE BY STONE</text>' % color,
        '<line x1="140" y1="176" x2="196" y2="176" stroke="%s" stroke-width="3"/>' % rule,
        '<text x="140" y="1218" font-size="20" font-weight="600" letter-spacing="7" fill="%s">FIG. %s</text>' % (rule, fig),
        '<text x="140" y="1262" font-family="Poppins" font-weight="300" font-size="30" fill="%s">%s</text>' % (color, titulo),
        '<text x="2260" y="1262" text-anchor="end" font-size="17" font-weight="500" letter-spacing="6" fill="%s">STONES BUSINESS GROUP</text>' % sub,
    ]


def save(name, parts):
    svg = os.path.join(OUT, name + '.svg')
    with open(svg, 'w', encoding='utf-8') as f:
        f.write('\n'.join(parts + ['</svg>']))
    subprocess.run(['rsvg-convert', '-w', '2400', svg, '-o', os.path.join(OUT, name + '.png')], check=True)
    subprocess.run(['rsvg-convert', '-w', '1200', svg, '-o', os.path.join(OUT, '_prev_' + name + '.png')], check=True)


# ------------------------------------------------------------------ FIG. 01
def fig01():
    S, C = 80.0, 0.8660254
    ox, oy = 1850.0, 585.0
    Wd, T, Hh, N = 5.0, 2.2, 1.0, 5

    def iso(x, y, z):
        return (ox + (x - y) * C * S, oy + (x + y) * 0.5 * S - z * S)

    def poly(pts, fill, stroke='rgba(255,255,255,.30)', sw=1.6, extra=''):
        d = ' '.join('%.1f,%.1f' % iso(*p) for p in pts)
        return '<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round" %s/>' % (d, fill, stroke, sw, extra)

    p = head('<radialGradient id="g" cx="78%" cy="18%" r="75%"><stop offset="0" stop-color="#036D4C" stop-opacity=".55"/><stop offset="1" stop-color="#036D4C" stop-opacity="0"/></radialGradient>')
    p += ['<rect width="%d" height="%d" fill="%s"/>' % (W, H, INK), '<rect width="%d" height="%d" fill="url(#g)"/>' % (W, H)]
    # piso isometrico
    g = []
    y = -3.0
    while y <= 15.0:
        a, b = iso(-4, y, 0), iso(11, y, 0)
        g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (a + b))
        y += 1.1
    x = -4.0
    while x <= 11.0:
        a, b = iso(x, -3, 0), iso(x, 15, 0)
        g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (a + b))
        x += 1.25
    p.append('<g stroke="#ffffff" stroke-opacity=".055" stroke-width="1.4">' + ''.join(g) + '</g>')
    # escalones, de atras hacia adelante
    pasos = [('DIAGNÓSTICO', 'Cómo opera hoy tu empresa'), ('DISEÑO DE LA SOLUCIÓN', 'Master Plan por fases'),
             ('IMPLEMENTACIÓN', 'Sesiones, minutas y acuerdos'), ('CAPACITACIÓN', 'Tu equipo, dueño del sistema'),
             ('ACOMPAÑAMIENTO', 'Salida en vivo por etapas')]
    for i in range(N - 1, -1, -1):
        y0, y1, z = (N - 1 - i) * T, (N - i) * T, (i + 1) * Hh
        top = lerp_hex('#04503a', '#0c9f72', i / (N - 1.0))
        p.append(poly([(Wd, y0, 0), (Wd, y1, 0), (Wd, y1, z), (Wd, y0, z)], lerp_hex(top, '#000000', .66)))
        p.append(poly([(0, y0, z), (Wd, y0, z), (Wd, y1, z), (0, y1, z)], top))
        p.append(poly([(0, y1, z - Hh), (Wd, y1, z - Hh), (Wd, y1, z), (0, y1, z)], lerp_hex(top, '#000000', .40)))
        bx, by = iso(0.42, y0 + 1.55, z)
        p.append('<text transform="matrix(%.4f 0.5 %.4f 0.5 %.1f %.1f)" font-family="Poppins" font-weight="300" font-size="66" fill="#ffffff" fill-opacity=".92">%02d</text>' % (C, -C, bx, by, i + 1))
    # ruta dorada
    xg = Wd * 0.74
    pts = [(xg, N * T + 1.0, 0), (xg, N * T, 0)]
    for i in range(N):
        y0, y1, z = (N - 1 - i) * T, (N - i) * T, (i + 1) * Hh
        pts += [(xg, y1, z), (xg, y0, z)]
    pts[-1] = (xg, 0.95, N * Hh)
    d = ' '.join('%.1f,%.1f' % iso(*q) for q in pts)
    p.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>' % (d, GOLD))
    sx, sy = iso(*pts[0])
    p.append('<circle cx="%.1f" cy="%.1f" r="9" fill="%s" stroke="%s" stroke-width="4"/>' % (sx, sy, INK, GOLD))
    ex, ey = iso(*pts[-1])
    p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="4" stroke-linecap="round"/>' % (ex, ey, ex, ey - 128, GOLD))
    p.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (ex, ey - 128, ex + 62, ey - 106, ex, ey - 84, GOLD))
    p.append('<circle cx="%.1f" cy="%.1f" r="8" fill="%s"/>' % (ex, ey, GOLD))
    p.append('<text x="%.1f" y="%.1f" font-size="19" font-weight="600" letter-spacing="7" fill="%s">GO-LIVE</text>' % (ex + 80, ey - 99, GOLD))
    # etiquetas a la izquierda de cada huella
    for i in range(N):
        y0, z = (N - 1 - i) * T, (i + 1) * Hh
        lx, ly = iso(0, y0 + T / 2.0, z)
        p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ffffff" stroke-opacity=".45" stroke-width="1.6"/>' % (lx - 16, ly, lx - 96, ly))
        p.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s"/>' % (lx - 16, ly, GOLD))
        p.append('<text x="%.1f" y="%.1f" text-anchor="end" font-size="23" font-weight="600" letter-spacing="6" fill="#ffffff">%s</text>' % (lx - 116, ly - 3, pasos[i][0]))
        p.append('<text x="%.1f" y="%.1f" text-anchor="end" font-family="Poppins" font-weight="300" font-size="21" fill="%s">%s</text>' % (lx - 116, ly + 29, SILVER, pasos[i][1]))
    p += masthead('01', 'Metodología Step by Step: cinco pasos, una salida en vivo por etapas', '#ffffff', SILVER, GOLD)
    save('fig01_step_by_step', p)


# ------------------------------------------------------------------ FIG. 02
def fig02():
    cx, cy, R1, R2 = 1585.0, 660.0, 255.0, 430.0
    mods = ['VENTAS', 'CRM', 'COMPRAS', 'INVENTARIO', 'FABRICACIÓN', 'CONTABILIDAD', 'CFDI 4.0', 'NÓMINA', 'PROYECTOS', 'PUNTO DE VENTA']
    p = head()
    p.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, IVORY))
    for r, o in ((560, .05), (690, .04), (830, .03)):
        p.append('<circle cx="%.0f" cy="%.0f" r="%d" fill="none" stroke="%s" stroke-opacity="%s" stroke-width="1.5"/>' % (cx, cy, r, INK, o * 3))
    p.append('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="none" stroke="%s" stroke-opacity=".30" stroke-width="1.6" stroke-dasharray="3 11"/>' % (cx, cy, R1, INK))
    p.append('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="none" stroke="%s" stroke-opacity=".55" stroke-width="1.8"/>' % (cx, cy, R2, INK))
    n = len(mods)
    for k, m in enumerate(mods):
        a = math.radians(-90 + k * 360.0 / n)
        ca, sa = math.cos(a), math.sin(a)
        gold = (m == 'CFDI 4.0')
        p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-opacity=".32" stroke-width="1.6"/>' % (cx + ca * 158, cy + sa * 158, cx + ca * (R2 - 36), cy + sa * (R2 - 36), INK))
        p.append('<circle cx="%.1f" cy="%.1f" r="6.5" fill="%s"/>' % (cx + ca * R1, cy + sa * R1, GOLD if gold else JADE))
        nx, ny = cx + ca * R2, cy + sa * R2
        if gold:
            p.append('<circle cx="%.1f" cy="%.1f" r="38" fill="%s"/>' % (nx, ny, GOLD))
            p.append('<circle cx="%.1f" cy="%.1f" r="11" fill="%s"/>' % (nx, ny, INK))
        else:
            p.append('<circle cx="%.1f" cy="%.1f" r="34" fill="%s" stroke="%s" stroke-width="2.6"/>' % (nx, ny, IVORY, INK))
            p.append('<circle cx="%.1f" cy="%.1f" r="10" fill="%s"/>' % (nx, ny, JADE))
        tx, ty = cx + ca * (R2 + 66), cy + sa * (R2 + 66) + 9
        anchor = 'start' if ca > 0.25 else ('end' if ca < -0.25 else 'middle')
        if anchor == 'middle':
            ty += 14 if sa > 0 else -10
        p.append('<text x="%.1f" y="%.1f" text-anchor="%s" font-size="23" font-weight="600" letter-spacing="6" fill="%s">%s</text>' % (tx, ty, anchor, INK, m))
    p.append('<circle cx="%.0f" cy="%.0f" r="150" fill="%s"/>' % (cx, cy, JADE))
    p.append('<circle cx="%.0f" cy="%.0f" r="132" fill="none" stroke="%s" stroke-width="1.6"/>' % (cx, cy, GOLD))
    p.append('<text x="%.0f" y="%.0f" text-anchor="middle" font-size="19" font-weight="600" letter-spacing="7" fill="%s">ODOO</text>' % (cx, cy - 34, GOLD))
    p.append('<text x="%.0f" y="%.0f" text-anchor="middle" font-size="21" font-weight="600" letter-spacing="5" fill="#ffffff">UNA SOLA</text>' % (cx, cy + 6))
    p.append('<text x="%.0f" y="%.0f" text-anchor="middle" font-size="21" font-weight="600" letter-spacing="5" fill="#ffffff">BASE DE DATOS</text>' % (cx, cy + 40))
    # dato grande a la izquierda
    p.append('<text x="128" y="760" font-family="Poppins" font-weight="300" font-size="430" fill="%s">1</text>' % JADE)
    p.append('<line x1="400" y1="560" x2="400" y2="760" stroke="%s" stroke-width="3"/>' % GOLD)
    p.append('<text x="436" y="612" font-family="Poppins" font-weight="300" font-size="46" fill="%s">base de datos</text>' % INK)
    p.append('<text x="436" y="676" font-family="Poppins" font-weight="300" font-size="46" fill="%s">para toda</text>' % INK)
    p.append('<text x="436" y="740" font-family="Poppins" font-weight="300" font-size="46" fill="%s">la operación</text>' % INK)
    p += masthead('02', 'Ventas, inventario, fiscal y finanzas hablan entre sí, sin capturar dos veces', INK, '#6b6b6b', JADE)
    save('fig02_una_base', p)


# ------------------------------------------------------------------ FIG. 03
def fig03():
    rnd = random.Random(13)
    p = head('<radialGradient id="j" cx="12%" cy="0%" r="130%"><stop offset="0" stop-color="#0b8a63"/><stop offset=".45" stop-color="#036D4C"/><stop offset="1" stop-color="#023f2d"/></radialGradient>'
             '<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur in="SourceAlpha" stdDeviation="26"/><feOffset dy="34"/><feComponentTransfer><feFuncA type="linear" slope=".45"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    p.append('<rect width="%d" height="%d" fill="url(#j)"/>' % (W, H))
    for r in range(1, 12):
        p.append('<circle cx="1840" cy="640" r="%d" fill="none" stroke="#ffffff" stroke-opacity=".07" stroke-width="1.4"/>' % (r * 118))
    tx, ty = 1530.0, 640.0
    docs = []
    tries = 0
    while len(docs) < 13 and tries < 4000:
        tries += 1
        x, y = rnd.uniform(210, 900), rnd.uniform(300, 880)
        if all((x - a) ** 2 + (y - b) ** 2 > 158 ** 2 for a, b, _ in docs):
            docs.append((x, y, rnd.uniform(-17, 17)))
    curves, icons = [], []
    for x, y, rot in docs:
        c1x, c2x = x + (tx - x) * 0.45, x + (tx - x) * 0.72
        curves.append('<path d="M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f"/>' % (x + 46, y, c1x, y, c2x, ty, tx, ty))
        icons.append('<g transform="translate(%.1f %.1f) rotate(%.1f)"><rect x="-52" y="-68" width="104" height="136" rx="7" fill="#04563d" stroke="#ffffff" stroke-opacity=".8" stroke-width="2.2"/>'
                     '<line x1="-30" y1="-36" x2="14" y2="-36" stroke="%s" stroke-width="4" stroke-linecap="round"/>'
                     '<g stroke="#ffffff" stroke-opacity=".55" stroke-width="2.4" stroke-linecap="round"><line x1="-30" y1="-10" x2="30" y2="-10"/><line x1="-30" y1="10" x2="30" y2="10"/><line x1="-30" y1="30" x2="8" y2="30"/></g></g>' % (x, y, rot, GOLD))
    p.append('<g fill="none" stroke="#ffffff" stroke-opacity=".34" stroke-width="1.8">' + ''.join(curves) + '</g>')
    p += icons
    p.append('<circle cx="%.0f" cy="%.0f" r="10" fill="%s"/>' % (tx, ty, GOLD))
    # tablero
    X, Y, CW, CH = 1560, 300, 660, 680
    p.append('<g filter="url(#sh)"><rect x="%d" y="%d" width="%d" height="%d" rx="20" fill="%s"/></g>' % (X, Y, CW, CH, IVORY))
    p.append('<text x="%d" y="%d" font-size="18" font-weight="600" letter-spacing="6" fill="%s">TABLERO DE DIRECCIÓN</text>' % (X + 48, Y + 70, INK))
    p.append('<circle cx="%d" cy="%d" r="7" fill="%s"/>' % (X + CW - 54, Y + 63, JADE))
    p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-opacity=".16" stroke-width="1.6"/>' % (X + 48, Y + 100, X + CW - 48, Y + 100, INK))
    for k, lab in enumerate(['VENTAS', 'COBRANZA', 'INVENTARIO']):
        kx = X + 48 + k * 196
        p.append('<text x="%d" y="%d" font-size="14" font-weight="600" letter-spacing="4" fill="#6b6b6b">%s</text>' % (kx, Y + 146, lab))
        p.append('<rect x="%d" y="%d" width="%d" height="16" rx="8" fill="%s"/>' % (kx, Y + 166, (118, 92, 136)[k], INK))
        p.append('<rect x="%d" y="%d" width="%d" height="8" rx="4" fill="%s"/>' % (kx, Y + 196, (60, 78, 52)[k], JADE if k != 1 else GOLD))
    base, bars = Y + 520, [110, 150, 130, 182, 160, 206, 236]
    for k, hgt in enumerate(bars):
        bx = X + 60 + k * 80
        p.append('<rect x="%d" y="%d" width="46" height="%d" rx="5" fill="%s"/>' % (bx, base - hgt, hgt, GOLD if k == len(bars) - 1 else JADE))
    p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-opacity=".3" stroke-width="1.6"/>' % (X + 48, base + 1, X + CW - 48, base + 1, INK))
    line = ' '.join('%d,%d' % (X + 83 + k * 80, base - hgt - 46 + (10 if k % 2 else -6)) for k, hgt in enumerate(bars))
    p.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/>' % (line, INK))
    for k in range(3):
        p.append('<rect x="%d" y="%d" width="%d" height="10" rx="5" fill="%s" fill-opacity=".%s"/>' % (X + 48, Y + 572 + k * 30, (420, 520, 300)[k], INK, ('30', '18', '18')[k]))
    # cifras
    p.append('<text x="150" y="1110" font-family="Poppins" font-weight="300" font-size="150" fill="#ffffff">13</text>')
    p.append('<text x="372" y="1064" font-size="20" font-weight="600" letter-spacing="7" fill="#ffffff" fill-opacity=".8">REPORTES SUELTOS</text>')
    p.append('<text x="372" y="1104" font-family="Poppins" font-weight="300" font-size="24" fill="#ffffff" fill-opacity=".7">Excel, correos y capturas</text>')
    p.append('<text x="1180" y="1110" font-family="Poppins" font-weight="300" font-size="150" fill="%s">1</text>' % GOLD)
    p.append('<text x="1290" y="1064" font-size="20" font-weight="600" letter-spacing="7" fill="%s">TABLERO</text>' % GOLD)
    p.append('<text x="1290" y="1104" font-family="Poppins" font-weight="300" font-size="24" fill="#ffffff" fill-opacity=".7">la misma cifra para todos</text>')
    m = masthead('03', 'De trece reportes a un solo tablero', '#ffffff', '#cfe6dc', GOLD)
    m[2] = m[2].replace('y="1218"', 'y="1228"')
    m[3] = m[3].replace('y="1262"', 'y="1272"')
    p += m
    save('fig03_trece_a_uno', p)


if __name__ == '__main__':
    fig01(); fig02(); fig03()
    print('ok', sorted(f for f in os.listdir(OUT) if f.endswith('.png')))
