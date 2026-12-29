"""What makes each place its own: the bandstand in the park, the shelves and signs of the parade, and the canal's barges."""
from props import CREAM, INK, back, finish, front, leg
from remains import *
from scenery import disc, post, rod
from ship import cable, ring
from glyphs import lines, text
from weather import drip
from yard import hanging, shrouded


def turned_post(x, z, y0, y1, r=4.2):
    """Wood off a lathe: square ends, a swelling, and rings."""
    long = y1 - y0
    rows = [(0, 1.5), (4, 1.5), (5, 1.0), (8, 1.35), (11, 0.9), (long * 0.35, 1.12), (long * 0.7, 0.86), (long - 14, 0.8), (long - 11, 1.3), (long - 8, 0.9), (long - 5, 1.45), (long, 1.45)]
    return disc((x, y0, z), (x, y1, z), [(h, w * r) for h, w in rows], "trimup", 12, (0, 0, 1))


def tuba(at):
    """On its chair, bell up, with somebody in it to the thigh."""
    x, y, z = at
    parts = [disc((x, y + 14, z), (x, y + 62, z), [(0, 3), (14, 4.2), (26, 7), (36, 11.5), (43, 18), (47, 25), (48, 25.6), (47, 23.5), (42, 16), (34, 9)], "brass", 28, (0, 0, 1))]
    parts += [cable([(x + 11 * math.cos(a), y + 15 + 14 * math.sin(a), z + side) for a in [math.tau * k / 12 + 1.2 for k in range(11)]], thick, "brass", 0.25, 9) for side, thick in ((0, 3.4), (5.5, 2.2))]
    parts += [disc((x - 4 + 4.4 * k, y + 14, z + 8), (x - 4 + 4.4 * k, y + 29, z + 8), [(0, 1.9), (12, 1.9), (12.4, 0.6), (15, 0.6), (15, 1.4)], "brass", 10, (0, 0, 1)) for k in range(3)]
    parts += leg((x - 5, y + 48, z), (x - 9, y + 84, z + 3), (x - 25, y + 101, z + 9), (-1, 0.3)) + leg((x + 6, y + 48, z), (x + 9, y + 82, z - 3), (x + 13, y + 110, z + 2), (0.7, 0.7))
    parts += [box((x, y - 2, z), (30, 2, 26), "wood", edge=0.4)] + [rod((x + sx * 12, y - 32, z + sz * 10), (x + sx * 12, y - 2, z + sz * 10), 1.0, "darksteel", 6) for sx in (-1, 1) for sz in (-1, 1)]
    return parts


