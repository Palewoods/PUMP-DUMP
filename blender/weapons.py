"""The first-person weapons, each held in the dead man's hands. Moving pieces are separate objects whose
names the game looks for (Barrels, Cylinder, Drum...), turning about the points it expects.

Each has one thing on it that came off a person: a tooth for a front sight, a finger among the shells, a
spine for a foregrip, a skull for a warhead, a thigh bone for a handle. The left hand is always the one
that's been sewn on."""
from lib import *
from remains import blob, bone, skull

HINGE = (0, -1, 0.6)
CYLINDER = (0, 0.1, 0.8)
BREAK = (0, -1.85, 3.1)  # where the revolver's front half tips down
PAN = (0, 2.1, 1.5)
BOLT = (-1.1, 0.45, -2.2)
# How the revolver's cylinder and the Lewis gun are turned, to the player, in the middle of a reload: the hands that
# come in are built to reach them from the lower left of the screen.
TIPPED = ry(-14) @ rx(-16) @ rz(-12) @ ry(-17) @ rx(-4) @ rz(-9) @ rx(58)
RAISED = ry(-10) @ rx(-10) @ rz(18) @ ry(-15) @ rx(-3) @ rz(-5)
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
    """An old open-top: no strap over the cylinder, a brass frame, a long eight-sided barrel. The whole front half
    tips down on a hinge under the cylinder to load it."""
    frame_ = slab([(-2.7, 0.2, 0.3), (-2.65, 1.2, 0.5), (-1.7, 1.85, 0.5), (-0.74, 1.7, 0.3), (-0.74, -1.66, 0.2), (2.4, -1.66, 0.2), (3.4, -1.42, 0.35), (3.75, -1.95, 0.4), (3.2, -2.4, 0.4), (-0.2, -2.35, 0.3), (-1.4, -1.95, 0.4), (-2.6, -1.9, 0.5), (-3.3, -0.9, 0.5)], -0.82, 0.82, "gilt", 0.14, lambda z, y: 1 if z > -0.8 else lerp(1, 0.52, max(0, min(1, (y + 0.4) / 1.6))))
    cut(frame_, box((0, -1.6, 3.4), (0.96, 1.3, 1.7), "gilt", edge=0))
    panel(frame_, 40)
    shield = turned((0, 0.1, -2.0), (0, 0.1, -0.72), [(0.1, 0.7), (0.3, 1.2), (0.6, 1.5), (0.95, 1.66), (1.28, 1.68)], "gilt", 28)
    parts = [frame_, shield, turned((0, 0.1, -0.74), (0, 0.1, -0.68), [(0, 0.62), (0.06, 0.6)], "chrome", 18), cyl((0, 0.1, -0.7), (0, 0.1, -0.66), 0.34, "black", 14)]
    parts += [turned((-0.98, -1.85, 3.1), (0.98, -1.85, 3.1), [(0, 0.24), (0.1, 0.34), (1.86, 0.34), (1.96, 0.24)], "chrome", 14)]
    parts += hammer(0, 0.9, -2.0, 1.15)
    parts += [circle((0, -2.4, -0.75), 1.2, (0.26, 0.15), "gilt", 172, 372), trigger(-2.05, -0.7, 1.0)]
    # The catch that lets it open, under the thumb.
    parts += [turned((-0.8, 0.75, -1.5), (-1.95, 0.75, -1.5), [(0, 0.34), (1.0, 0.34), (1.12, 0.22)], "chrome", 12), slab([(-1.7, 0.95, 0.1), (-1.25, 0.95, 0.1), (-1.15, 1.9, 0.2), (-1.75, 1.95, 0.2)], -1.92, -1.66, "chrome", 0.06)]
    for x in (-1, 1):
        for y, z in ((-1.35, -2.3), (-2.02, 1.0)):
            parts += screw((x * 0.8, y, z), x, 0.21)
    # The grip: yellowed bone, swept back like a plough handle, brass down the back and under it.
    keys = [(0, -1.0, -2.65, 0.7, 0.85), (0, -2.0, -3.05, 0.88, 0.88), (0, -3.3, -3.6, 0.86, 0.95), (0, -4.6, -4.4, 0.98, 1.15), (0, -5.6, -5.4, 1.12, 1.65)]
    parts += [rod(keys, "bone", 14), rod([(0, y - 0.02, z - 0.16, 0.3, d * 1.02) for _, y, z, _, d in keys], "gilt", 12)]
    parts += [panel(tube([(0, -5.45, -5.3), (0, -5.75, -5.5), (0, -5.95, -5.65)], [(1.2, 1.7), (1.22, 1.74), (1.0, 1.45)], "gilt", up=(0, 0, 1), exact=14), 50)]
    for x in (-1, 1):
        parts += screw((x * 0.84, -2.7, -3.35), x, 0.26)
    parts += pistol_hand((0, -2.85, -3.5), "revolver hand", (1.0, -3.4, -7.4), (4.5, -10.5, -19),
                         [(1.25, -1.5, -3.2), (1.4, -1.6, -2.1), (1.1, -1.95, -1.0), (0.35, -2.35, -0.55)])

    # The front half: a deep lug round the cylinder's pin, a wedge through it, and the barrel along the top.
    y = 1.02
    front = [slab([(2.24, 1.5, 0.2), (5.4, 1.5, 0.3), (6.0, 0.4, 0.5), (5.5, -1.0, 0.7), (4.0, -1.44, 0.5), (2.24, -1.44, 0.3)], -0.68, 0.68, "blued", 0.12), turned((-0.46, -1.85, 3.1), (0.46, -1.85, 3.1), [(0, 0.5), (0.92, 0.5)], "blued", 16), box((0, -1.55, 3.1), (0.9, 0.6, 0.8), "blued", edge=0)]
    front += [chamfer(box((0, -0.15, 4.0), (1.9, 0.34, 0.95), "chrome", edge=0), 0.08), *screw((-0.68, 0.55, 3.0), -1, 0.2), *screw((0.68, 0.55, 3.0), 1, 0.2)]
    front += [turned((0, y, 2.24), (0, y, 15.4), [(0, 0.8), (0.1, 0.92), (2.6, 0.9), (13.0, 0.74), (13.16, 0.66), (13.16, 0.42), (11.5, 0.4)], "blued", 8, 30), cyl((0, y, 14.6), (0, y, 14.62), 0.41, "black", 12)]
    front += [turned((0, y, 13.6), (0, y, 14.8), [(0, 0.74), (0.02, 0.88), (1.18, 0.88), (1.2, 0.74)], "gilt", 16)]
    front += [turned((0, -0.4, 5.6), (0, -0.2, 12.2), [(0, 0.42), (4.2, 0.36), (4.3, 0.26), (5.6, 0.26), (5.65, 0.4), (6.4, 0.4), (6.6, 0.22)], "blued", 14), slab([(11.3, -0.2, 0.1), (11.9, -0.2, 0.1), (12.0, 0.4), (11.2, 0.4)], -0.18, 0.18, "gilt", 0.05)]
    front += [turned((0, 0.1, -1.3), (0, 0.1, 2.6), [(0, 0.16), (0.2, 0.29), (3.9, 0.29)], "chrome", 14)]
    # The front sight is an eye tooth, root down in its brass collar.
    front += [panel(tube([(0, 1.75, 14.2), (0, 2.25, 14.2), (0, 2.7, 14.12), (0, 3.3, 13.9)], [(0.3, 0.42), (0.34, 0.46), (0.28, 0.36), (0.05, 0.06)], "enamel", exact=10), 60), turned((0, 1.75, 14.2), (0, 2.1, 14.2), [(0, 0.5), (0.3, 0.46), (0.35, 0.36)], "gilt", 12)]

    # The cylinder: plain, as they were, with a stop notch over each chamber and two cut lines round it.
    ring = [(math.cos(t) * 0.98, 0.1 + math.sin(t) * 0.98) for t in (math.radians(60 * k + 30) for k in range(6))]
    drum = turned((0, 0.1, -0.52), (0, 0.1, 2.12), [(0, 1.5), (0.08, 1.64), (0.8, 1.64), (0.83, 1.58), (0.91, 1.58), (0.94, 1.64), (2.2, 1.64), (2.23, 1.58), (2.31, 1.58), (2.34, 1.64), (2.5, 1.62), (2.64, 1.48)], "blued", 36)
    for x, h in ring:
        cut(drum, cyl((x, h, -0.8), (x, h, 1.9), 0.37, "black", 14))
        out = V(x, h - 0.1, 0).normalized()
        cut(drum, box(V(0, 0.1, -0.1) + out * 1.66, (0.3, 0.22, 0.42), "black", rot=rz(math.degrees(math.atan2(out.y, out.x))), edge=0))
    panel(drum, 34)
    case = lambda x, h: [turned((x, h, -0.66), (x, h, 0.9), [(0, 0.36), (0.05, 0.44), (0.14, 0.44), (0.16, 0.34), (1.5, 0.34), (1.56, 0.26)], "gilt", 14), cyl((x, h, -0.68), (x, h, -0.64), 0.15, "chrome", 8)]
    spent = {f"Spent{k}": join(case(x, h), f"Spent{k}", (x, h, 0.1)) for k, (x, h) in enumerate(ring)}
    rounds = [o for x, h in ring for o in (*case(x, h), turned((x, h, 0.85), (x, h, 1.7), [(0, 0.33), (0.3, 0.3), (0.65, 0.18), (0.85, 0.05)], "chrome", 12))]
    # The left hand brings six at once, on a brass knob.
    loader = [turned((0, 0.1, -1.35), (0, 0.1, -0.7), [(0, 1.0), (0.12, 1.3), (0.5, 1.3), (0.65, 1.15)], "blued", 20), turned((0, 0.1, -2.4), (0, 0.1, -1.35), [(0, 0.42), (0.1, 0.55), (0.6, 0.52), (0.8, 0.34), (1.05, 0.34)], "gilt", 14)]
    back = TIPPED.transposed()
    held = back @ V(-9, -15, -1)
    wrist = V(0, 0.1, -2.4) + held.normalized() * 3.6
    loader += Hand((0, 0.1, -1.7), back @ V(-1, 0.15, 0), held.normalized() + V(0, 0, -0.3), back @ V(0, 1, 0.3), (0.95, 0.9), wrist, wrist + held, sweep=(105, 112, 112, 105),
                   start=30, thumb=(-40, -95), thumb_rise=0.6).build("loading hand", **SEWN)
    finish({"Frame": join(parts, "Frame"), "Barrels": join(front, "Barrels", BREAK), "Cylinder": join([drum], "Cylinder", CYLINDER), "Rounds": join(rounds, "Rounds", CYLINDER), "Loader": join(loader, "Loader", CYLINDER), **spent}, "Revolver")


