"""The crew of the Good Morrow: a sailor in a pea coat with a carbine, a deckhand in oilskins and a life vest with a
pump gun, and the ship's doctor with a dart gun from the zoo. Made the way ritual.py makes its people: sculpted, dressed and draped in the pose they stand in."""
import zombie as body
from characters import Shape, assemble, bind, fixed, in_gun, neckwear, reach, smooth
from flesh import *
from remains import blob
from ritual import HI, LO, face, trunk
from weapons import circle, trigger
from zombie import creased, ease, on_legs, on_trunk, ring_, upright, weigh


def muzzle(end, r):
    """What lights up before a shot."""
    return turned((0, 0, end - 0.5), (0, 0, end + 0.1), [(0, r * 0.9), (0.1, r * 1.06), (0.5, r * 1.06), (0.6, r * 0.5)], "glow_muzzle", 14)


def stock(fore):
    """Walnut, from the butt at z = -17, through the wrist, to `fore`: (y, z, half width, half depth)."""
    return [panel(rod([(0, y, z, w, d) for y, z, w, d in (*fore, (-1.0, -4.4, 0.92, 0.95), (-1.35, -7.2, 0.78, 0.9), (-1.95, -10.5, 0.86, 1.25), (-2.8, -16.6, 0.92, 2.05))], "wood", 16, (0, 1, 0)), 60),
            slab([(-16.5, -0.75, 0.3), (-16.5, -4.85, 0.3), (-17.1, -4.95, 0.3), (-17.1, -0.7, 0.3)], -0.95, 0.95, "blued", 0.12),
            circle((0, -2.05, -3.1), 1.15, (0.24, 0.12), "blued", 172, 376), trigger(-1.4, -3.0, 1.0)]


def carbine():
    """A Simonov, 1945 on, half the world's cargo ships had a crate of them: 43 long, all wood underneath, a fixed box of ten."""
    parts = stock(((-0.72, 12.6, 0.72, 0.6), (-0.85, 9, 0.84, 0.8), (-0.95, 3, 0.92, 0.95)))
    parts += [slab([(-5.6, 0.1, 0.3), (-4.9, 0.85, 0.4), (2.6, 0.85, 0.2), (3.2, 0.3, 0.3), (3.2, -0.8, 0.2), (-5.6, -0.8, 0.2)], -0.72, 0.72, "blued", 0.14)]
    parts += [slab([(-1.2, -1.6, 0.1), (3.0, -1.6, 0.1), (3.2, -2.5, 0.4), (-0.4, -3.3, 0.5)], -0.5, 0.5, "blued", 0.1)]
    parts += [turned((0, 0, 3), (0, 0, 26.4), [(0, 0.62), (1, 0.5), (12, 0.42), (23.4, 0.38)], "blued", 16), turned((0, 0.98, 4.4), (0, 0.98, 14.4), [(0, 0.38), (7.6, 0.36), (7.7, 0.3), (10, 0.3)], "blued", 14)]
    parts += [panel(rod([(0, 0.92, 5.0, 0.6, 0.5), (0, 0.92, 8, 0.64, 0.54), (0, 0.92, 11.4, 0.55, 0.46)], "wood", 14, (0, 1, 0)), 60), slab([(13.8, 1.3, 0.2), (15.2, 1.2, 0.3), (15.2, -0.4, 0.2), (14.0, -0.4, 0.2)], -0.42, 0.42, "blued", 0.1)]
    parts += [slab([(3.4, 0.6), (3.5, 1.45, 0.1), (5.2, 1.4, 0.1), (5.4, 0.6)], -0.34, 0.34, "blued", 0.05), slab([(24.6, 0.3), (24.8, 1.3, 0.2), (25.7, 1.3, 0.2), (25.9, 0.3)], -0.22, 0.22, "blued", 0.05)]
    parts += [panel(tube([(0.6, 0.35, 0.6), (1.5, 0.4, 0.5), (1.9, 0.35, 0.45)], [0.2, 0.18, 0.28], "steel", exact=8), 60), muzzle(26.4, 0.46)]
    return parts, 26.6


