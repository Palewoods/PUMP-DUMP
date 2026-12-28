"""The first-person weapons, each held in the dead man's hands. Moving pieces are separate objects whose
names the game looks for (Barrels, Cylinder, Drum...), turning about the points it expects.

They are plain, well-used tools: no bones on them, and nothing standing up that would need explaining."""
from lib import *
from remains import blob

HINGE = (0, -1, 0.6)
CYLINDER = (0, 0.1, 0.8)
BREAK = (0, -1.85, 3.1)  # where the revolver's front half tips down
MAG = (0, -1.2, 1.4)  # the top of the rifle's magazine
BOLT = (0.8, 0.42, 3.2)
# How the revolver's cylinder and the rifle are turned, to the player, in the middle of a reload: the hands that
# come in are built to reach them from the lower left of the screen.
TIPPED = ry(-14) @ rx(-16) @ rz(-12) @ ry(-17) @ rx(-4) @ rz(-9) @ rx(58)
RAISED = ry(-24) @ rx(-16) @ rz(-30)
ROCKET = (0, 1.5, -5)
TORN = dict(torn=True)
# Which way the arm lies that brings each load, with the gun held as it is by then: hands come and go along these, so
# they never have to pass through the gun.
SHELL_ARM = (ry(-24) @ rx(-6) @ rz(-27) @ ry(-10) @ rx(-5) @ rx(37)).transposed() @ V(-6, -12, -14)
ROCKET_ARM = V(-7, -8, -12)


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


def finish(pieces, name, size=1024, views=None, at=(7.5, -8, 14), scale=1.0):
    """Bake, preview, export. `pieces`: {object name: object}."""
    objs = list(pieces.values())
    for i, o in enumerate(objs):  # apart, or the pieces that swap places cast shade on each other
        o.location.x += 300 * i
    bake(objs, os.path.join(MODELS, name), size, 0.07, 0.8, [], 0.16, dusty=False, real=True)
    for i, o in enumerate(objs):
        o.location.x -= 300 * i
    preview(name, objs, views or (("eye", at, scale), (1.3, 0.8, -1.3, 0.5), (-1.5, 0.5, 0.6, 0.55)), 640)
    export(objs, name)
    save_blend(name)


def pistol_hand(centre, name, wrist, elbow, index, axis=(0, -0.92, -0.38), size=(1.15, 0.9)):
    return Hand(centre, axis, (0.35, 0.25, -1), (1, 0, 0), size, wrist, elbow, sweep=(235, 250, 250, 240), start=62,
                index=index, thumb=(-55, -165), thumb_rise=1.6).build(name)


# ---- revolver ----

