"""Alex Thrasher, head of security: an ordinary man's head, moustache and all, on a body the firm bought him. It's a proper
one, machined and painted, and the most expensive thing in the building after the view. The company pass still goes round his neck."""
from characters import Shape, assemble, bind, fixed
from crew import blob
from flesh import *
from ritual import face
from scenery import disc, rod as bar
from ship import cable
from zombie import ease

ARMOUR, BARE, SOFT = "plating", "steel", "moulded"


def flat_to(at, way):
    """Everything on one side of a plane: `way` points out of it."""
    at, way = np.array(at, np.float32), np.array(V(*way).normalized(), np.float32)
    return lambda p: (p - at) @ way


def armour(shape, keeps, lo, hi, mat=ARMOUR, tris=2600, soft=0.4, voxel=0.15):
    """A cast plate: a swelling `shape`, cut to size by planes, with its edges rolled over."""
    def field(p):
        d = shape(p)
        for keep in keeps:
            e = keep(p)
            h = np.maximum(soft - np.abs(d - e), 0) / soft
            d = np.maximum(d, e) + h * h * soft / 4
        return d
    return Lump().add(field).mesh(lo, hi, voxel, mat, tris)


def bolt(at, way, r=0.4):
    at, way = V(*at), V(*way).normalized()
    return disc(at - way * 0.2, at + way * r * 0.8, [(0, r), (r * 0.7, r), (r * 0.8 + 0.2, r * 0.6)], "steel", 6)


def ram(a, b, r=0.62):
    """A hydraulic one: a cylinder, a polished rod, and an eye at each end."""
    a, b = V(*a), V(*b)
    mid, way = a.lerp(b, 0.58), (b - a).normalized()
    side = way.cross(V(0, 0.3, 1)).normalized()
    parts = [disc(a, mid, [(0, r * 0.8), (0.3, r), ((mid - a).length - 0.5, r), ((mid - a).length - 0.4, r * 1.2), ((mid - a).length, r * 1.2)], ARMOUR, 14), bar(mid, b, r * 0.5, "chrome", 12)]
    return parts + [disc(q - side * r, q + side * r, [(0, r * 0.95), (0.1, r * 1.05), (2 * r, r * 0.95)], BARE, 12) for q in (a, b)]


