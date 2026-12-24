"""Reel de STONES del 2 de enero: «Pregúntale a tu Odoo» (escritorio 3D por capas + animación 2D, 22.5 s).
   python3 stones_reel.py snap 1.5,4.0,...   cuadros de revisión
   python3 stones_reel.py film               video mudo 1080x1920
"""
import os, sys, json
from base import filma, tira

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(AQUI, 'stones', '2027-01-02_preguntale-a-tu-odoo')
HTML = os.path.join(DIR, 'reel.html')
OFF = 0.35                       # la voz entra a los 0.35 s
DUR = 22.5
UI = dict(x=129, y=469, w=822, h=514)        # rectángulo de la pantalla en la placa (se mide del render)
PIEDRA = dict(cx=295, cy=1211, base=1322)

# subtítulos: trozos de 1 a 4 palabras; cada palabra se enciende cuando se dice
TROZOS = [(0, 4), (4, 7), (7, 10), (10, 13), (13, 16), (16, 19), (19, 22), (22, 25), (25, 27), (27, 28), (28, 31), (31, 33), (33, 35),
          (35, 36), (36, 37), (37, 38), (38, 41), (41, 42), (42, 44), (44, 45), (45, 47), (47, 49), (49, 50)]


def pagina():
    W = json.load(open(os.path.join(DIR, 'audio', 'vo.words.json'), encoding='utf-8'))
    assert len(W) == 50, len(W)
    limpia = lambda w: w.strip('.,:;')
    caps = [dict(s=W[a]['s'], e=W[b - 1]['e'], w=[dict(t=limpia(x['w']), s=x['s'], e=x['e']) for x in W[a:b]]) for a, b in TROZOS]
    html = open(os.path.join(AQUI, 'reel_plantilla.html'), encoding='utf-8').read()
    for k, v in dict(AQUI=AQUI, OFF=OFF, UIX=UI['x'], UIY=UI['y'], UIW=UI['w'], UIH=UI['h'], PCX=PIEDRA['cx'], PCY=PIEDRA['cy'], PBASE=PIEDRA['base'],
                     CAPS=json.dumps(caps, ensure_ascii=False)).items():
        html = html.replace('@@%s@@' % k, str(v))
    return html


if __name__ == '__main__':
    open(HTML, 'w', encoding='utf-8').write(pagina())
    if sys.argv[1] == 'snap':
        r = filma(HTML, None, DUR, cuadros=[float(x) for x in sys.argv[2].split(',')], carpeta_cuadros=DIR)
        tira(r, '/tmp/reel_tira.jpg', 900)
    elif sys.argv[1] == 'portada':
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb'])
            pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
            pg.goto('file://' + HTML); pg.wait_for_timeout(800); pg.evaluate('document.fonts.ready')
            pg.evaluate("setT(15.25); const s=document.getElementById('sub'); s.style.opacity=1; s.style.transform='none'; s.innerHTML='<span>Pregúntale</span><span class=\"on\">a tu Odoo</span>'")
            pg.screenshot(path=os.path.join(DIR, 'STONES - Preguntale a tu Odoo - portada.jpg'), type='jpeg', quality=93)
            b.close()
    else:
        filma(HTML, os.path.join(DIR, 'reel_mudo.mp4'), DUR)