def bandstand():
    """Eight-sided, 360 across and 330 high, for the association's summer concerts. The floor is 40 up, its steps face +z."""
    rng = random.Random(12)
    corner = lambda k, r, y: V(math.sin(math.radians(22.5 + 45 * k)) * r, y, math.cos(math.radians(22.5 + 45 * k)) * r)
    octagon = lambda r, y: [corner(k, r, y) for k in range(8)]
    parts = [loft([octagon(176, 0), octagon(176, 6), octagon(170, 8), octagon(170, 34)], "brickwork", 0), loft([octagon(180, 34), octagon(180, 40), octagon(170, 40.4)], "trim", 0), loft([octagon(172, 38), octagon(172, 40.8)], "crate", 0)]
    for k in range(24):  # the boards run to the middle of each side, like cut cake
        z = -165 + 14.4 * k
        half = min(161, 227 - abs(z) - 7.2)
        if abs(z) < 160:
            parts.append(box((0, 41, z), (2 * half, 2, 13.8), "crate", rot=rz(rng.uniform(-0.12, 0.12)), edge=0.2))
    for k in range(3):
        parts.append(box((0, (3 - k) * 5.6, 176 + 15 * k), (84, (3 - k) * 11.2, 17), "concrete", edge=0.6))
    for k in range(8):
        a = corner(k, 160, 0)
        parts.append(turned_post(a.x, a.z, 42, 172))
        if k == 7:
            continue  # the way in: between the last corner and the first
        b = corner(k + 1, 160, 0)
        broken = k == 2
        for y, r in ((76, 2.4), (50, 1.8)):
            if broken and y == 76:
                parts += [rod(a + V(0, y, 0), a.lerp(b, 0.42) + V(0, y - 3, 0), r, "trim", 8), rod(a.lerp(b, 0.5) + V(0, 46, 16), b + V(0, y, 0), r, "trim", 8)]
            else:
                parts.append(rod(a + V(0, y, 0), b + V(0, y, 0), r, "trim", 8))
        for j in range(1, 9):
            if broken and j in (4, 5):
                continue
            p = a.lerp(b, j / 9)
            parts.append(disc((p.x, 50, p.z), (p.x, 76, p.z), [(0, 1.1), (5, 1.1), (9, 2.0), (14, 1.0), (21, 1.5), (26, 1.0)], "trimup", 7, (0, 0, 1)))
    for k in range(8):  # brackets under the eaves, and what's left of the bunting
        a, b = corner(k, 160, 172), corner((k + 1) % 8, 160, 172)
        way = (b - a).normalized()
        for p, d in ((a, way), (b, -way)):
            parts.append(cable([p + V(0, -30, 0), p + d * 6 + V(0, -14, 0), p + d * 24 + V(0, -3, 0)], 1.5, "trim", 0.2, 6))
        parts.append(box((a + b) / 2 + V(0, 4, 0), ((b - a).length + 6, 9, 6), "trim", rot=ry(math.degrees(math.atan2(-way.z, way.x))), edge=0.6))
        if k in (3, 6):
            continue
        sag = [a.lerp(b, t) + V(0, -8 - 26 * (1 - (2 * t - 1) ** 2), 0) + V(way.z, 0, -way.x) * -5 for t in [j / 12 for j in range(13)]]
        parts.append(panel(tube(sag, [0.5] * 13, "canvas", exact=5), 60))
        for j in range(1, 12):
            if rng.random() < 0.2:
                continue
            p, drop, lean = sag[j], rng.uniform(9, 13), rng.uniform(-3, 3)
            parts.append(hull([p + way * w + V(0, 0.4, 0) + V(way.z, 0, -way.x) * o for w in (-4.4, 4.4) for o in (-0.2, 0.2)] + [p + V(0, -drop, 0) + V(way.z, 0, -way.x) * lean], ("bunting", "canvas", "paint_blue")[j % 3]))
    # The roof: a bell of old green copper, a seam up every ridge and two between.
    bell = [(172, 197), (178, 200), (184, 194), (196, 168), (212, 134), (232, 102), (254, 74), (274, 48), (290, 26), (300, 14), (306, 12)]
    parts.append(panel(loft([octagon(r, y) for y, r in bell], "paint_green", 0), 24))
    for k in range(8):
        for t in (0, 1 / 3, 2 / 3):
            line = [corner(k, r, y).lerp(corner((k + 1) % 8, r, y), t) + V(0, 0.8, 0) for y, r in bell[1:-1]]
            parts.append(panel(tube(line, [2.4 if t == 0 else 1.1] * len(line), "paint_green", exact=5), 60))
    parts.append(disc((0, 300, 0), (0, 338, 0), [(0, 14), (4, 15), (7, 8), (12, 6), (17, 9), (22, 9), (27, 4), (38, 0.6)], "brass", 16, (0, 0, 1)))
    parts.append(loft([octagon(192, 178), octagon(60, 230)], "crate", 0))  # the boards you see from inside
    parts += tuba((-18, 76, -30))
    for x, z, a in ((-84, -58, 30), (66, -70, -25), (86, 14, -60)):  # stands, and one knocked over
        parts += [rod((x, 42, z), (x, 86, z), 0.8, "darksteel", 6), moved(box((0, 0, 0), (22, 15, 1), "darksteel", rot=rx(-20), edge=0.2), rot=ry(a), by=(x, 90, z)), moved(box((0, 0.5, 1), (17, 12, 0.4), "sheet", rot=rx(-20), edge=0), rot=ry(a), by=(x, 90, z))]
        parts += [rod((x, 50, z), (x + 11 * math.cos(b), 42.4, z + 11 * math.sin(b)), 0.6, "darksteel", 5) for b in (0.4, 2.5, 4.6)]
    parts += [puddle(-14, 6, 17, 4, 42.2), box((0, 158, 158), (150, 20, 3), "paint_green", edge=0.5)]
    finish(parts, "Bandstand", 2048, 0.9, 16, (0.5, 0.25, 1), [front(text("MORROW HEIGHTS SILVER BAND", 26, 0.4), (0, 158, 160), 132, CREAM, depth=3, worn=0), drip((-18, 42, 175), 30, 2)], 2.0)


