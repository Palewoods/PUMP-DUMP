"""The odd weapons hidden in the levels, each a stand-in for one of the usual ones: a club for the knife, a nail
gun and a pistol for the revolver, and a harpoon gun and a flare gun for the shotgun."""
from weapons import *
from weather import PISTOL

DRUM = (0, -4.3, 2.4)  # the middle of the nail gun's drum
FLARE_HINGE = (0, -1.2, 3.55)  # what the flare gun breaks open on
IRON = (0, 0, 9.5)  # the foot of the harpoon, down the barrel
CLIP = (0, -5.86, -3.75)  # the foot of the pistol's magazine
WELL = V(0, -0.983, -0.184)  # which way it comes out
CLUB = (7.8, -7.4, 15.5), (-0.1, 0.84, 0.54), (-0.55, -0.35, 0.7)  # where the club rests: its place, which way it points, and the back of the hand


def club_face():
    """Which way, in the club's own axes, its face has to look to be turned towards whoever's holding it: (out, across)."""
    at, tip, edge = (V(*q) for q in CLUB)
    z = tip.normalized()
    y = -(edge - z * edge.dot(z)).normalized()
    x = y.cross(z)
    back = -(at + z * 13)
    out = V(back.dot(x), back.dot(y), 0).normalized()
    return out, V(0, 0, 1).cross(out)


def club_stick(out, across):
    """What the head's on: a blackthorn, its root left on for a knob and its thorns cut to stubs, with a dog's lead wound crosswise
    round the grip and the dog's collar, buckle, studs and tag, where the head begins."""
    shape = np.array(curve([(-6.75, 0.25, 0.3), (-6.5, 0.72, 0.8), (-5.9, 0.98, 1.08), (-5.3, 0.86, 0.98), (-4.6, 0.56, 0.7), (-3.9, 0.45, 0.6), (0, 0.45, 0.6), (1.8, 0.44, 0.58), (3, 0.5, 0.62), (4, 0.64, 0.76), (4.6, 0.68, 0.8)], 0.08))
    # Where thorns grew: (height, which way, how far it's swollen, how long a stub's left).
    thorns = [(2.35, 0.75, 0.2, 0.34), (3.05, -0.65, 0.22, 0.42), (2.75, 2.5, 0.2, 0.36), (2.2, -2.1, 0.17, 0.3), (3.3, 1.5, 0.15, 0.3), (-4.75, 0.5, 0.18, 0.3), (-5.2, 2.2, 0.2, 0.26), (-5.6, -0.7, 0.22, 0.2), (-5.0, -2.2, 0.2, 0.28), (-6.0, 1.3, 0.2, 0.16)]
    way = lambda a: across * math.sin(a) + out * math.cos(a)  # 0 is the side the face is on

    def skin(z, a, more=0.0):
        rx_, ry_ = (float(np.interp(z, shape[:, 0], shape[:, k])) for k in (1, 2))
        d = way(a)
        r = 1 / math.sqrt((d.x / rx_) ** 2 + (d.y / ry_) ** 2)
        r += sum(h * math.exp(-((z - tz) / 0.24) ** 2 - (((a - ta + math.pi) % math.tau - math.pi) * r / 0.26) ** 2) for tz, ta, h, _ in thorns)
        r += (0.05 if z < -4.4 else 0.012) * (math.sin(3 * a + 2 * z) + math.sin(5 * a - 3.1 * z))  # never quite round
        crook = 0.13 * math.sin((z - 1.8) * 1.5) * min(1, max(0, z - 1.8)) * max(0, 1 - max(0, z - 3.2))
        return d * (r + more) + across * crook + V(0, 0, z)
    parts = [panel(loft([[skin(z, math.tau * i / 36) for i in range(36)] for z in shape[:, 0]], "blackthorn", 0), 60)]
    for z, a, h, long in thorns:
        foot, tip = skin(z, a, -0.1), skin(z, a, long) + V(0, 0, long * 0.5)
        end = foot.lerp(tip, 0.97)
        parts.append(panel(tube([foot, foot.lerp(tip, 0.5), end], [0.2, 0.14, 0.12], "blackthorn", up=(0, 0, 1), exact=9), 45))
        parts.append(tube([end - (tip - foot).normalized() * 0.03, tip], [0.105, 0.095], "woodup", up=(0, 0, 1), exact=9))

    def wound(z0, z1, turns, start, mat, thick, wide, lift, weave=0.0, sides=6):
        n = round(abs(turns) * 28)
        points = [skin(lerp(z0, z1, i / n), start + math.tau * turns * i / n, lift + weave * math.sin(math.tau * turns * 2 * i / n)) for i in range(n + 1)]
        return panel(tube(points, [(thick, wide)] * (n + 1), mat, up=(0, 0, 1), exact=sides), 50)
    # The lead, both ways round, over and under itself; its ends tied down with cord.
    parts += [wound(-3.9, 1.65, 3.2, 0.3, "lead", 0.045, 0.27, 0.05, 0.035), wound(-3.9, 1.65, -3.2, 0.3, "lead", 0.045, 0.27, 0.05, 0.035)]
    parts += [wound(1.4, 1.95, 5, 0, "rope", 0.06, 0.06, 0.11), wound(-4.2, -3.75, 4, 0, "rope", 0.06, 0.06, 0.11)]
    # The collar.
    ring = lambda a, more=0.0, z=4.2: way(a) * (0.86 + more) + V(0, 0, z)
    parts.append(panel(tube([ring(math.tau * i / 40) for i in range(41)], [(0.075, 0.42)] * 41, "lead", up=(0, 0, 1), exact=8), 45))
    for edge in (-0.3, 0.3):  # stitched along both edges
        parts += [tube([ring(a - 0.045, 0.075, 4.2 + edge), ring(a + 0.045, 0.075, 4.2 + edge)], [0.022, 0.022], "rope", up=(0, 0, 1), exact=5) for a in (math.tau * k / 38 for k in range(38))]
    buckle = 0.95
    for k in range(11):
        a = math.tau * (k + 0.5) / 11
        if abs(a - buckle) > 0.5:
            parts.append(panel(tube([ring(a, 0.05), ring(a, 0.1), ring(a, 0.27)], [0.17, 0.16, 0.01], "brass", up=(0, 0, 1), exact=4), 20))
    corners = [(-0.3, -0.52), (0.3, -0.52), (0.3, 0.52), (-0.3, 0.52), (-0.3, -0.52), (0.3, -0.52)]
    parts.append(panel(tube([ring(buckle + u, 0.13, 4.2 + h) for u, h in corners], [0.065] * 6, "usedsteel", up=tuple(way(buckle)), exact=6), 40))
    parts.append(tube([ring(buckle - 0.32, 0.19), ring(buckle, 0.2), ring(buckle + 0.34, 0.2)], [0.05, 0.05, 0.035], "usedsteel", up=(0, 0, 1), exact=6))
    # The tag, on its ring.
    loop = ring(0.12, 0.17, 3.76)
    parts.append(tube([loop + way(0.12) * (0.17 * math.cos(t)) + V(0, 0, 0.17 * math.sin(t)) for t in (math.tau * i / 14 for i in range(15))], [0.035] * 15, "usedsteel", up=tuple(way(0.12 + math.pi / 2)), exact=6))
    middle, face = loop + V(0, 0, -0.6) + way(0.12) * 0.02, (way(0.12) + V(0, 0, 0.1)).normalized()
    parts.append(panel(turned(middle - face * 0.04, middle + face * 0.05, [(0, 0.44), (0.02, 0.47), (0.07, 0.47), (0.09, 0.44), (0.09, 0.39), (0.06, 0.37), (0.06, 0.01)], "brass"), 30))
    return parts


