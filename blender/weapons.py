"""The first-person weapons, each held in the zombie's hands. Moving pieces are separate objects whose
names the game looks for (Barrels, Cylinder, Drum...), turning about the points it expects."""
from lib import *

HINGE = (0, -1, 0.6)
CYLINDER = (0, 0.1, 0.8)
DRUM = (0, -3.6, 2)
BOLT = (0, 1.65, 2)
ROCKET = (0, 1.5, -5)


def shift(points, dz=0, dy=0):
    return [(z + dz, y + dy) for z, y in points]


def ring(centre, radius, thick, mat, axis="x", start=0, end=360, steps=14, sides=6):
    pts = []
    for k in range(steps + 1):
        t = math.radians(lerp(start, end, k / steps))
        c, s = math.cos(t) * radius, math.sin(t) * radius
        pts.append(V(*centre) + (V(0, s, c) if axis == "x" else V(c, s, 0) if axis == "z" else V(c, 0, s)))
    return tube(pts, thick, mat, sides, up=(1, 0, 0) if axis == "x" else (0, 0, 1))


def finish(pieces, name, wear=0.13, size=256, views=None, at=(7.5, -8, 14), scale=1.0):
    """Bake, preview, export. `pieces`: {object name: object}."""
    objs = list(pieces.values())
    views = views or (("eye", at, scale), (1.3, 0.8, -1.3, 0.5), (-1.5, 0.5, 0.6, 0.55))
    bake(objs, os.path.join(MODELS, name), size, wear)
    preview(name, objs, views)
    if name in ("RocketShot", "Bits"):  # these fly about the world; the rest become sprites
        export(objs, name)
    save_blend(name)


def pistol_hand(centre, name, wrist, elbow, index, axis=(0, -0.92, -0.38), size=(1.15, 0.9)):
    return Hand(centre, axis, (0.35, 0.25, -1), (1, 0, 0), size, wrist, elbow, sweep=(235, 250, 250, 240), start=62,
                index=index, thumb=(-55, -165), thumb_rise=1.6).build(name)


# ---- revolver ----

