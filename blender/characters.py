"""The zombie (seen in third person), the hunters, the practice dummy and the bits people come apart into.

The hunters are the freight firm's collectors: a butcher, a soldier, a docker and a fisherman, each built
to be told apart by outline alone.

Characters stand on the origin facing forwards, 72 tall, already holding their gun. The game animates
them by turning the bones.
"""
from lib import *
from remains import blob, bone, limp_hand
from weapons import circle, hammer
from weather import stamp


def smooth(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# bone: (parent, head, tail). L is the character's left, -x.
BONES = {
    "Hips": (None, (0, 36, 0), (0, 41, 0)),
    "Spine": ("Hips", (0, 41, 0), (0, 49, 0)),
    "Chest": ("Spine", (0, 49, 0), (0, 57.5, 0)),
    "Neck": ("Chest", (0, 57.5, 0), (0, 60.5, 0)),
    "Head": ("Neck", (0, 60.5, 0), (0, 70, 0)),
    "Gun": ("Chest", (4, 52, 0), (4, 52, 8)),
    "TailBL": ("Hips", (-5, 34, -5), (-6, 15, -7)), "TailBR": ("Hips", (5, 34, -5), (6, 15, -7)),
    "TailFL": ("Hips", (-5, 34, 5), (-6, 15, 6)), "TailFR": ("Hips", (5, 34, 5), (6, 15, 6)),
}
for side, x in (("L", -1), ("R", 1)):
    BONES["Thigh" + side] = ("Hips", (4.6 * x, 35, 0), (4.9 * x, 19, 0.6))
    BONES["Shin" + side] = ("Thigh" + side, (4.9 * x, 19, 0.6), (4.9 * x, 3.4, -0.6))
    BONES["Foot" + side] = ("Shin" + side, (4.9 * x, 3.4, -0.6), (4.9 * x, 1, 5))


def skeleton(name):
    arm = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(obj)
    activate(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, (parent, head, tail) in BONES.items():
        b = arm.edit_bones.new(bone)
        b.head, b.tail = B(head), B(tail)
        if parent:
            b.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def portrait(name, objs):
    """The face, close to."""
    preview(name + "Face", objs, ((-0.35, 0.02, 1, 0.24), (0.75, 0.05, 0.75, 0.24)), 640, target=(0, 63.5, 2))


def bind(objs, weights):
    """`weights`: a bone name, or a function from a point to {bone: weight}."""
    for obj in objs if isinstance(objs, list) else [objs]:
        for v in obj.data.vertices:
            c = obj.location + v.co
            p = V(-c.x, c.z, -c.y)
            for bone, w in ({weights: 1} if isinstance(weights, str) else weights(p)).items():
                if w > 0.01:
                    group = obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)
                    group.add([v.index], w, "REPLACE")
    return objs


def leg_weights(p):
    s = "L" if p.x < 0 else "R"
    hip = smooth(31, 37, p.y)
    knee = smooth(16.5, 21.5, p.y)
    ankle = smooth(2.5, 5, p.y)
    return {"Hips": hip, "Thigh" + s: (1 - hip) * knee, "Shin" + s: (1 - knee) * ankle, "Foot" + s: 1 - ankle}


def torso_weights(p):
    a, b = smooth(38, 43, p.y), smooth(46, 52, p.y)
    return {"Hips": 1 - a, "Spine": a * (1 - b), "Chest": b}


def assemble(name, parts, extra=(), decals=()):
    """Join the bound parts, bake, attach to a skeleton and export."""
    rig = skeleton("Rig")
    body = join(parts, "Body")
    objs = [body, *extra]
    bake(objs, os.path.join(MODELS, name), 1024, 0.25, 4, list(decals))
    for o in objs:
        o.parent = rig
        mod = o.modifiers.new("rig", "ARMATURE")
        mod.object = rig
    preview(name, objs, ((-0.5, 0.15, 1), (1, 0.2, 0.25), (0.4, 0.2, -1)), 640, pad=0.86)
    portrait(name, objs)
    export(objs, name, rig)
    save_blend(name)


# ---- cloth, and what's inside it ----

def around(row, a, puff=0.0):
    """A point on a body at height row[0], `a` radians round from the front. `row`: (y, half width, front, back[, how
    far forward it leans])."""
    y, w, f, b, *lean = row
    s, c = math.sin(a), math.cos(a)
    box_ = lambda v: math.copysign(abs(v) ** 0.82, v)
    return V(box_(s) * (w + puff), y, box_(c) * ((f if c > 0 else b) + puff) + (lean[0] if lean else 0))


def smoothed(keys, step):
    """`around` rows, evenly spaced; the lean may be left out."""
    return curve([(*k, 0)[:5] for k in keys], step)


def trunk(keys, mat, sides=16, step=1.8, folds=0.0, seed=0):
    """A closed body part, smooth all the way up."""
    rows = smoothed(keys, step)
    ripple = lambda y, a: folds * math.sin(y * 1.3 + 2.2 * math.sin(a * 2 + seed)) * (0.6 + 0.4 * math.sin(a * 3 + seed))
    return panel(loft([[around(r, math.tau * k / sides, ripple(r[0], math.tau * k / sides)) for k in range(sides)] for r in rows], mat, 0), 60)


def shell(keys, gap, mat, thick=0.6, columns=22, step=1.8, puff=None):
    """Cloth wrapped round a body but open down the front. `gap(y)`: radians each side of the middle."""
    rows = smoothed(keys, step)
    verts, n = [], columns
    for r in rows:
        g = gap(r[0])
        for k in range(n):
            a = lerp(g, math.tau - g, k / (n - 1))
            verts.append(around(r, a, puff(r[0], a) if puff else 0))
    faces = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)]
    return thicken(make("shell", verts, faces, mat), thick)


def thicken(obj, thick):
    out = sum((f.center - sum((v.co for v in obj.data.vertices), Vector()) / len(obj.data.vertices)).dot(f.normal) for f in obj.data.polygons)
    if out < 0:
        obj.data.flip_normals()
    mod = obj.modifiers.new("thick", "SOLIDIFY")
    mod.thickness = thick
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return panel(obj, 55)


def sleeve(points, radii, mat, sides=12, folds=0.35, seed=0):
    """An arm or leg of cloth. It creases on the inside of a bend, slantwise, and hangs plain everywhere else."""
    pts = [V(*p) for p in points]
    rows = curve([(i, *p, r) for i, (p, r) in enumerate(zip(pts, radii))], 0.16)
    bends = [(i, ((pts[i - 1] - pts[i]).normalized() + (pts[i + 1] - pts[i]).normalized())) for i in range(1, len(pts) - 1) if (pts[i] - pts[i - 1]).angle(pts[i + 1] - pts[i]) > 0.12]
    rings = []
    for k, (t, x, y, z, r) in enumerate(rows):
        ahead = V(*rows[min(k + 1, len(rows) - 1)][1:4]) - V(*rows[max(k - 1, 0)][1:4])
        right, above = frame(ahead, (0.3, 0.2, 1))
        ring_ = []
        for j in range(sides):
            a = math.tau * j / sides
            out = right * math.cos(a) + above * math.sin(a)
            crease = 0
            for i, inside in bends:
                inner = max(0, 0.25 + 0.75 * out.dot(inside.normalized()))
                crease += folds * inner * math.exp(-((t - i) / 0.3) ** 2) * math.sin((t - i) * 17 + 1.6 * math.sin(a + seed))
            ring_.append(V(x, y, z) + out * (r + crease + 0.12 * math.sin(2 * a + t * 2.2 + seed)))
        rings.append(ring_)
    return panel(loft(rings, mat, 0), 75)


def flat(points, x0, x1, mat, edge=0.15):
    return chamfer(plate(rounded(points, 2), x0, x1, mat), edge, 1)


