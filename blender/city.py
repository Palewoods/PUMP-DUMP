"""The company's city, from the pier to the theatre: what's left of the ship's bow, the fish market, the shops, and what
the police park across the street. Everything faces +z and stands on the origin; the sizes match the plain boxes the game
collides with (CityLevel.cs)."""
from car import wheel
from props import CREAM, INK, back, finish, front, left, right
from remains import *
from scenery import disc, post, rod
from ship import bolts, cable, ring
from glyphs import lines, text
from weather import drip


def b_(x0, x1, y0, y1, z0, z1, mat, edge=0.6, **more):
    """A block between two corners."""
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, edge=edge, **more)


# ---- the landing ----

def beam_at(z):
    """Half the ship's width, `z` ahead of the middle of the wreck. CityLevel.cs has the same."""
    return 260 * math.cos(math.pi / 2 * min(1, max(0, (z + 100) / 520))) ** 0.8


def prow():
    """The front 900 of the Good Morrow, up on dry land. Her deck is 150 up and her point is at z = 418; the rail's gone
    on the right from z = 0 to 190, where a girder went through it."""
    rng = random.Random(4)
    zs = [-480, -400, -300, -200, -100, -40, 0, 40, 80, 120, 160, 190, 230, 270, 310, 345, 375, 398, 412]
    parts = []
    for s in (-1, 1):
        rows = []
        for z in zs:
            w = beam_at(z)
            t = max(0, (z + 100) / 520)
            buckle = lambda y: 5 * math.sin(z * 0.045 + y * 0.05 + s) * (1 if z > -60 else 0.4)
            rows.append([V(s * (w * (0.5 + 0.1 * (1 - t)) + 4), -20, z - 30 * t), V(s * (w * 0.8 + 3 + buckle(30)), 40, z - 12 * t), V(s * (w * 0.93 + 2 + buckle(90)), 100, z), V(s * (w + 1), 150, z + 6 * t)])
        n = 4
        faces = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(zs) - 1) for k in range(n - 1)]
        hull_ = make("hull", [v for r in rows for v in r], faces, "paint_black")
        if s > 0:
            hull_.data.flip_normals()
        paint(hull_, "paint_red", lambda c: c.y < 40)
        parts.append(panel(hull_, 50))
        # Bulwark, with a cap; on the right a piece of it is bent out flat over the side.
        for a, b in zip(zs, zs[1:]):
            if s > 0 and -1 < a < 189:
                continue
            p, q = V(s * beam_at(a), 150, a), V(s * beam_at(b), 150, b)
            parts.append(hull([v + V(-s * o, y, 0) for v in (p, q) for o in (0, 5) for y in (0, 40)], "paint_black", 0.4))
            parts.append(hull([v + V(-s * o, y, 0) for v in (p, q) for o in (-3, 9) for y in (39, 44)], "paint_ochre", 0.6))
            if abs(b - a) >= 40:
                parts.append(hull([p + V(-s * o, y, 0) + (q - p) * t for t in (0.48, 0.54) for o, y in ((4, 0), (26, 0), (4, 36))], "paint_black", 0.4))
    for k, z in enumerate((4, 60, 118, 172)):  # torn plate, curling over the edge
        w = beam_at(z)
        curl = [V(w - 4, 150, z), V(w + 10, 156, z + 3), V(w + 26, 146 - 5 * k % 9, z + 6), V(w + 34, 120 - 11 * (k % 3), z + 9)]
        parts.append(panel(thicken(make("torn", [v + V(0, rng.uniform(-3, 3), d) for v in curl for d in (0, 48 - 6 * (k % 2))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], "rust"), 1.6), 40))
    # The deck: plates, sprung where she hit.
    for a, b in zip(zs, zs[1:]):
        wa, wb = beam_at(a), beam_at(b)
        for x0, x1 in ((-1, -0.5), (-0.5, 0), (0, 0.5), (0.5, 1)):
            up = rng.uniform(0, 1.6) if a > -200 else 0
            parts.append(hull([(x0 * wa, 143, a), (x1 * wa, 143, a), (x0 * wb, 143, b), (x1 * wb, 143, b), (x0 * wb, 149.4 + up, b - 1), (x1 * wb, 149.4 + up, b - 1), (x0 * wa, 149.4, a + 1), (x1 * wa, 149.4, a + 1)], "darksteel", 0.5))
    # What came through the roof with her, an anchor that never got used, and her name.
    parts += [hull([V(-170, 150, 120) + V(dx, dy, dz) + V(260, 210, -230) * t for t in (0, 1) for dx, dy in ((-9, 0), (9, 0), (-9, 18), (9, 18)) for dz in (-2, 2)], "rust", 0.8)]
    for s in (-1, 1):
        z = 236
        w = beam_at(z)
        parts += [disc((s * (w * 0.93), 104, z), (s * (w * 0.93 + 12), 104, z), [(0, 15), (3, 17), (9, 17), (12, 11)], "darksteel", 20), rod((s * (w + 6), 104, z), (s * (w + 5), 52, z + 2), 4, "iron", 10), hull([(s * (w + 2 + o), y, z + d) for d, y in ((-34, 72), (-28, 60), (0, 46), (28, 60), (34, 72), (0, 58)) for o in (0, 9)], "iron", 1.5)]
    parts += [disc((s * 60, 150, 250), (s * 60, 180, 250), [(0, 12), (2, 9), (24, 9), (26, 12), (30, 11)], "paint_ochre", 18, (0, 0, 1)) for s in (-1, 1)]
    marks = [drip((s * beam_at(z), 142, z), 70, 4) for s in (-1, 1) for z in (-350, -210, -60, 210, 300)]
    marks += [right(text("GOOD MORROW", 60, 0.44), (beam_at(-250) + 2, 122, -250), 260, CREAM, depth=26, worn=0), left(text("GOOD MORROW", 60, 0.44), (-beam_at(-250) - 2, 122, -250), 260, CREAM, depth=26, worn=0)]
    finish(parts, "Prow", 2048, 1.0, 16, (0.8, 0.35, 1), marks, 2.2)


def rubble():
    """What was a wall: 170 across, 46 high."""
    rng, parts = random.Random(12), [hull([(math.cos(a) * r, y, math.sin(a) * r * 0.6) for r, y in ((84, 0), (62, 13), (30, 30), (8, 37)) for a in np.linspace(0, math.tau, 13)[:-1]], "concrete", 0)]
    for k in range(120):
        r, a = 88 * rng.random() ** 0.6, rng.uniform(0, math.tau)
        x, z, y = math.cos(a) * r, math.sin(a) * r * 0.62, 38 * (1 - r / 90) ** 0.9
        size = rng.choice(((9, 4, 4.4),) * 4 + ((16, 9, 12), (22, 7, 14)))
        parts.append(box((x, y + size[1] * 0.35, z), size, "brickwork" if size[0] == 9 else "concrete", rot=ry(rng.uniform(0, 180)) @ rx(rng.uniform(-35, 35)) @ rz(rng.uniform(-30, 30)), edge=0.4))
    parts += [cable([(-50 + k * 24, 8, 4), (-54 + k * 24, 34, 8), (-46 + k * 22, 52 + 5 * (k % 3), 14 - 6 * k)], 0.9, "rust", 0.25, 5) for k in range(5)]
    parts += [box((34, 22, 22), (70, 3, 10), "crate", rot=ry(-28) @ rz(16), edge=0.4), box((-40, 17, 26), (58, 3, 9), "crate", rot=ry(40) @ rz(-12), edge=0.4)]
    finish(parts, "Rubble", 1024, 0.8, 9, (0.4, 0.5, 1), [], 1.4)


# ---- the dock ----