def pump():
    """A Model 37 with the short riot barrel: 39 long, a smooth-sided action that loads and throws out underneath, a slim
    ringed slide. The ship's own, so its butt has been dipped in red paint and nobody can say they thought it was theirs."""
    parts = stock(((-0.85, -3.8, 0.76, 0.8),))
    paint(parts[0], "red", lambda c: c.z < -13)
    parts += [slab([(-5.2, -0.05, 0.4), (-3.8, 0.8, 1.2), (3.6, 0.72, 0.2), (3.6, -1.75, 0.2), (-4.4, -1.6, 0.5)], -0.7, 0.7, "gunmetal", 0.24), slab([(-1.0, -1.6), (3.0, -1.6), (2.8, -1.86, 0.1), (-0.9, -1.86, 0.1)], -0.42, 0.42, "black", 0.04)]
    for s in (-1, 1):
        parts += [turned((s * 0.66, y, z), (s * 0.76, y, z), [(0, 0.17), (0.06, 0.17), (0.1, 0.1)], "blued", 12) for y, z in ((-0.55, -3.3), (0.1, 2.4))]
    parts += [turned((0, 0.1, 3.4), (0, 0.1, 22), [(0, 0.62), (1.2, 0.54), (18.6, 0.48)], "gunmetal", 18), turned((0, -1.1, 3.4), (0, -1.1, 15.6), [(0, 0.5), (9.6, 0.5), (9.7, 0.62)] + [(9.8 + 0.3 * k + d, r) for k in range(6) for d, r in ((0, 0.64), (0.2, 0.64), (0.25, 0.58))] + [(11.9, 0.6), (12.2, 0.35)], "gunmetal", 18)]
    parts += [slab([(13.2, 0.3), (14.2, 0.3), (14.2, -1.2), (13.2, -1.2)], -0.3, 0.3, "gunmetal", 0.05), blob((0, 0.66, 21.4), 0.13, "gilt", 10)]
    parts += [turned((0, -1.1, 5.4), (0, -1.1, 12.2), [(0, 0.7)] + [(0.3 + 0.48 * k + d, r * (0.9 + 0.1 * math.sin(math.pi * k / 12))) for k in range(13) for d, r in ((0, 1.0), (0.36, 1.0), (0.4, 0.86), (0.46, 0.86))] + [(6.8, 0.7)], "wood", 18)]
    return parts + [moved(muzzle(22, 0.52), by=(0, 0.1, 0))], 22.2


def shovel():
    """Out of the boiler room: a pole worn thin in two places, and a scoop that's been in the fire."""
    parts = [turned((0, -1.35, -19), (0, -1.35, 9), [(0, 0.5), (0.3, 0.72), (11, 0.62), (20, 0.66), (28, 0.7)], "wood", 12), box((0, -1.35, -19.4), (4.6, 1.1, 1.1), "wood", edge=0.2)]
    parts += [turned((0, -1.35, 7), (0, -1.35, 12.5), [(0, 0.95), (4, 0.85), (5.5, 0.6)], "darksteel", 12)]
    parts += [panel(hull([(s * w, y, z) for s in (-1, 1) for w, y, z in ((2.6, -1.6, 11.5), (3.9, -1.5, 14), (3.7, -1.9, 22.5), (2.6, -2.2, 11.5), (3.9, -2.2, 14), (3.7, -2.2, 22.5))], "darksteel", 0.06), 50)]
    parts += [panel(hull([(s * w, y, z) for w, y, z in ((3.5, -2.0, 13), (4.2, -2.0, 13), (3.5, 0.3, 13.5), (4.3, 0.3, 13.5), (3.4, -2.0, 22), (4.0, -2.0, 22), (3.5, -0.9, 21.5), (4.1, -0.9, 21.5))], "darksteel", 0.06), 50) for s in (-1, 1)]
    return parts, 22


def dart(tuft="kapok"):
    """A flying syringe, pointing down z from its tail: a tuft to steady it, a glass barrel between steel ends, a needle."""
    return [turned((0, 0, 0), (0, 0, 1.3), [(0, 0.42), (0.1, 0.5), (0.9, 0.36), (1.3, 0.22)], tuft, 12), turned((0, 0, 1.2), (0, 0, 1.9), [(0, 0.3), (0.08, 0.42), (0.7, 0.42)], "steel", 16), turned((0, 0, 1.8), (0, 0, 4.4), [(0, 0.37), (2.6, 0.37)], "wet", 16), turned((0, 0, 3.2), (0, 0, 4.4), [(0, 0.38), (1.2, 0.38)], "sheet", 16),
            turned((0, 0, 4.3), (0, 0, 7.9), [(0, 0.42), (0.6, 0.42), (0.8, 0.2), (1.1, 0.16), (1.2, 0.07), (3.3, 0.06), (3.6, 0.01)], "steel", 14)]


