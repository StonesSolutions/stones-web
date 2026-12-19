"""Portadas v3 del blog Stones: fotografia editorial + lenguaje del hero de stones.mx.
Corre en el sandbox de Higgsfield (fotos en photos/, fuentes en fonts/, logo y flecha en brand/)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

F_LIGHT = 'fonts/Poppins-Light.ttf'
F_REG = 'fonts/Poppins-Regular.ttf'
F_MED = 'fonts/Poppins-Medium.ttf'
GOLD = (213, 184, 79)
SILVER = (170, 170, 170)
WHITE = (255, 255, 255)
BLACK = (3, 5, 4)

LOGO = Image.open('brand/logo_white.png').convert('RGBA')
ARROW = Image.open('brand/arrow_mask.png')
ARROW = ARROW.split()[3] if ARROW.mode == 'RGBA' else ARROW.convert('L')

# slug, eyebrow, linea blanca, linea oro, foto, foco horizontal de la foto (0 izq .. 1 der)
CATS = [
    ('bienvenida', 'BIENVENIDA', 'Nace el blog', 'de Stones.', 'bienvenida', 0.70),
    ('tip-odoo', 'TIP ODOO', 'Saca más provecho', 'a tu Odoo.', 'tip-odoo', 0.65),
    ('caso-de-exito', 'CASO DE ÉXITO', 'Casos reales,', 'resultados reales.', 'caso-de-exito', 0.60),
    ('fiscal-laboral', 'FISCAL Y LABORAL', 'Lo que tu empresa', 'debe saber.', 'fiscal-laboral', 0.70),
    ('preguntas-frecuentes', 'PREGUNTAS FRECUENTES', 'Las dudas de', 'todos los días.', 'boardroom', 0.75),
    ('metodologia-sbs', 'METODOLOGÍA STEP BY STEP', 'Así implementamos', 'en Stones.', 'metodologia-sbs', 0.65),
    ('dato-curioso', 'DATO CURIOSO', 'Datos que cambian', 'cómo ves tu negocio.', 'watch', 0.80),
    ('consejo-consultor', 'CONSEJO DEL CONSULTOR', 'Recomendaciones', 'desde la trinchera.', 'boardroom', 0.40),
    ('tips-empresariales', 'TIPS EMPRESARIALES', 'Decidir con', 'información al minuto.', 'watch', 0.55),
]


def fit_photo(photo, w, h, focus):
    pw, ph = photo.size
    scale = max(w / pw, h / ph)
    p = photo.resize((int(pw * scale) + 1, int(ph * scale) + 1), Image.LANCZOS)
    x = int((p.width - w) * focus)
    y = int((p.height - h) * 0.5)
    return p.crop((x, y, x + w, y + h))


def hgrad(w, h, stop, a0=0.96):
    """Mascara horizontal: opaca a la izquierda, transparente a partir de stop (fraccion del ancho)."""
    m = Image.new('L', (w, 1))
    px = m.load()
    for x in range(w):
        t = x / (w * stop)
        t = max(0.0, min(1.0, t))
        px[x, 0] = int(255 * a0 * (1 - t) ** 1.6)
    return m.resize((w, h))


def vgrad(w, h, start, a0=0.97):
    """Mascara vertical: transparente arriba, opaca abajo a partir de start (fraccion del alto)."""
    m = Image.new('L', (1, h))
    px = m.load()
    for y in range(h):
        t = (y - h * start) / (h * (1 - start))
        t = max(0.0, min(1.0, t))
        px[0, y] = int(255 * a0 * t ** 1.3)
    return m.resize((w, h))


def tgrad(w, h, stop, a0=0.80):
    """Mascara vertical: opaca arriba, transparente a partir de stop (fraccion del alto)."""
    m = Image.new('L', (1, h))
    px = m.load()
    for y in range(h):
        t = max(0.0, min(1.0, y / (h * stop)))
        px[0, y] = int(255 * a0 * (1 - t) ** 1.5)
    return m.resize((w, h))


FLIP = {'consejo-consultor', 'tips-empresariales'}


def spaced(d, xy, text, font, fill, tracking):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + tracking
    return x


def cover(slug, eyebrow, l1, l2, photo_name, focus, w, h, out_path, fmt):
    square = w == h
    photo = Image.open(f'photos/{photo_name}.png').convert('RGB')
    if slug in FLIP:
        photo = photo.transpose(Image.FLIP_LEFT_RIGHT)
    im = fit_photo(photo, w, h, focus).convert('RGBA')
    # Oscurecer un poco la foto completa para que el blanco y el oro respiren
    im = Image.blend(im, Image.new('RGBA', (w, h), BLACK + (255,)), 0.18)
    black = Image.new('RGBA', (w, h), BLACK + (255,))
    im = Image.composite(black, im, tgrad(w, h, 0.24, 0.78))
    if not square:
        im = Image.composite(black, im, hgrad(w, h, 0.72))
        im = Image.composite(black, im, vgrad(w, h, 0.70, 0.55))
    else:
        im = Image.composite(black, im, vgrad(w, h, 0.38, 0.97))
        im = Image.composite(black, im, hgrad(w, h, 0.55, 0.45))
    # Flecha fantasma de marca sobre la foto
    gh = int(h * (1.25 if not square else 1.10))
    g = ARROW.resize((int(ARROW.width * gh / ARROW.height), gh), Image.LANCZOS)
    ghost = Image.new('RGBA', g.size, WHITE + (0,))
    ghost.putalpha(g.point(lambda v: int(v * 0.10)))
    im.alpha_composite(ghost, (int(w * (0.74 if not square else 0.62)), -int(h * 0.05)))

    d = ImageDraw.Draw(im)
    M = int(w * 0.055)
    lw = int(w * (0.115 if not square else 0.15))
    logo = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
    im.alpha_composite(logo, (M, M))
    d = ImageDraw.Draw(im)
    # Cabecera tipo periodico: seccion a la derecha y filete bajo la cabecera
    f_mast = ImageFont.truetype(F_REG, int(h * (0.020 if not square else 0.017)))
    mast = 'TECNOLOGÍA · NEGOCIOS · ODOO'
    tr = int(h * 0.006)
    mw = sum(d.textlength(c, font=f_mast) + tr for c in mast)
    spaced(d, (w - M - mw, M + int(logo.height * 0.15)), mast, f_mast, SILVER, tr)
    y_line = M + logo.height + int(h * 0.03)
    d.rectangle((M, y_line, w - M, y_line + 1), fill=(255, 255, 255, 70))

    eye_size = int(h * (0.028 if not square else 0.024))
    f_eye = ImageFont.truetype(F_MED, eye_size)
    head_size = int(h * (0.125 if not square else 0.095))
    maxw = int(w * (0.60 if not square else 0.86))
    f_head = ImageFont.truetype(F_LIGHT, head_size)
    while max(d.textlength(l1, font=f_head), d.textlength(l2, font=f_head)) > maxw and head_size > 24:
        head_size -= 2
        f_head = ImageFont.truetype(F_LIGHT, head_size)
    if not square:
        y_eye = int(h * 0.36)
    else:
        y_eye = h - M - int(h * 0.06) - int(head_size * 2.16) - int(eye_size * 2.4) - int(h * 0.045)
    spaced(d, (M, y_eye), eyebrow, f_eye, GOLD, eye_size * 0.32)
    y1 = y_eye + int(eye_size * 2.4)
    d.text((M - int(head_size * 0.04), y1), l1, font=f_head, fill=WHITE)
    y2 = y1 + int(head_size * 1.08)
    d.text((M - int(head_size * 0.04), y2), l2, font=f_head, fill=GOLD)
    y_rule = y2 + int(head_size * 1.55)
    d.rectangle((M, y_rule, M + int(w * 0.07), y_rule + max(2, int(h * 0.004))), fill=GOLD)

    f_small = ImageFont.truetype(F_REG, int(h * (0.022 if not square else 0.019)))
    yb = h - M - int(h * 0.03)
    spaced(d, (M, yb), 'WWW.STONES.MX/BLOG', f_small, SILVER, int(h * 0.006))
    if not square:
        tag = 'ODOO GOLD PARTNER'
        tw = sum(d.textlength(c, font=f_small) + int(h * 0.006) for c in tag)
        spaced(d, (int(w * 0.62) - tw, yb), tag, f_small, SILVER, int(h * 0.006))

    rgb = im.convert('RGB')
    if fmt == 'PNG':
        rgb.save(out_path, 'PNG', optimize=True)
    else:
        rgb.save(out_path, 'JPEG', quality=90, optimize=True)


if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    only = sys.argv[1:]  # slugs opcionales
    for slug, eye, l1, l2, photo, focus in CATS:
        if only and slug not in only:
            continue
        if not os.path.exists(f'photos/{photo}.png'):
            print('falta foto', photo)
            continue
        cover(slug, eye, l1, l2, photo, focus, 1200, 630, f'out/portada_{slug}_1200x630.png', 'PNG')
        cover(slug, eye, l1, l2, photo, focus, 1080, 1080, f'out/portada_{slug}_1080x1080.jpg', 'JPEG')
        print('ok', slug)
