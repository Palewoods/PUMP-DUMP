"""Morrow Heights, at home: an old man in his dressing gown, his wife in her curlers, whoever was doing the barbecue, and the
Homeowners Association. People of ordinary proportions in washed-out clothes, made the way crew.py makes its crew."""
import characters
from characters import Shape, bind, smooth
from company import pouch
from crew import crew
from flesh import *
from glyphs import text
from remains import blob
from ritual import combed
from weather import stamp
from zombie import ease, on_trunk, ring_, upright, weigh


def theirs(kind, long, drop=0.0):
    """One of the guns characters.py makes, lying the way crew.py's do: its grip at z = -7, its butt at -17."""
    def made():
        was = characters.MUZZLE.get(kind), characters.LONG.get(kind)
        characters.MUZZLE[kind] = (0, 0, long)
        characters.LONG.pop(kind, None)
        parts = characters.firearm(kind, (0, 0, 0))[0]
        characters.MUZZLE[kind] = was[0]
        if was[1]:
            characters.LONG[kind] = was[1]
        return [moved(o, by=(0, drop - 0.4, -17.5)) for o in parts], (41 if kind == "nightie" else long) - 17.5
    return made


def slippers():
    """Felt, trodden down at the back."""
    out = []
    for s in (-1, 1):
        c = 4.75 * s
        f = Lump().add(egg((c, 1.7, 4.2), (1.9, 1.55, 3.4))).add(egg((c, 1.5, -0.6), (1.65, 1.5, 2.6)), 0.8).cut(lambda p: p[:, 1] - 0.5, 0.05)
        o = f.mesh((c - 3, 0.1, -4.4), (c + 3, 4.4, 8.6), 0.17, "slipper", 1400, rough=0.07, seed=5 + s)
        sole = box((c, 0.3, 1.9), (3.5, 0.6, 10.6), "rubber", edge=0.25)
        out += bind([o, sole], "Foot" + "LR"[s > 0])
    return out


def moustache(skull, mat="hair_grey"):
    o = Lump().add(lambda p: skull(p) - 0.02).mesh((-2.4, 60.6, 1.4), (2.4, 63.4, 6), 0.1, mat)
    line = lambda p: np.minimum.reduce([62.62 - 0.16 * np.abs(p[:, 0]) - p[:, 1], p[:, 1] - 61.72 + 0.34 * np.abs(p[:, 0]), 1.75 - np.abs(p[:, 0]), p[:, 2] - 1.8])
    p = spots(o)
    way = p - np.array((0, 62.3, 0))
    put_back(o, p + way / np.linalg.norm(way, axis=1, keepdims=True) * (0.3 * ease(0, 0.4, line(p)) + 0.05 * np.sin(p[:, 0] * 12))[:, None])
    return bind([sewn(snip(o, line), 0.05, 900)], "Head")


def glasses(lens="glass", rim="darksteel", wide=0.78, high=0.62):
    """On the end of the nose, and hooked over both ears."""
    out = []
    for s in (-1, 1):
        ring = [V(s * 1.3 + math.cos(a) * wide, 64.3 + math.sin(a) * high - (0.14 * abs(math.cos(a)) if lens != "glass" else 0), 3.72 - 0.12 * abs(s * 1.3 + math.cos(a) * wide) ** 1.3) for a in (math.tau * k / 20 for k in range(21))]
        out.append(panel(tube(ring, [0.075] * 21, rim, exact=5), 80))
        if lens != "glass":
            out.append(panel(hull([q * 1 + V(0, 0, d) for q in ring[:-1] for d in (-0.05, 0.03)], lens), 60))
        out.append(panel(tube([V(s * (1.3 + wide), 64.5, 3.2), V(s * 3.0, 64.7, 1.6), V(s * 3.32, 64.8, -0.7), V(s * 3.3, 64.0, -1.4)], [0.07] * 4, rim, exact=5), 80))
    out.append(panel(tube([V(-0.55, 64.45, 3.72), V(0, 64.6, 3.92), V(0.55, 64.45, 3.72)], [0.07] * 3, rim, exact=5), 80))
    return bind(out, "Head")


def bald(skull):
    """What's left of it: round the back and over the ears."""
    hair = combed(skull, "hair_grey")
    for o in hair:
        snip(o, lambda p: np.interp(p[:, 2], (-4.5, -2.5, 0.5), (68.0, 67.2, 65.9)) - p[:, 1] + 0.14 * np.sin(p[:, 0] * 5 + p[:, 2] * 7))
    return hair + moustache(skull) + glasses()