def revolver():
    frame_ = plate([(-2.9, 0.5), (-2.5, 1.35), (-2.0, 1.62), (2.3, 1.62), (2.75, 1.3), (2.75, -1.2), (2.2, -1.55), (0.2, -1.6), (-1.6, -1.6), (-2.5, -1.2), (-3.2, -0.4)],
                   -0.75, 0.75, "gunmetal", 0.14, 2)
    cut(frame_, box((0, 0.1, 0.8), (4, 2.95, 2.75), "gunmetal", edge=0))
    parts = [frame_]
    # Eight-sided barrel with a ringed muzzle, a rib, and the ejector rod's housing.
    barrel = lathe((0, 0.62, 2.6), (0, 0.62, 12), [(0, 0.78), (0.5, 0.74), (8.1, 0.6), (8.15, 0.72), (8.75, 0.72), (8.8, 0.62), (8.8, 0.34), (7.6, 0.33)], "gunmetal", 8, caps=True)
    parts += [barrel, plate([(2.6, 1.3), (11.2, 1.18), (11.2, 1.0), (2.6, 1.1)], -0.2, 0.2, "gunmetal", 0.04)]
    parts += [plate([(10.0, 1.15), (10.5, 1.75), (10.9, 1.78), (11.2, 1.15)], -0.1, 0.1, "steel", 0.03)]
    parts += [cyl((0.32, -0.35, 2.7), (0.32, -0.3, 7.4), 0.36, "darksteel", 10, edge=0.08), cyl((0.32, -0.33, 7.4), (0.32, -0.33, 8.1), 0.2, "steel", 8, edge=0.05)]
    parts += [ball((0.45, -0.5, 7.9), (0.42, 0.28, 0.28), "steel", 8, 6)]
    parts += [plate([(-2.45, 1.25), (-2.3, 2.0), (-2.9, 2.55), (-3.35, 2.45), (-3.0, 1.9), (-3.05, 1.0)], -0.24, 0.24, "darksteel", 0.06)]
    parts += [box((0, 1.72, -1.7), (0.7, 0.22, 0.5), "darksteel")]
    parts += [ring((0, -1.75, -0.75), 1.05, 0.17, "gunmetal", "x", 175, 372, 12)]
    parts += [tube([(0, -1.4, -0.6), (0, -1.95, -0.55), (0, -2.4, -0.25)], [0.18, 0.15, 0.1], "steel", 6)]
    for z in (-1.8, 2.45):
        for x in (-0.76, 0.76):
            parts.append(cyl((x - 0.04, -0.9 if z > 0 else -0.5, z), (x + 0.04, -0.9 if z > 0 else -0.5, z), 0.2, "steel", 8, edge=0.02, up=(0, 0, 1)))
    # Plough-handle grip: walnut scales on a steel strap.
    line = [(0, -0.9, -2.7), (0, -2.1, -3.15), (0, -3.4, -3.75), (0, -4.6, -4.4), (0, -5.3, -5.0)]
    parts += [tube(line, [(0.78, 0.95), (0.86, 0.95), (0.8, 0.98), (0.92, 1.12), (0.98, 1.3)], "wood", 12, up=(0, 0, 1), smooth=60)]
    parts += [tube([(0, -5.25, -4.95), (0, -5.55, -5.15)], [(1.02, 1.34), (0.9, 1.2)], "gunmetal", 12, up=(0, 0, 1))]
    parts += [cyl((-0.86, -2.6, -3.3), (0.86, -2.6, -3.3), 0.3, "brass", 10, edge=0.05, up=(0, 0, 1))]
    parts += pistol_hand((0, -2.75, -3.45), "revolver hand", (1.0, -3.4, -7.4), (4.5, -10.5, -19),
                         [(1.25, -1.35, -3.2), (1.35, -1.25, -2.1), (1.05, -1.5, -1.0), (0.35, -1.85, -0.55)])
    drum = lathe((0, 0.1, -0.52), (0, 0.1, 2.1), [(0, 1.2), (0.12, 1.36), (2.35, 1.36), (2.6, 1.15)], "gunmetal", 24)
    for k in range(6):
        t = math.radians(60 * k + 30)
        cut(drum, cyl((math.cos(t) * 1.52, 0.1 + math.sin(t) * 1.52, 0.75), (math.cos(t) * 1.42, 0.1 + math.sin(t) * 1.42, 2.8), 0.36, "darksteel", 8))
    rounds = [drum, cyl((0, 0.1, -0.7), (0, 0.1, 3.0), 0.22, "steel", 8)]
    for k in range(6):
        t = math.radians(60 * k)
        x, y = math.cos(t) * 0.82, 0.1 + math.sin(t) * 0.82
        rounds += [cyl((x, y, -0.62), (x, y, -0.4), 0.35, "brass", 10, edge=0.03), cyl((x, y, -0.66), (x, y, -0.6), 0.13, "darksteel", 6)]
        rounds += [cyl((x, y, 1.9), (x, y, 2.13), 0.25, "black", 8)]
    # The left hand comes in with a speedloader while the cylinder's out.
    loader = [cyl((0, 0.1, -3.0), (0, 0.1, -2.4), 1.1, "darksteel", 14, edge=0.1), cyl((0, 0.1, -3.9), (0, 0.1, -3.0), 0.42, "steel", 10, edge=0.08)]
    for k in range(6):
        t = math.radians(60 * k)
        x, y = math.cos(t) * 0.82, 0.1 + math.sin(t) * 0.82
        loader += [cyl((x, y, -2.4), (x, y, -1.0), 0.3, "brass", 8), ball((x, y, -0.95), (0.27, 0.27, 0.5), "darksteel", 8, 5)]
    loader += Hand((0, 0.1, -3.3), (1, 0, 0), (0, -0.55, -1), (0, 1, 0.2), (0.9, 0.95), (-3.4, -3.2, -8.5), (-9, -10, -19), sweep=(110, 120, 120, 110),
                   start=30, thumb=(-40, -95), thumb_rise=0.6).build("loading hand")
    finish({"Frame": join(parts, "Frame"), "Cylinder": join(rounds, "Cylinder", CYLINDER), "Loader": join(loader, "Loader", CYLINDER)}, "Revolver")


