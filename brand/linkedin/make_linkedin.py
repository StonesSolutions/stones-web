"""Imagenes de la pagina de LinkedIn de Stones Business Group: logo (800x800) y portada (4200x700).
Logotipo oficial en blanco (logo_white.png), colores del Manual de Identidad V1."""
import os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'sbs_logo'))
import sbs_logo as SBS
JADE = (3, 109, 76); INK = (8, 12, 10); GOLD = (213, 184, 79); SILVER = (164, 164, 164)
LOGO = Image.open(os.path.join(HERE, '..', 'logo_white.png')).convert('RGBA')
FONTS = '/usr/share/fonts/truetype/google-fonts/'

def fondo(w, h, cx, cy, rad, c_in=JADE, c_out=INK, pot=1.25):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x - cx) / rad) ** 2 + ((y - cy) / rad) ** 2)
    t = np.clip(d, 0, 1) ** pot
    a = np.array(c_in, np.float32); b = np.array(c_out, np.float32)
    img = a[None, None, :] * (1 - t[..., None]) + b[None, None, :] * t[..., None]
    rng = np.random.default_rng(7)
    img += rng.normal(0, 1.1, img.shape[:2])[..., None]      # grano fino contra el bandeo
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')

def logo(w):
    h = round(LOGO.height * w / LOGO.width)
    return LOGO.resize((w, h), Image.LANCZOS)

def isotipo(D, color='#ffffff'):
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">%s</svg>' % (D, D, D, D, SBS.isotype(D / 2, D / 2, D * 0.94, color))
    p = os.path.join(HERE, '_iso.svg'); open(p, 'w').write(svg)
    subprocess.run(['rsvg-convert', '-w', str(D), p, '-o', p.replace('.svg', '.png')], check=True)
    return Image.open(p.replace('.svg', '.png')).convert('RGBA')

def texto(draw, xy_centro, t, font, fill, track):
    anchos = [draw.textlength(ch, font=font) for ch in t]
    total = sum(anchos) + track * (len(t) - 1)
    x = xy_centro[0] - total / 2
    for ch, a in zip(t, anchos):
        draw.text((x, xy_centro[1]), ch, font=font, fill=fill, anchor='ls')
        x += a + track
    return total

# 1) Logo de la pagina, opcion A: logotipo completo (como en Instagram)
S = 800
a = fondo(S, S, S * 0.5, S * 0.42, S * 0.95)
lg = logo(580)
a.paste(lg, ((S - lg.width) // 2, (S - lg.height) // 2), lg)
a.save(os.path.join(HERE, 'Stones - LinkedIn logo (logotipo).png'))
# opcion B: isotipo (el aro con la flecha), se lee mejor en miniatura
b = fondo(S, S, S * 0.5, S * 0.42, S * 0.95)
iso = isotipo(430)
b.paste(iso, ((S - iso.width) // 2, (S - iso.height) // 2), iso)
b.save(os.path.join(HERE, 'Stones - LinkedIn logo (isotipo).png'))

# 2) Portada 4200 x 700 (6:1). Zona libre: esquina inferior izquierda (ahi se monta el logo de la pagina) y bordes.
W, H = 4200, 700
c = fondo(W, H, W * 0.56, H * 0.35, W * 0.42, pot=1.1)
capa = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
for i, r in enumerate(range(260, 2400, 170)):                 # ondas concentricas muy tenues, a la derecha
    d.ellipse((W * 0.86 - r, H * 0.5 - r, W * 0.86 + r, H * 0.5 + r), outline=(255, 255, 255, max(5, 22 - i * 2)), width=3)
c = Image.alpha_composite(c.convert('RGBA'), capa)
lg = logo(1250)
cx = W // 2
y0 = 208
c.paste(lg, (cx - lg.width // 2, y0), lg)
d = ImageDraw.Draw(c)
d.rectangle((cx - 60, y0 + lg.height + 62, cx + 60, y0 + lg.height + 66), fill=GOLD)
f = ImageFont.truetype(FONTS + 'Poppins-Regular.ttf', 46)
texto(d, (cx, y0 + lg.height + 150), 'CONSULTORÍA E IMPLEMENTACIÓN DE ODOO', f, (225, 225, 225), 15)
f2 = ImageFont.truetype(FONTS + 'Poppins-Medium.ttf', 34)
texto(d, (cx, y0 + lg.height + 222), 'ODOO GOLD PARTNER  ·  STONES.MX', f2, GOLD, 13)
c.convert('RGB').save(os.path.join(HERE, 'Stones - LinkedIn portada 4200x700.png'), optimize=False)

# vista previa: como se veria en la pagina (portada 1128 de ancho con el logo montado abajo a la izquierda)
pv = Image.new('RGB', (1128, 300), (243, 242, 239))
pv.paste(c.convert('RGB').resize((1128, 188), Image.LANCZOS), (0, 0))
def tarjeta(img, lado):
    t = Image.new('RGB', (lado + 8, lado + 8), (255, 255, 255)); t.paste(img.resize((lado, lado), Image.LANCZOS), (4, 4)); return t
pv.paste(tarjeta(a, 112), (24, 112))
dd = ImageDraw.Draw(pv)
fp = ImageFont.truetype(FONTS + 'Poppins-Medium.ttf', 20); fs = ImageFont.truetype(FONTS + 'Poppins-Regular.ttf', 13)
dd.text((24, 246), 'Stones Business Group', font=fp, fill=(20, 20, 20))
dd.text((24, 274), 'Vista aproximada de la página (opción A)', font=fs, fill=(110, 110, 110))
lam = Image.new('RGB', (1128, 300 + 20 + 250), (255, 255, 255))
lam.paste(pv, (0, 0))
for i, (img, rot) in enumerate(((a, 'A · logotipo'), (b, 'B · isotipo'))):
    x = 24 + i * 540
    lam.paste(img.resize((200, 200), Image.LANCZOS), (x, 330))
    lam.paste(img.resize((48, 48), Image.LANCZOS), (x + 220, 330))
    ImageDraw.Draw(lam).text((x + 220, 392), rot, font=fs, fill=(60, 60, 60))
    ImageDraw.Draw(lam).text((x + 220, 412), 'Tamaño junto a cada publicación', font=fs, fill=(110, 110, 110))
lam.save(os.path.join(HERE, 'Stones - LinkedIn vista previa.png'))
for fn in sorted(os.listdir(HERE)):
    if fn.endswith('.png') and not fn.startswith('_'):
        print(fn, Image.open(os.path.join(HERE, fn)).size, os.path.getsize(os.path.join(HERE, fn)) // 1024, 'KB')
