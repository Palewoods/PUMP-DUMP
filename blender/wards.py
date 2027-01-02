"""The staff of Morrow General: a ward sister, a surgeon, a porter, the man with the gas, and Dr. Will Seymour, once being nice
and once not. Made the way crew.py makes its people."""
import zombie as body
from characters import Shape, bind
from crew import blob, crew, muzzle, scrubbed, stock
from flesh import *
from glyphs import text
from neighbours import INK, apron, glasses
from props import CREAM
from ritual import combed, person
from weather import stamp
from weapons import circle, trigger
from zombie import ease, on_trunk, ring_, weigh


# ---- what they carry ----

def machine_pistol():
    """A Model 61 from 1959, 10.6 long with its wire stock folded over the top: small enough for an apron pocket. Hers has her
    fob watch pinned to it, upside down, so she can take a pulse while she waits."""
    parts = [slab([(-8.6, 0.72, 0.3), (1.0, 0.72, 0.2), (1.0, -0.62, 0.15), (-8.4, -0.62, 0.3)], -0.52, 0.52, "gunmetal", 0.16), turned((0, 0.1, 0.8), (0, 0.1, 3.4), [(0, 0.36), (1.9, 0.36), (2.0, 0.42), (2.6, 0.38)], "gunmetal", 16)]
    parts += [slab([(-8.3, -0.55, 0.2), (-6.4, -0.55, 0.2), (-7.1, -2.0, 0.4), (-7.0, -3.7, 0.7), (-8.9, -3.9, 0.7), (-9.0, -2.0, 0.5)], -0.56, 0.56, "wood", 0.22)]
    clip = [(0, -0.6, -1.2), (0, -2.4, -1.05), (0, -4.2, -0.6), (0, -5.8, 0.15)]
    parts += [panel(tube([V(*q) for q in clip], [(0.34, 0.72)] * 4, "blued", up=(0, 0, 1), exact=8), 60), circle((0, -1.35, -5.2), 0.95, (0.15, 0.08), "gunmetal", 172, 376), trigger(-0.7, -5.1, 0.85)]
    for s in (-1, 1):
        parts.append(panel(tube([(s * 0.66, 0.2, -8.3), (s * 0.66, 1.05, -8.2), (s * 0.66, 1.12, 2.3), (s * 0.5, 0.9, 2.8)], [0.13] * 4, "steel", exact=7), 60))
    parts += [panel(tube([(-0.5, 0.9, 2.8), (0, 0.72, 3.0), (0.5, 0.9, 2.8)], [0.13] * 3, "steel", exact=7), 60), slab([(1.9, 0.5), (2.0, 1.3, 0.1), (2.4, 1.3, 0.1), (2.5, 0.5)], -0.1, 0.1, "gunmetal", 0.02)]
    w = V(-0.85, -0.55, -2.6)
    parts += [turned(w, w - V(0.28, 0, 0), [(0, 0.5), (0.06, 0.62), (0.2, 0.62), (0.28, 0.5)], "chrome", 18), turned(w - V(0.27, 0, 0), w - V(0.3, 0, 0), [(0, 0.5), (0.03, 0.48)], "sheet", 18), box(w + V(0, 0.85, 0), (0.12, 0.7, 0.3), "chrome", edge=0.03)]
    return parts + [moved(muzzle(3.4, 0.22), by=(0, 0.1, 0))], 3.6