def trunk_():
    """What he is from the hips to the neck."""
    chest, belly, hips = [], [], []
    for s in (-1, 1):
        # Breast plates, that meet at a keel; and one under each arm.
        pec = lambda p, s=s: Lump().add(egg((s * 5.2, 52.6, 0.6), (8.0, 8.2, 8.6)))(p)
        inner = flat_to((s * 0.75, 0, 0), (-s, 0, 0))
        chest.append(armour(pec, [inner, flat_to((0, 48.4, 0), (s * 0.25, -1, 0)), flat_to((0, 57.2, 0), (0, 1, 0.12)), flat_to((0, 0, 0.3), (0, 0, -1)), flat_to((s * 3, 53.4, 7.2), (s * 0.3, 0.5, 1)), flat_to((s * 3, 53.4, 7.2), (s * 0.3, -0.28, 1)), flat_to((s * 9.4, 53, 4.0), (1.0 * s, 0.1, 0.75))], (-13, 44, -3), (13, 61, 9), soft=0.45))
        chest[-1]["breast"] = True
        chest.append(armour(egg((s * 7.6, 48.8, -0.8), (3.4, 6.0, 5.2)), [flat_to((0, 47.9, 0), (0, 1, 0)), flat_to((s * 5.4, 0, 0), (-s, 0, 0)), flat_to((0, 43.6, 0), (0, -1, 0)), flat_to((s * 9.6, 47, 0), (s, -0.45, 0)), flat_to((s * 7, 47, 3.6), (0.2 * s, -0.25, 1))], (-13, 41, -8), (13, 57, 7), tris=1600))
        back = egg((s * 5.0, 52.4, -2.2), (7.8, 8.4, 7.4))
        chest.append(armour(back, [inner, flat_to((0, 46.6, 0), (0, -1, 0)), flat_to((0, 58.6, 0), (0, 1, -0.1)), flat_to((0, 0, -1.2), (0, 0, 1)), flat_to((s * 4, 52, -7.4), (s * 0.12, -0.3, -1)), flat_to((s * 4, 55.5, -7.4), (s * 0.12, 0.45, -1)), flat_to((s * 9.6, 52, -4), (s, -0.1, -0.8))], (-13, 44, -10), (13, 61, 1)))
        # A cooling fan in each shoulder blade.
        at = V(s * 5.2, 53.4, -8.2)
        chest += [disc(at + V(0, 0, 0.9), at + V(0, 0, -0.5), [(0, 2.9), (1.1, 2.9), (1.4, 2.5), (1.15, 2.2), (0.6, 2.15)], BARE, 24), disc(at + V(0, 0, 0.5), at + V(0, 0, 0.2), [(0, 2.3), (0.3, 2.3)], "black", 20)]
        chest += [box(at + V(0, y, -0.45), (4.9 * math.sqrt(1 - (y / 2.7) ** 2), 0.3, 0.3), ARMOUR, edge=0.05) for y in (-1.6, -0.8, 0, 0.8, 1.6)]
        belly += ram((s * 4.6, 40.3, 2.4), (s * 5.6, 47.6, 2.9), 0.72)
        belly += ram((s * 4.4, 40.3, -3.0), (s * 5.2, 47.6, -3.6), 0.72)
        hips.append(armour(egg((s * 4.9, 37.2, -0.2), (4.3, 4.4, 5.4)), [flat_to((0, 40.2, 0), (0, 1, 0)), flat_to((0, 34.6, 0), (s * 0.6, -1, 0)), flat_to((s * 7.6, 37, 0), (s, 0.3, 0)), flat_to((s * 5, 37, 3.9), (s * 0.35, 0.2, 1))], (-11, 31, -7), (11, 43, 7), tris=1500))
    chest += [box((0, 52.6, 6.9), (1.5, 8.4, 1.5), BARE, edge=0.35), box((0, 52.6, -7.4), (2.0, 11.0, 1.6), BARE, edge=0.35)] + [bolt((0, y, 7.6), (0, 0, 1), 0.36) for y in (49.6, 52.6, 55.6)]
    chest += [disc((0, 45.5, -0.4), (0, 58.2, -0.6), [(0, 5.2), (2, 6.4), (11, 6.2), (12.7, 4.6)], SOFT, 28)]
    chest += [disc((0, 57.4, -0.8), (0, 60.0, -0.4), [(0, 6.2), (0.5, 6.4), (2.0, 5.4), (2.6, 4.9), (2.55, 4.3), (1.2, 4.0)], ARMOUR, 32)] + [bolt((5.6 * math.sin(a), 58.7, -0.7 + 5.6 * math.cos(a)), (math.sin(a), 1.2, math.cos(a)), 0.32) for a in (math.tau * (k + 0.5) / 12 for k in range(12))]
    # The wall socket's worth of flex he'd rather you didn't mention, wound on a drum in the small of his back.
    chest += [disc((-2.4, 47.2, -7.6), (2.4, 47.2, -7.6), [(0, 2.3), (0.4, 2.3), (0.5, 1.3), (4.3, 1.3), (4.4, 2.3), (4.8, 2.3)], BARE, 20)]
    chest += [disc((x - 0.24, 47.2, -7.6), (x + 0.24, 47.2, -7.6), [(0, 1.7), (0.24, 1.95), (0.48, 1.7)], "rubber", 18) for x in np.arange(-1.6, 1.7, 0.46)]
    # The waist: rubber, in pleats.
    pleats = [(0, 5.0)] + [(0.45 + 0.55 * k, 5.35 if k % 2 else 4.6) for k in range(12)] + [(7.0, 5.0)]
    waist = panel(lathe((0, 39.6, -0.4), (0, 46.6, -0.4), pleats, SOFT, exact=30), 60)
    for v in waist.data.vertices:
        v.co.x *= 1.12
    belly += [waist, cable([(-2.6, 40, 4.4), (-3.4, 43.5, 6.2), (-2.4, 47.6, 5.6)], 0.42, "rubber", 0.2, 9), cable([(2.4, 40, 4.4), (1.5, 43.2, 6.4), (2.6, 47.6, 5.6)], 0.34, "rubber", 0.2, 9)]
    hips += [armour(egg((0, 36.2, 0.4), (3.6, 5.4, 5.8)), [flat_to((0, 40.0, 0), (0, 1, 0)), flat_to((2.9, 36, 0), (1, -0.35, 0)), flat_to((-2.9, 36, 0), (-1, -0.35, 0))], (-5, 29, -7), (5, 42, 8), tris=1600), disc((0, 38.4, -0.3), (0, 40.6, -0.4), [(0, 6.6), (0.3, 7.0), (1.8, 7.0), (2.2, 6.4)], BARE, 32)]
    return chest, belly, hips


