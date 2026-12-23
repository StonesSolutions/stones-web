"""PUNTA DE LANZA - explicativo vertical (piloto): "De trece reportes a un solo dato".
1080x1920, 30 fps. Dibujo vectorial con cairo; un archivo por escena y union con concat."""
import math, os, subprocess, sys
import cairocffi as cairo
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(os.path.dirname(HERE), 'sbs_logo')
sys.path.insert(0, LOGO)
os.chdir(LOGO)
import pdl_logo as P
import sbs_logo as L
os.chdir(HERE)

W, H, FPS = 1080, 1920, 30
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
JADE, GOLD, SILVER, INK, IVORY = rgb('#036D4C'), rgb('#D5B84F'), rgb('#A4A4A4'), rgb('#0b0d0c'), rgb('#f6f5f1')
JADE_L = rgb('#14A374')
WHITE = (1.0, 1.0, 1.0)
T2, T3, T4, T5, TEND = 4.6, 9.4, 15.4, 18.8, 23.0
XF = 0.45  # duracion de los fundidos entre escenas

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def prog(t, t0, d): return clamp((t - t0) / d)
def e_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def e_in(x): x = clamp(x); return x ** 3
def e_io(x): x = clamp(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def e_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, p): return a + (b - a) * p

FONTS = {'L': ('Poppins Light', 0), 'Li': ('Poppins Light', 1), 'R': ('Poppins', 0), 'M': ('Poppins Medium', 0), 'Mi': ('Poppins Medium', 1)}
def setfont(ctx, key, size):
    fam, it = FONTS[key]
    ctx.select_font_face(fam, cairo.FONT_SLANT_ITALIC if it else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
_ext = {}
def adv(ctx, key, size, s):
    k = (key, size, s)
    if k not in _ext:
        setfont(ctx, key, size)
        _ext[k] = ctx.text_extents(s)[4]
    return _ext[k]
def twidth(ctx, s, key, size, track=0):
    if track:
        return sum(adv(ctx, key, size, ch) for ch in s) + track * (len(s) - 1)
    return adv(ctx, key, size, s)
def text(ctx, s, x, y, key, size, col, a=1.0, anchor='l', track=0):
    if a <= 0.003:
        return 0
    w = twidth(ctx, s, key, size, track)
    if anchor == 'c': x -= w / 2.0
    elif anchor == 'r': x -= w
    setfont(ctx, key, size)
    ctx.set_source_rgba(col[0], col[1], col[2], a)
    if track:
        for ch in s:
            ctx.move_to(x, y); ctx.show_text(ch)
            x += adv(ctx, key, size, ch) + track
        setfont(ctx, key, size)
    else:
        ctx.move_to(x, y); ctx.show_text(s)
    return w
def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2.0, h / 2.0)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()
def src(ctx, c, a=1.0): ctx.set_source_rgba(c[0], c[1], c[2], a)

# ---------- recursos ----------
def _png(name, body, w, h, px):
    svg = os.path.join(HERE, '_' + name + '.svg'); png = os.path.join(HERE, '_' + name + '.png')
    open(svg, 'w', encoding='utf-8').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.1f %.1f" width="%.1f" height="%.1f">%s</svg>' % (w, h, w, h, body))
    subprocess.run(['rsvg-convert', '-w', str(int(px)), svg, '-o', png], check=True)
    return cairo.ImageSurface.create_from_png(png)
