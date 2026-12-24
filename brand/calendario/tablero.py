#!/usr/bin/env python3
"""Tablero visual del plan semanal de contenido de STONES BUSINESS GROUP.

Uso:  python3 tablero.py semana.json salida.jpg
Requiere: Pillow, playwright (pip install playwright) y un Chrome o Chromium instalado.

semana.json:
{
  "titulo": "28 de diciembre al 3 de enero",
  "nota": "texto opcional bajo el título",
  "portadas": "portadas_v4",            # carpeta de portadas de sección: portadas_v4 (las actuales) o portadas_bn
  "dias": [
    {"fecha": "2026-12-28", "piezas": [
      {"marca": "P", "hora": "10:00", "seccion": "Tip Odoo", "slug": "tip-odoo",
       "titulo": "Reglas de reabastecimiento", "formato": "Carrusel", "visual": "Carrusel de 5 láminas",
       "musica": false, "estado": "producir", "etiqueta": "5 láminas", "miniatura": "ruta/o/URL.jpg"},
      {"marca": "S", "hora": "12:00", "titulo": "…", "formato": "Reel y story", "visual": "…",
       "musica": true, "estado": "lista", "miniatura": "ruta/o/URL.jpg"}
    ]}
  ]
}
marca: P = PUNTA DE LANZA (blanco y negro), S = STONES (jade y oro).
estado: publicada | programada | lista | producir | portada (publicación normal con la portada de su sección).
slug de sección: tip-odoo, caso-de-exito, fiscal-laboral, preguntas-frecuentes, metodologia-sbs, tips-empresariales, dato-curioso, consejo-consultor.
"""
import asyncio, base64, datetime, html, io, json, os, shutil, sys, urllib.request
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
MARCA = os.path.dirname(AQUI)
DS = ['lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom']
MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
EST = {'publicada': ('Publicada', 'ok'), 'programada': ('Programada', 'ok'), 'lista': ('Lista', 'ok'),
       'producir': ('Por producir', ''), 'portada': ('Portada lista', 'pt')}