def boot(c, mat="boot"):
    """One boot at x = c, toe forwards: heel, instep, a bulled toecap, laces and a thick welted sole."""
    ring_ = lambda z, w, top, low=0.9: [(c + math.cos(t) * w, max(low, lerp(low, top, 0.5) + math.sin(t) * (top - low) * 0.5 * (1 if math.sin(t) > 0 else 1.4)), z) for t in (math.tau * (k + 0.5) / 12 for k in range(12))]
    foot = panel(loft([ring_(*r) for r in curve(((-4.2, 2.0, 4.6), (-3.4, 2.7, 6), (0, 2.8, 6.2), (2.4, 2.9, 4.9), (5, 3.3, 4.1), (7.4, 2.9, 3.6), (8.6, 1.5, 2.4)), 1.3)], mat, 0), 60)
    sole = loft([[(c + x * k, y, z) for x, z in ((-2.4, -4.6), (2.4, -4.6), (2.9, -2), (2.7, 0.8), (3.5, 4.6), (2.9, 7.8), (1.2, 9.2), (-1.2, 9.2), (-2.9, 7.8), (-3.5, 4.6), (-2.7, 0.8), (-2.9, -2))] for y, k in ((0, 1), (1.1, 1.03), (1.25, 0.96))], "rubber", 0)
    shaft = trunk(((4.2, 2.9, 3.0, 3.4, -0.6), (6.5, 3.0, 3.0, 3.2, -0.6), (10.4, 3.4, 3.6, 3.6, -0.7)), mat, 12, 1.6)
    moved(shaft, by=(c, 0, 0))
    rim = trunk(((9.9, 3.7, 3.9, 3.9, -0.7), (10.9, 3.7, 3.9, 3.9, -0.7)), mat, 12, 1)
    moved(rim, by=(c, 0, 0))
    laces = [box((c, 5.2 + k * 1.35, 2.9 - k * 0.1 if k else 3.0), (2.6, 0.4, 0.5), "canvas", rot=rz(14 * (-1) ** k), edge=0) for k in range(4)]
    return [shaft, rim], [foot, sole], laces


def legs(mat, boots="boot", wide=1.0, folds=0.35):
    hips = trunk(((30.5, 3.6 * wide, 3.6, 3.8), (33, 7.4 * wide, 4.8, 5.4), (36.5, 8.3 * wide, 5.2, 5.6), (40.5, 7.8 * wide, 4.8, 5.0)), mat, 16, 2)
    parts = [bind(hips, "Hips")]
    for side, x in (("L", -1), ("R", 1)):
        c = 4.7 * x
        leg = sleeve([(c * 0.98, 36, 0), (c, 28, 0.5), (c * 1.04, 20, 1.2), (c * 1.04, 13, -0.4), (c * 1.04, 8.6, -0.7)], [4.3 * wide, 4.1 * wide, 3.5 * wide, 3.7 * wide, 4.0 * wide], mat, 12, folds, x)
        bind(leg, leg_weights)
        shaft, foot, laces = boot(4.9 * x, boots)
        bind([*shaft, *laces], "Shin" + side)
        bind(foot, "Foot" + side)
        parts += [leg, *shaft, *foot, *laces]
    return parts


def limb(shoulder, elbow, wrist, mat, thick, cuff=None, seed=0, bare=None):
    """Sleeve from the shoulder down, with a rounded cap. `bare`: skin from the elbow on, sleeve rolled up."""
    s, e, w = V(*shoulder), V(*elbow), V(*wrist)
    out = V(1 if s.x > 0 else -1, 0, 0)
    pts = [s - out * 4.2 + V(0, -0.6, 0), s + V(0, 0.2, 0), s.lerp(e, 0.55), e, e.lerp(w, 0.5), w]
    radii = [thick * 0.7, thick * 1.14, thick * 1.04, thick * 1.02, thick * 0.96, thick * 0.86]
    if bare:
        parts = [sleeve(pts[:4] + [e.lerp(w, 0.16)], radii[:4] + [thick * 1.08], mat, 12, 0.3, seed), panel(tube([e.lerp(w, 0.02), e.lerp(w, 0.3), e.lerp(w, 0.62), e.lerp(w, 1.0)], [thick * 0.84, thick * 0.96, thick * 0.78, thick * 0.6], bare, exact=12), 80)]
        parts.append(panel(tube([e.lerp(w, 0.1), e.lerp(w, 0.27)], [thick * 1.2, thick * 1.16], mat, exact=12), 50))
        return parts
    parts = [sleeve(pts, radii, mat, 12, 0.32, seed)]
    if cuff:
        d = (w - e).normalized()
        parts.append(panel(lathe(w - d * 2.4, w + d * 0.5, [(0, thick * 1.0), (0.05, thick * 1.12), (2.7, thick * 1.24), (2.9, thick * 1.1), (2.7, thick * 0.6)], cuff, exact=12), 50))
    return parts


# ---- heads ----

def bump(p, at, wide, push):
    d = (p - V(*at)).length / wide
    return push * math.exp(-d * d)


def head(skin, wide=1.0, jaw=1.0, nose=1.0, brow=0.4, dead=False, hair=None, long=1.0):
    """A face you could pick out of a line-up: heavy brow, sunk eyes, big nose. About 9 wide, chin at 59.5."""
    keys = ((58.9, 1.6 * jaw, 3.9, 1.2, 0.9), (59.6, 2.9 * jaw, 4.5, 2.2, 0.6), (61.3, 3.9 * jaw, 4.7, 3.6, 0.3), (63.6, 4.35 * wide, 4.6, 4.6), (66.2, 4.5 * wide, 4.7, 5.2), (68.8, 4.4 * wide, 4.4, 5.3), (71.0, 3.3 * wide, 3.0, 4.2, -0.2), (72.0, 1.4, 1.3, 2.0, -0.4))
    skull = trunk(keys, skin, 28, 0.62)
    for v in skull.data.vertices:
        p = V(-v.co.x, v.co.z, -v.co.y)
        if p.z > 0:
            q = V(abs(p.x), p.y, p.z)
            deep = 1.5 if dead else 1.05
            z = -bump(q, (1.95, 65.0, 4.6), 1.25, deep) + bump(q, (1.9, 66.7, 4.5), 1.0, 0.75) + bump(q, (0, 66.4, 4.8), 1.2, 0.5) + bump(q, (3.1, 63.2, 3.6), 1.2, 0.2 if dead else 0.75) - bump(q, (2.9, 61.6, 3.8), 1.2, 1.1 if dead else 0.25) + bump(q, (0, 59.6, 5.0), 1.3, 0.7) - bump(q, (0, 60.5, 5.2), 0.55, 0.25)
            v.co.y -= z
    parts = [bind(panel(skull, 180), "Head")]
    face = []
    if dead:  # the nose has gone, and so have the lips
        face += [hull([(0, 64.3, 4.9), (-0.75, 62.7, 4.8), (0.75, 62.7, 4.8), (0, 63.4, 3.6)], "black")]
        face += [chamfer(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((2.3, 62.0, 4.6), (2.0, 60.0, 5.0), (2.4, 62.0, 2.4), (2.2, 60.0, 2.4), (0.8, 62.2, 5.5), (0.8, 59.9, 5.6))], "gore"), 0.15, 1)]
        for row, y in ((0, 61.65), (1, 60.5)):
            face += [chamfer(box((x * 0.82, y, 5.72 - abs(x) * 0.34), (0.7, 0.95, 0.55), "enamel", rot=ry(x * 14), edge=0), 0.1, 1) for x in (-2, -1, 0, 1, 2)]
    else:
        n = nose
        face += [panel(loft([[(math.cos(t) * w, y, z + math.sin(t) * d) for t in (math.tau * k / 10 for k in range(10))] for y, w, d, z in curve(((62.0, 0.5, 0.4, 5.1), (62.5, 1.25 * n, 1.2 * n, 5.3), (63.2, 1.15 * n, 1.35 * n, 5.35), (64.6, 0.62 * n, 0.85, 4.9), (66.2, 0.55, 0.5, 4.8)), 0.42)], skin, 0), 80)]
        face += [panel(hull([(x * 0.45 * n, 62.3, 5.95), (x * 0.9 * n, 62.25, 5.5), (x * 0.55 * n, 62.2, 5.2)] + [(x * 0.6 * n, 62.5, 5.6)], "black"), 90) for x in (-1, 1)]
        face += [chamfer(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((1.75, 61.15 - 0.2, 4.7), (0.0, 61.35, 5.55), (0.0, 61.05, 5.5), (1.6, 60.8, 4.6), (0, 61.2, 4.6))], "black"), 0.05, 1)]
        face += [panel(tube([(-1.5, 60.8, 4.75), (-0.7, 60.68, 5.35), (0.7, 60.68, 5.35), (1.5, 60.8, 4.75)], [0.16, 0.36, 0.36, 0.16], "lips", up=(0, 1, 0), exact=6), 90)]
    for x in (-1, 1):
        if dead:
            face += [blob((x * 1.95, 65.0, 3.7), (1.15, 0.95, 0.6), "black", 10), blob((x * 1.9, 65.0, 4.25), (0.66, 0.56, 0.4), "glow_eye", 8)]
        else:
            face += [blob((x * 1.9, 65.0, 3.75), (1.0, 0.78, 0.85), "eyewhite", 10), blob((x * 1.75, 64.95, 4.42), (0.4, 0.42, 0.24), "black", 8)]
            lid = [panel(hull([(x * (1.9 + dx), 65.0 + dy + brow * 0.35 * dx, 3.95 + dz) for dx, dy, dz in ((-1.1, 0.2, 0.5), (1.15, 0.2, 0.2), (-1, 0.85, 0.75), (1.0, 0.85, 0.35), (0, 0.32, 0.92), (0, 0.95, 0.9))], skin), 70)]
            face += lid
            if hair:
                face += [panel(tube([(x * 0.7, 66.15 - brow * 0.5, 5.5), (x * 1.9, 66.55, 5.35), (x * 3.4, 66.35 + brow * 0.2, 4.1)], [(0.42, 0.3), (0.5, 0.36), (0.24, 0.2)], hair, up=(0, 0, 1), exact=6), 80)]
        face += [panel(hull([(x * (4.3 * wide + dx), 64.0 + dy, -0.2 + dz) for dx, dy, dz in ((0, 1.3, 0.5), (0, -1.2, 0.7), (0.9, 1.5, -0.6), (1.0, 0.4, -1.0), (0.5, -1.3, -0.2), (0, 1.0, -0.6), (0, -0.6, -0.6))], skin), 70)]
    neck = trunk(((55, 3.2, 3.0, 3.2, -0.8), (57.5, 2.9, 2.7, 3.0, -0.5), (61, 2.9, 2.9, 3.4, -0.2)), skin, 12, 1.5)
    return parts + bind(face, "Head") + [bind(neck, "Head")]