def leg(s):
    x = s * 4.75
    thigh = [disc((x - s * 1.4, 34.6, 0), (x + s * 3.9, 34.6, 0), [(0, 2.6), (3.9, 2.7), (4.0, 3.2), (4.9, 3.2), (5.3, 2.4)], BARE, 24), bolt((x + s * 3.8, 34.6, 0), (s, 0, 0), 0.9)]
    thigh += [disc((x, 35, 0), (x, 20, 0.6), [(0, 2.2), (15, 1.9)], SOFT, 18)]
    front_ = lambda at, r, lo, hi, z, tris=1700: armour(egg(at, r), [flat_to((0, hi, 0), (0, 1, 0.25)), flat_to((0, lo, 0), (0, -1, 0.3)), flat_to((0, 0, z), (0, 0, -1)), *(flat_to(V(*at) + V(k * r[0] * 0.3, 0.1 * r[1], r[2] * 0.74), (k * 0.62, w, 1)) for k in (-1, 1) for w in (0.16, -0.2)), *(flat_to(V(*at) + V(k * r[0] * 0.8, 0, 0), (k, 0.1, 0)) for k in (-1, 1))], (-12, lo - 3, -7), (12, hi + 3, 8), tris=tris)
    thigh += [front_((x + s * 0.3, 28.0, 0.7), (4.7, 10.0, 5.4), 22.6, 33.2, -1.0)] + ram((x + s * 0.4, 32.6, -2.8), (x, 19.4, -2.6), 0.8)
    shin = [disc((x - 2.9, 19, 0.6), (x + 2.9, 19, 0.6), [(0, 2.0), (0.3, 2.5), (5.5, 2.5), (5.8, 2.0)], BARE, 22), disc((x - 3.3, 19, 0.6), (x + 3.3, 19, 0.6), [(0, 0.9), (0.2, 1.2), (6.4, 1.2), (6.6, 0.9)], "steel", 6)]
    shin += [armour(egg((x, 19.6, 1.6), (3.4, 3.8, 4.4)), [flat_to((0, 0, 1.2), (0, 0, -1)), flat_to((x, 19.6, 4.7), (0, 0.4, 1)), flat_to((x, 19.6, 4.7), (0, -0.4, 1)), flat_to((x + 2.3, 19, 3), (1, 0, 0.35)), flat_to((x - 2.3, 19, 3), (-1, 0, 0.35)), flat_to((0, 22.3, 0), (0, 1, 0.1)), flat_to((0, 16.8, 0), (0, -1, 0.1))], (-9, 15, 0), (9, 24, 7), tris=900)]
    shin += [disc((x, 18.6, 0.4), (x, 3.6, -0.5), [(0, 1.7), (15, 1.5)], SOFT, 16), front_((x + s * 0.1, 10.8, 0.4), (4.1, 10.4, 4.7), 4.6, 16.2, -1.4)] + ram((x, 17.0, -2.5), (x, 4.4, -3.0), 0.72)
    # Boots, more or less: a toecap, an upper and a sole with a cleat in it.
    f = x + s * 0.3
    foot = [armour(egg((f, 1.4, 1.0), (4.6, 5.6, 9.0)), [flat_to((0, 1.0, 0), (0, -1, 0)), flat_to((0, 0, 4.2), (0, 0, 1)), flat_to((0, 0, -4.6), (0, 0.2, -1)), flat_to((f, 4.9, 1.5), (0, 1, 0.42)), flat_to((f + 3.1, 2, 0), (1, 0.35, 0)), flat_to((f - 3.1, 2, 0), (-1, 0.35, 0))], (-10, -0.5, -7), (10, 6.5, 10), tris=1500)]
    foot += [armour(egg((f, 1.0, 4.4), (4.2, 3.6, 5.0)), [flat_to((0, 1.0, 0), (0, -1, 0)), flat_to((0, 0, 4.5), (0, 0, -1)), flat_to((f, 2.9, 6.6), (0, 1, 0.5)), flat_to((f + 3.1, 1, 4), (1, 0.3, 0.12)), flat_to((f - 3.1, 1, 4), (-1, 0.3, 0.12)), flat_to((f, 1, 8.9), (0, 0, 1))], (-10, -0.5, 3), (10, 6.5, 11), BARE, 900)]
    foot += [box((f, 0.6, z), (6.0, 1.2, d), "rubber", edge=0.25) for z, d in ((-3.0, 3.4), (4.9, 7.0))] + [disc((x - 2.7, 3.6, -0.6), (x + 2.7, 3.6, -0.6), [(0, 1.4), (0.2, 1.7), (5.2, 1.7), (5.4, 1.4)], BARE, 18)]
    return thigh, shin, foot


