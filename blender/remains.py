"""What the props have in common: this town ships people. Bones, skulls, arms, what leaks, and a crow."""
from lib import *


def blob(at, r, mat, n=9, seed=0, rough=0.0, turn=None):
    """A smooth lump. `r`: a number or (x, y, z)."""
    rng = random.Random(seed)
    r = r if isinstance(r, (tuple, list)) else (r, r, r)
    off = [rng.uniform(1 - rough, 1 + rough) for _ in range(n)]
    rings = []
    for k in range(1, 6):
        a = math.pi * k / 6
        rings.append([V(math.cos(t) * math.sin(a) * r[0] * off[i], -math.cos(a) * r[1], math.sin(t) * math.sin(a) * r[2] * off[i]) for i, t in enumerate(math.tau * i / n for i in range(n))])
    return panel(loft([[V(*at) + (turn @ q if turn else q) for q in ring] for ring in rings], mat, 0), 75)


def bone(a, b, r=1.2, mat="bone"):
    """A long bone: thin in the shaft, two knuckles at each end."""
    a, b = V(*a), V(*b)
    d = (b - a).normalized()
    s, _ = frame(d)
    parts = [panel(tube([a, a.lerp(b, 0.12), a.lerp(b, 0.5), a.lerp(b, 0.88), b], [r * 1.3, r, r * 0.8, r, r * 1.3], mat, exact=6), 60)]
    return parts + [blob(e + s * r * k, r * 1.35, mat, 6) for e in (a, b) for k in (-0.85, 0.85)]


def skull(at, k=1.0, turn=None):
    """About 9 across at k = 1, looking down +z."""
    turn = turn or Matrix.Identity(3)
    put = lambda x, y, z: tuple(V(*at) + turn @ (V(x, y, z) * k))
    head = blob((0, 0, 0), (4.6, 4.8, 5.6), "bone", 10)
    face = hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((3.7, 0.6, 4.2), (4, -1.6, 3), (2.7, -5.2, 4.4), (2.5, -1.4, 5.8), (2.4, -5, 1.6), (3.4, 1.9, 4.5), (3, 1.7, 5.3))], "bone", 0.35)
    jaw = hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((2.5, -6.1, 4.6), (2.2, -8, 4.4), (3.3, -4.4, -0.6), (3, -6, -0.8))], "bone", 0.3)
    dark = [blob((s_ * 1.95, -0.2, 4.7), (1.35, 1.5, 1.35), "black", 8) for s_ in (-1, 1)]
    dark.append(hull([(0, -1, 6.1), (-0.7, -2.4, 6), (0.7, -2.4, 6), (0, -1.8, 4.6)], "black"))
    teeth = [box((x * 0.95, -5.5, 4.75 - abs(x) * 0.18), (0.8, 1.3, 0.7), "enamel", edge=0) for x in (-2, -1, 0, 1, 2)]
    parts = [head, face, jaw, *dark, *teeth]
    for o in parts:
        for v in o.data.vertices:
            v.co = B(put(-v.co.x, v.co.z, -v.co.y))
    return parts


def limp_hand(wrist, along, palm, curl=0.4, k=1.0, mat="deadskin", spread=0.12):
    """A hand off the end of an arm. `along`: where the fingers point. `palm`: which way it closes."""
    w, d = V(*wrist), V(*along).normalized()
    n = V(*palm)
    n = (n - d * n.dot(d)).normalized()
    s = d.cross(n)
    fingers = []
    for i, long in enumerate((0.9, 1.05, 1, 0.8)):
        pts, a = [w + d * 7.6 * k + s * (i - 1.5) * 1.95 * k], 0
        for seg in (3.8, 3, 2.4):
            a += curl
            pts.append(pts[-1] + (d * math.cos(a) + n * math.sin(a) + s * (i - 1.5) * spread) * seg * long * k)
        fingers.append(pts)
    t = w + d * 2.6 * k - s * 3 * k
    thumb = [t, t + (d * 0.75 - s * 0.6 + n * 0.2) * 3.4 * k, t + (d * 1.7 - s * 0.75 + n * 0.9) * 3.4 * k]
    return hand([(w - d * 2 * k, 2.0 * k, 1.6 * k, 0.3), (w + d * 2.5 * k, 3.0 * k, 1.5 * k, 0.3), (w + d * 8 * k, 3.9 * k, 1.2 * k, 0.3)], fingers, thumb, mat, thick=0.82 * k)


def arm(shoulder, elbow, wrist, along, palm, sleeve="canvas", curl=0.4, k=1.0):
    """A sleeve and what is in it."""
    s, e, w = V(*shoulder), V(*elbow), V(*wrist)
    cuff = e.lerp(w, 0.62)
    parts = [panel(tube([s, s.lerp(e, 0.85), e.lerp(w, 0.15), cuff], [3.9 * k, 3.5 * k, 3.5 * k, 3.3 * k], sleeve, exact=8), 60), panel(tube([e.lerp(w, 0.5), w], [2.5 * k, 2 * k], "deadskin", exact=8), 60)]
    return parts + limp_hand(w, along, palm, curl, k)


