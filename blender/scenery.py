"""The rest of what dresses the levels: the freight yard, the rooftops and the foundry. Each stands on the
origin, sized to match the plain boxes the game collides with. Pieces that repeat end to end stay quiet;
everything else has one idea, and they all belong to the same business."""
from props import CREAM, INK, bar, finish, front, right, sack
from remains import *
from glyphs import lines, text
from weather import drip


def post(at, size, mat, **more):
    return box(at, size, mat, edge=min(size) * 0.14, **more)


def rod(a, b, r, mat, n=8):
    return panel(tube([a, b], [r, r], mat, exact=n), 50)


def disc(a, b, profile, mat, n=16, up=(0, 1, 0), fold=38):
    return panel(lathe(a, b, profile, mat, exact=n, up=up), fold)


# ---- the yard ----

def container_parts(paint):
    """96 wide, 102 high, 480 long (z). Cold freight: a chiller on the back, and a door that did not hold."""
    ribs, wall = 30, []
    step = 450 / ribs
    for k in range(ribs):
        z = -222 + k * step
        wall += [(z, 45), (z + 0.38 * step, 45), (z + 0.5 * step, 42), (z + 0.88 * step, 42)]
    wall.append((228, 45))
    outline = [(x, z) for z, x in wall] + [(-x, z) for z, x in reversed(wall)]
    rows = (5, 28, 51, 74, 97)
    def at(x, y, z):  # one shunt in each side, with its crease along the middle
        for s, where, wide in ((1, 120, 58), (-1, -70, 74)):
            if x * s > 0:
                x -= s * 11 * max(0, 1 - abs(z - where) / wide) * max(0, 1 - abs(y - 51) / 46)
        return V(x, y, z)
    n = len(outline)
    verts = [at(x, y, z) for y in rows for x, z in outline]
    faces = [tuple(range(n)), tuple(range(n * 4, n * 5))] + [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(4) for i in range(n)]
    parts = [panel(make("body", verts, faces, paint), 40)]
    for x in (-1, 1):
        parts += [post((x * 45.5, y, 0), (5, 9, 472), paint) for y in (4.5, 97.5)] + [post((x * 45, 51, z * 237), (6, 96, 6), paint) for z in (-1, 1)]
        for y in (4, 98):
            for z in (-1, 1):  # corner castings, with their slots
                parts += [box((x * 44, y, z * 236), (8, 8, 8), "darksteel", edge=0.9), box((x * 47.9, y, z * 236), (0.5, 3, 4.4), "black", edge=0)]
    parts += [post((0, y, z * 237), (84, 9, 6), paint) for y in (4.5, 97.5) for z in (-1, 1)]
    # The doors: left one shut, right one sprung open a hand's width.
    parts.append(box((0, 51, 229), (84, 84, 1), "black", edge=0))
    for s in (-1, 1):
        leaf = [box((s * 20.6, 51, 234), (40, 83, 3), paint, edge=0.6)]
        leaf += [box((s * 20.6, y, 236), (30, 15, 1.6), paint, edge=0.7) for y in (21, 41, 61, 81)]
        for x in (9, 32):
            leaf += [rod((s * x, 10, 238), (s * x, 92, 238), 1.4, "steel", 6), box((s * x, 88, 237.4), (5, 4, 3), "darksteel", edge=0.5), box((s * x, 14, 237.4), (5, 4, 3), "darksteel", edge=0.5)]
            leaf.append(box((s * (x + 5), 46 + (9 if s > 0 and x == 9 else 0), 239.2), (12, 2.4, 1.6), "steel", rot=rz(38 if s > 0 and x == 9 else 0), edge=0.4))
        if s > 0:
            leaf = [moved(o, rot=ry(-8), about=(41, 0, 233)) for o in leaf]
        parts += leaf
    parts += [seep((-1.5, 13.5, 239.4), 10, 2.6, (0, 0, 1), 1), seep((4, 9, 240), 6, 1.8, (0, 0, 1), 4)]
    parts += limp_hand((1.5, 47, 233), (0.35, 0.05, 1), (1, -0.1, -0.2), 0.62, 1.15)
    # The chiller, set into the other end.
    parts += [box((0, 60, -231), (78, 62, 13), "enamel", edge=1.6), box((0, 17, -230), (78, 18, 10), "darksteel", edge=1.2)]
    for x in (-19, 19):
        parts += [disc((x, 66, -236), (x, 66, -239.4), [(0, 17), (3.4, 17), (3.4, 14.6), (0.6, 14)], "darksteel", 20), disc((x, 66, -236.8), (x, 66, -238.6), [(0, 3.4), (1.8, 2.6)], "steel", 8)]
        parts += [moved(box((x, 74, -237.6), (4.6, 12, 0.8), "steel", rot=ry(24), edge=0), rot=rz(a), about=(x, 66, 0)) for a in range(20, 380, 72)]
    parts += [box((0, y, -237.8), (64, 2.2, 2.4), "darksteel", rot=rx(24), edge=0.3) for y in (36, 40, 44)] + [rod((-34, 24, -236), (34, 24, -236), 1.6, "brass")]
    # The name has a flat plate of its own.
    parts += [box((46.4, 60, -66), (2, 40, 176), "enamel", edge=0.6)]
    return parts


def container(paint, name):
    logo = text("MORROW", 64, 0.4)
    finish(container_parts(paint), name, 1536, 1.1, 12, (1, 0.35, 0.8), [right(logo, (47.4, 60, -66), 130, INK, depth=4), drip((45, 92, 40), 30, 2.4), drip((-45, 92, 150), 40, 2.4)], 2.0)


