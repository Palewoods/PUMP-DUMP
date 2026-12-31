"""Draws the effects: fire and smoke as lit volumes, blood as wet shapes with a shine, holes, sparks and streaks.

    python tools/effects.py            all of them, into unity/Assets/Textures
    python tools/effects.py Splat      some

Flipbooks run left to right, top to bottom. FRAMES says how each is cut up; Fx.cs has the same numbers."""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, zoom

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "unity", "Assets", "Textures")
FRAMES = {"Explosion": (4, 4), "Flame": (4, 2), "Puff": (4, 2), "Burst": (5, 2), "Splat": (6, 1), "Drop": (4, 1), "Slug": (4, 1), "Muzzle": (4, 1), "Hole": (4, 1), "Sparks": (4, 1)}

# How many of the pixels it's worked out in go into each one that's saved. What isn't here stays soft: light, mostly.
PIXEL = {"Explosion": 4, "Flame": 2, "Puff": 2, "Burst": 2, "Splat": 2, "Slug": 2, "Muzzle": 4, "Hole": 2, "Sparks": 2}


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cloud(shape, slope, seed):
    """Noise that repeats at its edges, about -1..1; a steeper `slope` is smoother."""
    rng = np.random.default_rng(seed)
    k = np.sqrt(sum(f ** 2 for f in np.meshgrid(*(np.fft.fftfreq(n) * n for n in shape), indexing="ij")))
    k[(0,) * len(shape)] = 1
    x = np.fft.ifftn(np.fft.fftn(rng.normal(size=shape)) * k ** -slope * (k < min(shape) / 3)).real
    x -= x.mean()
    return x / x.std() / 2


VOLUME = {}


def noise(p, freq, seed):
    """The 3D noise at points `p` (3, ...); `freq` is how many times it repeats per unit."""
    if seed not in VOLUME:
        VOLUME[seed] = cloud((64, 64, 64), 2.6, seed).astype(np.float32)
    return map_coordinates(VOLUME[seed], [c * freq * 64 for c in p], order=1, mode="grid-wrap")


TURN = np.linalg.qr(np.array([[0.62, 0.35, 0.7], [-0.71, 0.57, 0.33], [0.3, 0.74, -0.62]]))[0].astype(np.float32)


def rough(p, freq, seed):
    """`noise` cut on a slant. Cut straight, a picture about as wide as one repeat comes out as a cross or a square."""
    return noise(np.tensordot(TURN, p, 1), freq, seed)