def brim(keys, mat, front=0.0, side_=0.0, thick=0.5, n=22):
    """A hat's brim. `keys`: (radius, height); `front` how far it dips, `side_` how far it curls up."""
    verts = []
    for r, y in keys:
        k = ((r - keys[0][0]) / (keys[-1][0] - keys[0][0])) ** 1.5
        verts += [V(math.sin(a) * r, y - front * k * max(0, math.cos(a)) ** 2 + side_ * k * math.sin(a) ** 2 - front * 0.25 * k * max(0, -math.cos(a)), math.cos(a) * r * 1.1 - 0.2) for a in (math.tau * i / n for i in range(n))]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(keys) - 1) for i in range(n)]
    obj = make("brim", verts, faces, mat)
    if sum(p.normal.z for p in obj.data.polygons) < 0:
        obj.data.flip_normals()
    mod = obj.modifiers.new("thick", "SOLIDIFY")
    mod.thickness = thick
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return panel(obj, 60)


def in_gun(at, along):
    """Turns parts made pointing down z, at the origin, into place."""
    side, up = frame(along)
    turn_ = Matrix((side, up, along)).transposed()
    return lambda o: moved(moved(o, rot=turn_), by=at)


DRIED = (0.36, 0.05, 0.04)


def capsule(shape, a, b, r):
    """A soft-edged stroke, as a mask."""
    h, w = shape
    y, x = np.mgrid[0:h, 0:w]
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(d @ d, 1e-6), 0, 1)
    return np.clip(r - np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t) + 0.5, 0, 1)


def handprint(seed):
    """Somebody's hand, wiped off on cloth."""
    rng = random.Random(seed)
    m = capsule((64, 64), (26, 44), (38, 44), 10)
    for k, (x, y) in enumerate(((17, 14), (27, 7), (37, 8), (47, 16))):
        root = (24 + k * 5.4, 34)
        for u, v in ((0.12, 0.45), (0.58, 1.0)):
            m = np.maximum(m, capsule((64, 64), [lerp(p, q, u) for p, q in zip(root, (x, y))], [lerp(p, q, v) for p, q in zip(root, (x, y))], 3.6))
    m = np.maximum(m, capsule((64, 64), (14, 44), (5, 33), 4))
    for _ in range(4):
        x = rng.uniform(22, 44)
        m = np.maximum(m, capsule((64, 64), (x, 50), (x, rng.uniform(54, 62)), 1.6))
    return m


def wipe(seed):
    """Four fingers dragged downwards."""
    rng = random.Random(seed)
    m = np.zeros((64, 64))
    for k in range(4):
        m = np.maximum(m, capsule((64, 64), (12 + k * 12, 6 + rng.uniform(0, 8)), (16 + k * 12, rng.uniform(38, 60)), 4.4 - 0.3 * k))
    return m


# ---- the zombie ----

