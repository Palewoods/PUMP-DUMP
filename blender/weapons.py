"""The first-person weapons, each held in the dead man's hands. Moving pieces are separate objects whose
names the game looks for (Barrels, Cylinder, Drum...), turning about the points it expects.

Each has one thing on it that came off a person: a tooth for a front sight, a finger among the shells, a
spine for a foregrip, a skull for a warhead, a thigh bone for a handle. The left hand is always the one
that's been sewn on."""
from lib import *
from remains import blob, bone, skull

HINGE = (0, -1, 0.6)
CYLINDER = (0, 0.1, 0.8)
DRUM = (0, -3.6, 2)
BOLT = (0, 1.65, 2)
ROCKET = (0, 1.5, -5)
SEWN = dict(sewn="rotskin_b")


def circle(centre, radius, thick, mat, start=0, end=360, steps=20, sides=8):
    """A bent bar, side on: trigger guards and rings."""
    x, y, z = centre
    pts = [(x, y + math.sin(t) * radius, z + math.cos(t) * radius) for t in (math.radians(lerp(start, end, k / steps)) for k in range(steps + 1))]
    return panel(tube(pts, [thick] * len(pts), mat, up=(1, 0, 0), exact=sides), 60)


def screw(at, side, r=0.2, mat="gilt"):
    x, y, z = at
    return [turned((x, y, z), (x + side * r * 0.5, y, z), [(0, r), (r * 0.3, r * 0.95), (r * 0.5, r * 0.6)], mat, 12), box((x + side * r * 0.5, y, z), (r * 0.12, r * 0.25, r * 1.1), "black", rot=rx(30), edge=0)]


def trigger(y, z, long=1.0, mat="chrome"):
    return panel(tube([(0, y, z), (0, y - 0.5 * long, z), (0, y - 0.85 * long, z + 0.12), (0, y - 1.1 * long, z + 0.4)], [(0.2, 0.2), (0.18, 0.16), (0.16, 0.12), (0.12, 0.08)], mat, exact=8, up=(1, 0, 0)), 60)


def hammer(x, y, z, k=1.0, mat="blued"):
    """A spur hammer: a thick root and a curled tail for the thumb, worn bright."""
    p = lambda a, b, r=0.0: (z + a * k, y + b * k, r * k)
    return [slab([p(0.5, -0.4, 0.1), p(0.75, 0.9, 0.2), p(0.35, 1.5, 0.15), p(-0.3, 1.35, 0.3), p(-0.9, 1.75, 0.3), p(-1.45, 1.8, 0.1), p(-1.4, 1.45, 0.1), p(-0.8, 1.05, 0.5), p(-0.35, 0.4, 0.3), p(-0.5, -0.4, 0.1)], x - 0.3 * k, x + 0.3 * k, mat, 0.1 * k),
            chamfer(box((x, y + 1.66 * k, z - 1.2 * k), (0.86 * k, 0.24 * k, 0.6 * k), "chrome", rot=rx(-6), edge=0), 0.07 * k)]


def seams(body, *cuts):
    """Panel lines: thin grooves, each (middle, size), sunk into a finished body."""
    for at, size in cuts:
        cut(body, box(at, size, "black", edge=0))
    return panel(body, 40)


def wrapped(centre, r, a0, a1, z0, z1, mat, thick=0.14):
    """A plate bent round a pipe, from angle a0 to a1 (degrees)."""
    x, y = centre
    ring = lambda t: [(x + math.cos(t) * q, y + math.sin(t) * q, z) for q, z in ((r, z0), (r + thick, z0 + 0.08), (r + thick, z1 - 0.08), (r, z1))]
    return panel(loft([ring(math.radians(lerp(a0, a1, k / 10))) for k in range(11)], mat, 0), 40)


def shell(at, long=2.9, r=0.58):
    """Pointing down z: red paper, crimped at the end, on a brass base."""
    x, y, z = at
    return [turned((x, y, z), (x, y, z + long), [(0, r * 0.98), (long - 0.35, r * 0.98), (long - 0.1, r * 0.88), (long, r * 0.6), (long - 0.12, r * 0.2)], "red", 16), turned((x, y, z - 0.35), (x, y, z + 0.75), [(0, r * 1.22), (0.16, r * 1.22), (0.2, r * 1.04), (1.1, r * 1.04)], "gilt", 16),
            turned((x, y, z - 0.4), (x, y, z - 0.3), [(0, r * 0.35), (0.1, r * 0.35)], "chrome", 10)]


def finish(pieces, name, size=1024, views=None, at=(7.5, -8, 14), scale=1.0, decals=()):
    """Bake, preview, export. `pieces`: {object name: object}."""
    objs = list(pieces.values())
    for i, o in enumerate(objs):  # apart, or the pieces that swap places cast shade on each other
        o.location.x += 300 * i
    bake(objs, os.path.join(MODELS, name), size, 0.07, 0.8, list(decals), 0.16, dusty=False)
    for i, o in enumerate(objs):
        o.location.x -= 300 * i
    preview(name, objs, views or (("eye", at, scale), (1.3, 0.8, -1.3, 0.5), (-1.5, 0.5, 0.6, 0.55)), 640)
    if name in ("RocketShot", "Bits"):  # these fly about the world; the rest become sprites
        export(objs, name)
    save_blend(name)


def pistol_hand(centre, name, wrist, elbow, index, axis=(0, -0.92, -0.38), size=(1.15, 0.9)):
    return Hand(centre, axis, (0.35, 0.25, -1), (1, 0, 0), size, wrist, elbow, sweep=(235, 250, 250, 240), start=62,
                index=index, thumb=(-55, -165), thumb_rise=1.6).build(name)


# ---- revolver ----

