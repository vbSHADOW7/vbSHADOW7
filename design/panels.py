"""The two wide project panels: deepfake detection chart and motion-prediction map."""
import json

from kit import *


# ---------------------------------------------------------------- deepfake detection
# Equal error rate in %, from voice-deepfake-detection/RESULTS.md (AASIST row, E4 row)
TESTS = [("Lab benchmark", .83, 1.54), ("Phone lines", 8.15, 3.69), ("Real-world clips", 43.02, 20.82),
         ("New voice generators", 48.70, 30.99)]
MINE, BASE = "#A98BF5", "#5A678F"
D_TITLE = "Voice deepfake detection"
D_BODY = ("Detectors that look near-perfect in the lab fall apart on real audio. Mine uses features from a large pretrained "
          "speech model and trains on noisy, compressed copies. On phone lines and real-world clips, its error rate is less than half that of a strong published detector.")
D_DESC = "Equal error rate, lower is better. " + " ".join(f"{n}: AASIST {a:.1f}%, my model {b:.1f}%." for n, a, b in TESTS)


def eer_chart(x, y, w, fs, row, bar, name_w):
    """Paired bars. name_w=0 puts each name above its bars (phone)."""
    x0, span = x + name_w, w - name_w - fs * 3.6
    px = lambda v: v / 50 * span
    out, yy = [], y
    top = y
    for name, a, b in TESTS:
        if name_w:
            out.append(t(ins(600), name, fs, x0 - fs * 1.1, yy + bar + 1 + fs * .35, T1, "end"))
        else:
            out.append(t(ins(600), name, fs, x, yy - fs * .55, T1))
        for v, c, dy, wt in ((a, BASE, 0, 400), (b, MINE, bar + 2, 700)):
            r = min(4, px(v) / 2)
            lab = f"{v:.1f}%"
            if v > 40:      # inside the bar, clear of the 50% line
                num = t(ins(600), lab, fs * .92, x0 + px(v) - fs * .5, yy + dy + bar / 2 + fs * .33, "#FFFFFF", "end")
            else:
                num = t(ins(wt), lab, fs * .92, x0 + px(v) + fs * .5, yy + dy + bar / 2 + fs * .33, T1 if wt == 700 else T2)
            out.append(f'<path d="M{x0},{yy+dy}h{px(v)-r:.1f}q{r},0 {r},{r}v{bar-2*r}q0,{r} {-r},{r}h{-(px(v)-r):.1f}z" fill="{c}"/>' + num)
        yy += row
    bot = yy - row + 2 * bar + 14
    g = f'<path d="M{x0},{top-10}V{bot}" {LINE} stroke-width="1.5"/>'
    gx = x0 + span
    g += f'<path d="M{gx},{top-10}V{bot}" stroke="{T2}" stroke-width="1.5" stroke-dasharray="6 4" opacity=".7"/>'
    g += t(ins(400), "50% is guessing", fs * .88, gx, bot + fs * 1.25, T2, "middle" if name_w else "end")
    return g + "".join(out), bot


def key(x, y, fs, items, stack=False):
    out = []
    for s, c in items:
        out.append(f'<rect x="{x}" y="{y-fs*.72:.1f}" width="{fs*.8:.1f}" height="{fs*.8:.1f}" rx="3" fill="{c}"/>' + t(ins(500), s, fs, x + fs * 1.25, y, T1))
        if stack:
            y += fs * 1.6
        else:
            x += measure(ins(500), s, fs) + fs * 2.9
    return "".join(out)


def deepfake():
    leg = [("AASIST, a published detector", BASE), ("My model", MINE)]
    chart, _ = eer_chart(560, 168, 672, 20, 80, 21, 218)
    ti, y = para(unb(700), D_TITLE, 37, 56, 98, T1, 420, 1.24)
    p, y = para(ins(400), D_BODY, 21, 56, y + 14, T2, 420, 1.46)
    c, _ = chips(["PyTorch", "XLS-R", "WavLM", "Gradio"], 56, y + 2, 18, LAV, 430)
    body = (ti + p + c + t(ins(600), "Equal error rate, lower is better", 23, 560, 92, T1) + key(560, 131, 19, leg) + chart)
    panel("deepfake", 1280, 532, D_TITLE, D_DESC, body, accent=LAV, glow=(.1, 0))

    chart, bot = eer_chart(44, 742, 632, 27, 128, 27, 0)
    ti, y = para(unb(700), D_TITLE, 47, 44, 96, T1, 632, 1.24)
    p, y = para(ins(400), D_BODY, 29, 44, y + 14, T2, 632, 1.45)
    body = ti + p + t(ins(600), "Equal error rate, lower is better", 30, 44, y + 46, T1) + key(44, y + 94, 26, leg, True)
    print("  phone chart starts under", y + 94 + 42)
    panel("deepfake-phone", 720, bot + 76, D_TITLE, D_DESC, body + chart, accent=LAV, glow=(.1, 0))


