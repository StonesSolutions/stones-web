# -*- coding: utf-8 -*-
"""Imagen propia por edición de PUNTA DE LANZA (regla de oro del 30 dic 2026: ninguna imagen se publica dos veces).
Una idea y una composición distinta por edición; base blanco/negro/plata con un acento de la paleta; logotipo de STONES.
Uso: python3 hacer.py  ->  out/portada_edicion_<fecha>_1200x630.png  y  «Imagenes por edicion - 31 dic a 3 ene.jpg»"""
import os, math
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, 'out'); os.makedirs(OUT, exist_ok=True)
LOGO = 'file:///home/claude/brand/logo_white.png'
JADE, ORO, PLATA, NEGRO, MARFIL = '#036D4C', '#D5B84F', '#A4A4A4', '#101010', '#F4F1EA'

CSS = """
*{box-sizing:border-box}html,body{margin:0;padding:0}
.c{width:1200px;height:630px;position:relative;overflow:hidden;font-family:Poppins,sans-serif;-webkit-font-smoothing:antialiased}
.c svg{position:absolute;left:0;top:0}
.k{position:absolute;left:72px;top:64px;display:flex;align-items:center;gap:16px;font-weight:500;font-size:14px;letter-spacing:.34em;white-space:nowrap}
.k i{display:block;width:40px;height:2px;background:#D5B84F}
.k span{font-weight:300;letter-spacing:.22em;opacity:.62}
.t{position:absolute;left:72px;font-weight:300;font-size:62px;line-height:1.08;letter-spacing:-.012em;margin:0;white-space:nowrap}
.s{position:absolute;left:74px;font-weight:300;font-size:21px;letter-spacing:.005em;margin:0;white-space:nowrap}
.f{position:absolute;left:72px;right:72px;bottom:44px;display:flex;justify-content:space-between;align-items:center;font-size:13px;letter-spacing:.26em;font-weight:400}
.f img{height:19px;display:block}
.osc .f img{filter:none}.cla .f img{filter:brightness(0)}
"""


def persona(x, y, k=1.0, c='#111'):
    return (f'<g transform="translate({x},{y}) scale({k})" fill="{c}"><circle cx="0" cy="-13" r="8.5"/>'
            f'<path d="M-15 16a15 15 0 0 1 30 0z"/></g>')


def pie(url_color):
    return f'<div class="f"><img src="{LOGO}"/><span style="color:{url_color}">WWW.STONES.MX/BLOG</span></div>'