def revolver():
    frame_ = slab([(-2.7, 0.2, 0.3), (-2.75, 1.3, 0.5), (-1.7, 2.12, 0.6), (2.5, 2.12, 0.3), (3.3, 1.5, 0.3), (3.3, -1.4, 0.4), (2.2, -1.95, 0.4), (-0.2, -1.95, 0.3), (-1.4, -1.7, 0.4), (-2.6, -1.9, 0.5), (-3.3, -0.9, 0.5)], -0.82, 0.82, "blued", 0.14)
    cut(frame_, box((0, 0.1, 0.8), (4, 3.5, 2.8), "blued", edge=0))
    panel(frame_, 40)
    parts = [frame_, turned((0, 0.1, -2.0), (0, 0.1, -0.66), [(0, 0.9), (0.35, 1.5), (0.9, 1.72), (1.3, 1.72)], "blued", 24)]
    cut(parts[-1], box((3, 0.1, -1.3), (4.3, 5, 3), "blued", edge=0))
    panel(parts[-1], 40)
    # A heavy barrel, eight flats to it, that swells at the muzzle.
    parts += [turned((0, 0.72, 3.0), (0, 0.72, 13.2), [(0, 1.0), (0.3, 1.02), (0.5, 0.9), (8.7, 0.78), (8.9, 0.98), (9.9, 1.04), (10.15, 0.92), (10.2, 0.52), (9, 0.45)], "blued", 8, 30), cyl((0, 0.72, 13.0), (0, 0.72, 13.02), 0.48, "black", 12)]
    parts += [turned((0, 0.72, z), (0, 0.72, z + 0.42), [(0, 0.9), (0.02, 1.02), (0.4, 1.02), (0.42, 0.9)], "gilt", 16) for z in (3.7, 11.3)]
    parts += [slab([(2.6, 1.55), (11.6, 1.5), (11.6, 1.78), (2.6, 2.12)], -0.24, 0.24, "blued", 0.06)]
    parts += [turned((0, -0.5, 3.0), (0, -0.42, 9.6), [(0, 0.5), (4.6, 0.46), (4.7, 0.3), (5.4, 0.3), (5.45, 0.46), (6.3, 0.46), (6.5, 0.3)], "blued", 14)]
    # The front sight is an eye tooth, root down in its brass collar.
    parts += [panel(tube([(0, 1.6, 12.5), (0, 2.1, 12.5), (0, 2.55, 12.42), (0, 3.15, 12.2)], [(0.3, 0.42), (0.34, 0.46), (0.28, 0.36), (0.05, 0.06)], "enamel", exact=10), 60), turned((0, 1.6, 12.5), (0, 1.95, 12.5), [(0, 0.5), (0.3, 0.46), (0.35, 0.36)], "gilt", 12)]
    parts += hammer(0, 1.0, -2.0, 1.15)
    parts += [slab([(-1.6, 1.9), (-1.2, 2.5, 0.1), (-0.8, 2.5, 0.1), (-0.5, 1.9)], x - 0.16, x + 0.16, "blued", 0.05) for x in (-0.36, 0.36)]
    parts += [circle((0, -2.05, -0.75), 1.25, (0.26, 0.15), "gilt", 172, 372), trigger(-1.7, -0.7, 1.05)]
    for x in (-1, 1):
        for y, z in ((-1.2, -2.3), (-1.6, 2.75), (1.5, 2.85)):
            parts += screw((x * 0.8, y, z), x, 0.21)
    # The grip: yellowed bone with a flared butt, brass down the back and under it.
    keys = [(0, -1.0, -2.65, 0.72, 0.85), (0, -2.0, -3.05, 0.92, 0.9), (0, -3.3, -3.65, 0.86, 0.95), (0, -4.6, -4.35, 0.98, 1.15), (0, -5.7, -5.15, 1.15, 1.6)]
    parts += [rod(keys, "bone", 14), rod([(0, y - 0.02, z - 0.16, 0.3, d * 1.02) for _, y, z, _, d in keys], "gilt", 12)]
    parts += [panel(tube([(0, -5.55, -5.05), (0, -5.85, -5.25), (0, -6.05, -5.4)], [(1.2, 1.66), (1.24, 1.7), (1.0, 1.4)], "gilt", up=(0, 0, 1), exact=14), 50)]
    for x in (-1, 1):
        parts += screw((x * 0.84, -2.7, -3.35), x, 0.26)
    parts += pistol_hand((0, -2.85, -3.5), "revolver hand", (1.0, -3.4, -7.4), (4.5, -10.5, -19),
                         [(1.25, -1.45, -3.2), (1.4, -1.35, -2.1), (1.1, -1.6, -1.0), (0.35, -2.0, -0.55)])
    # The cylinder: fluted, a notch behind each flute, six brass rims at the back.
    drum = turned((0, 0.1, -0.52), (0, 0.1, 2.12), [(0, 1.42), (0.1, 1.64), (2.4, 1.64), (2.64, 1.4)], "blued", 36)
    for k in range(6):
        t = math.radians(60 * k + 30)
        c, s = math.cos(t), math.sin(t)
        cut(drum, cyl((c * 1.86, 0.1 + s * 1.86, 0.7), (c * 1.68, 0.1 + s * 1.68, 2.9), 0.42, "blued", 10))
        cut(drum, box((c * 1.66, 0.1 + s * 1.66, -0.05), (0.3, 0.2, 0.4), "blued", rot=rz(math.degrees(t)), edge=0))
    panel(drum, 34)
    rounds = [drum, turned((0, 0.1, -0.7), (0, 0.1, 3.0), [(0, 0.26), (3.7, 0.22)], "chrome", 10)]
    for k in range(6):
        t = math.radians(60 * k)
        x, y = math.cos(t) * 0.98, 0.1 + math.sin(t) * 0.98
        rounds += [turned((x, y, -0.66), (x, y, -0.42), [(0, 0.38), (0.05, 0.42), (0.24, 0.42)], "gilt", 14), cyl((x, y, -0.68), (x, y, -0.64), 0.14, "black", 8), cyl((x, y, 1.9), (x, y, 2.14), 0.28, "black", 12)]
    # The left hand comes in with a speedloader while the cylinder's out.
    loader = [turned((0, 0.1, -3.0), (0, 0.1, -2.35), [(0, 1.0), (0.12, 1.24), (0.5, 1.24), (0.65, 1.1)], "blued", 20), turned((0, 0.1, -4.0), (0, 0.1, -3.0), [(0, 0.42), (0.1, 0.52), (0.6, 0.5), (0.8, 0.32), (1, 0.32)], "gilt", 14)]
    for k in range(6):
        t = math.radians(60 * k)
        x, y = math.cos(t) * 0.98, 0.1 + math.sin(t) * 0.98
        loader += [turned((x, y, -2.4), (x, y, -0.4), [(0, 0.33), (1.35, 0.33), (1.4, 0.28), (1.75, 0.24), (2.0, 0.08)], "gilt", 12)]
    loader += Hand((0, 0.1, -3.3), (1, 0, 0), (0, -0.55, -1), (0, 1, 0.2), (0.9, 0.95), (-3.4, -3.2, -8.5), (-9, -10, -19), sweep=(110, 120, 120, 110),
                   start=30, thumb=(-40, -95), thumb_rise=0.6).build("loading hand", **SEWN)
    finish({"Frame": join(parts, "Frame"), "Cylinder": join(rounds, "Cylinder", CYLINDER), "Loader": join(loader, "Loader", CYLINDER)}, "Revolver")


