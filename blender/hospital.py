"""Morrow General: what the public sees, mint and chrome and sunlight, and what's kept downstairs. Everything faces +z and
stands on the origin; the sizes match the plain boxes the game collides with (HospitalLevel.cs)."""
from city import b_, van
from glyphs import lines, text
from heart import muscle
from props import CREAM, INK, WHITE, finish, front, left, right
from remains import *
from scenery import disc, rod
from ship import cable, ring
from tower import sunrise
from weather import drip, stamp

MINT, CHROME = "paint_ward", "chrome"
GREEN = (0.05, 0.16, 0.12)
UP = dict(up=(0, 0, 1))


def label(says, at, wide, colour=INK, depth=2, tilt=0.0):
    """Printed on something lying flat, to be read from +z."""
    return stamp(says, at, (-math.cos(tilt), 0, math.sin(tilt)), (0, 0, -1), wide, colour, depth, worn=0)


def castor(x, z, r=3.2):
    return [disc((x - 1, r, z), (x + 1, r, z), [(0, r * 0.8), (0.4, r), (1.6, r), (2, r * 0.8)], "rubber", 12), hull([(x + s * 1.5, y, z + d) for s in (-1, 1) for y, d in ((r * 0.8, -1), (r * 2.4, -1.6), (r * 2.4, 1.2))], "steel", 0.3)]


def rail_of(points, r=0.9, mat=CHROME):
    return [cable(points, r, mat, 0.25, 8)]


def mound(feet, head, wide, high, mat="sheet", seed=1, base=0.0):
    """A sheet over somebody lying along z: toes, knees, hands, chest, and a face you'd rather not see."""
    rows, n, rng = [], 26, random.Random(seed)
    long = head - feet
    shape = ((0, 0.5), (0.04, 1.0), (0.09, 0.92), (0.14, 0.52), (0.3, 0.5), (0.4, 0.62), (0.5, 0.66), (0.6, 0.62), (0.7, 0.86), (0.8, 0.78), (0.86, 0.5), (0.9, 0.72), (0.95, 0.8), (0.985, 0.55), (1.0, 0.1))
    for t, h in ((t, h) for t, h in curve(shape, 0.02)):
        row = []
        for k in range(n + 1):
            u = lerp(-1, 1, k / n)
            body = math.exp(-(u / (0.5 if t < 0.86 else 0.3)) ** 4)
            two = 1 - 0.42 * math.exp(-(u / 0.12) ** 2) * (t < 0.42)
            y = base + 0.6 + high * h * body * two + 0.35 * math.sin(9 * u + 23 * t + seed) * (1 - body)
            row.append(V(u * wide, y if abs(u) < 0.98 else base - 7 - 1.5 * math.sin(t * 17 + seed + u), feet + long * t))
        rows.append(row)
    m = n + 1
    cloth = make("sheet", [q for r in rows for q in r], [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(rows) - 1) for k in range(n)], mat)
    return panel(thicken(cloth, 0.5), 60)


# ---- upstairs ----

def frame_bed(parts):
    """38 wide, 84 long (its head's at -z), its mattress at 26 and its rail at 48."""
    for z, high in ((-41, 48), (41, 38)):
        parts += rail_of([(-17, 6, z), (-17, high - 3, z), (-14, high, z), (14, high, z), (17, high - 3, z), (17, 6, z)], 1.2, "signwhite") + [q for x in (-17, 17) for q in castor(x, z)]
        parts += [rod((x, 20, z), (x, high, z), 0.6, "signwhite", 7) for x in (-10, -3.4, 3.4, 10)] + [rod((-17, 20, z), (17, 20, z), 0.9, "signwhite", 8)]
    parts += [b_(-18, 18, 17, 19, -41, 41, "steel", 0.4), b_(-18, 18, 19, 26, -40, 40, "starched", 2.2)]
    # The notes, on the foot of it.
    parts += [box((0, 30, 43), (11, 14, 0.8), "crate", rot=rx(-6), edge=0.2), box((0, 29.4, 43.6), (9.6, 11.6, 0.4), "sheet", rot=rx(-6), edge=0), box((0, 36.4, 43.1), (5, 1.6, 1.4), "steel", edge=0.3)]
    return parts


def notes(*words):
    return front(lines(*(text(w, 24, 0.44) for w in words), gap=0.4), (0, 30, 43.9), 8.4, INK, depth=1.5, worn=0)


def ward_bed():
    """Made, with corners you could cut yourself on."""
    parts = frame_bed([]) + [b_(-19, 19, 20, 27.4, -14, 40.6, "starched", 1.6), b_(-19.3, 19.3, 24, 28, -20, -12, MINT, 1.2), blob((0, 29, -31), (13, 3.6, 7), "starched", 14, rough=0.06)]
    finish(parts, "WardBed", 1024, 0.5, 6, (0.8, 0.5, 1), [notes("BED FREE", "STILL WARM")], 1)


def taken_bed():
    """And one that isn't: covered, all the way up, with its chart filled in to the end."""
    parts = frame_bed([]) + [mound(38, -36, 21, 11, "starched", 3, 26)]
    finish(parts, "TakenBed", 1024, 0.5, 6, (0.8, 0.5, 1), [notes("DOING WELL", "DISCHARGE", "TUESDAY")], 1)


def trolley():
    """What they wheel you about on: 26 wide, 78 long, its pad at 33, and a rail at each end at 40. Two straps, undone."""
    parts = [b_(-12, 12, 28, 30, -38, 38, "steel", 0.5), b_(-12.4, 12.4, 30, 33.4, -37, 37, "gasblack", 1.3)]
    for z in (-34, 34):
        parts += rail_of([(-11, 8, z), (-11, 28, z)], 1.1) + rail_of([(11, 8, z), (11, 28, z)], 1.1) + [q for x in (-11, 11) for q in castor(x, z, 4.4)] + [rod((-11, 12, z), (11, 12, z), 0.8, CHROME, 8)]
        e = math.copysign(41, z)
        parts += rail_of([(-11, 28, z), (-11, 36, e), (-8, 40, e), (8, 40, e), (11, 36, e), (11, 28, z)], 0.9)
    parts += [rod((s * 11, 12, -34), (s * 11, 12, 34), 0.8, CHROME, 8) for s in (-1, 1)] + [b_(-10, 10, 12.6, 13.6, -30, 30, "steel", 0.2), disc((3, 13.6, 14), (3, 31, 14), [(0, 3), (0.6, 3.4), (12, 3.4), (14, 2), (17, 1.2)], "cylinder", 14, (0, 0, 1))]
    for z, s in ((-16, 1), (14, -1)):
        parts.append(panel(tube([(-s * 12.6, 31, z), (-s * 12.9, 33.6, z), (-s * 4, 34, z), (s * 6, 34.1, z + 2), (s * 12.8, 33.6, z + 3), (s * 14, 27, z + 4), (s * 13.6, 21, z + 3)], [(0.3, 1.6)] * 7, "leather", up=(0, 0, 1), exact=6), 50))
        parts.append(box((s * 13.8, 21, z + 3), (0.8, 3, 4), CHROME, edge=0.2))
    finish(parts, "Gurney", 1024, 0.6, 6, (0.9, 0.5, 1), [], 1)


