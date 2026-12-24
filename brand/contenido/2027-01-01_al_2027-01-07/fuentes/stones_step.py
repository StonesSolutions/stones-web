"""Carrusel de STONES del 4 de enero: STEP BY STEP, las nueve fases (jade y oro, piedras 3D)."""
import os, sys
import numpy as np
from PIL import Image
from base import rebana, hoja

AQUI = os.path.dirname(os.path.abspath(__file__))
LOGO = 'file:///home/claude/brand/logo_white.png'

FASES = [
    ('Arranque', 'de proyecto', 'Tu consultor contacta a tu SPoC. La primera sesión ocurre en un máximo de 5 días.'),
    ('Tiempo de', 'preparación', 'Armamos el Master Plan: cada módulo es una fase, con fecha de inicio y de fin.'),
    ('Primera sesión:', 'Kick Off', 'Presentamos equipo, roles y metodología, y analizamos cómo trabaja hoy tu empresa.'),
    ('Creación de', 'base de datos', 'Creamos la base, configuramos lo global y tu SPoC carga la información maestra.'),
    ('Pasos', 'siguientes', 'Acordamos calendario, horarios y compromisos de ambas partes.'),
    ('Sesiones de', 'implementación', 'Una o dos por semana, en línea y grabadas. Un tema por sesión; tu SPoC practica con datos reales.'),
    ('Validación', 'de fases', 'Tu SPoC capacita a los usuarios, se ajusta y se firma el acta. No se avanza sin validar.'),
    ('Go Live', '', 'Salida en vivo: la fase entra en uso productivo.'),
    ('Soporte', 'continuo', 'De lunes a viernes, de 9:00 a 18:00, por ticket. Con mejoras en ciclos cortos.'),
]


def limpia_pilas():
    """La sombra del render se desvanece hacia los bordes para que no se note el recuadro."""
    for i in range(1, 10):
        src = os.path.join(AQUI, 'piedras', 'pila_%d.png' % i)
        dst = os.path.join(AQUI, 'piedras', 'pila_%d_ok.png' % i)
        a = np.array(Image.open(src)).astype(np.float32)
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        F = np.clip(xx / 70, 0, 1) * np.clip((w - 1 - xx) / 70, 0, 1) * np.clip((h - 1 - yy) / 60, 0, 1)
        F = F * F * (3 - 2 * F)
        sombra = np.clip(1 - a[:, :, :3].max(axis=2) / 40.0, 0, 1)      # 1 = pixel negro (sombra), 0 = piedra
        a[:, :, 3] = a[:, :, 3] * (1 - sombra * (1 - F))
        Image.fromarray(a.astype(np.uint8)).save(dst)