# ---- shotgun ----

def shotgun(quad=False):
    xs = (-2.7, -0.9, 0.9, 2.7) if quad else (-0.98, 0.98)
    w = 3.55 if quad else 1.95
    barrels = []
    for x in xs:
        barrels += [turned((x, 0, 0), (x, 0, 21), [(0, 0.62), (0, 1.0), (2.2, 0.98), (5, 0.9), (19.6, 0.86), (19.7, 1.0), (20.8, 1.02), (21, 0.92), (21, 0.62), (17, 0.6)], "blued", 24), cyl((x, 0, 0.01), (x, 0, -0.03), 0.62, "black", 16), cyl((x, 0, 18), (x, 0, 18.02), 0.61, "black", 16)]
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2
        barrels += [slab([(0, 0.95), (20.6, 0.86), (20.6, 0.4), (0, 0.4)], m - 0.26, m + 0.26, "blued", 0.06), box((m, -0.55, 10), (0.55, 0.45, 20), "blued", edge=0)]
    barrels += [blob((0, 1.05, 20.3), 0.26, "gilt", 12)]
    # Two bands of fence wire hold the barrels, twisted off on the left where you can see it.
    for z in (15.0, 15.5, 3.1) if quad else (14.9, 15.35):
        oval = [(xs[-1] + math.cos(t) * 0.98 if math.cos(t) > 0 else xs[0] + math.cos(t) * 0.98, math.sin(t) * 0.98, z + 0.12 * math.sin(t * 2)) for t in (math.tau * k / 24 for k in range(25))]
        barrels.append(panel(tube(oval, 0.13, "chrome", up=(0, 0, 1), exact=6), 80))
    barrels.append(panel(tube([(xs[0] - 0.95, 0.1, 15.1), (xs[0] - 1.35, 0.5, 15.0), (xs[0] - 1.3, 0.95, 14.7), (xs[0] - 1.6, 1.25, 14.7)], 0.13, "chrome", exact=6), 80))
    # Walnut, swelling under the hand, with a steel nose.
    fore = loft([[(x * w * 0.86 * wide, -0.35 - y * deep, z) for x, y in ((-1, 0), (-1.06, 0.35), (-0.92, 0.72), (-0.55, 0.96), (0, 1.02), (0.55, 0.96), (0.92, 0.72), (1.06, 0.35), (1, 0), (0, -0.1))] for z, wide, deep in curve(((0.9, 0.86, 0.9), (2.2, 0.94, 1.5), (5.5, 1.04, 1.85), (9, 1.02, 1.75), (12, 0.9, 1.35), (14, 0.82, 1.0)), 0.8)], "wood", 0)
    barrels += [panel(fore, 50), slab([(13.7, -0.4), (14.6, -0.45, 0.2), (14.4, -1.3, 0.3), (13.7, -1.4)], -w * 0.7, w * 0.7, "blued", 0.12)]
    # Receiver: rounded shoulders behind the barrels, stepping down to the wrist.
    narrow = lambda z, y: 1 if z > -2.6 else lerp(1, 0.6 if quad else 0.8, min(1, (-2.6 - z) / 2.4))
    parts = [slab([(0.6, 1.05, 0.25), (0.6, -1.9, 0.3), (-1.5, -2.35, 0.5), (-4.4, -2.2, 0.6), (-6.4, -1.9, 0.3), (-6.6, -0.3, 0.4), (-5.2, 0.75, 0.8), (-3.2, 1.15, 0.6)], -w, w, "blued", 0.2, narrow)]
    parts += [turned((-w - 0.14, -1.0, 0.1), (w + 0.14, -1.0, 0.1), [(0, 0.34), (0.1, 0.46), (2 * w + 0.18, 0.46), (2 * w + 0.28, 0.34)], "gilt", 16)]
    seams(parts[0], ((0, 1.1, -1.15), (2 * w - 0.9, 0.3, 0.1)), *(((s * w, -0.6, -1.15), (0.2, 2.9, 0.1)) for s in (-1, 1)))
    # Two hammers whichever gun it is: the big one's each fall on a bar across a pair of barrels.
    parts += [o for x in ((-0.98, 0.98) if not quad else (-1.8, 1.8)) for o in hammer(x, 0.75, -3.3, 1.25 if not quad else 1.45)]
    if quad:
        parts += [chamfer(box((x, 1.12, -1.95), (2.5, 0.5, 0.7), "chrome", edge=0), 0.14) for x in (-1.8, 1.8)]
    for s in (-1, 1):  # lock plates
        parts += [slab([(-1.5, 0.35, 0.3), (-4.0, 0.45, 0.5), (-6.0, -0.5, 0.4), (-4.2, -1.7, 0.5), (-1.5, -1.7, 0.3)], *sorted((s * (w - 0.6), s * (w + 0.09))), "blued", 0.07, narrow), *screw((s * (w + 0.06), -0.5, -2.2), s, 0.24)]
    parts += [chamfer(box((0, 1.25, -3.4), (0.62, 0.3, 3.6), "chrome", rot=rx(4), edge=0), 0.1), turned((0, 1.05, -1.9), (0, 1.5, -1.9), [(0, 0.5), (0.3, 0.5), (0.45, 0.36)], "gilt", 14)]
    parts += [circle((0, -2.75, -4.0), 1.4, (0.3, 0.17), "blued", 170, 378), trigger(-2.15, -3.4, 1.15), trigger(-2.15, -4.4, 1.15)]
    # A leather carrier on the left with the next shells in it, and somebody's finger.
    left = -w * 0.98
    parts += [slab([(0.1, 0.55, 0.2), (0.1, -1.5, 0.2), (-3.9, -1.55, 0.2), (-3.9, 0.5, 0.2)], left - 0.2, left + 0.05, "leather", 0.06)]
    for k in range(4):
        z, x = -0.5 - k * 0.98, left - 0.55 + k * (0.09 if not quad else 0.12) * (k > 2)
        if k == 2:
            parts += [panel(tube([(x, -1.7, z), (x, -0.9, z), (x, -0.5, z), (x, 0.4, z), (x - 0.06, 0.8, z), (x - 0.02, 1.7, z), (x + 0.04, 2.05, z)], [(0.36, 0.38), (0.4, 0.42), (0.38, 0.4), (0.36, 0.38), (0.42, 0.42), (0.34, 0.35), (0.16, 0.2)], "rotskin", exact=10), 80), panel(hull([(x - 0.33, 1.35, z + s * 0.2) for s in (-1, 1)] + [(x - 0.3, 1.95, z + s * 0.17) for s in (-1, 1)] + [(x - 0.1, 1.35, z), (x - 0.05, 2.0, z)], "nail"), 60)]
            parts += [turned((x, -1.68, z), (x, -2.2, z), [(0, 0.36), (0.1, 0.3), (0.12, 0.17), (0.5, 0.2)], "bone", 10)]
        else:
            parts += [moved(o, (x, -0.7, z), rx(-90)) for o in shell((0, 0, -0.85), 2.4, 0.42)]
        parts += [panel(tube([(left + 0.1, -0.55, z + s * 0.52) if q == 0 else (x - 0.44, -0.55, z + s * 0.24) for s, q in ((-1, 0), (-1, 1), (1, 1), (1, 0))], [(0.09, 0.42)] * 4, "leather", up=(0, 1, 0), exact=6), 40)]
    stock = rod([(0, -0.75, -5.6, 1.3, 1.25), (0, -1.45, -7.6, 1.05, 1.15), (0, -2.0, -10, 1.12, 1.4), (0, -2.8, -13.5, 1.25, 2.1), (0, -3.7, -19, 1.3, 2.9)], "wood", 16, (0, 1, 0))
    parts += [stock, slab([(-18.8, -0.9, 0.3), (-18.8, -6.5, 0.3), (-19.8, -6.6, 0.4), (-19.8, -0.9, 0.4)], -1.35, 1.35, "gilt", 0.15)]
    parts += Hand((0, -1.65, -7.6), (0, -0.28, -1), (1, 0.35, 0), (0, -1, 0), (1.15, 1.35), (2.6, -3.5, -12), (5.2, -10, -23), sweep=(200, 235, 235, 225), start=52,
                  index=[(1.75, -1.7, -5.9), (1.7, -2.3, -4.9), (1.0, -2.9, -4.2), (0.3, -3.05, -4.0)], thumb=(-55, -165), thumb_rise=0.9).build("shotgun hand")
    hand = Hand((0, -1.2, 8.2), (0, 0, -1), (-0.15, -1, 0), (1, 0, 0), (1.25, w * 0.92), (-2.8, -4.6, 3.2), (-13.5, -9.5, -9), sweep=(150, 155, 155, 150), start=42,
                thumb=(-60, -128), thumb_rise=0.4).build("fore hand", **SEWN)
    shells = [o for x in xs for o in shell((x, 0, 0.3))]
    # That arm has to come from the lower left of the screen, with the gun broken open and tipped over.
    held = (ry(-24) @ rx(-6) @ rz(-27) @ ry(-10) @ rx(-5) @ rx(37)).transposed() @ V(-12, -12, 2.5)
    wrist = V(xs[0] * 0.5, 0, -1.6) + held * 0.27
    shells += Hand((0, 0, -0.7), (-1, 0, 0), held, (0, 1, 0), (0.75, 0.8), wrist, wrist + held, sweep=(112, 118, 118, 112), start=34,
                   thumb=(-35, -80), thumb_rise=0.5).build("shell hand", **SEWN)
    finish({"Frame": join(parts, "Frame"), "Barrels": join(barrels, "Barrels", HINGE), "Shells": join(shells, "Shells", HINGE),
            "ForeHand": join(hand, "ForeHand", (0, -2.7, 9.5))}, "ShotgunQuad" if quad else "Shotgun")


