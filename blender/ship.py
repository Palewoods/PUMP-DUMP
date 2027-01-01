"""The Good Morrow, Morrow Freight's own ship: what stands on her decks and what steers her. Everything faces +z, and the
sizes match the plain boxes the game collides with (Levels.BuildShip)."""
from props import CREAM, INK, finish, front, left, right
from remains import *
from scenery import disc, post, rod
from yard import hanging
from glyphs import lines, text
from weather import drip


def ring(at, r, thick, mat, turn=None, n=28, start=0, end=360):
    """Round an axle along z, or turned."""
    turn = turn or Matrix.Identity(3)
    a = [math.radians(lerp(start, end, k / n)) for k in range(n + 1)]
    return panel(tube([V(*at) + turn @ V(math.cos(t) * r, math.sin(t) * r, 0) for t in a], [thick] * (n + 1), mat, up=turn @ V(0, 0, 1), exact=8), 60)


def bolts(points, r=1.2):
    return rivets(points, (0, 1, 0), r)


def cable(points, r, mat="darksteel", step=0.2, n=7):
    return panel(tube([V(*q[1:]) for q in curve([(i, *p) for i, p in enumerate(points)], step)], [r] * (round((len(points) - 1) / step) + 1), mat, exact=n), 70)


def windlass():
    """Hauls the anchors up: 230 across, 84 high, a chain over each end and down through the deck."""
    parts = [box((0, 3, 0), (236, 6, 96), "darksteel", edge=0.8)] + bolts([(x, 6, z) for x in range(-108, 109, 24) for z in (-42, 42)], 2)
    for x in (-98, -40, 40, 98):
        parts.append(hull([(x + dx, y, z * w) for dx in (-5, 5) for z in (-1, 1) for y, w in ((6, 32), (34, 22), (58, 11))], "paint_green", 1.2))
        parts.append(disc((x - 7, 46, 0), (x + 7, 46, 0), [(0, 12), (1.5, 14), (12.5, 14), (14, 12)], "paint_green", 18))
    parts.append(rod((-122, 46, 0), (122, 46, 0), 6, "steel", 14))
    for s in (-1, 1):
        parts += [disc((s * 100, 46, 0), (s * 124, 46, 0), [(0, 15), (4, 11), (16, 11), (22, 17), (24, 17)], "steel", 20)]  # a warping drum on each end
        parts += [disc((s * 50, 46, 0), (s * 56, 46, 0), [(0, 33), (6, 33)], "paint_green", 30), disc((s * 82, 46, 0), (s * 88, 46, 0), [(0, 33), (6, 33)], "paint_green", 30)]
        parts += [disc((s * 56, 46, 0), (s * 82, 46, 0), [(0, 25), (4, 20), (13, 17), (22, 20), (26, 25)], "darksteel", 14)]
        for k in range(13):  # the chain: over the top, and down fore and aft
            t = k / 12
            q = V(s * 69, 46 + 25 * math.sin(math.pi * lerp(0.02, 0.98, t)), 25 * math.cos(math.pi * lerp(0.02, 0.98, t)))
            along = V(0, math.cos(math.pi * t), -math.sin(math.pi * t))
            side, up = frame(along)
            wide = side if k % 2 else up
            pts = [q + along * (math.cos(a) * 6.4) + wide * (math.sin(a) * 4.0) for a in (math.tau * j / 14 for j in range(15))]
            parts.append(panel(tube(pts, [1.7] * 15, "iron", exact=6), 60))
        for z in (-1, 1):
            for k in range(5):
                q, wide = V(s * 69, 40 - k * 9, z * 25), V(1, 0, 0) if k % 2 else V(0, 0, 1)
                parts.append(panel(tube([q + V(0, math.cos(a) * 6.4, 0) + wide * math.sin(a) * 4 for a in (math.tau * j / 14 for j in range(15))], [1.7] * 15, "iron", exact=6), 60))
            parts.append(disc((s * 69, 3, z * 25), (s * 69, 9, z * 25), [(0, 14), (3, 13), (6, 10)], "darksteel", 16))
        parts += [rod((s * 34, 58, 12), (s * 30, 88, 26), 1.6, "steel"), blob((s * 30, 89, 26.5), 3, "red", 10), ring((s * 94, 72, 20), 11, 1.3, "red", rx(20)), rod((s * 94, 58, 14), (s * 94, 72, 20), 1.6, "steel")]
    parts += [box((0, 34, 0), (58, 44, 54), "paint_green", edge=2.5), box((0, 58, 0), (40, 6, 38), "paint_green", edge=1.2), disc((0, 36, 27), (0, 36, 40), [(0, 17), (10, 17), (13, 14)], "darksteel", 20), box((0, 20, 28), (34, 10, 1.4), "brass", edge=0.3)]
    finish(parts, "Windlass", 1024, 0.9, 10, (0.6, 0.5, 1), [drip((-98, 32, 20), 24, 2), drip((40, 30, 24), 22, 2), drip((12, 16, 28), 12, 2)], 1.4)