SPR = {}
def load():
    SPR['sello'] = _png('sello', P.sello(260, 260, 500, '#ffffff', L.GOLD), 520, 520, 1040)
    s, w = P.linea_izq(20, 70, 44, '#ffffff', L.GOLD); SPR['linea_d'] = _png('linea_d', s, w + 40, 140, w + 40); SPR['linea_w'] = w + 40
    s, w = P.linea_izq(20, 70, 44, L.JADE, L.GOLD); SPR['linea_l'] = _png('linea_l', s, w + 40, 140, w + 40)
    SPR['flecha'] = _png('flecha', L.arrow(60, 60, 84, L.INK), 120, 120, 240)
    # fondo oscuro
    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(bg)
    c.set_source_rgb(0.020, 0.030, 0.026); c.paint()
    g = cairo.RadialGradient(540, 800, 40, 540, 800, 1050)
    g.add_color_stop_rgba(0, JADE[0], JADE[1], JADE[2], 0.42); g.add_color_stop_rgba(0.55, JADE[0], JADE[1], JADE[2], 0.10); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.paint()
    SPR['bg'] = bg
    # textura de texto desenfocado que sube despacio
    rows = ['VENTAS · Pedido confirmado', 'INVENTARIO · Entrega programada', 'FACTURACIÓN · CFDI 4.0 timbrado', 'COBRANZA · Pago recibido', 'COMPRAS · Orden aprobada',
            'FABRICACIÓN · Orden terminada', 'CONTABILIDAD · Póliza registrada', 'NÓMINA · Recibos timbrados', 'CRM · Oportunidad ganada', 'PROYECTOS · Hito entregado',
            'PUNTO DE VENTA · Corte de caja', 'BANCOS · Conciliación al día', 'ALMACÉN · Traslado recibido', 'CALIDAD · Lote liberado']
    step = 118; TH = step * len(rows)
    tex = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, TH * 2); c = cairo.Context(tex)
    for k in range(len(rows) * 2):
        r = rows[k % len(rows)]
        setfont(c, 'M', 60); c.set_source_rgba(1, 1, 1, 0.046)
        c.move_to(-30 if k % 2 else 26, 84 + k * step); c.show_text(r)
    tex.flush()
    a = np.frombuffer(tex.get_data(), np.uint8).reshape(TH * 2, W, 4).copy()
    small = cv2.resize(a, (W // 2, TH), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 2.2)
    a = cv2.resize(small, (W, TH * 2), interpolation=cv2.INTER_LINEAR)
    SPR['_texbuf'] = bytearray(a.tobytes())
    SPR['tex'] = cairo.ImageSurface.create_for_data(SPR['_texbuf'], cairo.FORMAT_ARGB32, W, TH * 2, W * 4)
    SPR['tex_h'] = TH
    # fondo claro
    lb = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(lb)
    c.set_source_rgb(0.905, 0.910, 0.900); c.paint()
    g = cairo.RadialGradient(540, 860, 60, 540, 860, 1000)
    g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(0.6, IVORY[0], IVORY[1], IVORY[2], 1); g.add_color_stop_rgba(1, IVORY[0], IVORY[1], IVORY[2], 0)
    c.set_source(g); c.paint()
    SPR['bg_l'] = lb

def image(ctx, key, cx, cy, w, a=1.0):
    s = SPR[key]; k = w / float(s.get_width())
    ctx.save(); ctx.translate(cx - w / 2.0, cy - s.get_height() * k / 2.0); ctx.scale(k, k)
    ctx.set_source_surface(s, 0, 0); ctx.paint_with_alpha(clamp(a)); ctx.restore()

def dark_bg(ctx, t):
    ctx.set_source_surface(SPR['bg'], 0, 0); ctx.paint()
    off = (t * 16.0) % SPR['tex_h']
    ctx.set_source_surface(SPR['tex'], 0, -off); ctx.paint()

def header(ctx, t, dark=True, a=1.0, pill=True):
    if a <= 0: return
    w = SPR['linea_w'] * 0.56
    image(ctx, 'linea_d' if dark else 'linea_l', 70 + w / 2.0 - 11, 362, w, a)
    if pill:
        s = 'Si diriges una empresa'
        tw = twidth(ctx, s, 'M', 25)
        x1 = 1010; x0 = x1 - tw - 44
        rrect(ctx, x0, 338, tw + 44, 48, 24); src(ctx, GOLD, a); ctx.fill()
        text(ctx, s, x0 + 22, 371, 'M', 25, INK, a)

def headline(ctx, segs, cx, y, size, t, t0, cn, ce, out=None, stagger=0.09):
    words = []
    for txt, e in segs:
        for w in txt.split(' '):
            if w: words.append((w, e))
    sp = adv(ctx, 'L', size, ' ')
    ws = [adv(ctx, 'Li' if e else 'L', size, w) for w, e in words]
    x = cx - (sum(ws) + sp * (len(words) - 1)) / 2.0
    ao = 1.0 if out is None else 1 - prog(t, out, 0.3)
    if ao <= 0: return
    for i, (w, e) in enumerate(words):
        p = e_out(prog(t, t0 + i * stagger, 0.45))
        if p > 0:
            text(ctx, w, x, y + (1 - p) * 26, 'Li' if e else 'L', size, ce if e else cn, p * ao)
        x += ws[i] + sp

def caption(ctx, lines, t, t0, t1, tout, y=1462, size=34):
    a = e_out(prog(t, t0 - 0.3, 0.3)) * (1 - prog(t, tout, 0.25))
    if a <= 0: return
    n = sum(len(l.split()) for l in lines)
    lw = [adv(ctx, 'M', size, l) for l in lines]
    lh = size * 1.42; bw = max(lw) + 76; bh = len(lines) * lh + 40
    x0 = 540 - bw / 2.0
    rrect(ctx, x0, y, bw, bh, 22); ctx.set_source_rgba(0.035, 0.045, 0.040, 0.95 * a); ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.10 * a); ctx.set_line_width(1.5); ctx.stroke()
    spoken = prog(t, t0, t1 - t0) * n; k = 0; sp = adv(ctx, 'M', size, ' ')
    for li, l in enumerate(lines):
        x = 540 - lw[li] / 2.0; by = y + 20 + lh * (li + 0.72)
        for w in l.split():
            lit = clamp(spoken - k + 0.5)
            text(ctx, w, x, by, 'M', size, WHITE, a * (0.36 + 0.64 * lit))
            x += adv(ctx, 'M', size, w) + sp; k += 1

# ---------- escena oscura: problema -> una base -> tablero ----------
CX, CY = 540.0, 765.0
SHEETS = []
_lab = ['VENTAS.XLSX', 'COBRANZA', 'INVENTARIO', 'BANCOS', 'CONTABILIDAD', 'NÓMINA', 'GERENCIA.PPT', 'KARDEX', 'CXC', 'CXP', 'FLUJO', 'METAS', 'PEDIDOS']
for i in range(8):
    an = math.radians(-78 + i * 45)
    SHEETS.append([CX + 372 * math.cos(an), CY + 292 * math.sin(an)])
for i in range(5):
    an = math.radians(-54 + i * 72 + 18)
    SHEETS.append([CX + 190 * math.cos(an), CY + 168 * math.sin(an)])
ORDER = [0, 9, 3, 11, 6, 1, 12, 4, 8, 7, 2, 10, 5]           # orden de aparicion
CHIPS = {0: ('$4.2 M', 1.55), 6: ('$3.9 M', 2.05), 4: ('$4.6 M', 2.55)}  # hoja -> (cifra, segundo)
LINKS = [(0, 8), (8, 1), (1, 9), (9, 2), (2, 10), (10, 3), (3, 4), (4, 11), (11, 5), (5, 12), (12, 6), (6, 7), (7, 8), (0, 12), (9, 11), (10, 12), (8, 10), (5, 6), (2, 3)]
MODS = ['VENTAS', 'INVENTARIO', 'FACTURACIÓN', 'COBRANZA', 'CONTABILIDAD', 'COMPRAS', 'NÓMINA', 'PROYECTOS']
RN = 270.0
def node_xy(i):
    an = math.radians(i * 45.0)
    return RN * math.sin(an), -RN * math.cos(an)
def t_act(k): return 6.6 + k * 0.45

def sheet(ctx, x, y, s, a, hot=0.0):
    if a <= 0.01: return
    w, h = 78 * s, 100 * s
    rrect(ctx, x - w / 2, y - h / 2, w, h, 9 * s)
    ctx.set_source_rgba(1, 1, 1, 0.055 * a); ctx.fill_preserve()
    src(ctx, (lerp(SILVER[0], GOLD[0], hot), lerp(SILVER[1], GOLD[1], hot), lerp(SILVER[2], GOLD[2], hot)), 0.75 * a)
    ctx.set_line_width(2.0 * s); ctx.stroke()
    for j, (ln, g) in enumerate(((0.34, 1), (0.62, 0), (0.50, 0), (0.58, 0))):
        yy = y - h / 2 + (22 + j * 18) * s
        rrect(ctx, x - w / 2 + 13 * s, yy, (w - 26 * s) * ln / 0.62, 4.5 * s, 2.2 * s)
        src(ctx, GOLD if g else WHITE, (0.95 if g else 0.42) * a); ctx.fill()

def chip(ctx, s, cx, cy, a, sc=1.0):
    if a <= 0.01: return
    tw = twidth(ctx, s, 'M', 27)
    w, h = (tw + 34) * sc, 46 * sc
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, 12 * sc)
    ctx.set_source_rgba(0.04, 0.05, 0.045, 0.96 * a); ctx.fill_preserve()
    src(ctx, WHITE, 0.55 * a); ctx.set_line_width(1.6); ctx.stroke()
    text(ctx, s, cx, cy + 9.5, 'M', 27, WHITE, a, 'c')