def short_rifle():
    """A No. 5 from 1944, cut down for the jungle: 39 long, a cone on its muzzle to hide the flash, ten in the box and a rubber
    pad on its butt, which is the end the patients get. There's a hospital wristband round its stock."""
    parts = stock(((-0.72, 9.6, 0.7, 0.62), (-0.85, 7, 0.86, 0.84), (-0.95, 2, 0.96, 1.0)))
    parts[1] = slab([(-16.4, -0.7, 0.3), (-16.4, -4.9, 0.3), (-17.6, -5.0, 0.4), (-17.6, -0.65, 0.4)], -0.98, 0.98, "rubber", 0.2)
    parts += [slab([(-5.8, 0.05, 0.3), (-5.0, 0.72, 0.4), (2.4, 0.72, 0.2), (2.6, -0.8, 0.2), (-5.8, -0.8, 0.2)], -0.68, 0.68, "blued", 0.14), turned((0, 0, 2.2), (0, 0, 19.4), [(0, 0.6), (1.4, 0.48), (17.2, 0.38)], "blued", 16)]
    parts += [turned((0, 0, 18.4), (0, 0, 21.6), [(0, 0.46), (0.5, 0.52), (1.0, 0.5), (3.0, 0.98), (3.2, 0.94), (3.2, 0.72), (1.2, 0.3)], "blued", 18)]
    parts += [panel(rod([(0, 0.72, 4.4, 0.62, 0.42), (0, 0.72, 7, 0.66, 0.5), (0, 0.68, 9.4, 0.55, 0.4)], "wood", 14, (0, 1, 0)), 60), box((0, -0.2, 8.7), (1.5, 1.7, 0.5), "blued", edge=0.12)]
    parts += [slab([(-2.0, -1.5, 0.1), (1.7, -1.5, 0.1), (1.9, -4.0, 0.25), (-1.7, -4.4, 0.25)], -0.5, 0.5, "blued", 0.1), panel(tube([(0.4, 0.2, -5.2), (1.3, 0.0, -5.4), (1.7, -0.6, -5.6)], [0.2, 0.16, 0.15], "steel", exact=8), 60), blob((1.8, -0.8, -5.65), 0.36, "steel", 12)]
    parts += [slab([(17.3, 0.3), (17.4, 1.2, 0.1), (18.2, 1.2, 0.1), (18.3, 0.3)], -0.3, 0.3, "blued", 0.04), slab([(-4.8, 0.6), (-4.7, 1.5, 0.15), (-4.3, 1.5, 0.15), (-4.2, 0.6)], -0.4, 0.4, "blued", 0.04)]
    band = [V(0.96 * math.cos(a), -1.85 + 1.32 * math.sin(a), -11.2) for a in (math.tau * k / 24 for k in range(25))]
    parts += [panel(tube(band, [(0.07, 0.42)] * 25, "plastic", up=(0, 0, 1), exact=6), 60), box((-1.06, -1.6, -11.2), (0.12, 1.5, 1.0), "plastic", edge=0.03), box((-1.13, -1.6, -11.2), (0.03, 1.1, 0.14), "ink", edge=0)]
    return parts + [muzzle(21.5, 0.5)], 21.8


def lobber():
    """An M79 from 1961: 29 long, one fat barrel that breaks open like a shotgun. The firm's loaded it with glass bulbs of ether.
    It says what it says on the ward doors, NIL BY MOUTH, on tape."""
    parts = stock(((-0.9, -3.2, 0.8, 0.85),))
    parts += [slab([(-4.9, 0.1, 0.4), (-4.0, 0.95, 0.5), (0.8, 0.95, 0.2), (1.0, -1.5, 0.3), (-4.2, -1.55, 0.4)], -0.72, 0.72, "gunmetal", 0.2), turned((0, 0.35, 0.6), (0, 0.35, 12.6), [(0, 1.0), (0.2, 1.06), (1.6, 1.06), (1.8, 0.96), (11.7, 0.94), (11.8, 1.02), (12, 1.0), (12, 0.8), (3, 0.78)], "gunmetal", 22)]
    parts += [panel(rod([(0, -0.72, 0.9, 0.86, 0.5), (0, -0.8, 4, 0.98, 0.72), (0, -0.72, 7.4, 0.88, 0.5)], "wood", 16, (0, 1, 0)), 60), slab([(4.4, 1.2), (4.3, 2.5, 0.2), (4.7, 2.5, 0.2), (5.2, 1.2)], -0.62, 0.62, "gunmetal", 0.06), slab([(11.0, 1.2), (11.3, 1.9, 0.1), (11.7, 1.9, 0.1), (11.9, 1.2)], -0.1, 0.1, "gunmetal", 0.02)]
    parts += [turned((0, 0.35, 10.6), (0, 0.35, 12.9), [(0, 0.72), (1.2, 0.74), (1.9, 0.5), (2.3, 0.05)], "glow_muzzle", 16)]
    parts += [box((-0.93, -2.1, -12.6), (0.06, 1.3, 4.6), "tape", rot=rx(7), edge=0.01), box((-0.97, -2.1, -12.6), (0.03, 0.34, 3.8), "ink", rot=rx(7), edge=0)]
    return parts, 13