# ---------- 31 dic · ¿Cuánto tarda implementar Odoo? · marfil, piedras de paso y bandera ----------
def c_3112():
    P = [(604, 500, 82, 27, 1), (716, 446, 70, 23, 1), (814, 396, 60, 19.5, 1), (897, 351, 51, 16.5, 0),
         (966, 311, 44, 14, 0), (1024, 276, 38, 12, 0), (1072, 246, 33, 10.5, 0)]
    g = ''
    for i, (x, y, rx, ry, lleno) in enumerate(P):          # ondas del agua
        for j, a in enumerate((1.55, 2.05)):
            g += (f'<ellipse cx="{x}" cy="{y + ry * .35}" rx="{rx * a}" ry="{ry * a}" fill="none" stroke="#D9D3C4" '
                  f'stroke-width="{1.4 - j * .5}" stroke-dasharray="{rx * 1.9} {rx * .8}" opacity="{.9 - j * .35}"/>')
    for i, (x, y, rx, ry, lleno) in enumerate(P):
        if lleno:
            g += f'<ellipse cx="{x}" cy="{y + ry * .55}" rx="{rx}" ry="{ry}" fill="#000" opacity=".16" filter="url(#b)"/>'
            g += f'<ellipse cx="{x}" cy="{y + ry * .32}" rx="{rx}" ry="{ry}" fill="#000"/>'
            g += f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#1B1B1B"/>'
            g += f'<ellipse cx="{x - rx * .12}" cy="{y - ry * .18}" rx="{rx * .7}" ry="{ry * .58}" fill="none" stroke="#3A3A3A" stroke-width="1.2"/>'
        else:
            g += f'<ellipse cx="{x}" cy="{y + ry * .32}" rx="{rx}" ry="{ry}" fill="#E4DFD2"/>'
            g += f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{MARFIL}" stroke="#1B1B1B" stroke-width="1.6" stroke-dasharray="5 5"/>'
    # persona sobre la tercera piedra
    x, y = P[2][0], P[2][1]
    g += (f'<g transform="translate({x},{y - 6})"><circle cx="0" cy="-74" r="11" fill="{JADE}"/>'
          f'<path d="M-13 -58 h26 a6 6 0 0 1 6 6 v34 a6 6 0 0 1 -6 6 h-26 a6 6 0 0 1 -6 -6 v-34 a6 6 0 0 1 6 -6z" fill="{JADE}"/>'
          f'<path d="M-9 -12 l-3 14 M9 -12 l8 12" stroke="{JADE}" stroke-width="8" stroke-linecap="round"/></g>')
    # bandera del Go-Live
    fx, fy = 1118, 226
    g += (f'<ellipse cx="{fx}" cy="{fy + 4}" rx="30" ry="9.5" fill="#E4DFD2"/><ellipse cx="{fx}" cy="{fy}" rx="30" ry="9.5" fill="{MARFIL}" stroke="#1B1B1B" stroke-width="1.6"/>'
          f'<line x1="{fx}" y1="{fy}" x2="{fx}" y2="{fy - 118}" stroke="#1B1B1B" stroke-width="3" stroke-linecap="round"/>'
          f'<path d="M{fx} {fy - 118} l-66 20 l66 22z" fill="{ORO}"/>'
          f'<text x="{fx - 8}" y="{fy - 132}" text-anchor="end" font-size="12.5" letter-spacing="3.6" font-weight="500" fill="#111">GO-LIVE</text>')
    return f"""<div class="c cla" style="background:{MARFIL};color:#111">
<svg width="1200" height="630" viewBox="0 0 1200 630"><defs><filter id="b" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="7"/></filter></defs>{g}</svg>
<div class="k"><i></i>PUNTA DE LANZA<span>EDICIÓN DEL 31 DE DICIEMBRE</span></div>
<h1 class="t" style="top:150px">¿Cuánto tarda<br><span style="color:{JADE}">implementar Odoo?</span></h1>
<p class="s" style="top:306px;color:#55534d">Paso a paso, hasta el Go-Live.</p>
{pie('#55534d')}</div>"""


# ---------- 1 ene · Tres números para arrancar el año · negro, tres instrumentos ----------
def c_0101():
    g = ''
    R = 122
    for n, (cx, ang, nombre) in enumerate(((228, 124, 'VENTAS'), (600, 62, 'COBRANZA'), (972, 98, 'FLUJO'))):
        cy = 470
        col = ORO if n == 1 else '#FFFFFF'
        g += f'<path d="M{cx - R} {cy} A{R} {R} 0 0 1 {cx + R} {cy}" fill="none" stroke="#fff" stroke-width="2"/>'
        g += f'<path d="M{cx - R + 26} {cy} A{R - 26} {R - 26} 0 0 1 {cx + R - 26} {cy}" fill="none" stroke="#3b3b3b" stroke-width="1"/>'
        for a in range(0, 181, 15):
            r0 = R - (16 if a % 45 == 0 else 9)
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            g += (f'<line x1="{cx - r0 * ca:.1f}" y1="{cy - r0 * sa:.1f}" x2="{cx - (R - 3) * ca:.1f}" y2="{cy - (R - 3) * sa:.1f}" '
                  f'stroke="{"#fff" if a % 45 == 0 else "#8a8a8a"}" stroke-width="{2 if a % 45 == 0 else 1.2}"/>')
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        g += f'<line x1="{cx + 16 * ca:.1f}" y1="{cy + 16 * sa:.1f}" x2="{cx - (R - 22) * ca:.1f}" y2="{cy - (R - 22) * sa:.1f}" stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>'
        g += f'<circle cx="{cx}" cy="{cy}" r="8" fill="#101010" stroke="{col}" stroke-width="3"/>'
        g += f'<line x1="{cx - R - 14}" y1="{cy}" x2="{cx + R + 14}" y2="{cy}" stroke="#3b3b3b" stroke-width="1"/>'
        g += (f'<text x="{cx}" y="{cy + 38}" text-anchor="middle" font-size="14" letter-spacing="4.6" font-weight="500" fill="#fff">'
              f'<tspan fill="{ORO}">0{n + 1}</tspan><tspan dx="12">{nombre}</tspan></text>')
    return f"""<div class="c osc" style="background:radial-gradient(120% 90% at 50% 100%,#1d1d1d 0%,#0c0c0c 62%);color:#fff">
<svg width="1200" height="630" viewBox="0 0 1200 630">{g}</svg>
<div class="k"><i></i>PUNTA DE LANZA<span>EDICIÓN DEL 1 DE ENERO</span></div>
<h1 class="t" style="top:124px;font-size:58px">Tres números<br><span style="color:{ORO}">para arrancar el año.</span></h1>
{pie('#a9a9a9')}</div>"""


