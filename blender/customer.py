"""The Loyal Customer: a very big man in a very big suit of armour, who has been on hold since 1961. The armour's his own idea,
finished in the same cream and oxblood as the firm's lorries, with every receipt he's ever had pinned to it. And the man he's been
holding for."""
from characters import Shape, assemble, bind, fixed, reach
from flesh import *
from glyphs import lines, text
from remains import blob, limp_hand
from ritual import candle
from scenery import disc, rod
from props import finish, front
from ship import cable
from thrasher import armour, bolt, flat_to
from city import b_
from tower import telephone
from weather import stamp

CREAM, RED, BARE, SOFT, DARK = "enamelled", "oxblood", "nickel", "moulded", "darksteel"


def receipt(top, long, seed, wide=1.9, bow=0.5, way=(0, 0, 1)):
    """A till receipt hung from `top`, curling at the end, and what's printed on it."""
    rng, top, way = random.Random(seed), V(*top), V(*way).normalized()
    side = V(0, 1, 0).cross(way).normalized()
    at = lambda u, t: top + side * (u * wide / 2) + V(0, -long * t, 0) + way * (bow * math.sin(t * 5 + seed) * t + 1.3 * max(0, t - 0.75) ** 1.5 * long * 0.5) + side * (0.35 * math.sin(3 * t + seed))
    strip = panel(sewn(sheet([[at(u, t) for u in (-1, 0, 1)] for t in np.linspace(0, 1, 13)], "sheet"), 0.05, 200), 60)
    rows = [text("PAID", 18, 0.5)]
    for _ in range(int(long * 1.1)):
        row = np.zeros((9, 100))
        row[2:6, 4:rng.randint(35, 66)] = 1
        row[2:6, 78:96] = 1
        rows.append(row)
    return [strip], stamp(lines(*rows, gap=0.12), at(0, 0.48), side * -1, V(0, 1, 0), wide * 0.8, (0.05, 0.045, 0.05), 1.6, 0.2, on="sheet")


