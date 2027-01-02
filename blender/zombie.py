"""The player, seen in third person: a gunslinger seven days dead. The same skin, hands, forearm wound and shotgun as the
ones held up to the camera, in a long coat, a tie and a fedora, with a hole in his chest where the heart he's holding was.

He is sculpted life-size (71 tall, a head 9 long) and his clothes are cut out and dropped on him, not drawn. Everything
is in the pose he stands in; only the head, hat and collar are made upright and then bent into place.
"""
from characters import BONES, Shape, assemble, bind, fixed, in_gun, neckwear, reach, smooth
from flesh import *
from remains import blob
from weapons import shotgun

SHAPE = Shape(legs=1.05, torso=1.02, lean=11, turn=10, nod=7, tilt=-5)
HOLE = (-2.3, 50.4, 3.5)
put = SHAPE.torso


def use(shape):
    """Whose body the rest of these work on, from now."""
    global SHAPE, put
    SHAPE, put = shape, shape.torso


def turned_at(y):
    return rx(SHAPE.lean * smooth(40, 57, y)) @ ry(SHAPE.turn * smooth(40, 52, y))


def upright(p):
    """Where points on the stooped body would be if he stood up straight."""
    ys = 40 + 0.4 * np.arange(81)
    back = np.array([turned_at(y).transposed() for y in ys])
    local = np.einsum("kij,nkj->nki", back, p[:, None] - np.array(SHAPE.spine)[None])
    k = np.abs(local[..., 1]).argmin(1)
    q = local[np.arange(len(p)), k]
    q[:, 1] += ys[k]
    low = p[:, 1] < SHAPE.spine[0].y
    flat = p[low] / (1, SHAPE.legs, 1)
    t = np.clip((flat[:, 1] - 22) / 18, 0, 1)
    flat[:, 2] += 0.09 * SHAPE.lean * t * t * (3 - 2 * t)
    q[low] = flat
    return q


def body_cone(a, b, r0, r1=None):
    return cone(put(a), put(b), r0, r1)


def body_egg(at, r):
    return egg(put(at), r, turned_at(at[1]))


def torso():
    """Starved, narrow, and hollow under the ribs."""
    t = Lump().add(body_egg((0, 50.6, -0.7), (5.7, 7.8, 4.1))).add(body_egg((0, 42, -0.4), (5.3, 6.5, 3.4)), 2.5).add(body_egg((0, 37, -0.5), (6.2, 4.2, 4.2)), 2)
    for s in (-1, 1):
        t.add(body_egg((s * 3.0, 53.6, 1.7), (3.1, 2.3, 1.3)), 1.5)
        t.add(body_cone((s * 0.7, 56.8, 1.2), (s * 6.4, 57.4, -0.5), 0.34, 0.32), 0.9)
        t.add(body_cone((s * 1.2, 60, -1.5), (s * 6.4, 57.0, -1.0), 1.3, 0.8), 0.9)
        t.add(body_egg((s * 7.2, 55.7, -0.6), 1.75), 1.2)
        for k in range(4):  # ribs, showing through at the sides
            t.add(body_cone((s * 5.2, 50.2 - k * 1.7, 1.4), (s * 2.6, 48.8 - k * 1.7, 3.2), 0.3), 0.7)
    t.cut(body_egg((0, 44.4, 4.9), (3.6, 3.0, 2.0)), 1.6)
    return t


