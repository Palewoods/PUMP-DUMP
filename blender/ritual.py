"""The clearing in the woods: the staff who came for the ceremony, the man who runs it, what they brought with them, and
the knife as it was when you woke up."""
import zombie as body
from characters import Shape, assemble, bind, fixed, in_gun, neckwear, reach, smooth
from flesh import *
from glyphs import *
from props import finish, front
from remains import blob
from weapons import blade_parts
from weapons import finish as finish_held
from zombie import bump_, creased, ease, on_arms, on_legs, on_trunk, ragged, ring_, slack, upright, weigh

LO, HI = (-11, 38, -9), (11, 64, 10)


def face(wide=1.0, old=0.5, hair="hair_dark", seed=4, her=False):
    """A living head of real proportions, 9 long. `old`: how far it has sunk and creased. `her`: a smaller jaw and nose, less brow, more mouth."""
    h = Lump().add(egg((0, 66.0, -0.7), (3.1, 3.25, 3.8))).add(egg((0, 66.2, 1.0), (2.7, 2.0, 2.25)), 0.8).add(egg((0, 64.2, 1.0), (2.72 * wide, 2.1, 2.15)), 0.8).add(egg((0, 62.4, 1.3), (2.2 * wide, 2.5, 2.05)), 0.9)
    h.add(cone((0.45, 65.3, 3.05), (1.95, 65.55, 2.3), 0.2 if her else 0.36, 0.2 if her else 0.32), 0.5, True)
    h.add(egg((1.75, 63.3, 2.0), (0.95 * wide, 0.8, 0.9)), 0.8, True).add(cone((2.05 * wide, 61.5, -0.2), (0.55 if her else 0.75, 60.35 if her else 60.2, 2.7 if not her else 2.5), 0.4 if her else 0.55, 0.45 if her else 0.65), 1.0, True)
    h.add(egg((0, 60.35, 2.9), (0.95 * wide, 0.7, 0.65)), 0.6).add(egg((0, 61.8, 2.7), (1.4, 1.15, 0.85)), 0.7)
    h.cut(egg((2.9 * wide, 62.0, 1.9), (0.5, 1.0, 0.9)), 1.0 + 0.6 * old, True)
    h.add(cone((0, 65.2, 3.1), (0, 63.4, 3.75 if her else 4.0), 0.22 if her else 0.27, 0.26 if her else 0.38), 0.6).add(egg((0, 63.05, 3.8 if her else 4.05), (0.34, 0.34, 0.4) if her else (0.46, 0.42, 0.46)), 0.3).add(egg((0.46, 62.85, 3.65), (0.34, 0.3, 0.42)), 0.2, True)
    h.cut(egg((0.27, 62.55, 3.85), (0.16, 0.16, 0.24)), 0.08, True)
    h.cut(egg((1.3, 64.45, 3.25), (0.85, 0.6, 0.8)), 0.45, True)
    h.add(egg((1.28, 64.5, 2.25), 0.66), 0.15, True).cut(egg((1.3, 64.45, 2.95), (0.52, 0.2, 0.7)), 0.05, True).cut(egg((1.28, 64.5, 2.25), 0.48), 0.02, True)
    h.cut(cone((0.95, 62.9, 3.4), (1.5, 61.5, 2.85), 0.05 + 0.05 * old), 0.35, True)
    h.add(cone((0.95, 61.62, 3.05), (0, 61.95, 3.55 if her else 3.5), 0.15, 0.26 if her else 0.2), 0.2, True).add(cone((0.95, 61.55, 3.05), (0, 61.25, 3.5 if her else 3.45), 0.15, 0.33 if her else 0.25), 0.2, True)
    h.cut(cone((-1.0, 61.58, 3.45), (1.0, 61.58, 3.45), 0.05), 0.08)
    h.add(egg((3.1, 64.1, -0.6), (0.3, 1.15, 0.7), rz(-8) @ ry(-22)), 0.2, True).cut(egg((3.4, 64.2, -0.35), (0.22, 0.65, 0.36), ry(-22)), 0.12, True)
    h.add(cone((0, 55.0, -0.9), (0, 62.2, -1.2), 2.4, 2.25), 0.7).add(cone((2.0, 62.6, -1.3), (0.55, 56.6, 1.1), 0.45, 0.36), 0.8, True)
    skin = h.mesh((-4, 55.2, -5), (4, 69.8, 5.4), 0.085, "living", rough=0.035, seed=seed)
    paint(skin, "red" if her else "lip", lambda c: abs(c.x) < 0.95 and c.z > 2.9 and 61.58 - 0.36 * (1 - 0.7 * abs(c.x)) < c.y < 61.58 + 0.38 * (1 - 0.8 * abs(c.x)))
    thin(skin, 8000)
    skin.data.attributes.new("detail", "FLOAT", "POINT").data.foreach_set("value", [2.2] * len(skin.data.vertices))
    parts = [skin]
    for s in (-1, 1):
        eye = V(s * 1.28, 64.5, 2.25)
        parts += [blob(eye, 0.49, "eyewhite", 14), blob(eye + V(0, -0.04, 0.36), (0.22, 0.22, 0.16), "iris", 12), blob(eye + V(0, -0.04, 0.46), (0.1, 0.1, 0.08), "black", 8)]
        rng = random.Random(seed + s)
        for k in range(9):  # brows, hair by hair
            x = lerp(0.5, 2.2, k / 8)
            at = V(s * x, 65.45 + 0.22 * math.sin(k / 8 * 2.4), 3.42 - 0.17 * x * x)
            parts.append(panel(tube([at, at + V(s * 0.3, 0.1 + rng.uniform(-0.05, 0.1), 0.02), at + V(s * 0.55, 0.05, -0.12)], [(0.05, 0.05), (0.05, 0.05), (0.02, 0.03)] if her else [(0.09, 0.1), (0.08, 0.1), (0.02, 0.03)], hair, exact=5), 80))
    return bind(parts, "Head"), h


