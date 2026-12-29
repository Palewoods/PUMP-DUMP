"""The chairman's likeness, seventy feet from the coffee: a man of brushwood round a dark frame, with a carved mask, and
the people who missed their targets where his stomach should be. It's grown over a proper body, not built out of boxes."""
from flesh import *
from characters import smooth

# Drawn as a man 72 tall, and then this many times bigger.
K = 7.2
RINGS, SIDES = 5, 4

# What he's made of: from, to, how thick at each end. Faces +z; one hand out for you to shake, the other for his briefcase.
LIMBS = {
    "thighL": ((-3.9, 37, -0.4), (-5.2, 20, 0.7), 4.2, 3.0), "shinL": ((-5.2, 20, 0.7), (-5.6, 0, -0.3), 3.0, 3.0),
    "thighR": ((3.9, 37, -0.4), (5.0, 20, 1.6), 4.2, 3.0), "shinR": ((5.0, 20, 1.6), (5.9, 0, 1.6), 3.0, 3.0),
    "armL": ((-8.6, 55.2, 0.6), (-12.2, 44.2, -1.0), 3.0, 2.4), "foreL": ((-12.2, 44.2, -1.0), (-12.6, 32.5, 2.4), 2.4, 1.8),
    "armR": ((8.6, 55.2, 0.6), (12.4, 45.2, 3.6), 3.0, 2.4), "foreR": ((12.4, 45.2, 3.6), (8.6, 40.6, 14.6), 2.4, 1.7),
    "back": ((0, 34, -0.3), (0, 58, 1.4), 1, 1), "neck": ((0, 57, 1.2), (0.3, 70, 3.2), 2.4, 2.4),
}
CAGE = egg((0.3, 41.0, 5.4), (6.2, 7.4, 6.2))


def body():
    b = Lump().add(egg((0, 51.5, 0.7), (8.0, 7.6, 5.2))).add(egg((0, 42.5, 0.2), (7.0, 7.4, 4.9)), 2.5).add(egg((0, 35.5, -0.4), (8.0, 5.4, 5.6)), 2.0)
    b.add(cone((-8.4, 56, 0.6), (8.4, 56, 0.6), 2.9), 2.0)
    for name, (a, c, r0, r1) in LIMBS.items():
        if name not in ("back", "neck"):
            b.add(cone(a, c, r0, r1), 1.4)
    for s in (-1, 1):
        x, z = LIMBS["shinL" if s < 0 else "shinR"][1][0], LIMBS["shinL" if s < 0 else "shinR"][1][2]
        b.add(egg((x, 0.6, z + 2.4), (2.9, 2.6, 5.4)), 1.0)
    return b.add(cone((0, 57, 1.2), (0.2, 62, 2.0), 2.7, 2.6), 1.2).add(egg((0.3, 66.2, 2.0), (4.3, 5.4, 4.9)), 0.8)


def slope(field, p):
    e = 0.05
    n = np.stack([field(p + d) - field(p - d) for d in np.eye(3, dtype=np.float32) * e], 1)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)


def limb_of(p):
    """Which limb each point belongs to, by name, and which way that limb runs."""
    names, best, which = list(LIMBS), np.full(len(p), 1e3), np.zeros(len(p), int)
    for i, n in enumerate(names):
        a, c, r0, r1 = LIMBS[n]
        d = cone(a, c, r0, r1)(p) - (5.5 if n == "back" else 1.2 if n == "neck" else 0)
        which = np.where(d < best, i, which)
        best = np.minimum(best, d)
    way = np.array([np.subtract(LIMBS[n][1], LIMBS[n][0]) for n in names], float)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    return np.array(names)[which], way[which]


