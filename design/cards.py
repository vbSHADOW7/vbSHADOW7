"""Four half-width project cards. Same frame, but each picture shows that project doing its job."""
from kit import *

W, H, PIC = 832, 776, 436


def card(name, title, body, tools, col, pic, desc, css="", defs="", glow=(.5, .1)):
    p, y = para(ins(400), body, 28.5, 48, PIC + 118, T2, W - 92, 1.42)
    c, _ = chips(tools, 48, H - 88, 23, col)
    sep = f'<path d="M0,{PIC}H{W}" {LINE} stroke-width="1.5"/>'
    panel(name, W, H, title, desc, f'{pic}{sep}{t(unb(700), title, 40, 48, PIC + 68, T1)}{p}{c}', css=css, defs=defs, accent=col, glow=glow, rx=34)


# --- LeafAid: one leaf photo goes to three networks, their votes are combined
def leafaid():
    leaf = "M0,-128C62,-100 92,-22 62,52C48,88 20,112 0,128C-20,112 -48,88 -62,52C-92,-22 -62,-100 0,-128Z"
    veins = "M0,-112V150" + "".join(f"M0,{y+26}Q{s*28},{y+14} {s*w},{y-10}" for y, w in ((-70, 42), (-30, 62), (10, 66), (50, 52)) for s in (-1, 1))
    spots = "".join(f'<circle cx="{x}" cy="{y}" r="{r+4}" fill="#D9B44A" opacity=".55"/><circle cx="{x}" cy="{y}" r="{r}" fill="#6B4423"/>'
                    for x, y, r in ((-30, -38, 9), (26, -8, 12), (-22, 42, 7), (36, 46, 6), (8, -76, 6)))
    cx, cy = 172, 214
    fr = "".join(f'<path d="M{sx*112},{sy*150-sy*34}V{sy*150}H{sx*112-sx*34}" fill="none" stroke="{T1}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>' for sx in (-1, 1) for sy in (-1, 1))
    pic = (f'<g transform="translate({cx},{cy})"><g transform="rotate(18) scale(.95)"><path d="{leaf}" fill="url(#lf)"/><path d="{veins}" fill="none" stroke="#D5F0B8" stroke-opacity=".55" stroke-width="3" stroke-linecap="round"/>{spots}</g>'
           f'{fr}<g class="sc"><rect x="-104" y="-46" width="208" height="46" fill="url(#sg)"/><path d="M-104,0H104" stroke="{VERD}" stroke-width="3"/></g></g>')
    ys, nets = (104, 214, 324), ("MobileNet", "EfficientNet", "ConvNeXt-Tiny")
    for i, (y, n) in enumerate(zip(ys, nets)):
        a = f"M296,214C346,214 332,{y} 376,{y}"
        b = f"M580,{y}C626,{y} 606,214 652,214"
        pic += (f'<path d="{a}{b}" fill="none" stroke="{VERD}" stroke-opacity=".32" stroke-width="2.5"/>'
                f'<path class="fl" style="animation-delay:{i*.18:.2f}s" d="{a}" fill="none" stroke="{VERD}" stroke-width="4" stroke-linecap="round" pathLength="100"/>'
                f'<path class="fl" style="animation-delay:{1+i*.18:.2f}s" d="{b}" fill="none" stroke="{VERD}" stroke-width="4" stroke-linecap="round" pathLength="100"/>'
                f'<rect x="376" y="{y-32}" width="204" height="64" rx="18" fill="{SURF1}" stroke="{VERD}" stroke-opacity=".45" stroke-width="1.5"/>' + t(ins(600), n, 23.5, 478, y + 8, T1, "middle"))
    pic += (f'<circle cx="720" cy="214" r="68" fill="{SURF1}" stroke="{VERD}" stroke-width="3"/>' + t(unb(700), "84", 40, 720, 217, T1, "middle") + t(ins(500), "classes", 22, 720, 246, T2, "middle"))
    css = (".sc{animation:sc 4.2s ease-in-out infinite alternate}@keyframes sc{0%{transform:translateY(-104px)}to{transform:translateY(142px)}}"
           ".fl{stroke-dasharray:14 200;stroke-dashoffset:15;animation:fl 3.2s linear infinite}@keyframes fl{0%{stroke-dashoffset:15}35%,to{stroke-dashoffset:-101}}")
    defs = (f'<linearGradient id="lf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8BD46A"/><stop offset="1" stop-color="#2F7D3B"/></linearGradient>'
            f'<linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VERD}" stop-opacity="0"/><stop offset="1" stop-color="{VERD}" stop-opacity=".35"/></linearGradient>')
    card("leafaid", "LeafAid", "Plant-health app on Google Play. I trained three neural networks on 84 disease classes; combined, they reach 80–83% test accuracy.",
         ["Python", "Flutter", "Firebase"], VERD, pic, "A diseased leaf is scanned and sent to MobileNet, EfficientNet and ConvNeXt-Tiny, whose predictions are combined into one of 84 disease classes.", css, defs)