# ---------- 2 ene · De TinyERP a Odoo · plata, tres placas ----------
def c_0201():
    def placa(cx, cy, w, h, rot, fondo, texto, color, fs, peso, sombra):
        x, y = -w / 2, -h / 2
        return (f'<g transform="translate({cx},{cy}) rotate({rot})">'
                f'<rect x="{x + 6}" y="{y + 12}" width="{w}" height="{h}" rx="10" fill="#000" opacity="{sombra}" filter="url(#b)"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fondo}"/>'
                f'<rect x="{x + 9}" y="{y + 9}" width="{w - 18}" height="{h - 18}" rx="5" fill="none" stroke="{color}" stroke-width="1" opacity=".35"/>'
                f'<circle cx="{x + 24}" cy="0" r="4" fill="{color}" opacity=".55"/><circle cx="{-x - 24}" cy="0" r="4" fill="{color}" opacity=".55"/>'
                f'<text x="0" y="{fs * .34}" text-anchor="middle" font-size="{fs}" font-weight="{peso}" fill="{color}" letter-spacing="-.5">{texto}</text></g>')
    g = (f'<line x1="884" y1="96" x2="884" y2="520" stroke="#8d8d89" stroke-width="1.2" stroke-dasharray="3 7"/>'
         + placa(846, 150, 330, 104, -6, '#EFEFEC', 'TinyERP', '#A3A39E', 46, 400, .14)
         + placa(912, 286, 372, 116, 4, '#B4B4AF', 'OpenERP', '#5E5E5A', 52, 400, .2)
         + placa(868, 438, 430, 146, -2, '#111111', 'Odoo', '#FFFFFF', 82, 500, .34)
         + f'<circle cx="1046" cy="398" r="7" fill="{ORO}"/>')
    return f"""<div class="c cla" style="background:linear-gradient(135deg,#E9E9E5 0%,#D2D2CE 60%,#C4C4C0 100%);color:#111">
<svg width="1200" height="630" viewBox="0 0 1200 630"><defs><filter id="b" x="-20%" y="-40%" width="140%" height="200%"><feGaussianBlur stdDeviation="12"/></filter></defs>{g}</svg>
<div class="k"><i></i>PUNTA DE LANZA<span>EDICIÓN DEL 2 DE ENERO</span></div>
<h1 class="t" style="top:262px">De TinyERP<br><span style="color:{JADE}">a Odoo.</span></h1>
<p class="s" style="top:418px;color:#4c4c48">Un mismo sistema, tres nombres.</p>
{pie('#4c4c48')}</div>"""


