# -*- coding: utf-8 -*-
"""Capturas estilo manual para el Tip Odoo del 28 dic 2026 («Actividades en Odoo CRM»).
Origen: base de demostración pública de Odoo (demo6.odoo.com, Enterprise, español de México), con una oportunidad de ejemplo
creada para esto («Cotización de abarrotes», contacto «Restaurante Ejemplo»). Sin datos de clientes.
PUNTA DE LANZA va en blanco y negro: marcas negras con halo blanco, número en círculo negro.
Uso: python3 anotar.py   ->  out/fig1..fig5.png  y  «Capturas - Actividades en Odoo CRM.jpg» (hoja para revisar)"""
import os, math
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(D, 'src'), os.path.join(D, 'out')
os.makedirs(OUT, exist_ok=True)
NEGRO = (0.07, 0.07, 0.07)


def superficie(im):
    im = im.convert('RGBA')
    b, g, r, a = [im.split()[i] for i in (2, 1, 0, 3)]
    data = bytearray(Image.merge('RGBA', (b, g, r, a)).tobytes())
    return cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4), data


def rr(c, x0, y0, x1, y1, r):
    c.new_sub_path()
    c.arc(x1 - r, y0 + r, r, -math.pi / 2, 0); c.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    c.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.close_path()


def marco(c, x0, y0, x1, y1, r=8):
    rr(c, x0, y0, x1, y1, r); c.set_source_rgba(1, 1, 1, .95); c.set_line_width(7); c.stroke()
    rr(c, x0, y0, x1, y1, r); c.set_source_rgb(*NEGRO); c.set_line_width(3); c.stroke()