# --- SyncSpace: the swipe deck, comparing two personality shapes
def syncspace():
    def poly(vals, r):
        return " ".join(f"{r*v*math.sin(i*math.tau/len(vals)):.1f},{-r*v*math.cos(i*math.tau/len(vals)):.1f}" for i, v in enumerate(vals))
    you = (.86, .62, .78, .55, .8)
    them = ((.78, .7, .7, .62, .72), (.4, .9, .45, .85, .5), (.9, .55, .82, .5, .88))
    cx, cy, cw, ch = 416, 218, 268, 344
    base = f'<rect x="{-cw/2}" y="{-ch/2}" width="{cw}" height="{ch}" rx="30"'
    pic = "".join(f'<g transform="translate({cx},{cy+dy}) scale({s}) rotate({r})">{base} fill="{SURF2}" stroke="{AURORA}" stroke-opacity=".28" stroke-width="2"/></g>' for dy, s, r in ((22, .9, 7), (12, .95, -5)))
    pic += f'<g transform="translate({cx},{cy})">{base} fill="#14224A" stroke="{AURORA}" stroke-opacity=".3" stroke-width="2"/></g>'
    T, css = 12.6, ""
    grid = "".join(f'<polygon points="{poly((k,)*5, 84)}" fill="none" stroke="{T2}" stroke-opacity=".2" stroke-width="1.5"/>' for k in (.5, 1))
    # Drawn bottom to top as: first card again, third, second, first. Each lower card is already
    # showing when the one above it leaves, so the deck is never empty and the loop is seamless.
    for i, j in ((3, 0), (2, 2), (1, 1), (0, 0)):
        th, col, yes = them[j], (LAV, EMBER, GOLD)[j], j != 1
        d = 460 if yes else -460
        on, b, c = max(0, (i - .6) / 3 * 100), (i + .74) / 3 * 100, (i + .97) / 3 * 100
        if i == 3:
            css += f"@keyframes k3{{0%,{on:.2f}%{{opacity:0}}{on+.01:.2f}%,to{{opacity:1}}}}.k3{{animation:k3 {T}s infinite;opacity:0}}.h3{{opacity:0}}"
        else:
            start = "0%{opacity:1}" if i == 0 else f"0%,{on:.2f}%{{opacity:0}}{on+.01:.2f}%{{opacity:1;transform:none}}"
            css += (f"@keyframes k{i}{{{start}{b:.2f}%{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.5,0,.75,.4)}}"
                    f"{c:.2f}%{{opacity:0;transform:translate({d}px,26px) rotate({18 if yes else -18}deg)}}to{{opacity:0}}}}"
                    f"@keyframes h{i}{{0%,{b-6:.2f}%{{opacity:0;transform:scale(.4)}}{b-4:.2f}%{{opacity:1;transform:scale(1.15)}}{b-2.5:.2f}%,to{{opacity:1;transform:scale(1)}}}}"
                    f".k{i}{{animation:k{i} {T}s infinite;opacity:{int(i==0)}}}.h{i}{{animation:h{i} {T}s infinite}}")
        mark = ("M0,17C-26,-2 -17,-20 -7,-18C-3,-17 0,-13 0,-10C0,-13 3,-17 7,-18C17,-20 26,-2 0,17Z" if yes else "M-11,-11L11,11M11,-11L-11,11")
        badge = (f'<g transform="translate({84 if yes else -84},-122)"><g class="h{i}"><circle r="32" fill="{AURORA if yes else SURF2}" stroke="{SPACE1}" stroke-width="4"/>'
                 + (f'<path d="{mark}" fill="{SPACE1}"/>' if yes else f'<path d="{mark}" stroke="{T1}" stroke-width="5" stroke-linecap="round"/>') + '</g></g>')
        pic += (f'<g transform="translate({cx},{cy})"><g class="k{i}">{base} fill="{SURF1}" stroke="{AURORA}" stroke-opacity=".6" stroke-width="2"/>'
                f'<g transform="translate(0,-104)"><circle r="42" fill="{col}" opacity=".22"/><circle cy="-10" r="14" fill="{col}"/><path d="M-26,26C-26,2 26,2 26,26A42,42 0 0,1 -26,26Z" fill="{col}"/></g>'
                f'<g transform="translate(0,56)">{grid}<polygon points="{poly(you, 84)}" fill="{AURORA}" fill-opacity=".22" stroke="{AURORA}" stroke-width="3" stroke-linejoin="round"/>'
                f'<polygon points="{poly(th, 84)}" fill="{LAV}" fill-opacity=".22" stroke="{LAV}" stroke-width="3" stroke-linejoin="round"/></g>{badge}</g></g>')
    for x, c, s in ((40, AURORA, "You"), (40, LAV, "Them")):
        ly2 = 366 if s == "You" else 402
        pic += f'<circle cx="{x+9}" cy="{ly2-8}" r="8" fill="{c}"/>' + t(ins(500), s, 24, x + 28, ly2, T2)
    card("syncspace", "SyncSpace", "Finds you a room and roommates who fit your personality. In a team of six, I built most of the Spring Boot backend.",
         ["Java", "Spring Boot", "Supabase"], AURORA, pic, "Illustration of a swipe deck that compares two personality profiles before you like or pass on a roommate.", css)