def graph(ctx, t, k):
    """Grafo de modulos alrededor de la base (coordenadas centradas en 0,0)."""
    q = e_out(prog(t, 5.25, 0.5))
    if q <= 0: return
    ra = prog(t, 5.6, 0.5)
    ctx.set_line_width(1.5); src(ctx, WHITE, 0.13 * ra); ctx.arc(0, 0, RN, 0, 2 * math.pi); ctx.stroke()
    lab = 17.0 * (1 + (1 - k) * 0.55)
    for i, m in enumerate(MODS):
        x, y = node_xy(i)
        p = e_back(prog(t, 5.75 + i * 0.07, 0.4))
        if p <= 0: continue
        act = i < 5 and t >= t_act(i)
        pa = prog(t, t_act(i), 0.35) if i < 5 else 0.0
        # rayo
        src(ctx, WHITE, 0.14 * min(p, 1)); ctx.set_line_width(1.4); ctx.move_to(0, 0); ctx.line_to(x, y); ctx.stroke()
        if i < 5:
            sp_ = e_out(prog(t, t_act(i) - 0.32, 0.32))
            if sp_ > 0:
                src(ctx, GOLD, 0.95); ctx.set_line_width(3.0); ctx.move_to(x * 0.40, y * 0.40); ctx.line_to(lerp(x * 0.40, x, sp_), lerp(y * 0.40, y, sp_)); ctx.stroke()
            if i >= 1:
                ap = e_io(prog(t, t_act(i) - 0.45, 0.45))
                if ap > 0:
                    a0 = math.radians((i - 1) * 45.0 - 90); a1 = a0 + math.radians(45.0) * ap
                    src(ctx, GOLD, 0.95); ctx.set_line_width(3.0); ctx.arc(0, 0, RN, a0, a1); ctx.stroke()
        if act:
            g = cairo.RadialGradient(x, y, 2, x, y, 46)
            g.add_color_stop_rgba(0, GOLD[0], GOLD[1], GOLD[2], 0.42 * pa); g.add_color_stop_rgba(1, GOLD[0], GOLD[1], GOLD[2], 0)
            ctx.set_source(g); ctx.arc(x, y, 46, 0, 2 * math.pi); ctx.fill()
        r = 13.0 * min(p, 1.15) * (1 + 0.35 * math.sin(math.pi * pa) if act else 1)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        if act: src(ctx, GOLD, 1.0)
        else: ctx.set_source_rgba(0.90, 0.92, 0.91, min(p, 1))
        ctx.fill()
        if not act:
            ctx.arc(x, y, 4.5, 0, 2 * math.pi); src(ctx, JADE, min(p, 1)); ctx.fill()
        col = lerp(0.74, 1.0, pa)
        c = (lerp(1.0, GOLD[0], pa * 0.0 + (0.0)), 1.0, 1.0)
        sx = math.sin(math.radians(i * 45.0)); cy_ = math.cos(math.radians(i * 45.0))
        if sx > 0.3: text(ctx, m, x + 26, y + lab * 0.36, 'M', lab, WHITE, col * min(p, 1), 'l', 3)
        elif sx < -0.3: text(ctx, m, x - 26, y + lab * 0.36, 'M', lab, WHITE, col * min(p, 1), 'r', 3)
        elif cy_ > 0: text(ctx, m, x, y - 28, 'M', lab, WHITE, col * min(p, 1), 'c', 3)
        else: text(ctx, m, x, y + 28 + lab * 0.8, 'M', lab, WHITE, col * min(p, 1), 'c', 3)
    # pulso que recorre el flujo (escena del tablero)
    if t > 9.0:
        u = ((t - 9.0) % 2.6) / 2.6
        an = math.radians(-90 + u * 180.0)
        px, py = RN * math.cos(an), RN * math.sin(an)
        g = cairo.RadialGradient(px, py, 1, px, py, 30)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.95); g.add_color_stop_rgba(0.35, GOLD[0], GOLD[1], GOLD[2], 0.6); g.add_color_stop_rgba(1, GOLD[0], GOLD[1], GOLD[2], 0)
        ctx.set_source(g); ctx.arc(px, py, 30, 0, 2 * math.pi); ctx.fill()
    # base al centro
    br = prog(t, 5.3, 0.8)
    if 0 < br < 1:
        src(ctx, GOLD, 0.55 * (1 - br)); ctx.set_line_width(3); ctx.arc(0, 0, 100 + 250 * e_out(br), 0, 2 * math.pi); ctx.stroke()
    R0 = 58 + 44 * e_back(q)
    g = cairo.RadialGradient(0, -20, 10, 0, 0, R0)
    g.add_color_stop_rgba(0, JADE_L[0], JADE_L[1], JADE_L[2], q); g.add_color_stop_rgba(1, JADE[0], JADE[1], JADE[2], q)
    ctx.set_source(g); ctx.arc(0, 0, R0, 0, 2 * math.pi); ctx.fill()
    src(ctx, GOLD, q); ctx.set_line_width(3.2); ctx.arc(0, 0, R0 + 13, 0, 2 * math.pi); ctx.stroke()
    text(ctx, 'UNA SOLA', 0, -7, 'M', 17, WHITE, q, 'c', 3.4)
    text(ctx, 'BASE DE DATOS', 0, 19, 'M', 17, WHITE, q, 'c', 3.4)