def boxcar_parts():
    """150 high, 160 wide, 1000 long (x): a cattle wagon, and not for cattle."""
    rng = random.Random(2)
    parts = [box((0, 87, 0), (972, 98, 128), "black", edge=0), post((0, 34, 0), (992, 11, 150), "darksteel")]
    # Slatted sides: boards with gaps you can get an arm through.
    for s in (-1, 1):
        for k, y in enumerate((46.5, 62, 77.5, 93, 108.5, 124)):
            for a, b in ((-490, -78), (78, 490)):
                parts.append(box(((a + b) / 2, y + rng.uniform(-0.7, 0.7), s * 70), (b - a, 12.4, 5), "paint_red", rot=rz(rng.uniform(-0.12, 0.12)), edge=0.8))
        for x in (-486, -386, -284, -182, -80, 80, 182, 284, 386, 486):
            parts.append(post((x, 86, s * 74), (9, 100, 6), "paint_red"))
        for x, d in ((-335, 1), (-131, -1), (131, 1), (335, -1)):
            parts.append(box((x, 86, s * 73.4), (4, 128, 3.4), "darksteel", rot=rz(d * 43), edge=0.5))
        # The door, slid part way.
        open_ = 34 if s > 0 else 0
        parts += [box((open_, 86, s * 76), (150, 94, 4), "rust", edge=0.8)] + [box((open_, y, s * 79), (146, 8, 2.6), "rust", edge=0.7) for y in (46, 86, 126)] + [box((open_ + x, 86, s * 79), (8, 90, 2.6), "rust", edge=0.7) for x in (-69, 69)]
        parts += [box((0, y, s * 80), (330, 4, 5), "darksteel", edge=0.6) for y in (135, 39)] + [box((open_ - 58, 82, s * 81), (3.4, 26, 3.4), "steel", edge=0.7)]
        parts += [disc((open_ + x, 135, s * 80), (open_ + x, 135, s * 84), [(0, 5), (2.6, 5), (3.6, 3.4)], "steel", 12) for x in (-56, 56)]
        # Running gear.
        for x in (-370, 370):
            parts += [hull([(x + dx, y, s * 62 + dz) for dz in (-4, 4) for dx, y in ((-78, 22), (-70, 28), (70, 28), (78, 22), (30, 12), (-30, 12))], "darksteel", 1), *(rod((x + dx, 16, s * 63), (x + dx, 31, s * 63), 4.6, "rust") for dx in (-10, 10))]
            for dx in (-48, 48):
                parts += [disc((x + dx, 18, s * 50), (x + dx, 18, s * 62), [(0, 21), (3, 21), (4, 18), (10.6, 18), (12, 16.4), (9, 14), (8.4, 6), (12, 5)], "steel", 20), box((x + dx, 19, s * 67), (13, 11, 6), "darksteel", edge=1.4)]
    # Curved roof with seams.
    arc = lambda x, lift=0: [(x, 137 + lift, 79 + lift * 0.3)] + [(x, 137 + lift + 11.5 * math.sin(a), (79 + lift * 0.3) * math.cos(a)) for a in (math.pi * k / 10 for k in range(1, 10))] + [(x, 137 + lift, -79 - lift * 0.3), (x, 133, -76), (x, 133, 76)]
    parts.append(panel(loft([arc(-496), arc(496)], "darksteel", 0), 40))
    parts += [panel(loft([arc(x - 3, 1.6), arc(x + 3, 1.6)], "darksteel", 0), 40) for x in range(-480, 481, 160)]
    for e in (-1, 1):
        for k, y in enumerate((49, 68, 87, 106, 125)):
            parts += [box((e * 488, y, 0), (6, 17, 140), "paint_red", edge=0.9)] + [rod((e * 496, y, 30), (e * 496, y, 54), 1.3, "steel", 6)]
        parts += [rod((e * 496, 40, z), (e * 496, 132, z), 1.5, "steel", 6) for z in (30, 54)] + [box((e * 498, 34, 0), (10, 12, 18), "darksteel", edge=1.6), disc((e * 494, 60, -46), (e * 500, 60, -46), [(0, 13), (2, 14), (4, 13), (4, 10.6), (1, 10)], "rust", 16)]
    # The freight.
    out = lambda x, y, s, tilt, k=1.35: arm((x - tilt * 6, y + 3, s * 60), (x, y, s * 74), (x + tilt * 10, y - 7, s * 92), (tilt * 0.4, -0.9, s * 0.45), (tilt * 0.2, -0.3, -s), "canvas" if x % 3 else "denim", 0.3, k)
    for x, y, s, tilt in ((-236, 85.4, 1, 1), (-342, 101, 1, -0.6), (229, 69.8, 1, 0.5), (-226, 85.4, -1, -1), (306, 101, -1, 0.8), (236, 69.8, -1, 0.2)):
        parts += out(x, y, s, tilt)
    reach = arm((-52, 70, 56), (-57, 74, 76), (-61, 69, 96), (-0.2, 0.1, 1), (0, -1, 0.1), "canvas", 0.22, 1.35)
    parts += reach + [seep((-62, 41, 77.4), 22, 4, (0, 0, 1), 2), seep((-50, 41, 77.4), 13, 3, (0, 0, 1), 5)]
    return parts


def boxcar():
    finish(boxcar_parts(), "Boxcar", 2048, 1.4, 16, (0.75, 0.3, 1), [drip((-182, 130, 77), 34, 2.6), drip((284, 130, 77), 24, 2.2), drip((80, 130, -77), 30, 2.6)], 2.2)


def lamp_parts():
    """The lamp's head; the pole is a stretched box. Origin at the top of the pole."""
    shade = [(0, 16.8), (0.8, 17.4), (3.4, 14.4), (6.2, 9.6), (8.4, 6.2), (11.2, 5.4), (12, 3.6)]
    parts = [disc((0, 1, 0), (0, 13, 0), shade, "paint_green", 18, (0, 0, 1), 50), disc((0, 0.4, 0), (0, 2, 0), [(0, 15.2), (0.8, 15.6)], "enamel", 18, (0, 0, 1)), post((0, -1.5, 0), (7, 6, 7), "darksteel")]
    parts += [blob((0, -0.2, 0), (6.6, 4, 6.6), "glow_lamp", 10)] + [panel(tube([(math.cos(a) * 9.6, 1, math.sin(a) * 9.6), (math.cos(a) * 8.2, -3.8, math.sin(a) * 8.2), (0, -5.4, 0)], [0.45] * 3, "darksteel", 4), 50) for a in (0.4, 1.97, 3.54, 5.11)]
    return parts + [rod((0, 12, 0), (0, 15, 0), 1.6, "darksteel")]


def pallet_parts():
    """Been used to move something that leaked. One board gone, one sprung."""
    rng = random.Random(9)
    parts = [box((x, 6.2, 0), (6.5, 8.4, 49), "wood", edge=0.7) for x in (-22, 0, 22)] + [box((0, 1.2, z), (52, 2.4, 7), "crate", edge=0.4) for z in (-20.5, 0, 20.5)]
    for k, z in enumerate((-21, -12.6, -4.2, 4.2, 12.6, 21)):
        if k == 3:  # snapped
            parts += [box((-17, 12, z), (18, 2.6, 7.2), "crate", rot=rz(-3), edge=0.4), tube([(-9, 11.6, z + 1), (-2.4, 11.2, z + 1.8)], [(1, 0.8), 0.12], "crate", 4), tube([(-9, 11.6, z - 2), (-4.4, 11.4, z - 2.4)], [(1.1, 0.8), 0.12], "crate", 4), box((18, 12, z), (16, 2.6, 7.2), "crate", rot=rz(2), edge=0.4), tube([(11, 12, z), (3.4, 12.6, z + 0.6)], [(1.3, 0.8), 0.12], "crate", 4)]
        else:
            parts.append(box((0, 12 + (1.4 if k == 5 else 0), z), (52, 2.6, 7.2), "crate", rot=rz(3.2 if k == 5 else rng.uniform(-0.5, 0.5)) @ ry(rng.uniform(-1.2, 1.2)), edge=0.4))
    parts += [puddle(11, -14, 9, 3, 13.1), seep((12, 13, -24.8), 8, 1.3, (0, 0, -1), 1), seep((7.6, 13, -24.8), 4.4, 1, (0, 0, -1), 3)]
    return parts


