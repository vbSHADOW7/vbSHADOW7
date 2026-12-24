"""Banner: Saturn with one moon per main project. Wide version for desktop, tall one for phones."""
from kit import *

ROLL, K = 16, math.sin(math.radians(21))      # must match planets/render.py
PERIOD = 96
MOONS = [  # file, label, colour, start angle (0 = right, 90 = nearest), orbit
    ("leafaid", "LeafAid", VERD, 146, 1), ("motion", "Motion prediction", GOLD, 8, 1),
    ("syncspace", "SyncSpace", AURORA, 76, 0), ("selkie", "Selkie", TELEM, 292, 1),
    ("deepfake", "Deepfake detection", LAV, 220, 0)]


def moons(cx, cy, orbits, r, fs, short):
    defs = "".join(f'<image id="m-{n}" x="{-r*76/60:.1f}" y="{-r*76/60:.1f}" width="{r*152/60:.1f}" height="{r*152/60:.1f}" '
                   f'href="{embed(HERE / f"img/{n}.webp", 90)}"/>' for n, *_ in MOONS)
    back, front, tags = [], [], []
    for n, label, col, a0, orb in MOONS:
        label = short.get(n, label)
        dl = -a0 / 360 * PERIOD
        w = measure(ins(600), label, fs) + fs * 2.5
        h = fs * 1.75
        for half, sink, ly in (("bk", back, -r * 1.35 - h), ("fr", front, r * 1.35)):
            pill = (f'<g class="{half}l" style="animation-delay:{dl:.2f}s"><g transform="translate({-w/2:.1f},{ly:.1f})">'
                    f'<rect width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="#081029" fill-opacity=".82" {LINE}/>'
                    f'<circle cx="{fs*.95:.1f}" cy="{h/2:.1f}" r="{fs*.24:.1f}" fill="{col}"/>'
                    + t(ins(600), label, fs, fs * 1.6, h / 2 + fs * .35, T1) + '</g></g>')
            ball = f'<g class="z" style="animation-delay:{dl-PERIOD/4:.2f}s"><use href="#m-{n}"/></g>'
            for thing, dest in ((ball, sink), (pill, tags)):      # tags always sit on top of the planet
                dest.append(
                    f'<g class="{half}" style="animation-delay:{dl:.2f}s"><g class="o" style="animation-delay:{dl:.2f}s">'
                    f'<g transform="translate({orbits[orb]},0)"><g class="c" style="animation-delay:{dl:.2f}s">'
                    f'<g transform="scale(1,{1/K:.5f}) rotate({ROLL})">{thing}</g></g></g></g></g>')
    place = f'<g transform="translate({cx},{cy}) rotate({-ROLL}) scale(1,{K:.5f})">'
    return defs, place + "".join(back) + "</g>", place + "".join(front + tags) + "</g>"


CSS = f"""
.o{{animation:sp {PERIOD}s linear infinite}}.c{{animation:sp {PERIOD}s linear infinite reverse}}@keyframes sp{{to{{transform:rotate(360deg)}}}}
.z{{animation:z {PERIOD}s infinite}}@keyframes z{{0%,to{{transform:scale(.8);animation-timing-function:cubic-bezier(.37,0,.63,1)}}50%{{transform:scale(1.12);animation-timing-function:cubic-bezier(.37,0,.63,1)}}}}
.fr{{animation:fr {PERIOD}s infinite}}.bk{{animation:bk {PERIOD}s infinite}}
@keyframes fr{{0%{{visibility:visible}}49.99%{{visibility:visible}}50%,to{{visibility:hidden}}}}
@keyframes bk{{0%{{visibility:hidden}}49.99%{{visibility:hidden}}50%,to{{visibility:visible}}}}
.frl{{animation:frl {PERIOD}s infinite}}.bkl{{animation:bkl {PERIOD}s infinite}}
@keyframes frl{{0%{{opacity:0}}2%,48%{{opacity:1}}50%,to{{opacity:0}}}}
@keyframes bkl{{0%,50%{{opacity:0}}52%,98%{{opacity:1}}to{{opacity:0}}}}
.shoot{{opacity:0;animation:sh 19s linear 5s infinite}}@keyframes sh{{0%{{opacity:0;transform:translate(0,0)}}.6%{{opacity:.9}}4%,to{{opacity:0;transform:translate(-300px,130px)}}}}
"""
# With motion off, every moon still has to sit at its start angle.
STILL_CSS = "@media (prefers-reduced-motion:reduce){.o,.c,.z,.fr,.bk,.frl,.bkl{animation-play-state:paused!important}.tw,.shoot{animation:none!important}}"

DESC = ("Saturn with five moons in orbit, one per main project: LeafAid, Motion prediction, SyncSpace, Selkie and Deepfake detection.")


def hero(name, w, h, neb, cx, cy, rp, orbits, mr, fs, text, quiet, short={}):
    defs, back, front = moons(cx, cy, orbits, mr, fs, short)
    iw, ih = 1000 * rp / 210, 540 * rp / 210
    rings = "".join(f'<ellipse rx="{a}" ry="{a*K:.1f}" fill="none" stroke="{T2}" stroke-opacity=".20" stroke-width="1.2" stroke-dasharray="1 7" stroke-linecap="round"/>' for a in orbits)
    body = (f'<image width="{w}" height="{h}" href="{embed(HERE / f"img/{neb}.webp", 80)}"/>{stars(11, w, h, 210, 16, quiet)}'
            f'<g class="shoot"><path d="M{w*.62:.0f},{h*.07:.0f}l90,-39" stroke="{T1}" stroke-width="1.6" stroke-linecap="round"/></g>'
            f'<g transform="translate({cx},{cy}) rotate({-ROLL})">{rings}</g>{back}'
            f'<image x="{cx-iw/2:.1f}" y="{cy-ih/2:.1f}" width="{iw:.1f}" height="{ih:.1f}" href="{embed(HERE / "img/saturn.webp", 90)}"/>{front}{text}')
    # panel() switches animation off for reduced motion; the moons need pausing instead
    import kit
    keep, kit.STILL = kit.STILL, STILL_CSS
    panel(name, w, h, "Vishnu Bharadwaj, software and ML engineer", DESC, body, css=CSS, defs=defs)
    kit.STILL = keep


X = 68
txt = (t(unb(), "Vishnu", 71, X, 214, T1, track=-.015) + t(unb(), "Bharadwaj", 71, X, 292, T1, track=-.015)
       + t(ins(600), "Software and ML engineer", 29, X, 352, GOLD)
       + para(ins(400), "I turn machine-learning models into software people use.", 23, X, 402, T1, 400)[0]
       + para(ins(400), "MSc Computing Science,\nUniversity College Cork", 20, X, 486, T2, 500)[0])
hero("hero", 1280, 640, "nebula-wide", 884, 306, 104, (262, 304), 25, 18.5, txt, lambda x, y: x < 600 and 130 < y < 530)

X = 48
txt = (t(unb(), "Vishnu", 82, X, 128, T1, track=-.015) + t(unb(), "Bharadwaj", 82, X, 216, T1, track=-.015)
       + t(ins(600), "Software and ML engineer", 38, X, 284, GOLD)
       + para(ins(400), "I turn machine-learning models into software people use.", 32, X, 346, T1, 600)[0])
hero("hero-phone", 720, 960, "nebula-tall", 360, 690, 108, (262, 298), 28, 25, txt, lambda x, y: y < 420 and x < 650,
     {"motion": "Motion", "deepfake": "Deepfakes"})