def bitts():
    """Two posts to tie a ship up by, 76 across and 40 high, with rope still on them."""
    parts = [box((0, 2.5, 0), (84, 5, 38), "darksteel", edge=0.7), *bolts([(x, 5, z) for x in (-37, 0, 37) for z in (-15, 15)], 1.6)]
    parts += [disc((s * 21, 4, 0), (s * 21, 41, 0), [(0, 13), (1, 11), (29, 11), (30, 14), (35, 14), (37, 11)], "paint_ochre", 20) for s in (-1, 1)]
    points = []
    for k in range(11):  # figures of eight
        s, y = (-1) ** k, 9 + k * 1.7
        points += [(s * 21 + math.sin(a) * 13.4 * s, y + j * 0.2, math.cos(a) * 13.4) for j, a in enumerate(np.linspace(0.5, math.pi - 0.5, 6))][:: 1 if k % 2 == 0 else -1]
    parts.append(cable(points, 1.75, "rope", 0.34))
    parts.append(cable([points[-1], (-34, 20, 24), (-40, 4, 30), (-20, 1.8, 34), (14, 1.8, 30), (30, 1.8, 38), (10, 1.8, 46), (-16, 1.8, 40)], 1.75, "rope"))
    finish(parts, "Bitts", 512, 0.7, 7, (0.6, 0.6, 1), [drip((-26, 30, 10), 22, 1.5), drip((24, 30, 10), 20, 1.5)], 0.8)


def cowl():
    """A ventilator, 92 high, its mouth towards +z."""
    parts = [disc((0, 0, 0), (0, 52, 0), [(0, 21), (3, 21), (3, 15), (52, 14)], "enamel", 22, (0, 0, 1)), disc((0, 26, 0), (0, 30, 0), [(0, 16.4), (4, 16.4)], "darksteel", 22, (0, 0, 1))]
    bend = [(0, 50, 0, 14, 14), (0, 60, 1, 15.5, 15.5), (0, 69, 6, 18.5, 18), (0, 74, 15, 22, 21), (0, 75, 25, 24, 24)]
    keys = curve([(i, *q) for i, q in enumerate(bend)], 0.25)
    n = 24
    rings = []
    for k, (_, x, y, z, w, h) in enumerate(keys):
        d = (V(*keys[min(k + 1, len(keys) - 1)][1:4]) - V(*keys[max(k - 1, 0)][1:4])).normalized()
        up = V(-1, 0, 0).cross(d)
        rings.append([V(x, y, z) + V(1, 0, 0) * math.cos(math.tau * j / n) * w + up * math.sin(math.tau * j / n) * h for j in range(n)])
    flip = lambda g, f, z: [V(q.x * f, 75 + (q.y - 75) * f, q.z + z) for q in g]
    rings += [flip(rings[-1], 1.06, 0.8), flip(rings[-1], 1.0, 1.8), flip(rings[-1], 0.93, 1.0)]
    parts += [panel(loft(rings, "enamel", 0), 60), disc((0, 75, 25.6), (0, 75, 26.2), [(0, 22), (0.6, 22)], "red", 24)]
    parts += [rod((x, 75 - math.sqrt(max(1, 22 ** 2 - x * x)), 26.4), (x, 75 + math.sqrt(max(1, 22 ** 2 - x * x)), 26.4), 0.5, "steel", 5) for x in (-14, -7, 0, 7, 14)]
    parts += [rod((s * 15, 34, 0), (s * 19, 34, 0), 1.6, "steel", 6) for s in (-1, 1)] + rivets([(math.sin(a) * 18.5, 3, math.cos(a) * 18.5) for a in np.linspace(0, math.tau, 11)[:-1]], (0, 1, 0), 1.2)
    finish(parts, "Cowl", 512, 0.8, 8, (0.7, 0.3, 1), [drip((8, 26, 13), 24, 1.6), drip((-10, 50, 10), 18, 1.4), drip((0, 53, 24), 14, 1.6)], 0.8)


