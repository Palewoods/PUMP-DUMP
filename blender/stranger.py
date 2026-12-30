"""Inconspicuous Man, up on his roof: enormous, soaked to the skin, and dressed as somebody on holiday. Everything he has on
came from one souvenir stall, and so did the machete (weapons.py builds the hand that takes it off him)."""
import zombie as body
from characters import Shape, assemble, bind, fixed, reach, smooth
from flesh import *
from glyphs import *
from remains import blob
from ritual import combed, face
from weather import stamp
from zombie import ease, on_legs, on_trunk, ragged, ring_, upright, weigh

SOAKED = {"living": "sodden", "nail": "sodden", "hair_brown": "hair_dark"}
PRICE = "2.99"


def tag(at, turn_, wide=2.1):
    """A price tag on a loop of string: its card, hung from `at` and facing where `turn_` turns the front to."""
    tall = wide * 1.5
    corners = [(-0.5, 0), (-0.5, -0.86), (-0.46, -1), (0.46, -1), (0.5, -0.86), (0.5, 0), (0.24, 0.17), (-0.24, 0.17)]
    ring = lambda z: [V(*at) + turn_ @ V(x * wide, y * tall - 0.35 * tall, z + 0.1 * wide * y * y) for x, y in corners]
    card = panel(loft([ring(-0.025), ring(0.025)], "sheet", 0), 30)
    hole = V(*at) + turn_ @ V(0, -0.22 * tall, 0.04)
    loop = [V(*at), V(*at) + turn_ @ V(0.12, -0.1 * tall, 0.1), hole, V(*at) + turn_ @ V(-0.1, -0.1 * tall, -0.08), V(*at)]
    string = panel(tube([V(*q[1:]) for q in curve([(i, *q) for i, q in enumerate(loop)], 0.2)], 0.028, "rope", exact=5), 80)
    says = lines(text(PRICE, 40, 0.46), text("NO REFUNDS", 13, 0.42), gap=0.5)
    middle = V(*at) + turn_ @ V(0, -0.9 * tall, 0.1 * wide * 0.3)
    return [card, string], stamp(says, middle, turn_ @ V(-1, 0, 0), turn_ @ V(0, 1, 0), wide * 0.84, (0.55, 0.04, 0.03), 1.2, on="sheet")