def hound():
    """A club with somebody's head on the end: all black, tall and narrow, two sharp ears, and jagged fur standing off it down to a
    dog's collar. Three drawings of the fur and of the white rings it has for eyes, for the game to flick
    through, so it's never quite still; pupils that move by themselves; and long teeth, that open wide when it's swung."""
    out, across = club_face()
    centre = lambda z: out * (0.02 * max(0, z - 5) ** 2) + V(0, 0, z)  # it leans over to look at you
    shape = np.array(curve([(4.2, 0.55, 0.66), (5.4, 1.0, 0.95), (7, 1.3, 1.2), (9.5, 1.5, 1.4), (12, 1.8, 1.6), (13.8, 1.95, 1.65), (15.2, 1.75, 1.45), (16.2, 1.15, 1.0), (16.6, 0.5, 0.5)], 0.25))
    size = lambda z: [float(np.interp(z, shape[:, 0], shape[:, k])) for k in (1, 2)]
    skin = lambda z, a, k=1.0: centre(z) + across * (math.sin(a) * size(z)[0] * k) + out * (math.cos(a) * size(z)[1] * k)  # a: 0 at the face
    head = panel(loft([[skin(z, math.tau * i / 28) for i in range(28)] for z in shape[:, 0]], "ink", 0), 60)
    parts = club_stick(out, across)
    parts += Hand((0, 0, -1.3), (0, -0.05, -1), (1, 0.3, 0), (0, -1, 0), (0.64, 0.82), (2.0, -2.3, -6.2), (4.5, -8.6, -18.2), sweep=(238, 248, 248, 238), start=58, thumb=(-55, -165),
                  thumb_rise=1.3).build("club hand")
    pieces = {"Frame": join(parts, "Frame"), "Head": join([head], "Head")}

    def spike(at, way, long, r):
        way = way.normalized()
        sag = V(0, 0, 1) * 0.16 * long
        return tube([at - way * 0.35, at + way * long * 0.45, at + way * long * 0.8 + sag * 0.6, at + way * long + sag], [(r, r * 0.6), (r * 0.62, r * 0.4), (r * 0.25, r * 0.18), (0.01, 0.01)], "ink", exact=5)
    for drawing in range(1, 4):
        still, rng = random.Random(3), random.Random(20 + drawing)  # the same fur each time, drawn by a hand that shakes
        fur = []
        z = 4.9
        while z < 15.9:
            for k in range(12):
                a = math.tau * (k + 0.5 * still.random() + (0.5 if round(z / 0.8) % 2 else 0)) / 12
                off = abs((a + math.pi) % math.tau - math.pi)  # from the face
                long, r = still.uniform(1.0, 1.9) * lerp(0.75, 1.15, abs(math.sin(a))), still.uniform(0.3, 0.46)
                a += rng.uniform(-0.09, 0.09)
                long *= rng.uniform(0.85, 1.15)
                if off < 1.0 and z > 7.4:
                    continue  # nothing over its face
                h = z + still.uniform(-0.25, 0.25)
                fur.append(spike(skin(h, a, 0.92), (skin(h, a) - centre(h)).normalized() * 0.9 + V(0, 0, still.uniform(0.35, 0.95)), long, r))
            z += 0.8
        for s in (-1, 1):  # the ears
            foot = centre(15.2) + across * (s * 1.15)
            tip = foot + across * (s * (0.7 + rng.uniform(-0.12, 0.12))) - out * 0.2 + V(0, 0, 7.6 + rng.uniform(-0.3, 0.3))
            fur.append(tube([foot - V(0, 0, 0.7), foot + V(0, 0, 0.7), foot.lerp(tip, 0.5) + across * (s * 0.12), foot.lerp(tip, 0.82), tip], [(0.95, 0.7), (0.86, 0.6), (0.5, 0.36), (0.2, 0.15), (0.01, 0.01)], "ink", up=tuple(out), exact=8))
        pieces[f"Fur{drawing}"] = join([panel(o, 50) for o in fur], f"Fur{drawing}")
        # Each eye: a ring gone round with a pen, not meeting at the top or the bottom.
        eyes = []
        for s in (-1, 1):
            for side in (0, math.pi):
                points = []
                for i in range(9):
                    a = side + lerp(-1.3, 1.3, i / 8)
                    r = 0.74 + rng.uniform(-0.04, 0.04)
                    points.append(on_face(skin, centre, size, across, out, s * 0.84 + math.cos(a) * r * 0.86, 13.1 + math.sin(a) * r * 1.12, 0.1))
                eyes.append(tube(points, [(w, 0.05) for w in (0.03, 0.08, 0.1, 0.11, 0.12, 0.11, 0.1, 0.08, 0.03)], "chalk", up=tuple(out), exact=6))
        pieces[f"Eyes{drawing}"] = join([panel(o, 60) for o in eyes], f"Eyes{drawing}")
    spot = lambda u, z, up=0.12: on_face(skin, centre, size, across, out, u, z, up)
    pieces["Pupils"] = join([panel(tube([spot(s * 0.84, 13.1 + h, 0.12) for h in (-0.32, -0.2, 0, 0.2, 0.32)], [(w, 0.05) for w in (0.03, 0.08, 0.1, 0.08, 0.03)], "chalk", up=tuple(out), exact=6), 60) for s in (-1, 1)], "Pupils")
    # Two rows, each tooth between two of the other row's, in a grin that goes up at the ends.
    for name, root, way, longs in (("TeethTop", 11.05, -1, (0.8, 1.45, 1.0, 1.05, 1.5, 0.75)), ("TeethLow", 9.0, 1, (0.7, 1.3, 0.95, 1.1, 0.95, 1.35, 0.7))):
        teeth = []
        for k, long in enumerate(longs):
            u = (k - (len(longs) - 1) / 2) * 0.42
            up = root + 0.32 * u * u
            teeth.append(tube([spot(u, up + way * long * t, 0.2) for t in (0, 0.3, 0.65, 1)], [(0.17, 0.06), (0.14, 0.06), (0.08, 0.05), (0.01, 0.02)], "chalk", up=tuple(out), exact=6))
        pieces[name] = join([panel(o, 60) for o in teeth], name)
    finish(pieces, "Hound", 2048, views=((out.x, out.y, 0.25, 0.7), (out.x + across.x, out.y + across.y, 0.3, 0.7), (-out.x, -out.y, 0.5, 0.7)))


def on_face(skin, centre, size, across, out, u, z, up):
    """A point `u` across and `z` up, `up` off the front of the head."""
    w, d = size(z)
    return centre(z) + across * u + out * (d * math.sqrt(max(0.05, 1 - (u / w) ** 2)) + up)