def revolver():
    """An old open-top: no strap over the cylinder, a brass frame, a long eight-sided barrel. The whole front half
    tips down on a hinge under the cylinder to load it."""
    frame_ = slab([(-2.7, 0.2, 0.3), (-2.65, 1.2, 0.5), (-1.7, 1.85, 0.5), (-0.74, 1.7, 0.3), (-0.74, -1.66, 0.2), (2.4, -1.66, 0.2), (3.4, -1.42, 0.35), (3.75, -1.95, 0.4), (3.2, -2.4, 0.4), (-0.2, -2.35, 0.3), (-1.4, -1.95, 0.4), (-2.6, -1.9, 0.5), (-3.3, -0.9, 0.5)], -0.74, 0.74, "blued", 0.14, lambda z, y: 1 if z > -0.8 else lerp(1, 0.52, max(0, min(1, (y + 0.4) / 1.6))))
    cut(frame_, box((0, -1.6, 3.4), (0.96, 1.3, 1.7), "blued", edge=0))
    panel(frame_, 40)
    shield = turned((0, 0.1, -1.35), (0, 0.1, -0.72), [(0.0, 0.9), (0.12, 1.3), (0.3, 1.52), (0.5, 1.6), (0.63, 1.6)], "blued", 28)
    parts = [frame_, shield, turned((0, 0.1, -0.74), (0, 0.1, -0.68), [(0, 0.62), (0.06, 0.6)], "chrome", 18), cyl((0, 0.1, -0.7), (0, 0.1, -0.66), 0.34, "black", 14)]
    parts += [turned((-0.86, -1.85, 3.1), (0.86, -1.85, 3.1), [(0, 0.24), (0.1, 0.34), (1.62, 0.34), (1.72, 0.24)], "chrome", 14)]
    parts += [circle((0, -2.4, -0.75), 1.2, (0.26, 0.15), "gilt", 172, 372), trigger(-2.05, -0.7, 1.0)]
    # The catch that lets it open: a button, flush under the thumb.
    parts += [turned((-0.7, 0.35, -1.75), (-0.98, 0.35, -1.75), [(0, 0.34), (0.2, 0.34), (0.28, 0.24)], "chrome", 12)]
    for x in (-1, 1):
        for y, z in ((-1.35, -2.3), (-2.02, 1.0)):
            parts += screw((x * 0.72, y, z), x, 0.21)
    # The grip: walnut, swept back like a plough handle, brass down the back and under it.
    keys = [(0, -1.0, -2.65, 0.7, 0.85), (0, -2.0, -3.05, 0.88, 0.88), (0, -3.3, -3.6, 0.86, 0.95), (0, -4.6, -4.4, 0.98, 1.15), (0, -5.6, -5.4, 1.12, 1.65)]
    parts += [rod(keys, "wood", 14), rod([(0, y - 0.02, z - 0.16, 0.3, d * 1.02) for _, y, z, _, d in keys], "gilt", 12)]
    parts += [panel(tube([(0, -5.45, -5.3), (0, -5.75, -5.5), (0, -5.95, -5.65)], [(1.2, 1.7), (1.22, 1.74), (1.0, 1.45)], "gilt", up=(0, 0, 1), exact=14), 50)]
    for x in (-1, 1):
        parts += screw((x * 0.84, -2.7, -3.35), x, 0.26)
    parts += pistol_hand((0, -2.85, -3.5), "revolver hand", (1.0, -3.4, -7.4), (4.5, -10.5, -19),
                         [(1.25, -1.5, -3.2), (1.4, -1.6, -2.1), (1.1, -1.95, -1.0), (0.35, -2.35, -0.55)])

    # The front half: a deep lug round the cylinder's pin, a wedge through it, and the barrel along the top.
    y = 1.02
    front = [slab([(2.24, 1.5, 0.2), (5.4, 1.5, 0.3), (6.0, 0.4, 0.5), (5.5, -1.0, 0.7), (4.0, -1.44, 0.5), (2.24, -1.44, 0.3)], -0.68, 0.68, "blued", 0.12), turned((-0.46, -1.85, 3.1), (0.46, -1.85, 3.1), [(0, 0.5), (0.92, 0.5)], "blued", 16), box((0, -1.55, 3.1), (0.9, 0.6, 0.8), "blued", edge=0)]
    front += [chamfer(box((0, -0.15, 4.0), (1.9, 0.34, 0.95), "chrome", edge=0), 0.08), *screw((-0.68, 0.55, 3.0), -1, 0.2), *screw((0.68, 0.55, 3.0), 1, 0.2)]
    front += [turned((0, y, 2.24), (0, y, 15.4), [(0, 0.7), (0.1, 0.8), (2.6, 0.76), (13.0, 0.62), (13.16, 0.56), (13.16, 0.38), (11.5, 0.36)], "blued", 8, 30), cyl((0, y, 14.6), (0, y, 14.62), 0.37, "black", 12)]
    front += [turned((0, y, 13.6), (0, y, 14.8), [(0, 0.62), (0.02, 0.74), (1.18, 0.74), (1.2, 0.62)], "gilt", 16)]
    front += [turned((0, -0.4, 5.6), (0, -0.2, 12.2), [(0, 0.42), (4.2, 0.36), (4.3, 0.26), (5.6, 0.26), (5.65, 0.4), (6.4, 0.4), (6.6, 0.22)], "blued", 14), slab([(11.3, -0.2, 0.1), (11.9, -0.2, 0.1), (12.0, 0.4), (11.2, 0.4)], -0.18, 0.18, "gilt", 0.05)]
    front += [turned((0, 0.1, -1.3), (0, 0.1, 2.6), [(0, 0.16), (0.2, 0.29), (3.9, 0.29)], "chrome", 14)]
    front += [slab([(13.9, 1.6), (14.1, 2.05, 0.08), (14.4, 2.05, 0.08), (14.6, 1.6)], -0.09, 0.09, "gilt", 0.03)]  # a low blade for a sight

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
    loader += Hand((0, 0.1, -2.05), back @ V(-1, 0.15, 0), held.normalized() + V(0, 0, -0.3), back @ V(0, 1, 0.3), (0.95, 0.9), wrist, wrist + held, sweep=(105, 112, 112, 105),
                   start=30, thumb=(-40, -95), thumb_rise=0.6).build("loading hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "Barrels": join(front, "Barrels", BREAK), "Cylinder": join([drum], "Cylinder", CYLINDER), "Rounds": join(rounds, "Rounds", CYLINDER), "Loader": join(loader, "Loader", CYLINDER), **spent}, "Revolver", 2048)


# ---- shotgun ----

def shotgun(quad=False, held=True):
    """Not `held`: only the gun's parts, for somebody else to hold."""
    xs = (-1.86, -0.62, 0.62, 1.86) if quad else (-0.62, 0.62)
    w = 2.46 if quad else 1.2
    barrels = []
    for x in xs:
        barrels += [turned((x, 0, 0), (x, 0, 30), [(0, 0.42), (0, 0.66), (2.2, 0.65), (6, 0.56), (29.2, 0.48), (29.8, 0.48), (30, 0.45), (30, 0.4), (26, 0.4)], "blued", 24), cyl((x, 0, 0.01), (x, 0, -0.03), 0.42, "black", 16), cyl((x, 0, 28), (x, 0, 28.02), 0.41, "black", 16)]
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2
        barrels += [slab([(0, 0.66), (29.7, 0.5), (29.7, 0.2), (0, 0.2)], m - 0.17, m + 0.17, "blued", 0.05), box((m, -0.4, 14.7), (0.4, 0.34, 29.2), "blued", edge=0)]
    barrels += [blob((0, 0.6, 29.2), 0.13, "gilt", 12)]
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
    parts += [turned((-w - 0.1, -0.95, 0.1), (w + 0.1, -0.95, 0.1), [(0, 0.18), (0.08, 0.25), (2 * w + 0.12, 0.25), (2 * w + 0.2, 0.18)], "blued", 16)]
    seams(parts[0], ((0, 0.82, -1.15), (2 * w - 0.7, 0.26, 0.09)), *(((s * w, -0.4, -1.15), (0.18, 2.2, 0.09)) for s in (-1, 1)))
    for s in (-1, 1):  # lock plates
        parts += [slab([(-1.4, 0.28, 0.25), (-3.4, 0.36, 0.4), (-5.2, -0.42, 0.35), (-3.8, -1.3, 0.4), (-1.4, -1.3, 0.25)], *sorted((s * (w - 0.5), s * (w + 0.08))), "blued", 0.06, narrow), *screw((s * (w + 0.05), -0.45, -2.1), s, 0.2)]
    # No hammers: a clean top, with only the lever that opens it lying flush along the tang.
    parts += [slab([(-2.3, 0.8, 0.1), (-2.3, 0.98, 0.1), (-3.4, 0.86, 0.3), (-4.6, 0.62, 0.15), (-4.6, 0.46, 0.1), (-3.4, 0.68, 0.2)], -0.2, 0.2, "blued", 0.06)]
    parts += [circle((0, -2.1, -3.6), 1.25, (0.24, 0.14), "blued", 170, 378), trigger(-1.6, -3.0, 1.05), trigger(-1.6, -3.9, 1.05)]
    # A leather carrier on the left with the next shells in it.
    left = -w * 0.98
    parts += [slab([(0.1, 0.4, 0.2), (0.1, -1.2, 0.2), (-3.5, -1.2, 0.2), (-3.5, 0.35, 0.2)], left - 0.18, left + 0.05, "leather", 0.06)]
    for k in range(4):
        z, x = -0.42 - k * 0.88, left - 0.48
        parts += [moved(o, (x, -0.55, z), rx(-90)) for o in shell((0, 0, -0.75), 2.1, 0.35)]
        parts += [panel(tube([(left + 0.1, -0.45, z + s * 0.46) if q == 0 else (x - 0.38, -0.45, z + s * 0.2) for s, q in ((-1, 0), (-1, 1), (1, 1), (1, 0))], [(0.08, 0.38)] * 4, "leather", up=(0, 1, 0), exact=6), 40)]
    stock = rod([(0, -0.5, -5.1, 1.02, 0.95), (0, -1.05, -7.0, 0.82, 0.88), (0, -1.65, -9.6, 0.86, 1.1), (0, -2.45, -13.5, 0.95, 1.65), (0, -3.3, -19, 1.0, 2.25)], "wood", 16, (0, 1, 0))
    parts += [stock, slab([(-18.8, -1.1, 0.3), (-18.8, -5.5, 0.3), (-19.6, -5.6, 0.4), (-19.6, -1.1, 0.4)], -1.04, 1.04, "blued", 0.14)]
    if not held:
        return parts + barrels
    parts += Hand((0, -1.2, -7.2), (0, -0.26, -1), (1, 0.35, 0), (0, -1, 0), (0.9, 1.0), (2.4, -3.1, -11.6), (5.2, -9.6, -23), sweep=(215, 240, 240, 230), start=54,
                  index=[(1.45, -1.25, -5.5), (1.45, -1.75, -4.5), (0.9, -2.2, -3.8), (0.28, -2.35, -3.6)], thumb=(-55, -165), thumb_rise=0.9).build("shotgun hand")
    hand = Hand((0, -0.7, 8.2), (0, 0, -1), (-0.15, -1, 0), (1, 0, 0), (0.95, w * 0.94), (-2.6, -4.0, 3.2), (-13.5, -9, -9), sweep=(155, 160, 160, 155), start=42,
                thumb=(-60, -128), thumb_rise=0.4).build("fore hand", **TORN)
    shells = [o for x in xs for o in shell((x, 0, 0.3), 2.9, 0.44)]
    # That arm has to come from the lower left of the screen, with the gun broken open and tipped over.
    held = SHELL_ARM
    wrist = V(-3, 2, -1.6) + held.normalized() * 3.8  # out past the shell holder before it drops
    shell_hand = Hand((0, 0, -0.7), (-1, 0, 0), (0, 0.35, -1), (0, 1, 0), (0.62, 0.66), wrist, wrist + held, sweep=(112, 118, 118, 112), start=34,
                   thumb=(-35, -80), thumb_rise=0.5).build("shell hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "Barrels": join(barrels, "Barrels", HINGE), "Shells": join(shells, "Shells", HINGE), "ShellHand": join(shell_hand, "ShellHand", HINGE),
            "ForeHand": join(hand, "ForeHand", (0, -2.7, 9.5))}, "ShotgunQuad" if quad else "Shotgun", 2048, at=(4.6, -5.2, 13))