# ---- tommy gun ----

def tommy(big=False):
    parts = [slab([(-5.6, 0.9, 0.5), (-4.4, 1.35, 0.4), (4.3, 1.35, 0.3), (5.0, 0.9, 0.3), (5.0, -1.0, 0.3), (3.6, -1.6, 0.4), (-3.2, -1.6, 0.4), (-5.4, -1.1, 0.5)], -1.2, 1.2, "blued", 0.22)]
    parts += [box((0, 1.33, 2.1), (0.62, 0.1, 4.8), "black", edge=0), *(slab([(-3.2, 0.55, 0.3), (3.4, 0.55, 0.3), (3.4, -0.75, 0.3), (-3.2, -0.75, 0.3)], x * 1.2 - 0.06, x * 1.2 + 0.06, "gilt", 0.05) for x in (-1, 1))]
    seams(parts[0], *(cut_ for s in (-1, 1) for cut_ in (((s * 1.2, 0.86, 0), (0.16, 0.09, 12)), ((s * 1.2, -0.3, -4.15), (0.16, 2.6, 0.09)), ((s * 1.2, -0.3, 4.05), (0.16, 2.6, 0.09)))), ((0, 1.35, -2.75), (1.9, 0.16, 0.09)), ((0, 1.35, 4.05), (1.9, 0.16, 0.09)))
    for s in (-1, 1):
        for y, z in ((0.3, -4.75), (-0.8, -4.55), (0.2, 4.5)):
            parts += screw((s * 1.18, y, z), s, 0.24)
        parts += [turned((s * 1.15, -1.12, -2.2), (s * 1.5, -1.12, -2.2), [(0, 0.42), (0.25, 0.42), (0.35, 0.3)], "gilt", 14), slab([(-2.3, -1.3, 0.1), (-0.95, -1.0, 0.12), (-0.95, -0.72, 0.12), (-2.3, -0.95, 0.1)], s * 1.42 - 0.08, s * 1.42 + 0.08, "chrome", 0.04)]
    fins = [p for k in range(9) for p in ((0.8 + k * 0.78, 0.72), (0.84 + k * 0.78, 1.24 - k * 0.03), (1.2 + k * 0.78, 1.24 - k * 0.03), (1.24 + k * 0.78, 0.72))]
    parts += [turned((0, 0.35, 4.8), (0, 0.35, 18), [(0, 1.1), (0.45, 1.1), (0.5, 0.72), *fins, (8.2, 0.66), (12.6, 0.58)], "blued", 20, 30)]
    parts += [turned((0, 0.35, 15.9), (0, 0.35, 19.4), [(0, 0.6), (0.15, 0.98), (2.9, 1.08), (3.3, 0.94), (3.5, 0.5), (2, 0.45)], "blued", 18), cyl((0, 0.35, 18.4), (0, 0.35, 18.42), 0.47, "black", 12)]
    parts += [box((0, 1.28, 16.6 + k * 0.6), (1.5, 0.5, 0.24), "black", edge=0) for k in range(4)]
    parts += [slab([(15.0, 0.8), (15.5, 2.2, 0.15), (15.9, 2.2, 0.15), (16.1, 0.8)], -0.17, 0.17, "blued", 0.05), slab([(-4.8, 1.2), (-4.7, 2.1, 0.3), (-3.9, 2.6, 0.3), (-3.1, 2.1, 0.3), (-2.8, 1.2)], -0.6, 0.6, "blued", 0.12), box((0, 2.35, -4.1), (0.3, 0.7, 1.4), "black", edge=0)]
    parts += [circle((0, -2.0, -1.2), 1.25, (0.28, 0.16), "blued", 172, 372), trigger(-1.6, -1.1, 1.1)]
    parts += [rod([(0, -1.2, -3.0, 0.8, 1.05), (0, -2.4, -3.4, 0.82, 0.95), (0, -3.7, -3.9, 0.84, 1.0), (0, -5.1, -4.5, 0.95, 1.3)], "wood", 14)]
    # The foregrip is a length of somebody's back, bolted through the top.
    for k in range(6):
        y, z = -0.95 - k * 0.92, 8.1 - k * 0.13
        parts += [turned((0, y + 0.42, z), (0, y - 0.42, z - 0.1), [(0, 0.8), (0.1, 0.96), (0.42, 0.74), (0.74, 0.96), (0.84, 0.8)], "bone", 12, 50)]
        parts += [panel(hull([(x * 0.5, y + dy, z + 0.6) for x in (-1, 1) for dy in (-0.3, 0.3)] + [(0, y - 0.45, z + 1.75), (0, y - 0.15, z + 1.7)], "bone"), 60)] + [panel(hull([(x * 0.6, y + 0.25, z), (x * 0.6, y - 0.2, z), (x * 0.7, y, z + 0.45), (x * 1.5, y + 0.12, z + 0.25)], "bone"), 60) for x in (-1, 1)]
    parts += [slab([(6.0, -0.1, 0.2), (10.2, -0.1, 0.2), (9.6, -0.75, 0.3), (6.6, -0.75, 0.3)], -0.85, 0.85, "blued", 0.12)]
    parts += [rod([(0, -0.3, -5.2, 0.95, 0.95), (0, -0.95, -7, 1.0, 1.2), (0, -1.7, -10, 1.1, 1.8), (0, -2.8, -15.7, 1.2, 2.6)], "wood", 16, (0, 1, 0)), slab([(-15.5, -0.3, 0.3), (-15.5, -5.3, 0.3), (-16.3, -5.4, 0.4), (-16.3, -0.2, 0.4)], -1.2, 1.2, "gilt", 0.15)]
    parts += pistol_hand((0, -3.1, -3.7), "tommy hand", (1.0, -3.7, -7.8), (4.5, -11, -19), [(1.2, -1.75, -3.4), (1.35, -1.7, -2.3), (1.05, -1.95, -1.3), (0.35, -2.3, -0.95)], size=(1.05, 0.9))
    parts += Hand((0, -3.0, 7.85), (0, -1, -0.12), (-0.45, 0, -1), (-1, 0, 0), (1.05, 0.98), (-2.2, -4.0, 3.8), (-13, -9.5, -8), sweep=(225, 240, 240, 230), start=60,
                  thumb=(-55, -160), thumb_rise=1.4).build("tommy fore hand", **SEWN)
    # The drum, caged in ribs.
    c, r = V(*DRUM) + V(0, -1.2 if big else -0.2, 0), 4.7 if big else 3.5
    half = 1.6 if big else 1.25
    drum = [turned(c - V(half, 0, 0), c + V(half, 0, 0), [(0, r * 0.3), (0, r * 0.86), (0.12, r * 0.95), (0.35, r), (2 * half - 0.35, r), (2 * half - 0.12, r * 0.95), (2 * half, r * 0.86), (2 * half, r * 0.3)], "blued", 36)]
    for s in (-1, 1):
        face = c + V(s * half, 0, 0)
        drum += [turned(face - V(s * 0.05, 0, 0), face + V(s * 0.12, 0, 0), [(0, r * 0.8), (0.17, r * 0.78), (0.17, r * 0.72), (0, r * 0.7)], "gilt", 36)]
        drum.append(chamfer(hull([face + V(s * d, y * r * 0.84, z * r * 0.09) for d, w in ((0.2, 1), (0.62, 0.7)) for y, z in ((0.92, 1.5 * w), (0.92, -1.5 * w), (-0.7, w), (-0.7, -w))], "bone"), 0.08))
        for k in range(5):
            y0 = lerp(0.66, -0.5, k / 4) * r
            for flip in (1, -1):
                far = math.sqrt(max(0.05, 1.04 - ((y0 - 0.16 * r) / r) ** 2)) * r
                pts = [face + V(s * (0.42 + 0.5 * math.sin(math.pi * u ** 0.8) - 0.9 * max(0, u - 0.85) * 4), y0 + 0.22 * r * math.sin(math.pi * u) * (1 - 0.7 * u) - 0.2 * r * u * u, flip * far * u) for u in (q / 8 for q in range(9))]
                drum.append(panel(tube(pts, [(0.3, 0.19)] * 8 + [(0.24, 0.14)], "bone", up=(1, 0, 0), exact=8), 70))
    # The cocking handle: a knuckle on a steel pin.
    bolt = [turned((0, 1.1, 2), (0, 2.0, 2), [(0, 0.3), (0.9, 0.24)], "chrome", 12), *bone((-1.25, 2.15, 2), (1.05, 2.15, 2), 0.3)]
    finish({"Frame": join(parts, "Frame"), "Drum": join(drum, "Drum", DRUM), "Bolt": join(bolt, "Bolt", BOLT)}, "TommyBig" if big else "Tommy")