def foremast():
    """660 of steel tube on the foredeck, with a ladder, a crow's nest nobody wants, and a lamp."""
    parts = [box((0, 4, 0), (70, 8, 70), "darksteel", edge=1), disc((0, 8, 0), (0, 660, 0), [(0, 24), (260, 21), (430, 16), (540, 12), (652, 7)], "paint_ochre", 20, (0, 0, 1))]
    parts += [hull([(math.cos(a) * r - math.sin(a) * w, y, math.sin(a) * r + math.cos(a) * w) for r, y in ((22, 8), (34, 8), (22, 60)) for w in (-1.4, 1.4)], "paint_ochre", 0.4) for a in (0, math.pi / 2, math.pi, math.pi * 1.5)]
    parts += [rod((s * 8, 10, -27), (s * 8, 470, -20), 1.2, "steel", 6) for s in (-1, 1)] + [rod((-8, 20 + 14 * k, -26.6 + 6.4 * k / 32), (8, 20 + 14 * k, -26.6 + 6.4 * k / 32), 0.8, "steel", 5) for k in range(33)]
    parts += [disc((0, 470, 0), (0, 476, 0), [(0, 40), (6, 42)], "darksteel", 20, (0, 0, 1))] + [ring((0, y, 0), 41, 1.4, "paint_ochre", rx(90)) for y in (494, 512)] + [rod((math.cos(a) * 41, 476, math.sin(a) * 41), (math.cos(a) * 41, 512, math.sin(a) * 41), 1.2, "paint_ochre", 6) for a in np.linspace(0, math.tau, 9)[:-1]]
    parts += [rod((-150, 420, 0), (150, 420, 0), 6, "paint_ochre", 10), *(rod((s * 146, 422, 0), (0, 560, 0), 0.9, "darksteel", 5) for s in (-1, 1))]
    parts += [q for y, z in ((560, 14), (396, 24)) for q in (box((0, y - 9, z), (16, 3, 18), "darksteel", edge=0.4), disc((0, y - 7, z), (0, y + 9, z), [(0, 6), (2, 7), (14, 7), (16, 3)], "glow_lamp", 14, (0, 0, 1)), disc((0, y + 9, z), (0, y + 13, z), [(0, 7.6), (4, 3)], "darksteel", 14, (0, 0, 1)))]
    parts += [disc((s * 120, 408, 0), (s * 120, 394, 8), [(0, 4), (5, 8), (14, 12), (15, 11)], "darksteel", 14) for s in (-1, 1)]
    # The ship's bell, with somebody's idea of a clapper.
    parts += [box((0, 122, 27), (5, 5, 14), "darksteel", edge=0.5), disc((0, 119, 32), (0, 100, 32), [(0, 3), (3, 6.5), (13, 8), (18, 11), (19, 10.6)], "brass", 20, (0, 0, 1))] + bone((0, 108, 32), (0, 93, 32), 1.4)
    finish(parts, "Foremast", 1024, 0.9, 10, (0.7, 0.15, 1), [drip((14, 420, 14), 80, 3), drip((-6, 250, 20), 90, 3), drip((10, 60, 20), 46, 3)], 1.8)