# ---- Galil ----

def rifle(big=False):
    """A worn Galil: a plain black steel box under a pressed cover, a wooden handguard, a folding stock of steel tube
    and a long curved magazine. The upgrade tapes a second magazine to the first."""
    w = 0.8
    parts = [slab([(-5.9, -0.2, 0.3), (-5.7, 0.5, 0.2), (5.0, 0.5, 0.15), (5.0, -1.1, 0.2), (-2.4, -1.2, 0.15), (-5.6, -1.15, 0.3)], -w, w, "blued", 0.1)]
    # The cover over the works, rounded, with ribs pressed across it.
    arch = lambda z, k=1.0: [(math.cos(t) * 0.74 * k, 0.42 + math.sin(t) * 0.78 * k, z) for t in (math.pi * j / 12 for j in range(13))]
    parts.append(panel(loft([arch(-5.6, 0.8), arch(-5.4), arch(4.7), arch(4.8, 0.94)], "blued", 0), 40))
    parts += [panel(loft([arch(z - 0.22, 0.98), arch(z - 0.12, 1.05), arch(z + 0.12, 1.05), arch(z + 0.22, 0.98)], "blued", 0), 40) for z in (-2.6, -0.8, 3.6)]
    for s in (-1, 1):
        parts += [slab([(-0.3, -0.25, 0.15), (2.9, -0.25, 0.15), (2.9, -0.85, 0.15), (-0.3, -0.85, 0.15)], s * w - 0.05, s * w + 0.05, "blued", 0.04)]  # the pressing over the magazine
        for y, z in ((-0.75, -4.7), (-0.8, -1.7), (-0.35, 4.3)):
            parts += screw((s * (w - 0.02), y, z), s, 0.17, "blued")
    parts += [box((w, 0.42, 1.0), (0.07, 0.24, 5.4), "black", edge=0), slab([(-4.0, -0.15, 0.1), (-1.6, -0.3, 0.12), (-1.6, -0.55, 0.12), (-3.9, -0.55, 0.15)], -w - 0.09, -w, "blued", 0.03)]  # the handle's slot; the safety
    parts += [slab([(-5.3, 1.0), (-5.2, 1.5, 0.1), (-4.5, 1.5, 0.1), (-4.3, 1.0)], -0.36, 0.36, "blued", 0.07), box((0, 1.5, -4.85), (0.2, 0.12, 0.9), "black", edge=0)]
    y = 0.05
    parts += [turned((0, y, 4.8), (0, y, 24.6), [(0, 0.5), (10, 0.45), (19.8, 0.4)], "blued", 18), turned((0, 0.92, 4.8), (0, 0.92, 15.4), [(0, 0.4), (0.2, 0.44), (9.2, 0.44), (9.3, 0.36), (10.6, 0.36)], "blued", 16)]
    parts += [slab([(14.9, 1.3, 0.2), (16.4, 1.3, 0.3), (17.2, -0.4, 0.3), (15.3, -0.4, 0.3)], -0.4, 0.4, "blued", 0.12)]
    parts += [slab([(15.4, 1.2), (15.5, 1.75, 0.15), (16.0, 1.75, 0.15), (16.2, 1.2)], s * 0.3 - 0.06, s * 0.3 + 0.06, "blued", 0.03) for s in (-1, 1)] + [turned((0, 1.2, 15.8), (0, 1.62, 15.8), [(0, 0.09), (0.42, 0.07)], "blued", 8)]
    parts += [turned((0, y, 24.2), (0, y, 27.0), [(0, 0.5), (0.1, 0.58), (2.5, 0.58), (2.8, 0.5), (2.8, 0.3), (1.6, 0.28)], "blued", 18), cyl((0, y, 25.8), (0, y, 25.82), 0.29, "black", 12)]
    for k in range(6):
        a = math.radians(60 * k + 30)
        parts.append(box((math.cos(a) * 0.56, y + math.sin(a) * 0.56, 25.6), (0.1, 0.17, 1.4), "black", rot=rz(math.degrees(a)), edge=0))
    # The handguard: one block of wood, fat enough to fill a hand, in a steel collar.
    fore = slab([(5.4, 0.62, 0.3), (13.7, 0.5, 0.4), (14.2, -0.7, 0.5), (12.0, -1.35, 0.8), (5.4, -1.3, 0.3)], -0.98, 0.98, "wood", 0.3)
    seams(fore, *((((s * 0.98, h, 9.6), (0.14, 0.12, 5.6)) for s in (-1, 1) for h in (-0.05, -0.5))))
    parts += [fore, slab([(4.9, 0.7, 0.2), (5.5, 0.7, 0.2), (5.5, -1.38, 0.3), (4.9, -1.38, 0.3)], -1.02, 1.02, "blued", 0.1)]
    # The stock: two steel tubes off a hinge, and a butt plate.
    parts += [slab([(-5.7, 0.3, 0.2), (-6.7, 0.2, 0.3), (-6.7, -1.2, 0.3), (-5.7, -1.1, 0.2)], -0.6, 0.6, "blued", 0.12)]
    for line in ([(0, -0.15, -6.4), (0, -0.4, -10), (0, -0.75, -15.6)], [(0, -0.9, -6.4), (0, -1.7, -8.4), (0, -3.6, -12.6), (0, -4.4, -15.4)]):
        parts.append(panel(tube(line, [0.36] * len(line), "blued", exact=12), 60))
    parts.append(slab([(-15.3, -0.1, 0.3), (-15.3, -5.0, 0.3), (-15.9, -5.1, 0.25), (-15.9, 0.0, 0.25)], -0.62, 0.62, "blued", 0.14))
    parts += [circle((0, -1.95, -1.4), 1.2, (0.24, 0.1), "blued", 172, 372), trigger(-1.2, -1.3, 1.2)]
    parts += [rod([(0, -1.0, -3.2, 0.72, 1.0), (0, -2.4, -3.6, 0.74, 0.92), (0, -3.7, -4.1, 0.76, 0.96), (0, -4.9, -4.6, 0.8, 1.05)], "wood", 14)]
    parts += pistol_hand((0, -3.0, -3.9), "rifle hand", (1.0, -3.6, -8.0), (4.5, -11, -19), [(1.2, -1.65, -3.6), (1.35, -1.6, -2.5), (1.05, -1.85, -1.5), (0.35, -2.2, -1.15)], size=(1.05, 0.9))
    hand = Hand((0, -0.4, 9.4), (0, 0, -1), (-0.15, -1, 0), (1, 0, 0), (0.98, 1.0), (-2.6, -4.0, 4.4), (-13.5, -9, -9), sweep=(150, 155, 155, 150), start=42,
                thumb=(-60, -128), thumb_rise=0.4).build("rifle fore hand", **TORN)

    # The magazine curves forwards as it goes down.
    deep = 6.6
    on = lambda u, dy=0.0: V(0, MAG[1] + 0.3 - deep * u + dy, MAG[2] + 2.3 * u ** 1.7)

    def magazine(dx=0.0, dy=0.0):
        rings = []
        for k in range(13):
            c, ahead = on(k / 12, dy), (on(min(1, k / 12 + 0.02)) - on(max(0, k / 12 - 0.02))).normalized()
            fore_ = V(0, -ahead.z, ahead.y) * (-1 if ahead.y < 0 else 1)  # square to the curve, to the front
            rings.append([c + V(dx + x, 0, 0) + fore_ * z for x, z in ((0.46, 0.85), (0.3, 1.1), (-0.3, 1.1), (-0.46, 0.85), (-0.46, -0.95), (-0.34, -1.1), (0.34, -1.1), (0.46, -0.95))])
        out = [panel(loft(rings, "blued", 0), 30)]
        for s in (-1, 1):
            for z in (-0.45, 0.4):
                out.append(panel(tube([on(u, dy) + V(dx + s * 0.46, 0, z) for u in (0.16, 0.3, 0.45, 0.6, 0.75, 0.92)], [(0.07, 0.15)] * 6, "blued", up=(1, 0, 0), exact=8), 60))
        foot = on(1, dy)
        out.append(moved(chamfer(box((0, 0, 0), (1.12, 0.26, 2.5), "blued", edge=0), 0.07), foot + V(dx, 0, 0), rx(-30)))
        return out + [turned(on(0, dy) + V(dx, 0.1, -0.9), on(0, dy) + V(dx, 0.1, 1.0), [(0, 0.24), (1.3, 0.24), (1.45, 0.16), (1.9, 0.04)], "gilt", 10)]
    mag = magazine()
    if big:
        mag += magazine(-1.0, -0.9)
        for u in (0.42, 0.66):  # bound together with cloth tape
            c = on(u, -0.3)
            mag.append(moved(chamfer(box((0, 0, 0), (2.12, 0.95, 2.45), "canvas", edge=0), 0.16), c + V(-0.5, 0, 0), rx(-10 - 24 * u)))
    # The hand that swaps it, coming up from the lower left of the screen.
    held = RAISED.transposed() @ V(-8, -13, -6)
    grip = on(0.62) + V(-0.5 if big else 0, 0, 0)
    wrist = grip + V(-1.6, -1.0, -1.2) + held.normalized() * 2.4
    swap = Hand(grip, (0, 1, -0.35), (-1, 0, -0.15), (0, 0.3, 1), (1.12 if big else 0.62, 1.3), wrist, wrist + held, sweep=(165, 175, 175, 165), start=45,
                thumb=(-55, -125), thumb_rise=0.6).build("magazine hand", **TORN)
    # And that hand again, over the top of the gun with its fingers hooked in front of the handle.
    wrist = V(-2.7, 1.5, 3.4)
    haul = Hand((0, 0.15, 4.75), (0, 0, 1), (-0.45, 1, 0), (1, 0.1, 0), (1.3, 1.1), wrist, wrist + held, sweep=(128, 134, 130, 120), start=20,
                thumb=(-45, -105), thumb_rise=1.5).build("bolt hand", **TORN)
    x, up, back = BOLT
    bolt = [panel(tube([(x - 0.2, up, back), (x + 0.2, up, back), (x + 0.4, up + 0.06, back), (x + 0.46, up + 0.22, back)], [0.15, 0.15, 0.17, 0.15], "blued", exact=10), 60)]  # short and black, tucked in under the line of the cover
    finish({"Frame": join(parts, "Frame"), "ForeHand": join(hand, "ForeHand", (0, -0.4, 9.4)), "Magazine": join(mag, "Magazine", MAG), "MagazineHand": join(swap, "MagazineHand", MAG), "Bolt": join(bolt, "Bolt", BOLT), "BoltHand": join(haul, "BoltHand", BOLT)}, "RifleBig" if big else "Rifle", 2048, at=(8, -8, 13), scale=0.9)