KPIS = [('VENTAS DEL MES', lambda p: '$%.1f M' % (4.2 * p)), ('POR COBRAR', lambda p: '$%.1f M' % (1.3 * p)), ('INVENTARIO', lambda p: '%d días' % round(38 * p)), ('MARGEN BRUTO', lambda p: '%d %%' % round(31 * p))]
ROWS = [('VENTAS', 'Pedido confirmado', '$186 mil'), ('ALMACÉN', 'Entrega programada', '14:30'), ('CFDI 4.0', 'Factura timbrada', 'hace 2 min'), ('BANCOS', 'Pago recibido', '$92 mil')]
def t_row(i): return 11.7 + i * 0.55

def card(ctx, t, oy):
    x0, y0, cw, ch = 70.0, 812.0 + oy, 940.0, 616.0
    rrect(ctx, x0, y0, cw, ch, 30); ctx.set_source_rgba(0.043, 0.062, 0.055, 0.97); ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.13); ctx.set_line_width(1.6); ctx.stroke()
    rrect(ctx, x0 + 36, y0 + 34, 74, 74, 16); src(ctx, GOLD); ctx.fill()
    image(ctx, 'flecha', x0 + 36 + 37, y0 + 34 + 37, 62)
    text(ctx, 'Tablero de dirección', x0 + 134, y0 + 74, 'M', 41, WHITE)
    text(ctx, 'COMERCIALIZADORA · EJEMPLO ILUSTRATIVO', x0 + 135, y0 + 104, 'M', 15, SILVER, 1, 'l', 3.0)
    tw = (cw - 72 - 3 * 14) / 4.0
    for i, (lb, fn) in enumerate(KPIS):
        tx = x0 + 36 + i * (tw + 14); ty = y0 + 138
        hot = prog(t, 11.5, 0.4) if i == 0 else 0.0
        rrect(ctx, tx, ty, tw, 138, 16)
        ctx.set_source_rgba(lerp(1, GOLD[0], hot), lerp(1, GOLD[1], hot), lerp(1, GOLD[2], hot), 0.05 + 0.07 * hot); ctx.fill_preserve()
        ctx.set_source_rgba(lerp(1, GOLD[0], hot), lerp(1, GOLD[1], hot), lerp(1, GOLD[2], hot), 0.14 + 0.75 * hot); ctx.set_line_width(1.5 + hot); ctx.stroke()
        text(ctx, lb, tx + 16, ty + 37, 'M', 14.5, SILVER, 1, 'l', 1.5)
        p = e_out(prog(t, 10.3 + i * 0.12, 1.05))
        text(ctx, fn(p), tx + 15, ty + 102, 'L', 45, WHITE)
    # en vivo
    ly = y0 + 318
    pul = 0.5 + 0.5 * math.sin(t * 5.0)
    ctx.arc(x0 + 44, ly - 5, 6 + 2 * pul, 0, 2 * math.pi); src(ctx, GOLD, 0.35 + 0.65 * pul); ctx.fill()
    text(ctx, 'HOY · EN VIVO', x0 + 62, ly, 'M', 14.5, SILVER, 1, 'l', 3.0)
    for i, (tag, tx_, val) in enumerate(ROWS):
        ry = y0 + 338 + i * 66
        ctx.set_source_rgba(1, 1, 1, 0.09); ctx.rectangle(x0 + 36, ry, cw - 72, 1.2); ctx.fill()
        on = e_out(prog(t, t_row(i), 0.35))
        fl = max(0.0, 1 - prog(t, t_row(i), 0.9)) if t >= t_row(i) else 0.0
        if fl > 0:
            rrect(ctx, x0 + 22, ry + 5, cw - 44, 58, 12); src(ctx, GOLD, 0.13 * fl); ctx.fill()
        tgw = twidth(ctx, tag, 'M', 15, 1.6) + 24
        rrect(ctx, x0 + 36, ry + 17, tgw, 34, 9)
        ctx.set_source_rgba(lerp(0.16, GOLD[0], on), lerp(0.19, GOLD[1], on), lerp(0.18, GOLD[2], on), 1); ctx.fill()
        text(ctx, tag, x0 + 48, ry + 40, 'M', 15, (lerp(0.92, INK[0], on), lerp(0.92, INK[1], on), lerp(0.92, INK[2], on)), 1, 'l', 1.6)
        text(ctx, tx_, x0 + 36 + tgw + 18, ry + 44, 'M', 29, WHITE, 0.62 + 0.38 * on)
        text(ctx, val, x0 + cw - 36, ry + 44, 'M', 29, (lerp(SILVER[0], GOLD[0], on), lerp(SILVER[1], GOLD[1], on), lerp(SILVER[2], GOLD[2], on)), 1, 'r')