def head():
    """A real head's proportions, wasted: deep sockets, no fat in the cheeks, half a nose, and lips rotted back off his
    teeth on one side."""
    h = Lump().add(egg((0, 66.0, -0.7), (3.0, 3.2, 3.75))).add(egg((0, 66.2, 1.0), (2.6, 2.0, 2.25)), 0.8).add(egg((0, 64.4, 0.9), (2.6, 1.8, 2.05)), 0.8).add(egg((0, 62.6, 1.4), (1.95, 2.4, 1.95)), 0.9)
    h.add(cone((0.4, 65.25, 3.0), (1.95, 65.5, 2.2), 0.42, 0.36), 0.5, True)
    h.add(cone((1.6, 63.45, 2.45), (2.5, 63.75, 1.1), 0.46, 0.38), 0.9, True).add(cone((2.5, 63.75, 1.1), (2.85, 64.0, -0.4), 0.34, 0.26), 0.7, True)
    h.add(egg((1.7, 62.7, 0.2), (0.65, 1.5, 1.1)), 0.9, True).add(cone((2.0, 61.6, -0.2), (0.65, 60.25, 2.75), 0.45, 0.55), 0.9, True)
    h.add(egg((0, 60.3, 2.95), (0.85, 0.6, 0.6)), 0.6).add(egg((0, 61.7, 2.8), (1.3, 1.0, 0.8)), 0.7)
    h.cut(egg((2.75, 62.15, 1.75), (0.6, 1.0, 0.95)), 1.0, True).cut(egg((3.25, 65.6, 1.6), (0.55, 1.0, 1.1)), 0.9, True)
    # The nose, bent, with the left side of it gone.
    h.add(cone((0, 65.1, 3.05), (0.12, 63.4, 3.85), 0.26, 0.36), 0.6).add(egg((0.14, 63.05, 3.95), (0.42, 0.38, 0.42)), 0.3).add(egg((0.5, 62.9, 3.6), (0.33, 0.28, 0.42)), 0.2).add(egg((-0.4, 62.95, 3.5), (0.28, 0.28, 0.38)), 0.2)
    h.cut(egg((-0.46, 63.0, 3.95), (0.32, 0.46, 0.4)), 0.1).cut(egg((0.4, 62.65, 3.75), (0.15, 0.18, 0.24)), 0.08)
    # Sockets, then heavy lids over the eyes with a slit between, and loose skin under them.
    h.cut(egg((1.3, 64.45, 3.15), (0.92, 0.7, 0.95)), 0.4, True)
    h.add(cone((0.75, 63.95, 2.75), (1.95, 64.0, 2.35), 0.14, 0.12), 0.35, True)
    h.add(egg((1.28, 64.5, 2.15), 0.62), 0.15, True).cut(egg((1.3, 64.4, 2.75), (0.46, 0.13, 0.7), rz(5)), 0.05).cut(egg((-1.3, 64.38, 2.75), (0.46, 0.1, 0.7), rz(-8)), 0.05).cut(egg((1.28, 64.5, 2.15), 0.46), 0.02, True)
    # Creases: between the brows, across the forehead, round the mouth.
    h.cut(cone((0.2, 65.9, 3.45), (0.26, 65.3, 3.5), 0.05), 0.25, True)
    for y in (66.1, 66.5):
        h.cut(cone((-1.4, y + 0.1, 3.05), (0, y - 0.05, 3.4), 0.04), 0.2, True)
    h.cut(cone((0.85, 62.9, 3.4), (1.5, 61.4, 2.75), 0.08), 0.35, True).cut(cone((1.7, 63.0, 2.6), (1.95, 61.6, 2.2), 0.06), 0.3, True)
    # A mouth that doesn't close, torn open at his right.
    h.add(cone((-1.0, 61.66, 3.0), (0, 61.98, 3.5), 0.14, 0.21), 0.25).add(cone((0, 61.98, 3.5), (0.9, 61.95, 3.05), 0.21, 0.1), 0.2)
    h.add(cone((-1.0, 61.5, 3.0), (0, 61.12, 3.4), 0.14, 0.22), 0.3).add(cone((0, 61.12, 3.4), (1.0, 61.05, 2.95), 0.22, 0.1), 0.25)
    h.cut(cone((-0.9, 61.57, 3.3), (0.2, 61.55, 3.75), 0.08, 0.2), 0.08).cut(egg((0.85, 61.5, 3.3), (0.95, 0.42, 0.7), rz(-6) @ ry(24)), 0.1).cut(egg((0.1, 61.52, 2.4), (0.95, 0.55, 0.95)), 0.05)
    h.cut(cone((-1.75, 63.75, 2.6), (-2.5, 62.9, 1.75), 0.1, 0.2), 0.05)  # laid open to the bone
    for s in (-1, 1):
        h.add(egg((s * 3.1, 64.1, -0.6), (0.28, 1.1, 0.68), rz(s * -8) @ ry(s * -22)), 0.2).cut(egg((s * 3.38, 64.2, -0.35), (0.22, 0.65, 0.36), ry(s * -22)), 0.12)
    h.cut(egg((3.6, 65.1, -0.9), (0.6, 0.45, 0.6)), 0.08)  # a bite out of one ear
    h.add(cone((0, 55.0, -0.9), (0, 62.2, -1.2), 2.05, 1.9), 0.6).add(cone((2.0, 62.6, -1.3), (0.55, 56.6, 0.95), 0.4, 0.34), 0.7, True).add(egg((0, 59.0, 0.85), (0.42, 0.6, 0.5)), 0.6)
    skin = h.mesh((-4, 55.2, -5), (4, 69.8, 5.2), 0.08, "rotskin", rough=0.07, seed=4)
    cut_open = cone((-1.75, 63.75, 2.55), (-2.5, 62.9, 1.7), 0.1, 0.2)
    paint(skin, "gore", lambda c: (-0.8 < c.x < 1.2 and 61.0 < c.y < 62.1 and c.z < 3.2 - 0.35 * abs(c.x) and c.z > 1) or (V(*c) - V(-0.46, 63.05, 3.85)).length < 0.36 or cut_open(np.array([c], np.float32))[0] < 0.05)
    thin(skin, 10000)
    skin.data.attributes.new("detail", "FLOAT", "POINT").data.foreach_set("value", [2.2] * len(skin.data.vertices))
    parts = [skin, blob((0.1, 61.52, 2.1), (1.15, 0.55, 0.8), "gore", 12)]
    rng = random.Random(5)
    for row, y in ((1, 61.78), (-1, 61.3)):
        for i in range(-4, 5):
            if (row, i) in ((1, 1), (-1, 3), (-1, -2), (1, -3)):
                continue
            a = i * 0.27 + rng.uniform(-0.03, 0.03)
            w, long = 0.135 * rng.uniform(0.85, 1.1), 0.27 * rng.uniform(0.75, 1.15)
            spin = ry(math.degrees(a)) @ rz(rng.uniform(-9, 9))
            at = V(0.1 + math.sin(a) * 1.2, y - 0.04, 1.85 + math.cos(a) * 1.25)
            parts.append(chamfer(hull([at + spin @ V(x * w * k, -row * dy * long, z * 0.09) for x in (-1, 1) for z in (-1, 1) for dy, k in ((1, 0.95), (-1, 0.7))], "enamel"), 0.04, 1))
    for s in (-1, 1):  # still lit
        eye = V(s * 1.28, 64.5, 2.15)
        parts += [blob(eye, 0.47, "eyewhite", 14), blob(eye + V(0.02, -0.07, 0.36), (0.2, 0.2, 0.16), "glow_eye", 12), blob(eye + V(0.02, -0.07, 0.5), (0.06, 0.06, 0.05), "black", 8)]
    for s, a, long in ((1, 1.7, 2.6), (1, 2.1, 3.4), (-1, 1.6, 2.2), (-1, 1.95, 3.0), (1, 2.5, 3.2), (-1, 2.45, 3.6), (1, 2.9, 3.0), (-1, 2.85, 2.7)):  # what hair he has left
        for q in range(3):
            b = s * (a + 0.13 * q)
            top = V(math.sin(b) * 3.05, 66.5, -0.7 + math.cos(b) * 3.75)
            out = V(top.x, 0, top.z + 0.7).normalized()
            pts = [top, top + V(0, -0.45 * long, 0) + out * 0.22, top + V(0.12 * q, -long * (0.85 + 0.12 * q), 0) + out * (0.05 - 0.35 * (a > 2.3))]
            parts.append(panel(tube([V(*r[1:]) for r in curve([(i, *p) for i, p in enumerate(pts)], 0.4)], [(0.2 * (1 - 0.17 * i), 0.07) for i in range(6)], "hair_dark", up=out, exact=5), 80))
    return bind(parts, "Head")