# ---- rocket launcher ----

def rocket_parts(at=(0, 1.5, -5), k=1.0, fine=True):
    """A rocket pointing forwards, `at` its middle: a steel warhead with a fuse in its nose, on a painted tin body."""
    x, y, z = at
    p = lambda dz: (x, y, z + dz * k)
    n = 16 if fine else 10
    parts = [turned(p(4.4), p(7.4), [(0, 1.36 * k), (0.5 * k, 1.4 * k), (1.6 * k, 1.12 * k), (2.6 * k, 0.6 * k), (3.0 * k, 0.4 * k)], "olive", n)]
    parts += [turned(p(7.2), p(8.7), [(0, 0.42 * k), (0.5 * k, 0.42 * k), (0.55 * k, 0.24 * k), (1.4 * k, 0.2 * k), (1.5 * k, 0.05)], "gilt", n)]
    parts += [turned(p(3.0), p(4.6), [(0, 1.02 * k), (0.2 * k, 1.42 * k), (1.0 * k, 1.5 * k), (1.3 * k, 1.36 * k), (1.35 * k, 0.8 * k)], "gilt", n)]
    parts += [turned(p(-4.5), p(3.2), [(0, 0.6 * k), (0.5 * k, 0.88 * k), (6.6 * k, 0.92 * k), (7.6 * k, 1.1 * k)], "red", n), turned(p(0.4), p(1.3), [(0, 0.9 * k), (0.02, 0.98 * k), (0.88 * k, 0.98 * k), (0.9 * k, 0.9 * k)], "yellow", n), turned(p(-5.6), p(-4.4), [(0, 0.98 * k), (0.2 * k, 0.94 * k), (1.1 * k, 0.5 * k)], "blued", n), cyl(p(-5.55), p(-5.5), 0.8 * k, "black", 12)]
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
        parts += [turned((x, y, 14.4), (x, y, 19.2), [(0, r * 0.7), (1.0, r * 0.72), (3.0, r * 0.5), (4.2, r * 0.22), (4.8, 0.05)], "red", 18)]  # the next one, showing at the mouth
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
    parts += [blob((side, top + 0.4, 1.0), (0.84, 0.84, 0.5), "eyewhite", 14), blob((side - 0.05, top + 0.42, 0.6), (0.42, 0.42, 0.16), "paint_blue", 12), blob((side - 0.05, top + 0.42, 0.48), (0.2, 0.2, 0.09), "black", 10)]
    parts += pistol_hand((0, low - 2.4, -1.55), "launcher hand", (1.2, low - 3.3, -5.6), (4.5, -11, -17), [(1.2, low - 1.1, -1.1), (1.3, low - 1.1, 0.1), (0.95, low - 1.4, 0.9), (0.3, low - 1.7, 1.15)],
                         axis=(0, -1, -0.15), size=(1.05, 0.9))
    hand = Hand((0, low - 2.4, 8), (0, -1, -0.05), (-0.45, 0, -1), (-1, 0, 0), (1.0, 0.9), (-2.2, low - 3.4, 4), (-13.5, -10, -8), sweep=(225, 240, 240, 230), start=60,
                thumb=(-55, -160), thumb_rise=1.4).build("launcher fore hand", **TORN)
    rocket = rocket_parts(ROCKET, 0.95 if not quad else 0.85)
    rocket_hand = Hand((0, 1.5, -10.4), (0, 1, 0), (-0.2, 0, -1), (1, 0, 0.2), (0.9, 1.3), (-3, -1, -15), V(-3, -1, -15) + ROCKET_ARM, sweep=(110, 118, 118, 108), start=32, thumb=(-45, -105),
                   thumb_rise=0.8).build("rocket hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "ForeHand": join(hand, "ForeHand", (0, -2.8, 8)), "Rocket": join(rocket, "Rocket", ROCKET), "RocketHand": join(rocket_hand, "RocketHand", ROCKET)},
           "LauncherQuad" if quad else "Launcher", 2048, at=(12, -7, 11), scale=0.7)


