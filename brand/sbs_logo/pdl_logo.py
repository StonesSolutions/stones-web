"""Logotipo de «Punta de Lanza», la publicacion de Stones Business Group.
Principal: sello (aro doble, nombre en arco, flecha de STONES al centro). Apoyos: en linea, bloque y cabecera (sello + nombre)."""
import os, subprocess
from glyphs import text_path
import sbs_logo as L
from proto_bc import arc_text
from punta import linea, bloque, _w, _t, AR

JADE, GOLD, SILVER, INK, IVORY = L.JADE, L.GOLD, L.SILVER, L.INK, L.IVORY
F, CAP = L.F_MAIN, L.CAP
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out_pdl')


def sello(cx, cy, D, main, acc, sub=None):
    """Sello: aro exterior e interior, PUNTA DE LANZA arriba, STONES BUSINESS GROUP abajo, flecha al centro."""
    sub = sub or acc
    sw = D * 0.016
    p = ['<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, D / 2.0 - sw / 2.0, main, sw),
         '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, D * 0.36, main, sw * 0.6)]
    cap = D * 0.056
    rb = D * 0.402
    p.append(arc_text('PUNTA DE LANZA', cap, cx, cy, rb, 0.46, main))
    p.append(arc_text('STONES BUSINESS GROUP', cap * 0.8, cx, cy, rb + cap * 0.8, 0.36, sub, bottom=True))
    for sgn in (-1, 1):
        p.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>' % (cx + sgn * (rb + cap / 2.0), cy, D * 0.008, acc))
    p.append(L.arrow(cx, cy, D * 0.46, acc))
    return ''.join(p)


def linea_izq(x, cy, cap, main, acc):
    """Version en linea alineada a la izquierda (cabeceras). Devuelve (svg, ancho)."""
    _, w = linea(0, 0, cap, main, acc)
    s, w = linea(x + w / 2.0, cy + cap / 2.0, cap, main, acc)
    return s, w


def nombre_bloque(x, top, cap, main, acc, track=0.40):
    """PUNTA / de / LANZA sin flecha (para acompanar al sello). Devuelve (svg, ancho, alto)."""
    wP = _w('PUNTA', cap, track)
    trL = L._fit('LANZA', F, cap, wP)
    gap = cap * 0.66
    p = [_t('PUNTA', cap, x, top + cap, track, main)[0]]
    ym = top + cap + gap / 2.0
    cd = cap * 0.24
    wD = _w('DE', cd, 0.4)
    seg = wP / 2.0 - wD / 2.0 - cap * 0.2
    p.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" fill-opacity=".6"/>' % (x, ym - 0.6, seg, 1.2, main))
    p.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" fill-opacity=".6"/>' % (x + wP - seg, ym - 0.6, seg, 1.2, main))
    p.append(_t('DE', cd, x + wP / 2.0 - wD / 2.0, ym + cd / 2.0, 0.4, acc)[0])
    p.append(_t('LANZA', cap, x, top + 2 * cap + gap, trL, main)[0])
    return ''.join(p), wP, 2 * cap + gap


def cabecera(x, y, H, main, acc):
    """Sello + filete + nombre en bloque, para la portada del blog. Devuelve (svg, ancho)."""
    p = [sello(x + H / 2.0, y + H / 2.0, H, main, acc)]
    xr = x + H + H * 0.17
    p.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"/>' % (xr, y + H * 0.1, xr, y + H * 0.9, acc, max(H * 0.006, 0.8)))
    cap = H * 0.245
    _, bw, bh = nombre_bloque(0, 0, cap, main, acc)
    s, bw, bh = nombre_bloque(xr + H * 0.17, y + (H - bh) / 2.0, cap, main, acc)
    p.append(s)
    return ''.join(p), (xr + H * 0.17 + bw) - x


def _save(name, body, w, h, png_w):
    svg = os.path.join(OUT, name + '.svg')
    with open(svg, 'w', encoding='utf-8') as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.1f %.1f" width="%.1f" height="%.1f">%s</svg>' % (w, h, w, h, body))
    subprocess.run(['rsvg-convert', '-w', str(png_w), svg, '-o', os.path.join(OUT, name + '.png')], check=True)
    return w, h


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    dims = {}
    for tag, main, acc, sub in (('claro', '#ffffff', GOLD, None), ('jade', JADE, GOLD, JADE), ('negro', INK, INK, None), ('blanco', '#ffffff', '#ffffff', None)):
        _save('pdl_sello_' + tag, sello(260, 260, 500, main, acc, sub), 520, 520, 1600)
        s, w = linea_izq(20, 70, 44, main, acc if tag != 'jade' else GOLD)
        _save('pdl_linea_' + tag, s, w + 40, 140, 2000)
        s, w, h = bloque(20, 20, 90, main, acc)
        _save('pdl_bloque_' + tag, s, w + 40, h + 40, 1800)
        s, w = cabecera(10, 10, 300, main, acc)
        dims[tag] = _save('pdl_cabecera_' + tag, s, w + 20, 320, 2200)
    print('cabecera', dims['claro'])
    # foto de perfil
    body = ('<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050807"/><stop offset=".6" stop-color="#03372a"/><stop offset="1" stop-color="#036D4C"/></linearGradient></defs>'
            '<rect width="1080" height="1080" fill="url(#g)"/>' + sello(540, 540, 800, '#ffffff', GOLD))
    _save('pdl_perfil', body, 1080, 1080, 1080)
    # lamina
    W, H = 1600, 1500
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Montserrat, Poppins, sans-serif">' % (W, H, W, H),
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050807"/><stop offset=".6" stop-color="#03372a"/><stop offset="1" stop-color="#036D4C"/></linearGradient></defs>',
         '<rect width="%d" height="900" fill="url(#g)"/>' % W,
         '<rect y="900" width="800" height="600" fill="%s"/>' % IVORY,
         '<rect x="800" y="900" width="800" height="600" fill="%s"/>' % INK]
    p.append('<text x="70" y="84" font-size="20" font-weight="600" letter-spacing="7" fill="%s">PUNTA DE LANZA · LOGOTIPO</text>' % GOLD)
    p.append('<line x1="70" y1="108" x2="126" y2="108" stroke="%s" stroke-width="3"/>' % GOLD)
    p.append(sello(430, 500, 560, '#ffffff', GOLD))
    s, w = cabecera(0, 0, 230, '#ffffff', GOLD)
    p.append('<g transform="translate(%.1f 300)">%s</g>' % (860 + (680 - w) / 2.0, s))
    s, w = linea_izq(0, 0, 30, '#ffffff', GOLD)
    p.append('<g transform="translate(%.1f 660)">%s</g>' % (860 + (680 - w) / 2.0, s))
    p.append('<text x="1200" y="250" text-anchor="middle" font-size="13" font-weight="600" letter-spacing="4" fill="%s">CABECERA</text>' % SILVER)
    p.append('<text x="1200" y="620" text-anchor="middle" font-size="13" font-weight="600" letter-spacing="4" fill="%s">EN LÍNEA</text>' % SILVER)
    p.append(sello(400, 1200, 400, JADE, GOLD, JADE))
    p.append(sello(1200, 1200, 400, '#ffffff', '#ffffff'))
    p.append('</svg>')
    lam = os.path.join(OUT, 'pdl_lamina.svg')
    open(lam, 'w', encoding='utf-8').write('\n'.join(p))
    subprocess.run(['rsvg-convert', '-w', '1600', lam, '-o', os.path.join(HERE, 'Punta de Lanza - Logotipo.png')], check=True)
    print('ok')
