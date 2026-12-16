"""Turn a line of text into an SVG path using a real font, with HarfBuzz shaping (kerning)."""
import io
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

_cache = {}


def _load(path):
    if path not in _cache:
        tt = TTFont(path)
        buf = io.BytesIO()
        tt.flavor = None
        tt.save(buf)
        data = buf.getvalue()
        face = hb.Face(data)
        font = hb.Font(face)
        _cache[path] = (tt, font, tt["head"].unitsPerEm)
    return _cache[path]


def shape(path, text, size, tracking=0.0):
    tt, font, upem = _load(path)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    scale = size / upem
    glyphset = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    x = 0.0
    out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        out.append((order[info.codepoint], x + pos.x_offset * scale, pos.y_offset * scale))
        x += pos.x_advance * scale + tracking * size
    width = x - tracking * size
    return out, width, glyphset, scale


def text_path(path, text, size, x0, y0, tracking=0.0, anchor="start"):
    glyphs, width, glyphset, scale = shape(path, text, size, tracking)
    if anchor == "end":
        x0 -= width
    elif anchor == "middle":
        x0 -= width / 2
    pen = SVGPathPen(glyphset, ntos=lambda v: ('%.1f' % v).rstrip('0').rstrip('.'))
    for name, gx, gy in glyphs:
        # font units are y-up; SVG is y-down
        t = TransformPen(pen, (scale, 0, 0, -scale, x0 + gx, y0 - gy))
        glyphset[name].draw(t)
    return pen.getCommands(), width


def measure(path, text, size, tracking=0.0):
    return shape(path, text, size, tracking)[1]
