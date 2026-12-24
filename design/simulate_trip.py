"""Record what the real engine shows on a simulated bus trip, for the motion panel.

Usage: python simulate_trip.py <path to a clone of vehicle_tracking_prediction_layer>
Writes trip.json: the road, the raw GPS fixes and the engine's position once a second (metres).
"""
import contextlib
import io
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from motion_prediction.api.adapter2 import MotionPredictionAdapter  # noqa: E402
from motion_prediction.math.vector import Vec2  # noqa: E402
from motion_prediction.utils.geo import latlon_to_xy, xy_to_latlon  # noqa: E402

LAT, LON = 12.97, 77.59
CTRL = [(0, 60), (90, 20), (190, 40), (260, 130), (350, 190), (450, 150), (520, 60), (620, 50), (690, 130), (730, 240)]


def spline(p, n=14):
    p = [p[0]] + p + [p[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(n):
            u = i / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u
                                   + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3) for k in (0, 1)))
    return out + [p[-1]]


ROAD = spline(CTRL)
SEG = [math.dist(a, b) for a, b in zip(ROAD, ROAD[1:])]
TOTAL, STOP = sum(SEG), 455


def at(s):
    s = max(0, min(TOTAL - 1e-6, s))
    for a, b, l in zip(ROAD, ROAD[1:], SEG):
        if s <= l:
            return a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l
        s -= l
    return ROAD[-1]


rnd = random.Random(8)
truth, t, s, v, wait = [], 0, 0, 0, 0
while s < TOTAL - 2 and t < 260:
    want = 7.6 + .8 * math.sin(t / 9)
    if wait < 11 and 0 < STOP - s < 28:
        want = max(1.2, (STOP - s) * .28)
    if wait < 11 and STOP - s < 1:
        want, v, wait = 0, 0, wait + .25
    if TOTAL - s < 25:
        want = max(1, (TOTAL - s) * .3)
    v = max(0, v + max(-.5, min(.3, want - v)))
    s += v * .25
    truth.append((s, v))
    t += .25

eng, T0, nxt, fixes, shown = MotionPredictionAdapter(), 1000.0, 0, [], []
eng.set_avg_speed(28)
ll = lambda p: xy_to_latlon(Vec2(*p), LAT, LON)  # noqa: E731
with contextlib.redirect_stdout(io.StringIO()):
    for k in range(int((t + 7) * 4)):
        now = k * .25
        if now >= nxt:
            s, v = truth[min(k, len(truth) - 1)]
            x, y = at(s)
            p = (x + rnd.gauss(0, 7), y + rnd.gauss(0, 7))
            fixes.append((now, *p))
            la, lo = ll(p)
            eng.ingest_gps_packet("bus", str(la), str(lo), int((T0 + now) * 1000), str(v * 3.6))
            if k == 0:
                eng.update_route_context("bus", [ll(q) for q in ROAD], [("Stop", *ll(at(STOP)))])
            nxt = now + rnd.uniform(10, 15)
        d = eng.get_display_position("bus", T0 + now)
        if d and k % 4 == 0:
            q = latlon_to_xy(d["lat"], d["lon"], LAT, LON)
            shown.append((now, q.x, q.y, d["confidence"]))
r = lambda rows: [[round(c, 2) for c in row] for row in rows]  # noqa: E731
Path(__file__).with_name("trip.json").write_text(json.dumps(
    {"road": r(ROAD), "stop": [round(c, 1) for c in at(STOP)], "fixes": r(fixes), "shown": r(shown)}))
gap = [b[0] - a[0] for a, b in zip(fixes, fixes[1:])]
off = [min(math.dist(o[1:3], q) for q in ROAD) for o in shown]
print(f"{t:.0f} s trip, {len(fixes)} fixes {min(gap):.1f}-{max(gap):.1f} s apart, {len(shown)} engine positions, "
      f"off road mean {sum(off)/len(off):.1f} m max {max(off):.1f} m, confidence {min(o[3] for o in shown):.2f}-{max(o[3] for o in shown):.2f}")