def fedora():
    """Felt: pinched at the front, dented along the top, the brim snapped down over his eyes and gone soft."""
    n = 120
    wide, deep, mid = 3.2, 4.15, -0.55
    side = [(0.02, 70.75, 0), (0.3, 70.85, 0), (0.58, 70.85, 0), (0.76, 70.6, 0), (0.87, 70.0, 0), (0.94, 69.0, 0), (0.985, 67.8, 0), (1.0, 66.75, 0), (1.0, 66.5, 0.12), (1.0, 66.4, 0.5), (1.0, 66.4, 1.1), (1.0, 66.48, 1.9), (1.0, 66.62, 2.5)]
    rows = [r[1:] for r in curve([(i, *r) for i, r in enumerate(side)], 0.2)]

    def felt(k, y, out, a):
        s, c = math.sin(a), math.cos(a)
        x, z = s * (wide * k + out), c * (deep * k + out)
        high = smooth(67.3, 70.6, y)
        y -= high * 0.95 * math.exp(-(x / (1.0 + 0.12 * z)) ** 2) * smooth(-4.4, -1.5, z)
        pinch = high * (bump_((x, z), (2.05, 2.5), 1.5) + bump_((x, z), (-2.05, 2.5), 1.5))
        x, z = x * (1 - 0.26 * pinch), z * (1 - 0.1 * pinch)
        t = max(0, out / 2.5)
        y += t ** 1.4 * (-1.15 * max(0, c) ** 2 + 0.75 * s * s + 0.25 * max(0, -c) + 0.14 * math.sin(3 * a + 1) + 0.1 * math.sin(5 * a)) - 0.3 * t * bump_((s, c), (-0.8, 0.5), 0.5)
        return V(x, y, mid + z)
    verts = [felt(*r, math.tau * i / n) for r in rows for i in range(n)]
    hat = make("fedora", verts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)] + [tuple(range(n))], "felt")

    def worn(p):  # a nick out of the edge, and a hole somebody meant to be lower
        a = np.arctan2(p[:, 0], p[:, 2] - mid)
        rim = np.hypot(p[:, 0] / (wide + 2.5), (p[:, 2] - mid) / (deep + 2.5))
        brim_ = 1.02 - rim - 0.13 * np.exp(-((a + 2.2) / 0.1) ** 2) - 0.07 * np.exp(-((a - 1.2) / 0.06) ** 2)
        shot = np.linalg.norm(p - np.array((1.75, 68.9, 2.2)), axis=1) - 0.3
        return np.minimum(np.where(p[:, 1] < 67.4, brim_, 1), np.where(p[:, 1] > 67.8, shot, 1))
    sewn(snip(hat, worn), 0.13, 5000)
    band = [[felt(1.012 if y < 67.9 else 1.0, y, 0, math.tau * i / n) + V(math.sin(math.tau * i / n), 0, math.cos(math.tau * i / n)) * lift for i in range(n + 1)] for y, lift in ((66.62, 0.05), (66.7, 0.12), (67.2, 0.13), (67.7, 0.14), (67.78, 0.08))]
    ribbon = panel(sheet(band, "wool"), 80)
    knot = [panel(hull([felt(1.0, y, 0.12 + q, a) for y, a in ((66.7, -1.35), (67.65, -1.3), (66.75, -1.8), (67.7, -1.85), (67.2, -1.55)) for q in (0, 0.13)], "wool"), 50)]
    for o in (hat, ribbon, *knot):
        moved(o, rot=rx(2) @ rz(-3), about=(0, 66.5, 0))
    return bind([hat, ribbon, *knot], "Head")


def bump_(p, at, wide):
    return math.exp(-((p[0] - at[0]) ** 2 + (p[1] - at[1]) ** 2) / wide ** 2)


def ring_(row, a, out=0.0):
    y, w, f, b, z = row
    return V(math.sin(a) * (w + out), y, z + math.cos(a) * ((f if math.cos(a) > 0 else b) + out))


def boot(s):
    """A worn-out work boot, creased where the toes bend."""
    c = 4.75 * s
    b = Lump().add(cone((c, 3.6, -0.7), (c, 9.6, -0.8), 1.6, 1.95)).add(egg((c, 2.3, -1.9), (1.6, 2.1, 1.75)), 0.6).add(cone((c, 4.2, 0.0), (c, 2.2, 4.4), 1.75, 1.35), 0.8)
    b.add(egg((c, 1.6, 4.7), (1.95, 1.35, 2.7)), 0.7).add(egg((c + 0.2 * -s, 1.65, 6.5), (1.6, 1.25, 1.75)), 0.5)
    b.add(cone((c, 3.4, 3.1), (c, 7.5, 0.9), 0.75, 0.8), 0.5)  # the tongue
    for z, top in ((3.7, 3.0), (4.4, 2.8)):  # where it bends
        for x in (-1, 1):
            b.cut(cone((c, top, z), (c + 1.75 * x, top - 1.1, z - 0.5), 0.05), 0.3)
    floor = Lump().add(b).cut(lambda p: p[:, 1] - 0.85, 0.05)
    upper = floor.mesh((c - 3, 0.5, -5), (c + 3, 9.6, 9.5), 0.17, "boot", 2200, rough=0.09, seed=8 + s)
    outline = lambda p: np.maximum.reduce([b(np.stack([p[:, 0], np.full(len(p), 1.5, np.float32), p[:, 2]], -1)) - 0.12, p[:, 1] - 0.95, -p[:, 1], np.where((p[:, 2] > -0.5) & (p[:, 2] < 0.6), 0.3 - p[:, 1], -1)])
    sole = Lump().add(outline).mesh((c - 3, -0.4, -5), (c + 3, 1.4, 9.5), 0.16, "rubber", 700)
    laces = []
    for k in range(5):
        y, z = 4.0 + k * 0.75, 4.4 - 0.4 * k
        pts = laid([V(c + x * 0.9, y + 0.3 * x * (-1) ** k, z) for x in (-1, -0.5, 0, 0.5, 1)], upper, 0.06)
        laces.append(panel(tube(pts, 0.1, "leather", exact=5), 80))
    ankle = lambda p: {"Shin" + "LR"[s > 0]: smooth(2.5, 5, p.y), "Foot" + "LR"[s > 0]: 1 - smooth(2.5, 5, p.y)}
    return bind([upper, sole, *laces], ankle)