# ---- shotgun ----

def shotgun(quad=False):
    xs = (-2.55, -0.85, 0.85, 2.55) if quad else (-0.85, 0.85)
    barrels = []
    for x in xs:
        barrels += [lathe((x, 0, 0), (x, 0, 21), [(0, 0.62), (0, 0.9), (2.2, 0.88), (5, 0.8), (20.9, 0.76), (21, 0.7), (21, 0.55), (17, 0.54)], "gunmetal", 14)]
        barrels += [cyl((x, 0, 0.01), (x, 0, -0.03), 0.6, "black", 12)]
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2
        barrels += [plate([(0, 0.82), (20.6, 0.72), (20.6, 0.5), (0, 0.5)], m - 0.22, m + 0.22, "darksteel", 0.05), box((m, -0.5, 10), (0.5, 0.4, 20), "darksteel")]
    barrels += [ball((0, 0.95, 20.2), 0.2, "brass", 8, 6)]
    w = 1.75 if not quad else 3.3
    barrels += [plate([(0.9, -0.5), (1.4, -1.9), (4, -2.15), (12.6, -1.75), (13.9, -1.2), (14.2, -0.5)], -w * 0.78, w * 0.78, "wood", 0.3, 2)]
    barrels += [box((0, -1.35, 13.9), (w * 0.9, 0.9, 0.5), "gunmetal")]
    for z in (4.6, 7.2, 9.8):  # finger grooves
        for x in (-w * 0.78, w * 0.78):
            barrels.append(box((x, -1.35, z), (0.12, 0.5, 1.7), "leather", edge=0.04))
    parts = [plate([(0.55, 0.85), (0.55, -1.7), (-1.5, -2.15), (-4.4, -2.0), (-6.0, -1.7), (-6.2, -0.4), (-5.2, 0.5), (-3.4, 0.95)], -w, w, "gunmetal", 0.22, 2,
                   inset=lambda z, y: 1 if z > -3 else 0.62 if quad else 0.82)]
    parts += [cyl((-w - 0.1, -1.0, 0.1), (w + 0.1, -1.0, 0.1), 0.36, "steel", 10, edge=0.06, up=(0, 0, 1))]
    for x in xs:
        parts += [plate([(-3.0, 0.7), (-2.6, 1.5), (-3.1, 2.3), (-3.9, 2.35), (-3.5, 1.7), (-3.9, 0.5)], x - 0.3, x + 0.3, "darksteel", 0.09)]
    parts += [plate([(-1.6, 0.9), (-3.0, 1.2), (-5.6, 0.7), (-5.6, 0.4), (-3, 0.8)], -0.28, 0.28, "steel", 0.07)]
    parts += [ring((0, -2.5, -4.0), 1.25, 0.2, "gunmetal", "x", 170, 380, 12)]
    for z in (-3.5, -4.5):
        parts += [tube([(0, -2.0, z), (0, -2.7, z + 0.1), (0, -3.15, z + 0.4)], [0.2, 0.17, 0.11], "steel", 6)]
    stock = tube([(0, -0.7, -5.4), (0, -1.35, -7.2), (0, -1.9, -9.5), (0, -2.7, -13), (0, -3.6, -18.5)],
                 [(1.35, 1.3), (1.0, 1.15), (1.08, 1.35), (1.2, 2.0), (1.25, 2.75)], "wood", 14, up=(0, 1, 0), smooth=60)
    parts += [stock, tube([(0, -3.6, -18.4), (0, -3.68, -19.2)], [(1.28, 2.8), (1.22, 2.7)], "rubber", 14)]
    for k in range(5):  # tape round the wrist, stained
        z = -8.6 - k * 0.32
        parts.append(tube([(0, -1.65 - k * 0.09, z), (0, -1.72 - k * 0.09, z - 0.3)], [(1.12, 1.35)] * 2, "canvas" if k % 2 else "leather", 12))
    parts += Hand((0, -1.55, -7.6), (0, -0.28, -1), (1, 0.35, 0), (0, -1, 0), (1.15, 1.35), (2.6, -3.5, -12), (5.2, -10, -23), sweep=(200, 235, 235, 225), start=52,
                  index=[(1.75, -1.6, -5.9), (1.7, -2.1, -4.9), (1.0, -2.6, -4.2), (0.3, -2.75, -4.0)], thumb=(-55, -165), thumb_rise=0.9).build("shotgun hand")
    hand = Hand((0, -1.1, 8.2), (0, 0, -1), (-0.15, -1, 0), (1, 0, 0), (1.25, w * 0.82), (-2.8, -4.6, 3.2), (-13.5, -9.5, -9), sweep=(150, 155, 155, 150), start=42,
                thumb=(-60, -128), thumb_rise=0.4).build("fore hand")
    shells = []
    for x in xs:
        shells += [cyl((x, 0, 0.35), (x, 0, 3.2), 0.56, "red", 12, edge=0.06), cyl((x, 0, -0.1), (x, 0, 0.75), 0.6, "brass", 12, edge=0.04), cyl((x, 0, -0.16), (x, 0, -0.05), 0.72, "brass", 12, edge=0.03)]
    shells += Hand((0, 0, -0.9), (-1, 0, 0), (0, -0.6, -1), (0, 1, 0.15), (0.8, 0.95), (-3.5, -3.6, -6), (-10, -10, -17), sweep=(125, 135, 135, 125), start=30,
                   thumb=(-45, -110), thumb_rise=0.5).build("shell hand")
    finish({"Frame": join(parts, "Frame"), "Barrels": join(barrels, "Barrels", HINGE), "Shells": join(shells, "Shells", HINGE),
            "ForeHand": join(hand, "ForeHand", (0, -2.7, 9.5))}, "ShotgunQuad" if quad else "Shotgun")