# ---- shotgun ----

def shotgun(quad=False):
    xs = (-2.16, -0.72, 0.72, 2.16) if quad else (-0.72, 0.72)
    w = 2.85 if quad else 1.42
    barrels = []
    for x in xs:
        barrels += [turned((x, 0, 0), (x, 0, 30), [(0, 0.46), (0, 0.76), (2.2, 0.75), (6, 0.67), (29.2, 0.6), (29.7, 0.61), (30, 0.55), (30, 0.45), (26, 0.44)], "blued", 24), cyl((x, 0, 0.01), (x, 0, -0.03), 0.46, "black", 16), cyl((x, 0, 28), (x, 0, 28.02), 0.45, "black", 16)]
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2
        barrels += [slab([(0, 0.74), (29.7, 0.62), (29.7, 0.25), (0, 0.25)], m - 0.2, m + 0.2, "blued", 0.05), box((m, -0.4, 14.7), (0.4, 0.34, 29.2), "blued", edge=0)]
    barrels += [blob((0, 0.76, 29.2), 0.2, "gilt", 12)]
    if quad:  # two guns' worth of barrels, held with fence wire twisted off on the left where you can see it
        for z in (20.0, 20.5, 3.1):
            oval = [(xs[-1] + math.cos(t) * 0.76 if math.cos(t) > 0 else xs[0] + math.cos(t) * 0.76, math.sin(t) * 0.76, z + 0.12 * math.sin(t * 2)) for t in (math.tau * k / 24 for k in range(25))]
            barrels.append(panel(tube(oval, 0.12, "chrome", up=(0, 0, 1), exact=6), 80))
        barrels.append(panel(tube([(xs[0] - 0.74, 0.1, 20.2), (xs[0] - 1.1, 0.45, 20.1), (xs[0] - 1.05, 0.85, 19.8), (xs[0] - 1.35, 1.1, 19.8)], 0.12, "chrome", exact=6), 80))
    # Slim walnut, a little fuller under the hand, with a steel nose.
    fore = loft([[(x * w * 0.88 * wide, -0.22 - y * deep, z) for x, y in ((-1, 0), (-1.05, 0.35), (-0.9, 0.72), (-0.55, 0.96), (0, 1.02), (0.55, 0.96), (0.9, 0.72), (1.05, 0.35), (1, 0), (0, -0.1))] for z, wide, deep in curve(((0.9, 0.9, 0.95), (2.4, 0.94, 1.12), (6, 1.0, 1.3), (9.5, 0.95, 1.15), (12.2, 0.84, 0.82), (13.8, 0.76, 0.6)), 0.8)], "wood", 0)
    barrels += [panel(fore, 50), slab([(13.5, -0.3), (14.5, -0.35, 0.2), (14.2, -0.85, 0.25), (13.5, -0.95)], -w * 0.7, w * 0.7, "blued", 0.1)]
    # Receiver: shallow, rounded behind the barrels, running down into the wrist of the stock.
    narrow = lambda z, y: 1 if z > -1.6 else lerp(1, 0.55 if quad else 0.76, min(1, (-1.6 - z) / 4.0))
    parts = [slab([(0.6, 0.76, 0.2), (0.6, -1.4, 0.3), (-1.5, -1.72, 0.4), (-3.9, -1.65, 0.5), (-5.7, -1.45, 0.3), (-5.9, -0.3, 0.35), (-4.6, 0.52, 0.7), (-2.9, 0.86, 0.5)], -w, w, "blued", 0.17, narrow)]
    parts += [turned((-w - 0.1, -0.95, 0.1), (w + 0.1, -0.95, 0.1), [(0, 0.24), (0.08, 0.34), (2 * w + 0.12, 0.34), (2 * w + 0.2, 0.24)], "gilt", 16)]
    seams(parts[0], ((0, 0.82, -1.15), (2 * w - 0.7, 0.26, 0.09)), *(((s * w, -0.4, -1.15), (0.18, 2.2, 0.09)) for s in (-1, 1)))
    # Two hammers whichever gun it is: the big one's each fall on a bar across a pair of barrels.
    parts += [o for x in ((-0.8, 0.8) if not quad else (-1.44, 1.44)) for o in hammer(x, 0.55, -2.9, 1.0 if not quad else 1.25)]
    if quad:
        parts += [chamfer(box((x, 0.85, -1.85), (2.0, 0.42, 0.6), "chrome", edge=0), 0.12) for x in (-1.44, 1.44)]
    for s in (-1, 1):  # lock plates
        parts += [slab([(-1.4, 0.28, 0.25), (-3.4, 0.36, 0.4), (-5.2, -0.42, 0.35), (-3.8, -1.3, 0.4), (-1.4, -1.3, 0.25)], *sorted((s * (w - 0.5), s * (w + 0.08))), "blued", 0.06, narrow), *screw((s * (w + 0.05), -0.45, -2.1), s, 0.2)]
    parts += [chamfer(box((0, 0.98, -3.1), (0.46, 0.24, 3.0), "chrome", rot=rx(5), edge=0), 0.08), turned((0, 0.8, -1.7), (0, 1.15, -1.7), [(0, 0.38), (0.25, 0.38), (0.35, 0.28)], "gilt", 14)]
    parts += [circle((0, -2.1, -3.6), 1.25, (0.24, 0.14), "blued", 170, 378), trigger(-1.6, -3.0, 1.05), trigger(-1.6, -3.9, 1.05)]
    # A leather carrier on the left with the next shells in it, and somebody's finger.
    left = -w * 0.98
    parts += [slab([(0.1, 0.4, 0.2), (0.1, -1.2, 0.2), (-3.5, -1.2, 0.2), (-3.5, 0.35, 0.2)], left - 0.18, left + 0.05, "leather", 0.06)]
    for k in range(4):
        z, x = -0.42 - k * 0.88, left - 0.48 + k * 0.1 * (k > 2)
        if k == 2:
            parts += [panel(tube([(x, -1.4, z), (x, -0.75, z), (x, -0.4, z), (x, 0.4, z), (x - 0.06, 0.75, z), (x - 0.02, 1.5, z), (x + 0.04, 1.85, z)], [(0.32, 0.34), (0.36, 0.37), (0.34, 0.36), (0.32, 0.34), (0.38, 0.38), (0.31, 0.32), (0.15, 0.18)], "rotskin", exact=10), 80), panel(hull([(x - 0.3, 1.2, z + s * 0.18) for s in (-1, 1)] + [(x - 0.27, 1.76, z + s * 0.15) for s in (-1, 1)] + [(x - 0.1, 1.2, z), (x - 0.05, 1.8, z)], "nail"), 60)]
            parts += [turned((x, -1.38, z), (x, -1.9, z), [(0, 0.32), (0.1, 0.27), (0.12, 0.16), (0.5, 0.19)], "bone", 10)]
        else:
            parts += [moved(o, (x, -0.55, z), rx(-90)) for o in shell((0, 0, -0.75), 2.1, 0.35)]
        parts += [panel(tube([(left + 0.1, -0.45, z + s * 0.46) if q == 0 else (x - 0.38, -0.45, z + s * 0.2) for s, q in ((-1, 0), (-1, 1), (1, 1), (1, 0))], [(0.08, 0.38)] * 4, "leather", up=(0, 1, 0), exact=6), 40)]
    stock = rod([(0, -0.5, -5.1, 1.02, 0.95), (0, -1.05, -7.0, 0.82, 0.88), (0, -1.65, -9.6, 0.86, 1.1), (0, -2.45, -13.5, 0.95, 1.65), (0, -3.3, -19, 1.0, 2.25)], "wood", 16, (0, 1, 0))
    parts += [stock, slab([(-18.8, -1.1, 0.3), (-18.8, -5.5, 0.3), (-19.6, -5.6, 0.4), (-19.6, -1.1, 0.4)], -1.04, 1.04, "gilt", 0.14)]
    parts += Hand((0, -1.2, -7.2), (0, -0.26, -1), (1, 0.35, 0), (0, -1, 0), (0.9, 1.0), (2.4, -3.1, -11.6), (5.2, -9.6, -23), sweep=(215, 240, 240, 230), start=54,
                  index=[(1.45, -1.25, -5.5), (1.45, -1.75, -4.5), (0.9, -2.2, -3.8), (0.28, -2.35, -3.6)], thumb=(-55, -165), thumb_rise=0.9).build("shotgun hand")
    hand = Hand((0, -0.7, 8.2), (0, 0, -1), (-0.15, -1, 0), (1, 0, 0), (0.95, w * 0.94), (-2.6, -4.0, 3.2), (-13.5, -9, -9), sweep=(155, 160, 160, 155), start=42,
                thumb=(-60, -128), thumb_rise=0.4).build("fore hand", **SEWN)
    shells = [o for x in xs for o in shell((x, 0, 0.3), 2.9, 0.44)]
    # That arm has to come from the lower left of the screen, with the gun broken open and tipped over.
    held = (ry(-24) @ rx(-6) @ rz(-27) @ ry(-10) @ rx(-5) @ rx(37)).transposed() @ V(-12, -12, 2.5)
    wrist = V(xs[0] * 0.5, 0, -1.6) + held * 0.27
    shells += Hand((0, 0, -0.7), (-1, 0, 0), held, (0, 1, 0), (0.62, 0.66), wrist, wrist + held, sweep=(112, 118, 118, 112), start=34,
                   thumb=(-35, -80), thumb_rise=0.5).build("shell hand", **SEWN)
    finish({"Frame": join(parts, "Frame"), "Barrels": join(barrels, "Barrels", HINGE), "Shells": join(shells, "Shells", HINGE),
            "ForeHand": join(hand, "ForeHand", (0, -2.7, 9.5))}, "ShotgunQuad" if quad else "Shotgun", at=(9, -8, 11), scale=0.8)