def plaster_saw():
    """What takes off plaster, and skull-caps: an oscillating saw, patented in 1947. A motor the size of a wine bottle with a
    two-inch blade that isn't meant to be able to cut skin. They've fitted the other blade."""
    parts = [turned((0, -1.35, -15), (0, -1.35, 8.4), [(0, 0.7), (0.3, 1.0), (1.0, 1.06), (4.8, 1.06), (5.2, 0.9), (11.4, 0.92), (11.8, 1.3), (12.2, 1.42), (18.6, 1.42), (19.2, 1.1), (21.6, 0.84), (23.4, 0.66)], "chrome", 20)]
    parts += [turned((0, -1.35, -2.6 + 0.9 * k), (0, -1.35, -2.2 + 0.9 * k), [(0, 1.43), (0.1, 1.5), (0.3, 1.5), (0.4, 1.43)], "gasblack", 20) for k in range(4)] + [box((0, -0.35, -7.4), (0.5, 0.4, 1.6), "red", edge=0.1)]
    parts += [turned((0, 0.1, 9.6), (0, -2.8, 9.6), [(0, 0.5), (0.2, 0.62), (2.7, 0.62), (2.9, 0.5)], "chrome", 14)]
    n, rim = 28, []
    for k in range(n):
        a = math.tau * k / n
        rim += [V(math.sin(a) * 3.1, 0, 11.0 + math.cos(a) * 3.1), V(math.sin(a + 0.16) * 2.66, 0, 11.0 + math.cos(a + 0.16) * 2.66)]
    parts += [panel(moved(hull([q + V(0, y, 0) for q in rim for y in (-0.07, 0.07)], "honed", 0), by=(0, 0.25, 0)), 30), turned((0, 0.2, 11), (0, 0.55, 11), [(0, 0.7), (0.3, 0.7), (0.35, 0.4)], "steel", 14)]
    for k in range(0, n, 2):  # its teeth
        a = math.tau * k / n
        d, side = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a))
        at = V(0, 0.25, 11.0)
        parts.append(hull([at + d * 2.9 + side * 0.3 + V(0, y, 0) for y in (-0.08, 0.08)] + [at + d * 2.9 - side * 0.3 + V(0, y, 0) for y in (-0.08, 0.08)] + [at + d * 3.7 + side * 0.25], "honed", 0))
    parts += [panel(tube([V(*q[1:]) for q in curve([(0, 0, -1.35, -14.6), (1, 0.4, -2.0, -17.5), (2, 1.8, -5.5, -19), (3, 2.6, -10, -17)], 0.25)], [0.36] * 13, "gasblack", exact=8), 60)]
    return parts, 14


def push_bar():
    """The handle of whatever they're pushing, across in front of them: the thing itself is another model."""
    return [turned((0, -1.35, -11), (0, -1.35, 15), [(0, 0.5), (0.2, 0.62), (25.8, 0.62), (26, 0.5)], "chrome", 14)], 15


# ---- what's on their heads ----

def sister_cap(skull):
    """Her hair up in a bun, and a cap that's been starched until it could cut somebody."""
    bun = blob((0, 66.6, -5.7), (1.9, 1.7, 1.5), "hair_brown", 16, rough=0.1)
    rows = []
    for y, k, back in ((67.6, 0.99, 0.0), (68.6, 1.04, -0.15), (70.0, 1.1, -0.5), (71.6, 1.12, -1.0), (71.75, 1.09, -1.0), (70.0, 1.05, -0.5), (68.6, 1.0, -0.1)):
        rows.append([V(math.sin(a) * 3.5 * k, y + 0.9 * math.cos(a) * (y > 69) - 0.9 * (1 - math.cos(a)), -0.6 + back + math.cos(a) * 4.3 * k) for a in (lerp(-1.75, 1.75, i / 40) for i in range(41))])
    band = sewn(sheet(rows, "starched"), 0.1, 1700)
    crown = sewn(sheet([[V(math.sin(a) * 3.5 * r, 68.0 + 2.9 * (1 - r ** 2.2), -1.5 + math.cos(a) * 3.9 * r) for a in (math.tau * i / 40 for i in range(41))] for r in (1.0, 0.85, 0.6, 0.3, 0.02)], "starched"), 0.08, 900)
    stripe = panel(tube([V(math.sin(a) * 3.96, 71.0 + 0.9 * math.cos(a) - 0.9 * (1 - math.cos(a)), -1.35 + math.cos(a) * 4.88) for a in (lerp(-1.7, 1.7, i / 30) for i in range(31))], [(0.05, 0.28)] * 31, "nurseblue", exact=6), 60)
    return combed(skull, "hair_brown") + bind([bun, band, crown, stripe], "Head")