def tyres_parts():
    """Three bald tyres, used as a bin for bones."""
    parts = []
    tread = [(0.6, 9.4), (0.2, 12), (0.6, 16), (1.8, 18.4), (3.2, 19.2), (6.4, 19.2), (7.8, 18.4), (9, 16), (9.4, 12), (9, 9.4)]
    for k, (x, z, t) in enumerate(((0, 0, 0), (1.8, -1.2, 1), (-1.4, 1.6, -2.4))):
        parts.append(moved(disc((x, k * 9.6, z), (x, k * 9.6 + 9.6, z), tread, "rubber", 20, (0, 0, 1), 50), rot=rz(t), about=(x, k * 9.6, z)))
        for j in range(20):  # what is left of the tread
            a = math.tau * (j + 0.5 * (k % 2)) / 20
            parts.append(box((x + math.cos(a) * 19, k * 9.6 + 4.8, z + math.sin(a) * 19), (1.2, 4.4, 3.4), "rubber", rot=ry(-math.degrees(a)) @ rx(18), edge=0))
    parts += bone((-2, 17, 1), (6, 41, -4), 1.5) + bone((2, 18, 3), (-9, 38, 7), 1.3) + bone((0, 18, -2), (1, 36, 10), 1.1) + skull((-3.6, 31, -3.4), 0.95, ry(35) @ rx(-14))
    return parts


def crane_parts():
    """A yard gantry: 1700 across (x), 620 high. What it lifts with is a hand."""
    parts, y0 = [], "paint_ochre"
    for x in (-820, 820):
        for z in (-1, 1):
            parts += [hull([(x + dx * w, y, z * c + dz * w) for dx in (-1, 1) for dz in (-1, 1) for w, y, c in ((27, 26, 118), (18, 590, 92))], y0, 5), hull([(x + dx, y, z * 118 + dz) for dx, dz, y in ((-34, -60, 4), (34, -60, 4), (-34, 60, 4), (34, 60, 4), (-30, -48, 34), (30, -48, 34), (-30, 48, 34), (30, 48, 34))], "darksteel", 4)]
            parts += [disc((x - 12, 15, z * 118 + dz), (x + 12, 15, z * 118 + dz), [(0, 16), (24, 16)], "steel", 16) for dz in (-34, 34)]
        for a, b in (((60, -1), (270, 1)), ((270, 1), (430, -1)), ((430, -1), (575, 1))):
            parts.append(bar((x, a[0], a[1] * lerp(116, 92, a[0] / 590)), (x, b[0], b[1] * lerp(116, 92, b[0] / 590)), 9, y0))
        parts.append(post((x, 270, 0), (22, 22, 210), y0))
    for z in (-96, 96):  # two trusses
        parts += [post((0, 636, z), (1720, 26, 26), y0), post((0, 578, z), (1720, 22, 22), y0)]
        for k in range(16):
            x = -800 + k * 100
            parts.append(bar((x, 578 if k % 2 else 636, z), (x + 100, 636 if k % 2 else 578, z), 6, y0))
    parts += [bar((-800 + k * 200, 640, -96), (-800 + k * 200, 640, 96), 7, y0) for k in range(9)]
    # The cab, glazed on three sides, and the winch trolley.
    parts += [hull([(-260 + dx, y, dz) for dx, y, dz in ((-70, 560, -60), (70, 560, -60), (-70, 560, 88), (70, 560, 88), (-62, 482, -56), (62, 482, -56), (-50, 468, 60), (50, 468, 60), (-62, 500, 88), (62, 500, 88))], "paint_ochre", 4), box((-260, 530, 88), (104, 42, 3), "glass", edge=0), box((-330, 530, 14), (3, 42, 100), "glass", rot=rz(-4), edge=0), box((-190, 530, 14), (3, 42, 100), "glass", rot=rz(4), edge=0), post((-260, 568, 14), (160, 12, 170), "darksteel")]
    parts += [post((330, 662, 0), (190, 30, 220), "darksteel"), disc((270, 686, 0), (390, 686, 0), [(0, 34), (8, 34), (8, 24), (112, 24), (112, 34), (120, 34)], "rust", 18)]
    parts += [rod((330 + dx, 372, dz), (330 + dx * 1.3, 680, dz), 2.6, "darksteel", 6) for dx in (-26, 26) for dz in (-10, 10)]
    parts += [post((330, 360, 0), (96, 34, 54), "paint_ochre"), *(disc((330 + dx, 376, -20), (330 + dx, 376, 20), [(0, 20), (4, 20), (8, 16), (32, 16), (36, 20), (40, 20)], "steel", 16) for dx in (-26, 26))]
    # Four steel fingers and a thumb, closed on somebody's bundle.
    parts += [disc((330, 344, 0), (330, 316, 0), [(0, 30), (10, 40), (28, 44)], "darksteel", 14, (0, 0, 1))]
    for a in (20, 92, 164, 236, 308):
        t = math.radians(a)
        q = lambda r, y: (330 + math.cos(t) * r, y, math.sin(t) * r)
        parts += [tube([q(36, 322), q(82, 300), q(94, 246)], [(9, 12), (11, 13), (8, 10)], "darksteel", 6), tube([q(94, 250), q(88, 206), q(58, 172)], [(9, 11), (7, 9), (2, 3)], "darksteel", 6), disc(V(*q(94, 248)) - V(-math.sin(t), 0, math.cos(t)) * 14, V(*q(94, 248)) + V(-math.sin(t), 0, math.cos(t)) * 14, [(0, 11), (28, 11)], "steel", 12), rod(q(26, 338), q(80, 306), 4, "steel")]
    parts += [blob((330, 246, 0), (66, 62, 60), "canvas", 12, 3, 0.1)] + [panel(tube([(330 + math.cos(k * math.tau / 14) * 66, y + 5 * math.sin(k), math.sin(k * math.tau / 14) * 62) for k in range(15)], [3] * 15, "leather", 4), 60) for y in (238,)]
    parts += arm((318, 210, 34), (322, 178, 56), (314, 132, 58), (-0.1, -1, 0.1), (0, 0.1, -1), "denim", 0.25, 4.2) + arm((356, 214, -22), (384, 184, -36), (390, 140, -34), (0.1, -1, 0), (-1, 0, 0), "canvas", 0.25, 4.2)
    return parts


