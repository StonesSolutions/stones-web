"""Logotipo SBS · Stone by Stone, construido con los elementos del Manual de Identidad de STONES:
isotipo (aro + flecha, la «O» del logotipo), paleta jade / oro / plata / negro y caja alta fina con
interletrado amplio. Todo en trazos: no depende de fuentes instaladas."""
import json, os, subprocess
from glyphs import text_path

HERE = os.path.dirname(os.path.abspath(__file__))
JADE, GOLD, SILVER, INK, IVORY = '#036D4C', '#D5B84F', '#A4A4A4', '#0b0d0c', '#f6f5f1'
ARROW = json.load(open(os.path.join(HERE, 'arrow.json')))
F_MAIN = 'jost-latin-400-normal.woff'
F_DESC = 'jost-latin-400-normal.woff'
CAP = 0.7            # altura de mayuscula / cuerpo en Jost
RING = 0.095         # grosor del aro respecto a su diametro (medido en el logotipo)
ARROW_H = 0.652      # alto de la flecha respecto al diametro del aro (medido en el logotipo)


def arrow(cx, cy, h, color):
    s = h / ARROW['h']
    ox, oy = cx - ARROW['w'] * s / 2.0, cy - h / 2.0
    d = ''
    for p in ARROW['polys']:
        d += 'M' + ' L'.join('%.2f,%.2f' % (ox + x * s, oy + y * s) for x, y in p['pts']) + 'Z '
    return '<path d="%s" fill="%s"/>' % (d.strip(), color)


def isotype(cx, cy, D, color):
    sw = D * RING
    return ('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, D / 2.0 - sw / 2.0, color, sw)
            + arrow(cx, cy, D * ARROW_H, color))


def _txt(t, f, cap, x, base, track, color):
    d, w = text_path(t, f, cap / CAP, x, base, track)
    return '<path d="%s" fill="%s"/>' % (d, color), w


def _fit(t, f, cap, target):
    """Interletrado (em) para que el texto mida 'target' de ancho."""
    _, w0 = text_path(t, f, cap / CAP, 0, 0, 0)
    return max(0.0, (target - w0) / ((len(t) - 1) * cap / CAP))


def horizontal(x, y, H, main, acc):
    """Isotipo + filete + SBS / STONE BY STONE. Devuelve (svg, ancho)."""
    u = H / 100.0
    p = [isotype(x + 50 * u, y + 50 * u, H, main)]
    xr = x + 124 * u
    p.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"/>' % (xr, y + 3 * u, xr, y + 97 * u, acc, max(1.0 * u, 0.6)))
    xt = x + 148 * u
    s, w = _txt('SBS', F_MAIN, 57 * u, xt, y + 60 * u, 0.30, main)
    p.append(s)
    tr = _fit('STONE BY STONE', F_DESC, 11.5 * u, w)
    s2, _ = _txt('STONE BY STONE', F_DESC, 11.5 * u, xt + 0.6 * u, y + 97 * u, tr, acc)
    p.append(s2)
    return ''.join(p), xt + w - x


def vertical(cx, y, D, main, acc):
    """Isotipo arriba, SBS y descriptor centrados. Devuelve (svg, ancho, alto)."""
    u = D / 100.0
    p = [isotype(cx, y + 50 * u, D, main)]
    _, w = text_path('SBS', F_MAIN, 46 * u / CAP, 0, 0, 0.34)
    s, w = _txt('SBS', F_MAIN, 46 * u, cx - w / 2.0, y + 176 * u, 0.34, main)
    p.append(s)
    p.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"/>' % (cx - 16 * u, y + 196 * u, cx + 16 * u, y + 196 * u, acc, max(1.2 * u, 0.6)))
    wd = max(w * 1.18, 150 * u)
    tr = _fit('STONE BY STONE', F_DESC, 9.5 * u, wd)
    s2, _ = _txt('STONE BY STONE', F_DESC, 9.5 * u, cx - wd / 2.0, y + 224 * u, tr, acc)
    p.append(s2)
    return ''.join(p), max(wd, D), 224 * u