def theatre_cap(skull):
    """The cap and mask everybody wears in there, and goggles, because of the saw."""
    return scrubbed(skull)[:2] + glasses("glass", "gasblack", 1.0, 0.8)


def gas_mask(skull):
    """A cap, and the black rubber they usually put on other people, with its hose over his shoulder."""
    cup = Lump().add(egg((0, 61.7, 3.9), (1.75, 2.1, 1.9))).cut(lambda p: 2.6 - p[:, 2], 0.2)
    parts = [cup.mesh((-3, 58, 1.5), (3, 65, 7), 0.1, "gasblack"), turned((0, 61.5, 5.5), (0, 61.0, 6.7), [(0, 0.8), (0.3, 0.9), (1.1, 0.8), (1.3, 0.6)], "chrome", 16)]
    strap = [V(math.sin(a) * 3.5, 62.3 + 0.5 * (1 - math.cos(a)), -0.5 + math.cos(a) * 4.5) for a in (lerp(0.55, math.tau - 0.55, k / 36) for k in range(37))]
    hose = [V(*q[1:]) for q in curve([(0, 0, 61.0, 6.6), (1, -1.6, 58.6, 7.4), (2, -4.6, 57.6, 5.0), (3, -5.6, 58.6, 0), (4, -4.6, 56.5, -4.4)], 0.04)]
    return scrubbed(skull)[:1] + bind([*parts, panel(tube(strap, [(0.07, 0.34)] * 37, "gasblack", exact=6), 60), panel(tube(hose, [0.55 + 0.1 * (k % 2) for k in range(len(hose))], "gasblack", exact=9), 70)], "Head")


def silver(skull):
    """Brushed back, expensively, and half-moon glasses to look over."""
    return combed(skull, "hair_grey") + glasses("glass", "gilt", 0.85, 0.5)


def mirrored(skull):
    """The same head, with the mirror down over it: he's working."""
    return combed(skull, "hair_grey") + glasses("glass", "gilt", 0.85, 0.5) + scrubbed(skull)[2:]


def flat_cap(skull):
    """The porter's: what he's worn since before there was a hospital."""
    o = Lump().add(egg((0, 68.1, -0.3), (4.3, 2.1, 5.4))).add(egg((0, 67.3, 4.0), (2.9, 0.55, 2.3)), 0.6).cut(lambda p: 66.9 - p[:, 1] + 0.12 * (p[:, 2] + 1), 0.15)
    return combed(skull, "hair_grey") + bind([o.mesh((-5, 65, -7), (5, 71.5, 7.5), 0.13, "tweed", 2600, rough=0.05, seed=4)], "Head")


# ---- what's over the top ----

def bib(put, top, skirt, under, chest, belly):
    """An apron you could eat off, a belt with a silver buckle, and the firm's sun over her heart."""
    out = apron(put, top, skirt, under, chest, belly, "starched", 0.85)
    at = lambda a, o=1.1: put(ring_((42.2, 7.3 + belly, 5.7 + 1.75 * belly, 5.7, -0.5), a, o))
    belt = [panel(tube([at(math.tau * k / 60) for k in range(61)], [(0.1, 1.1)] * 61, "nurseblue", exact=6), 60)]
    b = at(0, 1.3)
    belt += [panel(hull([b + V(x, y, z) for x in (-1.3, 1.3) for y in (-0.85, 0.85) for z in (-0.1, 0.15)], "chrome", 0.15), 50)]
    for o in belt:
        weigh(o, on_trunk)
    return out + belt


def wet_apron(*worn):
    """Rubber, for the splashes."""
    return apron(*worn, "gasblack", 0.85)