# ---------- 3 ene · El SPoC del cliente · blanco, todas las líneas por un solo punto ----------
def c_0301():
    cx, cy = 858, 338
    izq = [(628, y) for y in (170, 254, 338, 422, 506)]
    der = [(1090, y) for y in (238, 338, 438)]
    g = ''
    for x, y in izq:
        g += f'<path d="M{x + 22} {y} C{x + 120} {y} {cx - 130} {cy} {cx - 50} {cy}" fill="none" stroke="#BEBEB9" stroke-width="1.6"/>'
    for x, y in der:
        g += f'<path d="M{cx + 50} {cy} C{cx + 130} {cy} {x - 120} {y} {x - 24} {y}" fill="none" stroke="{JADE}" stroke-width="2"/>'
    for x, y in izq:
        g += f'<circle cx="{x}" cy="{y}" r="24" fill="#EDEDE9"/>' + persona(x, y + 1, .72, '#8C8C88')
    for x, y in der:
        g += f'<circle cx="{x}" cy="{y}" r="26" fill="{JADE}"/>' + persona(x, y + 1, .78, '#FFFFFF')
    g += (f'<circle cx="{cx}" cy="{cy}" r="62" fill="none" stroke="{ORO}" stroke-width="1.2" opacity=".55"/>'
          f'<circle cx="{cx}" cy="{cy}" r="48" fill="#111"/><circle cx="{cx}" cy="{cy}" r="48" fill="none" stroke="{ORO}" stroke-width="3.2"/>'
          + persona(cx, cy + 2, 1.38, ORO))
    g += (f'<text x="{cx}" y="{cy + 98}" text-anchor="middle" font-size="19" font-weight="500" fill="#111" letter-spacing="1">SPoC</text>'
          f'<text x="628" y="124" text-anchor="middle" font-size="11.5" letter-spacing="3.4" font-weight="500" fill="#77776f">TU EMPRESA</text>'
          f'<text x="1090" y="190" text-anchor="middle" font-size="11.5" letter-spacing="3.4" font-weight="500" fill="{JADE}">EL PROYECTO</text>')
    return f"""<div class="c cla" style="background:#FBFAF7;color:#111">
<svg width="1200" height="630" viewBox="0 0 1200 630">{g}</svg>
<div class="k"><i></i>PUNTA DE LANZA<span>EDICIÓN DEL 3 DE ENERO</span></div>
<h1 class="t" style="top:176px">El SPoC<br>del cliente.</h1>
<p class="s" style="top:332px;color:#55534d">Una sola voz entre tu empresa<br>y el proyecto.</p>
{pie('#55534d')}</div>"""


PIEZAS = [('2026-12-31', 'Jue 31 dic · ¿Cuánto tarda implementar Odoo?', c_3112),
          ('2027-01-01', 'Vie 1 ene · Tres números para arrancar el año', c_0101),
          ('2027-01-02', 'Sáb 2 ene · De TinyERP a Odoo', c_0201),
          ('2027-01-03', 'Dom 3 ene · El SPoC del cliente', c_0301)]

if __name__ == '__main__':
    ims = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=2)
        for fecha, rot, fn in PIEZAS:
            h = os.path.join(D, f'_{fecha}.html')
            open(h, 'w', encoding='utf-8').write(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{fn()}')
            pg.goto('file://' + h); pg.wait_for_timeout(400)
            tmp = os.path.join(OUT, f'_{fecha}@2x.png'); pg.screenshot(path=tmp)
            im = Image.open(tmp).convert('RGB').resize((1200, 630), Image.LANCZOS)
            dst = os.path.join(OUT, f'portada_edicion_{fecha}_1200x630.png'); im.save(dst, optimize=True)
            os.remove(tmp); ims.append((im, rot)); print(dst, os.path.getsize(dst) // 1024, 'KB')
        b.close()
    W, M = 1300, 50
    FH = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf', 24)
    FP = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf', 23)
    FT = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf', 26)
    alto = 150 + len(ims) * (630 + 96)
    hoja = Image.new('RGB', (W, alto), (255, 255, 255)); d = ImageDraw.Draw(hoja)
    d.text((M, 42), 'PUNTA DE LANZA · UNA IMAGEN PROPIA POR EDICIÓN', font=FH, fill=(20, 20, 20))
    d.text((M, 80), 'Para LinkedIn y Facebook (1200 × 630). Por autorizar: nada está subido.', font=FP, fill=(110, 110, 106))
    d.line((M, 124, W - M, 124), fill=(20, 20, 20), width=2)
    y = 150
    for im, rot in ims:
        d.text((M, y), rot, font=FT, fill=(17, 17, 17)); y += 46
        hoja.paste(im, (M, y)); d.rectangle((M, y, M + 1199, y + 629), outline=(205, 205, 200)); y += 630 + 50
    p = os.path.join(D, 'Imagenes por edicion - 31 dic a 3 ene.jpg'); hoja.save(p, quality=90); print(p, hoja.size)