def inline(x, cy, h, main, acc, desc=True):
    """Version de una linea para cabeceras: isotipo, SBS y descriptor. h = alto del isotipo. Devuelve (svg, ancho)."""
    cap = h * 0.62
    p = [isotype(x + h / 2.0, cy, h, main)]
    xt = x + h * 1.42
    s, w = _txt('SBS', F_MAIN, cap, xt, cy + cap / 2.0, 0.30, main)
    p.append(s)
    end = xt + w
    if desc:
        xr = end + h * 0.46
        p.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"/>' % (xr, cy - h * 0.36, xr, cy + h * 0.36, acc, max(h * 0.028, 0.6)))
        c2 = h * 0.30
        s2, w2 = _txt('STONE BY STONE', F_DESC, c2, xr + h * 0.46, cy + c2 / 2.0, 0.34, acc)
        p.append(s2)
        end = xr + h * 0.46 + w2
    return ''.join(p), end - x


def _save(name, body, w, h, png_w=2000):
    svg = os.path.join(HERE, 'out', name + '.svg')
    with open(svg, 'w', encoding='utf-8') as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.1f %.1f" width="%.1f" height="%.1f">%s</svg>' % (w, h, w, h, body))
    subprocess.run(['rsvg-convert', '-w', str(png_w), svg, '-o', os.path.join(HERE, 'out', name + '.png')], check=True)


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    for tag, main, acc in (('claro', '#ffffff', GOLD), ('jade', JADE, GOLD), ('negro', INK, INK), ('blanco', '#ffffff', '#ffffff')):
        b, w = horizontal(20, 20, 200, main, acc)
        _save('sbs_logo_horizontal_' + tag, b, w + 40, 240)
        b, w, h = vertical(20 + 190, 20, 200, main, acc)
        _save('sbs_logo_vertical_' + tag, b, 420, h + 40, 1400)
        b, w = inline(20, 20 + 50, 100, main, acc)
        _save('sbs_logo_linea_' + tag, b, w + 40, 140)
    # lamina de presentacion
    W, H = 2400, 1500
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Montserrat, Poppins, sans-serif">' % (W, H, W, H),
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050807"/><stop offset=".55" stop-color="#03372a"/><stop offset="1" stop-color="#036D4C"/></linearGradient></defs>',
         '<rect width="1500" height="%d" fill="url(#g)"/>' % H,
         '<rect x="1500" width="900" height="500" fill="%s"/>' % IVORY,
         '<rect x="1500" y="500" width="900" height="500" fill="%s"/>' % INK,
         '<rect x="1500" y="1000" width="900" height="500" fill="%s"/>' % JADE]
    # flecha de fondo, como en las portadillas del manual
    p.append('<g opacity=".07">%s</g>' % arrow(1210, 760, 1500, '#ffffff'))
    b, w = horizontal(0, 0, 330, '#ffffff', GOLD)
    p.append('<g transform="translate(%.1f %.1f)">%s</g>' % ((1500 - w) / 2.0, 520, b))
    lab = '<text x="%d" y="%d" font-size="20" font-weight="600" letter-spacing="7" fill="%s">%s</text>'
    p.append(lab % (120, 150, GOLD, 'SBS · LOGOTIPO'))
    p.append('<line x1="120" y1="176" x2="176" y2="176" stroke="%s" stroke-width="3"/>' % GOLD)
    p.append('<text x="120" y="1408" font-size="17" font-weight="500" letter-spacing="6" fill="#cfe6dc">STONES BUSINESS GROUP</text>')
    # tamanos minimos en una linea
    yy = 1085
    for hh in (64, 40, 26):
        b, w = inline(120, yy, hh, '#ffffff', GOLD)
        p.append(b)
        yy += hh + 46
    # columna derecha
    b, w, h = vertical(1950, 0, 150, JADE, GOLD)
    p.append('<g transform="translate(0 %.1f)">%s</g>' % ((500 - h) / 2.0 - 6, b))
    b, w = horizontal(0, 0, 170, '#ffffff', GOLD)
    p.append('<g transform="translate(%.1f %.1f)">%s</g>' % (1500 + (900 - w) / 2.0, 500 + 165, b))
    b, w = horizontal(0, 0, 170, '#ffffff', '#ffffff')
    p.append('<g transform="translate(%.1f %.1f)">%s</g>' % (1500 + (900 - w) / 2.0, 1000 + 165, b))
    p.append('</svg>')
    with open(os.path.join(HERE, 'out', 'sbs_logo_lamina.svg'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(p))
    subprocess.run(['rsvg-convert', '-w', '2400', os.path.join(HERE, 'out', 'sbs_logo_lamina.svg'), '-o', os.path.join(HERE, 'out', 'sbs_logo_lamina.png')], check=True)
    print('ok')
