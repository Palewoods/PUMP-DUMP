"""Who works in Morrow's Tower above the shop floor: the building's guards, the auditors, middle management, Human
Resources, the canteen's band, and the chairman's way out."""
import zombie as body
from characters import Shape, bind, fixed
from city import b_
from company import peaked
from crew import blob, crew, muzzle, stock
from flesh import *
from glyphs import lines, text
from props import CREAM, INK, WHITE, finish, front, left, right
from ritual import combed, face
from scenery import disc, rod as bar
from ship import cable
from tower import sunrise, telephone
from weapons import circle, trigger
from zombie import ease


# ---- what they carry ----

def compact():
    """A Model 12 submachine gun from 1959: 16 long folded, a plain tube with a grip at each end and the magazine between. This
    one has the building's visitor pass clipped round its barrel, expired."""
    parts = [turned((0, 0, -9.6), (0, 0, 7.2), [(0, 0.5), (0.15, 0.78), (13.8, 0.78), (13.9, 0.62), (15.4, 0.6), (15.6, 0.34), (16.8, 0.3)], "gunmetal", 22)]
    parts += [slab([(-7.9, -0.6, 0.2), (-6.1, -0.6, 0.2), (-7.2, -4.6, 0.4), (-8.8, -4.4, 0.4)], -0.52, 0.52, "moulded", 0.18), box((0, -0.95, -4.2), (0.95, 0.7, 6.6), "gunmetal", edge=0.14)]
    parts += [slab([(-3.4, -1.2, 0.1), (-1.9, -1.2, 0.1), (-1.8, -7.6, 0.15), (-3.3, -7.7, 0.15)], -0.4, 0.4, "blued", 0.1), slab([(1.0, -0.5, 0.2), (3.9, -0.5, 0.2), (3.7, -1.5, 0.3), (1.2, -1.5, 0.3)], -0.55, 0.55, "moulded", 0.2)]
    parts += [box((s * 0.42, -4.6 - 0.62 * k, -2.6), (0.06, 0.12, 1.1), "steel", edge=0) for s in (-1, 1) for k in range(4)]
    parts += [circle((0, -1.75, -5.0), 0.9, (0.2, 0.1), "gunmetal", 172, 376), trigger(-1.25, -4.9, 0.8), slab([(5.0, 0.6), (5.1, 1.3, 0.1), (5.6, 1.3, 0.1), (5.8, 0.6)], -0.12, 0.12, "gunmetal", 0.03)]
    parts += [panel(tube([(0.74, 0.2, -7.8), (1.3, -1.0, -8.6), (1.3, -1.0, 1.4)], [0.16] * 3, "gunmetal", exact=8), 60), panel(tube([(-0.7, 0.35, 0.4), (-1.3, 0.4, 0.4)], [0.2, 0.24], "steel", exact=8), 60)]
    parts += [box((-0.95, -0.35, 4.3), (0.08, 1.9, 2.6), "sheet", rot=rz(-10), edge=0.02), box((-1.0, 0.25, 4.3), (0.08, 0.5, 2.5), "red", rot=rz(-10), edge=0)]
    return parts + [muzzle(7.2, 0.32)], 7.4


def snub():
    """A Model 36 pocket revolver, 1950: five shots, a two inch barrel, small enough for a waistcoat. A red pencil's been
    whittled down to fit where a grip panel fell off."""
    parts = [slab([(-7.6, 0.55, 0.2), (-4.0, 0.62, 0.15), (-4.0, -0.75, 0.2), (-6.6, -0.8, 0.3), (-7.7, -0.3, 0.3)], -0.34, 0.34, "blued", 0.1), turned((0, 0.12, -4.0), (0, 0.12, -2.0), [(0, 0.36), (1.8, 0.32), (2.0, 0.28)], "blued", 16)]
    parts += [turned((0, 0, -6.2), (0, 0, -4.6), [(0, 0.62), (0.1, 0.7), (1.5, 0.7), (1.6, 0.62)], "blued", 20)] + [turned((0.6 * math.cos(a), 0.6 * math.sin(a), -5.6), (0.76 * math.cos(a), 0.76 * math.sin(a), -5.6), [(0, 0.16), (0.12, 0.2)], "black", 8) for a in (math.tau * k / 5 for k in range(5))]
    parts += [slab([(-8.0, -0.35, 0.2), (-6.7, -0.6, 0.2), (-7.9, -4.0, 0.4), (-9.5, -3.6, 0.4)], -0.5, 0.5, "wood", 0.18), box((0.55, -2.2, -8.1), (0.24, 3.0, 0.3), "red", rot=rx(22), edge=0.05)]
    parts += [slab([(-7.9, 0.3), (-7.4, 0.9, 0.1), (-7.9, 1.25, 0.1), (-8.3, 0.9, 0.1)], -0.14, 0.14, "blued", 0.03), circle((0, -1.3, -5.6), 0.8, (0.13, 0.08), "blued", 172, 376), trigger(-0.8, -5.5, 0.75), slab([(-2.6, 0.4), (-2.3, 0.72), (-2.1, 0.4)], -0.06, 0.06, "blued", 0.01)]
    return parts + [moved(muzzle(-2.0, 0.2), by=(0, 0.12, 0))], -1.9


def sporting():
    """A Model 700 of 1962, a gentleman's deer rifle: 42 long, off the wall of an office with no deer in it. The brass
    plate let into its butt says it was for ten years' service."""
    parts = stock(((-0.8, 9.6, 0.62, 0.55), (-0.9, 6, 0.8, 0.8), (-0.95, 1, 0.9, 0.95)))
    parts += [turned((0, 0, -5.2), (0, 0, 2.4), [(0, 0.55), (0.1, 0.68), (7.5, 0.68), (7.6, 0.6)], "blued", 18), turned((0, 0, 2.2), (0, 0, 25.4), [(0, 0.62), (2, 0.5), (12, 0.38), (23.1, 0.32)], "deepblue", 16)]
    parts += [slab([(-2.2, 0.62, 0.1), (0.8, 0.62, 0.1), (0.8, 0.1, 0.1), (-2.2, 0.1, 0.1)], 0.3, 0.72, "black", 0.02), panel(tube([(0.5, 0.1, -4.6), (1.4, -0.2, -4.8), (1.9, -0.9, -5.2)], [0.2, 0.16, 0.15], "steel", exact=8), 60), blob((2.0, -1.15, -5.3), 0.38, "steel", 12)]
    parts += [slab([(24.2, 0.25), (24.5, 0.95, 0.1), (24.9, 0.95, 0.1), (25.1, 0.25)], -0.08, 0.08, "blued", 0.02), slab([(4.6, 0.4), (4.7, 0.85), (5.2, 0.85), (5.3, 0.4)], -0.25, 0.25, "blued", 0.04), box((0.92, -2.7, -13.6), (0.08, 1.2, 2.2), "gilt", rot=rx(8), edge=0.03)]
    return parts + [muzzle(25.4, 0.36)], 25.6