class Brush:
    """Sticks, thousands of them. A few are really painted; the rest are the same ones bent another way, with the same
    piece of the picture, or there'd be no picture left for anything else."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.lines, self.thick, self.kind = [], [], []

    def add(self, lines, thick, kinds):
        """`lines`: sticks by RINGS by 3, a man's size. `kinds`: which samples they may copy."""
        self.lines.append(lines * K)
        self.thick.append(np.broadcast_to(np.asarray(thick, float) * K, len(lines)))
        self.kind.append(self.rng.choice(kinds, len(lines)))

    def straight(self, a, b, thick, kinds, bow=0.04):
        a, b = np.asarray(a, float), np.asarray(b, float)
        t = np.linspace(0, 1, RINGS)[None, :, None]
        long = np.linalg.norm(b - a, axis=1)[:, None, None]
        self.add(a[:, None] * (1 - t) + b[:, None] * t + np.sin(math.pi * t) * self.rng.normal(0, bow, (len(a), 1, 3)) * long, thick, kinds)

    def samples(self):
        """Twelve to paint, laid out clear of everything: four dark, four brown, four grey."""
        out = []
        for k in range(12):
            ring = [[V(3000 + 60 * k + math.cos(math.tau * i / SIDES) * 2.6, 60 + 26 * j, math.sin(math.tau * i / SIDES) * 2.6) for i in range(SIDES)] for j in range(RINGS)]
            faces = [(j * SIDES + i, j * SIDES + (i + 1) % SIDES, (j + 1) * SIDES + (i + 1) % SIDES, (j + 1) * SIDES + i) for j in range(RINGS - 1) for i in range(SIDES)] + [tuple(range(SIDES)), tuple(range((RINGS - 1) * SIDES, RINGS * SIDES))]
            out.append(make("sample", [q for r in ring for q in r], faces, ("bark", "brush", "stave")[k // 4]))
        return out

    def grow(self, painted):
        """Every stick as one object, with the pictures of the samples in `painted`; the samples themselves go."""
        mesh = painted.data
        n = RINGS * SIDES
        here = [v.index for v in mesh.vertices if -(painted.matrix_world @ v.co).x > 2000]
        middle = {i: int((-(painted.matrix_world @ mesh.vertices[i].co).x - 2970) // 60) for i in here}
        uv = mesh.uv_layers.active.data
        first = {}
        for i in here:
            first[middle[i]] = min(first.get(middle[i], i), i)
        faces, marks = {k: [] for k in first}, {k: [] for k in first}
        for p in mesh.polygons:
            k = middle.get(p.vertices[0])
            if k is not None:
                faces[k].append([v - first[k] for v in p.vertices])
                marks[k] += [tuple(uv[i].uv) for i in p.loop_indices]
        lines, thick, kind = np.concatenate(self.lines), np.concatenate(self.thick), np.concatenate(self.kind)
        run = np.gradient(lines, axis=1)
        run /= np.maximum(np.linalg.norm(run, axis=2, keepdims=True), 1e-6)
        side = np.cross(run, np.array((0.31, 0.2, 0.93)))
        side /= np.linalg.norm(side, axis=2, keepdims=True)
        other = np.cross(run, side)
        a = np.arange(SIDES) * math.tau / SIDES + self.rng.uniform(0, 6, (len(lines), 1))
        size = thick[:, None] * np.array((1.0, 1.06, 0.92, 0.78, 0.5)) * self.rng.uniform(0.86, 1.14, (len(lines), RINGS))
        pts = lines[:, :, None] + (np.cos(a)[:, None, :, None] * side[:, :, None] + np.sin(a)[:, None, :, None] * other[:, :, None]) * size[:, :, None, None]
        pts = pts.reshape(-1, 3)
        new = bpy.data.meshes.new("brush")
        new.from_pydata(np.stack([-pts[:, 0], -pts[:, 2], pts[:, 1]], 1).tolist(), [], [[v + i * n for v in f] for i, k in enumerate(kind) for f in faces[k]])
        new.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for k in kind for m in marks[k] for c in m])
        new.materials.append(mesh.materials[0])
        obj = bpy.data.objects.new("brush", new)
        bpy.context.scene.collection.objects.link(obj)
        bm = bmesh.new()
        bm.from_mesh(new)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(new)
        bm.free()
        gone = set(here)
        edit(painted, lambda bm: bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in gone], context="VERTS"))
        print("STICKS", len(lines))
        return panel(obj, 60)


DARK, BROWN, GREY = [0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11]


def thatch(brush, field, count, long, thick, lift, kinds, where, stray=0.16, loose=0.0, tries=60):
    """Lay sticks on a body the way its limbs run. `lift`: how far out they lie, from and to. `stray`: how far they wander
    off that way. `loose`: how many of them have sprung out at the end."""
    rng = brush.rng
    p = rng.uniform((-17, -1, -9), (17, 73, 20), (count * tries, 3)).astype(np.float32)
    p = p[np.abs(field(p)) < 0.5]
    p = p[where(p)][:count]
    name, way = limb_of(p)
    n = slope(field, p)
    way = way + np.cross(n, way) * rng.normal(0, stray, (len(p), 1))
    half = rng.uniform(*long, len(p))[:, None] / 2
    height = rng.uniform(*lift, len(p))
    line = np.zeros((len(p), RINGS, 3))
    for s in (-1, 1):
        q, w = p.copy(), way.copy() * s
        for j in range(3):
            q = q - slope(field, q) * (field(q) - height)[:, None]
            line[:, 2 + s * j] = q
            if j < 2:
                n = slope(field, q)
                w = w - n * np.sum(w * n, 1, keepdims=True)
                w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-6)
                q = (q + w * half / 2).astype(np.float32)
    clear = ~(CAGE(line.reshape(-1, 3).astype(np.float32)) < 0.15).reshape(-1, RINGS).any(1)  # nothing across the cage but its stakes
    line = line[clear]
    p = p[clear]
    sprung = rng.random(len(p)) < loose
    line[sprung, 4] += slope(field, line[sprung, 4].astype(np.float32)) * rng.uniform(0.8, 3.0, (sprung.sum(), 1))
    line[sprung, 3] += slope(field, line[sprung, 3].astype(np.float32)) * rng.uniform(0.1, 0.8, (sprung.sum(), 1))
    brush.add(line, rng.uniform(*thick, len(p)), kinds)