# ---- rocket launcher ----

def rocket_parts(at=(0, 1.5, -5), k=1.0, fine=True):
    """A rocket pointing forwards, `at` its middle: a skull with a fuse in its forehead, on a painted tin body."""
    x, y, z = at
    p = lambda dz: (x, y, z + dz * k)
    n = 16 if fine else 10
    head = [moved(o, (0, 0.1, 5.6), scale=0.36) for o in skull((0, 0, 0))]
    parts = [moved(o, (x, y, z), scale=k) for o in head]
    parts += [turned(p(7.2), p(8.7), [(0, 0.42 * k), (0.5 * k, 0.42 * k), (0.55 * k, 0.24 * k), (1.4 * k, 0.2 * k), (1.5 * k, 0.05)], "gilt", n)]
    parts += [turned(p(3.0), p(4.6), [(0, 1.02 * k), (0.2 * k, 1.42 * k), (1.0 * k, 1.5 * k), (1.3 * k, 1.36 * k), (1.35 * k, 0.8 * k)], "gilt", n)]
    parts += [turned(p(-4.5), p(3.2), [(0, 0.6 * k), (0.5 * k, 0.88 * k), (6.6 * k, 0.92 * k), (7.6 * k, 1.1 * k)], "red", n), turned(p(0.4), p(1.3), [(0, 0.9 * k), (0.02, 0.98 * k), (0.88 * k, 0.98 * k), (0.9 * k, 0.9 * k)], "bone", n), turned(p(-5.6), p(-4.4), [(0, 0.98 * k), (0.2 * k, 0.94 * k), (1.1 * k, 0.5 * k)], "blued", n), cyl(p(-5.55), p(-5.5), 0.8 * k, "black", 12)]
    for a in range(4):
        fin = slab([(-4.8, 0.6), (-6.2, 2.4, 0.2), (-4.4, 2.5, 0.3), (-1.8, 0.8)], -0.11, 0.11, "blued", 0.05)
        moved(fin, rot=rz(45 + 90 * a))
        moved(fin, scale=k)
        parts.append(moved(fin, by=at))
    return parts