def pauldron(at, s, lean):
    """Two lames and a cap, over a ball."""
    at, turn = V(*at), rz(-s * 12) @ rx(lean)
    parts = [blob(at, 3.6, BARE, 22)]
    for out, down, r in ((0.0, 0.7, 6.6), (0.5, -2.2, 6.1)):
        c = at + V(s * out, down - 0.5, 0)
        parts.append(armour(egg(c, (r, r * 0.98, r * 1.02), turn), [flat_to(c + V(0, -0.6, 0), (-s * 0.45, -1, 0)), flat_to(at + V(-s * 3.6, 0, 0), (-s, 0.2, 0)), flat_to(c + V(s * 2.6, 3.4, 0), (s * 0.55, 1, 0)), flat_to(c + V(s * 4.6, 0, 0), (s, 0.12, 0)), flat_to(c + V(s * 1.5, 1.4, 4.1), (s * 0.35, 0.3, 1)), flat_to(c + V(s * 1.5, 1.4, -4.1), (s * 0.35, 0.3, -1))], tuple(at + V(-8, -8, -8)), tuple(at + V(8, 8, 8)), tris=1700, soft=0.7))
    return parts + [bolt(at + V(s * 2.6, 3.65, z), (s * 0.55, 1, 0), 0.5) for z in (-2.2, 2.2)]


def upper(shoulder, elbow, s):
    way = (elbow - shoulder).normalized()
    side = V(0, 0, 1).cross(way).normalized()
    parts = [disc(shoulder, elbow, [(0, 2.4), ((elbow - shoulder).length, 2.1)], SOFT, 18)]
    parts += [disc(shoulder.lerp(elbow, 0.34), shoulder.lerp(elbow, 0.8), [(0, 2.9), (0.4, 3.3), (4.0, 3.2), (4.6, 2.7)], ARMOUR, 20)]
    return parts + ram(shoulder.lerp(elbow, 0.2) + V(0, 0, 2.8), elbow + V(0, 0, 2.3), 0.62) + [disc(elbow - side * 2.8, elbow + side * 2.8, [(0, 2.2), (0.3, 2.7), (5.3, 2.7), (5.6, 2.2)], BARE, 22), disc(elbow - side * 3.2, elbow + side * 3.2, [(0, 1.0), (0.2, 1.3), (6.2, 1.3), (6.4, 1.0)], "steel", 6)]


