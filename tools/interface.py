"""Draws the paper, steel and blood of the menus and HUD into unity/Assets/Interface: python tools/interface.py [names]

The idea: you're a body in cold storage. Menus are toe tags and case files on a mortuary slab; the HUD is a ward's
heart monitor (that part is modelled, in blender/interface.py). One picture pixel is one of the screen's 640 x 360."""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "blender"))
from effects import blobs, noise, screen, step, tone, wet  # noqa: E402
from glyphs import STROKES, glyph, text  # noqa: E402

OUT = os.path.join(ROOT, "unity", "Assets", "Interface")
S = 3  # drawn this many times bigger, then averaged down


def grid(w, h):
    """Pixel coordinates of a picture drawn S times too big: x right, y down."""
    return np.meshgrid((np.arange(w * S) + 0.5) / S, (np.arange(h * S) + 0.5) / S)


def flat(x, y, freq, seed, z=0.0):
    """2D noise; `freq` is repeats per pixel. A slanting cut through the block, so you never see it repeat."""
    return noise(np.stack([x, y, z / freq + 0.37 * x + 0.23 * y]), freq, seed)


def shrink(rgba):
    h, w = rgba.shape[0] // S, rgba.shape[1] // S
    a = rgba[..., 3:]
    px = np.concatenate([rgba[..., :3] * a, a], -1).reshape(h, S, w, S, 4).mean((1, 3))
    return np.concatenate([px[..., :3] / np.maximum(px[..., 3:], 1e-4), px[..., 3:]], -1)


def save(name, rgba):
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"))


def lay(under, over):
    """`over` on top of `under`, both straight alpha."""
    a, b = over[..., 3:], under[..., 3:]
    out = a + b * (1 - a)
    return np.concatenate([(over[..., :3] * a + under[..., :3] * b * (1 - a)) / np.maximum(out, 1e-4), out], -1)


def flood(colour, cover):
    return np.concatenate([np.ones((*cover.shape, 3)) * np.asarray(colour), np.clip(cover, 0, 1)[..., None]], -1)


def drop_shadow(px, dx=2, dy=3, soft=1.6, dark=0.55):
    """The dark under something lying on the slab."""
    a = np.roll(px[..., 3], (int(dy * S), int(dx * S)), (0, 1))
    return lay(flood((0.02, 0.015, 0.02), gaussian_filter(a, soft * S) * dark), px)


def rounded(x, y, x0, y0, x1, y1, r):
    """Distance inside a rounded box, in pixels."""
    dx, dy = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return r - np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) - np.minimum(np.maximum(dx, dy), 0)


def relief(h, colour, shine=0.35, power=30, light=(-0.55, 0.7, 0.6), dark=0.3):
    """Light a surface of heights (pixels): `colour` is what it's painted (picture values)."""
    gy, gx = np.gradient(gaussian_filter(h, 0.6))
    n = np.stack([-gx * S, gy * S, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=0)
    d = np.array(light) / np.linalg.norm(light)
    half = d + (0, 0, 1)
    half /= np.linalg.norm(half)
    lit = np.clip((n * d[:, None, None]).sum(0), 0, 1) / d[2]
    spec = np.clip((n * half[:, None, None]).sum(0), 0, 1) ** power - half[2] ** power
    return np.asarray(colour) * (dark + (1 - dark) * lit)[..., None] + np.clip(spec, 0, 1)[..., None] * shine * np.array((1, 0.94, 0.85))


# ---- paper ----

MANILA, FILE, WHITE = (0.80, 0.63, 0.39), (0.74, 0.60, 0.42), (0.83, 0.79, 0.68)


def paper(x, y, inside, colour, seed, creases=()):
    """`inside`: distance in from its edge. Fibres, a darker handled rim, and a crease or two: ((x, y), (x, y), depth)."""
    blot = flat(x, y, 0.016, seed) + 0.5 * flat(x, y, 0.05, seed + 1)
    fibre = flat(x * 0.35, y, 0.22, seed + 2) * 0.5 + flat(x, y, 0.35, seed + 3) * 0.5
    c = np.asarray(colour) * (1 + 0.055 * blot + 0.03 * fibre)[..., None]
    c = c * (1 - np.array((0.2, 0.3, 0.42)) * (np.exp(-np.maximum(inside, 0) / 5) * np.clip(0.75 + 0.6 * blot, 0, 1.3))[..., None])
    h = 0.05 * fibre
    for (ax, ay), (bx, by), deep in creases:
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        away = np.hypot(x - ax - dx * t, y - ay - dy * t) + 0.6 * flat(x, y, 0.06, seed + 4)
        h = h + deep * np.exp(-(away / 1.5) ** 2)
        c = c * (1 + 0.12 * np.exp(-(away / 0.8) ** 2))[..., None]
    h = h + 0.55 * np.clip(inside, 0, 1.1)
    return np.concatenate([relief(h, c, 0.05, 12, dark=0.45), step(-0.35, 0.35, inside)[..., None]], -1)


def string(x, y, pts, thick=0.95):
    """Butcher's twine through `pts`, twisted."""
    best, along, total = np.full_like(x, 99.0), np.zeros_like(x), 0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        long = np.hypot(dx, dy)
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (long * long), 0, 1)
        d = np.hypot(x - ax - dx * t, y - ay - dy * t)
        along = np.where(d < best, total + t * long, along)
        best, total = np.minimum(best, d), total + long
    twist = 0.72 + 0.28 * np.sin(along * 2.6)
    return np.concatenate([relief(np.sqrt(np.clip(thick ** 2 - best ** 2, 0, None)), np.array((0.72, 0.64, 0.5)) * twist[..., None], 0, dark=0.4), step(thick + 0.2, thick - 0.3, best)[..., None]], -1)