def combed(skull, mat):
    """Grey hair, parted at the side and flat to his head, by a barber who comes to him."""
    cap = Lump().add(lambda p: skull(p) - 0.03)
    o = cap.mesh((-4, 61, -5.4), (4, 71, 5.4), 0.13, mat)
    p = spots(o)
    way = p - np.array((0, 65, -0.6))
    comb = 0.07 * np.sin(p[:, 2] * 5 + 1.6 * np.sin(p[:, 0] * 1.2)) + 0.25 * ease(66.5, 69, p[:, 1]) - 0.16 * np.exp(-((p[:, 0] - 1.5) / 0.14) ** 2) * (p[:, 1] > 67)
    def line(p):
        """Gone back at the temples, down in front of the ears, round them and low on the neck."""
        low = np.interp(p[:, 2], (-3.5, -1.7, -1.3, -0.3, 0.25, 0.5, 1.6, 2.6, 3.2), (61.6, 62.2, 65.3, 65.4, 63.6, 64.4, 66.9, 67.8, 67.9))
        return p[:, 1] - low - 0.12 * np.sin(p[:, 0] * 9 + 2 * np.sin(p[:, 0] * 4)) - 0.1 * np.sin(p[:, 2] * 8)
    thick = 0.02 + 0.98 * ease(0, 1.3, line(p))  # it has to grow out of the skin, or it's a helmet
    put_back(o, p + way / np.linalg.norm(way, axis=1, keepdims=True) * ((comb + 0.24) * thick)[:, None])
    return bind([sewn(snip(o, line), 0.05, 3500)], "Head")


def trunk(belly):
    t = Lump().add(body.body_egg((0, 50.6, -0.5), (6.3, 7.9, 4.6))).add(body.body_egg((0, 42.5, 0.1 + 0.9 * belly), (5.9 + belly, 6.6, 4.1 + 1.4 * belly)), 2.5).add(body.body_egg((0, 37, -0.4), (6.4, 4.4, 4.6)), 2)
    for s in (-1, 1):
        t.add(body.body_cone((s * 1.2, 60, -1.3), (s * 6.6, 57.0, -0.9), 1.6, 1.1), 1).add(body.body_egg((s * 7.3, 55.7, -0.6), 2.1), 1.2)
    return t


def candle(at, tall, glow="glow_muzzle"):
    at = V(*at)
    parts = [panel(lathe(at, at + V(0, tall, 0), [(0, 0.55), (0.05, 0.72), (tall * 0.6, 0.68), (tall - 0.15, 0.74), (tall, 0.6), (tall - 0.2, 0.2)], "wax", exact=14), 50)]
    parts += [panel(tube([at + V(math.sin(a) * 0.7, tall - 0.1, math.cos(a) * 0.7), at + V(math.sin(a) * 0.76, tall - run * 0.6, math.cos(a) * 0.76), at + V(math.sin(a) * 0.76, tall - run, math.cos(a) * 0.76)], [0.14, 0.13, 0.2], "wax", exact=6), 80) for a, run in ((0.6, 1.6), (2.4, 2.7), (4.0, 1.1), (5.2, 2.0))]
    flame = [(0, 0.1), (0.3, 0.3), (0.7, 0.36), (1.2, 0.24), (1.9, 0.02)]
    return parts + [rod_(at + V(0, tall - 0.2, 0), at + V(0.05, tall + 0.4, 0)), panel(lathe(at + V(0, tall + 0.15, 0), at + V(0.12, tall + 2.05, 0), flame, glow, exact=8), 80)]


def rod_(a, b, r=0.05, mat="black"):
    return panel(tube([a, b], r, mat, exact=5), 80)


def around(at, s, name):
    """A living hand round something upright, thumb up."""
    c = V(*at)
    return Hand(c, (0, -1, 0), (s, 0, -0.35), (0, 0, 1), (0.72, 0.72), c + V(s * 1.9, -0.9, -5.2), c + V(s * 5, -5, -14), sweep=(205, 210, 212, 205), start=50, thumb=(-55, -140), thumb_rise=0.9, scale=0.94).build(name, sleeve=None, rotten=False, skin="living")


def clipboard(at, tilt=36):
    """Its paper towards whoever's holding it."""
    parts = [box((0, 0, 0), (9.4, 12.6, 0.24), "crate", edge=0.06), box((0, -0.5, 0.2), (8.5, 11.0, 0.12), "sheet", rot=rz(1.5), edge=0), box((0, 5.6, 0.35), (3.6, 1.2, 0.5), "steel", edge=0.12)]
    return [moved(moved(moved(o, rot=ry(180)), rot=rx(tilt)), by=V(*at)) for o in parts]