def in_curlers(skull):
    """Rollers, a dozen, wound in the night before, in rows from the forehead to the neck."""
    hair = combed(skull, "hair_grey")
    o, out = hair[0], []
    p = spots(o)
    way = p - np.array((0, 65, -0.6))
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    put_back(o, p + way * (0.55 * ease(68.5, 65, p[:, 1]) * (1 + 0.45 * np.sin(p[:, 1] * 3.4) * np.sin(p[:, 2] * 3.1)))[:, None])  # set, at the sides
    for x, rows in ((0, (46, 76, 106, 136)), (2.0, (50, 84, 118)), (-2.0, (50, 84, 118))):
        for deg in rows:
            a = math.radians(deg)
            tilt = 0.55 * (x > 0) - 0.55 * (x < 0)
            at = laid([V(x * 1.35, 65.2 + math.sin(a) * 5.2 * math.cos(tilt), -0.5 + math.cos(a) * 5.6)], o, 0.5)[0]
            side = V(math.cos(tilt), -math.sin(tilt), 0)
            r, half = 0.86, 1.2
            out.append(panel(turned(at - side * half, at + side * half, [(0, r * 0.62), (0.02, r), (0.3, r * 1.03), (2.1, r * 1.03), (2.38, r), (2.4, r * 0.62)], "curler", 10), 50))
            out.append(panel(turned(at - side * 0.45, at + side * 0.45, [(0, r * 1.02), (0.05, r * 1.12), (0.85, r * 1.12), (0.9, r * 1.02)], "hair_grey", 10), 50))
    return hair + glasses(wide=0.98, high=0.72) + bind(out, "Head")


def paper_hat(skull):
    """What the butcher gives away with four pounds of sausages, folded flat and put on straight."""
    rows = []
    for y, k in ((66.3, 1.0), (67.6, 1.01), (69.0, 0.97), (70.2, 0.86)):
        rows.append([V(math.sin(a) * 3.72 * k * (1 - 0.14 * (y > 69.5)), y + 0.5 * abs(math.cos(a)) ** 2 * (y > 68), -0.5 + math.cos(a) * 4.6 * (0.94 + 0.06 * k)) for a in (math.tau * i / 48 for i in range(49))])
    rows.append([V(math.sin(a) * 0.35, 69.3, -0.5 + math.cos(a) * 4.0) for a in (math.tau * i / 48 for i in range(49))])
    hat = sewn(sheet(rows, "sheet"), 0.08, 1400)
    band = panel(tube([V(math.sin(a) * 3.8, 66.9, -0.5 + math.cos(a) * 4.68) for a in (math.tau * i / 48 for i in range(49))], [(0.05, 0.42)] * 49, "red", exact=6), 60)
    return combed(skull, "hair_brown") + moustache(skull, "hair_brown") + bind([moved(o, rot=rx(-3) @ rz(4), about=(0, 67, 0)) for o in (hat, band)], "Head")


def steel_pot(skull):
    """A surplus helmet, painted, with its strap done up; sunglasses, at dawn."""
    low = lambda p: np.interp(p[:, 2], (-5.4, -2.0, 0.5, 2.8, 4.8), (64.6, 64.7, 65.3, 66.3, 66.7))
    o = Lump().add(egg((0, 67.0, -0.5), (4.05, 4.75, 5.0))).mesh((-5, 63, -6.5), (5, 73, 6), 0.14, "tunic", rough=0.03, seed=3)
    p = spots(o)
    flare = 0.75 * ease(1.7, 0, p[:, 1] - low(p))
    way = (p - np.array((0, 67, -0.5))) * (1, 0, 1)
    put_back(o, p + way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 0.1) * flare[:, None])
    pot = sewn(snip(o, lambda p: p[:, 1] - low(p)), 0.16, 2600)
    band = panel(tube([V(math.sin(a) * 4.16, 68.0 - 0.5 * math.cos(a) ** 2 * (math.cos(a) < 0), -0.5 + math.cos(a) * 5.1) for a in (math.tau * k / 48 for k in range(49))], [(0.08, 0.34)] * 49, "canvas", exact=6), 60)
    straps = [panel(tube([V(*q[1:]) for q in curve([(0, s * 3.6, 66.0, 0), (1, s * 3.05, 63.0, 0.5), (2, s * 2.0, 60.6, 2.0), (3, 0, 59.55, 3.0)], 0.25)], [(0.06, 0.28)] * 13, "canvas", exact=6), 60) for s in (-1, 1)]
    return combed(skull, "hair_brown") + glasses("patent", "gilt", 0.92, 0.72) + bind([pot, band, *straps], "Head")


