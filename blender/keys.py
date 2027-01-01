"""What opens the company's gates: part of somebody who was allowed through. A hand or an eye, and what reads each of them.
The parts are about their own middles, since they turn when they're lying about; the readers stand on the origin, facing +z."""
from props import INK, finish, front
from remains import *
from glyphs import lines, text
from weather import drip


def key_hand():
    """Somebody senior's, off at the cuff: 30 high, palm towards +z, fingers up and apart."""
    low = -14
    ring = lambda y, wide, deep, x=0, z=0: [V(x + math.cos(math.tau * k / 10) * wide, y, z + math.sin(math.tau * k / 10) * deep) for k in range(10)]
    # Wrist, heel, the broad part across the knuckles, and in again where the fingers start.
    parts = [panel(loft([ring(low + 3, 2.3, 1.8), ring(low + 7.4, 2.2, 1.7), ring(low + 10, 3.5, 2.1, 0.2, 0.1), ring(low + 13.6, 4.5, 1.9), ring(low + 16.6, 4.3, 1.4, 0, -0.2)], "human_a"), 60)]
    for x, lean, long in ((-3.3, -2.3, 7.6), (-1.15, -0.8, 9.4), (1.1, 0.6, 9), (3.2, 2.2, 6.9)):  # each bends a little, the way nobody's holding it
        y = low + 15.6
        parts.append(panel(tube([(x, y, -0.2), (x + lean * 0.5, y + long * 0.5, 0.1), (x + lean * 0.9, y + long * 0.9, 1.1), (x + lean, y + long, 1.5)], [1.2, 1.12, 1, 0.66], "human_a", up=(0, 0, 1), exact=6), 50))
    parts.append(panel(tube([(-2.4, low + 9.6, 0.9), (-5.6, low + 12.4, 1.9), (-7, low + 15.6, 2.3), (-7.2, low + 16.8, 2.3)], [1.9, 1.45, 1.2, 0.8], "human_a", up=(0, 0, 1), exact=6), 50))
    # A good shirt, and a jacket that went with it. Both stop where he does, and he stops with a bone.
    parts += [panel(tube([(0, low + 1, 0), (0.1, low + 6, 0)], [3.4, 3.1], "chalk", exact=10), 60), panel(tube([(0, low - 1, 0), (-0.1, low + 4.2, 0)], [4.6, 4.2], "peacoat", exact=10), 60)]
    parts += [lathe((0, low - 2, 0), (0, low - 0.6, 0), [(0, 2.6), (1.4, 4)], "wet", 10, exact=10), panel(tube([(0, low - 4, 0), (0, low - 1, 0)], [1.3, 1.1], "bone", exact=6), 60)]
    finish(parts, "KeyHand", 256, 0.1, 3, (0.4, 0.15, 1), [], 0.5)


def key_eye():
    """An eye on a barbecue fork: 30 high. It's looking at +z."""
    parts = [blob((0, 6.4, 0), 6, "chalk", 14)]
    parts += [lathe((0, 6.4, 4.4), (0, 6.4, 6.7), [(0, 3.9), (1.5, 3.7), (2.3, 3)], "paint_blue", 10, exact=10), lathe((0, 6.4, 6), (0, 6.4, 8), [(0, 2), (1.5, 1.9), (2, 1.3)], "black", 8, exact=8)]
    # What it hung by, and the blood in it.
    parts.append(panel(tube([(0, 6.6, -4.4), (0.5, 5.6, -7.4), (0.9, 2.6, -9.4), (0.9, -1.6, -9.8)], [2.3, 1.7, 1.5, 0.9], "wet", up=(1, 0, 0), exact=6), 60))
    for k in range(6):
        a = math.tau * k / 6 + 0.4
        at = lambda t: (6 * math.sin(t) * math.cos(a), 6.4 + 6 * math.sin(t) * math.sin(a), 6 * math.cos(t))
        parts.append(panel(tube([at(2.5), at(1.9), at(1.35), at(0.95)], [0.6, 0.5, 0.36, 0.14], "red", exact=4), 60))
    parts += [panel(tube([(s * 2.2, -3.4, 0), (s * 2.2, 2, 0), (s * 2.1, 15.4, 0)], [0.7, 0.7, 0.3], "chrome", exact=4), 60) for s in (-1, 1)]
    parts += [box((0, -3.6, 0), (6, 1.5, 1.5), "chrome", edge=0.2), panel(tube([(0, -3.6, 0), (0, -8, 0)], [0.8, 0.8], "chrome", exact=6), 60), panel(tube([(0, -7.4, 0), (0, -11, 0), (0, -16, 0)], [1.3, 1.7, 1.4], "wood", exact=8), 60)]
    finish(parts, "KeyEye", 256, 0.1, 3, (0.5, 0.2, 1), [], 0.5)


