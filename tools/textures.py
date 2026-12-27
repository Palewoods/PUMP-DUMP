"""Draws the world's textures and effect sprites into unity/Assets/Textures: python tools/textures.py

House style: one hue per surface, light and dark painted in, edges lit from the top left, very little
grain. World textures are 128 pixels for 128 units and tile."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "unity", "Assets", "Textures")
N = 128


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


def world():
    y, x = np.mgrid[0:N, 0:N]
    grime = cloud(N, 4, 1)
    grain = np.random.default_rng(0).normal(0, 0.018, (N, N))

    def tone(ids, spread, seed):
        return 1 + (np.random.default_rng(seed).random(4096)[ids % 4096] - 0.5) * spread
    # Bricks 32 x 16, every other row shifted.
    row = y // 16
    bx = (x + row % 2 * 16) % N
    light = cell_shade(bx % 32, y % 16, 32, 16) * tone(row * 8 + bx // 32, 0.35, 2) * (0.72 + 0.5 * grime) + grain
    paint(light * 0.62, (0.86, 0.47, 0.35), "Brick")
    # Paving 64 x 64 with the odd crack.
    light = cell_shade(x % 64, y % 64, 64, 64, 1.12, 0.82) * tone(y // 64 * 4 + x // 64, 0.16, 5) * (0.78 + 0.4 * grime) + grain
    crack = np.abs(cloud(N, 5, 40) - 0.5) < 0.008
    paint(np.where(crack, light * 0.6, light) * 0.6, (0.84, 0.75, 0.66), "Paving")
    light = 0.75 + 0.35 * cloud(N, 6, 11) + grain * 2
    light = np.where(np.random.default_rng(3).random((N, N)) > 0.985, light * 1.25, light)
    light = np.where(np.abs(cloud(N, 4, 60) - 0.5) < 0.007, light * 0.6, light)
    paint(light * 0.42, (0.8, 0.8, 0.86), "Asphalt")
    # Poured concrete with shuttering lines and bolt holes.
    light = cell_shade(x % 128, y % 64, 128, 64, 1.1, 0.86, 0.6) * (0.75 + 0.42 * cloud(N, 3, 21)) + grain
    for cx in (16, 112):
        for cy in (16, 48, 80, 112):
            d = np.hypot(x - cx, y - cy)
            light = np.where(d < 2.6, light * 0.45, np.where(d < 3.8, light * 1.15, light))
    light *= 1 - 0.28 * np.clip(noise(N, 16, 30)[0][None, :] - 0.62, 0, 1) * 2.4 * np.clip(1 - y / 90, 0, 1)  # drips
    paint(light * 0.66, (0.83, 0.8, 0.74), "Concrete")
    light = (0.8 + 0.3 * cloud(N, 8, 33)) * np.where((x % 64 == 0), 0.6, 1) * np.where(x % 64 == 1, 1.15, 1) + grain * 2
    paint(light * 0.42, (0.8, 0.77, 0.78), "Roof")
    # Planks 16 wide along x, with grain and nails.
    row = y // 16
    streaks = np.array([noise(N, 4, 70 + r)[r * 5] * 0.5 + noise(N, 16, 80 + r)[r * 3] * 0.5 for r in range(8)])[row, x]
    ends = (x + row * 37) % N
    light = cell_shade(ends, y % 16, 128, 16, 1.18, 0.75) * tone(row, 0.3, 9) * (0.74 + 0.45 * streaks) + grain
    light = np.where(((ends == 4) | (ends == 123)) & ((y % 16 == 4) | (y % 16 == 11)), light * 0.4, light)
    paint(light * 0.66, (0.92, 0.66, 0.42), "Planks")
    # Riveted plates 64 x 64.
    light = cell_shade(x % 64, y % 64, 64, 64, 1.35, 0.62, 0.3) * (0.76 + 0.4 * cloud(N, 3, 50)) + grain
    d = np.hypot(np.minimum(x % 64, 64 - x % 64) - 6, np.minimum(y % 64, 64 - y % 64) - 6)
    light = np.where(d < 1.2, light * 1.5, np.where(d < 2.4, light * 0.7, light))
    paint(light * 0.42, (0.86, 0.8, 0.78), "Plates")
    # Open steel grating, for catwalks.
    bars = (x % 16 < 3) | (y % 8 < 2)
    light = np.where(bars, np.where((x % 16 == 0) | (y % 8 == 0), 1.35, 0.95), 0.18) * (0.8 + 0.35 * grime)
    paint(light * 0.5, (0.86, 0.8, 0.72), "Grating")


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


def effects():
    rng = np.random.default_rng(4)

    def disc(n):
        y, x = np.mgrid[0:n, 0:n]
        c = (n - 1) / 2
        return np.hypot(x - c, y - c) / (n / 2), np.arctan2(y - c, x - c)
    # Blood on walls and floors: four splats in a row.
    sheet = np.zeros((64, 256))
    for k in range(4):
        r, a = disc(64)
        edge = 0.42 + 0.16 * np.sin(a * (5 + k) + k) + 0.1 * np.sin(a * 11 + k * 2)
        blob = r < edge
        yy, xx = np.mgrid[0:64, 0:64]
        for _ in range(16):
            t, d, s = rng.uniform(0, 6.3), rng.uniform(16, 30), rng.uniform(1, 3.4)
            blob |= np.hypot(xx - 32 - np.cos(t) * d, yy - 32 - np.sin(t) * d) < s
        sheet[:, k * 64:k * 64 + 64] = blob
    shade = np.where(np.tile(np.mgrid[0:64, 0:64][0], (1, 4)) % 64 < 28, 0.55, 0.42)
    save(np.dstack([shade, shade * 0.05, shade * 0.05]), "Splat", sheet)
    # An explosion: eight frames of a ball that swells, breaks up and goes to smoke.
    frames, n = 8, 64
    fire = np.zeros((n, n * frames, 4))
    ramp = np.array([(1, 0.97, 0.8), (1, 0.82, 0.36), (0.98, 0.52, 0.12), (0.72, 0.22, 0.07), (0.27, 0.16, 0.15), (0.16, 0.13, 0.14)])
    lumps = cloud(n, 4, 9)
    for f in range(frames):
        t = f / (frames - 1)
        r, a = disc(n)
        size = 0.45 + 0.5 * min(1, t * 2.4) ** 0.5
        body = r / size + (lumps - 0.5) * (0.5 + 0.9 * t)
        heat = np.clip(body * 2.4 + t * 4.2 - 0.8, 0, 5).astype(int)
        fire[:, f * n:(f + 1) * n, :3] = ramp[heat]
        fire[:, f * n:(f + 1) * n, 3] = (body < 1) & (lumps > (t - 0.45) * 1.15)
    save(fire[..., :3], "Explosion", fire[..., 3])
    # A puff of dust or smoke: four frames, white, tinted in the game.
    puff = np.zeros((32, 128, 2))
    for f in range(4):
        r, a = disc(32)
        l = cloud(32, 4, 20 + f)
        puff[:, f * 32:f * 32 + 32, 0] = 0.72 + 0.4 * (l > 0.5)
        puff[:, f * 32:f * 32 + 32, 1] = (r + (l - 0.5) * 0.8 < 0.55 + 0.12 * f) & (l > f * 0.13)
    save(np.repeat(puff[..., :1], 3, -1), "Puff", puff[..., 1])
    # A slug of light, and a soft glow.
    r, _ = disc(32)
    save(np.dstack([np.ones_like(r), np.where(r < 0.45, 0.95, 0.55), np.where(r < 0.45, 0.75, 0.15)]), "Slug", r < 0.8)
    r, _ = disc(64)
    save(np.ones((64, 64, 3)), "Glow", np.round(np.clip(1 - r, 0, 1) ** 2 * 10) / 10)
    # Speed lines for dashes: clear in the middle.
    y, x = np.mgrid[0:180, 0:320]
    dx, dy = (x + 0.5) / 160 - 1, ((y + 0.5) / 90 - 1) * 0.5625
    spoke = ((np.arctan2(dy, dx) / (2 * np.pi) + 0.5) * 110).astype(np.int64)
    save(np.ones((180, 320, 3)) * (0.88, 0.92, 1), "Streaks", ((spoke * 2654435761) % 7 < 2) * np.clip((np.hypot(dx, dy) - 0.42) / 0.55, 0, 1) * 0.8)


world()
fittings()
effects()
print(len(os.listdir(OUT)), "files in", OUT)