def arm_and_fist(s, shoulder, elbow, wrist, k):
    """One arm, from the shoulder to a fist with the thumb across the front of it, all one skin. `k`: how big the hand is."""
    d = (wrist - elbow).normalized()
    up = V(0, 1, 0)
    up = (up - d * up.dot(d)).normalized()
    inward = V(-s, 0, 0)
    inward = (inward - d * inward.dot(d) - up * inward.dot(up)).normalized()
    at = lambda f, i, u: wrist + (d * f + inward * i + up * u) * k
    turn_ = Matrix((d, inward, up)).transposed()
    arm = Lump().add(cone(shoulder, elbow, 3.1, 2.4)).add(cone(elbow, wrist, 2.3, 1.45), 0.8).add(egg(elbow.lerp(wrist, 0.27), 2.7), 1.6).add(egg(elbow + V(0, -0.7, -0.5), 1.9), 0.8)
    for i in (-1, 1):  # the two bones, where they show at the wrist
        arm.add(egg(at(-0.35, -0.35, i * 0.62), 0.5 * k), 0.5)
    arm.add(egg(at(1.0, 0.35, 0), tuple(q * k for q in (1.5, 0.85, 1.35)), turn_), 1.0)
    for i, (ahead, u, r) in enumerate(((3.5, 1.27, 0.5), (3.68, 0.42, 0.52), (3.5, -0.42, 0.49), (3.15, -1.2, 0.44))):
        knuckle, bend, last, tip = at(ahead, -0.42, u), at(ahead + 0.42, 1.3, u * 0.97), at(ahead - 0.72, 1.82, u * 0.94), at(ahead - 1.15, 1.0, u * 0.94)
        arm.add(cone(at(0.6, -0.1, u * 0.55), knuckle, 0.72 * k, 0.5 * k), 0.5).add(egg(knuckle, (r + 0.06) * k), 0.3)
        finger = Lump().add(cone(knuckle, bend, r * k, (r - 0.03) * k)).add(cone(bend, last, (r - 0.02) * k, (r - 0.07) * k), 0.1).add(cone(last, tip, (r - 0.07) * k, (r - 0.1) * k), 0.1)
        arm.add(finger, 0.09)
        if i:
            between = lambda f, j: at(f, j, (u + (1.27, 0.42, -0.42, -1.2)[i - 1]) / 2)
            arm.cut(cone(between(3.75, -0.95), between(4.25, 1.3), 0.1 * k), 0.16)
    thumb = Lump().add(cone(at(0.8, 0.6, 1.0), at(2.3, 1.45, 1.65), 0.78 * k, 0.6 * k)).add(cone(at(2.3, 1.45, 1.65), at(3.35, 2.25, 0.95), 0.52 * k, 0.47 * k), 0.15).add(cone(at(3.35, 2.25, 0.95), at(3.5, 2.42, -0.25), 0.47 * k, 0.36 * k), 0.12)
    arm.add(thumb, 0.14)
    for q in (0.85, 1.05, 1.25):  # creases over the joint
        arm.cut(cone(at(3.0 + 0.1 * q, 2.98, q - 0.1), at(3.6 + 0.1 * q, 2.7, q - 0.1), 0.02 * k), 0.12)
    ends = np.array([tuple(q) for q in (shoulder, elbow, at(5, 3, 2), at(5, -1, -2), at(0, 2, 2))])
    skin = arm.mesh(tuple(ends.min(0) - 4), tuple(ends.max(0) + 4), 0.15, "living", rough=0.035, seed=6 + s)
    panel(skin, 180)
    nail_ = [at(3.62, 2.72, y) + (d * x * 0.24 + inward * (0.06 - 0.2 * x * x)) * k for y in (0.06, -0.2, -0.5) for x in (-1, -0.4, 0.4, 1)]
    return skin, panel(hull(nail_ + [q - inward * 0.14 * k for q in nail_], "nail"), 50)