def weigh(obj, fn):
    """Bind by a function of (upright points, points) giving {bone: weights}."""
    p = spots(obj)
    for bone_, w in fn(upright(p), p).items():
        group = obj.vertex_groups.new(name=bone_)
        for i in np.nonzero(w > 0.01)[0]:
            group.add([int(i)], float(w[i]), "REPLACE")
    return obj


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def on_trunk(q, p=None):
    a, b = ease(38, 43, q[:, 1]), ease(46, 52, q[:, 1])
    return {"Hips": 1 - a, "Spine": a * (1 - b), "Chest": b}


def on_arms(p, arms, near):
    """Sleeves that bend at the shoulder and the elbow. `near`: how far each point is from an arm."""
    out = {}
    for s, (shoulder, elbow, wrist) in arms.items():
        a, b = np.array((elbow - shoulder).normalized()), np.array((wrist - elbow).normalized())
        mid = (a + b) / np.linalg.norm(a + b)
        upper = ease(-2.5, 4.5, (p - np.array(shoulder)) @ a) * ease(6.0, 4.0, near) * (p[:, 0] * s > 0)
        fore = upper * ease(-2.4, 2.4, (p - np.array(elbow)) @ mid)
        side_ = "R" if s > 0 else "L"
        out.update({"Arm" + side_: upper - fore, "Fore" + side_: fore})
    return out


def on_legs(q, p):
    y, left = q[:, 1], q[:, 0] < 0
    hip, knee, ankle = ease(31, 37, y), ease(16.5, 21.5, y), ease(1.5, 4, y)
    out = {"Hips": hip}
    for side_, here in (("L", left), ("R", ~left)):
        out.update({"Thigh" + side_: here * (1 - hip) * knee, "Shin" + side_: here * (1 - knee) * ankle, "Foot" + side_: here * (1 - knee) * (1 - ankle)})
    return out


def creased(obj, arms):
    """Folds pressed into a coat by years in the same places: fanned out from the inside of each elbow, wound down the
    upper arms, and drawn in to the belt."""
    p, n = spots(obj), np.empty(len(obj.data.vertices) * 3, np.float32)
    obj.data.vertex_normals.foreach_get("vector", n)
    n = n.reshape(-1, 3)
    n = np.stack([-n[:, 0], n[:, 2], -n[:, 1]], -1)
    q, fold = upright(p), np.zeros(len(p))
    fold += 0.2 * ease(51, 43, q[:, 1]) * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 13 + 0.35 * q[:, 1] + 2 * np.sin(q[:, 1] * 0.4)) * (np.abs(q[:, 0]) < 7)
    for s, (shoulder, elbow, wrist) in arms.items():
        a, b = (elbow - shoulder).normalized(), (wrist - elbow).normalized()
        inside = np.array((b - a).normalized())
        off = p - np.array(elbow)
        upper = off @ np.array(a) < 0
        u = np.where(upper, off @ np.array(a), off @ np.array(b))
        away = np.linalg.norm(off - u[:, None] * np.where(upper[:, None], np.array(a), np.array(b)), axis=1)
        here = ease(3.4, 2.9, away) * (u > -10)
        face = n @ inside
        round_ = np.arctan2(n @ np.cross(np.array(a), inside), face)
        ridge = 1 - 2 * np.abs(np.sin(u * 0.95 + 0.9 * np.sin(round_ + s))) ** 0.75
        fold = fold * (1 - here) + here * (0.34 * np.exp(-(u / 4.5) ** 2) * (0.3 + 0.7 * np.clip(face, 0, 1)) * ridge + 0.13 * np.sin(1.1 * u + 2 * round_ + 1.5 * np.sin(0.5 * u)) * ease(-9.5, -6, u))
    put_back(obj, p + n * fold[:, None])


def slack(s, wrist, name, **more):
    """A hand hanging, with nothing in it."""
    w = V(*wrist)
    return Hand(w - V(s * 0.9, 4.7, -0.3), (0, 0, -1), (s, 0.25, 0), (0, -1, 0), (0.95, 1.25), w, w + V(-s * 1.2, 10, -1), sweep=(165, 172, 178, 182), start=30, thumb=(-40, -95), thumb_rise=1.5, scale=0.94).build(name, sleeve=None, **more)


def hung():
    """His arms and hands as they hold a bar over his head: half bent, so they can go straight or fold from there.
    The bar runs along x."""
    arms, grips = {}, {}
    for s in (1, -1):
        shoulder = put((s * 7.2, 56.9, -0.3))
        wrist = shoulder + V(s * 0.5, 15, 10.5)
        elbow = reach(shoulder, wrist, 12, 10.5, (s * 0.9, -0.5, 0.6))
        arms[s] = shoulder, elbow, wrist
        grips[s] = Hand(wrist + V(s * 0.7, 4.8, 2.7), (s, 0, 0), (0, -0.25, -1), (0, 1, 0), (1.5, 1.5), wrist, wrist.lerp(elbow, 1.7), sweep=(146, 153, 151, 138), start=44, thumb=(-52, -104), thumb_rise=0.9, scale=1.12)  # the bare part stops at 0.4 of what it is told
        grips[s].meat = 1.4  # any longer and thinner than this and they belong to something out of a wood
    return arms, grips


