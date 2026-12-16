import math, random, os
from kit import *

from pathlib import Path
OUT = str(Path(__file__).resolve().parent.parent / "assets")
os.makedirs(OUT, exist_ok=True)


def save(name, svg):
    open(f"{OUT}/{name}", "w").write(svg)
    print(name, len(svg) // 1024, "KB")


# ---------------------------------------------------------------- section headers
def header(title, fname, seed):
    W, H = 1280, 100
    t, tw = tp(unb(600), title, 32, 96, 63, fill=STAR)
    x1 = 96 + tw + 28
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}">
<defs>{DEFS_COMMON}
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{NIGHT}"/><stop offset="1" stop-color="{VOID}"/></linearGradient>
  <linearGradient id="fadeline" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TELEM}" stop-opacity=".7"/><stop offset="1" stop-color="{TELEM}" stop-opacity="0"/></linearGradient>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<style>{TWINKLE_CSS}
  .orbit {{ transform-origin: 52px 50px; animation: spin 6s linear infinite; }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  {REDUCED}
</style>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <ellipse cx="1100" cy="50" rx="260" ry="40" fill="{NEBULA}" opacity=".25" filter="url(#neb)"/>
  {starfield(seed, W, H, 70, avoid=(0, 0, x1, H), twinkle=10)}
  <circle cx="52" cy="50" r="9" fill="{GOLD}"/>
  <circle cx="52" cy="50" r="18" fill="none" stroke="{TELEM}" stroke-opacity=".55" stroke-width="1.2"/>
  <g class="orbit"><circle cx="70" cy="50" r="3.2" fill="{TELEM}"/></g>
  {t}
  <path d="M{x1},50 H{W-60}" stroke="url(#fadeline)" stroke-width="1.6" stroke-dasharray="2 9" stroke-linecap="round"/>
</g></svg>"""
    save(fname, svg)


# ---------------------------------------------------------------- timeline
def timeline():
    W, H = 1280, 430
    path = Bezier((70, 320), (420, 320), (820, 215), (1215, 130))
    stops = [
        (0.03, "Aug 2022", "B.E. in AI & ML", "JSS Academy, Bangalore", "past"),
        (0.22, "Aug 2025", "2nd, Cost Event", "SUPRA SAE India", "past"),
        (0.41, "Nov 2025", "AI/ML intern", "Irisidea, Bengaluru", "past"),
        (0.60, "Dec 2025", "Best Project", "BLAST blind assist", "past"),
        (0.79, "Sep 2026", "MSc at UCC", "Computing Science", "now"),
        (0.975, "2027", "Next launch", "Graduate roles in Ireland", "next"),
    ]
    now_f = 0.79
    L = path.L
    parts, labels = [], []
    for f, date, title, sub, kind in stops:
        (x, y), _ = path.frac(f)
        anchor = "end" if kind == "next" else ("start" if f < 0.05 else "middle")
        lx = x + (8 if anchor == "start" else 0)
        if f < 0.05:
            ly = y + 40
            d_svg, _ = tp(unb(600), date, 20, x - 8, ly, fill=GOLD)
            t_svg, _ = tp(ins(600), title, 22, x - 8, ly + 28, fill=STAR)
            s_svg, _ = tp(ins(400), sub, 18, x - 8, ly + 52, fill=MUTED)
        elif kind == "next":
            lx = x + 10
        if f < 0.05:
            ly = y + 40
            d_svg, _ = tp(unb(600), date, 20, x - 8, ly, fill=GOLD)
            t_svg, _ = tp(ins(600), title, 22, x - 8, ly + 28, fill=STAR)
            s_svg, _ = tp(ins(400), sub, 18, x - 8, ly + 52, fill=MUTED)
        elif kind == "next":
            # below the point, right-aligned: the path is highest here so there is room underneath
            ly = y + 48
            d_svg, _ = tp(unb(600), date, 20, x + 12, ly, fill=TELEM, anchor="end")
            t_svg, _ = tp(ins(600), title, 22, x + 12, ly + 28, fill=STAR, anchor="end")
            s_svg, _ = tp(ins(400), sub, 18, x + 12, ly + 52, fill=MUTED, anchor="end")
        else:
            d_svg, _ = tp(unb(600), date, 20, lx, y - 76, fill=GOLD, anchor=anchor)
            t_svg, _ = tp(ins(600), title, 22, lx, y - 46, fill=STAR, anchor=anchor)
            s_svg, _ = tp(ins(400), sub, 18, lx, y - 22, fill=MUTED, anchor=anchor)
        labels.append(d_svg + t_svg + s_svg)
        if kind == "past":
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{GOLD}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="none" stroke="{GOLD}" stroke-opacity=".35"/>')
        elif kind == "now":
            parts.append(f'<circle class="pulse" cx="{x:.1f}" cy="{y:.1f}" r="8" fill="none" stroke="{GOLD}" stroke-width="2"/>'
                         f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{GOLD}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{VOID}"/>')
        else:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{VOID}" stroke="{TELEM}" stroke-width="1.8" stroke-dasharray="3 4"/>')
    (nx, ny), na = path.frac(now_f + 0.06)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Journey so far</title>
<desc id="d">Aug 2022: started a B.E. in AI and ML at JSS Academy, Bangalore. Aug 2025: 2nd place in the Cost Event at SUPRA SAE India. Nov 2025: AI/ML intern at Irisidea, Bengaluru. Dec 2025: Best Project award for BLAST, an AI blind assist. Sep 2026: MSc Computing Science at University College Cork. Next, 2027: graduate roles in Ireland.</desc>
<defs>{DEFS_COMMON}
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VOID}"/><stop offset="1" stop-color="{NIGHT}"/></linearGradient>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath>
</defs>
<style>{TWINKLE_CSS}
  .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 2.2s ease-out infinite; }}
  @keyframes pulse {{ from {{ opacity: .9; transform: scale(1); }} to {{ opacity: 0; transform: scale(2.8); }} }}
  .draw {{ stroke-dasharray: {L:.1f}; stroke-dashoffset: {L*(1-now_f):.1f}; animation: draw 2.6s cubic-bezier(.4,0,.25,1) .3s both; }}
  @keyframes draw {{ from {{ stroke-dashoffset: {L:.1f}; }} }}
  .mover {{ offset-path: path('{path.d()}'); offset-rotate: auto; offset-distance: {(now_f+0.12)*100:.1f}%;
            animation: travel 2.6s cubic-bezier(.4,0,.25,1) .3s both; }}
  @keyframes travel {{ from {{ offset-distance: 0%; }} }}
  .flame {{ transform-origin: -17px 0; animation: burn .09s ease-in-out infinite alternate; }}
  .flame2 {{ transform-origin: -17px 0; animation: burn .07s ease-in-out infinite alternate-reverse; }}
  .plume {{ animation: plume .5s ease-in-out infinite alternate; }}
  @keyframes burn {{ to {{ transform: scaleX(1.45); }} }}
  @keyframes plume {{ to {{ opacity: .7; }} }}
  {REDUCED}
</style>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <ellipse cx="300" cy="80" rx="320" ry="70" fill="{NEBULA}" opacity=".22" filter="url(#neb)"/>
  <ellipse cx="1050" cy="300" rx="260" ry="60" fill="{AURORA}" opacity=".12" filter="url(#neb)"/>
  {starfield(21, W, H, 160, twinkle=24)}
  <path d="{path.d()}" fill="none" stroke="{TELEM}" stroke-opacity=".55" stroke-width="1.6" stroke-dasharray="2 9" stroke-linecap="round"/>
  <path class="draw" d="{path.d()}" fill="none" stroke="{GOLD}" stroke-width="6" opacity=".3" filter="url(#soft)"/>
  <path class="draw" d="{path.d()}" fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-linecap="round"/>
  {''.join(parts)}
  <g class="mover">{rocket(1.25)}</g>
  {''.join(labels)}
</g></svg>"""
    save("timeline.svg", svg)


# ---------------------------------------------------------------- project cards
ACCENTS = [GOLD, TELEM, AURORA, "#B79CFF"]


def card(fname, tag, title, desc, chips, accent, seed):
    W, H = 600, 300
    rnd = random.Random(seed)
    tag_svg, _ = tp(ins(600), tag, 16, 36, 50, fill=accent)
    title_svg, _ = tp(unb(600), title, 28, 36, 96, fill=STAR)
    lines = wrap(ins(400), desc, 19, 520)
    assert len(lines) <= 4, (title, lines)
    body = "".join(tp(ins(400), ln, 19, 36, 136 + i * 27, fill=MUTED)[0] for i, ln in enumerate(lines))
    cx, chip_svg = 36, []
    for c in chips:
        cw = measure(ins(500), c, 15) + 26
        chip_svg.append(f'<rect x="{cx}" y="{H-58}" width="{cw:.1f}" height="30" rx="15" fill="{accent}" fill-opacity=".10" stroke="{accent}" stroke-opacity=".45"/>')
        chip_svg.append(tp(ins(500), c, 15, cx + 13, H - 37.5, fill=accent)[0])
        cx += cw + 10
    # little planet with a ring, top-right
    px, py, pr = 540, 52, 15
    planet = (f'<circle cx="{px}" cy="{py}" r="{pr+12}" fill="{accent}" opacity=".18" filter="url(#soft)"/>'
              f'<circle cx="{px}" cy="{py}" r="{pr}" fill="url(#pg)"/>'
              f'<ellipse cx="{px}" cy="{py}" rx="{pr+11}" ry="5" fill="none" stroke="{accent}" stroke-opacity=".7" stroke-width="1.4" transform="rotate(-18 {px} {py})"/>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}: {desc}">
<defs>{DEFS_COMMON}
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{NIGHT}"/><stop offset="1" stop-color="{VOID}"/></linearGradient>
  <radialGradient id="pg" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="{STAR}"/><stop offset=".45" stop-color="{accent}"/><stop offset="1" stop-color="{DEEP}"/></radialGradient>
  <clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20"/></clipPath>
</defs>
<style>{TWINKLE_CSS}{REDUCED}</style>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <ellipse cx="{rnd.randint(380,560)}" cy="{rnd.randint(20,90)}" rx="200" ry="70" fill="{accent}" opacity=".12" filter="url(#neb)"/>
  {starfield(seed, W, H, 55, avoid=(20, 20, 480, 240), twinkle=8)}
  {planet}
  {tag_svg}{title_svg}{body}{''.join(chip_svg)}
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="none" stroke="{GLOW}" stroke-width="1.5"/>
</svg>"""
    save(fname, svg)


PROJECTS = [
    ("card-selkie.svg", "Solo project, UCC", "Selkie",
     "Android app for Cork sea swimmers: live sea temperature, waves, tides and EPA water quality for 12 swim spots, cached for offline use.",
     ["Kotlin", "Room", "Retrofit"]),
    ("card-syncspace.svg", "Team of 6, UCC", "SyncSpace",
     "Roommate-matching web app. I built most of the Spring Boot backend: auth, swipe deck, matches, ranking and listing photo checks.",
     ["Java", "Spring Boot", "Supabase"]),
    ("card-motion.svg", "Irisidea", "Motion prediction",
     "Kalman-style predict-and-correct engine that turns GPS fixes every 10–15 s into smooth, route-following vehicle movement.",
     ["Python", "Redis"]),
    ("card-trueline.svg", "Team of 3, Corkathon 2026", "Trueline",
     "Daily finance brief that links every figure to its source file and row. I fixed bugs, hardened security and deployed it.",
     ["Node.js", "PostgreSQL", "Vercel"]),
    ("card-blast.svg", "Team of 4, Best Project award", "BLAST blind assist",
     "Voice assistant for visually impaired people: spoken object distances with YOLOv8 and MiDaS, scene and text answers with Gemini.",
     ["Python", "YOLOv8", "Gemini"]),
    ("card-agent.svg", "Personal project", "Helper agent",
     "Google ADK assistant with custom function-calling tools, Google Search and per-agent model settings in a YAML config.",
     ["Python", "Google ADK", "Gemini"]),
    ("card-chatbot.svg", "Personal project", "Voice chatbot",
     "Talk to it in English, Hindi or Telugu: offline Vosk speech recognition, Gemini replies and spoken answers on Android.",
     ["Kotlin", "Vosk", "Flask"]),
    ("card-drowsiness.svg", "Personal project", "Drowsiness alarm",
     "Real-time alarm that beeps when your eye aspect ratio stays low for 2 seconds, using MediaPipe face landmarks.",
     ["Python", "OpenCV", "MediaPipe"]),
]


# ---------------------------------------------------------------- footer
def footer():
    W, H = 1280, 230
    l1, _ = tp(unb(600), "Open to graduate roles in Ireland", 30, W / 2, 92, fill=STAR, anchor="middle")
    l2, _ = tp(ins(400), "Software engineering, ML and AI/data. Let's talk.", 20, W / 2, 128, fill=MUTED, anchor="middle")
    PCX, PCY, PR = 640, 1560, 1360
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Open to graduate roles in Ireland: software engineering, ML and AI/data.">
<defs>{DEFS_COMMON}
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VOID}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>
  <radialGradient id="planet" cx=".5" cy="0" r=".6"><stop offset="0" stop-color="#1A2D63"/><stop offset=".3" stop-color="#0E1A3D"/><stop offset="1" stop-color="{VOID}"/></radialGradient>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath>
</defs>
<style>{TWINKLE_CSS}
  .sat {{ offset-path: path('M-40,60 Q640,-30 1320,60'); offset-rotate: 0deg; animation: sat 24s linear infinite; }}
  @keyframes sat {{ from {{ offset-distance: 0%; }} to {{ offset-distance: 100%; }} }}
  {REDUCED}
</style>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <ellipse cx="640" cy="40" rx="420" ry="60" fill="{NEBULA}" opacity=".25" filter="url(#neb)"/>
  {starfield(31, W, H, 140, avoid=(300, 50, 980, 150), twinkle=20, max_y=200)}
  <g class="sat"><rect x="-3" y="-2" width="6" height="4" fill="{STAR}"/><rect x="-11" y="-1" width="6" height="2" fill="{TELEM}"/><rect x="5" y="-1" width="6" height="2" fill="{TELEM}"/></g>
  <circle cx="{PCX}" cy="{PCY}" r="{PR}" fill="none" stroke="{AURORA}" stroke-width="16" opacity=".35" filter="url(#soft)"/>
  <circle cx="{PCX}" cy="{PCY}" r="{PR}" fill="url(#planet)"/>
  <circle cx="{PCX}" cy="{PCY}" r="{PR}" fill="none" stroke="{TELEM}" stroke-width="1.6" opacity=".75"/>
  {l1}{l2}
</g></svg>"""
    save("footer.svg", svg)


if __name__ == "__main__":
    for i, (title, fname) in enumerate([("Journey so far", "h-journey.svg"), ("Industry work", "h-industry.svg"),
                                        ("Projects", "h-projects.svg"), ("Tech stack", "h-stack.svg")]):
        header(title, fname, 40 + i)
    timeline()
    for i, p in enumerate(PROJECTS):
        card(p[0], p[1], p[2], p[3], p[4], ACCENTS[i % 4], 100 + i)
    footer()
