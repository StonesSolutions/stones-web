"""Segunda tanda: arte limpio para aperturas (sin rotulos) y Fig. 04 «Stones en cifras»."""
import math, os, subprocess
import make_diagramas as M
OUT, JADE, GOLD, SILVER, INK, IVORY = M.OUT, M.JADE, M.GOLD, M.SILVER, M.INK, M.IVORY


def save(name, parts, w):
    svg = os.path.join(OUT, name + '.svg')
    with open(svg, 'w', encoding='utf-8') as f:
        f.write('\n'.join(parts + ['</svg>']))
    subprocess.run(['rsvg-convert', '-w', str(w), svg, '-o', os.path.join(OUT, name + '.png')], check=True)
    subprocess.run(['rsvg-convert', '-w', '900', svg, '-o', os.path.join(OUT, '_prev_' + name + '.png')], check=True)


def hero_escalera():
    W, H, S, C = 2400, 1350, 88.0, 0.8660254
    ox, oy = 1668.0, 518.0
    Wd, T, Hh, N = 5.0, 2.2, 1.0, 5

    def iso(x, y, z):
        return (ox + (x - y) * C * S, oy + (x + y) * 0.5 * S - z * S)

    def poly(pts, fill):
        d = ' '.join('%.1f,%.1f' % iso(*q) for q in pts)
        return '<polygon points="%s" fill="%s" stroke="rgba(255,255,255,.30)" stroke-width="1.6" stroke-linejoin="round"/>' % (d, fill)

    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Poppins, sans-serif">' % (W, H, W, H),
         '<defs><radialGradient id="g" cx="72%" cy="22%" r="80%"><stop offset="0" stop-color="#036D4C" stop-opacity=".62"/><stop offset="1" stop-color="#036D4C" stop-opacity="0"/></radialGradient></defs>',
         '<rect width="%d" height="%d" fill="%s"/>' % (W, H, INK), '<rect width="%d" height="%d" fill="url(#g)"/>' % (W, H)]
    g = []
    y = -8.0
    while y <= 22.0:
        a, b = iso(-12, y, 0), iso(16, y, 0)
        g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (a + b))
        y += 1.1
    x = -12.0
    while x <= 16.0:
        a, b = iso(x, -8, 0), iso(x, 22, 0)
        g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (a + b))
        x += 1.25
    p.append('<g stroke="#ffffff" stroke-opacity=".06" stroke-width="1.4">' + ''.join(g) + '</g>')
    for i in range(N - 1, -1, -1):
        y0, y1, z = (N - 1 - i) * T, (N - i) * T, (i + 1) * Hh
        top = M.lerp_hex('#04503a', '#0c9f72', i / (N - 1.0))
        p.append(poly([(Wd, y0, 0), (Wd, y1, 0), (Wd, y1, z), (Wd, y0, z)], M.lerp_hex(top, '#000000', .66)))
        p.append(poly([(0, y0, z), (Wd, y0, z), (Wd, y1, z), (0, y1, z)], top))
        p.append(poly([(0, y1, z - Hh), (Wd, y1, z - Hh), (Wd, y1, z), (0, y1, z)], M.lerp_hex(top, '#000000', .40)))
        bx, by = iso(0.42, y0 + 1.55, z)
        p.append('<text transform="matrix(%.4f 0.5 %.4f 0.5 %.1f %.1f)" font-weight="300" font-size="72" fill="#ffffff" fill-opacity=".7">%02d</text>' % (C, -C, bx, by, i + 1))
    xg = Wd * 0.74
    pts = [(xg, N * T + 6.0, 0), (xg, N * T, 0)]
    for i in range(N):
        y0, y1, z = (N - 1 - i) * T, (N - i) * T, (i + 1) * Hh
        pts += [(xg, y1, z), (xg, y0, z)]
    pts[-1] = (xg, 0.95, N * Hh)
    d = ' '.join('%.1f,%.1f' % iso(*q) for q in pts)
    p.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="5.5" stroke-linejoin="round" stroke-linecap="round"/>' % (d, GOLD))
    ex, ey = iso(*pts[-1])
    p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="4.5" stroke-linecap="round"/>' % (ex, ey, ex, ey - 140, GOLD))
    p.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (ex, ey - 140, ex + 68, ey - 116, ex, ey - 92, GOLD))
    p.append('<circle cx="%.1f" cy="%.1f" r="9" fill="%s"/>' % (ex, ey, GOLD))
    save('hero_escalera', p, 2400)