def theatre_table():
    """26 wide, 80 long (its head's at -z), its pad at 38: one fat leg, arms out to both sides, and straps that go with each."""
    parts = [disc((0, 0, 0), (0, 30, 0), [(0, 18), (2, 19), (4, 17), (5, 9), (20, 8), (21, 9.4), (30, 9.4)], CHROME, 20, (0, 0, 1)), b_(-13, 13, 30, 33, -30, 40, "steel", 0.6), b_(-13, 13, 33, 38, -24, 6, "gasblack", 1.6), b_(-13, 13, 33, 38, 7, 40, "gasblack", 1.6), b_(-7, 7, 34, 38.6, -40, -26, "gasblack", 1.8)]
    parts += [box((s * 24, 35, -14), (24, 3.4, 8), "gasblack", rot=ry(-s * 14), edge=1.2) for s in (-1, 1)] + [box((s * 24, 32.6, -14), (22, 1.6, 5), "steel", rot=ry(-s * 14), edge=0.3) for s in (-1, 1)]
    for s in (-1, 1):  # undone, in a hurry
        parts.append(panel(tube([(s * 25, 36.4, -18.6), (s * 28, 37.6, -17), (s * 30, 37.4, -12), (s * 31, 33, -9), (s * 30.6, 26, -8.4)], [(0.3, 1.4)] * 5, "leather", up=(1, 0, 0), exact=6), 50))
        parts.append(panel(tube([(s * 13.2, 34, 24), (s * 13.6, 38.5, 24), (s * 6, 39.2, 25 + s), (s * 3, 42, 26 + s), (s * 6, 43, 27 + s)], [(0.3, 1.5)] * 5, "leather", up=(0, 0, 1), exact=6), 50))
    parts += [disc((9.6, 14 + k * 5, 0), (16, 14 + k * 5, 4), [(0, 1), (5, 1), (5.4, 2.4), (7.6, 2.4)], "gasblack", 10) for k in range(2)]
    finish(parts, "TheatreTable", 1024, 0.5, 7, (0.9, 0.6, 1), [drip((12.9, 37, 12), 14, 2), drip((-13, 37, -6), 20, 5)], 1)


def theatre_lamp():
    """Seven lights in a dish, hung from the origin: 74 across, its face 84 down."""
    c = V(0, -78, 0)
    parts = [disc((0, 0, 0), (0, -8, 0), [(0, 9), (2, 10), (6, 8), (8, 3)], "signwhite", 18, (0, 0, 1)), rod((0, -6, 0), (0, -40, 0), 2.2, CHROME, 12)] + rail_of([(0, -38, 0), (26, -42, 0), (38, -54, 0), (37, -76, 0)], 1.8, CHROME) + [disc((34, -76, 0), (41, -76, 0), [(0, 3.4), (7, 3.4)], "steel", 12)]
    parts += [disc(c + V(0, 9, 0), c - V(0, 6, 0), [(0, 10), (1, 16), (4, 30), (9, 36), (13, 37), (15, 36), (15, 33.4), (11, 32)], "signwhite", 32, (0, 0, 1))]
    for k in range(7):
        a = math.tau * k / 6
        at = c + (V(math.cos(a) * 21.5, 0, math.sin(a) * 21.5) if k < 6 else V(0, 0, 0))
        parts += [disc(at - V(0, 1, 0), at - V(0, 6.4, 0), [(0, 9.6), (3.4, 9.8), (5.4, 9)], CHROME, 18, (0, 0, 1)), disc(at - V(0, 3, 0), at - V(0, 5.9, 0), [(0, 8.4), (2.2, 8.2), (2.9, 7)], "glow_cold", 18, (0, 0, 1))]
    parts += [disc(c - V(0, 5, 0), c - V(0, 14, 0), [(0, 1.5), (9, 1.3)], "starched", 10, (0, 0, 1))]
    finish(parts, "TheatreLamp", 1024, 0.5, 8, (0.6, -0.5, 1), [], 1.2)


def drip_stand():
    """24 across and 78 high, with two bags on it. One's yours."""
    parts = [rod((0, 3, 0), (0, 76, 0), 0.9, CHROME, 9)] + [q for k in range(5) for a in (math.tau * k / 5,) for q in (rod((0, 5, 0), (math.sin(a) * 11, 3.6, math.cos(a) * 11), 0.9, CHROME, 7), *castor(math.sin(a) * 11, math.cos(a) * 11, 1.8))]
    parts += rail_of([(-8, 74, 0), (-7, 77, 0), (7, 77, 0), (8, 74, 0)], 0.6)
    for x, mat in ((-8, "gore"), (8, "plastic")):
        parts += [blob((x, 65, 0), (3.6, 6, 1.5), mat, 14), box((x, 72, 0), (5, 1.6, 0.7), "plastic", edge=0.2), box((x, 65, 1.5), (4, 4.6, 0.4), "sheet", edge=0)] + rail_of([(x, 59, 0), (x * 0.9, 50, 1.2), (x * 0.3, 42, 2), (x * 0.5, 30, 3), (x * 0.2, 24, 6)], 0.35, mat)
    parts += [box((0, 44, 1.4), (4, 6, 3), "signwhite", edge=0.5)]
    finish(parts, "DripStand", 512, 0.5, 5, (0.5, 0.3, 1), [], 0.6)


