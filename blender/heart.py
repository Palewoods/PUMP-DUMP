"""Your heart, and the left hand holding it. The heart is one skin with blend shapes for each part of a beat."""
from mathutils import noise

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


class Clasp(Hand):
    """A hand that lies on whatever shape it holds, instead of round an oval. `skins`: that shape at rest and wrung."""

    def hold(self, *skins):
        self.skins, self.found = skins, {}
        return self

    def reach(self, which, turn, along):
        """How far the surface is from the middle of the grip."""
        key = which, round(turn / 6), round(along / 0.15)
        if key not in self.found:
            t = math.radians(key[1] * 6)
            way = self.e1 * math.cos(t) + self.e2 * math.sin(t)
            hit = self.skins[which].ray_cast(B(self.c + self.a * key[2] * 0.15 + way * 6), -B(way), 6)
            self.found[key] = 6 - hit[3] if hit[0] else 0
        return self.found[key]

    def at(self, degrees, out, along, grip=0.0):
        near = [(degrees + d, along + y) for d in (-12, 0, 12) for y in (-0.25, 0, 0.25)]
        rest, wrung = (sum(min(1.62, max(0.45, self.reach(which, *n))) for n in near) / len(near) for which in (0, 1))
        t = math.radians(degrees)
        return self.c + (self.e1 * math.cos(t) + self.e2 * math.sin(t)) * (lerp(rest, wrung, grip) + out) + self.a * along


def pressed(p, axis, digits, sink):
    """A point of the muscle, pushed in by any finger lying on it."""
    for pts, radii in digits:
        for k in range(len(pts) - 1):
            seg = pts[k + 1] - pts[k]
            t = max(0, min(1, (p - pts[k]).dot(seg) / seg.length_squared))
            d, r = (p - pts[k].lerp(pts[k + 1], t)).length, lerp(radii[k], radii[k + 1], t)
            if d < r * 1.7:
                into = axis(p.y) - p
                p = p + into.normalized() * min(sink * (1 - (d / (r * 1.7)) ** 2), into.length * 0.5)
    return p


def spline(points, n=6):
    """Smoothly through every point."""
    p = [V(*q) for q in points]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n
            out.append((p[i] * 2 + (p[i + 1] - p[i - 1]) * t + (p[i - 1] * 2 - p[i] * 5 + p[i + 1] * 4 - p[i + 2]) * t * t + (p[i] * 3 - p[i - 1] - p[i + 1] * 3 + p[i + 2]) * t ** 3) * 0.5)
    return [*out, p[-2]]


# The heart is life size: about five inches from the tip to the top of the arch, three and a half across. Seen from the
# front, which faces you (-z), its tip points down to your right.
AORTA = [(-0.12, 0.7, 0.1), (-0.32, 1.35, 0.0), (-0.3, 1.9, 0.05), (0.08, 2.3, 0.22), (0.6, 2.2, 0.45), (0.85, 1.75, 0.62)]
LUNG = [(0.42, 0.45, -0.7), (0.42, 1.0, -0.8), (0.62, 1.45, -0.62), (1.05, 1.72, -0.25), (1.5, 1.72, 0.1)]
CAVA = [(-1.1, 0.9, 0.2), (-1.14, 1.6, 0.18), (-1.16, 2.1, 0.16)]
# Where the muscle's two halves meet, down the front, and where it meets the chambers above.
SEAM = [(0.55, 0.62, -1.3), (0.5, 0.1, -1.4), (0.56, -0.6, -1.3), (0.72, -1.3, -1.1), (0.86, -1.95, -0.8), (0.95, -2.35, -0.5)]
BELT = [(-1.6, 0.45, 0.2), (-1.4, 0.5, -0.7), (-0.75, 0.58, -1.15), (0.0, 0.62, -1.25), (0.55, 0.64, -1.3), (1.2, 0.6, -0.95), (1.6, 0.52, -0.2)]


