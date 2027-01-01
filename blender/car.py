"""The getaway car: a chopped 1940s sedan, shot up and left on a flat tyre. 200 long (z), 92 wide, 86 high."""
from lib import *
from weather import drip

LEAN = rz(-2.6) @ rx(1.2)  # down on the flat, front left as the driver sees it


def body_ring(z, w, low, waist, top):
    """Across the hull: upright sides rolling over a shoulder into the bonnet."""
    roll = [(w * (0.45 + 0.53 * math.cos(t)), waist + (top - waist) * math.sin(t)) for t in (math.pi / 2 * k / 4 for k in range(4))]
    half = [(w * 0.84, low), (w * 0.97, low + 5), (w, lerp(low, waist, 0.5)), *roll, (w * 0.42, top - 0.1), (0, top + 0.5)]
    return [(x, y, z) for x, y in half] + [(-x, y, z) for x, y in reversed(half[:-1])]


def fender_ring(z, x, w, low, top):
    """A pontoon: one arc from the outer side, over the top, to where it meets the body."""
    mid = lerp(low, top, 0.45)
    arc = [(x + w * math.cos(t), mid + (top - mid) * math.sin(t)) for t in (math.pi / 2 * k / 5 for k in range(6))]
    return [(px, py, z) for px, py in ((x - w, low), (x + w * 0.9, low), *arc, (x - w, top - 1))]


def side(rings, s, mat, edge=1.0):
    return loft([[(p[0] * s, p[1], p[2]) for p in ring] for ring in rings], mat, edge)


def wheel(x, z, s, r=17.5, flat=False):
    """`s`: which side. Fat tyre, dished steel hub."""
    parts = [lathe((x - s * 6, r, z), (x + s * 6, r, z), [(0, r - 3), (1.6, r), (10.4, r), (12, r - 3), (12.4, r - 6)], "rubber", exact=12), lathe((x + s * 5.6, r, z), (x + s * 7.2, r, z), [(0, r - 1.8), (1.4, r - 2.4), (1.4, r - 5.6), (0, r - 6)], "bone", exact=12),
             lathe((x + s * 4.4, r, z), (x + s * 8, r, z), [(0, r - 5.6), (3.4, r - 6.4), (1.6, r - 9), (1.8, 6), (4.6, 4)], "chrome", exact=12)]
    if flat:  # spread out where it meets the road
        for o in (parts[0], parts[1]):
            for v in o.data.vertices:
                if v.co.z < 7:
                    v.co.z = 7 * 0.72 + (v.co.z - 7) * 0.05
                    v.co.x = -x + (v.co.x + x) * 1.2
                    v.co.y = -z + (v.co.y + z) * 1.08
        for o in parts:
            moved(o, (0, -4.6, 0))
    return parts


def cabin(colour):
    """Glasshouse: its facets are the windows, each sunk into its frame, under one smooth roof."""
    base = [(0, 31), (29, 24), (34.5, -3), (34, -30), (30, -50), (0, -68)]
    roof = [(0, 17), (24, 12), (28.5, -4), (28, -28), (22, -42), (0, -46)]
    whole = lambda half, y: [(x, y, z) for x, z in half] + [(-x, y, z) for x, z in reversed(half[1:-1])]
    dome = [([(x * k, (z + 15) * k - 15) for x, z in roof], y) for k, y in ((0.93, 78.4), (0.78, 80.3), (0.5, 81.4))]
    obj = loft([whole(base, 57), whole(base, 60), whole(roof, 75.5), *(whole(r, y) for r, y in dome)], colour, 0)

    def windows(bm):
        obj.data.materials.append(material("glass"))
        for f in [f for f in bm.faces if 64 < f.calc_center_median().z < 72]:
            bmesh.ops.inset_region(bm, faces=[f], thickness=2.2, depth=0, use_even_offset=True)
            bmesh.ops.inset_region(bm, faces=[f], thickness=0.5, depth=-2.2, use_even_offset=True)
            f.material_index = 1
    edit(obj, windows)
    return panel(obj, 44)


VISOR = [(-26, 73.5, 22), (0, 75, 28), (26, 73.5, 22), (25, 77, 11), (0, 78.4, 15), (-25, 77, 11), (-26, 74.6, 22), (0, 76.1, 28), (26, 74.6, 22)]