# ---- tommy gun ----

def tommy(big=False):
    parts = [plate([(-4.6, 1.2), (4.3, 1.2), (4.8, 0.9), (4.8, -0.9), (3.4, -1.35), (-3.0, -1.35), (-4.8, -0.9), (-5.2, 0.4)], -1.1, 1.1, "gunmetal", 0.16, 2)]
    parts += [box((0, 1.22, 2.1), (0.7, 0.16, 4.6), "black", edge=0)]
    parts += [lathe((0, 0.35, 4.7), (0, 0.35, 18), [(0, 0.95), (0.4, 0.95), (0.4, 0.72)] + [p for k in range(11) for p in ((0.7 + k * 0.62, 0.66), (0.72 + k * 0.62, 1.05), (0.98 + k * 0.62, 1.05), (1.0 + k * 0.62, 0.66))] + [(7.8, 0.6), (12.6, 0.52)], "gunmetal", 14)]
    parts += [lathe((0, 0.35, 16.2), (0, 0.35, 19), [(0, 0.55), (0.1, 0.82), (2.6, 0.82), (2.75, 0.7), (2.75, 0.36), (1.6, 0.35)], "darksteel", 14)]
    for k in range(4):
        parts += [box((0, 1.08, 16.7 + k * 0.52), (1.3, 0.32, 0.22), "black", edge=0)]
    parts += [plate([(15.4, 0.8), (15.7, 1.75), (16.0, 1.75), (16.2, 0.8)], -0.14, 0.14, "steel", 0.03)]
    parts += [plate([(-4.2, 1.15), (-4.2, 1.9), (-3.7, 2.2), (-3.0, 1.9), (-2.6, 1.15)], -0.45, 0.45, "darksteel", 0.06), box((0, 1.95, -3.9), (0.24, 0.5, 0.6), "black", edge=0)]
    parts += [ring((0, -1.75, -1.2), 1.1, 0.17, "gunmetal", "x", 172, 370, 12), tube([(0, -1.3, -1.1), (0, -1.9, -1.0), (0, -2.35, -0.7)], [0.18, 0.15, 0.1], "steel", 6)]
    # Rear grip, finger-grooved vertical foregrip, stock.
    parts += [tube([(0, -1.1, -3.0), (0, -2.4, -3.35), (0, -3.6, -3.8), (0, -4.8, -4.3)], [(0.8, 1.05), (0.75, 0.95), (0.78, 1.0), (0.85, 1.15)], "wood", 12, up=(0, 0, 1), smooth=60)]
    parts += [tube([(0, -0.5 - k * 0.55, 8.1 - k * 0.09) for k in range(10)], [(0.78, 0.92 if k % 2 else 0.78) for k in range(10)], "wood", 12, up=(0, 0, 1), smooth=60)]
    parts += [box((0, -0.55, 8.1), (1.5, 0.5, 3.4), "gunmetal")]
    parts += [tube([(0, -0.3, -5.0), (0, -0.9, -7), (0, -1.6, -10), (0, -2.7, -15.5)], [(0.9, 0.95), (0.95, 1.15), (1.05, 1.7), (1.1, 2.4)], "wood", 14, smooth=60)]
    parts += [tube([(0, -2.68, -15.4), (0, -2.75, -15.9)], [(1.15, 2.45), (1.1, 2.4)], "gunmetal", 14)]
    parts += pistol_hand((0, -3.0, -3.65), "tommy hand", (1.0, -3.7, -7.8), (4.5, -11, -19), [(1.2, -1.5, -3.4), (1.3, -1.45, -2.3), (1.0, -1.7, -1.3), (0.35, -1.95, -0.95)], size=(1.05, 0.88))
    parts += Hand((0, -3.0, 7.85), (0, -1, -0.12), (-0.45, 0, -1), (-1, 0, 0), (0.95, 0.85), (-2.2, -4.0, 3.8), (-13, -9.5, -8), sweep=(225, 240, 240, 230), start=60,
                  thumb=(-55, -160), thumb_rise=1.4).build("tommy fore hand")
    c, r = V(*DRUM) + V(0, -0.9 if big else 0, 0), 4.3 if big else 3.2
    half = 1.35 if big else 1.0
    drum = [lathe(c - V(half, 0, 0), c + V(half, 0, 0), [(0, r * 0.93), (0.15, r), (2 * half - 0.15, r), (2 * half, r * 0.93)], "gunmetal", 28, up=(0, 0, 1))]
    for x in (-half - 0.03, half + 0.03):
        drum += [ring(c + V(x, 0, 0), r * 0.72, 0.13, "darksteel", "x", 0, 360, 24), ring(c + V(x, 0, 0), r * 0.42, 0.1, "darksteel", "x", 0, 360, 18)]
        drum += [cyl(c + V(x * 0.95, 0, 0), c + V(x * 1.16, 0, 0), r * 0.2, "steel", 12, edge=0.05, up=(0, 0, 1))]
        for k in range(8):
            t = math.radians(45 * k)
            drum += [box(c + V(x, math.sin(t) * r * 0.56, math.cos(t) * r * 0.56), (0.12, 0.16, r * 0.24), "darksteel", rot=rx(-45 * k), edge=0.03)]
    drum += [box(c + V(half * 1.05, r * 0.3, 0), (0.3, 0.34, r * 0.5), "steel", rot=rx(35))]
    bolt = [cyl((0, 1.1, 2), (0, 1.75, 2), 0.3, "steel", 10), cyl((0, 1.7, 2), (0, 2.1, 2), 0.52, "steel", 12, edge=0.1)]
    finish({"Frame": join(parts, "Frame"), "Drum": join(drum, "Drum", DRUM), "Bolt": join(bolt, "Bolt", BOLT)}, "TommyBig" if big else "Tommy")