# ---- ritual knife ----

def knife(grand=False):
    """What they opened you up with, minutes ago: a hand-forged double-edged dagger of a real one's size, the edge
    nicked and the steel dirty. The grand one is longer and wavy. The blood is painted (`spilt` in weather.py)."""
    grip = [(0.45, -1.75, 0.5, 0.6), (-0.6, -1.75, 0.58, 0.8), (-2.2, -1.82, 0.64, 0.9), (-3.8, -1.98, 0.6, 0.84), (-5.4, -2.2, 0.52, 0.7), (-6.0, -2.3, 0.55, 0.74)]
    rows = curve(grip, 0.2)
    along = lambda z: [float(np.interp(z, [q[0] for q in rows], [q[k] for q in rows])) for k in (1, 2, 3)]
    parts = [panel(tube([(0, q[1], q[0]) for q in rows], [(q[2], q[3]) for q in rows], "leather", up=(0, 1, 0), exact=20), 60)]
    # One leather thong wound round and round it, not quite evenly.
    turns, wound, size = 13, [], []
    for i in range(turns * 14 + 1):
        t = i / (turns * 14)
        z = lerp(0.1, -5.7, t) + 0.05 * math.sin(t * 40)
        y, across, up = along(z)
        a = math.tau * i / 14
        wound.append((math.cos(a) * (across + 0.02), y + math.sin(a) * (up + 0.02), z))
        size.append((0.11, 0.19 + 0.03 * math.sin(t * 57)))
    parts.append(panel(tube(wound, size, "leather", up=(0, 0, 1), exact=8), 60))
    # Black iron, hammered: a cap where the tang is peened over, and a slim bar for the guard.
    parts += [turned((0, -2.29, -5.8), (0, -2.42, -6.75), [(0, 0.6), (0.08, 0.72), (0.3, 0.8), (0.55, 0.74), (0.75, 0.5), (0.82, 0.26), (0.92, 0.22), (0.95, 0.12)], "usediron", 22, 50)]
    middle, tip = -1.75, 14.5 if grand else 11.0
    guard = [(0, middle + h, z) for h, z in ((-1.95, 0.98), (-1.75, 0.84), (-1.2, 0.6), (-0.6, 0.5), (0, 0.48), (0.6, 0.5), (1.2, 0.58), (1.8, 0.82), (2.05, 1.0))]
    parts.append(panel(tube(guard, [(0.2, 0.13), (0.27, 0.17), (0.24, 0.17), (0.33, 0.2), (0.42, 0.23), (0.33, 0.2), (0.25, 0.17), (0.28, 0.17), (0.2, 0.12)], "usediron", up=(1, 0, 0), exact=14), 60))
    parts.append(panel(tube([(0, middle, 0.6), (0, middle, 0.8), (0, middle, 0.95)], [(0.3, 0.62), (0.26, 0.58), (0.15, 0.5)], "usediron", up=(0, 1, 0), exact=16), 50))
    half = ((0.6, 0.5), (1.6, 0.56), (tip * 0.4, 0.74), (tip * 0.62, 0.76), (tip * 0.78, 0.62), (tip * 0.92, 0.3), (tip, 0.015))
    rows = curve(half, 0.08)
    wave = lambda z: 0.27 * math.sin(z * 1.5) * smoothstep(1.5, 4, z) * (1 - smoothstep(tip - 4, tip, z)) if grand else 0
    rng = random.Random(5)
    nicks = [[(rng.uniform(2, tip - 1), rng.uniform(0.03, 0.09), rng.uniform(0.06, 0.16)) for _ in range(7)] for _ in range(2)]
    chip = lambda z, s: max(d * max(0, 1 - abs(z - at) / w) for at, d, w in nicks[s]) + 0.008 * math.sin(z * 9 + s) + 0.006 * math.sin(z * 23 + 2 * s)
    body, edges = [], ([], [])
    for z, w in rows:
        y, g, k = middle + wave(z), min(0.2, w * 0.4), min(1, w / 0.45)  # g: how far in the edge is ground
        side = [(0.055 * k, w - g), (0.115 * k, 0.17 * k), (0.06 * k, 0.07 * k), (0.06 * k, -0.07 * k), (0.115 * k, -0.17 * k), (0.055 * k, g - w)]
        body.append([(x, y + h, z) for x, h in side] + [(-x, y + h, z) for x, h in reversed(side)])
        for i, s in enumerate((1, -1)):
            out = w - chip(z, i) * k
            edges[i].append([(0.057 * k, y + s * (w - g - 0.01), z), (0.003, y + s * out, z), (-0.003, y + s * out, z), (-0.057 * k, y + s * (w - g - 0.01), z)])
    parts += [panel(loft(body, "usedsteel", 0), 25)] + [panel(loft(ring, "usededge", 0), 20) for ring in edges]
    parts += Hand((0, -1.95, -3.1), (0, -0.05, -1), (1, 0.3, 0), (0, -1, 0), (0.75, 1.0), (2.0, -4.2, -8), (4.5, -10.5, -20), sweep=(235, 245, 245, 235), start=58, thumb=(-55, -165),
                  thumb_rise=1.3).build("knife hand")
    finish({"Frame": join(parts, "Frame")}, "KnifeGrand" if grand else "Knife", 2048, at=(9.5, -7, 13))