def person(name, shape, belly, wear, holds, look, stand, cloth="suit", hat=None):
    """Somebody human. `wear`: a robe over their work clothes, or a suit, and `cloth` what that's made of. `holds`: what's in
    the left hand and the right. `hat`: made to fit a skull."""
    body.use(shape)
    put, arms, held, reaching, joints = shape.torso, {}, [], [], {}
    for s, what in zip((-1, 1), holds):
        shoulder = put((s * 7.3, 55.7, -0.6))
        if what == "knife":
            grip, along = V(8.6, 47.0, 15), V(-0.16, 0.34, 0.93).normalized()
            side, up = frame(along)
            turn_ = Matrix((side, up, along)).transposed()
            origin = grip - turn_ @ V(0, -1.95, -3.1)
            wrist, place_ = origin + turn_ @ V(2.0, -4.2, -8), in_gun(origin, along)
            elbow, back = reach(shoulder, wrist, 12, 10.5, (1, -1, -0.3)), lambda p: turn_.transposed() @ (V(*p) - origin)
            blade = blade_parts()
            for o in blade:  # theirs is clean
                for slot in o.material_slots:
                    plain = {"usedsteel": "steel", "usededge": "honed", "usediron": "darksteel"}.get(slot.material.name.split(".")[0])
                    if plain:
                        slot.material = material(plain)
            hand = Hand((0, -1.95, -3.1), (0, -0.05, -1), (1, 0.3, 0), (0, -1, 0), (0.55, 0.72), back(wrist), back(elbow), sweep=(235, 245, 245, 235), start=58, thumb=(-55, -165), thumb_rise=1.3, scale=0.94).build(name + str(s), sleeve=None, rotten=False, skin="living")
            held += [place_(o) for o in (*blade, *hand)]
        elif what == "candle":
            c = V(s * 8.8, 48.5, 13)
            wrist, elbow = c + V(s * 1.9, -0.9, -5.2), None
            held += [*candle(c - V(0, 2.4, 0), 6.5), *around(c, s, name + str(s))]
        elif isinstance(what, tuple):  # something on a stick
            c = V(s * 8.8, 48.5, 13)
            wrist, elbow = c + V(s * 1.9, -0.9, -5.2), None
            held += [*(moved(o, by=c) for o in what[0](-s)), *around(c, s, name + str(s))]
        elif what == "take":  # a rubber glove closed round something the size of a fist, on an arm with joints in it
            c = V(s * 7.5, 42, 19)
            wrist, side_ = c + V(-0.6, 4.6, -5.2), "R" if s > 0 else "L"
            elbow = reach(shoulder, wrist, 12, 10.5, (s, -1, -0.3))
            hand = Hand(c, (-1, 0, -0.1), (0, 0.9, -0.5), (0, -0.2, 1), (1.55, 1.5), wrist, elbow, sweep=(150, 158, 158, 150), start=40, thumb=(-48, -118), thumb_rise=1.2, scale=1.0, spread=0.03)
            way = np.array((elbow - wrist).normalized())
            for o in hand.build(name + str(s), sleeve=None, rotten=False, skin="glove"):
                thin(o, 3600)
                reaching.append(weigh(o, lambda q, p: (lambda arm: {"Fore" + side_: arm, "Hand" + side_: 1 - arm})(ease(-1.6, 1.6, (p - np.array(wrist)) @ way))))
            joints.update({"Arm" + side_: ("Chest", shoulder, elbow), "Fore" + side_: ("Arm" + side_, elbow, wrist), "Hand" + side_: ("Fore" + side_, wrist, c)})
        elif what == "board":
            c = V(s * 4.3, 46.0, 11.4)
            wrist, elbow = c + V(s * 2.4, -1.8, -4.6), None
            held += clipboard(c + V(-s * 4.6, 1, 0))
            held += Hand(c, (0, -1, 0.35), (s, 0, -0.2), (0, 0.35, 1), (0.85, 0.42), wrist, wrist + V(s * 3, -4, -10), sweep=(178, 182, 182, 176), start=48, thumb=(-50, -128), thumb_rise=0.9, scale=0.94).build(name + str(s), sleeve=None, rotten=False, skin="living")
        else:
            wrist, elbow = put((s * 10.4, 34.0, 1.4)), put((s * 9.4, 44.5, -1.4))
            if callable(what):
                held += [moved(o, by=wrist - V(s * 0.9, 5.6, -0.3)) for o in what()]
            held += slack(s, wrist, name + str(s), rotten=False, skin="living")
        arms[s] = shoulder, elbow or reach(shoulder, wrist, 12, 10.5, (s, -1.3, -0.3)), wrist
    for o in held:
        thin(o, 3600)
    held = bind(fixed(held), "Chest") + fixed(reaching)

    robed, chest = wear == "robe", trunk(belly)
    under = chest.mesh(LO, HI, 0.34, "living", grow=0.3)
    limbs, sleeves = Lump(), Lump()
    for shoulder, elbow, wrist in arms.values():
        limbs.add(cone(shoulder, elbow, 1.8, 1.5), 0.4).add(cone(elbow, wrist, 1.5, 1.05), 0.4)
        sleeves.add(cone(shoulder, elbow, 2.2 if robed else 1.95, 2.2 if robed else 1.75), 0.5).add(cone(elbow, elbow.lerp(wrist, 1.05), 2.1 if robed else 1.7, 3.6 if robed else 1.35), 0.6)
    bare = limbs.mesh((-21, 30, -14), (21, 64, 28), 0.4, "living")
    cloth = "robe" if robed else cloth
    top = Lump().add(lambda p: chest(p) - (0.6 if robed else 0.45)).add(sleeves, 0.6).mesh((-22, 29, -16), (22, 64, 30), 0.38, cloth, grow=0.6)
    gap = lambda y: -1 if robed else -0.05 + 2.6 * ease(46.5, 55, y)

    def cut_top(p):
        q = upright(p)
        opened = np.where(q[:, 2] > 0.5, np.abs(q[:, 0] - 0.2) - gap(q[:, 1]), 9)
        neck = np.where(q[:, 1] > 56.5, np.hypot(q[:, 0], q[:, 2] + 0.9) - (3.2 if robed else 4.7), 9)
        f, near = np.minimum(opened, neck), np.full(len(p), 9.0)
        for shoulder, elbow, wrist in arms.values():
            d = np.array(wrist - elbow)
            long, d = np.linalg.norm(d), d / np.linalg.norm(d)
            t = (p - np.array(elbow)) @ d
            off = np.linalg.norm(p - np.array(elbow) - t[:, None] * d, axis=1)
            mine = (off < 4.6) & (t > 1.5) & (np.abs(q[:, 0]) > 6.6 if robed or t.size == 0 else np.abs(q[:, 0]) > 7.0)
            near = np.where(mine, np.minimum(near, long * (0.84 if robed else 0.93) - t), near)
        return np.where(near < 9, near, np.minimum(f, q[:, 1] - 40.3))
    drape(snip(top, cut_top), [under, bare], lambda p: (lambda q: np.maximum(ease(56, 57.5, q[:, 1]) * (np.abs(q[:, 0]) < 7), ease(42.3, 41, q[:, 1]) * (np.abs(q[:, 0]) < 7)))(upright(p)), 40, 0.04 if robed else 0.01, 3 if robed else 8)
    if robed:
        creased(top, arms)

    legs = Lump().add(egg(put((0, 37.5, -0.4)), (6.2, 4.5, 4.4)))
    for s in (-1, 1):
        legs.add(cone(put((s * 3.6, 35, 0)), put((s * 4.6, 20, 0.7)), 3.2, 2.2), 0.6).add(cone(put((s * 4.6, 20, 0.7)), put((s * 4.75, 3, -0.7)), 2.2, 2.0), 0.6)
    shins = legs.mesh((-11, 2, -7), (11, 43, 7), 0.4, "slacks")
    trousers = legs.mesh((-11, 1, -7), (11, 45, 7), 0.42, "slacks" if robed or cloth != "suit" else "suit", grow=0.42)
    waist = put((0, 41.2, 0)).y
    snip(trousers, lambda p: np.minimum(42 - p[:, 1], p[:, 1] - 2.6))
    drape(trousers, [shins], lambda p: ease(waist - 5, waist - 2, p[:, 1]), 36, 0.05, 3)
    feet = fixed([*body.boot(-1), *body.boot(1)])

    around_ = [math.tau * (0.5 + k / 118) for k in range(119)] if robed else [lerp(0.03, math.tau - 0.03, k / 118) for k in range(119)]
    low = (3.0, 10.5, 9.5 + belly, 9.5, -0.5) if robed else (31.5, 8.4, 6.9 + belly, 6.8, -0.5)
    high = (41.2, 6.6 + belly, 5.0 + 1.7 * belly, 5.0, -0.5) if robed else (43.0, 7.1 + belly, 5.6 + 1.7 * belly, 5.6, -0.5)
    rows = 47 if robed else 16
    skirt = sheet([[put(ring_(tuple(lerp(a, b, t) for a, b in zip(high, low)), a, 0.4 * t * math.sin(a * 11 + 2 * math.sin(3 * a)))) for a in around_] for t in (j / (rows - 1) for j in range(rows))], cloth)
    if robed:
        snip(skirt, lambda p: p[:, 1] - 3.4 - ragged(np.arctan2(p[:, 0], p[:, 2]) * 11, 71 + len(name), 1.0, 0.25))
    strides = Lump()  # it has to hang clear of a leg that's behind
    for s in (-1, 1):
        strides.add(cone(put((s * 4.4, 33, -0.6)), put((s * 4.6, 20, -0.4)), 3.1, 2.5)).add(cone(put((s * 4.6, 20, -0.4)), put((s * 4.9, 5, -5)), 2.5, 2.4))
    strides = strides.mesh((-9, 2, -10), (9, 38, 5), 0.5, "slacks")
    drape(skirt, [trousers, strides], lambda p: ease(waist - (0.8 if robed else 2.7), waist + 0.3, p[:, 1]), 60 if robed else 30, 0.03 if robed else 0.0, 1.5 if robed else 6)
    if robed:  # nobody sees them above the knee
        snip(trousers, lambda p: 19 - p[:, 1])

    worn, up_top = [top, skirt, trousers], []
    if robed:
        mantle = sheet([[put(ring_((lerp(59.0, 57.4, t), lerp(3.6, 13.5, t), lerp(3.4, 11.5, t), lerp(3.6, 12.5, t), -0.8), math.tau * (0.5 + k / 118))) for k in range(119)] for t in (j / 28 for j in range(29))], "robe_dark")
        drape(mantle, [top], lambda p: ease(5.2, 4.2, np.hypot(*upright(p)[:, (0, 2)].T)), 50, 0.02, 3, 0.16)
        weigh(sewn(mantle, 0.22, 5000), lambda q, p: {"Chest": np.ones(len(p))})
        girdle = lambda y, out, a: put(ring_((y + 0.3 * math.sin(a + 1), 6.75 + belly, 5.15 + 1.75 * belly, 5.15, -0.5), a, out))
        cord = [panel(tube([girdle(y, 0.35, math.tau * k / 60) for k in range(61)], [0.42 + 0.06 * math.sin(k * 2.1) for k in range(61)], "rope", exact=8), 70) for y in (41.0, 41.9)]
        knot = girdle(41.4, 0.9, 0.35)
        cord.append(blob(knot, (1.0, 0.9, 0.8), "rope", 12))
        for x, long in ((-0.5, 11), (0.6, 14)):
            line = [knot + V(x, -0.4, 0.3), knot + V(x * 2, -long * 0.4, 0.6), knot + V(x * 2.6, -long, 0.5)]
            line = [V(*q[1:]) for q in curve([(i, *q) for i, q in enumerate(line)], 0.12)]
            cord += [panel(tube(line, [0.33 + 0.05 * math.sin(k * 2.1) for k in range(len(line))], "rope", exact=8), 70), blob(line[-1], (0.55, 0.8, 0.55), "rope", 10)]
        for o in cord:
            weigh(o, lambda q, p: {"Hips": np.ones(len(p))})
        worn += [mantle, *cord]
        # A name badge, because it's a work event.
        card = [box((0, 0, 0), (3.4, 4.6, 0.14), "sheet", edge=0.05), box((0, 1.3, 0.09), (3.1, 1.1, 0.06), "red", edge=0)]
        at = laid([put((-1.6, 47.0, 9))], top, 0.45)[0]
        card = [moved(moved(o, rot=rx(shape.lean * 0.6)), by=at) for o in card]
        lines_ = [laid([put((lerp(s * 3.4, -1.6, t), lerp(57.4, 49.2, t), 8)) for t in (0, 0.25, 0.5, 0.75, 1)], top, 0.5) for s in (-1, 1)]
        card += [panel(tube(q, [(0.05, 0.22)] * 5, "paint_blue", exact=4), 60) for q in lines_]
        for o in card:
            weigh(o, lambda q, p: {"Chest": np.ones(len(p))})
        worn += card
        # The hood: up over the crown, falling to a point behind, its edge a hand's breadth out from the face.
        hood = Lump().add(egg((0, 65.4, -0.9), (4.5, 5.7, 5.3))).add(cone((0, 69.0, -3.5), (0, 67.0, -7.6), 2.6, 0.9), 2.5).add(egg((0, 58.6, -0.9), (5.6, 3.6, 5.0)), 2.5).add(egg((0, 65.0, 2.6), (3.9, 5.4, 3.4)), 1.5)
        hood = hood.mesh((-8, 54.5, -11), (8, 73.5, 8), 0.24, "robe")
        p = spots(hood)
        way = p - np.array((0, 64, -1))
        a = np.arctan2(p[:, 1] - 64, p[:, 2])
        put_back(hood, p + way / np.linalg.norm(way, axis=1, keepdims=True) * (0.16 * np.sin(p[:, 2] * 2.3 + 1.7 * np.sin(p[:, 1] * 0.5)) + 0.14 * np.sin(p[:, 1] * 1.6 + p[:, 0]) + 0.1 * np.sin(5 * a))[:, None])
        opening = lambda p: np.where(p[:, 2] > 0.8, np.maximum(np.hypot(p[:, 0] / 3.25, (p[:, 1] - 64.1) / 4.7) - 1, 1.4 - 0.55 * (p[:, 2] - 1.2)), 9)
        up_top = bind([sewn(snip(hood, lambda p: np.minimum(opening(p), p[:, 1] - 56.6)), 0.24, 5000)], "Head")
    else:
        shirt = chest.mesh(LO, HI, 0.34, "sheet", grow=0.18)
        snip(shirt, lambda p: (lambda q: np.minimum.reduce([q[:, 2] - 0.5, q[:, 1] - 40, 5.5 - np.abs(q[:, 0]), np.where(q[:, 1] > 57, np.hypot(q[:, 0], q[:, 2] + 0.9) - 2.5, 9)]))(upright(p)))
        lapels = []
        for s in (-1, 1):
            rows = []
            for j in range(18):
                y = lerp(47.5, 57.2, j / 17)
                w = (0.5 + 2.2 * smooth(47, 54, y)) * (1 if y < 54.6 else 0.7)
                rows.append([q + V(0, 0, h) for q, h in zip(laid([put((0.2 + s * (float(gap(np.array(y))) + w * u), y, 6.5 - 0.9 * u)) for u in (0, 0.35, 0.7, 1)], under, 1.3), (0, 0.16, 0.14, 0.04))])
            lapels.append(sewn(sheet(rows, cloth), 0.12, 400))
        tie = [(60.5, 0.4), (58.8, 0.42), (57.2, 0.45), (55.5, 0.5), (52, 0.8), (48.5, 1.05), (46, 1.1)]
        rows = [laid([put((0.2 + u * w, y, 8)) for u in (-1, -0.4, 0.4, 1)], shirt, lerp(0.4, 1.3, (y - 46) / 11)) for y, w in tie]
        knot = put((0.2, 57.4, 2.6))
        lapels += [sewn(sheet(rows, "wool"), 0.1, 300), panel(hull([knot + V(x * w, y, q) for x in (-1, 1) for w, y in ((0.66, 0.5), (0.4, -0.6)) for q in (-0.3, 0.45)], "wool"), 70)]
        collars = []
        for s in (-1, 1):
            rows = [[ring_((57.7 + u_, 2.75, 2.7 + 0.25 * f, 2.6, -0.8), s * lerp(0.25, math.pi, k / 14), o + (0.5 if k < 3 and f else 0)) - V(0, (0.6 if k < 3 else 0) * f, 0) for k in range(15)] for u_, o, f in ((0, 0.05, 0), (0.7, 0.1, 0), (1.2, 0.2, 0), (1.15, 0.42, 0), (0.5, 0.6, 1), (-0.2, 0.8, 1))]
            collars.append(sewn(sheet(rows, "sheet"), 0.07, 300))
        rows = [[ring_((57.6 + u_, 3.3, 3.0, 3.2, -0.8), lerp(0.75, math.tau - 0.75, k / 40), o) for k in range(41)] for u_, o in ((0, 0.5), (0.9, 0.3), (1.7, 0.35), (1.7, 0.7), (1.0, 1.0), (0.2, 1.6), (-0.6, 2.0))]
        collars.append(sewn(sheet(rows, cloth), 0.12, 700))
        up_top = bind(neckwear(collars), "Chest")
        for o in (shirt, *lapels):
            weigh(o, on_trunk)
        worn += [shirt, *lapels]

    def on_top(q, p):
        w = on_trunk(q)
        bends = {s: arm for s, arm in arms.items() if "Arm" + ("R" if s > 0 else "L") in joints}

        def near(these):
            out = np.full(len(p), 99.0)
            for shoulder, elbow, wrist in these.values():
                out = np.minimum(out, np.minimum(cone(shoulder, elbow, 0)(p), cone(elbow, wrist, 0)(p)))
            return out
        arm = ease(5.4, 3.8, near({s: a for s, a in arms.items() if s not in bends})) * (np.abs(q[:, 0]) > 6.5)
        w = {"Hips": w["Hips"] * (1 - arm), "Spine": w["Spine"] * (1 - arm), "Chest": w["Chest"] * (1 - arm) + arm}
        if not bends:
            return w
        bent = on_arms(p, bends, near(bends))
        left = 1 - sum(bent.values())
        return {**{k: v * left for k, v in w.items()}, **bent}

    def on_skirt(q, p):
        w = ease(38, 24, q[:, 1])
        l, f = ease(3, -3, q[:, 0]), ease(-3, 3, q[:, 2])
        return {"Hips": 1 - w, "TailFL": w * l * f, "TailFR": w * (1 - l) * f, "TailBL": w * l * (1 - f), "TailBR": w * (1 - l) * (1 - f)}

    def on_robe(q, p):
        """It goes where the knees push it, and stretches between them."""
        y, l = q[:, 1], ease(4.5, -4.5, q[:, 0])
        hip, knee = ease(27, 38, y), ease(15, 23, y)
        out = {"Hips": hip}
        for s, w in (("L", l), ("R", 1 - l)):
            out.update({"Thigh" + s: w * (1 - hip) * knee, "Shin" + s: w * (1 - hip) * (1 - knee)})
        return out
    weigh(sewn(top, 0.2, 9000), on_top)
    weigh(sewn(skirt, 0.2, 7500 if robed else 3000), on_robe if robed else on_skirt)
    weigh(sewn(trousers, 0.14, 3500), on_legs)
    for o in (under, bare, shins, strides):
        bpy.data.objects.remove(o)
    head, skull = face(**look)
    if not robed:
        head += combed(skull, look.get("hair", "hair_grey") if hat else "hair_grey") + (hat(skull) if hat else [])
    assemble(name, [*fixed(worn), *feet, *head, *up_top, *held], shape, [], stand, real=True, joints=joints)