def trunk_():
    chest, belly, hips, prints = [], [], [], []
    chest.append(disc((0, 44.5, -0.4), (0, 58.6, -0.6), [(0, 6.2), (2, 7.4), (11, 7.2), (14, 4.8)], SOFT, 28))
    # The breastplate: one piece, with a front as flat as a fridge's.
    flats = [flat_to((0, 58.7, 0), (0, 1, 0.16)), flat_to((0, 45.2, 0), (0, -1, 0.1)), flat_to((0, 0, -0.2), (0, 0, -1)), flat_to((0, 52, 8.5), (0, 0.13, 1)), flat_to((0, 47.4, 7.9), (0, -0.62, 1))]
    flats += [f for s in (-1, 1) for f in (flat_to((s * 5.0, 52, 8.5), (s * 0.72, 0.12, 1)), flat_to((s * 9.0, 52, 4.0), (s, 0.05, 0.42)), flat_to((s * 7.0, 57.2, 2), (s * 0.8, 1, 0.1)))]
    chest.append(armour(egg((0, 51.8, 0.2), (10.6, 10.6, 10.6)), flats, (-12, 43, -1), (12, 61, 11), CREAM, 5200, 0.5, 0.16))
    # The back of it, and what he keeps on it.
    flats = [flat_to((0, 58.4, 0), (0, 1, -0.1)), flat_to((0, 45.4, 0), (0, -1, 0)), flat_to((0, 0, -0.5), (0, 0, 1)), flat_to((0, 52, -7.6), (0, 0, -1)), *(flat_to((s * 8.6, 52, -4), (s, 0, -0.5)) for s in (-1, 1))]
    chest.append(armour(egg((0, 52, -0.4), (10.4, 10.6, 10)), flats, (-12, 43, -10), (12, 61, 1), CREAM, 2600, 0.5, 0.18))
    chest += [box((0, 54.4, -11.0), (13.0, 17.6, 7.4), DARK, edge=0.35)] + [box((s * 6.1, 54.4, -14.75), (0.7, 17.4, 0.4), BARE, edge=0.08) for s in (-1, 1)]
    for k in range(3):
        y, out = 60.1 - 5.7 * k, 2.2 if k == 0 else 0
        chest += [box((0, y, -14.8 - out), (11.0, 5.1, 0.7), CREAM, edge=0.2), box((0, y - 0.8, -15.6 - out), (4.6, 0.6, 0.9), BARE, edge=0.12), box((0, y + 1.1, -15.25 - out), (3.6, 1.5, 0.2), "sheet", edge=0)]
    chest += [box((0, 58.5, -15.0), (10.2, 0.3, 4.2), DARK, edge=0)] + [box((x, 61.4 + 0.5 * (i % 3), -14.0 - 0.36 * (i % 5)), (2.6, 4.0 + 0.8 * (i % 2), 0.08), "sheet", rot=rz(9 * math.sin(i * 2.1)) @ rx(-6 + 3 * (i % 4)), edge=0) for i, x in enumerate(np.linspace(-3.8, 3.8, 12))]
    for x, tall in ((-4.9, 3.6), (-2.9, 5.2), (4.7, 4.2)):
        chest += candle((x, 63.1, -10.2), tall)
    # A collar as high as his chin.
    collar = lathe((0, 57.0, -0.4), (0, 62.0, 0.6), [(0, 8.6), (0.4, 8.9), (4.4, 7.7), (4.8, 7.5), (4.8, 6.9), (0.6, 7.6)], RED, exact=10)
    chest.append(panel(bevel(collar, 0.16, 2, 20), 30))
    chest += [bolt((8.3 * math.sin(a), 59.0, -0.1 + 8.3 * math.cos(a)), (math.sin(a), 0.25, math.cos(a)), 0.36) for a in (math.tau * (k + 0.5) / 10 for k in range(10))]
    # His card. Nine stamps: the tenth's free.
    lean_ = rx(-7.4)
    chest += [box((0, 53.4, 8.75), (8.6, 5.2, 0.5), BARE, rot=lean_, edge=0.12), box((0, 53.45, 9.02), (8.0, 4.6, 0.12), "sheet", rot=lean_, edge=0)]
    chest += [bolt((s * 7.6, y, 6.7 - (0.6 if y > 54 else 0)), (s * 0.72, 0.12, 1), 0.42) for s in (-1, 1) for y in (48.5, 56.2)]
    card = np.zeros((132, 236))
    head = text("LOYALTY CARD", 22, 0.5)
    card[4:4 + head.shape[0], (236 - head.shape[1]) // 2:(236 - head.shape[1]) // 2 + head.shape[1]] = head
    y, x = np.mgrid[0:132, 0:236]
    for k in range(10):
        r = np.hypot(x - 30 - 44 * (k % 5), y - 58 - 45 * (k // 5))
        card = np.maximum(card, (np.abs(r - 18) < 1.6) * 1.0)
    prints.append(("body", card, (0, 53.45, 9.1), 6.1, (0.03, 0.025, 0.03), "sheet"))
    inked = np.zeros((132, 236))
    for k in range(9):
        cx, cy = 30 - 1.5 + 44 * (k % 5) + 3 * math.sin(k * 3), 58 + 45 * (k // 5) + 3 * math.cos(k * 5)
        u, v = np.abs(x - cx), y - cy  # a parcel, tied up
        inked = np.maximum(inked, ((u < 13) & (np.abs(v) < 11) & (u > 1.4) & (np.abs(v + 2) > 1.3)) * 1.0)
    prints.append(("body", inked, (0, 53.45, 9.1), 6.1, (0.25, 0.012, 0.012), "sheet"))
    # The belly: three lames, each tucked up under the last, and a belt.
    for k, (y, r) in enumerate(((44.4, 9.2), (42.2, 8.8), (40.2, 8.5))):
        flats = [flat_to((0, y + 1.7, 0), (0, 1, 0)), flat_to((0, y - 1.5, 0), (0, -1, 0.05)), flat_to((0, y, 7.2 - 0.2 * k), (0, -0.12, 1)), *(flat_to((s * 4.6, y, 7.2 - 0.2 * k), (s * 0.7, -0.1, 1)) for s in (-1, 1))]
        belly.append(armour(egg((0, y + 1, -0.3), (r, 6.4, 9.4)), flats, (-11, y - 3, -10), (11, y + 3, 10), RED if k != 1 else CREAM, 1500, 0.35, 0.17))
    hips.append(disc((0, 35.0, -0.2), (0, 41.0, -0.2), [(0, 6.4), (1.5, 7.4), (5, 7.4), (6, 6.2)], SOFT, 28))
    hips.append(panel(bevel(lathe((0, 38.0, -0.2), (0, 40.2, -0.2), [(0, 7.9), (0.2, 8.3), (2.0, 8.3), (2.2, 7.9)], "leather", exact=24), 0.05), 30))
    hips += [box((0, 39.1, 8.5), (5.4, 3.6, 0.8), BARE, edge=0.3), box((0, 39.1, 8.95), (3.6, 2.0, 0.4), RED, edge=0.15)]
    # Plates over the tops of his legs, and receipts where a knight would have a tabard.
    for s in (-1, 1):
        for x, z, turn_, w, long, mat in ((5.0, 7.4, 20, 6.0, 9.6, CREAM), (8.6, 0.6, 82, 7.4, 10.4, RED), (4.8, -7.6, 160, 6.6, 9.4, CREAM)):
            t = ry(s * turn_)
            at = V(s * x, 38.0, z)
            tilt = t @ rx(-13)
            outline = [(-w / 2, 0.4), (w / 2, 0.4), (w / 2 + 0.5, -long * 0.72), (w / 2 - 1.3, -long), (-w / 2 + 1.3, -long), (-w / 2 - 0.5, -long * 0.72)]
            face_ = hull([at + tilt @ V(u, v, d) for u, v in outline for d in (0, 0.75)], mat)
            hips += [chamfer(face_, 0.16), chamfer(hull([at + tilt @ V(u * 0.62, v * 0.62 - 1.8, d) for u, v in outline for d in (0.6, 1.05)], mat), 0.12)] + [bolt(at + tilt @ V(q * w * 0.33, -0.6, 0.75), tilt @ V(0, 0, 1), 0.38) for q in (-1, 1)]
    papers = []
    for x, long, seed, w in ((-2.3, 15.5, 2, 2.0), (0.2, 19.5, 5, 2.3), (2.5, 13.0, 8, 1.9)):
        strip, says = receipt((x, 37.6, 8.6 + 0.12 * (seed % 3)), long, seed, w)
        hips += strip
        papers.append(says)
    for at, long, seed in (((-6.4, 50.6, 8.3), 8.5, 3), ((-4.6, 49.4, 8.6), 10.5, 11), ((6.6, 50.2, 8.2), 9.5, 7)):
        strip, says = receipt(at, long, seed, 1.7, 0.3)
        chest += strip + [disc(V(*at) + V(0, -0.2, -0.3), V(*at) + V(0, -0.2, 0.35), [(0, 0.9), (0.45, 0.9), (0.65, 0.7)], "paint_red", 14)]
        papers.append(says)
    return chest, belly, hips, prints, papers


def leg(s):
    x = s * 4.9
    at = lambda q, y, z: V(x + s * q, y, z)
    both = lambda y, z, r, lean_=0.0, tuck=0.0: [flat_to(at(r, y, z), (s, lean_, 0.25)), flat_to(at(-r, y, z), (-s, lean_, 0.25))]
    thigh = [disc((x, 36, 0), (x, 19, 0.6), [(0, 3.6), (17, 3.0)], SOFT, 18)]
    thigh.append(armour(cone(at(0, 34, 0.3), at(0, 23, 0.7), 5.6, 5.2), [flat_to((0, 34.6, 0), (0, 1, 0.2)), flat_to((0, 22.6, 0), (0, -1, 0.15)), flat_to(at(0, 28, 5.0), (0, -0.05, 1)), flat_to(at(0, 28, -4.0), (0, 0, -1)), *both(28, 0, 4.5), flat_to(at(3.4, 28, 4.4), (s * 0.9, 0, 1)), flat_to(at(-3.4, 28, 4.4), (-s * 0.9, 0, 1))], (x - 7, 21, -7), (x + 7, 36, 8), CREAM, 2000, 0.4, 0.18))
    shin = [disc((x - 3.6, 19, 0.6), (x + 3.6, 19, 0.6), [(0, 2.4), (0.3, 3.0), (6.9, 3.0), (7.2, 2.4)], DARK, 20)]
    knee = [flat_to(at(0, 19.6, 6.4), (0, 0.32, 1)), flat_to(at(0, 19.6, 6.4), (0, -0.42, 1)), flat_to(at(3.0, 19.6, 5), (s, 0, 0.6)), flat_to(at(-3.0, 19.6, 5), (-s, 0, 0.6)), flat_to((0, 0, 1.6), (0, 0, -1)), flat_to((0, 23.6, 0), (0, 1, 0.1)), flat_to((0, 15.6, 0), (0, -1, 0.1))]
    shin.append(armour(egg(at(0, 19.6, 2.0), (4.9, 5.4, 5.6)), knee, (x - 6, 14, 1), (x + 6, 25, 9), RED, 1500, 0.4, 0.16))
    # Greaves that get wider all the way down.
    greave = [flat_to((0, 16.6, 0), (0, 1, 0.1)), flat_to((0, 4.2, 0), (0, -1, 0)), flat_to(at(0, 10, 5.4), (0, 0.1, 1)), flat_to(at(0, 10, -5.0), (0, 0.12, -1)), flat_to(at(4.6, 10, 0), (s, 0.12, 0)), flat_to(at(-4.4, 10, 0), (-s, 0.12, 0)), flat_to(at(3.6, 10, 4.4), (s, 0.1, 1)), flat_to(at(-3.6, 10, 4.4), (-s, 0.1, 1))]
    shin.append(armour(cone(at(0, 18, 0.2), at(0, 3, -0.2), 4.9, 7.2), greave, (x - 8, 3, -8), (x + 8, 18, 8), CREAM, 2400, 0.45, 0.18))
    shin += [box(at(0, y, -5.2), (3.0, 0.7, 0.5), BARE, edge=0.12) for y in (8.0, 11.2, 14.2)] + [bolt(at(q * 2.4, 13.4, 5.05), (0, 0.1, 1), 0.38) for q in (-1, 1)]
    f = x + s * 0.4
    foot = [armour(egg((f, 1.6, 1.2), (6.0, 6.6, 11.0)), [flat_to((0, 1.2, 0), (0, -1, 0)), flat_to((0, 0, 5.0), (0, 0, 1)), flat_to((0, 0, -5.8), (0, 0.2, -1)), flat_to((f, 5.9, 1.8), (0, 1, 0.4)), flat_to((f + 4.2, 2, 0), (1, 0.3, 0)), flat_to((f - 4.2, 2, 0), (-1, 0.3, 0))], (-13, -0.5, -8), (13, 8, 10), CREAM, 1600, 0.4, 0.18)]
    foot.append(armour(egg((f, 1.0, 5.2), (5.6, 4.6, 6.2)), [flat_to((0, 1.2, 0), (0, -1, 0)), flat_to((0, 0, 5.3), (0, 0, -1)), flat_to((f, 3.9, 7.4), (0, 1, 0.55)), flat_to((f + 4.2, 1, 5), (1, 0.3, 0.12)), flat_to((f - 4.2, 1, 5), (-1, 0.3, 0.12)), flat_to((f, 1, 10.6), (0, 0.1, 1))], (-13, -0.5, 4), (13, 8, 13), RED, 1300, 0.4, 0.18))
    foot += [box((f, 0.7, z), (8.2, 1.4, d), "rubber", edge=0.25) for z, d in ((-3.4, 4.4), (5.7, 8.8))]
    return thigh, shin, foot


def pad(at, s):
    """A shoulder the size of a dustbin lid, over two more."""
    at = V(*at)
    parts = []
    for down, out, r, mat in ((3.6, -0.2, 0.84, CREAM), (1.9, 0.4, 0.92, CREAM), (0, 0.8, 1.0, RED)):
        c = at + V(s * out, 0.6 - down * 1.15, 0)
        size = V(8.8, 8.4, 9.8) * r
        flats = [flat_to(c + V(0, -2.4 * r, 0), (-s * 0.3, -1, 0)), flat_to(at + V(-s * 4.2, 0, 0), (-s, 0.3, 0)), flat_to(c + V(s * 1.6, 6.2 * r, 0), (s * 0.34, 1, 0)), flat_to(c + V(s * 5.2, 3.4 * r, 0), (s * 1, 0.75, 0)), flat_to(c + V(s * 6.8 * r, 0, 0), (s, 0.04, 0))]
        flats += [f for e in (-1, 1) for f in (flat_to(c + V(0, 0, e * 7.6 * r), (0, 0.18, e)), flat_to(c + V(s * 4.6 * r, 0, e * 5.4 * r), (s * 0.9, 0.12, e)))]
        parts.append(armour(egg(c, tuple(size)), flats, tuple(c - V(10.5, 9, 11)), tuple(c + V(10.5, 10, 11)), mat, 2600 if mat == RED else 1200, 0.5, 0.19))
    c = at + V(s * 0.8, 0.6, 0)
    parts += [bolt(c + V(s * 6.75, -1.0, z), (s, 0.04, 0), 0.5) for z in (-3.6, 0, 3.6)] + [bolt(c + V(s * 1.6, 6.2, z), (s * 0.34, 1, 0), 0.55) for z in (-4.0, 4.0)]
    return parts


def upper(shoulder, elbow):
    long = (elbow - shoulder).length
    at = lambda t: shoulder.lerp(elbow, t)
    sleeve_ = disc(shoulder, elbow, [(0, 3.2), (long, 2.9)], SOFT, 18)
    return [sleeve_, panel(bevel(lathe(at(0.42), at(0.86), [(0, 4.1), (0.4, 4.5), (long * 0.44 - 0.5, 4.3), (long * 0.44, 3.8)], CREAM, exact=8), 0.14, 2, 20), 30)]


def fore(elbow, wrist):
    way = (wrist - elbow).normalized()
    side, up = frame(way)
    long = (wrist - elbow).length
    parts = [disc(elbow, wrist, [(0, 2.8), (long, 2.4)], SOFT, 16), blob(elbow, 3.5, DARK, 16)]
    parts.append(panel(bevel(lathe(elbow + way * 2.2, wrist - way * 0.4, [(0, 3.6), (0.3, 4.0), (1.5, 4.9), (long * 0.45, 4.9), (long - 3.6, 3.9), (long - 3.0, 3.9), (long - 2.6, 3.4)], CREAM, exact=8), 0.16, 2, 14), 26))
    turn_ = Matrix((side, up, way)).transposed()
    # A plate over the point of his elbow, and one along the outside of his forearm.
    parts.append(chamfer(hull([elbow - way * 3.6 + side * x + up * y for x in (-1.9, 1.9) for y in (-1.9, 1.9)] + [elbow - way * 1.0 + side * x + up * y for x in (-3.9, 3.9) for y in (-3.9, 3.9)] + [elbow + way * 1.4 + side * x + up * y for x in (-3.8, 3.8) for y in (-3.8, 3.8)], RED), 0.2))
    return parts + [box(wrist - way * z, (6.6, 6.6, 0.5), RED, rot=turn_, edge=0.12) for z in (1.4,)]


def fist(wrist, way, grip, s):
    """A gauntlet shut round something: `way` the forearm goes, `grip` the way what it's holding points, past his thumb. The middle
    of that is 4.5 on."""
    d = V(*way).normalized()
    g = V(*grip)
    g = (g - d * g.dot(d)).normalized()
    out = d.cross(g) * -s  # the back of the hand's on this side of it
    at = lambda f, o, u: V(*wrist) + d * f + out * o + g * u
    parts = [disc(at(-1.2, 0, 0), at(0.9, 0, 0), [(0, 2.5), (0.3, 2.8), (1.7, 2.8), (2.1, 2.3)], DARK, 18)]
    parts += [chamfer(hull([at(f, o, u) for f, o, u in ((0.4, 2.7, -2.3), (0.4, 2.7, 2.3), (0.4, 0.4, -2.5), (0.4, 0.4, 2.5), (5.0, 3.1, -3.0), (5.0, 3.1, 3.0), (5.0, 1.4, -3.0), (5.0, 1.4, 3.0))], CREAM), 0.18), chamfer(hull([at(f, o, u) for f in (1.2, 4.2) for u in (-1.9, 1.9) for o in (2.9, 3.6)], RED), 0.14)]
    for i in range(4):
        u = 2.25 - 1.5 * i
        joints = [at(5.0, 2.3, u), at(7.4, 1.0, u), at(7.0, -1.7, u), at(4.4, -2.5, u)]
        for a, b, w in zip(joints, joints[1:], (0.95, 0.88, 0.8)):
            way_ = (b - a).normalized()
            across = way_.cross(g)
            parts.append(chamfer(hull([q + g * x * 0.66 + across * y * w for q in (a - way_ * 0.25, b + way_ * 0.25) for x in (-1, 1) for y in (-1, 1)], CREAM if w != 0.88 else DARK), 0.12))
    joints = [at(1.8, 0.2, 2.8), at(3.6, -1.9, 3.1), at(5.8, -2.9, 1.6)]
    for a, b in zip(joints, joints[1:]):
        way_ = (b - a).normalized()
        across = way_.cross(g).normalized()
        up = across.cross(way_)
        parts.append(chamfer(hull([q + up * x * 0.8 + across * y * 0.85 for q in (a - way_ * 0.3, b + way_ * 0.3) for x in (-1, 1) for y in (-1, 1)], CREAM), 0.14))
    return parts


def helm():
    """A tilting helm: the front comes up past his eyes, so there's nothing to see but a slot. His telephone's strapped to it."""
    front_ = [flat_to((0, 56.6, 0), (0, -1, 0)), flat_to((0, 65.0, 0), (0, 1, -0.2)), flat_to((0, 62, -6.0), (0, 0.1, -1))]
    front_ += [f for s in (-1, 1) for f in (flat_to((0, 62, 8.4), (s * 0.78, -0.2, 1)), flat_to((s * 4.9, 62, 0), (s, 0.04, 0)), flat_to((s * 4.2, 62, -4.4), (s, 0.05, -1)))]
    parts = [armour(egg((0, 61.6, 0.6), (6.6, 9.4, 10.4)), front_, (-8, 55, -10), (8, 70, 12), CREAM, 3600, 0.35, 0.13)]
    top = [flat_to((0, 64.6, 0), (0, -1, 0)), flat_to((0, 66.6, 4.0), (0, 0.5, 1)), flat_to((0, 70.4, 0), (0, 1, 0)), flat_to((0, 67, -5.5), (0, 0.4, -1))]
    top += [f for s in (-1, 1) for f in (flat_to((s * 4.4, 66, 0), (s, 0.2, 0)), flat_to((s * 2.6, 69.8, 0), (s * 0.75, 1, 0)), flat_to((s * 3.4, 66.5, 3.4), (s, 0.3, 1)))]
    parts.append(armour(egg((0, 65.6, -0.8), (5.6, 6.2, 7.0)), top, (-7, 63.5, -9), (7, 73, 8), CREAM, 2600, 0.35, 0.13))
    parts += [box((0, 65.4, 1.2), (7.4, 2.6, 5.6), "black", edge=0.2), slab([(-5.6, 67.6, 0.3), (-4.6, 71.4, 0.8), (1.6, 71.6, 0.8), (4.2, 67.8, 0.3), (0, 66.5)], -0.42, 0.42, RED, 0.12)]
    # Holes to breathe through, on the one side.
    for i in range(3):
        for j in range(4):
            x, y = 1.3 + 0.95 * i, 59.6 + 1.25 * j + 0.3 * (i % 2)
            n = V(0.78, -0.2, 1).normalized()
            q = V(x, y, 8.4 - 0.78 * x + 0.2 * (y - 62))
            parts.append(disc(q - n * 0.2, q + n * 0.04, [(0, 0.3), (0.24, 0.3)], "black", 10))
    parts += [bolt((s * 4.95, y, z), (s, 0.04, 0), 0.34) for s in (-1, 1) for y, z in ((63.6, -2.6), (58.4, -2.2))]
    # The receiver, held on by a strap round the lot. It's been there so long the strap's worn a groove.
    ear, chin = V(-6.3, 65.0, -0.2), V(-5.4, 58.4, 6.2)
    way = (chin - ear).normalized()
    out = V(-1, 0, 0)
    out = (out - way * out.dot(way)).normalized()
    rows = [(ear, 0), (ear + way * 0.8 + out * 1.0, 0), (ear.lerp(chin, 0.5) + out * 1.6, 0), (chin - way * 0.8 + out * 1.0, 0), (chin, 0)]
    bar_ = curve([(i, *q[0], w) for i, (q, w) in enumerate(zip(rows, (1.0, 0.95, 0.82, 0.95, 1.0)))], 0.2)
    parts.append(panel(tube([V(*q[1:4]) for q in bar_], [(q[4], q[4] * 0.8) for q in bar_], "lead", up=tuple(out), exact=8), 40))
    for c in (ear, chin):
        parts.append(disc(c + out * 0.5, c - out * 1.25, [(0, 1.0), (0.4, 1.75), (1.4, 1.85), (1.75, 1.6)], "lead", 18))
    strap = laid([V(9 * math.sin(a), 61.9, 0.6 + 11 * math.cos(a)) for a in np.linspace(0, math.tau, 121)], parts[0], 0.12)
    strap = [q + V(-1.7 * math.exp(-((q.z - 3.0) / 1.6) ** 2), 0, 0) if q.x < -2 else q for q in strap]  # out over the receiver
    parts.append(panel(sewn(sheet([[q + V(0, dy, 0) for q in strap] for dy in (-0.55, 0.55)], "leather"), 0.2, 900), 40))
    parts.append(box(strap[14] + V(0.2, 0, 0.2), (1.3, 1.7, 0.3), BARE, rot=ry(38), edge=0.08))
    coil, run = [], [(0, -5.6, 57.6, 6.6), (1, -6.6, 54.0, 9.4), (2, -7.6, 50.0, 9.8), (3, -7.9, 46.0, 9.2), (4, -7.4, 43.5, 8.8)]
    path = [V(*q[1:]) for q in curve(run, 0.012)]
    for i, q in enumerate(path):
        coil.append(q + V(math.cos(i * 0.62), 0.12 * math.sin(i * 0.62), math.sin(i * 0.62)) * 0.42)
    return parts, [panel(tube(coil, 0.13, "lead", exact=5), 80)]


def customer():
    shape = Shape(legs=1.0, torso=1.0, hips=1.34, wide=1.3, lean=9, head=1.16, nod=5)
    chest, belly, hips, marks, papers = trunk_()
    parts = bind(chest, "Chest") + bind(belly, lambda p: {"Spine": 1}) + bind(hips, "Hips")
    for s, side in ((-1, "L"), (1, "R")):
        for objs, bone in zip(leg(s), ("Thigh", "Shin", "Foot")):
            parts += bind(objs, bone + side)
    worn, cord = helm()
    parts += bind(worn, "Head")
    joints, prints = {}, []
    for s, side in ((-1, "L"), (1, "R")):
        shoulder = shape.torso((s * 10.8, 55.6, -0.8))
        wrist = shoulder + V(-s * 1.5, -8.5, 17.5)
        elbow = reach(shoulder, wrist, 15.5, 14.5, (s * 0.9, -1, -0.3))
        way = (wrist - elbow).normalized()
        grip = V(0, 1, 0)
        parts += bind(fixed(pad(shoulder + V(0, 1.6, 0), s)), "Pad" + side) + bind(fixed(upper(shoulder, elbow)), "Arm" + side) + bind(fixed(fore(elbow, wrist)), "Fore" + side) + bind(fixed(fist(wrist, way, grip, s)), "Hand" + side)
        joints.update({"Pad" + side: ("Chest", shoulder, shoulder + V(0, 4, 0)), "Arm" + side: ("Chest", shoulder, elbow), "Fore" + side: ("Arm" + side, elbow, wrist), "Hand" + side: ("Fore" + side, wrist, wrist + way * 5)})
        print("FIST", side, tuple(round(q, 2) for q in way))
        c = shoulder + V(s * 7.6, 2.2, 0)
        says = lines(text("NO.", 26, 0.5), text("40000", 60, 0.5)) if s < 0 else lines(text("VALUED", 34, 0.5), text("CUSTOMER", 34, 0.5))
        prints.append(stamp(says, c + V(0, 0.4, 0), (0, 0, s), (0, 1, 0), 7.6 if s < 0 else 9.0, (0.62, 0.55, 0.4), 4, 0.25, on=RED))
    parts += bind(cord, "Chest")
    turn_ = rx(shape.lean)
    for _, mask, at, wide, colour, on in marks:
        prints.append(stamp(mask, shape.torso(at), V(-1, 0, 0), turn_ @ V(0, 1, 0), wide * shape.wide, colour, 1.2, 0.2, on=on))
    for p in papers:
        q = V(*p["centre"])
        p["centre"], p["width"] = np.array(shape.torso(q)), p["width"] * (shape.wide if q.y > 44 else shape.hips)
        prints.append(p)
    assemble("Customer", parts, shape, prints, stand=(0, 0), real=True, joints=joints)


def founder():
    """The firm's founder, at his desk, where he's been since his last day. He's got the other end of it."""
    from ritual import combed, face
    seat = [chamfer(hull([(x, y, z) for x, z in ((-12, -10), (12, -10), (-13, 9), (13, 9)) for y in (15, 21)], "leather"), 1.2), chamfer(hull([(x, y, z) for x, y in ((-12, 20), (12, 20), (-13, 44), (13, 44), (-9, 54), (9, 54)) for z in (-13.5, -9)], "leather"), 1.1)]
    seat += [disc((0, 3, 0), (0, 16, 0), [(0, 2.2), (13, 1.6)], "steel", 12)] + [hull([V(math.cos(a) * u - math.sin(a) * w, v, math.sin(a) * u + math.cos(a) * w) for u, v in ((0, 2.2), (0, 5), (13, 1.6), (13, 3.0)) for w in (-1.2, 1.2)], "steel", 0.2) for a in (math.tau * k / 5 for k in range(5))]
    for s in (-1, 1):
        seat += [box((s * 13.2, 28, -1), (3, 2.2, 17), "wood", edge=0.6), box((s * 13.2, 23, 4), (1.6, 9, 1.8), "steel", edge=0.3)]
    # A suit with not much left in it.
    body_ = Lump().add(egg((0, 33, -4), (7.4, 11, 4.6))).add(egg((0, 23.5, -1.5), (8, 4.6, 6)), 2)
    for s in (-1, 1):
        body_.add(cone((s * 3, 42, -4.5), (s * 8.4, 40.5, -4), 2.6, 2.6), 1.5).add(cone((s * 4, 23, 0), (s * 5, 23.6, 14), 3.0, 2.3), 1).add(cone((s * 5, 23.4, 14), (s * 5, 8, 15), 2.3, 1.7), 0.8)
    body_.add(cone((-8.4, 40.5, -4), (-12.5, 31, -3), 2.5, 2.0), 1).add(cone((-12.5, 31, -3), (-12.6, 30.2, 5), 2.0, 1.6), 0.8).add(cone((8.4, 40.5, -4), (12, 31.5, -1), 2.5, 2.0), 1).add(cone((12, 31.5, -1), (5.4, 28, 6), 2.0, 1.6), 0.8)
    suit = body_.mesh((-18, 6, -12), (18, 48, 20), 0.34, "tweed", 5200, grow=0.2, rough=0.18, seed=5)
    parts = seat + [suit]
    parts += [chamfer(hull([(x, y, z) for x, y, z in ((-2.6, 43.4, 0.2), (2.6, 43.4, 0.2), (0, 31, 0.9), (0, 31, 0.2), (-2.6, 43.4, -1.2), (2.6, 43.4, -1.2))], "shirt"), 0.1), hull([(0, 43, 0.5), (-1.1, 34.5, 1.3), (1.1, 34.5, 1.3), (0, 33, 1.3), (0, 40, 0)], "red", 0.05)]
    parts += [disc((0, 42.5, -3.4), (0, 45.8, -2.6), [(0, 3.2), (3, 2.7)], "shirt", 16)]
    # His head's gone over to one side, and dried.
    skin, head_ = face(wide=0.94, old=1.0, hair="hair_grey", seed=61)
    for o in skin + combed(head_, "hair_grey"):
        for slot in o.material_slots:
            if slot.material.name.split(".")[0] in ("living", "lip"):
                slot.material = material("rotskin")
            elif not slot.material.name.startswith("hair"):
                slot.material = material("black")  # his eyes went first
        parts.append(moved(o, by=(0, -14.8, -3.0), rot=rz(-15) @ rx(13), about=(0, 58, 0)))
    parts += limp_hand((-12.6, 30.4, 5), (0, -0.25, 1), (0.1, -1, 0), 0.5, 0.52, "rotskin") + limp_hand((5.4, 28, 6), (-0.7, -0.1, 0.7), (0, -1, 0), 0.8, 0.52, "rotskin")
    for s in (-1, 1):
        parts += [box((s * 5, 3.4, 17.5), (4.4, 4.2, 10.5), "patent", edge=1.2)]
    # The receiver's in his lap, and he's got a sash.
    bar_ = [V(*q) for q in ((-2.5, 28.6, 9.0), (-0.5, 29.8, 9.4), (4.0, 30.0, 10.4), (6.2, 28.8, 10.8))]
    parts += [panel(tube(bar_, [1.3, 0.9, 0.9, 1.3], "lead", exact=8), 50), cable([(6.4, 28.4, 10.8), (9, 26, 13), (10, 18, 15), (12, 6, 16), (16, 0.6, 16)], 0.3, "lead", 0.2, 6)]
    a = V(12.5, -17.5, 0).normalized()
    b = V(-a.y, a.x, 0)
    front_ = lambda q: V(q.x, q.y, -4 + 5.5 * math.sqrt(max(0.1, 1 - (q.x / 9.0) ** 2 - ((q.y - 33) / 14) ** 2)) + 0.5)
    rows = [[front_(V(-6.5, 42.6, 0) + a * (21.5 * t) + b * w) for t in np.linspace(0, 1, 30)] for w in (-1.3, 0, 1.3)]
    sash = rows[1]
    parts.append(panel(sewn(sheet(rows, "sheet"), 0.14, 700), 60))
    says = text("EMPLOYEE OF THE MONTH", 20, 0.46)
    # As somebody facing him reads it.
    marks = [stamp(says, sash[14] + V(0, 0, 0.4), a * -1, b, 18, (0.2, 0.01, 0.01), 5, 0.1, on="sheet")]
    whole = join(parts, "Chairman")
    bake([whole], os.path.join(MODELS, "Chairman"), 1024, 0.25, 4, marks, real=True)
    preview("Chairman", [whole], ((-0.35, 0.2, 1), (1, 0.3, 0.6)), 640)
    export([whole], "Chairman")


def hatch():
    """What he's been kneeling in front of: the counter you pay at, 230 across and 262 high, with an arch over it like a church
    window. The glass has gone; what's behind it hasn't. Its number board's left for the game to fill in."""
    parts = [b_(-112, 112, 0, 42, -8, 14, "wood", 1), b_(-118, 118, 42, 47, -10, 34, "wood", 1.6), b_(-114, 114, 0, 6, -8, 17, "wood", 1)]
    for k in range(5):
        parts += [b_(-105 + 43 * k, -67 + 43 * k, 11, 37, 13.4, 15.4, "wood", 1.4), b_(-101 + 43 * k, -71 + 43 * k, 15, 33, 15, 16.6, "wood", 1.2)]
    # The arch: straight up, then two curves that meet at a point.
    side = [V(100, 47, 0), V(100, 130, 0)] + [V(-100 + 200 * math.cos(a), 130 + 116 * math.sin(a), 0) for a in np.linspace(0.1, math.pi / 3, 9)]
    top = side[-1].y
    for s in (-1, 1):
        for a, b in zip(side, side[1:]):
            way = (b - a).normalized()
            out = V(way.y, -way.x, 0)
            for wide, deep, off in ((14, 9, 0), (6, 13, 2)):
                parts.append(chamfer(hull([V(s * q.x, q.y, z) for p in (a, b) for q in (p - out * (wide / 2 - off), p + out * (wide / 2 + off)) for z in (-deep, deep)], "wood"), 0.7))
    # Bars, and what's hung on them.
    for x in range(-84, 85, 14):
        high = next((lerp(a.y, b.y, (abs(x) - a.x) / (b.x - a.x)) for a, b in zip(side, side[1:]) if b.x <= abs(x) <= a.x and a.x != b.x), top)
        parts.append(rod((x, 66, 0), (x, high - 2, 0), 0.9, "brass", 8))
    parts += [rod((-98, y, 0), (98, y, 0), 1.2, "brass", 8) for y in (66, 112)]
    parts += [b_(-34, 34, 84, 104, 2, 3.4, "enamelled", 0.5), rod((-26, 104, 2.6), (0, 112, 1.6), 0.3, "rope", 6), rod((26, 104, 2.6), (0, 112, 1.6), 0.3, "rope", 6)]
    # The board.
    parts += [b_(-66, 66, top + 8, top + 50, -7, 7, "darksteel", 1.4), b_(-60, 60, top + 13, top + 33, 6.4, 7.6, "black", 0.4), b_(-60, 60, top + 36, top + 46, 6.6, 7.8, "enamelled", 0.4)]
    # On the counter: a bell nobody's ever rung, a spike of receipts, and candles.
    parts += [panel(turned((30, 47, 22), (30, 52.4, 22), [(0, 4.6), (0.8, 4.6), (1.2, 4.0), (3.4, 2.6), (4.2, 1.0), (5.4, 0.7)], "brass", 20), 40), rod((-34, 47, 22), (-34, 60, 22), 0.25, "steel", 6)]
    parts += [box((-34, 49 + 0.7 * k, 22), (7, 0.12, 4.4), "sheet", rot=ry(47 * k) @ rx(5 * math.sin(k)), edge=0) for k in range(12)]
    for x, z, tall in ((-92, 20, 15), (-82, 27, 9), (-72, 19, 12), (74, 25, 11), (84, 18, 17), (94, 26, 8), (52, 27, 6)):
        parts += [moved(o, scale=2.2, about=(x, 47, z)) for o in candle((x, 47, z), tall / 2.2)]
    says = [front(lines(text("POSITION", 34, 0.5), text("CLOSED", 34, 0.5)), (0, 94, 3.6), 46, (0.3, 0.012, 0.012), depth=2, worn=0.1), front(text("NOW SERVING", 30, 0.5), (0, top + 41, 8), 74, (0.05, 0.04, 0.05), depth=2, worn=0.1)]
    print("BOARD", top + 23)
    finish(parts, "Hatch", 1024, 0.6, 8, (-0.4, 0.2, 1), says, 0.7)


def vigil():
    """Candles, the way people leave them outside a shop that's shut."""
    rng, parts = random.Random(17), []
    for k in range(15):
        a, far = k * 2.4, 5.4 * math.sqrt(k)
        x, z = far * math.cos(a), far * math.sin(a) * 0.7
        parts += [moved(o, scale=2.0, about=(x, 0, z)) for o in candle((x, 0, z), rng.uniform(2.4, 8.5))]
        if k % 4 == 1:
            parts.append(box((x + 5, 0.15, z + 4), (5, 0.1, 13), "sheet", rot=ry(rng.uniform(0, 360)), edge=0))
    finish(parts, "Vigil", 512, 0.3, 4, (0.5, 0.4, 1), [], 0.4)


def base():
    """His telephone, without what he's got strapped to his head."""
    finish(telephone(0, 0, 0, 0, "lead")[:-1], "PhoneBase", 512, 0.6, 1.6, (0.5, 0.5, 1), [], 0.2)


ALL = {"customer": customer, "chairman": founder, "hatch": hatch, "vigil": vigil, "phone_base": base}