# ---- rocket launcher ----

def rocket_parts(at=(0, 1.5, -5), k=1.0):
    """A rocket pointing forwards, `at` its middle."""
    x, y, z = at
    p = lambda dz: (x, y, z + dz * k)
    parts = [lathe(p(3), p(9), [(0, 1.0 * k), (0.3 * k, 1.35 * k), (2.6 * k, 1.35 * k), (4.6 * k, 0.75 * k), (5.4 * k, 0.32 * k), (5.6 * k, 0.05)], "red", 14)]
    parts += [lathe(p(-4.5), p(3.2), [(0, 0.55 * k), (0.4 * k, 0.8 * k), (6.6 * k, 0.8 * k), (7.6 * k, 1.05 * k)], "olive", 12)]
    parts += [cyl(p(1.6), p(2.2), 0.88 * k, "yellow", 12), lathe(p(-5.4), p(-4.4), [(0, 0.85 * k), (1.0 * k, 0.5 * k)], "darksteel", 12)]
    for a in range(4):
        fin = plate([(-4.6, 0.6), (-5.6, 2.2), (-3.9, 2.2), (-2.2, 0.7)], -0.09, 0.09, "darksteel", 0.03)
        moved(fin, rot=rz(45 + 90 * a))
        moved(fin, scale=k)
        parts.append(moved(fin, by=at))
    return parts