CSS = '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#555}
body{width:1080px;font-family:Poppins,sans-serif;font-weight:300}
.s{width:1080px;height:1350px;position:relative;overflow:hidden;color:#fff;
   background:radial-gradient(95% 62% at 72% 86%,#0c6b4c 0%,#07503a 30%,#043626 58%,#021f17 82%,#01140f 100%)}
.s:before{content:"";position:absolute;left:0;right:0;top:1144px;height:206px;background:linear-gradient(180deg,rgba(1,20,15,0) 0%,rgba(1,20,15,.5) 100%)}
.cab{position:absolute;left:84px;right:84px;top:80px;display:flex;justify-content:space-between;align-items:center}
.cab img{width:186px;display:block}
.cab span{font-size:17px;letter-spacing:.36em;font-weight:500;color:#D5B84F}
.num{position:absolute;left:560px;width:440px;text-align:center;top:300px;font-size:430px;line-height:1;font-weight:500;letter-spacing:-.05em;color:transparent;-webkit-text-stroke:1.6px rgba(213,184,79,.62)}
.pila{position:absolute;left:295px;top:154px;width:850px;height:1133px}
.tx{position:absolute;left:84px;top:214px;width:620px}
.fase{display:flex;align-items:center;gap:18px;font-size:19px;letter-spacing:.32em;font-weight:500;color:#D5B84F;text-transform:uppercase}
.fase:before{content:"";width:52px;height:1.5px;background:#D5B84F}
.nom{font-size:72px;line-height:1.08;letter-spacing:-.014em;margin-top:28px}
.nom em{font-style:normal;color:#D5B84F}
.des{font-size:33px;line-height:1.42;margin-top:28px;color:rgba(255,255,255,.86);width:480px}
.pts{position:absolute;left:84px;bottom:86px;display:flex;gap:13px;align-items:center}
.pts i{width:10px;height:10px;border-radius:50%;border:1.5px solid rgba(255,255,255,.55)}
.pts i.ya{background:rgba(255,255,255,.55)}
.pts i.on{background:#D5B84F;border-color:#D5B84F;width:14px;height:14px}
.pie{position:absolute;right:84px;bottom:82px;font-size:15px;letter-spacing:.34em;font-weight:500;color:rgba(255,255,255,.78);text-transform:uppercase}
.pie b{font-weight:500;color:#D5B84F}
/* portada */
.p .kk{display:flex;align-items:center;gap:18px;font-size:19px;letter-spacing:.32em;font-weight:500;color:#D5B84F;text-transform:uppercase}
.p .kk:before{content:"";width:52px;height:1.5px;background:#D5B84F}
.p h1{font-weight:300;font-size:132px;line-height:1.0;letter-spacing:.01em;margin-top:34px}
.p h1 em{font-style:normal;color:#D5B84F}
.p .des{width:470px;font-size:35px;margin-top:36px}
'''


def pagina():
    L = []
    cab = '<div class="cab"><img src="%s"><span>STEP BY STEP</span></div>' % LOGO
    # portada: la pila completa
    L.append('<section class="s p">%s<img class="pila" src="file://%s/piedras/pila_8_ok.png">'
             '<div class="tx"><div class="kk">Nuestra metodología</div><h1>STEP<br>BY <em>STEP</em></h1>'
             '<p class="des">Nueve fases para implementar Odoo. Piedra sobre piedra.</p></div>'
             '<div class="pie" style="left:84px;right:auto">STONES BUSINESS GROUP</div><div class="pie">Desliza →</div></section>' % (cab, AQUI))
    for i, (a, b, d) in enumerate(FASES, 1):
        pts = ''.join('<i class="%s"></i>' % ('on' if k == i else 'ya' if k < i else '') for k in range(1, 10))
        nom = a + ('<br><em>%s</em>' % b if b else '')
        pie = '<b>www.stones.mx</b>' if i == 9 else 'Desliza →'
        L.append('<section class="s">%s<div class="num">%d</div><img class="pila" src="file://%s/piedras/pila_%d_ok.png">'
                 '<div class="tx"><div class="fase">Fase %02d de 09</div><div class="nom"%s>%s</div><p class="des">%s</p></div>'
                 '<div class="pts">%s</div><div class="pie">%s</div></section>' % (cab, i, AQUI, i, i, ' style="font-size:64px"' if i == 6 else '', nom, d, pts, pie))
    return '<!doctype html><html lang="es"><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (CSS, ''.join(L))


if __name__ == '__main__':
    carpeta = os.path.join(AQUI, 'stones', '2027-01-04_step-by-step')
    os.makedirs(carpeta, exist_ok=True)
    if not os.path.exists(os.path.join(AQUI, 'piedras', 'pila_9_ok.png')) or 'limpia' in sys.argv:
        limpia_pilas()
    hp = os.path.join(carpeta, 'step.html')
    open(hp, 'w', encoding='utf-8').write(pagina())
    rutas = rebana(hp, carpeta, '2027-01-04_step-by-step', 10)
    hoja(rutas, os.path.join(carpeta, 'step_hoja.jpg'), cols=5)
    print('listo', len(rutas))