def fish(at, long, turn, mat="scales", flip=1):
    """Laid on its side."""
    rows = [(-0.5, 0.02, 0.05), (-0.42, 0.035, 0.05), (-0.3, 0.06, 0.09), (0, 0.095, 0.155), (0.25, 0.09, 0.14), (0.4, 0.06, 0.09), (0.5, 0.02, 0.03)]
    body = panel(loft([[(x * long, math.cos(a) * h * long * 0.55, math.sin(a) * w * long) for a in (math.tau * k / 10 for k in range(10))] for x, h, w in rows], mat, 0), 70)
    parts = [body, hull([(-0.44 * long, y, 0) for y in (-0.2, 0.2)] + [(-0.64 * long, y, z * long) for z in (-0.16, 0.16) for y in (-0.15, 0.15)], mat), blob((0.38 * long, 0.045 * long, 0.03 * long), 0.022 * long, "black", 8)]
    return [moved(o, rot=ry(turn) @ rx(rn), by=at) for o, rn in ((q, 6 * flip) for q in parts)]


def fish_stall():
    """170 across, 74 deep and 128 high: a sloping bed of ice under a striped awning."""
    rng, parts = random.Random(2), []
    parts += [b_(-82, 82, 0, 32, -30, 26, "paint_green", 1), b_(-85, 85, 30, 34, -32, 34, "steel", 0.6)]
    parts += [box((-60 + 40 * k, 16, 26.6), (34, 24, 1.4), "paint_cream", edge=0.4) for k in range(4)]
    bed = [[V(x, 34 + 3 + 15 * (1 - j / 8) + 1.6 * rng.random(), lerp(-26, 30, j / 8)) for x in np.linspace(-82, 82, 27)] for j in range(9)]
    parts.append(panel(hull([(x, y, z) for x in (-83, 83) for y, z in ((33, -28), (50, -28), (35.6, 31), (33, 31))], "ice", 0.6), 40))
    parts.append(panel(sheet_rows(bed, "ice"), 30))
    for row in range(3):
        z, x = -18 + 18 * row, -74.0
        while x < 72:
            long = rng.choice((22, 26, 32, 38))
            if rng.random() < 0.84:
                parts += fish((x + long / 2, 39.5 + 15 * (1 - (z + 26) / 56) + 2.4, z + rng.uniform(-3, 3)), long, rng.uniform(-14, 14) + (180 if rng.random() < 0.3 else 0), "scales" if rng.random() < 0.75 else "flamingo", rng.choice((-1, 1)))
            x += long + rng.uniform(2, 8)
    # One of these was not caught.
    parts += limp_hand((58, 48, 12), (0.5, -0.1, 0.8), (0, -1, 0), 0.6, 1.1, "deadskin") + [panel(tube([V(48, 50, -4), V(58, 48.4, 13)], [4.2, 2.6], "deadskin", exact=10), 60)]
    parts += [post((s * 82, 62, z), (4, 124, 4), "trim") for s in (-1, 1) for z in (-30, 30)]
    for k in range(17):
        x = -88 + 11 * k
        colour = "paint_red" if k % 2 else "trimup"
        parts.append(hull([(x, y, z) for x in (x, x + 11) for y, z in ((128, -34), (125, -34), (106, 46), (103, 46))], colour, 0.2))
        parts.append(panel(hull([(x + dx, y, z) for dx, y in ((0, 105), (11, 105), (10, 95), (5.5, 92), (1, 95)) for z in (45, 46.4)], colour, 0.1), 40))
    parts += [cable([(-70 + 28 * k, 122, 10), (-70 + 28 * k, 112, 10)], 0.4, "darksteel", 0.5, 4) for k in range(6)] + [disc((-70 + 28 * k, 113, 10), (-70 + 28 * k, 104, 10), [(0, 1.4), (3, 2.2), (6, 3), (9, 1.6)], "glow_lamp", 12, (0, 0, 1)) for k in range(6)]
    parts += [box((-58, 66, -24), (40, 26, 2), "black", edge=0.4), box((-58, 66, -24.6), (44, 30, 2), "crate", edge=0.4)]
    parts += [disc((74, 34, 20), (74, 44, 20), [(0, 6), (1, 6), (2, 2), (9, 2), (10, 8)], "paint_red", 14, (0, 0, 1)), disc((74, 60, 12), (74, 60, 20), [(0, 10), (1, 11), (7, 11), (8, 9)], "enamel", 20), rod((74, 44, 18), (74, 52, 16), 1.6, "paint_red", 8)]
    says = lines(text("TODAY'S CATCH", 26, 0.42), text("WAS YESTERDAY", 20, 0.4), gap=0.5)
    finish(parts, "FishStall", 1024, 0.6, 9, (0.4, 0.5, 1), [front(says, (-58, 66, -23), 34, CREAM, depth=2, worn=0)], 1.1)


