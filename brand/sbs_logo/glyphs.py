"""Texto a trazos SVG (sin depender de fuentes instaladas)."""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

HERE = os.path.dirname(os.path.abspath(__file__))
_cache = {}


def font(name):
    if name not in _cache:
        _cache[name] = TTFont(os.path.join(HERE, 'fonts', 'package', 'files', name))
    return _cache[name]


def text_path(txt, fname, size, x=0.0, y=0.0, tracking=0.0):
    """Devuelve (d, ancho). y = linea base. tracking en em. El ancho no incluye el tracking final."""
    f = font(fname)
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
    s = size / upm
    pen = SVGPathPen(gs)
    cx = x
    last_adv = 0
    for ch in txt:
        g = cmap.get(ord(ch))
        if g is None:
            cx += size * 0.3
            continue
        tp = TransformPen(pen, (s, 0, 0, -s, cx, y))
        gs[g].draw(tp)
        adv = gs[g].width * s
        cx += adv + tracking * size
        last_adv = adv
    return pen.getCommands(), cx - tracking * size - x


def cap_height(fname, size):
    f = font(fname)
    gs = f.getGlyphSet()
    bp = BoundsPen(gs)
    gs[f.getBestCmap()[ord('H')]].draw(bp)
    return bp.bounds[3] * size / f['head'].unitsPerEm


def glyph(ch, fname, size):
    """Trazo de un solo caracter con origen en (0, linea base). Devuelve (d, avance)."""
    f = font(fname)
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
    s = size / upm
    g = cmap.get(ord(ch))
    if g is None:
        return '', size * 0.3
    pen = SVGPathPen(gs)
    gs[g].draw(TransformPen(pen, (s, 0, 0, -s, 0, 0)))
    return pen.getCommands(), gs[g].width * s