# --- Selkie: real screenshots over the sea
def selkie():
    phones = ""
    for n, x, y in (("my_swims", 96, 92), ("spots", 540, 92), ("conditions", 306, 36)):
        w = 220 if n == "conditions" else 196
        h = w * 889 / 400
        phones += (f'<rect x="{x-8}" y="{y-8}" width="{w+16}" height="{h+16:.0f}" rx="32" fill="#02050F" stroke="{T2}" stroke-opacity=".45" stroke-width="2"/>'
                   f'<image x="{x}" y="{y}" width="{w}" height="{h:.0f}" clip-path="inset(0 round 24px)" href="{embed(HERE / f"shots/selkie-{n}.webp", 84)}"/>')
    def wave(y, a, l, col, o, dur):
        n = int(W / l) + 3
        d = f"M{-l},{y}" + "".join(f"q{l/4},{-a} {l/2},0t{l/2},0" for _ in range(n)) + f"V{PIC+20}H{-l}Z"
        return f'<path class="wv" style="animation-duration:{dur}s;--l:{l}px" d="{d}" fill="{col}" opacity="{o}"/>'
    sea = f'<rect width="{W}" height="{PIC}" fill="url(#sea)"/>' + wave(170, 20, 416, "#1C5C9C", .35, 17) + wave(238, 18, 277, "#1A6FB5", .35, 12)
    front = wave(396, 16, 208, "#0F3F73", .92, 9)
    pic = f'<g clip-path="url(#pc)">{sea}{phones}{front}</g>'
    css = ".wv{animation:wv 12s linear infinite}@keyframes wv{to{transform:translateX(var(--l))}}"
    defs = f'<clipPath id="pc"><rect width="{W}" height="{PIC}"/></clipPath><linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SPACE2}"/><stop offset="1" stop-color="#0E4C86"/></linearGradient>'
    card("selkie", "Selkie", "Sea temperature, waves, tides and water quality for 12 swim spots around Cork, in one Android app. It keeps the last readings when you're offline.",
         ["Kotlin", "Room", "Retrofit"], TELEM, pic, "Three real screenshots of the Selkie Android app: swim log, today's sea conditions and the list of Cork swim spots.", css, defs)


# --- Trueline: the real dashboard
def trueline():
    x, y, w = 66, 52, 700
    pic = (f'<g clip-path="url(#pc)"><rect x="{x}" y="{y}" width="{w}" height="560" rx="18" fill="#0A1120" stroke="{T2}" stroke-opacity=".3" stroke-width="2"/>'
           + "".join(f'<circle cx="{x+26+i*22}" cy="{y+22}" r="6" fill="{T3}" opacity=".6"/>' for i in range(3))
           + f'<image x="{x+2}" y="{y+44}" width="{w-4}" height="{(w-4)*.69:.0f}" href="{embed(HERE / "shots/trueline.webp", 86)}"/></g>')
    defs = f'<clipPath id="pc"><rect width="{W}" height="{PIC}"/></clipPath>'
    card("trueline", "Trueline", "A daily finance brief for small businesses that links every figure to its source file and row. Three of us built it in 12 hours at Corkathon 2026.",
         ["Node.js", "PostgreSQL", "Vercel"], EMBER, pic, "Real screenshot of the Trueline dashboard, using sample data.", "", defs)


if __name__ == "__main__":
    leafaid(); syncspace(); selkie(); trueline()