def stuck():
    """The ritual knife in your chest, and your own hand on it: gripped the other way up from how you'd carry it."""
    fist = Hand((0, -1.95, -3.1), (0, 0.05, 1), (1, 0.15, 0), (0, 1, 0), (0.55, 0.7), (3.1, -6.1, -2.2), (13.5, -9.5, 9.5), sweep=(225, 232, 232, 226), start=56, thumb=(-55, -165), thumb_rise=1.2).build("fist")
    finish_held({"Blade": join(blade_parts(), "Blade"), "Fist": join(fist, "Fist")}, "Stuck", 2048, at=(9.5, -7, 13))


# ---- what they brought, and what was there already ----

def block(at, half, r=1.0):
    at, half = np.array(at, np.float32), np.array(half, np.float32) - r

    def shape(p):
        q = np.abs(p - at) - half
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    return shape


def hewn(shape, by, freq, seed):
    """Stone: the shape with lumps `by` high knocked off it."""
    return lambda p: shape(p) + by * (2 * fbm(p.astype(float), freq, seed, 3) - 1) + 0.25 * by * (2 * fbm(p.astype(float), freq * 5, seed + 1, 2) - 1)


def altar():
    """Older than the company. 34 high, 88 long."""
    top = Lump().add(hewn(block((0, 29, 0), (20, 5.2, 44), 1.5), 1.6, 0.09, 1)).add(hewn(block((0, 12, 25), (14, 14, 9), 2), 2, 0.09, 2), 1).add(hewn(block((0, 12, -25), (14, 14, 9), 2), 2, 0.09, 3), 1)
    for s in (-1, 1):  # a gutter down each side, and where they meet
        top.cut(cone((s * 15.5, 35.2, -40), (s * 15.5, 34.6, 40), 1.3), 0.5)
    top.cut(cone((-15.5, 34.6, 40), (15.5, 34.6, 40), 1.3), 0.5).cut(cone((0, 34.4, 40), (0, 33, 47), 1.5), 0.5)
    parts = [top.mesh((-24, -2, -48), (24, 38, 48), 0.7, "altarstone", 7000)]
    parts += [blob((x, 33.95 if rx_ > 2 else 33.5, z), (rx_, 0.4, rz_), "gore", 14) for x, z, rx_, rz_ in ((-15.5, -8, 1.0, 9), (-15.5, 12, 0.9, 14), (0, 41, 1.0, 5), (-10, -4, 4.5, 6))]
    for x, z, tall in ((-13, -38, 5), (-9, -41, 7.5), (14, -39, 6), (-15, 34, 4), (13, 37, 6.5)):
        parts += candle((x, 33.5, z), tall, "glow_lamp")
    finish(parts, "Altar", 1024, 1.2, 14, (0.9, 0.7, 1), [], 1.4)