def monitor():
    """A heart monitor on a trolley: 24 across, 18 deep, 54 high. It's never seen one like yours."""
    parts = [q for x in (-9, 9) for z in (-7, 7) for q in (*castor(x, z, 2.2), rod((x, 4, z), (x, 34, z), 0.8, CHROME, 7))] + [b_(-11, 11, y, y + 1.4, -8, 8, "steel", 0.3) for y in (12, 33)]
    parts += [b_(-11, 11, 34.6, 53, -8, 7, MINT, 1.2), b_(-9.6, 4.6, 38, 51, 6.6, 7.8, "darksteel", 0.5), b_(-8.8, 3.8, 39, 50.2, 7.2, 8.2, "ink", 0.8)]
    beat = [(-8.4, 44), (-5.6, 44), (-5.0, 45), (-4.4, 44), (-3.9, 42.8), (-3.2, 49), (-2.5, 41), (-1.9, 44), (-0.8, 45.2), (0, 44), (3.5, 44)]
    parts.append(panel(tube([(x, y, 8.3) for x, y in beat], [(0.3, 0.12)] * len(beat), "glow_cold", up=(0, 0, 1), exact=4), 30))
    parts += [disc((7.6, y, 7), (7.6, y, 8.6), [(0, 1.3), (1.2, 1.2), (1.6, 0.8)], "gasblack", 12) for y in (48, 44, 40)] + [box((7.6, 36.6, 7.2), (4, 1.2, 0.6), "red", edge=0.1), b_(-7, 7, 13.4, 20, -6, 6, "steel", 0.5)]
    parts += rail_of([(-10, 37, 7.5), (-13, 30, 11), (-14, 20, 12), (-12, 14, 14)], 0.4, "gasblack")
    finish(parts, "Monitor", 512, 0.5, 5, (0.4, 0.25, 1), [], 0.7)


def ward_screen():
    """Three folds of mint cloth in a frame on wheels: 84 across, 20 deep and 70 high."""
    parts, x, z = [], -40.0, -6.0
    for k in range(3):
        to = (x + 26.5, z + (12 if k % 2 == 0 else -12))
        parts += rail_of([(x, 6, z), (x, 70, z), (to[0], 70, to[1]), (to[0], 6, to[1])], 0.9, "signwhite") + [q for p in ((x, z), to) for q in castor(*p, 2)] + [rod((x, 12, z), (to[0], 12, to[1]), 0.7, "signwhite", 7)]
        a, b = V(x, 68, z), V(to[0], 68, to[1])
        n, out = 24, V(-(b - a).z, 0, (b - a).x).normalized()
        rows = [[a.lerp(b, 0.03 + 0.94 * i / n) + out * (1.1 * math.sin(i * math.tau / 4) * (0.6 + 0.4 * j / 9)) - V(0, 54 * j / 9 + (0.8 * math.sin(i * 1.3) if j == 9 else 0), 0) for i in range(n + 1)] for j in range(10)]
        cloth = make("cloth", [q for r in rows for q in r], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(9) for i in range(n)], "gown")
        parts.append(panel(thicken(cloth, 0.35), 60))
        x, z = to[0] + 1, to[1]
    finish(parts, "WardScreen", 1024, 0.5, 6, (0.3, 0.3, 1), [], 0.9)


def scanner():
    """The magnet: 190 across, 160 high and 110 deep, with a hole through it 64 across, its middle at 74, and a couch that runs
    in on rails from +z. It's the first one in the country, and nobody's been able to get the cutlery trolley off it."""
    c = V(0, 74, 0)
    n = 48
    outer = lambda a, z: (math.copysign(abs(math.cos(a)) ** 0.62, math.cos(a)) * 92, 78 + math.copysign(abs(math.sin(a)) ** 0.62, math.sin(a)) * 78, z)
    inner = lambda a, r, z: (c.x + math.cos(a) * r, c.y + math.sin(a) * r, z)
    ang = [math.tau * k / n for k in range(n)]
    rows = [[inner(a, 33, -50) for a in ang], [inner(a, 40, -55) for a in ang], [outer(a, -55) for a in ang], [tuple(V(*outer(a, 0)) + V(0, 0, -48)) for a in ang], [outer(a, 48) for a in ang], [tuple(V(*outer(a, 55)).lerp(c + V(0, 0, 55), 0.05)) for a in ang], [inner(a, 46, 55) for a in ang], [inner(a, 38, 52) for a in ang], [inner(a, 33, 44) for a in ang]]
    rows.append(rows[0])
    v = [q for r in rows for q in r]
    drum = panel(make("drum", v, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(rows) - 1) for k in range(n)], "signwhite"), 40)
    parts = [drum, ring(c + V(0, 0, 53.5), 42, 2.2, MINT, None, 40), b_(-70, 70, 0, 12, -46, 46, "darksteel", 1.5)]
    parts += [ring(c + V(0, 0, z), 33.4, 1.0, "brass", None, 36) for z in (-30, -10, 10, 30)]
    # The couch, out.
    parts += [b_(-16, 16, 0, 34, 76, 112, MINT, 1.6), b_(-13, 13, 46, 48, -20, 150, "steel", 0.4), b_(-15, 15, 48, 51, 40, 150, "gasblack", 1.4), b_(-12, 12, 34, 46, 80, 108, "steel", 0.8), blob((0, 52.6, 60), (8, 2.6, 6), "starched", 12)]
    # What's stuck to it: forks, a kidney dish, a wheelchair's wheel, a crutch.
    rng = random.Random(8)
    for k in range(16):
        a, r = rng.uniform(-0.5, 3.6), rng.uniform(50, 70)
        p = c + V(math.cos(a) * r, math.sin(a) * r, 55.8)
        d = V(math.cos(a + rng.uniform(-0.6, 0.6)), math.sin(a + rng.uniform(-0.6, 0.6)), 0)
        parts += [rod(p - d * 4.5, p + d * 3, 0.5, "honed", 6), box(p + d * 4.4, (2, 2.6, 0.5), "honed", rot=rz(math.degrees(math.atan2(d.y, d.x)) - 90), edge=0.1)]
    parts += [ring(c + V(-62, 22, 58), 15, 1.2, CHROME, None, 26), ring(c + V(-62, 22, 59), 17, 0.7, "rubber", None, 26)] + [rod(c + V(-62, 22, 58), c + V(-62 + 15 * math.cos(a), 22 + 15 * math.sin(a), 58), 0.3, CHROME, 5) for a in (math.tau * k / 10 for k in range(10))]
    parts += [rod((64, 32, 57.5), (78, 104, 57.5), 1.1, CHROME, 8), box((79, 106, 57.5), (11, 3, 3), "gasblack", rot=rz(11), edge=0.8), box((70, 64, 57.5), (9, 2, 2.4), "gasblack", rot=rz(11), edge=0.5)]
    parts += [disc((58, 126, 55), (58, 126, 59), [(0, 5), (1, 6), (4, 7)], "honed", 18)]
    parts += sunrise(0, 130, 54.6, 15, "brass", 9, 1.2)
    warn = lines(text("NO METAL", 30, 0.5), text("THIS MEANS YOU", 20, 0.42), gap=0.5)
    finish(parts, "Scanner", 2048, 0.5, 10, (0.55, 0.3, 1), [front(warn, (0, 22, 47), 54, INK, depth=6, worn=0)], 1.6)


