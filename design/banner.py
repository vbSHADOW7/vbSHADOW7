import math, random, sys
from kit import *

W, H = 1280, 480
X = 72

# ---- type ----------------------------------------------------------------------
name, name_w = tp(unb(700), "Vishnu Bharadwaj", 56, X, 192, fill="url(#nameg)", tracking=-0.012)
role, _ = tp(ins(600), "Software and ML engineer", 28, X, 244, fill=GOLD)
uni, _ = tp(ins(400), "MSc Computing Science, University College Cork", 20, X, 282, fill=MUTED)
build_lbl, bl_w = tp(ins(500), "Building", 22, X, 336, fill=FAINT)

PHRASES = ["computer vision models", "LLM agents with tools", "Android apps", "motion-prediction engines"]
T = 15.0
slot = T / len(PHRASES)
tx0 = X + bl_w + 10
typing, tcss = [], []
for i, ph in enumerate(PHRASES):
    d, w = text_path(ins(500), ph, 22, tx0, 336)
    s = i * slot / T * 100
    t_end = s + 1.1 / T * 100
    hold = s + (slot - 0.7) / T * 100
    e_end = s + (slot - 0.25) / T * 100
    n = len(ph)
    pre = f"{s-0.01:.2f}% {{ transform: translateX(0); opacity: 0; }}" if s > 0 else ""
    tcss.append(f"""
  .ty{i} {{ transform-box: view-box; transform-origin: {tx0}px 0; animation: ty{i} {T}s infinite; }}
  @keyframes ty{i} {{
    0% {{ transform: scaleX(0); }}
    {s:.2f}% {{ transform: scaleX(0); animation-timing-function: steps({n}, end); }}
    {t_end:.2f}% {{ transform: scaleX(1); }}
    {hold:.2f}% {{ transform: scaleX(1); animation-timing-function: steps({n}, end); }}
    {e_end:.2f}% {{ transform: scaleX(0); }}
    100% {{ transform: scaleX(0); }} }}
  .ca{i} {{ animation: ca{i} {T}s infinite; opacity: 0; }}
  @keyframes ca{i} {{
    0% {{ transform: translateX(0); opacity: 0; }}
    {pre}
    {s:.2f}% {{ transform: translateX(0); opacity: 1; animation-timing-function: steps({n}, end); }}
    {t_end:.2f}% {{ transform: translateX({w:.1f}px); opacity: 1; }}
    {hold:.2f}% {{ transform: translateX({w:.1f}px); opacity: 1; animation-timing-function: steps({n}, end); }}
    {e_end:.2f}% {{ transform: translateX(0); opacity: 1; }}
    {e_end+0.01:.2f}% {{ opacity: 0; }}
    100% {{ opacity: 0; }} }}""")
    typing.append(f"""
  <clipPath id="cp{i}"><rect class="ty{i}" x="{tx0}" y="312" width="{w+4:.1f}" height="34"/></clipPath>
  <path clip-path="url(#cp{i})" d="{d}" fill="{TELEM}"/>
  <g class="blink"><rect class="ca{i}" x="{tx0+3}" y="317" width="2.5" height="24" fill="{TELEM}"/></g>""")

# ---- planet & trajectory ---------------------------------------------------------
PCX, PCY, PR = 760, 1480, 1080
pad_x = max(720, X + name_w + 70)
pad_y = PCY - math.sqrt(PR**2 - (pad_x - PCX)**2)
traj = Bezier((pad_x, pad_y), (pad_x + 60, 80), (1070, 34), (1236, 330))
STOP, FLIGHT = 0.47, 3.4
(rx, ry), rang = traj.frac(STOP)
ARC = traj.d()

# uncertainty cone around the predicted path
up, lo = [], []
for k in range(0, 41):
    f = STOP + (1 - STOP) * k / 40
    (x, y), a = traj.frac(min(f, 0.999))
    sig = 3 + 44 * ((f - STOP) / (1 - STOP)) ** 1.25
    nx, ny = -math.sin(a), math.cos(a)
    up.append((x + nx * sig, y + ny * sig))
    lo.append((x - nx * sig, y - ny * sig))
cone = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in up + lo[::-1]) + " Z"
edge_u = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in up)
edge_l = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in lo)

fixes = []
for k in range(1, 7):
    f = STOP * k / 7
    (x, y), _ = traj.frac(f)
    dl = 0.4 + FLIGHT * (f / STOP) * 0.8
    s = 5
    fixes.append(f'<path class="fix" style="animation-delay:{dl:.2f}s" d="M{x-s:.1f},{y-s:.1f}L{x+s:.1f},{y+s:.1f}M{x+s:.1f},{y-s:.1f}L{x-s:.1f},{y+s:.1f}"/>')