def davit(z):
    """One arm to hang a lifeboat from, out over +x."""
    pts = [(0, 0, z), (0, 70, z), (6, 116, z), (30, 142, z), (66, 146, z)]
    return [panel(rod_(pts, (7, 5.4), "paint_ochre"), 60), box((0, 3, z), (30, 6, 26), "darksteel", edge=0.8), hull([(dx, y, z + dz) for dx, y in ((-14, 6), (-5, 6), (-5, 44)) for dz in (-2, 2)], "paint_ochre", 0.4), disc((62, 143, z - 5), (62, 143, z + 5), [(0, 7), (2, 5), (8, 5), (10, 7)], "darksteel", 14)]


def rod_(points, size, mat):
    rows = curve([(i, *p) for i, p in enumerate(points)], 0.2)
    return tube([r[1:] for r in rows], [size] * len(rows), mat, up=(0, 0, 1), exact=10)


def boat():
    """260 long (z), as it hangs on its arms: see lifeboat()."""
    n, rings = 18, []
    for k in range(15):
        u = k / 14 * 2 - 1
        w, keel = 34 * (1 - abs(u) ** 2.6) ** 0.7 + 0.6, 30 - 0 * u + 16 * abs(u) ** 4
        top = 74 + 9 * u * u
        ring_ = [(62 + math.sin(a) * w * (1 if abs(a) > 1.2 else 1), top - (top - keel) * max(0, math.cos(a)) ** 0.75, u * 128) for a in np.linspace(-math.pi / 2, math.pi / 2, n)]
        rings.append(ring_ + [(62 + x, top + h, u * 128) for x, h in ((w * 0.8, 6), (w * 0.4, 14), (0, 17), (-w * 0.4, 14), (-w * 0.8, 6))])
    shell = panel(loft(rings, "kapok", 0), 50)
    paint(shell, "canvas", lambda c: c.y > 74 + 9 * (c.z / 128) ** 2 + 0.4)
    parts = [shell]
    for s in (-1, 1):  # a rubbing strake, and the line to hang on to
        parts.append(panel(tube([(62 + s * (34 * (1 - abs(u) ** 2.6) ** 0.7 + 1.6), 72 + 9 * u * u, u * 128) for u in np.linspace(-0.99, 0.99, 24)], [(1.8, 2.6)] * 24, "wood", exact=8), 60))
        parts.append(cable([(62 + s * (34 * (1 - abs(u) ** 2.6) ** 0.7 + 1.5), 64 + 9 * u * u - (5 if k % 2 else 0), u * 128) for k, u in enumerate(np.linspace(-0.92, 0.92, 15))], 0.8, "rope", 0.34, 5))
    return parts + [disc((60, 96, z), (64, 96, z), [(0, 6), (4, 6)], "darksteel", 12) for z in (-88, 88)]


def launch():
    """The boat and nothing else, for when somebody goes in it."""
    afloat(boat(), "Launch")


def lifeboat():
    """On two arms, 170 high, slung out over +x. Seats forty. Forty what, it doesn't say."""
    parts = boat() + [q for z in (-88, 88) for q in davit(z)] + [rod((62, 142, z), (62, 92, z), 0.9, "steel", 6) for z in (-88, 88)]
    afloat(parts + [rod((0, 24, -88), (0, 24, 88), 2, "enamel", 8)], "Lifeboat")


def afloat(parts, name):
    finish(parts, name, 1024, 0.9, 10, (1, 0.35, 0.6), [right(lines(text("GOOD MORROW", 30), text("40 PERSONS OR 60 RETURNS", 20), gap=0.5), (100, 52, 0), 84, INK, depth=16, worn=0), drip((-4, 60, 88), 40, 2), drip((4, 50, -88), 40, 2)], 1.4)