def track_parts():
    """240 of railway along x, rails 100 apart, almost flat."""
    rng = random.Random(6)
    parts = []
    for x in (-100, -60, -20, 20, 60, 100):
        parts.append(box((x, 1.5, rng.uniform(-3, 3)), (18, 5, 150), "wood", rot=ry(rng.uniform(-1.6, 1.6)), edge=0.8))
        for z in (-50, 50):
            parts += [box((x, 4.4, z), (13, 1.4, 20), "darksteel", edge=0.3)] + [box((x + 3 * s, 5.8, z + 6.6 * s), (2.4, 2, 2.4), "rust", edge=0.4) for s in (-1, 1)]
    for z in (-50, 50):
        foot = [(-5.4, 5), (-5.4, 6), (-1, 6.8), (-1, 8), (-2.5, 8.6), (-2.5, 10), (2.5, 10), (2.5, 8.6), (1, 8), (1, 6.8), (5.4, 6), (5.4, 5)]
        web = loft([[(x, y, z + w) for w, y in foot] for x in (-120, 120)], "rust", 0)
        parts += [web, box((0, 10, z), (240, 0.5, 4.2), "steel", edge=0)]
    for k in range(26):  # ballast
        x, z, r = rng.uniform(-112, 112), rng.uniform(-70, 70), rng.uniform(2, 4)
        if abs(abs(z) - 50) > 9:
            parts.append(hull([(x + rng.uniform(-r, r), rng.uniform(-0.5, r), z + rng.uniform(-r, r)) for _ in range(8)], "concrete"))
    return parts


def wire_parts():
    """240 of razor wire along x, for the tops of walls."""
    pts = [V(lerp(-120, 120, k / 72), 13 + math.cos(math.tau * k / 12) * 12.4, math.sin(math.tau * k / 12) * 12.4) for k in range(73)]
    parts = [tube(pts, 0.42, "steel", 3)]
    for k in range(1, 72, 2):  # blades along it
        d = (pts[k + 1] - pts[k - 1]).normalized()
        n = (pts[k] - V(pts[k].x, 13, 0)).normalized()
        parts.append(hull([pts[k] + d * 1.8 + n * 1.3, pts[k] + d * 0.8, pts[k] - d * 0.8, pts[k] - d * 1.8 + n * 1.3, pts[k] + d * 1.8 - n * 1.3, pts[k] - d * 1.8 - n * 1.3, pts[k] + d.cross(n) * 0.3], "steel"))
    return parts + [post((x, 12, 0), (3, 26, 3), "darksteel") for x in (-118.4, 0, 118.4)] + [rod((-120, 1.6, 0), (120, 1.6, 0), 0.5, "darksteel", 4)]


# ---- the rooftops ----

def escape_parts():
    """Railings for the fire-escape landing: 100 (x) by 160 (z), standing on the landing. Washing day."""
    parts, m = [], "darksteel"
    corners = [(-22, 79), (48, 79), (48, -79), (-22, -79)]
    for a, b in zip(corners, corners[1:]):
        for y, r in ((39.4, 1.6), (21, 1.1), (4, 1.1)):
            parts.append(rod((a[0], y, a[1]), (b[0], y, b[1]), r, m))
        n = 4 if a[0] == b[0] else 2
        for k in range(n + 1):
            x, z = lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)
            parts += [post((x, 19.6, z), (2.6, 39.2, 2.6), m), box((x, 0.6, z), (6, 1.2, 6), m, edge=0.3)]
        for k in range(1, n * 4):  # balusters
            if k % 4:
                parts.append(tube([(lerp(a[0], b[0], k / n / 4), 4, lerp(a[1], b[1], k / n / 4)), (lerp(a[0], b[0], k / n / 4), 21, lerp(a[1], b[1], k / n / 4))], 0.5, m, 4))
    parts += [sheet_over((48, 39.6, 14), (48, 39.6, 62), 31, 17, "enamel", 2, (1, 0, 0)), sheet_over((48, 39.6, -52), (48, 39.6, -28), 23, 12, "denim", 5, (1, 0, 0))]
    return parts


def stain(u, v, seed):
    """A mark soaked into cloth, darker at its edge."""
    n = 64
    y, x = np.mgrid[0:n, 0:n] / n - 0.5
    a = np.arctan2(y / v, x / u)
    d = np.hypot(x / u, y / v) * (1 + 0.13 * np.sin(a * 3 + seed) + 0.07 * np.sin(a * 7 + seed * 2))
    return np.clip(np.where(d < 0.46, 0.75 + 0.25 * (d > 0.38), 0), 0, 1)


def vent_parts():
    """An air-conditioning unit, 90 by 70, 60 high. Something has gone into the fan."""
    parts = [box((0, 31, 0), (88, 50, 68), "enamel", edge=2.4), box((0, 57, 0), (91, 3.4, 71), "enamel", edge=0.9), post((0, 3, -24), (96, 6, 8), "wood"), post((0, 3, 24), (96, 6, 8), "wood")]
    parts += [box((-8, 32, 34), (64, 38, 1.4), "black", edge=0)] + [box((-8, y, 35), (66, 4.6, 1.4), "enamel", rot=rx(-32), edge=0.3) for y in (16, 21.4, 26.8, 32.2, 37.6, 43, 48.4)] + [box((-8 + s * 34, 32, 35), (3, 42, 3), "enamel", edge=0.6) for s in (-1, 1)]
    parts += [box((34, 34, 34.6), (15, 26, 1.6), "enamel", edge=0.5), box((34, 38, 36), (7, 3, 1.6), "darksteel", edge=0.3), disc((34, 27, 35), (34, 27, 36.6), [(0, 2.4), (1.6, 2)], "red", 10)]
    parts += [box((0, 30, -34.8), (60, 34, 2), "darksteel", edge=0.8), *(tube([(-26, y, -36.6), (26, y, -36.6)], 1.1, "brass", 4) for y in (18, 24, 30, 36, 42)), rod((-46, 20, -10), (-46, 8, -10), 2.4, "darksteel"), rod((-46, 20, -10), (-40, 20, -10), 2.4, "darksteel")]
    parts += [disc((0, 57, 0), (0, 66, 0), [(0, 29), (2, 30), (7.4, 30), (9, 28.6), (9, 26.4), (1.6, 26)], "darksteel", 24, (0, 0, 1)), disc((0, 58.4, 0), (0, 63, 0), [(0, 5), (3.6, 5), (4.6, 3)], "steel", 12, (0, 0, 1))]
    parts += [moved(box((0, 61.4, 15), (8, 1, 20), "steel", rot=rz(24), edge=0), rot=ry(a)) for a in (10, 82, 154, 226, 298)]
    parts += [rod((math.cos(a) * 28, 66, math.sin(a) * 28), (-math.cos(a) * 28, 66, -math.sin(a) * 28), 0.7, "darksteel", 6) for a in (0.3, 0.83, 1.9, 2.4)]
    parts += arm((9, 58, 8), (13, 70, 13), (20, 80, 19), (0.6, 0.55, 0.5), (0.2, -1, 0.2), "canvas", 0.35) + [puddle(10, 9, 10, 8, 62), seep((-16, 21, 36.4), 12, 1.6, (0, 0, 1), 2), seep((-22, 32, 36.6), 7, 1.2, (0, 0, 1), 6), seep((-10, 16, 36.4), 9, 1.1, (0, 0, 1), 9)]
    return parts