def syringe():
    """The gas gun that vets and zoos have shot darts from since 1959: a barrel over a fat tube of carbon dioxide, a bolt
    for the dart and another for the gas, each with a ball on it. Three more darts are clipped to its side."""
    y = 0.75
    parts = stock(((-0.8, 12.2, 0.66, 0.6), (-0.85, 9, 0.9, 0.85), (-0.95, 2, 0.98, 0.98)))
    parts += [turned((0, y, -5.4), (0, y, 21.5), [(0, 0.5), (0.1, 0.62), (11.0, 0.62), (11.1, 0.5), (26.8, 0.48), (26.9, 0.42)], "gunmetal", 20), turned((0, -0.35, 1.5), (0, -0.35, 16), [(0, 0.6), (13.6, 0.6), (13.7, 0.7), (14.3, 0.7), (14.5, 0.5)], "gunmetal", 20)]
    parts += [slab([(14.6, y), (15.6, y), (15.6, -0.4), (14.6, -0.4)], -0.66, 0.66, "blued", 0.08), slab([(20.2, y + 0.4), (20.4, y + 0.95, 0.1), (20.9, y + 0.95, 0.1), (21.1, y + 0.4)], -0.1, 0.1, "blued", 0.03)]
    parts += [slab([(-3.6, y + 0.5, 0.1), (-0.4, y + 0.5, 0.1), (-0.4, y + 0.1, 0.1), (-3.6, y + 0.1, 0.1)], 0.2, 0.64, "black", 0.02)]
    for z, lean in ((-4.0, -0.5), (0.4, 0.1)):
        parts += [panel(tube([(0.45, y + 0.15, z), (1.3, y + 0.5, z + lean * 0.4), (1.75, y + 0.62, z + lean)], [0.15, 0.13, 0.13], "steel", exact=8), 60), blob((1.9, y + 0.68, z + lean), 0.34, "steel", 12)]
    # The spares, in spring clips; and the one that's for you.
    parts += [slab([(1.2, 0.95, 0.1), (1.7, 0.95, 0.1), (1.7, -1.5, 0.1), (1.2, -1.5, 0.1)], -1.12, -0.6, "leather", 0.05), slab([(4.2, 0.95, 0.1), (4.7, 0.95, 0.1), (4.7, -1.5, 0.1), (4.2, -1.5, 0.1)], -1.12, -0.6, "leather", 0.05)]
    parts += [moved(o, by=(-1.35, h, -0.4)) for h in (0.55, -0.3, -1.15) for o in dart()]
    parts += [moved(o, by=(0, y, 19.3)) for o in dart()]
    return parts + [moved(muzzle(27.2, 0.12), by=(0, y, 0))], 27.4


def scrubbed(skull):
    """A cotton cap and a mask, both used before, and on the forehead the mirror they've all got."""
    line = lambda p: np.interp(p[:, 2], (-4.5, -0.6, 1.5, 3.4), (64.0, 65.4, 66.6, 67.3))
    hat = Lump().add(lambda p: skull(p) - 0.22).mesh((-5, 63, -6.4), (5, 72, 5.6), 0.12, "scrubs")
    p = spots(hat)
    way = p - np.array((0, 65, -0.6))
    loose = 0.6 * ease(66.6, 69.4, p[:, 1]) + 0.12 * np.sin(np.arctan2(way[:, 0], way[:, 2]) * 15 + p[:, 1]) * ease(69.6, 66.5, p[:, 1])
    put_back(hat, p + way / np.linalg.norm(way, axis=1, keepdims=True) * loose[:, None])
    out = [sewn(snip(hat, lambda p: p[:, 1] - line(p)), 0.12, 2600)]
    mask = Lump().add(lambda p: skull(p) - 0.2).mesh((-4.4, 58, -5.6), (4.4, 66, 6), 0.11, "scrubs")
    p = spots(mask)
    way = p - np.array((0, 62, 0))
    puff = 0.25 * ease(1.4, 2.6, p[:, 2]) + 0.07 * np.sin(p[:, 1] * 6.5) * ease(1, 2.4, p[:, 2])  # three pleats, and breath
    put_back(mask, p + way / np.linalg.norm(way, axis=1, keepdims=True) * puff[:, None])
    top, tie = lambda p: np.interp(np.abs(p[:, 0]), (0, 0.7, 1.8, 3.2), (64.1, 63.7, 63.0, 62.6)), lambda p: 62.9 + 0.35 * (1.6 - p[:, 2]) * 0.6
    out.append(sewn(snip(mask, lambda p: np.maximum(np.minimum.reduce([top(p) - p[:, 1], p[:, 1] - 59.4, p[:, 2] - 1.0]), 0.14 - np.abs(p[:, 1] - tie(p)) - 9 * (p[:, 2] > 1.4))), 0.08, 2600))
    band = Lump().add(lambda p: skull(p) - 0.62).mesh((-5, 65, -6.4), (5, 70, 5.8), 0.13, "leather")
    out.append(sewn(snip(band, lambda p: 0.3 - np.abs(p[:, 1] - 67.6 - 0.12 * p[:, 2])), 0.1, 900))
    at, facing = V(-0.5, 68.4, 4.0), V(-0.1, 0.22, 1).normalized()
    out += [turned(at, at + facing * 0.9, [(0, 0.35), (0.3, 0.35), (0.35, 1.0), (0.75, 1.55), (0.85, 1.6), (0.7, 1.42), (0.45, 0.85), (0.42, 0.24)], "steel", 28), turned(at + facing * 0.35, at + facing * 0.5, [(0, 0.24), (0.1, 0.24)], "black", 12)]
    return bind(out, "Head")