def muscle(mat="heart"):
    """Its shape, in one skin, and nothing on it."""
    rows = curve([(-2.62, 0.88, -0.16, 0.12, 0.12), (-2.5, 0.84, -0.16, 0.36, 0.33), (-2.2, 0.75, -0.15, 0.64, 0.57), (-1.7, 0.57, -0.13, 0.99, 0.86), (-1.1, 0.36, -0.1, 1.31, 1.09), (-0.5, 0.19, -0.06, 1.53, 1.23), (0.1, 0.07, -0.02, 1.62, 1.28), (0.55, 0.02, 0, 1.5, 1.18), (0.95, 0, 0, 1.05, 0.9)], 0.12)

    def wall(y, x, z, wide, deep):
        ring = []
        for k in range(48):
            t = math.tau * k / 48
            groove = min(abs((t - math.radians(270 + 20 + 9 * smooth(0.6, -2.4, y)) + math.pi) % math.tau - math.pi), abs((t - math.radians(80) + math.pi) % math.tau - math.pi))
            q = 1 - 0.07 * math.exp(-(groove / 0.17) ** 2) * smooth(-2.6, -1.9, y)
            ring.append((x + math.cos(t) * wide * q, y, z + math.sin(t) * deep * q))
        return ring
    shapes = [
        loft([wall(*r) for r in rows], "heart", 0),
        blob((-1.02, 0.95, 0.05), (0.76, 0.66, 0.84), "heart", 16), blob((0.98, 0.95, 0.35), (0.76, 0.6, 0.76), "heart", 16),
        *(blob(at, r, "heart", 12) for at, r in (((-1.0, 0.98, -0.62), (0.52, 0.42, 0.34)), ((-0.72, 1.12, -0.86), (0.4, 0.32, 0.25)), ((-0.42, 1.2, -0.94), (0.27, 0.23, 0.18)),  # the flap of the right chamber, round the front
                                                 ((1.32, 0.88, -0.42), (0.38, 0.27, 0.34)), ((1.12, 0.86, -0.76), (0.25, 0.2, 0.22)))),
        tube(spline(AORTA), [lerp(0.44, 0.33, k / 30) for k in range(31)], "heart", exact=18), tube(spline(LUNG), [lerp(0.41, 0.31, k / 24) for k in range(25)], "heart", exact=18), tube(spline(CAVA), 0.33, "heart", exact=18),
    ]
    stumps = [((-0.12, 2.3, 0.14), (-0.22, 2.78, 0.1), 0.16), ((0.24, 2.4, 0.28), (0.22, 2.84, 0.27), 0.13), ((0.56, 2.32, 0.42), (0.64, 2.72, 0.44), 0.14)]
    shapes += [tube([a, b], [r * 1.1, r], "heart", exact=12) for a, b, r in stumps]
    return panel(fuse(shapes, "Heart", 0.05, 15000, 7, mat, displace=0.012), 180)