def gun_arm(elbow, tip):
    """An M134, 1963: six barrels and a motor, 30 long. They took his hand off to fit it. He says it was his idea."""
    way = (tip - elbow).normalized()
    side, up = frame(way)
    at = lambda x, y, z: elbow + side * x + up * y + way * z
    parts = [disc(at(0, 0, 0.6), at(0, 0, 11.6), [(0, 2.4), (0.8, 3.3), (6.6, 3.5), (7.0, 3.1), (9.8, 3.0), (10.2, 3.3), (11.0, 3.2)], ARMOUR, 28)]
    parts += [disc(at(0, 0, 11.4), at(0, 0, 13.4), [(0, 2.3), (0.3, 2.6), (1.7, 2.6), (2.0, 2.2)], BARE, 24)]
    for k in range(6):
        a = math.tau * k / 6
        x, y = 1.5 * math.cos(a), 1.5 * math.sin(a)
        parts += [disc(at(x, y, 13), at(x, y, 30), [(0, 0.55), (8, 0.52), (8.2, 0.46), (17, 0.44)], "blued", 12), disc(at(x, y, 29.9), at(x, y, 30.06), [(0, 0.3), (0.16, 0.3)], "black", 10)]
    parts += [disc(at(0, 0, z), at(0, 0, z + w), [(0, 1.9), (0.12, 2.2), (w - 0.12, 2.2), (w, 1.9)], BARE, 24) for z, w in ((18.4, 1.0), (27.0, 1.4))]
    # The motor on top, and the belt in from underneath.
    parts += [disc(at(0, 4.0, 1.8), at(0, 4.0, 8.4), [(0, 1.2), (0.3, 1.6), (6.2, 1.6), (6.6, 1.2)], BARE, 18)] + [disc(at(0, 4.0, z), at(0, 4.0, z + 0.3), [(0, 1.78), (0.3, 1.78)], ARMOUR, 18) for z in (3.4, 4.3, 5.2, 6.1)]
    feed = curve([(i, *p) for i, p in enumerate((at(-3.0, -0.6, 7.6), at(-5.4, -2.4, 6.0), at(-6.0, -4.6, 1.0), at(-5.0, -3.4, -5.0), at(-3.4, 1.2, -8.2)))], 0.075)
    parts += [box(V(*q[1:]), (0.75, 0.5, 3.0), "brass" if i % 2 else BARE, rot=(lambda w: Matrix((w.cross(way).normalized(), w, way)).transposed())((V(*feed[min(i + 1, len(feed) - 1)][1:]) - V(*feed[max(i - 1, 0)][1:])).normalized()), edge=0.1) for i, q in enumerate(feed)]
    parts += [box(at(3.35, 0.4, 5.0), (0.16, 1.7, 4.2), "gilt", rot=Matrix((side, up, way)).transposed(), edge=0.05)]
    return parts + [bolt(at(3.2 * math.cos(a), 3.2 * math.sin(a), 10.6), side * math.cos(a) + up * math.sin(a), 0.34) for a in (math.tau * k / 8 for k in range(8))]