def launcher(quad=False):
    tubes = [(x, y) for x in (-1.85, 1.85) for y in (-0.35, 3.35)] if quad else [(0, 1.5)]
    r = 1.62 if quad else 2.75
    parts = []
    for x, y in tubes:
        # A length of drainpipe: belled at the back, a flared mouth, a weld you can see.
        parts += [turned((x, y, -12), (x, y, 21.5), [(1.4, r * 0.8), (0, r * 1.16), (0.25, r * 1.24), (0.6, r * 1.22), (3.2, r * 1.03), (4.2, r), (29.4, r), (31, r * 1.12), (32.8, r * 1.42), (33.3, r * 1.42), (33.4, r * 1.3), (30.5, r * 0.8), (26, r * 0.78)], "olive", 28 if not quad else 20), turned((x, y, -12.05), (x, y, -11.3), [(0.3, r * 1.1), (0, r * 1.2), (0.1, r * 1.27), (0.6, r * 1.26), (0.75, r * 1.2)], "blued", 28)]
        parts += [cyl((x, y, -10.5), (x, y, -10.4), r * 0.95, "black", 18), cyl((x, y, 15.4), (x, y, 15.5), r * 0.78, "black", 18)]
        for z in (-6.3, 13.8):
            parts += [turned((x, y, z), (x, y, z + 1.5), [(0, r * 1.0), (0.02, r * 1.1), (0.3, r * 1.13), (1.2, r * 1.13), (1.48, r * 1.1), (1.5, r)], "blued", 28 if not quad else 20)]
        if not quad:
            for z in (-5.55, 14.55):
                for t in (30, 90, 150, 210, 330):
                    q = V(math.cos(math.radians(t)), math.sin(math.radians(t)), 0)
                    parts += [turned(V(x, y, z) + q * r * 1.1, V(x, y, z) + q * (r * 1.1 + 0.3), [(0, 0.3), (0.18, 0.28), (0.3, 0.14)], "gilt", 8)]
        nose = [moved(o, (x, y, 16.6), scale=0.4 * r / 2.75 * 1.05) for o in skull((0, 0, 0))]
        parts += nose
        # A welded seam down its length and a painted band.
        t = math.radians(118)
        q = lambda z, up: (x + math.cos(t) * (r + up), y + math.sin(t) * (r + up), z)
        parts.append(panel(tube([q(lerp(-4.6, 13.6, k / 60), 0.02) for k in range(61)], [(0.17, 0.1 + 0.05 * (k % 2)) for k in range(61)], "olive", exact=6), 80))
        parts.append(turned((x, y, 10.4), (x, y, 11.7), [(0, r), (0.02, r + 0.05), (1.28, r + 0.05), (1.3, r)], "yellow", 28))
    if not quad:  # shot through once, and patched
        parts.append(wrapped((0, 1.5), r - 0.02, 128, 188, -4.2, -0.5, "primer", 0.17))
        for a in (133, 183):
            for z in (-3.75, -0.95):
                q = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
                parts.append(turned(V(0, 1.5, z) + q * (r + 0.1), V(0, 1.5, z) + q * (r + 0.36), [(0, 0.26), (0.14, 0.24), (0.26, 0.1)], "gilt", 10))
    # Rope wound round where the cheek goes, and a patch riveted over a hole.
    if not quad:
        for k in range(9):
            z = 0.2 + k * 0.52
            parts.append(panel(tube([(math.cos(t) * (r + 0.16), 1.5 + math.sin(t) * (r + 0.16), z + 0.52 * t / math.tau) for t in (math.tau * q / 24 for q in range(25))], 0.29, "canvas", up=(0, 0, 1), exact=6), 80))
    else:
        for z in (-3.4, 8.0):  # two iron straps pulled tight round all four, buckled on top
            corners = [(1.85, 3.35, 0), (-1.85, 3.35, 90), (-1.85, -0.35, 180), (1.85, -0.35, 270)]
            loop_ = [(cx + math.cos(math.radians(a + d)) * (r + 0.12), cy + math.sin(math.radians(a + d)) * (r + 0.12), z) for cx, cy, a in corners for d in range(0, 91, 15)]
            parts += [panel(tube([*loop_, loop_[0]], [(0.13, 0.55)] * (len(loop_) + 1), "blued", up=(0, 0, 1), exact=8), 50), chamfer(box((0, 5.15, z), (1.5, 0.5, 1.5), "gilt", edge=0), 0.14)]
    low = -1.3 if not quad else -2.0
    parts += [slab([(-4.4, low + 0.4, 0.3), (10.4, low + 0.4, 0.3), (9.6, low - 0.6, 0.4), (-3.6, low - 0.6, 0.4)], -0.85, 0.85, "blued", 0.15)]
    for z, lean, mat in ((-1.4, 14, "wood"), (8, 4, "wood")):
        parts += [rod([(0, low - 0.5, z, 0.8, 1.0), (0, low - 2.4, z - lean * 0.03, 0.8, 0.9), (0, low - 4.6, z - lean * 0.08, 0.95, 1.2)], mat, 14)]
    parts += [circle((0, low - 1.6, 1.0), 1.2, (0.28, 0.16), "blued", 172, 372), trigger(low - 0.7, 1.0, 1.15)]
    # The sight: a brass eyepiece on the left, with an eye still in it.
    side = -3.4 if not quad else -4.5
    top = 4.2 if not quad else 4.8
    parts += [slab([(2.4, 1.8, 0.2), (5.6, 1.8, 0.2), (5.0, top - 0.4, 0.3), (3.0, top - 0.4, 0.3)], side + 0.2, side + 0.9, "blued", 0.1)]
    parts += [turned((side, top + 0.4, 0.4), (side, top + 0.4, 6.8), [(0.5, 0.8), (0, 0.98), (0.1, 1.16), (0.9, 1.16), (1.1, 0.88), (4.6, 0.88), (5.2, 1.3), (6.2, 1.36), (6.4, 1.1)], "gilt", 20)]
    parts += [blob((side, top + 0.4, 1.0), (0.84, 0.84, 0.5), "enamel", 14), blob((side - 0.05, top + 0.42, 0.6), (0.42, 0.42, 0.16), "paint_blue", 12), blob((side - 0.05, top + 0.42, 0.48), (0.2, 0.2, 0.09), "black", 10)]
    parts += pistol_hand((0, low - 2.4, -1.55), "launcher hand", (1.2, low - 3.3, -5.6), (4.5, -11, -17), [(1.2, low - 1.1, -1.1), (1.3, low - 1.1, 0.1), (0.95, low - 1.4, 0.9), (0.3, low - 1.7, 1.15)],
                         axis=(0, -1, -0.15), size=(1.05, 0.9))
    hand = Hand((0, low - 2.4, 8), (0, -1, -0.05), (-0.45, 0, -1), (-1, 0, 0), (1.0, 0.9), (-2.2, low - 3.4, 4), (-13.5, -10, -8), sweep=(225, 240, 240, 230), start=60,
                thumb=(-55, -160), thumb_rise=1.4).build("launcher fore hand", **SEWN)
    rocket = rocket_parts(ROCKET, 0.95 if not quad else 0.85)
    rocket += Hand((0, 1.5, -10.4), (0, 1, 0), (-0.2, 0, -1), (1, 0, 0.2), (0.9, 1.3), (-3, -1, -15), (-10, -9, -27), sweep=(110, 118, 118, 108), start=32, thumb=(-45, -105),
                   thumb_rise=0.8).build("rocket hand", **SEWN)
    finish({"Frame": join(parts, "Frame"), "ForeHand": join(hand, "ForeHand", (0, -2.8, 8)), "Rocket": join(rocket, "Rocket", ROCKET)},
           "LauncherQuad" if quad else "Launcher", at=(12, -7, 11), scale=0.7)