def hero_orbita():
    W, H = 1600, 2000
    cx, cy, R1, R2 = 800.0, 980.0, 320.0, 540.0
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H),
         '<defs><radialGradient id="j" cx="50%" cy="42%" r="85%"><stop offset="0" stop-color="#0a7a57"/><stop offset=".5" stop-color="#03543b"/><stop offset="1" stop-color="#012a1e"/></radialGradient></defs>',
         '<rect width="%d" height="%d" fill="url(#j)"/>' % (W, H)]
    for r in (700, 870, 1050, 1240):
        p.append('<circle cx="%.0f" cy="%.0f" r="%d" fill="none" stroke="#ffffff" stroke-opacity=".08" stroke-width="1.6"/>' % (cx, cy, r))
    p.append('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="none" stroke="#ffffff" stroke-opacity=".4" stroke-width="1.8" stroke-dasharray="3 12"/>' % (cx, cy, R1))
    p.append('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="none" stroke="#ffffff" stroke-opacity=".6" stroke-width="2"/>' % (cx, cy, R2))
    n = 10
    for k in range(n):
        a = math.radians(-90 + k * 360.0 / n)
        ca, sa = math.cos(a), math.sin(a)
        gold = (k == 6)
        p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ffffff" stroke-opacity=".34" stroke-width="1.8"/>' % (cx + ca * 196, cy + sa * 196, cx + ca * (R2 - 44), cy + sa * (R2 - 44)))
        p.append('<circle cx="%.1f" cy="%.1f" r="8" fill="%s"/>' % (cx + ca * R1, cy + sa * R1, GOLD if gold else '#ffffff'))
        nx, ny = cx + ca * R2, cy + sa * R2
        if gold:
            p.append('<circle cx="%.1f" cy="%.1f" r="48" fill="%s"/><circle cx="%.1f" cy="%.1f" r="14" fill="%s"/>' % (nx, ny, GOLD, nx, ny, INK))
        else:
            p.append('<circle cx="%.1f" cy="%.1f" r="42" fill="#02402d" stroke="#ffffff" stroke-opacity=".9" stroke-width="2.8"/><circle cx="%.1f" cy="%.1f" r="12" fill="#ffffff"/>' % (nx, ny, nx, ny))
    p.append('<circle cx="%.0f" cy="%.0f" r="188" fill="%s"/>' % (cx, cy, IVORY))
    p.append('<circle cx="%.0f" cy="%.0f" r="166" fill="none" stroke="%s" stroke-width="2"/>' % (cx, cy, GOLD))
    p.append('<circle cx="%.0f" cy="%.0f" r="30" fill="%s"/>' % (cx, cy, JADE))
    save('hero_orbita', p, 1600)