def scope(put, top, skirt, under, chest, belly):
    """A stethoscope round his neck, and pens."""
    line = [put(p) for p in ((-3.4, 48.5, 7.5), (-3.9, 52.5, 6.9), (-3.5, 56.4, 4.2), (-3.0, 58.2, -1.5), (0, 58.6, -4.4), (3.0, 58.2, -1.5), (3.5, 56.4, 4.2), (3.7, 52, 7.0), (3.0, 47, 8.0))]
    line = [V(*q[1:]) for q in curve([(i, *q) for i, q in enumerate(line)], 0.2)]
    parts = [panel(tube(line, [0.24] * len(line), "gasblack", exact=7), 60), turned(line[-1], line[-1] + V(0, -0.6, 0.35), [(0, 0.5), (0.3, 0.85), (0.6, 0.85), (0.7, 0.6)], "chrome", 16)]
    parts += [panel(tube([line[0], line[0] + V(s * 0.9, -1.8, 0.4), line[0] + V(s * 0.5, -3.4, 0.5)], [0.14] * 3, "chrome", exact=7), 60) for s in (-1, 1)]
    for o in parts:
        weigh(o, on_trunk)
    return parts


def bottles(put, top, skirt, under, chest, belly):
    """Two cylinders on his back, in a webbing harness."""
    parts = []
    for s in (-1, 1):
        parts += [turned(put((s * 2.5, 38, -9.6)), put((s * 2.5, 56, -9.2)), [(0, 1.6), (0.5, 2.3), (14, 2.3), (16, 1.6), (16.8, 0.8), (18, 0.8)], "cylinder", 16), turned(put((s * 2.5, 51, -9.3)), put((s * 2.5, 55, -9.2)), [(0, 2.34), (1.2, 2.34), (3.2, 1.6), (3.6, 1.2)], "starched", 16), turned(put((s * 2.5, 56, -9.2)), put((s * 2.5, 57.6, -9.2)), [(0, 0.5), (0.3, 0.9), (1.2, 0.9), (1.5, 0.4)], "brass", 12)]
        parts.append(panel(tube(laid([put((s * lerp(3.0, 4.3, t), lerp(44, 57.6, t), 8 - 8.5 * t ** 3)) for t in np.linspace(0, 1, 12)], top, 0.3) + [put((s * 3.6, 57.0, -5)), put((s * 2.8, 54, -7.4))], [(0.1, 0.6)] * 14, "canvas", exact=6), 60))
    parts += [panel(tube([put((x, y, -11.7)) for x in (-4.9, 0, 4.9)], [(0.1, 0.5)] * 3, "canvas", up=(0, 0, 1), exact=6), 60) for y in (42, 49)]
    for o in parts:
        weigh(o, on_trunk)
    return parts


def flats():
    """Her shoes: flat, black, silent."""
    out = []
    for s in (-1, 1):
        c = 4.75 * s
        f = Lump().add(egg((c, 1.7, 4.4), (1.6, 1.3, 3.3))).add(egg((c, 2.1, -1.0), (1.45, 1.9, 2.3)), 0.9).cut(lambda p: np.minimum(p[:, 1] - 2.3, 2.6 - np.hypot(p[:, 0] - c, (p[:, 2] - 0.4) * 0.8)), 0.15).cut(lambda p: 0.4 - p[:, 1], 0.05)
        leg = Lump().add(cone((c, 2.2, -0.6), (c, 9.5, -0.9), 1.15, 1.75)).add(egg((c, 2.0, 2.4), (1.2, 1.0, 2.6)), 0.6)
        out += bind([f.mesh((c - 3, 0, -4.4), (c + 3, 5, 8.6), 0.14, "patent", 1500), leg.mesh((c - 3, 0.8, -4), (c + 3, 9.6, 6), 0.16, "stocking", 1200), box((c, 0.55, -1.9), (2.5, 1.0, 2.2), "patent", edge=0.15)], "Foot" + "LR"[s > 0])
    return out


def wellies():
    """Boots that can be hosed."""
    out = [*body.boot(-1), *body.boot(1)]
    for o in out:
        paint(o, "wellie", lambda c: c.y > 0.8)
        paint(o, "rubber", lambda c: c.y <= 0.8)
    return out


def keys_():
    """The porter's keys. He's lost track of what two of them are for."""
    loop = panel(tube([V(1.1 * math.cos(a), -1.2 + 1.1 * math.sin(a), 0.7) for a in (math.tau * k / 16 for k in range(17))], [0.13] * 17, "steel", up=(0, 0, 1), exact=6), 60)
    return [loop] + [moved(box((0, -2.1, 0), (0.5, 3.0, 0.14), "brass" if k % 2 else "steel", edge=0.03), rot=rz(-34 + 17 * k), by=(0.2 * (k - 2), -1.9, 0.6 + 0.16 * k)) for k in range(5)]


