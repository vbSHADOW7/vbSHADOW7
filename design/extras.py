"""Toolbox, journey globe, section headings and link buttons."""
import re

from kit import *

# ---------------------------------------------------------------- toolbox (Simple Icons, CC0)
TOOLS = [
    ("Languages", [("python", "Python", "#4B9BE0"), ("openjdk", "Java", "#F0913A"), ("kotlin", "Kotlin", "#A07BFF"), ("dart", "Dart", "#3FB3E8"), ("javascript", "JavaScript", "#F7DF1E")]),
    ("Machine learning", [("pytorch", "PyTorch", "#F2684B"), ("tensorflow", "TensorFlow", "#FF8A2B"), ("opencv", "OpenCV", "#8D79F2"), ("scikitlearn", "scikit-learn", "#F7931E"), ("mediapipe", "MediaPipe", "#2BB5C6"), ("googlegemini", "Gemini", "#A98BF5")]),
    ("Backend and data", [("springboot", "Spring Boot", "#7CC548"), ("flask", "Flask", "#4FC3DA"), ("nodedotjs", "Node.js", "#6DB85A"), ("postgresql", "PostgreSQL", "#7096F0"), ("supabase", "Supabase", "#3FCF8E"), ("redis", "Redis", "#FF5E52")]),
    ("Apps and tools", [("androidstudio", "Android Studio", "#3DDC84"), ("flutter", "Flutter", "#54C5F8"), ("firebase", "Firebase", "#FFA12B"), ("googlecloud", "Google Cloud", "#5C97F7"), ("vercel", "Vercel", T1), ("git", "Git", "#F4583F"), ("linux", "Linux", "#FCC624")]),
]


def icon(slug, x, y, size, col):
    d = re.search(r' d="([^"]+)"', (HERE / f"icons/{slug}.svg").read_text()).group(1)
    return f'<path transform="translate({x:.1f},{y:.1f}) scale({size/24:.4f})" d="{d}" fill="{col}"/>'


def flow(items, x, y, max_w, fs, ic, gap, lh):
    out, cx = "", x
    for slug, name, col in items:
        w = ic + fs * .5 + measure(ins(500), name, fs)
        if cx > x and cx + w > x + max_w:
            cx, y = x, y + lh
        out += icon(slug, cx, y - ic * .80, ic, col) + t(ins(500), name, fs, cx + ic + fs * .5, y, T1)
        cx += w + gap
    return out, y


def toolbox():
    desc = ". ".join(f"{g}: " + ", ".join(n for _, n, _ in it) for g, it in TOOLS)
    body, y = "", 72
    for i, (g, it) in enumerate(TOOLS):
        if i:
            body += f'<path d="M56,{y-50}H1224" {LINE} stroke-width="1.5"/>'
        body += t(ins(600), g, 20, 56, y, T2)
        f, y = flow(it, 262, y, 968, 20, 24, 23, 48)
        body += f
        y += 92
    panel("toolbox", 1280, y - 48, "Toolbox", desc, body, accent=TELEM, glow=(1, 0))
    body, y = "", 72
    for i, (g, it) in enumerate(TOOLS):
        if i:
            body += f'<path d="M44,{y-54}H676" {LINE} stroke-width="1.5"/>'
        body += t(ins(600), g, 27, 44, y, T2)
        f, y = flow(it, 44, y + 58, 640, 29, 34, 32, 60)
        body += f
        y += 104
    panel("toolbox-phone", 720, y - 58, "Toolbox", desc, body, accent=TELEM, glow=(1, 0))


# ---------------------------------------------------------------- journey: Bangalore to Cork on the globe
STEPS = [("Aug 2022", "B.E. in AI and ML", "JSS Academy, Bangalore", GOLD), ("Aug 2025", "2nd place, Cost Event", "SUPRA SAE India, as Powertrain Head", GOLD),
         ("Nov 2025", "AI/ML intern", "Irisidea Techsolutions", GOLD), ("Dec 2025", "Best Project award", "BLAST, an AI blind assist", GOLD),
         ("Sep 2026", "MSc Computing Science", "University College Cork", TELEM), ("Sep 2027", "Ready for a graduate role", "Software or AI/data, in Ireland", None)]
