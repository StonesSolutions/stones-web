import math, os, subprocess
from glyphs import text_path, glyph
import sbs_logo as L

JADE, GOLD, INK, IVORY = L.JADE, L.GOLD, L.INK, L.IVORY
F = L.F_MAIN
CAP = L.CAP


def centered(t, cap, cx, base, track, color, f=F):
    _, w = text_path(t, f, cap / CAP, 0, 0, track)
    d, w = text_path(t, f, cap / CAP, cx - w / 2.0, base, track)
    return '<path d="%s" fill="%s"/>' % (d, color), w


def arc_text(t, cap, cx, cy, r, track, color, bottom=False, f=F):
    size = cap / CAP
    advs = [glyph(ch, f, size)[1] for ch in t]
    total = sum(advs) + track * size * (len(t) - 1)
    out, cur = [], -total / 2.0
    for ch, adv in zip(t, advs):
        mid = cur + adv / 2.0
        phi = mid / r
        d, _ = glyph(ch, f, size)
        if d:
            if not bottom:
                x, y, rot = cx + r * math.sin(phi), cy - r * math.cos(phi), math.degrees(phi)
            else:
                x, y, rot = cx + r * math.sin(phi), cy + r * math.cos(phi), -math.degrees(phi)
            out.append('<path d="%s" fill="%s" transform="translate(%.2f %.2f) rotate(%.2f) translate(%.2f 0)"/>' % (d, color, x, y, rot, -adv / 2.0))
        cur += adv + track * size
    return ''.join(out)


def opt_rings(cx, cy, D, main, acc):
    """Tres aros (la O del logotipo) con S, B, S."""
    sw = D * 0.075
    gap = D * 0.10
    p = []
    for i, ch in enumerate('SBS'):
        x = cx + (i - 1) * (D + gap)
        p.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (x, cy, D / 2.0 - sw / 2.0, main, sw))
        s, _ = centered(ch, D * 0.40, x, cy + D * 0.20, 0, main)
        p.append(s)
    w = 3 * D + 2 * gap
    tr = L._fit('STONE BY STONE', F, D * 0.105, w * 0.86)
    d, _ = text_path('STONE BY STONE', F, D * 0.105 / CAP, cx - w * 0.43, cy + D * 0.5 + D * 0.34, tr)
    p.append('<path d="%s" fill="%s"/>' % (d, acc))
    return ''.join(p)


def opt_steps(cx, cy, s, main, acc):
    """Tres bloques que suben (piedra por piedra) y la flecha arriba."""
    sw = s * 0.06
    rise = s * 0.42
    p = []
    x0 = cx - 1.5 * s
    for i, ch in enumerate('SBS'):
        x = x0 + i * s
        y = cy + s * 0.5 - i * rise
        p.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (x + sw / 2, y - s + sw / 2, s - sw, s - sw, main, sw))
        g, _ = centered(ch, s * 0.46, x + s / 2.0, y - s * 0.27, 0, main)
        p.append(g)
    ax = x0 + 2.5 * s
    top = cy + s * 0.5 - 2 * rise - s
    p.append(L.arrow(ax, top - s * 0.62, s * 0.9, acc))
    tr = L._fit('STONE BY STONE', F, s * 0.115, 3 * s)
    d, _ = text_path('STONE BY STONE', F, s * 0.115 / CAP, x0, cy + s * 0.5 + s * 0.36, tr)
    p.append('<path d="%s" fill="%s"/>' % (d, acc))
    return ''.join(p)


def opt_seal(cx, cy, D, main, acc):
    """Sello: aro, texto en arco, flecha y SBS al centro."""
    p = []
    sw = D * 0.018
    p.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, D / 2.0 - sw / 2.0, main, sw))
    p.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (cx, cy, D * 0.365, main, sw * 0.6))
    cap = D * 0.052
    rb = D * 0.405
    p.append(arc_text('STONE BY STONE', cap, cx, cy, rb, 0.42, acc))
    p.append(arc_text('STONES BUSINESS GROUP', cap * 0.86, cx, cy, rb + cap * 0.86, 0.34, main, bottom=True))
    for sgn in (-1, 1):
        p.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>' % (cx + sgn * (rb + cap / 2.0), cy, D * 0.008, acc))
    p.append(L.arrow(cx, cy - D * 0.135, D * 0.26, acc))
    g, _ = centered('SBS', D * 0.115, cx, cy + D * 0.20, 0.30, main)
    p.append(g)
    return ''.join(p)


def opt_spine(cx, cy, H, main, acc):
    """S B S con la flecha como asta de la B."""
    p = []
    size = H / CAP
    track = 0.30 * size
    dS, wS = glyph('S', F, size)
    aw = H * 1.12 * L.ARROW['w'] / L.ARROW['h']
    bowl_w = H * 0.40
    wB = aw * 0.62 + bowl_w
    total = wS * 2 + wB + 2 * track
    x = cx - total / 2.0
    base = cy + H / 2.0
    p.append('<path d="%s" fill="%s" transform="translate(%.2f %.2f)"/>' % (dS, main, x, base))
    bx = x + wS + track
    ah = H * 1.12
    p.append(L.arrow(bx + aw / 2.0, base - ah / 2.0 + H * 0.0, ah, acc))
    sw = H * 0.105
    x0 = bx + aw * 0.50
    top, mid, bot = base - H + sw / 2.0, base - H * 0.53, base - sw / 2.0
    r1 = (mid - top) / 2.0
    r2 = (bot - mid) / 2.0
    x1 = x0 + bowl_w - r1 * 1.05
    x2 = x0 + bowl_w - r2 * 0.9
    p.append('<path d="M%.2f,%.2f H%.2f A%.2f,%.2f 0 0 1 %.2f,%.2f H%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (x0, top, x1, r1, r1, x1, mid, x0, main, sw))
    p.append('<path d="M%.2f,%.2f H%.2f A%.2f,%.2f 0 0 1 %.2f,%.2f H%.2f" fill="none" stroke="%s" stroke-width="%.2f"/>' % (x0, mid, x2, r2, r2, x2, bot, x0, main, sw))
    p.append('<path d="%s" fill="%s" transform="translate(%.2f %.2f)"/>' % (dS, main, bx + wB + track, base))
    tr = L._fit('STONE BY STONE', F, H * 0.17, total)
    d, _ = text_path('STONE BY STONE', F, H * 0.17 / CAP, x, base + H * 0.52, tr)
    p.append('<path d="%s" fill="%s"/>' % (d, acc))
    return ''.join(p)


if __name__ == '__main__':
    W, H = 2400, 1300
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H),
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050807"/><stop offset=".6" stop-color="#03372a"/><stop offset="1" stop-color="#036D4C"/></linearGradient></defs>',
         '<rect width="%d" height="%d" fill="url(#g)"/>' % (W, H)]
    p.append(opt_rings(600, 300, 190, '#ffffff', GOLD))
    p.append(opt_steps(1750, 420, 170, '#ffffff', GOLD))
    p.append(opt_seal(600, 920, 560, '#ffffff', GOLD))
    p.append(opt_spine(1750, 930, 190, '#ffffff', GOLD))
    p.append('</svg>')
    open('/tmp/proto.svg', 'w').write('\n'.join(p))
    subprocess.run(['rsvg-convert', '-w', '1600', '/tmp/proto.svg', '-o', '/tmp/proto.png'], check=True)
    print('ok')
