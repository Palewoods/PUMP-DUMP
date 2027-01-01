"""The first-person weapons, each held in the dead man's hands. Moving pieces are separate objects whose
names the game looks for (Barrels, Cylinder, Drum...), turning about the points it expects.

They are plain, well-used tools: no bones on them, and nothing standing up that would need explaining. All the guns are
from one stretch of the Cold War, about 1960 to 1980. The knife is older than any of them."""
from lib import *
from remains import blob

HINGE = (0, -1.15, 2.3)  # what the double barrel breaks open on, and the four-barrel
QUAD_HINGE = (0, -2.0, 1.1)
CYLINDER = (0, 0.1, 0.8)
CRANE = (-0.3, -1.3, 0.8)  # what the revolver's cylinder swings out on, to the left
SWUNG = 80  # degrees
MAG = (0, -1.2, 1.4)  # the top of the rifle's magazine
BOLT = (0.8, 0.42, 3.2)
# How the revolver's cylinder and the rifle are turned, to the player, in the middle of a reload: the hands that
# come in are built to reach them from the lower left of the screen.
TIPPED = ry(-14) @ rx(-16) @ rz(-12) @ ry(-17) @ rx(-4) @ rz(-9) @ rx(58)
RAISED = ry(-24) @ rx(-16) @ rz(-30)
ROCKET = (0, 1.5, -5)
MUZZLE = (0, 1.5, 12)  # of the RPG, where the rocket goes in
TORN = dict(torn=True)
# Which way the arm lies that brings each load, with the gun held as it is by then: hands come and go along these, so
# they never have to pass through the gun.
SHELL_ARM = (ry(-24) @ rx(-6) @ rz(-27) @ ry(-10) @ rx(-5) @ rx(37)).transposed() @ V(-6, -12, -14)
ROCKET_ARM = V(-7, -8, -12)
# How the RPG is turned to be loaded: its nose up and across you, so the other hand can reach it.
ACROSS = ry(-50) @ rx(-26) @ rz(-8)
WARHEAD_ARM = ACROSS.transposed() @ V(-5, -15, -11)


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