def heart():
    body = muscle()

    lines = {k: spline(v) for k, v in (("aorta", AORTA), ("lung", LUNG), ("cava", CAVA), ("seam", SEAM), ("belt", BELT))}
    far = lambda c, line: min((c - lines[line][k].lerp(lines[line][k + 1], max(0, min(1, (c - lines[line][k]).dot(lines[line][k + 1] - lines[line][k]) / (lines[line][k + 1] - lines[line][k]).length_squared)))).length for k in range(len(lines[line]) - 1))
    lump = lambda c, f: noise.noise((c.x * f, c.y * f, c.z * f))
    # Fat lies in the grooves, thickest where they meet, and thins out over the muscle in lobes.
    fat = lambda c: max(0.3 * smooth(-2.5, 0.4, c.y) + 0.05 - far(c, "seam"), 0.27 - far(c, "belt")) + 0.17 * lump(c, 2.6) + 0.05 * lump(c, 7)
    for v in body.data.vertices:
        c = V(-v.co.x, v.co.z, -v.co.y)
        if c.y < 0.95:
            f = fat(c)
            v.co += v.normal * (smooth(-0.02, 0.16, f) * (0.045 + 0.05 * abs(lump(c, 5.5))))
    body.data.update()
    paint(body, "artery", lambda c: c.y > 1.15 and far(c, "aorta") < 0.62 and far(c, "cava") > 0.42 or c.y > 2.3)
    paint(body, "artery", lambda c: c.y > 0.85 and far(c, "lung") < 0.53 and far(c, "lung") < far(c, "aorta"))
    paint(body, "vein", lambda c: c.y > 1.45 and far(c, "cava") < 0.42)
    paint(body, "fat", lambda c: c.y < 0.95 and fat(c) > 0.03)

    # The vessels that feed it, half sunk in, forking as they go down.
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    rng = random.Random(11)

    def on_surface(p, lift):
        hit, normal, *_ = bvh.find_nearest(B(p))
        hit += normal * lift
        return V(-hit.x, hit.z, -hit.y)

    extras = []

    def vessel(line, r, mat, branches=()):
        pts = spline([on_surface(V(*p) + V(rng.uniform(-0.04, 0.04), 0, 0), 0) for p in line], 5)
        pts = [on_surface(p, r * lerp(0.35, -0.1, k / (len(pts) - 1))) for k, p in enumerate(pts)]
        extras.append(panel(tube(pts, [r * lerp(1, 0.4, k / (len(pts) - 1)) for k in range(len(pts))], mat, exact=8), 90))
        for where, side in branches:
            a = pts[round(where * (len(pts) - 1))]
            long = rng.uniform(0.75, 1.1)
            vessel([a, a + V(side * 0.3 * long, -0.22, 0.02), a + V(side * 0.68 * long, -0.6 * long, 0.12), a + V(side * 0.95 * long, -1.05 * long, 0.3)], r * 0.55, mat, ((0.4, -side),) if r > 0.06 else ())
    vessel(SEAM, 0.075, "artery", ((0.2, 1), (0.36, -1), (0.52, 1), (0.7, -1)))
    vessel([(x + 0.17, y - 0.05, z) for x, y, z in SEAM[:-1]], 0.062, "vein", ((0.3, 1), (0.6, 1)))
    vessel(BELT[3::-1], 0.07, "artery", ((0.4, -1), (0.75, -1)))
    vessel(BELT[4:], 0.06, "artery", ((0.5, 1),))
    vessel([(-1.35, 0.2, -0.75), (-1.05, -0.5, -1.05), (-0.5, -1.2, -1.0), (0.15, -1.8, -0.75)], 0.045, "vein", ((0.5, 1),))

    # Cut ends: a thick pale wall round a dark hole.
    for (a, b), r in ((lines["aorta"][-2:], 0.33), (lines["lung"][-2:], 0.31), (lines["cava"][-2:], 0.33), *(((V(*p), V(*q)), r) for p, q, r in stumps)):
        d = (b - a).normalized()
        extras += [turned(b - d * 0.12, b + d * 0.12, [(0, r * 0.94), (0.14, r * 1.05), (0.2, r * 1.06), (0.24, r * 0.98), (0.235, r * 0.78), (0.1, r * 0.72)], "vein" if a.x < -1 else "artery", 20, 50), cyl(b - d * 0.02, b + d * 0.02, r * 0.74, "black", 16)]
    body = join([body, *extras], "Heart")

    axis = lambda y: V(lerp(0.0, 0.75, smooth(0.5, -2.2, y)), y, -0.08)

    def towards_axis(p, w, x, z, twist=0.0, up=0.0):
        a = axis(p.y)
        d = p - a
        t = twist * w
        c, s = math.cos(t), math.sin(t)
        d = V(d.x * c - d.z * s, 0, d.x * s + d.z * c)
        return V(a.x + d.x * lerp(1, x, w), p.y + up * w, a.z + d.z * lerp(1, z, w))

    def ventricles(p):
        w = smooth(0.8, -0.3, p.y)
        return towards_axis(p, w, 0.8, 0.82, twist=0.32 * smooth(0.5, -2.2, p.y), up=0.28 * smooth(0, -2.4, p.y))

    def atria(p):
        w = smooth(0.4, 0.8, p.y) * smooth(1.7, 1.35, p.y) * smooth(0.45, 0.8, abs(p.x))
        return p.lerp(V(-1.0 if p.x < 0 else 1.0, 0.9, 0.1), 0.26 * w)

    def vessels(p):
        w = smooth(1.2, 1.7, p.y)
        best = min((q for k in ("aorta", "lung", "cava") for q in lines[k]), key=lambda q: (q - p).length)
        return p + (p - best) * 0.3 * w

    def squeeze(p):
        w = smooth(1.2, 0.1, p.y)
        q = towards_axis(p, w, 0.7, 0.72) + palm * 0.3 * w  # crushed back against the palm
        q.y += -0.3 * smooth(-0.5, -2.5, p.y) + 0.16 * smooth(0.5, 1.6, p.y)
        up = smooth(0.4, 0.9, p.y) * smooth(2.0, 1.4, p.y)
        return V(q.x * (1 + 0.1 * up), q.y, q.z * (1 + 0.1 * up))

    def sag(p):
        w = smooth(1.2, -2.3, p.y)
        return V(p.x * (1 + 0.1 * w) + 0.2 * w, p.y * 0.93 - 0.12 * w, p.z * (1 - 0.07 * w))

    # Held out at arm's length: the hand carries straight on from the arm, away from you. The palm is on its left, the
    # fingers go round the far side and come back on the right, and the thumb lies across the front.
    palm, ahead = V(-0.9, -0.25, 0.42).normalized(), V(0.35, 0.35, 0.87).normalized()
    middle, arm = V(0.3, -0.8, 0), V(0.4, 0.5, 0.77).normalized()
    wrist = middle + palm * 1.5 - ahead * 3.3
    grip = Clasp(middle, ahead.cross(palm), palm, ahead, (1.32, 1.5), wrist, wrist - arm * 14, sweep=(170, 180, 186, 186), start=40,
                 thumb=(-48, -142), thumb_rise=1.4, scale=0.98, spread=-0.035)
    bare = [V(-v.co.x, v.co.z, -v.co.y) for v in body.data.vertices]
    faces = [tuple(q.vertices) for q in body.data.polygons]
    grip.hold(*(BVHTree.FromPolygons([B(p) for p in shape], faces) for shape in (bare, [squeeze(p) for p in bare])))
    loose, tight = grip.digits(), grip.digits(1)
    wring = squeeze
    squeeze = lambda p: pressed(wring(p), axis, tight, 0.22)
    for v, p in zip(body.data.vertices, bare):
        v.co = B(pressed(p, axis, loose, 0.1))
    body.data.update()

    for name, fn in (("Ventricles", ventricles), ("Atria", atria), ("Vessels", vessels), ("Squeeze", squeeze), ("Sag", sag)):
        morph(body, name, fn)

    hand = join(grip.build("heart hand", 3600, torn=True), "HeartHand")
    grip.shape_key(hand, "Squeeze", tight, loose)

    objs = [body, hand]
    hand.location.x += 260  # or its shadow is baked into the heart, and the heart's into it
    bake(objs, os.path.join(MODELS, "Heart"), 2048, 0.06, 0.75, [], real=True)
    hand.location.x -= 260
    preview("Heart", objs, (("eye", (-2.5, -4.5, 14), 1), (0.3, 0.45, -1, 0.42), (-1, 0.3, -0.5, 0.42)))
    for o in objs:
        o.data.shape_keys.key_blocks["Squeeze"].value = 1
    preview("HeartSqueezed", objs, ((0.3, 0.45, -1, 0.42), (0.9, 0.3, -0.7, 0.42), (-1, 0.3, -0.5, 0.42)))
    for o in objs:
        o.data.shape_keys.key_blocks["Squeeze"].value = 0
    export(objs, "Heart")
    save_blend("Heart")


ALL = {"heart": heart}