def light_box():
    """An X-ray, lit, on a wall: 38 across and 46 high, its back at z = 0. Two lungs, and where the other thing should be, a
    gap with a coat hanger's worth of ribs round it."""
    parts = [b_(-19, 19, -23, 23, 0, 4, "signwhite", 0.8), b_(-16.6, 16.6, -20.6, 20.6, 3.6, 4.6, "glow_cold", 0)]
    film = lambda pts, w: panel(tube([(x, y, 5.0) for x, y in pts], [(w, 0.25)] * len(pts), "gasblack", up=(0, 0, 1), exact=4), 30)
    for s in (-1, 1):
        for k in range(7):
            y = 12.5 - 4.3 * k
            w = 11.5 + 1.2 * math.sin(k / 6 * math.pi) * 2
            parts.append(film([(s * 1.6, y + 2.2), (s * w * 0.55, y + 2.4), (s * w * 0.9, y), (s * w, y - 2.6), (s * w * 0.8, y - 4.6)] if k < 6 else [(s * 1.6, y + 2), (s * 7, y + 1), (s * 9, y - 2)], 0.62))
        parts.append(film([(s * 1, 15.5), (s * 7, 17.6), (s * 14.4, 16.6)], 0.8))
    parts += [box((0, 15 - 2.7 * k, 5), (3, 1.9, 0.4), "gasblack", edge=0.1) for k in range(13)]
    parts += [b_(-16.6, 16.6, -20.6, -19.6, 4.4, 5.2, "gasblack", 0), box((11, -17, 5), (8, 3, 0.3), "sheet", edge=0)]
    finish(parts, "LightBox", 512, 0.4, 4, (0.3, 0.1, 1), [front(text("L. DAY", 24, 0.45), (11, -17, 5.3), 6.4, INK, depth=0.6, worn=0)], 0.5)


def in_hands():
    """In the middle of the hall: a pair of hands, sixteen feet of them with the cuffs, holding a heart out to everybody who comes
    in. 190 across, 120 deep and 250 high on its block. YOU'RE IN OUR HANDS, it says."""
    heart = moved(muscle("marble"), rot=ry(180))
    thin(heart, 2600)
    parts, c = [heart], (0, -0.5, 0)
    for s in (-1, 1):
        wrist, elbow = (s * 2.3, -5.2, 0.5), (s * 2.5, -11, 0.4)
        h = Hand((s * 0.1, -0.9, 0), (0, 0.35, 1), (s, -0.45, 0), (-s * 0.1, -0.5, 1) if s > 0 else (0.1, -0.5, 1), (1.62, 1.35), wrist, elbow, sweep=(128, 136, 138, 130), start=46, thumb=(-42, -96), thumb_rise=1.5, scale=1.1, spread=0.06)
        parts += [o for o in h.build("In" + str(s), sleeve=None, rotten=False, skin="marble")]
        parts += [panel(loft([[(s * 2.43 + math.cos(a) * r, y, 0.45 + math.sin(a) * r * 0.9) for a in (math.tau * k / 24 for k in range(24))] for y, r in ((-7.1, 1.35), (-7.0, 1.5), (-8.6, 1.55), (-8.7, 1.75), (-10.6, 1.9))], "marble", 0), 50), blob((s * 2.43 + s * 1.3, -7.9, 0.45), 0.2, "gilt", 10)]
    for o in parts:
        for m in o.material_slots:
            if m.material.name.startswith("nail"):
                m.material = material("marble")
    k = 15.5
    parts = [moved(moved(o, scale=k), by=(0, 218, 0)) for o in parts]
    parts += [hull([(s * (80 - d), y, t * (52 - d)) for s in (-1, 1) for t in (-1, 1) for y, d in ((0, 0), (12, 0))], "marbledark", 1.5), hull([(s * 70, y, t * 42) for s in (-1, 1) for t in (-1, 1) for y in (12, 54)], "marbledark", 2), hull([(s * (76 - d), y, t * (48 - d)) for s in (-1, 1) for t in (-1, 1) for y, d in ((54, 4), (58, 0), (64, 0))], "marbledark", 1)]
    parts += sunrise(0, 28, 42.5, 9, "brass", 9, 1)
    finish(parts, "InHands", 2048, 0.35, 14, (0.45, 0.2, 1), [front(text("YOU'RE IN OUR HANDS", 40, 0.46), (0, 46, 43), 120, (0.72, 0.5, 0.2), depth=3, worn=0), front(text("AND THEY'RE IN OUR HANDS", 30, 0.44), (0, 19, 43), 66, (0.72, 0.5, 0.2), depth=3, worn=0)], 2.2)