def stand():
    """The post both readers have: 20 across at the foot, bolted down, with a conduit up the back."""
    parts = [b(-11, 11, 0, 3, -9, 9, "darksteel", 0.5), hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((6, 2, -5), (6, 2, 5), (4.6, 44, -4), (4.6, 44, 4))], "iron", 0.8)]
    parts += [blob((x, 3.3, z), 1.2, "steel", 7) for x in (-8.6, 8.6) for z in (-6.4, 6.4)]
    return parts + [panel(tube([(0, 2, -6.4), (0, 40, -6)], [1.3, 1.3], "rubber", exact=6), 60)]


def b(x0, x1, y0, y1, z0, z1, mat, edge=1.0):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), mat, edge=edge)


def head(parts, words, wide, name):
    """A cream box on the post, its face leaning back, a hood over it and its name along the bottom."""
    lean = [hull([(x * 15, y, z) for x in (-1, 1) for y, z in ((40, -8), (40, 9), (74, -8), (74, 1))], "paint_cream", 1.4), hull([(x * 17, y, z) for x in (-1, 1) for y, z in ((74, -10), (74, 7), (77.5, -10), (77.5, 5))], "paint_red", 0.8)]
    face = lambda y: lerp(9, 1, (y - 40) / 34)
    sign = front(text(words, 40, 0.6), (0, 44.6, face(44.6) + 0.6), wide, INK, depth=3, worn=0)
    finish(stand() + lean + parts(face), name, 256, 0.6, 6, (0.5, 0.3, 1), [sign, drip((11, 72, face(72) + 0.5), 18, 2)], 0.7)


def reader_hand():
    """Somewhere to put it: a steel plate with a hand's worth of it worn black."""
    def parts(face):
        put = lambda x, y, out=0.5: V(x, y, face(y) + out)
        plate = hull([put(x, y, o) for x in (-11, 11) for y in (49, 72) for o in (-1, 0.9)], "steel", 0.5)
        palm = hull([put(x, y, o) for x, y in ((-3.6, 51.5), (3.6, 51.5), (4.6, 55), (4.3, 60), (-4.3, 60), (-4.6, 55)) for o in (0.5, 1.5)], "black", 0)
        fingers = [hull([put(x + q + lean * t, y, o) for q in (-0.95, 0.95) for t, y in ((0, 59), (1, top)) for o in (0.5, 1.5)], "black", 0) for x, lean, top in ((-3.4, -1.2, 67.5), (-1.2, -0.4, 69.8), (1.1, 0.4, 69.4), (3.3, 1.3, 66.6))]
        thumb = hull([put(x, y, o) for x, y in ((4, 53.5), (4.4, 57), (8.6, 61.2), (9.6, 59.6)) for o in (0.5, 1.5)], "black", 0)
        return [plate, palm, thumb, *fingers]
    head(parts, "HAND", 21, "ReaderHand")


def reader_eye():
    """Somewhere to hold it up to: a brass eyepiece with a rubber cup."""
    def parts(face):
        y, z = 61, face(61)
        return [b(-12, 12, 50, 71, z - 4, z + 1.4, "steel", 0.6), lathe((0, y, z), (0, y, z + 8), [(0, 8.4), (2, 8.4), (2.6, 6.8), (6, 6.4), (8, 7.4)], "brass", 12, exact=12),
                lathe((0, y, z + 7), (0, y, z + 9.6), [(0, 7.4), (1.6, 7.9), (2.6, 7)], "rubber", 12, exact=12), lathe((0, y, z + 8.9), (0, y, z + 9.9), [(0, 5.4), (1, 5.4)], "black", 12, exact=12)] + [blob((x, yy, z + 1.8), 0.9, "brass", 7) for x in (-10, 10) for yy in (52, 69)]
    head(parts, "EYE", 16, "ReaderEye")