def lashing(field, limb, at, turns=3, thick=0.3):
    """Rope round a limb, `at` of the way along it, drawn in tight, with its ends hanging."""
    a, c, *_ = LIMBS[limb]
    a, c = np.array(a, float), np.array(c, float)
    way = (c - a) / np.linalg.norm(c - a)
    side = np.cross(way, (0.1, 0.3, 1.0))
    side /= np.linalg.norm(side)
    other = np.cross(way, side)
    pts = []
    for k in range(18 * turns + 1):
        t = math.tau * k / 18
        out = side * math.cos(t) + other * math.sin(t)
        q = a + (c - a) * at + way * (k / 18 * thick * 1.9 + 0.12 * math.sin(k * 1.7))
        far = np.arange(0.5, 12, 0.1)[:, None]
        d = field((q + out * far).astype(np.float32))
        pts.append(q + out * (float(far[np.argmax(d > 0.45)][0]) if (d > 0.45).any() else 3))
    rope = [panel(tube([V(*(q * K)) for q in pts], [thick * K] * len(pts), "hemp", exact=6), 60)]
    for k, drop in ((0, 3.4), (-1, 2.2)):
        q = V(*(pts[k] * K))
        rope.append(panel(tube([q, q + V(0.3, -0.4 * drop, 0.5) * K, q + V(0.5, -drop, 0.4) * K], [thick * K, thick * K, thick * 0.8 * K], "hemp", exact=5), 60))
    return rope