def water_tower_parts():
    """260 high, 120 across. The town drinks from this."""
    parts = []
    for k in range(24):  # staves
        a0, a1 = math.tau * k / 24 + 0.012, math.tau * (k + 1) / 24 - 0.012
        lift = 1.2 if k % 5 == 2 else 0
        ring = lambda y, r: [(math.cos(a0) * r, y, math.sin(a0) * r), (math.cos(a1) * r, y, math.sin(a1) * r), (math.cos(a1) * (r - 4), y, math.sin(a1) * (r - 4)), (math.cos(a0) * (r - 4), y, math.sin(a0) * (r - 4))]
        parts.append(loft([ring(114 - lift, 57), ring(160, 57.6), ring(207 + lift, 54.6)], "stave", 0.5))
    parts.append(disc((0, 114, 0), (0, 206, 0), [(0, 54), (92, 51.4)], "black", 24, (0, 0, 1)))
    for y in (120, 140, 162, 186, 202):
        r = 58.6 - max(0, y - 160) * 0.06
        parts += [disc((0, y, 0), (0, y + 3.4, 0), [(0, r - 3), (0, r), (3.4, r), (3.4, r - 3)], "darksteel", 24, (0, 0, 1)), box((0, y + 1.7, r + 0.6), (7, 5, 3), "darksteel", rot=ry(0), edge=0.5)]
    # Shingled cone, its hatch thrown open, and the reason why.
    parts.append(disc((0, 204, 0), (0, 258, 0), [(0, 60), (2, 63), (3.6, 62.4), (18, 45.6), (18.4, 47), (32, 31), (32.4, 32.4), (46, 16), (46.4, 17), (52, 9), (54, 3)], "paint_green", 24, (0, 0, 1), 30))
    slope = rx(39)
    seat = lambda o: moved(o, (0, 229, 36), slope)
    parts += [seat(box((0, 0, 0), (28, 5, 30), "wood", edge=0.7)), seat(box((0, 2.2, 0), (22, 2, 24), "black", edge=0)), seat(moved(box((0, 3.6, 0), (28, 2.6, 30), "wood", edge=0.6), rot=rx(-104), about=(0, 3.6, -15)))]
    parts += arm((-3, 228, 34), (-4, 238, 44), (-6, 230, 55), (-0.1, -0.8, 0.6), (0, -0.6, -1), "denim", 0.4, 1.5) + arm((7, 228, 34), (9, 236, 42), (12, 230, 53), (0.1, -0.7, 0.7), (0, -0.6, -1), "denim", 0.5, 1.5)
    # Legs, crossed rods, the pipe down, a ladder.
    parts += [post((0, 110, 0), (116, 7, 116), "wood")] + [post((x, 104, 0), (8, 8, 116), "wood") for x in (-40, 0, 40)]
    for x in (-1, 1):
        for z in (-1, 1):
            parts += [hull([(x * c + dx * w, y, z * c + dz * w) for dx in (-1, 1) for dz in (-1, 1) for w, y, c in ((5, 2, 49), (4, 102, 40))], "darksteel", 0.9), box((x * 49, 1.4, z * 49), (18, 2.8, 18), "concrete", edge=0.6)]
        parts += [rod((x * 47, 18, -47), (x * 41, 96, 41), 1.2, "steel", 6), rod((x * 47, 18, 47), (x * 41, 96, -41), 1.2, "steel", 6), rod((-47, 18, x * 47), (41, 96, x * 41), 1.2, "steel", 6), rod((47, 18, x * 47), (-41, 96, x * 41), 1.2, "steel", 6)]
    parts += [rod((0, 0, 0), (0, 110, 0), 6, "rust", 10), disc((0, 56, 0), (0, 64, 0), [(0, 9), (8, 9)], "rust", 10, (0, 0, 1))]
    parts += [rod((x, 0, 63), (x, 206, 63), 1.2, "darksteel", 6) for x in (22, 36)] + [rod((22, y, 63), (36, y, 63), 0.9, "darksteel", 6) for y in range(12, 206, 13)]
    a = math.radians(118)
    face = (math.cos(a), 0, math.sin(a))
    parts += [seep((face[0] * 58.4, 160, face[2] * 58.4), 46, 2.6, face, 3), seep((math.cos(a + 0.2) * 58.4, 142, math.sin(a + 0.2) * 58.4), 24, 1.9, (math.cos(a + 0.2), 0, math.sin(a + 0.2)), 7)]
    return parts


def aerial_parts():
    """A television aerial, 130 high, that a crow has taken over."""
    parts = [rod((0, 5, 0), (0, 130, 0), 1.7, "darksteel"), disc((0, 0, 0), (0, 7, 0), [(0, 12), (4, 11), (7, 5)], "concrete", 12, (0, 0, 1))]
    for k, w in enumerate((23, 21, 18, 15, 12)):
        z = -16 + k * 10
        bend = 7 if k == 1 else 0
        parts += [panel(tube([(-w, 118 - bend, z), (-w * 0.5, 118, z), (w, 118, z)], [0.7] * 3, "steel", exact=6), 60), box((0, 118, z), (3, 2.6, 2.6), "black", edge=0.4)]
    parts += [post((0, 118, 4), (2, 2, 48), "steel")]
    parts += [rod((x, 98, 0), (x, 99, 26 * s), 0.6, "steel", 6) for x in (0,) for s in (-1, 1)] + [panel(tube([(0, 98 + dy, 26 * s) for dy in (-6, 6)], [0.6] * 2, "steel", exact=6), 60) for s in (-1, 1)]
    parts += [rod((0, 84, 0), (x, 5, z), 0.45, "steel", 4) for x, z in ((22, 14), (-24, 8), (2, -26))]
    parts += [panel(tube([(0, 116, 3), (2.4, 90, 2), (1.6, 60, 2.4), (3, 30, 2), (7, 2, 6)], [0.6] * 5, "black", 4), 60)]
    return parts + crow((0, 119.2, 13), 0.95, 62)