def thumb(x, y, cx, cy, r, turn=0.4, seed=40):
    """A bloody thumbprint."""
    c, s = np.cos(turn), np.sin(turn)
    u, v = ((x - cx) * c + (y - cy) * s) / (r * 0.78), (-(x - cx) * s + (y - cy) * c) / r
    d = np.hypot(u, v)
    whorl = np.hypot(u * 1.15, v + 0.25 + 0.25 * u * u) * r + 0.7 * flat(x, y, 0.06, seed)
    ridge = 0.5 + 0.5 * np.sin(whorl * 2 * np.pi / 2.5)
    worn = 0.62 + 0.55 * flat(x, y, 0.09, seed + 1)
    return flood((0.42, 0.02, 0.025), step(1, 0.86, d) * np.clip(worn, 0, 1) * (0.25 + 0.75 * ridge))


def tag_shape(x, y, x0, y0, x1, y1, cut):
    """A tag with its left corners cut off."""
    inside = rounded(x, y, x0, y0, x1, y1, 1.6)
    for s in (-1, 1):
        cy = y0 if s < 0 else y1
        inside = np.minimum(inside, ((x - x0) + s * (cy - y) - cut) / np.sqrt(2))
    return inside


def tag(name, w, h, hang, marks=(), size=None):
    """A toe tag: hole on the left with a red washer round it, twine through that. `hang`: where the twine goes."""
    size = size or (w + 26, h + 8)
    out = []
    for chosen in (False, True):
        x, y = grid(*size)
        x0, y0 = size[0] - w - 4, 2
        inside = tag_shape(x, y, x0, y0, x0 + w, y0 + h, h * 0.27)
        px = paper(x, y, inside, np.array(MANILA) * (1.08 if chosen else 0.9), 30 + w % 7, (((x0 + w * 0.7, y0 - 2), (x0 + w * 0.76, y0 + h + 2), 0.5),))
        hx, hy = x0 + h * 0.36, y0 + h / 2
        hole = np.hypot(x - hx, y - hy)
        ring = np.clip(1 - np.abs(hole - h * 0.15) / (h * 0.065), 0, 1)
        px = lay(px, np.concatenate([relief(ring * 0.8, (0.62, 0.16, 0.1), 0.1), step(0, 0.3, ring)[..., None]], -1))
        px[..., 3] *= step(h * 0.075, h * 0.1, hole)
        for mark in marks:
            px = lay(px, flood((0.35, 0.03, 0.02), mark(x, y, x0, y0) * px[..., 3]))
        if chosen:
            print_ = thumb(x, y, x0 + w - 13, y0 + h * 0.52, h * 0.36)
            print_[..., 3] *= px[..., 3]
            px = lay(px, print_)
        px = drop_shadow(px, 2 if chosen else 1, 3 if chosen else 1.5, 1.8 if chosen else 1.1)
        px = lay(px, string(x, y, [(hx, hy), *((hx + a, hy + b) for a, b in hang)]))
        px = lay(px, string(x, y, [(hx + 0.8, hy + 0.6), *((hx + a * 0.96, hy + b * 1.0 + 1.8) for a, b in hang)]))
        out.append(shrink(px))
    save(name, np.concatenate(out))


def tags():
    tag("Tag", 158, 25, ((-9, -3), (-17, -9), (-30, -12)))


def toe():
    """The count of who's left, hung from the top of the screen."""
    x, y = grid(84, 62)
    x0, y0, w, h = 5, 26, 74, 31
    inside = np.minimum(rounded(x, y, x0, y0, x0 + w, y0 + h, 1.6), np.minimum((y - y0 + (x - x0) - 9) / 1.414, (y - y0 + (x0 + w - x) - 9) / 1.414))
    px = paper(x, y, inside, np.array(MANILA) * 0.95, 33, (((x0 - 2, y0 + 23), (x0 + w + 2, y0 + 20), 0.4),))
    hole = np.hypot(x - 42, y - 32)
    ring = np.clip(1 - np.abs(hole - 3.6) / 1.6, 0, 1)
    px = lay(px, np.concatenate([relief(ring * 0.8, (0.62, 0.16, 0.1), 0.1), step(0, 0.3, ring)[..., None]], -1))
    px[..., 3] *= step(1.8, 2.3, hole)
    px = drop_shadow(px, 1.5, 2, 1.2, 0.45)
    for way in (((42, 32), (40, 20), (41, -3)), ((42.5, 32), (45, 18), (43, -3))):
        px = lay(px, string(x, y, way))
    save("Toe", shrink(px))


def clip(x, y, cx, top):
    """A wire paper clip, end on to the top of a card."""
    pts = [(cx - 3.2, top + 9), (cx - 3.2, top - 3), (cx - 1.6, top - 5), (cx + 1.6, top - 5), (cx + 3.2, top - 3), (cx + 3.2, top + 13), (cx + 1.8, top + 15), (cx - 0.2, top + 15), (cx - 1.4, top + 13), (cx - 1.4, top + 1)]
    best = np.full_like(x, 99.0)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - dx * t, y - ay - dy * t))
    return np.concatenate([relief(np.sqrt(np.clip(0.9 - best ** 2, 0, None)), (0.62, 0.62, 0.64), 0.6, 12), step(1.05, 0.65, best)[..., None]], -1)


