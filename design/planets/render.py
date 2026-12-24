"""Ray-trace Saturn, the five project moons and the Earth's limb into design/img/. Needs gcc."""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
OUT = D.parent / "img"
TMP = Path(tempfile.mkdtemp())
SUN = (-.80, .10, .59)
ROLL, TILT = 16, 21
subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", str(D / "planet.c"), "-o", str(TMP / "planet"), "-lm"], check=True)


def render(name, tex, w, h, r, mode, lon, rim, rs, tint, roll=ROLL, tilt=TILT, sun=SUN):
    im = Image.open(D / f"{tex}.webp").convert("RGB")
    (TMP / "t").write_bytes(im.tobytes())
    subprocess.run([str(TMP / "planet"), str(TMP / "o"), *map(str, (w, h, r)), str(TMP / "t"),
                    *map(str, (im.width, im.height, mode, roll, tilt, lon, *rim, rs, tint, *sun))], check=True)
    o = Image.frombytes("RGBA", (w, h), (TMP / "o").read_bytes())
    o.save(OUT / f"{name}.webp", quality=92, method=6)
    return o


def nebula(w, h, seed, blobs):
    """Soft fractal clouds, dithered so dark gradients don't band."""
    rng = np.random.default_rng(seed)
    n = np.zeros((h, w))
    amp = 1.0
    for o in range(7):
        k = 2 ** (o + 1)
        g = rng.random((k * h // w + 3, k + 3)).astype("f4")
        n += amp * np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC))
        amp *= .6
    n = (n - n.min()) / (n.max() - n.min())
    y, x = np.mgrid[0:h, 0:w]
    base = np.array([7, 14, 34.]) + (np.array([12, 22, 51.]) - [7, 14, 34]) * (y / h)[..., None]
    for cx, cy, rx, ry, col, s in blobs:
        m = np.exp(-(((x - cx * w) / (rx * w)) ** 2 + ((y - cy * h) / (ry * h)) ** 2)) * (.35 + .9 * np.clip(n * 1.5 - .3, 0, 1)) * s
        base = base + (np.array(col) - base * .3) * m[..., None]
    base += rng.normal(0, .9, base.shape)
    return Image.fromarray(np.clip(base, 0, 255).astype("u1"))


if __name__ == "__main__":
    render("saturn", "saturn", 1000, 540, 210, 1, .10, (.9, .75, .5), .10, 0)
    for n, tex, lon, rim, rs, tint in [
        ("deepfake", "europa", .30, (.55, .36, 1.0), .8, .75), ("motion", "mars", .45, (1, .55, .2), .7, 0),
        ("leafaid", "moon", .10, (.42, .85, .26), .6, .7), ("syncspace", "europa", .70, (.12, .80, .74), .6, .6),
        ("selkie", "earth-2k", .46, (.30, .62, 1.0), 1.0, 0)]:
        render(n, tex, 152, 152, 60, 2 if n == "selkie" else 0, lon, rim, rs, tint, tilt=38 if n == "selkie" else TILT)
    V, B, G = (64, 38, 138), (16, 62, 96), (22, 38, 98)
    q = dict(quality=93, method=6)
    nebula(1280, 640, 5, [(.70, .35, .36, .5, V, .62), (1, .75, .25, .4, B, .6), (.36, 0, .3, .3, G, .6)]).save(OUT / "nebula-wide.webp", **q)
    nebula(720, 1000, 8, [(.6, .66, .55, .28, V, .75), (1, .95, .4, .2, B, .7), (.2, 0, .5, .2, G, .6)]).save(OUT / "nebula-tall.webp", **q)
    # Globe for the journey panel. journey.py places Bangalore and Cork with the same centre.
    render("globe", "earth-2k", 1120, 1120, 520, 2, 36 / 360 + .5, (.30, .62, 1.0), 1.0, 0, roll=0, tilt=34, sun=(-.42, .38, .82))