def harpoon_parts(at=(0, 0, 0)):
    """The iron, its foot `at` that point: a long steel shank, a head with two barbs that fold out behind the point, and the ring the
    line's tied to."""
    x, y, z = at
    line = lambda a, b, profile, mat, n=16: turned((x, y, z + a), (x, y, z + b), profile, mat, n)
    parts = [line(0, 18.2, [(0, 0.3), (0.08, 0.36), (1.2, 0.36), (1.3, 0.26), (17.6, 0.24), (18.2, 0.3)], "usedsteel")]
    # The head: flat, broad, and ground on both sides to an edge.
    rows = curve([(17.8, 0.3, 0.27), (18.6, 0.42, 0.3), (19.6, 0.5, 0.27), (21.2, 0.62, 0.2), (22.6, 0.44, 0.13), (23.8, 0.18, 0.07), (24.4, 0.015, 0.015)], 0.3)
    parts.append(panel(loft([[(x + px * w, y + py * h, z + q) for px, py in ((1, 0), (0.45, 0.85), (0, 1), (-0.45, 0.85), (-1, 0), (-0.45, -0.85), (0, -1), (0.45, -0.85))] for q, w, h in rows], "usededge", 0), 30))
    for s in (-1, 1):
        parts.append(panel(tube([(x + s * 0.3, y, z + 20.9), (x + s * 0.72, y, z + 19.8), (x + s * 1.22, y, z + 18.4), (x + s * 1.6, y, z + 17.0)], [(0.2, 0.16), (0.24, 0.15), (0.2, 0.1), (0.02, 0.02)], "usedsteel", up=(0, 1, 0), exact=8), 50))
    parts.append(turned((x, y - 0.44, z + 20.9), (x, y + 0.44, z + 20.9), [(0, 0.12), (0.05, 0.17), (0.83, 0.17), (0.88, 0.12)], "honed", 12))
    # Whipped with cord where a hand goes, and the ring.
    wound = [(x + math.cos(math.tau * i / 12) * 0.29, y + math.sin(math.tau * i / 12) * 0.29, z + lerp(13.0, 15.2, i / 168)) for i in range(169)]
    parts.append(panel(tube(wound, 0.085, "rope", up=(0, 0, 1), exact=5), 60))
    parts += [line(12.2, 12.5, [(0, 0.26), (0.04, 0.42), (0.26, 0.42), (0.3, 0.26)], "honed"), circle((x, y - 0.75, z + 12.35), 0.4, 0.09, "honed", 0, 360, 18, 6)]
    return parts