# ---- Lewis gun ----

def lewis(big=False):
    """A trench machine gun: a fat cooling jacket for a barrel, and a pan of bullets lying flat on top."""
    parts = [slab([(-6.2, 0.6, 0.5), (-5.2, 1.15, 0.4), (4.9, 1.15, 0.3), (4.9, -1.2, 0.3), (3.6, -1.5, 0.4), (-3.4, -1.5, 0.4), (-5.9, -1.0, 0.5)], -1.05, 1.05, "blued", 0.2)]
    seams(parts[0], *(c for s in (-1, 1) for c in (((s * 1.05, -0.3, -5.0), (0.16, 2.4, 0.09)), ((s * 1.05, -0.3, 3.9), (0.16, 2.6, 0.09)), ((s * 1.05, -0.55, -0.6), (0.16, 0.09, 8.6)))), ((0, 1.15, -5.0), (1.7, 0.16, 0.09)))
    parts += [box((-1.05, 0.45, -3.6), (0.07, 0.36, 3.7), "black", edge=0)]  # the slot the handle runs in
    for s in (-1, 1):
        for y, z in ((0.3, -5.5), (-1.0, -4.5), (-1.0, 3.2), (0.5, 4.4)):
            parts += screw((s * 1.03, y, z), s, 0.22)
        parts += [slab([(0.2, -0.75, 0.15), (2.7, -0.75, 0.15), (2.7, -1.25, 0.15), (0.2, -1.25, 0.15)], s * 1.05 - 0.06, s * 1.05 + 0.06, "gilt", 0.04)]
    y = 0.1
    parts += [turned((0, y, 4.7), (0, y, 23.6), [(0, 1.15), (0.1, 1.72), (0.7, 1.78), (0.75, 1.66), (12.2, 1.66), (12.6, 1.6), (13.6, 1.18), (17.9, 1.16), (18.1, 1.26), (18.8, 1.26), (18.9, 1.16), (18.9, 1.0), (16.5, 0.95)], "blued", 32), cyl((0, y, 21.4), (0, y, 21.42), 0.98, "black", 18)]
    parts += [turned((0, y, 21.3), (0, y, 23.3), [(0, 0.52), (1.8, 0.5), (2.0, 0.42)], "chrome", 14), cyl((0, y, 23.3), (0, y, 23.33), 0.27, "black", 10)]
    for z, r in ((8.0, 1.66), (16.2, 1.66)):  # clamps, drawn up with a bolt on the left
        parts += [turned((0, y, z), (0, y, z + 0.8), [(0, r), (0.02, r + 0.14), (0.78, r + 0.14), (0.8, r)], "gilt", 32), chamfer(box((-r - 0.2, y + 0.3, z + 0.4), (0.5, 0.75, 0.62), "gilt", edge=0), 0.08), *screw((-r - 0.42, y + 0.3, z + 0.4), -1, 0.2, "chrome")]
    t = math.radians(125)  # the weld down the jacket, and a plate over the hole that stopped its last owner
    parts.append(panel(tube([(math.cos(t) * 1.68, y + math.sin(t) * 1.68, lerp(8.9, 16.1, k / 36)) for k in range(37)], [(0.13, 0.08 + 0.04 * (k % 2)) for k in range(37)], "blued", exact=6), 80))
    parts.append(wrapped((0, y), 1.65, 140, 205, 11.2, 14.0, "primer", 0.13))
    for a in (147, 198):
        for z in (11.6, 13.6):
            q = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
            parts.append(turned(V(0, y, z) + q * 1.72, V(0, y, z) + q * 1.94, [(0, 0.2), (0.12, 0.18), (0.22, 0.08)], "gilt", 10))
    parts += [turned((0, -1.75, 4.6), (0, -1.75, 15.6), [(0, 0.4), (0.1, 0.46), (10.4, 0.46), (10.5, 0.58), (10.9, 0.58), (11, 0.4)], "blued", 14)]
    parts += [slab([(16.3, 1.6), (16.35, 2.9, 0.12), (16.65, 2.9, 0.12), (16.9, 1.6)], -0.15, 0.15, "blued", 0.05), slab([(-5.3, 1.0), (-5.1, 2.0, 0.3), (-4.5, 2.5, 0.3), (-3.9, 2.0, 0.3), (-3.6, 1.0)], -0.55, 0.55, "blued", 0.12), box((0, 2.3, -4.6), (0.28, 0.6, 1.4), "black", edge=0)]
    parts += [turned((0, 1.0, PAN[2]), (0, 3.0, PAN[2]), [(0, 1.0), (0.9, 0.95), (1.05, 0.5), (1.85, 0.46), (2, 0.3)], "chrome", 16)]  # the post the pan turns on
    parts += [circle((0, -1.95, -1.4), 1.2, (0.26, 0.15), "blued", 172, 372), trigger(-1.5, -1.3, 1.1)]
    parts += [rod([(0, -1.1, -3.2, 0.78, 1.05), (0, -2.4, -3.6, 0.8, 0.95), (0, -3.7, -4.1, 0.82, 1.0), (0, -5.1, -4.7, 0.92, 1.3)], "wood", 14)]
    # The foregrip is a length of somebody's back, hung under the gas tube.
    parts += [slab([(7.0, -1.6, 0.2), (11.2, -1.6, 0.2), (10.6, -2.4, 0.3), (7.6, -2.4, 0.3)], -0.7, 0.7, "blued", 0.12)]
    for k in range(5):
        h, z = -2.75 - k * 0.92, 9.1 - k * 0.13
        parts += [turned((0, h + 0.42, z), (0, h - 0.42, z - 0.1), [(0, 0.8), (0.1, 0.96), (0.42, 0.74), (0.74, 0.96), (0.84, 0.8)], "bone", 12, 50)]
        parts += [panel(hull([(x * 0.5, h + dy, z + 0.6) for x in (-1, 1) for dy in (-0.3, 0.3)] + [(0, h - 0.45, z + 1.75), (0, h - 0.15, z + 1.7)], "bone"), 60)] + [panel(hull([(x * 0.6, h + 0.25, z), (x * 0.6, h - 0.2, z), (x * 0.7, h, z + 0.45), (x * 1.5, h + 0.12, z + 0.25)], "bone"), 60) for x in (-1, 1)]
    parts += [rod([(0, -0.25, -5.8, 0.85, 0.9), (0, -0.85, -7.6, 0.84, 0.98), (0, -1.55, -10.6, 0.92, 1.45), (0, -2.6, -16.2, 1.02, 2.15)], "wood", 16, (0, 1, 0)), slab([(-16.0, -0.5, 0.3), (-16.0, -4.8, 0.3), (-16.8, -4.9, 0.4), (-16.8, -0.5, 0.4)], -1.05, 1.05, "gilt", 0.14)]
    parts += pistol_hand((0, -3.0, -3.9), "lewis hand", (1.0, -3.6, -8.0), (4.5, -11, -19), [(1.2, -1.65, -3.6), (1.35, -1.6, -2.5), (1.05, -1.85, -1.5), (0.35, -2.2, -1.15)], size=(1.05, 0.9))
    hand = Hand((0, -4.5, 8.85), (0, -1, -0.12), (-0.45, 0, -1), (-1, 0, 0), (1.05, 0.98), (-2.2, -5.4, 4.8), (-13, -10.5, -8), sweep=(225, 240, 240, 230), start=60,
                thumb=(-55, -160), thumb_rise=1.4).build("lewis fore hand", **SEWN)
    # The pan: a dozen ribs curl over it from a backbone in the middle. It turns by one rib a shot.
    c, r, h = V(*PAN), 4.3 if big else 3.5, 1.9 if big else 1.0
    pan = [turned(c, c + V(0, h + 0.12, 0), [(0, 1.0), (0, r * 0.9), (0.1, r * 0.97), (0.25, r), (h - 0.25, r), (h - 0.06, r * 0.95), (h + 0.12, r * 0.55), (h + 0.12, 0.5)], "blued", 40)]
    if big:  # two layers of bullets, so a seam between them
        pan.append(turned(c + V(0, h * 0.44, 0), c + V(0, h * 0.44 + 0.22, 0), [(0, r), (0.02, r + 0.09), (0.2, r + 0.09), (0.22, r)], "gilt", 40))
    for k in range(12):
        line = []
        for out, up, lean in ((0.7, h + 0.4, 0), (r * 0.36, h + 0.55, 3), (r * 0.62, h + 0.5, 8), (r * 0.85, h + 0.34, 13), (r * 1.0, h + 0.02, 17), (r * 1.06, h * 0.55, 19), (r * 1.02, 0.12, 20)):
            a = math.radians(30 * k + lean)
            line.append(c + V(math.cos(a) * out, up, math.sin(a) * out))
        a = math.radians(30 * k + 12)
        pan.append(panel(tube(line, [(0.2, 0.3), (0.17, 0.25), (0.18, 0.28), (0.19, 0.3), (0.18, 0.28), (0.16, 0.24), (0.08, 0.12)], "bone", up=(-math.sin(a), 0, math.cos(a)), exact=8), 70))
    pan += [turned(c + V(0, h, 0), c + V(0, h + 0.95, 0), [(0, 1.15), (0.3, 1.2), (0.6, 0.95), (0.75, 1.05), (0.95, 0.85)], "bone", 16, 50), turned(c + V(0, h + 0.9, 0), c + V(0, h + 1.25, 0), [(0, 0.55), (0.25, 0.52), (0.35, 0.36)], "gilt", 14)]
    # The hand that swaps it: fingers under the near edge, thumb on top.
    back = RAISED.transposed()
    held = back @ V(-9, -12, -6)
    edge = c + V(-r * 0.88, h * 0.5, -0.6)
    wrist = edge + V(-2.6, -0.2, -0.6) + held.normalized() * 2.2
    swap = Hand(edge, (0.25, 0, -1), (-1, -0.1, 0), (0, -1, 0), (r * 0.14 + 0.35, h * 0.5 + 0.2), wrist, wrist + held, sweep=(128, 134, 134, 128), start=38,
                thumb=(-50, -118), thumb_rise=0.5).build("pan hand", **SEWN)
    # The cocking handle: a knuckle on a steel pin.
    x, up, z = BOLT
    bolt = [turned((x, up, z), (x - 0.75, up, z), [(0, 0.22), (0.75, 0.18)], "chrome", 12), *bone((x - 0.95, up - 0.75, z), (x - 0.95, up + 0.85, z), 0.26)]
    finish({"Frame": join(parts, "Frame"), "ForeHand": join(hand, "ForeHand", (0, -4.5, 9)), "Drum": join(pan, "Drum", PAN), "PanHand": join(swap, "PanHand", PAN), "Bolt": join(bolt, "Bolt", BOLT)}, "LewisBig" if big else "Lewis", at=(8, -8, 13), scale=0.9)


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
        spine = [(0.4, -0.9), (1.8, 0.9, 1.0), (16.6, 1.9, 0.8), (17.6, 1.2, 0.6), (17.5, -4.2, 0.3)]
        line = ((4.5, 5.2, 10, 16.4, 17.2), (-4.7, -5.45, -5.74, -5.5, -5.0))
        heel, thick, deep = [(4.2, -4.0, 0.3), (3.0, -3.5, 0.8), (2.2, -2.5, 0.5), (0.4, -2.6)], 0.16, 0.85
    else:  # long, narrow and thin, the back nearly straight and the belly filling out towards an upswept point
        spine = [(0.4, -1.0), (8, -0.95), (16.5, -0.8, 2.0), (19.6, -1.05, 1.5), (21.2, -2.1, 0.2)]
        line = ((2.6, 4, 8, 12, 15, 17, 18.6, 19.8, 20.6, 21.2), (-2.5, -2.58, -2.9, -3.45, -3.85, -3.95, -3.75, -3.3, -2.8, -2.15))
        heel, thick, deep = [(2.4, -2.45), (0.4, -2.4)], 0.11, 0.8
    low = lambda z: float(np.interp(z, *line))
    top = lambda z: float(np.interp(z, [q[0] for q in spine[:4]], [q[1] for q in spine[:4]]))
    grind = lambda z: min(deep, 0.5 * (top(z) - low(z))) if not cleaver else deep
    zs = [lerp(line[0][0] + 0.05, line[0][-1] - 0.05, k / 48) for k in range(49)]
    blade = slab(spine + [(z, low(z) + grind(z)) for z in reversed(zs)] + heel, -thick, thick, "blued", 0.03)
    # The edge: ground from the full thickness down to nothing.
    bright = loft([[(thick * 1.04, low(z) + grind(z) + 0.02, z), (0.004, low(z), z), (-0.004, low(z), z), (-thick * 1.04, low(z) + grind(z) + 0.02, z)] for z in zs], "honed", 0)
    if cleaver:
        cut(blade, cyl((-1, 0.55, 15.6), (1, 0.55, 15.6), 0.7, "blued", 12, up=(0, 0, 1)))
        for z, y in ((7.4, -6.0), (13.2, -6.05)):  # nicks in the edge
            cut(bright, hull([(x, y + dy, z + dz) for x in (-1, 1) for dy, dz in ((0.75, 0.1), (-0.4, -0.5), (-0.4, 0.6))], "chrome"))
    else:
        for s in (-1, 1):
            cut(blade, box((s * thick, -1.4, 8.6), (0.08, 0.2, 11.6), "blued", edge=0))
    guard = (0.95, 0.1, -3.4) if cleaver else (0.6, -0.8, -2.7)
    parts += [panel(blade, 40), panel(bright, 20), slab([(0.1, guard[1], 0.3), (0.8, guard[1], 0.3), (0.8, guard[2], 0.3), (0.1, guard[2], 0.3)], -guard[0], guard[0], "gilt", 0.16)]
    # Blood: a film that keeps to the cutting edge, thickest where it bit, and two runs trickling back to the hand.
    size = 1 if cleaver else 0.42
    first, last = (4.9, 17.0) if cleaver else (11.5, 20.9)
    wide = lambda z: size * (0.1 + smoothstep(first, first + 5, z) * (1 - 0.8 * smoothstep(last - 2.4, last, z)) * (0.62 + 0.5 * smoothstep(9, 13.5, z) + 0.13 * math.sin(z * 1.5) + 0.07 * math.sin(z * 3.3 + 1)))
    skin = lambda z, up: thick * min(1, up / grind(z)) + 0.035  # just off the steel
    zs = [lerp(first, last, k / 48) for k in range(49)]
    film = []
    for z in zs:
        half = [(skin(z, wide(z) * u) - 0.03 * (u == 1), low(z) + wide(z) * u, z) for u in (1, 0.85, 0.4)] + [(0.03, low(z) - 0.03, z)]
        film.append(half + [(-x, y, q) for x, y, q in reversed(half)])
    parts.append(panel(loft(film, "wet", 0), 50))
    for z, long, rise in ((12.6, 5.2, 0.55), (15.4, 3.4, 0.9)) if cleaver else ((16.2, 4.0, 0.6),):
        for s in (-1, 1):
            up = lambda u: wide(z) * 0.8 * (1 - u) + (wide(z) + rise) * u
            run = [(s * skin(z - long * u, up(u)), low(z - long * u) + up(u), z - long * u) for u in (0, 0.25, 0.5, 0.75, 0.92, 1)]
            parts.append(panel(tube(run, [(a * (0.6 + 0.4 * size), b * 0.8) for a, b in ((0.34, 0.08), (0.17, 0.08), (0.12, 0.08), (0.13, 0.09), (0.2, 0.11), (0.08, 0.05))], "wet", up=(1, 0, 0), exact=8), 80))
    drop = 11.4 if cleaver else 16.8
    y = low(drop)
    parts.append(panel(tube([(0, y + 0.1, drop), (0, y - 0.3 * size, drop), (0, y - 0.62 * size, drop), (0, y - 0.85 * size, drop), (0, y - 1.0 * size, drop)], [k * (0.5 + 0.5 * size) for k in (0.3, 0.13, 0.19, 0.2, 0.06)], "wet", exact=10), 80))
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
    "revolver": revolver, "shotgun": shotgun, "shotgun_quad": lambda: shotgun(True), "lewis": lewis, "lewis_big": lambda: lewis(True),
    "launcher": launcher, "launcher_quad": lambda: launcher(True), "machete": machete, "cleaver": lambda: machete(True), "rocket": rocket, "bits": bits,
}