def cap(skull):
    """A knitted watch cap with its edge turned up, pulled down to the ears."""
    line = lambda p: np.interp(p[:, 2], (-4.5, -0.6, 1.5, 3.4), (64.4, 65.6, 66.2, 66.6))
    out = []
    for grow, low, high in ((0.24, 0.6, 99), (0.46, 0, 2.0)):
        o = Lump().add(lambda p, grow=grow: skull(p) - grow).mesh((-5, 63, -6.4), (5, 72, 5.6), 0.12, "watchcap")
        p = spots(o)
        way = p - np.array((0, 65, -0.6))
        rib = 0.05 * np.sin(np.arctan2(way[:, 0], way[:, 2]) * 46)
        loose = 0.55 * ease(68.4, 70.2, p[:, 1]) * (grow < 0.3) + 0.1 * np.sin(p[:, 0] * 1.7 + p[:, 2])
        put_back(o, p + way / np.linalg.norm(way, axis=1, keepdims=True) * (rib + loose)[:, None])
        out.append(sewn(snip(o, lambda p: np.minimum(p[:, 1] - line(p) - low, line(p) + high - p[:, 1])), 0.12, 2600))
    return bind(out, "Head")


def beard(skull):
    """A week past needing a trim."""
    o = Lump().add(lambda p: skull(p) - 0.02).mesh((-4, 58, -2), (4, 65.4, 6), 0.11, "beard")
    p = spots(o)
    def line(p):
        top = np.interp(p[:, 2], (-0.2, 0.7, 1.6, 2.6, 3.2), (64.9, 64.0, 62.7, 62.5, 62.75))
        lips = np.hypot(p[:, 0] / 1.05, (p[:, 1] - 61.58) / 0.36) - 1
        return np.minimum.reduce([top - p[:, 1] + 0.08 * np.sin(p[:, 0] * 11), np.where(p[:, 2] > 2, lips * 0.5, 9), p[:, 2] - 0.1, p[:, 1] - 59.3])
    way = p - np.array((0, 62.5, 0))
    long = (0.12 + 0.34 * ease(62.4, 60.4, p[:, 1])) * (0.05 + 0.95 * ease(0, 0.5, line(p))) + 0.05 * np.sin(p[:, 0] * 9 + 2 * np.sin(p[:, 1] * 3))
    put_back(o, p + way / np.linalg.norm(way, axis=1, keepdims=True) * long[:, None])
    return bind([sewn(snip(o, line), 0.05, 2600)], "Head")


def hard_hat(mat="hardhat", more=()):
    """Moulded, three ridges over the top and a short peak, with the ship's name on it. `more`: what else is fixed to it."""
    n, wide, deep, mid = 96, 3.75, 4.6, -0.5
    side = [(0.02, 71.9, 0), (0.35, 71.75, 0), (0.62, 71.2, 0), (0.83, 70.0, 0), (0.95, 68.4, 0), (1.0, 66.9, 0), (1.0, 66.7, 0.15), (1.0, 66.6, 0.6)]
    verts = []
    for k, y, out in (r[1:] for r in curve([(i, *r) for i, r in enumerate(side)], 0.2)):
        for i in range(n):
            a = math.tau * i / n
            s, c = math.sin(a), math.cos(a)
            peak = out / 0.6 * 1.5 * max(0, c) ** 3
            x, z = s * (wide * k + out), c * (deep * k + out + peak)
            ridge = sum(math.exp(-((x - m) / 0.3) ** 2) for m in (-1.3, 0, 1.3)) * smooth(68.5, 70.5, y) * 0.22
            verts.append(V(x, y + ridge - 0.35 * peak, mid + z))
    rows = len(verts) // n
    hat = sewn(make("hat", verts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows - 1) for i in range(n)] + [tuple(range(n))], mat), 0.16, 4000)
    straps = [panel(tube([V(*q[1:]) for q in curve([(0, s * 3.5, 66.8, 0), (1, s * 3.1, 63.2, 0.6), (2, s * 2.0, 60.6, 2.0), (3, 0, 59.55, 3.0)], 0.25)], [(0.06, 0.24)] * 13, "leather", exact=6), 60) for s in (-1, 1)]
    return bind([moved(o, rot=rx(3) @ rz(4), about=(0, 67, 0), by=(0, -0.7, 0)) for o in (hat, *straps, *more)], "Head")


def two_hands(name, arms, back, beyond, fore, hold, living):
    hands = Hand((0, -1.35, -7.2), (0, -0.26, -1), (1, 0.35, 0), (0, -1, 0), (0.85, 0.95), back(arms[1][2]), beyond(1), sweep=(215, 240, 240, 230), start=54,
                 index=[(1.45, -1.3, -5.5), (1.45, -1.75, -4.5), (0.95, -2.1, -3.6), (0.3, -2.2, -3.1)], thumb=(-55, -165), thumb_rise=0.9, scale=0.94).build(name + " right", **living)
    return hands + Hand((0, -1.0 if hold else -0.8, fore), (0, 0, -1), (-0.55, -0.85, 0), (0.85, -0.55, 0), (1.05, 1.05), back(arms[-1][2]), beyond(-1), sweep=(155, 160, 160, 155), start=42, thumb=(-60, -128), thumb_rise=0.4, scale=0.94).build(name + " left", **living)


