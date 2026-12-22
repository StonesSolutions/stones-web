"""Exploracion del nombre «Punta de Lanza»: cuatro rutas de logotipo y dos aplicaciones."""
import os, subprocess
from glyphs import text_path, glyph
import sbs_logo as L
from opciones import tpath, _bars, _chart
from proto_bc import arc_text

JADE, GOLD, SILVER, INK, IVORY = L.JADE, L.GOLD, L.SILVER, L.INK, L.IVORY
F, CAP = L.F_MAIN, L.CAP
HERE = os.path.dirname(os.path.abspath(__file__))
AR = L.ARROW['w'] / float(L.ARROW['h'])


def _w(t, cap, track):
    return text_path(t, F, cap / CAP, 0, 0, track)[1]


def _t(t, cap, x, base, track, color):
    d, w = text_path(t, F, cap / CAP, x, base, track)
    return '<path d="%s" fill="%s"/>' % (d, color), w


def linea(cx, base, cap, main, acc, track=0.36):
    """Ruta 1. Flecha + PUNTA de LANZA en una linea. Devuelve (svg, ancho)."""
    ah = cap * 1.95
    aw = ah * AR
    cd = cap * 0.44
    g = cap * 0.62
    wP, wD, wL = _w('PUNTA', cap, track), _w('DE', cd, 0.3), _w('LANZA', cap, track)
    total = aw + g + wP + g * 0.8 + wD + g * 0.8 + wL
    x = cx - total / 2.0
    p = [L.arrow(x + aw / 2.0, base - cap / 2.0, ah, acc)]
    x += aw + g
    p.append(_t('PUNTA', cap, x, base, track, main)[0]); x += wP + g * 0.8
    p.append(_t('DE', cd, x, base - (cap - cd) / 2.0, 0.3, acc)[0]); x += wD + g * 0.8
    p.append(_t('LANZA', cap, x, base, track, main)[0])
    return ''.join(p), total


def bloque(x, top, cap, main, acc, track=0.40):
    """Ruta 2. PUNTA sobre LANZA (cinco letras cada una) con la flecha a la izquierda. Devuelve (svg, ancho, alto)."""
    wP = _w('PUNTA', cap, track)
    trL = L._fit('LANZA', F, cap, wP)
    gap = cap * 0.66
    Ht = 2 * cap + gap
    ah = Ht * 1.06
    aw = ah * AR
    xt = x + aw + cap * 0.62
    p = [L.arrow(x + aw / 2.0, top + Ht / 2.0, ah, acc)]
    p.append(_t('PUNTA', cap, xt, top + cap, track, main)[0])
    ym = top + cap + gap / 2.0
    cd = cap * 0.24
    wD = _w('DE', cd, 0.4)
    p.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" fill-opacity=".6"/>' % (xt, ym - 0.6, wP / 2.0 - wD / 2.0 - cap * 0.2, 1.2, main))
    p.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" fill-opacity=".6"/>' % (xt + wP / 2.0 + wD / 2.0 + cap * 0.2, ym - 0.6, wP / 2.0 - wD / 2.0 - cap * 0.2, 1.2, main))
    p.append(_t('DE', cd, xt + wP / 2.0 - wD / 2.0, ym + cd / 2.0, 0.4, acc)[0])
    p.append(_t('LANZA', cap, xt, top + 2 * cap + gap, trL, main)[0])
    return ''.join(p), (xt + wP) - x, Ht


def flecha_a(cx, base, cap, main, acc, track=0.40):
    """Ruta 3. La flecha remata PUNTA en lugar de la A final. Devuelve (svg, ancho)."""
    size = cap / CAP
    ah = cap * 1.42
    aw = ah * AR
    cd = cap * 0.44
    g = cap * 0.62
    wP = _w('PUNT', cap, track)
    wD, wL = _w('DE', cd, 0.3), _w('LANZA', cap, track)
    total = wP + track * size * 0.75 + aw + g + wD + g * 0.8 + wL
    x = cx - total / 2.0
    p = [_t('PUNT', cap, x, base, track, main)[0]]
    x += wP + track * size * 0.75
    p.append(L.arrow(x + aw / 2.0, base - ah / 2.0, ah, acc)); x += aw + g
    p.append(_t('DE', cd, x, base - (cap - cd) / 2.0, 0.3, acc)[0]); x += wD + g * 0.8
    p.append(_t('LANZA', cap, x, base, track, main)[0])
    return ''.join(p), total