def card():
    """A case file: a kraft folder with a sheet clipped to it. Plain, then picked."""
    out = []
    w, h = 122, 190
    for chosen in (False, True):
        x, y = grid(w, h)
        px = np.zeros((h * S, w * S, 4))
        folder = np.maximum(rounded(x, y, 3, 14, w - 5, h - 6, 2.5), rounded(x, y, w - 52, 7, w - 12, 24, 3))
        px = lay(px, paper(x, y, folder, np.array(FILE) * (0.95 if chosen else 0.78), 41, (((w - 5, 14), (w - 26, h), 0.5),)))
        px = drop_shadow(px, 2, 3, 1.8, 0.6)
        lean = (y - 100) * 0.012
        sheet = drop_shadow(paper(x, y, rounded(x + lean, y, 7, 19, w - 10, h - 11, 1), np.array(WHITE) * (1.08 if chosen else 0.92), 44, (((0, 112), (w, 109), 0.45),)), 0.8, 1, 0.8, 0.4)
        px = lay(px, sheet)
        px = lay(px, clip(x, y, 24, 19))
        if chosen:
            for k, (cx, cy) in enumerate(((w - 20, h - 11), (w - 38, h - 9))):
                mark = thumb(x, y, cx, cy, 9, 0.5 + k * 0.3, 40 + k)
                mark[..., 3] *= px[..., 3]
                px = lay(px, mark)
        out.append(shrink(px))
    save("Card", np.concatenate(out, 1))


def clipboard():
    w, h = 344, 236
    x, y = grid(w, h)
    board = rounded(x, y, 4, 12, w - 7, h - 7, 7)
    grain = flat(x, y, 0.3, 51) * 0.05 + flat(x * 0.3, y, 0.05, 52) * 0.06
    c = np.array((0.34, 0.2, 0.12)) * (1 + grain)[..., None]
    px = np.concatenate([relief(np.clip(board, 0, 2), c, 0.12, 14), step(-0.3, 0.3, board)[..., None]], -1)
    px = drop_shadow(px, 3, 4, 2.6, 0.6)
    for k, (dx, dy, tint) in enumerate(((3, 2, 0.82), (0, 0, 1.0))):
        sheet = rounded(x - dx, y - dy + (x - w / 2) * 0.006 * (1 - k), 14, 22, w - 18, h - 15, 1)
        px = lay(px, drop_shadow(paper(x, y, sheet, np.array(WHITE) * tint, 53 + k, (((w * 0.5, 0), (w * 0.52, h), 0.4),) if k else ()), 1, 1, 0.8, 0.4))
    # The clamp: a bent steel plate, a roll along its top and two rivets.
    clamp = np.maximum(rounded(x, y, w / 2 - 46, 10, w / 2 + 46, 28, 3), rounded(x, y, w / 2 - 26, 2, w / 2 + 26, 16, 5))
    rise = np.clip(clamp, 0, 2) * 1.2 + 2.6 * np.sqrt(np.clip(1 - ((y - 21) / 5) ** 2, 0, 1)) * (clamp > 0)
    for s in (-1, 1):
        rise = rise + 1.6 * np.sqrt(np.clip(1 - np.hypot(x - w / 2 - s * 36, y - 14) ** 2 / 9, 0, 1))
    steel = np.array((0.5, 0.5, 0.52)) * (1 + 0.05 * flat(x * 0.1, y, 0.4, 55))[..., None]
    px = lay(px, drop_shadow(np.concatenate([relief(rise, steel, 0.75, 14), step(-0.3, 0.3, clamp)[..., None]], -1), 1, 2, 1.4, 0.6))
    save("Clipboard", shrink(px))


def strip():
    """The paper a heart is written on: 104 x 36, a red grid. The trace is drawn on it by the game."""
    x, y = grid(108, 40)
    px = paper(x, y, rounded(x, y, 2, 2, 104, 36, 0.6), (0.9, 0.78, 0.7), 61)
    for every, dark in ((4, 0.16), (16, 0.3)):
        line = np.maximum(np.abs((x - 2) % every - every / 2) > every / 2 - 0.34, np.abs((y - 2) % every - every / 2) > every / 2 - 0.34)
        px[..., :3] = px[..., :3] * (1 - dark * line[..., None] * np.array((0.15, 0.85, 0.85)))
    save("Strip", shrink(drop_shadow(px, 0.7, 1, 0.7, 0.4)))


# ---- steel ----

