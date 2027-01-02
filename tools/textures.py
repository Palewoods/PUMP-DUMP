"""Draws the world's textures into unity/Assets/Textures: python tools/textures.py [world office cut_outs fittings]

Surfaces are made believable at a size nobody will ever see them at, with bumps beside them (_n): the game's own big
pixels do the simplifying. They tile."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "unity", "Assets", "Textures")
BIG = 1024  # pixels to a picture of the world


def noise(size, cells, seed):
    """Smooth tiling noise, 0..1."""
    rng = np.random.default_rng(seed)
    grid = rng.random((cells, cells))
    t = np.arange(size) * cells / size
    i, f = t.astype(int), t % 1
    f = f * f * (3 - 2 * f)
    a, b = i % cells, (i + 1) % cells
    top = grid[a][:, a] * (1 - f) + grid[a][:, b] * f
    low = grid[b][:, a] * (1 - f) + grid[b][:, b] * f
    return top * (1 - f[:, None]) + low * f[:, None]


def cloud(size, cells, seed, octaves=3):
    total = sum(noise(size, cells * 2 ** k, seed + k) / 2 ** k for k in range(octaves))
    return total / sum(1 / 2 ** k for k in range(octaves))


def paint(light, hue, name, alpha=None, steps=24):
    """`light` 0..1 times `hue` (sRGB), in brightness steps."""
    light = np.round(np.clip(light, 0, 1.6) * steps) / steps
    rgb = np.clip(light[..., None] * np.array(hue), 0, 1)
    save(rgb, name, alpha)


def save(rgb, name, alpha=None):
    os.makedirs(OUT, exist_ok=True)
    px = (np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)
    if alpha is None:
        Image.fromarray(px, "RGB").save(os.path.join(OUT, name + ".png"))
    else:
        Image.fromarray(np.dstack([px, (np.clip(alpha, 0, 1) * 255 + 0.5).astype(np.uint8)]), "RGBA").save(os.path.join(OUT, name + ".png"))


def cell_shade(x, y, w, h, bright=1.22, dark=0.72, gap=0.34):
    """Lit top and left, shaded bottom and right, dark joints: for bricks, slabs, planks."""
    s = np.ones_like(x, dtype=float)
    s[(y == 1) | (x == 1)] = bright
    s[(y == h - 1) | (x == w - 1)] = dark
    s[(y == 0) | (x == 0)] = gap
    return s


def field(down, across, seed, octaves=4, size=BIG):
    """Tiling noise, 0..1, with its own number of cells each way: stretch it for grain and streaks."""
    total = 0
    y = x = np.arange(size) / size
    for k in range(octaves):
        rows, cols = down * 2 ** k, across * 2 ** k
        grid = np.random.default_rng(seed * 31 + k).random((rows, cols))
        i, f = (y * rows).astype(int), y * rows % 1
        j, g = (x * cols).astype(int), x * cols % 1
        f, g = (f * f * (3 - 2 * f))[:, None], g * g * (3 - 2 * g)
        row = lambda q: grid[q % rows][:, j % cols] * (1 - g) + grid[q % rows][:, (j + 1) % cols] * g
        total = total + (row(i) * (1 - f) + row(i + 1) * f) / 2 ** k
    return total / sum(0.5 ** k for k in range(octaves))


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lay(rgb, colour, amount):
    a = np.clip(amount, 0, 1)[..., None]
    return rgb * (1 - a) + np.asarray(colour) * a


def believable(name, rgb, high):
    """The picture, and a normal map beside it from `high`, in texture pixels."""
    save(rgb, name)
    across, down = np.roll(high, -1, 1) - np.roll(high, 1, 1), np.roll(high, -1, 0) - np.roll(high, 1, 0)
    n = np.stack([-across / 2, down / 2, np.ones_like(high)], -1)
    save(n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5, name + "_n")


def cells(u, v, wide, tall, shift, seed):
    """Blocks laid in rows: (how far in from the edge, a random number for each block, another)."""
    row = np.floor(v / tall).astype(int)
    along = (u + row * shift) % 256
    col = np.floor(along / wide).astype(int)
    a, b = along % wide, v % tall
    rng = np.random.default_rng(seed)
    one, two = rng.random((2, 4096))
    which = (row * 61 + col) % 4096
    return np.minimum(np.minimum(a, wide - a), np.minimum(b, tall - b)), one[which], two[which]


def strokes(rgb, high, count, long, lean, colours, seed, rise=1.0):
    """Thousands of blades or hairs over a picture, each dark at the root and light at the tip."""
    rng = np.random.default_rng(seed)
    x, y, a = rng.random(count) * BIG, rng.random(count) * BIG, rng.normal(0, lean, count)
    size, tint = rng.uniform(0.5, 1, count) * long, np.asarray(colours)[rng.integers(len(colours), size=count)] * rng.uniform(0.6, 1.25, (count, 1))
    for k in range(long):
        on = k < size
        j, i = (x[on] + np.sin(a[on]) * k).astype(int) % BIG, (y[on] - np.cos(a[on]) * k).astype(int) % BIG
        t = k / size[on]
        rgb[i, j] = tint[on] * (0.35 + 0.75 * t)[:, None]
        high[i, j] = rise * t


def world():
    """What the levels are built of: 256 units to a picture, sRGB, worn as if it had all stood outside for years."""
    y, x = np.mgrid[0:BIG, 0:BIG]
    u, v = x * 256 / BIG, y * 256 / BIG
    speck = np.random.default_rng(0).random((BIG, BIG))
    grit = field(256, 256, 1, 2)
    big, mid = field(3, 3, 2, 5), field(14, 14, 3, 4)
    runs = field(2, 40, 4, 4)
    flat = lambda colour, light: np.asarray(colour) * light[..., None]
    lines = lambda cells_, seed, thin: np.clip(1 - np.abs(field(cells_, cells_, seed, 5) - 0.5) * thin, 0, 1)

    edge, one, two = cells(u, v, 256 / 24, 4, 256 / 48, 11)
    edge = edge + 0.35 * (mid - 0.5)
    joint = 1 - step(0.22, 0.5, edge)
    rgb = flat((0.43, 0.24, 0.18), 0.62 + 0.45 * one + 0.3 * (grit - 0.5) + 0.35 * (mid - 0.5))
    rgb = lay(rgb, (0.2, 0.15, 0.14), 0.75 * (two > 0.86))  # burnt ones
    rgb = lay(rgb, np.array((0.4, 0.37, 0.33)), joint * 0.9) * (1 - 0.35 * joint * (1 - mid))[..., None]
    rgb = lay(rgb, (0.55, 0.52, 0.47), 0.4 * step(0.58, 0.72, runs) * step(0.5, 0.65, big))  # salts
    rgb = lay(rgb, (0.1, 0.09, 0.08), 0.5 * step(0.5, 0.75, big))
    believable("Brick", rgb, 5 * (1 - joint) + 1.6 * grit + 1.5 * one)

    edge, one, two = cells(u, v, 64, 64, 0, 12)
    joint = 1 - step(0.3, 1.1, edge + 0.9 * (mid - 0.5))
    crack = lines(3, 13, 75) * step(0.5, 0.56, big)
    rgb = flat((0.47, 0.44, 0.4), 0.7 + 0.16 * one + 0.35 * (mid - 0.5) + 0.35 * (grit - 0.5) + 0.3 * (big - 0.5))
    rgb = lay(rgb, (0.2, 0.18, 0.15), 0.45 * step(0.52, 0.7, field(6, 6, 14)))
    rgb = lay(rgb, (0.3, 0.29, 0.27), (speck > 0.996) * 0.8)
    rgb = lay(rgb, (0.12, 0.13, 0.08), np.maximum(joint, 0.85 * crack))
    believable("Paving", rgb, 5 * (1 - joint) - 3 * crack + 1.3 * grit + 1.5 * mid)

    stones = field(330, 330, 15, 1)
    rgb = flat((0.25, 0.245, 0.24), 0.62 + 0.75 * (stones - 0.35) + 0.45 * (big - 0.5) + 0.25 * (mid - 0.5))
    rgb = lay(rgb, (0.42, 0.41, 0.38), 0.55 * step(0.76, 0.86, stones))
    rgb = lay(rgb, (0.12, 0.115, 0.115), 0.6 * step(0.6, 0.66, field(4, 4, 16)))  # patched
    crack = lines(3, 17, 60) * step(0.44, 0.55, field(3, 3, 18))
    rgb = lay(rgb, (0.05, 0.048, 0.048), 0.95 * crack)
    believable("Asphalt", rgb, 3.2 * stones - 4 * crack + 2 * big)

    edge, one, _ = cells(u, v, 128, 64, 0, 19)
    joint = 1 - step(0.1, 0.45, edge)
    pits = step(0.72, 0.78, field(70, 70, 20, 2))
    rgb = flat((0.46, 0.44, 0.41), 0.74 + 0.1 * one + 0.45 * (big - 0.5) + 0.25 * (mid - 0.5) + 0.2 * (grit - 0.5))
    rgb = lay(rgb, (0.2, 0.18, 0.16), 0.3 * step(0.5, 0.72, runs) * step(0.42, 0.62, big))
    bolts = np.hypot((u % 128) - 64 + 48 * np.sign((u % 128) - 64) * -1, (v % 32) - 16)
    rgb = lay(rgb, (0.13, 0.11, 0.1), np.maximum(0.6 * joint, 0.8 * np.maximum(pits * 0.7, 1 - step(1.1, 1.5, bolts))))
    crack = lines(2, 21, 90) * step(0.55, 0.62, field(3, 3, 22))
    rgb = lay(rgb, (0.12, 0.11, 0.1), 0.8 * crack)
    believable("Concrete", rgb, 1.2 * grit - 2.5 * pits - 2 * joint - 2.5 * crack - 4 * (1 - step(1.0, 1.6, bolts)) + 2 * mid)

    laps = 1 - step(0.1, 0.9, np.minimum(u % 64, 64 - u % 64) + 0.5 * (mid - 0.5))
    rgb = flat((0.2, 0.195, 0.195), 0.6 + 0.9 * (speck - 0.4) * 0.5 + 0.5 * (big - 0.5) + 0.3 * mid)
    rgb = lay(rgb, (0.34, 0.33, 0.29), 0.35 * step(0.55, 0.7, field(5, 5, 23)))
    rgb = lay(rgb, (0.07, 0.068, 0.068), 0.7 * laps)
    believable("Roof", rgb, 1.5 * speck + 3 * laps + 2 * big)

    row = np.floor(v / (256 / 24)).astype(int)
    edge, one, two = cells(u, v, 128, 256 / 24, 53, 24)
    grain = field(420, 5, 25, 3) * 0.6 + field(110, 3, 26, 3) * 0.4
    rgb = flat((0.44, 0.35, 0.27), 0.4 + 0.85 * grain + 0.32 * (one - 0.5))
    rgb = lay(rgb, flat((0.42, 0.4, 0.37), 0.5 + 0.8 * grain), 0.2 + 0.5 * two + 0.5 * (big - 0.5))  # gone grey
    split = step(0.71, 0.77, field(190, 4, 27, 2))
    gap = 1 - step(0.15, 0.45, edge)
    rgb = lay(rgb, (0.08, 0.06, 0.05), np.maximum(0.85 * split, gap))
    along = (u + row * 53) % 128
    nail = np.hypot(np.minimum(along, 128 - along) - 3, np.abs(v % (256 / 24) - 128 / 24) - 2.6)
    rgb = lay(rgb, (0.17, 0.1, 0.07), 0.9 * (1 - step(0.3, 0.55, nail)) + 0.4 * (1 - step(0.4, 1.6, nail)))
    believable("Planks", rgb, 4 * (1 - gap) + 2.2 * grain - 3 * split + one)

    edge, one, _ = cells(u, v, 64, 64, 0, 28)
    gap = 1 - step(0.15, 0.6, edge)
    a, b = np.minimum(u % 64, 64 - u % 64), np.minimum(v % 64, 64 - v % 64)
    along = np.where(a < b, v, u) % 8 - 4
    rivet = 1 - step(0.7, 1.1, np.hypot(np.minimum(a, b) - 3.2, along))
    rot = step(0.58, 0.72, 0.55 * big + 0.45 * mid + 0.12 * np.exp(-edge / 3) + 0.1 * (runs - 0.5))
    rgb = flat((0.33, 0.32, 0.31), 0.7 + 0.15 * one + 0.3 * (mid - 0.5) + 0.12 * (field(4, 300, 29, 2) - 0.5))
    rgb = lay(rgb, flat((0.33, 0.18, 0.11), 0.45 + 0.8 * grit), rot)
    rgb = lay(rgb * (1 + 0.25 * rivet[..., None]), (0.05, 0.045, 0.04), gap)
    believable("Plates", rgb, 3 * (1 - gap) + 3.5 * rivet + 1.8 * rot * grit)

    # A ship: big plates welded edge to edge, painted again and again over the rust, and the sea getting under it.
    edge, one, _ = cells(u, v, 256, 128, 96, 61)
    weld = np.exp(-(edge / 0.9) ** 2)
    dent = field(5, 4, 62, 3)
    under = v % 128  # rust starts at a seam and runs down the plate below it
    weep = step(0.5, 0.78, field(2, 60, 63, 3)) * np.exp(-under / 44) * step(0.35, 0.6, field(4, 9, 64, 3))
    chip = step(0.61, 0.66, 0.5 * field(16, 22, 65, 5) + 0.42 * big + 0.1 * np.exp(-edge / 7))
    rust = flat((0.36, 0.19, 0.11), 0.45 + 0.8 * grit)
    for name, colour, how in (("Hull", (0.115, 0.13, 0.15), 1.0), ("Cabin", (0.6, 0.59, 0.53), 0.55)):
        rgb = flat(colour, 0.78 + 0.14 * one + 0.34 * (dent - 0.5) + 0.2 * (mid - 0.5) + 0.12 * (field(3, 90, 66, 3) - 0.5))
        rgb = lay(rgb, np.asarray(colour) * 0.6 + np.asarray((0.05, 0.035, 0.02)), 0.5 * weld + 0.25 * step(0.5, 0.8, runs))
        rgb = lay(rgb, flat((0.42, 0.23, 0.13), 0.7 + 0.5 * mid), 0.75 * how * weep)
        rgb = lay(rgb, rust, how * chip * (1 if how == 1 else step(0.45, 0.6, big)))
        believable(name, rgb, 2.6 * weld + 9 * dent - 1.6 * chip + 0.8 * chip * grit)

    # Her deck: green paint full of sand, walked through to the red and then to the steel.
    edge, one, _ = cells(u, v, 128, 128, 0, 67)
    weld = np.exp(-(edge / 1.0) ** 2)
    trod = 0.6 * field(3, 3, 68, 5) + 0.4 * field(14, 14, 69, 3)
    sand = field(230, 230, 70, 2)
    rgb = flat((0.2, 0.25, 0.215), 0.62 + 0.12 * one + 0.4 * sand + 0.3 * (mid - 0.5))
    rgb = lay(rgb, flat((0.34, 0.17, 0.12), 0.6 + 0.6 * sand), 0.85 * step(0.56, 0.62, trod))
    rgb = lay(rgb, flat((0.3, 0.29, 0.28), 0.6 + 0.6 * grit), 0.8 * step(0.63, 0.7, trod))
    rgb = lay(rgb, (0.09, 0.075, 0.06), 0.55 * weld + 0.4 * step(0.6, 0.8, field(6, 6, 71, 4)))
    believable("Deck", rgb, 2.4 * weld + 2.2 * sand * (1 - step(0.55, 0.66, trod)) - 1.5 * step(0.53, 0.58, trod))

    # Underground: cream tiles in a running bond, two green courses in every 64, and seventy years of brake dust.
    edge, one, two = cells(u, v, 16, 8, 8, 81)
    joint = 1 - step(0.25, 0.6, edge)
    course = np.floor(v / 8).astype(int) % 8
    glaze = np.where((course < 2)[..., None], (0.1, 0.24, 0.19), (0.72, 0.69, 0.58))
    lost = (two > 0.985) & (one > 0.2)
    craze = lines(9, 82, 70) * step(0.5, 0.62, field(5, 5, 83))
    rgb = glaze * (0.72 + 0.16 * one + 0.2 * (mid - 0.5))[..., None]
    rgb = lay(rgb, (0.24, 0.2, 0.15), 0.5 * craze + 0.55 * step(0.5, 0.8, runs) * step(0.42, 0.65, big))
    rgb = lay(rgb, (0.13, 0.11, 0.09), np.maximum(0.85 * joint, 0.8 * step(0.62, 0.75, 0.6 * big + 0.4 * mid)))
    rgb = lay(rgb, flat((0.4, 0.36, 0.3), 0.6 + 0.5 * grit), 1.0 * lost)
    believable("Tiles", rgb, 3 * (1 - joint) * (1 - lost) + 0.7 * one - 0.8 * craze + lost * grit)

    # Head office: marble laid two colours about, with veins that stop at the joints because each slab is its own.
    edge, one, two = cells(u, v, 64, 64, 0, 84)
    black = (np.floor(u / 64) + np.floor(v / 64)) % 2 > 0
    shift = (one * 7).astype(int)
    veins = [np.maximum(lines(3, 85 + k, 26) ** 2, 0.6 * lines(7, 95 + k, 40) ** 2) for k in range(2)]
    vein = np.where(shift % 2 == 0, veins[0], veins[1].T)
    rgb = np.where(black[..., None], np.array((0.13, 0.15, 0.14)), np.array((0.7, 0.67, 0.6))) * (0.85 + 0.18 * two + 0.18 * (field(6, 6, 87) - 0.5))[..., None]
    rgb = lay(rgb, np.where(black[..., None], np.array((0.5, 0.5, 0.45)), np.array((0.36, 0.33, 0.29))), 0.6 * vein)
    joint = 1 - step(0.12, 0.4, edge)
    rgb = lay(rgb, (0.09, 0.08, 0.07), 0.9 * joint + 0.22 * step(0.55, 0.75, big))
    believable("Marble", rgb, 1.6 * (1 - joint))

    # Its walls: one pale stone in big slabs, half a slab along each course, streaked where the rain or the cleaner ran.
    edge, one, two = cells(u, v, 128, 64, 64, 89)
    vein = np.where((one * 7).astype(int) % 2 == 0, np.maximum(lines(3, 90, 24) ** 2, 0.6 * lines(6, 91, 36) ** 2), np.maximum(lines(2, 92, 24) ** 2, 0.5 * lines(7, 93, 40) ** 2))
    rgb = flat((0.5, 0.47, 0.41), 0.82 + 0.14 * two + 0.3 * (field(5, 5, 94) - 0.5) + 0.12 * (grit - 0.5))
    rgb = lay(rgb, (0.25, 0.22, 0.2), 0.55 * vein)
    joint = 1 - step(0.12, 0.45, edge)
    rgb = lay(rgb, (0.12, 0.1, 0.085), np.clip(0.9 * joint + 0.5 * step(0.52, 0.8, runs) * step(0.4, 0.65, big), 0, 1))
    believable("Slabs", rgb, 1.8 * (1 - joint))

    # The theatre's carpet: a red one, woven with a diamond every 32, and bald where everybody walks.
    knot = 0.5 + 0.5 * np.sin(u * math.tau / 0.75) * np.sin(v * math.tau / 0.75)
    a, b = np.abs((u + v) % 32 - 16), np.abs((u - v) % 32 - 16)
    diamond = np.minimum(a, b)
    rgb = flat((0.36, 0.05, 0.05), 0.55 + 0.35 * knot + 0.4 * (mid - 0.5))
    rgb = lay(rgb, flat((0.5, 0.34, 0.12), 0.5 + 0.5 * knot), 0.8 * (1 - step(0.8, 1.4, diamond)))
    rgb = lay(rgb, flat((0.08, 0.1, 0.09), 0.6 + 0.6 * knot), 0.85 * (1 - step(2.6, 3.2, np.maximum(16 - a, 16 - b))))
    rgb = lay(rgb, flat((0.24, 0.17, 0.12), 0.6 + 0.5 * knot), 0.55 * step(0.52, 0.68, big))
    rgb = lay(rgb, (0.06, 0.03, 0.025), 0.6 * step(0.66, 0.72, field(4, 4, 88)))
    believable("Carpet", rgb, 1.2 * knot + 1.5 * mid)

    rgb = flat((0.17, 0.14, 0.1), 0.5 + 0.8 * mid)
    high = np.zeros((BIG, BIG))
    thin = [(0.27, 0.38, 0.15), (0.21, 0.34, 0.13), (0.31, 0.41, 0.18), (0.18, 0.3, 0.12), (0.24, 0.36, 0.14), (0.42, 0.4, 0.23)]
    strokes(rgb, high, 60000, 14, 1.1, [(0.36, 0.3, 0.19), (0.27, 0.24, 0.14), (0.2, 0.2, 0.1)], 30, 2)  # dead thatch first
    strokes(rgb, high, 95000, 20, 0.7, thin, 31, 4)
    rgb = rgb * (0.95 + 0.6 * big)[..., None]
    rgb = lay(rgb, flat((0.3, 0.25, 0.17), 0.5 + 0.8 * grit), 0.4 * step(0.66, 0.76, field(5, 5, 32)))  # worn through
    believable("Grass", rgb, high)

    # A path through pines: trodden earth, needles, and stones coming up through it.
    clods, stones = field(40, 40, 33), step(0.7, 0.78, field(26, 26, 34, 2))
    rgb = flat((0.2, 0.15, 0.105), 0.55 + 0.5 * mid + 0.3 * clods)
    high = 5 * clods + 3 * mid
    strokes(rgb, high, 26000, 11, 0.7, [(0.36, 0.24, 0.13), (0.28, 0.17, 0.09), (0.16, 0.11, 0.07)], 35, 2)
    rgb = lay(rgb, flat((0.3, 0.29, 0.26), 0.7 + 0.5 * grit), 0.8 * stones)
    believable("Dirt", rgb, high + 4 * stones)

    bars = np.maximum(1 - step(1.1, 1.4, np.abs(u % 16 - 8)), 1 - step(0.6, 0.9, np.abs(v % 8 - 4)))
    rgb = lay(flat((0.3, 0.29, 0.28), 0.65 + 0.6 * (mid - 0.3)), (0.3, 0.17, 0.1), 0.8 * step(0.5, 0.65, big * 0.5 + mid * 0.5))
    believable("Grating", rgb * (0.08 + 0.92 * bars)[..., None], 5 * bars)

    # Corrugated iron: sheets lapped sideways every 64 and downwards every 128, painted once.
    wave = np.sin(u / 16 * math.tau)
    sheet = np.floor(u / 64) + 4 * np.floor(v / 128)
    tone = np.random.default_rng(36).random(64)[sheet.astype(int) % 64]
    lap = np.maximum(1 - step(0.2, 1.2, u % 64), 1 - step(0.3, 1.6, v % 128))
    rot = step(0.68, 0.8, 0.5 * big + 0.35 * runs + 0.25 * mid + 0.12 * np.exp(-(v % 128) / 9) + 0.06 * (1 - wave))
    rgb = flat((0.31, 0.35, 0.33), 0.66 + 0.16 * tone + 0.1 * wave + 0.25 * (mid - 0.5) + 0.12 * (runs - 0.5))
    rgb = lay(rgb, flat((0.33, 0.17, 0.1), 0.4 + 0.5 * grit + 0.3 * mid + 0.12 * wave), 0.92 * rot)
    rgb = lay(rgb, (0.12, 0.1, 0.09), 0.6 * lap + 0.35 * step(0.55, 0.75, runs) * step(0.45, 0.6, big))
    screw = np.hypot((u % 32) - 4, np.minimum((v % 64) - 6, 58))
    rgb = lay(rgb, (0.1, 0.075, 0.06), 0.85 * (1 - step(0.5, 0.95, screw)))
    believable("Corrugated", rgb, 13 * wave + 2.5 * lap + 2 * (1 - step(0.5, 0.95, screw)) + rot * grit)

    # Ballast: broken stone, each piece its own facets.
    n = 92
    rng = np.random.default_rng(37)
    jitter, shade, lean = rng.random((n, n, 2)) * 0.98, rng.random((n, n)), rng.normal(0, 1, (n, n, 2))
    gy, gx = y * n / BIG, x * n / BIG
    near, next_, who = np.full(x.shape, 9.0), np.full(x.shape, 9.0), np.zeros((*x.shape, 2), int)
    slope = np.zeros(x.shape)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = np.floor(gy).astype(int) + di, np.floor(gx).astype(int) + dj
            q = jitter[i % n, j % n]
            dy, dx = gy - i - q[..., 0], gx - j - q[..., 1]
            d = np.hypot(dy, dx) + 0.3 * lean[i % n, j % n, 0] * 0.5
            closer = d < near
            next_ = np.where(closer, near, np.minimum(next_, d))
            who[closer] = np.stack([i % n, j % n], -1)[closer]
            slope = np.where(closer, dy * lean[i % n, j % n, 0] + dx * lean[i % n, j % n, 1], slope)
            near = np.where(closer, d, near)
    rim, kind = step(0.02, 0.2, next_ - near), shade[who[..., 0], who[..., 1]]
    rgb = flat((0.4, 0.38, 0.35), (0.55 + 0.65 * kind + 0.3 * (grit - 0.5) + 0.25 * slope) * (0.25 + 0.75 * rim) + 0.25 * (big - 0.5))
    rgb = lay(rgb, flat((0.26, 0.16, 0.1), 0.6 + 0.6 * kind), 0.55 * step(0.45, 0.7, big) * rim)  # brake dust
    believable("Ballast", rgb, 6 * rim * (0.6 + 0.6 * kind) + 5 * slope * rim)


def office():
    """What a head office was done up in, in 1971, and hasn't been since."""
    y, x = np.mgrid[0:BIG, 0:BIG]
    u, v = x * 256 / BIG, y * 256 / BIG
    grit = field(256, 256, 1, 2)
    big, mid = field(3, 3, 2, 5), field(14, 14, 3, 4)
    runs = field(2, 40, 4, 4)
    flat = lambda colour, light: np.asarray(colour) * light[..., None]
    lines = lambda cells_, seed, thin: np.clip(1 - np.abs(field(cells_, cells_, seed, 5) - 0.5) * thin, 0, 1)

    # Woodchip under twelve coats of cream, and fifty years of everybody's cigarettes.
    chips = step(0.6, 0.72, field(110, 110, 101, 2))
    rgb = flat((0.63, 0.57, 0.43), 0.84 + 0.1 * chips + 0.12 * (mid - 0.5) + 0.22 * (big - 0.5))
    rgb = lay(rgb, (0.42, 0.32, 0.18), 0.4 * step(0.55, 0.8, runs) * step(0.4, 0.7, big))
    believable("Wall", rgb, 2.6 * chips + 0.5 * grit)

    # A hung ceiling: tiles in a metal grid, full of holes, and stained where something's leaking upstairs.
    edge, one, two = cells(u, v, 64, 64, 0, 102)
    bar = 1 - step(1.3, 1.8, edge)
    hole = step(0.74, 0.8, field(150, 150, 103, 1)) * (1 - bar)
    rgb = flat((0.66, 0.64, 0.57), 0.86 + 0.12 * one + 0.08 * (mid - 0.5))
    rgb = lay(rgb, (0.2, 0.18, 0.15), 0.75 * hole)
    ring = np.exp(-((field(4, 4, 104, 3) - 0.6) / 0.02) ** 2) + 0.35 * step(0.6, 0.66, field(4, 4, 104, 3))
    rgb = lay(rgb, (0.4, 0.27, 0.12), 0.6 * ring * (two > 0.45) * (1 - bar))
    rgb = lay(rgb, (0.5, 0.49, 0.45), bar)
    believable("Ceiling", rgb, 3 * bar - 2.5 * hole)

    # Veneer: walnut in upright panels, a dark groove between each.
    edge, one, two = cells(u, v, 32, 256, 0, 105)
    grain = 0.6 * field(3, 90, 106, 4) + 0.4 * field(6, 30, 107, 3)
    groove = 1 - step(0.4, 1.1, np.minimum(u % 32, 32 - u % 32))
    rgb = flat((0.34, 0.19, 0.095), 0.62 + 0.34 * one + 0.75 * (grain - 0.4))
    rgb = lay(rgb, (0.05, 0.03, 0.02), 0.9 * groove)
    believable("Veneer", rgb, 1.2 * grain - 3 * groove)

    # Office carpet: tiles laid every other one sideways, mustard and brown, flattened down the middle.
    edge, one, two = cells(u, v, 64, 64, 0, 108)
    turn = (np.floor(u / 64) + np.floor(v / 64)) % 2 > 0
    rib = 0.5 + 0.5 * np.sin(np.where(turn, u, v) * math.tau / 2)
    rgb = np.where(turn[..., None], np.array((0.36, 0.27, 0.11)), np.array((0.29, 0.2, 0.1))) * (0.62 + 0.34 * rib + 0.16 * one + 0.4 * (mid - 0.5))[..., None]
    rgb = lay(rgb, (0.1, 0.075, 0.05), 0.55 * step(0.6, 0.74, big) + 0.5 * (1 - step(0.2, 0.6, edge)))
    believable("Weave", rgb, 1.6 * rib + 1.2 * grit)

    # White, and nothing else: for a corridor nobody's meant to be able to tell from the next one.
    edge, one, _ = cells(u, v, 128, 256, 0, 109)
    rgb = flat((0.8, 0.8, 0.77), 0.95 + 0.05 * (big - 0.5) + 0.03 * (grit - 0.5))
    rgb = lay(rgb, (0.55, 0.55, 0.52), 0.6 * (1 - step(0.15, 0.5, edge)))
    believable("White", rgb, 0.6 * step(0.15, 0.5, edge))

    # A hospital's floor: squares of green and cream lino, polished every night down the middle by somebody who hates it.
    edge, one, two = cells(u, v, 32, 32, 0, 110)
    turn = (np.floor(u / 32) + np.floor(v / 32)) % 2 > 0
    swirl = step(0.52, 0.7, field(40, 22, 111, 3))
    rgb = np.where(turn[..., None], np.array((0.74, 0.73, 0.66)), np.array((0.38, 0.45, 0.41))) * (0.86 + 0.14 * one + 0.1 * (mid - 0.5))[..., None]
    rgb = lay(rgb, np.where(turn[..., None], np.array((0.6, 0.6, 0.53)), np.array((0.48, 0.55, 0.5))), 0.5 * swirl)
    scuff = lines(8, 112, 60) * step(0.5, 0.66, field(6, 6, 113))
    rgb = lay(rgb, (0.13, 0.13, 0.11), np.maximum(0.6 * (1 - step(0.2, 0.7, edge)), 0.45 * scuff))
    rgb = lay(rgb, (0.24, 0.2, 0.12), 0.35 * step(0.62, 0.78, big))
    believable("Lino", rgb, 1.2 * step(0.1, 0.7, edge) + 0.3 * one)

    # And its walls, as high as anything might splash: glazed tiles, mint, each fired on a different day.
    edge, one, two = cells(u, v, 32, 16, 16, 114)
    joint = 1 - step(0.2, 0.6, edge)
    craze = lines(10, 115, 70) * step(0.52, 0.64, field(5, 5, 116))
    lost = (two > 0.975) & (one > 0.3)
    rgb = flat((0.49, 0.61, 0.55), 0.84 + 0.22 * one + 0.1 * (mid - 0.5))
    rgb = lay(rgb, (0.7, 0.77, 0.72), 0.35 * step(0.6, 0.95, one) * step(0.3, 0.7, edge / 4))
    rgb = lay(rgb, (0.16, 0.22, 0.17), np.maximum(0.45 * craze, 0.8 * joint))
    rgb = lay(rgb, (0.35, 0.25, 0.14), 0.4 * step(0.6, 0.82, runs) * step(0.45, 0.68, big))
    rgb = lay(rgb, flat((0.6, 0.57, 0.5), 0.6 + 0.5 * grit), 1.0 * lost)
    believable("Mint", rgb, 3 * (1 - joint) * (1 - lost) + 0.8 * one - 0.7 * craze + lost * grit)

    # Above that, plaster: cream, rolled on over the last colour, which was cream.
    rgb = flat((0.84, 0.82, 0.76), 0.94 + 0.1 * (mid - 0.5) + 0.12 * (big - 0.5))
    crack = lines(7, 117, 90) * step(0.56, 0.68, field(4, 4, 118))
    bare = step(0.7, 0.73, 0.55 * big + 0.45 * mid)
    rgb = lay(rgb, (0.56, 0.5, 0.38), 0.2 * step(0.58, 0.85, runs) * step(0.45, 0.7, big))
    rgb = lay(rgb, (0.4, 0.5, 0.43), 0.85 * bare)
    rgb = lay(rgb, (0.2, 0.18, 0.14), 0.7 * crack)
    believable("Plaster", rgb, 1.2 * (1 - bare) - 1.6 * crack + 0.5 * grit)