def souvenir(put):
    """The mask: thin plastic pressed over a mould by somebody who had had one described to him. Slots, not holes; a smile; the
    city's name for itself along the top; elastic; and the price."""
    wide, tall, mid = 3.35, 4.2, 63.55

    def at(x, y):
        u, v = x / wide, (y - mid) / tall
        z = 5.35 - 2.7 * abs(u) ** 2.4 - 0.55 * max(0, v) ** 2 - 0.5 * max(0, -v) ** 2.2
        z += 0.62 * math.exp(-(x / 0.62) ** 2) * math.exp(-((y - 63.3) / 1.25) ** 2)  # a nose
        z += 0.16 * math.exp(-((abs(x) - 1.3) / 0.75) ** 2 - ((y - 65.75) / 0.3) ** 2)  # brows
        z += 0.16 * math.exp(-((math.hypot(x / 1.5, (y - 61.35) / 0.95) - 1) / 0.2) ** 2)  # a rim round the mouth
        z -= 0.24 * math.exp(-((math.hypot((abs(x) - 1.35) / 1.0, (y - 64.7) / 0.72) - 1) / 0.25) ** 2)
        return V(x, y, z)
    nx, ny = 76, 104
    shell = sheet([[at(lerp(-wide, wide, i / nx), lerp(mid - tall, mid + tall, j / ny)) for i in range(nx + 1)] for j in range(ny + 1)], "souvenir")

    def left(p):
        x, y = p[:, 0], p[:, 1]
        w = 1 - 0.16 * np.clip((mid - y) / tall, 0, 1)
        f = 1 - ((np.abs(x) / (wide * w)) ** 2.5 + np.abs((y - mid) / tall) ** 2.5) ** 0.4
        eye = np.hypot((np.abs(x) - 1.35) / 0.82, (y - 64.7 - 0.12 * (np.abs(x) - 1.35)) / 0.46) - 1
        f = np.minimum(f, eye * 0.5)
        def slot(cx, cy, w_, h):
            """A hole with round ends."""
            return np.hypot(np.abs(x) - cx, np.maximum(0, np.abs(y - cy) - h)) - w_
        for cx, cy, h in ((0.3, 61.3, 0.42), (0.87, 61.42, 0.36), (1.9, 62.6, 0.4), (2.4, 62.85, 0.34)):
            f = np.minimum(f, slot(cx, cy, 0.13, h))
        return f
    parts = [sewn(snip(shell, left), 0.13, 5200)]
    # Behind the slots there's nothing to see.
    back = sheet([[at(x, y) - V(0, 0, 0.28) for x in (-2.8, -1.4, 0, 1.4, 2.8)] for y in (60.2, 61, 62, 63.4)], "black")
    parts.append(back)
    band = [V(*q[1:]) for q in curve([(0, -3.2, 64.6, 2.75), (1, -3.75, 64.7, 0.6), (2, -3.1, 64.9, -2.9), (3, 0, 65.0, -5.0), (4, 3.1, 64.9, -2.9), (5, 3.75, 64.7, 0.6), (6, 3.2, 64.6, 2.75)], 0.2)]
    parts.append(panel(tube(band, [(0.05, 0.3)] * len(band), "rubber", exact=6), 60))
    for s in (-1, 1):
        parts.append(turned(at(s * 2.98, 64.6) + V(0, 0, -0.1), at(s * 2.98, 64.6) + V(s * 0.16, 0, 0.22), [(0, 0.24), (0.1, 0.24), (0.2, 0.12)], "nickel", 12))
    card, price = tag((3.15, 63.9, 3.0), ry(24) @ rz(5), 1.95)
    parts += card
    # A skyline, and where he's been.
    sky, rng = np.zeros((34, 150)), random.Random(9)
    k = 0
    while k < 150:
        w, h = rng.randint(6, 14), rng.randint(9, 30)
        sky[34 - h:, k:k + w] = 1
        sky[34 - h + 3::4, k + 2:k + w - 1:3] = 0
        k += w + rng.choice((0, 0, 2))
    sky[:, 70:80] = 0
    sky[2:, 71:79] = 1  # theirs is the tall one
    marks = [(text("I WAS HERE", 40, 0.46), (0, 66.2, 5), 3.5, (0.05, 0.1, 0.36)), (sky, (0, 67.12, 5), 2.2, (0.5, 0.09, 0.05))]
    return parts, price, marks


def straw(put):
    """The hat, which was never going to survive the weather."""
    crown = [(66.9, 3.75, 4.75, 4.55, -0.4), (68.6, 3.6, 4.55, 4.35, -0.4), (70.4, 3.3, 4.1, 3.95, -0.4), (71.5, 2.6, 3.2, 3.1, -0.4), (71.9, 1.2, 1.5, 1.5, -0.4), (71.95, 0.05, 0.05, 0.05, -0.4)]
    n = 96
    dent = lambda a, y: -0.55 * ease(70, 71.6, np.array(y)) * math.cos(a) ** 2 - 0.3 * math.exp(-((a - 1.9) / 0.5) ** 2)
    rows = [[ring_(tuple(r), math.tau * i / n, 0.04 * (i % 2) + float(dent(math.tau * i / n, r[0]))) for i in range(n + 1)] for r in curve(crown, 0.28)]
    low = lambda a, t: 0.55 * t * math.sin(2 * a + 0.6) - 1.35 * t ** 1.8 * (0.75 + 0.35 * math.sin(3 * a + 1) + 0.25 * math.cos(a)) + 0.12 * t * math.sin(9 * a)
    brim = [[ring_((66.9 + low(a, t), 3.75, 4.75, 4.55, -0.4), a, 4.6 * t + 0.05 * (i % 2)) for i, a in enumerate(math.tau * k / n for k in range(n + 1))] for t in (j / 22 for j in range(23))]
    brim = snip(sheet(brim, "straw"), lambda p: (4.45 - 0.5 * ragged(np.arctan2(p[:, 0], p[:, 2]) * 8, 31, 1.5, 0.5)) - (np.hypot(p[:, 0] / 3.75, (p[:, 2] + 0.4) / 4.65) - 1) * 4.2)
    band = panel(tube([ring_((67.45, 3.74, 4.72, 4.52, -0.4), math.tau * k / 60, 0.1) for k in range(61)], [(0.07, 0.55)] * 61, "nylon", exact=6), 60)
    return [moved(o, rot=rx(-3) @ rz(-5), about=(0, 67, 0), by=(0, 1.25, -0.1)) for o in (sewn(sheet(rows, "straw"), 0.14, 2600), sewn(brim, 0.16, 4200), band)]