def slab():
    """The mortuary slab the menus lie on, under one lamp: brushed steel, a rolled rim, gutters down to a drain, and a
    trail that somebody left getting off it."""
    w, h = 640, 360
    x, y = grid(w, h)
    drain = (322, 308)
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    corner = rounded(x, y, 0, 0, w, h, 34)
    rim = 7 * step(24, 15, corner) - 4.5 * step(13, 3, corner)
    d = np.hypot(x - drain[0], (y - drain[1]) * 1.25)
    height = rim + 0.02 * d
    for s in (-1, 1):  # gutters: down each side, then in to the drain
        gx = w / 2 + s * 262
        side = np.abs(x - gx) + 1e9 * (y > 292) + 1e9 * (y < 44)
        ax, ay, bx, by = gx, 292, drain[0] + s * 22, drain[1] - 1
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        side = np.minimum(side, np.hypot(x - ax - (bx - ax) * t, y - ay - (by - ay) * t))
        height -= 2.6 * np.exp(-(side / 3.4) ** 2)
    height -= 9 * step(20, 12, d) - 0
    holes = np.zeros_like(x)
    for k in range(13):
        a, r = (k - 1) * np.pi / 6, 0 if k == 0 else 8.5
        holes = np.maximum(holes, step(2.0, 1.5, np.hypot(x - drain[0] - np.cos(a) * r, y - drain[1] - np.sin(a) * r * 0.85)))
    dent = np.hypot((x - 470) / 38, (y - 92) / 25)
    height -= 2.6 * np.exp(-dent ** 2 * 1.4)
    brushed = noise(np.stack([x * 0.006, y * 0.33, x * 0]), 1, 71) + 0.6 * noise(np.stack([x * 0.012, y * 0.6, x * 0]), 1, 72)
    height += 0.05 * brushed
    lamp = np.exp(-(((x - 235) / 300) ** 2 + ((y - 135) / 205) ** 2) * 1.05)
    cloudy = flat(x, y, 0.006, 73) + 0.5 * flat(x, y, 0.017, 74)
    base = np.array((0.50, 0.515, 0.53)) * (1 + 0.05 * brushed + 0.07 * cloudy)[..., None]
    rng = np.random.default_rng(75)
    mark = np.zeros_like(x)
    for _ in range(70):  # knife marks
        cx, cy, a, long, fine = rng.uniform(40, 600), rng.uniform(40, 320), rng.normal(0.5, 0.5), rng.uniform(6, 46), rng.uniform(0.18, 0.42)
        u, v = (x - cx) * np.cos(a) + (y - cy) * np.sin(a), -(x - cx) * np.sin(a) + (y - cy) * np.cos(a)
        mark = np.maximum(mark, (np.abs(v + u * u * 0.002) < fine) * (np.abs(u) < long) * rng.uniform(0.3, 0.9))
    base = base * (1 + 0.22 * mark - 0.12 * np.roll(mark, (S, S), (0, 1)))[..., None]
    rgb = relief(height, base, 0.85, 9, dark=0.34)
    rgb = rgb * (1 - 0.94 * holes)[..., None] * (1 - 0.35 * step(22, 10, d))[..., None]
    rgb = rgb * (np.array((0.2, 0.225, 0.29)) + lamp[..., None] * np.array((1.02, 0.86, 0.66)))
    px = np.concatenate([rgb, np.ones((*x.shape, 1))], -1)
    # A dragged smear, then what pooled and ran.
    u = ((x - 385) * 0.9 + (y - 205) * 0.42) / 150
    v = -(x - 385) * 0.42 + (y - 205) * 0.9 - 10 * u * u
    streak = noise(np.stack([u * 0.6, v * 0.075, x * 0]), 1, 76) + 0.5 * noise(np.stack([u * 0.9, v * 0.2, x * 0]), 1, 77)
    smear = step(-0.35, 0.75, streak + 0.35 - np.abs(v / 26) ** 2) * step(-1, -0.35, u) * step(1.25, 0.55, u)
    px = lay(px, flood(np.array((0.3, 0.012, 0.014)) * 1.0, smear * 0.62))
    drops = [(448 + rng.normal() * 24, 262 + rng.normal() * 9, rng.uniform(5, 11)) for _ in range(26)]
    path = [(440, 268), (418, 281), (392, 286), (364, 297), (338, 303), (326, 307)]
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        drops += [(ax + (bx - ax) * t, ay + (by - ay) * t + rng.normal() * 0.4, rng.uniform(2.2, 3.4)) for t in np.linspace(0, 1, 14)]
    drops += [(rng.uniform(250, 600), rng.uniform(150, 335), rng.uniform(0.8, 2.6)) for _ in range(70)]
    pool = wet(np.clip(blobs(x, y, drops), 0, 1.1) * 1.0, 0.16, slope=5)
    pool[..., :3] *= (0.42 + 0.62 * lamp)[..., None]
    pool[..., 3] *= 1 - 0.9 * holes
    px = lay(px, pool)
    save("Slab", shrink(px))


# ---- the name ----

def stroke_field(x, y, word_strokes, unit, ox, oy):
    """Distance to the nearest stroke, square-ended like the lettering."""
    best = np.full_like(x, 99.0)
    for stroke in word_strokes.split("|"):
        pts = [tuple(map(float, p.split(","))) for p in stroke.split()]
        for a, b in zip(pts, pts[1:]):
            n = max(2, int(np.hypot(b[0] - a[0], b[1] - a[1]) * 14))
            for t in np.linspace(0, 1, n):
                dx, dy = np.abs(x - ox - (a[0] + (b[0] - a[0]) * t) * unit), np.abs(y - oy - (a[1] + (b[1] - a[1]) * t) * unit)
                best = np.minimum(best, np.maximum(np.maximum(dx, dy), (dx + dy) / 1.35))
    return best