def fist(elbow, wrist):
    """The other one he can still shake people's with."""
    way = (wrist - elbow).normalized()
    side, up = frame(way)
    at = lambda x, y, z: wrist + side * x + up * y + way * z
    turn = Matrix((side, up, way)).transposed()
    long = (wrist - elbow).length
    parts = [disc(elbow, wrist, [(0, 1.8), (long, 1.8)], SOFT, 16), disc(elbow + way * 1.6, wrist - way * 0.6, [(0, 2.6), (0.6, 3.3), (long * 0.45, 3.5), (long - 3.0, 2.9), (long - 2.2, 2.5)], ARMOUR, 26)]
    parts += [disc(at(0, 0, -0.9), at(0, 0, 0.6), [(0, 2.2), (0.3, 2.5), (1.2, 2.5), (1.5, 2.1)], BARE, 22)] + ram(at(0, -3.4, -8.5), at(0, -1.9, 0.6), 0.5)
    parts += [box(at(0, 0, 2.9), (5.4, 2.7, 5.0), ARMOUR, rot=turn, edge=0.7), box(at(0, 1.45, 3.1), (3.9, 0.5, 3.4), BARE, rot=turn, edge=0.2)]
    for k in range(4):  # half closed
        x = -2.05 + 1.37 * k
        joints = [(x, 0.35, 5.3), (x * 1.06, 0.1, 8.0 - 0.16 * (k - 1.4) ** 2), (x * 1.06, -2.0, 8.9 - 0.16 * (k - 1.4) ** 2), (x, -3.6, 7.7)]
        for i, (a, b) in enumerate(zip(joints, joints[1:])):
            a, b = at(*a), at(*b)
            f, r = (b - a).normalized(), 0.64 - 0.06 * i
            parts += [disc(a - side * 0.6, a + side * 0.6, [(0, 0.6), (0.1, 0.72), (1.1, 0.72), (1.2, 0.6)], BARE, 14), panel(tube([a.lerp(b, 0.16), a.lerp(b, 0.96)], [(r, r * 0.95), (r * 0.86, r * 0.8)], ARMOUR if i < 2 else BARE, up=side, exact=8), 30)]
    joints = [at(-2.6, -0.4, 1.7), at(-4.0, -1.5, 3.8), at(-2.9, -2.9, 5.7)]
    for a, b in zip(joints, joints[1:]):
        parts += [blob(a, 0.85, BARE, 12), panel(tube([a.lerp(b, 0.14), a.lerp(b, 0.97)], [0.78, 0.66], ARMOUR, exact=10), 40)]
    return parts


def bent(skull, mat, out, keep, thick=0.14, tris=3500):
    """Something fitted to his head, `out` from it, wherever `keep` is over 0."""
    return sewn(snip(Lump().add(lambda p: skull(p) - out).mesh((-4.4, 57, -5.8), (4.4, 71.5, 5.8), 0.09, mat), keep), thick, tris)


def head():
    skin, skull = face(wide=1.16, old=0.95, hair="hair_dark", seed=83)
    # What was left of him stops at the hairline and the ears.
    shell = lambda p: np.minimum(np.interp(p[:, 2], (-4, 0.4, 1.0, 2.0, 3.4), (57.5, 64.2, 66.4, 67.3, 67.7)) * -1 + p[:, 1], 9)
    parts = [bent(skull, ARMOUR, 0.22, lambda p: np.maximum(shell(p), np.minimum(0.1 - p[:, 2] - 0.7, p[:, 1] - 58.6)), 0.24, 5000)]
    for s in (-1, 1):
        parts += [disc((s * 2.7, 64.0, -0.7), (s * 3.75, 64.0, -0.7), [(0, 1.5), (0.7, 1.5), (0.9, 1.2), (0.95, 0.7), (0.7, 0.6)], BARE, 20), cable([(s * 2.6, 61.4, -2.6), (s * 3.6, 59.8, -3.4), (s * 3.4, 57.6, -3.6)], 0.38, "rubber", 0.25, 9)]
    # The moustache is his own, and so is the comb.
    o = Lump().add(lambda p: skull(p) - 0.02).mesh((-3, 60.4, 1.4), (3, 63.4, 5), 0.07, "hair_dark")
    line = lambda p: np.minimum.reduce([62.72 - 0.1 * np.abs(p[:, 0]) - 0.16 * p[:, 0] ** 2 - p[:, 1], p[:, 1] - 61.85 + 0.42 * np.abs(p[:, 0]), 1.75 - np.abs(p[:, 0]), p[:, 2] - 2.2])
    p = spots(o)
    way = p - np.array((0, 62.4, 0.6))
    put_back(o, p + way / np.linalg.norm(way, axis=1, keepdims=True) * ((0.06 + 0.4 * ease(0, 0.35, line(p))) + 0.06 * np.sin(p[:, 0] * 15 + 2 * np.sin(p[:, 1] * 4)))[:, None])
    return skin + bind(parts + [sewn(snip(o, line), 0.05, 2200)], "Head")