def billboard_parts():
    """600 wide (x), 190 high, a thin frame with lamps. The picture itself is a quad in the game."""
    parts = [box((0, 95, 0), (598, 188, 8), "darksteel", edge=0)]
    parts += [post((0, y, 5), (612, 9, 11), "paint_green") for y in (0, 190)] + [post((x * 302, 95, 5), (9, 196, 11), "paint_green") for x in (-1, 1)]
    for k in range(13):  # the back is all timber and struts
        parts.append(post((-288 + k * 48, 95, -6), (5, 184, 5), "wood"))
    parts += [post((0, y, -10), (596, 6, 4), "wood") for y in (40, 95, 150)]
    for x in (-240, -80, 80, 240):
        parts += [post((x, 95, -14), (9, 190, 7), "darksteel"), bar((x, 150, -16), (x, 2, -78), 3.6, "darksteel"), bar((x, 3, -16), (x, 3, -80), 3.6, "darksteel"), bar((x, 80, -16), (x, 60, -52), 2.6, "darksteel")]
    parts += [box((0, -9, 26), (600, 3, 34), "crate", edge=0.6)] + [bar((x, -9, 40), (x, -26, 2), 2, "darksteel") for x in range(-280, 281, 112)]
    for x, drop in ((-220, 0), (0, 0), (220, 1)):  # one lamp has let go
        if drop:
            parts += [panel(tube([(x, 194, 2), (x, 212, 18), (x + 6, 196, 40), (x + 8, 172, 46)], [2] * 4, "darksteel", exact=6), 50)]
        else:
            parts += [panel(tube([(x, 194, 2), (x, 212, 14), (x, 216, 36), (x, 212, 50)], [2] * 4, "darksteel", exact=6), 50)]
        head = [disc((0, 0, 0), (0, 12, 0), [(0, 16), (1, 16.6), (6, 11), (10, 5), (12, 3)], "paint_green", 14, (0, 0, 1), 50)] + ([] if drop else [blob((0, 0.6, 0), (7, 4, 7), "glow_lamp", 9)])
        parts += [moved(o, (x + (8 if drop else 0), 160 if drop else 201, 47 if drop else 52), rx(-8 if drop else 32) @ rz(24 if drop else 0)) for o in head]
    return parts + crow((-118, 194.4, 4), 1.7, 30) + crow((-84, 194.4, 4), 1.55, -40)


def clock_parts():
    """220 across, facing +z, 12 deep. It is told in bones."""
    parts = [disc((0, 0, -6), (0, 0, 7), [(0, 108), (2, 112), (8, 112), (12, 108), (12, 101), (8.6, 98)], "darksteel", 36, (0, 1, 0), 40), disc((0, 0, 2), (0, 0, 5), [(0, 98.6), (1.6, 98.6)], "glow_window", 36)]
    parts += rivets([(math.cos(a) * 106.6, math.sin(a) * 106.6, 6) for a in (math.tau * k / 18 for k in range(18))], (0, 0, 1), 2.8, "steel")
    for k in range(12):  # finger bones for the hours, crossed at the quarters
        mark = bone((0, 74 if k % 3 == 0 else 80, 4.6), (0, 94, 4.6), 2.5 if k % 3 == 0 else 1.8)
        parts += [moved(o, rot=rz(30 * k)) for o in mark]
    minute = bone((0, -14, 7.4), (0, 72, 7.4), 3)
    hour = bone((0, -10, 6), (0, 46, 6), 4)
    parts += [moved(o, rot=rz(-118)) for o in minute] + [moved(o, rot=rz(52)) for o in hour]
    parts += skull((0, 1, 6.6), 1.9)
    # The back: plate, ribs, a hatch.
    parts += [disc((0, 0, -5.6), (0, 0, -9), [(0, 100), (2, 98)], "darksteel", 24)] + [moved(box((0, 0, -9), (190, 7, 4), "rust", edge=0.9), rot=rz(a)) for a in (0, 60, 120)] + [disc((0, 0, -8), (0, 0, -14), [(0, 26), (4, 26), (6, 22)], "brass", 18)]
    return parts


# ---- the foundry ----

def furnace_parts():
    """440 across, 740 high. Four mouths, and it is fed."""
    rows = [(0, 219, 0.16), (420, 219, 0.16), (470, 206, 0.2), (520, 178, 0.26), (565, 150, 0.32), (640, 140, 0.34), (735, 140, 0.34)]
    parts = [panel(prism([((0, y, 0), w, w, c) for y, w, c in rows], "iron"), 32)]
    for y, w, c, h in ((13, 228, 0.16, 26), (160, 226, 0.16, 18), (300, 226, 0.16, 18), (420, 228, 0.16, 26), (572, 158, 0.32, 20), (728, 158, 0.34, 24)):
        parts.append(bevel(prism([((0, y - h / 2, 0), w, w, c), ((0, y + h / 2, 0), w, w, c)], "darksteel"), 2.6, angle=50))
    for a in (0, 90, 180, 270):
        # The mouth: an arched door frame, fire behind, teeth above and below.
        n = 9
        arch = lambda r, z, y=70: [(math.cos(math.pi * k / (n - 1)) * r, y + math.sin(math.pi * k / (n - 1)) * r * 0.8, z) for k in range(n)]
        frame_ = [(98, 26), *[(x, y) for x, y, _ in arch(98, 0)], (-98, 26)]
        inner = [(80, 26), *[(x, y) for x, y, _ in arch(80, 0)], (-80, 26)]
        m = len(frame_)
        verts = [V(x, y, z) for z in (219, 246) for ring in (frame_, inner) for x, y in ring]
        faces = []
        for i in range(m - 1):
            o0, i0, o1, i1 = i, m + i, 2 * m + i, 3 * m + i
            faces += [(o0, o0 + 1, o1 + 1, o1), (i0, i1, i1 + 1, i0 + 1), (o1, o1 + 1, i1 + 1, i1), (o0, i0, i0 + 1, o0 + 1)]
        faces += [(0, 2 * m, 3 * m, m), (m - 1, 2 * m - 1, 4 * m - 1, 3 * m - 1)]
        lip = panel(make("lip", verts, faces, "darksteel"), 40)
        fire = make("fire", [V(x, y, 221) for x, y in inner], [tuple(range(m))], "glow_fire")
        teeth = []
        for k in range(-3, 4):
            top = 70 + math.sqrt(max(0, 1 - (k * 22 / 84) ** 2)) * 66
            teeth += [hull([(k * 22 + dx, y, 234 + dz) for dx, y, dz in ((-9, top + 6, -7), (9, top + 6, -7), (-9, top + 6, 7), (9, top + 6, 7), (-1.6, top - 30, 0), (1.6, top - 30, 0))], "rust", 0.8)]
            teeth += [hull([(k * 22 + dx, y, 238 + dz) for dx, y, dz in ((-9, 24, -7), (9, 24, -7), (-9, 24, 7), (9, 24, 7), (-1.6, 50, 0), (1.6, 50, 0))], "rust", 0.8)]
        tray = [hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((116, 26, 222), (116, 26, 268), (104, 4, 222), (104, 4, 262))], "darksteel", 2.4), blob((0, 24, 246), (92, 13, 17), "concrete", 12, 5, 0.12)]
        side = [lip, fire, *teeth, *tray]
        side += bone((-58, 32, 252), (-22, 42, 244), 3.4) + bone((20, 34, 256), (66, 38, 240), 3) + bone((-10, 30, 260), (14, 54, 236), 2.8) + skull((-36, 38, 246), 2.4, ry(-14) @ rx(8)) + skull((44, 40, 250), 2.2, ry(24) @ rz(16))
        # Eyes over it, pipes either side, a wheel.
        side += [moved(box((s * 46, 220, 220), (58, 24, 6), "glow_fire", edge=0), rot=rz(s * 13), about=(s * 46, 222, 0)) for s in (-1, 1)] + [moved(box((s * 46, 236, 226), (70, 11, 18), "darksteel", edge=1.6), rot=rz(s * 13), about=(s * 46, 222, 0)) for s in (-1, 1)]
        side += [panel(tube([(-156, 172, 238), (-156, 380, 238), (-150, 440, 226), (-126, 500, 190)], [13] * 4, "rust", exact=10), 50), panel(tube([(156, 172, 238), (156, 290, 238)], [13] * 2, "rust", exact=10), 50)] + [disc((x, y, 238), (x, y + 10, 238), [(0, 18), (10, 18)], "darksteel", 10, (0, 0, 1)) for x, y in ((-156, 250), (156, 196), (156, 272))]
        side += [panel(tube([(156 + math.cos(t) * 23, 234 + math.sin(t) * 23, 262) for t in (math.tau * k / 12 for k in range(13))], [3.4] * 13, "paint_red", exact=6), 60), rod((156, 234, 240), (156, 234, 266), 4, "steel")] + [rod((156 - math.cos(t) * 22, 234 - math.sin(t) * 22, 262), (156 + math.cos(t) * 22, 234 + math.sin(t) * 22, 262), 2.2, "paint_red", 6) for t in (0.4, 1.45, 2.5)]
        side += rivets([(x, 160, 226) for x in (-180, -110, -60, 0, 60, 110)] + [(x, 420, 228) for x in (-180, -120, -60, 0, 60, 120, 180)] + [(x, 300, 226) for x in (-110, -55, 0, 55, 110)], (0, 0, 1), 5, "rust")
        parts += [moved(o, rot=ry(a)) for o in side]
    return parts