def sandal(s, x):
    """A white sock, wet through, and a sandal over it."""
    k = 1.26
    foot = Lump().add(cone((x, 3.4, -0.7), (x, 8, -0.8), 1.75, 2.2)).add(egg((x, 2.6, -1.9), (1.8, 2.2, 1.95)), 0.7).add(cone((x, 4.4, 0.2), (x, 2.3, 5.4), 1.9, 1.45), 0.9).add(egg((x + 0.2 * s, 2.0, 7.2), (2.2, 1.15, 2.4)), 0.8)
    sole = lambda p: np.maximum.reduce([foot(np.stack([p[:, 0], np.full(len(p), 2.1, np.float32), p[:, 2]], -1)) - 0.3, p[:, 1] - 1.35, -p[:, 1]])
    cut = Lump().add(foot).cut(lambda p: p[:, 1] - 1.3, 0.05)
    sock = cut.mesh((x - 4, 0.9, -5), (x + 4, 10, 11), 0.17, "sock", 3200, rough=0.12, seed=4 + s)
    parts = [sock, Lump().add(sole).mesh((x - 4, -0.4, -5), (x + 4, 1.8, 11), 0.16, "rubber", 1000)]
    for z, y, w in ((6.4, 3.6, 0.62), (3.6, 4.4, 0.55)):
        way = [V(x + q * 2.9, 1.2 + (y - 0.6) * math.cos(q * math.pi / 2) ** 0.6, z) for q in np.linspace(-1, 1, 17)]
        parts.append(panel(tube(laid(way, sock, 0.1), [(0.12, w)] * 17, "leather", exact=8), 60))
    heel = [V(x + 2.6 * math.sin(a), 3.1 + 0.9 * math.cos(a), -1.6 - 2.9 * math.cos(a)) for a in np.linspace(-2.1, 2.1, 23)]
    parts.append(panel(tube(laid(heel, sock, 0.1), [(0.12, 0.45)] * 23, "leather", exact=8), 60))
    for o in parts:
        thin(o, 3200)
    return parts


