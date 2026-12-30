"""Things that dress the levels. Each stands on the origin (y = 0) with its middle at x = z = 0, sized to
match the plain boxes the game collides with."""
from glyphs import lines, text
from lib import *
from weather import drip, stamp


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
BACK, LEFT = (0, 0, -1), (-1, 0, 0)
CREAM, INK, WHITE = (0.83, 0.77, 0.62), (0.07, 0.06, 0.06), (0.86, 0.85, 0.8)


def finish(parts, name, size=128, wear=0.6, ao=14, view=(0.9, 0.5, 1), decals=(), scale=1.0, leaves=()):
    obj = join(parts, name)
    bake([obj], os.path.join(MODELS, name), min(max(size * 2, 512), 2048), wear, ao, list(decals), scale, real="world")
    preview(name, [obj, *leaves], (view, (-view[0], 0.35, -view[2]), (view[0], 0.35, -view[2])), 640, 1.0, ground=min(v.co.z for v in obj.data.vertices) > -6)
    export([obj, *leaves], name)


def bar(a, b, r, mat, sides=4):
    return tube([a, b], [r, r], mat, sides)


def front(mask, at, width, colour, **more):
    """Print on the +z side. The other sides likewise."""
    return stamp(mask, at, LEFT, Y, width, colour, **more)


def back(mask, at, width, colour, **more):
    return stamp(mask, at, X, Y, width, colour, **more)


def right(mask, at, width, colour, **more):
    return stamp(mask, at, Z, Y, width, colour, **more)


def left(mask, at, width, colour, **more):
    return stamp(mask, at, BACK, Y, width, colour, **more)


def dent(obj, at, radius, push):
    """Knock a hollow into a model: vertices near `at` move by up to `push`."""
    for v in obj.data.vertices:
        near = 1 - (v.co - B(at)).length / radius
        if near > 0:
            v.co += B(push) * min(1, near * 1.6)
    return obj


# ---- the yard ----