def stone(name, half, seed, tris=1600):
    rng = np.random.default_rng(seed)
    k = np.arange(24) + 0.5
    turn, y = k * 2.399963, 1 - k / 12
    way = np.stack((np.cos(turn) * np.sqrt(1 - y * y), y, np.sin(turn) * np.sqrt(1 - y * y)), 1) + rng.normal(0, 0.2, (24, 3))
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    far = rng.uniform(0.72, 1.0, 24) * np.linalg.norm(way * np.array(half), axis=1)
    # Split along its own planes, then weathered.
    split = lambda p: (((p - np.array((0, half[1] * 0.75, 0))) @ way.T) - far).max(1)
    lump = Lump().add(hewn(split, half[0] * 0.07, 3.2 / half[0], seed))
    finish([lump.mesh([-1.5 * half[0], -6, -1.5 * half[2]], [1.5 * half[0], half[1] * 2.2, 1.5 * half[2]], half[0] / 26, "stone", tris)], name, 512, 1.6, 26, (0.7, 0.4, 1), [], 2.2)


def torch():
    """A garden torch on a cane, 84 to the flame."""
    parts = [panel(lathe((0, -4, 0), (0, 74, 0), [(0, 1.0)] + [(y + d, r) for y in range(14, 74, 13) for d, r in ((-0.7, 1.05), (0, 1.3), (0.7, 1.05))] + [(78, 1.0)], "cane", exact=8), 40)]
    parts += [panel(lathe((0, 72, 0), (0, 84, 0), [(0, 1.0), (1, 2.2), (9, 4.1), (11, 4.2), (11, 3.6), (9.5, 3.4)], "cane", exact=12), 40)]
    parts += [panel(tube([(math.cos(a) * r, 73 + y, math.sin(a) * r) for r, y in ((2.3, 1.2), (3.4, 5), (4.3, 9.6))], 0.3, "cane", exact=5), 60) for a in (math.tau * k / 9 for k in range(9))]
    parts += [disc_((0, 81, 0), (0, 83.4, 0), 3.1, "darksteel")]
    for lean, tall, r in ((0.8, 10, 2.5), (-1.4, 7, 1.6), (0.2, 5.5, 2.1)):
        parts.append(panel(lathe((lean * 0.4, 83, lean * 0.3), (lean, 83 + tall, -lean * 0.4), [(0, r * 0.6), (tall * 0.2, r), (tall * 0.5, r * 0.75), (tall * 0.8, r * 0.3), (tall, 0.05)], "glow_lamp", exact=9), 80))
    finish(parts, "Torch", 256, 0.4, 5, (0.7, 0.3, 1), [], 0.7)