rnd = random.Random(3)
smoke = []
for k in range(26):
    f = STOP * (k / 26) ** 0.9
    (x, y), _ = traj.frac(max(f, 0.004))
    age = 1 - f / STOP
    r = 4 + 18 * age + rnd.uniform(-2, 2)
    o = 0.05 + 0.10 * age
    dl = 0.4 + FLIGHT * (f / STOP) * 0.8
    smoke.append(f'<circle class="puff" style="animation-delay:{dl:.2f}s" cx="{x+rnd.uniform(-4,4):.1f}" cy="{y+rnd.uniform(-3,3):.1f}" r="{r:.1f}" fill="{STAR}" opacity="{o:.2f}"/>')

# milky band: dense dust along a diagonal behind the right half
band = []
for _ in range(420):
    t = rnd.random()
    bx = 560 + t * 760
    by = 40 + t * 150 + rnd.gauss(0, 34)
    band.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{rnd.choice([0.4,0.5,0.6,0.7])}" fill="{STAR}" opacity="{rnd.uniform(.15,.6):.2f}"/>')

moon_x, moon_y = 1172, 86
craters = "".join(f'<circle cx="{moon_x+dx}" cy="{moon_y+dy}" r="{r}" fill="#7E89A8" opacity=".55"/>'
                  for dx, dy, r in [(-9, -6, 6), (8, 7, 4.5), (6, -12, 3), (-4, 13, 3.5), (13, -2, 2.2)])

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Vishnu Bharadwaj, software and ML engineer</title>
<desc id="d">MSc Computing Science at University College Cork. A model rocket climbs from a planet's horizon through a starfield; measured positions mark the path behind it and its predicted path widens into an uncertainty cone ahead.</desc>
<defs>{DEFS_COMMON}
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{VOID}"/><stop offset=".7" stop-color="{NIGHT}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>
  <linearGradient id="nameg" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{STAR}"/><stop offset="1" stop-color="#BFE0FF"/></linearGradient>
  <radialGradient id="planet" cx=".5" cy="0" r=".6">
    <stop offset="0" stop-color="#1A2D63"/><stop offset=".25" stop-color="#0E1A3D"/><stop offset="1" stop-color="{VOID}"/></radialGradient>
  <radialGradient id="moon" cx=".35" cy=".35" r=".75">
    <stop offset="0" stop-color="#F3F5FB"/><stop offset="1" stop-color="#8E99B8"/></radialGradient>
  <linearGradient id="streak" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{STAR}" stop-opacity="0"/><stop offset="1" stop-color="{STAR}"/></linearGradient>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>