def property_shelf():
    """Patients' property: 132 across, 24 deep and 90 high, in pigeonholes. Hats, teeth, a leg."""
    parts, rng = [b_(-66, 66, 0, 90, -12, -10, "wood", 0.3)], random.Random(21)
    parts += [b_(-66, 66, y, y + 2, -12, 12, "wood", 0.4) for y in (0, 22, 44, 66, 88)] + [b_(x - 1, x + 1, 0, 90, -12, 12, "wood", 0.3) for x in (-65, -39, -13, 13, 39, 65)]
    for i in range(5):
        for j in range(4):
            x, y, what = -52 + 26 * i, 2 + 22 * j, (i * 3 + j * 5) % 9
            if what in (0, 5):  # a hat
                parts += [disc((x, y, 0), (x, y + 7, 0), [(0, 9), (0.8, 9), (1, 5.6), (6, 5), (7, 3)], rng.choice(("felt", "tweed", "capcloth")), 16, (0, 0, 1)), disc((x, y + 1, 0), (x, y + 2.4, 0), [(0, 5.8), (1.4, 5.7)], "red", 16, (0, 0, 1))]
            elif what in (1, 6):  # shoes
                parts += [hull([(x + s * 4 + u, y + h, z) for u in (-2.2, 2.2) for h, z in ((0, -8), (0, 8), (3, 8.4), (4.5, 2), (7, -3), (7, -8))], "boot", 1) for s in (-1, 1)]
            elif what == 2:  # somebody's leg
                parts += [rod((x - 6, y + 3.4, 2), (x + 7, y + 4.6, 0), 2.6, "living", 10), hull([(x - 6 + u, y + h, 2 + z) for u in (-2.4, 1.6) for h, z in ((0.4, -2), (0.4, 7), (3, 7), (6.6, 1), (6.6, -2))], "living", 1), disc((x + 7, y + 4.6, 0), (x + 10, y + 4.9, -0.2), [(0, 2.9), (3, 3.3)], "leather", 12)]
            elif what in (3, 7):  # folded
                parts += [b_(x - 9, x + 9, y + 2.2 * k, y + 2.1 + 2.2 * k, -7, 9 - k, rng.choice(("tweed", "blazer", "shirt", "mac", "duster")), 0.9) for k in range(4)]
            elif what == 4:  # teeth, in a glass
                parts += [disc((x, y, 2), (x, y + 8, 2), [(0, 2.8), (0.3, 3), (8, 3.4), (8, 3.1)], "glass", 14, (0, 0, 1)), blob((x, y + 4, 4.2), (2, 1.2, 1.3), "enamel", 10)] + [blob((x - 6, y + 2, 4), 2, "eyewhite", 10), blob((x - 6, y + 2.3, 5.6), 0.9, "iris", 8)]
            else:  # a case
                parts += [b_(x - 10, x + 10, y, y + 13, -5, 5, "leather", 1.2), b_(x - 10.3, x + 10.3, y + 8, y + 9, -5.2, 5.2, "brass", 0.2)] + rail_of([(x - 3, y + 13, 0), (x - 3, y + 15, 0), (x + 3, y + 15, 0), (x + 3, y + 13, 0)], 0.5, "leather")
            parts.append(box((x + 4, y - 1, 12.3), (7, 1.8, 0.4), "sheet", edge=0))
    finish(parts, "PropertyShelf", 1024, 0.6, 7, (0.4, 0.3, 1), [front(text("THEY WON'T BE BACK FOR IT", 24, 0.44), (-30, 89, 12), 50, CREAM, depth=1.5, worn=0)], 1)


def waited():
    """A chair, 24 across, 30 deep and 54 high, and somebody who took a ticket."""
    parts = [b_(-11, 11, 16, 18.4, -9, 10, MINT, 0.9), box((0, 29, -11), (22, 18, 1.8), MINT, rot=rx(-9), edge=0.8)] + [q for x in (-10.6, 10.6) for q in rail_of([(x, 0, 11), (x, 16, 9), (x, 16.4, -9), (x, 38, -12.4)], 0.8) + rail_of([(x, 16, -8), (x, 0, -13)], 0.8)]
    # Bones, in what's left of a good suit.
    parts += [bone((s * 3.4, 20, -5), (s * 5, 20.5, 11), 1.3) for s in (-1, 1)] + [[bone((s * 5, 20.5, 11), (s * (4.4 + (s > 0)), 2.5, 9 + 3 * (s > 0)), 1.1)] for s in (-1, 1)]
    flat = []
    for p in parts:
        flat += p if isinstance(p, list) else [p]
    parts = [q for p in flat for q in (p if isinstance(p, list) else [p])]
    parts += [hull([(s * 5 + u, h, 9 + z + 3 * (s > 0)) for u in (-1.9, 1.9) for h, z in ((0, -3), (0, 7), (2, 7), (4.4, 0), (4.4, -3))], "patent", 0.9) for s in (-1, 1)]
    spine = [V(0, 20 + 2.2 * k, -6.4 - 0.18 * k * (1 if k < 5 else 0.3)) for k in range(9)]
    parts += [box(q, (2.4, 1.7, 2.2), "bone", edge=0.4) for q in spine]
    for k in range(6):
        y, w = 27 + 1.9 * k, 5.6 - 0.22 * abs(k - 2.4) ** 1.6
        parts += [cable([(s * 0.8, y + 0.6, -7.4), (s * w, y + 0.2, -6), (s * (w + 0.3), y - 0.6, -3), (s * 2, y - 1.4, -0.6)], 0.5, "bone", 0.3, 5) for s in (-1, 1)]
    parts += [hull([(s * x, y, z) for s in (-1, 1) for x, y, z in ((6.9, 38, -7), (6.9, 38, -3.6), (7.8, 26, -8), (1.6, 38, -9))], "slacks", 1)] + [panel(tube([(s * 7.2, 37.6, -5), (s * 9, 29, -4), (s * 6.4, 22.6, 3)], [(2.1, 2.3), (1.9, 2.1), (1.7, 1.9)], "slacks", exact=9), 60) for s in (-1, 1)]
    for s in (-1, 1):
        parts += limp_hand((s * 6, 22.4, 4), (-s * 0.35, -0.15, 1), (0, -1, 0), 0.25, 0.9, "bone")
    parts += skull((1.2, 43.5, -2.6), 0.95, rx(24) @ rz(-14)) + [box((-2.6, 23.4, 9.6), (3.6, 0.3, 5), "red", rot=rx(8) @ ry(14), edge=0)]
    parts.append(cable([(-1, 38, -4), (4, 44, -2), (6, 47, 0), (2, 48.6, -4)], 0.16, "sheet", 0.4, 4))
    finish(parts, "Waited", 1024, 0.6, 5, (0.5, 0.3, 1), [], 0.7)


def flowers():
    """A vase of them, 16 across and 24 high. The card's from all at Morrow."""
    rng = random.Random(3)
    parts = [disc((0, 0, 0), (0, 10, 0), [(0, 2.6), (0.5, 3.4), (5, 4.4), (8, 2.8), (10, 3.4), (10, 2.8)], "glass", 18, (0, 0, 1))]
    for k in range(9):
        a, out = k * 2.4, rng.uniform(2, 7)
        top = V(math.cos(a) * out, rng.uniform(15, 23), math.sin(a) * out)
        parts.append(cable([(0, 8, 0), tuple(top * 0.5 + V(0, 5, 0)), tuple(top)], 0.25, "leaves", 0.3, 4))
        mat = ("red", "gilt", "eyewhite")[k % 3]
        parts += [blob(top, 0.9, "gilt" if k % 3 != 1 else "red", 8)] + [blob(top + V(math.cos(b) * 1.5, 0.1, math.sin(b) * 1.5), (1.1, 0.35, 1.1), mat, 7) for b in (math.tau * j / 6 for j in range(6))]
        parts.append(hull([tuple(top * 0.5 + V(0, 4, 0)), tuple(top * 0.7 + V(1.4, 4.6, 0.6)), tuple(top * 0.85 + V(3.2, 3, 1.5)), tuple(top * 0.7 + V(1.4, 3.6, 1.8))], "leaves", 0))
    parts += [box((3, 8, 4.6), (5, 3.4, 0.2), "sheet", rot=rx(-14) @ ry(18), edge=0)]
    finish(parts, "Flowers", 512, 0.3, 3, (0.5, 0.35, 1), [], 0.5)