def crate_parts():
    """64 across. Whatever was packed in it has put a hand out."""
    rng = random.Random(4)
    inside = box((0, 32, 0), (51.6, 54, 51.6), "black", edge=0)
    cut(inside, box((0, 40, 16), (48, 34, 48), "black", edge=0))
    parts = [inside]
    heights = ((10.5, 11.6), (22, 9), (33.5, 11), (45, 9.4), (55, 7.6))
    for k, (y, h) in enumerate(heights):
        for s in (-1, 1):
            if not (s == 1 and k in (2, 3)):
                parts.append(box((0, y, s * 27.4), (57, h, 3.2), "crate", rot=rz(rng.uniform(-1.6, 1.6)), edge=0.5))
            parts.append(box((s * 27.4, y, 0), (3.2, h, 57), "crate", rot=rx(rng.uniform(-1.6, 1.6)), edge=0.5))
    # Two slats stove in from inside: thick splintered stumps, bent outwards.
    def stump(s, y, h, long, spikes, swing):
        """From the post inwards; `spikes`: how far each point of the break reaches."""
        n = len(spikes) - 1
        outline = [(s * -29, y - h / 2), (s * -29, y + h / 2)] + [(s * (-29 + long + spikes[i]), y + h / 2 - h * i / n) for i in range(n + 1)]
        verts = [V(x, yy, z) for z in (26, 29.2) for x, yy in outline]
        m = len(outline)
        obj = make("stump", verts, [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], "crate")
        return moved(obj, rot=ry(swing), about=(s * -28, y, 27.5))
    parts += [stump(1, 33.5, 11, 8, (4, -1, 2, 0), -10), stump(-1, 33.5, 11, 7, (0, 3, -2, 1), 14), stump(1, 45, 9.4, 19, (2, 6, 0), -9), stump(-1, 45, 9.4, 8, (3, -2, 4), 12)]
    # Long thin slivers, torn along the grain.
    for a, b, r in (((-15, 37.4, 28), (1, 39, 31), 0.8), ((-10, 43.8, 28), (6, 42.4, 31), 0.7), ((20, 37.4, 28.6), (9, 39.6, 31.5), 0.6), ((20, 46.6, 28), (3, 48.6, 30), 0.75), ((20, 42, 28.4), (10, 40.4, 32), 0.5), ((-8, 47.6, 28), (1, 46.8, 29.6), 0.5)):
        parts.append(tube([a, tuple(lerp(i, j, 0.55) for i, j in zip(a, b)), b], [(r, r * 1.7), (r * 0.8, r * 1.1), 0.12], "crate", 4))
    # Gripping: the wrist comes up from below, the knuckles stand over the edge, the fingertips dig in outside.
    def dig(x, spread, long):
        return [(x, 29.4, 24.6), (x + spread * 0.5, 31.6, 30.4), (x + spread, 26.4 - long * 0.5, 32.9), (x + spread * 1.2, 20.4 - long, 31)]
    parts += hand([((6, 8, 6), 4.6, 3.8, 0.3), ((4.4, 19, 13), 4, 3.2, 0.3), ((4, 25, 18), 6.4, 2.6, 0.3), ((4, 29.6, 25), 8.6, 2.2, 0.3)],
                  [dig(-3, -1.8, 0), dig(1.7, -0.5, 1.8), dig(6.4, 0.7, 1.4), dig(10.9, 2, -1.4)], [(-3, 25, 19), (-9, 29.6, 24.6), (-12.6, 29.4, 30.6), (-13.4, 25.6, 32)], thick=1.6)
    # Heavy posts and rails, proud of the slats; the top is prised up at one corner.
    for x in (-1, 1):
        for z in (-1, 1):
            parts.append(box((x * 28.4, 30, z * 28.4), (9, 60, 9), "wood", rot=rz(x * -0.8), edge=1.1))
            for y in (5, 57):
                parts.append(box((x * 28.8, y, z * 28.8), (11.4, 9.4, 11.4), "darksteel", edge=0.9))
        parts += [box((0, 5, x * 29), (50, 8, 6.4), "wood", edge=0.9), box((x * 29, 5, 0), (6.4, 8, 50), "wood", edge=0.9), box((x * 29, 57, 0), (6.4, 7, 50), "wood", edge=0.9)]
    parts.append(box((0, 57, -29), (50, 7, 6.4), "wood", edge=0.9))
    lid = [box((-23.4 + k * 11.7, 64.4, rng.uniform(-1.2, 1.2)), (10.9, 3.2, 66), "crate", edge=0.5) for k in range(5)] + [box((0, 67, z), (62, 2.8, 8), "wood", rot=ry(3 * z / 20), edge=0.6) for z in (-20, 20)]
    lid += [bar((x, 58, 27), (x + 0.4, 63.4, 27.6), 0.5, "steel") for x in (-18, 6, 19)]  # nails left standing
    parts += [moved(o, rot=rx(-6.5) @ rz(1.6), about=(0, 62.6, -30)) for o in lid]
    # The one label: a board of its own, nailed on straight over the slats.
    parts.append(box((30.4, 40, 2), (2, 23, 32), "enamel", rot=rx(2), edge=0.4))
    # Round the back: a brace, and a rope to drag it by.
    parts.append(box((0, 31, -30.2), (4 + 58, 7, 2.6), "wood", rot=rz(41), edge=0.6))
    parts.append(panel(tube([(-31, 46, -13), (-34, 41, -11), (-35.6, 35, -1), (-34, 40, 10), (-31, 46, 13)], [1.2] * 5, "canvas", 13), 60))
    parts += [box((-31, 47, z), (3, 5, 5), "darksteel", edge=0.5) for z in (-13, 13)]
    return parts


def crate():
    label = lines(text("LIVE", 40, 0.42), text("PARTS", 40, 0.42))
    finish(crate_parts(), "Crate", 768, 0.6, 9, decals=[right(label, (31.4, 40, 2), 26, (0.45, 0.06, 0.05), depth=3)])


DRUM = [(0, 13), (1.2, 14.2), (7, 14.3), (12.6, 14.2), (13.6, 15.6), (16, 15.6), (17, 14.2), (22, 14.2), (27.4, 14.2), (28.4, 15.6), (30.8, 15.6), (31.8, 14.2), (37, 14.3), (41.6, 14.2), (42.4, 15.4), (44.4, 15.4), (44.4, 13.4), (41, 13)]