J_TITLE = "Bangalore to Cork"
J_DESC = "A globe with a flight arc from Bangalore to Cork. " + " ".join(f"{a}: {b}, {c}." for a, b, c, _ in STEPS)
LON0, LAT0 = 36, 34      # centre of planets/render.py's globe


def spot(lat, lon, r=1.0):
    p, l, c = math.radians(lat), math.radians(lon - LON0), math.radians(LAT0)
    return r * math.cos(p) * math.sin(l), -r * (math.sin(p) * math.cos(c) - math.cos(p) * math.cos(l) * math.sin(c))


def globe(cx, cy, r, fs):
    size = r * 1120 / 520
    A, B = (12.97, 77.59), (51.90, -8.47)
    vec = lambda la, lo: (math.cos(math.radians(la)) * math.cos(math.radians(lo)), math.cos(math.radians(la)) * math.sin(math.radians(lo)), math.sin(math.radians(la)))
    a, b = vec(*A), vec(*B)
    w = math.acos(sum(i * j for i, j in zip(a, b)))
    pts = []
    for i in range(61):
        u = i / 60
        q = [(math.sin((1 - u) * w) * i_ + math.sin(u * w) * j_) / math.sin(w) for i_, j_ in zip(a, b)]
        x, y = spot(math.degrees(math.asin(q[2])), math.degrees(math.atan2(q[1], q[0])), 1 + .20 * math.sin(math.pi * u))
        pts.append((cx + x * r, cy + y * r))
    L = sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))
    d = "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    key = "".join(f"{i/60*70:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}" for i, (x, y) in enumerate(pts) if i % 2 == 0)
    css = (f".ar{{stroke-dasharray:{L:.1f};animation:ar 9s linear infinite}}@keyframes ar{{0%{{stroke-dashoffset:{L:.1f}}}70%,to{{stroke-dashoffset:0}}}}"
           f".pl{{transform:translate({pts[-1][0]:.1f}px,{pts[-1][1]:.1f}px);animation:pl 9s linear infinite}}@keyframes pl{{{key}to{{transform:translate({pts[-1][0]:.1f}px,{pts[-1][1]:.1f}px)}}}}"
           ".af{animation:af 9s linear infinite}@keyframes af{0%{opacity:0}4%,94%{opacity:1}to{opacity:0}}"
           ".pu{transform-box:fill-box;transform-origin:center;animation:pu 3s ease-out infinite}@keyframes pu{0%{transform:scale(.6);opacity:.9}to{transform:scale(3);opacity:0}}")
    svg = f'<image x="{cx-size/2:.1f}" y="{cy-size/2:.1f}" width="{size:.1f}" height="{size:.1f}" href="{embed(HERE / "img/globe.webp", 84)}"/>'
    svg += f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="{fs*.12:.1f}" stroke-dasharray="1 {fs*.42:.0f}" stroke-linecap="round"/>'
    svg += f'<g class="af"><path class="ar" d="{d}" fill="none" stroke="{GOLD}" stroke-width="{fs*.18:.1f}" stroke-linecap="round"/><g class="pl"><circle r="{fs*.75:.1f}" fill="{GOLD}" opacity=".3"/><circle r="{fs*.34:.1f}" fill="#FFF3D6"/></g></g>'
    for (x, y), name, col, anc, dx, dy in ((pts[0], "Bangalore", GOLD, "middle", 0, fs * 1.75), (pts[-1], "Cork", TELEM, "end", -fs * .9, -fs * .55)):
        tw = measure(ins(600), name, fs)
        tx = x + dx - (tw / 2 if anc == "middle" else tw)
        svg += (f'<circle class="pu" cx="{x:.1f}" cy="{y:.1f}" r="{fs*.5:.1f}" fill="none" stroke="{col}" stroke-width="2"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{fs*.36:.1f}" fill="{col}" stroke="{SPACE1}" stroke-width="2.5"/>'
                f'<rect x="{tx-fs*.5:.1f}" y="{y+dy-fs*1.02:.1f}" width="{tw+fs:.1f}" height="{fs*1.5:.1f}" rx="{fs*.75:.1f}" fill="{SPACE1}" fill-opacity=".8"/>' + t(ins(600), name, fs, tx, y + dy, T1))
    return svg, css