def shelf():
    """Down an aisle, 240 long (x), 40 deep and 86 high: the firm's own brand, picked over."""
    rng = random.Random(8)
    parts = [box((0, 43, 0), (238, 82, 2), "enamel", edge=0.3), box((0, 4, 0), (240, 8, 38), "paint_green", edge=0.8)]
    parts += [box((x, 43, 0), (3, 86, 6), "darksteel", edge=0.4) for x in (-119, -40, 40, 119)]
    for s in (-1, 1):
        for row, y in enumerate((9, 34, 59)):
            deep = 17 - 2 * row
            if row:
                parts += [box((0, y - 1, s * (1 + deep / 2)), (238, 1.6, deep), "enamel", rot=rx(s * (1.5 if row == 1 else 0)), edge=0.2)]
            parts.append(box((0, y - 0.8, s * (1.6 + deep)), (238, 4, 1), "paint_red", edge=0.2))
            x = -112.0
            while x < 112:
                kind, many = rng.choice(("tin", "tin", "jar", "box", "gap", "gap")), rng.randint(3, 6)
                colour = rng.choice(("paint_red", "paint_ochre", "paint_blue", "enamel"))
                for _ in range(many):
                    if x > 112:
                        break
                    z = s * (deep - 5 + rng.uniform(-1.6, 1))
                    if kind == "tin" and rng.random() < 0.88:
                        tip = rng.random() < 0.06
                        tin = [disc((x, y, z), (x, y + 11, z), [(0, 3.5), (0.5, 3.8), (1.1, 3.55), (9.9, 3.55), (10.5, 3.8), (11, 3.5)], "steel", 10, (0, 0, 1)), disc((x, y + 1.8, z), (x, y + 9.2, z), [(0, 3.72), (7.4, 3.72)], colour, 10, (0, 0, 1))]
                        parts += [moved(o, rot=rz(88), about=(x, y + 3.6, z)) for o in tin] if tip else tin
                        x += 8.1
                    elif kind == "jar" and rng.random() < 0.8:
                        parts += [disc((x, y, z), (x, y + 13, z), [(0, 4.2), (1, 4.6), (9.5, 4.6), (11.5, 3.4), (13, 3.4)], "gore" if rng.random() < 0.5 else "wax", 10, (0, 0, 1)), disc((x, y + 12.4, z), (x, y + 15, z), [(0, 3.9), (2.4, 3.9), (2.6, 3.4)], "paint_green", 10, (0, 0, 1))]
                        x += 10.4
                    elif kind == "box":
                        parts.append(box((x + 1.5, y + 7.5, z), (9, 15, 5), colour, rot=ry(rng.uniform(-6, 6)), edge=0.2))
                        x += 10.8
                    else:
                        x += 8
                x += rng.uniform(1, 4)
    # Fresh, over the end of the middle shelf.
    parts += limp_hand((66, 36, 13), (0.15, -0.35, 1), (0, -1, -0.2), 0.7, 1.15, "deadskin") + [panel(tube([V(60, 37, -1), V(66, 36.4, 14)], [3.6, 2.5], "shirt", exact=10), 60), seep((67, 32, 18.6), 13, 2, (0, 0, 1), 2)]
    parts += [box((0, 90, 0), (150, 14, 2.4), "paint_green", edge=0.4)] + [box((s * 60, 84, 0), (3, 8, 2), "darksteel", edge=0) for s in (-1, 1)]
    says = text("OUR OWN PEOPLE", 26, 0.4)
    finish(parts, "Shelf", 1024, 0.4, 7, (0.5, 0.35, 1), [front(says, (0, 90, 1.6), 92, CREAM, depth=2, worn=0)] + [front(text(w, 20, 0.44), (x, y, 18.4 - 2 * (y > 40)), 16, CREAM, depth=2, worn=0) for w, x, y in (("2 FOR 1", -80, 33), ("LOCAL", 20, 33), ("REDUCED", 70, 58), ("2 FOR 1", -30, 58))], 0.9)


