"""Opciones B y C del logotipo SBS · Stone by Stone, pensadas como cabecera de periodico / revista."""
import os, subprocess
from glyphs import text_path
import sbs_logo as L

JADE, GOLD, SILVER, INK, IVORY = L.JADE, L.GOLD, L.SILVER, L.INK, L.IVORY
F, CAP = L.F_MAIN, L.CAP
HERE = os.path.dirname(os.path.abspath(__file__))


def tpath(t, cap, x, base, track, color, anchor='start'):
    _, w = text_path(t, F, cap / CAP, 0, 0, track)
    x0 = x - (w / 2.0 if anchor == 'middle' else (w if anchor == 'end' else 0))
    d, w = text_path(t, F, cap / CAP, x0, base, track)
    return '<path d="%s" fill="%s"/>' % (d, color), w


def cabecera(x, y, W, main, acc, fecha=True):
    """Opcion B. Cabecera de periodico: filete con el isotipo al centro, SBS, descriptor y doble filete. Devuelve (svg, alto)."""
    u = W / 600.0
    cx = x + W / 2.0
    p = []
    yy = y + 30 * u
    p.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"/>' % (x, yy, cx - 46 * u, yy, main, 1.3 * u))
    p.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"/>' % (cx + 46 * u, yy, x + W, yy, main, 1.3 * u))
    p.append(L.isotype(cx, yy, 60 * u, main))
    s, w = tpath('SBS', 138 * u, cx, y + 240 * u, 0.42, main, 'middle')
    p.append(s)
    tr = L._fit('STONE BY STONE', F, 17 * u, 392 * u)
    s, _ = tpath('STONE BY STONE', 17 * u, cx, y + 290 * u, tr, acc, 'middle')
    p.append(s)
    p.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (x, y + 318 * u, W, 5 * u, main))
    p.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (x, y + 329 * u, W, 1.3 * u, main))
    h = 331 * u
    if fecha:
        s, _ = tpath('CIUDAD DE MÉXICO', 7.6 * u, x, y + 353 * u, 0.26, main)
        p.append(s)
        s, _ = tpath('EDICIÓN DIARIA', 7.6 * u, cx, y + 353 * u, 0.26, acc, 'middle')
        p.append(s)
        s, _ = tpath('STONES BUSINESS GROUP', 7.6 * u, x + W, y + 353 * u, 0.26, main, 'end')
        p.append(s)
        p.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (x, y + 369 * u, W, 1.3 * u, main))
        h = 371 * u
    return ''.join(p), h


def caja(x, y, H, bloque, banda, letras, flecha):
    """Opcion C. Caja editorial: banda con la flecha + bloque con SBS y el descriptor. Devuelve (svg, ancho)."""
    u = H / 200.0
    bw = 74 * u
    _, w = text_path('SBS', F, 86 * u / CAP, 0, 0, 0.26)
    W = bw + 46 * u + w + 46 * u
    p = ['<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (x, y, bw, H, banda),
         '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (x + bw, y, W - bw, H, bloque),
         L.arrow(x + bw / 2.0, y + H / 2.0, 132 * u, flecha)]
    xt = x + bw + 46 * u
    s, w = tpath('SBS', 86 * u, xt, y + 124 * u, 0.26, letras)
    p.append(s)
    p.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (xt, y + 144 * u, w, 1.4 * u, letras))
    tr = L._fit('STONE BY STONE', F, 11.5 * u, w)
    s, _ = tpath('STONE BY STONE', 11.5 * u, xt, y + 171 * u, tr, letras)
    p.append(s)
    return ''.join(p), W


def _bars(x, y, w, n, color, op, gap=13, h=4.2):
    out = []
    for i in range(n):
        ww = w * (0.62 if i == n - 1 else (0.94 if i % 3 == 1 else 1.0))
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="%s"/>' % (x, y + i * gap, ww, h, color, op))
    return ''.join(out)


def _rings(cx, cy, R, line, lo, solid, acc):
    out = []
    for k in range(1, 7):
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-opacity="%s" stroke-width="1.6"/>' % (cx, cy, R * (0.18 + 0.137 * k), line, lo))
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, R * 0.12, solid))
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="2.2"/>' % (cx, cy, R * 0.21, acc))
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx + R * 0.5, cy - R * 0.44, R * 0.05, acc))
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx - R * 0.72, cy + R * 0.3, R * 0.065, solid))
    return ''.join(out)