def ledger():
    """The accounts, held open like a shield. The spine's the origin."""
    parts = [box((s * 4.7, 0, 0.9 - 0.12), (9.2, 13, 0.35), "leather", rot=ry(-s * 7), edge=0.1) for s in (-1, 1)] + [box((s * 4.4, 0, 0.35), (8.4, 12.2, 0.9), "sheet", rot=ry(-s * 7), edge=0.08) for s in (-1, 1)]
    parts += [box((s * 8.8, y, 1.3 + 0.35), (1.5, 1.5, 0.5), "brass", rot=ry(-s * 7), edge=0.1) for s in (-1, 1) for y in (-5.8, 5.8)]
    return parts + [panel(tube([V(0, -5, 0.6), V(0, -3, 0), V(0, 3, 0), V(0, 5, 0.6)], [0.55, 0.62, 0.62, 0.55], "leather", exact=8), 60), box((0, -8.2, 0.3), (0.7, 5, 0.08), "red", rot=rz(5), edge=0)]


def parted(skull):
    return combed(skull, "hair_dark")


def eyeshade(skull):
    """Green, for looking at figures under a bare bulb."""
    rows = [[V(math.sin(a) * (3.4 + d * 0.6), 66.6 - 0.32 * d - 0.35 * d * math.sin(a) ** 2, -0.5 + math.cos(a) * (4.35 + d)) for a in (lerp(-1.15, 1.15, k / 28) for k in range(29))] for d in (0, 0.8, 1.7, 2.5)]
    band = [V(math.sin(a) * 3.42, 66.75 + 0.25 * math.cos(a), -0.5 + math.cos(a) * 4.42) for a in (math.tau * k / 48 for k in range(49))]
    return bind([sewn(sheet(rows, "eyeshade"), 0.1, 700), panel(tube(band, [(0.1, 0.42)] * 49, "leather", exact=6), 60)], "Head")


# ---- Human Resources ----

def grown(parts, name, k, by, size=2048, wear=0.25):
    """Made a person's size, painted, and only then blown up, so skin's still skin."""
    obj = join(parts, name)
    bake([obj], os.path.join(MODELS, name), size, wear, 4, [], real=True)
    moved(obj, by=by, scale=k)
    preview(name, [obj], ((0.5, 0.15, 1), (-1, 0.35, 0.3), (0.3, 0.3, -1)), 640, 1.0)
    export([obj], name)


CLOTHS = ("suit", "tunic", "shirt", "slacks", "livery", "blazer", "tweed", "peacoat")


def patched(obj, cells, seed):
    """Sleeves and jackets of whoever was let go, in pieces. `cells`: which piece a point is in, as a number."""
    rng = random.Random(seed)
    pick = {}
    for n in range(-40, 41):
        pick[n] = rng.choice([c for c in CLOTHS if c != pick.get(n - 1)])
    for cloth in CLOTHS[1:]:
        paint(obj, cloth, lambda c, cloth=cloth: pick[max(-40, min(40, cells(c)))] == cloth)


def creases(obj, much=0.22, seed=3, freq=0.42):
    p = spots(obj)
    n = np.empty(len(obj.data.vertices) * 3, np.float32)
    obj.data.vertices.foreach_get("normal", n)
    n = n.reshape(-1, 3)
    n = np.stack([-n[:, 0], n[:, 2], -n[:, 1]], -1)
    put_back(obj, p + n * (much * (1 - 2 * np.abs(2 * fbm(p, freq, seed, 3) - 1)) - 0.1)[:, None])
    return obj


def stitches(points, off):
    """Big ones, in rope, back and forth over a line."""
    out = []
    for a, b in zip(points[::2], points[1::2]):
        mid, way = (a + b) / 2, (b - a)
        n = off(mid)
        side = way.cross(n).normalized() * 0.42
        out.append(panel(tube([mid - side - n * 0.12, mid - side * 0.6 + n * 0.14, mid + side * 0.6 + way * 0.3 + n * 0.14, mid + side + way * 0.3 - n * 0.12], [0.1] * 4, "rope", exact=6), 60))
    return out


def giant_limb(name, long, r0, r1, bare):
    """Along +z from its joint. `bare`: how much of the far end sticks out of its sleeve."""
    core = Lump().add(cone((0, 0, 0), (0, 0, long), r0, r1)).add(egg((0, 0.35, long * 0.3), (r0 * 1.05, r0 * 1.15, long * 0.28)), 1.0).add(egg((0, -r0 * 0.35, long * 0.42), (r0 * 0.8, r0 * 0.9, long * 0.2)), 0.8).add(egg((0, 0.25, long), r1 * 1.02), 0.8)
    lo, hi = (-4.5, -4.5, -4), (4.5, 4.5, long + 3.5)
    parts = []
    sleeve_ = creases(creases(core.mesh(lo, hi, 0.12, "suit", grow=0.3), 0.62, len(name), (0.3, 0.3, 0.75)), 0.2, len(name) + 1, (0.9, 0.9, 1.6))
    ends = [long * t for t in ((0.2, 0.46, 0.72) if not bare else (0.24, 0.5))]
    snip(sleeve_, lambda p: (long + 3 if not bare else long - bare) - p[:, 2] + 0.9 * (fbm(p, 0.9, 5, 2) - 0.5))
    patched(sleeve_, lambda c: sum(c.z + 0.7 * math.sin(math.atan2(c.y, c.x) + z) > z for z in ends), len(name) * 3)
    # Worn through at the elbow end, with somebody showing.
    snip(sleeve_, lambda p: np.linalg.norm((p - np.array((r0 * 0.7, r0 * 0.6, long * 0.62))) / np.array((1.2, 1.2, 2.0)), axis=1) - 0.9 + 1.4 * (fbm(p, 0.9, 15, 2) - 0.5))
    parts += [core.mesh((-4.5, -4.5, long * 0.45), (4.5, 4.5, long * 0.8), 0.16, "living", 5000, rough=0.05, seed=9), sewn(sleeve_, 0.14, 40000)]
    for z in ends:
        ring = []
        for k in range(26):
            a = math.tau * k / 26
            q = V(math.cos(a), math.sin(a), 0)
            far = np.linspace(6, 0.5, 200)
            zz = z - 0.7 * math.sin(a + z)
            r = far[np.argmax(core(np.array([[q.x * f, q.y * f, zz] for f in far], np.float32)) < 0.3)]
            ring.append(q * r + V(0, 0, zz))
        parts += stitches(ring, lambda m: V(m.x, m.y, 0).normalized())
    if bare:
        parts.append(core.mesh((-4, -4, long - bare - 1.5), hi, 0.12, "living", 7000, rough=0.05, seed=8))
        parts += [panel(tube([(x, r1 * 0.95, long - bare), (x * 0.8, r1 * 0.99, long - bare * 0.4), (x * 0.9, r1 * 1.02, long)], [0.1, 0.14, 0.1], "vein", exact=6), 60) for x in (-0.6, 0.3)]
    return parts