def on_hand(side_, grip):
    """Every joint of every finger, so they can let go one at a time."""
    digits = [(np.array([tuple(p) for p in pts]), np.array(radii)) for pts, radii in grip.digits()]
    wrist, way = np.array(grip.wrist), np.array((grip.elbow - grip.wrist).normalized())

    def weights(q, p):
        best, which, along = np.full(len(p), 1e9), np.zeros(len(p), int), np.zeros(len(p))
        for i, (pts, radii) in enumerate(digits):
            for k in range(3):
                seg = pts[k + 1] - pts[k]
                t = np.clip((p - pts[k]) @ seg / (seg @ seg), 0, 1)
                d = np.linalg.norm(p - pts[k] - t[:, None] * seg, axis=1) / radii[k]
                nearer = d < best
                best, which, along = np.where(nearer, d, best), np.where(nearer, i, which), np.where(nearer, k + t, along)
        arm = ease(-1.6, 1.6, (p - wrist) @ way)
        out, rest = {"Fore" + side_: arm}, 1 - arm
        for i in range(5):
            here = rest * (which == i)
            a, b, c = ease(0.05, 0.45, along) if i == 4 else ease(0.0, 0.3, along), ease(0.8, 1.2, along), ease(1.8, 2.2, along)
            out.update({f"Finger{side_}{i}0": here * a * (1 - b), f"Finger{side_}{i}1": here * b * (1 - c), f"Finger{side_}{i}2": here * c})
        out["Hand" + side_] = 1 - sum(out.values())
        return out
    return weights


def zombie(flat=False, hang=False):
    """`flat`: on his back on the altar, before any of it, for him to look down at: arms at his sides, no gun, no head.
    `hang`: headless again, for looking out of, with jointed arms over his head."""
    use(Shape(legs=1.05, torso=1.02) if flat or hang else SHAPE)
    if hang:
        arms, grips = hung()
        for s, grip in grips.items():
            made = grip.build(f"hung {s}", sleeve=None, torn=s < 0)
            thin(made[0], 5200)
            for o in made:
                weigh(o, on_hand("R" if s > 0 else "L", grip))
            hands = made if s > 0 else hands + made
        return clothed(arms, fixed(hands), False, grips)
    if flat:
        arms = {s: (put((s * 7.3, 55.7, -0.6)), put((s * 9.0, 44.5, -1.6)), put((s * 10.0, 34.5, -0.4))) for s in (1, -1)}
        hands = [slack(s, arms[s][2], f"laid {s}", torn=s < 0) for s in (1, -1)]
        for h in (*hands[0], *hands[1]):
            thin(h, 4200)
    else:
        arms, held = armed()
    clothed(arms, held if not flat else hands, flat)


def armed():
    # The gun first, held at the hip; the arms reach for it.
    grip, along = V(7.4, 43.4, 6.0), V(-0.3, 0.12, 0.95).normalized()
    side, up = frame(along)
    turn_ = Matrix((side, up, along)).transposed()
    origin = grip - turn_ @ V(0, -1.2, -7.2)
    place_, back = in_gun(origin, along), lambda p: turn_.transposed() @ (V(*p) - origin)
    arms = {}
    for s, wrist, pole in ((1, V(2.5, -2.6, -11.4), (1.3, -0.4, -0.8)), (-1, V(-3.7, -2.9, 2.6), (-1, -1.4, 0.1))):
        shoulder, wrist = put((s * 7.3, 55.7, -0.6)), origin + turn_ @ wrist
        arms[s] = shoulder, reach(shoulder, wrist, 12, 10.5, pole), wrist
        print("ARM", s, *(tuple(round(c, 1) for c in q) for q in arms[s]), "reach", round((wrist - shoulder).length, 1))
    beyond = lambda s: back(arms[s][2].lerp(arms[s][1], 1.25))  # a held arm is modelled eight tenths of the way to its elbow
    hands = Hand((0, -1.2, -7.2), (0, -0.26, -1), (1, 0.35, 0), (0, -1, 0), (0.9, 1.0), back(arms[1][2]), beyond(1), sweep=(215, 240, 240, 230), start=54,
                 index=[(1.45, -1.25, -5.5), (1.45, -1.75, -4.5), (0.9, -2.2, -3.8), (0.28, -2.35, -3.6)], thumb=(-55, -165), thumb_rise=0.9, scale=0.94).build("zombie right", sleeve=None)
    hands += Hand((0, -0.7, 7.0), (0, 0, -1), (-0.55, -0.85, 0), (0.85, -0.55, 0), (1.0, 1.1), back(arms[-1][2]), beyond(-1), sweep=(155, 160, 160, 155), start=42, thumb=(-60, -128), thumb_rise=0.4, scale=0.94).build("zombie left", sleeve=None, torn=True)
    for h in hands:
        thin(h, 4200)
    gun = shotgun(held=False)
    return arms, bind(fixed([place_(o) for o in (*gun, *hands)]), "Chest")


