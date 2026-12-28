"""Your heart, and the left hand holding it. The heart is one skin with blend shapes for each part of a beat."""
from lib import *
from remains import blob


def smooth(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def morph(obj, name, fn):
    """A blend shape: `fn` maps a point (game axes) to where it goes."""
    if not obj.data.shape_keys:
        obj.shape_key_add(name="Basis")
    key = obj.shape_key_add(name=name)
    for i, v in enumerate(obj.data.vertices):
        key.data[i].co = B(fn(V(-v.co.x, v.co.z, -v.co.y)))


def heart():
    aorta = [(0.05, 0.9, 0.1), (-0.05, 2.0, 0.05), (0.05, 2.9, 0.05), (0.55, 3.45, 0.15), (1.2, 3.35, 0.35), (1.55, 2.75, 0.5)]
    lung = [(0.5, 0.8, -0.75), (0.75, 1.7, -0.75), (1.15, 2.3, -0.4), (1.95, 2.45, 0.05)]
    cava = [(-1.25, 1.2, 0.15), (-1.35, 2.3, 0.15), (-1.4, 3.3, 0.1)]
    shapes = [
        blob((0, -0.2, 0), (1.72, 1.8, 1.5), "heart", 16), blob((0.5, -1.3, -0.1), (1.25, 1.35, 1.12), "heart", 16), blob((0.85, -2.15, -0.12), (0.66, 0.75, 0.62), "heart", 16),
        blob((-0.72, -0.35, -0.6), (1.15, 1.45, 0.98), "heart", 16),
        blob((-1.3, 1.15, 0.05), (0.95, 0.85, 0.95), "heart", 16), blob((1.2, 1.2, 0.25), (0.9, 0.7, 0.9), "heart", 16),
        blob((-1.35, 0.95, -0.85), (0.55, 0.42, 0.4), "heart", 16), blob((1.5, 1.05, -0.65), (0.5, 0.34, 0.36), "heart", 16),
        tube(aorta, [0.62, 0.55, 0.56, 0.55, 0.5, 0.46], "heart", exact=14), tube(lung, [0.55, 0.5, 0.46, 0.42], "heart", exact=14), tube(cava, [0.42, 0.38, 0.4], "heart", exact=14),
    ]
    for x, z in ((0.3, 0.05), (0.72, 0.15), (1.1, 0.25)):
        shapes.append(tube([(x, 3.3, z), (x + 0.08, 4.15, z)], [0.24, 0.22], "heart", exact=10))
    body = panel(fuse(shapes, "Heart", 0.075, 9000, 12, "heart", displace=0.03), 180)

    def near(line, r):
        pts = [V(*p) for p in line]
        return lambda c: any((c - pts[k].lerp(pts[k + 1], max(0, min(1, (c - pts[k]).dot(pts[k + 1] - pts[k]) / (pts[k + 1] - pts[k]).length_squared)))).length < r for k in range(len(pts) - 1))

    def above(y, test):
        return lambda c: c.y > y and test(c)
    paint(body, "artery", above(1.75, near(aorta, 0.75)))
    paint(body, "artery", above(1.55, near(lung, 0.66)))
    paint(body, "artery", lambda c: c.y > 3.6)
    paint(body, "vein", above(1.9, near(cava, 0.55)))

    # Coronary arteries and veins, laid over the surface, with fat in the grooves between.
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    rng = random.Random(11)

    def on_surface(p, lift):
        hit, normal, *_ = bvh.find_nearest(B(p))
        hit += normal * lift
        return V(-hit.x, hit.z, -hit.y)

    extras = []

    def vessel(line, r, mat, branches=0):
        pts = []
        for a, b in zip(line, line[1:]):
            for k in range(4):
                p = V(*a).lerp(V(*b), k / 4) + V(rng.uniform(-0.07, 0.07), rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05))
                pts.append(on_surface(p, r * 0.3))
        pts.append(on_surface(V(*line[-1]), 0))
        extras.append(tube(pts, [r * lerp(1, 0.35, k / (len(pts) - 1)) for k in range(len(pts))], mat, exact=8))
        panel(extras[-1], 90)
        for _ in range(branches):
            k = rng.randrange(2, len(pts) - 2)
            side = rng.choice((-1, 1))
            a = pts[k]
            vessel([a, a + V(side * 0.45, -0.35, 0), a + V(side * rng.uniform(0.6, 1.0), -rng.uniform(0.6, 1.1), 0)], r * 0.55, mat)

    vessel([(0.35, 0.95, -1.5), (0.35, 0.1, -1.7), (0.6, -0.9, -1.5), (0.85, -2.0, -0.95), (0.9, -2.8, -0.2)], 0.13, "artery", 2)
    vessel([(0.55, 0.8, -1.5), (0.6, 0.0, -1.6), (0.85, -0.9, -1.35), (1.1, -1.8, -0.8)], 0.1, "vein", 1)
    vessel([(0.1, 0.9, -1.4), (-0.9, 0.55, -1.5), (-1.7, 0.4, -0.6), (-1.8, 0.0, 0.3)], 0.12, "artery", 1)
    vessel([(0.7, 0.9, -1.2), (1.6, 0.55, -0.7), (1.8, 0.3, 0.3)], 0.1, "artery", 1)
    vessel([(-1.6, 0.1, -0.7), (-1.2, -0.9, -1.2), (-0.4, -1.7, -1.2)], 0.08, "vein", 0)
    for _ in range(15):
        t = rng.random()
        line = rng.choice((((0.35, 0.95, -1.5), (0.6, -0.9, -1.5)), ((0.1, 0.8, -1.5), (-1.7, 0.45, -0.7)), ((0.6, 0.85, -1.3), (1.75, 0.45, 0.1))))
        p = on_surface(V(*line[0]).lerp(V(*line[1]), t) + V(rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 0), -0.02)
        s = rng.uniform(0.12, 0.24)
        extras.append(blob(p, (s * 1.3, s, s * 0.8), "fat", 8))
    for end, before, r in ((aorta[-1], aorta[-2], 0.36), (lung[-1], lung[-2], 0.32), (cava[-1], cava[-2], 0.3)):
        d = (V(*end) - V(*before)).normalized()
        extras.append(cyl(V(*end) + d * 0.0, V(*end) + d * 0.08, r, "black", 16))
        extras.append(ring(V(*end) + d * 0.03, d, r * 1.12, 0.1, "wound"))
    body = join([body, *extras], "Heart")

    axis = lambda y: V(lerp(0.0, 0.55, smooth(0.5, -2.2, y)), y, -0.05)

    def towards_axis(p, w, x, z, twist=0.0, up=0.0):
        a = axis(p.y)
        d = p - a
        t = twist * w
        c, s = math.cos(t), math.sin(t)
        d = V(d.x * c - d.z * s, 0, d.x * s + d.z * c)
        return V(a.x + d.x * lerp(1, x, w), p.y + up * w, a.z + d.z * lerp(1, z, w))

    def ventricles(p):
        w = smooth(1.0, -0.3, p.y)
        return towards_axis(p, w, 0.8, 0.82, twist=0.32 * smooth(0.6, -2.4, p.y), up=0.3 * smooth(0, -2.6, p.y))

    def atria(p):
        w = smooth(0.4, 1.0, p.y) * smooth(2.1, 1.6, p.y) * smooth(0.55, 0.95, abs(p.x))
        c = V(-1.25 if p.x < 0 else 1.2, 1.0, 0.1)
        return p.lerp(c, 0.3 * w)

    def vessels(p):
        w = smooth(1.7, 2.3, p.y)
        lines = (aorta, lung, cava)
        best = min((V(*q) for line in lines for k in range(len(line) - 1) for q in [V(*line[k]).lerp(V(*line[k + 1]), t / 4) for t in range(5)]), key=lambda q: (q - p).length)
        return p + (p - best) * 0.32 * w

    def squeeze(p):
        w = smooth(1.6, 0.2, p.y)
        dent = 1 - 0.12 * math.cos(p.y * 5.5) * w  # finger-shaped dents
        q = towards_axis(p, w, 0.66 * dent, 0.7 * dent)
        q.y += -0.35 * smooth(-0.5, -2.8, p.y) + 0.2 * smooth(0.6, 2.0, p.y)
        up = smooth(0.4, 1.0, p.y) * smooth(2.4, 1.6, p.y)
        return V(q.x * (1 + 0.1 * up), q.y, q.z * (1 + 0.1 * up))

    def sag(p):
        w = smooth(1.5, -2.5, p.y)
        return V(p.x * (1 + 0.1 * w) + 0.25 * w, p.y * 0.93 - 0.15 * w, p.z * (1 - 0.07 * w))

    for name, fn in (("Ventricles", ventricles), ("Atria", atria), ("Vessels", vessels), ("Squeeze", squeeze), ("Sag", sag)):
        morph(body, name, fn)

    grip = Hand((0.15, -1.05, 0), (0.25, -1, 0.1), (-0.5, -0.45, 1), (1, 0, 0.35), (1.55, 1.72), (-3.4, -3.4, 3.0), (-11.0, -11.0, -5.5), sweep=(158, 166, 162, 150), start=42,
                thumb=(-50, -128), thumb_rise=1.9, scale=0.98, spread=0.05)
    hand = join(grip.build("heart hand", 3600, sewn="rotskin_b"), "HeartHand")
    grip.shape_key(hand, "Squeeze", grip.digits(0.38), grip.digits())

    objs = [body, hand]
    path = os.path.join(MODELS, "Heart")
    hand.location.x += 300  # or its shadow is baked into the heart, and the heart's into it
    bake([body], path, 1024, 0.05, 0.7, [], 0.16, dusty=False)
    bake([hand], os.path.join(MODELS, "HeartHand"), 1024, 0.07, 0.8, [], 0.16, dusty=False)
    hand.location.x -= 300
    preview("Heart", objs, (("eye", (-2.5, -4.5, 14), 1), (0.3, 0.45, -1, 0.42), (-1, 0.3, -0.5, 0.42)))
    for o in objs:
        o.data.shape_keys.key_blocks["Squeeze"].value = 1
    preview("HeartSqueezed", objs, ((0.3, 0.45, -1, 0.42), (0.9, 0.3, -0.7, 0.42)))
    for o in objs:
        o.data.shape_keys.key_blocks["Squeeze"].value = 0
    save_blend("Heart")


def ring(centre, direction, radius, thick, mat):
    right, up = frame(direction)
    return tube([centre + right * math.cos(t) * radius + up * math.sin(t) * radius for t in [2 * math.pi * k / 12 for k in range(13)]], thick, mat, exact=8)


ALL = {"heart": heart}