def sello(c, cx, cy, txt, R=17):
    c.arc(cx, cy, R + 2.5, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
    c.arc(cx, cy, R, 0, 2 * math.pi); c.set_source_rgb(*NEGRO); c.fill()
    c.set_source_rgb(1, 1, 1)
    if txt == 'ok':                                                   # palomita dibujada
        c.set_line_width(3.2); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(cx - 7.5, cy + 0.5); c.line_to(cx - 2, cy + 6); c.line_to(cx + 8, cy - 6); c.stroke()
        return
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(20)
    xb, yb, w, h, xa, ya = c.text_extents(txt)
    c.move_to(cx - w / 2 - xb, cy - h / 2 - yb); c.show_text(txt)


def figura(nombre, src, crop, marcas, velo=True, lupa=None, aros=()):
    """marcas: [(rect en coordenadas de la captura, texto del sello o None, (cx, cy) del sello o None)]"""
    im = Image.open(os.path.join(SRC, src)).convert('RGB').crop(crop)
    ox, oy = crop[0], crop[1]
    W, H = im.size
    s, data = superficie(im)
    c = cairo.Context(s)
    R = [(x0 - ox, y0 - oy, x1 - ox, y1 - oy) for (x0, y0, x1, y1), _, _ in marcas]
    if velo:                                                          # todo lo que no es el objetivo se aclara
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(0, 0, W, H)
        for r in R: rr(c, *r, 8)
        c.set_source_rgba(1, 1, 1, .46); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    if lupa:                                                          # detalle ampliado de una zona, con sus líneas de llamada
        (lx0, ly0, lx1, ly1), k, (px, py) = lupa[:3]
        det = Image.open(os.path.join(SRC, src)).convert('RGB').crop((lx0, ly0, lx1, ly1))
        det = det.resize((int(det.width * k), int(det.height * k)), Image.LANCZOS)
        sd, dd = superficie(det)
        px -= ox; py -= oy
        a = (lx0 - ox, ly1 - oy); b = (lx1 - ox, ly1 - oy)
        c.set_source_rgba(*NEGRO, .55); c.set_line_width(1.4); c.set_dash([5, 4])
        c.move_to(*a); c.line_to(px, py); c.stroke(); c.move_to(*b); c.line_to(px + det.width, py); c.stroke(); c.set_dash([])
        rr(c, px + 3, py + 5, px + det.width + 3, py + det.height + 5, 10); c.set_source_rgba(0, 0, 0, .16); c.fill()
        c.save(); rr(c, px, py, px + det.width, py + det.height, 10); c.clip(); c.set_source_surface(sd, px, py); c.paint(); c.restore()
        rr(c, px, py, px + det.width, py + det.height, 10); c.set_source_rgb(*NEGRO); c.set_line_width(2.5); c.stroke()
        lupa_m = lupa[3] if len(lupa) > 3 else None
        if lupa_m:                                                     # marca dentro del detalle
            (mx0, my0, mx1, my1) = lupa_m
            marco(c, px + (mx0 - lx0) * k, py + (my0 - ly0) * k, px + (mx1 - lx0) * k, py + (my1 - ly0) * k, 9)
    for r in R:
        marco(c, *r)
    for (cx, cy, rad) in aros:
        c.arc(cx - ox, cy - oy, rad + 2, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, .95); c.set_line_width(6); c.stroke()
        c.arc(cx - ox, cy - oy, rad + 2, 0, 2 * math.pi); c.set_source_rgb(*NEGRO); c.set_line_width(2.5); c.stroke()
    for r, (_, txt, pos) in zip(R, marcas):
        if txt:
            cx, cy = (pos[0] - ox, pos[1] - oy) if pos else (r[0] + 2, r[1] + 2)
            sello(c, cx, cy, txt)
    c.rectangle(.5, .5, W - 1, H - 1); c.set_source_rgba(0, 0, 0, .22); c.set_line_width(1); c.stroke()
    s.flush()
    b, g, r_, a_ = Image.frombytes('RGBA', (W, H), bytes(data)).split()
    out = Image.merge('RGB', (r_, g, b))
    out.save(os.path.join(OUT, nombre + '.png'))
    return out


FIGS = [
    ('fig1-flujo-de-crm', 's1_flujo.jpg', (0, 0, 1010, 560), [((14, 176, 321, 286), '1', (323, 198))], True, None, [(91, 264, 13)],
     'Paso 1 · En CRM, abre la oportunidad', 'El reloj gris de la tarjeta avisa que todavía no tiene ninguna actividad programada.'),
    ('fig2-boton-actividad', 's2_oportunidad.jpg', (0, 44, 1389, 600), [((1151, 103, 1235, 137), '2', (1147, 99))], False,
     ((880, 96, 1246, 144), 1.75, (722, 440), (1151, 103, 1235, 137)), [],
     'Paso 2 · Haz clic en «Actividad»', 'Está arriba del historial de la oportunidad, junto a «Enviar mensaje» y «Registrar una nota».'),
    ('fig3-programar-actividad', 's3_programar.jpg', (398, 197, 991, 671),
     [((738, 250, 826, 280), '3', (782, 232)), ((408, 401, 640, 465), '4', (660, 433)), ((408, 329, 976, 357), '5', (958, 329)),
      ((408, 506, 976, 536), None, None), ((410, 625, 487, 661), '6', (449, 604))], False, None, [],
     'Pasos 3 a 6 · Tipo, fecha, responsable y siguiente paso', '3: elige el tipo (aquí, «Llamada»). 4: fecha límite y persona asignada. 5: resumen y nota con lo que hay que hacer. 6: «Guardar».'),
    ('fig4-actividad-planeada', 's4_planeada.jpg', (872, 92, 1389, 402), [((880, 156, 1366, 286), 'ok', (1362, 158))], True, None, [],
     'Así queda · La actividad aparece en «Actividades planeadas»', 'Indica cuándo vence, qué hay que hacer y a quién le toca. Al terminar, se marca con «Listo».'),
    ('fig5-menu-de-actividades', 's5_menu.jpg', (846, 0, 1203, 436), [((856, 99, 1193, 157), None, None)], True, None, [(1175, 20, 14)],
     'Para la rutina diaria · El reloj de la barra superior', 'Resume tus actividades por aplicación. En «Lead» (CRM): atrasadas, para hoy y futuras.'),
]

if __name__ == '__main__':
    ims = []
    for n, src, crop, marcas, velo, lupa, aros, tit, pie in FIGS:
        ims.append((figura(n, src, crop, marcas, velo, lupa, aros), tit, pie))
        print(n, ims[-1][0].size, os.path.getsize(os.path.join(OUT, n + '.png')) // 1024, 'KB')
    # hoja para revisar: una columna, cada captura con su pie
    W = 1240; M = 50
    FT = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf', 30)
    FP = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf', 23)
    FH = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf', 22)

    def partir(t, f, ancho):
        ls, l = [], ''
        for w in t.split():
            if f.getlength((l + ' ' + w).strip()) <= ancho: l = (l + ' ' + w).strip()
            else: ls.append(l); l = w
        return ls + [l]
    bloques, alto = [], 150
    for im, tit, pie in ims:
        k = min(1.0, (W - 2 * M) / im.width)
        im2 = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS) if k < 1 else im
        lp = partir(pie, FP, W - 2 * M)
        bloques.append((im2, tit, lp)); alto += im2.height + 62 + 34 * len(lp) + 70
    hoja = Image.new('RGB', (W, alto), (255, 255, 255)); d = ImageDraw.Draw(hoja)
    d.text((M, 44), 'PUNTA DE LANZA · TIP ODOO · CAPTURAS PARA «ACTIVIDADES EN ODOO CRM»', font=FH, fill=(20, 20, 20))
    d.text((M, 80), 'Odoo Enterprise en línea, base de demostración con datos de ejemplo. Por autorizar.', font=FP, fill=(110, 110, 106))
    d.line((M, 124, W - M, 124), fill=(20, 20, 20), width=2)
    y = 150
    for im2, tit, lp in bloques:
        hoja.paste(im2, (M, y)); y += im2.height + 18
        d.text((M, y), tit, font=FT, fill=(17, 17, 17)); y += 44
        for l in lp:
            d.text((M, y), l, font=FP, fill=(85, 85, 82)); y += 34
        y += 70
    p = os.path.join(D, 'Capturas - Actividades en Odoo CRM.jpg')
    hoja.save(p, quality=90); print(p, hoja.size)