def back_print(words, wide, colour):
    return lambda put: [stamp(text(words, 40, 0.5), put((0, 51.5, -9)), (1, 0, 0), (0, 1, 0), wide, colour, 9, worn=0.1)]


SISTER = dict(wide=0.8, old=0.15, hair="hair_brown", seed=101, her=True)
HER = lambda **more: Shape(legs=0.97, torso=0.95, hips=1.04, wide=0.82, **more)
ALL = {
    "sister": lambda: crew("Sister", HER(lean=6, turn=16, nod=4, tilt=-3), -0.2, "nurseblue", 14, machine_pistol, ((6.6, 47.5, 9.5), (-0.12, 0.05, 1)), SISTER, (0.5, 1),
                           hat=sister_cap, cloth="stocking", sleeve=0.34, soft=True, lapels_=False, over=bib, shoes=flats, fore=0.6, her=True),
    "sister_push": lambda: crew("SisterPush", HER(lean=5, turn=0, nod=9, tilt=3), -0.2, "nurseblue", 14, push_bar, ((6.6, 41.5, 11.0), (-1, 0, 0.02)), dict(SISTER, seed=107, hair="hair_dark"), (0.3, 1),
                                hat=sister_cap, cloth="stocking", sleeve=0.34, soft=True, lapels_=False, over=bib, shoes=flats, fore=3.4, her=True),
    "surgeon": lambda: crew("Surgeon", Shape(legs=1.02, torso=1.0, wide=1.0, lean=15, turn=18, nod=8, tilt=4), 0.3, "gown", 17, plaster_saw, ((6.6, 44.5, 7.5), (-0.2, 0.12, 1)), dict(wide=1.0, old=0.5, seed=103), (0.9, 2),
                            [((1, 47, 8), True, 6.5, 2.6), ((-4, 42, 8), True, 5.0, 2.2), ((3, 30, 9), False, 7.0, 2.4), ((-3, 22, 9), False, 5.0, 2.0), ((6, 52, 4), True, 3.0, 1.6)], hat=theatre_cap, cloth="gown", soft=True, lapels_=False, over=wet_apron, shoes=wellies, skin="glove"),
    "porter": lambda: crew("Porter", Shape(legs=0.98, torso=1.05, hips=1.05, wide=1.18, lean=8, turn=18, nod=5, tilt=-4), 0.95, "portercoat", 25, short_rifle, ((6.8, 45.0, 6.6), (-0.16, 0.05, 1)), dict(wide=1.2, old=0.8, hair="hair_grey", seed=109), (0.7, 2),
                           hat=flat_cap, cloth="slacks", neck="shirt", belt=((1.0, keys_),), marks=back_print("PORTER", 13, CREAM)),
    "gasser": lambda: crew("Gasser", Shape(legs=1.03, torso=1.0, wide=0.96, lean=10, turn=20, nod=6, tilt=6), 0.5, "gownblue", 34, lobber, ((6.6, 46.0, 6.6), (-0.14, 0.12, 1)), dict(wide=0.96, old=0.4, seed=113), (0.75, 1),
                           hat=gas_mask, cloth="gownblue", sleeve=0.3, soft=True, lapels_=False, over=bottles, fore=3.0),
    "seymour": lambda: person("Seymour", Shape(legs=1.05, torso=1.0, wide=0.98, lean=6, turn=0, nod=10, tilt=4), 0.2, "suit", ("board", ""), dict(wide=0.94, old=0.85, seed=117), (0.3, 1), cloth="whitecoat", hat=silver),
    "seymour_takes": lambda: person("SeymourTakes", Shape(legs=1.05, torso=1.0, wide=0.98, lean=6, turn=0, nod=10, tilt=4), 0.2, "suit", ("", "take"), dict(wide=0.94, old=0.85, seed=117), (0.3, 1), cloth="whitecoat", hat=silver),
    "doctor": lambda: crew("Doctor", Shape(legs=1.05, torso=1.0, wide=0.98, lean=10, turn=18, nod=8, tilt=-5), 0.2, "whitecoat", 22, __import__("crew").syringe, ((6.0, 46.0, 6.6), (-0.14, 0.03, 1)), dict(wide=0.94, old=0.85, seed=117), (0.8, 2),
                           [((1, 46, 8), True, 5.0, 2.3), ((4, 33, 9), False, 6.0, 2.0)], hat=mirrored, cloth="suit", neck="shirt", over=scope),
}