def sign_mart():
    """Over the supermarket's doors: 640 across, 70 high, its back against the wall."""
    parts = [box((0, 0, 4), (640, 70, 8), "enamel", edge=1)] + [box((0, y, 6), (648, 7, 12), "paint_red", edge=1) for y in (-34, 34)] + [box((s * 322, 0, 6), (7, 70, 12), "paint_red", edge=1) for s in (-1, 1)]
    parts += [cable([(x, 38, 6), (x, 52, 14), (x, 50, 26)], 1.4, "darksteel", 0.2, 6) for x in (-210, 0, 210)] + [disc((x, 52, 26), (x, 42, 28), [(0, 2), (4, 4), (9, 10), (10, 10), (8, 8)], "darksteel", 14, (0, 0, 1)) for x in (-210, 0, 210)] + [disc((x, 45, 27.4), (x, 41, 28.4), [(0, 3), (3, 4), (4, 2)], "glow_lamp", 10, (0, 0, 1)) for x in (-210, 0, 210)]
    says = lines(text("MORROW MART", 80, 0.46), text("EVERYTHING MUST GO. EVERYBODY TOO", 24, 0.4), gap=0.3)
    finish(parts, "SignMart", 1024, 0.8, 8, (0.2, 0.2, 1), [front(says, (0, 0, 8.4), 310, (0.45, 0.04, 0.03), depth=5, worn=0), drip((-250, 30, 9), 50, 4), drip((290, 30, 9), 44, 4)], 1.8)


def sign_home():
    """By the show home: 150 across, 120 high."""
    parts = [post((s * 66, 58, 0), (7, 116, 7), "trim") for s in (-1, 1)] + [box((0, 80, 0), (140, 76, 5), "trim", edge=0.8), box((0, 80, 2.8), (130, 66, 1), "paint_blue", edge=0.3)]
    parts += [disc((s * 66, 116, 0), (s * 66, 127, 0), [(0, 3), (2, 5), (6, 5.4), (10, 3), (11, 0.6)], "trimup", 12, (0, 0, 1)) for s in (-1, 1)]
    says = lines(text("SHOW HOME", 40, 0.44), text("PLEASE DO NOT WAKE", 20, 0.4), text("THE FAMILY", 20, 0.4), text("A MORROW COMMUNITY", 14, 0.4), gap=0.5)
    finish(parts, "SignHome", 512, 0.5, 6, (0.3, 0.2, 1), [front(says, (0, 80, 4), 92, CREAM, depth=3, worn=0)], 1.0)