def logo():
    """PUMP & DUMP: thick red enamel letters off a wall, chipped to the steel, with an artery tied into the and."""
    w, h = 440, 132
    x, y = grid(w, h)
    unit, half = 13.4, 6.9
    face = np.full_like(x, -99.0)
    left = 13
    spots = []
    for k, ch in enumerate("PUMP&DUMP"):
        if ch == "&":
            spots.append(left)
            left += 60
            continue
        turn = (-0.035, 0.02, -0.012, 0.03, 0, -0.02, 0.028, -0.015, 0.045)[k]
        drop = (0, 2, -1, 1, 0, 1, -2, 1, 5)[k]
        cx, cy = left + unit, 34 + unit * 2 + drop
        u, v = cx + (x - cx) * np.cos(turn) + (y - cy) * np.sin(turn), cy - (x - cx) * np.sin(turn) + (y - cy) * np.cos(turn)
        face = np.maximum(face, half - stroke_field(u, v, STROKES[ch], unit, left, 34 + drop))
        left += 2 * unit + 17.5
    chips = flat(x, y, 0.028, 81) + 0.6 * flat(x, y, 0.08, 82)
    bevel = np.clip(face, 0, 3.4)
    paint_ = np.array((0.74, 0.07, 0.055)) * (1 + 0.1 * flat(x, y, 0.012, 83) - 0.18 * np.clip((y - 60) / 50, -1, 1))[..., None]
    bare = step(0.86, 1.0, chips + 0.62 * np.exp(-np.maximum(face, 0) / 2.0) - 0.1)
    rust = step(0.72, 0.86, chips + 0.62 * np.exp(-np.maximum(face, 0) / 2.0) - 0.1)
    c = paint_ * (1 - rust[..., None]) + np.array((0.27, 0.12, 0.07)) * rust[..., None]
    c = c * (1 - bare[..., None]) + np.array((0.56, 0.54, 0.52)) * bare[..., None]
    height = bevel * 1.25 - 0.55 * rust + 0.35 * flat(x, y, 0.02, 84)
    letters = np.concatenate([relief(height, c, 0.55, 16, dark=0.26), step(-0.3, 0.3, face)[..., None]], -1)
    # Their thickness, seen from a little above: the same shapes again, lower and dark.
    px = np.zeros_like(letters)
    for k in range(7 * S, 0, -1):
        a = np.roll(letters[..., 3], (k, int(k * 0.35)), (0, 1))
        px = lay(px, flood(np.array((0.2, 0.025, 0.025)) * (1.15 - 0.6 * k / (7 * S)), a))
    px = lay(px, letters)
    px = drop_shadow(px, 4, 6, 3.5, 0.75)
    # The and: a length of artery, tied in the shape, both ends cut and dripping.
    ox, oy = spots[0] + 10, 18
    pts = np.array([(2.9, 2.35), (2.62, 2.75), (1.95, 3.75), (1.2, 4.75), (0.55, 4.9), (-0.05, 4.3), (0.05, 3.5), (0.75, 2.75), (1.5, 2.0), (1.75, 1.15), (1.25, 0.42), (0.55, 0.55), (0.3, 1.25), (0.65, 2.05), (1.35, 3.1), (2.0, 4.1), (2.75, 4.95), (3.1, 5.2)]) * 17.5 + (ox, oy)
    t = np.linspace(0, len(pts) - 1, 420)
    i = np.clip(t.astype(int), 1, len(pts) - 3)
    f = (t - i)[:, None]
    p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
    line = 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
    line = line[(t >= 1) & (t <= len(pts) - 2)]
    for start, end in ((0, 230), (229, len(line))):  # laid down in two goes, so it crosses over itself
        d, r = np.full_like(x, 99.0), np.full_like(x, 7.0)
        for n in range(start, end):
            q = np.hypot(x - line[n, 0], y - line[n, 1]) + 50 * (0 < n == start)
            if 0 < start == n:
                behind = (x - line[n, 0]) * (line[n + 1, 0] - line[n, 0]) + (y - line[n, 1]) * (line[n + 1, 1] - line[n, 1]) < 0
                continue
            if start and n < start + 12:
                q = q + 50 * behind
            r = np.where(q < d, 6.9 + 0.75 * np.sin(n * 0.21) + 0.4 * np.sin(n * 0.093), r)
            d = np.minimum(d, q)
        body = np.sqrt(np.clip(r * r - d * d, 0, None))
        flesh = np.array((0.7, 0.1, 0.1)) * (1 + 0.14 * flat(x, y, 0.05, 85))[..., None]
        vein = step(0.1, 0.02, np.abs(flat(x, y, 0.028, 86)))
        flesh = flesh * (1 - 0.35 * vein[..., None]) + np.array((0.22, 0.05, 0.2)) * 0.35 * vein[..., None]
        shade = flood((0.05, 0.0, 0.01), step(r + 3.2, r - 0.5, np.roll(d, (2 * S, S), (0, 1))) * 0.5 * (d > r - 0.4) * px[..., 3])
        px = lay(px, shade)
        px = lay(px, np.concatenate([relief(body * 0.95, flesh, 0.95, 26, dark=0.2), step(r + 0.3, r - 0.4, d)[..., None]], -1))
    for (cx, cy), (bx, by) in ((line[0], line[9]), (line[-1], line[-10])):  # the cut ends: a thick pale wall round a dark hole
        way = np.array((cx - bx, cy - by)) / np.hypot(cx - bx, cy - by)
        u, v = (x - cx) * way[0] + (y - cy) * way[1], -(x - cx) * way[1] + (y - cy) * way[0]
        q = np.hypot(u / 4.2, v / 7.2)
        px = lay(px, flood(tuple((0.86, 0.42, 0.36)), step(1.06, 0.98, q)))
        px = lay(px, flood((0.16, 0.0, 0.01), step(0.62, 0.52, q)))
    # Blood off the cut ends and along the letters' feet.
    rng = np.random.default_rng(87)
    drops = []
    for cx, top, long, fat in ((line[0][0] + 1, line[0][1] + 2, 27, 2.6), (line[-1][0] + 1, line[-1][1] + 2, 17, 2.8), (62, 95, 22, 2.3), (69, 95, 9, 1.7), (152, 93, 13, 2.0), (281, 94, 26, 2.4), (288, 95, 10, 1.6), (375, 99, 16, 2.1)):
        for s in np.linspace(0, 1, 50):
            drops.append((cx + 0.4 * np.sin(s * 7 + cx), top + long * s, fat * (1 - 0.45 * s) + (fat * 0.75 if s > 0.95 else 0)))
        drops += [(cx + rng.normal() * 3.5, top - rng.uniform(0, 3), fat * 1.2) for _ in range(5)]
    px = lay(px, wet(blobs(x, y, drops), 0.16, slope=6))
    save("Logo", shrink(px))