def harpoon():
    """A line-throwing gun, the single-barrelled forty-five every ship had by the wheel to put a rope across to another, with a drum of
    orange line slung under the muzzle. Somebody stopped putting ropes across: there's a whaling iron in it now, and a score
    kept on the drum."""
    w = 0.92
    parts = [turned((0, 0, 0), (0, 0, 17), [(0, 0.4), (0, 0.86), (2.4, 0.84), (4.5, 0.72), (15.2, 0.66), (15.3, 0.8), (16.7, 0.8), (17.0, 0.74), (17.0, 0.44), (12, 0.42)], "blued", 28), cyl((0, 0, 15.4), (0, 0, 15.42), 0.43, "black", 16)]
    parts += [slab([(0.1, 0.8, 0.05), (2.5, 0.78), (15.2, 0.62), (15.2, 0.4), (0.1, 0.4)], -0.16, 0.16, "gunmetal", 0.03), turned((0, 0, 14.6), (0, 0, 15.25), [(0, 0.66), (0.05, 0.78), (0.6, 0.78), (0.65, 0.66)], "gilt", 24)]
    narrow = lambda z, y: 1 if z > -1.6 else lerp(1, 0.8, min(1, (-1.6 - z) / 3.2))
    parts += [panel(slab([(0, 0.72, 0.08), (0, -0.7, 0.04), (2.1, -0.7, 0.2), (2.6, -1.1, 0.4), (2.3, -1.7, 0.45), (-3.0, -1.74, 0.6), (-4.7, -1.5, 0.3), (-4.85, 0.24, 0.2), (-3.2, 0.62, 0.6), (-1.2, 0.86, 0.5)], -w, w, "casehard", 0.2, narrow), 40)]
    parts += [o for s in (-1, 1) for z, y, r in ((1.6, -1.15, 0.2), (-1.5, -1.05, 0.13), (-3.6, -0.6, 0.12)) for o in screw((s * (w * narrow(z, y) - 0.02), y, z), s, r, "blued")]
    parts += [slab([(-1.4, 0.7), (-1.5, 0.94, 0.1), (-2.6, 0.86, 0.4), (-3.7, 0.74, 0.1), (-4.2, 0.58, 0.1), (-4.2, 0.36), (-2.6, 0.5)], -0.3, 0.3, "blued", 0.05)]
    guard = curve([(0, -1.72, -1.9), (1, -2.45, -2.1), (2, -3.05, -2.8), (3, -3.2, -3.7), (4, -2.95, -4.7), (5, -2.3, -5.5), (6, -2.02, -6.2), (7, -2.18, -7.4)], 0.12)
    parts += [panel(tube([(0, y, z) for _, y, z in guard], [(0.24, 0.09)] * len(guard), "gilt", up=(1, 0, 0), exact=8), 60), trigger(-1.6, -3.4, 1.1)]
    parts += [rod([(0, -0.6, -4.7, 0.76, 0.86), (0, -1.05, -6.9, 0.74, 0.86), (0, -1.62, -8.9, 0.8, 1.12), (0, -1.98, -10.3, 0.84, 1.3), (0, -2.25, -12.2, 0.88, 1.4), (0, -3.25, -19, 0.96, 2.3)], "wood", 18, (0, 1, 0)), slab([(-18.8, -1.0, 0.3), (-18.8, -5.5, 0.3), (-19.7, -5.6, 0.4), (-19.7, -1.0, 0.4)], -1.0, 1.0, "gilt", 0.14)]
    fore = loft([[(x * 0.98 * wide, -0.1 - y * deep, z) for x, y in ((-1, 0), (-1.06, 0.3), (-1.0, 0.66), (-0.72, 0.95), (-0.3, 1.04), (0.3, 1.04), (0.72, 0.95), (1.0, 0.66), (1.06, 0.3), (1, 0), (0, -0.1))] for z, wide, deep in curve(((2.7, 0.94, 1.45), (4.2, 0.98, 1.5), (8, 0.96, 1.42), (9.2, 0.9, 1.3), (9.5, 0.8, 1.1)), 0.25)], "wood", 0)
    parts.append(panel(fore, 50))
    # The drum, on two straps under the muzzle, its lid towards you missing a screw; five strokes of white on the side.
    dy, dr = -2.55, 1.72
    parts += [turned((0, dy, 10.0), (0, dy, 15.4), [(0, dr - 0.25), (0.08, dr), (0.5, dr), (0.55, dr - 0.1), (4.8, dr - 0.1), (4.85, dr), (5.3, dr), (5.4, dr - 0.25), (5.4, 0.5), (5.0, 0.4)], "buoy", 40), turned((0, dy, 9.94), (0, dy, 10.02), [(0, dr - 0.5), (0.08, dr - 0.45)], "darksteel", 30), cyl((0, dy, 15.02), (0, dy, 15.05), 0.42, "black", 16)]
    parts += [turned((math.cos(a) * 1.0, dy + math.sin(a) * 1.0, 9.86), (math.cos(a) * 1.0, dy + math.sin(a) * 1.0, 9.98), [(0, 0.1), (0.04, 0.15), (0.12, 0.15)], "honed", 10) for a in (0.7, 2.3, 3.9)]
    for z in (10.9, 13.9):
        parts += [wrapped((0, dy), dr + 0.02, 20, 160, z, z + 0.55, "darksteel", 0.1), wrapped((0, dy), dr + 0.02, 200, 340, z, z + 0.55, "darksteel", 0.1), wrapped((0, 0), 0.82, -20, 200, z, z + 0.55, "darksteel", 0.1)]
        parts += [slab([(z, 0.1, 0.02), (z + 0.55, 0.1, 0.02), (z + 0.55, dy + 0.6, 0.02), (z, dy + 0.6, 0.02)], *sorted((s * 0.86, s * 0.98)), "darksteel", 0.02) for s in (-1, 1)]
    for k, (a0, a1, dz) in enumerate(((176, 200, 0), (175, 201, 0), (177, 199, 0), (175, 200, 0), (180, 196, 0))):
        if k < 4:
            parts.append(wrapped((0, dy), dr - 0.1, a0, a1, 11.75 + 0.42 * k, 11.88 + 0.42 * k, "chalk", 0.025))
        else:
            parts.append(panel(tube([(math.cos(math.radians(a)) * (dr - 0.07), dy + math.sin(math.radians(a)) * (dr - 0.07), z) for a, z in ((197, 11.5), (191, 12.1), (185, 12.8), (179, 13.4))], [(0.03, 0.07)] * 4, "chalk", up=(1, 0, 0), exact=6), 60))
    parts += Hand((0, -1.2, -7.2), (0, -0.26, -1), (1, 0.35, 0), (0, -1, 0), (0.84, 0.98), (2.4, -3.1, -11.6), (5.2, -9.6, -23), sweep=(215, 240, 240, 230), start=54,
                  index=[(1.4, -1.25, -5.8), (1.4, -1.75, -4.9), (0.9, -2.2, -4.2), (0.28, -2.35, -4.0)], thumb=(-55, -165), thumb_rise=0.9).build("harpoon hand")
    hand = Hand((0, -0.7, 6.3), (0, 0, -1), (-0.15, -1, 0), (1, 0, 0), (0.94, 1.12), (-2.6, -4.0, 1.3), (-13.5, -9, -10.9), sweep=(155, 160, 160, 155), start=42, thumb=(-60, -128), thumb_rise=0.4).build("harpoon fore hand", **TORN)
    foot = (0, 0, IRON[2])
    iron = harpoon_parts(foot)
    # The line, out of the drum's mouth and up to the ring.
    ring = IRON[2] + 12.35
    line = [panel(tube([(0, dy, 10.4), (0, dy, 15.0), (0, dy - 0.05, 16.4), (0.05, dy - 0.15, 18.2), (0.02, -1.9, ring - 1.6), (0, -1.15, ring)], [0.11] * 6, "buoy", exact=8), 70)]  # its lower end runs back inside the drum, for when it's drawn out
    grip = V(0, 0, IRON[2] + 14.1)
    wrist = grip + WARHEAD_ARM.normalized() * 3.6
    load = Hand(tuple(grip), (0, 0, 1), WARHEAD_ARM, (-1, 0, 0), (0.42, 0.42), wrist, wrist + WARHEAD_ARM, sweep=(215, 225, 225, 215), start=48, thumb=(-60, -165), thumb_rise=0.5).build("iron hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "ForeHand": join(hand, "ForeHand", (0, -2.7, 7.6)), "Rocket": join(iron, "Rocket", IRON), "Line": join(line, "Line", IRON), "RocketHand": join(load, "RocketHand", IRON)}, "Harpoon", 2048, at=(4.2, -5.4, 14))


def harpoon_shot():
    """The iron on its way, its point at the middle. The game draws the line."""
    parts = harpoon_parts((0, 0, -24.4))
    finish({"HarpoonShot": join(parts, "HarpoonShot")}, "HarpoonShot", 512, views=((1, 0.4, 0.8), (-1, 0.4, -1)))


def nail_gun():
    """An N80, the coil-fed framing nailer that built half of the seventies' houses: a finned black cap over the piston, an
    ochre body cut in flats, a rubber grip, a black steel nose, and a canister of nails hung aslant under it behind a spoked
    lid. Whoever had it last kept their pencil taped to the side."""
    y = 1.6
    line = lambda a, b, profile, mat, n=32: turned((0, y, a), (0, y, b), profile, mat, n)
    ring = lambda w, z, c=0.42, h=None: [(p * w, y + q * (h or w), z) for p, q in ((-1, c - 1), (c - 1, -1), (1 - c, -1), (1, c - 1), (1, 1 - c), (1 - c, 1), (c - 1, 1), (-1, 1 - c))]
    cap = [(-6.35, 0.98), (-6.25, 1.08)] + [(-6.15 + 0.36 * k + d, lerp(1.14, 1.64, k / 4) - q) for k in range(5) for d, q in ((0, 0.13), (0.05, 0), (0.2, 0), (0.25, 0.13))] + [(-4.4, 1.62)]
    parts = [panel(loft([ring(w, z) for z, w in cap], "rubber", 0), 25), line(-6.72, -6.2, [(0, 0.66), (0.06, 0.8), (0.4, 0.84)], "rubber", 28), line(-6.76, -6.7, [(0, 0.24), (0.05, 0.3)], "honed", 12)]
    parts += [panel(loft([ring(w, z, c) for z, w, c in ((-4.42, 1.5, 0.42), (-4.35, 1.6, 0.42), (-3.7, 1.62, 0.42), (-3.6, 1.52, 0.44), (-1.0, 1.46, 0.46), (1.6, 1.2, 0.5), (2.6, 0.98, 0.52), (2.7, 0.9, 0.52))], "yellow", 0), 25)]
    for p, q in ((-1, -1), (-1, 1), (1, -1), (1, 1)):  # the bolts that hold the cap down
        parts += [turned((p * 1.12, y + q * 1.12, -4.75), (p * 1.12, y + q * 1.12, -3.3), [(0, 0.17), (0.08, 0.23), (1.35, 0.23), (1.45, 0.17)], "honed", 10)]
    parts += [slab([(-3.2, y + 0.55, 0.1), (-0.5, y + 0.55, 0.1), (-0.5, y - 0.55, 0.1), (-3.2, y - 0.55, 0.1)], 1.4, 1.545, "darksteel", 0.03)]  # the maker's plate, its name long worn off
    pencil = lambda z, x: (-1.66 + x, y + 0.12 + 0.04 * z, z)
    parts += [panel(tube([pencil(z, 0.05) for z in (-3.3, 1.9)], [(0.24, 0.13)] * 2, "red", up=(1, 0, 0), exact=8), 40), panel(tube([pencil(1.9, 0.05), pencil(2.5, 0.05)], [(0.24, 0.13), (0.09, 0.06)], "crate", up=(1, 0, 0), exact=8), 40), panel(tube([pencil(2.48, 0.05), pencil(2.72, 0.05)], [(0.09, 0.06), (0.03, 0.03)], "black", up=(1, 0, 0), exact=6), 40)]
    parts += [panel(loft([ring(lerp(1.52, 1.4, (z + 3.6) / 2.6 * 0.5) + 0.03 + (0.02 if 0.05 < d < 0.8 else 0), z + d, 0.45) for d in (0, 0.06, 0.8, 0.86)], "tape", 0), 25) for z in (-2.9,)]
    parts += [slab([(-0.1, y + 0.6), (0.65, y + 0.62), (0.68, y - 0.3), (-0.12, y - 0.32)], -1.64, -1.2, "tape", 0.05)]
    # The neck, the grip and its foot, and the brass the hose goes on.
    parts += [rod([(0, 0.9, -2.9, 1.15, 1.75), (0, 0.1, -3.05, 1.0, 1.5), (0, -0.7, -3.3, 0.82, 1.12), (0, -1.05, -3.35, 0.76, 1.0)], "yellow", 24)]
    parts += [rod([(0, -0.95, -3.35, 0.7, 0.92), (0, -1.1, -3.37, 0.76, 0.98), (0, -2.9, -3.55, 0.74, 0.92), (0, -4.6, -3.75, 0.78, 0.98), (0, -4.8, -3.77, 0.7, 0.9)], "rubber", 20)]
    parts += [turned((0, -4.7, -3.76), (0, -6.35, -3.93), [(0, 0.95), (0.1, 1.12), (0.5, 1.14), (0.56, 1.04), (0.7, 1.04), (0.76, 1.14), (1.3, 1.14), (1.55, 1.0), (1.65, 0.7)], "yellow", 26)]
    parts += [turned((0, -6.2, -3.92), (0, -7.9, -4.1), [(0, 0.5), (0.35, 0.52), (0.4, 0.34), (0.8, 0.34), (0.85, 0.25), (1.2, 0.25), (1.3, 0.32), (1.5, 0.32), (1.65, 0.2)], "honed", 14)]
    parts += [trigger(0.1, -1.2, 1.5, "blued")]
    for s in (-1, 1):
        for z, h in ((-1.6, 0.55), (0.3, 0.75)):
            parts += screw((s * (1.12 if z < 0 else 0.98), h, z), s, 0.2, "honed")
    # The nose: a flat channel the nail runs down, the shoe that has to be pressed on something first, and the wire to it.
    nose = slab([(1.2, 2.3, 0.15), (5.4, 2.12, 0.15), (5.6, 1.9, 0.1), (5.6, 1.15, 0.1), (4.2, 0.72, 0.3), (1.2, 0.5, 0.2)], -0.44, 0.44, "darksteel", 0.08)
    seams(nose, *(((s * 0.44, 1.62, 3.6), (0.12, 0.16, 3.0)) for s in (-1, 1)))
    parts += [nose, line(5.3, 6.5, [(0, 0.5), (0.1, 0.58), (0.9, 0.52), (1.2, 0.44), (1.2, 0.24), (0.5, 0.22)], "honed", 18), line(6.0, 6.02, [(0, 0.24), (0.02, 0.24)], "black", 10)]
    for k in range(6):
        a = math.radians(60 * k)
        parts.append(box((math.cos(a) * 0.36, y + math.sin(a) * 0.36, 6.55), (0.16, 0.16, 0.3), "honed", rot=rz(math.degrees(a)), edge=0.03))
    parts.append(panel(tube([(-0.62, 0.7, -0.4), (-0.95, 0.9, 0.9), (-0.66, 1.25, 2.4), (-0.6, 1.4, 4.4), (-0.52, 1.5, 5.6)], [0.11] * 5, "honed", exact=8), 60))
    # What the drum hangs from: the throat above it, a rib along from the foot, and half a cradle on the right.
    parts += [slab([(1.0, 0.8, 0.1), (3.9, 0.95, 0.1), (3.9, -1.35, 0.15), (1.0, -1.35, 0.15)], -0.58, 0.58, "darksteel", 0.1)]
    parts += [slab([(-3.1, -5.0, 0.2), (-0.6, -5.4, 0.8), (1.1, -6.6, 0.3), (1.1, -7.25, 0.2), (-0.9, -6.5, 0.8), (-3.1, -6.0, 0.2)], -0.3, 0.3, "yellow", 0.1)]
    parts += [wrapped((0, DRUM[1]), 2.68, 262, 345, 0.95, 3.7, "darksteel", 0.16)]
    parts += pistol_hand((0, -2.75, -3.55), "nail gun hand", (1.0, -3.3, -7.4), (4.5, -10.4, -19), [(0.98, -1.3, -3.1), (1.02, -1.2, -1.9), (0.8, -1.1, -0.85), (0.28, -1.15, -0.5)], axis=(0, -1, -0.1), size=(0.93, 0.92))

    # The canister: a cage of nails on their wires, in rings. The lid over their heads is five spokes and a hub.
    dy = DRUM[1]
    cup = turned((0, dy, 0.7), (0, dy, 4.2), [(2.7, 2.3), (0.2, 2.36), (0, 2.42), (0.06, 2.56), (0.3, 2.62), (0.5, 2.54), (2.9, 2.54), (3.1, 2.6), (3.4, 2.36), (3.5, 1.9), (3.5, 0.3)], "rubber", 48)
    for k in range(9):
        a = math.tau * k / 9
        cut(cup, box((math.cos(a) * 2.5, dy + math.sin(a) * 2.5, 2.55), (1.0, 1.15, 1.7), "rubber", rot=rz(math.degrees(a)), edge=0))
    drum = [panel(cup, 40), turned((0, dy, 0.55), (0, dy, 0.75), [(0, 0.5), (0.05, 0.62), (0.2, 0.62)], "darksteel", 20), turned((0, dy, 0.5), (0, dy, 3.4), [(0, 0.22), (0.05, 0.3), (2.8, 0.3)], "honed", 16)]
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        drum.append(panel(tube([(math.cos(a) * r, dy + math.sin(a) * r, 0.72) for r in (0.45, 1.4, 2.45)], [(0.22, 0.07), (0.14, 0.07), (0.24, 0.08)], "darksteel", up=(0, 0, 1), exact=8), 60))
    for r, n in ((2.0, 27), (1.52, 20), (1.04, 13)):
        for k in range(n):
            a = math.tau * k / n + r
            c = V(math.cos(a) * r, dy + math.sin(a) * r, 0)
            drum.append(turned(c + V(0, 0, 0.98), c + V(0, 0, 3.3), [(0, 0.12), (0.03, 0.17), (0.08, 0.17), (0.12, 0.07), (2.3, 0.07)], "gilt", 8))
        drum += [turned((0, dy, z), (0, dy, z + 0.05), [(0, r - 0.08), (0, r + 0.09), (0.05, r + 0.09), (0.05, r - 0.08)], "gilt", 30) for z in (1.6, 2.6)]
    drum = [moved(o, rot=rx(-9), about=DRUM) for o in drum]  # the nails lie aslant, so the canister hangs that way
    drum.append(chamfer(box((0, dy + 2.7, 2.4), (0.9, 0.5, 2.2), "darksteel", edge=0), 0.07))
    # The other hand has it by the left side, thumb over the top.
    held = RAISED.transposed() @ V(-8, -13, -6)
    wrist = V(*DRUM) + V(-3.9, -1.4, -1.9) + held.normalized() * 1.6
    swap = Hand(V(*DRUM), (0, 0, 1), (-1, -0.3, 0), (0, -1, 0), (2.56, 2.56), wrist, wrist + held, sweep=(92, 96, 96, 90), start=33, thumb=(-22, -62), thumb_rise=0.7).build("drum hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "Magazine": join(drum, "Magazine", DRUM), "MagazineHand": join(swap, "MagazineHand", DRUM)}, "NailGun", 2048, scale=0.9)


def flare_gun():
    """A P2A1, the signal pistol every NATO boat and jeep had in a box from the seventies on: a fat steel barrel an inch across
    the bore, broken open on a hinge at the front of a black plastic frame. Somebody handed this one in, so it has a luggage
    label tied round the muzzle and never collected."""
    line = lambda a, b, profile, mat, n=36: turned((0, 0, a), (0, 0, b), profile, mat, n)
    barrel = [line(0, 6.3, [(0, 0.56), (0, 0.8), (0.1, 0.84), (1.05, 0.84), (1.15, 0.76), (5.3, 0.74), (5.4, 0.8), (5.9, 0.8), (5.98, 0.74), (6.25, 0.74), (6.3, 0.7), (6.3, 0.56), (3, 0.56)], "blued"), line(0.01, 0.0, [(0, 0.56), (0.01, 0.56)], "black", 20),
              line(4.4, 4.42, [(0, 0.55), (0.02, 0.55)], "black", 20)]
    # A flat along the top to look down, the lump it turns on, and the ribs that keep it square in the frame.
    barrel += [slab([(0.15, 0.7), (0.15, 0.93, 0.05), (5.9, 0.87, 0.05), (5.9, 0.6)], -0.17, 0.17, "gunmetal", 0.03), slab([(5.55, 0.8), (5.6, 1.05, 0.08), (5.85, 1.05, 0.05), (5.9, 0.8)], -0.06, 0.06, "blued", 0.02)]
    barrel += [slab([(0.1, -0.6), (0.1, -0.98, 0.08), (1.6, -0.98, 0.1), (2.9, -1.1, 0.1), (3.1, -1.5, 0.2), (3.95, -1.5, 0.3), (4.2, -0.9, 0.2), (4.5, -0.6)], -0.3, 0.3, "blued", 0.05)]
    for z in (1.9, 2.25, 2.6):
        barrel.append(line(z, z + 0.16, [(0, 0.72), (0.03, 0.79), (0.13, 0.79), (0.16, 0.72)], "blued"))
    # The label: brown card with a reinforced hole, on a loop of string.
    barrel.append(panel(tube([(math.cos(a) * 0.86, math.sin(a) * 0.86, 5.12 + 0.05 * math.sin(3 * a)) for a in (math.tau * k / 24 for k in range(25))], [0.05] * 25, "rope", up=(0, 0, 1), exact=6), 60))
    barrel.append(panel(tube([(-0.84, -0.1, 5.12), (-1.02, -0.5, 5.08), (-1.02, -0.86, 5.0)], [0.045] * 3, "rope", exact=6), 60))
    card = slab([(4.45, -1.0, 0.0), (4.7, -0.76, 0.0), (5.3, -0.76, 0.0), (5.55, -1.0, 0.0), (5.6, -2.95, 0.04), (4.42, -2.95, 0.04)], -1.045, -1.005, "card", 0.008)
    barrel += [moved(o, rot=rx(8) @ rz(-4), about=(-1.02, -0.86, 5.0)) for o in (card, circle((-1.025, -0.95, 5.0), 0.1, 0.035, "red", 0, 360, 14, 6))]
    for k, b in enumerate((5.4, 5.25, 5.4, 5.0)):  # what it says, in somebody's best capitals
        y = -1.45 - 0.33 * k
        barrel.append(moved(slab([(4.62, y), (b, y), (b, y - 0.08), (4.62, y - 0.08)], -1.06, -1.045, "black", 0), rot=rx(8) @ rz(-4), about=(-1.02, -0.86, 5.0)))

    # The frame: a standing breech with a hood over it, a tray for the barrel, and a hollow grip, all one moulding.
    parts = [slab([(-0.04, 0.9, 0.06), (-0.04, -1.0, 0.05), (3.0, -1.02, 0.08), (4.05, -0.86, 0.25), (4.15, -1.5, 0.3), (3.3, -1.75, 0.3), (0.6, -1.62, 0.3), (-1.4, -1.5, 0.2), (-2.35, -0.9, 0.5), (-2.5, 0.1, 0.5), (-1.5, 0.98, 0.5), (-0.5, 1.02, 0.1)], -0.8, 0.8, "moulded", 0.16)]
    seams(parts[0], *(((s * 0.8, -1.32, 1.7), (0.1, 0.09, 3.4)) for s in (-1, 1)))
    parts += [turned((0, 0, -0.06), (0, 0, 0.0), [(0, 0.74), (0.06, 0.74)], "honed", 26), turned((0, 0, -0.02), (0, 0, 0.02), [(0, 0.12), (0.04, 0.1)], "black", 10)]
    parts += [turned((-0.9, *FLARE_HINGE[1:]), (0.9, *FLARE_HINGE[1:]), [(0, 0.2), (0.06, 0.27), (1.74, 0.27), (1.8, 0.2)], "honed", 18)]
    # The catch, under the tray in front of the guard; and the cocking piece, low and flat at the back.
    parts += [slab([(2.55, -1.62), (2.6, -2.0, 0.1), (3.35, -2.1, 0.15), (3.5, -1.65)], -0.34, 0.34, "blued", 0.07), *(slab([(z, -2.0), (z, -2.12, 0.02), (z + 0.09, -2.12, 0.02), (z + 0.09, -2.0)], -0.3, 0.3, "blued", 0.01) for z in (2.75, 2.93, 3.11))]
    parts += [slab([(-2.2, -0.1, 0.1), (-2.3, 0.42, 0.15), (-2.75, 0.4, 0.12), (-2.85, -0.2, 0.15)], -0.26, 0.26, "blued", 0.05)]
    parts += [circle((0, -1.98, 1.55), 1.0, (0.24, 0.12), "moulded", 160, 392), trigger(-1.35, 1.55, 1.0)]
    keys = [(0, -1.1, -0.95, 0.72, 1.12), (0, -1.95, -1.2, 0.7, 0.94), (0, -3.25, -1.65, 0.7, 0.94), (0, -4.85, -2.3, 0.72, 1.06), (0, -5.6, -2.6, 0.76, 1.12), (0, -5.85, -2.7, 0.64, 0.98)]
    parts += [rod(keys, "moulded", 20), circle((0, -6.1, -2.75), 0.32, 0.07, "honed", 0, 360, 18, 8)]
    parts += [o for s in (-1, 1) for y, z in ((-2.1, -1.15), (-5.2, -2.45)) for o in screw((s * 0.68, y, z), s, 0.14, "honed")]
    parts += [o for s in (-1, 1) for y, z in ((0.35, -1.5), (-1.0, -1.7)) for o in screw((s * 0.8, y, z), s, 0.15, "honed")]
    parts += pistol_hand((0, -3.1, -1.6), "flare gun hand", (1.0, -3.65, -5.45), (4.5, -10.55, -16.75), [(0.98, -1.75, -1.05), (1.05, -1.7, 0.05), (0.82, -1.85, 1.0), (0.3, -2.0, 1.35)], size=(0.95, 0.9))
    round_ = shell((0, 0, 0.3), 3.3, 0.5)
    finish({"Frame": join(parts, "Frame"), "Barrels": join(barrel, "Barrels", FLARE_HINGE), "Shells": join(round_, "Shells", FLARE_HINGE), "ShellHand": join(shell_hand(), "ShellHand", FLARE_HINGE)}, "FlareGun", 2048, at=(5.6, -5.6, 9.5), scale=0.7)


def finer(objs, times):
    """More of the picture for these."""
    for o in objs:
        o.data.attributes.new("detail", "FLOAT", "POINT").data.foreach_set("value", [times] * len(o.data.vertices))
    return objs


def pearl_panel(side):
    """One grip: a flat slab, a hair fuller in the middle, with one crisp bevel all round."""
    front = curve([(-0.2, -1.66), (-1.4, -1.74), (-3.0, -2.0), (-5.62, -2.5)], 0.18)  # (y, z), down the front and the back
    back = curve([(-0.2, -3.5), (-1.0, -3.72), (-2.4, -4.1), (-4.0, -4.86), (-5.0, -5.3), (-5.62, -5.38)], 0.18)
    front, back = (sorted(e, reverse=True) for e in (front, back))
    b_at = lambda v: (lambda k: tuple(lerp(p, q, k % 1) for p, q in zip(back[int(k)], back[min(int(k) + 1, len(back) - 1)])))(v * (len(back) - 1))
    f_at = lambda v: (lambda k: tuple(lerp(p, q, k % 1) for p, q in zip(front[int(k)], front[min(int(k) + 1, len(front) - 1)])))(v * (len(front) - 1))
    down, over = ([0, 0.022, *(0.022 + 0.956 * k / 24 for k in range(1, 24)), 0.978, 1], [0, 0.045, *(0.045 + 0.91 * k / 10 for k in range(1, 10)), 0.955, 1])
    verts, faces, m = [], [], len(over) - 1
    for v in down:
        (y, z), (by, bz) = f_at(v), b_at(v)
        for u in over:
            rim = u in (0, 1) or v in (0, 1)
            full = 0.76 if rim else 0.86 + 0.05 * (1 - (2 * u - 1) ** 2)
            verts.append(V(side * full, lerp(y, by, u), lerp(z, bz, u)))
    for i in range(len(down) - 1):
        for j in range(m):
            a = i * (m + 1) + j
            faces.append((a, a + 1, a + m + 2, a + m + 1))
    n = len(down) - 1
    edge = [j for j in range(m + 1)] + [i * (m + 1) + m for i in range(1, n + 1)] + [n * (m + 1) + j for j in range(m - 1, -1, -1)] + [i * (m + 1) for i in range(n - 1, 0, -1)]
    base = len(verts)
    verts += [V(side * 0.5, verts[k].y, verts[k].z) for k in edge]
    faces += [(edge[k], edge[(k + 1) % len(edge)], base + (k + 1) % len(edge), base + k) for k in range(len(edge))] + [tuple(range(base, base + len(edge)))]
    return panel(edit(make("pearl", verts, faces, "pearl"), lambda bm: bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])), 22)