def giant_hand():
    """The right one, palm down, its wrist at the origin, reaching along +z. A thumb each side would have been too much."""
    h = Lump().add(cone((0, 1.0, -2.6), (0, 1.0, 0.4), 1.45, 1.3)).add(egg((0, 1.0, 2.2), (2.1, 0.85, 2.5)), 0.9).add(egg((-1.4, 0.75, 1.2), (0.95, 0.8, 1.7)), 0.5)
    nails, ink = [], []
    for i in range(4):
        u = i - 1.5
        long = (2.0, 2.3, 2.15, 1.6)[i]
        base = V(0.98 * u, 1.25 - 0.09 * u * u, 4.1 - 0.17 * u * u)
        way = V(0.17 * u, 0, 1).normalized()
        a, b, c = base + way * long + V(0, 0.42, 0), base + way * long * 1.68 + V(0, -0.22, 0), base + way * long * 2.12 + V(0, -0.78, 0)
        h.add(cone(base, a, 0.56, 0.47), 0.45).add(egg(base + V(0, 0.18, 0), 0.6), 0.4).add(cone(a, b, 0.46, 0.4), 0.16).add(egg(a, 0.54), 0.2).add(cone(b, c, 0.4, 0.34), 0.14).add(egg(b, 0.46), 0.2)
        h.add(cone(V(0.35 * u, 1.75, 0.6), base + V(0, 0.42, 0), 0.12, 0.16), 0.35)
        nails.append(moved(blob((0, 0, 0), (0.31, 0.1, 0.42), "nail", 14), rot=rx(48), by=c + V(0, 0.3, 0.06)))
    a, b, c = V(-1.9, 0.9, 1.6), V(-3.5, 0.85, 3.3), V(-3.9, 0.45, 5.0)
    h.add(cone(a, b, 0.72, 0.55), 0.5).add(cone(b, c, 0.52, 0.42), 0.16).add(egg(b, 0.62), 0.25)
    nails.append(moved(blob((0, 0, 0), (0.36, 0.1, 0.46), "nail", 14), rot=rx(20), by=c + V(0, 0.38, 0)))
    for u in (-0.7, 0.35, 1.2):
        h.cut(cone((u - 0.5, 1.95, 2.0 + u * 0.2), (u + 0.5, 1.92, 2.3), 0.05), 0.12)
    skin = h.mesh((-5.5, -1, -4), (5, 3.6, 10.5), 0.085, "living", 26000, rough=0.06, seed=4)
    # It's been on every form there is.
    ink = [panel(tube([(-0.5 + 0.35 * math.sin(k), 1.86, -0.6 - 0.16 * k), (0.6 + 0.2 * math.cos(k), 1.9, -0.6 - 0.16 * k)], [(0.02, 0.05)] * 2, "ink", exact=4), 40) for k in range(3)]
    return [skin, *nails, *ink]


def giant_body():
    chest = Lump().add(egg((0, 50.0, -0.6), (8.4, 8.2, 5.6))).add(egg((0, 42, 0.6), (8.0, 8.0, 6.2)), 2.4).add(egg((0, 33, 0), (8.6, 7.0, 6.0)), 2.0).add(cone((-7.6, 55.2, 0.3), (7.6, 55.2, 0.3), 3.1), 2.0).add(cone((0, 54, 0), (0, 61.5, 2.6), 3.6, 2.9), 1.6).add(egg((0, 55, -3.0), (5.2, 4.6, 3.6)), 1.6)
    lo, hi = (-13, 28, -9), (13, 64, 9)
    jacket = creases(chest.mesh(lo, hi, 0.2, "suit", grow=0.3), 0.34, 6)
    open_ = lambda p: np.where(p[:, 2] > 0, np.abs(p[:, 0]) - 2.7 * ease(43, 56, p[:, 1]) + 0.6 * ease(43, 41, p[:, 1]), 9)
    snip(jacket, lambda p: np.minimum(open_(p), 58.0 + 0.5 * np.abs(p[:, 0]) - p[:, 1]))
    cell = lambda c: int(math.floor((c.x + 1.6 * math.sin(c.y * 0.35) + 20) / 7.4)) + 5 * int(math.floor((c.y + 1.2 * math.sin(c.x * 0.6)) / 9.2)) - 22
    patched(jacket, cell, 77)
    shirt = creases(chest.mesh(lo, hi, 0.24, "shirt", 8000, grow=0.1), 0.16, 9)
    snip(shirt, lambda p: 58.6 - p[:, 1])
    skin = chest.mesh((-5, 55, -7), (5, 64, 8), 0.14, "living", 6000, rough=0.06, seed=2)
    parts = [sewn(jacket, 0.18, 22000), shirt, skin]
    far = np.linspace(11, 0, 260)
    def on(x, y, lift=0.45, back=False):
        inside = chest(np.stack([np.full(260, x), np.full(260, y), -far if back else far], 1).astype(np.float32)) < 0
        if not inside.any():
            return None  # past the side of it
        z = far[np.argmax(inside)]
        return V(x, y, (z + lift) * (-1 if back else 1))
    for back in (False, True):
        for x in (-7.2, -4.2, 4.4, 7.0) if not back else (-6.0, -1.0, 4.4):
            parts += stitches([q for y in np.arange(33, 54, 0.62) if (q := on(x + 0.5 * math.sin(y * 0.8), y, 0.42, back))], lambda m: V(m.x * 0.12, 0, 1 if m.z > 0 else -1).normalized())
        for y in (39.0, 46.4):
            parts += stitches([on(x, y + 0.4 * math.sin(x), 0.42, back) for x in np.arange(-6.6, 6.7, 0.62) if (back or abs(x) > 3.2) and on(x, y, 0.42, back) and abs(x) < 6.3], lambda m: V(m.x * 0.12, 0, 1 if m.z > 0 else -1).normalized())
    # Everybody's tie, still on.
    rng = random.Random(9)
    for k, mat in enumerate(("wool", "livery", "headscarf", "gilt", "blazer", "wool", "tweed")):
        x0, long = (k - 3) * 0.62, rng.uniform(9, 15)
        rows = []
        for j in range(12):
            t = j / 11
            q = on(x0 * (1 + 0.9 * t) + 0.3 * math.sin(4 * t + k), 58.0 - long * t, 0.55 + 0.12 * (k % 3))
            w = lerp(0.42, 0.95, t) * (1 if j < 11 else 0.1)
            rows.append([q + V(u * w, 0, 0.1 * (1 - abs(u))) for u in (-1, -0.5, 0, 0.5, 1)])
        parts += [sewn(sheet(rows, mat), 0.08, 300), blob(on(x0, 58.3, 0.6), (0.5, 0.46, 0.4), mat, 10)]
    # And one staff pass between the lot of them.
    card = on(-5.4, 48.5, 1.0)
    parts += [box(card, (2.6, 3.6, 0.16), "sheet", rot=rz(7), edge=0.05), box(card + V(0.1, 1.1, 0.12), (2.4, 0.9, 0.06), "red", rot=rz(7), edge=0)]
    return parts


def giant_head():
    skin, skull = face(wide=1.22, old=1.0, hair="hair_grey", seed=97)
    parts = [o for o in skin]
    for s in (-1, 1):
        parts += [blob((s * 1.28, 64.5, 2.42), 0.45, "glow_lamp", 16)]
    # Where it opens, for filing.
    far = np.linspace(8, 0, 300)
    def on(a, b, lift):
        d = np.array((math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)))
        at = np.array((0, 65.6, -0.4))
        r = far[np.argmax(skull((at + d * far[:, None]).astype(np.float32)) < 0)]
        return V(*(at + d * (r + lift)))
    out = lambda m: (m - V(0, 65.6, -0.4)).normalized()
    parts += stitches([on(a, 0.55 + 0.05 * math.sin(5 * a), 0.05) for a in np.arange(0, math.tau, 0.1)], out)
    parts += stitches([on(0.62 + 0.1 * math.sin(k), lerp(0.5, -0.75, k / 16), 0.05) for k in range(17)], out)
    return parts