def run_down(turn, end, wide, seed=0):
    """Something thick running down the drum: it hugs the hoops, swells and thins, and ends in a round drop."""
    rng = random.Random(seed)
    side_ = DRUM[:16]
    rows = [(44.7, 12.6), (45.2, 14.4)] + [(y, None) for y in np.arange(44, end, -1.6)] + [(end + k, None) for k in (0.2, -0.9, -1.8, -2.3)]
    verts, n = [], 7
    for i, (y, r) in enumerate(rows):
        left = y - end
        w = wide * (1.5 - 0.7 * min(1, max(0, (44 - y) / 8))) * (1 + 0.16 * math.sin(y * 0.55 + seed))
        w = max(w, wide * 1.25 * math.exp(-((left - 1) / 3) ** 2)) if left > 0 else wide * 1.25 * math.sqrt(max(0, 1 - (left / 2.5) ** 2))
        lift = 0.5 + 0.35 * wide * (1.5 if left < 3 else 0.8)
        base = r or float(np.interp(y, [q[0] for q in side_], [q[1] for q in side_]))
        for k in range(n):
            u = k / (n - 1) * 2 - 1
            a = math.radians(turn + math.sin(y * 0.16 + seed) * 2.5) + u * w / 15
            out = base - 0.25 + (lift + 0.25) * math.sqrt(1 - u * u)
            verts.append((math.cos(a) * out, y, math.sin(a) * out))
    faces = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)]
    obj = make("run", verts, faces, "gore")
    if sum((f.normal.xy.dot(f.center.xy) for f in obj.data.polygons)) < 0:
        obj.data.flip_normals()
    return panel(obj, 80)


def puddle(x, z, r, seed):
    rng = random.Random(seed)
    ring = [(math.cos(k * math.tau / 14) * r * j, math.sin(k * math.tau / 14) * r * j * 0.8) for k in range(14) for j in (rng.uniform(0.75, 1.15),)]
    return panel(loft([[(x + a * k, y, z + b * k) for a, b in ring] for y, k in ((0, 1), (0.45, 0.96), (0.7, 0.86))], "gore", 0), 80)


def barrel_parts():
    """44 high, 28 across: a drum of offal pushing its lid off, kicked in once."""
    body = lathe((0, 0, 0), (0, 44, 0), DRUM, "paint_ochre", exact=18, up=(0, 0, 1))
    paint(body, "gore", lambda q: q.y > 40.9 and math.hypot(q.x, q.z) < 6)
    # One dent, between the hoops: a wedge with its crease along the middle.
    for v in body.data.vertices:
        if abs(v.co.z - 22) < 0.1:
            a = math.degrees(math.atan2(-v.co.y, -v.co.x))
            v.co.xy *= 1 - 0.36 * max(0, 1 - abs(a + 32) / 52)
    panel(body, 28)
    lid = [lathe((0, 44.6, 0), (0, 47, 0), [(0, 15.6), (1.9, 15.6), (2.4, 14.6), (2.4, 12.6), (1.2, 12)], "darksteel", exact=18, up=(0, 0, 1)), lathe((-5, 45.4, 5), (-5, 48.4, 5), [(0, 3), (2.6, 2.8)], "steel", exact=6, up=(0, 0, 1))]
    parts = [body] + [moved(panel(o, 30), rot=rz(17) @ rx(5), about=(-15, 45, 0)) for o in lid]
    # A heart and other lumps, under the lid.
    lump = lambda at, r, seed: panel(loft([[(at[0] + math.cos(k * math.tau / 9) * r * w * random.Random(seed + k).uniform(0.85, 1.12), at[1] + h * r, at[2] + math.sin(k * math.tau / 9) * r * w * random.Random(seed + k).uniform(0.85, 1.12)) for k in range(9)] for h, w in ((-0.6, 0.7), (-0.1, 1), (0.4, 0.9), (0.75, 0.55), (0.88, 0.2))], "gore", 0), 70)
    parts += [lump((4, 43, 4), 6.6, 1), lump((-3, 42.6, 6.5), 4.6, 20), lump((5, 42.4, -5), 5, 40), tube([(5, 48, 4), (6.4, 50.4, 5), (9, 50.6, 6.4)], [1.6, 1.4, 1.5], "gore", 13)]
    parts += [run_down(62, 6, 2.6, 1), run_down(40, 24, 1.7, 2), run_down(84, 19, 2.0, 5), run_down(108, 34, 1.4, 9), puddle(7, 17, 9, 4)]
    for v in [v for o in parts for v in o.data.vertices]:  # the whole thing slumps
        v.co.x -= v.co.z * 0.05
    return parts


def barrel():
    finish(barrel_parts(), "Barrel", 256, 0.5, 7, decals=[drip((14.5, 21, -4), 8, 0.7), drip((-14.2, 41, -3), 14, 0.8)], scale=0.7)