def balloons():
    """Five of them on a weight, 50 across and 104 high: three hearts, a sun and one that's going down."""
    rng, parts = random.Random(5), [blob((0, 2.4, 0), (4, 2.6, 4), "red", 10)]
    shape = [(math.sin(t) ** 3 * 9.4, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 0.58) for t in (math.tau * k / 30 for k in range(30))]
    for k, (x, y, z, mat, tilt) in enumerate(((-15, 84, 0, "red", 10), (13, 92, -5, "heart", -8), (0, 74, 8, "gilt", 3), (19, 70, 3, "red", -16), (-14, 48, 9, "nurseblue", 24))):
        at, turn = V(x, y, z), rz(tilt) @ ry(rng.uniform(-30, 30))
        if mat in ("gilt", "nurseblue"):
            body = blob((0, 0, 0), (9.5, 9.5, 5) if mat == "gilt" else (7, 8, 4), mat, 18)
        else:
            body = panel(loft([[(a * s, b * s, d) for a, b in shape] for s, d in ((0.05, -4), (0.62, -3.4), (0.92, -1.6), (1, 0), (0.92, 1.6), (0.62, 3.4), (0.05, 4))], mat, 0), 60)
        parts += [moved(body, rot=turn, by=at), cable([(0, 4, 0), (x * 0.3, y * 0.5, z * 0.5), (x, y - 9, z)], 0.18, "sheet", 0.3, 4)]
    finish(parts, "Balloons", 1024, 0.2, 5, (0.3, 0.2, 1), [front(lines(text("GET", 30, 0.5), text("UP", 30, 0.5), gap=0.3), (0, 74, 13), 9, INK, depth=3, worn=0)], 0.8)


def pill_rack():
    """The dispensary: 100 across, 18 deep and 88 high, bottles in rows, one shelf of them all the same."""
    parts, rng = [b_(-50, 50, 0, 88, -9, -7.4, MINT, 0.3)], random.Random(14)
    parts += [b_(s * 50, s * 48.4, 0, 88, -9, 9, MINT, 0.4) for s in (-1, 1)] + [b_(-49, 49, y, y + 1.4, -8, 9, MINT, 0.3) for y in (0, 20, 37, 54, 71, 86.6)]
    for j, y in enumerate((21.4, 38.4, 55.4, 72.4)):
        x = -45.0
        while x < 46:
            r = 2.4 if j == 2 else rng.uniform(1.6, 3.4)
            h = 9 if j == 2 else rng.uniform(6, 13)
            mat = "red" if j == 2 else rng.choice(("bottle", "glass", "bottle", "plastic", "brass"))
            for z in (4, -2):
                parts.append(disc((x, y, z), (x, y + h, z), [(0, r * 0.94), (0.3, r), (h * 0.68, r), (h * 0.78, r * 0.5), (h * 0.84, r * 0.5), (h * 0.85, r * 0.66), (h, r * 0.66)], mat, 9, (0, 0, 1)))
            parts.append(box((x, y + h * 0.36, 4 + r), (r * 1.3, h * 0.34, 0.25), "sheet", edge=0))
            x += r * 2 + rng.uniform(0.6, 1.6)
    parts += [b_(-46 + 31 * k, -20 + 31 * k, 2, 17, -6, 7, "card", 0.5) for k in range(3)]
    finish(parts, "PillRack", 1024, 0.5, 6, (0.35, 0.25, 1), [front(text("ONE A DAY. OR ELSE", 24, 0.44), (-33, 9.5, 7.2), 20, INK, depth=1, worn=0)], 0.9)


def planter():
    """A palm that thinks it's somewhere nice: 110 across, 170 high, in a tub 44 across."""
    parts = [disc((0, 0, 0), (0, 26, 0), [(0, 18), (1, 19), (22, 21.6), (23, 23), (26, 23), (26, 20), (22, 19)], "marbledark", 20, (0, 0, 1)), disc((0, 22, 0), (0, 23.4, 0), [(0, 19.6), (1.4, 19)], "bark", 16, (0, 0, 1))]
    line = [V(0, 22, 0), V(1, 52, 1), V(3, 84, 1), V(3, 116, -2)]
    parts.append(cable([tuple(q) for q in line], 4.2, "bark", 0.06, 9))
    parts += [ring(V(0.5 + 0.028 * (y - 22), y, 0.6), 4.4, 0.8, "brush", rx(90), 12) for y in range(30, 114, 7)]
    top, rng = line[-1], random.Random(2)
    for k in range(13):
        a, rise = k * 2.4, rng.uniform(0.5, 1.15)
        d = V(math.cos(a), 0, math.sin(a))
        side = V(-d.z, 0, d.x)
        spine = [top + d * (54 * t) + V(0, 46 * rise * (t * 1.35 - 1.25 * t * t), 0) for t in (0, 0.16, 0.34, 0.52, 0.7, 0.86, 1)]
        wide = (0.8, 5, 8.6, 9.4, 8.4, 5.4, 0.4)
        for (p, w), (q, v) in zip(zip(spine, wide), zip(spine[1:], wide[1:])):
            for s in (-1, 1):
                parts.append(hull([tuple(u) for u in (p, q, q + side * s * v - V(0, v * 0.45, 0), p + side * s * w - V(0, w * 0.45, 0), p - V(0, 0.4, 0), q - V(0, 0.4, 0))], "leaves" if (k + s) % 4 else "moss", 0))
    finish(parts, "Palm", 1024, 0.4, 8, (0.5, 0.2, 1), [], 1.4)


# ---- downstairs ----

