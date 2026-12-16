"""Shared design tokens and helpers for the space/rocketry GitHub profile."""
import math
import random
from textpath import text_path, measure

from pathlib import Path
F = Path(__file__).resolve().parent / "fonts"
UNB = f"{F}/unbounded-latin-{{w}}-normal.woff"
INS = f"{F}/instrument-sans-latin-{{w}}-normal.woff"


def unb(w=600):
    return UNB.format(w=w)


def ins(w=400):
    return INS.format(w=w)


# palette
VOID = "#070E22"
NIGHT = "#101C3A"
DEEP = "#1B2C5C"
GLOW = "#2B3F7A"
STAR = "#EEF1F8"
GOLD = "#F5B83D"
TELEM = "#7CC4FF"
AURORA = "#3FD0C9"
NEBULA = "#6A4BD6"
MUTED = "#B9C3DD"
FAINT = "#6F7BA0"


def wrap(font, text, size, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if measure(font, trial, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def tp(font, text, size, x, y, fill, anchor="start", tracking=0.0, extra=""):
    d, w = text_path(font, text, size, x, y, tracking=tracking, anchor=anchor)
    return f'<path d="{d}" fill="{fill}" {extra}/>', w


def starfield(seed, w, h, n, avoid=None, twinkle=0, max_y=None, cls="tw"):
    rnd = random.Random(seed)
    out, css = [], []
    max_y = max_y or h
    for i in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, max_y)
        if avoid and avoid[0] < x < avoid[2] and avoid[1] < y < avoid[3] and rnd.random() < 0.8:
            continue
        r = rnd.choice([0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.5])
        o = rnd.uniform(0.25, 0.95)
        col = rnd.choice([STAR] * 6 + [TELEM, "#FFE7B0"])
        if twinkle and i % max(1, n // twinkle) == 0:
            dur = rnd.uniform(2.5, 6.5)
            dl = rnd.uniform(0, 6)
            out.append(f'<circle class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:-{dl:.1f}s" '
                       f'cx="{x:.1f}" cy="{y:.1f}" r="{r + 0.4}" fill="{col}" opacity="{o:.2f}"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" opacity="{o:.2f}"/>')
    return "".join(out)


TWINKLE_CSS = """
  .tw { animation: twinkle 4s ease-in-out infinite alternate; }
  @keyframes twinkle { 0% { opacity: .15; } 100% { opacity: 1; } }
"""

REDUCED = """
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
"""


def glint(x, y, s=7, o=0.9, col=STAR):
    return (f'<g opacity="{o}"><circle cx="{x}" cy="{y}" r="1.8" fill="{col}"/>'
            f'<path d="M{x-s},{y}H{x+s}M{x},{y-s}V{y+s}" stroke="{col}" stroke-width="0.7" opacity="0.7"/></g>')


def rocket(scale=1.0, flame=True):
    """Model rocket drawn pointing +x around the origin."""
    f = ""
    if flame:
        f = (f'<ellipse class="plume" cx="-26" cy="0" rx="16" ry="7" fill="{GOLD}" opacity=".45" filter="url(#soft)"/>'
             f'<path class="flame" d="M-17,-3.4 Q-36,0 -17,3.4 Z" fill="{GOLD}"/>'
             f'<path class="flame2" d="M-17,-1.8 Q-27,0 -17,1.8 Z" fill="#FFF3D6"/>')
    return (f'<g transform="scale({scale})">{f}'
            f'<path d="M-15,-3.8 H5 Q12,-3 16,0 Q12,3 5,3.8 H-15 Z" fill="{STAR}"/>'
            f'<path d="M-15,-3.8 L-20,-9.5 L-9,-3.8 Z M-15,3.8 L-20,9.5 L-9,3.8 Z" fill="{TELEM}"/>'
            f'<rect x="-4" y="-3.8" width="2.4" height="7.6" fill="{GLOW}"/>'
            f'<circle cx="4" cy="0" r="1.4" fill="{GLOW}"/></g>')


DEFS_COMMON = """
  <filter id="soft" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="5"/></filter>
  <filter id="glowf" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="neb" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="55"/></filter>
"""


class Bezier:
    def __init__(self, p0, p1, p2, p3, n=2000):
        self.P = (p0, p1, p2, p3)
        self.pts = [self.at(i / n) for i in range(n + 1)]
        self.cum = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.cum.append(self.cum[-1] + math.dist(a, b))
        self.L = self.cum[-1]
        self.n = n

    def at(self, t):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = self.P
        mt = 1 - t
        return (mt**3 * x0 + 3 * mt * mt * t * x1 + 3 * mt * t * t * x2 + t**3 * x3,
                mt**3 * y0 + 3 * mt * mt * t * y1 + 3 * mt * t * t * y2 + t**3 * y3)

    def frac(self, f):
        import bisect
        i = bisect.bisect_left(self.cum, f * self.L)
        i = max(1, min(i, self.n - 1))
        (x0, y0), (x1, y1) = self.pts[i - 1], self.pts[i + 1]
        ang = math.atan2(y1 - y0, x1 - x0)
        return self.pts[i], ang

    def d(self):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = self.P
        return f"M{x0},{y0} C{x1},{y1} {x2},{y2} {x3},{y3}"