def giant(name):
    if name == "GiantHand":
        grown(giant_hand(), name, 24, (0, 0, 0))
    elif name == "GiantBody":
        grown(giant_body(), name, 27, (0, -39.8 * 27, 0))
    elif name == "GiantHead":
        grown(giant_head(), name, 22, (0, -61.3 * 22, 0))
    elif name == "GiantUpper":
        grown(giant_limb(name, 19.6, 2.5, 2.05, 0), name, 24, (0, 0, 0))
    else:
        grown(giant_limb(name, 19.6, 2.0, 1.3, 5), name, 24, (0, 0, 0))


# ---- the band ----

def frame_of(y0, y1):
    """What's inside them, where it shows."""
    parts = [bar((0, y0, 0), (0, y1, 0), 2.6, "darksteel", 10)] + [ring_bar(y, 9, 7) for y in np.linspace(y0 + 6, y1 - 6, 4)]
    return parts + [cable([(x, y0, 4), (x * 1.8, (y0 + y1) / 2, 6), (x, y1, 3)], 0.6, m, 0.8, 6) for x, m in ((-3, "red"), (2, "yellow"), (4, "rubber"))]


def ring_bar(y, w, d):
    return cable([(math.sin(a) * w, y, math.cos(a) * d) for a in [math.tau * k / 16 for k in range(17)]], 0.8, "steel", 2, 6)


def fur(field, lo, hi, mat, tris, hole=None, seed=5):
    """Plush that's been shut in a cupboard since 1974. `hole`: where it's worn through."""
    obj = field.mesh(lo, hi, 0.62, mat)
    p = spots(obj)
    mid = p.mean(0)
    way = p - mid
    put_back(obj, p + way / np.linalg.norm(way, axis=1, keepdims=True) * (1.3 * (fbm(p, 0.16, seed, 3) - 0.5) + 0.5 * (fbm(p, 0.7, seed + 1, 2) - 0.5))[:, None])
    if hole:
        snip(obj, lambda q: hole(q) + 2.6 * (fbm(q, 0.5, seed + 2, 2) - 0.5))
    return sewn(obj, 0.7, tris)