# ---------------------------------------------------------------- motion prediction
TRIP = json.loads((HERE / "trip.json").read_text())
SPEED = 7
M_TITLE = "Motion prediction"
M_BODY = ("A bus reports its position only every 10 to 15 seconds, so on a live map it freezes, then jumps. "
          "This engine predicts along the route in between and corrects itself at each new fix. I wrote most of it as an intern at Irisidea.")
M_DESC = ("Animated map. A blue ring jumps between raw GPS fixes 10 to 15 seconds apart, while a gold marker from the prediction engine glides along the road.")


def trip_map(ox, oy, k, sw):
    """Animated map in panel units. (ox, oy) is the road's local origin, k is units per metre."""
    f = lambda x, y: (ox + x * k, oy - y * k)
    end = TRIP["shown"][-1][0] + 1
    dur = end / SPEED
    pc = lambda s: f"{s/end*100:.2f}%"
    road = "M" + "L".join("%.1f,%.1f" % f(*p) for p in TRIP["road"])
    pts = [f(x, y) for _, x, y, _ in TRIP["shown"]]
    L, cum = 0, [0]
    for a, b in zip(pts, pts[1:]):
        L += math.dist(a, b)
        cum.append(L)
    glide = "".join(f"{pc(s[0])}{{transform:translate({p[0]:.1f}px,{p[1]:.1f}px)}}" for s, p in zip(TRIP["shown"], pts))
    trail = "".join(f"{pc(s[0])}{{stroke-dashoffset:{L-c:.1f}}}" for s, c in zip(TRIP["shown"], cum))
    halo = "".join(f"{pc(s[0])}{{transform:scale({.55+1.5*(1-s[3]):.2f})}}" for s in TRIP["shown"][::2])
    fx = [(s, *f(x, y)) for s, x, y in TRIP["fixes"]]
    jump = "".join(f"{pc(s)}{{transform:translate({x:.1f}px,{y:.1f}px)}}" for s, x, y in fx)
    last = lambda p: f"to{{transform:translate({p[-2]:.1f}px,{p[-1]:.1f}px)}}"
    m = len(pts) * 3 // 5          # still frame, used when animation is off
    q = [p for p in fx if p[0] <= TRIP["shown"][m][0]][-1]
    css = (f".gl{{transform:translate({pts[m][0]:.1f}px,{pts[m][1]:.1f}px)}}.ju{{transform:translate({q[1]:.1f}px,{q[2]:.1f}px)}}.tr{{stroke-dashoffset:{L-cum[m]:.1f}}}"
           f".gl{{animation:gl {dur:.1f}s linear infinite}}@keyframes gl{{{glide}{last(pts[-1])}}}"
           f".tr{{stroke-dasharray:{L:.1f};animation:tr {dur:.1f}s linear infinite}}@keyframes tr{{{trail}to{{stroke-dashoffset:0}}}}"
           f".ha{{animation:ha {dur:.1f}s linear infinite}}@keyframes ha{{{halo}}}"
           f".ju{{animation:ju {dur:.1f}s step-end infinite}}@keyframes ju{{{jump}}}"
           f".fd{{animation:fd {dur:.1f}s linear infinite}}@keyframes fd{{0%{{opacity:0}}1.5%,97%{{opacity:1}}to{{opacity:0}}}}")
    marks = ""
    for i, (s, x, y) in enumerate(fx):
        css += f"@keyframes x{i}{{0%{{opacity:0}}{max(0,s/end*100-.01):.2f}%{{opacity:0}}{pc(s)}{{opacity:1}}to{{opacity:.45}}}}"
        marks += f'<circle style="animation:x{i} {dur:.1f}s linear infinite" cx="{x:.1f}" cy="{y:.1f}" r="{sw*.62:.1f}" fill="{TELEM}"/>'
    sx, sy = f(*TRIP["stop"])
    # Side streets, a river and a park, in metres. Scenery only.
    st = [[(-140, 150), (40, 170), (120, 260), (150, 420)], [(90, 20), (60, -80), (90, -200)], [(190, 40), (260, -40), (420, -60), (520, 60)],
          [(260, 130), (200, 220), (210, 420)], [(350, 190), (380, 300), (340, 420)], [(450, 150), (560, 210), (730, 240)],
          [(620, 50), (660, -60), (640, -200)], [(690, 130), (800, 90), (900, 110)], [(730, 240), (760, 330), (740, 430)],
          [(-140, 60), (0, 60)], [(120, 260), (210, 250), (380, 300), (560, 330), (760, 330)], [(420, -60), (440, -200)], [(-140, -70), (60, -80), (260, -40)],
          [(560, 210), (560, 330), (580, 430)], [(660, -60), (900, -40)]]
    city = "".join("M%.0f,%.0f" % f(*p[0]) + "".join("L%.0f,%.0f" % f(*q) for q in p[1:]) for p in st)
    river = "M%.0f,%.0fC%.0f,%.0f %.0f,%.0f %.0f,%.0f" % (*f(-160, 330), *f(60, 330), *f(40, 420), *f(240, 440))
    river2 = "M%.0f,%.0fC%.0f,%.0f %.0f,%.0f %.0f,%.0f" % (*f(230, -210), *f(330, -110), *f(520, -170), *f(900, -130))
    px, py = f(430, 262)
    svg = (f'<path d="{river}M0,0{river2}" fill="none" stroke="#12355E" stroke-width="{sw*4.2:.0f}" stroke-linecap="round" opacity=".7"/>'
           f'<rect x="{px:.0f}" y="{py:.0f}" width="{95*k:.0f}" height="{72*k:.0f}" rx="{16*k:.0f}" fill="#1B4A43" opacity=".55" transform="rotate(-6 {px:.0f} {py:.0f})"/>'
           f'<path d="{city}" fill="none" stroke="#24386D" stroke-width="{sw*.7:.1f}" stroke-linejoin="round" stroke-linecap="round"/>'
           f'<path d="{road}" fill="none" stroke="#3A5290" stroke-width="{sw*1.7:.1f}" stroke-linejoin="round" stroke-linecap="round"/>'
           f'<g class="fd"><path class="tr" d="M{"L".join("%.1f,%.1f" % p for p in pts)}" fill="none" stroke="{GOLD}" stroke-width="{sw*.6:.1f}" stroke-linejoin="round" stroke-linecap="round"/>'
           f'<rect x="{sx-sw*.7:.1f}" y="{sy-sw*.7:.1f}" width="{sw*1.4:.1f}" height="{sw*1.4:.1f}" rx="{sw*.35:.1f}" fill="{T1}" stroke="{SPACE1}" stroke-width="2"/>{marks}'
           f'<g class="ju"><circle r="{sw*1.9:.1f}" fill="{TELEM}" fill-opacity=".12" stroke="{TELEM}" stroke-width="{sw*.32:.1f}"/></g>'
           f'<g class="gl"><circle class="ha" r="{sw*2.6:.1f}" fill="{GOLD}" opacity=".24"/><circle r="{sw*1.05:.1f}" fill="{GOLD}" stroke="{SPACE1}" stroke-width="{sw*.3:.1f}"/></g></g>')
    return svg, css