def sello(cx, cy, D, main, acc):
    """Ruta 4. Sello para foto de perfil."""
    sw = D * 0.016
    p = ['<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, D / 2.0 - sw / 2.0, main, sw),
         '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, D * 0.36, main, sw * 0.6)]
    cap = D * 0.056
    rb = D * 0.402
    p.append(arc_text('PUNTA DE LANZA', cap, cx, cy, rb, 0.46, main))
    p.append(arc_text('STONES BUSINESS GROUP', cap * 0.8, cx, cy, rb + cap * 0.8, 0.36, acc, bottom=True))
    for sgn in (-1, 1):
        p.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>' % (cx + sgn * (rb + cap / 2.0), cy, D * 0.008, acc))
    p.append(L.arrow(cx, cy, D * 0.46, acc))
    return ''.join(p)


def board():
    W, HEAD, RH, R3 = 1600, 150, 590, 980
    H = HEAD + 2 * RH + R3
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Montserrat, Poppins, sans-serif">' % (W, H, W, H),
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050807"/><stop offset=".6" stop-color="#03372a"/><stop offset="1" stop-color="#036D4C"/></linearGradient>'
         '<linearGradient id="g2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b0d0c"/><stop offset="1" stop-color="#04503a"/></linearGradient>'
         '<filter id="sh" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#000" flood-opacity=".45"/></filter></defs>',
         '<rect width="%d" height="%d" fill="%s"/>' % (W, H, INK)]
    p.append('<text x="70" y="78" font-size="22" font-weight="600" letter-spacing="8" fill="%s">PUNTA DE LANZA</text>' % GOLD)
    p.append('<text x="70" y="116" font-family="Poppins" font-weight="300" font-size="28" fill="#ffffff">Cuatro rutas de logotipo con la flecha de STONES</text>')
    cells = [('1', 'EN LÍNEA', 'La flecha abre el nombre, como en una cabecera.'),
             ('2', 'BLOQUE', 'Dos palabras de cinco letras, una sobre otra.'),
             ('3', 'LA FLECHA ES LA «A»', 'La punta remata la palabra PUNTA.'),
             ('4', 'SELLO', 'Para foto de perfil y firma.')]
    for i, (k, nm, desc) in enumerate(cells):
        x0 = (i % 2) * 800
        y0 = HEAD + (i // 2) * RH
        p.append('<rect x="%d" y="%d" width="788" height="%d" fill="url(#g)"/>' % (x0 + 6, y0 + 6, RH - 12))
        p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="50" fill="%s">%s</text>' % (x0 + 44, y0 + 84, GOLD, k))
        p.append('<text x="%d" y="%d" font-size="18" font-weight="600" letter-spacing="6" fill="#ffffff">%s</text>' % (x0 + 104, y0 + 62, nm))
        p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="20" fill="#cfe6dc">%s</text>' % (x0 + 104, y0 + 92, desc))
        cx, cy = x0 + 400, y0 + 330
        if k == '1':
            p.append(linea(cx, cy + 22, 46, '#ffffff', GOLD)[0])
            s, _ = tpath('NEGOCIOS · TECNOLOGÍA · MÉTODO', 10.5, cx, cy + 96, 0.5, GOLD, 'middle')
            p.append(s)
            p.append(linea(cx, y0 + RH - 70, 19, '#ffffff', GOLD)[0])
        elif k == '2':
            _, bw, bh = bloque(0, 0, 72, '#fff', GOLD)
            p.append(bloque(cx - bw / 2.0, cy - bh / 2.0 - 14, 72, '#ffffff', GOLD)[0])
            _, bw2, bh2 = bloque(0, 0, 20, '#fff', GOLD)
            p.append(bloque(cx - bw2 / 2.0, y0 + RH - 100, 20, '#ffffff', GOLD)[0])
        elif k == '3':
            p.append(flecha_a(cx, cy + 26, 50, '#ffffff', GOLD)[0])
            s, _ = tpath('NEGOCIOS · TECNOLOGÍA · MÉTODO', 10.5, cx, cy + 100, 0.5, GOLD, 'middle')
            p.append(s)
            p.append(flecha_a(cx, y0 + RH - 66, 20, '#ffffff', GOLD)[0])
        else:
            p.append(sello(cx, cy + 34, 380, '#ffffff', GOLD))
    # ---- aplicaciones
    y0 = HEAD + 2 * RH
    p.append('<rect x="6" y="%d" width="1588" height="%d" fill="url(#g)"/>' % (y0 + 6, R3 - 12))
    p.append('<text x="50" y="%d" font-size="18" font-weight="600" letter-spacing="6" fill="#ffffff">CÓMO SE VERÍA</text>' % (y0 + 62))
    p.append('<text x="50" y="%d" font-family="Poppins" font-weight="300" font-size="20" fill="#cfe6dc">Primera plana con la ruta 1 y portada de revista con la ruta 2.</text>' % (y0 + 92))
    # primera plana
    mx, my, mw, mh = 140, y0 + 130, 560, 790
    p.append('<g filter="url(#sh)"><rect x="%d" y="%d" width="%d" height="%d" fill="%s"/></g>' % (mx, my, mw, mh, IVORY))
    p.append('<rect x="%d" y="%d" width="%d" height="1.3" fill="%s"/>' % (mx + 38, my + 36, mw - 76, INK))
    p.append(linea(mx + mw / 2.0, my + 112, 27, INK, JADE)[0])
    s, _ = tpath('NEGOCIOS · TECNOLOGÍA · MÉTODO', 8.2, mx + mw / 2.0, my + 158, 0.5, JADE, 'middle')
    p.append(s)
    p.append('<rect x="%d" y="%d" width="%d" height="4.2" fill="%s"/>' % (mx + 38, my + 180, mw - 76, INK))
    p.append('<rect x="%d" y="%d" width="%d" height="1.2" fill="%s"/>' % (mx + 38, my + 189, mw - 76, INK))
    s, _ = tpath('CIUDAD DE MÉXICO', 6, mx + 38, my + 208, 0.22, INK); p.append(s)
    s, _ = tpath('EDICIÓN DIARIA', 6, mx + mw / 2.0, my + 208, 0.22, JADE, 'middle'); p.append(s)
    s, _ = tpath('STONES BUSINESS GROUP', 6, mx + mw - 38, my + 208, 0.22, INK, 'end'); p.append(s)
    p.append('<rect x="%d" y="%d" width="%d" height="1.2" fill="%s"/>' % (mx + 38, my + 220, mw - 76, INK))
    ty = my + 292
    p.append('<text x="%d" y="%d" font-size="11.5" font-weight="600" letter-spacing="4.5" fill="%s">CASO DE ÉXITO</text>' % (mx + 38, ty - 32, JADE))
    p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="400" font-size="38" fill="%s">De trece reportes</text>' % (mx + 36, ty + 14, INK))
    p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="400" font-size="38" fill="%s">a un solo tablero</text>' % (mx + 36, ty + 62, INK))
    p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="17" fill="#55585a">Cómo una operación ordena su información</text>' % (mx + 38, ty + 102))
    p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="17" fill="#55585a">y decide con cifras al minuto.</text>' % (mx + 38, ty + 127))
    cy = ty + 164
    p.append('<rect x="%d" y="%d" width="%d" height="1.2" fill="%s" fill-opacity=".35"/>' % (mx + 38, cy - 16, mw - 76, INK))
    p.append(_bars(mx + 38, cy + 6, 215, 20, INK, '.2'))
    p.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (mx + 288, cy, 234, 184, JADE))
    p.append(_chart(mx + 310, cy + 22, 190, 132, '#ffffff', GOLD))
    p.append(_bars(mx + 288, cy + 206, 234, 5, INK, '.2'))
    # portada de revista
    mx, my, mw, mh = 900, y0 + 130, 560, 790
    p.append('<g filter="url(#sh)"><rect x="%d" y="%d" width="%d" height="%d" fill="url(#g2)"/></g>' % (mx, my, mw, mh))
    p.append(bloque(mx + 44, my + 48, 30, '#ffffff', GOLD)[0])
    p.append('<text x="%d" y="%d" text-anchor="end" font-size="10.5" font-weight="600" letter-spacing="4" fill="%s">EDICIÓN DIARIA</text>' % (mx + mw - 44, my + 72, GOLD))
    p.append('<text x="%d" y="%d" text-anchor="end" font-size="10.5" font-weight="500" letter-spacing="4" fill="#cfe6dc">22 · DIC · 2026</text>' % (mx + mw - 44, my + 94))
    p.append(_chart(mx + 60, my + 240, mw - 120, 240, '#ffffff', GOLD))
    p.append('<text x="%d" y="%d" font-size="13" font-weight="600" letter-spacing="5" fill="%s">CASO DE ÉXITO</text>' % (mx + 46, my + 566, GOLD))
    p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="500" font-size="50" fill="#ffffff">Casos reales,</text>' % (mx + 44, my + 634))
    p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="50" fill="#ffffff">resultados reales.</text>' % (mx + 44, my + 696))
    p.append('<text x="%d" y="%d" font-family="Poppins" font-weight="300" font-size="17" fill="#cfe6dc">Antes y después de una implementación por fases.</text>' % (mx + 46, my + 740))
    p.append('</svg>')
    out = os.path.join(HERE, 'out', 'punta_de_lanza.svg')
    open(out, 'w', encoding='utf-8').write('\n'.join(p))
    subprocess.run(['rsvg-convert', '-w', '1600', out, '-o', os.path.join(HERE, 'Punta de Lanza - Rutas de logotipo.png')], check=True)


if __name__ == '__main__':
    board()
    print('ok')
