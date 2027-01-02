"""Inks the Penitent: flat white, scratched in with a pen, then crushed like a bad tape. python tools/penitent.py [Angel AngelClose Mask]

It needs what blender/penitent.py photographs: hand0-3 and face0-2. Angel is sixteen of it stood there, eight to a loop and
then the same eight with its eyes shut. AngelClose is its face, for when it's in yours: a row for each way its fingers lie,
and along each its eyes on you, off you, half shut and shut. Mask is what you come away with."""
import io
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAY = os.path.join(ROOT, "blender", "sculpts", "penitent")
ART = os.path.join(ROOT, "unity", "Assets")
OPEN, AWAY, HALF, SHUT = range(4)


def smooth(points, n=10, closed=True):
    p = [np.array(q, float) for q in points]
    size, out = len(p), []
    for i in range(size if closed else size - 1):
        a, b, c, d = (p[k % size] if closed else p[min(max(k, 0), size - 1)] for k in range(i - 1, i + 3))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return [tuple(q) for q in (out if closed else out + [p[-1]])]


def ellipse(x, y, a, b, n=60):
    return [(x + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


@lru_cache(None)
def carved(name):
    """A sculpt's picture with its creases pressed in, the way you'd ink one: pale on top, black where two things meet."""
    im = Image.open(os.path.join(CLAY, name + ".png")).convert("RGBA")
    a = np.asarray(im.getchannel("A"), np.float32) / 255
    light = np.asarray(im.convert("RGB").convert("L"), np.float32)

    def soft(r):  # only from inside its outline, or the edge goes dark all the way round
        blur = lambda x: np.asarray(Image.fromarray(x.astype("u1")).filter(ImageFilter.GaussianBlur(r)), np.float32)
        return blur(light * a) / np.maximum(blur(a * 255) / 255, 0.02)

    v = 255 * np.clip((light - 95) / 150, 0, 1) ** 0.8 + np.minimum((light - soft(7)) * 3.2 + (light - soft(22)) * 1.7, 12) + 14
    v = np.where(light < 80, np.minimum(v, light * 1.15), v)
    return Image.fromarray(np.dstack([np.clip(v, 0, 255)] * 3 + [a * 255]).astype("u1"), "RGBA")


class Ink:
    """Black and white, and what's there at all. Places are in its own units, x right, y down; `scale` pixels to each."""

    def __init__(self, window, scale, seed=3):
        self.window, self.scale = window, scale
        self.w, self.h = int((window[2] - window[0]) * scale), int((window[3] - window[1]) * scale)
        self.random, self.noise = random.Random(seed), np.random.RandomState(seed)
        self.light, self.there = Image.new("L", (self.w, self.h), 0), Image.new("L", (self.w, self.h), 0)
        self.on, self.solid = ImageDraw.Draw(self.light), ImageDraw.Draw(self.there)

    def pixels(self, points):
        return [((x - self.window[0]) * self.scale, (y - self.window[1]) * self.scale) for x, y in points]

    def shape(self, points, v=255):
        q = self.pixels(points)
        self.on.polygon(q, fill=v)
        self.solid.polygon(q, fill=255)

    def pen(self, points, wide, v=0, wobble=0.12, solid=False, dry=0.0, n=7):
        """One stroke: presses in, lifts off, shakes, and runs dry."""
        if len(points) > 2:
            p = np.array(smooth(points, n, False), float)
        else:
            p = np.array([np.array(points[0]) * (1 - t) + np.array(points[1]) * t for t in np.linspace(0, 1, 9)], float)
        p = p + np.cumsum(self.noise.normal(0, wobble * 0.35, p.shape), 0) * np.linspace(0, 1, len(p))[:, None]
        along = np.gradient(p, axis=0)
        across = np.stack([-along[:, 1], along[:, 0]], 1)
        across /= np.maximum(np.linalg.norm(across, axis=1, keepdims=True), 1e-6)
        k = np.linspace(0, 1, len(p))
        w = wide * 0.5 * np.minimum(1, k * 5 + 0.25) * (1 - k**2.2 * 0.9) * (1 + self.noise.normal(0, 0.22, len(p)))
        a, b = p + across * w[:, None], p - across * w[:, None]
        for i in range(len(p) - 1):
            if dry and self.random.random() < dry * k[i]:
                continue
            q = self.pixels([a[i], a[i + 1], b[i + 1], b[i]])
            self.on.polygon(q, fill=v)
            if solid or v > 128:
                self.solid.polygon(q, fill=255)

    def paste(self, im, at, inside=None):
        """Part of a sculpt, by its middle."""
        x, y = self.pixels([at])[0]
        x, y = int(x - im.width / 2), int(y - im.height / 2)
        a = im.getchannel("A").point(lambda v: 255 * (v > 128))
        if inside:
            m = Image.new("L", (self.w, self.h))
            ImageDraw.Draw(m).polygon(self.pixels(inside), fill=255)
            a = Image.fromarray(np.minimum(np.asarray(a), np.asarray(m.crop((x, y, x + im.width, y + im.height)))))
        self.light.paste(im.convert("RGB").convert("L"), (x, y), a)
        self.there.paste(255, (x, y), a)

    def sized(self, im, high):
        z = high * self.scale / im.height
        return im.resize((max(1, int(im.width * z)), max(1, int(im.height * z))), Image.LANCZOS)

    def feather(self, a, angle, long, wide, dark=0.5, bend=0.0):
        r = self.random
        d = np.array([math.cos(angle), math.sin(angle)])
        n, a = np.array([-d[1], d[0]]), np.array(a, float)
        at = lambda t, o: tuple(a + d * long * t + n * (bend * long * t * t + o))
        half = lambda t: wide * 0.5 * min(1, (t + 0.08) ** 0.5 * 1.2) * math.sqrt(max(0, 1 - t**4))
        ts = np.linspace(0, 1, 12)
        self.shape([at(t, half(t) * r.uniform(0.85, 1.15)) for t in ts] + [at(t, -half(t) * r.uniform(0.85, 1.15)) for t in ts[::-1]])
        for o in (1, 1.12):
            self.pen([at(0, half(0) * o), at(0.5, half(0.5) * o), at(r.uniform(0.9, 1.04), half(0.93) * o * 0.6)], r.uniform(0.5, 1.1), n=5)
        self.pen([at(0.02, 0), at(0.5, r.uniform(-0.1, 0.1)), at(r.uniform(0.75, 0.95), 0)], 0.45, n=5)
        for _ in range(int(long * dark)):  # barbs, quick, all one way
            t, e = r.uniform(0.0, 0.85) ** 1.5, r.choice((1, 1, -1))
            self.pen([at(t, 0), at(min(t + r.uniform(0.08, 0.2), 1), e * half(t) * r.uniform(0.8, 1.1))], r.uniform(0.3, 0.8), n=3)
        self.pen([at(0, -half(0.1) * 0.3), at(r.uniform(0.15, 0.35), -half(0.2) * 0.4)], wide * 0.42, n=4)  # where it goes in under the next
        if r.random() < 0.5:
            self.pen([at(0.8, r.uniform(-0.5, 0.5) * wide), at(r.uniform(1.05, 1.25), r.uniform(-0.8, 0.8) * wide)], 0.35, 255)

    def wing(self, bone, rows, flip, lift):
        """`lift`: how far it's raised, in degrees at the tip."""
        r = self.random
        b = np.array(smooth(bone, 20, False)) * (flip, 1)
        g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]
        at = lambda t: np.array([np.interp(t, g / g[-1], b[:, 0]), np.interp(t, g / g[-1], b[:, 1])])
        for count, (a0, a1), (l0, l1), wide, (t0, t1), dark in rows:
            for i in range(count):
                f = i / (count - 1)
                angle = math.radians(a0 + (a1 - a0) * f + r.uniform(-4, 4) - lift * f)
                root = at(t0 + (t1 - t0) * f) + np.array([r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6)])
                long, w = (l0 + (l1 - l0) * f) * r.uniform(0.82, 1.12), wide * r.uniform(0.85, 1.2)
                self.feather(root, angle if flip > 0 else math.pi - angle, long, w, dark * 0.5, -0.1 * flip * r.uniform(0.3, 1.6))
        for _ in range(34):
            c = at(r.random())
            self.pen([tuple(c + (-0.6, -1.6)), tuple(c + (r.uniform(-1, 1) * 1.2, 1.8))], r.uniform(0.3, 0.8), r.choice((0, 0, 255)), n=3)

    def eye(self, x, y, wide, turn, look, lids):
        """A real one: lids, a wet white, and something in it."""
        r, c, d = self.random, math.cos(turn), math.sin(turn)
        put = lambda p: [(x + wide * (a * c - b * d), y + wide * (a * d + b * c)) for a, b in p]
        almond = smooth([(-1, 0.12), (-0.5, -0.36), (0.1, -0.47), (0.65, -0.26), (1, 0.1), (0.5, 0.33), (-0.1, 0.4), (-0.6, 0.3)])
        self.shape(put([(a * 1.28, b * 1.55 - 0.02) for a, b in almond]), 0)
        self.shape(put([(a * 1.12, b * 1.12 + 0.06) for a, b in almond]), 225)
        if lids == SHUT:
            self.shape(put([(a * 1.05, b * 1.05) for a, b in almond]), 245)
            self.pen(put([(-1.05, 0.1), (-0.5, 0.33), (0.2, 0.4), (1.05, 0.1)]), wide * 0.2, 0, wobble=0.03, solid=True, n=5)
            return
        self.shape(put(almond), 0)
        white = self.pixels(put([(a * 0.93, b * 0.84 + 0.03) for a, b in almond]))
        mask, ball = Image.new("L", (self.w, self.h)), Image.new("L", (self.w, self.h), 250)
        ImageDraw.Draw(mask).polygon(white, fill=255)
        on, (ix, iy) = ImageDraw.Draw(ball), look
        on.polygon(self.pixels(put([(-1, -0.5), (1, -0.5), (1, -0.2), (0.1, -0.3), (-1, -0.1)])), fill=110)
        for size, v in ((0.43, 0), (0.37, 95), (0.3, 150), (0.2, 0)):
            on.polygon(self.pixels(put(ellipse(ix, iy, size, size, 40))), fill=v)
        for i in range(22):
            a = i * 0.2856
            line = [(ix + k * math.cos(a), iy + k * math.sin(a)) for k in (0.2, 0.38)]
            on.line(self.pixels(put(line)), fill=r.choice((20, 60, 190)), width=max(1, int(wide * self.scale * 0.02)))
        on.polygon(self.pixels(put(ellipse(ix - 0.13, iy - 0.15, 0.09, 0.08, 20))), fill=255)
        self.light.paste(ball, (0, 0), mask)
        if lids == HALF:
            self.shape(put([(-1.1, -0.6), (1.1, -0.6), (1.05, 0.02), (0.1, -0.02), (-1.05, 0.06)]), 245)
            self.pen(put([(-1.05, 0.08), (0.1, -0.02), (1.05, 0.06)]), wide * 0.16, 0, wobble=0.03, solid=True, n=5)

    def halo(self, c, size, wide):
        for k in range(3):
            first = self.random.uniform(0, 6)
            for j in range(14):
                a, o = first + j * math.pi / 7, 1 + self.random.uniform(-0.05, 0.05) * (k > 0)
                ring = [(c[0] + size * o * math.cos(a + t), c[1] + size * o * math.sin(a + t)) for t in np.linspace(-0.1, 0.62, 6)]
                self.pen(ring, wide * (1 if k == 0 else 0.4), 255, wobble=0.06, dry=0.1 * k)

    def gown(self, left, right, folds):
        """Flat white. A few lines where the cloth can't help it."""
        r = self.random
        a, b = np.array(smooth(left, 10, False)), np.array(smooth(right, 10, False))
        hem = [tuple(a[-1] * (1 - t) + b[-1] * t + (0, r.uniform(-3, 3))) for t in np.linspace(0, 1, 22)]
        self.shape([tuple(p) for p in a] + hem + [tuple(p) for p in b[::-1]])
        for edge in (a, b):
            for _ in range(2):
                self.pen([tuple(p + (r.uniform(-0.3, 0.3), 0)) for p in edge[::6]], r.uniform(0.4, 0.9), dry=0.2)
        for _ in range(folds):
            t, k = r.uniform(0.12, 0.9), r.uniform(0.25, 0.8)
            p = (a * (1 - t) + b * t)[int(len(a) * k) :: 4]
            self.pen([tuple(q) for q in p][::-1] if len(p) > 2 else [tuple(p[-1]), tuple(p[0])], r.uniform(0.5, 1.5), dry=0.15)

    def out(self, tape, rough=1.0, video=0.5, quality=16):
        """Runs the ink, flakes it and crushes it. `tape`: no two frames of a tape are dirty in the same places."""
        h, w, rs = self.h, self.w, np.random.RandomState(tape)

        def grain(cell):
            a = rs.rand(max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)).astype(np.float32)
            return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC)) - 0.5

        light, there = (np.asarray(x, np.float32) / 255 for x in (self.light, self.there))
        fine, coarse, broad = grain(1.2), grain(4), grain(26)
        y, x = np.mgrid[0:h, 0:w]
        y = np.clip(y + (grain(7) * 5 * rough).astype(int), 0, h - 1)
        x = np.clip(x + (grain(7) * 5 * rough).astype(int), 0, w - 1)
        light, there = light[y, x], there[y, x]
        mid = 1 - np.abs(light * 2 - 1)
        v = light + (fine * 1.15 + coarse * 0.6) * (mid * 0.95 + 0.05 * rough) + broad * 0.16 * mid
        v = np.clip((v - 0.45) / 0.14 + 0.5, 0, 1)
        v = np.where((light < 0.1) & (coarse + fine * 0.6 + broad * 0.7 > 0.62), 0.9, v)  # black flakes off
        v = np.where((light > 0.9) & (coarse + fine * 0.5 + broad * 0.8 < -0.66), 0.1, v)  # and white picks up dirt
        edge = np.asarray(Image.fromarray((there * 255).astype("u1")).filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
        solid = (edge + (coarse * 0.9 + fine * 0.5) * (1 - np.abs(edge * 2 - 1)) * rough) > 0.5
        small, tin = (int(w * video), int(h * video)), io.BytesIO()
        Image.fromarray((v * solid * 255).astype("u1")).resize(small, Image.BOX).save(tin, "JPEG", quality=quality)
        v = np.asarray(Image.open(tin).convert("L").resize((w, h), Image.BICUBIC), np.float32)
        v = np.clip((v - 128) * 1.5 + 134, 0, 255)
        solid = np.asarray(Image.fromarray((solid * 255).astype("u1")).resize(small, Image.BOX).resize((w, h), Image.BICUBIC)) > 110
        return Image.fromarray(np.dstack([v, v, v * 0.985, solid * 255.0]).astype("u1"), "RGBA")


def penitent(ink, t, fingers=0, eyes=OPEN):
    """All of it, `t` of the way round its loop: the halo's hands close one after another, its wings breathe, and it leans."""
    r, turn = ink.random, 2 * math.pi * t
    size, cy = 0.6, 9.5 + 0.25 * math.sin(turn)
    o = np.array([0, 9.5 - 6 * size])
    ring = lambda a, far: tuple(o + np.array([math.sin(a), -math.cos(a)]) * far)
    for f in (-1, 1):
        rise = 0.9 * math.sin(turn)
        rows = [
            (12, (100, 66), (92, 72), 7, (0.06, 1), 0.5),
            (12, (104, 62), (60, 46), 6.2, (0.05, 1), 0.65),
            (12, (110, 58), (31, 21), 5.2, (0.02, 1), 0.9),
        ]
        ink.wing([(5, 26), (18, 12 - rise * 0.5), (32, 13 - rise), (41, 30 - rise * 1.6)], rows, f, 3.2 * math.sin(turn))
    for i in range(9):
        a = (i - 4) * 0.43
        ink.pen([ring(a, 15), ring(a, 20)], 2.4, 0)
        pose = (0, 1, 2, 1, 0, 3, 3, 0)[int(t * 8 + i * 3) % 8]
        hand = carved(f"hand{pose}").crop((140, 60, 560, 850))
        hand = ink.sized(hand.transpose(Image.FLIP_LEFT_RIGHT) if i % 2 == 0 else hand, 10.5)
        ink.paste(hand.rotate(-math.degrees(a + 0.07 * math.sin(turn + i * 2)), expand=True, resample=Image.BICUBIC), ring(a, 21.6))
    ink.halo(tuple(o), 16, 1.8)
    sway = 1.3 * math.sin(turn + 1)
    ink.gown([(-14, 28), (-11, 55), (-14 + sway * 0.4, 95), (-24 + sway, 142)], [(14, 28), (11, 55), (14 + sway * 0.4, 95), (24 + sway, 142)], 9)
    face = ink.sized(carved(f"face{fingers}"), 56 * size)
    ink.paste(face, (0, cy))
    ink.shape(ellipse(0.55, cy + 3.3, 1.2, 0.85), 250)  # smooth, where its mouth was
    for f in (-1, 1):
        ink.eye(f * 4.45 * size, cy - 6.55 * size, 1.4 * size, f * 0.06, (0.34, 0.03) if eyes == AWAY else (-f * 0.06, 0.02), eyes)
    ink.shape(smooth([(-15, 27.5), (-8, 24), (-4.4, 23.4), (0, 31), (4.4, 23.4), (8, 24), (15, 27.5), (12, 46), (-12, 46)]))
    ink.pen([(-4.4, 23.4), (-2, 28), (0, 31)], 0.8)
    ink.pen([(4.4, 23.4), (2.2, 28), (0, 31)], 1.3)
    for _ in range(5):
        x = r.uniform(-5, 5)
        ink.pen([(x, 34 + r.random() * 4), (x * 1.2, r.uniform(54, 76))], r.uniform(0.4, 1.1), dry=0.2)
    for f in (-1, 1):  # sleeves, fallen back to the elbow
        sleeve = [(4.2, 23), (6.8, 21), (9.8, 22.6), (15, 33), (18.5, 46), (16.5, 55), (12, 51), (7, 37)]
        ink.shape(smooth([(f * x + f * 0.5, y + 0.7) for x, y in sleeve]), 0)
        ink.shape(smooth([(f * x, y) for x, y in sleeve]))
        ink.shape(smooth([(f * 4.8, 23.3), (f * 6.9, 21.9), (f * 9.1, 23.2), (f * 7.2, 25)]), 0)
        ink.paste(face, (0, cy), [(f * 3, 14), (f * 12, 14), (f * 9, 23.3), (f * 7.1, 24.6), (f * 5, 23.4)])
        ink.pen([(f * 4.4, 23.4), (f * 7.2, 37), (f * 12, 51)], 0.9)
        ink.pen([(f * 9.8, 22.6), (f * 15, 33), (f * 18.5, 46)], 0.6)
        for _ in range(6):
            a = r.random()
            ink.pen([(f * (5.8 + 4 * a), 26 + r.random() * 4), (f * (9 + 5 * a), 37), (f * (12.5 + 4.5 * a), r.uniform(43, 52))], r.uniform(0.4, 1.1), dry=0.15)


def outlined(picture, thick):
    """With a line all round it, `thick` across, so that white can be seen against white."""
    there = picture.getchannel("A")
    wide = np.asarray(there.filter(ImageFilter.GaussianBlur(thick * 0.8)), np.float32) > 255 * 0.11
    back = Image.fromarray(np.dstack([np.zeros(wide.shape + (3,)), wide * 255.0]).astype("u1"), "RGBA")
    back.alpha_composite(picture)
    return back


def stood(i):
    ink = Ink((-96, -26, 80, 148), 3)
    penitent(ink, i % 8 / 8, eyes=OPEN if i < 8 else SHUT)
    return outlined(ink.out(100 + i, 0.45, 0.8, 26), 5)


def close(i):
    ink = Ink((-22, -7.5, 22, 17.25), 30)
    penitent(ink, i / 12, i // 4, i % 4)
    return ink.out(200 + i, 1, 0.6, 24)


def mask(_):
    """The face by itself: the hands, and what's grown over them. Nobody's looking out of it."""
    ink = Ink((-9.39, -12.3, 9.39, 11.7), 24)
    oval = [(0, -16.5), (5.5, -15.4), (8.2, -11), (8.6, -5), (8, 1), (6.3, 6.5), (4.4, 9.4), (0, 10.4)]
    ink.paste(ink.sized(carved("face0"), 46), (0, 5.2), smooth([(x * 0.95, y * 0.82 + 2) for x, y in oval] + [(-x * 0.95, y * 0.82 + 2) for x, y in oval[-2:0:-1]]))
    ink.shape(ellipse(0.75, 9.3, 1.6, 1.1), 250)
    for f in (-1, 1):
        hole = [(f * 3.65 - 1.5, 0.1), (f * 3.65, -1.05), (f * 3.65 + 1.5, 0), (f * 3.65, 0.85)]
        ink.shape(smooth([(f * 3.65 + (x - f * 3.65) * 1.35, y * 1.5) for x, y in hole]), 0)
        ink.solid.polygon(ink.pixels(smooth(hole)), fill=0)
    big = ink.out(300, 1, 0.5, 15)
    return outlined(big.resize((108, 138), Image.BOX), 2)


def sheet(name, folder, draw, count, across):
    with ProcessPoolExecutor(2) as pool:  # two at once: the computer's somebody's
        frames = list(pool.map(draw, range(count)))
    w, h = frames[0].size
    page = Image.new("RGBA", (w * across, h * (count // across)))
    for i, frame in enumerate(frames):
        page.paste(frame, (i % across * w, i // across * h))
    page.save(os.path.join(ART, folder, name + ".png"))
    print(name, count, "of", frames[0].size, page.size)


if __name__ == "__main__":
    wanted = sys.argv[1:] or ["Angel", "AngelClose", "Mask"]
    for name, *how in (("Angel", "Textures", stood, 16, 4), ("AngelClose", "Interface", close, 12, 4), ("Mask", "Interface", mask, 1, 1)):
        if name in wanted:
            sheet(name, *how)