# ---- glass and brass ----

def syringe():
    """A slider: the barrel, the plunger that moves in it, and the blood that fills it (cut to length by the game)."""
    w, h = 150, 20
    x, y = grid(w, h)
    cy = 10
    px = np.zeros((h * S, w * S, 4))
    needle = step(0.7, 0.4, np.abs(y - cy)) * (x < 24) * (x > 3 + np.abs(y - cy) * 3)
    px = lay(px, np.concatenate([relief(np.sqrt(np.clip(0.8 - (y - cy) ** 2, 0, None)), (0.68, 0.69, 0.72), 0.6, 10), needle[..., None]], -1))
    hub = rounded(x, y, 18, 6.4, 29, 13.6, 1.5)
    px = lay(px, np.concatenate([relief(np.sqrt(np.clip(13 - (y - cy) ** 2, 0, None)) * 0.9, (0.75, 0.52, 0.2), 0.8, 14), step(-0.3, 0.3, hub)[..., None]], -1))
    barrel = rounded(x, y, 27, 3, 133, 17, 2)
    glass = np.array((0.1, 0.12, 0.13)) + 0.5 * step(1.5, 0.3, np.abs(y - 5.6))[..., None] * np.array((0.8, 0.9, 1)) + 0.1 * step(1.4, 0.2, np.abs(y - 14.4))[..., None]
    px = lay(px, np.concatenate([glass, (step(-0.3, 0.3, barrel) * (0.5 + 0.4 * step(1.8, 0.6, barrel)))[..., None]], -1))
    for k in range(11):
        line = (np.abs(x - 32 - k * 9.6) < 0.45) * (y > 11.5 - 2.5 * (k % 5 == 0)) * (y < 16)
        px = lay(px, flood((0.85, 0.85, 0.8), line * 0.8))
    flange = rounded(x, y, 131, 0.8, 135, 19.2, 1.2)
    px = lay(px, np.concatenate([relief(np.clip(flange, 0, 1.4), (0.66, 0.67, 0.7), 0.5, 10), step(-0.3, 0.3, flange)[..., None]], -1))
    save("Syringe", shrink(px))
    x, y = grid(122, h)
    px = np.zeros((h * S, 122 * S, 4))
    shaft = rounded(x, y, 3, 8.2, 118, 11.8, 0.5)
    px = lay(px, np.concatenate([relief(np.sqrt(np.clip(4 - (y - cy) ** 2, 0, None)), (0.68, 0.69, 0.72), 0.7, 10), step(-0.3, 0.3, shaft)[..., None]], -1))
    for x0, x1, y0, y1, c in ((0.6, 6, 4.6, 15.4, (0.09, 0.09, 0.1)), (114, 119, 3, 17, (0.66, 0.67, 0.7))):
        body = rounded(x, y, x0, y0, x1, y1, 1.2)
        px = lay(px, np.concatenate([relief(np.clip(body, 0, 1.6), c, 0.5, 10), step(-0.3, 0.3, body)[..., None]], -1))
    save("Plunger", shrink(px))
    x, y = grid(104, 11)
    round_ = np.sqrt(np.clip(30 - (y - 5.5) ** 2, 0, None)) * 0.4 + 0.15 * flat(x, y, 0.05, 91)
    save("SyringeBlood", shrink(np.concatenate([relief(round_, (0.56, 0.025, 0.03), 1.0, 24, dark=0.25), np.ones((*x.shape, 1))], -1)))


def vial():
    """What's in the monitor's glass, and the shine that goes over it."""
    w, h = 13, 48
    x, y = grid(w, h)
    round_ = np.sqrt(np.clip(43 - (x - w / 2) ** 2, 0, None)) * 0.55 + 0.25 * flat(x, y, 0.07, 92)
    bubbles = sum(np.sqrt(np.clip(r * r - (x - a) ** 2 - (y - b) ** 2, 0, None)) for a, b, r in ((4, 11, 1.3), (8.6, 19, 0.9), (5, 30, 1.0), (9, 38, 1.4), (6.4, 3.4, 1.0)))
    px = np.concatenate([relief(round_ + bubbles * 0.6, (0.6, 0.02, 0.03), 0.9, 26, dark=0.22), np.ones((*x.shape, 1))], -1)
    top = step(2.4, 0.4, y + 0.09 * (x - w / 2) ** 2 - 0.6)  # it climbs the glass a little at the edges
    px[..., :3] = px[..., :3] * (1 - 0.5 * top[..., None]) + np.array((0.85, 0.2, 0.18)) * 0.5 * top[..., None]
    save("VialBlood", shrink(px))
    glint = step(1.2, 0.3, np.abs(x - 3.2)) * step(2, 5, y) * step(h - 3, h - 8, y) * 0.62 + step(0.7, 0.2, np.abs(x - 10.6)) * step(6, 12, y) * step(h - 6, h - 14, y) * 0.3
    save("VialGlass", shrink(flood((0.9, 0.96, 1.0), glint)))