def scene_dark(ctx, t):
    dark_bg(ctx, t)
    header(ctx, t, True, e_out(prog(t, 0.05, 0.5)))
    # --- hojas dispersas (hasta que convergen)
    if t < 5.9:
        la = e_out(prog(t, 0.9, 0.8)) * (1 - prog(t, T2 - 0.1, 0.4))
        pts = []
        for n, i in enumerate(ORDER):
            pass
        pos = {}
        for i, (sx, sy) in enumerate(SHEETS):
            wob = (math.sin(t * 1.25 + i * 1.7) * 6.0, math.cos(t * 1.05 + i * 2.3) * 6.0)
            n = ORDER.index(i)
            pc = e_in(prog(t, T2 + n * 0.035, 0.78))
            pos[i] = (lerp(sx + wob[0], CX, pc), lerp(sy + wob[1], CY, pc), pc)
        if la > 0:
            ctx.set_line_width(1.2)
            for a_, b_ in LINKS:
                ap = min(e_out(prog(t, 0.35 + ORDER.index(a_) * 0.085, 0.5)), e_out(prog(t, 0.35 + ORDER.index(b_) * 0.085, 0.5)))
                src(ctx, WHITE, 0.085 * la * ap); ctx.move_to(pos[a_][0], pos[a_][1]); ctx.line_to(pos[b_][0], pos[b_][1]); ctx.stroke()
        for i, (sx, sy) in enumerate(SHEETS):
            n = ORDER.index(i)
            p = e_back(prog(t, 0.35 + n * 0.085, 0.45))
            if p <= 0: continue
            x, y, pc = pos[i]
            if 0 < pc < 1:   # estela al converger
                tail = e_in(max(0.0, prog(t, T2 + n * 0.035 + 0.16, 0.78)))
                src(ctx, GOLD, 0.55 * math.sin(math.pi * pc)); ctx.set_line_width(2.2)
                ctx.move_to(lerp(sx, CX, tail), lerp(sy, CY, tail)); ctx.line_to(x, y); ctx.stroke()
            a = min(p, 1) * (1 - pc ** 3)
            hot = 0.0
            if i in CHIPS: hot = e_out(prog(t, CHIPS[i][1], 0.3))
            sheet(ctx, x, y, min(p, 1.08) * (1 - 0.72 * pc), a, hot)
            if pc < 0.05:
                if i in CHIPS:
                    cp = e_back(prog(t, CHIPS[i][1], 0.4))
                    text(ctx, _lab[i], x, y + 76, 'M', 13.5, SILVER, 0.85 * a * (1 - min(cp, 1)), 'c', 2.2)
                    chip(ctx, CHIPS[i][0], x, y + 84, min(cp, 1) * a, 0.6 + 0.4 * cp)
                else:
                    text(ctx, _lab[i], x, y + 76, 'M', 13.5, SILVER, 0.85 * a, 'c', 2.2)
            elif i in CHIPS and pc < 1:
                chip(ctx, CHIPS[i][0], x, y + 84 * (1 - pc), (1 - pc) ** 2, 1 - 0.5 * pc)
        # signo de interrogacion al centro
        qa = e_out(prog(t, 1.1, 0.5)) * (1 - prog(t, 5.2, 0.35))
        if qa > 0:
            u = (t % 1.3) / 1.3
            src(ctx, WHITE, 0.35 * (1 - u) * qa); ctx.set_line_width(2); ctx.arc(CX, CY, 56 + 60 * u, 0, 2 * math.pi); ctx.stroke()
            ctx.arc(CX, CY, 56, 0, 2 * math.pi); ctx.set_source_rgba(0.03, 0.045, 0.04, 0.9 * qa); ctx.fill_preserve()
            src(ctx, WHITE, 0.8 * qa); ctx.set_line_width(2.4); ctx.stroke()
            text(ctx, '?', CX, CY + 23, 'L', 66, WHITE, qa, 'c')
    # --- grafo
    if t >= 5.2:
        pm = e_io(prog(t, T3, 0.75))
        k = lerp(1.0, 0.60, pm); gy = lerp(CY, 598.0, pm)
        ctx.save(); ctx.translate(CX, gy); ctx.scale(k, k); graph(ctx, t, k); ctx.restore()
    # --- titulares
    headline(ctx, [('Trece reportes.', 0)], 540, 1228, 64, t, 0.9, WHITE, GOLD, out=T2 - 0.25)
    headline(ctx, [('Tres cifras', 0), ('distintas.', 1)], 540, 1312, 64, t, 2.25, WHITE, GOLD, out=T2 - 0.25)
    caption(ctx, ['La misma venta,', 'contada de tres formas.'], t, 2.9, 4.15, T2 - 0.2)
    if t > T2:
        headline(ctx, [('Una sola base.', 0)], 540, 1228, 64, t, 5.6, WHITE, GOLD, out=T3 - 0.2)
        headline(ctx, [('Un solo', 1), ('dato.', 0)], 540, 1312, 64, t, 6.35, WHITE, GOLD, out=T3 - 0.2)
        caption(ctx, ['Se captura una vez', 'y lo ve toda la empresa.'], t, 7.0, 8.5, T3 - 0.2)
    # --- tablero
    if t > T3 + 0.15:
        pc = e_out(prog(t, T3 + 0.2, 0.7))
        if pc < 1:
            ctx.push_group(); card(ctx, t, (1 - pc) * 150); ctx.pop_group_to_source(); ctx.paint_with_alpha(pc)
        else:
            card(ctx, t, 0)
        caption(ctx, ['Ventas, inventario, facturación', 'y cobranza: al minuto.'], t, 12.1, 14.2, T4 - 0.05, y=1466)