def sack(at, r, seed, mat="bag", lean=(0, 0)):
    """A full bin bag: slack at the foot, gathered to a neck, tied, with the ends flaring out above the tie."""
    rng = random.Random(seed)
    n = 10
    rows = [(0, 0.75), (0.25, 1.04), (0.62, 1.03), (0.95, 0.74), (1.14, 0.36), (1.24, 0.15), (1.32, 0.15), (1.5, 0.42), (1.66, 0.5)]
    fold = [1.1 if k % 2 else 0.92 for k in range(n)]
    lumps = [rng.uniform(0.92, 1.08) for _ in range(n)]
    ring = lambda h, w, i: [(at[0] + lean[0] * h * r + math.cos(k * math.tau / n) * r * w * lumps[k] * (fold[k] if i > 2 else 1), at[1] + h * r * 0.95 + (r * 0.09 * (k % 2) if i == 8 else 0), at[2] + lean[1] * h * r + math.sin(k * math.tau / n) * r * w * lumps[k] * (fold[k] if i > 2 else 1)) for k in range(n)]
    neck = [(at[0] + lean[0] * 1.28 * r, at[1] + h * r * 0.95, at[2] + lean[1] * 1.28 * r) for h in (1.21, 1.35)]
    return [panel(loft([ring(h, w, i) for i, (h, w) in enumerate(rows)], mat, 0), 48), lathe(neck[0], neck[1], [(0, r * 0.2), (r * 0.06, r * 0.25), (r * 0.13, r * 0.2)], "red", exact=8, up=(0, 0, 1))]


def leg(hip, knee, ankle, toe):
    """A trouser leg, a red sock and a shoe, on somebody who's mostly out of sight. `toe`: which way it points (x, z)."""
    h, k, a = V(*hip), V(*knee), V(*ankle)
    shin = (a - k).normalized()
    out = (V(toe[0], 0.1, toe[1]) - shin * V(toe[0], 0.1, toe[1]).dot(shin)).normalized()
    parts = [panel(prism([(h, 7.6, 7.4, 0.3), (k - (k - h).normalized() * 4, 6.4, 6.2, 0.3), (k + (shin + (k - h).normalized()) * 0.6, 6.4, 6.4, 0.3), (k + shin * 6, 5.8, 5.8, 0.3), (a - shin * 5, 5.6, 5.6, 0.3)], "denim"), 50),
              panel(tube([a - shin * 6, a + shin * 1.5], [3.5, 3.2], "red", 13), 50)]
    across = shin.cross(out)
    foot = lambda f, s, w: [a + shin * s + out * f + across * w, a + shin * s + out * f - across * w]
    return parts + [hull(foot(-5, 0, 3.4) + foot(-5.4, 6, 3.4) + foot(3, -0.6, 3.4) + foot(9, 3, 4) + foot(14, 4.4, 3.4) + foot(14, 6.4, 3.2) + foot(6, 6.2, 3.9), "leather", 0.7), hull(foot(-5.8, 6, 3.7) + foot(-5.8, 7.8, 3.7) + foot(14.6, 6.2, 3.7) + foot(14.6, 7.8, 3.7), "rubber", 0.3)]