def key_keys():
    """Somebody's car keys, on a ring with a leather tag: 30 high, four times as big as they'd be, to be seen in the grass."""
    parts = [panel(tube([V(math.cos(a) * 5, 9 + math.sin(a) * 5, 0) for a in (math.tau * k / 16 for k in range(17))], [0.55] * 17, "chrome", exact=5), 60)]
    def key(turn, mat, z, teeth):
        at = lambda x, y: V(0, 5, z) + rz(turn) @ V(x, y, 0)
        flat = lambda pts: hull([at(x, y) + V(0, 0, d) for x, y in pts for d in (-0.45, 0.45)], mat, 0.15)
        out = [flat([(math.cos(math.tau * k / 8) * 3.3, -2.6 + math.sin(math.tau * k / 8) * 3) for k in range(8)]), flat([(-1.1, -5), (1.1, -5), (1.1, -15.4), (0, -16.6), (-1.1, -15.4)])]
        return out + [flat([(1, y), (1, y - 1.5), (1 + d, y - 1.3), (1 + d, y - 0.3)]) for y, d in teeth]
    parts += key(-24, "brass", 0.9, [(-8, 1.3), (-10.2, 0.8), (-12.4, 1.5)]) + key(7, "steel", -0.3, [(-7.6, 0.9), (-9.6, 1.5), (-11.6, 1), (-13.4, 1.4)])
    tag = lambda x, y, z: V(4, 6, -1.4) + rz(34) @ V(x, y, z)
    parts.append(hull([tag(x, y, z) for x, y in ((-1.4, 0), (1.4, 0), (3.4, -3), (3.4, -14), (-3.4, -14), (-3.4, -3)) for z in (-0.5, 0.5)], "paint_ochre", 0.3))
    finish(parts, "KeyKeys", 256, 0.4, 3, (0.4, 0.15, 1), [], 0.5)


def generator():
    """What runs the gate, the lights and the urn: 130 long (x), 62 deep, 78 high, its panel facing +z."""
    parts = [b(-65, 65, 2, 9, s * 24 - 3, s * 24 + 3, "darksteel", 0.5) for s in (-1, 1)] + [b(x - 3, x + 3, 0, 5, -30, 30, "darksteel", 0.5) for x in (-50, 50)]
    # The engine: a block with fins, a flywheel in its guard, and a cord to pull.
    parts += [b(-52, -8, 9, 40, -17, 17, "iron", 1.2), b(-44, -16, 40, 54, -12, 12, "iron", 1)]
    parts += [b(-46, -14, 41.5 + 2.6 * k, 42.7 + 2.6 * k, -15, 15, "steel", 0.2) for k in range(5)]
    parts += [lathe((-52, 27, 0), (-60, 27, 0), [(0, 16), (5, 16), (8, 12.5)], "paint_red", 14, exact=14), lathe((-59, 27, 0), (-62.5, 27, 0), [(0, 7), (3.5, 6)], "black", 10, exact=10), b(-61.5, -58, 42, 46, -4, 4, "rubber", 0.5)]
    # The other half makes the electricity, and it's all under the tank.
    parts += [lathe((-8, 27, 0), (44, 27, 0), [(0, 17), (4, 18), (40, 18), (46, 15), (52, 11)], "paint_green", 14, exact=14)]
    parts += [lathe((x, 27, 0), (x + 2, 27, 0), [(0, 18.6), (2, 18.6)], "darksteel", 14, exact=14) for x in (2, 14, 26)]
    parts += [b(x - 1.6, x + 1.6, 8, 62, s * 25 - 1.6, s * 25 + 1.6, "darksteel", 0.3) for x in (-62, 62) for s in (-1, 1)]
    parts += [b(-60, 60, 58, 76, -24, 24, "paint_ochre", 4), lathe((-30, 75.5, 6), (-30, 79, 6), [(0, 5), (3.5, 4.6)], "black", 10, exact=10)]
    parts += [panel(tube([(-20, 46, -12), (-20, 46, -27), (0, 46, -29), (22, 46, -29)], [2.6, 2.6, 5.5, 5.5], "rust", exact=8), 60), panel(tube([(22, 46, -29), (34, 50, -29), (36, 58, -30)], [2, 2, 2], "rust", exact=7), 60)]
    # Dials and a switch.
    parts += [b(18, 56, 24, 56, 18, 27, "paint_cream", 1)]
    parts += [lathe((x, 46, 27), (x, 46, 28.8), [(0, 5.4), (1.8, 5)], "chrome", 12, exact=12) for x in (28, 44)] + [lathe((x, 46, 28.6), (x, 46, 29), [(0, 4), (0.4, 4)], "chalk", 10, exact=10) for x in (28, 44)]
    parts += [b(30, 42, 29, 38, 27, 28.4, "black", 0.3), b(34.6, 37.4, 32, 41, 28, 32, "paint_red", 0.4)]
    finish(parts, "Generator", 256, 0.8, 10, (0.5, 0.4, 1), [drip((-20, 57, 24.5), 40, 3), drip((38, 54, 27.5), 16, 2)], 1.0)


ALL = {"key_keys": key_keys, "generator": generator, "key_hand": key_hand, "key_eye": key_eye, "reader_hand": reader_hand, "reader_eye": reader_eye}