# ---------- escena clara ----------
def scene_light(ctx, t):
    ctx.set_source_surface(SPR['bg_l'], 0, 0); ctx.paint()
    header(ctx, t, False, 1.0)
    p = e_out(prog(t, T4 + 0.35, 0.6))
    if p > 0:
        oy = -(1 - p) * 90; x0, y0, cw, ch = 70.0, 470.0 + oy, 940.0, 196.0
        ctx.push_group()
        for d, al in ((16, 0.035), (9, 0.05), (4, 0.06)):
            rrect(ctx, x0 - d * 0.4, y0 + d * 0.7, cw + d * 0.8, ch + d * 0.5, 26 + d); ctx.set_source_rgba(0, 0.1, 0.07, al); ctx.fill()
        rrect(ctx, x0, y0, cw, ch, 26); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve(); src(ctx, JADE, 0.9); ctx.set_line_width(2.6); ctx.stroke()
        tg = 'TABLERO'; tgw = twidth(ctx, tg, 'M', 15, 1.6) + 24
        rrect(ctx, x0 + 32, y0 + 30, tgw, 34, 9); src(ctx, JADE, 0.12); ctx.fill()
        text(ctx, tg, x0 + 44, y0 + 53, 'M', 15, JADE, 1, 'l', 1.6)
        text(ctx, 'ACTUALIZADO', x0 + 32 + tgw + 16, y0 + 53, 'M', 15, (0.42, 0.45, 0.44), 1, 'l', 3.0)
        s = 'hace 1 min'; sw = twidth(ctx, s, 'M', 23)
        rrect(ctx, x0 + cw - 32 - sw - 34, y0 + 26, sw + 34, 42, 21); src(ctx, GOLD); ctx.fill()
        text(ctx, s, x0 + cw - 32 - sw - 17, y0 + 55, 'M', 23, INK)
        text(ctx, 'Ventas del mes: $4.2 M', x0 + 32, y0 + 122, 'M', 44, INK)
        text(ctx, 'Una sola cifra para toda la empresa', x0 + 33, y0 + 164, 'R', 26, (0.36, 0.39, 0.38))
        ctx.pop_group_to_source(); ctx.paint_with_alpha(p)
    headline(ctx, [('Menos reportes.', 0)], 540, 984, 92, t, T4 + 0.6, INK, JADE)
    headline(ctx, [('Más', 0), ('decisiones.', 1)], 540, 1100, 92, t, T4 + 1.3, INK, JADE)
    caption(ctx, ['Decide con el dato de hoy,', 'no con el corte del mes pasado.'], t, T4 + 1.5, T4 + 3.0, 99, y=1466)