def crew(name, shape, belly, coat, hem, gun, hold, look, stand, spilt=(), hat=None, cloth=None, neck=None, shield=None, belt=(), fore=None, sleeve=0.93, soft=False, lapels_=True, over=None, shoes=None, sight=1.55, marks=None, skin="living", her=False):
    """`coat`: what the jacket is made of. `hem`: how low it comes. `hold`: (where the grip is, which way it points), or None
    to have it at the shoulder with an eye behind it. `shield`: (what makes it, where its handle is): then the gun's a pistol,
    in one hand. `hat`, `cloth`, `neck`: what goes on the head, the legs and round the neck, if it's not what the crew wear.
    `belt`: what hangs on one. `fore`: how far along the gun the left hand is. `sleeve`: how far down the forearm they come;
    the rest is bare. `soft`: a small turned-down collar and an open neck. `over`: makes what's worn on top of it all.
    `shoes`: in place of boots. `sight`: how high over the barrel. `marks`: what's printed on it. `skin`: what's on their hands. `her`: a woman's build, and legs in stockings. A `hem` below the knee goes where the knees push it."""
    body.use(shape)
    put, arms = shape.torso, {}
    parts, end = gun()
    if hold:
        grip, along = V(*hold[0]), V(*hold[1]).normalized()
        turn_ = Matrix((*frame(along), along)).transposed()
        origin = grip - turn_ @ V(0, -1.35, -7.2)
    else:
        along = V(-0.05, -0.015, 1).normalized()
        turn_ = Matrix((*frame(along), along)).transposed()
        # The gun comes up to the eye more than the head goes down to the gun, or he has no neck.
        low = put((4.9, 55.0, 3.6)) - turn_ @ V(0, -2.4, -17)
        eye = turn_ @ V(-0.1, sight, -8.4) - shape.face @ V(1.28, 4.5, 2.7)
        origin = low.lerp(shape.neck - eye, 0.62)
        shape.neck = origin + eye
    fore = fore or (8.4 if hold else 3.6)
    place_, back = in_gun(origin, along), lambda p: turn_.transposed() @ (V(*p) - origin)
    for s, wrist, pole in ((1, V(2.2, -2.6, -12.2) if shield else V(2.5, -2.7, -11.4), (1.3, -0.8, -0.6)), (-1, V(-3.7, -3.4, fore - 4.4), (-1, -1.4, 0.1))):
        shoulder, wrist = put((s * 7.3, 55.7, -0.6)), origin + turn_ @ wrist
        if shield and s < 0:
            wrist = V(*shield[1]) + V(-1.9, -0.9, -5.2)
        arms[s] = shoulder, reach(shoulder, wrist, 12, 10.5, pole), wrist
        print("ARM", s, "reach", round((wrist - shoulder).length, 1), "of 22")
    print("MUZZLE", name, tuple(round(c, 1) for c in origin + along * end))
    beyond = lambda s: back(arms[s][2].lerp(arms[s][1], 1.25))
    living = dict(sleeve=None, rotten=False, skin=skin)
    if shield:
        at = V(*shield[1])
        carried = [moved(o, by=at) for o in shield[0]()] + Hand(at, (0, -1, 0), (-1, 0, -0.35), (0, 0, 1), (0.72, 0.72), arms[-1][2], arms[-1][2].lerp(arms[-1][1], 1.25), sweep=(205, 210, 212, 205), start=50, thumb=(-55, -140), thumb_rise=0.9, scale=0.94).build(name + " left", **living)
        hands = Hand((0, -2.5, -7.4), (0, -1, -0.24), (1, 0, -0.75), (0, 0, 1), (0.6, 0.95), back(arms[1][2]), beyond(1), sweep=(200, 215, 215, 210), start=54,
                     index=[(1.3, -1.4, -6.6), (1.35, -1.45, -5.4), (0.9, -1.5, -4.4), (0.2, -1.5, -4.2)], thumb=(-55, -150), thumb_rise=0.9, scale=0.94).build(name + " right", **living)
    else:
        carried, hands = [], two_hands(name, arms, back, beyond, fore, hold, living)
    for o in (*hands, *(q for q in carried if len(q.data.polygons) > 3600)):
        thin(o, 3600)
    held = bind(fixed([place_(o) for o in (*parts, *hands)] + carried), "Chest")
    for o in carried:
        if o.get("shield"):  # so it can be shot out of their hand
            o.vertex_groups.new(name="Shield").add(range(len(o.data.vertices)), 1, "REPLACE")

    # What it all hangs on, then the jacket: closed up the front.
    vest, doctor = coat == "oilskin", coat == "whitecoat"
    chest = trunk(belly)
    if her:
        chest.add(body.body_egg((2.5, 50.2, 2.6), (2.5, 2.6, 2.5)), 1.0, True).cut(body.body_egg((8.6, 44.6, 0), (2.4, 4.2, 6)), 1.6, True)
    under = chest.mesh(LO, HI, 0.34, "living", grow=0.3)
    limbs, sleeves = Lump(), Lump()
    for shoulder, elbow, wrist in arms.values():
        limbs.add(cone(shoulder, elbow, 1.8, 1.5), 0.4).add(cone(elbow, wrist, 1.5, 1.05), 0.4)
        sleeves.add(cone(shoulder, elbow, 2.2, 2.0), 0.5).add(cone(elbow, elbow.lerp(wrist, 1.05), 1.95, 1.65), 0.6)
    bare = limbs.mesh((-21, 30, -14), (21, 64, 30), 0.4, "living")
    top = Lump().add(lambda p: chest(p) - 0.6).add(sleeves, 0.6).mesh((-22, 29, -16), (22, 64, 32), 0.38, coat, grow=0.6)

    def cut_top(p):
        q = upright(p)
        f, near = np.where(q[:, 1] > 56.5, np.hypot(q[:, 0], q[:, 2] + 0.9) - (2.9 if soft else 3.5), 9.0), np.full(len(p), 9.0)
        for shoulder, elbow, wrist in arms.values():
            d = np.array(wrist - elbow)
            long, d = np.linalg.norm(d), d / np.linalg.norm(d)
            t = (p - np.array(elbow)) @ d
            off = np.linalg.norm(p - np.array(elbow) - t[:, None] * d, axis=1)
            near = np.where((off < 4.2) & (t > 1.5), np.minimum(near, long * sleeve - t), near)
        return np.where(near < 9, near, np.minimum(f, q[:, 1] - 40.3))
    drape(snip(top, cut_top), [under, bare], lambda p: (lambda q: np.maximum(ease(56, 57.5, q[:, 1]) * ease(6.2, 4.4, np.abs(q[:, 0])), ease(42.3, 41, q[:, 1]) * (np.abs(q[:, 0]) < 7)))(upright(p)), 40, 0.03, 2.5 if vest else 5)
    creased(top, arms)

    legs = Lump().add(egg(put((0, 37.5, -0.4)), (6.2, 4.5, 4.4)))
    for s in (-1, 1):
        legs.add(cone(put((s * 3.6, 35, 0)), put((s * 4.6, 20, 0.7)), 3.2, 1.9 if her else 2.3), 0.6).add(cone(put((s * 4.6, 20, 0.7)), put((s * 4.75, 3, -0.7)), 1.7 if her else 2.3, 1.05 if her else 1.9), 0.6)
        if her:
            legs.add(egg(put((s * 4.7, 14.5, -0.5)), (1.75, 4.2, 1.9)), 0.8)
    cloth = cloth or ("oilskin" if vest else "scrubs" if doctor else "denim")
    shins = legs.mesh((-11, 2, -7), (11, 43, 7), 0.4, cloth)
    trousers = legs.mesh((-11, 1, -7), (11, 45, 7), 0.42, cloth, grow=0.12 if her else 0.5)
    waist = put((0, 41.2, 0)).y
    snip(trousers, lambda p: np.minimum(42 - p[:, 1], p[:, 1] - 2.6))
    drape(trousers, [shins], lambda p: ease(waist - 5, waist - 2, p[:, 1]), 36, 0.07, 2)
    feet = fixed(shoes() if shoes else [*body.boot(-1), *body.boot(1)])
    around_ = [math.tau * (0.5 + k / 118) for k in range(119)]
    long_ = hem < 24
    high, low = (43.0, 7.3 + belly, 5.7 + 1.7 * belly, 5.7, -0.5), (hem, 9.9 if long_ else 8.9, (8.8 if long_ else 7.4) + belly, 8.8 if long_ else 7.2, -0.5)
    skirt = sheet([[put(ring_(tuple(lerp(a, b, t) for a, b in zip(high, low)), a, 0.2 * t * math.sin(a * 9 + 2 * math.sin(3 * a)))) for a in around_] for t in (j / (35 if long_ else 17) for j in range(36 if long_ else 18))], coat)
    clear = []
    if long_:  # it has to hang clear of a leg that's behind
        strides = Lump()
        for s in (-1, 1):
            strides.add(cone(put((s * 4.4, 33, -0.6)), put((s * 4.6, 20, -0.4)), 3.1, 2.5)).add(cone(put((s * 4.6, 20, -0.4)), put((s * 4.9, 5, -5)), 2.5, 2.4))
        clear = [strides.mesh((-9, 2, -10), (9, 38, 5), 0.5, cloth)]
    drape(skirt, [trousers, *clear], lambda p: ease(waist - 2.7, waist + 0.3, p[:, 1]), 50 if long_ else 30, 0.02 if long_ else 0.01, 2 if long_ else 5)

    worn, up_top = [top, skirt, trousers], []
    collars, edge = [], 0.22 if vest else 0.55
    # Its collar, turned up against the weather; on the deckhand, a hood lying on the shoulders.
    rows = []
    for up_, out in ((-0.4, 0.6), (0.4, 0.45), (1.2, 0.4), (2.0, 0.55), (2.6, 0.9), (2.7, 1.3), (1.8, 1.7), (0.6, 2.1)) if not vest else ((-0.6, 0.9), (0.3, 0.5), (1.2, 0.5), (1.9, 1.1), (1.9, 2.0), (1.2, 2.7), (0.2, 2.9), (-0.8, 2.6)):
        rows.append([ring_((57.9 + up_ + 0.12 * math.sin(4 * a + 1), 3.4, 3.2, 3.5, -0.9), a, 0.4 + (out - 0.4) * (0.15 + 0.85 * (0.5 - 0.5 * math.cos(a)) ** 0.8) + (0.12 * math.sin(6 * a + up_) + 0.9 * max(0, -math.cos(a)) * (up_ < 1.9)) if vest else out + ( 0.1 * math.sin(7 * a))) for a in (lerp(edge, math.tau - edge, k / 60) for k in range(61))])
    if soft:
        rows = [[ring_((57.3 + u_, 2.9, 2.8, 2.75, -0.8), lerp(0.22, math.tau - 0.22, k / 50), o) for k in range(51)] for u_, o in ((-0.3, 0.1), (0.7, 0.12), (1.2, 0.2), (1.2, 0.45), (0.5, 0.95), (-0.5, 1.5))]
    collars.append(sewn(sheet(rows, coat), 0.17, 1600))
    if vest:  # kapok, in quilted blocks, tied with tapes
        def blocks(p):
            q = upright(p)
            fat = 0.7 + 1.25 * np.abs(np.sin(np.pi * (q[:, 1] - 42.4) / 4.9)) ** 0.45
            open_ = np.where(q[:, 2] > 0, 0.35 - np.abs(q[:, 0] - 0.2), -9)
            neck = np.where(q[:, 1] > 53.5, 4.6 + 0.25 * (q[:, 1] - 57) - np.hypot(q[:, 0], q[:, 2] + 0.9), -9)
            return np.maximum.reduce([chest(p) - 0.95 - fat, np.abs(q[:, 0]) - 6.5 - 0.5 * ease(49, 44, q[:, 1]) * 4, 42.4 - q[:, 1], q[:, 1] - 57.4, open_, neck, 0.6 - chest(p)])
        jacket = Lump().add(blocks).mesh((-14, 34, -14), (14, 64, 18), 0.2, "kapok", 7000)
        tapes = []
        for y in (43.2, 47.3):
            line = laid([put(ring_((y, 7.5 + belly, 6 + 1.7 * belly, 6, -0.5), math.tau * k / 80, 1)) for k in range(81)], jacket, 0.22)
            tapes.append(panel(tube(line, [(0.09, 0.5)] * 81, "tape", up=(0, 1, 0), exact=6), 60))
            knot = line[1] + V(0, 0, 0.35)
            tapes += [blob(knot, (0.7, 0.45, 0.35), "tape", 10)] + [panel(tube([knot, knot + V(s * 1.0, -1.2, 0.35), knot + V(s * 1.3, -3.6, 0.2)], [(0.08, 0.4)] * 3, "tape", up=(1, 0, 0), exact=6), 60) for s in (-1, 1)]
        for o in (jacket, *tapes):
            weigh(o, on_trunk)
        worn += [jacket, *tapes]
        up_top += hard_hat()
    else:
        # Double-breasted: wide lapels, two rows of buttons, and the edge of the front that laps over.
        lapels = []
        for s in (-1, 1) if lapels_ else ():
            rows = []
            for j in range(14):
                y = lerp(50.6, 57.4, j / 13)
                a, w = 0.3 + 2.0 * smooth(50, 57, y), (0.4 + 3.1 * smooth(50, 53.6, y)) * (1 if y < 55 else 0.72)
                rows.append([q + V(0, 0, h) for q, h in zip(laid([put((0.4 + s * (a + w * u), y, 8 - 0.9 * u)) for u in (0, 0.35, 0.7, 1)], top, 0.25), (0, 0.22, 0.2, 0.05))])
            lapels.append(sewn(sheet(rows, coat), 0.14, 400))
        for on, y0, y1 in ((top, 41.8, 51), (skirt, hem + 0.3, 40.6)):
            rows = [laid([put((lerp(-0.6, 3.6, u), lerp(y0, y1, j / 12), 9 + belly)) for u in (0, 0.5, 0.85, 1)], on, 0.2) for j in range(13)]
            lapels.append(sewn(sheet(rows, coat), 0.14, 300))
            for y in ((49.4, 45.2) if on is top else (39.4,)) if not soft else ((54.5, 51, 47.5, 44) if on is top else ()):
                for x in ((-2.6, 2.9) if not soft else (0.6,)):
                    a, b = laid([put((x, y, 9 + belly))], on, 0.42)[0], laid([put((x, y, 9 + belly))], on, 0.62)[0]
                    lapels.append(turned(a, b, [(0, 0.55), (0.12, 0.55), (0.2, 0.42)], "bone" if doctor or soft else "steel" if coat == "tunic" else "brass", 14))
        for o in lapels:
            weigh(o, on_trunk)
        worn += lapels
        rows = [[ring_((57.0 + u_, 2.75, 2.8, 2.65, -0.8), math.tau * k / 60, o + 0.05 * math.sin(k * math.tau / 2.4)) for k in range(61)] for u_, o in ((0, 0.4), (1.2, 0.12), (2.3, 0.1), (2.9, 0.18), (3.0, 0.4), (2.4, 0.62), (1.3, 0.72))]
        if not soft:
            collars.append(sewn(sheet(rows, neck or ("scrubs" if doctor else "jersey")), 0.12, 1500))
    up_top += bind(neckwear(collars), "Chest")

    if belt:
        girdle = lambda y, out, a: put(ring_((y, 7.3 + belly, 5.7 + 1.75 * belly, 5.7, -0.5), a, out))
        strap = [panel(tube([girdle(41.0, 0.5, math.tau * k / 60) for k in range(61)], [(0.14, 1.0)] * 61, "leather", exact=6), 60)]
        for a, what in belt:
            at = girdle(41.0, 0.9, a)
            strap += [moved(moved(o, rot=ry(math.degrees(a))), by=at) for o in what()]
        for o in strap:
            weigh(o, on_trunk)
        worn += strap

    def on_top(q, p):
        w = on_trunk(q)
        near = np.full(len(p), 99.0)
        for shoulder, elbow, wrist in arms.values():
            near = np.minimum(near, np.minimum(cone(shoulder, elbow, 0)(p), cone(elbow, wrist, 0)(p)))
        arm = ease(5.4, 3.8, near) * (np.abs(q[:, 0]) > 6.5)
        return {"Hips": w["Hips"] * (1 - arm), "Spine": w["Spine"] * (1 - arm), "Chest": w["Chest"] * (1 - arm) + arm}
    weigh(sewn(top, 0.2, 8000), on_top)
    if over:
        worn += over(put, top, skirt, [trousers, *clear], chest, belly)
    def on_hem(q, p):
        y, l = q[:, 1], ease(4.5, -4.5, q[:, 0])
        hip, knee = ease(27, 38, y), ease(15, 23, y)
        out = {"Hips": hip}
        for s, w in (("L", l), ("R", 1 - l)):
            out.update({"Thigh" + s: w * (1 - hip) * knee, "Shin" + s: w * (1 - hip) * (1 - knee)})
        return out
    weigh(sewn(skirt, 0.2, 5000 if long_ else 3000), on_hem if long_ else on_trunk)
    weigh(sewn(trousers, 0.14, 4000), on_legs)
    if sleeve < 0.9:  # their own arms, from there down
        ends = [(elbow, (wrist - elbow).normalized(), (wrist - elbow).length) for _, elbow, wrist in arms.values()]
        snip(bare, lambda p: np.maximum.reduce([np.where(np.linalg.norm(p - np.array(e) - ((p - np.array(e)) @ np.array(d))[:, None] * np.array(d), axis=1) < 3.4, (p - np.array(e)) @ np.array(d) - long * sleeve + 1.2, -9) for e, d, long in ends]))
        weigh(bare, lambda q, p: {"Chest": np.ones(len(p))})
        worn.append(bare)
    for o in (under, shins, *clear, *([] if sleeve < 0.9 else [bare])):
        bpy.data.objects.remove(o)
    head, skull = face(**look)
    head += hat(skull) if hat else [] if vest else scrubbed(skull) if doctor else cap(skull) + beard(skull)
    assemble(name, [*fixed(worn), *feet, *head, *up_top, *held], shape, [(put(p) if y else V(*p), r, much) for p, y, r, much in spilt] + (marks(put) if marks else []), stand, real=True)