</defs>
<style>{TWINKLE_CSS}
  .fix {{ stroke: {TELEM}; stroke-width: 1.8; stroke-linecap: round; transform-box: fill-box; transform-origin: center;
          animation: pop .35s ease-out both; }}
  .puff {{ animation: puff 1.2s ease-out both; }}
  .flown {{ stroke-dasharray: {traj.L:.1f}; stroke-dashoffset: {traj.L*(1-STOP):.1f};
            animation: fly {FLIGHT}s cubic-bezier(.4,0,.25,1) .4s both; }}
  .ahead {{ animation: fade 1s ease-out {FLIGHT+0.3:.2f}s both; }}
  .mover {{ offset-path: path('{ARC}'); offset-rotate: auto; offset-distance: {STOP*100:.1f}%;
            animation: travel {FLIGHT}s cubic-bezier(.4,0,.25,1) .4s both; }}
  .flame {{ transform-origin: -17px 0; animation: burn .09s ease-in-out infinite alternate; }}
  .flame2 {{ transform-origin: -17px 0; animation: burn .07s ease-in-out infinite alternate-reverse; }}
  .plume {{ animation: plume .5s ease-in-out infinite alternate; }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  .shoot {{ animation: shoot 11s linear 2s infinite; opacity: 0; }}
  .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 2.4s ease-out infinite; }}
  @keyframes fly {{ from {{ stroke-dashoffset: {traj.L:.1f}; }} }}
  @keyframes travel {{ from {{ offset-distance: 0%; }} }}
  @keyframes pop {{ from {{ opacity: 0; transform: scale(.3); }} }}
  @keyframes puff {{ from {{ opacity: 0; transform: scale(.4); }} }}
  @keyframes fade {{ from {{ opacity: 0; }} }}
  @keyframes burn {{ to {{ transform: scaleX(1.45); }} }}
  @keyframes plume {{ to {{ opacity: .7; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @keyframes shoot {{ 0% {{ opacity: 0; transform: translate(0,0); }} 1% {{ opacity: 1; }}
                      7% {{ opacity: 0; transform: translate(-260px,120px); }} 100% {{ opacity: 0; transform: translate(-260px,120px); }} }}
  @keyframes pulse {{ from {{ opacity: .8; transform: scale(1); }} to {{ opacity: 0; transform: scale(3.2); }} }}
  {''.join(tcss)}
  {REDUCED}
</style>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <g filter="url(#neb)">
    <ellipse cx="930" cy="150" rx="330" ry="100" fill="{NEBULA}" opacity=".42" transform="rotate(-14 930 150)"/>
    <ellipse cx="1080" cy="230" rx="210" ry="80" fill="{AURORA}" opacity=".20"/>
    <ellipse cx="720" cy="70" rx="200" ry="60" fill="#B04FC0" opacity=".20"/>
    <ellipse cx="260" cy="40" rx="280" ry="55" fill="{NEBULA}" opacity=".16"/>
  </g>
  {''.join(band)}
  {starfield(11, W, H, 260, avoid=(40, 120, 700, 360), twinkle=40, max_y=410)}
  {glint(560, 46)}{glint(1010, 300, 6, .7)}{glint(330, 24, 6, .8)}{glint(1250, 200, 5, .7, TELEM)}

  <g class="shoot"><path d="M640,30 L720,-8" stroke="url(#streak)" stroke-width="1.6" stroke-linecap="round" transform="rotate(180 680 11)"/></g>

  <!-- moon -->
  <circle cx="{moon_x}" cy="{moon_y}" r="52" fill="{STAR}" opacity=".18" filter="url(#soft)"/>
  <circle cx="{moon_x}" cy="{moon_y}" r="27" fill="url(#moon)"/>
  {craters}
  <path d="M{moon_x-27},{moon_y} A27,27 0 0,0 {moon_x+27},{moon_y} A33,27 0 0,1 {moon_x-27},{moon_y}" fill="{VOID}" opacity=".35"/>

  <!-- planet -->
  <circle cx="{PCX}" cy="{PCY}" r="{PR}" fill="none" stroke="{AURORA}" stroke-width="16" opacity=".35" filter="url(#soft)"/>
  <circle cx="{PCX}" cy="{PCY}" r="{PR}" fill="url(#planet)"/>
  <circle cx="{PCX}" cy="{PCY}" r="{PR}" fill="none" stroke="{TELEM}" stroke-width="1.6" opacity=".75"/>

  <!-- predicted path with widening uncertainty -->
  <g class="ahead">
    <path d="{cone}" fill="{TELEM}" opacity=".07"/>
    <path d="{edge_u}" fill="none" stroke="{TELEM}" stroke-opacity=".28" stroke-width="1" stroke-dasharray="1 6" stroke-linecap="round"/>
    <path d="{edge_l}" fill="none" stroke="{TELEM}" stroke-opacity=".28" stroke-width="1" stroke-dasharray="1 6" stroke-linecap="round"/>
    <path d="{ARC}" fill="none" stroke="{TELEM}" stroke-opacity=".7" stroke-width="1.8" stroke-dasharray="2 9" stroke-linecap="round"/>
  </g>

  <!-- flown path -->
  <g filter="url(#soft)">{''.join(smoke)}</g>
  <path class="flown" d="{ARC}" fill="none" stroke="{GOLD}" stroke-width="7" opacity=".35" filter="url(#soft)"/>
  <path class="flown" d="{ARC}" fill="none" stroke="{GOLD}" stroke-width="2.6" stroke-linecap="round"/>
  {''.join(fixes)}

  <!-- launch pad -->
  <path d="M{pad_x-16},{pad_y+1}H{pad_x+16}" stroke="{MUTED}" stroke-width="2.4" stroke-linecap="round"/>
  <path d="M{pad_x-9},{pad_y+1}V{pad_y-20}" stroke="{MUTED}" stroke-width="1.6" opacity=".6"/>
  <circle class="pulse" cx="{pad_x}" cy="{pad_y}" r="4" fill="none" stroke="{GOLD}" stroke-width="1.5"/>

  <g class="mover">{rocket(1.75)}</g>

  {name}{role}{uni}{build_lbl}
  {''.join(typing)}
</g>
</svg>"""

from pathlib import Path
out = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent.parent / "assets" / "banner.svg")
open(out, "w").write(svg)
print("name_w", round(name_w), "pad", round(pad_x), round(pad_y), "rest", round(rx), round(ry), "len", round(traj.L), "kb", len(svg) // 1024)