def cold_drawers():
    """Where they keep the ones who got better: 156 across, 40 deep and 92 high. One's out 60, with its feet in view."""
    parts = [b_(-78, 78, 0, 92, -20, 16, "galvanised", 1)]
    out = (1, 1)
    for i in range(3):
        for j in range(3):
            x, y = -52 + 52 * i, 16 + 29 * j
            if (i, j) != out:
                parts += [b_(x - 23, x + 23, y - 12.4, y + 12.4, 15, 19, "steel", 1), box((x, y + 1, 20.4), (14, 2.4, 2.4), CHROME, edge=0.6), box((x, y + 7.4, 19.3), (11, 4.4, 0.6), "sheet", edge=0)]
            else:
                parts += [b_(x - 23, x + 23, y - 12.4, y + 12.4, 15, 16.6, "black", 0), b_(x - 20, x + 20, y - 9, y - 7, 12, 74, "steel", 0.4)] + [b_(x + s * 20.6, x + s * 19.4, y - 9, y - 4, 12, 74, "steel", 0.3) for s in (-1, 1)]
                parts += [b_(x - 23, x + 23, y - 12.4, y + 12.4, 73, 77, "steel", 1), box((x, y + 1, 78.4), (14, 2.4, 2.4), CHROME, edge=0.6)]
                parts.append(moved(mound(64, 14, 17, 10, "sheet", 5, 0), by=(x, y - 7, 0)))
    parts += [b_(-78, 78, 88, 92, 15, 18, "galvanised", 0.6), b_(-76, 76, 0, 3, 15, 17, "darksteel", 0.4)]
    says = [front(text(w, 24, 0.45), (-52 + 52 * i, 23.4 + 29 * j, 19.7), 9.6, INK, depth=0.8, worn=0) for i, j, w in ((0, 0, "WOKE"), (0, 1, "DIDN'T"), (0, 2, "NEARLY"), (1, 0, "DIDN'T"), (1, 2, "DIDN'T"), (2, 0, "STAFF"), (2, 1, "DIDN'T"), (2, 2, "L. DAY"))]
    finish(parts, "ColdDrawers", 1024, 0.7, 8, (0.5, 0.35, 1), [*says, drip((52, 75, 19), 16, 2), drip((-30, 46, 19), 20, 4)], 1.1)


def washer():
    """Hospital size: 66 across, 54 deep and 84 high. The porthole's 34 across, and it's on a hot wash."""
    c = V(0, 42, 27)
    parts = [b_(-33, 33, 4, 84, -27, 26, MINT, 2), b_(-31, 31, 0, 5, -25, 24, "darksteel", 0.6), b_(-32, 32, 68, 82, 25.4, 27.4, "steel", 0.8)]
    parts += [disc(c - V(0, 0, 3), c + V(0, 0, 5), [(0, 21), (4, 22), (7, 21), (8, 18), (6.4, 16.6)], CHROME, 28), disc(c, c + V(0, 0, 3.6), [(0, 17), (2, 16), (3.4, 9), (3.6, 1)], "gore", 24)]
    parts += [box(c + V(-23, 0, 3), (6, 12, 4), CHROME, edge=0.8), box(c + V(22, 2, 5), (3, 9, 4), CHROME, edge=0.8)]
    parts += [hull([c + V(x, y, z) for x, y, z in ((-9, -3, 3), (-2, 5, 3.9), (4, 3, 4), (9, -5, 3), (0, -9, 3.6), (-7, -8, 3.2))], "starched", 1)] + limp_hand(tuple(c + V(6, 4, 3.4)), (-0.5, 0.8, 0.1), (0, 0, 1), 0.2, 1.1)
    parts += [disc((x, 75, 27), (x, 75, 30), [(0, 3.2), (2.4, 3), (3, 2)], "gasblack", 14) for x in (-22, -12)] + [box((8 + 7 * k, 75, 27.6), (4.4, 3, 1), "red" if k == 2 else "signwhite", edge=0.3) for k in range(3)]
    parts += [rod((s * 20, 84, -18), (s * 20, 104, -18), 2.4, "galvanised", 10) for s in (-1, 1)]
    finish(parts, "Washer", 1024, 0.7, 8, (0.45, 0.3, 1), [drip((0, 20, 26), 17, 1), drip((9, 21, 26), 14, 4), front(text("GOWNS. NOT PEOPLE", 24, 0.44), (-2, 80.4, 27.6), 30, INK, depth=1, worn=0)], 1)


def linen_cart():
    """A canvas bag in a frame on wheels: 52 long, 32 deep and 46 high, full, with somebody's arm in the wash."""
    parts = rail_of([(-26, 38, -15), (26, 38, -15), (26, 38, 15), (-26, 38, 15), (-26, 38, -15)], 1.1) + [q for x in (-25, 25) for z in (-14, 14) for q in (*castor(x, z), rod((x, 7, z), (x, 38, z), 1, CHROME, 8))] + [b_(-25, 25, 7, 8.6, -14, 14, "steel", 0.3)]
    rows = [[V(math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)) * 24 * w, y, math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)) * 13.4 * w) for a in (math.tau * k / 36 for k in range(36))] for y, w in ((9, 0.86), (12, 1.0), (22, 1.04), (34, 0.98), (38.6, 1.06), (37, 1.1))]
    parts.append(panel(thicken(make("bag", [q for r in rows for q in r], [(j * 36 + k, j * 36 + (k + 1) % 36, (j + 1) * 36 + (k + 1) % 36, (j + 1) * 36 + k) for j in range(5) for k in range(36)], "canvas"), 0.7), 60))
    rng = random.Random(6)
    parts += [blob((rng.uniform(-17, 17), 37 + rng.uniform(0, 4), rng.uniform(-7, 7)), (rng.uniform(7, 11), 5, rng.uniform(5, 8)), rng.choice(("sheet", "starched", "gown")), 12, k, 0.16) for k in range(9)]
    parts += arm((6, 36, 2), (14, 44, 9), (17, 37, 18.5), (0.1, -1, 0.15), (0, 0, -1), "pyjama")
    finish(parts, "LinenCart", 1024, 0.6, 7, (0.6, 0.45, 1), [drip((12, 30, 14), 16, 3)], 0.9)


def box_of(at, k, turn=0.0, lid=True, tag="sheet"):
    """One heart's worth: 15 across, 12 deep and 12 high."""
    parts = [b_(-7.5, 7.5, 0, 9, -6, 6, "signwhite", 0.8)] + ([b_(-7.9, 7.9, 9, 12, -6.4, 6.4, "red" if k % 5 == 2 else MINT, 0.8), box((0, 12.6, 0), (6, 1.2, 1.6), "gasblack", edge=0.4)] if lid else [])
    parts += [box((0, 4.6, 6.2), (10, 5.4, 0.3), tag, edge=0)]
    return [moved(moved(o, rot=ry(turn)), by=at) for o in parts]