def launcher(quad=False):
    tubes = [(x, y) for x in (-1.75, 1.75) for y in (-0.25, 3.25)] if quad else [(0, 1.5)]
    r = 1.62 if quad else 2.75
    parts = []
    for x, y in tubes:
        parts += [lathe((x, y, -11), (x, y, 21), [(0.02, r * 0.74), (0, r * 1.18), (1.2, r * 1.2), (2.4, r), (30.4, r), (30.6, r * 1.16), (32, r * 1.2), (32.02, r * 0.78), (28.5, r * 0.76)], "olive", 20)]
        parts += [cyl((x, y, -11.05), (x, y, -10.9), r * 0.86, "black", 16), cyl((x, y, 17.4), (x, y, 17.5), r * 0.76, "black", 16)]
        parts += [lathe((x, y, 17.4), (x, y, 21), [(0, r * 0.7), (1.2, r * 0.62), (2.9, r * 0.2), (3.2, 0.05)], "red", 14)]
        for z in (-6.5, 14.5):
            parts += [lathe((x, y, z), (x, y, z + 1.1), [(0, r * 1.02), (0.12, r * 1.1), (0.98, r * 1.1), (1.1, r * 1.02)], "darksteel", 20)]
        parts += [lathe((x, y, 9.5), (x, y, 10.4), [(0, r * 1.01), (0.05, r * 1.03), (0.85, r * 1.03), (0.9, r * 1.01)], "yellow", 20)]
    if quad:
        for z in (-3, 6, 13):
            parts += [box((0, 1.5, z), (7.2, 7.0, 0.9), "darksteel", edge=0.3, segments=2)]
        for x, y in tubes:  # the straps must not fill the tubes' gaps front-on
            pass
    low = -1.3 if not quad else -2.0
    parts += [box((0, low - 0.1, 3), (1.7, 0.9, 14), "darksteel", edge=0.2)]
    for z, lean in ((-1.4, 14), (8, 4)):
        parts += [tube([(0, low - 0.4, z), (0, low - 2.4, z - lean * 0.03), (0, low - 4.4, z - lean * 0.07)], [(0.75, 0.95), (0.72, 0.9), (0.85, 1.05)], "rubber" if z > 0 else "wood", 12, up=(0, 0, 1), smooth=60)]
    parts += [ring((0, low - 1.4, 1.0), 1.1, 0.17, "gunmetal", "x", 172, 370, 12), tube([(0, low - 0.6, 1.0), (0, low - 1.7, 1.2)], [0.18, 0.12], "steel", 6)]
    side = -3.2 if not quad else -3.9
    parts += [box((side - 0.3, 3.4, 4), (0.9, 1.6, 3.4), "darksteel", edge=0.15), cyl((side - 0.4, 4.9, 1.2), (side - 0.4, 4.9, 6.4), 0.75, "gunmetal", 12, edge=0.12), cyl((side - 0.4, 4.9, 1.15), (side - 0.4, 4.9, 1.2), 0.55, "glass", 12)]
    parts += [box((r * 0.4, 1.5 + (r if not quad else 3.4) + 0.1, 1), (1.6, 0.14, 4.4), "yellow", edge=0.02)]
    parts += pistol_hand((0, low - 2.2, -1.55), "launcher hand", (1.2, low - 3.3, -5.6), (4.5, -11, -17), [(1.2, low - 1.0, -1.1), (1.25, low - 1.0, 0.1), (0.9, low - 1.2, 0.9), (0.3, low - 1.4, 1.15)],
                         axis=(0, -1, -0.15), size=(1.05, 0.88))
    hand = Hand((0, low - 2.2, 8), (0, -1, -0.05), (-0.45, 0, -1), (-1, 0, 0), (1.0, 0.85), (-2.2, low - 3.4, 4), (-13.5, -10, -8), sweep=(225, 240, 240, 230), start=60,
                thumb=(-55, -160), thumb_rise=1.4).build("launcher fore hand")
    rocket = rocket_parts(ROCKET, 0.95 if not quad else 0.85)
    rocket += Hand((0, 1.5, -10.4), (0, 1, 0), (-0.2, 0, -1), (1, 0, 0.2), (0.9, 1.3), (-3, -1, -15), (-10, -9, -27), sweep=(110, 118, 118, 108), start=32, thumb=(-45, -105),
                   thumb_rise=0.8).build("rocket hand")
    finish({"Frame": join(parts, "Frame"), "ForeHand": join(hand, "ForeHand", (0, -2.8, 8)), "Rocket": join(rocket, "Rocket", ROCKET)},
           "LauncherQuad" if quad else "Launcher", 0.12, at=(12, -7, 11), scale=0.7)