# ---- machete ----

def machete(cleaver=False):
    # The handle is a thigh bone, bound in leather, its knuckles for a pommel.
    parts = [rod([(0, -1.75, 0.6, 0.62, 0.95), (0, -1.75, -1, 0.56, 0.8), (0, -1.95, -3.6, 0.55, 0.78), (0, -2.3, -6.2, 0.68, 0.95), (0, -2.5, -7.2, 0.8, 1.1)], "bone", 14)]
    parts += [blob((0, -2.0, -8.0), (0.95, 0.95, 1.0), "bone", 14), blob((0, -3.3, -7.9), (0.85, 0.8, 0.95), "bone", 14)]
    for k in range(9):
        z = -0.5 - k * 0.55
        y = -1.73 - 0.06 * abs(z) ** 1.05
        parts.append(panel(tube([(0, y, z + 0.27), (0, y - 0.02, z), (0, y - 0.05, z - 0.27)], [(0.62, 0.86), (0.7, 0.94), (0.62, 0.86)], "leather", up=(0, 1, 0), exact=14), 70))
    if cleaver:
        spine = [(0.4, -0.9), (1.8, 0.9, 1.0), (16.6, 1.9, 0.8), (17.6, 1.2, 0.6)]
        belly = [(17.4, -4.3, 0.5), (16.6, -5.0, 0.5), (10, -4.95), (4.6, -4.7, 0.6), (3.0, -3.6, 0.8), (2.2, -2.5, 0.5), (0.4, -2.6)]
        edge = [(17.4, -4.2), (16.9, -5.5, 0.4), (10, -5.75), (5.2, -5.5, 0.5), (4.3, -4.1), (10, -4.3), (16.4, -4.3)]
        thick = 0.22
    else:
        spine = [(0.4, -0.7), (3, -0.55), (8, 0.1), (13.4, 0.75, 1.0), (16.6, 0.3, 0.8), (18.6, -1.6, 0.4)]
        belly = [(17.4, -2.9, 1.2), (14.6, -3.5, 1.5), (10, -3.35), (6, -2.7), (3.0, -2.5, 0.4), (0.4, -2.65)]
        edge = [(18.7, -1.55), (17.8, -3.35, 1.0), (14.8, -4.2, 1.5), (10, -4.1), (6, -3.4), (3.3, -2.9), (3.1, -2.2), (6, -2.1), (10, -2.6), (14.4, -2.8, 1.4), (16.9, -2.3, 1.0)]
        thick = 0.18
    blade = slab(spine + belly, -thick, thick, "blued", 0.05)
    bright = slab(edge, -thick * 1.06, thick * 1.06, "chrome", 0.04)
    if cleaver:
        cut(blade, cyl((-1, 0.55, 15.6), (1, 0.55, 15.6), 0.7, "blued", 12, up=(0, 0, 1)))
    for z, y in ((6.2, -3.95), (12.1, -4.55)) if not cleaver else ((7.4, -6.0), (13.2, -6.05)):  # nicks in the edge
        cut(bright, hull([(x, y + dy, z + dz) for x in (-1, 1) for dy, dz in ((0.75, 0.1), (-0.4, -0.5), (-0.4, 0.6))], "chrome"))
    parts += [panel(blade, 40), panel(bright, 40), slab([(0.2, 0.1, 0.4), (0.9, 0.1, 0.4), (0.9, -3.4, 0.4), (0.2, -3.4, 0.4)], -0.95, 0.95, "gilt", 0.2)]
    # Blood: a film that keeps to the cutting edge, thickest where it bit, and two runs trickling back to the hand.
    line = ((3.3, 6, 10, 13, 14.8, 16.4, 17.8, 18.4), (-2.9, -3.42, -4.08, -4.2, -4.1, -3.85, -3.3, -2.3)) if not cleaver else ((4.5, 5.2, 10, 16.4, 17.1), (-4.7, -5.45, -5.74, -5.5, -5.0))
    low = lambda z: float(np.interp(z, *line)) - 0.03
    first, last = (4.6, 18.2) if not cleaver else (4.9, 17.0)
    wide = lambda z: 0.1 + smoothstep(first, first + 5, z) * (1 - 0.75 * smoothstep(last - 1.6, last, z)) * (0.62 + 0.5 * smoothstep(9, 13.5, z) + 0.13 * math.sin(z * 1.5) + 0.07 * math.sin(z * 3.3 + 1))
    zs = [lerp(first, last, k / 48) for k in range(49)]
    parts.append(chamfer(plate([(z, low(z)) for z in zs] + [(z, low(z) + wide(z)) for z in reversed(zs)], -thick - 0.06, thick + 0.06, "wet"), 0.05, 2))
    for z, long, rise in ((12.6, 5.2, 0.55), (15.4, 3.4, 0.9)):
        for s in (-1, 1):
            run = [(s * (thick + 0.01), low(z - long * u) + wide(z) * 0.8 * (1 - u) + (wide(z) + rise) * u, z - long * u) for u in (0, 0.25, 0.5, 0.75, 0.92, 1)]
            parts.append(panel(tube(run, [(0.34, 0.08), (0.17, 0.08), (0.12, 0.08), (0.13, 0.09), (0.2, 0.11), (0.08, 0.05)], "wet", up=(1, 0, 0), exact=8), 80))
    y = low(11.4)
    parts.append(panel(tube([(0, y + 0.1, 11.4), (0, y - 0.3, 11.4), (0, y - 0.62, 11.4), (0, y - 0.85, 11.4), (0, y - 1.0, 11.4)], [0.3, 0.13, 0.19, 0.2, 0.06], "wet", exact=10), 80))
    parts += Hand((0, -1.95, -3.1), (0, -0.05, -1), (1, 0.3, 0), (0, -1, 0), (0.75, 1.0), (2.0, -4.2, -8), (4.5, -10.5, -20), sweep=(235, 245, 245, 235), start=58, thumb=(-55, -165),
                  thumb_rise=1.3).build("machete hand")
    finish({"Frame": join(parts, "Frame")}, "Cleaver" if cleaver else "Machete", at=(9.5, -7, 13))