def mascot(name, mat, belly, coat, arms, head, playing):
    """96 high. `arms`: each side's (elbow, hand). Everything else is on a steel frame that shows at the joints."""
    parts = frame_of(34, 72)
    trunk_ = Lump().add(egg((0, 50, 0), (19, 20, 15.5))).add(egg((0, 41, 2), (20, 14, 17)), 5).add(egg((0, 64, -1), (15, 9, 11)), 6)
    parts.append(fur(trunk_, (-26, 22, -22), (26, 78, 24), mat, 7000, lambda q: np.linalg.norm((q - np.array((9, 44, 17))) / np.array((6.5, 8, 9)), axis=1) * 6 - 6, 11))
    paint(parts[-1], belly, lambda c: c.z > 6 and abs(c.x) < 8.5 and c.y < 66)
    paint(parts[-1], coat, lambda c: 8.5 <= abs(c.x) and 34 < c.y < 68 or (c.z < 6 and 34 < c.y < 68))
    parts += [blob((-6.2, 62 - 8 * k, 14.6 + 2.0 * k - 0.4 * k * k), 1.3, "brass", 10) for k in range(3)]
    for s in (-1, 1):  # legs, and shoes for the stage
        parts += [bar((s * 9, 36, 0), (s * 10, 6, 0), 1.9, "steel", 9), blob((s * 9.6, 20, 0), 3.2, "darksteel", 12)]
        for a, b, r in (((s * 9, 36, 0), (s * 9.5, 24, 0), 7.2), ((s * 9.7, 17, 0), (s * 10, 7, 0), 5.6)):
            parts.append(fur(Lump().add(cone(a, b, r, r * 0.86)), (min(a[0], b[0]) - 9, b[1] - 9, -9), (max(a[0], b[0]) + 9, a[1] + 9, 9), mat, 1600, seed=int(20 + s * 3 + r)))
        shoe = Lump().add(egg((s * 10.5, 2.6, 5), (6.6, 4.6, 11.5))).add(egg((s * 10.2, 5, -1.5), (5.6, 5, 5.5)), 2)
        shoe.cut(lambda p: p[:, 1] - 0.0, 0.2)
        parts += [shoe.mesh((s * 10 - 9, -0.6, -9), (s * 10 + 9, 11, 19), 0.6, "patent", 1400)]
        shoulder, (elbow, hand) = V(s * 16, 63, 0), (V(*q) for q in arms[(s + 1) // 2])
        parts += [bar(shoulder, elbow, 1.7, "steel", 8), bar(elbow, hand, 1.5, "steel", 8), blob(elbow, 2.8, "darksteel", 12), blob(shoulder, 3.4, "darksteel", 12)]
        for a, b, r, m in ((shoulder.lerp(elbow, 0.08), shoulder.lerp(elbow, 0.78), 5.0, coat), (elbow.lerp(hand, 0.24), elbow.lerp(hand, 0.86), 4.2, mat)):
            lo = V(*(min(p, q) - 8 for p, q in zip(a, b)))
            parts.append(fur(Lump().add(cone(a, b, r, r * 0.9)), lo, V(*(max(p, q) + 8 for p, q in zip(a, b))), m, 1500, seed=int(31 + s + r)))
        fist = Lump().add(egg(hand, (4.8, 4.4, 4.8)))
        for k in range(3):
            fist.add(cone(hand + V(-s * 1.5, 2.8 - 2.6 * k, 3.0), hand + V(-s * 4.4, 2.4 - 2.6 * k, 4.2), 1.5, 1.2), 0.5)
        parts.append(fist.mesh(hand - V(9, 9, 9), hand + V(9, 9, 11), 0.6, mat, 1400))
        parts += [cable([shoulder + V(0, 3, -3), shoulder + V(s * 4, -3, -6), elbow + V(0, 2, -3)], 0.5, "rubber", 0.8, 6)]
    parts += [hull([(s * 7.5, 71 + y, 11 + z) for y in (-3.4, 3.4) for z in (0, 2.4)] + [(0, 71 + y, 11.4 + z) for y in (-1.2, 1.2) for z in (0, 2)], "red", 0.4) for s in (-1, 1)] + [blob((0, 71, 12.6), 1.8, "red", 10)]
    says, decals = playing()
    parts += head() + says
    finish(parts, name, 1024, 0.55, 8, (0.35, 0.12, 1), decals, 0.7)


def eyes(x, y, z, r, lid):
    """Lit from behind, and never both shut."""
    parts = []
    for s in (-1, 1):
        parts += [blob((s * x, y, z), r, "eyewhite", 16), blob((s * x * 0.98, y, z + r * 0.62), r * 0.52, "glow_lamp", 14), blob((s * x * 0.98, y, z + r * 1.0), r * 0.2, "black", 10)]
        half_ = turned((s * x, y, z), (s * x, y + r * 1.1, z), [(0, r * 1.13), (r * 0.6, r * 0.92), (r * 1.0, r * 0.45), (r * 1.1, 0.05)], lid, 16)
        parts.append(moved(half_, rot=rx(18 if s > 0 else 44), about=(s * x, y, z)))
    return parts


def walrus_head():
    h = Lump().add(egg((0, 84, 1), (13, 12.5, 12))).add(egg((0, 76, 2), (13.5, 9, 11)), 4)
    parts = [fur(h, (-17, 62, -15), (17, 100, 18), "curtain_walrus", 5000, seed=41)]
    for s in (-1, 1):
        parts += [fur(Lump().add(egg((s * 5.2, 78.5, 12.5), (6.4, 5.6, 5.6))), (s * 5 - 9, 70, 4), (s * 5 + 9, 87, 21), "curtain_cream", 1300, seed=43 + s), panel(tube([(s * 4.6, 75, 13), (s * 5.0, 68, 16), (s * 4.4, 60, 16.5), (s * 3.8, 56, 15.2)], [1.7, 1.6, 1.1, 0.3], "bone", exact=10), 60)]
        for k in range(9):
            a = -0.6 + 0.15 * k
            parts.append(bar((s * (5 + 0.4 * k), 79 - 0.5 * (k % 3), 17.4), (s * (11 + 0.7 * k), 77.5 + 5 * math.sin(a), 19 + 2 * math.cos(a)), 0.18, "black", 4))
    parts += [blob((0, 83.5, 14.4), (3.2, 2.2, 2.0), "patent", 14)] + eyes(5.6, 88, 9.2, 2.8, "curtain_walrus")
    # A straw boater that was somebody's.
    parts += [disc((0, 95.0, -1), (0, 100.0, -1), [(0, 13.5), (0.7, 13.6), (0.8, 8.6), (4.8, 8.4), (5, 0.2)], "stave", 26), disc((0, 95.9, -1), (0, 98.0, -1), [(0, 8.9), (2.0, 8.8)], "red", 26)]
    return parts


def tuba():
    at = V(-15, 52, 17)
    parts = [disc((at.x, 42, at.z), (at.x, 98, at.z), [(0, 2.6), (14, 3.4), (28, 5), (40, 8.6), (48, 13.5), (53, 18.5), (54, 19), (53, 17), (47, 12), (38, 7.4)], "brass", 26, (0, 0, 1))]
    parts += [cable([(at.x + 9 + 9 * math.cos(a), 48 + 11 * math.sin(a), at.z + d) for a in [math.tau * k / 14 + 1.3 for k in range(13)]], r, "brass", 0.4, 9) for d, r in ((0, 2.4), (3.6, 1.6))]
    parts += [disc((at.x + 6 + 3.6 * k, 42, at.z + 5), (at.x + 6 + 3.6 * k, 55, at.z + 5), [(0, 1.5), (10, 1.5), (10.4, 0.5), (12, 0.5), (12, 1.2), (12.8, 1.2)], "brass", 10, (0, 0, 1)) for k in range(3)]
    return parts, []


def pelican_head():
    h = Lump().add(egg((0, 85, 0), (9.4, 9.6, 10))).add(cone((0, 68, -1), (0, 82, -1), 6.5, 6.4), 4)
    parts = [fur(h, (-14, 58, -15), (14, 99, 14), "curtain_cream", 4200, seed=51)]
    # The top of the beak, and the bag it keeps its takings in.
    parts += [hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((4.6, 86.5, 7), (4.6, 83.2, 7), (3.6, 83.2, 24), (3.0, 81.6, 24), (2.4, 79.6, 40), (1.6, 78.0, 40))], "yellow", 0.6), panel(hull([(x, y, z) for x in (-1.4, 1.4) for y, z in ((79.6, 39), (74.6, 41.2), (76.6, 42.2), (79, 42))], "paint_red", 0.4), 60)]
    pouch = Lump().add(cone((0, 80, 9), (0, 78, 36), 4.2, 1.6)).add(egg((0, 75.5, 17), (4.8, 6.6, 9.5)), 3)
    parts += [fur(pouch, (-9, 62, 0), (9, 90, 44), "curtain_pouch", 2600, seed=53)]
    parts += [box((x, 68.2 + 0.4 * abs(x), 17 + 2.4 * x), (2.8, 5.8, 0.24), "sheet", rot=rz(14 * x) @ rx(12), edge=0) for x in (-1.1, 0.2, 1.4)]
    parts += [bar((x, 93, -3 - abs(x)), (x * 2.2, 101, -9 - abs(x)), 0.55, "curtain_cream", 6) for x in (-1.8, -0.6, 0.6, 1.8)]
    return parts + eyes(6.2, 87.6, 6.4, 2.7, "curtain_pouch")