def dots(x, y, fs):
    out = ""
    for s, ring, c in (("Raw GPS: jumps", True, TELEM), ("Engine: glides, updated every second", False, GOLD)):
        r = fs * .42
        out += (f'<circle cx="{x+r:.1f}" cy="{y-fs*.33:.1f}" r="{r:.1f}" ' + (f'fill="none" stroke="{c}" stroke-width="{fs*.16:.1f}"/>' if ring else f'fill="{c}"/>')
                + t(ins(500), s, fs, x + fs * 1.4, y, T1))
        y += fs * 1.7
    return out, y


def motion():
    note = f"Real engine output on a simulated trip, {SPEED} times faster"
    m, css = trip_map(548, 372, .92, 10)
    fade = (f'<linearGradient id="fa" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{SPACE1}"/><stop offset=".72" stop-color="{SPACE1}"/>'
            f'<stop offset="1" stop-color="{SPACE1}" stop-opacity="0"/></linearGradient>')
    ti, y = para(unb(700), M_TITLE, 37, 56, 98, T1, 420, 1.24)
    p, y = para(ins(400), M_BODY, 21, 56, y + 14, T2, 400, 1.46)
    k, y2 = dots(56, y + 16, 19)
    c, _ = chips(["Python", "Redis pub/sub", "Flask"], 56, y2 + 2, 18, GOLD, 430)
    pill = measure(ins(500), note, 17) + 32
    cap = f'<rect x="{1252-pill:.0f}" y="478" width="{pill:.0f}" height="34" rx="17" fill="{SPACE1}" fill-opacity=".85"/>' + t(ins(500), note, 17, 1236, 501, T2, "end")
    panel("motion", 1280, 540, M_TITLE, M_DESC, f'{m}<rect width="640" height="540" fill="url(#fa)"/>{ti}{p}{k}{c}{cap}', css=css, defs=fade, accent=GOLD, glow=(.05, 1))

    m, css = trip_map(58, 330, .84, 12)
    fade = (f'<linearGradient id="fa" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{SPACE1}" stop-opacity="0"/><stop offset=".17" stop-color="{SPACE1}"/>'
            f'<stop offset="1" stop-color="{SPACE1}"/></linearGradient>')
    ti, y = para(unb(700), M_TITLE, 47, 44, 520, T1, 632, 1.24)
    p, y = para(ins(400), M_BODY, 29, 44, y + 10, T2, 632, 1.45)
    k, y = dots(44, y + 22, 27)
    cap, y = para(ins(400), note, 24, 44, y + 6, T3, 632)
    panel("motion-phone", 720, round(y + 14), M_TITLE, M_DESC, f'{m}<rect y="366" width="720" height="{y}" fill="url(#fa)"/>{ti}{p}{k}{cap}', css=css, defs=fade)


if __name__ == "__main__":
    deepfake()
    motion()