def digits():
    """Number drums for the counters: 0-9 across, bone white then blood red; and a blank one."""
    rows = []
    for ink, body in (((0.09, 0.08, 0.08), (0.86, 0.8, 0.66)), ((0.93, 0.85, 0.74), (0.55, 0.045, 0.04))):
        cells = []
        for ch in "0123456789 ":
            x, y = grid(12, 16)
            c = np.array(body) * (1 + 0.05 * flat(x + ord(ch) * 7, y, 0.12, 95))[..., None]
            if ch != " ":
                g = glyph(ch, 11 / 4.8 * S, 0.44)
                mask = np.zeros_like(x)
                oy, ox = (mask.shape[0] - g.shape[0]) // 2, (mask.shape[1] - g.shape[1]) // 2
                mask[oy:oy + g.shape[0], ox:ox + g.shape[1]] = g
                worn = np.clip(1.05 - 0.4 * np.clip(flat(x + ord(ch) * 9, y, 0.2, 96), 0, 1), 0, 1)
                c = c + (np.array(ink) - c) * (mask * worn)[..., None]
            bend = np.sqrt(np.clip(1 - ((y - 8) / 9.2) ** 2, 0, 1))
            c = c * (0.18 + 0.9 * bend ** 1.3 - 0.12 * step(8, 16, y))[..., None] + 0.16 * step(2.0, 0.4, np.abs(y - 4.8))[..., None]
            c = c * (0.55 + 0.45 * step(0, 0.9, np.minimum(x, 12 - x)))[..., None]
            cells.append(shrink(np.concatenate([c, np.ones((*x.shape, 1))], -1)))
        rows.append(np.concatenate(cells, 1))
    save("Digits", np.concatenate(rows))


# ---- lettering ----

def fonts():
    """Capitals in four sizes, white with their shape in alpha. Fonts.json: for each, its height and every character's
    place and width. "Ink" is a big rubber stamp, unevenly inked."""
    letters = "".join(STROKES)
    info = {}
    for name, tall, weight, gap in (("Small", 7, 0.36, 1), ("Body", 9, 0.4, 1), ("Head", 15, 0.46, 2), ("Ink", 30, 0.55, 3)):
        cells = [glyph(ch, tall / (4 + 2 * weight), weight) for ch in letters]
        high = max(c.shape[0] for c in cells)
        px, places, at = np.zeros((high + 2, sum(c.shape[1] + 2 for c in cells))), [], 0
        for ch, c in zip(letters, cells):
            px[:c.shape[0], at:at + c.shape[1]] = c
            places.append({"c": ch, "x": at, "w": c.shape[1]})
            at += c.shape[1] + 2
        if name == "Ink":
            y, x = np.mgrid[0:px.shape[0], 0:px.shape[1]].astype(float)
            worn = flat(x, y, 0.05, 97) + 0.7 * flat(x, y, 0.16, 98)
            px = px * np.clip(1.0 - 1.1 * step(0.35, 0.8, worn), 0.05, 1) * (0.86 + 0.14 * step(-0.6, 0.2, worn))
        save("Font" + name, flood((1, 1, 1), px))
        info[name] = {"height": tall, "gap": gap, "space": round(tall * 0.42), "letters": places}
    with open(os.path.join(OUT, "Fonts.json"), "w") as f:
        json.dump({"fonts": [{"name": k, **v} for k, v in info.items()]}, f)


# ---- over the whole screen ----

def hurt():
    """Blood on your eyes: thrown in from the edges, clear in the middle."""
    w, h = 640, 360
    x, y = np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)
    rng = np.random.default_rng(101)
    drops = []
    for _ in range(46):
        a = rng.uniform(0, 2 * np.pi)
        c = np.array((np.cos(a), np.sin(a)))
        reach = min(330 / max(abs(c[0]), 1e-3), 188 / max(abs(c[1]), 1e-3))
        fat, long = rng.uniform(5, 17), rng.uniform(18, 88)
        for s in np.linspace(0, 1, 22):
            p = np.array((w / 2, h / 2)) + c * (reach - long * s)
            drops.append((p[0], p[1], fat * (1 - 0.82 * s) + (fat * 0.22 if s > 0.96 else 0)))
        for _ in range(4):
            p = np.array((w / 2, h / 2)) + c * (reach - long * rng.uniform(0.7, 1.45)) + rng.normal(size=2) * 13
            drops.append((*p, rng.uniform(1.2, 3.8)))
    px = wet(np.clip(blobs(x, y, drops), 0, 1.3), 0.16, slope=3.6)
    far = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    haze = flood((0.4, 0.0, 0.01), 0.75 * step(0.72, 1.4, far))
    save("Hurt", lay(haze, px))


