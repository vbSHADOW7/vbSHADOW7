"""Shared tokens and drawing helpers for the profile graphics."""
import base64
import io
import math
import random
from pathlib import Path

from textpath import measure, text_path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
ASSETS.mkdir(exist_ok=True)

# Same palette as vishnubharadwaj.vercel.app
SPACE0, SPACE1, SPACE2 = "#04081A", "#070E22", "#0C1633"
SURF1, SURF2, GLOW = "#101C3A", "#16244A", "#2B3F7A"
T1, T2, T3 = "#EEF1F8", "#B9C3DD", "#8A96BA"
GOLD, TELEM, AURORA = "#F5B83D", "#7CC4FF", "#3FD0C9"
LAV, VERD, EMBER = "#B79CFF", "#8BD46A", "#FF8A4C"
LINE = 'stroke="#B9C3DD" stroke-opacity=".16"'


def unb(w=700):
    return str(HERE / f"fonts/unbounded-latin-{w}-normal.woff")


def ins(w=400):
    return str(HERE / f"fonts/instrument-sans-latin-{w}-normal.woff")


def t(font, s, size, x, y, fill, anchor="start", track=0.0, extra=""):
    """One line of text as outlines, so it looks the same in every browser."""
    d, _ = text_path(font, s, size, x, y, tracking=track, anchor=anchor)
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def wrap(font, s, size, max_w):
    out = []
    for part in s.split("\n"):
        cur = ""
        for w in part.split():
            trial = f"{cur} {w}".strip()
            if cur and measure(font, trial, size) > max_w:
                out.append(cur)
                cur = w
            else:
                cur = trial
        out.append(cur)
    return out


def para(font, s, size, x, y, fill, max_w, lh=1.42):
    """Wrapped text. Returns (svg, baseline of the line after the last)."""
    lines = wrap(font, s, size, max_w)
    svg = "".join(t(font, ln, size, x, y + i * size * lh, fill) for i, ln in enumerate(lines))
    return svg, y + len(lines) * size * lh


def chips(names, x, y, size, col, max_w=9999):
    """Row of tool names. Returns (svg, bottom y)."""
    out, cx, h = [], x, size * 1.95
    for n in names:
        w = measure(ins(500), n, size) + size * 1.4
        if cx + w > x + max_w:
            cx, y = x, y + h + size * .55
        out.append(f'<rect x="{cx:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="{col}" '
                   f'fill-opacity=".09" stroke="{col}" stroke-opacity=".38"/>'
                   + t(ins(500), n, size, cx + size * .7, y + h / 2 + size * .35, T1))
        cx += w + size * .5
    return "".join(out), y + h


def stars(seed, w, h, n, twinkle=0, skip=None):
    r = random.Random(seed)
    out = []
    for i in range(n):
        x, y = r.uniform(0, w), r.uniform(0, h)
        if skip and skip(x, y):
            continue
        rad, o = r.choice([.5, .6, .7, .8, 1, 1.3]), r.uniform(.2, .85)
        c = r.choice([T1] * 5 + [TELEM, "#FFE7B0"])
        a = ""
        if i < twinkle:
            rad += .5
            a = f' class="tw" style="animation-duration:{r.uniform(3, 7):.1f}s;animation-delay:-{r.uniform(0, 6):.1f}s"'
        out.append(f'<circle{a} cx="{x:.0f}" cy="{y:.0f}" r="{rad}" fill="{c}" opacity="{o:.2f}"/>')
    return "".join(out)


def embed(path_or_img, quality=86, **kw):
    """Raster as a data URI, so every graphic is one self-contained file."""
    from PIL import Image
    im = path_or_img if hasattr(path_or_img, "save") else Image.open(path_or_img)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=quality, method=6, **kw)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


BASE_CSS = """.tw{animation:tw 4s ease-in-out infinite alternate}@keyframes tw{0%{opacity:.12}to{opacity:1}}"""
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def panel(name, w, h, title, desc, body, css="", defs="", accent=None, glow=(.85, .1), rx=26, frame=True):
    """Write one panel to assets/<name>.svg."""
    g = ""
    if accent:
        g = (f'<radialGradient id="ac" cx="{glow[0]}" cy="{glow[1]}" r=".75"><stop offset="0" stop-color="{accent}" '
             f'stop-opacity=".20"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>')
    fr = f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="{rx-.75}" fill="none" {LINE} stroke-width="1.5"/>' if frame else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">'
           f'<title id="t">{title}</title><desc id="d">{desc}</desc>'
           f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SPACE2}"/>'
           f'<stop offset="1" stop-color="{SPACE1}"/></linearGradient>{g}'
           f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>{defs}</defs>'
           f'<style>{BASE_CSS}{css}{STILL}</style><g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#bg)"/>'
           + (f'<rect width="{w}" height="{h}" fill="url(#ac)"/>' if accent else "") + f'{body}{fr}</g></svg>')
    p = ASSETS / f"{name}.svg"
    p.write_text(svg)
    print(f"{p.name:26} {len(svg)/1024:6.0f} KB")