def mask():
    """Five boards, side by side and not quite level, carved into one agreeable face. The eyes go right through."""
    whole = Lump().add(egg((0, 0, -3.6), (4.9, 6.9, 5.6)))
    whole.add(cone((0.5, 1.75, 1.35), (3.0, 1.95, 0.5), 0.5, 0.4), 0.6, True).add(cone((0, 1.6, 1.6), (0, -1.0, 2.8), 0.5, 0.75), 0.7).add(egg((0, -1.2, 2.2), (1.1, 0.65, 0.9)), 0.4)
    whole.add(egg((2.5, -1.0, 0.7), (1.3, 1.1, 0.9)), 0.8, True).add(egg((0, -4.6, 1.0), (1.7, 1.2, 0.9)), 0.8)
    whole.cut(egg((1.85, 0.75, 1.9), (1.05, 0.62, 1.1)), 0.5, True)
    whole.cut(cone((-1.9, -2.6, 1.6), (0, -3.05, 2.3), 0.27), 0.25).cut(cone((1.9, -2.45, 1.6), (0, -3.05, 2.3), 0.27), 0.25)
    whole.cut(cone((2.0, -1.4, 2.1), (2.5, -3.0, 1.3), 0.14), 0.3, True)
    parts = []
    for k, (off, top, foot) in enumerate(((-0.35, 4.9, -4.2), (0.1, 6.3, -5.9), (0.0, 6.9, -6.6), (0.28, 6.0, -6.1), (-0.2, 5.3, -3.7))):
        x = -3.8 + 1.9 * k
        def board(p, x=x, off=off, top=top, foot=foot):
            q = p - np.array((0, 0, off), np.float32)
            d = np.maximum(whole(q), -whole(q + np.array((0, 0, 1.0), np.float32)))  # hollow behind
            d = np.maximum(d, np.abs(p[:, 0] - x) - 0.92)
            d = np.maximum(d, np.maximum(p[:, 1] - top - 0.5 * (p[:, 0] - x), foot - p[:, 1]))
            d = np.maximum(d, -1.2 - p[:, 2])
            for s in (-1, 1):
                d = np.maximum(d, 1 - np.hypot((p[:, 0] - s * 1.85) / 0.62, (p[:, 1] - 0.72) / 0.4))
            return d + 0.05 * (2 * fbm(p.astype(float), (2.6, 0.25, 2.6), 5 + k, 2) - 1)
        parts.append(Lump().add(board).mesh((x - 1.2, -7.2, -1.8), (x + 1.2, 7.6, 4.2), 0.1, "stave", 1500))
    for x, y in ((-3.8, 3.4), (-1.9, 4.6), (0, 5.2), (1.9, 4.5), (3.8, 3.6), (-1.9, -4.8), (0.1, -5.6), (1.9, -4.9)):
        z = max(o.z for o in (V(-v.co.x, v.co.z, -v.co.y) for q in parts for v in q.data.vertices) if abs(o.x - x) < 0.3 and abs(o.y - y) < 0.3)
        parts.append(panel(turned(V(x, y, z - 0.1), V(x, y, z + 0.16), [(0, 0.24), (0.2, 0.26), (0.26, 0.12)], "darksteel", 8), 40))
    return [moved(o, by=V(0.3, 66.0, 6.6) * K, rot=rx(13) @ rz(-3), scale=K) for o in parts]