def zombie():
    """A gunslinger seven days dead: coat, hat, and an open chest where his heart was, because he's holding it."""
    parts = legs("slacks", "boot", 0.86)
    keys = ((38, 8.3, 5.4, 5.6), (41.5, 7.7, 5.0, 5.2, 0.1), (47, 9.4, 5.8, 6.6), (52.5, 11.4, 5.9, 7.6, -0.2), (56, 10.6, 5.2, 7.4, -0.5), (58.4, 7.2, 4.2, 6.0, -0.6), (59.6, 5.4, 3.8, 5.0, -0.6))
    opened = lambda y: 0.1 + 0.62 * smooth(39, 50, y)
    coat = shell(keys, opened, "duster", 0.6, 24, 1.7, lambda y, a: 0.25 * math.sin(y * 0.9 + 3 * math.sin(a * 2)) * (0.4 + 0.6 * smooth(50, 42, y)))
    bind(coat, torso_weights)
    rows = smoothed(keys, 1.7)
    lapels = []
    for s in (-1, 1):  # folded back from the opening, wide at the chest, notched at the collar
        verts, count = [], 0
        for r in rows:
            if 42 < r[0] < 58.5:
                g = opened(r[0])
                w = 0.42 * smooth(42, 53, r[0]) * (1 if r[0] < 55.5 else 0.72) + 0.06
                for k, lift in ((0, 0.25), (0.5, 1.0), (1, 0.75)):
                    verts.append(around(r, s * (g - 0.05 + w * k), lift))
                count += 1
        lapels.append(thicken(make("lapel", verts, [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(count - 1) for k in (0, 1)], "duster_dark"), 0.4))
    bind(lapels, torso_weights)
    # His chest: skin over a belly gone hollow, ribs, and a hole.
    chest = trunk(((38, 7.4, 4.4, 4.6), (42, 6.4, 3.6, 4.4), (46, 7.6, 4.0, 5.2), (51, 9.6, 4.7, 6), (55, 8.6, 4.2, 5.4), (58.5, 4, 2.8, 3.8)), "rotskin", 16, 1.8)
    ribs = [blob((-2.0, 49.8, 3.7), (3.6, 4.4, 1.6), "black", 12), blob((-2.0, 49.8, 3.3), (4.1, 4.9, 1.75), "gore", 12)]
    ribs.append(chamfer(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((1.0, 54.6, 4.6), (0.7, 46.6, 4.7), (1.0, 54.6, 5.5), (0.6, 46.6, 5.5))], "bone"), 0.2, 1))
    for k in range(4):
        y = 53.2 - k * 2.05
        for s in (-1, 1):
            broken = s < 0 and k in (1, 2)
            pts = [(s * 0.6, y, 5.2), (s * 2.6, y + 0.5, 5.7), (s * 4.8, y + 0.2, 5.1), (s * 6.8, y - 0.9, 3.4)]
            ribs.append(panel(tube(pts[2:] if broken else pts, ([0.3, 0.62] if broken else [0.5, 0.62, 0.62, 0.5]), "bone", up=(0, 1, 0), exact=6), 70))
    tie = [thicken(make("tie", [V(x * w + 0.9 + 0.12 * (57 - y), y, z) for y, w, z in ((57, 0.7, 4.8), (54, 1.1, 6.5), (49, 1.5, 7.0), (45, 1.9, 6.8), (43.2, 0.3, 6.6)) for x in (-1, 0, 1)], [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(4) for k in (0, 1)], "wool"), 0.35), blob((0.7, 57.2, 4.6), (1.2, 1.1, 0.9), "wool", 8)]
    bind([chest, *ribs, *tie], torso_weights)
    arms = limb((11, 54.4, -0.6), (14.8, 46.0, 0.6), (6.9, 43.7, 10.0), "duster", 3.0, "duster_dark", 1) + limb((-11, 54.4, -0.6), (-13.4, 46.4, 9), (-5.0, 45.6, 19.8), "duster", 3.0, "duster_dark", 2)
    # One cape over both shoulders, hanging in folds, its edge torn.
    rows, n = curve(((58.8, 6.6, 4.4, 6.4, -0.6), (56.6, 12.6, 6.0, 7.9, -0.6), (53.0, 14.6, 6.8, 9.0, -0.6), (47.6, 14.9, 7.2, 10.2, -0.6)), 1.6), 33
    verts = []
    for i, (y, w, f, b, z) in enumerate(rows):
        t = i / (len(rows) - 1)
        for k in range(n):
            a = lerp(1.2, math.tau - 1.2, k / (n - 1))
            ragged = (1.3 * math.sin(a * 5 + 1) + (1.8 if k in (9, 22) else 0)) * smooth(0.7, 1, t)
            verts.append(around((y + ragged, w, f, b, z), a, 0.75 * t * math.sin(a * 9)))
    capes = [thicken(make("cape", verts, [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)], "duster"), 0.5)]
    bind([*arms, *capes], "Chest")
    # The skirt: one sheet, deep folds, split up the back, its hem in rags.
    rng = random.Random(3)
    n, m = 41, 8
    verts = []
    tear = [rng.uniform(-1.4, 1.4) + (3.4 if k % 7 == 3 else 0) + (2.2 if k % 5 == 1 else 0) for k in range(n)]
    for j in range(m):
        t = j / (m - 1)
        for k in range(n):
            a = lerp(0.12 + 0.25 * t, math.tau - 0.12 - 0.25 * t, k / (n - 1))
            if j > 2 and k in ((n - 1) // 2, (n + 1) // 2):  # the split opens from nothing to a hand's width
                a = math.pi + (-1 if k == (n - 1) // 2 else 1) * (0.005 + 0.17 * (t - 3 / 7) / (4 / 7))
            fold = (0.25 + 1.5 * t) * math.sin(a * 7 + 0.6)
            y = lerp(39.6, 12.5, t) + (tear[k] if j == m - 1 else 0)
            verts.append(around((y, 8.8 + 6.4 * t ** 1.2, 5.9 + 4.6 * t, 6.2 + 7.6 * t ** 1.2, -1.2 * t), a, fold))
    split = (n - 1) // 2
    faces = [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(m - 1) for k in range(n - 1) if not (j > 2 and k == split)]
    skirt = thicken(make("skirt", verts, faces, "duster"), 0.55)

    def skirt_weights(p):
        w = smooth(37, 22, p.y)
        l, f = smooth(3, -3, p.x), smooth(-3, 3, p.z)
        return {"Hips": 1 - w, "TailFL": w * l * f, "TailFR": w * (1 - l) * f, "TailBL": w * l * (1 - f), "TailBR": w * (1 - l) * (1 - f)}
    bind(skirt, skirt_weights)
    belt = [trunk(((37.6, 9.0, 6.2, 6.5), (38, 9.4, 6.5, 6.8), (40.2, 9.2, 6.3, 6.6), (40.6, 8.8, 6.0, 6.3)), "duster_dark", 20, 1), flat([(6.3, 41.1, 0.4), (7.2, 41.1, 0.4), (7.2, 36.9, 0.4), (6.3, 36.9, 0.4)], -2.1, 2.1, "gilt", 0.3), box((0, 39, 7.25), (2.3, 2.3, 0.3), "duster_dark", edge=0)]
    belt += [panel(tube([(2.6, 38.6, 6.8), (4.4, 36.6, 7.6), (5.0, 33.0, 8.2), (5.6, 29.6, 8.6)], [(1.1, 0.3), (1.0, 0.3), (1.0, 0.3), (0.7, 0.25)], "duster_dark", up=(0, 0, 1), exact=6), 50)]
    bind(belt, "Hips")
    collar = shell(((56.6, 6.6, 4.8, 5.6, -0.6), (59.5, 6.2, 5.2, 5.8, -0.6), (63.4, 7.4, 6.2, 7.0, -0.8), (66.6, 8.6, 7.0, 7.8, -1.0)), lambda y: 0.78 + 0.02 * (y - 57), "duster_dark", 0.6, 18, 1.6)
    bind(collar, "Chest")
    skull = head("rotskin", 0.96, 0.9, dead=True)
    # Fedora: pinched crown, a red band, the brim snapped down in front.
    crown = loft([[around((y, w * (1 - pinch * max(0, math.cos(a)) ** 1.5 * 0.55), f, b, z), a) for a in (math.tau * k / 24 for k in range(24))] for y, w, f, b, z, pinch in curve(((67.2, 5.3, 5.9, 5.9, -0.1, 0), (70.5, 5.1, 5.7, 5.7, -0.1, 0.25), (74, 4.6, 5.2, 5.3, -0.2, 0.9), (75.6, 3.9, 4.6, 4.7, -0.3, 1.0), (76.2, 2.6, 3.4, 3.6, -0.3, 0.8)), 0.9)], "felt", 0)
    for v in crown.data.vertices:  # the crease along the top
        if v.co.z > 74.8 and abs(v.co.x) < 2.2:
            v.co.z -= 1.5 * (1 - abs(v.co.x) / 2.2)
    hat = [panel(crown, 60), brim(((5.0, 67.4), (7.0, 67.2), (9.2, 67.2), (11.4, 67.7)), "felt", 1.5, 1.9), trunk(((67.4, 5.55, 6.15, 6.15, -0.1), (69.6, 5.45, 6.05, 6.05, -0.1)), "wool", 24, 1.1)]
    for h in hat:
        moved(moved(h, rot=rx(3) @ rz(-4), about=(0, 67, 0)), by=(0, 0.5, 0))
    bind(hat, "Head")
    # The double barrel, held at the hip.
    grip, fore = V(5.4, 44.2, 12), V(-1.2, 47.2, 24)
    along = (fore - grip).normalized()
    side, over = frame(along)
    put = in_gun(grip, along)
    gun = [put(o) for x in (-0.95, 0.95) for o in (turned((x, 0.6, 1), (x, 0.6, 31), [(0, 1.05), (4, 1.0), (28.4, 0.9), (28.5, 1.1), (30, 1.1), (30, 0.6), (28, 0.6)], "blued", 12), cyl((x, 0.6, 28.6), (x, 0.6, 28.7), 0.62, "black", 8), *hammer(x, 1.0, -2.2, 1.2))]
    gun += [put(flat([(1.4, 1.5, 0.4), (1.4, -1.7, 0.4), (-4, -1.8, 0.6), (-5, 0.3, 0.8), (-2, 1.6, 0.8)], -1.8, 1.8, "blued", 0.3)), put(rod([(0, -0.8, 5.5, 1.7, 1.0), (0, -1.0, 11, 1.9, 1.3), (0, -0.5, 17, 1.4, 0.8)], "wood", 10, step=0.5)), put(rod([(0, -0.4, -4, 1.1, 1.3), (0, -1.6, -8, 1.1, 1.5), (0, -3.6, -15, 1.3, 2.9)], "wood", 10, step=0.5)), put(turned((0, 0.6, 25), (0, 0.6, 26), [(0, 2.0), (0.1, 2.1), (0.9, 2.1), (1, 2.0)], "chrome", 12))]
    hands = Hand(grip - along * 3.5 - over * 0.6, -along, side, -over, (1.1, 1.3), (6.9, 43.7, 10.0), (14.8, 46, 0.6), scale=1.35).build("zombie right", 900, None)
    hands += Hand(fore - over * 0.6, -along, -over, side, (1.5, 1.8), (-5.0, 45.6, 19.8), (-13.4, 46.4, 9), sweep=(150, 155, 155, 150), start=42, thumb=(-60, -128), scale=1.35).build("zombie left", 900, None)
    bind([*gun, *hands], "Chest")
    assemble("Zombie", [coat, *lapels, chest, *ribs, *tie, *parts, *arms, *capes, skirt, *belt, collar, *skull, *hat, *gun, *hands])


# ---- hunters: the freight firm's collectors ----

def rifle_parts():
    """The hunters' rifle, from the shoulder to the muzzle at (-1, 52.5, 42)."""
    a, b = V(6.9, 53.2, -3.0), V(-1, 52.5, 42)
    along = (b - a).normalized()
    side, up = frame(along)
    p = lambda z, y=0.0, x=0.0: a + along * z + up * y + side * x
    put = in_gun(a, along)
    parts = [flat([(2.6, 1.4, 0.5), (2.6, -4.4, 0.8), (5, -3.6, 1.5), (8.6, -1.7, 1.2), (12.5, -1.6), (12.5, 1.1), (7, 0.9, 1.5)], -1.05, 1.05, "wood", 0.35), flat([(2.5, 1.5, 0.3), (1.9, 1.5, 0.3), (1.9, -4.6, 0.3), (2.5, -4.6, 0.3)], -1.15, 1.15, "gilt", 0.15),
             flat([(11.5, 1.5, 0.4), (22.5, 1.4, 0.3), (22.5, -1.6, 0.3), (11.5, -1.8, 0.4)], -1.25, 1.25, "blued", 0.3), flat([(11.2, -1.2), (13.6, -1.4), (11.7, -6.0, 0.8), (8.6, -5.8, 0.8)], -0.95, 0.95, "wood", 0.3),
             flat([(15.2, -1.3), (18.8, -1.3), (20.4, -6.6, 0.5), (16.8, -7.4, 0.5)], -0.75, 0.75, "blued", 0.2), rod([(0, -0.3, 22, 1.25, 1.35), (0, -0.4, 28, 1.35, 1.5), (0, -0.2, 34.5, 1.1, 1.1)], "wood", 10, step=0.5),
             turned((0, 0.2, 21), (0, 0.2, 45.4), [(0, 0.75), (13, 0.68), (13.2, 0.95), (14.2, 0.95), (14.3, 0.62), (20.8, 0.6), (20.9, 1.05), (24.2, 1.12), (24.4, 0.9)], "blued", 10), cyl((0, 0.2, 45.2), (0, 0.2, 45.9), 0.75, "glow_muzzle", 8),
             turned((0, 2.8, 9.5), (0, 2.8, 23.5), [(0, 1.0), (0.1, 1.3), (2.2, 1.25), (3.2, 0.9), (9.8, 0.9), (11, 1.45), (13.9, 1.5), (14, 1.2), (13.6, 1.1)], "gilt", 12), cyl((0, 2.8, 23.0), (0, 2.8, 23.2), 1.15, "glass", 10), flat([(40, 0.6), (40.7, 2.6, 0.2), (41.6, 0.6)], -0.2, 0.2, "blued", 0.05)]
    parts += [flat([(z - 0.6, 0.8), (z - 0.6, 2.4), (z + 0.6, 2.4), (z + 0.6, 0.8)], -0.5, 0.5, "blued", 0.1) for z in (13.2, 18.8)] + [panel(tube([(1.2, 0.8, 14.5), (2.4, 0.7, 14.4), (2.9, 0.2, 14.0)], [0.3, 0.3, 0.45], "chrome", exact=6), 60)]
    return [put(o) for o in parts], p, along, side, up


def buttons(rows, zs, x=0.0, mat="gilt", r=0.6):
    """Down the front of a body made from `rows`."""
    out = []
    for y in zs:
        row = min(rows, key=lambda q: abs(q[0] - y))
        a = math.atan2(x, row[2])
        q = around(row, a, 0.1)
        n = V(x * 0.05, 0, 1).normalized()
        out.append(turned(q, q + n * 0.5, [(0, r), (0.3, r * 0.95), (0.5, r * 0.5)], mat, 8))
    return out


def hunter(name, kind, skin, hair):
    """`kind`: butcher, soldier, docker or fisher. One rig and one rifle, four different outlines."""
    fat = {"butcher": 1.0, "soldier": 0.0, "docker": 0.35, "fisher": 0.1}[kind]
    top = {"butcher": "moss", "soldier": "khaki", "docker": "peacoat", "fisher": "slicker"}[kind]
    parts = legs({"butcher": "slacks", "soldier": "khaki", "docker": "slacks", "fisher": "peacoat"}[kind], "boot" if kind != "fisher" else "rubber", 1.0 + 0.16 * fat)
    gun, p, along, side, up = rifle_parts()
    grip, fore = p(10.6, -3.4), p(27, -0.5)
    rw, lw = grip - along * 2.8 + side * 2.2 - up * 1.2, fore - along * 2.0 - up * 3.6 - side * 1.0
    wide = {"butcher": 1.1, "soldier": 0.95, "docker": 1.16, "fisher": 0.95}[kind]
    keys = ((34 if kind in ("docker", "soldier") else 37.5, 9.2 + 1.6 * fat, 5.6 + 2.8 * fat, 5.8), (39, 8.4 + 2.4 * fat, 5.2 + 4.6 * fat, 5.6), (44, 8.8 + 2.4 * fat, 5.6 + 4.8 * fat, 6.2), (49, 10.0 * wide, 6.2 + 2.6 * fat, 6.6), (53.5, 11.0 * wide, 5.8 + 0.6 * fat, 6.8, -0.1), (56.4, 9.4 * wide, 4.8, 6.0, -0.4), (59, 5.2, 3.8, 4.6, -0.5))
    body = trunk(keys, top, 20, 1.6, 0.22, len(name))
    rows = smoothed(keys, 1.6)
    parts.append(bind(body, torso_weights))
    thick = 2.9 + 0.5 * fat + 0.3 * (kind == "docker")
    bare = skin if kind == "butcher" else None
    arms = limb((10.2 * wide, 54.0, -0.2), (15.2, 46.2, 1.0), rw, top, thick, top if kind != "fisher" else "slicker", 1, bare) + limb((-10.2 * wide, 54.0, -0.2), (-12.2, 45.4, 11.4), lw, top, thick, top, 2, bare)
    parts += bind(arms, "Chest")
    low, high = [], []  # what hangs from the hips; what rides on the chest
    headgear, marks = [], []
    jaw, nose, brow = 1.0, 1.0, 0.4

    if kind == "butcher":
        jaw, nose, brow = 1.18, 1.25, 0.5
        # A leather apron, bib to knee, that has seen a day's work.
        bib = [r for r in rows if 38 < r[0] < 53]
        verts, n = [], 9
        for r in bib:
            half = lerp(0.95, 0.5, smooth(43, 52.5, r[0]))
            verts += [around(r, lerp(-half, half, k / (n - 1)), 0.55) for k in range(n)]
        apron = thicken(make("bib", verts, [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(bib) - 1) for k in range(n - 1)], "shirt"), 0.45)
        parts.append(bind(apron, torso_weights))
        verts, m = [], 7
        for j in range(m):
            t = j / (m - 1)
            verts += [V(lerp(-1, 1, k / (n - 1)) * (9.2 + 1.2 * t), lerp(39.2, 17.5, t) + (0.6 * math.sin(k * 2.2) if j == m - 1 else 0), (10.6 - 1.3 * t) * (1 - 0.42 * abs(k / (n - 1) * 2 - 1) ** 2.4) + 0.5 * t * math.sin(k * 2.4)) for k in range(n)]
        lap = thicken(make("lap", verts, [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(m - 1) for k in range(n - 1)], "shirt"), 0.45)

        def lap_weights(q):
            w = 0.75 * smooth(36, 22, q.y)
            l = smooth(5, -5, q.x)
            return {"Hips": 1 - w, "ThighL": w * l, "ThighR": w * (1 - l)}
        parts.append(bind(lap, lap_weights))
        marks += [stamp(handprint(3), (-3.2, 45.5, 11), (-0.94, -0.34, 0), (-0.34, 0.94, 0), 7.5, DRIED, 6), stamp(handprint(5), (4.4, 30, 10), (-0.9, 0.43, 0), (0.43, 0.9, 0), 7.5, DRIED, 5), stamp(wipe(1), (-3.0, 31, 10), (-1, 0, 0), (0, 1, 0), 8, DRIED, 5)]
        low += [trunk(((37.9, 11.2, 10.3, 6.4), (39.6, 11.2, 10.4, 6.4)), "leather", 20, 1)]
        # Tools of the trade on the belt: a cleaver one side, a saw behind.
        low += [moved(flat([(-2, 0, 0.3), (6, 0, 0.6), (6, -5, 0.6), (-1, -5, 0.6)], -0.22, 0.22, "chrome", 0.08), rot=ry(8) @ rx(78), by=(12.0, 35.5, 1.5)), rod([(12.0, 37.4, 3.0, 0.7), (12.0, 41.8, 2.2, 0.8)], "wood", 8, step=0.5)]
        high += [panel(tube([around(row, s * a, 0.35) for row, a in ((min(rows, key=lambda q: abs(q[0] - y)), a) for y, a in ((51.5, 0.5), (54.6, 0.72), (57.0, 1.2), (57.4, 1.9), (54.6, 2.55), (49.0, 3.0), (43.0, 3.5), (39.5, 3.9)))], [(0.9, 0.28)] * 8, "leather", up=(0, 0, 1), exact=6), 60) for s in (-1, 1)]
        # Flat cap, pulled forward.
        headgear += [panel(loft([[around((y, w, f, b, z), math.tau * k / 20) for k in range(20)] for y, w, f, b, z in curve(((67.6, 4.9, 5.2, 5.6, -0.1), (68.8, 6.0, 6.6, 6.6, 0), (70.6, 6.1, 6.6, 6.6, -0.2), (72.2, 4.6, 5.0, 5.2, -0.8), (72.9, 2, 2.2, 2.4, -1.2)), 0.8)], "slacks", 0), 60),
                     chamfer(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((4.6, 67.7, 3.6), (4.0, 66.6, 8.2), (1.6, 66.7, 9.6), (4.6, 68.6, 3.6), (4.0, 67.3, 8.2), (1.6, 67.5, 9.6))], "slacks"), 0.25, 1), blob((0, 73.0, -1.2), 0.6, "slacks", 7)]
        # A beard like a shovel.
        beard = [trunk(((54.6, 1.2, 6.2, -1.0), (56.4, 3.0, 6.6, 0.0), (59.0, 4.3, 6.0, 1.0), (61.0, 5.0, 5.0, 1.2), (63.6, 4.75, 2.4, 0.8)), hair, 18, 0.8), panel(tube([(-3.2, 60.6, 4.6), (-1.4, 61.9, 5.9), (0, 62.1, 6.2), (1.4, 61.9, 5.9), (3.2, 60.6, 4.6)], [0.4, 0.85, 0.7, 0.85, 0.4], hair, up=(0, 1, 0), exact=8), 80)]
        headgear += beard
    elif kind == "soldier":
        jaw, nose, brow = 0.94, 1.0, 0.2
        high += buttons(rows, (38, 42, 46, 50, 54), 0, "gilt", 0.55)
        for s in (-1, 1):  # pockets that stand off the cloth
            for y in (50.4, 41.4):
                q = around(min(rows, key=lambda r: abs(r[0] - y)), s * 0.72, 0)
                high += [chamfer(box(q, (4.4, 4.8, 1.4), top, rot=ry(s * 32), edge=0), 0.35, 1), chamfer(box(q + V(0, 2.0, 0), (4.8, 1.5, 1.9), top, rot=ry(s * 32), edge=0), 0.3, 1)]
            high += [panel(tube([(s * 5.4, 40, 6.4), (s * 5.8, 48, 7.2), (s * 6.2, 54, 6.2), (s * 6.4, 57.6, 1), (s * 6, 55, -6.6), (s * 5, 46, -7.6)], [(1.1, 0.3)] * 6, "leather", up=(0, 0, 1), exact=6), 60)]
        low += [trunk(((38.2, 9.3, 6.1, 6.4), (40.6, 9.2, 6.0, 6.3)), "leather", 20, 1), flat([(6.0, 40.9, 0.4), (6.9, 40.9, 0.4), (6.9, 37.9, 0.4), (6.0, 37.9, 0.4)], -1.8, 1.8, "gilt", 0.25)]
        # On his back: an ice box, strapped shut, somebody's hand not quite inside.
        high += [chamfer(box((0, 48, -10.6), (13, 13, 8), "paint_blue", edge=0), 0.6, 1), chamfer(box((0, 55.2, -10.6), (13.8, 2.2, 8.8), "enamel", rot=rx(-5), edge=0), 0.5, 1), *(chamfer(box((s * 3.8, 48.6, -10.6), (1.2, 14.4, 8.8), "leather", edge=0), 0.2, 1) for s in (-1, 1))]
        high += limp_hand((1.2, 53.4, -14.2), (0.1, -1, -0.35), (0, -0.2, 1), 0.3, 0.72)
        # A tin hat with a wide rim, and goggles pushed up on it.
        headgear += [panel(loft([[around((y, w, f, b, z), math.tau * k / 24) for k in range(24)] for y, w, f, b, z in curve(((67.0, 5.7, 6.2, 6.3, -0.2), (69.5, 5.6, 6.0, 6.1, -0.2), (72.2, 4.5, 4.9, 5.0, -0.4), (73.7, 2.6, 2.9, 3.0, -0.5), (74.1, 0.8, 0.9, 0.9, -0.5)), 0.7)], "helmet", 0), 60), brim(((5.6, 67.2), (7.2, 66.7), (9.2, 66.2)), "helmet", 0.5, -0.3, 0.4)]
        headgear += [trunk(((68.0, 5.95, 6.45, 6.45, -0.2), (69.3, 5.9, 6.4, 6.4, -0.2)), "leather", 20, 0.7)]
        for s in (-1, 1):
            headgear += [turned((s * 2.3, 69.0, 5.6), (s * 2.6, 69.4, 7.6), [(0, 1.9), (1.7, 1.85), (2, 1.55)], "gilt", 14), turned((s * 2.57, 69.36, 7.4), (s * 2.63, 69.44, 7.8), [(0, 1.62), (0.22, 1.6), (0.36, 1.2)], "glass", 14)]
            headgear += [panel(tube([(s * 4.7, 67.4, 0.6), (s * 4.5, 63, 1.4), (s * 2.6, 59.2, 3.6), (0, 58.6, 4.4)], [(0.45, 0.2)] * 4, "leather", exact=6), 60)]
        high += [panel(trunk(((56.6, 5.6, 5.4, 5.4, -0.2), (57.8, 5.9, 6.0, 5.8, 0), (59.2, 5.0, 5.2, 5.0, 0.1), (60.2, 4.2, 4.4, 4.2, 0.1)), "wool", 16, 0.8), 70)]
    elif kind == "docker":
        jaw, nose, brow = 1.12, 1.15, -0.2
        for x in (-3.0, 3.0):
            high += buttons(rows, (39, 43.6, 48.2), x, "gilt", 0.8)
        # Peacoat: huge lapels, collar up round a roll-neck.
        for s in (-1, 1):
            verts, sel = [], [r for r in rows if 47.5 < r[0] < 58.4]
            for r in sel:
                w = 0.75 * smooth(47, 54.5, r[0]) * (1 if r[0] < 55.4 else 0.7) + 0.05
                verts += [around(r, s * (0.02 + w * k), 0.3 + lift) for k, lift in ((0, 0.1), (0.5, 0.75), (1, 0.55))]
            high.append(thicken(make("lapel", verts, [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(len(sel) - 1) for k in (0, 1)], "peacoat"), 0.45))
        high += [shell(((56.8, 6.8, 5.4, 5.8, -0.4), (60, 6.6, 5.6, 6.0, -0.5), (63.4, 7.6, 6.4, 6.9, -0.7)), lambda y: 0.8, "peacoat", 0.6, 16, 1.5), trunk(((56.4, 5.0, 5.0, 4.8), (57.6, 5.2, 5.3, 5.0), (59.4, 4.4, 4.7, 4.6), (60.4, 3.7, 4.0, 4.0)), "shirt", 14, 0.8)]
        # A coil of rope over one shoulder and a meat hook on it.
        for k in range(3):
            pts = []
            for t in (math.tau * q / 32 for q in range(33)):
                y = 46.5 + k * 0.9 + 9.4 * math.sin(t)
                pts.append(around(min(rows, key=lambda q: abs(q[0] - y)), t, 1.0) + V(0, y - min(rows, key=lambda q: abs(q[0] - y))[0], 0))
            high.append(panel(tube(pts, 0.72, "canvas", exact=6), 80))
        low += [circle((-10.6, 33.0, 4.6), 3.2, 0.42, "chrome", 180, 430, 14, 6), turned((-10.6, 36.0, 4.6), (-10.6, 41, 4.6), [(0, 0.5), (0.3, 1.0), (1.2, 0.8), (3.8, 0.8), (4.4, 1.0), (5, 0.7)], "wood", 10), trunk(((38.0, 10.6, 7.0, 6.5), (40.2, 10.6, 7.1, 6.5)), "leather", 20, 1)]
        for r_, y0, y1, w0, mat in ((0, 66.4, 69.0, 5.35, "wool"),):
            headgear += [panel(trunk(((66.2, 5.3, 5.8, 6.0, -0.2), (66.8, 5.7, 6.2, 6.4, -0.2), (69.0, 5.6, 6.1, 6.3, -0.2), (69.5, 5.2, 5.7, 5.9, -0.2)), "wool", 20, 0.6), 60), panel(trunk(((68.8, 5.1, 5.6, 5.8, -0.2), (71.5, 4.9, 5.2, 5.7, -0.4), (74.0, 3.4, 3.6, 4.4, -0.9), (75.4, 1.2, 1.3, 2.0, -1.6)), "wool", 20, 0.8), 60)]
        headgear += [panel(tube([(1.2, 61.0, 5.4), (2.0, 60.6, 7.4), (2.4, 60.7, 8.8)], [0.32, 0.32, 0.3], "enamel", exact=7), 60), blob((2.42, 60.72, 9.0), 0.33, "glow_fire", 6)]
    else:
        jaw, nose, brow = 0.86, 1.3, 0.0
        # An oilskin to the shins, buttoned wrong, and a sou'wester.
        verts, n, m = [], 33, 7
        for j in range(m):
            t = j / (m - 1)
            for k in range(n):
                a = lerp(-0.1, math.tau - 0.02, k / (n - 1))
                verts.append(around((lerp(41, 15.5, t) + (0.5 * math.sin(k * 1.9) if j == m - 1 else 0), 8.9 + 4.6 * t, 5.8 + 3.4 * t, 6.2 + 4.8 * t, -0.4 * t), a, (0.15 + 0.85 * t) * math.sin(a * 6)))
        skirt = thicken(make("skirt", verts, [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(m - 1) for k in range(n - 1)], "slicker"), 0.5)

        def tails(q):
            w = 0.9 * smooth(37, 24, q.y)
            l, f = smooth(3, -3, q.x), smooth(-3, 3, q.z)
            return {"Hips": 1 - w, "TailFL": w * l * f, "TailFR": w * (1 - l) * f, "TailBL": w * l * (1 - f), "TailBR": w * (1 - l) * (1 - f)}
        parts.append(bind(skirt, tails))
        flap = [flat([(6.4, 57, 0.4), (7.4, 50, 0.8), (6.7, 41, 0.5), (6.0, 41, 0.3), (6.3, 50), (5.0, 57)], -1.1, 1.1, "slicker", 0.2)]
        high += flap + [turned((x, y, 6.9 + z), (x, y, 7.6 + z), [(0, 0.75), (0.4, 0.7), (0.7, 0.4)], "gunmetal", 8) for x, y, z in ((0, 53, 0.2), (0, 48, 0.4), (0, 43, 0.0))]
        high += [shell(((56.8, 6.6, 5.2, 5.6, -0.4), (59.4, 6.0, 5.0, 5.6, -0.4), (62.2, 6.8, 5.6, 6.4, -0.6)), lambda y: 0.6, "slicker", 0.55, 16, 1.4)]
        # A line strung across him with today's catch: ears and fingers on fish hooks.
        line = [(-9.4, 55.6, 5.0), (-5, 51.6, 7.8), (0, 48.4, 8.6), (5, 45.6, 7.8), (9.2, 43.4, 4.8)]
        high.append(panel(tube(line, 0.24, "black", exact=5), 80))
        for (x, y, z), what in zip(((-6.4, 52.7, 7.2), (-2.6, 50.0, 8.4), (2.2, 47.2, 8.6), (6.0, 45.0, 7.4)), "feff"):
            high.append(circle((x, y - 0.8, z), 0.7, 0.13, "chrome", 0, 300, 8, 5))
            if what == "f":
                high += [panel(tube([(x, y - 1.2, z + 0.5), (x, y - 2.8, z + 0.55), (x + 0.1, y - 4.2, z + 0.5), (x + 0.15, y - 4.9, z + 0.45)], [0.62, 0.62, 0.52, 0.2], "deadskin", exact=8), 80), blob((x, y - 1.1, z + 0.5), (0.6, 0.35, 0.6), "gore", 7)]
            else:
                high += [panel(hull([(x + dx, y - 1 + dy, z + dz) for dx, dy, dz in ((-1.1, -0.2, 0.2), (0.9, -0.1, 0.3), (1.2, -1.6, 0.4), (-0.7, -2.2, 0.4), (0.2, -3.0, 0.4), (-0.9, -0.9, 0.9), (0.9, -1.2, 0.9))], "deadskin"), 70)]
        headgear += [panel(loft([[around((y, w, f, b, z), math.tau * k / 24) for k in range(24)] for y, w, f, b, z in curve(((67.0, 5.2, 5.6, 5.8, -0.2), (70, 5.0, 5.4, 5.7, -0.3), (73, 3.9, 4.2, 4.6, -0.6), (74.4, 1.6, 1.8, 2.0, -0.8)), 0.8)], "slicker", 0), 60)]
        rim = []
        for r, y in ((5.0, 67.3), (6.8, 66.6), (8.8, 65.6)):  # short in front, long down the neck
            k = (r - 5) / 3.8
            rim += [V(math.sin(a) * r, y - 2.6 * k * max(0, -math.cos(a)) + 0.9 * k * max(0, math.cos(a)), math.cos(a) * (r + (3.2 * k if math.cos(a) < 0 else -0.6 * k)) - 0.2) for a in (math.tau * i / 22 for i in range(22))]
        hat = make("rim", rim, [(j * 22 + i, j * 22 + (i + 1) % 22, (j + 1) * 22 + (i + 1) % 22, (j + 1) * 22 + i) for j in range(2) for i in range(22)], "slicker")
        if sum(q.normal.z for q in hat.data.polygons) < 0:
            hat.data.flip_normals()
        mod = hat.modifiers.new("thick", "SOLIDIFY")
        mod.thickness = 0.45
        activate(hat)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        headgear += [panel(hat, 60), panel(tube([(-4.0, 60.0, 3.9), (-2.2, 61.6, 5.4), (0, 62.0, 6.3), (2.2, 61.6, 5.4), (4.0, 60.0, 3.9)], [0.3, 0.8, 0.8, 0.8, 0.3], hair, up=(0, 1, 0), exact=8), 80)]
    parts += bind(low, "Hips") + bind(high, "Chest") + bind(headgear, "Head")
    face = head(skin, 1.0 + 0.08 * fat, jaw, nose, brow, hair=hair)
    w = 1.0 + 0.08 * fat
    # Hair showing under the hat.
    parts += [bind(shell(((62.4, 4.55 * w, 4.6, 4.9, -0.1), (65, 4.9 * w, 4.9, 5.4, -0.1), (68.4, 4.9 * w, 4.9, 5.6, -0.1)), lambda y: 1.62 if y > 64 else 1.9, hair, 0.5, 14, 1.2), "Head")]
    flesh = dict(rotten=False, skin=skin)
    hands = Hand(grip, -up, -along + side * 0.4, side, (1.1, 0.95), rw, (15.2, 46, 1), sweep=(235, 245, 245, 235), start=60, scale=1.3, index=[grip + side * 1.2 + up * 1.5 + along * 0.3, grip + side * 1.2 + up * 1.7 + along * 1.8, grip + side * 0.6 + up * 1.5 + along * 2.9]).build(name + " right", 800, None, **flesh)
    hands += Hand(fore, -along, -up, side, (1.5, 1.45), lw, (-12.2, 45.4, 11.4), sweep=(150, 155, 155, 150), start=42, thumb=(-60, -128), scale=1.3).build(name + " left", 800, None, **flesh)
    bind([*gun, *hands], "Chest")
    assemble(name, [*parts, *face, *hands, *gun], decals=marks)