def steps(x, y, fs, row, date_w):
    out, r = "", fs * .34
    lx = x + r + 2
    out += f'<path d="M{lx},{y-fs*.33:.1f}V{y-fs*.33+row*4:.1f}" stroke="{GLOW}" stroke-width="2.5"/><path d="M{lx},{y-fs*.33+row*4:.1f}V{y-fs*.33+row*5:.1f}" stroke="{TELEM}" stroke-opacity=".6" stroke-width="2.5" stroke-dasharray="1 8" stroke-linecap="round"/>'
    for when, what, where, col in STEPS:
        out += (f'<circle cx="{lx}" cy="{y-fs*.33:.1f}" r="{r:.1f}" fill="{col or SPACE1}" stroke="{TELEM if not col else SPACE1}" stroke-width="{3 if not col else 0}"/>'
                + t(ins(500), when, fs * .86, x + fs * 1.5, y, T2) + t(ins(600), what, fs, x + fs * 1.5 + date_w, y, T1)
                + t(ins(400), where, fs * .86, x + fs * 1.5 + date_w, y + fs * 1.3, T2))
        y += row
    return out, y


def journey():
    g, css = globe(930, 330, 268, 20)
    s, _ = steps(56, 166, 22, 76, 108)
    body = stars(4, 1280, 620, 130, 10, lambda x, y: x < 590 or math.dist((x, y), (930, 330)) < 280) + g + t(unb(700), J_TITLE, 37, 56, 98, T1) + s
    panel("journey", 1280, 620, J_TITLE, J_DESC, body, css=css, accent=TELEM, glow=(.75, .4))
    g, css = globe(360, 440, 268, 28)
    s, y = steps(44, 806, 30, 108, 146)
    body = stars(4, 720, 800, 90, 8, lambda x, y: y < 120 or math.dist((x, y), (360, 440)) < 280) + g + t(unb(700), J_TITLE, 47, 44, 100, T1) + s
    panel("journey-phone", 720, round(y - 32), J_TITLE, J_DESC, body, css=css, accent=TELEM, glow=(.5, .3))


# ---------------------------------------------------------------- headings and buttons
def heading(name, s):
    w = measure(unb(600), s, 27)
    for mode, col in (("dark", T1), ("light", SURF1)):
        (ASSETS / f"h-{name}-{mode}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w+2:.0f} 38" width="{w+2:.0f}" height="38" role="img"><title>{s}</title>{t(unb(600), s, 27, 0, 28, col)}</svg>')


LI = "M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28ZM5.34 7.43a2.07 2.07 0 1 1 0-4.13 2.07 2.07 0 0 1 0 4.13ZM7.12 20.45H3.56V9h3.56v11.45Z"


def button(name, s, main, art):
    fs, h = 17, 46
    w = 20 + 20 + 10 + measure(ins(600), s, fs) + 22
    fg = SPACE1 if main else T1
    box = f'<rect x="1" y="1" width="{w-2:.0f}" height="{h-2}" rx="13" fill="{GOLD if main else SURF1}" stroke="{GOLD if main else GLOW}" stroke-width="1.5"/>'
    (ASSETS / f"b-{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h}" width="{w:.0f}" height="{h}" role="img"><title>{s}</title>{box}'
        f'<g transform="translate(20,13) scale({20/24:.4f})" fill="none" stroke="{fg}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{art.format(fg=fg)}</g>{t(ins(600), s, fs, 50, 29, fg)}</svg>')


if __name__ == "__main__":
    toolbox()
    journey()
    heading("work", "Selected work")
    heading("more", "More projects")
    heading("toolbox", "Toolbox")
    button("portfolio", "See my portfolio", True, '<circle cx="12" cy="12" r="5.5"/><path d="M6.6 14.9C2.7 17.6.7 19.9 1.4 20.8c1.1 1.5 6.900-1.4 13-6.200S24.300 4.700 23.200 3.200C22.500 2.300 19.600 3.400 16 5.700"/>')
    button("linkedin", "LinkedIn", False, f'<path d="{LI}" fill="{{fg}}" stroke="none"/>')
    button("email", "Email me", False, '<rect x="2" y="4.500" width="20" height="15" rx="3"/><path d="m3 7 9 6.500L21 7"/>')
