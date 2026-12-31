"""What Morrow's Tower is furnished with: its lifts, its lobby, and offices as they were bought in 1971 and never replaced.
Everything faces +z and stands on the origin; sizes match the plain boxes the game collides with (TowerLevel.cs)."""
from city import b_
from props import CREAM, INK, WHITE, back, finish, front, left, right
from remains import *
from scenery import disc, post, rod
from ship import cable
from glyphs import lines, text
from weather import drip

GOLD = (0.9, 0.68, 0.28)


# ---- the lifts ----

def sunrise(x, y, z, r, mat="brass", rays=9, depth=1.2):
    """The firm's mark: half a sun coming up over a line."""
    parts = [hull([(x + math.cos(a) * r * 0.36, y + math.sin(a) * r * 0.36, zz) for a in (math.pi * k / 10 for k in range(11)) for zz in (z - 0.6, z + depth)], mat, 0.3)]
    for k in range(rays):
        a = math.pi * (k + 0.5) / rays
        d, n = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        long = r * (1 if k % 2 == 0 else 0.78)
        parts.append(hull([tuple(V(x, y, zz) + d * u + n * w) for zz in (z - 0.6, z + depth * 0.7) for u, w in ((r * 0.44, r * 0.045), (r * 0.44, -r * 0.045), (long, r * 0.1), (long, -r * 0.1))], mat, 0.2))
    return parts + [box((x, y - r * 0.07, z + depth * 0.2), (r * 2.1, r * 0.08, depth * 1.4), mat, edge=0.2)]


def lift_leaf():
    """One of a pair of lift doors: 48 across, 114 high, 4 through. The edge that meets the other is at +x."""
    parts = [b_(-24, 24, 0, 114, -2, 2, "darksteel", 0.5)]
    for s in (-1, 1):
        parts += [b_(-22, 22, 4, 40, s * 2, s * 2.9, "brass", 0.4), b_(-19.5, 19.5, 6.5, 37.5, s * 2.6, s * 3.2, "paint_green", 0.3)]
        parts += [b_(-22 + 7.6 * k, -17.5 + 7.6 * k, 46, 110, s * 2, s * 3.1, "brass" if k % 2 else "steel", 0.5) for k in range(6)]
    parts += [b_(23, 24.6, 0, 114, -2.4, 2.4, "rubber", 0.3), b_(-24, 24, 0, 3, -2.6, 2.6, "steel", 0.3)]
    finish(parts, "LiftLeaf", 512, 0.8, 5, (0.4, 0.2, 1), [drip((-8, 46, 3), 18, 0.8)], 0.7)


def lift_frame():
    """Round a lift's doors on the landing: the opening's 96 across and 114 high; 170 across and 190 high in all, 12 deep.
    The needle over it is pointing at a floor there isn't."""
    parts = []
    for s in (-1, 1):
        parts += [b_(s * 48, s * 58, 0, 118, 0, 9, "marbledark", 0.8), b_(s * 58, s * 70, 0, 130, 0, 6, "marble", 0.8), b_(s * 70, s * 84, 0, 8, 0, 11, "marbledark", 0.8), b_(s * 71, s * 80, 8, 140, 0, 4.5, "marble", 0.7), b_(s * 49, s * 50.6, 0, 116, 8, 10.4, "brass", 0.4)]
    parts += [b_(-58, 58, 114, 124, 0, 9.4, "marbledark", 0.8), b_(-70, 70, 124, 134, 0, 6.6, "marble", 0.8), b_(-82, 82, 134, 141, 0, 10, "marbledark", 0.8)]
    n = 24
    arc = [(math.cos(math.pi * k / n), math.sin(math.pi * k / n)) for k in range(n + 1)]
    parts += [hull([(40 * c, 141 + 40 * s, z) for c, s in arc for z in (0, 6)], "marble", 0.8), hull([(34 * c, 143 + 34 * s, z) for c, s in arc for z in (5, 7.4)], "brass", 0.5), hull([(31 * c, 144 + 31 * s, z) for c, s in arc for z in (7, 8)], "clockface", 0.2)]
    parts += [box((26.5 * math.cos(a), 144.5 + 26.5 * math.sin(a), 8.3), (1.4, 5.5, 0.5), "ink", rot=rz(math.degrees(a) - 90), edge=0) for a in (math.pi * (k + 0.5) / 9 for k in range(9))]
    parts += [box((10, 153, 9), (25, 2.2, 0.8), "red", rot=rz(38), edge=0.3), blob((0, 145, 9), 2.6, "brass", 12)]
    parts += [box((63, 52, 6.6), (7, 13, 1.4), "brass", edge=0.5), disc((63, 54.6, 7), (63, 54.6, 8.4), [(0, 1.9), (0.9, 1.8), (1.4, 1.2)], "glow_lamp", 12), disc((63, 49.4, 7), (63, 49.4, 8.4), [(0, 1.9), (0.9, 1.8), (1.4, 1.2)], "enamel", 12)]
    finish(parts, "LiftFrame", 1024, 0.35, 7, (0.35, 0.15, 1), [], 0.9)