def b64(origen, caja):
    """Devuelve la imagen recortada al tamaño caja=(ancho, alto) como data URI; origen puede ser ruta o URL."""
    if origen.startswith('http'):
        datos = urllib.request.urlopen(origen, timeout=30).read()
        im = Image.open(io.BytesIO(datos))
    else:
        im = Image.open(origen if os.path.isabs(origen) else os.path.join(os.getcwd(), origen))
    im = im.convert('RGB')
    w, h = im.size
    tw, th = caja
    r = max(tw / w, th / h)
    im = im.resize((round(w * r), round(h * r)), Image.LANCZOS)
    w, h = im.size
    im = im.crop(((w - tw) // 2, (h - th) // 2, (w - tw) // 2 + tw, (h - th) // 2 + th))
    bio = io.BytesIO()
    im.save(bio, 'JPEG', quality=86)
    return 'data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode()


def fuente(nombre, peso):
    ruta = os.path.join(MARCA, 'fonts', nombre)
    if not os.path.exists(ruta):
        return ''
    return "@font-face{font-family:Poppins;font-weight:%d;src:url('file://%s')}" % (peso, ruta)


CSS = fuente('Poppins-Light.ttf', 300) + fuente('Poppins-Regular.ttf', 400) + fuente('Poppins-Medium.ttf', 500) + '''
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;background:#f3f2ee;font-family:Poppins,sans-serif;color:#0b0b0b;padding:64px 56px 56px}
.k{font-size:15px;letter-spacing:.34em;font-weight:500;color:#036D4C;text-transform:uppercase}
h1{font-weight:300;font-size:62px;line-height:1.08;margin:14px 0 14px;letter-spacing:-.01em}
.sub{font-size:19px;font-weight:300;color:#555;line-height:1.5;max-width:900px}
.leg{display:flex;gap:26px;margin:26px 0 34px;font-size:15px;font-weight:500;letter-spacing:.06em;flex-wrap:wrap}
.leg span{display:flex;align-items:center;gap:10px}
.leg i{width:18px;height:18px;border-radius:50%;display:inline-block}
.dia{display:flex;gap:22px;padding:22px 0;border-top:1px solid rgba(0,0,0,.14)}
.f{width:108px;flex:none;padding-top:6px}
.f .ds{font-size:14px;letter-spacing:.3em;font-weight:500;color:#777;text-transform:uppercase}
.f .n{font-size:58px;font-weight:300;line-height:1}
.f .m{font-size:16px;font-weight:400;color:#555;letter-spacing:.08em}
.cs{flex:1;display:flex;flex-direction:column;gap:14px}
.vac{border:1.5px dashed rgba(0,0,0,.3);border-radius:18px;padding:22px;font-size:16px;color:#777;font-weight:300}
.c{display:flex;gap:20px;border-radius:18px;padding:16px;align-items:stretch}
.c.P{background:#0b0b0b;color:#fff}
.c.S{background:linear-gradient(135deg,#0a8a62 0%,#036D4C 42%,#023a29 100%);color:#fff}
.t{flex:none;width:150px;border-radius:10px;overflow:hidden;background:#1b1b1b;display:flex;align-items:center;justify-content:center;position:relative}
.t img{width:150px;display:block}
.P .t{height:150px}
.S .t{height:188px}
.t.no{background:rgba(255,255,255,.06);border:1.5px dashed rgba(255,255,255,.45)}
.S .t.no{background:rgba(0,0,0,.22);border-color:rgba(213,184,79,.75)}
.t.no span{font-size:12.5px;letter-spacing:.26em;font-weight:500;text-align:center;line-height:1.8;text-transform:uppercase;opacity:.8}
.S .t.no span{color:#D5B84F;opacity:1}
.t[data-n]:after{content:attr(data-n);position:absolute;right:8px;bottom:8px;background:#fff;color:#0b0b0b;font-size:12px;font-weight:500;letter-spacing:.08em;padding:3px 9px;border-radius:20px}
.x{flex:1;display:flex;flex-direction:column;min-width:0}
.kk{font-size:13px;letter-spacing:.24em;font-weight:500;text-transform:uppercase;opacity:.75}
.S .kk{color:#D5B84F;opacity:1}
.tt{font-size:25px;font-weight:400;line-height:1.24;margin:7px 0 8px}
.v{font-size:15.5px;font-weight:300;line-height:1.45;opacity:.82}
.ch{display:flex;gap:8px;flex-wrap:wrap;margin-top:auto;padding-top:12px}
.ch b{font-weight:500;font-size:12.5px;letter-spacing:.1em;text-transform:uppercase;padding:5px 12px;border-radius:30px;border:1px solid rgba(255,255,255,.4);white-space:nowrap}
.ch b.ok{background:#D5B84F;border-color:#D5B84F;color:#0b0b0b}
.ch b.mu{background:#fff;border-color:#fff;color:#0b0b0b}
.ch b.pt{background:rgba(255,255,255,.14);border-color:transparent}
.pie{margin-top:26px;padding-top:20px;border-top:1px solid rgba(0,0,0,.14);font-size:13px;letter-spacing:.3em;color:#777;font-weight:500}
'''


def tarjeta(x, portadas):
    E = html.escape
    marca = x.get('marca', 'P')
    alto = 150 if marca == 'P' else 188
    mini = x.get('miniatura')
    if not mini and marca == 'P' and x.get('slug'):
        cand = os.path.join(MARCA, portadas, 'portada_%s_1080x1080.jpg' % x['slug'])
        if os.path.exists(cand):
            mini = cand
    etq = ' data-n="%s"' % E(x['etiqueta']) if x.get('etiqueta') else ''
    if mini:
        try:
            th = '<div class="t"%s><img src="%s"/></div>' % (etq, b64(mini, (300, alto * 2)))
        except Exception as e:  # miniatura que no se pudo leer: se dibuja el hueco
            sys.stderr.write('miniatura no disponible: %s (%s)\n' % (mini, e))
            th = '<div class="t no"><span>Sin<br/>miniatura</span></div>'
    else:
        th = '<div class="t no"><span>Pieza<br/>por producir</span></div>'
    kk = 'PUNTA DE LANZA' + (' · ' + x['seccion'] if x.get('seccion') else '') if marca == 'P' else 'STONES'
    ch = ''
    if x.get('hora'):
        ch += '<b>%s</b>' % E(x['hora'])
    if x.get('formato'):
        ch += '<b>%s</b>' % E(x['formato'])
    if x.get('musica'):
        ch += '<b class="mu">♪ con música</b>'
    et, cl = EST.get(x.get('estado', 'producir'), (x.get('estado', ''), ''))
    ch += '<b class="%s">%s</b>' % (cl, E(et))
    return '<div class="c %s">%s<div class="x"><div class="kk">%s</div><div class="tt">%s</div><div class="v">%s</div><div class="ch">%s</div></div></div>' % (
        marca, th, E(kk), E(x.get('titulo', '')), E(x.get('visual', '')), ch)


def pagina(sem):
    E = html.escape
    portadas = sem.get('portadas', 'portadas_v4')
    h = ['<!doctype html><html lang="es"><head><meta charset="utf-8"><style>%s</style></head><body>' % CSS,
         '<div class="k">Plan semanal de contenido · por autorizar</div><h1>%s</h1>' % E(sem.get('titulo', '')),
         '<div class="sub">%s</div>' % E(sem.get('nota', 'Blog todos los días a las 10:00 en el sitio, LinkedIn, Facebook e Instagram. Piezas de STONES cada dos días a las 12:00.')),
         '<div class="leg"><span><i style="background:#0b0b0b"></i>PUNTA DE LANZA · blanco y negro</span><span><i style="background:#036D4C"></i>STONES · jade y oro</span></div>']
    for d in sem['dias']:
        f = datetime.date.fromisoformat(d['fecha'])
        cuerpo = ''.join(tarjeta(x, portadas) for x in d.get('piezas', [])) or '<div class="vac">Sin contenido planeado</div>'
        h.append('<div class="dia"><div class="f"><div class="ds">%s</div><div class="n">%d</div><div class="m">%s</div></div><div class="cs">%s</div></div>' % (
            DS[f.weekday()], f.day, MES[f.month - 1], cuerpo))
    h.append('<div class="pie">STONES BUSINESS GROUP</div></body></html>')
    return '\n'.join(h)


async def foto(ruta_html, salida):
    from playwright.async_api import async_playwright
    chrome = next((c for c in ('/usr/bin/google-chrome', shutil.which('google-chrome') or '', shutil.which('chromium') or '', shutil.which('chromium-browser') or '') if c and os.path.exists(c)), None)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=chrome, args=['--no-sandbox']) if chrome else await p.chromium.launch(args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1200}, device_scale_factor=1.5)
        await pg.goto('file://' + ruta_html)
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=salida, full_page=True, type='jpeg', quality=88)
        await b.close()


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sem = json.load(open(sys.argv[1], encoding='utf-8'))
    salida = os.path.abspath(sys.argv[2])
    tmp = os.path.splitext(salida)[0] + '.html'
    open(tmp, 'w', encoding='utf-8').write(pagina(sem))
    asyncio.run(foto(tmp, salida))
    print('ok', salida)