def car(colour="paint_car_blue", kept=False):
    """`kept`: somebody looks after it. Nothing's bent, flat or shot, and the boot's shut."""
    keys = ((100, 11, 26, 45, 50), (92, 16, 22, 50, 57), (66, 23, 18, 53, 61.5), (36, 32, 15, 55, 62.5), (18, 37, 15, 55, 61), (-34, 38, 15, 55, 60), (-62, 35, 17, 54, 59), (-88, 28, 20, 47, 52), (-103, 21, 24, 36, 40))
    hull_ = loft([body_ring(*r) for r in curve(keys, 9)], colour, 0)
    cut(hull_, hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((21, 70, -67), (21, 38, -67), (18, 70, -96), (18, 38, -92))], "black"))
    # Doors: real gaps, cut into the hull.
    for s in (-1, 1):
        for z in (22, -12, -38):
            cut(hull_, box((s * 38, 40, z), (6, 36, 1.5), colour, edge=0))
        cut(hull_, box((s * 38, 22.5, -8), (6, 1.5, 61), colour, edge=0))
    front = ((103, 32, 5, 27, 35), (98, 33, 8.5, 21, 43.5), (90, 34, 11, 17, 50), (80, 34.5, 12, 15, 54), (69, 35, 12, 14, 55.5), (57, 35, 11.6, 14, 53.5), (44, 35.5, 10.6, 13, 47), (30, 36, 9, 12, 38), (17, 37, 7.4, 11, 28), (6, 38, 6, 11, 19))
    rear = ((-18, 38, 4.5, 13, 22), (-27, 37, 7.5, 13, 34), (-38, 36, 10, 13, 45), (-50, 35.5, 11.8, 13, 51.5), (-62, 35, 12, 14, 53), (-75, 34, 11.5, 16, 50), (-88, 32.5, 9.8, 19, 43.5), (-99, 31, 7.4, 22, 35.5), (-107, 30, 5, 25, 30))
    fronts, backs = ([side([fender_ring(*r) for r in curve(keys, 6.5)], s, colour, 0) for s in (-1, 1)] for keys in (front, rear))
    for s, f, b in zip((-1, 1), fronts, backs):
        cut(f, cyl((s * 23, 17, 66), (s * 52, 17, 66), 21, "black", 16))
        cut(b, cyl((s * 23, 15, -58), (s * 52, 15, -58), 20, "black", 16))
    # One dent, and only one: a wedge driven into the rear wing, with a sharp crease along its bottom.
    for v in backs[0].data.vertices:
        x, y, z = -v.co.x, v.co.z, -v.co.y
        if x < -34 and not kept:
            v.co.x += 9 * max(0, 1 - abs(z + 86) / 17) * max(0, 1 - abs(y - 38) / 13)
    for o in (hull_, *fronts, *backs):
        panel(o)
    top = cabin(colour)
    body = [hull_, *fronts, *backs, top, hull(VISOR, colour)]
    for s in (-1, 1):
        body += [box((s * 37, 13, 0), (13, 3.4, 34), "darksteel", edge=0.6), box((s * 39.4, 47, -8), (1.6, 2, 7), "chrome", edge=0)]  # running board, handle
        # Headlamps in pods, the left one knocked off its mount.
        turn = rx(26) @ rz(-14) if s < 0 and not kept else rx(-2)
        pod = [lathe((s * 30, 47, 84), (s * 30, 47, 102), [(0, 2.5), (5, 6.5), (15, 8.4), (18, 8.4)], "chrome", 16), lathe((s * 30, 47, 101.5), (s * 30, 47, 103), [(0, 7), (1.4, 5.4)], "glass" if s < 0 else "clockface", 16)]
        body += [moved(o, (0, -3 if s < 0 and not kept else 0, 0), turn, (s * 30, 42, 92)) for o in pod]
        if s > 0 or kept:  # the other went in the shunt
            body.append(lathe((s * 30, 33, -101), (s * 30, 33, -108), [(0, 3.8), (5, 3.8), (7, 2.6)], "red", 16))
    # Teeth: the grille is a mouth.
    body.append(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((13, 25, 96), (16, 34, 97), (10, 46, 97), (12, 25, 101.5), (15, 34, 102.5), (9, 46, 101))], "black"))
    for k in range(-3, 4):
        x = k * 4.1
        body.append(tube([(x * 0.95, 25, 102.4), (x * 1.08, 34, 104.6), (x * 0.72, 46.5, 102)], [1.15, 1.35, 0.9], "chrome", 4))
    body += [tube([(-14.5, 47, 100), (0, 49.5, 104), (14.5, 47, 100)], [1.5, 2, 1.5], "chrome", 4), hull([(0, 53, 101), (0, 58, 88), (0, 61.5, 74), (1.6, 53, 98), (-1.6, 53, 98), (1.4, 60, 76), (-1.4, 60, 76)], "chrome")]
    # Boot lid, sprung and bent, over a dark hole.
    if not kept:
        # The story: whoever is in the boot, rolled in a sheet and tied, with an arm out over the sill.
        body.append(box((0, 39.5, -80), (38, 1, 25), "black", edge=0))
        body.append(panel(tube([(-19, 46, -79), (-14, 47.5, -79), (2, 48.5, -79), (13, 47, -78), (19, 45, -78)], [4, 7.4, 8.4, 7, 3.4], "canvas", 16), 60))
        body += [tube([(x + 0.8 * math.sin(k), 47.8 + math.sin(k * math.tau / 8) * 8.9, -79 + math.cos(k * math.tau / 8) * 8.9) for k in range(9)], [0.8] * 9, "leather", 4) for x in (-9, 8)]
        reach = lambda dx, *pts: [(-2 + dx * k, y, z) for k, y, z in pts]
        body += [panel(tube([(-2, 48, -84), (-2, 53, -95), (-2, 47, -104)], [3.8, 3.7, 3], "canvas", 13), 60)]
        body += hand([((-2, 48, -103), 2.4, 2.1, 0.3), ((-2, 42, -107), 2.3, 1.9, 0.3), ((-2, 38, -108.4), 4, 1.8, 0.3), ((-2, 33, -109), 4.5, 1.7, 0.3)],
                     [reach(dx, (1, 33.5, -109), (1.15, 29, -110 + 0.3 * k), (1.25, 25 - long, -109.4), (1.2, 22 - long, -108)) for k, (dx, long) in enumerate(((-3.4, 0), (-1.15, 1.4), (1.15, 1.2), (3.4, -0.6)))], [(2, 39, -108), (4.4, 35, -110), (4.8, 31, -110.6)], thick=1.3)
    lid = loft([[(-22, 58.5, -65), (22, 58.5, -65), (22, 60.8, -65), (0, 62, -65), (-22, 60.8, -65)], [(-21, 53, -86), (21, 55, -86), (21, 57.2, -86), (0, 58, -86), (-21, 55.2, -86)], [(-17, 40, -101), (18, 44, -103), (18, 46, -104), (0, 47, -106), (-17, 42.5, -102)]], colour, 0.7)
    panel(lid, 30)
    body.append(moved(lid, rot=rx(-3) if kept else rx(38) @ rz(3), about=(0, 59, -64)))
    for x in () if kept else (-15, 15):
        body.append(bar_((x, 54, -72), (x, 70, -82), 0.9))
    # Bumpers: the front one has let go on the left.
    blade = lambda z, out: tube([(-46, 22, z - 9 * out), (-34, 21, z), (0, 20.5, z + 3 * out), (34, 21, z), (46, 22, z - 9 * out)], [(1.5, 3.4)] * 5, "chrome", 4)
    body += [moved(blade(108, 1), rot=rz(0) if kept else rz(-13) @ ry(-4), about=(34, 21, 106)), blade(-111, -1)]
    body += [box((x, 24, 107), (4, 11, 4), "chrome", edge=0.8) for x in ((-14, 14) if kept else (14,))] + [box((x, 24, -111), (4, 11, 4), "chrome", edge=0.8) for x in (-14, 14)]
    # What stopped it.
    for x, y, z, d in () if kept else ((37.6, 44, 14, (1, 0, 0)), (38, 38, 4, (1, 0, 0)), (37.6, 46, -6, (1, 0, 0)), (38, 35, -20, (1, 0, 0)), (37.8, 42, -29, (1, 0, 0))):
        c, d = V(x, y, z), V(*d)
        body += [lathe(c - d * 0.6, c + d * 0.25, [(0, 3.1), (0.85, 2.7)], "steel", 6), lathe(c, c + d * 0.4, [(0, 2.0), (0.4, 1.9)], "black", 6)]
    for o in body:
        if o.name.startswith(("lathe", "tube")):
            panel(o)
    body = [moved(o, (0, 0 if kept else -1.6, 0), rz(0) if kept else LEAN, (0, 14, 0)) for o in body]
    wheels = wheel(38.5, 66, 1) + wheel(-38.5, 66, -1, flat=not kept) + wheel(38, -58, 1) + wheel(-38, -58, -1)
    axles = [cyl((-34, 16, z), (34, 16, z), 4, "black", 6) for z in (66, -58)] + [box((0, 19, 4), (56, 12, 170), "black", edge=0)]
    return body + [panel(o) for o in wheels] + axles


def bar_(a, b, r):
    return tube([a, b], [r, r], "chrome", 4)


def finished(colour, name, kept=False):
    obj = join(car(colour, kept), name)
    bake([obj], os.path.join(MODELS, name), 2048, 0.7, 9, [drip((38, 42.5, 14), 17, 0.9), drip((38, 33.5, -20), 14, 0.9), drip((39, 24, 58), 9, 1.1)], real="world")
    preview(name, [obj], ((0.85, 0.42, 1.15), (-1.05, 0.3, 0.75), (0.85, 0.5, -1.15)), 760, 0.95, ground=True)
    export([obj], name)


ALL = {f"car_{c}": (lambda c=c: finished(f"paint_car_{c}", "Car" + c.title())) for c in ("red", "blue", "green", "ochre")} | {"car_tom": lambda: finished("patent", "CarTom", True)}