def disc_(a, b, r, mat):
    long = (V(*b) - V(*a)).length
    return panel(lathe(a, b, [(0, r), (long, r)], mat, exact=14), 40)


def chair():
    """A folding one, from a stack of two hundred. The sitter faces +z."""
    pipe = lambda *pts: panel(tube([V(*p) for p in pts], 0.55, "steel", exact=7), 60)
    parts = [pipe((s * 8, 0, 9), (s * 8, 17, -3), (s * 8, 33, -10), (s * 6.5, 34.4, -10.6)) for s in (-1, 1)] + [pipe((s * 7, 0, -9), (s * 7, 17, 6)) for s in (-1, 1)]
    parts += [pipe((-8, 5, 5.4), (8, 5, 5.4)), pipe((-7, 4, -5), (7, 4, -5)), pipe((-6.5, 34.4, -10.6), (6.5, 34.4, -10.6))]
    seat = [[V(x, 17.4 - 0.9 * math.cos(x / 8 * 1.4) + 0.5 * (z > 7), z) for x in (-7.6, -4, 0, 4, 7.6)] for z in (-7, -2, 3, 7.6)]
    rest = [[V(x, y, -6.5 - (y - 24) * 0.45 - 0.7 * math.cos(x / 8 * 1.4)) for x in (-7.8, -4, 0, 4, 7.8)] for y in (24, 28, 32)]
    for rows in (seat, rest):
        parts.append(sewn(sheet(rows, "darksteel"), 0.5, 200))
    finish(parts, "Chair", 256, 0.4, 4, (0.8, 0.4, 1), [], 0.6)