def sash(put, top, skirt, under, chest, belly):
    """A dressing gown's cord, tied in a bow that's coming undone, and a pocket with his spectacle case in."""
    at = lambda y, out, a: put(ring_((y, 7.3 + belly, 5.7 + 1.75 * belly, 5.7, -0.5), a, out))
    cord = [panel(tube([at(y + 0.2 * math.sin(3 * a), 0.55, a) for a in (math.tau * k / 60 for k in range(61))], [0.36] * 61, "robe_dark", exact=7), 70) for y in (41.3, 41.9)]
    knot = at(41.5, 1.0, 0.12)
    cord.append(blob(knot, (0.8, 0.7, 0.6), "robe_dark", 10))
    for s, drop in ((-1, 9), (1, 12)):
        cord += [panel(tube([knot, knot + V(s * 1.1, -drop * 0.35, 0.7), knot + V(s * 1.5, -drop, 0.9)], [0.32, 0.3, 0.34], "robe_dark", exact=7), 70), blob(knot + V(s * 1.5, -drop - 0.5, 0.9), (0.42, 0.9, 0.42), "robe_dark", 8)]
    for o in cord:
        weigh(o, lambda q, p: {"Hips": np.ones(len(p))})
    return cord


def apron(put, top, skirt, under, chest, belly, mat="sheet", off=0.3):
    """Butcher's canvas from the breastbone to the knee, on a loop round his neck. It was white."""
    rows = []
    for j in range(40):
        y = lerp(54.2, 19.5, j / 39)
        if y > 42:
            half = lerp(6.0, 3.6, smooth(44, 53, y))
            rows.append(laid([put((half * u, y, 9 + 1.5 * belly - 1.6 * abs(u) ** 2)) for u in np.linspace(-1, 1, 25)], top, off))
        else:
            t = (42 - y) / 22.5
            rows.append([put(ring_((y, 7.9 + belly + 1.1 * t, 6.6 + 1.7 * belly + 0.9 * t, 6, -0.5), 1.02 * u, 0.3)) for u in np.linspace(-1, 1, 25)])
    cloth = sheet(rows, mat)
    drape(cloth, [skirt, *under], lambda p: ease(41.2, 42.4, upright(p)[:, 1]), 40, 0.02, 3)
    cloth = sewn(cloth, 0.14, 3600)
    def falls(q, p):
        w = on_trunk(q)
        low, l = ease(38, 27, q[:, 1]), ease(4.5, -4.5, q[:, 0])
        out = {k: v * (1 - low) for k, v in w.items()}
        out.update({"ThighL": low * l, "ThighR": low * (1 - l)})
        return out
    weigh(cloth, falls)
    ties = [panel(tube([put(ring_((42.4, 7.3 + belly, 5.7 + 1.75 * belly, 5.7, -0.5), a, 0.5)) for a in (lerp(0.95, math.tau - 0.95, k / 40) for k in range(41))], [(0.07, 0.42)] * 41, mat, exact=6), 60)]
    ties += [panel(tube(laid([put((s * lerp(3.3, 2.7, t), lerp(54, 59.0, t), lerp(7, -1.0, t))) for t in np.linspace(0, 1, 9)], top, off + 0.05), [(0.07, 0.36)] * 9, mat, exact=6), 60) for s in (-1, 1)]
    for o in ties:
        weigh(o, on_trunk)
    return [cloth, *ties]