def davits():
    """The same with the boat gone and the falls still swinging."""
    parts = [q for z in (-88, 88) for q in davit(z)] + [rod((0, 24, -88), (0, 24, 88), 2, "enamel", 8)]
    for z, long, blown in ((-88, 210, 26), (88, 176, -18)):
        parts += [cable([(62 + dx, 142, z), (64 + dx, 142 - long * 0.5, z + blown * 0.3), (60 + dx, 142 - long, z + blown)], 0.9, "rope", 0.12, 6) for dx in (-3, 3)] + [disc((56, 138 - long, z + blown), (64, 138 - long, z + blown), [(0, 6), (8, 6)], "darksteel", 12)]
    parts += [box((-9, 62, 0), (2.4, 34, 74), "enamel", edge=0.4)] + [rod((0, 24, z), (-9, 50, z), 1.2, "darksteel", 6) for z in (-26, 26)]
    finish(parts, "Davits", 512, 0.8, 8, (1, 0.35, 0.6), [left(lines(text("RESERVED FOR", 26), text("MR T. MORROW", 26), gap=0.5), (-10.2, 62, 0), 62, (0.4, 0.05, 0.04), depth=3, worn=0), drip((4, 60, 88), 40, 2)], 1.2)


def wheel(at, r):
    """Eight spokes of it, on an axle along z."""
    at = V(*at)
    parts = [disc(at - V(0, 0, 5), at + V(0, 0, 5), [(0, 4), (1.5, 6.4), (8.5, 6.4), (10, 4)], "brass", 20), disc(at + V(0, 0, 4.4), at + V(0, 0, 7), [(0, 2.8), (2.6, 1.4)], "brass", 12)]
    outline = [(-2, -1.6), (-2, 1.6), (-1.2, 2.3), (1.6, 2.3), (2.4, 1.4), (2.4, -1.4), (1.6, -2.3), (-1.2, -2.3)]
    n = 56
    verts = [at + V(math.cos(math.tau * i / n) * (r + a), math.sin(math.tau * i / n) * (r + a), z) for i in range(n) for a, z in outline]
    parts.append(panel(make("rim", verts, [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) % n * 8 + (j + 1) % 8, (i + 1) % n * 8 + j) for i in range(n) for j in range(8)], "wood"), 38))
    parts += [ring(at + V(0, 0, s * 2.35), r, 0.55, "brass", n=48) for s in (-1, 1)]
    for k in range(8):
        a = math.tau * k / 8 + 0.2
        d = V(math.cos(a), math.sin(a), 0)
        parts.append(disc(at + d * 5, at + d * (r + 11), [(0, 1.9), (3, 1.3), (r * 0.42, 1.9), (r * 0.5, 2.1), (r * 0.6, 1.3), (r - 7, 1.7), (r - 4, 1.4), (r - 2, 1.5), (r + 0.4, 1.0), (r + 2, 1.75), (r + 5, 1.5), (r + 6, 0.7)], "wood", 12, (0, 0, 1)))
    return parts


def smaller(parts, by=0.8):
    """You have to be able to see over it."""
    for o in parts:
        for v in o.data.vertices:
            v.co *= by
    return parts


def helm():
    """What the steering wheel stands on, with the compass. Its axle's at 40, and sticks out at the front."""
    parts = [box((0, 1.5, 0), (52, 3, 46), "wood", edge=0.8), hull([(x * w, y, z * d - 4) for x in (-1, 1) for z in (-1, 1) for y, w, d in ((3, 15, 13), (10, 11, 10), (44, 9, 8), (52, 11, 10))], "wood", 1), box((0, 53, -4), (26, 3, 24), "brass", edge=0.6), hull([(x * w, y, z * 7 - 5) for x in (-1, 1) for z in (-1, 1) for y, w in ((54, 9), (64, 6))], "wood", 0.8)]
    parts += [rod((0, 50, -4), (0, 50, 12), 2.6, "brass", 12)]
    parts += [disc((0, 64, -5), (0, 73, -5), [(0, 7), (2, 9), (6, 9.4), (9, 8.6)], "brass", 22, (0, 0, 1)), disc((0, 72.8, -5), (0, 74, -5), [(0, 8.2), (1.2, 7)], "glass", 22, (0, 0, 1))]
    parts += [blob((s * 14, 66, -5), 4.6, "paint_red" if s < 0 else "paint_green", 14) for s in (-1, 1)] + [rod((-14, 66, -5), (14, 66, -5), 1.3, "brass", 8)]
    finish(smaller(parts), "Helm", 1024, 0.6, 7, (0.5, 0.3, 1), [front(text("GOOD MORROW", 24, 0.4), (0, 42.4, 6.6), 15, INK, depth=1.4, worn=0)], 0.8)