def fig04():
    W, H = M.W, M.H
    p = M.head('<radialGradient id="j" cx="12%" cy="0%" r="130%"><stop offset="0" stop-color="#0b8a63"/><stop offset=".45" stop-color="#036D4C"/><stop offset="1" stop-color="#023f2d"/></radialGradient>')
    p.append('<rect width="%d" height="%d" fill="url(#j)"/>' % (W, H))
    cx, cy, r = 640.0, 650.0, 262.0
    for k in range(1, 9):
        p.append('<circle cx="%.0f" cy="%.0f" r="%d" fill="none" stroke="#ffffff" stroke-opacity=".06" stroke-width="1.4"/>' % (cx, cy, r + 60 + k * 110))
    p.append('<circle cx="%.0f" cy="%.0f" r="%.0f" fill="none" stroke="#ffffff" stroke-opacity=".16" stroke-width="28"/>' % (cx, cy, r))
    frac = 0.88
    a1 = math.radians(-90 + 360 * frac)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    p.append('<path d="M%.1f,%.1f A%.0f,%.0f 0 1 1 %.1f,%.1f" fill="none" stroke="%s" stroke-width="28" stroke-linecap="round"/>' % (cx, cy - r, r, r, x1, y1, GOLD))
    p.append('<text x="%.0f" y="%.0f" text-anchor="middle" font-size="21" font-weight="600" letter-spacing="8" fill="%s">MÁS DE</text>' % (cx, cy - 92, GOLD))
    p.append('<text x="%.0f" y="%.0f" text-anchor="middle" font-family="Poppins" font-weight="300" font-size="168" fill="#ffffff">88%%</text>' % (cx, cy + 58))
    p.append('<text x="%.0f" y="%.0f" text-anchor="middle" font-size="21" font-weight="600" letter-spacing="8" fill="#ffffff" fill-opacity=".85">RETENCIÓN</text>' % (cx, cy + 118))
    p.append('<text x="%.0f" y="%.0f" text-anchor="middle" font-size="21" font-weight="600" letter-spacing="8" fill="#ffffff" fill-opacity=".85">DE CLIENTES</text>' % (cx, cy + 152))
    rows = [('+100', 'PROYECTOS DE IMPLEMENTACIÓN', 'en empresas mexicanas'),
            ('+850', 'USUARIOS CONECTADOS A ODOO', 'trabajando sobre la misma información'),
            ('2023', 'AÑO DE FUNDACIÓN', 'sin capital externo')]
    X0, Y0, DY = 1180, 360, 236
    for k, (num, lab, sub) in enumerate(rows):
        yb = Y0 + k * DY
        p.append('<line x1="%d" y1="%d" x2="2260" y2="%d" stroke="#ffffff" stroke-opacity=".22" stroke-width="1.6"/>' % (X0, yb - 150, yb - 150))
        p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="150" fill="%s">%s</text>' % (X0, yb, GOLD if k == 0 else '#ffffff', num))
        p.append('<text x="%d" y="%d" font-size="22" font-weight="600" letter-spacing="6" fill="#ffffff">%s</text>' % (X0 + 480, yb - 62, lab))
        p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="25" fill="#ffffff" fill-opacity=".72">%s</text>' % (X0 + 480, yb - 20, sub))
    yb = Y0 + 2 * DY + 86
    p.append('<line x1="%d" y1="%d" x2="2260" y2="%d" stroke="#ffffff" stroke-opacity=".22" stroke-width="1.6"/>' % (X0, yb, yb))
    px = X0
    for txt, wd, gold in (('ODOO GOLD PARTNER', 330, True), ('CERTIFICADOS EN 16 · 17 · 18 · 19', 520, False)):
        p.append('<rect x="%d" y="%d" width="%d" height="58" rx="29" fill="%s" stroke="%s" stroke-width="2"/>' % (px, yb + 44, wd, GOLD if gold else 'none', GOLD if gold else 'rgba(255,255,255,.7)'))
        p.append('<text x="%d" y="%d" text-anchor="middle" font-size="18" font-weight="600" letter-spacing="5" fill="%s">%s</text>' % (px + wd / 2, yb + 80, INK if gold else '#ffffff', txt))
        px += wd + 26
    m = M.masthead('04', 'Stones Business Group en cifras', '#ffffff', '#cfe6dc', GOLD)
    p += m
    M.save('fig04_cifras', p)


hero_escalera(); hero_orbita(); fig04()
print('ok')