def effigy():
    from yard import shrouded
    field = body()
    brush = Brush(5)
    rng = brush.rng
    inside = lambda p: CAGE(p) < 0.3
    solid = Lump()
    solid.steps = [*field.steps]
    solid.cut(CAGE, 0.6)
    core = solid.mesh((-17, -3, -9), (17, 73, 20), 0.5, "bark", 5000, grow=-0.35, rough=0.25, seed=3)
    parts = [moved(core, scale=K)]

    trouser = lambda p: (p[:, 1] < 36) & (np.abs(p[:, 0]) < 11)
    jacket = lambda p: (p[:, 1] > 31.5 + 1.2 * np.sin(p[:, 0] * 2.2)) & (p[:, 1] < 59.5) & ~inside(p)
    hair = lambda p: (p[:, 1] > 60) & ((p[:, 2] < 4.2) | (p[:, 1] > 70.5))
    thatch(brush, field, 330, (9, 17), (0.17, 0.3), (0.0, 0.35), DARK, trouser, 0.1)
    thatch(brush, field, 230, (8, 16), (0.14, 0.27), (0.3, 0.8), DARK, trouser, 0.18, 0.12)
    # The jacket lies over that, thicker, and stops in a ragged hem.
    thatch(brush, field, 480, (7, 13), (0.2, 0.36), (0.3, 0.9), BROWN, jacket, 0.13)
    thatch(brush, field, 400, (6, 13), (0.15, 0.32), (0.9, 1.7), BROWN + GREY, jacket, 0.24, 0.16)
    thatch(brush, field, 230, (4, 8), (0.14, 0.26), (0.1, 0.9), DARK, hair, 0.2, 0.25, 700)
    # His feet are bound out of thicker stuff.
    thatch(brush, field, 90, (6, 10), (0.25, 0.4), (0.1, 0.5), DARK, lambda p: p[:, 1] < 5, 0.5)

    # The cage in his front: stakes, bent round what's inside.
    for k in range(7):
        x = -5.0 + 1.75 * k + rng.uniform(-0.25, 0.25)
        ys = np.array((32.4, 36.0, 41.0, 46.2, 50.4)) + rng.uniform(-0.6, 0.6)
        z = [0] * 5
        for j, y in enumerate(ys):
            far = np.linspace(9, 0, 181)
            d = field(np.stack([np.full(181, x), np.full(181, y), far], 1).astype(np.float32))
            z[j] = far[np.argmax(d < 0)] + 0.45
        lean = rng.uniform(-0.5, 0.5)
        brush.add(np.array([[[x + lean * (j - 2) * 0.3, y, z[j]] for j, y in enumerate(ys)]]), 0.4, GREY)
    # Two of them, on their feet in there, more or less.
    for x, z, a, low, kind in ((-2.4, 3.0, 14, 32.6, 0), (2.3, 3.6, -20, 33.4, 1)):
        for o in shrouded(lambda px, py, pz: V(px, py, pz), kind):
            o = moved(o, rot=ry(a) @ rz(2 * x), scale=1.36)
            thin(o, 7000)
            parts.append(moved(o, by=(x * K, low * K + 8, z * K)))
    # The hand he's holding out: five forked branches, bound at the wrist.
    wrist = np.array(LIMBS["foreR"][1])
    out, across = np.array((-0.32, -0.32, 0.9)), np.array((0.93, 0.1, 0.35))
    out /= np.linalg.norm(out)
    for k in range(5):
        u = (k - 1.7) * 0.72
        base = wrist - out * 3 + across * u * 0.6
        knuckle = wrist + out * (3.7 - 0.2 * (k - 2) ** 2) + across * u * 1.9
        if k == 4:  # the thumb
            knuckle = wrist + out * 1.6 + across * 3.0 + np.array((0, 1.2, 0))
        tip = knuckle + out * (4.4 - 0.4 * abs(k - 1.5)) + np.array((0, -1.3 + 0.25 * k, 0)) + across * (0.35 * u if k < 4 else 0.6)
        brush.add(np.array([[base, (base + knuckle) / 2, knuckle, (knuckle + tip) / 2 + np.array((0, 0.25, 0)), tip]]), 0.6, BROWN)
        brush.add(np.array([[base + 0.4, (base + knuckle) / 2 + 0.35, knuckle + 0.15, knuckle + out * 1.2 + across * 0.8, knuckle + out * 2.4 + across * 1.3 + np.array((0, 0.5, 0))]]), 0.22, DARK)
    for limb, at in (("foreR", 0.9), ("foreR", 0.12), ("armR", 0.45), ("foreL", 0.9), ("foreL", 0.1), ("armL", 0.45), ("shinL", 0.03), ("shinR", 0.03), ("shinL", 0.72), ("shinR", 0.72), ("neck", 0.22)):
        parts += lashing(field, limb, at, 4 if limb == "neck" else 3)

    # The briefcase: what freight comes in, strapped, with a branch for a handle.
    case, grip = V(-12.8, 25.6, 2.6), V(*LIMBS["foreL"][1])
    boards = [box((0, 4.1 - 2.05 * k, z), (17.5 + 0.5 * math.sin(k * 5), 1.92, 0.5), "stave", rot=rz(0.9 * math.sin(k * 3.1)), edge=0.08) for k in range(5) for z in (-1.9, 1.9)]
    boards += [box((s * 8.4, 0, 0), (0.6, 10.2, 3.5), "crate", edge=0.08) for s in (-1, 1)] + [box((0, y, 0), (17, 0.5, 3.6), "crate", edge=0.08) for y in (-4.9, 4.9)]
    boards += [box((s * 5.2, 0, 0), (1.3, 10.9, 4.7), "leather", edge=0.12) for s in (-1, 1)]
    parts += [moved(moved(o, rot=ry(84) @ rz(5)), by=case * K, scale=K * 0.88) for o in boards]
    parts.append(panel(tube([(case + V(-0.3, 5, -3)) * K, (grip + V(0, -1.4, -1.8)) * K, (grip + V(0, -1.6, 1.6)) * K, (case + V(0.2, 5, 3.4)) * K], [0.4 * K] * 4, "bark", exact=7), 60))

    # A real tie, ordered specially, that the weather has been at.
    rows = []
    for j in range(15):
        t = j / 14
        y, w = lerp(57.6, 46.0, t), lerp(0.85, 1.75, t) * (1 if j < 14 else 0.6)
        far = np.linspace(12, 0, 241)
        z = far[np.argmax(field(np.stack([np.full(241, 0.4), np.full(241, y), far], 1).astype(np.float32)) < 0)] + 1.7 + 0.9 * smooth(0.55, 1, t)
        x = 0.4 - 1.5 * smooth(0.4, 1, t) ** 2
        rows.append([V(x + u * w, y - 0.8 * (1 - abs(u)) * smooth(0.9, 1, t) + 0.5 * u * t, z + 0.35 * math.sin(3 * u + 5 * t)) * K for u in (-1, -0.6, -0.2, 0.2, 0.6, 1)])
    parts.append(sewn(sheet(rows, "bunting"), 2.0, 700))
    parts.append(panel(hull([V(0.4 + x * w, y, z) * K for x in (-1, 1) for w, y in ((1.35, 59.0), (0.85, 56.9)) for z in (5.0, 7.2)], "bunting", 3), 60))
    parts += mask()

    # Faggots stacked against his legs, and a ladder up the back, where they get in.
    count = 330
    a, far = rng.uniform(0, math.tau, count), rng.uniform(5, 15.5, count)
    foot = np.stack([np.cos(a) * far * 1.25, rng.uniform(-0.3, 1.2, count) + np.maximum(0, 10 - far) * 0.55, np.sin(a) * far + 0.6], 1)
    in_ = -np.stack([np.cos(a), np.zeros(count), np.sin(a)], 1) * rng.uniform(1, 7, (count, 1))
    brush.straight(foot, foot + in_ + np.stack([rng.normal(0, 2.4, count), rng.uniform(2.2, 9, count) * np.interp(far, (5, 15.5), (1.3, 0.35)), rng.normal(0, 2.4, count)], 1), rng.uniform(0.16, 0.42, count), DARK + BROWN + GREY)
    for k in range(9):  # tied bundles, lying about the edge
        b = math.tau * (k + 0.3) / 9
        if abs(math.sin(b) - 1) < 0.2:
            continue
        mid, lie = np.array((math.cos(b) * 17, 1.4, math.sin(b) * 14 + 0.6)), np.array((-math.sin(b + 0.4), 0.05, math.cos(b + 0.4)))
        off = np.stack([rng.normal(0, 0.75, 16), np.abs(rng.normal(0, 0.8, 16)) - 0.7, rng.normal(0, 0.75, 16)], 1)
        end = rng.uniform(4, 6, (16, 1))
        brush.straight(mid + off - lie * end, mid + off * 0.9 + lie * end, rng.uniform(0.16, 0.34, 16), [*(DARK if k % 2 else BROWN)], 0.02)
        ring = [V(*(mid + (np.cross(lie, (0, 1, 0)) * math.cos(t) * 1.75 + np.array((0, 1.5, 0)) * math.sin(t)))) * K for t in (math.tau * i / 12 for i in range(13))]
        parts.append(panel(tube(ring, [0.22 * K] * 13, "hemp", exact=5), 60))
    for s in (-1, 1):
        parts.append(panel(tube([V(s * 1.9, -0.3, -15) * K, V(s * 1.75, 24, -10.6) * K, V(s * 1.6, 50, -5.6) * K], [0.42 * K, 0.38 * K, 0.33 * K], "stave", exact=7), 60))
    for k in range(17):
        t = (k + 0.7) / 17.5
        q = V(0, 50 * t, lerp(-15, -5.6, t))
        parts.append(panel(tube([(q + V(-2.3, rng.uniform(-0.2, 0.2), 0)) * K, (q + V(2.3, rng.uniform(-0.2, 0.2), 0)) * K], [0.26 * K] * 2, "stave", exact=6), 60))

    obj = join([*parts, *brush.samples()], "Effigy")
    bake([obj], os.path.join(MODELS, "Effigy"), 2048, 0.6, 26, [], 2.5, real="world")
    obj = join([obj, brush.grow(obj)], "Effigy")
    print("TRIS", sum(len(p.vertices) - 2 for p in obj.data.polygons))
    preview("Effigy", [obj], ((0.5, 0.08, 1), (-1.2, 0.2, -1), (-0.3, -0.1, 1)), 900, 0.95, ground=True)
    export([obj], "Effigy")


ALL = {"effigy": effigy}