def smoothstep(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---- odds and ends: things that fly ----

def rocket():
    finish({"Rocket": join(rocket_parts((0, 0, 0), fine=False), "Rocket")}, "RocketShot", 512, views=((1, 0.4, 0.8), (-1, 0.4, -1)))


def bits():
    """Spent shells and casings, and the grappling hook: four forged claws."""
    case = join([turned((0, 0, -0.4), (0, 0, 1.8), [(0, 0.56), (2.0, 0.6), (2.2, 0.66), (2.1, 0.45)], "red", 10), turned((0, 0, -1.4), (0, 0, -0.4), [(0, 0.76), (0.2, 0.76), (0.25, 0.62), (1.0, 0.62)], "gilt", 10)], "ShellCase")
    casing = join([turned((0, 0, -0.8), (0, 0, 0.7), [(0, 0.38), (0.12, 0.38), (0.16, 0.28), (0.24, 0.32), (1.1, 0.32), (1.3, 0.24), (1.5, 0.24)], "gilt", 8)], "Casing")
    hook = [turned((0, 0, -7), (0, 0, -0.6), [(0, 0.5), (0.3, 0.85), (1.2, 0.85), (1.5, 0.6), (5.0, 0.6), (5.4, 1.0), (6.4, 0.9)], "blued", 12), circle((0, 0, -8), 1.1, 0.3, "chrome", 0, 360, 14, 6)]
    for k in range(4):
        joints = [(0, 0.5, -1.4), (0, 2.6, 0.4), (0, 3.5, 3.0), (0, 2.7, 5.2)]
        path = [V(*q) for q in joints]
        claw = [panel(tube([path[0], path[0].lerp(path[1], 0.5), path[1], path[1].lerp(path[2], 0.5), path[2], path[2].lerp(path[3], 0.5), path[3]], [0.42, 0.4, 0.4, 0.36, 0.32, 0.22, 0.03], "blued", exact=8), 60)]
        hook += [moved(o, rot=rz(90 * k + 45)) for o in claw]
    finish({"ShellCase": case, "Casing": casing, "Hook": join(hook, "Hook")}, "Bits", 512, views=((1, 0.4, 0.3), (-0.6, 0.6, 1)))


ALL = {
    "revolver": revolver, "shotgun": shotgun, "shotgun_quad": lambda: shotgun(True), "rifle": rifle, "rifle_big": lambda: rifle(True),
    "launcher": launcher, "launcher_quad": lambda: launcher(True), "knife": knife, "knife_grand": lambda: knife(True), "rocket": rocket, "bits": bits,
}