def clothed(arms, held, flat, grips=None):
    top = 92 if grips else 64
    # What the clothes hang on.
    chest = torso()
    lo, hi = (-10, 38, -8), (10, 64, 8)
    whole = chest.mesh(lo, hi, 0.3, "rotskin")
    limbs = Lump()
    for shoulder, elbow, wrist in arms.values():
        limbs.add(cone(shoulder, elbow, 1.75, 1.35), 0.4).add(cone(elbow, wrist, 1.45, 1.05), 0.4)
    bare = limbs.mesh((-20, 36, -14), (20, top, 28), 0.35, "rotskin")
    wound = Lump().add(body_egg(HOLE, (2.1, 2.7, 2.6)))
    noise = lambda p, f, seed: fbm(p.astype(float), f, seed, 2) - 0.5
    skin = Lump().add(chest).cut(lambda p: wound(p) + 0.9 * noise(p, 0.9, 31), 0.12).mesh(lo, hi, 0.2, "rotskin", 7000, rough=0.05, seed=3)
    paint(skin, "gore", lambda c: float(wound(np.array([c], np.float32))[0]) < 0.16)
    ribs = []
    for k in range(4):
        y = 52.6 - 1.5 * k
        pts = [(-0.4, y - 0.5, 3.0), (-1.7, y - 0.25, 3.25), (-3.2, y + 0.1, 2.75), (-4.8, y + 0.6, 1.4)]
        r = [(0.22, 0.3)] * 4
        if k in (1, 2):  # snapped, to get at it
            pts, r = pts[2 - (k == 1):], [(0.1, 0.13), (0.22, 0.3), (0.22, 0.3)][:4 - 2 + (k == 1)]
        rows = curve([(i, *put(p), *q) for i, (p, q) in enumerate(zip(pts, r))], 0.25)
        ribs.append(panel(tube([q[1:4] for q in rows], [q[4:6] for q in rows], "bone", exact=8), 80))
    weigh(join([skin, *ribs], "trunk"), on_trunk)
    body = bpy.context.view_layer.objects.active

    # A shirt, ripped open with him.
    shirt = chest.mesh(lo, hi, 0.28, "shirt", grow=0.16, rough=0.13, seed=12)

    p, q = spots(shirt), upright(spots(shirt))  # it hangs in soft folds from the collar, and bags over the belt
    fold = 0.13 * np.sin(q[:, 0] * 2.4 + 1.8 * np.sin(q[:, 1] * 0.45) + 1) + 0.16 * np.sin(q[:, 1] * 1.7 + 1.3 * np.sin(q[:, 0] * 0.9)) * ease(49, 43, q[:, 1])
    way = p - np.array(put((0, 48, -0.7)))
    way[:, 1] = 0
    put_back(shirt, p + way / np.linalg.norm(way, axis=1, keepdims=True) * (fold + 0.08)[:, None])

    def torn_shirt(p):
        q = upright(p)
        v = np.where(q[:, 2] > 0, np.abs(q[:, 0] - 0.2) - 0.42 * np.clip(q[:, 1] - 54.2, 0, 9), 9)
        neck = np.hypot(q[:, 0], q[:, 2] + 0.9) - 2.5
        return np.minimum.reduce([v, np.where(q[:, 1] > 57, neck, 9), q[:, 1] - 38.6, wound(p) - 0.45 + 2.6 * noise(p, 0.55, 41), 7.2 - np.abs(q[:, 0])])
    weigh(fixed([sewn(snip(shirt, torn_shirt), 0.07, 3500)])[0], on_trunk)

    # Trousers.
    legs = Lump().add(egg(put((0, 37.5, -0.4)), (5.9, 4.4, 4.0)))
    for s in (-1, 1):
        legs.add(cone(put((s * 3.6, 35, 0)), put((s * 4.6, 20, 0.7)), 2.9, 1.95), 0.6).add(cone(put((s * 4.6, 20, 0.7)), put((s * 4.75, 13, -0.6)), 1.85, 2.0), 0.6).add(cone(put((s * 4.75, 13, -0.6)), put((s * 4.75, 3, -0.7)), 1.95, 1.9), 0.6)
    shins = legs.mesh((-11, 2, -7), (11, 43, 7), 0.35, "slacks")
    trousers = legs.mesh((-11, 1, -7), (11, 45, 7), 0.4, "slacks", grow=0.42)
    snip(trousers, lambda p: np.minimum(42 - p[:, 1], p[:, 1] - 4.0 - ragged(np.arctan2(p[:, 0] - np.sign(p[:, 0]) * 4.75, p[:, 2] + 0.7) * 2.4 + 9 * np.sign(p[:, 0]), 51, 1.8, 0.4)))
    drape(trousers, [shins], lambda p: ease(36, 39, p[:, 1]), 40, 0.06, 3)
    boots = fixed([*boot(-1), *boot(1)])

    # The coat's top half and its sleeves are one piece, slack at the elbows, the sleeves ripped off below them.
    coat = Lump().add(lambda p: chest(p) - 0.45).add(limbs, 0.5).mesh((-21, 38, -15), (21, top - 1, 29), 0.36, "duster", grow=0.6)
    under = chest.mesh(lo, hi, 0.3, "rotskin", grow=0.32)

    def gap(y):
        return 0.45 + 3.3 * ease(41.5, 52, y)

    def cut_coat(p):
        q = upright(p)
        front = np.where(q[:, 2] > 0.5, np.abs(q[:, 0] - 0.2) - gap(q[:, 1]), 9)
        neck = np.where(q[:, 1] > 56.5, np.hypot(q[:, 0], q[:, 2] + 0.9) - 3.2, 9)
        f = np.minimum.reduce([front, neck, q[:, 1] - 40.3])
        for s, (_, elbow, wrist) in arms.items():
            d = np.array(wrist - elbow)
            long, d = np.linalg.norm(d), d / np.linalg.norm(d)
            r, a = np.array(elbow), [np.array(v) for v in frame(V(*d))]
            t = (p - r) @ d
            off = p - r - t[:, None] * d
            u = np.arctan2(off @ a[0], off @ a[1]) * 2.2
            f = np.where((np.linalg.norm(off, axis=1) < 3.0) & (t > 0), np.minimum(f, long * (0.68 if grips else 0.4) - t - ragged(u, 61 + s, 3.2, 0.5)), f)
        return f

    def held_coat(p):
        q = upright(p)
        tight = np.maximum(ease(56, 57.5, q[:, 1]) * (np.abs(q[:, 0]) < 7), ease(42.3, 41, q[:, 1]) * (np.abs(q[:, 0]) < 7))
        for _, elbow, _ in arms.values() if grips else ():  # or his sleeves slide down his arms
            tight = np.maximum(tight, ease(5, 3, np.linalg.norm(p - np.array(elbow), axis=1)))
        return tight
    drape(snip(coat, cut_coat), [under, bare], held_coat, 40, 0.02, 6)
    creased(coat, arms)

    # The skirt: a sheet that falls from the belt in its own folds, split up the back.
    rng = random.Random(3)
    angles = [lerp(0.1, math.pi - 0.02, k / 58) for k in range(59)]
    angles += [math.tau - a for a in reversed(angles)]
    skirt = sheet([[put(ring_((lerp(41.2, 13.5, t), lerp(6.3, 13.2, t), lerp(4.7, 11.5, t), lerp(4.7, 14, t), -0.5), a, 0.35 * t * math.sin(a * 9 + 2 * math.sin(3 * a)))) for a in angles] for t in (j / 46 for j in range(47))], "duster")
    bm = bmesh.new()
    bm.from_mesh(skirt.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) < 0.12 and f.calc_center_median().y > 0 and f.calc_center_median().z < 33], context="FACES")
    bm.to_mesh(skirt.data)
    bm.free()
    round_ = lambda p: np.arctan2(p[:, 0], p[:, 2])
    snip(skirt, lambda p: p[:, 1] - 14.4 - ragged(round_(p) * 12, 71, 5.5, 1.1))
    kicked = Lump()  # it has to hang clear of a leg that's behind him
    for s in (-1, 1):
        kicked.add(cone(put((s * 4.4, 33, -0.6)), put((s * 4.6, 20, -0.4)), 2.9, 2.2)).add(cone(put((s * 4.6, 20, -0.4)), put((s * 4.9, 7, -6.5)), 2.3, 2.2))
    kicked = kicked.mesh((-9, 3, -11), (9, 38, 4), 0.5, "slacks")
    drape(skirt, [trousers, kicked], lambda p: ease(41, 42.4, p[:, 1]), 60, 0.02, 2)

    if flat:  # his right arm comes off, for when it reaches for the knife
        body = [body, shirt, trousers, skirt, *boots, *held[1], blob(put(HOLE) + V(0, 0, -2.0), (2.1, 2.7, 1.5), "gore", 16)]
        sewn(coat, 0.2, 9000), sewn(skirt, 0.2, 7000), sewn(trousers, 0.14, 4500)
        off = coat.copy()
        off.data = coat.data.copy()
        bpy.context.scene.collection.objects.link(off)
        past = lambda p: p[:, 0] - 7.5 - 1.5 * np.clip(p[:, 1] - 53, 0, 9)
        parts = [join([*body, snip(coat, lambda p: -past(p))], "Body"), join([*held[0], snip(off, past)], "ArmR")]
        for o in (whole, bare, shins, under, kicked):
            bpy.data.objects.remove(o)
        spill = [(put(HOLE), 6.5, 2.0), (V(-4, 42, 5), 5.0, 1.6), (V(-8, 38, 3), 4.0, 1.5)]
        bake(parts, os.path.join(MODELS, "Laid"), 2048, 0.25, 4, spill, real=True)
        preview("Laid", parts, ((0, 0.75, 0.6), (0.7, 0.5, 0.9), (-1, 0.2, 0.5)), 640)
        export(parts, "Laid")
        save_blend("Laid")
        return

    # A cape over his shoulders. (With his arms up it's all behind him.)
    cape = sheet([[put(ring_((lerp(59.2, 57.6, t), lerp(3.7, 16.5, t), lerp(3.3, 13, t), lerp(3.6, 15.5, t), -0.8), lerp(0.95, math.tau - 0.95, k / 104))) for k in range(105)] for t in (j / 30 for j in range(31))], "duster")
    snip(cape, lambda p: (lambda q: 1.0 - np.hypot(q[:, 0] / 16.5, (q[:, 2] + 0.8) / np.where(q[:, 2] > -0.8, 13, 15.5)) - ragged(np.arctan2(q[:, 0], q[:, 2]) * 14, 81, 2.8, 0.6) / 15)(upright(p)))
    if not grips:
        drape(cape, [coat], lambda p: ease(5.2, 4.2, np.hypot(*upright(p)[:, (0, 2)].T)), 50, 0.01, 6, 0.16)

    # Lapels turned back off the opening, and the belt.
    lapels = []
    for s in (-1, 1):
        rows = []
        for j in range(22):
            y = lerp(43, 57.2, j / 21)
            w = (0.3 + 2.5 * smooth(43, 54, y)) * (1 if y < 54.6 else 0.72)
            rows.append([q + turned_at(y) @ V(0, 0, h) for q, h in zip(laid([put((0.2 + s * (float(gap(np.array(y))) - 0.1 + w * u), y, 5.0 - 0.9 * u)) for u in (0, 0.35, 0.7, 1)], coat, 0.12), (0, 0.22, 0.2, 0.05))])
        lapels.append(sewn(sheet(rows, "duster_dark"), 0.14, 400))
    belt = sheet([[put(ring_((y + 0.25 * math.sin(math.tau * k / 48 + 1), 6.55, 4.95, 4.95, -0.5), math.tau * k / 48, h)) for k in range(49)] for y, h in ((40.6, 0), (41.0, 0.08), (41.8, 0.1), (42.3, 0))], "duster_dark")
    sewn(belt, 0.16, 900)
    at = put((0.3, 41.5, 4.85))
    frame_ = [at + V(x * 0.95, y * 1.0, 0) for x, y in ((-1, -0.8), (-1, 0.8), (-0.8, 1), (0.8, 1), (1, 0.8), (1, -0.8), (0.8, -1), (-0.8, -1), (-1, -0.8))]
    buckle = [panel(tube(frame_, 0.13, "iron", up=(0, 0, 1), exact=6), 60), panel(tube([at + V(-1, 0, 0.05), at + V(0.95, 0.05, 0.16)], 0.08, "iron", exact=6), 60)]
    end = [at + V(*q) for q in ((1.0, 0.1, -0.05), (2.2, -0.1, -0.05), (3.0, -1.4, 0.35), (3.3, -4.0, 0.9), (3.2, -6.6, 1.5), (3.5, -8.4, 1.9))]
    end = [V(*q[1:]) for q in curve([(i, *q) for i, q in enumerate(end)], 0.34)]
    tail = panel(tube(end, [(0.09, 0.85)] * len(end), "duster_dark", up=(1, 0, 0), exact=6), 50)

    # Shirt collar, and the tie, dragged round to one side.
    knot = V(0.35, 57.2, 2.35)
    tie = [(knot, 0.42), (V(0.4, 55.9, 3.35), 0.42), (V(0.75, 53.2, 4.5), 0.62), (V(1.2, 50.0, 4.65), 0.78), (V(1.45, 47.2, 4.2), 0.9), (V(1.45, 45.6, 3.9), 0.95), (V(1.4, 44.7, 3.8), 0.08)]
    rows = curve([(i, *p, w) for i, (p, w) in enumerate(tie)], 0.25)
    strip = sheet([[put((x + u * w, y + 0.12 * u, z + 0.1 * (1 - u * u) + 0.06 * math.sin(3 * u + y))) for u in (-1, -0.5, 0, 0.5, 1)] for _, x, y, z, w in rows], "wool")
    tie = [sewn(strip, 0.08, 500), panel(hull([put(knot + V(x * w, y, q)) for x in (-1, 1) for w, y in ((0.62, 0.45), (0.36, -0.55)) for q in (-0.2, 0.35 - 0.1 * w)], "wool"), 70)]
    band = [V(*q[1:]) for q in curve([(i, *put(ring_((58.0 - 0.7 * max(0, math.cos(a)), 2.55, 2.75, 2.2, -0.8), a))) for i, a in enumerate(math.tau * k / 12 for k in range(13))], 0.34)]
    tie.append(panel(tube(band, [(0.08, 0.34)] * len(band), "wool", exact=6), 60))
    collars = []
    for s in (-1, 1):
        rows = [[ring_((57.6 + u_, 2.6, 2.6 + 0.25 * f, 2.4, -0.8), s * lerp(0.28, math.pi, k / 14), o + (0.5 if k < 3 and f else 0)) - V(0, (0.6 if k < 3 else 0) * f, 0) for k in range(15)] for u_, o, f in ((0, 0.05, 0), (0.7, 0.1, 0), (1.2, 0.2, 0), (1.15, 0.42, 0), (0.5, 0.6, 1), (-0.2, 0.8, 1))]
        collars.append(sewn(sheet(rows, "shirt"), 0.07, 300))
    # The coat's collar, turned up, one point fallen.
    rows = []
    for up_, out in ((-0.4, 0.5), (0.4, 0.32), (1.2, 0.3), (2.0, 0.45), (2.7, 0.8), (3.1, 1.25), (3.15, 1.6)):
        t = max(0, up_) / 3.15
        rows.append([ring_((57.9 + up_ * (1 - 0.3 * bump_((a, 0), (0.6, 0), 0.5) - 0.16 * bump_((a, 0), (5.6, 0), 0.5)) + 0.14 * t * math.sin(4 * a + 1), 3.3, 3.1, 3.4, -0.9), a, out + t * (0.12 * math.sin(7 * a) + 0.8 * bump_((a, 0), (0.55, 0), 0.4) + 0.5 * bump_((a, 0), (5.7, 0), 0.4))) for a in (lerp(0.62, math.tau - 0.62, k / 60) for k in range(61))])
    collars.append(sewn(sheet(rows, "duster_dark"), 0.17, 1600))
    bind(neckwear(collars), "Chest")

    def on_coat(q, p):
        w = on_trunk(q)
        near = np.full(len(p), 99.0)
        for shoulder, elbow, wrist in arms.values():
            near = np.minimum(near, np.minimum(cone(shoulder, elbow, 0)(p), cone(elbow, wrist, 0)(p)))
        if grips:
            out = on_arms(p, arms, near)
            left = 1 - sum(out.values())
            return {**{k: v * left for k, v in w.items()}, **out}
        arm = ease(5.0, 3.6, near) * (np.abs(q[:, 0]) > 6.3)
        return {"Hips": w["Hips"] * (1 - arm), "Spine": w["Spine"] * (1 - arm), "Chest": w["Chest"] * (1 - arm) + arm}

    def on_skirt(q, p):
        w = ease(38, 24, q[:, 1])
        l, f = ease(3, -3, q[:, 0]), ease(-3, 3, q[:, 2])
        return {"Hips": 1 - w, "TailFL": w * l * f, "TailFR": w * (1 - l) * f, "TailBL": w * l * (1 - f), "TailBR": w * (1 - l) * (1 - f)}
    weigh(sewn(coat, 0.2, 9000), on_coat)
    weigh(sewn(skirt, 0.2, 7000), on_skirt)
    weigh(sewn(trousers, 0.14, 4500), on_legs)
    if grips:
        bpy.data.objects.remove(cape)
    else:
        weigh(sewn(cape, 0.2, 5000), lambda q, p: {"Chest": np.ones(len(p))})
    for o in (*lapels, *tie):
        weigh(o, on_trunk)
    for o in (belt, *buckle, tail):
        weigh(o, lambda q, p: {"Hips": np.ones(len(p))})
    for o in (whole, bare, shins, under, kicked):
        bpy.data.objects.remove(o)
    worn = fixed([body, shirt, trousers, coat, skirt, *([] if grips else [cape]), *lapels, belt, *buckle, tail, *tie])
    if grips:
        joints = {}
        for s, (shoulder, elbow, wrist) in arms.items():
            side_ = "R" if s > 0 else "L"
            joints.update({"Arm" + side_: ("Chest", shoulder, elbow), "Fore" + side_: ("Arm" + side_, elbow, wrist), "Hand" + side_: ("Fore" + side_, wrist, grips[s].c)})
            for i, (pts, _) in enumerate(grips[s].digits()):
                joints.update({f"Finger{side_}{i}{k}": (f"Finger{side_}{i}{k - 1}" if k else "Hand" + side_, pts[k], pts[k + 1]) for k in range(3)})
        spill = [(put(HOLE), 6.0, 2.6), (arms[-1][2].lerp(arms[-1][1], 0.75), 2.6, 1.5), (arms[1][2], 2.2, 1.2), (V(-7, 34, 6), 6.0, 2.2), (V(5, 24, 5), 4.5, 1.8)]
        assemble("Dangling", [*worn, *boots, *held], SHAPE, spill, stand=(0, 0), real=True, joints=joints)
        return
    spill = [(put(HOLE), 6.0, 2.6), (SHAPE.head((0.8, 61.2, 3.2)), 1.15, 2.0), (arms[-1][2].lerp(arms[-1][1], 0.75), 2.6, 1.5), (arms[1][2], 2.6, 1.4), (V(-7, 34, 6), 6.0, 2.2), (V(9, 24, 5), 4.5, 1.8), (V(5, 32, -9), 5.0, 2.0), (put((8, 54, 3)), 4.0, 1.6)]
    assemble("Zombie", [*worn, *boots, *head(), *fedora(), *collars, *held], SHAPE, spill, real=True)


ALL = {"zombie": zombie, "laid": lambda: zombie(True), "dangling": lambda: zombie(hang=True)}