def barge():
    """470 long (z), 150 wide, sitting 34 out of the water at y=0: sent back, and nobody's signed for them."""
    rng = random.Random(6)
    def rib(z, half, low, high, flat=0.72):
        return [V(-half * flat, low, z), V(-half * 0.95, low + 12, z), V(-half, high, z), V(half, high, z), V(half * 0.95, low + 12, z), V(half * flat, low, z)]
    keys = [(-235, 58, -8, 40), (-222, 70, -22, 36), (-180, 75, -30, 34), (120, 75, -30, 34), (180, 70, -28, 36), (215, 52, -20, 42), (235, 24, -4, 50)]
    parts = [panel(loft([rib(*r) for r in keys], "primer", 0), 40)]
    edge_ = lambda s: [V(s * w, h + 1.5, z) for z, w, _, h in keys]
    parts += [panel(tube(edge_(s), [(3.4, 3)] * len(keys), "rust", exact=8), 60) for s in (-1, 1)]
    parts += [box((s * 69, 44, -10), (4, 22, 300), "paint_green", edge=0.8) for s in (-1, 1)] + [box((0, 44, z), (142, 22, 4), "paint_green", edge=0.8) for z in (-160, 140)]
    parts.append(box((0, 36.2, -10), (136, 1, 296), "black", edge=0))
    for k in range(10):  # head to toe, and one on top
        x, z, y, turn = -50 + 25 * (k % 5), 66 - 84 * (k // 5), 38 + (3 if k % 2 else 0), 0
        way = 1 if k % 2 else -1
        for o in shrouded(lambda px, py, pz, x=x, z=z, y=y, way=way, lean=rng.uniform(-3, 3): V(x + px * way + lean * py / 36, y + pz + 7, z + way * (py - 36)), k % 2):
            parts.append(thin(o, 900))
    for o in shrouded(lambda px, py, pz: V((py - 36) * 0.86 + 6, 57 + pz, 40 + px + 0.5 * (py - 36)), 0):
        parts.append(thin(o, 1200))
    # A tarpaulin over the rest of them, tied down along both sides, its near end thrown back.
    rows = []
    for i in range(25):
        z = lerp(-158, -46, i / 24)
        rows.append([V(-76 + 152 * j / 26, 57 + 15 * max(0, math.sin(math.pi * j / 26)) ** 0.6 + 5 * math.sin(j * 0.72 + 0.6 * math.sin(i * 0.5)) * math.sin(math.pi * j / 26) + 2.4 * math.sin(i * 0.9 + j * 0.4) - (16 if j in (0, 26) else 0) + (6 * math.sin(j * 0.9) if i == 24 else 0), z + 7 * math.sin(j * 0.55) * (i / 24) ** 3) for j in range(27)])
    n = 27
    cloth = make("tarp", [q for r in rows for q in r], [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(24) for k in range(26)], "tarpaulin")
    mod = cloth.modifiers.new("thick", "SOLIDIFY")
    mod.thickness = 1.2
    activate(cloth)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    parts.append(panel(cloth, 70))
    for k in range(6):
        for s in (-1, 1):
            parts.append(rod((s * 75, 43, -150 + 20 * k), (s * 75.5, 32, -146 + 20 * k), 0.7, "hemp", 5))
    # The cabin, right aft, with a stove going.
    parts += [box((0, 58, -196), (92, 46, 50), "paint_ochre", edge=1.5), panel(loft([[V(x, 80 + 6 * math.cos(x / 34), z) for x in range(-52, 53, 8)] + [V(52, 78, z), V(-52, 78, z)] for z in (-226, -166)], "paint_green", 0), 40)]
    parts += [box((s * 25, 62, -170.4), (20, 17, 1.4), "trim", edge=0.3) for s in (-1, 1)] + [box((s * 25, 62, -169.8), (16, 13, 1), "glow_window", edge=0) for s in (-1, 1)] + [box((0, 57, -170), (22, 40, 1.6), "paint_red", edge=0.4)]
    parts += [disc((30, 82, -204), (30, 116, -204), [(0, 5), (2, 4), (28, 4), (28, 6.6), (32, 6.6), (34, 3)], "darksteel", 12, (0, 0, 1))]
    parts += [post((s * 34, 52, 205), (8, 22, 8), "darksteel") for s in (-1, 1)] + [cable([(34, 58, 205), (38, 50, 216), (30, 44, 224), (12, 49, 214), (-20, 48, 208), (-34, 58, 205)], 2.0, "hemp", 0.15, 7)]
    parts += [ring((s * 77, 20, z), 11, 4.5, "rubber", ry(90), 20) for s in (-1, 1) for z in (-120, 30, 150)]
    finish(parts, "Barge", 2048, 0.9, 12, (0.7, 0.45, 1), [drip((s * 75, 34, z), 40, 3) for s in (-1, 1) for z in (-60, 90)], 2.0)


# How many times life size the engine's heart is, and how high its middle is off the floor. Levels.cs has the same.
BIG, MIDDLE = 55, 200


def dial(at, r, turn):
    """A pressure gauge facing `turn`, its needle well into the red."""
    x, y, z = at
    parts = [disc((0, 0, -3), (0, 0, 2), [(0, r * 0.9), (0.6, r * 1.1), (4.4, r * 1.1), (5, r * 0.96), (4, r * 0.92)], "brass", 26, (0, 1, 0)), disc((0, 0, 0), (0, 0, 1), [(0, r * 0.94), (1, r * 0.94)], "enamel", 26, (0, 1, 0))]
    parts += [box((r * 0.72 * math.cos(a), r * 0.72 * math.sin(a), 1.3), (r * 0.2, r * 0.05, 0.5), "black" if k < 7 else "red", rot=rz(math.degrees(a)), edge=0) for k, a in ((k, math.radians(220 - 28 * k)) for k in range(10))]
    parts += [rod((0, 0, 1.8), (r * 0.66 * math.cos(-0.35), r * 0.66 * math.sin(-0.35), 1.8), r * 0.05, "red", 5), disc((0, 0, 1), (0, 0, 2.6), [(0, r * 0.12), (1.6, r * 0.08)], "brass", 10, (0, 1, 0))]
    return [moved(o, rot=turn, by=(x, y, z)) for o in parts]


def engine():
    """What the heart that drives the ship hangs in: a cradle on a plinth, bands round it, and hoses clamped into every
    vessel. Built round the heart as heart.py has it, whose front is -z; 396 to the ceiling."""
    from heart import AORTA, CAVA, LUNG, spline
    lift = lambda p: V(p[0] * BIG, (p[1] - 0.1) * BIG + MIDDLE, p[2] * BIG)
    rng = random.Random(3)
    octagon = lambda r, y, deep=1.0: [V(r * math.sin(math.tau * (k + 0.5) / 8), y, r * deep * math.cos(math.tau * (k + 0.5) / 8)) for k in range(8)]
    parts = [loft([octagon(168, 0), octagon(168, 12), octagon(158, 16), octagon(150, 26), octagon(150, 34)], "concrete", 0), loft([octagon(142, 33), octagon(142, 38), octagon(134, 40)], "darksteel", 0)]
    parts += rivets([V(138 * math.sin(a), 40, 138 * math.cos(a)) for a in [math.tau * k / 24 for k in range(24)]], (0, 1, 0), 2.6)
    # Two hoops, held off the muscle on sprung pads, and the ribs they're riveted to.
    oval = lambda a, w, d, y: V(w * math.sin(a), y, d * math.cos(a))
    hoops = ((112, 78, 72), (176, 118, 100), (246, 126, 112))
    for y, w, d in hoops:
        line = [oval(math.tau * k / 48, w, d, y) for k in range(49)]
        parts.append(panel(tube(line, [(2.6, 8.5)] * 49, "iron", up=(0, 1, 0), exact=10), 60))
    ribs = [math.tau * (k + 0.5) / 6 for k in range(6)]
    for a in ribs:
        spine = spline([oval(a, 96, 90, 38), oval(a, 100, 88, 74), oval(a, 88, 82, 112), oval(a, 125, 107, 176), oval(a, 133, 119, 246), oval(a, 136, 122, 292)], 5)
        parts.append(panel(tube(spine, [(5.5, 7.5)] * len(spine), "darksteel", up=(math.cos(a), 0, -math.sin(a)), exact=8), 60))
        for y, w, d in hoops:
            out = oval(a, 1, 1, 0)
            parts += rivets([oval(a + s * 0.09, w + 3, d + 3, y) for s in (-1, 1)], tuple(out), 2.6)
            parts += [disc(oval(a + 0.25, w, d, y), oval(a + 0.25, w - 17, d - 17, y), [(0, 3), (1, 5), (3, 5), (3.1, 2.4), (11, 2.4), (11.1, 8), (15, 9)], "rust", 12), disc(oval(a + 0.25, w - 14, d - 14, y), oval(a + 0.25, w - 20, d - 20, y), [(0, 9), (4, 8.4), (6, 6)], "rubber", 12)]
    # Into the top of it, three from the ceiling.
    for (x, y, z), r, at in (((-0.22, 2.72, 0.1), 0.17, (-70, 20)), ((0.22, 2.78, 0.27), 0.15, (26, 62)), ((0.64, 2.66, 0.44), 0.16, (120, 40))):
        a, r = lift((x, y, z)), r * BIG
        up_ = V(at[0], 396, at[1])
        parts.append(cable([a, a + V(0, 16, 0), a.lerp(up_, 0.5) + V(rng.uniform(-9, 9), 4, 0), up_ - V(0, 16, 0), up_], r * 1.12, "rubber", 0.12, 14))
        parts += [disc(a + V(0, h, 0), a + V(0, h + 5, 0), [(0, r * 1.2), (0.6, r * 1.42), (4.4, r * 1.42), (5, r * 1.2)], "steel", 20) for h in (2, 11)] + [disc(up_ - V(0, 7, 0), up_, [(0, r * 1.3), (0.5, r * 2.1), (7, r * 2.1)], "iron", 20)]
    # And two as thick as a leg, from the great vessels down over the side and into the deck.
    for line, r, mid, foot in ((CAVA, 0.42, (-200, 338, -10), (-222, 0, -70)), (LUNG, 0.36, (196, 322, 40), (226, 0, 84))):
        a, way = lift(line[-1]), (lift(line[-1]) - lift(line[-2])).normalized()
        r *= BIG
        foot, mid = V(*foot), V(*mid)
        hose = spline([a - way * 6, a + way * 26, mid, mid.lerp(foot, 0.45) + V(foot.x * 0.12, 0, 0), foot + V(0, 40, 0), foot], 14)
        parts.append(panel(tube(hose, [r * (1.1 + (0.05 if k % 4 < 2 else 0)) for k in range(len(hose))], "rubber", up=(0, 0, 1), exact=18), 60))
        parts += [disc(a + way * h, a + way * (h + 6), [(0, r * 1.15), (0.6, r * 1.34), (5.4, r * 1.34), (6, r * 1.15)], "steel", 24) for h in (-4, 8)]
        parts += [disc(foot, foot + V(0, 14, 0), [(0, r * 1.9), (5, r * 1.9), (5.5, r * 1.3), (14, r * 1.25)], "iron", 24)] + rivets([foot + V(r * 1.6 * math.sin(math.tau * k / 8), 5, r * 1.6 * math.cos(math.tau * k / 8)) for k in range(8)], (0, 1, 0), 2.4)
        parts += [puddle(foot.x + 14, foot.z - r * 2.1, 26, 5 + int(r), 0.2)]
    # The engineer's desk, at the front of it, and the wheels nobody's allowed to touch.
    parts += [box((0, 59, -150), (150, 72, 16), "paint_green", edge=2), box((0, 96, -150), (156, 5, 22), "darksteel", edge=0.8)] + [box((s * 66, 22, -150), (9, 44, 12), "darksteel", edge=0.8) for s in (-1, 1)]
    for x, r in ((-48, 15), (0, 19), (48, 15)):
        parts += dial((x, 72, -159), r, ry(180))
    for s in (-1, 1):
        parts += [ring((s * 118, 78, -132), 19, 2.4, "paint_red", None, 26), rod((s * 118, 78, -132), (s * 100, 78, -86), 3, "steel", 8)]
        parts += [rod((s * 118 + 18 * math.cos(b), 78 + 18 * math.sin(b), -132), (s * 118 - 18 * math.cos(b), 78 - 18 * math.sin(b), -132), 1.3, "paint_red", 6) for b in (0.3, 1.35, 2.4)]
    parts += limp_hand((-60, 101, -152), (-0.35, -0.8, -0.6), (0.2, -0.3, -1), 0.8, 1.1, "living") + [puddle(-58, -156, 9, 3, 98.8)]
    says = lines(text("MAIN ENGINE", 36, 0.44), text("DO NOT EXCITE", 26, 0.4), gap=0.5)
    finish(parts, "Engine", 2048, 0.9, 14, (0.5, 0.2, -1), [back(says, (0, 38, -159), 62, CREAM, depth=4, worn=0), drip((-40, 98, -161), 40, 3)], 2.0)


ALL = {"engine": engine, "sign_engine": lambda: hanging("ENGINE ROOM", "SignEngine"), "bandstand": bandstand, "shelf": shelf, "sign_mart": sign_mart, "sign_home": sign_home, "barge": barge}