# ---- machete ----

def machete(cleaver=False):
    parts = [tube([(0, -1.7, 0.2), (0, -1.75, -2), (0, -1.95, -4.4), (0, -2.35, -6.6)], [(0.55, 0.85), (0.6, 0.82), (0.55, 0.8), (0.7, 1.05)], "leather", 12, smooth=60)]
    for z in (-1.2, -3.2, -5.2):
        parts.append(cyl((-0.68, -1.85, z), (0.68, -1.85, z), 0.2, "brass", 8, edge=0.03, up=(0, 0, 1)))
    if cleaver:
        outline = [(0.2, -0.9), (1.6, 1.0), (16.8, 2.0), (17.4, 1.2), (17.2, -4.4), (16.4, -5.4), (4.5, -5.0), (2.8, -4.2), (2.0, -2.6), (0.2, -2.5)]
        blade = plate(outline, -0.16, 0.16, "darksteel", 0)
        cut(blade, cyl((-1, 0.6, 15.2), (1, 0.6, 15.2), 0.65, "darksteel", 12, up=(0, 0, 1)))
        edge = [(4.4, -4.6), (16.9, -4.95), (16.35, -5.75), (4.6, -5.45)]
    else:
        outline = [(0.2, -0.9), (2.0, -0.75), (13.2, 0.25), (15.2, 0.0), (17.4, -1.5), (15.6, -3.0), (11, -3.55), (4.0, -2.9), (2.2, -2.45), (0.2, -2.45)]
        blade = plate(outline, -0.13, 0.13, "darksteel", 0)
        edge = [(3.4, -2.55), (11, -3.1), (15.4, -2.65), (17.1, -1.5), (17.5, -1.55), (15.7, -3.2), (11, -3.8), (3.6, -3.1)]
    rng = random.Random(4)
    parts += [blade, plate(edge, -0.07, 0.07, "steel", 0)]
    for z in ((6.2, 9.8, 12.9) if not cleaver else (6, 10.5, 14)):  # nicks in the edge
        y = -3.6 if not cleaver else -5.6
        cut(parts[-1], cyl((-1, y - 0.1, z), (1, y - 0.1, z), 0.4, "steel", 5, up=(0, 0, 1)))
    for k in range(7 if not cleaver else 12):  # old blood
        z = rng.uniform(5, 15.5)
        y = rng.uniform(-2.8, -0.6) if not cleaver else rng.uniform(-4.6, 0.6)
        s = rng.uniform(0.3, 1.1)
        parts.append(ball((0, y, z), (0.18, s * 0.6, s), "wound", 7, 4))
    parts += [box((0, -1.7, 0.35), (1.5, 2.6, 0.5), "gunmetal", edge=0.12)]
    parts += Hand((0, -1.9, -3.1), (0, -0.05, -1), (1, 0.3, 0), (0, -1, 0), (0.75, 1.0), (2.0, -4.2, -8), (4.5, -10.5, -20), sweep=(235, 245, 245, 235), start=58, thumb=(-55, -165),
                  thumb_rise=1.3).build("machete hand")
    finish({"Frame": join(parts, "Frame")}, "Cleaver" if cleaver else "Machete", 0.08, at=(9.5, -7, 13))