def save(name, rgba, steps=40):
    """Straight alpha, 0..1. Brightness goes in steps like the weapon sprites', the hue is left alone."""
    rgb, a = np.clip(rgba[..., :3], 0, 1), np.clip(rgba[..., 3:], 0, 1)
    if name in PIXEL:  # as big and hard as the pixels on everything else
        k, steps = PIXEL[name], 9
        blocks = np.concatenate([rgb * a, a], -1)
        h, w = blocks.shape[0] // k, blocks.shape[1] // k
        blocks = blocks.reshape(h, k, w, k, 4)
        # A spark's thinner than a pixel: the brightest speck in the block, or there'd be nothing left of it.
        blocks = blocks.max((1, 3)) if name == "Sparks" else blocks.mean((1, 3))
        a = blocks[..., 3:]
        rgb = blocks[..., :3] / np.maximum(a, 1e-3)
        a = np.round(a * 3) / 3
        if name in ("Burst", "Splat"):  # dark and dull; shiny, it looked like jam
            rgb = rgb * (0.68, 0.42, 0.42)
    top = rgb.max(-1, keepdims=True)
    rgb = rgb / np.maximum(top, 1e-3) * np.round(top * steps) / steps
    Image.fromarray((np.concatenate([rgb, a], -1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"))


def sheet(frames, columns):
    rows = [np.concatenate(frames[i:i + columns], 1) for i in range(0, len(frames), columns)]
    return np.concatenate(rows)


def screen(n, reach=1.0):
    """x right, y up, -reach..reach."""
    a = (np.arange(n) + 0.5) / n * 2 - 1
    return np.meshgrid(a * reach, -a * reach)


def tone(c):
    """Light to picture: bright things run to white, not to a flat colour."""
    c = 1 - np.exp(-np.maximum(c, 0))
    return np.where(c < 0.0031, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)


HEAT = ((0, 0.18, 0.36, 0.55, 0.75, 1), (0, 0.12, 0.95, 3.0, 5.5, 9), (0, 0.004, 0.09, 0.75, 2.6, 7), (0, 0, 0.006, 0.05, 0.4, 3.4))


def glow(t):
    return np.stack([np.interp(t, HEAT[0], c) for c in HEAT[1:]], -1)


# ---- fire and smoke ----

def block(n, depth):
    a = (np.arange(n) + 0.5) / n * 2 - 1
    z = (np.arange(depth) + 0.5) / depth * 2 - 1
    zz, yy, xx = np.meshgrid(z, -a, a, indexing="ij")
    return np.stack([xx, yy, zz]).astype(np.float32)


def lumps(q, seeds, freq, fine=1.0):
    """Cauliflower: round lumps (up to 1) with sharp creases between them, in three sizes."""
    return 1 - 1.5 * np.abs(rough(q, freq, seeds[0])) - 0.8 * np.abs(rough(q, freq * 2.1, seeds[1])) - 0.4 * fine * np.abs(rough(q, freq * 4.3, seeds[2]))


def solid(field, heat, soot, soft, light=(-0.55, 0.75, -0.5)):
    """The front of a cloud: wherever `field` (depth, height, width; nearest first) first goes above 0, lit from the
    upper left, darker in its creases, and glowing with its own `heat`. `soft`: how gradually its rim fades."""
    inside = field > 0
    first = inside.argmax(0)
    hit = inside.any(0)
    iy, ix = np.indices(first.shape)
    gz, gy, gx = np.gradient(gaussian_filter(field, 0.8))
    k = field.shape[1] / field.shape[0]
    way = np.stack([-gx[first, iy, ix], gy[first, iy, ix], -gz[first, iy, ix] / k])
    way /= np.linalg.norm(way, axis=0) + 1e-6
    d = np.array(light) / np.linalg.norm(light)
    facing = np.clip((way * d[:, None, None]).sum(0), 0, 1)
    under = np.clip((way * np.array((0.5, -0.8, -0.2))[:, None, None]).sum(0), 0, 1)
    near = np.where(hit, first, field.shape[0]).astype(np.float32)
    crease = np.clip((near - gaussian_filter(near, 5)) / field.shape[0] * 9, -0.6, 1)  # behind what's round it
    lit = (0.16 + 1.55 * facing) * (1 - 0.6 * np.clip(crease, 0, 1))
    t = heat[first, iy, ix] + 0.25 * np.clip(crease, 0, 1) * (heat[first, iy, ix] > 0.12)
    rgb = soot * lit[..., None] * (1, 0.9, 0.78) + soot * under[..., None] * np.array((0.55, 0.5, 0.75)) + glow(np.clip(t, 0, 1))
    thick = inside.sum(0) / field.shape[0]
    return np.concatenate([tone(rgb), np.where(hit, step(0, soft, thick), 0)[..., None]], -1)


def explosion():
    """A fireball that boils up, crusts over black with fire in its cracks, and tears away as smoke."""
    n = 160
    p = block(n, 90) * 0.74
    rng = np.random.default_rng(12)
    balls = [(np.zeros(3), 1.0, 0)] + [(w / np.linalg.norm(w), rng.uniform(0.5, 0.78), rng.uniform(0, 0.1)) for w in rng.normal(size=(10, 3)) * (1, 0.9, 0.7)]
    frames = []
    for f in range(16):
        u = (f + 0.5) / 16
        d = np.full(p.shape[1:], 9.0, np.float32)
        for way, size, late in balls:
            g = 1 - (1 - np.clip(u * 1.5 - late, 0.015, 1)) ** 3
            c = way * 0.42 * g + (0, 0.16 * u * u - 0.04, 0)
            q = np.sqrt((p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2) / (0.52 * size * (0.2 + 0.8 * g))
            d = -np.logaddexp(-d * 7, -q * 7) / 7
        s = 0.35 + 0.65 * (1 - (1 - min(1, u * 1.5)) ** 3)  # the pattern swells with the cloud
        q = p / s + np.array((0.3, -0.25 * u, 0.12 * u), np.float32)[:, None, None, None]
        q = q + 0.05 * np.stack([rough(q + k, 0.8, 3) for k in (0.1, 0.37, 0.71)])
        boil = lumps(q, (1, 2, 4), 0.85)
        field = (1 - d) + 0.42 * (boil - 0.35)
        torn = step(0.5, 1.0, u)
        field = field - torn * (0.42 + 0.55 * rough(p + 0.2, 0.9, 9)) - 0.25 * step(0.85, 1, u)
        cool = step(0.02, 0.62, u)
        deep = np.clip(0.75 - boil, 0, 1.2)  # hottest down in the cracks
        heat = 0.98 - 1.21 * cool + deep * (0.12 + 0.75 * cool) * (1 - step(0.5, 0.85, u)) - 0.3 * np.clip(boil, 0, 1) * step(0.03, 0.25, u) + 0.12 * rough(q, 1.4, 6)
        soot = np.array((0.1, 0.08, 0.074)) * (0.5 + 1.0 * step(0.35, 1, u))
        px = solid(field, np.clip(heat, 0, 1), soot, 0.05 + 0.3 * torn)
        px[..., 3] *= 1 - 0.5 * step(0.75, 1, u)
        frames.append(px)
    x, y = screen(n)
    for px in frames:
        px[..., 3] *= step(1.0, 0.9, np.maximum(np.abs(x), np.abs(y)))
    save("Explosion", sheet(frames, 4))


def puff():
    """One curl of smoke opening and thinning out, in greys: the game tints it."""
    n = 96
    p = block(n, 60)
    frames = []
    for f in range(8):
        u = (f + 0.5) / 8
        s = 0.5 + 0.42 * (1 - (1 - u) ** 2)
        q = p / s + np.array((0.2, -0.22 * u, 0.4), np.float32)[:, None, None, None]
        q = q + 0.06 * np.stack([rough(q + k, 0.8, 3) for k in (0.1, 0.37, 0.71)])
        field = 1 - np.sqrt((p ** 2).sum(0)) / (s * 0.86) + 0.55 * (lumps(q, (5, 6, 10), 0.7, 0.15) - 0.3)
        field -= step(0.3, 1, u) * (0.36 + 0.75 * rough(p + 0.5, 1.0, 9))
        px = solid(field, np.zeros_like(field), np.array((0.62, 0.62, 0.62)), 0.1 + 0.4 * u)
        px[..., :3] = px[..., :3].mean(-1, keepdims=True)
        px[..., 3] *= 0.92 - 0.45 * u
        frames.append(px)
    save("Puff", sheet(frames, 4))


def flame():
    """One tongue of a fire: it stands up, leans, pinches off at the top and goes out."""
    n = 96
    x, y = screen(n)
    frames = []
    for f in range(8):
        u = (f + 0.5) / 8
        up = (y + 0.92) / 1.8  # 0 at its foot, 1 at the top of the picture
        tall = 0.55 + 0.45 * step(0, 0.35, u)
        q = np.stack([x * 1.1, (y - 1.5 * u) * 0.75, np.full_like(x, 0.17 + 0.25 * u)])
        bend = 0.32 * np.clip(up, 0, 1) * rough(q * 0.8, 0.7, 7)
        h = np.clip(up / tall, 0, 1.2)
        wide = 0.46 * (np.clip(h * 5, 0, 1) ** 0.5) * np.clip(1 - h, 0, 1) ** 0.75
        body = 1 - np.abs(x + bend) / np.maximum(wide, 1e-3)
        body = np.where((up < 0) | (h >= 1), -1, body) + 0.55 * (rough(q, 1.5, 8) - 0.12) * step(0.1, 0.6, h)
        body -= step(0.4, 1, u) * (0.5 + 0.9 * rough(q, 1.2, 9)) + 0.4 * step(0.7, 1, u)
        heat = np.clip(0.34 + 0.55 * np.clip(body, 0, 1) - 0.16 * h - 0.18 * u, 0.24, 0.9)
        frames.append(np.concatenate([tone(glow(heat)), step(0.0, 0.12, body)[..., None]], -1))
    save("Flame", sheet(frames, 4))


def muzzle():
    """Burning powder seen from behind the gun: a white heart and a few broad torn tongues. Full, tearing, scraps."""
    n = 160
    x, y = screen(n)
    a, r = np.arctan2(y, x), np.hypot(x, y)
    frames = []
    for f, (size, tear, hot) in enumerate(((1.0, 0.25, 1.1), (0.95, 0.8, 0.85), (0.85, 1.3, 0.55))):
        rng = np.random.default_rng(6)
        edge = np.full_like(r, 0.4 * size)
        for at, long, wide in ((0.25, 0.86, 0.5), (1.25, 0.62, 0.75), (2.05, 0.9, 0.42), (3.3, 0.7, 0.8), (4.15, 0.5, 0.5), (4.75, 0.84, 0.55), (5.6, 0.55, 0.6)):
            at, long = at + rng.normal() * 0.06, long * size
            off = np.abs((a - at + np.pi) % (2 * np.pi) - np.pi)
            edge = np.maximum(edge, 0.35 * size + (long - 0.35 * size) * np.clip(1 - off / wide, 0, 1))
        q = np.stack([x + 0.07 * rough(np.stack([x, y, x * 0]), 1.4, 7), y + 0.07 * rough(np.stack([x, y, x * 0 + 0.5]), 1.4, 7), np.full_like(x, 0.13 * f)])
        lick = 1 - 1.1 * np.abs(rough(q, 1.5, 7)) - 0.7 * np.abs(rough(q, 3.2, 8))
        body = 1 - r / edge + 0.85 * (lick - 0.45) * step(0.08, 0.5, r) - tear * 0.42 * step(0.1, 0.55, r) * (0.6 + rough(q, 2.2, 13))
        heat = np.clip(hot * (0.24 + 0.68 * body) + 0.12 * (lick - 0.4), 0.26, 1)
        frames.append(np.concatenate([tone(glow(heat)), step(0.0, 0.05, body)[..., None]], -1))
    frames.append(np.zeros_like(frames[0]))
    save("Muzzle", sheet(frames, 4))


def slug():
    """The hunters' shot: a lump of white-hot lead in a skin of fire, seen from the front."""
    n = 64
    x, y = screen(n)
    r = np.hypot(x, y)
    frames = []
    for f in range(4):
        q = np.stack([x, y, np.full_like(x, f * 0.31)])
        lick = 1 - r / (0.68 + 0.2 * rough(q, 1.1, 12) + 0.14 * rough(q, 2.6, 13))
        heat = np.clip(0.24 + 0.95 * lick + 0.16 * rough(q, 2.2, 14), 0.22, 0.86)
        lead = 1 - np.hypot(x * 1.08, y) / (0.3 + 0.035 * rough(q, 1.6, 15))
        ball = np.sqrt(np.clip(lead * (2 - lead), 0, 1))
        rgb = np.where((lead > 0)[..., None], glow(np.clip(0.6 + 0.3 * ball + 0.35 * (y - x), 0, 1)), glow(heat))
        frames.append(np.concatenate([tone(rgb), step(0, 0.09, lick)[..., None]], -1))
    save("Slug", sheet(frames, 4))


def sparks():
    """Metal flying off a hit: thin bright curved lines, white at the front, that shorten and cool."""
    n = 128
    x, y = screen(n)
    frames = []
    for f in range(4):
        rng = np.random.default_rng(21)
        heat = np.zeros_like(x)
        for _ in range(26):
            a, v = rng.uniform(0, 2 * np.pi), rng.uniform(0.25, 1.0)
            t1 = (0.3, 0.62, 0.88, 1.0)[f]
            t0 = t1 - rng.uniform(0.1, 0.34) * (1, 1, 0.7, 0.35)[f]
            for t in np.linspace(max(0, t0), t1, 30):
                u = (t - t0) / (t1 - t0)
                cx, cy = np.cos(a) * v * t, np.sin(a) * v * t - 0.35 * t * t * (1 - 0.4 * v)
                heat = np.maximum(heat, u * (1.05, 0.95, 0.75, 0.5)[f] * np.clip(1.6 - np.hypot(x - cx, y - cy) * n / 2 / (0.55 + 0.75 * u), 0, 1))
        if f == 0:
            heat = np.maximum(heat, np.clip(1.15 - np.hypot(x, y) * 5, 0, 1))
        frames.append(np.concatenate([tone(glow(heat)), step(0.08, 0.35, heat)[..., None]], -1))
    save("Sparks", sheet(frames, 4))


# ---- blood ----

def wet(height, edge=0.05, colour=(0.33, 0.006, 0.008), deep=(0.1, 0.001, 0.004), slope=9.0, sky=1.0):
    """Shine a light over a pool: `height` 0 dry, up. Thin at the rim, dark where it's deep, a hard white glint."""
    h = gaussian_filter(height, 0.8)
    gy, gx = np.gradient(h)
    nx, ny, nz = -gx * slope, gy * slope, np.ones_like(h)
    long = np.sqrt(nx ** 2 + ny ** 2 + 1)
    nx, ny, nz = nx / long, ny / long, nz / long
    def light(d, power):
        d = np.array(d) / np.linalg.norm(d)
        half = d + (0, 0, 1)
        half /= np.linalg.norm(half)
        return np.clip(nx * d[0] + ny * d[1] + nz * d[2], 0, 1), np.clip(nx * half[0] + ny * half[1] + nz * half[2], 0, 1) ** power
    d1, s1 = light((-0.6, 0.75, 0.55), 60)
    _, s2 = light((0.8, -0.3, 0.45), 26)
    body = np.array(colour) * (0.35 + 1.5 * d1[..., None])
    body = body + (np.array(deep) * 1.4 - body) * (0.75 * step(0.35, 1.0, h / max(h.max(), 1e-3)))[..., None]
    rgb = body + s1[..., None] * np.array((1.5, 1.25, 1.15)) * sky + s2[..., None] * np.array((0.16, 0.05, 0.09)) * sky
    return np.concatenate([tone(rgb * 1.25), step(edge * 0.4, edge, height)[..., None]], -1)


def blobs(x, y, drops):
    """Drops that run together where they touch. (x, y, radius) each; the height of the liquid."""
    field = np.zeros_like(x)
    for cx, cy, r in drops:
        q = ((x - cx) ** 2 + (y - cy) ** 2) / (r * r)
        near = q < 6
        field[near] += np.exp(-q[near] * 1.1)
    return np.sqrt(np.clip(field - 0.33, 0, None))


def burst():
    """What comes out when a bullet goes in: ropes of it that stretch, neck and break into drops."""
    n = 128
    x, y = screen(n)
    frames = []
    for f in range(10):
        rng = np.random.default_rng(31)
        u = (f + 0.6) / 10
        far = 1 - (1 - u) ** 2.2
        drops = []
        for k in range(15):
            a = rng.uniform(0, 2 * np.pi)
            v, fat, bend = rng.uniform(0.3, 0.92), rng.uniform(0.045, 0.1), rng.uniform(-0.5, 0.5)
            beads = 13
            for b in range(beads):
                s = (b + 1) / beads
                t = far * (0.25 + 0.75 * s) * v
                neck = 1 - 0.75 * far * (0.5 + 0.5 * np.cos(s * 17 + k)) ** 0.7
                r = fat * (0.35 + 0.8 * s ** 2) * neck * (1 - 0.6 * step(0.45, 1, u)) * (1.25 - 0.5 * far)
                drops.append((np.cos(a + bend * s * far) * t, np.sin(a + bend * s * far) * t - 0.42 * u * u * (1.2 - 0.5 * v), max(r, 0.004)))
        if u < 0.5:
            drops += [(rng.normal() * 0.07, rng.normal() * 0.07, 0.17 * (1 - 1.7 * u)) for _ in range(7)]
        for _ in range(60):  # spray
            a, v = rng.uniform(0, 2 * np.pi), rng.uniform(0.3, 1.0)
            drops.append((np.cos(a) * v * far, np.sin(a) * v * far - 0.4 * u * u, rng.uniform(0.012, 0.028) * (1 - 0.35 * u)))
        frames.append(wet(blobs(x, y, drops) * 0.8, 0.12, slope=5))
    save("Burst", sheet(frames, 5))


def splat():
    """Six ways to land: four thrown flat, two that hit a wall and ran."""
    n = 128
    x, y = screen(n)
    out = []
    for k in range(6):
        rng = np.random.default_rng(60 + k)
        runs = k >= 4
        q = np.stack([x, y, np.full_like(x, k * 0.27)])
        up = 0.28 if runs else 0
        a, r = np.arctan2(y - up, x), np.hypot(x, y - up)
        rim = 0.3 + 0.2 * noise(np.stack([np.cos(a) * 0.4, np.sin(a) * 0.4, np.full_like(a, k * 0.4)]), 1.1, 15) + 0.05 * noise(q, 1.7, 16)
        h = np.sqrt(np.clip(1 - r / np.maximum(rim, 0.05), 0, 1)) * 0.62
        drops, way = [], rng.uniform(0, 2 * np.pi)
        for _ in range(17 if not runs else 11):
            t, v = rng.uniform(0, 2 * np.pi), rng.uniform(0.42, 0.93)
            v *= 1 if not runs else 0.62
            fat = rng.uniform(0.016, 0.042)
            for s in np.linspace(0.3, 1, 26):  # a spike thrown out, thin, with a bead at its end
                w = fat * (0.95 - 0.62 * s) + (fat * 0.85 if s > 0.93 else 0)
                drops.append((np.cos(t) * v * s, np.sin(t) * v * s + up, w))
        for _ in range(26):
            t, v = rng.uniform(0, 2 * np.pi), rng.uniform(0.4, 0.95) * (1 if not runs else 0.68)
            drops.append((np.cos(t) * v, np.sin(t) * v + up, rng.uniform(0.012, 0.04)))
        if runs:
            for _ in range(5):
                cx, end, fat = rng.uniform(-0.27, 0.27), rng.uniform(-0.93, -0.25), rng.uniform(0.022, 0.038)
                for s in np.linspace(0, 1, 60):
                    drops.append((cx + 0.012 * np.sin(s * 9 + cx * 30), up + (end - up) * s, fat * (1 - 0.35 * s) + (fat * 0.75 if s > 0.96 else 0)))
        h = np.maximum(h, blobs(x, y, drops) * 0.62)
        h = h + 0.08 * (noise(q, 1.2, 17)) * step(0.1, 0.5, h)
        out.append(wet(h, 0.1, slope=5.5))
    save("Splat", sheet(out, 6))


def drop():
    """Single drops, stretched along the way they fly (right)."""
    n = 32
    x, y = screen(n)
    out = []
    for tail, wave, fat in ((-0.45, 0.06, 0.34), (-0.8, 0.05, 0.27), (-0.9, -0.09, 0.22), (-0.65, 0.12, 0.29)):
        drops = [(lerp_(tail, 0.9 - fat * 1.35, s), wave * np.sin(s * 5), 0.05 + fat * s ** 1.5) for s in np.linspace(0, 1, 18)]
        out.append(wet(np.clip(blobs(x, y, drops), 0, 1.1), 0.12, slope=4.5))
    save("Drop", sheet(out, 4))


def lerp_(a, b, t):
    return a + (b - a) * t


# ---- marks and light ----

def hole():
    """Where a bullet hit: two chipped out of stone, two punched through metal."""
    n = 64
    x, y = screen(n)
    out = []
    for k in range(4):
        q = np.stack([x, y, np.full_like(x, k * 0.37)])
        a, r = np.arctan2(y, x), np.hypot(x, y)
        around = np.stack([np.cos(a) * 0.5, np.sin(a) * 0.5, np.full_like(a, k * 0.4)])
        ragged = rough(around, 2.6, 18)
        if k < 2:  # flat chips knocked out at all angles, deeper towards the middle
            rng = np.random.default_rng(23 + k)
            rim = 0.6 + 0.07 * rough(around, 1.6, 18) + 0.07 * rough(around, 5.5, 28)
            chips = np.full_like(r, -9.0)
            for _ in range(15):
                t, tilt = rng.uniform(0, 2 * np.pi), rng.uniform(2.5, 6.5)
                chips = np.maximum(chips, (x * np.cos(t) + y * np.sin(t)) * tilt - rng.uniform(2.6, 4.6))
            depth = np.minimum(chips, 0) * 2.2 - 6 * step(0.26, 0.12, r)
            base, cover = np.array((0.4, 0.37, 0.33)), step(1.0, 0.93, r / rim)
            crack = np.zeros_like(r)
            for t in (0.4 + k, 2.3 + k, 4.4 + k * 0.7):
                off = np.abs((a - t - 0.3 * rough(q, 1.3, 20) + np.pi) % (2 * np.pi) - np.pi) * r
                crack = np.maximum(crack, (off < 0.03 * (1.2 - r)) & (r < 0.95))
        else:
            rim = 0.42 + 0.1 * ragged
            depth = 2.4 * np.exp(-((r - rim) / 0.1) ** 2) - 9 * step(rim, rim * 0.7, r)
            base, cover, crack = np.array((0.36, 0.35, 0.36)), step(0.7 + 0.12 * ragged, 0.62 + 0.12 * ragged, r), np.zeros_like(r)
        gy, gx = np.gradient(gaussian_filter(depth, 0.7))
        light = np.clip(0.55 + 0.42 * (gx + gy) * 0.9, 0.12, 1.7)
        rgb = base * light[..., None]
        rgb *= (1 - 0.93 * step(0.3, 0.17, r / (1 if k < 2 else 1.35)))[..., None]
        rgb = np.where(crack[..., None] > 0, 0.05, rgb)
        out.append(np.concatenate([tone(rgb), np.maximum(cover, crack * 0.85)[..., None]], -1))
    save("Hole", sheet(out, 4))


def tracer():
    """A bullet's streak, travelling right: hot in the middle, ragged at the tail."""
    w, h = 256, 16
    x, y = np.meshgrid(np.linspace(0, 1, w), np.linspace(-1, 1, h))
    thin = 0.16 + 0.55 * x ** 2
    body = np.clip(1 - np.abs(y) / thin, 0, 1) * step(0, 0.35, x) * step(1, 0.985, x)
    body *= np.clip(0.72 + 0.6 * noise(np.stack([x * 2, y * 0.05, x * 0]), 1.0, 22), 0.2, 1.1) * (0.35 + 0.65 * x)
    save("Tracer", np.concatenate([tone(glow(np.clip(body * 1.1, 0, 1))), step(0.02, 0.3, body)[..., None]], -1))


def pulse():
    """The Pulse perk, laid flat on the ground: a ring of blood mist, thick at the front, torn behind."""
    n = 256
    x, y = screen(n)
    a, r = np.arctan2(y, x), np.hypot(x, y)
    q = np.stack([x, y, r * 0])
    warp = 0.045 * noise(q, 1.2, 23) + 0.02 * noise(q, 3, 24)
    d = 0.92 - r + warp
    mist = step(0, 0.035, d) * np.exp(-np.clip(d, 0, None) * 6.5) * np.clip(0.75 + 0.9 * noise(np.stack([np.cos(a) * 0.9, np.sin(a) * 0.9, r * 0.25]), 1.3, 25), 0, 1.4)
    hot = step(0.0, 0.025, d) * np.exp(-np.clip(d, 0, None) * 34)
    rgb = tone(np.array((0.62, 0.012, 0.014)) * (0.5 + mist)[..., None] + hot[..., None] * np.array((2.2, 0.5, 0.3)))
    save("Pulse", np.concatenate([rgb, np.clip(mist * 0.95 + hot, 0, 1)[..., None]], -1))


def light():
    """A soft glow, the exit's shaft of light, and the lines that rush past in a dash."""
    x, y = screen(96)
    r = np.hypot(x, y)
    g = np.clip(1 - r, 0, 1)
    save("Glow", np.concatenate([np.ones((96, 96, 3)), (0.55 * g ** 3 + 0.45 * g ** 9)[..., None]], -1), 255)
    h, w = 256, 64
    x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(1, 0, h))
    q = np.stack([x * 0.25, y * 0.9, x * 0])
    beam = (1 - np.abs(x) ** 2.2) * (1 - y) ** 1.25 * np.clip(0.75 + 0.8 * noise(np.stack([x * 0.9, y * 0.12, x * 0]), 1.2, 26) + 0.35 * noise(q, 1.6, 27), 0.1, 1.3)
    save("Beam", np.concatenate([np.ones((h, w, 3)), np.clip(beam * 0.8, 0, 1)[..., None]], -1), 255)
    w, h = 640, 360
    x, y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, ((np.arange(h) + 0.5) / h * 2 - 1) * h / w)
    a, r = np.arctan2(y, x), np.hypot(x, y)
    rng = np.random.default_rng(8)
    cover = np.zeros_like(r)
    for _ in range(120):
        t, start, long, wide, bright = rng.uniform(-np.pi, np.pi), rng.uniform(0.42, 0.95), rng.uniform(0.15, 0.6), rng.uniform(0.0012, 0.0045), rng.uniform(0.3, 0.95)
        off = np.abs((a - t + np.pi) % (2 * np.pi) - np.pi) * r
        s = np.clip((r - start) / long, 0, 1)
        cover = np.maximum(cover, bright * np.clip(1.5 - off / (wide * (0.2 + s) + 1e-5), 0, 1) * step(0, 0.5, s) * (r > start))
    save("Streaks", np.concatenate([np.ones((h, w, 3)) * (0.93, 0.95, 1), cover[..., None]], -1), 255)


ALL = {"Explosion": explosion, "Flame": flame, "Puff": puff, "Muzzle": muzzle, "Slug": slug, "Sparks": sparks, "Burst": burst, "Splat": splat, "Drop": drop, "Hole": hole, "Tracer": tracer, "Pulse": pulse, "Glow": light}
if __name__ == "__main__":
    for name in sys.argv[1:] or ALL:
        ALL[name]()
        print(name)