def smoothstep(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---- odds and ends: things that fly ----

def rocket():
    finish({"Rocket": join(rocket_parts((0, 0, 0), fine=False), "Rocket")}, "RocketShot", 256, views=((1, 0.4, 0.8), (-1, 0.4, -1)))


def bits():
    """Spent shells and casings, and the grappling hook: a hand's worth of finger bones, sharpened."""
    case = join([turned((0, 0, -0.4), (0, 0, 1.8), [(0, 0.56), (2.0, 0.6), (2.2, 0.66), (2.1, 0.45)], "red", 10), turned((0, 0, -1.4), (0, 0, -0.4), [(0, 0.76), (0.2, 0.76), (0.25, 0.62), (1.0, 0.62)], "gilt", 10)], "ShellCase")
    casing = join([turned((0, 0, -0.8), (0, 0, 0.7), [(0, 0.38), (0.12, 0.38), (0.16, 0.28), (0.24, 0.32), (1.1, 0.32), (1.3, 0.24), (1.5, 0.24)], "gilt", 8)], "Casing")
    hook = [turned((0, 0, -7), (0, 0, -0.6), [(0, 0.5), (0.3, 0.85), (1.2, 0.85), (1.5, 0.6), (5.0, 0.6), (5.4, 1.0), (6.4, 0.9)], "blued", 12), circle((0, 0, -8), 1.1, 0.3, "chrome", 0, 360, 14, 6)]
    for k in range(4):
        joints = [(0, 0.5, -1.4), (0, 2.6, 0.4), (0, 3.5, 3.0), (0, 2.7, 5.2)]
        claw = [o for a, b, r in zip(joints, joints[1:], (0.42, 0.38, 0.0)) if r for o in (panel(tube([a, V(*a).lerp(V(*b), 0.5), b], [r * 1.25, r * 0.75, r * 1.2], "bone", exact=7), 70), blob(b, r * 1.35, "bone", 7))]
        claw.append(panel(tube([joints[2], V(*joints[2]).lerp(V(*joints[3]), 0.45), joints[3]], [0.42, 0.34, 0.03], "chrome", exact=7), 60))
        hook += [moved(o, rot=rz(90 * k + 45)) for o in claw]
    finish({"ShellCase": case, "Casing": casing, "Hook": join(hook, "Hook")}, "Bits", 256, views=((1, 0.4, 0.3), (-0.6, 0.6, 1)))


ALL = {
    "revolver": revolver, "shotgun": shotgun, "shotgun_quad": lambda: shotgun(True), "tommy": tommy, "tommy_big": lambda: tommy(True),
    "launcher": launcher, "launcher_quad": lambda: launcher(True), "machete": machete, "cleaver": lambda: machete(True), "rocket": rocket, "bits": bits,
}