def carrier(put, top, skirt, under, chest, belly):
    """Plates front and back in black nylon over a polo shirt, with pouches; and a clipboard, for the other sort of trouble."""
    def plates(p):
        q = upright(p)
        x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
        d = chest(p)
        fat = np.where((z > 0) & (y < 48.4) & (y > 43.4), 1.0 * (np.abs((q[:, 0] + 1.7) % 3.4 - 1.7) < 1.42), 0.0)
        face_ = np.maximum.reduce([d - 1.75 - fat, x - 5.7, 43.0 - y, y - 56.0, np.where((y > 52.6) & (z > 0), 2.5 - x, -9), 2.0 - np.abs(z + 0.5)])
        sides = np.maximum.reduce([d - 1.25, 44.0 - y, y - 48.0])
        straps = np.maximum.reduce([d - 1.35, np.abs(x - 4.0) - 1.25, 53.0 - y])
        return np.maximum(np.minimum.reduce([face_, sides, straps]), 0.7 - d)
    p = spots(top)  # the shirt's held in flat underneath it
    d = chest(p)
    e = np.stack([chest(p + np.eye(3)[k] * 0.05) - d for k in range(3)], 1) / 0.05
    flat = p - e * (d - 0.9)[:, None]
    put_back(top, np.where(((d > 0.8) & (d < np.where(upright(p)[:, 2] < -1, 9, 4.5)) & (np.abs(upright(p)[:, 0]) < 6.6) & (plates(flat) < 0.6))[:, None], flat, p))
    vest = Lump().add(plates).mesh((-14, 34, -14), (14, 64, 18), 0.2, "capcloth", 6500)
    weigh(vest, on_trunk)
    board = [box((0, 0, 0), (5.4, 7.6, 0.24), "card", edge=0.06), box((0, -0.3, 0.16), (4.8, 6.6, 0.08), "sheet", edge=0), box((0, 3.5, 0.3), (2.4, 0.7, 0.3), "steel", edge=0.1)]
    at = put(ring_((34.5, 7.9, 6.2, 6.2, -0.5), -1.45, 1.6))
    board = [moved(moved(o, rot=ry(-83) @ rz(7)), by=at) for o in board]
    for o in board:
        weigh(o, lambda q, p: {"Hips": np.ones(len(p))})
    return [vest, *board]


INK = (0.5, 0.46, 0.34)

ALL = {
    "neighbour_a": lambda: crew("HunterE", Shape(legs=0.96, torso=0.98, hips=1.0, wide=0.95, lean=17, turn=24, nod=8, tilt=9), 0.55, "robe", 15, theirs("robe", 38), None, dict(wide=0.95, old=1.0, hair="hair_grey", seed=71), (0.35, 2),
                             hat=bald, cloth="pyjama", neck="pyjama", over=sash, shoes=slippers, sight=1.2),
    "neighbour_b": lambda: crew("HunterF", Shape(legs=0.99, torso=1.03, hips=1.05, wide=1.1, lean=4, turn=16, nod=5, tilt=-4), 1.15, "polo", 36, theirs("fork", 42, 0.15), ((6.8, 43.4, 6.4), (-0.24, 0.16, 1)), dict(wide=1.16, old=0.5, hair="hair_brown", seed=73), (0.5, 4),
                             [((1, 46, 9), True, 5.0, 2.0), ((-3.5, 42, 9), True, 3.6, 2.2), ((3, 33, 10), False, 5.0, 1.8), ((-4, 27, 9), False, 3.4, 1.6)], hat=paper_hat, cloth="chinos", sleeve=0.12, soft=True, lapels_=False, over=apron),
    "neighbour_c": lambda: crew("HunterG", Shape(legs=0.91, torso=0.94, hips=0.98, wide=0.78, lean=19, turn=24, nod=8, tilt=9), 0.1, "nightie", 9.5, theirs("nightie", 41), None, dict(wide=0.78, old=1.0, hair="hair_grey", seed=79), (0.55, 1),
                             hat=in_curlers, cloth="living", soft=True, lapels_=False, sleeve=0.3, shoes=slippers, sight=1.1),
    "association": lambda: crew("HunterH", Shape(legs=1.02, torso=1.0, wide=1.02, lean=11, turn=28, nod=5, tilt=11), 0.25, "polowhite", 37, theirs("hoa", 38.5), None, dict(wide=1.05, old=0.45, hair="hair_brown", seed=83), (0.8, 1),
                             hat=steel_pot, cloth="chinos", sleeve=0.12, soft=True, lapels_=False, over=carrier, belt=((2.2, pouch), (-2.3, pouch)), sight=2.15,
                             marks=lambda put: [stamp(text("HOA", 40, 0.5), put((0, 51, 9)), (-1, 0, 0), (0, 1, 0), 6.5, INK, 9, worn=0.15), stamp(text("HOA", 40, 0.5), put((0, 51, -9)), (1, 0, 0), (0, 1, 0), 9, INK, 9, worn=0.15)]),
}