def lanyard(over):
    """HEAD OF SECURITY, and a photograph from before."""
    round_ = [V(4.9 * math.sin(a), 58.2 - 9.4 * max(0, math.cos(a)) ** 1.6, 8.5 * math.cos(a)) for a in (math.tau * k / 60 for k in range(61))]
    # Over whichever breast plate it's on that side, pulled straight across the gap between them.
    line = [laid([q + V(0, 0, 3)], over[q.x > 0], 0.3)[0] if q.z > 0 and q.y < 57.4 else q for q in round_]
    at = min(line, key=lambda q: q.y) + V(0, -2.7, 0.35)
    turn = rx(-8) @ rz(4)
    return [panel(tube(line, [(0.07, 0.42)] * 61, "red", exact=6), 60), box(at, (3.0, 4.2, 0.14), "sheet", rot=turn, edge=0.05), box(at + V(0, 1.6, 0.1), (3.0, 0.8, 0.06), "red", rot=turn, edge=0), box(at + V(-0.6, 0.1, 0.1), (1.4, 1.7, 0.05), "card", rot=turn, edge=0),
            blob(at + V(-0.6, 0.3, 0.12), (0.36, 0.45, 0.05), "living", 10), box(at + V(-0.6, 0.12, 0.17), (0.4, 0.12, 0.03), "ink", rot=turn, edge=0)] + [box(at + V(0.1, -1.2 - 0.38 * k, 0.1), (2.0 - 0.5 * k, 0.16, 0.05), "ink", rot=turn, edge=0) for k in range(2)] + [disc(at + V(0, 2.1, 0), at + V(0, 2.9, 0), [(0, 0.3), (0.8, 0.2)], "chrome", 8)]


def thrasher():
    shape = Shape(legs=1.04, torso=1.04, hips=1.28, wide=1.12, lean=11, turn=6, nod=7, tilt=0)
    chest, belly, hips = trunk_()
    pass_ = lanyard([o for o in chest if o.get("breast")])
    parts = bind(chest + pass_, "Chest") + bind(belly, lambda p: {"Spine": 1}) + bind(hips, "Hips")
    for s, side in ((-1, "L"), (1, "R")):
        for objs, bone in zip(leg(s), ("Thigh", "Shin", "Foot")):
            parts += bind(objs, bone + side)
    put = shape.torso
    r, l = put((12.2, 55.8, -0.6)), put((-12.2, 55.8, -0.6))
    elbow_r, elbow_l = r + V(3.2, -11.2, -3.2), l + V(-3.6, -10.6, -2.0)
    tip, wrist = elbow_r + V(-2.2, 1.4, 30.5), elbow_l + V(1.8, -1.6, 12.4)
    print("MUZZLE Thrasher", tuple(round(c, 1) for c in tip))
    arms = pauldron(r, 1, 11) + pauldron(l, -1, 11) + upper(r, elbow_r, 1) + upper(l, elbow_l, -1) + gun_arm(elbow_r, tip) + fist(elbow_l, wrist)
    parts += bind(fixed(arms), "Chest") + head()
    assemble("Thrasher", parts, shape, [], (0.6, 7), real=True)


ALL = {"thrasher": thrasher}