# ---- dummy and gibs ----

def dummy():
    """A practice target: a dead man's shirt stuffed with straw, with his heart painted where it ought to be."""
    parts = [chamfer(box((0, 20, -0.5), (4.4, 40, 4.4), "wood", edge=0), 0.5, 1), chamfer(box((0, 1.6, 0), (36, 3.2, 6), "wood", edge=0), 0.5, 1), chamfer(box((0, 1.4, 0), (6, 2.8, 36), "wood", edge=0), 0.5, 1), chamfer(box((0, 54.5, -1), (52, 3.4, 3.4), "wood", rot=rz(-3), edge=0), 0.45, 1)]
    parts += [chamfer(box((0, 9, z), (3.2, 19, 3.2), "wood", rot=rx(40 * (1 if z < 0 else -1)), edge=0), 0.4, 1) for z in (-7, 7)]
    shirt = trunk(((25, 8.6, 6.4, 6.0), (29, 11.6, 8.4, 7.2), (36, 11.2, 8.8, 7.4), (46, 11.8, 8.4, 7.4), (54, 12.6, 7.2, 6.8), (58, 9.0, 5.4, 5.4), (60.5, 4.4, 3.8, 3.8)), "shirt", 20, 2, 0.4, 2)
    parts += [shirt, trunk(((26.6, 10.4, 7.6, 7.0), (27.8, 10.8, 7.9, 7.3), (28.8, 11.2, 8.2, 7.3)), "canvas", 14, 0.8)]
    rng = random.Random(4)

    def straw(at, way, n, long):
        out = []
        for _ in range(n):
            d = (V(*way) + V(rng.uniform(-0.6, 0.6), rng.uniform(-0.5, 0.5), rng.uniform(-0.6, 0.6))).normalized()
            q = V(*at) + V(rng.uniform(-1.6, 1.6), rng.uniform(-1, 1), rng.uniform(-1.6, 1.6))
            out.append(tube([q, q + d * long * rng.uniform(0.6, 1.1)], [0.42, 0.16], "crate", exact=4))
        return out
    for s_ in (-1, 1):
        d = -3 * math.radians(1) * s_ * 17
        parts += [sleeve([(s_ * 8, 55.5, -0.5), (s_ * 13, 54.9 + d * 0.8, -0.8), (s_ * 18, 54.0 + d, -1.0), (s_ * 22.5, 53.6 + d * 1.2, -1.0)], [4.6, 4.8, 4.2, 3.4], "shirt", 12, 0.5, s_), panel(tube([(s_ * 21.4, 53.7 + d * 1.2, -1), (s_ * 22.6, 53.6 + d * 1.2, -1)], [3.9, 3.8], "canvas", exact=10), 60)]
        parts += straw((s_ * 23, 53.4 + d * 1.2, -1), (s_ * 1, -0.5, 0), 11, 5.5)
    parts += straw((0, 26, 0), (0, -1, 0), 16, 6)
    # A flour-sack head on a crooked neck: button eye, crossed-out eye, sewn mouth.
    sack = trunk(((58.5, 5.4, 4.8, 4.8), (60.4, 3.6, 3.4, 3.4), (62.2, 5.4, 5.2, 5.0), (67, 7.2, 6.8, 6.6), (72.5, 6.6, 6.2, 6.4), (76.0, 3.6, 3.4, 3.6), (77.4, 1.8, 1.6, 1.8), (80.5, 3.0, 2.0, 2.2)), "canvas", 18, 1.1, 0.25, 1)
    face = [sack, panel(tube([around((60.6, 3.7, 3.5, 3.5), math.tau * k / 14, 0.15) for k in range(15)], 0.55, "crate", exact=6), 80), panel(tube([around((77.2, 1.9, 1.7, 1.9), math.tau * k / 10, 0.15) for k in range(11)], 0.4, "crate", exact=6), 80)]
    face += [turned((2.8, 69.4, 5.8), (3.0, 69.5, 7.2), [(0, 1.5), (0.9, 1.45), (1.1, 1.1), (0.8, 0.7)], "black", 12)] + [panel(tube([(-2.8 + u * 1.3, 69.4 + v * 1.3, 6.5), (-2.8, 69.4, 7.0), (-2.8 - u * 1.3, 69.4 - v * 1.3, 6.4)], 0.28, "black", exact=5), 80) for u, v in ((1, 1), (1, -1))]
    face += [panel(tube([(x, 65.6 - 0.06 * x * x * -1 - 0.6, 7.0 - 0.07 * x * x) for x in (-3.6, -1.8, 0, 1.8, 3.6)], 0.2, "black", exact=5), 80)] + [tube([(x, 65.9 + 0.06 * x * x, 7.05 - 0.07 * x * x), (x + 0.2, 64.2 + 0.06 * x * x, 7.05 - 0.07 * x * x)], 0.17, "black", exact=5) for x in (-3, -1.5, 0, 1.5, 3)]
    for o in face:
        moved(o, rot=rz(-9), about=(0, 60, 0))
    body = join(parts + face, "Dummy")
    h, w = 96, 96
    y, x = np.mgrid[0:h, 0:w]
    u, v = (x - 47.5) / 25, (52 - y) / 25
    heart_ = np.clip(-((u * u + v * v - 1) ** 3 - u * u * v ** 3) * 30, 0, 1)
    ring_ = np.clip(3.0 - np.abs(np.hypot(x - 47.5, y - 47.5) - 43), 0, 1)
    bake([body], os.path.join(MODELS, "Dummy"), 512, 0.35, 6, [stamp(np.maximum(heart_, ring_), (0, 44, 8), (-1, 0, 0), (0, 1, 0), 15, (0.55, 0.06, 0.05), 5)])
    preview("Dummy", [body], ((-0.5, 0.15, 1), (1, 0.2, 0.25), (0.4, 0.2, -1)), 640, 1.0, ground=True)
    export([body], "Dummy")
    save_blend("Dummy")