def dumpster_parts():
    """90 (x) by 160 (z), 80 high. Overfull, a castor gone, and somebody's leg over the side."""
    wall = lambda grow: hull([(x * (w + grow), y, z * (d + grow)) for x in (-1, 1) for z in (-1, 1) for w, d, y in ((33, 64, 9), (40, 74, 22), (45, 80, 71))], "paint_green", 0 if grow else 2.2)
    shell = wall(0)
    hollow = hull([(x * w, y, z * d) for x in (-1, 1) for z in (-1, 1) for w, d, y in ((37, 72, 34), (42, 77, 74))], "black")
    cut(shell, hollow)
    parts = [shell, box((0, 52, 0), (76, 4, 146), "black", edge=0)]
    # A fat rolled rim that sags between the corners.
    rim = [(-45, 72, -80), (-45, 72, 80), (38, 69, 74), (46, 69.5, 40), (47, 71, 0), (46, 72, -80), (-45, 72, -80)]
    parts += [tube([a, b], [(3.6, 3.2)] * 2, "paint_green", 4) for a, b in zip(rim, rim[1:])]
    for s in (-1, 1):
        for z in (-62, -20, 22):
            parts.append(box((s * 43.6, 44, z), (5, 50, 7), "paint_green", rot=rz(-6.4 * s), edge=1))
        parts.append(box((s * 49, 50, 1), (9, 10, 100), "paint_green", rot=rx(1.2), edge=1.6))  # the sleeve the lorry's forks go in
        parts.append(box((s * 49, 50, 1), (6, 6.6, 101), "black", rot=rx(1.2), edge=0))
    for x, z in ((-28, -56), (-28, 56), (28, -56)):
        parts += [lathe((x - 2.6, 5.2, z), (x + 2.6, 5.2, z), [(0, 4.4), (0.8, 5.2), (4.4, 5.2), (5.2, 4.4)], "rubber", exact=10), box((x, 9, z), (8, 5, 8), "darksteel", edge=0.5)]

    def lid(z0, z1, open_, twist):
        """Moulded plastic, thick at the lip, with two pressed ribs."""
        rows = [(-46, 74, 0), (-30, 78, 0.05), (-12, 80.6, 0.2), (8, 80.8, 0.4), (28, 78.6, 0.7), (44, 74.6, 1), (49.5, 70, 1)]
        slab = panel(loft([[(x, y, z0), (x, y + twist * k, z1), (x, y + twist * k + 4.4, z1), (x, y + 4.4, z0)] for x, y, k in rows], "lid", 0), 36)
        ribs = [panel(loft([[(x, y + 3 + twist * k * f, z - 3.5), (x, y + 3 + twist * k * f, z + 3.5), (x, y + 6.8 + twist * k * f, z + 2.4), (x, y + 6.8 + twist * k * f, z - 2.4)] for x, y, k in rows[1:-1]], "lid", 0), 36) for f in (0.28, 0.72) for z in (lerp(z0, z1, f),)]
        return [moved(o, rot=rz(open_), about=(-46, 75, 0)) for o in (slab, *ribs)]
    parts += lid(-80, -2, 3, 3) + lid(2, 80, 108, 9)
    # Three bags that can be told apart, and him: head first, legs in the air.
    parts += sack((22, 54, 58), 19, 8, "bag", (0.15, 0.1)) + sack((-22, 54, 60), 18, 3, "bag_grey", (-0.1, 0.05)) + sack((27, 54, 14), 16, 5, "bag_pink", (0.2, -0.1))
    for hip, knee, ankle, toe in (((-6, 62, 30), (3, 92, 24), (24, 103, 22), (1, 0.2)), ((-12, 62, 41), (-10, 95, 46), (-3, 122, 51), (0.75, 0.5))):
        parts += leg(hip, knee, ankle, toe)
    # Round the back: hinges, crossed braces, and a drain that is not letting out water.
    for z in (-68, -14, 14, 68):
        parts += [box((-48.5, 73, z), (6, 9, 8), "darksteel", edge=0.8)]
    parts.append(panel(cyl((-49.5, 76, -78), (-49.5, 76, 78), 1.8, "steel", 13)))
    for z, t in ((-41, 34), (1, -34)):
        parts.append(moved(box((-44.6, 32, z), (3.4, 5, 44), "paint_green", rot=rx(t), edge=0.8), rot=rz(6.4), about=(-43, 44, z)))
    parts += [panel(lathe((-36, 17, 44), (-47, 17, 44), [(0, 4), (8, 4), (8, 5.2), (11, 5.2), (11, 3.6), (9, 3.4)], "darksteel", exact=10))]
    parts += [panel(tube([(-44, 16.4, 44), (-48.4, 15.4, 44), (-49.4, 10, 44.4), (-49.6, 3, 44)], [2.6, 2.2, 1.3, 2], "gore", 13), 80), puddle(-54, 45, 13, 7)]
    return [moved(o, (0, -1.5, 0), rx(1.7) @ rz(-1.2), (0, 6, 0)) if not o.name.startswith("loft") or o.dimensions.z > 2 else o for o in parts]


def dumpster():
    finish(dumpster_parts(), "Dumpster", 1024, 0.9, 10, decals=[drip((51.5, 45, 32), 22, 1.2), drip((51.5, 45, -40), 15, 1.0), drip((-46, 66, -30), 24, 1.2)])