# ---------- cierre ----------
def scene_cta(ctx, t):
    dark_bg(ctx, t)
    p = prog(t, T5 + 0.25, 0.75)
    if p > 0:
        image(ctx, 'sello', 540, 720, 430 * (0.82 + 0.18 * e_back(p)), e_out(p))
    headline(ctx, [('Odoo, negocio y método.', 0)], 540, 1062, 57, t, T5 + 0.85, WHITE, GOLD)
    headline(ctx, [('Todos los días.', 1)], 540, 1138, 57, t, T5 + 1.45, WHITE, GOLD)
    bp = e_back(prog(t, T5 + 1.9, 0.5))
    if bp > 0:
        s = 'Léelo en www.stones.mx/blog'
        tw = twidth(ctx, s, 'M', 36); bw = (tw + 150) * (0.85 + 0.15 * bp); bh = 94.0; x0 = 540 - bw / 2.0; y0 = 1218.0
        a = min(bp, 1)
        rrect(ctx, x0, y0, bw, bh, 47); src(ctx, GOLD, a); ctx.fill()
        sh = prog(t, T5 + 2.7, 0.8)
        if 0 < sh < 1:
            ctx.save(); rrect(ctx, x0, y0, bw, bh, 47); ctx.clip()
            xs = x0 - 160 + (bw + 320) * sh
            g = cairo.LinearGradient(xs - 90, 0, xs + 90, 0)
            g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.55); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            ctx.set_source(g); ctx.move_to(xs - 90, y0 + bh); ctx.line_to(xs - 40, y0); ctx.line_to(xs + 140, y0); ctx.line_to(xs + 90, y0 + bh); ctx.close_path(); ctx.fill()
            ctx.restore()
        tx = 540 - (tw + 54) / 2.0
        text(ctx, s, tx, y0 + 60, 'M', 36, INK, a)
        ax = tx + tw + 22; ay = y0 + 48
        src(ctx, INK, a); ctx.set_line_width(3.4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(ax, ay); ctx.line_to(ax + 30, ay); ctx.move_to(ax + 18, ay - 11); ctx.line_to(ax + 30, ay); ctx.line_to(ax + 18, ay + 11); ctx.stroke()
        for j in range(2):
            u = ((t * 1.1 + j * 0.35) % 1.0)
            cy = 1352 + j * 20 + 6 * u
            src(ctx, GOLD, a * (0.35 + 0.65 * (1 - u) if j == 0 else 0.35 + 0.65 * u)); ctx.set_line_width(4.2)
            ctx.move_to(540 - 22, cy); ctx.line_to(540, cy + 17); ctx.line_to(540 + 22, cy); ctx.stroke()
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    fa = e_out(prog(t, T5 + 2.3, 0.6))
    text(ctx, 'EDICIÓN DIARIA · STONES BUSINESS GROUP', 540, 1560, 'M', 15.5, SILVER, fa, 'c', 4.2)

def frame(ctx, t):
    if t < T4:
        scene_dark(ctx, t)
    elif t < T5:
        a = e_io(prog(t, T4, XF))
        if a < 1:
            scene_dark(ctx, t)
            ctx.push_group(); scene_light(ctx, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
        else:
            scene_light(ctx, t)
    else:
        a = e_io(prog(t, T5, XF))
        if a < 1:
            scene_light(ctx, t)
            ctx.push_group(); scene_cta(ctx, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
        else:
            scene_cta(ctx, t)

SCENES = [('a_problema', 0.0, T2), ('b_una_base', T2, T3), ('c_tablero', T3, T4), ('d_claro', T4, T5), ('e_cierre', T5, TEND)]

def still(t, path):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    frame(ctx, t); surf.write_to_png(path)

def render(names=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    out = []
    for name, t0, t1 in SCENES:
        final = os.path.join(HERE, 'esc_%s.mp4' % name); out.append(final)
        if names and name not in names: continue
        tmp = os.path.join(HERE, 'tmp_%s.mp4' % name)
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
        n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        for n in range(n0, n1):
            frame(ctx, n / float(FPS)); surf.flush()
            ff.stdin.write(bytes(surf.get_data()))
        ff.stdin.close()
        if ff.wait() != 0: raise SystemExit('ffmpeg fallo en ' + name)
        os.replace(tmp, final); print(name, n1 - n0, 'cuadros')
    lst = os.path.join(HERE, 'lista.txt')
    open(lst, 'w').write(''.join("file '%s'\n" % p for p in out))
    return lst

if __name__ == '__main__':
    load()
    if sys.argv[1] == 'stills':
        for s in sys.argv[2:]:
            still(float(s), os.path.join(HERE, 'prev_%05.2f.png' % float(s)))
    else:
        lst = render(sys.argv[2:] or None)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(HERE, 'tmp_final.mp4')], check=True)
        os.replace(os.path.join(HERE, 'tmp_final.mp4'), os.path.join(HERE, 'explicativo_9x16.mp4'))
        print('listo')