def lift_cab():
    """The inside of a lift 160 across, 176 deep (its middle at the origin) and 132 high, open at both ends: panels, a rail,
    a lamp, a speaker and more buttons than there are floors."""
    parts = []
    for s in (-1, 1):
        parts += [box((s * 79, 66, -58.5 + 58.5 * k), (2.4, 118, 55), "wood", edge=0.8) for k in range(3)] + [box((s * 77.4, 84, -58.5 + 58.5 * k), (1.4, 66, 43), "wood", edge=1) for k in range(3)]
        parts += [b_(s * 80, s * 76, 0, 9, -88, 88, "darksteel", 0.5), b_(s * 80, s * 76.6, 40, 43, -88, 88, "brass", 0.4)]
        parts += [rod((s * 72, 38, -80), (s * 72, 38, 80), 1.7, "brass", 10)] + [rod((s * 79, 36, z), (s * 72, 38, z), 1.2, "brass", 8) for z in (-70, 0, 70)]
        for t in (-1, 1):
            parts += [b_(s * 80, s * 50, 0, 132, t * 88, t * 83, "darksteel", 0.6), b_(s * 77, s * 52, 4, 128, t * 83.4, t * 82.4, "wood", 0.5)]
    parts += [b_(-50, 50, 114, 132, t * 88, t * 83, "darksteel", 0.6) for t in (-1, 1)] + [b_(-80, 80, 129, 132, -88, 88, "paint_cream", 0.2)]
    parts += [disc((0, 129.4, 0), (0, 122, 0), [(0, 30), (2, 31), (5, 24), (7, 8)], "glow_lamp", 24)] + [disc((0, 129.6, 0), (0, 126.8, 0), [(0, 34), (2.6, 34), (2.8, 30)], "brass", 24)]
    parts += [box((x, 128.6, z), (22, 0.8, 14), "darksteel", edge=0.2) for x, z in ((48, 52), (-48, -52))] + [box((x, 128.1, z + 2 * k - 5), (19, 0.6, 0.8), "black", edge=0) for x, z in ((48, 52), (-48, -52)) for k in range(6)]
    # The buttons: brass, worn round one of them.
    parts += [box((55, 62, 81.6), (15, 38, 1.4), "brass", edge=0.6)] + [disc((51 + 4 * (k % 3), 75 - 4.4 * (k // 3), 81.2), (51 + 4 * (k % 3), 75 - 4.4 * (k // 3), 79.8), [(0, 1.5), (0.8, 1.4), (1.4, 0.8)], "glow_lamp" if k == 16 else "enamel", 10) for k in range(18)]
    says = lines(text("MAXIMUM LOAD", 26, 0.46), text("8 STAFF", 26, 0.46), text("OR 3 MANAGERS", 26, 0.46), gap=0.5)
    parts += [box((-65, 78, 81.8), (22, 15, 1), "enamel", edge=0.3)]
    finish(parts, "LiftCab", 1024, 0.6, 8, (0.35, 0.05, 1), [back(says, (-65, 78, 81.2), 18, INK, depth=1.4, worn=0)], 0.9)


# ---- the lobby ----

def detector():
    """A frame to walk through: 78 across, 30 deep and 104 high, 58 between the posts. It's looking for hearts."""
    parts = []
    for s in (-1, 1):
        parts += [b_(s * 29, s * 39, 3, 92, -13, 13, "enamel", 1.8), b_(s * 28.4, s * 29.4, 12, 86, -9, 9, "darksteel", 0.3), b_(s * 26, s * 42, 0, 4, -16, 16, "darksteel", 1), b_(s * 30.5, s * 37.5, 14, 82, 12.6, 13.8, "olive", 0.4)]
        parts += [box((s * 34, 26 + 9 * k, 14), (4.6, 1.2, 0.7), "black", edge=0) for k in range(6)]
    parts += [b_(-39, 39, 86, 101, -14, 14, "enamel", 2.2), b_(-33, 33, 88.5, 98.5, 13.4, 14.8, "darksteel", 0.5)]
    parts += [disc((-22 + 7 * k, 93.5, 14.4), (-22 + 7 * k, 93.5, 16), [(0, 2), (1, 1.9), (1.6, 1)], "glow_fire" if k in (1, 4) else "red", 12) for k in range(4)] + [box((17, 93.5, 15), (24, 7, 0.8), "clockface", edge=0.2), box((12, 94, 15.6), (12, 0.6, 0.3), "ink", rot=rz(-32), edge=0)]
    parts += [disc((0, 101, 0), (0, 110, 0), [(0, 5), (2, 5), (2.4, 4), (7, 3.8), (9, 1.6)], "glow_fire", 14), disc((0, 100.6, 0), (0, 102.4, 0), [(0, 7), (1.8, 6.4)], "darksteel", 14)]
    parts.append(cable([(39, 60, -6), (44, 40, -9), (43, 12, -8), (50, 1.2, -4), (66, 1, 6)], 0.9, "rubber"))
    finish(parts, "Detector", 512, 0.8, 7, (0.6, 0.3, 1), [front(text("PULSE CHECK", 26, 0.46), (0, 99.6, 14.4), 1, INK, depth=1, worn=0), left(text("PULSE CHECK", 26, 0.46), (-39, 62, 0), 20, INK, depth=2, worn=0.1), drip((36, 88, 13), 26, 1.4)], 0.8)


def directory():
    """Who's on which floor: 150 across and 130 high, on a wall. Its middle's at the origin."""
    parts = [box((0, 0, 2), (150, 130, 4), "wood", edge=1.4), box((0, 0, 4), (138, 118, 1.6), "brass", edge=0.6), box((0, -4, 5), (130, 104, 1), "felt", edge=0.2)] + sunrise(0, 50, 5, 9, "brass", 7)
    rows = ("7  T. MORROW. BY APPOINTMENT", "6  CREATIVE ACCOUNTING", "5  MEETINGS ABOUT MEETINGS", "4  CANTEEN. SHUT AT NIGHT", "3  HUMAN RESOURCES", "2  THE OFFICE", "1  YOU ARE HERE. WHY")
    says = lines(*[np.pad(t, ((0, 0), (0, 620 - t.shape[1]))) if t.shape[1] < 620 else t for t in (text(r, 24, 0.42) for r in rows)], gap=0.75)
    finish(parts, "Directory", 1024, 0.4, 5, (0.3, 0.05, 1), [front(says, (0, -5, 5.7), 118, WHITE, depth=1.4, worn=0)], 0.9)


# ---- the offices ----

def typewriter(x, y, z, turn=0):
    at = lambda o: moved(o, (x, y, z), ry(turn))
    parts = [hull([(u, v, w) for u in (-7.4, 7.4) for v, w in ((0, -6), (0, 7), (2.4, 7), (6, -1), (6, -6))], "paint_green", 0.8), rod((-9, 7.4, -4), (9, 7.4, -4), 1.7, "black", 10), rod((-10.4, 7.4, -4), (-9, 7.4, -4), 1.2, "steel", 8)]
    parts += [box((-5.4 + 1.55 * k + 0.4 * r, 3.55 + 0.77 * r, 5.4 - 1.7 * r), (1.15, 0.9, 1.15), "enamel", edge=0.2) for r in range(3) for k in range(8)]
    parts.append(hull([(u, v, w) for u in (-5, 5) for v, w in ((8, -3), (15, -6), (15, -6.3), (8, -3.4))], "sheet", 0))
    return [at(o) for o in parts]


def telephone(x, y, z, turn=0, mat="black"):
    parts = [hull([(u, v, w) for u, v, w in ((-4.4, 0, -4), (4.4, 0, -4), (-4.8, 0, 5), (4.8, 0, 5), (-3.4, 3.6, -3.6), (3.4, 3.6, -3.6), (-3.8, 2, 4.6), (3.8, 2, 4.6))], mat, 0.7), disc((0, 2.8, 1), (0, 4, 2), [(0, 2.8), (0.8, 2.8), (1, 2.2)], "steel", 20)]
    n, u = V(0, 0.77, 0.64), V(0, 0.64, -0.77)  # the holes in the dial
    parts += [disc(c, c + n * 0.12, [(0, 0.42), (0.12, 0.42)], "black", 8) for c in (V(0, 2.8, 1) + n * 1.38 + V(math.cos(a) * 1.75, 0, 0) + u * (math.sin(a) * 1.75) for a in (0.7 + 0.5 * k for k in range(10)))]
    parts.append(panel(tube([(-6, 4.2, -2.4), (-4.6, 5.6, -2.4), (4.6, 5.6, -2.4), (6, 4.2, -2.4)], [1.5, 0.95, 0.95, 1.5], mat, exact=8), 60))
    return [moved(o, (x, y, z), ry(turn)) for o in parts]


def office_desk():
    """72 across, 36 deep and 30 high, sat at from behind (-z). Whoever it was has left a jacket, not a hand. 46 with what's on it."""
    parts = [b_(-36, 36, 28.4, 30, -18, 18, "wood", 0.5), b_(-36, 36, 27.4, 28.6, -17.6, 17.6, "darksteel", 0.3)]
    for s in (-1, 1):
        parts += [b_(s * 34, s * 17, 5, 27.4, -15, 16, "enamel", 0.7)] + [q for k in range(3) for q in (box((s * 25.5, 23 - 7.2 * k, -15.4), (15, 6.4, 1.2), "enamel", edge=0.4), box((s * 25.5, 23.6 - 7.2 * k, -16.4), (5, 1, 1), "steel", edge=0.3))]
        parts += [rod((s * x, 0, z), (s * x, 5.4, z), 0.9, "steel", 8) for x in (32, 19) for z in (-13, 14)]
    parts += [b_(-17, 17, 8, 27, 14, 15.4, "enamel", 0.4)]
    parts += typewriter(-5, 30, -3, 172) + telephone(24, 30, 6, 200)
    rng = random.Random(8)
    for k in range(3):  # the in-tray, which has won
        parts += [b_(-34, -20, 31 + 3 * k, 31.4 + 3 * k, 2, 15, "darksteel", 0.1), box((-27 + rng.uniform(-0.6, 0.6), 32.4 + 3 * k, 8.5), (10, 1.6, 11), "sheet", rot=ry(rng.uniform(-6, 6)), edge=0.1)]
    parts += [box((-27, 41 + 0.5 * k, 8.5 + rng.uniform(-1, 1)), (9, 0.5, 11), "sheet", rot=ry(rng.uniform(-14, 14)), edge=0) for k in range(7)]
    parts.append(box((-27, 37.2, 8.5), (8.4, 14, 10), "sheet", edge=0))  # inside the pile, for when most of its sheets are only paint
    parts += [disc((13, 30, -10), (13, 34.4, -10), [(0, 1.7), (4.2, 1.8), (4.2, 1.5), (0.6, 1.4)], "enamel", 12), box((6, 30.2, 10), (9, 0.4, 11), "card", rot=ry(20), edge=0)]
    finish(parts, "OfficeDesk", 1024, 0.6, 6, (0.5, 0.45, 1), [front(text("GOOD MORROW", 22, 0.44), (0, 20, 15.5), 26, INK, depth=1.4, worn=0.2)], 0.7)


def office_chair():
    """26 across and 38 high, facing +z."""
    parts = [rod((0, 5, 0), (0, 17, 0), 1.3, "steel", 10)] + [hull([tuple(V(math.cos(a) * u + -math.sin(a) * w, v, math.sin(a) * u + math.cos(a) * w)) for u, v, h in ((0, 4, 1.6), (11, 2.4, 1)) for w in (-1, 1) for v in (v, v + h)], "steel", 0.3) for a in (math.tau * k / 5 for k in range(5))]
    parts += [blob((11 * math.cos(a), 1.3, 11 * math.sin(a)), 1.4, "rubber", 8) for a in (math.tau * k / 5 for k in range(5))]
    parts += [panel(hull([(x, y, z) for x, z in ((-9, -8), (9, -8), (-10, 6), (10, 6), (-7, 10), (7, 10)) for y in (17, 20.6)], "moquette", 1.4), 50), panel(hull([(x, y, z) for x, y in ((-8.6, 25), (8.6, 25), (-9, 33), (9, 33), (-6, 38), (6, 38)) for z in (-10.5, -8)], "moquette", 1.2), 50), box((0, 21, -9.8), (3, 11, 0.8), "steel", rot=rx(4), edge=0.3)]
    finish(parts, "OfficeChair", 512, 0.7, 5, (0.6, 0.4, 1), [], 0.6)


def cabinet():
    """20 across, 28 deep and 54 high. One drawer didn't shut on somebody's records."""
    parts = [b_(-10, 10, 1.5, 54, -14, 12, "olive", 0.7), b_(-9.4, 9.4, 0, 2, -13, 11, "darksteel", 0.3)]
    for k in range(4):
        out = 9 if k == 1 else 0
        y = 46.6 - 12.8 * k
        parts += [b_(-9.2, 9.2, y - 5.8, y + 5.8, 11.6 + out, 13.2 + out, "olive", 0.5), box((0, y + 2.2, 13.6 + out), (6, 3, 0.7), "steel", edge=0.2), box((0, y + 2.2, 14 + out), (5, 2.2, 0.4), "sheet", edge=0), panel(tube([(-3, y - 2, 13 + out), (-3, y - 2, 14.8 + out), (3, y - 2, 14.8 + out), (3, y - 2, 13 + out)], [0.45] * 4, "steel", exact=6), 60)]
        if out:
            parts += [b_(-8.6, 8.6, y - 5, y - 4, 10, 21, "darksteel", 0.1)] + [b_(s * 8.8, s * 8.3, y - 5, y + 3, 10, 21, "olive", 0.1) for s in (-1, 1)]
            parts += [box((0.5 * (j % 3 - 1), y + 0.4 + 0.6 * (j % 2), 12.5 + 1.1 * j), (15.4, 9.4, 0.35), "card" if j % 3 else "sheet", rot=rx(-6 + 3 * (j % 4)), edge=0) for j in range(8)]
    finish(parts, "Cabinet", 512, 0.8, 5, (0.6, 0.35, 1), [front(lines(text("LEAVERS", 20, 0.44)), (0, 55, 12), 1, INK, depth=0.5, worn=0), drip((9, 50, 12), 14, 1)], 0.7)


def partition():
    """A cloth screen: 72 across, 4 deep and 60 high, with somebody's motto pinned to one side."""
    parts = [b_(-34.6, 34.6, 6, 58, -1.4, 1.4, "moquette", 0.5)] + [b_(-36, 36, y, y + 2.4, -2, 2, "steel", 0.5) for y in (4, 57.6)] + [b_(s * 36, s * 33.8, 0, 60, -2, 2, "steel", 0.5) for s in (-1, 1)] + [b_(s * 36, s * 32, 0, 2, -9, 9, "steel", 0.6) for s in (-1, 1)]
    parts += [box((-14, 38, 1.8), (20, 15, 0.5), "sheet", rot=rz(-3), edge=0), box((12, 43, 1.8), (9, 12, 0.4), "card", rot=rz(5), edge=0), blob((-14, 45, 2.3), 0.6, "red", 8), blob((12, 48, 2.2), 0.6, "red", 8), box((14, 26, 1.8), (13, 10, 0.4), "sheet", rot=rz(2), edge=0)]
    says = lines(text("YOU DON'T HAVE", 24, 0.46), text("TO BE DEAD", 24, 0.46), text("TO WORK HERE", 24, 0.46), gap=0.5)
    finish(parts, "Partition", 512, 0.5, 5, (0.4, 0.25, 1), [front(says, (-14, 38, 2.1), 17, INK, depth=1, worn=0)], 0.8)


def cooler():
    """Water, with something that got in: 16 across and 58 high."""
    parts = [b_(-7.6, 7.6, 0, 36, -7, 7, "enamel", 1.2), b_(-7, 7, 20, 32, 6.4, 7.6, "darksteel", 0.4), box((0, 21, 9), (9, 1, 5), "steel", edge=0.3)] + [q for s in (-1, 1) for q in (box((s * 2.6, 28, 8.6), (1.6, 2.4, 3), "red" if s < 0 else "paint_blue", edge=0.4),)]
    parts += [disc((0, 36, 0), (0, 59, 0), [(0, 3), (2, 3.4), (4, 7), (19, 7.2), (22, 6), (23, 3)], "ice", 18), blob((1.4, 47, 5.4), (2, 2.4, 2), "eyewhite", 10), blob((1.8, 47.2, 6.8), 0.9, "iris", 8)]
    parts += [disc((9.4, 26, 0), (9.4, 38, 0), [(0, 1.7), (12, 2)], "sheet", 10)]
    finish(parts, "Cooler", 512, 0.6, 5, (0.6, 0.3, 1), [drip((-3, 20, 7), 13, 1)], 0.7)


def office_plant():
    """The one thing in the office that's allowed to die: 44 across, 60 high."""
    rng = random.Random(4)
    parts = [disc((0, 0, 0), (0, 17, 0), [(0, 7), (1, 7.4), (14, 9.6), (15, 10.6), (17, 10.6), (17, 9), (14.6, 8.4)], "flowerpot", 18), disc((0, 14, 0), (0, 15.4, 0), [(0, 8.6), (1.4, 8.2)], "bark", 14)]
    for k in range(13):
        a, lean, high = k * 2.4, rng.uniform(0.35, 1), rng.uniform(26, 44)
        d = V(math.cos(a), 0, math.sin(a))
        keys = [V(0, 14, 0) + d * (lean * 21 * t ** 1.3) + V(0, high * (t * 1.5 - 0.95 * t * t), 0) for t in (0, 0.3, 0.6, 0.85, 1)]
        side = V(-d.z, 0, d.x)
        for (p, w), (q, v) in zip(zip(keys, (0.4, 1.6, 2.6, 1.9)), zip(keys[1:], (1.6, 2.6, 1.9, 0.1))):
            parts.append(hull([tuple(u) for u in (p + side * w, p - side * w, q + side * v, q - side * v, p + V(0, -0.3, 0), q + V(0, -0.3, 0))], "brush" if k % 3 else "leaves", 0))
    finish(parts, "OfficePlant", 512, 0.5, 5, (0.6, 0.35, 1), [], 0.7)


def copier():
    """46 across, 30 deep and 44 high; its lid's up and it's still going."""
    parts = [b_(-23, 23, 3, 40, -15, 15, "enamel", 1.6), b_(-22, 22, 0, 3.4, -14, 14, "darksteel", 0.4), b_(-15, 9, 39.6, 40.8, -10, 10, "glow_window", 0.2), b_(13, 21, 40, 42, 1, 13, "darksteel", 0.5), box((-3, 47, -13), (30, 1.8, 24), "enamel", rot=rx(-64), edge=0.7)]
    parts += [box((15.4 + 2.2 * (k % 3), 42.3, 4 + 2.4 * (k // 3)), (1.5, 0.8, 1.5), "red" if k == 8 else "enamel", edge=0.2) for k in range(9)] + [b_(-19, 19, 10, 12, 14.6, 15.8, "darksteel", 0.2), b_(-23.6, -23, 24, 27, -11, 11, "black", 0)]
    parts += [box((-31 - 0.3 * k, 23 + 0.5 * k, 0.5 * (k % 3)), (15, 0.4, 11), "sheet", rot=ry(4 * (k % 3 - 1)) @ rz(8), edge=0) for k in range(5)] + [hull([(-24, 21, z) for z in (-7, 7)] + [(-38, 21, z) for z in (-7, 7)] + [(-24, 22, z) for z in (-7, 7)] + [(-38, 23, z) for z in (-7, 7)], "darksteel", 0.2)]
    finish(parts, "Copier", 512, 0.6, 5, (0.6, 0.5, 1), [], 0.7)


def ceiling_lamp():
    """A tray of light let into a ceiling, hanging 5 below the origin: 72 along x and 22 deep. One of its tubes is on its way out."""
    parts = [b_(-36, 36, -3, 0, -11, 11, "enamel", 0.5), b_(-34, 34, -4.4, -2.8, -9, 9, "glow_window", 0.3)] + [b_(-36, 36, -5, -2.6, s * 11, s * 9.2, "steel", 0.3) for s in (-1, 1)] + [b_(s * 36, s * 34.2, -5, -2.6, -11, 11, "steel", 0.3) for s in (-1, 1)] + [b_(-34 + 8.5 * k - 0.4, -34 + 8.5 * k + 0.4, -5, -4.2, -9.4, 9.4, "steel", 0) for k in range(1, 8)]
    finish(parts, "CeilingLamp", 512, 0.5, 4, (0.5, -0.6, 1), [], 0.7)


# ---- things to be small next to: held-size, blown up in the game ----

def mug():
    """4 high. It's five times that, where you'll meet it."""
    parts = [disc((0, 0, 0), (0, 4, 0), [(0, 1.5), (0.15, 1.62), (3.8, 1.66), (4, 1.6), (3.9, 1.46), (3.2, 1.44)], "enamel", 28), disc((0, 3, 0), (0, 3.2, 0), [(0, 1.5), (0.2, 1.5)], "bark", 24), panel(tube([V(1.5 + 1.35 * math.sin(a), 2.1 + 1.25 * math.cos(a), 0) for a in (math.pi * k / 14 for k in range(15))], [(0.18, 0.26)] * 15, "enamel", exact=10), 60)]
    says = lines(text("WORLD'S OKAYEST", 26, 0.46), text("BOSS", 40, 0.5), gap=0.4)
    finish(parts, "Mug", 512, 0.4, 1, (0.5, 0.4, 1), [front(says, (0, 2, 1.7), 1.9, (0.4, 0.05, 0.04), depth=0.5, worn=0)], 0.12)


def pencil():
    """7 long, lying along z, its point at +z. It's been chewed."""
    parts = [panel(tube([(0, 0.16, -3), (0, 0.16, 2.6)], [0.16, 0.16], "yellow", exact=6), 20), turned((0, 0.16, 2.6), (0, 0.16, 3.4), [(0, 0.16), (0.62, 0.05)], "crate", 10), turned((0, 0.16, 3.2), (0, 0.16, 3.5), [(0, 0.055), (0.28, 0.008)], "ink", 8), turned((0, 0.16, -3.3), (0, 0.16, -3), [(0, 0.17), (0.08, 0.18), (0.16, 0.16), (0.24, 0.18), (0.32, 0.17)], "brass", 14), turned((0, 0.16, -3.6), (0, 0.16, -3.3), [(0, 0.1), (0.06, 0.15), (0.32, 0.155)], "bag_pink", 12)]
    finish(parts, "Pencil", 512, 0.5, 0.3, (0.6, 0.4, 0.6), [], 0.05)


def stapler():
    """6 long, 1.4 across and 2.4 high, its mouth at +z."""
    parts = [hull([(x, y, z) for x in (-0.65, 0.65) for y, z in ((0, -3), (0, 3), (0.3, 3), (0.36, -3))], "darksteel", 0.1), hull([(x, y, z) for x in (-0.5, 0.5) for y, z in ((0.9, -2.7), (1.3, 2.9), (1.6, 2.9), (1.3, -2.7))], "steel", 0.06), panel(hull([(x, y, z) for x in (-0.62, 0.62) for y, z in ((1.3, -2.8), (1.65, 3), (2.2, 2.7), (2.3, 0.5), (1.9, -2.8))], "paint_red", 0.24), 50), box((0, 0.7, -2.6), (1.2, 1.4, 0.5), "darksteel", edge=0.1), box((0, 0.36, 2.6), (0.7, 0.12, 0.5), "steel", edge=0.04)]
    finish(parts, "Stapler", 512, 0.7, 0.8, (0.7, 0.4, 0.8), [], 0.12)


def phone():
    finish(telephone(0, 0, 0, 0, "red") + [cable([(-4, 1, -4), (-7, 0.4, -6), (-9, 0.4, -3), (-13, 0.4, -5)], 0.24, "red")], "Telephone", 512, 0.6, 1.6, (0.5, 0.5, 1), [], 0.2)


def writer():
    finish(typewriter(0, 0, 0), "Typewriter", 1024, 0.6, 2, (0.5, 0.5, 1), [], 0.25)


def books():
    """Three ledgers in a heap: 12 across, 9 deep and 6 high."""
    parts = []
    for k, (mat, turn) in enumerate((("paint_green", 4), ("paint_red", -9), ("leather", 15))):
        y = 2 * k
        parts += [moved(o, (0.3 * k, y, 0), ry(turn)) for o in (b_(-6, 6, 0, 0.24, -4.5, 4.5, mat, 0.06), b_(-6, 6, 1.74, 1.98, -4.5, 4.5, mat, 0.06), b_(-6, 6, 0.02, 1.96, -4.6, -4.2, mat, 0.1), b_(-5.7, 5.7, 0.2, 1.78, -4.3, 4.2, "sheet", 0))]
    finish(parts, "Ledgers", 512, 0.6, 1.4, (0.5, 0.4, 1), [back(text("ACCOUNTS PAINFUL", 26, 0.44), (0, 1, -4.62), 9, GOLD, depth=0.3, worn=0)], 0.2)


# ---- the meeting rooms ----

def boardroom():
    """A table 260 across, 90 deep and 30 high, with a place laid for everybody's opinion."""
    outline = [(-130, -30), (-110, -45), (110, -45), (130, -30), (130, 30), (110, 45), (-110, 45), (-130, 30)]
    parts = [hull([(x, y, z) for x, z in outline for y in (27, 30)], "wood", 0.9), hull([(x * 0.96, y, z * 0.9) for x, z in outline for y in (24, 27.2)], "darksteel", 0.5)] + [hull([(s * 78 + x, y, z) for x, z in ((-9, -22), (9, -22), (-9, 22), (9, 22)) for y in (0, 26)] , "wood", 1) for s in (-1, 1)] + [b_(s * 60, s * 96, 0, 3, -28, 28, "darksteel", 0.8) for s in (-1, 1)]
    rng = random.Random(3)
    for k in range(5):
        for s in (-1, 1):
            x = -92 + 46 * k
            parts += [box((x, 30.4, s * 31), (8.5, 0.5, 11), "sheet", rot=ry(rng.uniform(-8, 8)), edge=0), rod((x + 7, 30.6, s * 26), (x + 7.6, 30.6, s * 33), 0.3, "black", 6)]
            if (k + s) % 2:
                parts.append(disc((x - 8, 30, s * 26), (x - 8, 34.6, s * 26), [(0, 1.3), (4.6, 1.6), (4.6, 1.4), (0.5, 1.1)], "ice", 12))
    parts += [disc((0, 30, 0), (0, 40, 0), [(0, 4), (1, 5), (6, 5), (8, 3), (10, 3.4)], "ice", 16), box((40, 31.4, 2), (13, 3, 8), "black", edge=0.8), disc((-46, 30, 4), (-46, 31.2, 4), [(0, 4), (1.2, 4.6), (1, 3.6)], "bottle", 14)]
    finish(parts, "BoardTable", 1024, 0.4, 7, (0.5, 0.5, 1), [], 1)


def wall_clock():
    """A clock for a big wall, 120 across, with no hands: the game moves those. Its middle's at the origin."""
    parts = [disc((0, 0, 0), (0, 0, 7), [(0, 58), (2, 60), (6, 60), (7, 56), (4.6, 54.4)], "wood", 40), disc((0, 0, 3), (0, 0, 4.9), [(0, 54), (1.9, 54)], "clockface", 40), blob((0, 0, 6.6), 3, "brass", 12)]
    parts += [box((math.sin(a) * 47, math.cos(a) * 47, 5.2), (3.4 if k % 3 else 5.4, 10 if k % 3 else 13, 0.9), "ink", rot=rz(-math.degrees(a)), edge=0) for k, a in ((k, math.tau * k / 12) for k in range(12))] + [box((math.sin(a) * 51, math.cos(a) * 51, 5.1), (0.8, 3, 0.6), "ink", rot=rz(-math.degrees(a)), edge=0) for a in (math.tau * k / 60 for k in range(60))]
    finish(parts, "WallClock", 1024, 0.2, 5, (0.2, 0.05, 1), [front(lines(text("GOOD MORROW", 26, 0.42), text("TIME IS OURS", 16, 0.42), gap=0.5), (0, 20, 5.0), 34, INK, depth=1, worn=0)], 0.9)


def flip_chart():
    """40 across and 76 high. The line goes down and then comes back up, as a hand might."""
    parts = [rod((s * 5, 74, -2), (s * 18, 0, 8), 1, "wood", 8) for s in (-1, 1)] + [rod((0, 74, -4), (0, 0, -18), 1, "wood", 8), box((0, 50, 3.4), (38, 48, 1.4), "wood", rot=rx(-8), edge=0.4), box((0, 50, 4.6), (35, 45, 0.6), "sheet", rot=rx(-8), edge=0), box((0, 73, 1.4), (37, 2.4, 2), "steel", rot=rx(-8), edge=0.4), box((0, 26, 8), (30, 1, 4), "wood", edge=0.3)]
    pts = [(-14, 60), (-9, 52), (-4, 55), (1, 42), (6, 34), (9, 34), (11, 62), (13, 64)]
    parts += [rod((x0, y0, 5.2 + (50 - y0) * 0.14), (x1, y1, 5.2 + (50 - y1) * 0.14), 0.5, "red", 6) for (x0, y0), (x1, y1) in zip(pts, pts[1:])] + [box((-15.4, 48, 5.4), (0.7, 32, 0.4), "ink", rot=rx(-8), edge=0), box((0, 32, 7.7), (31, 0.7, 0.4), "ink", edge=0)]
    finish(parts, "FlipChart", 512, 0.4, 5, (0.4, 0.2, 1), [front(text("DEATHS PER QUARTER", 24, 0.44), (0, 68, 2.6), 30, INK, depth=1.6, worn=0)], 0.7)


ALL = {"liftleaf": lift_leaf, "liftframe": lift_frame, "liftcab": lift_cab, "detector": detector, "directory": directory, "odesk": office_desk, "ochair": office_chair, "cabinet": cabinet, "partition": partition, "cooler": cooler, "ceilinglamp": ceiling_lamp,
       "oplant": office_plant, "copier": copier, "mug": mug, "pencil": pencil, "stapler": stapler, "phone": phone, "writer": writer, "ledgers": books, "boardtable": boardroom, "wallclock": wall_clock, "flipchart": flip_chart}