def gibs():
    """What's left: lumps with a bone through them, a rack of ribs, a boot with the foot in, an arm."""
    rng = random.Random(9)

    def meat(name, size, bones=1):
        lumps = [blob((rng.uniform(-1, 1) * size * 0.45, rng.uniform(-1, 1) * size * 0.35, rng.uniform(-1, 1) * size * 0.45), size * rng.uniform(0.5, 0.75), "wound", 8, k, 0.12) for k in range(4)]
        body = panel(fuse(lumps, name, size * 0.1, 260, 3, "wound", displace=size * 0.12), 180)
        extras = [blob(V(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)).normalized() * size * 0.62, size * 0.26, "fat", 7) for _ in range(2)]
        for _ in range(bones):
            d = V(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)).normalized()
            extras += bone(d * -size * 0.3, d * size * 1.35, size * 0.17)
        return join([body, *extras], name)
    pieces = {f"Meat{i}": meat(f"Meat{i}", s, b) for i, (s, b) in enumerate(((3.0, 0), (4.2, 1), (5.2, 2), (2.2, 0)))}
    ribs = [panel(fuse([blob((0, y, -0.8), (3.4 - 0.1 * y, 2.2, 2.4), "wound", 8) for y in (-3.4, -1, 1.4, 3.6)], "torso", 0.6, 300, 3, "wound", displace=0.7), 180)]
    ribs += [turned((0, y + 0.8, -3.0), (0, y - 0.8, -3.0), [(0, 0.7), (0.15, 0.95), (0.8, 0.7), (1.45, 0.95), (1.6, 0.7)], "bone", 7) for y in (4.6, 2.7, 0.8, -1.1, -3.0, -4.9)]
    for k in range(4):
        for x in (-1, 1):
            y, short = 3.8 - k * 2.3, 0.55 if (k, x) in ((1, 1), (3, -1)) else 1
            pts = [V(0, y, -3.0), V(x * 3.2, y + 0.3, -2.4), V(x * 4.9, y - 0.4, 0.2), V(x * 3.9, y - 1.3, 3.0), V(x * 1.4, y - 1.8, 4.2)]
            ribs.append(panel(tube(pts[:3] if short < 1 else pts, [(0.42, 0.62)] * (2 if short < 1 else 4) + [(0.12, 0.2) if short < 1 else (0.36, 0.5)], "bone", exact=6), 75))
    pieces["Ribs"] = join(ribs, "Ribs")
    shaft, foot, laces = boot(0)
    stump = [trunk(((9.6, 2.9, 3.0, 3.0, -0.7), (12.2, 2.6, 2.7, 2.7, -0.7), (13.0, 2.0, 2.1, 2.1, -0.7), (13.3, 1.0, 1.0, 1.0, -0.7)), "wound", 10, 0.9, 0.2), *bone((0, 9, -0.8), (0, 16.2, -0.3), 0.75), blob((1.3, 13.1, -1.4), 0.7, "fat", 7)]
    pieces["Boot"] = moved(join([*shaft, *foot, *laces, *stump], "Boot"), by=(0, -5, 0))
    glove = Hand((0, 0, 0), (1, 0, 0), (0, -0.4, -1), (0, 1, 0), (1.4, 1.4), (0, -1, -4), (0, -1, -9), sweep=(120, 130, 125, 115), start=40).build("gib hand", 700, None, rotten=False, skin="human_a")
    glove += [panel(tube([(0, -1, -4.6), (0, -1, -6), (0, -1, -9.6)], [1.9, 2.1, 2.3], "moss", exact=10), 60), panel(tube([(0, -1, -9.3), (0, -1, -10.4), (0, -1, -10.8)], [2.0, 1.7, 0.8], "wound", exact=9), 75), *bone((0, -1, -9), (0.2, -0.8, -13.4), 0.5)]
    pieces["Arm"] = moved(join(glove, "Arm"), by=(0, 0, 5))
    objs = list(pieces.values())
    for i, o in enumerate(objs):
        o.location.x = i * 15
    bake(objs, os.path.join(MODELS, "Gibs"), 512, 0.15, 2, [], 0.3, dusty=False)
    preview("Gibs", objs[:4], ((0, 0.5, -1),))
    preview("GibsB", objs[4:], ((0, 0.5, -1), (0.4, 0.4, 1)))
    for o in objs:
        o.location.x = 0
    export(objs, "Gibs")
    save_blend("Gibs")


ALL = {
    "zombie": zombie,
    "hunter_a": lambda: hunter("HunterA", "butcher", "human_a", "hair_brown"),
    "hunter_b": lambda: hunter("HunterB", "soldier", "human_b", "hair_dark"),
    "hunter_c": lambda: hunter("HunterC", "docker", "human_c", "hair_dark"),
    "hunter_d": lambda: hunter("HunterD", "fisher", "human_a", "hair_blond"),
    "dummy": dummy, "gibs": gibs,
}