def seep(at, length, wide, out, seed=0):
    """Something thick running down a flat upright wall. `out`: the way the wall faces."""
    o, side_ = V(*out).normalized(), V(0, 1, 0).cross(V(*out)).normalized()
    ys = list(np.arange(0, length, max(1.6, length / 16))) + [length + q * wide for q in (0.1, 0.55, 0.95, 1.15)]
    verts, n = [], 7
    for y in ys:
        left = length - y
        w = wide * (1.5 - 0.7 * min(1, y / (wide * 3))) * (1 + 0.16 * math.sin(y * 0.9 / wide + seed))
        w = wide * 1.2 * math.sqrt(max(0, 1 - (left / (wide * 1.2)) ** 2)) if left < 0 else max(w, wide * 1.2 * math.exp(-(left / (wide * 1.6)) ** 2))
        for k in range(n):
            u = k / (n - 1) * 2 - 1
            verts.append(V(*at) - V(0, y, 0) + side_ * (u * w + math.sin(y * 0.3 / wide + seed) * wide * 0.25) + o * (wide * 0.55 * math.sqrt(1 - u * u) - 0.1))
    faces = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(ys) - 1) for k in range(n - 1)]
    obj = make("run", verts, faces, "gore")
    if sum(f.normal.dot(B(o)) for f in obj.data.polygons) < 0:
        obj.data.flip_normals()
    return panel(obj, 80)


def puddle(x, z, r, seed, y=0.0, mat="gore"):
    rng = random.Random(seed)
    ring = [(math.cos(k * math.tau / 14) * r * j, math.sin(k * math.tau / 14) * r * j * 0.8) for k in range(14) for j in (rng.uniform(0.75, 1.15),)]
    t = min(1, r / 9)
    return panel(loft([[(x + a * k, y + h * t, z + b * k) for a, b in ring] for h, k in ((0, 1), (0.45, 0.96), (0.7, 0.86))], mat, 0), 80)


def crow(at, k=1.0, face=0.0):
    """Perched, 14 long at k = 1, with something it has found."""
    body = [panel(tube([(0, 6, -6), (0, 6.6, -3), (0, 7.6, 0.5), (0, 9.4, 3), (0, 10.8, 4)], [(1.2, 0.8), (2.5, 2.2), (2.9, 2.7), (2, 2), (1.5, 1.6)], "hat", exact=8), 70), blob((0, 11.6, 4.8), (1.7, 1.7, 2), "hat", 8)]
    body += [hull([(-0.55, 11.9, 6.2), (0.55, 11.9, 6.2), (0, 10.7, 6.2), (0, 11, 9.4)], "black"), hull([(-1.7, 6.2, -5), (1.7, 6.2, -5), (-1.9, 5, -12), (1.9, 5, -12), (0, 7, -5), (0, 5.8, -12)], "hat")]
    body += [hull([(s * 2.6, 9, 0.5), (s * 3.2, 7, 0.5), (s * 2, 8.4, 2.6), (s * 2.2, 5.6, -8.5), (s * 1.4, 6.8, -7)], "hat") for s in (-1, 1)]
    body += [tube([(s * 1.1, 5.6, 0), (s * 1.2, 2.4, 0.8), (s * 1.2, 0, 0.2)], [0.45] * 3, "black", 4) for s in (-1, 1)] + [blob((0, 10.8, 9.8), 1.1, "enamel", 8), blob((0, 10.9, 10.6), 0.5, "black", 6)]
    return [moved(moved(o, scale=k), at, ry(face)) for o in body]


def rivets(points, facing, r=1.4, mat="darksteel"):
    f = V(*facing)
    return [lathe(V(*q) - f * 0.2, V(*q) + f * r * 0.55, [(0, r), (r * 0.55, r * 0.6)], mat, exact=6) for q in points]


def sheet_over(rail_a, rail_b, front_drop, back_drop, mat="canvas", seed=0, out=(0, 0, 1)):
    """Cloth hung over a rail, with folds."""
    rng = random.Random(seed)
    a, b, o = V(*rail_a), V(*rail_b), V(*out)
    n = 13
    path = [(-1, back_drop), (-1, back_drop * 0.5), (-1, 2), (0, -1.2), (1, 2), (1, front_drop * 0.4), (1, front_drop * 0.75), (1, front_drop)]
    front, rear = [], []
    for k in range(n):
        q = a.lerp(b, k / (n - 1))
        wave, hem = math.sin(k * 2.1 + seed), rng.uniform(0.86, 1.06)
        for s, y in path:
            fold = min(1, max(0, y) / 14) * wave * 1.8
            p_ = q + o * (s * 2 + fold) - V(0, y * (hem if abs(y) > 8 else 1), 0)
            front.append(p_)
    m = len(path)
    faces = [(k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i) for k in range(n - 1) for i in range(m - 1)]
    obj = make("cloth", front, faces, mat)
    mod = obj.modifiers.new("thick", "SOLIDIFY")
    mod.thickness = 0.7
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return panel(obj, 60)