def strap(keys, mat):
    """Flat bar bent edge on: (y, z, how thick, how wide) down its middle, with its corners just broken."""
    rows = curve([(k, *key) for k, key in enumerate(keys)], 0.12)
    rings = []
    for k, (_, y, z, thick, wide) in enumerate(rows):
        a, b = rows[max(k - 1, 0)], rows[min(k + 1, len(rows) - 1)]
        d = V(0, b[1] - a[1], b[2] - a[2]).normalized()
        n, c = V(0, -d.z, d.y), 0.022
        rings.append([V(0, y, z) + V(x, 0, 0) + n * h for x, h in ((-wide, -thick + c), (-wide, thick - c), (-wide + c, thick), (wide - c, thick), (wide, thick - c), (wide, -thick + c), (wide - c, -thick), (-wide + c, -thick))])
    return panel(loft(rings, mat, 0), 30)


def pistol():
    """A High Power, the 1935 nine millimetre that half the world's armies still wore in the seventies: thirteen in the grip and a
    ring for a hammer. This one was somebody's present to himself: nickelled, scrolled all over by an engraver, and gripped in
    mother of pearl with the patron saint of businessmen painted on both sides. He's holding the money."""
    w = 0.72
    # Flat sides up to a hard shoulder, a tight curve over, and a flat along the top.
    half = lambda w: [(w, 1.3), (0.9 * w, 1.455), (0.74 * w, 1.57), (0.52 * w, 1.645), (0.3 * w, 1.675), (0.27 * w, 1.7)]
    top = lambda w, foot: [(w, foot), *half(w), *((-x, y) for x, y in half(w)[::-1]), (-w, foot)]
    ring = lambda z, w, foot, k=1.0: [(x * k, lerp(0.8, y, k), z) for x, y in top(w, foot)]
    body = panel(loft([ring(-4.2, w, 0.06, 0.97), ring(-4.17, w, 0.06), ring(4.07, w, 0.06), ring(4.1, w, 0.06, 0.97)], "engraved", 0), 24)
    # Ahead of the frame it comes down to the frame's own depth, thinner, with one plain hollow run along it.
    nose_w = 0.655
    side = [(nose_w - 0.03, -0.42), (nose_w, -0.39), (nose_w, 0.33), (nose_w - 0.085, 0.37), (nose_w - 0.085, 0.65), (nose_w, 0.69), *half(nose_w)]
    around = side + [(-x, y) for x, y in side[::-1]]
    nose = panel(loft([[(x * k, lerp(0.6, y, k), z) for x, y in around] for z, k in ((3.98, 1), (6.76, 1), (6.8, 0.965))], "engraved", 0), 24)
    paint(nose, "nickel", lambda c: (0.33 < c.y < 0.69 and 0.5 < abs(c.x) < nose_w - 0.01) or c.z > 6.77)
    port = box((0.62, 1.42, 1.02), (1.0, 0.86, 2.05), "nickel", edge=0)
    cut(body, port)
    slide = finer([body, nose], 1.5)
    slide += [turned((0, 0.93, 6.7), (0, 0.93, 6.86), [(0, 0.52), (0.13, 0.52), (0.16, 0.49), (0.16, 0.37), (0.02, 0.36)], "nickel", 28)]
    for s in (-1, 1):  # cut to be pulled: gilt, leaning a little
        slide.append(slab([(-0.86, 1.3), (-0.98, 0.42), (-3.36, 0.42), (-3.24, 1.3)], *sorted((s * (w - 0.02), s * (w + 0.012))), "gilt", 0.004))
        for k in range(15):
            z = -1.0 - 0.157 * k
            slide.append(panel(hull([(x, y, z + (0.055 if y > 1 else -0.055) + d) for y in (0.45, 1.27) for x, d in ((s * (w - 0.02), -0.068), (s * (w - 0.02), 0.068), (s * (w + 0.055), -0.02), (s * (w + 0.055), 0.02))], "gilt", 0), 20))
    slide.append(turned((-w - 0.02, 0.86, -2.1), (-w - 0.062, 0.86, -2.1), [(0, 0.09), (0.04, 0.09)], "black", 10))
    # Both sights are low and fixed: a blade with a rounded back, and a notch no taller.
    slide += [slab([(6.48, 1.62), (6.46, 1.8, 0.05), (6.24, 1.96, 0.08), (5.98, 1.96, 0.02), (5.9, 1.62)], -0.085, 0.085, "nickel", 0.01)]
    slide += [slab([(-3.12, 1.6), (-3.36, 1.94, 0.03), (-3.8, 1.95), (-3.8, 1.6)], *sorted((s * 0.075, s * 0.36)), "nickel", 0.01) for s in (-1, 1)] + [box((0, 1.7, -3.52), (0.2, 0.1, 0.5), "black", edge=0)]

    narrow = lambda z, y: 1 if y > -0.75 else 0.94
    frame_ = slab(PISTOL, -0.6, 0.6, "engraved", 0.035, narrow)
    parts = finer([frame_], 1.5) + finer([pearl_panel(s) for s in (-1, 1)], 2.4)
    parts += [box((s * 0.6, -0.05, 1.6), (0.05, 0.05, 4.6), "nickel", edge=0) for s in (-1, 1)]
    parts += [strap([(y, z, 0.085, 0.27) for y, z in ((-0.5, 1.66), (-1.15, 1.6), (-1.78, 1.28), (-2.16, 0.64), (-2.27, -0.2), (-2.24, -0.95), (-2.12, -1.6))], "nickel")]
    parts += [strap([(-0.5, -0.8, 0.2, 0.19), (-0.95, -0.86, 0.15, 0.19), (-1.4, -0.72, 0.1, 0.19), (-1.8, -0.36, 0.075, 0.18), (-2.0, -0.04, 0.05, 0.16)], "gilt")]
    # The barrel, seen through the port and at the muzzle.
    parts += [turned((0, 0.93, -0.4), (0, 0.93, 6.92), [(0, 0.5), (0.04, 0.56), (2.6, 0.56), (2.7, 0.35), (7.26, 0.35), (7.32, 0.31), (7.32, 0.2), (6.9, 0.19)], "nickel", 24), cyl((0, 0.93, 6.6), (0, 0.93, 6.62), 0.2, "black", 14)]
    # The hammer: a ring on a short neck.
    parts += [panel(lathe((-0.13, 1.16, -5.02), (0.13, 1.16, -5.02), [(0.02, 0.19), (0, 0.21), (0, 0.36), (0.025, 0.385), (0.235, 0.385), (0.26, 0.36), (0.26, 0.21), (0.24, 0.19), (0.02, 0.19)], "nickel", caps=False, exact=32), 25), slab([(-4.0, 0.5), (-4.0, 1.1, 0.05), (-4.72, 1.3), (-4.78, 0.94), (-4.4, 0.4, 0.1)], -0.13, 0.13, "nickel", 0.012)]
    # On the left: the lever that holds the slide back, with its round pad, the safety behind it and the magazine's button.
    lever = [slab([(1.75, 0.28, 0.04), (1.75, 0.05, 0.03), (-1.2, 0.02), (-1.2, 0.25)], -0.8, -0.6, "nickel", 0.012), slab([(1.68, 0.04), (1.66, 0.42, 0.14), (1.42, 0.66, 0.12), (1.16, 0.66, 0.12), (0.92, 0.42, 0.14), (0.9, 0.04)], -0.88, -0.62, "nickel", 0.022)]
    lever += [slab([(-1.08, 0.42), (-1.72, 0.42), (-1.72, -0.1), (-1.08, -0.1)], -0.96, -0.6, "nickel", 0.014)] + [box((-0.99, 0.32 - 0.105 * k, -1.4), (0.05, 0.05, 0.6), "nickel", edge=0) for k in range(4)]
    safety = [slab([(-3.42, 0.1, 0.05), (-3.5, 0.3, 0.05), (-4.42, 0.24, 0.05), (-4.5, -0.1, 0.05), (-4.0, -0.3, 0.12)], -0.78, -0.56, "nickel", 0.015), slab([(-3.6, 0.26), (-4.36, 0.22), (-4.36, -0.1), (-3.6, -0.06)], -0.92, -0.7, "nickel", 0.014)] + [box((-0.95, 0.18 - 0.085 * k, -3.98), (0.045, 0.04, 0.68), "nickel", edge=0) for k in range(4)]
    parts += lever + safety + [turned((-0.54, -1.7, -1.52), (-0.72, -1.7, -1.52), [(0, 0.27), (0.16, 0.27), (0.18, 0.25)], "nickel", 24)]
    parts += [turned((s * 0.56, y, z), (s * 0.63, y, z), [(0, 0.13), (0.055, 0.13), (0.07, 0.115)], "nickel", 16) for s, y, z in ((1, 0.17, 1.3), (1, -0.36, -0.3), (-1, -0.36, -0.3), (1, -1.7, -1.52))]
    # The magazine: thirteen, the top one showing.
    foot = V(*CLIP)
    at = lambda up: foot - WELL * up
    clip = [panel(loft([[at(up) + V(x, 0, z) for x, z in ((0.36, 0.76), (-0.36, 0.76), (-0.44, 0.6), (-0.44, -0.72), (-0.36, -0.8), (0.36, -0.8), (0.44, -0.72), (0.44, 0.6))] for up in (0.05, 5.7)], "gunmetal", 0), 30)]
    clip += [slab([(-2.36, -5.78), (-5.18, -5.78), (-5.18, -5.98), (-2.36, -5.98)], -0.62, 0.62, "nickel", 0.015)]
    clip += [turned(at(5.78) + V(0, 0, -0.72), at(5.86) + V(0, 0, 0.74), [(0, 0.24), (0.06, 0.28), (0.12, 0.23), (0.95, 0.28), (1.0, 0.25), (1.2, 0.22), (1.46, 0.06)], "gilt", 12)]
    return parts, slide, clip