def helm_wheel():
    """The wheel itself, about its own middle, so it can be turned."""
    finish(smaller(wheel((0, 0, 0), 25)), "HelmWheel", 1024, 0.6, 7, (0.5, 0.3, 1), [], 0.8)


def helm_hand():
    """Cut through at the wrist, neatly. It would not let go. Where it was on the wheel, about the wheel's middle."""
    finish(smaller(limp_hand(V(-19.8, 21.6, 4.6), (0.35, -0.75, -0.42), (0.3, 0.1, -1), 0.9, 1.0, "living")), "HelmHand", 512, 0.6, 7, (0.5, 0.3, 1), [], 0.8)


def console():
    """Under the bridge windows: 300 across, 46 high, dials and a telegraph. Its working side is +z."""
    parts = [hull([(x, y, z) for x in (-150, 150) for y, z in ((0, -16), (0, 13), (34, 13), (38, 18), (46, -8), (46, -16))], "paint_ward", 1)]
    face = lambda x, u: V(x, lerp(38.6, 46.2, u), lerp(17.4, -7.4, u))
    n = V(0, 26, 8).normalized()
    turn = rx(-17)
    for k, x in enumerate(range(-132, 133, 24)):
        if abs(x) < 20:
            continue
        q = face(x, 0.58)
        parts += [disc(q - n * 0.5, q + n * 1.8, [(0, 7.4), (1.6, 7.4), (2.3, 6.2)], "brass", 20, (1, 0, 0)), disc(q + n * 1.4, q + n * 2.0, [(0, 6), (0.6, 5.8)], "clockface", 20, (1, 0, 0)), box(q + n * 2.2 + V(1.6, 0, 0), (4.6, 0.3, 0.7), "black", rot=ry(k * 47), edge=0)]
        parts += [disc(face(x + dx, 0.14) - n * 0.4, face(x + dx, 0.14) + n * 1.6, [(0, 1.3), (1.2, 1.3), (2, 0.8)], m, 10, (1, 0, 0)) for dx, m in ((-6, "red"), (0, "darksteel"), (6, "glow_lamp" if k % 3 == 0 else "enamel"))]
    parts += [box((x, 18, 13.4), (58, 26, 1), "paint_ward", edge=0.4) for x in (-112, -48, 48, 112)] + [box((x + 22, 20, 14.4), (3, 7, 1.4), "steel", edge=0.3) for x in (-112, -48, 48, 112)]
    # The telegraph: a brass drum on a pillar, its handle at FULL.
    parts += [disc((96, 40, 34), (96, 0, 34), [(0, 4), (34, 5), (37, 11), (40, 12)], "brass", 18, (0, 0, 1)), disc((86, 50, 34), (106, 50, 34), [(0, 13), (2, 15), (18, 15), (20, 13)], "brass", 26), *(disc((96 + s * 10, 50, 34), (96 + s * 10.8, 50, 34), [(0, 12.4), (0.8, 12)], "clockface", 24) for s in (-1, 1))]
    parts += [q for s in (-1, 1) for q in (rod((96 + s * 12, 50, 34), (96 + s * 12, 68, 42), 1.3, "brass", 8), blob((96 + s * 12, 69, 42.5), 2.6, "wood", 10))]
    # A mug, a chart, and the radio he does the announcements on.
    parts += [box((-88, 45.2, -4), (54, 0.4, 20), "sheet", rot=ry(4) @ turn, edge=0), box((-20, 49, -10), (24, 14, 14), "darksteel", edge=1), box((-20, 50, -2.6), (17, 8, 0.8), "black", edge=0), cable([(-8, 47, -4), (0, 45, 2), (8, 47, 0), (13, 47, -4)], 0.6, "black"), disc((13, 45, -6), (15, 53, -4), [(0, 2), (3, 2.6), (8, 3.2), (9, 2.2)], "darksteel", 14)]
    parts += [disc((42, 45, -10), (42, 53, -10), [(0, 3), (0.6, 3.4), (8, 3.6)], "enamel", 16, (0, 0, 1)), ring((46.6, 49.2, -10), 2.3, 0.6, "enamel", n=14)]
    finish(parts, "Console", 1024, 0.7, 8, (0.4, 0.5, 1), [], 1.2)