def accordion():
    parts = []
    for s in (-1, 1):
        parts += [moved(o, rot=ry(-s * 15), about=(s * 14, 52, 20)) for o in (box((s * 14, 52, 20), (6.4, 21, 11), "paint_red", edge=0.9), box((s * 14, 52, 26), (4.6, 18, 0.8), "chrome", edge=0.2))]
    for k in range(11):
        x = -9.6 + 1.92 * k
        z = 20 + 2.0 * math.cos(x / 9.6 * 1.3)
        parts.append(box((x, 52, z), (1.0, 20 if k % 2 else 18, 10.6 if k % 2 else 8.8), "black" if k % 2 else "wool", rot=ry(-x * 1.3), edge=0.1))
    parts += [box((19.4 if k % 2 else 19.0, 60.5 - 1.55 * k, 24.6), (3.8, 1.3, 1.0), "enamel", rot=ry(-15), edge=0.15) for k in range(12)] + [blob((-17.6 - 0.7 * (k // 6), 60 - 3.0 * (k % 6), 23 + 1.9 * (k // 6)), 0.62, "enamel", 8) for k in range(12)]
    return parts, []


def ox_head():
    h = Lump().add(egg((0, 84, 2), (11.5, 11, 11.5))).add(egg((0, 77.5, 13), (8.6, 7.2, 8)), 5).add(cone((0, 68, -2), (0, 80, 0), 9.5, 9), 4)
    parts = [fur(h, (-17, 58, -15), (17, 99, 26), "curtain_ox", 5200, lambda q: np.linalg.norm((q - np.array((-9, 88, 8))) / np.array((4, 5, 6)), axis=1) * 4 - 4, 61)]
    parts += [bar((-6, 80, 2), (-7, 92, 5), 1.2, "steel", 8), ring_bar(84, 7, 7), fur(Lump().add(egg((0, 75.8, 18), (7.4, 5.4, 4.4))), (-11, 67, 10), (11, 84, 25), "curtain_cream", 1600, seed=63)]
    for s in (-1, 1):
        parts += [panel(tube([(s * 7, 92, 0), (s * 15, 95.5, 0.5), (s * 20.5, 101, 3), (s * 21.5, 108, 5)], [2.9, 2.5, 1.5, 0.2], "bone", exact=12), 60), blob((s * 2.8, 77.2, 22.2), (1.1, 0.8, 0.6), "black", 10), fur(Lump().add(egg((s * 15.5, 86, -1), (6, 2.6, 3.4), rz(-s * 16))), (s * 15.5 - 9, 79, -7), (s * 15.5 + 9, 93, 6), "curtain_ox", 700, seed=65 + s)]
    parts += [cable([(math.sin(a) * 3.0, 72.6 + 3.0 * math.cos(a), 22.8 - 0.6 * math.cos(a)) for a in [math.tau * k / 16 for k in range(17)]], 0.5, "brass", 1, 8)]
    return parts + eyes(5.4, 87.6, 10.2, 2.7, "curtain_ox")


def big_drum():
    parts = [disc((0, 48, 17), (0, 48, 33), [(0, 18.6), (0.2, 19.6), (15.8, 19.6), (16, 18.6)], "paint_red", 34), disc((0, 48, 32.6), (0, 48, 33.4), [(0, 18.4), (0.7, 18.2), (0.8, 0.2)], "enamel", 34), disc((0, 48, 31.4), (0, 48, 34.2), [(0, 19.6), (0.2, 20.4), (2.4, 20.4), (2.8, 19.4), (2.6, 18.2)], "brass", 34)]
    parts += [box((math.sin(a) * 20.2, 48 + math.cos(a) * 20.2, 25), (1.5, 1.5, 13), "chrome", rot=rz(-math.degrees(a)), edge=0.3) for a in (math.tau * k / 10 for k in range(10))]
    parts += [box((s * 13, 60, 12), (3, 22, 0.7), "leather", rot=rx(-24), edge=0.1) for s in (-1, 1)]
    for s in (-1, 1):
        parts += [bar((s * 27, 56, 17), (s * 21, 72, 32), 0.8, "wood", 8), blob((s * 20.4, 73.6, 33.4), 3.0, "kapok", 14)]
    return parts, [front(lines(text("THE", 16, 0.42), text("GOOD MORROWS", 30, 0.42), text("EST. 1961", 18, 0.42), gap=0.7), (0, 48, 33.4), 30, (0.4, 0.04, 0.03), depth=2, worn=0.1)]


# ---- the way out ----

def chopper():
    """A light helicopter of 1962, five seats and a door that's open. Nose at +z; its skids are 46 out and 78 down."""
    outer = Lump().add(egg((0, 0, 26), (31, 42, 66))).add(egg((0, 2, -24), (29, 38, 46)), 14).add(egg((0, 40, -22), (15, 17, 48)), 9).add(cone((0, 20, -40), (0, 34, -262), 19, 5.5), 10)
    outer.cut(lambda p: np.linalg.norm((p - np.array((0, 0, 22))) / np.array((28.5, 39.5, 63)), axis=1) * 30 - 30, 0.6)
    outer.cut(lambda p: np.maximum.reduce([12 - p[:, 0], np.abs(p[:, 1] + 3) - 33, np.abs(p[:, 2] - 14) - 25]), 1.2)
    shell_ = outer.mesh((-36, -48, -272), (36, 62, 96), 1.25, "paint_ochre", 30000)
    paint(shell_, "marbledark", lambda c: c.y < -14 + 0.10 * (c.z + 40) and c.z > -200)
    windows = lambda c: c.y > -10 and (c.z > 46 and c.y < 33 or -16 > c.z > -42 and abs(c.y - 9) < 13 and abs(c.x) > 15 or c.x < -12 and abs(c.z - 14) < 24 and abs(c.y - 9) < 15)
    paint(shell_, "glass", windows)
    parts = [shell_, b_(-27, 27, -36, -33.5, -34, 66, "darksteel", 0.4)]
    parts += [box((x, -24, z), (20, 5, 20), "leather", edge=1.6) for x in (-13, 13) for z in (-14, 40)] + [box((x, -8, z - 11), (20, 28, 5), "leather", rot=rx(-10), edge=1.6) for x in (-13, 13) for z in (-14, 40)]
    parts += [box((0, -12, 66), (34, 18, 8), "darksteel", rot=rx(-20), edge=0.8)] + [disc((x, -8 + 6 * (k % 2), 62.4), (x, -8 + 6 * (k % 2), 61.4), [(0, 2.2), (0.8, 2.1), (1, 0.4)], "enamel", 12) for k, x in enumerate((-12, -7, -2, 3, 8, 13))]
    parts += [cable([(28.5, -36, z), (30.2, 0, z), (26, 30, z)], 0.9, "rubber", 0.8, 6) for z in (-11, 39)]
    # The sliding door, back along its rail.
    parts += [panel(hull([(31 + o - 0.006 * (y - 2) ** 2, y, z) for o in (0, 1.6) for y in (-34, -16, 2, 18, 30) for z in (-62, -14)], "paint_ochre", 0.4), 60), box((33.2, 8, -38), (1.0, 22, 30), "glass", edge=0.6), bar((31, 31, -66), (29, 31, 40), 0.7, "steel", 6), box((33.8, -10, -20), (1.4, 1.6, 6), "chrome", edge=0.3)]
    for s in (-1, 1):
        parts += [cable([(s * 46, -78, -72), (s * 46, -78, 60), (s * 46, -76, 78), (s * 46, -66, 92)], 1.5, "darksteel", 0.35, 12)]
        parts += [cable([(s * 14, -36, z), (s * 32, -46, z), (s * 45, -70, z), (s * 46, -77, z)], 1.9, "darksteel", 0.4, 10) for z in (-34, 46)] + [box((s * 46, -78, z), (4.2, 4.2, 7), "steel", edge=0.5) for z in (-34, 46)]
        parts += [b_(*sorted((s * 28, s * 41)), -63, -61.4, -36, 48, "darksteel", 0.3)]
    parts += [disc((0, 54, 0), (0, 88, 0), [(0, 8), (3, 7), (4, 3.4), (30, 3.2), (34, 4.4)], "steel", 16), disc((-7, 48, -58), (-9, 50, -76), [(0, 5.6), (17, 5.0), (18, 4.2), (10, 3.8)], "rust", 14)]
    parts += [panel(hull([(x, y, z) for x in (-1.2, 1.2) for y, z in ((26, -240), (30, -270), (84, -292), (84, -274), (4, -276), (4, -262))], "paint_ochre", 0.4), 60), panel(hull([(s * u, y, z) for s in (-1, 1) for u, y, z in ((4, 30, -190), (4, 30, -168), (34, 30.6, -176), (34, 30.6, -192), (34, 29.6, -176), (4, 28, -190), (4, 28, -168))], "paint_ochre", 0.3), 60)]
    parts += [bar((3, 62, -262), (12, 62, -262), 1.8, "steel", 8), bar((0, 6, -266), (0, -8, -282), 0.9, "steel", 6), disc((0, -38, 74), (0, -43, 78), [(0, 5), (4, 5), (4.6, 4.2), (4, 3.9)], "darksteel", 16), disc((0, -40.6, 76), (0, -43, 78), [(0, 4.0), (1.4, 3.4), (1.8, 0.2)], "glow_lamp", 14), blob((0, 86, -283), 1.6, "glow_fire", 8)]
    says = lines(text("GOOD MORROW", 26, 0.44), text("FREIGHT", 26, 0.44), gap=0.5)
    finish(parts, "Chopper", 1024, 0.5, 10, (0.9, 0.12, 0.8), [right(says, (20, 27, -120), 62, CREAM, depth=16, worn=0.1), left(says, (-20, 27, -120), 62, CREAM, depth=16, worn=0.1)], 1)


def rotor():
    """Two blades, 400 across, drooping at the ends. The hub's the origin."""
    parts = [disc((0, -5, 0), (0, 7, 0), [(0, 4.4), (3, 5), (8, 5), (12, 2.4)], "steel", 16), box((0, 0, 0), (52, 4, 8), "darksteel", edge=0.8)]
    for s in (-1, 1):
        parts.append(panel(hull([(s * x, y - 0.00018 * x * x + h, z) for x in (20, 110, 200) for y, h, z in ((0, 0.9, 1), (0, -0.7, 1), (0, 0, 6.6), (0, 0, -6.6))], "darksteel", 0.2), 60))
        parts += [box((s * 192, -6.4, 0), (15, 2.2, 13.6), "yellow", edge=0.2), bar((s * 14, 4, 0), (s * 24, 0, 5), 0.8, "chrome", 6)]
    finish(parts, "Rotor", 512, 0.5, 6, (0.5, 0.6, 1), [], 1)


# ---- the chairman's bedroom ----

def pillow(x, y, z, turn=0, dent=0.0, mat="sheet"):
    """26 across, 17 deep. `dent`: how far somebody's head has sunk into it."""
    n = 20
    verts, faces = [], []
    for side in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = 2 * i / n - 1, 2 * j / n - 1
                high = 3.6 * ((1 - abs(u) ** 2.6) * (1 - abs(v) ** 2.6)) ** 0.5
                if side > 0:
                    high -= dent * math.exp(-((u / 0.42) ** 2 + (v / 0.5) ** 2))
                pinch = 1 - 0.06 * (1 - abs(u * v))
                verts.append(V(13 * u * pinch, 3.6 + side * high + 0.25 * math.sin(7 * u + 3 * v) * (1 - u * u) * (1 - v * v), 8.5 * v * pinch))
        o = (0 if side > 0 else 1) * (n + 1) ** 2
        faces += [(o + i * (n + 1) + j, o + i * (n + 1) + j + 1, o + (i + 1) * (n + 1) + j + 1, o + (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)]
    return moved(panel(make("pillow", verts, faces, mat), 60), (x, y, z), ry(turn))


def morrow_bed():
    """A bed for two, 84 across, 100 long and 68 high at the head, which is at -z. One side's been slept in. The other's
    been given to his briefcase, which has its own pillow and is tucked in."""
    parts = [b_(-39.5, 39.5, 8, 17, -46, 50, "wood", 1), b_(-40, 40, 16, 25, -45, 48, "sheet", 2)]
    parts += [hull([(x, y, z) for z in (-50, -46) for x, y in ((-44, 0), (44, 0), (44, 50), (32, 60), (12, 66), (-12, 66), (-32, 60), (-44, 50))], "wood", 1), hull([(x, y, z) for z in (50, 53.5) for x, y in ((-44, 0), (44, 0), (44, 28), (30, 33), (-30, 33), (-44, 28))], "wood", 1)]
    parts += [box((s * 28, 40, -45.6), (22, 26, 1), "wood", edge=0.8) for s in (-1, 1)] + sunrise(0, 40, -45.6, 14)
    parts += [disc((s * 43, y, z), (s * 43, y + 7, z), [(0, 2.2), (1, 3), (3, 1.6), (4.5, 3), (7, 0.6)], "brass", 16) for s in (-1, 1) for y, z in ((49, -48), (27, 51.7))]
    parts += [pillow(-20, 25, -34, 4, 2.6), pillow(20, 25, -34, -2)]
    # The case, on its back with its handle up on the pillow.
    parts += [box((20, 30.4, -13), (24, 7, 30), "leather", rot=rx(4), edge=1.4), box((20, 31.6, -13), (24.6, 0.8, 30.6), "darksteel", rot=rx(4), edge=0.3), cable([(14, 32, -28), (14, 32.6, -32), (26, 32.6, -32), (26, 32, -28)], 1.1, "leather", 0.4, 8)] + [box((x, 32.6, -28.4), (3, 2.4, 1), "brass", edge=0.3) for x in (12, 28)]

    def cover(x0, x1, z0, z1, lift, mat, seed, turned_back=0.0):
        """A blanket over whatever `lift` says is under it, falling down the sides."""
        nx, nz = 70, 56
        rows = []
        for j in range(nz + 1):
            z, row = lerp(z0, z1, j / nz), []
            for i in range(nx + 1):
                x = lerp(x0, x1, i / nx)
                over = max(0.0, abs(x) - 41)
                y = 26 + lift(x, z) if not over else 25.4 - over * 0.96
                out = min(abs(x), 41) + (1.4 + 0.9 * math.sin(z * 0.42 + seed) + 0.6 * math.sin(z * 0.93)) * min(1, over / 5)
                row.append(V(math.copysign(out, x), y, z + 0.4 * math.sin(x * 0.3)))
            rows.append(row)
        obj = sheet(rows, mat)
        p = spots(obj)
        p[:, 1] += (1.5 * (fbm(p, (0.09, 0.09, 0.05), seed, 4) - 0.5) + 0.7 * (1 - 2 * np.abs(2 * fbm(p, (0.14, 0.1, 0.07), seed + 4, 3) - 1))) * (np.abs(p[:, 0]) < 41)
        put_back(obj, p)
        return panel(thicken(obj, 0.8), 60)
    case = lambda x, z: 8.4 * (1 / (1 + math.exp((abs(x - 20) - 13.5) * 1.1))) * (1 / (1 + math.exp((z - 3) * 0.9)))
    slept = lambda x, z: 2.2 * math.exp(-((x + 14) / 5) ** 2) * (1 + math.sin(z * 0.1)) - 1.1 * math.exp(-((x + 23) / 9) ** 2)
    parts += [cover(-56, 56, -12, 48.5, lambda x, z: 0.8 + case(x, z) + slept(x, z), "velvet", 3), cover(-54, 54, -17, -8, lambda x, z: 2.0 + case(x, z) + slept(x, z), "sheet", 9)]
    finish(parts, "MorrowBed", 1024, 0.35, 8, (0.8, 0.7, 1), [], 0.9)


def nightstand():
    """32 across, 24 deep and 32 high, facing +z. The top drawer's a thing of its own (NightDrawer); there's a hole for it."""
    parts = [b_(-16, 16, 30, 32, -12, 13, "wood", 0.7), b_(-15, 15, 3, 5, -11, 11, "wood", 0.4), b_(-15, 15, 17, 18.4, -11, 11, "wood", 0.2), b_(-15, 15, 3, 31, -11.6, -10.4, "wood", 0.2)]
    parts += [b_(*sorted((s * 15, s * 13.6)), 3, 31, -11, 12, "stave", 0.4) for s in (-1, 1)] + [hull([(s * x, y, z) for x, y in ((15.4, 4), (12, 4), (14.6, 0), (13, 0)) for z in (e, e + 3)], "stave", 0.4) for s in (-1, 1) for e in (-11, 8.6)]
    parts += [b_(-13.2, 13.2, 5.4, 16.6, 10, 12.6, "wood", 0.6), b_(-11, 11, 7.4, 14.6, 12.2, 13.1, "wood", 0.5), disc((0, 11, 13), (0, 11, 15.6), [(0, 0.7), (1, 0.7), (1.6, 1.4), (2.6, 0.9)], "brass", 14)]
    parts += telephone(8.4, 32, -4, 14, "enamel")
    # An alarm clock with two bells, set for before anybody else's.
    parts += [disc((-8, 36.4, -1.8), (-8, 36.4, 1.8), [(0, 3.6), (0.4, 4), (3.2, 4), (3.6, 3.6), (3.4, 3.2)], "brass", 26), disc((-8, 36.4, 1.1), (-8, 36.4, 1.5), [(0, 3.3), (0.4, 3.3)], "clockface", 24), box((-8, 37.4, 1.7), (0.4, 2.4, 0.2), "ink", edge=0), box((-8.9, 36.0, 1.7), (2, 0.4, 0.2), "ink", rot=rz(25), edge=0)]
    parts += [disc((-8 + s * 2.4, 40.2, 0), (-8 + s * 3.1, 41.8, 0), [(0, 1.8), (0.7, 1.6), (1.7, 0.3)], "brass", 14) for s in (-1, 1)] + [bar((-8 + s * 2.4, 33.6, 0), (-8 + s * 3.4, 32, 0), 0.5, "brass", 6) for s in (-1, 1)]
    finish(parts, "Nightstand", 512, 0.4, 5, (0.6, 0.5, 1), [], 0.5)


def night_drawer():
    """The drawer: 27 across, 21 deep and 11 high, its front at z = 12.6 when it's shut, lined, and all but empty. A box of nine
    millimetre and a birthday card he sent himself."""
    parts = [b_(-13.2, 13.2, 19, 29.6, 10, 12.6, "wood", 0.6), b_(-11, 11, 21, 27.6, 12.2, 13.1, "wood", 0.5), disc((0, 24.3, 13), (0, 24.3, 15.6), [(0, 0.7), (1, 0.7), (1.6, 1.4), (2.6, 0.9)], "brass", 14)]
    parts += [b_(-12.6, 12.6, 19, 19.8, -9.6, 10.4, "wood", 0), b_(-11.8, 11.8, 19.7, 20.2, -8.8, 10, "velvet", 0), b_(-12.6, 12.6, 19, 28, -9.6, -8.6, "wood", 0.2)] + [b_(*sorted((s * 12.6, s * 11.7)), 19, 28, -9.6, 10.4, "stave", 0.2) for s in (-1, 1)]
    parts += [box((8.8, 21.3, -5.6), (4.6, 2.4, 5), "red", rot=ry(12), edge=0.15), box((-7.6, 20.5, -5.2), (6.4, 0.3, 5), "signwhite", rot=ry(-14), edge=0)]
    finish(parts, "NightDrawer", 512, 0.3, 3, (0.3, 1.2, 1), [], 0.4)


def bookcase():
    """What stands in front of the way in: the same shelves as the others, 120 across, 118 high and 14 deep, full of one book."""
    parts = [b_(-60, 60, 0, 6, -14, 0, "wood", 0.6), b_(-60, 60, 112, 118, -14, 1, "wood", 0.8), b_(-58, 58, 4, 114, -14, -12.6, "wood", 0)] + [b_(x - 1.6, x + 1.6, 4, 114, -13, 0, "stave", 0.4) for x in (-58.4, 0, 58.4)] + [b_(-58, 58, y, y + 1.8, -13, -0.6, "wood", 0.3) for y in (30, 57, 84)]
    rng = random.Random(19)
    for row, y in enumerate((6, 31.8, 58.8, 85.8)):
        for x0, x1 in ((-56.6, -1.8), (1.8, 56.6)):
            x = x0
            while x < x1 - 3:
                w, high = rng.choice((2.6, 3.2, 3.8)), rng.uniform(17, 21.5)
                if x + w > x1:
                    break
                if rng.random() < 0.05:
                    x += rng.uniform(2, 5)  # one's out
                    continue
                mat = rng.choice(("leather", "paint_green", "paint_red", "leather", "blazer"))
                deep = rng.uniform(-2.4, -1.4)
                parts += [b_(x + 0.05, x + w - 0.05, y, y + high, -11.5, deep, mat, 0.35), b_(x + 0.3, x + w - 0.3, y + high * 0.72, y + high * 0.78, deep - 0.2, deep + 0.15, "brass", 0), b_(x + 0.3, x + w - 0.3, y + high * 0.2, y + high * 0.23, deep - 0.2, deep + 0.15, "brass", 0)]
                x += w
    finish(parts, "Bookcase", 1024, 0.4, 6, (0.5, 0.25, 1), [], 0.8)


ALL = {
    "mbed": morrow_bed, "nightstand": nightstand, "nightdrawer": night_drawer, "bookcase": bookcase,
    "guard": lambda: crew("Guard", Shape(legs=1.03, torso=1.02, wide=1.08, lean=9, turn=14, nod=6, tilt=2), 0.4, "blazer", 31.5, compact, ((6.4, 45.6, 9.6), (-0.13, 0.03, 1)), dict(wide=1.12, old=0.5, hair="hair_brown", seed=61), (0.75, 1),
                          hat=peaked("capcloth", "blazer", "brass"), cloth="slacks", neck="shirt", fore=2.4),
    "auditor": lambda: crew("Auditor", Shape(legs=0.98, torso=0.97, wide=0.92, lean=11, turn=16, nod=9, tilt=-6), 0.5, "tweed", 30, snub, ((9.0, 47.0, 14.5), (-0.1, 0.02, 1)), dict(wide=0.9, old=0.85, hair="hair_grey", seed=67), (0.75, 1),
                            hat=eyeshade, cloth="slacks", neck="shirt", shield=(ledger, (-4.4, 45.0, 13.0))),
    "manager": lambda: crew("Manager", Shape(legs=0.99, torso=1.05, hips=1.06, wide=1.1, lean=8, turn=26, nod=5, tilt=10), 1.0, "suit", 31, sporting, None, dict(wide=1.18, old=0.7, hair="hair_dark", seed=71), (0.8, 1),
                            hat=parted, cloth="suit", neck="shirt"),
    **{n.lower(): lambda n=n: giant(n) for n in ("GiantBody", "GiantHead", "GiantUpper", "GiantFore", "GiantHand")},
    "walrus": lambda: mascot("Walrus", "curtain_walrus", "curtain_cream", "paint_green", (((-25, 50, 6), (-17, 50, 19)), ((22, 48, 8), (4, 49, 23))), walrus_head, tuba),
    "pelican": lambda: mascot("Pelican", "curtain_cream", "curtain_cream", "velvet", (((-25, 50, 3), (-19, 52, 19)), ((25, 50, 3), (21, 52, 19))), pelican_head, accordion),
    "ox": lambda: mascot("Ox", "curtain_ox", "curtain_cream", "paint_blue", (((-28, 54, 2), (-27, 56, 16)), ((28, 54, 2), (27, 56, 16))), ox_head, big_drum),
    "chopper": chopper, "rotor": rotor,
}