def homobonus():
    parts, slide, clip = pistol()
    foot = V(*CLIP)
    parts += pistol_hand((0, -2.62, -3.2), "pistol hand", (1.0, -3.2, -7.4), (4.5, -10.6, -18.6), [(1.02, -1.35, -2.7), (1.12, -1.28, -1.6), (0.88, -1.22, -0.75), (0.3, -1.3, -0.42)], axis=(0, -0.97, -0.24), size=(1.5, 0.98))

    held = RAISED.transposed() @ V(-8, -13, -6)
    palm = foot + V(0, -0.42, 0)
    wrist = palm + V(-1.5, -1.5, -0.8) + held.normalized() * 1.4
    push = Hand(palm, (0, -0.05, 1), (-0.45, -1, 0), (1, 0, 0), (0.42, 0.8), wrist, wrist + held, sweep=(118, 124, 124, 116), start=36, thumb=(-52, -104), thumb_rise=0.9).build("magazine hand", **TORN)
    wrist = V(-2.9, 2.3, -2.9)
    haul = Hand((0, 0.95, -2.1), (0, 0, 1), (-0.45, 1, 0), (1, 0.1, 0), (0.92, 0.8), wrist, wrist + held, sweep=(140, 148, 146, 138), start=28, thumb=(-50, -112), thumb_rise=1.3).build("slide hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "Slide": join(slide, "Slide"), "Magazine": join(clip, "Magazine", CLIP), "MagazineHand": join(push, "MagazineHand", CLIP), "SlideHand": join(haul, "SlideHand")}, "Homobonus", 2048, (("eye", (5.5, -5.4, 13), 0.92), (-1, 0.12, 0.05, 0.42), (1, 0.25, -0.35, 0.5), (-0.7, 0.9, -0.5, 0.45)), scale=0.92)


ALL = {"homobonus": homobonus, "hound": hound, "harpoon": harpoon, "harpoon_shot": harpoon_shot, "nail_gun": nail_gun, "flare_gun": flare_gun}