def funnel():
    """200 across, 250 deep and 330 high, in the firm's colours."""
    n, rows = 40, ((0, 1), (36, 0.98), (240, 0.93), (292, 0.92), (300, 0.92))
    ring_ = lambda y, k, grow=0: [(math.copysign(abs(math.sin(a)) ** 0.72, math.sin(a)) * (98 * k + grow), y + (0 if y < 250 else 22 * math.cos(a) * -0.6), math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)) * (122 * k + grow) - y * 0.1) for a in (math.tau * i / n for i in range(n))]
    shell = panel(loft([ring_(y, k) for y, k in curve(rows, 20)], "enamel", 0), 40)
    paint(shell, "black", lambda c: c.y > 246)
    parts = [shell, panel(loft([ring_(y, 0.93, 4) for y in (238, 246)], "paint_red", 0.6), 40), panel(loft([ring_(y, 1, 6) for y in (0, 14)], "darksteel", 0.8), 40), panel(loft([ring_(y, 0.92, 4) for y in (290, 298)], "darksteel", 0.6), 40)]
    for x, z, r, h in ((-34, -34, 20, 330), (34, -34, 20, 326), (0, 24, 15, 336), (44, 30, 8, 344)):
        parts += [disc((x, 280, z - 30), (x, h, z - 34), [(0, r), (h - 284, r), (h - 283, r - 3), (h - 292, r - 3)], "darksteel", 20, (0, 0, 1)), disc((x, h - 12, z - 33.5), (x, h - 10, z - 34), [(0, r - 2), (2, r - 2)], "black", 16, (0, 0, 1))]
    parts += [q for k in range(20) for q in [rod((-99 + 0.38 * k, 18 + 13 * k, -9 - 1.3 * k), (-99 + 0.38 * k, 18 + 13 * k, 9 - 1.3 * k), 1, "steel", 5)]] + [rod((-103, 8, s * 9), (-94, 278, s * 9 - 27), 1.3, "steel", 6) for s in (-1, 1)]
    parts += [disc((62, 150, 84), (66, 150, 102), [(0, 6), (10, 8), (18, 14), (19, 13)], "brass", 16)]
    finish(parts, "Funnel", 1024, 1.0, 14, (0.6, 0.25, 1), [front(text("M", 90, 0.6), (0, 160, 104), 84, INK, depth=26, worn=0), drip((-50, 236, 90), 110, 6), drip((62, 140, 86), 90, 5), drip((20, 236, 104), 70, 5)], 2.2)