ALL = {
    "sailor": lambda: crew("Sailor", Shape(legs=1.0, torso=1.0, wide=1.02, lean=13, turn=30, nod=5, tilt=13), 0.3, "peacoat", 31.5, carbine, None, dict(wide=1.02, old=0.6, hair="beard", seed=14), (1.0, 1)),
    "deckhand": lambda: crew("Deckhand", Shape(legs=0.98, torso=1.03, hips=1.05, wide=1.12, lean=9, turn=12, nod=8, tilt=-4), 0.9, "oilskin", 32.5, pump, ((6.6, 44.8, 7.0), (-0.16, 0.05, 1)), dict(wide=1.12, old=0.7, seed=23), (0.6, 4)),
    "stoker": lambda: crew("Stoker", Shape(legs=0.97, torso=1.03, hips=1.05, wide=1.16, lean=5, turn=18, nod=4, tilt=-4), 0.7, "livery", 31, shovel, ((6.6, 43.0, 5.0), (-0.3, 0.2, 1)), dict(wide=1.14, old=0.55, hair="beard", seed=61), (0.6, 3)),
    "medic": lambda: crew("Medic", Shape(legs=1.04, torso=1.02, wide=0.96, lean=10, turn=16, nod=9, tilt=-7), 0.1, "whitecoat", 27, syringe, ((6.0, 45.6, 6.6), (-0.14, 0.03, 1)), dict(wide=0.94, old=0.9, hair="hair_grey", seed=31), (0.75, 2),
                          [((1, 47, 7), True, 5.5, 2.3), ((-5, 43, 6), True, 4.0, 2.0), ((3, 32, 8), False, 5.5, 1.9), ((-7, 29, 5), False, 4.0, 1.7), ((6, 52, 4), True, 3.0, 1.6), ((0, 34, -8), False, 4.0, 1.4)]),
}