def heart_rack():
    """The heart bank: 104 across, 20 deep and 88 high, a box for each of everybody it was tried on, and a name on each."""
    parts, rng, says = [], random.Random(9), []
    parts += [b_(x - 1.2, x + 1.2, 0, 88, z - 1.2, z + 1.2, "steel", 0.3) for x in (-51, 51) for z in (-9, 9)] + [b_(-52, 52, y, y + 1.6, -10, 10, "steel", 0.3) for y in (4, 25, 46, 67)]
    names = iter("A. BAKER|J. WEEKS|P. NOONE|M. MAY|L. DAY|T. FRIDAY|R. DAWN|S. AUGUST|E. NIGHT|K. MONDAY|B. LATER|F. JUNE|C. YULE|O. KNIGHT|G. MORNING|V. SOON|D. YEARS|N. APRIL|H. WEEKES|W. HOUR|I. MARCH|U. DECADE|Q. EASTER|Z. EVE".split("|"))
    for y in (5.6, 26.6, 47.6, 68.6):
        for i in range(6):
            x, turn, who = -42.5 + 17 * i, rng.uniform(-5, 5), next(names)
            gone = who == "L. DAY"
            if gone:  # there's a ring in the dust where yours was going to go
                parts.append(box((x, y + 0.2, 0), (13, 0.3, 10), "sheet", edge=0))
                continue
            parts += box_of((x, y, rng.uniform(-1, 1.5)), rng.randrange(9), turn)
            says.append(front(text(who, 20, 0.44), (x, y + 4.6, 7.4), 8.2, INK, depth=3, worn=0))
    finish(parts, "HeartRack", 2048, 0.6, 6, (0.35, 0.3, 1), says, 1)


def heart_box():
    """Yours: open and waiting, 16 across, with the label on the lid, which is stood up behind it."""
    parts = box_of((0, 0, 0), 2, 0, False) + [b_(-6.4, 6.4, 1.2, 9.3, -4.9, 4.9, "ice", 0.3), b_(-5.4, 5.4, 5, 9.6, -4, 4, "black", 0.5)]
    parts += [box((0, 15, -7), (15.8, 12.8, 3), "red", rot=rx(-12), edge=0.8), box((0, 15, -5.3), (13, 9.6, 0.3), "sheet", rot=rx(-12), edge=0)]
    parts += [blob((x, 9.6, z), 1.1, "ice", 6) for x, z in ((-5.6, 2), (-5, -3), (5.7, 1), (5, -3.6), (-1, 4.3), (2, 4.4))]
    says = lines(text("T. MORROW", 30, 0.5), text("BY HAND", 22, 0.44), text("KEEP BEATING", 16, 0.42), gap=0.45)
    finish(parts, "HeartBox", 512, 0.3, 3, (0.3, 0.45, 1), [front(says, (0, 15, -5), 11.4, INK, depth=2, worn=0), front(text("L. DAY", 20, 0.45), (0, 4.6, 6.4), 7, INK, depth=1, worn=0)], 0.5)


def ambulance():
    """The police van's nicer brother. It's the same van."""
    parts = van("signwhite", "paint_green", lambda at: [moved(moved(o, rot=ry(90)), by=at) for o in sunrise(0, -3, 0, 13, "brass", 9, 1)])
    parts += [b_(-35, -20, 32, 36, -90, 10, "gasblack", 1), b_(-34, -21, 18, 32, -88, 8, "steel", 0.4), b_(12, 34, 32, 35, -90, 6, "starched", 1.2), b_(13, 33, 18, 32, -88, 4, "steel", 0.4), blob((23, 37, -2), (9, 2.6, 6), "starched", 12)]
    parts += [disc((-28, 50, 12), (-28, 78, 12), [(0, 4), (0.6, 4.4), (20, 4.4), (24, 2.4), (28, 1.4)], "cylinder", 12, (0, 0, 1)), box((0, 80, 99.4), (0.1, 0.1, 0.1), "black", edge=0)]
    says, small = text("MORROW GENERAL", 30, 0.44), text("ALIVE OR YOUR MONEY BACK", 20, 0.4)
    finish(parts, "Ambulance", 2048, 0.6, 10, (1, 0.4, -0.7), [right(says, (41, 34, -14), 88, GREEN, depth=4, worn=0), left(says, (-41, 34, -14), 88, GREEN, depth=4, worn=0), right(small, (41, 25, -14), 66, GREEN, depth=4, worn=0), left(small, (-41, 25, -14), 66, GREEN, depth=4, worn=0), front(text("AMBULANCE", 30, 0.46), (0, 46.6, 98), 52, GREEN, depth=5, worn=0)], 1.1)


# ---- for the first of it, out of your own eyes ----

def taking():
    """A right hand in a rubber glove, and a green sleeve, closed round something the size of a fist. Its fingers point along -y
    and the arm goes up and back along +z; the thing it's holding has its middle at the origin."""
    h = Hand((0, 0, 0), (1, 0, 0.1), (0, 0.9, 0.5), (0, -0.2, -1), (1.55, 1.5), (0.6, 4.6, 5.2), (2.4, 11, 13.5), sweep=(150, 158, 158, 150), start=40, thumb=(-48, -118), thumb_rise=1.2, scale=1.0, spread=0.03)
    parts = h.build("Taking", sleeve=None, rotten=False, skin="glove", tris=None)
    a, b = V(0.9, 5.7, 6.5), V(2.9, 13, 16)
    d = b - a
    side, up = frame(d)
    rows = [[a + d * t + (side * math.cos(q) + up * math.sin(q)) * (r + 0.14 * math.sin(3 * q + 9 * t)) for q in (math.tau * k / 26 for k in range(27))] for t, r in ((0, 1.5), (0.02, 1.62), (0.1, 1.66), (0.14, 2.0), (0.3, 2.15), (0.5, 2.5), (0.75, 2.6), (1, 2.9))]
    n = 27
    parts.append(panel(thicken(make("cuff", [q for r in rows for q in r], [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(len(rows) - 1) for k in range(n - 1)], "gown"), 0.16), 60))
    finish(parts, "Taking", 1024, 0.2, 3, (0.8, 0.3, 1), [], 0.3)


ALL = {
    "ward_bed": ward_bed, "taken_bed": taken_bed, "gurney": trolley, "theatre_table": theatre_table, "theatre_lamp": theatre_lamp, "drip_stand": drip_stand, "monitor": monitor, "ward_screen": ward_screen, "scanner": scanner, "light_box": light_box,
    "in_hands": in_hands, "property_shelf": property_shelf, "waited": waited, "flowers": flowers, "balloons": balloons, "pill_rack": pill_rack, "palm": planter,
    "cold_drawers": cold_drawers, "washer": washer, "linen_cart": linen_cart, "heart_rack": heart_rack, "heart_box": heart_box, "ambulance": ambulance, "taking": taking,
}