def cut_outs():
    """Pictures with holes in, for things made of leaves. Roots at the bottom."""
    big = 4  # drawn this many times over, then shrunk
    def finish(img, name):
        # The clear parts keep the colour of what's beside them, or every leaf gets a dark rim.
        img = np.asarray(img.resize((img.width // big, img.height // big), Image.LANCZOS)).astype(float) / 255
        a = img[..., 3]
        body = img[..., :3][a > 0.6].mean(0)
        save(np.where(a[..., None] > 0.35, img[..., :3], body), name, step(0.3, 0.55, a))
    rng = np.random.default_rng(40)
    tint = lambda c, low=0.65, high=1.3: tuple(int(q) for q in np.clip(np.array(c) * rng.uniform(low, high), 0, 255)) + (255,)

    # A spray of fir: a stalk, side shoots getting shorter to the tip, and needles down both sides of all of them.
    size = 256 * big
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def shoot(x, y, angle, long, wide, needle):
        steps = int(long / (1.5 * big))
        for k in range(steps):
            t = k / steps
            bend = angle
            px, py = x + math.sin(bend) * long * t, y - math.cos(bend) * long * t
            for s in (-1, 1):
                a = bend + s * rng.uniform(0.7, 1.15)
                far = needle * (1 - 0.45 * t) * rng.uniform(0.7, 1.15)
                draw.line((px, py, px + math.sin(a) * far, py - math.cos(a) * far), fill=tint((66, 84, 56) if rng.random() > 0.07 else (108, 84, 52)), width=int(1.5 * big))
        draw.line((x, y, x + math.sin(angle) * long, y - math.cos(angle) * long), fill=(70, 54, 40, 255), width=wide)
    for k in range(11):
        t = k / 11
        for s in (-1, 1):
            shoot(size / 2, size * (0.99 - 0.8 * t) + rng.uniform(-8, 8), s * rng.uniform(0.75, 1.0), size * 0.6 * (1 - t) ** 0.75 * rng.uniform(0.78, 1), 2 * big, 11 * big)
    shoot(size / 2, size, 0, size * 0.96, 3 * big, 12 * big)
    finish(img, "Sprig")

    # A handful of hedge.
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for _ in range(420):
        a, r = rng.uniform(0, math.tau), size * 0.44 * rng.random() ** 0.6
        cx, cy, turn, long = size / 2 + math.cos(a) * r, size / 2 + math.sin(a) * r, rng.uniform(0, math.tau), size * rng.uniform(0.035, 0.06)
        leaf = [(cx + math.cos(turn) * p * long - math.sin(turn) * q * long, cy + math.sin(turn) * p * long + math.cos(turn) * q * long) for p, q in ((-1, 0), (-0.3, 0.42), (0.5, 0.3), (1, 0), (0.5, -0.3), (-0.3, -0.42))]
        shade = tint((62, 80, 42), 0.45, 1.4)
        draw.polygon(leaf, fill=shade)
        draw.line((leaf[0], leaf[3]), fill=tuple(int(q * 0.7) for q in shade[:3]) + (255,), width=big)
    finish(img, "Hedge")

    # A tuft of long grass.
    img = Image.new("RGBA", (size, size // 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for _ in range(150):
        x, lean, tall = size * rng.normal(0.5, 0.16), rng.normal(0, 0.55), size * 0.49 * rng.uniform(0.35, 1)
        shade = tint([(70, 96, 41), (54, 82, 33), (103, 100, 57)][rng.integers(3)])
        pts = [(x + lean * tall * t * t, size / 2 - tall * t * (1 - 0.15 * abs(lean) * t)) for t in (0, 0.35, 0.7, 1)]
        for k in range(3):
            draw.line((pts[k], pts[k + 1]), fill=shade, width=int((4 - k) * big * 0.7))
    finish(img, "Tuft")


def fittings():
    """Things stuck on walls: windows, doors, signs."""
    y, x = np.mgrid[0:64, 0:44]
    frame = (x < 3) | (x > 40) | (y < 3) | (y > 58) | (np.abs(x - 21.5) < 1.5) | (np.abs(y - 30) < 1.5)
    sill = y > 59
    wear = np.random.default_rng(1).normal(1, 0.03, x.shape)
    for name, glass in (("WindowDark", np.stack([0.05 + 0.05 * ((x + y) % 40 < 8), 0.07 + 0.06 * ((x + y) % 40 < 8), 0.12 + 0.08 * ((x + y) % 40 < 8)], -1)),
                        ("WindowLit", np.stack([1.0 - 0.18 * (y / 64), 0.72 - 0.28 * (y / 64), 0.34 - 0.2 * (y / 64)], -1))):
        px = np.where(frame[..., None], np.array((0.27, 0.22, 0.19)) * wear[..., None], glass)
        if name == "WindowLit":  # curtains
            px[(np.abs(x - 21.5) > 13) & ~frame] *= (0.62, 0.45, 0.4)
        px[sill] = np.array((0.42, 0.38, 0.35))
        save(px, name)
    y, x = np.mgrid[0:96, 0:52]
    light = 0.8 + 0.1 * wear.mean() * np.ones(x.shape)
    light[(x < 4) | (x > 47) | (y < 4)] = 0.5
    for y0 in (10, 52):
        inner = (x > 9) & (x < 42) & (y > y0) & (y < y0 + 36)
        light[inner] = 0.62
        light[inner & ((y == y0 + 1) | (x == 10))] = 0.36
        light[inner & ((y == y0 + 35) | (x == 41))] = 1.05
    px = light[..., None] * np.array((0.42, 0.22, 0.16))
    px[(np.hypot(x - 43, y - 50) < 2.2)] = (0.8, 0.62, 0.25)
    save(px, "Door")
    y, x = np.mgrid[0:96, 0:128]
    light = np.where(y % 8 < 2, 0.45, np.where(y % 8 == 2, 1.1, 0.8))
    save(light[..., None] * np.array((0.36, 0.33, 0.32)), "Shutter")

    font = os.path.join(ROOT, "unity", "Assets", "Fonts", "FiraMono-Medium.ttf")

    def sign(name, size, back, lines, edge):
        img = Image.new("RGB", size, back)
        draw = ImageDraw.Draw(img)
        draw.fontmode = "1"
        draw.rectangle((2, 2, size[0] - 3, size[1] - 3), outline=edge)
        for text, height, at, colour in lines:
            f = ImageFont.truetype(font, height)
            w = draw.textlength(text, font=f)
            draw.text((at[0] - w / 2, at[1]), text, font=f, fill=colour)
        return img, draw, name
    img, draw, _ = sign("Billboard", (300, 95), (104, 22, 18), [("LIFELINE", 44, (190, 4), (240, 214, 150)), ("CARDIAC CARE", 22, (190, 50), (226, 148, 88)), ("you only get one", 13, (190, 76), (170, 96, 70))], (190, 90, 60))
    for dx, dy, r in ((34, 32, 17), (62, 32, 17)):
        draw.ellipse((dx - r, dy - r, dx + r, dy + r), fill=(214, 40, 34))
    draw.polygon([(18, 40), (78, 40), (48, 80)], fill=(214, 40, 34))
    draw.line([(8, 50), (32, 50), (40, 32), (50, 66), (58, 50), (88, 50)], fill=(248, 226, 176), width=3)
    img.save(os.path.join(OUT, "Billboard.png"))
    for name, text, back, fore in (("SignBar", "BAR", (34, 14, 18), (255, 92, 60)), ("SignPawn", "PAWN", (18, 26, 36), (250, 200, 80)), ("SignMeat", "MEAT", (40, 34, 30), (236, 224, 196))):
        img, _, _ = sign(name, (96, 32), back, [(text, 28, (48, -2), fore)], fore)
        img.save(os.path.join(OUT, name + ".png"))
    y, x = np.mgrid[0:16, 0:128]  # hazard stripes
    save(np.where(((x + y) % 32 < 16)[..., None], (0.78, 0.55, 0.12), (0.09, 0.08, 0.08)), "Hazard")


for part in (world, office, cut_outs, fittings):
    if len(sys.argv) < 2 or part.__name__ in sys.argv[1:]:
        part()
print(len(os.listdir(OUT)), "files in", OUT)
