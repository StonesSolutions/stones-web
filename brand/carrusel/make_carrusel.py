"""Carrusel de lanzamiento de PUNTA DE LANZA: «Siete dias, siete secciones» (1080x1350, 9 laminas).
Reutiliza los diagramas por seccion de las portadas v4 y el logotipo en linea."""
import os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'sbs_logo'))
import pdl_logo as PDL  # noqa: E402

_src = open(os.path.join(HERE, '..', 'portadas_v4', 'make_portadas_v4.py'), encoding='utf-8').read().split('\nfor c in CATS:')[0]
NS = {'__file__': os.path.join(HERE, '..', 'portadas_v4', 'make_portadas_v4.py'), '__name__': 'portadas_defs'}
exec(compile(_src, 'make_portadas_v4.py', 'exec'), NS)
TH = NS['TH']
W, H = 1080, 1350

SLIDES = [
    ('ink', 'PUNTA DE LANZA', 'Siete días,', 'siete secciones.', ['Lo que vas a leer cada día en la publicación', 'diaria de Stones Business Group.'], 'd_bienvenida'),
    ('ivory', 'LUNES', 'Tip Odoo', None, ['Una función, una configuración o un atajo de Odoo,', 'paso a paso y con el beneficio claro.'], 'd_tip'),
    ('jade', 'MARTES', 'Caso de éxito', None, ['Cómo una empresa ordena su operación:', 'de dónde partió, qué decidió y qué cambió.'], 'd_caso'),
    ('ink', 'MIÉRCOLES', 'Fiscal y laboral', None, ['SAT, IMSS, CFDI 4.0 y nómina,', 'explicados para quien dirige.'], 'd_fiscal'),
    ('ivory', 'JUEVES', 'Preguntas frecuentes', None, ['Precio, tiempos, licencias y cómo elegir partner:', 'las dudas de siempre, con respuesta clara.'], 'd_preg'),
    ('ink', 'VIERNES', 'Método y negocio', None, ['Una semana, la metodología STEP BY STEP.', 'La siguiente, tips de gestión, control y procesos.'], 'd_sbs'),
    ('jade', 'SÁBADO', 'Dato curioso', None, ['Un dato sobre ERP y operación que cambia', 'cómo ves tu negocio, con su fuente.'], 'd_dato'),
    ('ink', 'DOMINGO', 'Consejo del consultor', None, ['Recomendaciones de quienes implementan:', 'los errores comunes y cómo evitarlos.'], 'd_consejo'),
    ('ivory', 'TODOS LOS DÍAS', 'Léelo en', 'www.stones.mx/blog', ['Una edición nueva cada día.', 'Síguenos para no perderte ninguna.'], 'd_tips'),
]

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')

def slide(n, theme, kick, h1, h2, desc, fn):
    T = TH[theme]; total = len(SLIDES)
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Poppins, Montserrat, sans-serif">' % (W, H, W, H), '<defs>%s</defs>' % T['bgdef']]
    for b in T['bg']:
        p.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, b))
    p.append(PDL.linea_izq(70, 98, 19, T['logo'], T['logo2'])[0])
    p.append('<text x="1010" y="105" text-anchor="end" font-size="17" font-weight="500" letter-spacing="5" fill="%s">%02d / %02d</text>' % (T['sub'], n, total))
    p.append('<rect x="70" y="228" width="54" height="3" fill="%s"/>' % T['kick'])
    p.append('<text x="142" y="237" font-size="21" font-weight="600" letter-spacing="7" fill="%s">%s</text>' % (T['kick'], esc(kick)))
    p.append('<text x="68" y="350" font-size="80" font-weight="300" fill="%s">%s</text>' % (T['fg'], esc(h1)))
    y = 350
    if h2:
        y += 94
        p.append('<text x="68" y="%d" font-size="80" font-weight="300" font-style="italic" fill="%s">%s</text>' % (y, T['l2'], esc(h2)))
    y += 78
    for i, ln in enumerate(desc):
        p.append('<text x="70" y="%d" font-size="31" font-weight="400" fill="%s">%s</text>' % (y + i * 47, T['sub'], esc(ln)))
    cy = 955 if h2 else 915
    sc = 1.08 if h2 else 1.22
    p.append('<g transform="translate(540,%d) scale(%.2f)">' % (cy, sc)); p += NS[fn](0, 0, 208.0, T); p.append('</g>')
    p.append('<text x="70" y="1284" font-size="15" font-weight="500" letter-spacing="5" fill="%s">STONES BUSINESS GROUP</text>' % T['sub'])
    if n < total:
        p.append('<text x="968" y="1284" text-anchor="end" font-size="15" font-weight="600" letter-spacing="5" fill="%s">DESLIZA</text>' % T['kick'])
        p.append('<path d="M982 1278 h26 m-9 -8 l9 8 l-9 8" fill="none" stroke="%s" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>' % T['kick'])
    p.append('</svg>')
    name = 'carrusel_secciones_%02d' % n
    svg = os.path.join(HERE, name + '.svg'); open(svg, 'w', encoding='utf-8').write('\n'.join(p))
    png = os.path.join(HERE, name + '.png')
    subprocess.run(['rsvg-convert', '-w', '2160', svg, '-o', png], check=True)
    im = Image.open(png).convert('RGB').resize((W, H), Image.LANCZOS)
    im.save(os.path.join(HERE, 'PUNTA DE LANZA - Carrusel secciones %02d.jpg' % n), 'JPEG', quality=93, subsampling=0)
    os.remove(png)
    return im

if __name__ == '__main__':
    ims = [slide(i + 1, *s) for i, s in enumerate(SLIDES)]
    tw, th = 432, 540
    sheet = Image.new('RGB', (3 * tw + 4 * 24, 3 * th + 4 * 24), (30, 32, 31))
    for k, im in enumerate(ims):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (24 + (k % 3) * (tw + 24), 24 + (k // 3) * (th + 24)))
    sheet.save(os.path.join(HERE, 'PUNTA DE LANZA - Carrusel secciones (vista previa).jpg'), 'JPEG', quality=90)
    print('ok', len(ims))