def stranger():
    shape = Shape(legs=1.1, torso=1.1, hips=1.16, wide=1.34, lean=9, head=1.14, nod=5)
    body.use(shape)
    put, big, prints = shape.torso, 1.5, []

    # The arms, half way between hanging and a punch, so they can go either way.
    arms, limbs = {}, Lump()
    for s in (-1, 1):
        shoulder = put((s * 7.7, 55.4, -0.6))
        wrist = shoulder + V(s * 0.5, -7.5, 16.5)
        arms[s] = shoulder, reach(shoulder, wrist, 14.5, 13, (s * 0.8, -1, -0.4)), wrist
        limbs.add(cone(shoulder, arms[s][1], 3.1, 2.5)).add(cone(arms[s][1], wrist, 2.5, 1.5))

    t = Lump().add(body.body_egg((0, 51.0, -0.6), (9.3, 9.0, 6.4))).add(body.body_egg((0, 42.5, 1.3), (8.9, 7.8, 6.7)), 3).add(body.body_egg((0, 36.5, 0.1), (9.0, 5.4, 6.2)), 2.5)
    for s in (-1, 1):
        t.add(body.body_cone((s * 1.2, 60.5, -1.4), (s * 6.9, 56.6, -0.9), 2.7, 2.5), 1.6).add(egg(arms[s][0], 3.4), 1.8).add(body.body_egg((s * 3.4, 52.6, 3.6), (3.9, 2.9, 2.0)), 1.6)
    sleeves = Lump()
    for shoulder, elbow, _ in arms.values():
        sleeves.add(cone(shoulder, elbow, 3.7, 4.0), 0.6)
    lo, hi = (-24, 28, -14), (24, 72, 26)
    under = Lump().add(t).add(limbs, 0.8).mesh(lo, hi, 0.4, "living", grow=0.1)
    shirt = Lump().add(t).add(sleeves, 1.0).mesh(lo, hi, 0.4, "print", grow=0.55)

    def cut_shirt(p):
        q = upright(p)
        neck = np.hypot(q[:, 0], q[:, 2] + 1.0) - 3.5
        f = np.where(q[:, 1] > 56.5, neck, 9)
        f = np.minimum(f, np.where(q[:, 2] > 0, np.abs(q[:, 0] - 0.2) + 0.02 - 2.5 * ease(52.5, 58.5, q[:, 1]), 9))
        for shoulder, elbow, wrist in arms.values():
            a, b = np.array(shoulder), np.array(elbow)
            d = (b - a) / np.linalg.norm(b - a)
            u = (p - a) @ d
            off = np.linalg.norm(p - a - u[:, None] * d, axis=1)
            f = np.where((off < 6) & (u > 4), np.minimum(f, 11.4 - u), f)
        return np.minimum(f, q[:, 1] - 34.2 + 0.5 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 3))
    shirt = drape(snip(shirt, cut_shirt), [under], lambda p: (lambda q: ease(54.5, 57, q[:, 1]) * (np.abs(q[:, 0]) < 8))(upright(p)), 44, 0.05, 1.6)

    # What shows of him, apart from his neck, which comes with the head.
    bare, nails = [], []
    for s, (shoulder, elbow, wrist) in arms.items():
        whole, nail_ = arm_and_fist(s, shoulder, elbow, wrist, big)
        bare.append(snip(whole, lambda p, a=np.array(shoulder), d=np.array((elbow - shoulder).normalized()): (p - a) @ d - 7.0))
        nails.append(nail_)

    legs = Lump()
    for s in (-1, 1):
        legs.add(cone(put((s * 4.0, 34, 0)), put((s * 4.7, 20, 0.7)), 4.6, 3.0), 0.7).add(cone(put((s * 4.7, 20, 0.7)), put((s * 4.75, 4, -0.7)), 2.6, 1.8), 0.8).add(egg(put((s * 4.8, 14, -0.9)), (2.7, 5.0, 2.8)), 1.0).add(egg(put((s * 4.7, 20, 1.5)), 2.6), 0.8)
    skin = legs.mesh((-14, 2, -9), (14, 30, 9), 0.28, "living", rough=0.03, seed=7)
    floor = put((0, 12.6, 0)).y
    snip(skin, lambda p: np.minimum(p[:, 1] - floor + 5, 27.5 - p[:, 1]))
    socks = legs.mesh((-14, 2, -9), (14, 20, 9), 0.26, "sock", grow=0.2)
    snip(socks, lambda p: np.minimum(np.where(p[:, 0] > 0, floor - 3.6, floor) - p[:, 1], p[:, 1] - 6.4))  # one's come down
    p = spots(socks)
    top = np.where(p[:, 0] > 0, floor - 3.6, floor)
    ruck = 0.16 * np.sin((top - p[:, 1]) * np.where(p[:, 0] > 0, 5.0, 2.2) + 1.4 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 2)) * np.where(p[:, 0] > 0, 1.5, 0.6) + 0.16 * (top - p[:, 1] < 1.1)
    mid = np.where(p[:, 0] > 0, put((4.75, 9, 0)).x, put((-4.75, 9, 0)).x)
    way = np.stack([p[:, 0] - mid, 0 * mid, p[:, 2] + 0.6], -1)
    put_back(socks, p + way / np.linalg.norm(way, axis=1, keepdims=True) * ruck[:, None])
    seat = Lump().add(body.body_egg((0, 37.0, 0.1), (9.0, 5.2, 6.2))).add(legs, 1.0)
    shorts = seat.mesh((-15, 16, -11), (15, 48, 11), 0.4, "shorts", grow=0.7)
    snip(shorts, lambda p: np.minimum(put((0, 41, 0)).y - p[:, 1], p[:, 1] - 23.5 - 0.3 * np.sin(p[:, 0] * 2)))
    drape(shorts, [legs.mesh((-14, 2, -9), (14, 43, 9), 0.4, "living", grow=0.1)], lambda p: ease(36, 40, p[:, 1]), 40, 0.07, 1.6)
    feet = []
    for s in (-1, 1):
        feet += bind(sandal(s, put((s * 4.75, 0, 0)).x), lambda p, n="LR"[s > 0]: {"Shin" + n: smooth(3, 6, p.y), "Foot" + n: 1 - smooth(3, 6, p.y)})

    # A collar that lies open, and buttons, one of them in the wrong hole.
    collars = []
    for s in (-1, 1):
        rows = []
        for j in range(16):
            y = lerp(52.6, 58.6, j / 15)
            w = 0.2 + 2.9 * math.sin(math.pi * min(1, j / 13) * 0.62)
            rows.append([q + V(0, 0, h) for q, h in zip(laid([put((0.2 + s * (2.5 * float(ease(52.5, 58.5, np.array(y))) + w * u), y, 8 - u)) for u in (0, 0.35, 0.7, 1)], under, 1.05), (0, 0.24, 0.2, 0.06))])
        collars.append(sewn(sheet(rows, "print"), 0.12, 500))
    rows = [[ring_((57.8 + u, 3.9, 3.6, 3.9, -1.0), lerp(0.75, math.tau - 0.75, k / 40), o) for k in range(41)] for u, o in ((0, 0.4), (0.7, 0.2), (1.1, 0.3), (1.1, 0.7), (0.5, 1.3), (-0.4, 2.2), (-1.2, 2.9))]
    collars.append(sewn(sheet([[put(q) for q in r] for r in rows], "print"), 0.12, 900))
    placket = laid([put((0.35, lerp(52.4, 35.2, k / 20), 9.5)) for k in range(21)], shirt, 0.1)
    front_ = [panel(tube(placket, [(0.75, 0.07)] * 21, "print", up=(0, 0, 1), exact=6), 60)]
    for k, y in enumerate((50.8, 47.4, 44.0, 36.6)):
        q = laid([put((0.35, y, 9.5))], shirt, 0.18)[0]
        front_.append(turned(q, q + V(0, 0, 0.16), [(0, 0.36), (0.1, 0.36), (0.16, 0.22)], "sock", 12))
    # A pocket with the whole city in it, folded wrong.
    pocket = [laid([put((lerp(3.0, 7.2, a), y, 9)) for a in (0, 0.25, 0.5, 0.75, 1)], shirt, 0.22 if y < 53 else 0.42) for y in (48.6, 49.6, 50.8, 52.0, 53.1)]
    front_.append(sewn(sheet(pocket, "print"), 0.12, 300))
    mouth = [q + V(0, -0.6, -0.12) for q in pocket[-1]]
    for i, (rise, tip, back) in enumerate(((4.6, 0.5, 0.28), (4.0, -0.5, 0.1))):
        chart = [[mouth[a] + V(0, rise * u + tip * (a - 2) / 2 * u, (0.22 if (a + i) % 2 else -0.02) + 0.5 * u * u - back) for a in range(5)] for u in (0, 0.33, 0.66, 1)]
        front_.append(panel(sewn(sheet(chart, "map"), 0.05, 200), 20))

    # The bum bag, worn in front, over the shirt, with everything in it.
    around_ = lambda a, y, out: put(ring_((y, 7.9, 7.4, 6.6, 0.3), a, out))
    belt = laid([around_(math.tau * k / 72, 40.2 - 1.0 * math.cos(math.tau * k / 72), 2) for k in range(73)], shirt, 0.16)
    hips_ = [panel(tube(belt, [(0.09, 0.55)] * 73, "webbing", exact=6), 60)]
    at = laid([put((-0.6, 38.9, 12))], shirt, 0.2)[0]
    pouch = Lump().add(lambda p: (lambda q: np.linalg.norm(np.maximum(np.abs(q) - np.array((2.9, 1.15, 0.7)), 0), axis=1) - 0.95 + 0.12 * np.sin(q[:, 0] * 2.4 + q[:, 1]) * (np.abs(q[:, 1]) < 1.6))((p - np.array(at) - np.array((0, 0, 1.1))) ))
    hips_.append(pouch.mesh(tuple(at + V(-6, -4, -2)), tuple(at + V(6, 4, 5)), 0.16, "nylon", 2200))
    for y, w in ((0.75, 3.1), (-0.55, 2.7)):
        line = laid([at + V(x * w, y - 0.06 * x * x, 4) for x in np.linspace(-1, 1, 15)], hips_[-1] if y > 0 else hips_[1], 0.03)
        hips_.append(panel(tube(line, [(0.05, 0.12)] * 15, "nickel", exact=6), 60))
        hips_.append(box(line[-2] + V(0.1, -0.4, 0.12), (0.2, 0.7, 0.06), "nickel", edge=0.05))

    # And a camera, which can't have been any good since he went in the water.
    c = laid([put((1.0, 45.6, 12))], shirt, 0.3)[0] + V(0, 0, 0.9)
    lean_ = rx(-6) @ rz(-7)
    cam = [box((0, 0, 0), (5.4, 3.1, 1.5), "moulded", edge=0.3), box((0, 1.65, 0), (5.0, 0.5, 1.3), "nickel", edge=0.14), box((-0.1, 2.15, 0.05), (1.7, 0.7, 1.2), "nickel", edge=0.15), box((-0.1, 2.15, 0.67), (1.1, 0.42, 0.06), "glass", edge=0.02),
           turned((0, -0.05, 0.7), (0, -0.05, 2.2), [(0, 1.32), (0.3, 1.32), (0.36, 1.18), (1.2, 1.18), (1.25, 1.24), (1.45, 1.24), (1.5, 1.0), (1.25, 0.84)], "nickel", 28), blob(V(0, -0.05, 1.86), (0.86, 0.86, 0.25), "glass", 20),
           turned((1.9, 1.85, 0), (1.9, 2.25, 0), [(0, 0.5), (0.34, 0.5), (0.4, 0.42)], "nickel", 18), turned((-1.95, 1.85, 0), (-1.95, 2.2, 0), [(0, 0.42), (0.3, 0.42), (0.35, 0.34)], "nickel", 18)]
    cam = [moved(moved(o, rot=lean_), by=c) for o in cam]
    for s in (-1, 1):
        run = [put(q) for q in ((s * 3.0, 47.2, 9), (s * 3.6, 50, 9.5), (s * 4.2, 53, 9), (s * 4.5, 56, 6), (s * 4.5, 58.2, 2), (s * 3.9, 59, -2.5), (0, 59, -5.5))]
        run = laid([V(*q[1:]) for q in curve([(i, *q) for i, q in enumerate(run)], 0.12)], under, 1.3)
        run = [c + lean_ @ V(s * 2.75, 1.2, 0), *run]
        cam.append(panel(tube(run, [(0.3, 0.05)] * len(run), "leather", up=(0, 1, 1), exact=6), 60))

    # The head's an ordinary one. It's what's in front of it.
    head, skull = face(wide=1.12, old=0.7, hair="hair_dark", seed=9)
    head += combed(skull, "hair_dark")
    mask, price, marks = souvenir(put)
    lid = straw(put)
    head += bind(mask + lid, "Head")
    turn_, to = shape.face, lambda q: shape.head(q)
    prints = [stamp(m, to(q), turn_ @ V(-1, 0, 0), turn_ @ V(0, 1, 0), w * shape.big, colour, 3) for m, q, w, colour in marks]
    price["right"], price["up"] = np.array(turn_ @ V(*price["right"])), np.array(turn_ @ V(*price["up"]))
    price["centre"], price["width"] = np.array(to(price["centre"])), price["width"] * shape.big
    prints.append(price)

    def on_shirt(q, p):
        w, out = on_trunk(q), {}
        near = np.minimum.reduce([cone(a, b, 0)(p) for a, b, _ in arms.values()])
        for s, (shoulder, elbow, wrist) in arms.items():
            a = np.array((elbow - shoulder).normalized())
            n = "R" if s > 0 else "L"
            up = ease(-2.5, 5.0, (p - np.array(shoulder)) @ a) * ease(7.0, 4.4, near) * (p[:, 0] * s > 0)
            fore = up * ease(-2.8, 2.8, (p - np.array(elbow)) @ np.array(((wrist - elbow).normalized() + V(*a)).normalized()))
            out.update({"Arm" + n: up - fore, "Fore" + n: fore})
        left = 1 - sum(out.values())
        return {**{k: v * left for k, v in w.items()}, **out}
    weigh(sewn(shirt, 0.18, 11000), on_shirt)
    for s, whole, nail_ in zip(arms, bare, nails):
        _, elbow, wrist = (np.array(q) for q in arms[s])
        n = "R" if s > 0 else "L"

        def on_arm(q, p):
            w = on_shirt(q, p)
            hand = ease(-1.8, 1.8, (p - wrist) @ ((wrist - elbow) / np.linalg.norm(wrist - elbow)))
            return {"Arm" + n: w["Arm" + n] * (1 - hand), "Fore" + n: (1 - w["Arm" + n]) * (1 - hand), "Hand" + n: hand}
        weigh(thin(whole, 7000), on_arm)
        weigh(nail_, lambda q, p: {"Hand" + n: np.ones(len(p))})
    weigh(sewn(shorts, 0.2, 5000), on_legs)
    weigh(thin(skin, 4000), on_legs)
    weigh(sewn(socks, 0.12, 3000), on_legs)
    for o in (*front_, *cam):
        weigh(o, lambda q, p: on_trunk(q))
    bind(collars, "Chest")
    for o in hips_:
        weigh(o, lambda q, p: {"Hips": np.ones(len(p))})
    bpy.data.objects.remove(under)
    worn = fixed([shirt, *collars, *bare, *nails, shorts, skin, socks, *front_, *cam, *hips_])
    joints = {}
    for s, (shoulder, elbow, wrist) in arms.items():
        n = "R" if s > 0 else "L"
        joints.update({"Arm" + n: ("Chest", shoulder, elbow), "Fore" + n: ("Arm" + n, elbow, wrist), "Hand" + n: ("Fore" + n, wrist, wrist + (wrist - elbow).normalized() * 5)})
    whole = [*worn, *feet, *head]
    for o in whole:
        for slot in o.material_slots:
            wet = SOAKED.get(slot.material.name.split(".")[0])
            if wet:
                slot.material = material(wet)
    assemble("Stranger", whole, shape, prints, stand=(0, 0), real=True, joints=joints)


ALL = {"stranger": stranger}


def fists():
    parts = []
    for s in (-1, 1):
        parts += arm_and_fist(s, V(s * 9, -3, -23), V(s * 9, -6, -13), V(s * 6, 0, 0), 1.5)
    preview("Fists", parts, ((0, 0.1, 1), (1, 0.2, 0.25), (-0.6, 0.9, 0.8)), 640)


ALL["fists"] = fists