# ---- odds and ends: things that fly ----

def rocket():
    finish({"Rocket": join(rocket_parts((0, 0, 0)), "Rocket")}, "RocketShot", 0.1, 128, views=((1, 0.4, 0.3),))


def bits():
    """Spent shells and casings, and the grappling hook."""
    shell = join([cyl((0, 0, -0.4), (0, 0, 1.8), 0.56, "red", 8), cyl((0, 0, -1.3), (0, 0, -0.4), 0.62, "brass", 8), cyl((0, 0, -1.4), (0, 0, -1.25), 0.74, "brass", 8)], "ShellCase")
    casing = join([cyl((0, 0, -0.7), (0, 0, 0.7), 0.3, "brass", 7), cyl((0, 0, -0.8), (0, 0, -0.65), 0.36, "brass", 7)], "Casing")
    hook = [cyl((0, 0, -7), (0, 0, -1), 0.7, "darksteel", 10, edge=0.12), ring((0, 0, -8), 1.1, 0.3, "steel", "x", 0, 360, 10)]
    for k in range(3):
        claw = tube([(0, 0.3, -2), (0, 2.4, 0.2), (0, 3.3, 3), (0, 2.6, 5.4)], [0.62, 0.55, 0.42, 0.1], "steel", 6, up=(1, 0, 0))
        hook.append(moved(claw, rot=rz(120 * k)))
    finish({"ShellCase": shell, "Casing": casing, "Hook": join(hook, "Hook")}, "Bits", 0.1, 128, views=((1, 0.4, 0.3),))


ALL = {
    "revolver": revolver, "shotgun": shotgun, "shotgun_quad": lambda: shotgun(True), "tommy": tommy, "tommy_big": lambda: tommy(True),
    "launcher": launcher, "launcher_quad": lambda: launcher(True), "machete": machete, "cleaver": lambda: machete(True), "rocket": rocket, "bits": bits,
}