def rail_parts():
    """160 of catwalk railing along z, standing on the catwalk's edge."""
    parts = [post((0, 21, z), (3.2, 42, 3.2), "paint_ochre") for z in (-78, 0, 78)] + [rod((0, y, -80), (0, y, 80), r, "paint_ochre") for y, r in ((41.6, 1.9), (22, 1.4))]
    parts += [box((0, 3.4, 0), (1.4, 6.8, 160), "darksteel", edge=0.3)] + [box((0, 1, z), (7, 2, 7), "darksteel", edge=0.4) for z in (-78, 0, 78)]
    return parts


def girder_parts():
    """An I-beam pillar, 40 across, 100 high: stretched to fit, so nothing on it may have a height."""
    half = [(20, 20), (20, 15.6), (6, 13.6), (3.6, 11), (3.6, -11), (6, -13.6), (20, -15.6), (20, -20)]
    ring = half + [(-x, z) for x, z in reversed(half)]
    parts = [panel(loft([[(x, y, z) for x, z in ring] for y in (0, 100)], "iron", 0), 30)]
    return parts + [box((s * 13, 50, z * 20.4), (5, 100, 1.6), "darksteel", edge=0.4) for s in (-1, 1) for z in (-1, 1)]


def pipes_parts():
    """300 of pipework along x, for walls. The big one carries what the drums do, and has split."""
    parts = []
    for y, r, mat, n in ((0, 13, "rust", 14), (34, 9, "paint_green", 12), (58, 6.6, "brass", 10)):
        parts.append(rod((-150, y, 0), (150, y, 0), r, mat, n))
        for x in (-145, 0, 145):
            parts += [disc((x + d, y, 0), (x + d + 3.4, y, 0), [(0, r * 1.36), (0.5, r * 1.42), (2.9, r * 1.42), (3.4, r * 1.36)], "darksteel" if mat != "brass" else mat, n + 2) for d in (-3.8, 0.4)]
            if mat != "brass":
                parts += [rod((x - 5.4, y + math.sin(a) * r * 1.22, math.cos(a) * r * 1.22), (x + 5.4, y + math.sin(a) * r * 1.22, math.cos(a) * r * 1.22), 1, "steel", 6) for a in (math.tau * k / 6 for k in range(6))]
    for x in (-75, 75):
        parts += [post((x, 29, -11), (9, 92, 6), "darksteel")] + [panel(tube([(x, y + math.sin(a) * r, math.cos(a) * r) for a in (math.pi * (k / 6 - 0.5) for k in range(7))], [(1, 3)] * 7, "darksteel", 4), 60) for y, r in ((0, 14), (34, 10), (58, 7.6))]
    # The wheel.
    parts += [disc((70, 34, 7), (70, 34, 14), [(0, 6), (4, 5), (7, 3)], "darksteel", 10), rod((70, 34, 10), (70, 34, 22), 1.8, "steel"), panel(tube([(70 + math.cos(t) * 13, 34 + math.sin(t) * 13, 20) for t in (math.tau * k / 14 for k in range(15))], [1.7] * 15, "paint_red", exact=6), 60)]
    parts += [rod((70 - math.cos(t) * 12, 34 - math.sin(t) * 12, 20), (70 + math.cos(t) * 12, 34 + math.sin(t) * 12, 20), 1.1, "paint_red", 6) for t in (0.3, 1.35, 2.4)]
    # The split: lips of torn metal, and what is coming out.
    parts += [hull([(-52, 1.5, 12.6), (-38, 4.4, 12.4), (-24, 1.6, 12.6), (-38, -3.6, 12.8), (-38, 0, 14)], "black")]
    parts += [hull([(-54, 1.8, 12.4), (-40, 4.6, 12), (-22, 2, 12.4), (-46, 6.4, 16.6), (-33, 7.4, 16), (-38, 5, 12.6)], "rust"), hull([(-54, 1.2, 12.6), (-38, -4, 12.4), (-22, 1.2, 12.6), (-44, -5.4, 16.4), (-32, -5, 16), (-38, -5.6, 12)], "rust")]
    parts += [blob((-38, 0, 13), (9, 3, 3), "gore", 9), seep((-41, -1, 13.8), 34, 3, (0, 0, 1), 2), seep((-33, -1, 13.8), 20, 2.2, (0, 0, 1), 6)]
    return parts