def gangway():
    """50 wide between ropes, from the quay at z = 0 up to a door in her side 190 high at z = -330."""
    a, b = V(0, 4, 0), V(0, 190, -330)
    d = (b - a).normalized()
    up = V(1, 0, 0).cross(d) * -1
    up = up if up.y > 0 else -up
    turn = Matrix((V(1, 0, 0), up, d)).transposed()
    long = (b - a).length
    at = lambda x, h, t: a.lerp(b, t) + V(x, 0, 0) + up * h
    parts = [box(at(s * 26, -2, 0.5), (4, 9, long), "enamel", rot=turn, edge=0.6) for s in (-1, 1)] + [box(at(0, 0, 0.5), (50, 2, long), "wood", rot=turn, edge=0.2)]
    parts += [box(at(0, 1.8, (k + 0.5) / 24), (48, 2, 3), "wood", rot=turn, edge=0.3) for k in range(24)]
    for s in (-1, 1):
        parts += [rod(at(s * 26, 0, k / 6), at(s * 26, 0, k / 6) + V(0, 42, 0), 1.4, "steel", 7) for k in range(7)]
        for h in (22, 41):
            pts = []
            for k in range(6):
                p, q = at(s * 26, 0, k / 6) + V(0, h, 0), at(s * 26, 0, (k + 1) / 6) + V(0, h, 0)
                pts += [p, p.lerp(q, 0.5) - V(0, 4, 0)]
            parts.append(cable([*pts, q], 1.2, "rope", 0.34, 6))
    parts += [disc((s * 24 - 3, 6, 2), (s * 24 + 3, 6, 2), [(0, 6), (6, 6)], "rubber", 14) for s in (-1, 1)]
    parts += [box(at(-29.5, 0, 0.12) + V(0, 25, 0), (1.4, 26, 62), "enamel", rot=rx(0), edge=0.3)]
    finish(parts, "Gangway", 1024, 0.7, 8, (-0.9, 0.35, 0.8), [left(lines(text("MIND THE STEP", 30), text("NOBODY ELSE WILL", 30), gap=0.5), (-30.4, 47.6, -39.6), 54, INK, depth=3, worn=0)], 1.0)


def lifebuoy():
    """On a wall behind it, facing +z: 34 across."""
    parts = [ring((0, 0, 4.5), 12.5, 4.3, "kapok", n=36)]
    parts += [ring((0, 0, 4.5), 12.5, 4.6, "enamel", n=6, start=a - 15, end=a + 15) for a in (45, 135, 225, 315)]
    parts += [cable([V(math.cos(t) * r, math.sin(t) * r, 5) for t, r in ((math.pi / 4 * (k + 0.0), 17.6 if k % 2 else 19.4) for k in range(9))], 0.6, "rope", 0.25, 6), box((0, 16, 0.8), (4, 6, 1.6), "darksteel", edge=0.3)]
    finish(parts, "Lifebuoy", 256, 0.5, 6, (0.4, 0.2, 1), [], 0.6)


def nameplate():
    """Her name, 720 across and 110 high, for the side of the ship."""
    parts = [box((0, 0, 1), (720, 112, 2), "paint_red", edge=0.5)] + [box((0, s * 54, 2), (724, 5, 5), "enamel", edge=0.8) for s in (-1, 1)] + [box((s * 360, 0, 2), (5, 112, 5), "enamel", edge=0.8) for s in (-1, 1)]
    says = lines(text("GOOD MORROW", 80, 0.46), text("OUT OF REACH", 30, 0.4), gap=0.3)
    finish(parts, "Nameplate", 1024, 1.0, 8, (0.15, 0.1, 1), [front(says, (0, 0, 2.4), 385, CREAM, depth=5, worn=0), drip((-250, 50, 3), 90, 5), drip((120, 50, 3), 70, 5), drip((300, 50, 3), 95, 5)], 2.2)


ALL = {
    "windlass": windlass, "bitts": bitts, "cowl": cowl, "foremast": foremast, "lifeboat": lifeboat, "launch": launch, "davits": davits, "helm": helm, "helm_wheel": helm_wheel, "helm_hand": helm_hand, "console": console, "funnel": funnel, "gangway": gangway,
    "lifebuoy": lifebuoy, "nameplate": nameplate, **{f"sign_{w.split()[0].lower()}": (lambda w=w: hanging(w, "Sign" + w.split()[0].title())) for w in ("BRIDGE", "HOLD")},
}