def finish(pieces, name, size=1024, views=None, at=(7.5, -8, 14), scale=1.0, prints=()):
    """Bake, preview, export. `pieces`: {object name: object}. `prints`: what's stamped on the first."""
    objs = list(pieces.values())
    for i, o in enumerate(objs):  # apart, or the pieces that swap places cast shade on each other
        o.location.x += 300 * i
    bake(objs, os.path.join(MODELS, name), size, 0.07, 0.8, list(prints), 0.16, dusty=False, real=True)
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
    """A six-inch service magnum: a solid frame with a strap over the cylinder, a full lug under a ribbed barrel, and a
    cylinder that swings out to the left on a crane."""
    top = 0.86  # the barrel, in line with the uppermost chamber
    frame_ = slab([(-1.95, 0.9, 0.3), (-1.3, 1.76, 0.3), (3.5, 1.76, 0.15), (3.5, -0.4, 0.15), (2.95, -1.32, 0.4), (2.3, -1.52, 0.2), (-0.4, -1.52, 0.2), (-1.5, -1.8, 0.4), (-2.6, -1.9, 0.5), (-3.2, -0.9, 0.5), (-2.75, 0.2, 0.5)], -0.5, 0.5, "deepblue", 0.11, lambda z, y: 1 if z > -0.9 else lerp(1, 0.6, max(0, min(1, (y + 0.4) / 1.6))))
    cut(frame_, box((0, 0.1, 0.83), (1.6, 2.64, 2.95), "deepblue", edge=0))
    panel(frame_, 40)
    shield = turned((0, 0.1, -1.25), (0, 0.1, -0.66), [(0.12, 0.8), (0.2, 1.02), (0.34, 1.14), (0.48, 1.2), (0.59, 1.2)], "deepblue", 28)
    parts = [frame_, shield, cyl((0, 0.1, -0.68), (0, 0.1, -0.64), 0.2, "black", 12)]
    parts += [circle((0, -2.1, -0.4), 1.12, (0.17, 0.12), "deepblue", 172, 372), trigger(-1.62, -0.35, 1.0, "deepblue")]
    # The hammer, down, its slim spur curling back, and the latch the thumb pulls to let the cylinder out.
    parts += [slab([(-1.75, 0.6, 0.1), (-1.6, 1.3, 0.12), (-1.95, 1.5, 0.2), (-2.5, 1.5, 0.15), (-2.95, 1.68, 0.06), (-3.0, 1.54, 0.05), (-2.55, 1.2, 0.2), (-2.25, 0.5, 0.1)], -0.13, 0.13, "deepblue", 0.04)]
    parts += [slab([(-1.35, 0.3, 0.12), (-2.0, 0.22, 0.15), (-2.05, -0.12, 0.15), (-1.4, -0.1, 0.12)], -0.6, -0.4, "deepblue", 0.05)]
    for x, y, z in ((1, -1.25, -2.2), (1, -1.38, 1.9), (-1, -1.25, -2.2)):
        parts += screw((x * 0.46, y, z), x, 0.13, "deepblue")
    # The barrel: a slab-sided lug as long as it is, a rib along the top with slots under it, and low sights.
    parts += [turned((0, top, 3.2), (0, top, 12.9), [(0, 0.54), (0.15, 0.58), (9.4, 0.55), (9.62, 0.5), (9.66, 0.32), (8.4, 0.28)], "deepblue", 24, 30), cyl((0, top, 12.0), (0, top, 12.02), 0.29, "black", 14)]
    parts += [slab([(3.3, 0.7, 0.1), (12.3, 0.7, 0.1), (12.75, 0.15, 0.4), (12.3, -0.24, 0.3), (3.3, -0.32, 0.15)], -0.35, 0.35, "deepblue", 0.13)]
    rib = slab([(3.0, 1.78, 0.1), (12.6, 1.74, 0.12), (12.6, 1.3, 0.05), (3.0, 1.3, 0.05)], -0.19, 0.19, "deepblue", 0.04)
    for z in (4.7, 6.7, 8.7):
        cut(rib, box((0, 1.53, z), (1.2, 0.16, 1.4), "black", edge=0))
    parts += [panel(rib, 40), slab([(10.9, 1.7), (12.0, 2.18, 0.12), (12.45, 2.18, 0.08), (12.55, 1.7)], -0.07, 0.07, "deepblue", 0.02)]
    # The back sight: a leaf lying along the strap, and a thin blade standing up at the end of it with a notch to look through.
    blade = slab([(-1.3, 1.7), (-1.3, 2.24, 0.03), (-1.08, 2.24, 0.03), (-1.08, 1.7)], -0.36, 0.36, "deepblue", 0.02)
    cut(blade, box((0, 2.2, -1.2), (0.15, 0.2, 1), "black", edge=0))
    parts += [panel(blade, 30), slab([(-1.3, 1.7), (-1.3, 1.88, 0.03), (0.1, 1.84, 0.05), (0.4, 1.7)], -0.24, 0.24, "deepblue", 0.03)]
    # The grip: two walnut panels, wide at the foot, with the frame showing between them.
    keys = [(0, -0.9, -2.65, 0.5, 0.8), (0, -2.0, -3.0, 0.62, 0.84), (0, -3.3, -3.5, 0.66, 0.95), (0, -4.7, -4.2, 0.74, 1.22), (0, -5.7, -4.75, 0.8, 1.45), (0, -5.95, -4.9, 0.66, 1.25)]
    parts += [rod(keys, "woodup", 16), rod([(0, y, z - 0.14, 0.2, d * 1.04) for _, y, z, _, d in keys[:-1]], "deepblue", 12)]
    for x in (-1, 1):
        parts += screw((x * 0.63, -3.0, -3.4), x, 0.18, "honed")
    parts += pistol_hand((0, -2.85, -3.5), "revolver hand", (1.0, -3.4, -7.4), (4.5, -10.5, -19),
                         [(0.98, -1.45, -3.2), (1.05, -1.5, -2.0), (0.82, -1.75, -0.75), (0.3, -2.05, -0.2)], size=(0.93, 0.86))

    # The crane: a leaf of the frame below the cylinder, the arm up to its middle, and the rod that throws the empties out.
    crane = [slab([(2.35, -0.2, 0.2), (3.2, -0.2, 0.2), (3.15, -0.8, 0.2), (2.85, -1.28, 0.3), (2.35, -1.34, 0.2)], -0.52, 0.2, "deepblue", 0.08), turned((0, 0.1, 2.05), (0, 0.1, 3.2), [(0, 0.4), (1.1, 0.32)], "deepblue", 16), turned((0, 0.1, 3.1), (0, 0.1, 8.0), [(0, 0.17), (4.2, 0.17), (4.25, 0.27), (4.8, 0.27), (4.9, 0.18)], "honed", 14)]

    # The cylinder: fluted, with a stop notch over each chamber.
    ring = [(math.cos(t) * 0.76, 0.1 + math.sin(t) * 0.76) for t in (math.radians(60 * k + 30) for k in range(6))]
    drum = turned((0, 0.1, -0.52), (0, 0.1, 2.12), [(0, 1.14), (0.06, 1.24), (2.4, 1.24), (2.56, 1.18), (2.64, 1.07)], "deepblue", 36)
    for k, (x, h) in enumerate(ring):
        cut(drum, cyl((x, h, -0.8), (x, h, 1.9), 0.31, "black", 14))
        a = math.radians(60 * k)
        out = V(math.cos(a), math.sin(a), 0)
        cut(drum, turned(V(0, 0.1, 0.75) + out * 1.47, V(0, 0.1, 2.6) + out * 1.42, [(0, 0.05), (0.2, 0.28), (0.45, 0.37), (1.9, 0.39)], "deepblue", 16))
        up = V(x, h - 0.1, 0).normalized()
        cut(drum, box(V(0, 0.1, -0.1) + up * 1.26, (0.2, 0.2, 0.3), "black", rot=rz(math.degrees(math.atan2(up.y, up.x))), edge=0))
    panel(drum, 34)
    case = lambda x, h: [turned((x, h, -0.66), (x, h, 0.9), [(0, 0.31), (0.05, 0.36), (0.14, 0.36), (0.16, 0.285), (1.5, 0.285), (1.56, 0.22)], "gilt", 14), cyl((x, h, -0.68), (x, h, -0.64), 0.14, "chrome", 8)]
    spent = {f"Spent{k}": join(case(x, h), f"Spent{k}", (x, h, 0.1)) for k, (x, h) in enumerate(ring)}
    rounds = [o for x, h in ring for o in (*case(x, h), turned((x, h, 0.85), (x, h, 1.7), [(0, 0.275), (0.3, 0.25), (0.65, 0.15), (0.85, 0.05)], "chrome", 12))]
    # The left hand brings six at once, in a speed loader: a black drum with a steel knob.
    loader = [turned((0, 0.1, -1.35), (0, 0.1, -0.7), [(0, 0.85), (0.1, 1.08), (0.5, 1.08), (0.65, 0.98)], "deepblue", 20), turned((0, 0.1, -2.4), (0, 0.1, -1.35), [(0, 0.42), (0.1, 0.55), (0.6, 0.52), (0.8, 0.34), (1.05, 0.34)], "honed", 14)]
    back = TIPPED.transposed()
    held = back @ V(-9, -15, -1)
    wrist = V(0, 0.1, -2.4) + held.normalized() * 3.6
    loader += Hand((0, 0.1, -2.05), back @ V(-1, 0.15, 0), held.normalized() + V(0, 0, -0.3), back @ V(0, 1, 0.3), (0.95, 0.9), wrist, wrist + held, sweep=(105, 112, 112, 105),
                   start=30, thumb=(-40, -95), thumb_rise=0.6).build("loading hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "Crane": join(crane, "Crane", CRANE), "Cylinder": join([drum], "Cylinder", CYLINDER), "Rounds": join(rounds, "Rounds", CYLINDER), "Loader": join(loader, "Loader", CYLINDER), **spent}, "Revolver", 2048)


# ---- shotgun ----

def carrier(left, z=0.1):
    """A leather holder laced to the left side of a gun, with the next four shells in it."""
    parts = [slab([(z, 0.4, 0.2), (z, -1.2, 0.2), (z - 3.6, -1.2, 0.2), (z - 3.6, 0.35, 0.2)], left - 0.18, left + 0.05, "leather", 0.06)]
    for k in range(4):
        at, x = z - 0.52 - k * 0.88, left - 0.48
        parts += [moved(o, (x, -0.55, at), rx(-90)) for o in shell((0, 0, -0.75), 2.1, 0.35)]
        parts += [panel(tube([(left + 0.1, -0.45, at + s * 0.46) if q == 0 else (x - 0.38, -0.45, at + s * 0.2) for s, q in ((-1, 0), (-1, 1), (1, 1), (1, 0))], [(0.08, 0.38)] * 4, "leather", up=(0, 1, 0), exact=6), 40)]
    return parts


def shell_hand(y=0.0):
    """The one that brings the next shells. Its arm has to come from the lower left of the screen, with the gun broken
    open and tipped over."""
    wrist = V(-3, 2 + y, -1.6) + SHELL_ARM.normalized() * 3.8  # out past the shell holder before it drops
    return Hand((0, y, -0.7), (-1, 0, 0), (0, 0.35, -1), (0, 1, 0), (0.62, 0.66), wrist, wrist + SHELL_ARM, sweep=(112, 118, 118, 112), start=34,
                thumb=(-35, -80), thumb_rise=0.5).build("shell hand", **TORN)


def shotgun(held=True):
    """A Model 311, the plain farm double sold by the million until the eighties: a flat-sided box of case-hardened steel
    with nothing on it but two pins, a ball behind each barrel, one long guard round both triggers, and a full wooden
    fore-end. The shells on its side are somebody's own idea. Not `held`: only the gun's parts, for somebody else to hold."""
    xs, w = (-0.62, 0.62), 1.14
    barrels = []
    for x in xs:
        s = math.copysign(1, x)
        barrels += [turned((x, 0, 0), (x * 0.86, -0.02, 30), [(0, 0.42), (0, 0.65), (2.2, 0.63), (5, 0.55), (12, 0.48), (29.7, 0.45), (30, 0.42), (30, 0.38), (26, 0.38)], "blued", 24), cyl((x, 0, 0.01), (x, 0, -0.03), 0.42, "black", 16), cyl((x * 0.87, -0.02, 28), (x * 0.87, -0.02, 28.02), 0.39, "black", 16)]
    # A raised rib between them, its top left dull so it doesn't shine in your eye, and a bead at the end.
    rib = slab([(0.1, 0.76, 0.05), (2.5, 0.72), (29.6, 0.56, 0.05), (29.6, 0.1), (0.1, 0.2)], -0.19, 0.19, "gunmetal", 0.04)
    barrels += [rib, box((0, -0.38, 14.9), (0.36, 0.34, 29.2), "blued", edge=0), blob((0, 0.62, 29.2), 0.12, "gilt", 12)]
    barrels += [slab([(0.05, -0.4), (0.05, -1.35, 0.15), (1.5, -1.35, 0.3), (1.7, -0.4)], -0.21, 0.21, "blued", 0.04)]  # the lump that locks it shut
    # The fore-end: full and squared, deeper than the barrels, rounded off at the tip, on a steel shoe that turns round the pin.
    fore = loft([[(x * 1.06 * wide, -0.16 - y * deep, z) for x, y in ((-1, 0), (-1.06, 0.3), (-1.0, 0.66), (-0.72, 0.95), (-0.3, 1.04), (0.3, 1.04), (0.72, 0.95), (1.0, 0.66), (1.06, 0.3), (1, 0), (0, -0.1))] for z, wide, deep in curve(((3.0, 0.98, 1.42), (4.4, 1.0, 1.5), (8, 1.0, 1.46), (11, 0.95, 1.3), (12.6, 0.86, 1.02), (13.2, 0.7, 0.66), (13.45, 0.45, 0.3)), 0.25)], "wood", 0)
    barrels += [panel(fore, 50), slab([(2.35, -0.4, 0.1), (3.1, -0.4), (3.1, -1.66, 0.1), (2.6, -1.68, 0.3)], -w * 0.96, w * 0.96, "blued", 0.1)]
    # The action: slab sides, square in front, sloping off behind the balls into the wrist.
    narrow = lambda z, y: 1 if z > -1.6 else lerp(1, 0.76, min(1, (-1.6 - z) / 3.2))
    action = slab([(0, 0.5, 0.06), (0, -0.68, 0.04), (2.1, -0.68, 0.2), (2.72, -1.1, 0.4), (2.35, -1.72, 0.45), (-3.0, -1.74, 0.6), (-4.7, -1.5, 0.3), (-4.85, 0.24, 0.2), (-3.2, 0.5, 0.6), (-1.2, 0.72, 0.5)], -w, w, "casehard", 0.13, narrow)
    cut(action, box((0, -1.0, 0.95), (0.52, 1.0, 1.9), "casehard", edge=0))
    parts = [panel(action, 40)]
    for x in xs:
        parts += [turned((x, 0.0, -1.35), (x, 0.0, 0.0), [(0.12, 0.12), (0.2, 0.34), (0.45, 0.52), (0.85, 0.62), (1.35, 0.65)], "casehard", 24)]
    parts += [turned((-w - 0.05, -1.15, 2.3), (w + 0.05, -1.15, 2.3), [(0, 0.24), (0.06, 0.3), (2 * w + 0.04, 0.3), (2 * w + 0.1, 0.24)], "blued", 16)]
    for s in (-1, 1):
        parts += [o for z, y, r in ((-1.5, -1.05, 0.13), (-3.5, -0.62, 0.11)) for o in screw((s * (w * narrow(z, y) - 0.02), y, z), s, r, "blued")]
    # The lever that opens it, lying back along the top with a pad for the thumb, and the safety behind it on the tang.
    parts += [slab([(-1.35, 0.62), (-1.45, 0.86, 0.1), (-2.6, 0.78, 0.4), (-3.7, 0.72, 0.1), (-4.25, 0.58, 0.1), (-4.2, 0.36), (-2.6, 0.5)], -0.36, 0.36, "blued", 0.05, lambda z, y: float(np.interp(z, (-4.25, -4.0, -3.5, -2.4, -1.6, -1.3), (0.7, 0.95, 0.9, 0.42, 0.8, 0.7))))]
    parts += [slab([(-4.5, 0.3), (-4.6, 0.42, 0.1), (-7.2, -0.06, 0.1), (-7.4, -0.3)], -0.24, 0.24, "casehard", 0.04), slab([(-5.0, 0.3), (-5.05, 0.5, 0.05), (-5.8, 0.36, 0.05), (-5.8, 0.12)], -0.17, 0.17, "blued", 0.03)]
    guard = curve([(0, -1.72, -1.5), (1, -2.45, -1.7), (2, -3.15, -2.5), (3, -3.36, -3.6), (4, -3.1, -4.8), (5, -2.3, -5.7), (6, -2.02, -6.4), (7, -2.18, -7.6)], 0.12)
    parts += [panel(tube([(0, y, z) for _, y, z in guard], [(0.24, 0.09)] * len(guard), "blued", up=(1, 0, 0), exact=8), 60), trigger(-1.6, -2.9, 1.1), trigger(-1.6, -3.9, 1.05)]
    parts += carrier(-w * 0.98)
    # Straight-grained and plain: a slim wrist, a shallow pistol grip, and a dark plate on the butt.
    stock = rod([(0, -0.62, -4.7, 0.9, 0.9), (0, -1.05, -6.9, 0.78, 0.86), (0, -1.62, -8.9, 0.82, 1.15), (0, -1.98, -10.3, 0.86, 1.34), (0, -2.25, -12.2, 0.9, 1.42), (0, -3.25, -19, 0.98, 2.3)], "wood", 18, (0, 1, 0))
    parts += [stock, slab([(-18.8, -1.0, 0.3), (-18.8, -5.5, 0.3), (-19.5, -5.6, 0.4), (-19.5, -1.0, 0.4)], -1.0, 1.0, "rubber", 0.14)]
    if not held:
        return parts + barrels
    parts += Hand((0, -1.2, -7.2), (0, -0.26, -1), (1, 0.35, 0), (0, -1, 0), (0.86, 0.98), (2.4, -3.1, -11.6), (5.2, -9.6, -23), sweep=(215, 240, 240, 230), start=54,
                  index=[(1.42, -1.25, -5.5), (1.42, -1.75, -4.5), (0.9, -2.2, -3.8), (0.28, -2.35, -3.6)], thumb=(-55, -165), thumb_rise=0.9).build("shotgun hand")
    hand = Hand((0, -0.74, 8.2), (0, 0, -1), (-0.15, -1, 0), (1, 0, 0), (0.94, 1.12), (-2.6, -4.0, 3.2), (-13.5, -9, -9), sweep=(155, 160, 160, 155), start=42,
                thumb=(-60, -128), thumb_rise=0.4).build("fore hand", **TORN)
    shells = [o for x in xs for o in shell((x, 0, 0.3), 2.9, 0.44)]
    finish({"Frame": join(parts, "Frame"), "Barrels": join(barrels, "Barrels", HINGE), "Shells": join(shells, "Shells", HINGE), "ShellHand": join(shell_hand(), "ShellHand", HINGE),
            "ForeHand": join(hand, "ForeHand", (0, -2.7, 9.5))}, "Shotgun", 2048, at=(4.6, -5.2, 13))


def shotgun_quad():
    """A Liberator, the third kind: four short shotgun barrels in a square, drawn up in the sixties to be dropped by the
    thousand to people who had never held a gun, and never made in any number. A hunched steel body with a plate let into each side, a lever to open it, and a
    second grip out by the muzzles. It's been given the double barrel's shell holder."""
    mid = -0.32
    axes = [(x, y) for x in (-0.56, 0.56) for y in (-1.0, 0.36)]
    soft = lambda v: math.copysign(abs(v) ** 0.45, v)
    ring = lambda w, h, z: [(soft(math.cos(t)) * w, mid + soft(math.sin(t)) * h, z) for t in (math.tau * (i + 0.5) / 40 for i in range(40))]
    barrels = []
    for x, y in axes:
        barrels += [turned((x, y, 0), (x, y, 15.6), [(0, 0.38), (0, 0.5), (2.4, 0.5), (2.6, 0.48), (15.45, 0.46), (15.6, 0.43), (15.6, 0.38), (12, 0.38)], "blued", 24), cyl((x, y, 0.01), (x, y, -0.03), 0.38, "black", 16), cyl((x, y, 13.4), (x, y, 13.42), 0.39, "black", 16)]
    # What holds the four together: the block they're set in, a plate near the muzzles, a strap for the second grip.
    barrels += [panel(loft([ring(*r) for r in ((1.12, 1.17, 0.03), (1.17, 1.23, 0.1), (1.17, 1.23, 1.9), (1.13, 1.18, 2.3), (1.05, 1.1, 2.4))], "blued", 0), 40)]
    barrels += [panel(loft([ring(*r) for r in ((1.08, 1.2, z), (1.14, 1.27, z + 0.06), (1.14, 1.27, z + long - 0.06), (1.08, 1.2, z + long))], "blued", 0), 40) for z, long in ((14.3, 0.55), (10.7, 1.5))]
    barrels += [slab([(14.35, 0.9), (14.4, 1.18, 0.05), (14.75, 1.18, 0.05), (14.8, 0.9)], -0.07, 0.07, "blued", 0.02), *(slab([(14.3, 0.9), (14.25, 1.24, 0.15), (14.9, 1.24, 0.15), (14.85, 0.9)], *sorted((s * 0.24, s * 0.32)), "blued", 0.02) for s in (-1, 1))]
    fore = [(0, -1.5, 11.5, 0.6, 1.0), (0, -2.1, 11.35, 0.64, 0.86), (0, -3.6, 10.9, 0.66, 0.84), (0, -5.2, 10.35, 0.72, 0.98), (0, -5.5, 10.25, 0.6, 0.84)]
    barrels += [rod(fore, "rubber", 16)]
    # The body: one smooth hump, thinner towards the back, and a tray under the barrels that they turn on.
    narrow = lambda z, y: 1 if z > -2.6 else lerp(1, 0.74, min(1, (-2.6 - z) / 3.4))
    hump = [(-0.04, 0.95, 0.08), (-0.04, -1.56, 0.02), (1.2, -1.56, 0.1), (1.75, -1.85, 0.3), (1.5, -2.5, 0.4), (-0.4, -2.42, 0.4), (-2.4, -2.3, 0.4), (-5.5, -2.5, 0.4), (-6.2, -1.3, 0.8), (-5.7, 0.45, 1.3), (-3.4, 1.22, 1.3), (-1.0, 1.12, 0.6)]
    parts = [slab(hump, -1.16, 1.16, "blued", 0.36, narrow), turned((-1.24, *QUAD_HINGE[1:]), (1.24, *QUAD_HINGE[1:]), [(0, 0.26), (0.08, 0.34), (2.4, 0.34), (2.48, 0.26)], "blued", 16)]
    parts += [turned((x, y, -0.06), (x, y, 0.0), [(0, 0.5), (0.05, 0.5)], "honed", 20) for x, y in axes]
    for s in (-1, 1):
        parts += [slab([(-0.7, 0.7, 0.2), (-1.2, -1.9, 0.2), (-4.9, -2.0, 0.3), (-4.5, 0.5, 0.4)], *sorted((s * 0.9, s * 1.23)), "darksteel", 0.05, narrow)]
        parts += [o for z, y in ((-1.1, 0.4), (-1.55, -1.6), (-4.45, -1.65), (-4.15, 0.2)) for o in screw((s * 1.21 * narrow(z, y), y, z), s, 0.15, "blued")]
    # The lever, a long flat arm lying down the right side; and a block with a notch to look through.
    parts += [turned((1.1, -0.45, -2.2), (1.5, -0.45, -2.2), [(0, 0.5), (0.3, 0.5), (0.4, 0.4)], "blued", 20), panel(tube([(1.38, -0.45, -2.2), (1.31, -0.3, -3.4), (1.17, -0.1, -4.6), (1.09, 0.05, -5.3), (1.05, 0.1, -5.6)], [(0.34, 0.1), (0.27, 0.1), (0.27, 0.1), (0.38, 0.11), (0.28, 0.1)], "blued", up=(1, 0, 0), exact=10), 60)]
    sight = slab([(-2.1, 1.0), (-2.1, 1.5, 0.08), (-1.2, 1.5, 0.15), (-0.9, 1.0)], -0.34, 0.34, "blued", 0.04)
    cut(sight, box((0, 1.5, -1.5), (0.14, 0.26, 2), "black", edge=0))
    parts += [panel(sight, 30), circle((0, -2.9, -1.1), 1.02, (0.22, 0.1), "blued", 160, 392), trigger(-2.3, -1.15, 1.0)]
    keys = [(0, -2.0, -3.7, 0.7, 1.1), (0, -2.9, -3.95, 0.7, 0.92), (0, -4.2, -4.4, 0.7, 0.92), (0, -5.8, -5.05, 0.74, 1.08), (0, -6.7, -5.4, 0.78, 1.16), (0, -6.95, -5.5, 0.62, 0.96)]
    parts += [rod(keys, "rubber", 18)] + [o for s in (-1, 1) for y, z in ((-3.1, -4.4), (-6.0, -5.2)) for o in screw((s * 0.66, y, z), s, 0.14, "honed")]
    parts += carrier(-1.2, -0.5)
    parts += pistol_hand((0, -4.05, -4.35), "shotgun hand", (1.0, -4.6, -8.2), (4.5, -11.5, -19.5), [(0.98, -2.65, -3.8), (1.05, -2.6, -2.7), (0.82, -2.75, -1.75), (0.3, -2.95, -1.35)], size=(0.95, 0.88))
    hand = Hand((0, -3.7, 10.85), (0, -1, -0.32), (-0.45, 0, -1), (-1, 0, 0), (0.9, 0.78), (-2.3, -4.7, 6.8), (-13.5, -10, -5), sweep=(225, 240, 240, 230), start=60,
                thumb=(-55, -160), thumb_rise=1.4).build("fore hand", **TORN)
    shells = [o for x, y in axes for o in shell((x, y, 0.3), 2.9, 0.41)]
    finish({"Frame": join(parts, "Frame"), "Barrels": join(barrels, "Barrels", QUAD_HINGE), "Shells": join(shells, "Shells", QUAD_HINGE), "ShellHand": join(shell_hand(mid), "ShellHand", QUAD_HINGE),
            "ForeHand": join(hand, "ForeHand", (0, -2.7, 9.5))}, "ShotgunQuad", 2048, at=(4.6, -5.2, 13))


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
    parts += [rod([(0, -1.0, -3.2, 0.72, 1.0), (0, -2.4, -3.6, 0.74, 0.92), (0, -3.7, -4.1, 0.76, 0.96), (0, -4.9, -4.6, 0.8, 1.05)], "woodup", 14)]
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

def rocket_parts(at=(0, 1.5, -5), k=1.0, flying=False):
    """A rocket pointing forwards, `at` where its fat head meets the thin motor behind it: a cone at both ends of the head
    and a fuse on its nose. `flying`: with its fins sprung open, and fewer sides."""
    x, y, z = at
    p = lambda dz: (x, y, z + dz * k)
    n = 12 if flying else 26
    parts = [turned(p(0), p(10.4), [(0, 0.8 * k), (0.4 * k, 0.86 * k), (3.0 * k, 1.62 * k), (3.25 * k, 1.68 * k), (4.7 * k, 1.68 * k), (5.0 * k, 1.6 * k), (10.0 * k, 0.56 * k), (10.4 * k, 0.5 * k)], "olive", n)]
    parts += [turned(p(3.7), p(4.3), [(0, 1.66 * k), (0.03 * k, 1.72 * k), (0.57 * k, 1.72 * k), (0.6 * k, 1.66 * k)], "yellow", n)]
    parts += [turned(p(10.3), p(12.0), [(0, 0.5 * k), (0.25 * k, 0.52 * k), (0.3 * k, 0.36 * k), (1.3 * k, 0.3 * k), (1.6 * k, 0.2 * k), (1.7 * k, 0.04 * k)], "gilt", 12 if flying else 18)]
    parts += [turned(p(-6.5), p(0.2), [(0, 0.5 * k), (0.15 * k, 0.72 * k), (5.6 * k, 0.72 * k), (5.7 * k, 0.8 * k), (6.7 * k, 0.8 * k)], "olive", n), cyl(p(-6.52), p(-6.4), 0.45 * k, "black", 12)]
    for a in range(6):  # the motor breathes out round its waist
        t = math.radians(60 * a)
        parts.append(cyl(V(*p(-0.55)) + V(math.cos(t), math.sin(t), 0) * 0.7 * k, V(*p(-0.62)) + V(math.cos(t), math.sin(t), 0) * 0.84 * k, 0.16 * k, "black", 8))
    if flying:
        for a in range(4):
            fin = moved(slab([(-6.3, 0.6), (-7.6, 2.9, 0.1), (-6.6, 3.0, 0.1), (-5.0, 0.6)], -0.07, 0.07, "blued", 0.03), rot=rz(45 + 90 * a), scale=k)
            parts.append(moved(fin, by=at))
    return parts


def launcher():
    """An RPG-7: a thin steel tube with a wooden sleeve where the cheek goes, a bell at the back, two grips, and an optic
    on the left. The rocket sits in the muzzle with its head outside."""
    x, y, m = MUZZLE
    ring = lambda z, long, r, mat="blued": turned((0, y, z), (0, y, z + long), [(0, r - 0.1), (0.05, r), (long - 0.05, r), (long, r - 0.1)], mat, 28)
    parts = [turned((0, y, -3), (0, y, m), [(0, 0.86), (14.1, 0.86), (14.2, 0.98), (14.9, 0.98), (15.0, 0.92), (15.0, 0.76), (9, 0.76)], "blued", 28), cyl((0, y, 7), (0, y, 7.1), 0.76, "black", 18)]
    # Behind the sleeve it swells round the blast, pinches, and opens into the bell.
    parts += [turned((0, y, -25), (0, y, -13.5), [(0.6, 1.2), (0, 1.82), (0.1, 1.94), (0.4, 1.94), (0.6, 1.84), (3.4, 1.08), (4.4, 1.0), (5.2, 1.06), (6.4, 1.36), (9.6, 1.36), (10.5, 1.0), (11.5, 0.95)], "blued", 32), cyl((0, y, -24.2), (0, y, -24.1), 1.6, "black", 20)]
    # The sleeve: two halves of beech, dark with hands, with a gap between and steel at both ends.
    sleeve = turned((0, y, -13.6), (0, y, -2.6), [(0, 1.0), (0.2, 1.28), (1.2, 1.42), (5.5, 1.46), (9.8, 1.42), (10.8, 1.28), (11.0, 1.0)], "wood", 32, 50)
    for s in (-1, 1):
        cut(sleeve, box((s * 1.45, y, -8.1), (0.24, 0.1, 9.6), "black", edge=0))
    parts += [panel(sleeve, 40), ring(-13.9, 0.8, 1.36), ring(-3.1, 0.8, 1.36), ring(-8.6, 0.5, 1.52)]
    # Sights: only their low folded blocks, so nothing stands up.
    for z in (2.4, 9.4):
        parts += [ring(z, 1.0, 1.02), slab([(z + 0.05, y + 0.8), (z + 0.05, y + 1.22, 0.1), (z + 0.95, y + 1.22, 0.1), (z + 0.95, y + 0.8)], -0.36, 0.36, "blued", 0.06), box((0, y + 1.24, z + 0.5), (0.4, 0.05, 0.6), "black", edge=0)]
    # The box the trigger lives in, hung on two bands, and the grips.
    low = 0.3
    parts += [ring(-1.7, 0.6, 1.02), ring(1.5, 0.6, 1.02), slab([(-2.1, 0.95, 0.2), (2.5, 0.95, 0.2), (2.3, -0.2, 0.35), (0.6, -0.36, 0.2), (-2.0, -0.36, 0.3)], -0.52, 0.52, "blued", 0.12)]
    for s in (-1, 1):
        parts += [o for z in (-1.4, 1.7) for o in screw((s * 0.5, 0.35, z), s, 0.17, "blued")]
    parts += [rod([(0, low - 0.5, -1.4, 0.74, 1.0), (0, low - 2.4, -1.82, 0.76, 0.9), (0, low - 4.4, -2.5, 0.86, 1.1), (0, low - 4.7, -2.6, 0.7, 0.9)], "woodup", 16)]
    parts += [circle((0, low - 1.7, 1.0), 1.15, (0.26, 0.14), "blued", 172, 372), trigger(low - 0.7, 1.0, 1.1)]
    rear = -6.6
    parts += [ring(rear - 0.6, 1.2, 1.56), slab([(rear - 0.7, y - 1.3, 0.1), (rear + 0.7, y - 1.3, 0.1), (rear + 0.6, low - 0.7, 0.2), (rear - 0.6, low - 0.7, 0.2)], -0.5, 0.5, "blued", 0.1)]
    parts += [rod([(0, low - 0.6, rear, 0.72, 0.86), (0, low - 2.4, rear - 0.15, 0.8, 0.86), (0, low - 4.6, rear - 0.4, 0.78, 0.9), (0, low - 4.9, rear - 0.42, 0.6, 0.7)], "woodup", 16)]
    # The optic: a grey-green cast box on a rail, a rubber cup to the eye.
    side = -2.1
    parts += [slab([(-0.6, y + 0.4, 0.1), (3.2, y + 0.4, 0.1), (3.0, y - 0.5, 0.2), (-0.4, y - 0.5, 0.2)], -1.5, -0.7, "blued", 0.08), slab([(-1.6, y + 1.35, 0.3), (2.6, y + 1.35, 0.4), (3.6, y + 0.9, 0.3), (3.6, y - 0.5, 0.3), (-0.6, y - 0.7, 0.4), (-1.6, y - 0.1, 0.3)], side - 0.62, side + 0.62, "olive", 0.16)]
    parts += [turned((side, y + 0.62, -1.5), (side, y + 0.62, -3.5), [(0, 0.52), (0.7, 0.52), (0.75, 0.62), (1.4, 0.7), (2.0, 0.84), (2.0, 0.66), (1.2, 0.5)], "rubber", 20), blob((side, y + 0.62, -2.5), (0.5, 0.5, 0.12), "paint_blue", 14)]
    parts += [turned((side, y + 0.3, 3.4), (side, y + 0.3, 4.5), [(0, 0.6), (0.2, 0.68), (1.0, 0.68), (1.1, 0.6), (1.1, 0.5), (0.6, 0.48)], "blued", 20), blob((side, y + 0.3, 4.05), (0.5, 0.5, 0.12), "paint_blue", 14)]
    parts += [turned((side - 0.6, y + 0.45, 1.0), (side - 0.95, y + 0.45, 1.0), [(0, 0.4), (0.05, 0.46), (0.28, 0.46), (0.35, 0.38)], "blued", 16), box((side - 0.62, y - 0.15, 1.2), (0.06, 0.3, 1.6), "yellow", edge=0)]
    parts += pistol_hand((0, low - 2.4, -1.55), "launcher hand", (1.2, low - 3.3, -5.6), (4.5, -11, -17), [(1.15, low - 1.1, -1.1), (1.25, low - 1.1, 0.1), (0.95, low - 1.4, 0.9), (0.3, low - 1.7, 1.15)],
                         axis=(0, -1, -0.15), size=(1.0, 0.9))
    hand = Hand((0, low - 2.5, rear - 0.1), (0, -1, -0.05), (-0.45, 0, -1), (-1, 0, 0), (0.95, 0.86), (-2.4, low - 3.6, rear - 3.8), (-13.5, -11, rear - 14), sweep=(225, 240, 240, 230), start=60,
                thumb=(-55, -160), thumb_rise=1.4).build("launcher rear hand", **TORN)
    # Round the thin end of the head from below, to push it home and turn it till it catches.
    wrist = V(0, y, m + 1.4) + WARHEAD_ARM.normalized() * 4.0
    load = Hand((0, y, m + 1.4), (0, 0, 1), WARHEAD_ARM, (-1, 0, 0), (1.2, 1.2), wrist, wrist + WARHEAD_ARM, sweep=(165, 172, 172, 165), start=48, thumb=(-60, -135), thumb_rise=0.5).build("rocket hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "ForeHand": join(hand, "ForeHand", (0, -2.1, rear)), "Rocket": join(rocket_parts(MUZZLE), "Rocket", MUZZLE), "RocketHand": join(load, "RocketHand", MUZZLE)},
           "Launcher", 2048, at=(12, -7, 11), scale=0.6)


def flash():
    """An M202: four short barrels in a square olive box, a cover hanging down in front, and the trigger folded out below.
    A clip of four rockets goes in from behind."""
    tubes = [(x, y) for x in (-1.75, 1.75) for y in (-0.25, 3.25)]
    r, mid, half = 1.36, 1.5, 3.62
    square = lambda k, z: [(x * k, mid + y * k, z) for x, y in ((-1, -0.9), (-0.9, -1), (0.9, -1), (1, -0.9), (1, 0.9), (0.9, 1), (-0.9, 1), (-1, 0.9))]
    shell_ = panel(loft([square(half * k, z) for z, k in ((-10.5, 0.98), (-10.4, 1), (14.4, 1), (14.5, 0.98))], "olive", 0), 30)
    for x, y in tubes:
        cut(shell_, turned((x, y, -12), (x, y, 16), [(0, r), (28, r)], "black", 28))
    parts = [panel(shell_, 30)]
    for x, y in tubes:
        parts += [turned((x, y, 12.6), (x, y, 14.75), [(0, r - 0.02), (2.1, r - 0.02), (2.15, r + 0.12), (1.9, r + 0.14)], "blued", 24), turned((x, y, -10.75), (x, y, -8.5), [(0.15, r + 0.12), (0, r + 0.08), (0, r - 0.02), (2.2, r - 0.02)], "blued", 24)]
    # Pressed ribs down every side, steel hoops at both ends.
    for z, long in ((-10.9, 1.3), (1.6, 0.9), (13.4, 1.2)):
        hoop = loft([square(half * k, q) for q, k in ((z, 1.0), (z + 0.08, 1.045), (z + long - 0.08, 1.045), (z + long, 1.0))], "olive", 0)
        for x, y in tubes:
            cut(hoop, turned((x, y, z - 1), (x, y, z + long + 1), [(0, r), (long + 2, r)], "black", 28))
        parts.append(panel(hoop, 30))
    for s in (-1, 1):
        for h in (-1.6, 1.6):
            parts += [slab([(z0, mid + h + 0.32, 0.2), (z1, mid + h + 0.32, 0.2), (z1, mid + h - 0.32, 0.2), (z0, mid + h - 0.32, 0.2)], *sorted((s * (half - 0.05), s * (half + 0.13))), "olive", 0.06) for z0, z1 in ((-9, 1.0), (3.1, 12.8))]
        parts += [o for z in (-10.2, 2.05, 14.0) for h in (-2.6, 2.6) for o in screw((s * (half * 1.045 - 0.02), mid + h, z), s, 0.22, "blued")]
    parts += [slab([(5.2, mid + 0.75, 0.05), (10.6, mid + 0.75, 0.05), (10.6, mid + 0.35, 0.05), (5.2, mid + 0.35, 0.05)], -half - 0.03, -half + 0.05, "yellow", 0.01)]
    # The front cover, dropped open on its hinge; a carrying strap along the top.
    foot = mid - half
    parts += [turned((-2.6, foot - 0.1, 14.8), (2.6, foot - 0.1, 14.8), [(0, 0.2), (5.2, 0.2)], "blued", 12), slab([(14.75, foot - 0.2, 0.05), (15.1, foot - 0.2, 0.05), (16.2, foot - 5.6, 0.2), (15.8, foot - 5.7, 0.2)], -3.3, 3.3, "olive", 0.1)]
    parts += [panel(tube([(1.2, mid + half - 0.05, -8.6), (1.2, mid + half + 0.35, -7.4), (1.3, mid + half + 0.42, 0), (1.2, mid + half + 0.35, 9.6), (1.2, mid + half - 0.05, 11)], [(0.55, 0.1)] * 5, "canvas", up=(0, 1, 0), exact=8), 60)]
    # The sight: a flat box on the left, with a dark window at each end.
    side = -half - 0.75
    parts += [slab([(2.6, mid + 2.9, 0.3), (7.2, mid + 2.9, 0.3), (7.2, mid + 1.0, 0.2), (2.6, mid + 1.0, 0.2)], side - 0.55, side + 0.7, "blued", 0.12)] + [box((side, mid + 2.0, z), (0.75, 1.1, 0.06), "paint_blue", edge=0) for z in (2.57, 7.23)]
    # The trigger folds out from under it, on a frame of its own.
    low = foot - 0.3
    parts += [slab([(-3.2, low + 0.45, 0.2), (9.6, low + 0.45, 0.2), (9.0, low - 0.6, 0.4), (-2.8, low - 0.6, 0.4)], -0.85, 0.85, "blued", 0.14)]
    for z, lean in ((-1.4, 14), (8, 4)):
        parts += [rod([(0, low - 0.5, z, 0.78, 0.98), (0, low - 2.4, z - lean * 0.03, 0.8, 0.9), (0, low - 4.6, z - lean * 0.08, 0.92, 1.12)], "rubber", 14)]
    parts += [circle((0, low - 1.6, 1.0), 1.2, (0.28, 0.16), "blued", 172, 372), trigger(low - 0.7, 1.0, 1.15)]
    parts += pistol_hand((0, low - 2.4, -1.55), "launcher hand", (1.2, low - 3.3, -5.6), (4.5, -11, -17), [(1.2, low - 1.1, -1.1), (1.3, low - 1.1, 0.1), (0.95, low - 1.4, 0.9), (0.3, low - 1.7, 1.15)],
                         axis=(0, -1, -0.15), size=(1.05, 0.9))
    hand = Hand((0, low - 2.4, 8), (0, -1, -0.05), (-0.45, 0, -1), (-1, 0, 0), (1.0, 0.9), (-2.2, low - 3.4, 4), (-13.5, -10, -8), sweep=(225, 240, 240, 230), start=60,
                thumb=(-55, -160), thumb_rise=1.4).build("launcher fore hand", **TORN)
    # Four rockets on one plate.
    clip = [o for x, y in tubes for o in (turned((x, y, -11.2), (x, y, 4.0), [(0, 1.0), (0.1, 1.24), (15.0, 1.24), (15.2, 1.16)], "olive", 20), turned((x, y, 3.9), (x, y, 11.6), [(0, 1.16), (0.05, 1.26), (1.0, 1.26), (1.1, 1.18), (3.6, 1.06), (5.9, 0.74), (7.2, 0.36), (7.7, 0.05)], "red", 20), turned((x, y, 1.6), (x, y, 2.3), [(0, 1.2), (0.03, 1.29), (0.67, 1.29), (0.7, 1.2)], "yellow", 20))]
    clip += [panel(loft([square(2.9 * k, z) for z, k in ((-11.5, 0.97), (-11.4, 1), (-11.1, 1), (-11.0, 0.97))], "blued", 0), 30), rod([(0, mid - 1.3, -12.0, 0.45, 0.5), (0, mid, -12.2, 0.5, 0.5), (0, mid + 1.3, -12.0, 0.45, 0.5)], "rubber", 12)]
    rocket_hand = Hand((0, 1.5, -12.4), (0, 1, 0), (-0.2, 0, -1), (1, 0, 0.2), (0.7, 0.9), (-3, -1, -16.6), V(-3, -1, -16.6) + ROCKET_ARM, sweep=(150, 158, 158, 148), start=32, thumb=(-45, -105),
                   thumb_rise=0.8).build("rocket hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "ForeHand": join(hand, "ForeHand", (0, -2.8, 8)), "Rocket": join(clip, "Rocket", ROCKET), "RocketHand": join(rocket_hand, "RocketHand", ROCKET)},
           "LauncherQuad", 2048, at=(12, -7, 11), scale=0.7)


# ---- ritual knife ----

def blade_parts(grand=False):
    """What they opened you up with, minutes ago: a slim old dagger, black iron and worn steel. The guard is a crescent with a
    thorn on each side, and one of its horns has snapped off; the blade has a barb either side just above it, to make coming out
    worse than going in; the pommel is a spike. The edge is nicked, and the thong round the grip newer than the rest. The grand
    one is longer and wavy. The blood is painted (`spilt` in weather.py)."""
    grip = [(0.45, -1.75, 0.34, 0.42), (-0.6, -1.75, 0.38, 0.5), (-2.2, -1.82, 0.44, 0.6), (-3.8, -1.98, 0.42, 0.57), (-5.4, -2.2, 0.35, 0.46), (-6.0, -2.3, 0.36, 0.47)]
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
        size.append((0.08, 0.18 + 0.03 * math.sin(t * 57)))
    parts.append(panel(tube(wound, size, "leather", up=(0, 0, 1), exact=8), 60))
    # Black iron, hammered: a cap drawn out to a spike, and a guard no thicker than a finger bone.
    parts.append(turned((0, -2.27, -5.75), (0, -2.5, -7.5), [(0, 0.36), (0.1, 0.5), (0.3, 0.6), (0.52, 0.56), (0.72, 0.34), (1.1, 0.2), (1.75, 0.015)], "usediron", 8, 20))
    middle, tip = -1.75, 15.0 if grand else 11.6
    horn = [(0, 0.15, 0.34), (0.7, 0.2, 0.32), (1.3, 0.5, 0.29), (1.75, 1.0, 0.24), (1.97, 1.65, 0.16), (1.9, 2.5, 0.012)]
    for s, points in ((1, horn), (-1, [*horn[:3], (1.68, 0.92, 0.25), (1.8, 1.15, 0.2)])):
        parts.append(panel(tube([(0, middle + s * h, z) for h, z, _ in points], [(r, 0.62 * r + 0.004) for *_, r in points], "usediron", up=(1, 0, 0), exact=10), 60))
        parts.append(panel(tube([(0, middle + s * 1.35, 0.5), (0, middle + s * 1.9, 0.3), (0, middle + s * 2.4, -0.1)], [(0.24, 0.13), (0.13, 0.09), (0.012, 0.012)], "usediron", up=(1, 0, 0), exact=8), 60))
        # The barb: flat like the blade it comes off, swept back at the guard.
        parts.append(hull([(x, middle + s * h, z) for h, z, half in ((0.25, 4.7, 0.05), (0.25, 2.9, 0.07), (0.6, 3.25, 0.05), (1.05, 2.05, 0.008)) for x in (-half, half)], "usededge"))
    parts.append(panel(tube([(0, middle, -0.1), (0, middle, 0.1), (0, middle, 0.6), (0, middle, 1.0)], [(0.3, 0.42), (0.36, 0.48), (0.3, 0.42), (0.14, 0.3)], "usediron", up=(0, 1, 0), exact=14), 50))
    half = ((0.1, 0.38), (2.2, 0.4), (3.8, 0.54), (tip * 0.5, 0.46), (tip * 0.68, 0.52), (tip * 0.86, 0.29), (tip, 0.015))
    rows = curve(half, 0.08)
    wave = lambda z: 0.27 * math.sin(z * 1.5) * smoothstep(1.5, 4, z) * (1 - smoothstep(tip - 4, tip, z)) if grand else 0
    rng = random.Random(5)
    nicks = [[(rng.uniform(2, tip - 1), rng.uniform(0.03, 0.09), rng.uniform(0.06, 0.16)) for _ in range(7)] for _ in range(2)]
    chip = lambda z, s: max(d * max(0, 1 - abs(z - at) / w) for at, d, w in nicks[s]) + 0.008 * math.sin(z * 9 + s) + 0.006 * math.sin(z * 23 + 2 * s)
    body, edges = [], ([], [])
    for z, w in rows:
        y, g, k = middle + wave(z), min(0.24, w * 0.48), min(1, w / 0.4)  # g: how far in the edge is ground
        side = [(0.002, w - 0.03), (0.055 * k, w - g), (0.125 * k, 0), (0.055 * k, g - w)]  # a ridge down the middle
        body.append([(x, y + h, z) for x, h in side] + [(-x, y - h, z) for x, h in side])
        for i, s in enumerate((1, -1)):
            out = w - chip(z, i) * k
            edges[i].append([(0.057 * k, y + s * (w - g - 0.01), z), (0.003, y + s * out, z), (-0.003, y + s * out, z), (-0.057 * k, y + s * (w - g - 0.01), z)])
    parts += [panel(loft(body, "usedsteel", 0), 25)] + [panel(loft(ring, "usededge", 0), 20) for ring in edges]
    return parts


def knife(grand=False):
    parts = blade_parts(grand)
    parts += Hand((0, -1.95, -3.1), (0, -0.05, -1), (1, 0.3, 0), (0, -1, 0), (0.55, 0.72), (2.0, -4.2, -8), (4.5, -10.5, -20), sweep=(235, 245, 245, 235), start=58, thumb=(-55, -165),
                  thumb_rise=1.3).build("knife hand")
    finish({"Frame": join(parts, "Frame")}, "KnifeGrand" if grand else "Knife", 2048, at=(9.5, -7, 13))


def smoothstep(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---- odds and ends: things that fly ----

def rocket():
    finish({"Rocket": join(rocket_parts((0, 0, 0), 0.85, True), "Rocket")}, "RocketShot", 512, views=((1, 0.4, 0.8), (-1, 0.4, -1)))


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
    nail = join([turned((0, 0, -2.2), (0, 0, 0.6), [(0, 0.1), (0.04, 0.34), (0.16, 0.34), (0.22, 0.13), (2.8, 0.13)], "gilt", 8)], "Nail")  # head first, and most of it still showing
    finish({"ShellCase": case, "Casing": casing, "Nail": nail, "Hook": join(hook, "Hook")}, "Bits", 512, views=((1, 0.4, 0.3), (-0.6, 0.6, 1)))


ALL = {
    "revolver": revolver, "shotgun": shotgun, "shotgun_quad": shotgun_quad, "rifle": rifle, "rifle_big": lambda: rifle(True),
    "launcher": launcher, "launcher_quad": flash, "knife": knife, "knife_grand": lambda: knife(True), "rocket": rocket, "bits": bits,
}