def cart_parts():
    """An ore cart, 96 long (x), and what the foundry burns."""
    parts = []
    outer = lambda y, w, d, c=7: [(x * (w - (c if j else 0)) if j else x * w, y, z * (d if j else d - c)) for x, z, js in ((1, 1, (0, 1)), (-1, 1, (1, 0)), (-1, -1, (0, 1)), (1, -1, (1, 0))) for j in js]
    parts.append(loft([outer(18, 33, 20), outer(26, 40, 26), outer(58, 48, 33), outer(58, 45, 30), outer(34, 40, 26)], "rust", 0))
    parts.append(panel(tube([(x, 59, z) for x, y, z in outer(0, 48, 33)] + [outer(59, 48, 33)[0]], [2.2] * 9, "darksteel", exact=6), 30))
    for x in (-30, 0, 30):
        for s in (-1, 1):
            parts += [box((x, 41, s * 31.4), (5, 36, 3), "darksteel", rot=rx(s * 12), edge=0.6)] + rivets([(x, y, s * (28.6 + (y - 26) * 0.21 + 2.6)) for y in (30, 40, 50)], (0, 0, s), 1.2, "steel")
    parts += [post((0, 15, s * 13), (92, 6, 6), "darksteel") for s in (-1, 1)] + [box((s * 49, 15, 0), (6, 9, 20), "wood", edge=1) for s in (-1, 1)]
    for x in (-26, 26):
        parts.append(rod((x, 10, -30), (x, 10, 30), 2.2, "steel"))
        for s in (-1, 1):
            parts += [disc((x, 10, s * 23), (x, 10, s * 30), [(0, 11.4), (1.4, 11.4), (1.8, 10), (6.4, 10), (7, 9), (5, 8), (5, 3.4), (7, 3)], "steel", 18)]
    parts += [panel(tube([(-46, 50, s * 20), (-60, 62, s * 20)], [1.6] * 2, "darksteel", exact=6), 50) for s in (-1, 1)] + [rod((-60, 62, -22), (-60, 62, 22), 1.9, "wood")]
    # The load.
    rng = random.Random(12)
    parts.append(blob((0, 48, 0), (42, 14, 27), "bone", 12, 2, 0.1))
    for x, z, y, t, k in ((-26, 8, 62, 20, 1.5), (-6, 15, 64, -12, 1.55), (15, 12, 63, 26, 1.45), (30, -6, 61, 70, 1.4), (4, -10, 69, 8, 1.6), (-19, -13, 64, 170, 1.45), (17, -17, 63, 200, 1.4)):
        parts += skull((x, y, z), k, ry(t) @ rx(rng.uniform(-22, 10)) @ rz(rng.uniform(-24, 24)))
    parts += bone((-36, 58, -4), (-12, 72, 4), 2) + bone((22, 60, 22), (46, 66, 2), 1.9) + bone((-10, 62, -24), (14, 74, -4), 1.8) + bone((26, 62, -20), (2, 70, 6), 1.7)
    return parts


def exit_pad_parts():
    """The way out: 220 across. A heart you stand on."""
    parts = [disc((0, -3, 0), (0, 5, 0), [(0, 110), (4, 110), (8, 104), (8, 90), (6.6, 88)], "darksteel", 32, (0, 0, 1), 34), disc((0, -2, 0), (0, 3.8, 0), [(0, 89), (5.6, 89)], "iron", 32, (0, 0, 1))]
    for k in range(8):  # tread plates, leaving a ring of gaps
        a = math.tau * k / 8 + math.tau / 16
        parts.append(panel(loft([[(math.cos(a + t) * r, y, math.sin(a + t) * r) for t, r in ((-0.36, 86), (-0.18, 86), (0, 86), (0.18, 86), (0.36, 86), (0.34, 64), (0, 62), (-0.34, 64))] for y in (3.4, 5.2)], "steel", 0), 40))
    outline = []
    for k in range(28):
        t = math.tau * k / 28
        outline.append((16 * math.sin(t) ** 3 * 2.7, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 2.7 + 5))
    parts += [loft([[(x * g, y, -z * g) for x, z in outline] for y, g in ((3.4, 1.14), (5.6, 1.14), (6.2, 1.1))], "darksteel", 0), loft([[(x, y, -z) for x, z in outline] for y in (5, 6.8)], "glow_fire", 0)]
    beat = [(-46, 0), (-18, 0), (-10, 12), (-2, -22), (8, 16), (14, 0), (46, 0)]
    parts.append(tube([(x * 0.86, 6.9, z * 0.9 - 2) for x, z in beat], [(1.8, 0.8)] * len(beat), "black", 4))
    for k in range(8):  # beacons round the rim
        a = math.tau * k / 8
        x, z = math.cos(a) * 98, math.sin(a) * 98
        parts += [disc((x, 4, z), (x, 9, z), [(0, 9), (3, 9), (5, 7.4)], "paint_ochre", 12, (0, 0, 1)), blob((x, 9.4, z), (5.6, 5, 5.6), "glow_lamp", 9)]
    return parts


RUST = (0.33, 0.15, 0.07)
OLD_BLOOD = (0.36, 0.05, 0.04)
SMALL = {  # name: (file, texture, edge width, nook depth, view, marks, scale)
    "lamp": ("Lamp", 192, 0.4, 6, (0.9, 0.2, 1), [], 0.6),
    "pallet": ("Pallet", 512, 0.45, 5, (0.9, 0.7, -1), [], 0.8),
    "tyres": ("Tyres", 384, 0.4, 5, (0.9, 0.6, 1), [], 0.7),
    "crane": ("Crane", 2048, 5, 40, (0.5, 0.25, 1), [], 6.0),
    "track": ("Track", 768, 0.6, 6, (0.9, 0.7, 1), [], 1.0),
    "wire": ("Wire", 384, 0.3, 4, (0.5, 0.4, 1), [], 0.6),
    "escape": ("Escape", 512, 0.4, 6, (1, 0.4, 0.7), [right(stain(0.5, 0.95, 1), (51, 24, 34), 26, OLD_BLOOD, depth=6), right(stain(0.4, 0.7, 4), (51, 29, 49), 17, OLD_BLOOD, depth=6)], 0.8),
    "vent": ("Vent", 768, 0.7, 8, (0.7, 0.6, 1), [drip((44, 50, 20), 20, 1.2), drip((-20, 52, -34), 16, 1.2)], 1.0),
    "water_tower": ("WaterTower", 1024, 1.0, 12, (0.6, 0.3, 1), [], 1.6),
    "aerial": ("Aerial", 256, 0.3, 5, (0.9, 0.35, 1), [], 0.7),
    "billboard": ("Billboard", 1024, 1.2, 14, (0.5, 0.25, 1), [], 2.4),
    "clock": ("Clock", 1024, 1.4, 12, (0.35, 0.15, 1), [], 1.6),
    "furnace": ("Furnace", 2048, 4, 34, (0.75, 0.25, 1), [drip((-156, 246, 252), 60, 5), drip((156, 190, 252), 50, 5)], 4.0),
    "rail": ("Rail", 384, 0.4, 5, (0.9, 0.4, 0.6), [], 0.8),
    "girder": ("Girder", 384, 0.6, 8, (0.8, 0.4, 1), [], 1.2),
    "pipes": ("Pipes", 768, 0.6, 8, (0.4, 0.3, 1), [], 1.2),
    "cart": ("Cart", 768, 0.6, 7, (0.8, 0.5, 1), [], 1.0),
    "exit_pad": ("ExitPad", 1024, 1.0, 9, (0.6, 0.7, 1), [], 1.6),
}


def small(name):
    file, size, wear, ao, view, marks, scale = SMALL[name]
    finish(globals()[name + "_parts"](), file, size, wear, ao, view, marks, scale)


def container_blue_parts():  # for clay.py
    return container_parts("paint_blue")


ALL = {**{f"container_{n}": (lambda n=n: container(f"paint_{n}", "Container" + n.title())) for n in ("red", "blue", "green", "ochre")}, "boxcar": boxcar, **{n: (lambda n=n: small(n)) for n in SMALL}}