def flatline():
    """Your heart has stopped: the dark closes in, and the veins in your eyes with it."""
    w, h = 640, 360
    x, y = np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)
    rng = np.random.default_rng(103)
    vein = np.zeros((h, w))

    def grow(p, a, thick, left):
        while left > 0 and thick > 0.35:
            q = p + np.array((np.cos(a), np.sin(a))) * 4
            x0, x1, y0, y1 = int(max(0, p[0] - 9)), int(min(w, p[0] + 10)), int(max(0, p[1] - 9)), int(min(h, p[1] + 10))
            if x1 > x0 and y1 > y0:
                for t in (0, 0.33, 0.66):
                    c = p + (q - p) * t
                    here = np.sqrt(np.clip(thick ** 2 - (x[y0:y1, x0:x1] - c[0]) ** 2 - (y[y0:y1, x0:x1] - c[1]) ** 2, 0, None))
                    vein[y0:y1, x0:x1] = np.maximum(vein[y0:y1, x0:x1], here)
            p, left = q, left - 4
            a += rng.normal() * 0.24
            thick *= 0.978
            if rng.random() < 0.09:
                grow(p.copy(), a + rng.choice((-1, 1)) * rng.uniform(0.4, 0.9), thick * 0.72, left * 0.7)
    for _ in range(30):
        a = rng.uniform(0, 2 * np.pi)
        c = np.array((np.cos(a), np.sin(a)))
        reach = min(324 / max(abs(c[0]), 1e-3), 184 / max(abs(c[1]), 1e-3))
        grow(np.array((w / 2, h / 2)) + c * reach, a + np.pi + rng.normal() * 0.3, rng.uniform(1.6, 3.6), rng.uniform(70, 165))
    far = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    dark = flood((0.02, 0.005, 0.015), 0.25 + 0.72 * step(0.42, 1.25, far))
    gy, gx = np.gradient(gaussian_filter(vein, 0.5))
    c = np.array((0.3, 0.02, 0.05)) * np.clip(1 + 0.9 * (gx + gy), 0.25, 2.4)[..., None]
    save("Flatline", lay(dark, np.concatenate([c, (step(0.1, 0.7, vein) * 0.9 * step(0.3, 0.75, far))[..., None]], -1)))


def crosshairs():
    """Every one you can choose, in the order Settings.cs has them: the pixels of each, and what colour."""
    bone, red = (242, 230, 199), (214, 40, 30)
    dot = [(0, 0)]
    both = lambda points: points + [(-x, y) for x, y in points]
    yield {p: bone for p in dot + both([(k, 0) for k in range(5, 11)]) + [(0, k) for k in range(5, 9)]}  # three posts
    yield {(x, y): bone for x in (-1, 0) for y in (-1, 0)}  # dot
    yield {p: bone for k in range(4, 9) for p in ((k, 0), (-k, 0), (0, k), (0, -k))}  # plus
    yield {p: bone for p in dot + [(round(7 * np.cos(a)), round(7 * np.sin(a))) for a in np.linspace(0, 2 * np.pi, 400)]}  # ring
    yield {p: bone for p in dot + both([(round(8 * np.cos(a)), round(8 * np.sin(a))) for a in np.linspace(-0.75, 0.75, 80)])}  # brackets
    yield {p: bone for p in both([(k, k + n) for k in range(6) for n in (0, 1)])}  # chevron
    heart = ["..###...###..", ".#...#.#...#.", "#.....#.....#", "#...........#", "#...........#", ".#.........#.", "..#.......#..", "...#.....#...", "....#...#....", ".....#.#.....", "......#......"]
    yield {(x - 6, y - 5): red for y, row in enumerate(heart) for x, c in enumerate(row) if c == "#"} | {(0, 0): bone}
    yield {p: bone for p in dot + both([p for k in range(4) for s in (-1, 1) for p in ((8, s * (8 - k)), (8 - k, s * 8))])}  # corners


def crosshair():
    """All of those; then the marks for a hit and a kill."""
    cells = []
    for points in crosshairs():
        cell = np.zeros((33, 33, 4))
        for x, y in points:
            for i, j in np.ndindex(3, 3):
                cell[15 + y + j, 15 + x + i] = (0.05, 0.03, 0.04, max(cell[15 + y + j, 15 + x + i, 3], 0.75 if 1 in (i, j) else 0.35))
        for (x, y), colour in points.items():
            cell[16 + y, 16 + x] = (*(c / 255 for c in colour), 1)
        cells.append(cell)
    for kind in range(2):
        x, y = grid(33, 33)
        a, b = (x + y - 33) / 1.414, (x - y) / 1.414
        cover = np.zeros_like(x)
        for u, v in ((a, b), (-a, b), (b, a), (-b, a)):
            cover = np.maximum(cover, step(0.4, -0.4, np.abs(v) - (1.3, 1.9)[kind] * np.clip((13.5 - u) / 6, 0, 1)) * (u > 6.5) * (u < 13.5))
        rim = np.clip(gaussian_filter(cover, 0.9 * S) * 2.6, 0, 0.75)
        cells.append(shrink(lay(flood((0.03, 0.02, 0.03), rim), flood(((0.98, 0.93, 0.82), (0.86, 0.06, 0.05))[kind], cover))))
    save("Crosshair", np.concatenate(cells, 1))


def faces():
    """The zombie's faces, cut round to fit behind the monitor's glass."""
    px = np.array(Image.open(os.path.join(OUT, "..", "Sprites", "Face.png")).convert("RGBA")) / 255
    y, x = np.mgrid[0:44, 0:px.shape[1]]
    px[..., 3] *= np.hypot(x % 44 - 21.5, y - 21.5) < 20.5
    save("Faces", px)


ALL = {"Faces": faces, "Tag": tags, "Toe": toe, "Card": card, "Clipboard": clipboard, "Strip": strip, "Slab": slab, "Logo": logo, "Syringe": syringe, "Vial": vial, "Digits": digits, "Fonts": fonts, "Hurt": hurt, "Flatline": flatline, "Crosshair": crosshair}
if __name__ == "__main__":
    for name in sys.argv[1:] or ALL:
        ALL[name]()
        print(name)