def rockets_parts():
    """Two rockets in the box they were posted in, one knocked over against the other. The lid's been levered off and left
    against the back, with its nails still in it. About its middle: it's for finding, so it turns."""
    from remains import blob
    from weapons import rocket_parts
    rng = random.Random(11)
    wide, deep, low = 8.6, 5.2, -9
    parts = [box((0, low + 0.5, 0), (2 * wide - 1, 0.9, 2 * deep - 1), "crate", edge=0.12)]
    for s in (-1, 1):
        for y, h in ((low + 2.5, 4.4), (low + 7.3, 4.5)):
            parts.append(box((0, y, s * deep), (2 * wide + 0.7, h, 0.75), "crate", rot=rz(rng.uniform(-0.9, 0.9)), edge=0.12))
            parts.append(box((s * wide, y + 0.1, 0), (0.75, h, 2 * deep - 0.6), "crate", rot=rx(rng.uniform(-0.9, 0.9)), edge=0.12))
        for t in (-1, 1):  # posts inside the corners, and a strap round each
            parts.append(box((s * (wide - 0.9), low + 4.9, t * (deep - 0.9)), (1.1, 9.8, 1.1), "wood", edge=0.12))
            parts.append(box((s * (wide - 1.6), low + 5, t * (deep + 0.45)), (1.3, 9.2, 0.18), "darksteel", edge=0.05))
            parts += [blob((s * (wide - 1.6), low + y, t * (deep + 0.55)), 0.3, "steel", 8) for y in (1.6, 8.4)]
        # A rope to lift it by, knotted inside.
        hang = [(s * (wide + 0.2 + 1.5 * math.sin(a)), low + 7.6 - 2.5 * math.sin(a), -2.4 * math.cos(a)) for a in (math.pi * k / 16 for k in range(17))]
        parts.append(panel(tube(hang, [0.36 + 0.05 * (k % 2) for k in range(17)], "canvas", exact=10), 60))
    # Shredded paper: somebody's records.
    for k in range(46):
        x, z, a = rng.uniform(-wide + 1.4, wide - 1.4), rng.uniform(-deep + 1.2, deep - 1.2), rng.uniform(0, math.tau)
        y = low + 7.4 + rng.uniform(-0.8, 0.9)
        dx, dz = math.cos(a) * 1.7, math.sin(a) * 1.7
        parts.append(tube([(x - dx, y - 0.5, z - dz), (x - dx * 0.3, y + 0.8, z + dz * 0.2), (x + dx * 0.4, y + 0.3, z - dz * 0.2), (x + dx, y - 0.6, z + dz)], [(0.42, 0.05)] * 4, "shirt", exact=4))
    parts.append(box((0, low + 6.2, 0), (2 * wide - 2, 1.2, 2 * deep - 2), "shirt", edge=0.3))
    for x, lean, out, turn_ in ((-3.6, 7, -4, 20), (2.6, 24, 6, 70)):
        for o in rocket_parts((0, 0, 0), 1.05):
            parts.append(moved(moved(moved(o, rot=rx(-90)), rot=ry(turn_)), (x, low + 8.6, 0.4), rx(out) @ rz(lean)))
    # The lid: three boards on two battens.
    lid = [box((0, 0, z), (2 * wide + 0.7, 0.7, 3.3), "crate", rot=ry(t), edge=0.12) for z, t in ((-3.5, 0.6), (0, -0.4), (3.5, 0.3))]
    lid += [box((s * 5.6, -0.7, 0), (1.5, 0.7, 10), "wood", edge=0.12) for s in (-1, 1)]
    lid += [turned((s * 5.6 + t, -1, z), (s * 5.6 + t * 1.7, -2.7, z + t), [(0, 0.13), (1.4, 0.12), (1.8, 0.03)], "steel", 8) for s in (-1, 1) for z, t in ((-3.6, 0.2), (3.6, -0.25))]
    return parts + [moved(o, (0.8, low + 6.6, -deep - 2.9), rx(-68) @ ry(4)) for o in lid]


def rockets():
    # This way up, it says.
    arrow = lines(text("THIS WAY UP", 26, 0.42, stencil=True), text("FRAGILE", 40, 0.42, stencil=True))
    finish(rockets_parts(), "RocketCrate", 512, 0.6, 5, decals=[front(arrow[::-1, ::-1], (0, -4.2, 5.6), 11.5, (0.45, 0.06, 0.05), depth=1.2)])


ALL = {"crate": crate, "barrel": barrel, "dumpster": dumpster, "rockets": rockets}