def buffet():
    """Refreshments: a trestle table 96 long under a paper cloth, with the tea urn, cups, and what's left of the biscuits."""
    rng = random.Random(6)
    cloth = [[V(lerp(-50, 50, i / 40), y, side * (15.6 + 1.1 * math.sin(i * 1.3 + side) * (30 - y) / 22)) for i in range(41)] for side in (1, -1) for y in ((9, 16, 23, 30) if side > 0 else (30, 23, 16, 9))]
    parts = [sewn(sheet(cloth, "sheet"), 0.3, 900), box((0, 29.4, 0), (98, 1.2, 30), "crate", edge=0.2)]
    parts += [bar_((s * 40, 0, z * 13), (s * 40, 29, z * 9)) for s in (-1, 1) for z in (-1, 1)]
    parts += [panel(lathe((-32, 30.4, -3), (-32, 52, -3), [(0, 5.5), (0.6, 6.4), (2, 6.4), (2.5, 5.7), (15, 5.7), (16, 6.2), (17, 6), (19, 3), (19.5, 0.9), (21, 1.2), (21.6, 0.4)], "chrome", exact=22), 40), box((-32, 34, 3.6), (1.4, 1.4, 3), "darksteel", edge=0.2), box((-32, 35.6, 4.6), (0.7, 2.4, 0.7), "black", edge=0.1)]
    for k in range(17):
        x, z = -20 + (k % 6) * 4.4 + rng.uniform(-0.5, 0.5), -8 + (k // 6) * 5 + rng.uniform(-0.5, 0.5)
        parts.append(panel(lathe((x, 30.4, z), (x, 34, z), [(0, 1.0), (0.1, 1.15), (3.5, 1.5), (3.6, 1.35), (1, 1.0)], "trim", exact=9), 50))
    parts += [disc_((18, 30.4, 1), (18, 31, 1), 6.4, "trim")] + [disc_((18 + rng.uniform(-4, 4), 31 + 0.4 * k, 1 + rng.uniform(-4, 4)), (18 + rng.uniform(-0.2, 0.2), 31.5 + 0.4 * k, 1), 1.5, "crate") for k in range(2)]
    parts += [box((36, 30.7, 2), (13, 0.5, 17), "crate", rot=ry(12), edge=0.1), box((36, 31.1, 2), (11.5, 0.3, 15), "sheet", rot=ry(12), edge=0), rod_((41, 31.6, -3), (45, 31.6, 4), 0.3, "paint_blue")]
    finish(parts, "Buffet", 512, 0.4, 5, (0.4, 0.5, 1), [], 0.8)


def bar_(a, b):
    return panel(tube([V(*a), V(*b)], 1.0, "crate", exact=4), 40)


def agenda():
    """The order of service, on an easel."""
    parts = [bar_((s * 17, 0, 8), (s * 13, 74, -3)) for s in (-1, 1)] + [bar_((0, 0, -18), (0, 70, -4))] + [box((0, 27, 5), (38, 2.4, 5), "crate", edge=0.3), moved(box((0, 0, 0), (40, 46, 1.2), "paint_ward", edge=0.3), rot=rx(-8), by=(0, 51, 3))]
    parts.append(moved(box((0, 0, 0.9), (36, 42, 0.8), "sheet", edge=0.1), rot=rx(-8), by=(0, 51, 3)))
    said = lines(text("MORROW FREIGHT", 15), text("40TH ANNUAL RAISING", 11), text("9:00  PRAYERS", 11), text("9:15  SACRIFICE", 11), text("9:30  COFFEE", 11), text("PLEASE STACK YOUR CHAIR", 8), gap=0.55)
    finish(parts, "Agenda", 512, 0.4, 5, (0.3, 0.3, 1), [front(said, (0, 51, 5), 33, (0.03, 0.03, 0.035), worn=0)], 0.7)


def log():
    """A big pine that came down years ago, along x: 520 long, 27 thick, its limbs snapped off."""
    rng, rings = random.Random(9), []
    for x in (-262, -258, -200, -130, -60, 0, 60, 130, 200, 256, 262):
        r = 27 - 0.018 * (x + 260) - 3 * (abs(x) > 259)
        rings.append([V(x + (rng.uniform(-7, 7) if abs(x) > 250 else 0), 25 + math.cos(a) * r * (1 + 0.05 * math.sin(6 * a)), math.sin(a) * r * (1 + 0.05 * math.sin(6 * a)) + 3 * math.sin(x / 90)) for a in (math.tau * k / 22 for k in range(22))])
    parts = [panel(loft(rings, "bark", 0), 60)]
    for _ in range(13):
        x, a, long = rng.uniform(-220, 240), rng.uniform(-1.3, 1.3), rng.uniform(8, 34)
        out = V(rng.uniform(0.1, 0.6), math.cos(a), math.sin(a)).normalized()
        at = V(x, 25, 3 * math.sin(x / 90))
        parts.append(panel(tube([at + out * 18, at + out * (25 + long * 0.5), at + out * (25 + long)], [3.2, 2.1, 1.0], "bark", exact=6), 60))
    finish(parts, "Log", 1024, 1.4, 20, (0.4, 0.4, 1), [], 2.4)


def jars():
    """Candles in jam jars, left in the grass."""
    parts = []
    for x, z, tall in ((0, 0, 3), (7, 3, 2.2), (-6, 5, 2.6), (2, -7, 1.6)):
        parts += [panel(lathe((x, 0, z), (x, 6.4, z), [(0, 2.0), (0.2, 2.35), (4.6, 2.4), (5.4, 1.95), (6.4, 2.0), (6.4, 1.8), (5.4, 1.75), (0.4, 1.9)], "glow_window", exact=12), 40), disc_((x, 0, z), (x, 0.5, z), 2.5, "darksteel"), panel(lathe((x, 5.3, z), (x, 6.6, z), [(0, 2.05), (0.3, 2.2), (1.0, 2.2), (1.3, 2.05), (1.0, 1.8)], "steel", exact=12), 40)] + candle((x, 4.4, z), 1.4, "glow_lamp")
    finish(parts, "Jars", 256, 0.3, 3, (0.7, 0.6, 1), [], 0.4)


ALL = {
    "devout_a": lambda: person("DevoutA", Shape(legs=1.02, torso=1.0, wide=0.98, lean=15, turn=14, nod=9, tilt=4), 0.0, "robe", ("candle", "knife"), dict(wide=0.94, old=0.8, seed=4), (0.8, 2)),
    "devout_b": lambda: person("DevoutB", Shape(legs=0.94, torso=0.98, hips=1.06, wide=1.04, lean=6, turn=-4, nod=6, tilt=-5), 1.15, "robe", ("board", "candle"), dict(wide=1.14, old=0.3, seed=7), (0.4, 4)),
    "morrow": lambda: person("Morrow", Shape(legs=1.03, torso=1.02, wide=1.0, lean=3, turn=0, nod=14, tilt=3), 0.25, "suit", ("board", ""), dict(wide=0.98, old=1.0, hair="hair_grey", seed=9), (0.15, 0)),
    "stuck": stuck, "altar": altar, "boulder": lambda: stone("Boulder", (46, 34, 40), 5), "menhir": lambda: stone("Menhir", (22, 62, 16), 8), "torch": torch, "chair": chair, "buffet": buffet, "agenda": agenda, "log": log, "jars": jars,
}