def sheet_rows(rows, mat):
    n = len(rows[0])
    o = make("sheet", [v for r in rows for v in r], [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)], mat)
    if sum(f.normal.dot(B(V(0, 1, 0))) for f in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def customs():
    """A counter 200 across, 52 deep and 46 high, with a glass booth on one end: 104 to the top of that."""
    parts = [b_(-100, 100, 0, 42, -24, 24, "wood", 1), b_(-103, 103, 42, 46, -27, 27, "lino", 0.8)]
    parts += [box((-75 + 50 * k, 21, 24.4), (42, 30, 1.6), "wood", edge=0.6) for k in range(4)] + [b_(-101, 101, 0, 5, -25.5, 25.5, "darksteel", 0.5)]
    parts += [post((x, 75, z), (3, 58, 3), "trim") for x in (36, 98) for z in (-22, 22)] + [b_(33, 101, 102, 106, -25, 25, "trim", 0.6)] + [box((67, 76, 22), (58, 50, 0.8), "glass", edge=0), box((36, 76, 0), (0.8, 50, 40), "glass", edge=0), box((98, 76, 0), (0.8, 50, 40), "glass", edge=0)]
    parts += [box((-64, 53, -4), (34, 14, 20), "leather", rot=ry(8), edge=2), box((-64, 53, -4), (35, 2, 21), "darksteel", rot=ry(8), edge=0.4), panel(tube([(-70, 60, -4), (-68, 64, -4), (-60, 64, -4), (-58, 60, -4)], [0.9] * 4, "leather", exact=6), 60)]
    parts += [box((-18, 50, 6), (24, 8, 16), "paint_ochre", rot=ry(-14), edge=1.4), box((-18, 55.5, -2), (24, 10, 1.4), "paint_ochre", rot=ry(-14) @ rx(-18), edge=0.6)]
    parts += limp_hand((-16, 57, 9), (0.2, -0.5, 0.9), (0, -1, 0), 0.6, 1.0, "deadskin")
    parts += [disc((14, 46, 14), (14, 51, 14), [(0, 4), (1, 4.4), (3, 3), (5, 0.6)], "brass", 16, (0, 0, 1)), box((62, 47, 6), (16, 1, 12), "sheet", edge=0), disc((82, 46, 4), (82, 54, 4), [(0, 3), (1, 1.4), (6, 1.4), (6.4, 2.8), (8, 2.4)], "wood", 12, (0, 0, 1))]
    says = lines(text("ANYTHING TO DECLARE?", 26, 0.42), text("ANYBODY TO DECLARE?", 26, 0.42), gap=0.6)
    finish(parts, "Customs", 1024, 0.7, 9, (0.4, 0.45, 1), [front(says, (-26, 21, 25.4), 110, CREAM, depth=3, worn=0)], 1.1)


# ---- the high street ----

def sash(x, y, w, h, out, lit, stone, arch=False):
    """A tall window in a stone surround, `out` the wall's face; what's lit has a blind half down."""
    parts = [b_(x - w / 2, x + w / 2, y - h / 2, y + h / 2, out - 6, out - 3.6, "glow_window" if lit else "glass", 0)]
    parts += [b_(x - w / 2 - 9, x + w / 2 + 9, y - h / 2 - 7, y - h / 2, out - 5, out + 6, stone, 0.8), b_(x - w / 2 - 8, x + w / 2 + 8, y + h / 2, y + h / 2 + 11, out - 5, out + 3.6, stone, 0.8)]
    parts += [b_(x + s * w / 2, x + s * (w / 2 + 6), y - h / 2, y + h / 2, out - 5, out + 1.8, stone, 0.5) for s in (-1, 1)]
    if arch:
        parts += [hull([(x + u, yy, z) for u, yy in ((-w / 2 - 11, y + h / 2 + 11), (w / 2 + 11, y + h / 2 + 11), (0, y + h / 2 + 25)) for z in (out - 3, out + 5)], stone, 0.8)]
    parts += [b_(x + s * w / 2 - 2, x + s * w / 2 + 2, y - h / 2, y + h / 2, out - 4, out - 1.4, "trim", 0.3) for s in (-1, 1)] + [b_(x - w / 2, x + w / 2, y + e - 1.6, y + e + 1.6, out - 4, out - 1.2, "trim", 0.3) for e in (-h / 2 + 1.6, 0, h / 2 - 1.6)] + [b_(x - 0.9, x + 0.9, y - h / 2, y + h / 2, out - 4, out - 2, "trim", 0.2)]
    if lit:
        parts.append(b_(x - w / 2 + 2, x + w / 2 - 2, y + h * (0.04 if lit == 1 else 0.24), y + h / 2, out - 3.8, out - 3.1, "curtain", 0))
    return parts


def courses(x0, x1, y0, y1, out, mat, seed, gaps):
    """Brickwork deep enough to catch the light: rows of long stones round the windows (`gaps`: x0, x1, y0, y1)."""
    rng, parts = random.Random(seed), []
    y, k = y0, 0
    while y < y1 - 1:
        x = x0 - (22 if k % 2 else 0)
        while x < x1:
            a, b = max(x0, x), min(x1, x + 44)
            free = [(a, b)]
            for g0, g1, h0, h1 in gaps:
                if y < h1 and y + 15 > h0:
                    free = [r for s, e in free for r in ((s, min(e, g0)), (max(s, g1), e)) if r[1] - r[0] > 3]
            parts += [b_(s + 0.5, e - 0.5, y + 0.5, min(y + 14.5, y1), out - 3, out + rng.uniform(0, 1.3), mat, 0.5) for s, e in free if e - s > 4]
            x += 44
        y, k = y + 15, k + 1
    return parts


def terrace(name, brick, stone, seed, rows=3, arch=False):
    """The upper floors over a shop: 300 across, from 140 to 620 high, its face 14 out from the wall it hangs on."""
    rng, out, parts, marks = random.Random(seed), 10, [], []
    gaps, y0, y1 = [], 140, 600
    storey = (y1 - y0 - 24) / rows
    for r in range(rows):
        y = y0 + 20 + storey * (r + 0.46)
        h = storey * (0.62 if r < rows - 1 else 0.5)
        for x in (-98, 0, 98):
            lit = rng.choice((0, 0, 0, 1, 2))
            parts += sash(x, y, 46, h, out, lit, stone, arch and r == 0)
            gaps.append((x - 29, x + 29, y - h / 2 - 5, y + h / 2 + 9))
            if rng.random() < 0.3:
                marks.append(drip((x - 30, y - h / 2 - 6, out + 4), 60, 4))
    parts += [b_(-150, 150, y0, y1, -4, out - 6.2, "concrete", 0)] + courses(-150, 150, y0 + 20, y1 - 14, out, brick, seed, gaps)
    parts += [b_(-151, 151, y0, y0 + 9, 0, out + 11, stone, 1.2), b_(-151, 151, y0 + 9, y0 + 20, 0, out + 5, stone, 1)]
    parts += [b_(-152, 152, y1 - 14, y1 - 4, 0, out + 7, stone, 1), b_(-153, 153, y1 - 4, y1 + 8, 0, out + 16, stone, 1.6), b_(-152, 152, y1 + 8, y1 + 20, 0, out + 10, stone, 1)] + [b_(-146 + 22.4 * k, -136 + 22.4 * k, y1 - 14, y1 - 4, 0, out + 13, stone, 0.6) for k in range(14)]
    parts += [disc((141, y0 + 20, out + 6), (141, y1 - 16, out + 6), [(0, 3.4), (y1 - y0 - 36, 3.4)], "iron", 10, (0, 0, 1))] + [box((141, y, out + 4), (12, 3, 8), "iron", edge=0.5) for y in (220, 340, 460, 560)] + [hull([(141 + u, y, out + z) for u, y in ((-9, y1 - 14), (9, y1 - 14), (-5, y1 - 32), (5, y1 - 32)) for z in (1, 13)], "iron", 0.8)]
    parts += [cable([(-150, 330, out + 8), (-60, 322, out + 7), (30, 326, out + 7), (150, 330, out + 8)], 1.0, "rubber", 0.2, 5)]
    finish(parts, name, 2048, 0.8, 16, (0.45, 0.1, 1), [*marks, drip((141, 340, out + 10), 90, 5)], 2.2)


def shopfront(name, sign, sub, paint_, stock, door=1, lit=True, open_=False):
    """A shop: 300 across, 140 high, its face 20 out. `stock(rng, x0, x1, y, z)`: what's in the window. `door`: which side.
    `open_`: no door, and a wider way in where it was, for a shop there's an inside to."""
    rng, out, parts = random.Random(len(name) * 7 + len(sign)), 16, []
    x0, x1 = (-138, 62) if door > 0 else (-62, 138)
    d0, d1 = (76, 128) if door > 0 else (-128, -76)
    if open_:
        x0, d0, d1 = -36, -135, -51
        parts += [b_(d1, 150, 0, 140, -4, 0, "concrete", 0), b_(-150, d0, 0, 140, -4, 0, "concrete", 0), b_(d0, d1, 110, 140, -4, 0, "concrete", 0)]
    else:
        parts += [b_(-150, 150, 0, 140, -4, 0, "concrete", 0)]
    for x in (-144, x1 + 7 if door > 0 else x0 - 7, 144):  # pilasters
        parts += [b_(x - 6, x + 6, 0, 112, 0, out + 3, paint_, 0.8), b_(x - 8, x + 8, 0, 14, 0, out + 5, paint_, 0.8), b_(x - 8, x + 8, 100, 113, 0, out + 6, paint_, 0.8)] + [b_(x - 3.6, x + 3.6, 20, 94, out + 3, out + 4.4, paint_, 0.4)]
    parts += [b_(-150, 150, 112, 136, 0, out + 4, paint_, 0.8), b_(-152, 152, 134, 141, 0, out + 12, paint_, 1.2), b_(-150, 150, 109, 113, 0, out + 7, paint_, 0.6)]
    # The window: a panelled riser, a floor for the goods, a lit back wall, and bars.
    parts += [b_(x0, x1, 0, 24, 0, out, paint_, 0.6)] + [box((lerp(x0, x1, (k + 0.5) / 4), 12, out + 0.8), ((x1 - x0) / 4 - 8, 14, 1.6), paint_, edge=0.4) for k in range(4)]
    parts += [b_(x0, x1, 24, 27, 0, out + 3, "trim", 0.6), b_(x0, x1, 27, 110, 0.4, 1.2, "glow_window" if lit else "black", 0)]
    parts += [b_(lerp(x0, x1, k / 3) - 1.4, lerp(x0, x1, k / 3) + 1.4, 27, 110, out - 2, out + 1, "trim", 0.4) for k in range(4)] + [b_(x0, x1, 88, 91, out - 2, out + 0.6, "trim", 0.4)]
    parts += stock(rng, x0 + 6, x1 - 6, 27, 8)
    # The door, set back, with CLOSED on it.
    shut = [b_(d0, d1, 0, 106, 0.4, 2.4, paint_, 0.4), b_(d0 + 8, d1 - 8, 40, 98, 2.4, 3.4, "glow_window" if lit else "glass", 0), b_(d0 + 8, d1 - 8, 8, 32, 2.4, 4, paint_, 0.5), b_(d0, d1, 0, 3, 0, out + 5, "concrete", 0.5)]
    shut += [blob(((d1 - 5 if door > 0 else d0 + 5), 38, 5), 2.2, "brass", 10), box(((d0 + d1) / 2, 72, 4), (24, 13, 0.8), "enamel", rot=rz(-4), edge=0.2)]
    parts += [b_(d0, d1, 0, 1.4, -4, out + 5, "concrete", 0.3)] if open_ else shut
    parts += [cable([(x, 138, out + 4), (x, 152, out + 14), (x, 150, out + 24)], 1.1, "darksteel", 0.25, 5) for x in (-90, 0, 90)] + [q for x in (-90, 0, 90) for q in (disc((x, 152, out + 24), (x, 142, out + 23), [(0, 2), (3, 4), (9, 9), (10, 9), (8, 7)], "darksteel", 14, (0, 0, 1)), disc((x, 145, out + 23.4), (x, 141.6, out + 23), [(0, 3), (2.4, 4), (3.4, 2)], "glow_lamp", 10, (0, 0, 1)))]
    words, small = text(sign, 40, 0.44), text(sub, 20, 0.4)
    marks = [front(words, (0, 124, out + 4), min(250, 15 * words.shape[1] / words.shape[0]), (0.2, 0.05, 0.05) if paint_ == "paint_cream" else CREAM, depth=4, worn=0)]
    marks += [] if open_ else [front(text("SHUT", 20, 0.44), ((d0 + d1) / 2, 72, 4.4), 17, (0.45, 0.04, 0.03), depth=2, worn=0)]
    marks += [front(small, ((x0 + x1) / 2, 15, out + 1.6), min(x1 - x0 - 20, 6 * small.shape[1] / small.shape[0]), (0.2, 0.05, 0.05) if paint_ == "paint_cream" else CREAM, depth=4, worn=0), drip((-120, 134, out + 5), 40, 4), drip((130, 110, out + 6), 50, 4)]
    finish(parts, name, 1024, 0.7, 11, (0.4, 0.15, 1), marks, 1.5)


def meats(rng, x0, x1, y, z):
    parts = [rod((x0, y + 76, z), (x1, y + 76, z), 0.9, "steel", 8)]
    x = x0 + 12
    while x < x1 - 6:
        long, top, k = rng.uniform(34, 52), y + 69, rng.randrange(3)
        parts.append(cable([(x, y + 76, z), (x, top, z)], 0.5, "steel", 0.5, 5))
        if k:  # a leg, off at the hip
            rows = [(0, 1.6), (0.1, 2), (0.3, 3.2), (0.55, 6.4), (0.8, 8.4), (0.93, 7.6), (1, 4)]
            leg = panel(loft([[(x + math.cos(a) * r + 2 * t * t, top - 4 - long * t, z + math.sin(a) * r * 0.62) for a in (math.tau * q / 14 for q in range(14))] for t, r in rows], "flamingo", 0), 60)
            paint(leg, "gore", lambda c: c.y < top - 4 - long * 0.9)
            parts += [leg, rod((x, top, z), (x, top - 8, z), 1.5, "bone", 8), blob((x + 2, top - 4 - long, z), (2.4, 1.6, 2.2), "bone", 8)]
        else:  # links
            parts += [panel(blob((x + s * (2.4 + 2.2 * math.sin(i)), top - 5 - 8 * i, z + s), (2.3, 4.6, 2.3), "gore", 10, turn=rz(s * 14 + 9 * (-1) ** i)), 70) for s in (-1, 1) for i in range(int(long / 9))]
        x += rng.uniform(19, 25)
    return parts + [disc((x, y, z), (x, y + 3, z), [(0, 9), (3, 11)], "enamel", 16, (0, 0, 1)) for x in (x0 + 24, x1 - 40)] + [blob((x0 + 24, y + 7, z), (8, 5, 4), "gore", 12, rough=0.15)]


def loaves(rng, x0, x1, y, z):
    parts = []
    for shelf in (0, 26, 50):
        parts.append(b_(x0, x1, y + shelf - 1.4, y + shelf, 2, 13, "crate", 0.3))
        x = x0 + 9
        while x < x1 - 8:
            if rng.random() < 0.72:
                wide = rng.uniform(7, 10)
                parts.append(panel(blob((x, y + shelf + 4.6, z), (wide, 5, 4.6), "crust", 14, seed=int(x + shelf), rough=0.05), 70))
                parts += [hull([(x + d + u, y + shelf + v, z + w) for u, v, w in ((-0.9, 9.0, 1.4), (1.5, 9.4, 0), (-0.4, 6.2, 5.0), (1.2, 6.0, 5.0))], "wax", 0) for d in (-wide * 0.45, 0, wide * 0.4)]
            x += rng.uniform(17, 26)
    return parts


def gowns(rng, x0, x1, y, z):
    parts = []
    for k in range(3):
        x = lerp(x0 + 26, x1 - 26, k / 2)
        rows = [(0, 15), (16, 11), (34, 6.6), (42, 5), (50, 6.8), (57, 6.4), (62, 3), (66, 1.8)]
        parts.append(panel(loft([[(x + math.cos(a) * r * (1 + 0.09 * math.sin(9 * a) * (h < 34)), y + 2 + h, z + math.sin(a) * r * 0.42) for a in (math.tau * q / 36 for q in range(36))] for h, r in rows], ("sheet", "velvet", "sheet")[k], 0), 60))
        parts += [disc((x, y, z), (x, y + 3, z), [(0, 9), (1, 9), (3, 2)], "wood", 16, (0, 0, 1)), blob((x, y + 71, z), (1.4, 1.8, 1.4), "wood", 10)]
    return parts


def pledges(rng, x0, x1, y, z):
    parts = [b_(x0, x1, y + 34, y + 36, 2, 13, "wood", 0.3)]
    for k in range(9):
        x = lerp(x0 + 10, x1 - 10, k / 8)
        parts += [disc((x, y + 36 + 8, z - 3), (x, y + 36 + 8, z + 3), [(0, 6.5), (1, 7.4), (5, 7.4), (6, 6)], "brass", 18), disc((x, y + 44, z + 3), (x, y + 44, z + 3.4), [(0, 5.8), (0.4, 5.8)], "enamel", 18)] if k % 2 else [box((x, y + 41, z), (9, 10, 7), rng.choice(("wood", "leather")), edge=0.8)]
    parts += [panel(tube([(x0 + 26, y + 3, z), (x0 + 24, y + 16, z), (x0 + 28, y + 26, z), (x0 + 34, y + 30, z)], [4, 6, 3, 1.4], "brass", exact=12), 60), box((x1 - 44, y + 9, z), (42, 18, 8), "wood", edge=1), box((x1 - 44, y + 9, z + 4.6), (36, 13, 1), "glass", edge=0)]
    return parts + [q for k in range(6) for q in (blob((lerp(x0 + 60, x1 - 78, k / 5), y + 3, z), 2.6, "enamel", 10), blob((lerp(x0 + 60, x1 - 78, k / 5), y + 3.3, z + 2.2), 1.1, "black", 8))]


def urns(rng, x0, x1, y, z):
    parts = [b_(x0, x1, y + 38, y + 40, 2, 13, "wood", 0.3)]
    for k in range(7):
        x = lerp(x0 + 12, x1 - 12, k / 6)
        for h in (0, 40):
            if rng.random() < 0.85:
                parts.append(disc((x, y + h, z), (x, y + h + 24, z), [(0, 4), (1.5, 5), (3, 2.6), (12, 7.4), (18, 6.4), (20, 3.4), (21, 4.4), (24, 0.6)], rng.choice(("brass", "marble", "paint_blue", "darksteel")), 18, (0, 0, 1)))
    return parts


# ---- the arcade, and the police station in it ----

def police_front():
    """300 across and 140 high, its face 16 out, with a way in 90 wide and 112 high. Glazed brick, so that it hoses down."""
    parts = []
    for s in (-1, 1):
        parts += [b_(*sorted((s * 45, s * 150)), 0, 140, -4, 10, "tilewhite", 0), b_(*sorted((s * 57, s * 150)), 0, 46, 8, 14, "tilegreen", 0.6), b_(*sorted((s * 57, s * 150)), 46, 51, 8, 17, "enamel", 0.8), b_(*sorted((s * 45, s * 57)), 0, 112, -4, 17, "paint_navy", 0.8)]
        # A barred window either side, lit, with a ledge.
        parts += [b_(*sorted((s * 76, s * 130)), 60, 100, 9, 11.4, "glow_window", 0), b_(*sorted((s * 72, s * 134)), 55, 60, 8, 19, "enamel", 0.8), b_(*sorted((s * 72, s * 134)), 100, 104, 8, 16, "paint_navy", 0.8)]
        parts += [rod((s * (82 + 10.5 * k), 59, 15), (s * (82 + 10.5 * k), 101, 15), 1.3, "darksteel", 6) for k in range(5)]
        # The lamps: lanterns on brackets, a helmet on top of each.
        parts += [cable([(s * 51, 92, 16), (s * 51, 100, 26), (s * 51, 104, 32)], 1.6, "darksteel", 0.25, 6), b_(*sorted((s * 43, s * 59)), 76, 98, 26, 42, "glow_lamp", 1), b_(*sorted((s * 41.5, s * 60.5)), 73, 77, 24.5, 43.5, "paint_navy", 1), blob((s * 51, 99, 34), (10.5, 8, 10.5), "paint_navy", 10), blob((s * 51, 107.6, 34), (1.8, 2, 1.8), "brass", 8)]
        parts += [b_(s * 51 + d - 1, s * 51 + d + 1, 76, 98, z - 1, z + 1, "paint_navy", 0.2) for d in (-8, 8) for z in (26, 42)]
    parts += [b_(-45, 45, 112, 140, -4, 10, "tilewhite", 0), b_(-150, 150, 114, 134, 8, 17, "paint_navy", 1), b_(-152, 152, 133, 141, 6, 22, "enamel", 1.2), b_(-50, 50, 0, 2, -4, 22, "concrete", 0.5)]
    words, small = text("COMPANY POLICE", 40, 0.44), text("PLEASE WAIT TO BE ARRESTED", 20, 0.4)
    marks = [front(words, (0, 124, 17), 190, CREAM, depth=4, worn=0), front(small, (100, 49, 17), 84, (0.05, 0.05, 0.08), depth=3, worn=0), drip((-110, 133, 17), 40, 4), drip((96, 54, 18), 46, 4)]
    finish(parts, "PoliceFront", 1024, 0.7, 11, (0.4, 0.15, 1), marks, 1.5)


def arcade_roof():
    """One bay of a glass roof: 600 across, 300 along, springing from y = 0 to 150 in the middle. Three panes have gone."""
    n, r, rng = 8, 300, random.Random(9)
    at = lambda k, grow=0: V(-math.cos(math.pi * k / n) * (r + grow), math.sin(math.pi * k / n) * (150 + grow), 0)
    parts = []
    for z in (-150, 0):  # ribs: two flanges and what's between them
        for k in range(n):
            a, b, c, d = at(k), at(k + 1), at(k, -13), at(k + 1, -13)
            parts.append(hull([p + V(0, 0, z + w) for p in (a, b, c, d) for w in (-2, 2)], "iron", 0.4))
            parts.append(hull([p + V(0, 0, z + w) for p in (c, d, at(k, -16), at(k + 1, -16)) for w in (-6, 6)], "paint_green", 0.6))
        parts += [rod(at(1, -14) + V(0, 0, z), at(n - 1, -14) + V(0, 0, z), 2, "iron", 6), rod(at(n // 2, -14) + V(0, 0, z), (0, 40, z), 2, "iron", 6), disc((0, 62, z), (0, 36, z), [(0, 2), (6, 7), (13, 8), (20, 4), (26, 0.6)], "brass", 10)]
    for k in range(n + 1):  # purlins
        parts.append(rod(at(k, -2) + V(0, 0, -150), at(k, -2) + V(0, 0, 150), 2.6, "iron", 6))
    for k in range(n):
        for j in range(4):
            if (k, j) in ((2, 1), (5, 3), (6, 0)):
                # What's left of it, still in the putty.
                e, f, z = at(k), at(k + 1), -150 + 75 * j
                parts += [hull([e + V(0, o, z + d) for d in (4, 30 + 9 * i) for o in (0, 1.4)] + [e.lerp(f, t) + V(0, 0, z + 8 + 14 * i) for t in (0.34, 0.22)], "glass", 0) for i in range(2)]
                continue
            e, f, z = at(k), at(k + 1), -150 + 75 * j
            parts.append(hull([p + V(0, o, z + d) for p in (e, f) for d in (2, 73) for o in (0, 1.6)], "glass", 0))
            parts.append(rod(e + V(0, -1, z), f + V(0, -1, z), 1.2, "iron", 5))
    parts += [b_(s * 300 - 10, s * 300 + 10, -14, 4, -150, 150, "sandstone", 1.4) for s in (-1, 1)]
    finish(parts, "ArcadeRoof", 1024, 0.6, 14, (0.3, -0.5, 1), [], 3)


def arcade_clock():
    """What the arcade keeps time by: 150 across, a face on each side, hung by 90 of chain from the origin. Its hands are."""
    c = V(0, -170, 0)
    parts = [rod((x, 0, 0), (x * 1.4, -98, 0), 1.8, "darksteel", 6) for x in (-26, 26)] + [b_(-34, 34, -3, 3, -6, 6, "brass", 1)]
    parts += [disc(c + V(0, 0, -15), c + V(0, 0, 15), [(0, 62), (2, 74), (10, 76), (20, 76), (28, 74), (30, 62)], "paint_green", 24, (0, 1, 0))]
    parts += [disc(c + V(0, 74, 0), c + V(0, 92, 0), [(0, 20), (4, 22), (8, 10), (14, 8), (18, 2)], "brass", 12, (0, 0, 1)), disc(c + V(0, -74, 0), c + V(0, -100, 0), [(0, 14), (5, 16), (12, 7), (18, 8), (26, 1)], "brass", 12, (0, 0, 1))]
    for s in (-1, 1):
        face = lambda x, y, z: c + V(x * s, y, z * s)
        parts.append(disc(face(0, 0, 14), face(0, 0, 16), [(0, 64), (1.6, 64), (2, 62)], "clockface", 24, (0, 1, 0)))
        for k in range(12):
            a = math.tau * k / 12
            parts.append(box(face(math.sin(a) * 54, math.cos(a) * 54, 17), (3.4 if k % 3 else 6, 10 if k % 3 else 15, 1.6), "ink", rot=rz(-math.degrees(a) * s), edge=0))
        # Ten past four, by somebody's left and somebody else's right: a bone each, and the hand still on the end of it.
        for a, long, k in ((60, 34, 1.5), (125, 20, 1.7)):
            way = V(math.sin(math.radians(a)) * s, math.cos(math.radians(a)), 0)
            parts += bone(c + V(0, 0, 20 * s) - way * 12, c + V(0, 0, 20 * s) + way * long * 0.62, 2.4) + [disc(c + V(0, 0, 20 * s) + way * long * 0.45, c + V(0, 0, 20 * s) + way * long * 0.72, [(0, 4), (4, 4.6), (9, 4)], "peacoat", 10, (0, 0, 1))]
            parts += limp_hand(c + V(0, 0, 20 * s) + way * long * 0.7, way, (0, 0, -s), 0.12, k)
        parts.append(disc(face(0, 0, 18), face(0, 0, 25), [(0, 6), (5, 6), (7, 3)], "brass", 12, (0, 1, 0)))
    words = lines(text("MORROW ARCADE", 26, 0.42), text("IT'S LATER THAN THAT", 16, 0.42), gap=0.5)
    finish(parts, "ArcadeClock", 1024, 0.4, 8, (0.35, 0.05, 1), [front(words, (0, -146, 16.2), 52, INK, depth=2, worn=0), back(words, (0, -146, -16.2), 52, INK, depth=2, worn=0)], 1.4)


def cell_bars():
    """The front of a cell: 120 across and 168 high, flat bars and round ones, and a door in it that's locked. Somebody's
    still asking."""
    parts = [b_(-60, 60, y, y + 7, -3, 3, "darksteel", 0.6) for y in (0, 80, 161)] + [b_(s * 60 - (s > 0) * 6, s * 60 + (s < 0) * 6, 0, 168, -4, 4, "darksteel", 0.8) for s in (-1, 1)]
    parts += [b_(x - 1.9, x + 1.9, *y, -1.9, 1.9, "iron", 0.5) for x in (-46, -35, -24, -4, 7, 18, 29, 40) for y in ((4, 58), (58, 164))]  # in two, or low.py finds both ends and the middle on a rail and takes it for trim
    parts += [b_(-16, -11, 4, 132, 2, 7, "darksteel", 0.6), b_(47, 52, 4, 132, 2, 7, "darksteel", 0.6), b_(-16, 52, 128, 133, 2, 7, "darksteel", 0.6), b_(-20, -2, 66, 92, 2, 12, "iron", 1.2), disc((-11, 80, 12), (-11, 80, 14), [(0, 4), (2, 3.4)], "brass", 10), rod((-11, 74, 12.6), (-11, 84, 12.6), 1, "black", 5)]
    parts += arm((21, 96, -10), (21, 86, 10), (20, 62, 17), (0, -1, 0.15), (0, 0, -1), "canvas", 0.5, 1.1)
    parts += [b_(-58, -24, 104, 124, 3, 4.4, "enamel", 0.3)]
    finish(parts, "CellBars", 512, 0.7, 8, (0.4, 0.15, 1), [front(lines(text("DO NOT", 20, 0.44), text("FEED", 20, 0.44), gap=0.4), (-41, 114, 4.4), 24, (0.45, 0.04, 0.03), depth=2, worn=0)], 1.0)


def bill():
    """A notice pasted up by the company, 26 across and 36 high, from its middle. CityLevel.cs puts the heading on."""
    finish([b_(-13, 13, -18, 18, 0, 1.2, "enamel", 0.2)], "Bill", 256, 0.5, 4, (0.3, 0.2, 1), [front(lines(text("DO NOT READ", 20, 0.4), text("THIS OR ANY", 20, 0.4), text("OTHER NOTICE", 20, 0.4), gap=0.6), (0, -5, 1.2), 21, (0.12, 0.1, 0.1), depth=1, worn=0.1)], 1.0)


def street_lamp():
    """Cast iron, 250 high, with a pair of lanterns nobody has got round to replacing. A light goes at (0, 214)."""
    parts = [disc((0, 0, 0), (0, 206, 0), [(0, 13), (6, 13), (8, 10), (26, 9), (30, 11), (34, 6), (90, 4.6), (94, 6.4), (98, 4.4), (196, 3.2), (200, 6), (206, 3)], "paint_black", 18, (0, 0, 1)), rod((-34, 188, 0), (34, 188, 0), 1.8, "paint_black", 8)]
    parts += [disc((0, 206, 0), (0, 216, 0), [(0, 3), (3, 4.6), (7, 2), (10, 0.5)], "brass", 12, (0, 0, 1))]
    for s in (-1, 1):
        curl = [(s * 34, 188, 0), (s * 40, 194, 0), (s * 36, 200, 0), (s * 31, 197, 0)]
        parts += [cable(curl, 1.3, "paint_black", 0.3, 6), rod((s * 6, 172, 0), (s * 27, 187, 0), 1.2, "paint_black", 6)]
        parts += [disc((s * 34, 187, 0), (s * 34, 181, 0), [(0, 2), (3, 9), (6, 10)], "paint_black", 6, (0, 0, 1), 20), loft([[(s * 34 + math.cos(a) * r, y, math.sin(a) * r) for a in (math.tau * k / 6 for k in range(6))] for y, r in ((181, 8.6), (160, 5.4))], "glow_lamp", 0), disc((s * 34, 160, 0), (s * 34, 154, 0), [(0, 6), (2, 6), (4, 2.4), (6, 0.6)], "paint_black", 6, (0, 0, 1), 20)]
        parts += [rod((s * 34 + math.cos(a) * 9, 181, math.sin(a) * 9), (s * 34 + math.cos(a) * 5.8, 160, math.sin(a) * 5.8), 0.5, "paint_black", 4) for a in (math.tau * k / 6 for k in range(6))]
    finish(parts, "StreetLamp", 512, 0.7, 7, (0.6, 0.2, 1), [drip((4, 180, 3), 60, 2)], 1.0)


def phone_box():
    """54 square and 118 high. The receiver's off the hook, and somebody's still talking."""
    parts = [b_(-27, 27, 0, 5, -27, 27, "concrete", 0.8), b_(-28, 28, 98, 107, -28, 28, "paint_red", 1), b_(-26, 26, 107, 112, -26, 26, "paint_red", 1.6), b_(-21, 21, 112, 116, -21, 21, "paint_red", 1.6)]
    parts += [post((x, 52, z), (7, 94, 7), "paint_red") for x in (-23.5, 23.5) for z in (-23.5, 23.5)]
    for turn in (0, 90, 180, 270):
        side = [b_(-20, 20, 5, 18, 22, 25, "paint_red", 0.6), b_(-20, 20, 92, 98, 22, 25, "paint_red", 0.6)]
        if turn != 180:
            side += [b_(-20, 20, 18, 92, 22.6, 23.2, "glass", 0)] + [b_(x - 0.8, x + 0.8, 18, 92, 22, 24.4, "paint_red", 0.2) for x in (-7, 7)] + [b_(-20, 20, y - 0.8, y + 0.8, 22, 24.4, "paint_red", 0.2) for y in range(27, 90, 9)]
        side += [b_(-18, 18, 99.4, 105.6, 28, 28.8, "glow_window", 0)]
        parts += [moved(o, rot=ry(turn)) for o in side]
    parts += [box((0, 60, -19), (26, 34, 6), "paint_black", edge=0.8), box((0, 66, -14), (18, 16, 6), "darksteel", edge=1), disc((0, 64, -11), (0, 64, -10), [(0, 5), (1, 5)], "steel", 16), cable([(-9, 58, -14), (-13, 36, -8), (-6, 20, 2), (-2, 34, 4)], 0.6, "rubber", 0.2, 5), panel(tube([(-2, 34, 4), (-1, 28, 5), (-2, 22, 4)], [2, 1.2, 2], "black", exact=8), 60)]
    says = text("TELEPHONE", 20, 0.42)
    finish(parts, "PhoneBox", 512, 0.7, 8, (0.6, 0.3, 1), [front(says, (0, 102.5, 28.6), 30, INK, depth=2, worn=0), right(says, (28.6, 102.5, 0), 30, INK, depth=2, worn=0), left(says, (-28.6, 102.5, 0), 30, INK, depth=2, worn=0), drip((-23, 98, 27), 40, 2)], 1.0)


def barrier():
    """A police trestle, 130 across and 42 high."""
    parts = [b_(-65, 65, 30, 42, -2, 2, "trimup", 0.6)] + [hull([(-65 + 26 * k + u, y, z) for u, y in ((0, 30), (13, 30), (20, 42), (7, 42)) for z in (-2.5, 2.5)], "paint_red", 0.2) for k in range(5)]
    parts += [hull([(s * 50 + x, y, z) for x in (-2, 2) for y, z in ((31, d * 1), (31, d * 4), (0, d * 15), (0, d * 19))], "trimup", 0.4) for s in (-1, 1) for d in (-1, 1)] + [box((s * 50, 10, 0), (3, 3, 30), "trim", edge=0.3) for s in (-1, 1)]
    parts += [disc((s * 50, 42, 0), (s * 50, 52, 0), [(0, 3), (2, 4), (7, 4), (10, 1)], "glow_fire", 12, (0, 0, 1)) for s in (-1, 1)]
    says = lines(text("STREET CLOSED", 26, 0.44), gap=0.5)
    finish(parts, "Barrier", 512, 0.6, 7, (0.4, 0.4, 1), [], 0.9)


# ---- the police ----

def star(at, r, mat="signwhite"):
    """The company's M, in a ring, on something that faces +x."""
    x, y, z = at
    parts = [disc((x - 0.4, y, z), (x + 0.4, y, z), [(0, r), (0.8, r)], "paint_cream", 26)]
    m = [(-0.6, -0.5), (-0.55, 0.5), (0, -0.15), (0.55, 0.5), (0.6, -0.5)]
    return parts + [panel(tube([V(x + 0.5, y + b * r, z - a * r) for a, b in m], [(r * 0.1, 0.4)] * 5, "red", up=(1, 0, 0), exact=4), 40)]


def van(body_, band, badge):
    """A Transit of 1965, near enough: 200 long (z), 80 wide and 88 high, its back doors open towards -z. `badge`: made to go on
    its right side, and then its left."""
    parts = []
    for s in (-1, 1):
        parts += [hull([(s * x, y, z) for z, y in ((-96, 14), (-96, 46), (60, 46), (60, 14)) for x in (36, 40)], body_, 1), hull([(s * x, y, z) for z, y in ((-96, 46), (-96, 84), (20, 84), (20, 46)) for x in (35, 39)], body_, 1)]
        parts += [hull([(s * x, y, z) for z, y in ((60, 14), (60, 50), (94, 46), (99, 38), (99, 14)) for x in (20, 39.5)], body_, 2), hull([(s * x, y, z) for z, y in ((20, 80), (20, 84), (34, 84), (56, 52), (51, 52), (32, 79)) for x in (35, 39)], body_, 0.6)]
        parts += [hull([(s * x, y, z) for z, y in ((22, 47), (22, 80), (33, 80), (52, 50), (52, 47)) for x in (37, 37.8)], "glass", 0), b_(s * 40, s * 41, 40, 47, -94, 92, band, 0.2), rod((s * 40, 52, 50), (s * 48, 56, 52), 0.8, "chrome", 6), box((s * 50, 60, 52), (2, 9, 6), "chrome", edge=0.6)]
        parts += [box((s * 40.6, 44, 4), (1.6, 2, 7), "chrome", edge=0.4), box((s * 40.4, 30, 20), (0.6, 52, 0.7), "black", edge=0)]
        parts += [q for z in (-62, 66) for q in wheel(s * 34, z, s, 15)]
        parts += disc_light(s * 26, 36, 99, 7)
        # The back doors, swung wide.
        parts += [hull([(s * 38 + s * o, y, -96 - d) for o, d in ((0, 0), (3, 0), (10, 36), (13, 35)) for y in (18, 80)], body_, 0.8), hull([(s * 38 + s * o, y, -96 - d) for o, d in ((1.6, 6), (4, 6), (8, 30), (11.4, 30)) for y in (54, 74)], "glass", 0)]
        parts += badge((s * 41, 64, -40)) if s > 0 else [moved(o, rot=ry(180)) for o in badge((41, 64, 40))]
    parts += [hull([(x, y, z) for x in (-38, 38) for z, y in ((-96, 82), (-96, 88), (24, 88), (36, 83), (34, 81))], body_, 2), hull([(x, y, z) for x in (-34, 34) for z, y in ((34, 81), (56, 52), (55, 51), (33, 79))], "glass", 0), hull([(x, y, z) for x in (-37, 37) for z, y in ((54, 50), (54, 53), (94, 48), (99, 42), (99, 20), (54, 20))], body_, 2)]
    parts += [b_(-30, 30, 24, 40, 98, 100, "darksteel", 0.5)] + [b_(-28, 28, 26 + 3 * k, 27.4 + 3 * k, 99.6, 101, "chrome", 0) for k in range(5)] + [b_(-40, 40, 12, 18, 99, 105, "chrome", 1), b_(-40, 40, 12, 18, -100, -95, "chrome", 1), b_(-37, 37, 14, 18, -95, 60, "darksteel", 0.4), b_(-35, 35, 18, 84, 14, 17, "darksteel", 0.4)]
    parts += [box((0, 90, 26), (34, 4, 12), "darksteel", edge=0.8)] + [disc((x, 92, 26), (x, 101, 26), [(0, 5), (6, 5), (9, 2.4)], "glow_fire", 14, (0, 0, 1)) for x in (-9, 9)]
    return parts


def police_van():
    """With a bench, and a rack with one thing missing from it."""
    parts = van("paint_navy", "paint_cream", lambda at: star(at, 13))
    parts += [b_(-35, -20, 32, 36, -90, 10, "leather", 1), b_(-34, -21, 18, 32, -88, 8, "darksteel", 0.4), b_(29, 34, 40, 44, -80, 0, "wood", 0.4), b_(29, 34, 64, 68, -80, 0, "wood", 0.4), box((26, 25, -60), (18, 14, 30), "paint_green", edge=0.6), box((26, 25, -26), (18, 14, 30), "paint_green", edge=0.6)]
    says, small = text("COMPANY POLICE", 30, 0.44), text("PROTECTING WHAT'S OURS", 20, 0.4)
    finish(parts, "PoliceVan", 2048, 0.7, 10, (1, 0.4, -0.7), [right(says, (41, 34, -14), 88, CREAM, depth=4, worn=0), left(says, (-41, 34, -14), 88, CREAM, depth=4, worn=0), right(small, (41, 25, -14), 66, CREAM, depth=4, worn=0), left(small, (-41, 25, -14), 66, CREAM, depth=4, worn=0)], 1.1)


def disc_light(x, y, z, r):
    return [disc((x, y, z - 2), (x, y, z + 2), [(0, r + 1), (2, r + 1.6), (4, r)], "chrome", 18), disc((x, y, z + 0.6), (x, y, z + 3), [(0, r - 0.4), (1.6, r * 0.7), (2.4, r * 0.3)], "glow_lamp", 16)]


def armoured_parts():
    """The Saracen's own shape, 1952: six wheels, a coffin of flat plates and a turret. 206 long (z), 100 wide, 96 high."""
    paint_, parts = "paint_navy", []
    parts.append(panel(hull([(s * x, y, z) for s in (-1, 1) for x, y, z in ((40, 26, -98), (40, 26, 72), (30, 34, 103), (49, 48, -100), (49, 48, 60), (38, 50, 100), (40, 76, -92), (38, 74, 38), (30, 62, 66), (30, 56, 100))], paint_, 1.6), 30))
    for s in (-1, 1):
        for z in (-66, -4, 60):
            parts += wheel(s * 42, z, s, 21)
            parts += [disc((s * 49, 21, z), (s * 53, 21, z), [(0, 9), (2, 9), (4, 5)], paint_, 12)]
        parts += [hull([(s * x, y, z) for x in (40, 53) for z, y in ((-99, 47), (-99, 50), (92, 50), (98, 42), (95, 41), (90, 47))], paint_, 0.8)]
        parts += [box((s * 45.6, 62, z), (1.6, 9, 12), "darksteel", rot=rz(s * 17), edge=0.4) for z in (-70, -40, -10)] + [box((s * 47.4, 54, -28), (8, 9, 40), "darksteel", edge=0.8), rod((s * 52, 40, -96), (s * 52, 40, 60), 2.6, "rust", 10)]
        parts += disc_light(s * 34, 52, 98, 5.4) + [box((s * 34, 60, 96), (14, 1.6, 9), paint_, edge=0.3)]
        for o in star((46, 66, 18), 11):
            parts.append(moved(o, rot=rz(17), about=(46, 66, 18)) if s > 0 else moved(moved(moved(o, rot=rz(17), about=(46, 66, 18)), by=(0, 0, -36)), rot=ry(180)))
    parts += [box((0, 64, 88), (40, 12, 1.6), "darksteel", rot=rx(-68), edge=0.4)] + [box((x, 69, 62), (15, 7, 2), "darksteel", rot=rx(-40), edge=0.5) for x in (-20, 0, 20)] + [box((x, 69.4, 63), (11, 3, 1.4), "glass", rot=rx(-40), edge=0) for x in (-20, 0, 20)]
    parts += [box((0, 46, 101.6), (46, 14, 2), "darksteel", edge=0.5)] + [box((-20 + 5 * k, 46, 103), (1.6, 12, 1.4), paint_, edge=0.2) for k in range(9)] + bolts([(x, 76.4, z) for x in (-30, 30) for z in (-80, -50, -20, 10)], 1.4)
    # A ram on the front, for crowds, and the turret.
    parts += [hull([(s * x, y, z) for x, z in ((0, 122), (0, 116), (46, 102), (46, 96)) for y in (18, 44)], "darksteel", 0.8) for s in (-1, 1)] + [hull([(s * (8 + 13 * k) + u, y, 121 - 1.45 * (8 + 13 * k) * 0.3 + o) for u, y in ((-3, 19), (3, 19), (7, 43), (1, 43)) for o in (0, 1.6)], "paint_ochre", 0) for s in (-1, 1) for k in range(3)]
    parts += [panel(hull([(math.cos(a) * r, y, -26 + math.sin(a) * r * 1.1) for a in np.linspace(0, math.tau, 9)[:-1] + 0.39 for r, y in ((25, 76), (24, 86), (17, 94))], paint_, 1), 30), rod((0, 84, -4), (0, 84, 30), 1.6, "darksteel", 10), rod((0, 84, -4), (0, 84, 14), 3, paint_, 10), rod((7, 84, -4), (7, 84, 12), 2.6, "darksteel", 10), disc((0, 94, -30), (0, 97, -30), [(0, 10), (2, 10), (3, 8)], "darksteel", 16, (0, 0, 1))]
    parts += [disc((-14, 94, -34), (-14, 104, -34), [(0, 4), (7, 4), (10, 2)], "glow_fire", 14, (0, 0, 1)), rod((20, 78, -80), (26, 150, -90), 0.5, "darksteel", 5)]
    return parts


def armoured():
    says, small = lines(text("COMPANY", 30, 0.44), text("POLICE", 30, 0.44), gap=0.3), text("HAVE A NICE DAY", 20, 0.4)
    finish(armoured_parts(), "Armoured", 2048, 0.9, 12, (0.7, 0.4, 1), [right(says, (45, 63, -66), 44, CREAM, depth=9, worn=0), left(says, (-45, 63, -66), 44, CREAM, depth=9, worn=0), front(small, (0, 31, 112), 50, CREAM, depth=14, worn=0), drip((50, 46, -40), 24, 2), drip((-50, 46, 20), 24, 2)], 1.3)


def armoured_dead():
    """The same after a rocket: burnt, on its rims, with its lid off."""
    parts = armoured_parts()
    for o in parts:
        for slot in o.material_slots:
            n = slot.material.name.split(".")[0]
            if n not in ("rubber",):
                slot.material = material("rust" if n.startswith("paint") and n != "paint_ochre" else "iron")
        top = max(-0 + v.co.z for v in o.data.vertices)
        middle = sum((v.co.z for v in o.data.vertices), 0) / len(o.data.vertices)
        if middle > 80:
            moved(o, rot=rz(38) @ rx(20), about=(0, 80, -26), by=(34, -16, 4))
        else:
            moved(o, rot=rz(-3.5), by=(0, -6, 0))
    parts += [hull([(math.cos(a) * r + 8, 74 + y, math.sin(a) * r - 20) for a in np.linspace(0, math.tau, 12)[:-1] for r, y in ((27 + 6 * math.sin(a * 5), 1),)] + [(8, 62, -20)], "black", 0)]
    finish(parts, "ArmouredDead", 1024, 0.9, 12, (0.7, 0.4, 1), [], 1.3)


# ---- the square ----

def scaffold():
    """Round the statue: 250 square, two lifts of boards at 120 and 240, 330 high, its front open. For looking at."""
    parts = []
    xs, zs = (-120, -40, 40, 120), (-120, 0, 120)
    parts += [rod((x, 0, z), (x, 330, z), 2.2, "steel", 8) for x in xs for z in zs if not (z == 0 and abs(x) < 100)]
    for y in (118, 238, 316):
        parts += [rod((-128, y, z), (128, y, z), 2.0, "steel", 8) for z in (-120, 120)] + [rod((x, y + 3, -126), (x, y + 3, 126), 2.0, "steel", 8) for x in (-120, 120)]
    parts += [rod((-120, 4, -122), (40, 236, -122), 1.8, "steel", 6), rod((122, 4, -120), (122, 236, 120), 1.8, "steel", 6), rod((-122, 236, -120), (-122, 4, 120), 1.8, "steel", 6)]
    rng = random.Random(3)
    for y in (121, 241):
        for k in range(4):
            parts += [box((rng.uniform(-4, 4), y + 1.6, -118 + 11 * k), (246, 2.6, 10), "crate", edge=0.3), box((s_ := -116 + 11 * k, y + 1.6, 6), (10, 2.6, 226), "crate", edge=0.3) if k < 3 else box((116, y + 1.6, 6), (10, 2.6, 226), "crate", edge=0.3)]
    parts += [disc((x, y - 3, z), (x, y + 3, z), [(0, 3), (1, 3.6), (5, 3.6), (6, 3)], "iron", 8, (0, 0, 1)) for x in (-120, 120) for y in (118, 238, 316) for z in (-120, 120)]
    parts += [rod((s * 9 - 80, 0, 132), (s * 9 - 80, 256, 122), 1.6, "crate", 6) for s in (-1, 1)] + [rod((-89, 12 + 14 * k, 131.6 - 0.55 * k), (-71, 12 + 14 * k, 131.6 - 0.55 * k), 1.1, "crate", 6) for k in range(17)]
    parts += [disc((96, 243, -100), (96, 256, -100), [(0, 6), (13, 7.4), (13, 6.4), (2, 5.4)], "darksteel", 14, (0, 0, 1)), box((60, 246, -104), (20, 5, 10), "paint_ochre", rot=ry(20), edge=0.8)]
    finish(parts, "Scaffold", 1024, 0.7, 9, (0.6, 0.35, 1), [], 1.4)


def plinth():
    """What the likeness stands on: 150 square and 84 high."""
    parts = [b_(-90, 90, 0, 14, -90, 90, "marble", 2), b_(-80, 80, 14, 24, -80, 80, "marble", 2), b_(-68, 68, 24, 74, -68, 68, "marble", 1.6), b_(-74, 74, 74, 84, -74, 74, "marble", 2), box((0, 49, 68.6), (100, 34, 2), "brass", edge=0.6)]
    says = lines(text("TOM MORROW", 40, 0.44), text("ALWAYS A DAY AWAY", 24, 0.4), text("PAID FOR BY YOU", 18, 0.4), gap=0.5)
    finish(parts, "Plinth", 512, 0.6, 12, (0.5, 0.4, 1), [front(says, (0, 49, 70), 58, INK, depth=3, worn=0)], 1.4)


ALL = {
    "prow": prow, "rubble": rubble, "fish_stall": fish_stall, "customs": customs, "street_lamp": street_lamp, "phone_box": phone_box, "barrier": barrier, "police_van": police_van,
    "armoured": armoured, "armoured_dead": armoured_dead, "scaffold": scaffold, "plinth": plinth,
    "terrace_a": lambda: terrace("TerraceA", "sootbrick", "sandstone", 3), "terrace_b": lambda: terrace("TerraceB", "brickwork", "plaster", 8, 4), "terrace_c": lambda: terrace("TerraceC", "sandstone", "marble", 14, 3, True),
    "shop_meats": lambda: shopfront("ShopMeats", "MORROW & MORROW BUTCHERS", "YOU'LL NEVER GUESS", "paint_red", meats),
    "shop_bread": lambda: shopfront("ShopBread", "YESTERDAY'S BREAD", "BAKED BY MORROW", "paint_ochre", loaves, -1),
    "shop_gowns": lambda: shopfront("ShopGowns", "MORROW BRIDAL", "WORN ONCE. MOSTLY", "paint_cream", gowns),
    "shop_pawn": lambda: shopfront("ShopPawn", "LIFELINE PAWN", "WE TAKE ARMS AND LEGS", "paint_green", pledges, -1),
    "shop_pawn_open": lambda: shopfront("ShopPawnOpen", "LIFELINE PAWN", "WE TAKE ARMS AND LEGS", "paint_green", pledges, -1, open_=True),
    "police_front": police_front, "arcade_roof": arcade_roof, "arcade_clock": arcade_clock, "cell_bars": cell_bars, "bill": bill,
    "shop_urns": lambda: shopfront("ShopUrns", "TOM MORROW & SON FUNERALS", "SEE YOU SOON", "paint_navy", urns),
}