def _chart(x, y, w, h, color, acc):
    out = ['<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="%s" stroke-opacity=".45" stroke-width="1.6"/>' % (x, y, x, y + h, x + w, y + h, color)]
    pts = [(0, .78), (.14, .8), (.28, .74), (.42, .79), (.5, .76)]
    out.append('<polyline points="%s" fill="none" stroke="%s" stroke-opacity=".7" stroke-width="2.2"/>' % (' '.join('%.1f,%.1f' % (x + a * w, y + b * h) for a, b in pts), color))
    out.append('<path d="M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="%s" stroke-width="3.2" stroke-linecap="round"/>' % (x + .5 * w, y + .76 * h, x + .7 * w, y + .76 * h, x + .76 * w, y + .2 * h, x + .96 * w, y + .12 * h, color))
    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.6" stroke-dasharray="4 6"/>' % (x + .5 * w, y, x + .5 * w, y + h, acc))
    out.append('<circle cx="%.1f" cy="%.1f" r="7" fill="%s"/>' % (x + .96 * w, y + .12 * h, acc))
    return ''.join(out)


def board():
    W, SH, HEAD = 1600, 1010, 150
    H = HEAD + 3 * SH
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Montserrat, Poppins, sans-serif">' % (W, H, W, H),
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050807"/><stop offset=".6" stop-color="#03372a"/><stop offset="1" stop-color="#036D4C"/></linearGradient>'
         '<linearGradient id="g2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b0d0c"/><stop offset="1" stop-color="#04503a"/></linearGradient>'
         '<filter id="sh" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#000" flood-opacity=".45"/></filter></defs>',
         '<rect width="%d" height="%d" fill="%s"/>' % (W, H, INK)]
    p.append('<text x="70" y="78" font-size="22" font-weight="600" letter-spacing="8" fill="%s">SBS · STONE BY STONE</text>' % GOLD)
    p.append('<text x="70" y="116" font-family="Poppins" font-weight="300" font-size="30" fill="#ffffff">Tres opciones de logotipo, vistas como cabecera de una publicación</text>')
    names = [('A', 'ISOTIPO + SBS', 'El símbolo de STONES junto a la sigla. Sobrio y corporativo.'),
             ('B', 'CABECERA DE PERIÓDICO', 'Filetes, isotipo al centro y línea de edición, como primera plana.'),
             ('C', 'CAJA DE REVISTA', 'Un bloque sólido que se ancla en la esquina de cada portada.')]
    for i, (k, nm, desc) in enumerate(names):
        y0 = HEAD + i * SH
        p.append('<rect x="0" y="%d" width="%d" height="%d" fill="url(#g)"/>' % (y0, W, SH - 14))
        p.append('<text x="70" y="%d" font-family="Poppins" font-weight="300" font-size="96" fill="%s">%s</text>' % (y0 + 130, GOLD, k))
        p.append('<text x="160" y="%d" font-size="20" font-weight="600" letter-spacing="7" fill="#ffffff">%s</text>' % (y0 + 92, nm))
        p.append('<text x="160" y="%d" font-family="Poppins" font-weight="300" font-size="21" fill="#cfe6dc">%s</text>' % (y0 + 126, desc))
        # ---- logotipo
        lx, ly, lw = 70, y0 + 210, 800
        if k == 'A':
            b, w = L.horizontal(0, 0, 250, '#ffffff', GOLD)
            p.append('<g transform="translate(%.1f %.1f)">%s</g>' % (lx + (lw - w) / 2.0, ly + 150, b))
            b, w = L.inline(lx, y0 + SH - 118, 44, '#ffffff', GOLD)
            p.append(b)
        elif k == 'B':
            b, h = cabecera(lx + 70, ly + 20, 660, '#ffffff', GOLD)
            p.append(b)
            b, w = L.inline(lx, y0 + SH - 118, 44, '#ffffff', GOLD)
            p.append(b)
        else:
            b, w = caja(0, 0, 300, JADE, GOLD, '#ffffff', '#ffffff')
            p.append('<g transform="translate(%.1f %.1f)" filter="url(#sh)">%s</g>' % (lx + (lw - w) / 2.0, ly + 110, b))
            b, w = caja(lx, y0 + SH - 153, 70, JADE, GOLD, '#ffffff', '#ffffff')
            p.append(b)
        p.append('<text x="%d" y="%d" font-size="13" font-weight="600" letter-spacing="4" fill="%s">TAMAÑO PEQUEÑO</text>' % (lx, y0 + SH - 178, SILVER))
        # ---- portada de muestra
        mx, my, mw, mh = 980, y0 + 70, 540, 850
        if k == 'A':
            p.append('<g filter="url(#sh)"><rect x="%d" y="%d" width="%d" height="%d" fill="url(#g2)"/></g>' % (mx, my, mw, mh))
            p.append(L.inline(mx + 44, my + 62, 36, '#ffffff', GOLD)[0])
            p.append(_rings(mx + mw / 2.0, my + 330, 190, '#ffffff', '.38', '#0c9f72', GOLD))
            p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2.2"/>' % (mx + 44, my + 590, mx + 86, my + 590, GOLD))
            p.append('<text x="%d" y="%d" font-size="13" font-weight="600" letter-spacing="5" fill="%s">CASO DE ÉXITO</text>' % (mx + 100, my + 595, GOLD))
            p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="40" fill="#ffffff">Casos reales,</text>' % (mx + 42, my + 655))
            p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="40" fill="%s">resultados reales.</text>' % (mx + 42, my + 708, GOLD))
            p.append('<text x="%d" y="%d" font-size="10.5" font-weight="500" letter-spacing="4" fill="%s">STONES BUSINESS GROUP</text>' % (mx + 44, my + mh - 40, SILVER))
        elif k == 'B':
            p.append('<g filter="url(#sh)"><rect x="%d" y="%d" width="%d" height="%d" fill="%s"/></g>' % (mx, my, mw, mh, IVORY))
            b, h = cabecera(mx + 40, my + 16, mw - 80, INK, JADE)
            p.append(b)
            ty = my + 16 + h + 62
            p.append('<text x="%d" y="%d" font-size="11.5" font-weight="600" letter-spacing="4.5" fill="%s">CASO DE ÉXITO</text>' % (mx + 40, ty - 34, JADE))
            p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="400" font-size="37" fill="%s">De trece reportes</text>' % (mx + 38, ty + 12, INK))
            p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="400" font-size="37" fill="%s">a un solo tablero</text>' % (mx + 38, ty + 58, INK))
            p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="16.5" fill="#55585a">Cómo una operación ordena su información</text>' % (mx + 40, ty + 98))
            p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="16.5" fill="#55585a">y decide con cifras al minuto.</text>' % (mx + 40, ty + 122))
            cy = ty + 158
            p.append('<rect x="%d" y="%d" width="%d" height="1.2" fill="%s" fill-opacity=".35"/>' % (mx + 40, cy - 16, mw - 80, INK))
            p.append(_bars(mx + 40, cy + 6, 205, 18, INK, '.2'))
            p.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (mx + 275, cy, 225, 172, JADE))
            p.append(_chart(mx + 297, cy + 22, 181, 120, '#ffffff', GOLD))
            p.append(_bars(mx + 275, cy + 192, 225, 4, INK, '.2'))
        else:
            p.append('<g filter="url(#sh)"><rect x="%d" y="%d" width="%d" height="%d" fill="url(#g2)"/></g>' % (mx, my, mw, mh))
            p.append(caja(mx, my + 44, 112, '#ffffff', GOLD, JADE, '#ffffff')[0])
            p.append('<text x="%d" y="%d" text-anchor="end" font-size="10.5" font-weight="600" letter-spacing="4" fill="%s">EDICIÓN DIARIA</text>' % (mx + mw - 40, my + 92, GOLD))
            p.append('<text x="%d" y="%d" text-anchor="end" font-size="10.5" font-weight="500" letter-spacing="4" fill="#cfe6dc">22 · DIC · 2026</text>' % (mx + mw - 40, my + 114))
            p.append(_chart(mx + 60, my + 240, mw - 120, 250, '#ffffff', GOLD))
            p.append('<text x="%d" y="%d" font-size="13" font-weight="600" letter-spacing="5" fill="%s">CASO DE ÉXITO</text>' % (mx + 42, my + 590, GOLD))
            p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="500" font-size="50" fill="#ffffff">Casos reales,</text>' % (mx + 40, my + 660))
            p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="50" fill="#ffffff">resultados reales.</text>' % (mx + 40, my + 722))
            p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="17" fill="#cfe6dc">Antes y después de una implementación por fases.</text>' % (mx + 42, my + 768))
    p.append('</svg>')
    out = os.path.join(HERE, 'out', 'sbs_logo_opciones.svg')
    open(out, 'w', encoding='utf-8').write('\n'.join(p))
    subprocess.run(['rsvg-convert', '-w', '1600', out, '-o', os.path.join(HERE, 'out', 'sbs_logo_opciones.png')], check=True)


if __name__ == '__main__':
    board()
    print('ok')
