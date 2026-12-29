"""Morrow Freight's own yard: what the parcels wait in, what moves them, and the parcels. Trains lie along x, everything
else faces +z, and the sizes match the plain boxes the game collides with (Levels.BuildYard)."""
from props import BACK, CREAM, INK, back, finish, front
from remains import *
from scenery import bogie, disc, post, rod
from suburb import wall, window
from glyphs import lines, text
from weather import drip, stamp

# Somebody standing in a sack: height, half width, half depth, how far forward.
SHAPE = ((0, 1.6, 1.8, 1.8), (0.9, 5, 5.4, 1.9), (2.6, 6.3, 6.8, 1.9), (6, 6, 5.2, 0.6), (15, 6.8, 5.2, -0.3), (23, 6.3, 4.8, 0.3), (33, 8, 6, 0), (38, 8.6, 6.4, -0.4), (44, 7.4, 5.2, 0), (52, 9.4, 6, 0.2),
         (57.5, 10, 5.2, -0.2), (60, 7.4, 4.6, 0), (61.6, 4.4, 4.2, 0.6), (64, 4.3, 5, 1.3), (67.6, 4.6, 5.4, 1), (70.2, 3.9, 4.6, 0.8), (71.8, 2.4, 2.9, 0.6), (72.6, 0.5, 0.6, 0.5))
STRAPS = (20, 41, 53)


SACKS = {}


def sack(kind):
    """The canvas round one body, as (points, faces): a sleeve a tenth too big, gathered at the head, the feet and each
    strap, and left to hang by the cloth solver. Folds drawn by hand look like clay."""
    if kind in SACKS:
        return SACKS[kind]
    turn, n, m = (3, -4)[kind], 72, 0.0254  # the solver thinks in metres
    keys = np.array(SHAPE)
    at = lambda y: [float(np.interp(y, keys[:, 0], keys[:, k])) for k in (1, 2, 3)]
    limb = lambda *q: panel(tube([p[:3] for p in q], [p[3] for p in q], "canvas", exact=12), 60)
    body = [limb((s * 3.2, 1.5, 4.6, 1.5), (s * 3.2, 2, 0, 2), (s * 3.1, 14, -0.6, 2.4), (s * 3.2, 21, 0.4, 2.5), (s * 3.9, 36, 0, 3.8)) for s in (-1, 1)]
    body += [limb((0, 32, 0, (6.8, 4)), (0, 38, -0.4, (7, 4.6)), (0, 45, 0, (5.6, 3.8)), (0, 53, 0.2, (7.2, 4.4)), (0, 57.6, -0.2, (7.6, 3.2)), (0, 59.4, 0, (4, 2.6))), limb((0, 56, 0, 2.6), (0, 63, 0.8, 2.5))]
    for s in (-1, 1):  # arms folded, one over the other
        body.append(limb((s * 7.6, 56.4, -0.2, 2.3), (s * 8.4, 46, 0.6, 2.1), (s * 6.4, 44.5, 4, 1.8), (-s * 3.6, 47.5 + s * 1.2, 5.4 + s * 0.5, 1.5)))
    face = [blob((0, 66.6, 0.6), (3.2, 4.7, 4), "canvas", 14), blob((0, 62.6, 2.6), (1.9, 1.6, 1.8), "canvas", 10), blob((0, 65.4, 4.8), (0.7, 1.4, 1.1), "canvas", 8), blob((0, 68.2, 3.4), (2.5, 0.8, 1.1), "canvas", 10)]
    body = fuse(body + [moved(o, rot=ry(turn * 3) @ rx(9), about=(0, 60, 0)) for o in face], "body", 0.5, 9000, 3)
    rows = list(np.arange(0, 72.6, 0.8))
    held = [min(range(len(rows)), key=lambda k: abs(rows[k] - s)) for s in STRAPS]
    verts, faces = [], []
    for j, y in enumerate(rows):
        w, d, z0 = at(y)
        tight = 0.93 if j in held else 1.12
        for i in range(n):
            a = math.tau * i / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** 2.3 + abs(s) ** 2.3) ** (-1 / 2.3)
            verts.append(V(c * q * w * tight, y, z0 + s * q * d * tight))
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)]
    faces += [tuple(range(n)), tuple(range((len(rows) - 1) * n, len(rows) * n))]
    cloth = make("cloth", verts, faces, "canvas")
    for o in (body, cloth):
        o.data.transform(Matrix.Scale(m, 4))
    pins = cloth.vertex_groups.new(name="pins")
    pins.add([j * n + i for j in (0, 1, *held, len(rows) - 2, len(rows) - 1) for i in range(n)], 1, "REPLACE")
    hard = body.modifiers.new("hard", "COLLISION").id_data.collision
    hard.thickness_outer, hard.cloth_friction = 0.003, 20
    sim = cloth.modifiers.new("cloth", "CLOTH")
    q = sim.settings
    q.quality, q.mass, q.vertex_group_mass, q.shrink_min = 8, 0.35, "pins", -0.06
    q.tension_stiffness = q.compression_stiffness = 25
    q.shear_stiffness, q.bending_stiffness, q.air_damping = 8, 1.2, 2
    sim.collision_settings.distance_min, sim.collision_settings.collision_quality = 0.003, 3
    sim.point_cache.frame_start, sim.point_cache.frame_end = 1, 45
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 45
    for f in range(1, 46):
        scene.frame_set(f)
    done = cloth.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    back_ = lambda c: V(-c.x, c.z, -c.y) / m
    pts = [back_(v.co) for v in done.vertices]
    out = pts, [tuple(p.vertices) for p in done.polygons], held, n
    for o in (body, cloth):
        bpy.data.objects.remove(o)
    scene.frame_set(1)
    SACKS[kind] = out
    return out


def band(ring, high, thick, mat):
    """A strap round `ring`, a closed line of points: `high` wide, standing `thick` proud."""
    n, middle = len(ring), sum(ring, V(0, 0, 0)) / len(ring)
    verts = []
    for k, p in enumerate(ring):
        along = (ring[(k + 1) % n] - ring[k - 1]).normalized()
        o = V(0, 1, 0).cross(along).normalized()
        o = o if o.dot(p - middle) > 0 else -o
        verts += [p + V(0, y, 0) + o * t for y, t in ((-high / 2, -0.3), (-high / 2, thick), (high / 2, thick), (high / 2, -0.3))]
    return panel(make("band", verts, [(k * 4 + i, k * 4 + (i + 1) % 4, (k + 1) % n * 4 + (i + 1) % 4, (k + 1) % n * 4 + i) for k in range(n) for i in range(4)], mat), 40)


def shrouded(place, kind=0):
    """A person in canvas, strapped at the knees, waist and chest. `place(x, y, z)` puts a point of them in the world."""
    pts, faces, held, n = sack(kind % 2)
    parts = [panel(make("sack", [place(*p) for p in pts], faces, "canvas"), 75)]
    for j in held:
        ring = [pts[j * n + i] for i in range(n)]
        strap = band(ring, 2.3, 1.0, "leather")
        for v in strap.data.vertices:
            v.co = B(place(-v.co.x, v.co.z, -v.co.y))
        fore = max(p.z for p in ring if abs(p.x - 3) < 1.5)
        parts += [strap, hull([place(3 + x, ring[0].y + v, fore + o) for x in (-1.3, 1.3) for v in (-1.4, 1.4) for o in (0.2, 1.5)], "brass", 0.1)]
    o = tag(kind)
    parts += [hull([place(x, y, o + d) for x in (-6, 0.6) for y in (42.6, 51.6) for d in (0, 0.3)], "enamel"), tube([place(-2.7, 51.2, o + 0.2), place(-2.4, 53, o - 0.4)], [0.14, 0.14], "rope", exact=4)]
    return parts


def tag(kind):
    """How far forward the label hangs."""
    return max(p.z for p in sack(kind % 2)[0] if -6 < p.x < 0.6 and 42.6 < p.y < 51.6) + 0.15


def label(i, place, kind):
    """What's printed on one: where it goes, and what for."""
    says = lines(text(("HEART: 1", "HEART: 1", "SPARES", "RETURN")[i % 4], 26, 0.42), text("NO. " + str(4107 + i * 13), 20), text("KEEP UPRIGHT", 16), gap=0.45)
    o = tag(kind) + 0.35
    a, r, u = place(-2.7, 47, o), place(-3.7, 47, o), place(-2.7, 48, o)
    return stamp(says, a, tuple(r - a), tuple(u - a), 6, INK, depth=2, worn=0)


def cargo():
    """Four to a pallet, lashed together. 52 across and 86 high."""
    rng, parts, marks = random.Random(3), [], []
    parts += [box((x, 6.2, 0), (6.5, 8.4, 49), "wood", edge=0.7) for x in (-22, 0, 22)] + [box((0, 1.2, z), (52, 2.4, 7), "crate", edge=0.4) for z in (-20.5, 0, 20.5)]
    parts += [box((0, 12, z), (52, 2.6, 7.2), "crate", rot=ry(rng.uniform(-1, 1)), edge=0.4) for z in (-21, -12.6, -4.2, 4.2, 12.6, 21)]
    for i, (x, z, turn, lean) in enumerate(((-12, 11, 4, -2.2), (12, 11.6, -5, 3.4), (-12.4, -9, -3, -1.4), (12, -10, 6, 2))):
        turned = rz(lean) @ ry(turn)
        place = lambda px, py, pz, x=x, z=z, turned=turned, k=(1, 0.95, 0.97, 1.02)[i]: V(x, 13.2, z) + turned @ (V(px, py, pz) * k)
        parts += shrouded(place, i)
        if z > 0:
            marks.append(label(i, place, i))
    for y in (41, 61):  # one strap round the lot, pulled tight over whoever sticks out
        near = [(-v.co.x, -v.co.y) for o in parts if o.name.startswith("sack") for v in o.data.vertices if abs(v.co.z - y) < 1.4]
        far = [max(near, key=lambda q: q[0] * math.cos(a) + q[1] * math.sin(a)) for a in (math.tau * k / 90 for k in range(90))]
        corners = [Vector(q) for k, q in enumerate(far) if q != far[k - 1]]
        ring = []
        for a, b in zip(corners, corners[1:] + corners[:1]):
            steps = max(1, round((b - a).length / 3))
            ring += [V(a.x, y, a.y).lerp(V(b.x, y, b.y), t / steps) for t in range(steps)]
        parts.append(band(ring, 2.2, 0.5, "webbing"))
    parts += [box((0, 7, 25.4), (34, 7.4, 1), "enamel", edge=0.2)]
    marks.append(front(text("THIS WAY UP", 30, 0.42), (0, 7, 26), 30, (0.45, 0.06, 0.05), depth=2, worn=0))
    finish(parts, "Cargo", 1024, 0.5, 9, (0.5, 0.35, 1), marks, 0.8)


def parcel():
    """One, lying along x with the face up: for belts and shelves. 73 long."""
    place = lambda x, y, z: V(y - 36, z + 6.4, x)
    finish(shrouded(place, 0), "Parcel", 512, 0.5, 7, (0.5, 0.6, 1), [label(2, place, 0)], 0.7)


def carriage():
    """A container fitted out for passengers: 96 wide, 102 high, 480 long (z), and open at both ends to walk through."""
    paint, parts = "paint_green", []
    ribs = 30
    for s in (-1, 1):
        wave = []
        for k in range(ribs):
            z = -228 + k * 15.2
            wave += [(z, 45), (z + 5.8, 45), (z + 7.6, 42), (z + 13.4, 42)]
        outline = wave + [(228, 45), (228, 40.4), (-228, 40.4)]
        parts.append(panel(loft([[(s * x, y, z) for z, x in outline] for y in (5, 97)], paint, 0), 40))
        parts += [post((s * 45.5, y, 0), (5, 9, 472), paint) for y in (4.5, 97.5)] + [post((s * 44, 51, z * 237), (8, 96, 6), paint) for z in (-1, 1)]
        parts += [box((s * 44, y, z * 236), (8, 8, 8), "darksteel", edge=0.9) for y in (4, 98) for z in (-1, 1)]
        # Ply to elbow height, and a strap for everybody.
        parts += [box((s * 39.9, 27, -190 + k * 76), (1, 42, 74), "wood", edge=0.3) for k in range(6)]
        parts.append(rod((s * 22, 90, -226), (s * 22, 90, 226), 0.9, "steel", 8))
        for k in range(17):
            z, swing = -208 + k * 26, 3 * math.sin(k * 2.3 + s)
            top, low = V(s * 22, 90, z), V(s * 22 + swing, 77, z + 1.5 * math.cos(k))
            parts += [panel(tube([top, low], [(1, 0.25), (1, 0.25)], "leather", exact=6, up=(0, 0, 1)), 60)]
            loop = [low + V(math.sin(a) * 3.2 + swing * 0.05, -3.4 - math.cos(a) * 3.4, 0) for a in (math.tau * j / 14 for j in range(15))]
            parts.append(panel(tube(loop, [0.5] * 15, "bone", exact=6, up=(0, 0, 1)), 60))
        parts += [rod((s * 22, 90, z), (s * 22, 96, z), 0.7, "steel", 6) for z in (-200, -70, 70, 200)]
        # Doors swung right round against the sides.
        for z in (-1, 1):
            parts += [box((s * 49.6, 51, z * 214), (2.4, 86, 40), paint, edge=0.6)] + [rod((s * 51.6, 11, z * q), (s * 51.6, 91, z * q), 1.2, "steel", 6) for q in (204, 224)]
    parts += [box((0, 5, 0), (82, 5, 474), "crate", edge=0)] + [box((x, 7.7, 0), (13.4, 0.8, 474), "wood", edge=0) for x in np.arange(-34.2, 35, 13.68)]
    parts += [box((0, 98, 0), (86, 3, 474), paint, edge=0)] + [box((0, 95.4, -210 + k * 60), (82, 2.6, 5), "darksteel", edge=0.4) for k in range(8)]
    parts += [post((0, 98.5, z * 237), (84, 7, 6), paint) for z in (-1, 1)]
    parts += [disc((0, 95.6, z), (0, 92, z), [(0, 5), (1.4, 5), (3.6, 3)], "glow_lamp", 12, (0, 0, 1)) for z in (-120, 120)]
    # What came off in transit.
    parts += [puddle(-14, 60, 13, 3, 8.1), puddle(18, -96, 9, 6, 8.1), seep((40, 44, -44), 24, 2.4, (-1, 0, 0), 2)]
    parts += [box((x, 94 if abs(x) < 50 else 60, z), (56, 13, 1), "enamel", edge=0.2) for x, z in ((0, 240.6), (0, -240.6))]
    parts += [box((s * 47.4, 58, 0), (2, 40, 176), "enamel", edge=0.6) for s in (-1, 1)]
    says = text("40 STANDING", 30, 0.4)
    logo = text("MORROW", 64, 0.4)
    marks = [front(says, (0, 94, 241.4), 50, INK, depth=3, worn=0), back(says, (0, 94, -241.4), 50, INK, depth=3, worn=0)]
    marks += [stamp(logo, (s * 48.6, 58, 0), (0, 0, s), (0, 1, 0), 130, INK, depth=4) for s in (-1, 1)] + [drip((45, 92, 40), 30, 2.4), drip((-45, 92, 150), 40, 2.4)]
    finish(parts, "Carriage", 2048, 0.9, 20, (0.4, 0.2, 1), marks, 1.6)


def flatcar():
    """1000 long (x), its deck 48 up: room for two containers end to end."""
    parts = [box((-490 + k * 14, 45.6, 0), (13.2, 4.8, 116), "crate", edge=0.4) for k in range(71)]
    for s in (-1, 1):
        parts += [post((0, 38, s * 59), (1000, 14, 5), "paint_red")] + [box((-470 + k * 94, 37, s * 63), (9, 11, 5), "darksteel", edge=0.6) for k in range(11)]
        parts.append(hull([(x, y, s * z) for x, y in ((-300, 33), (300, 33), (-220, 20), (220, 20)) for z in (34, 40)], "darksteel", 1))
        parts += [box((x, 50, s * 52), (10, 5, 10), "steel", edge=0.8) for x in (-482, -8, 8, 482)]
        parts += [rod((e * 492, 22, s * 50), (e * 492, 34, s * 50), 1.2, "steel", 6) for e in (-1, 1)]
    parts += [post((0, 34, 0), (980, 10, 40), "darksteel")] + [box((e * 499, 34, 0), (12, 12, 18), "darksteel", edge=1.6) for e in (-1, 1)] + [post((e * 497, 38, 0), (6, 14, 118), "paint_red") for e in (-1, 1)]
    for x in (-370, 370):
        for s in (-1, 1):
            parts += bogie(x, s)
    finish(parts, "Flatcar", 1024, 1.2, 14, (0.6, 0.35, 1), [front(text("MORROW", 40, 0.4), (-150, 38, 62), 70, CREAM, depth=4), back(text("MORROW", 40, 0.4), (150, 38, -62), 70, CREAM, depth=4)], 1.8)


def loco():
    """A yard switcher, 540 long (x), 120 wide and 176 high; it goes towards +x. Built 1966 and hosed down since, mostly."""
    rng, body, trim_ = random.Random(5), "paint_green", "paint_ochre"
    parts = [post((0, 46, 0), (540, 15, 110), "darksteel"), box((0, 54.4, 0), (540, 1.8, 118), "darksteel", edge=0.4)]
    parts += [post((0, 47, s * 57), (540, 9, 4), trim_) for s in (-1, 1)]
    parts.append(hull([(x, y, z) for x, y in ((-72, 38), (72, 38), (-64, 13), (64, 13)) for z in (-46, 46)] + [(x, 24, z) for x in (-72, 72) for z in (-50, 50)], "darksteel", 2))
    parts += [disc((34, 30, s * 47), (34, 30, s * 52), [(0, 5), (3, 5), (5, 3)], "paint_red", 12) for s in (-1, 1)]
    for x in (-168, 168):
        for s in (-1, 1):
            parts += bogie(x, s, 47)
    # The hood: doors all the way along, louvres where it breathes.
    arch = [(-36, 55), (-36, 128), (-33.5, 135), (-27, 140), (-14, 143), (0, 144), (14, 143), (27, 140), (33.5, 135), (36, 128), (36, 55)]
    parts.append(panel(loft([[(x, y, z) for z, y in arch] for x in (-152, 252)], body, 0), 34))
    for s in (-1, 1):
        for k in range(13):
            x = -134 + k * 27
            parts.append(box((x, 94, s * 36.6), (25, 70, 1.8), body, edge=0.5))
            parts += [box((x - 10.5, y, s * 38), (4, 5, 1.6), "darksteel", edge=0.3) for y in (68, 120)] + [box((x + 9, 92, s * 38.2), (2, 7, 2), "steel", edge=0.4)]
            if k % 3 == 1:
                parts += [box((x, 106 + 3.4 * q, s * 37.8), (18, 2.2, 2), body, rot=rx(-s * 30), edge=0) for q in range(6)]
        parts += [box((232, 100, s * 36.4), (30, 62, 1.4), "black", edge=0)] + [box((232, 71 + 4.1 * q, s * 37.4), (30, 1.6, 2.4), "steel", rot=rx(-s * 35), edge=0) for q in range(15)]
        parts += [box((232, y, s * 38), (34, 3, 3), body, edge=0.5) for y in (68, 132)] + [box((x, 100, s * 38), (3, 66, 3), body, edge=0.5) for x in (216, 248)]
        # Handrail, with a bend at each post.
        posts = list(range(-140, 251, 65))
        parts += [rod((x, 55, s * 56), (x, 92, s * 56), 1.1, "enamel", 8) for x in posts] + [rod((posts[0], 92, s * 56), (posts[-1], 92, s * 56), 1.1, "enamel", 8), rod((250, 92, s * 56), (264, 92, s * 56), 1.1, "enamel", 8), rod((264, 55, s * 56), (264, 92, s * 56), 1.1, "enamel", 8)]
    # Nose: grille, twin lamps, and the number.
    parts += [box((252.6, 92, 0), (1.4, 58, 52), "black", edge=0)] + [box((254, 65 + 4.2 * q, 0), (2.4, 1.8, 54), "steel", rot=rz(30), edge=0) for q in range(14)]
    parts += [box((254, 92, s * 27), (4, 62, 4), body, edge=0.6) for s in (-1, 1)] + [box((254, y, 0), (4, 4, 56), body, edge=0.6) for y in (62, 122)]
    parts += [box((255, 131, 0), (8, 13, 27), body, edge=1.6)] + [disc((258, 131, z), (261, 131, z), [(0, 5.6), (2, 5.8), (2.6, 5), (0.6, 4.6)], "steel", 16) for z in (-6.6, 6.6)] + [disc((258.6, 131, z), (260.4, 131, z), [(0, 4.7), (1, 4), (1.8, 2)], "glow_lamp", 14) for z in (-6.6, 6.6)]
    # On top: stacks, a fan, a bell, and horns.
    parts += [disc((x, 141, 0), (x, 160, 0), [(0, 11), (3, 9), (16, 8), (19, 8.8), (19, 7), (10, 6.6)], "rust", 18, (0, 0, 1)) for x in (20, 116)]
    parts += [disc((206, 141, 0), (206, 148, 0), [(0, 25), (6, 25), (7, 23)], "darksteel", 24, (0, 0, 1))] + [box((206, 148.6, 0), (46, 1, 1.2), "steel", rot=ry(a), edge=0) for a in range(0, 180, 30)]
    parts += [disc((-100, 144, 0), (-100, 156, 0), [(0, 6.4), (1, 6), (7, 4.2), (10, 2.6), (11.6, 0.8)], "brass", 16, (0, 0, 1)), post((-100, 150, -7.6), (3, 15, 2), "darksteel"), post((-100, 150, 7.6), (3, 15, 2), "darksteel")]
    # The cab.
    x0, x1 = -254, -152
    parts += [box(((x0 + x1) / 2, 78, 0), (x1 - x0, 46, 114), body, edge=1.2), box(((x0 + x1) / 2, 148, 0), (x1 - x0, 20, 114), body, edge=1.2)]
    parts += [box((x, 118, s * 54.5), (w, 46, 5), body, edge=0.6) for x, w in ((x0 + 5, 10), ((x0 + x1) / 2, 8), (x1 - 5, 10)) for s in (-1, 1)]
    parts += [box((x, 118, z), (5, 46, w), body, edge=0.6) for x in (x0 + 2.5, x1 - 2.5) for z, w in ((-52, 10), (52, 10), (0, 72 if x > -200 else 22))]
    parts += [box(((x0 + x1) / 2, 118, s * 53), (x1 - x0 - 8, 44, 1.2), "glass", edge=0) for s in (-1, 1)] + [box((x, 118, 0), (1.2, 44, 104), "glass", edge=0) for x in (x0 + 4, x1 - 4)]
    for s in (-1, 1):
        for a, b in ((x0 + 10, (x0 + x1) / 2 - 4), ((x0 + x1) / 2 + 4, x1 - 10)):
            parts += [box(((a + b) / 2, y, s * 57), (b - a + 2, 2.2, 2), "rubber", edge=0.4) for y in (96, 140)] + [box((x, 118, s * 57), (2.2, 44, 2), "rubber", edge=0.4) for x in (a, b)]
        parts.append(box(((x0 + x1) / 2 + 24, 93, s * 60), (40, 3, 7), "leather", edge=1))  # an arm rest
    roof = [(-63, 156), (-61, 160), (-46, 167), (-24, 171), (0, 172.6), (24, 171), (46, 167), (61, 160), (63, 156)]
    parts.append(panel(loft([[(x, y, z) for z, y in roof] for x in (x0 - 8, x1 + 8)], "darksteel", 0), 30))
    parts += [disc((-200, 171, z), (-172, 173, z), [(0, 2), (14, 2), (22, 3.2), (28, 6)], "brass", 12) for z in (-6, 6)] + [box((-196, 171, 0), (8, 5, 18), "darksteel", edge=0.8)]
    parts += [box((x0 - 1, 92, -2), (2, 70, 24), body, edge=0.5), rod((x0 - 3, 78, 8), (x0 - 3, 98, 8), 0.8, "steel", 6)]
    # Both ends: stripes, a coupler, hoses, and steps at each corner.
    for e in (-1, 1):
        parts.append(box((e * 271, 34, 0), (4, 34, 116), "black", edge=0.6))
        for k in range(7):
            z = -51 + k * 17
            parts.append(hull([(e * o, y, z + dz + (y - 34) * 0.5) for o in (272, 273.6) for y in (20, 48) for dz in (-4, 4)], trim_))
        parts += [box((e * 278, 32, 0), (18, 9, 10), "darksteel", edge=1), hull([(e * x, y, z) for x, z in ((284, -9), (284, 7), (294, 9), (298, 2), (290, -2), (294, -9)) for y in (24, 40)], "steel", 1.2)]
        for s in (-1, 1):
            parts.append(panel(tube([(e * 273, 36, s * 16), (e * 280, 30, s * 16), (e * 281, 18, s * 15), (e * 277, 10, s * 13)], [1.7] * 4, "rubber", exact=9), 60))
            parts += [box((e * 256, y, s * 53), (24, 1.6, 12), "steel", edge=0.3) for y in (12, 26, 40)] + [box((e * 256 + q * 12.6, 32, s * 53), (1.4, 44, 12), "darksteel", edge=0.3) for q in (-1, 1)]
            parts += [rod((e * 268, 55, s * 40), (e * 268, 92, s * 40), 1.1, "enamel", 8), rod((e * 268, 92, s * 40), (e * 268, 92, s * 56), 1.1, "enamel", 8)]
    # It doesn't stop for much.
    parts += [seep((274, 46, -20), 22, 4, (1, 0, 0), 3), seep((274, 44, -32), 13, 2.6, (1, 0, 0), 5), seep((274, 45, 31), 17, 3, (1, 0, 0), 1)]
    name, six = text("MORROW", 60, 0.42), text("6", 60, 0.5)
    marks = [front(name, (28, 96, 38.6), 150, CREAM, depth=4, worn=0), back(name, (28, 96, -38.6), 150, CREAM, depth=4, worn=0), front(six, (-203, 77, 57.6), 15, CREAM, depth=3, worn=0), back(six, (-203, 77, -57.6), 15, CREAM, depth=3, worn=0)]
    marks += [drip((rng.uniform(-120, 220), 128, s * 37.4), rng.uniform(16, 34), 2.2) for s in (-1, 1) for _ in range(3)] + [drip((-204, 94, 57), 24, 2.4)]
    finish(parts, "Loco", 2048, 1.1, 15, (1, 0.32, 0.8), marks, 1.8)


def hut():
    """The gatekeeper's: 110 across, 100 deep, 122 high. Somebody has made it homely."""
    parts = [box((0, 4, 0), (118, 8, 108), "concrete", edge=1.2), box((0, 60, 0), (104, 106, 94), "wallpaper", edge=0)]
    sides = {"front": lambda u, y, o: V(u, y, 47 + o), "rear": lambda u, y, o: V(-u, y, -47 - o), "left": lambda u, y, o: V(-52 - o, y, u), "right": lambda u, y, o: V(52 + o, y, -u)}
    for where, (at, half) in {k: (v, 52 if k in ("front", "rear") else 47) for k, v in sides.items()}.items():
        parts += wall(at, -half, half, 8, 112, "sidingbutter")
        if where == "rear":
            parts += [hull([at(u, y, o) for u in (-16, 16) for y in (8, 88) for o in (0, 4)], "frontdoor", 0.6), hull([at(u, y, o) for u in (9, 13) for y in (46, 50) for o in (4, 7)], "brass", 0.6)]
        else:
            parts += window(at, 0, 74, 62 if where == "front" else 50, 42, True, None)
    parts += [post((x, 60, z), (6, 104, 6), "trim") for x in (-53, 53) for z in (-48, 48)]
    parts += [box((0, 115, 0), (132, 6, 122), "trim", edge=1), box((0, 119, 0), (126, 3, 116), "shingle", edge=0.6)]
    parts += [disc((34, 119, -26), (34, 144, -26), [(0, 4), (20, 4), (20, 7), (25, 1)], "darksteel", 12, (0, 0, 1))]
    parts += [box((0, 50, 53), (74, 2.4, 12), "trim", edge=0.5), box((0, 28, 49.6), (62, 34, 1.4), "enamel", edge=0.4)]  # a counter to sign at, and where to go
    parts += [box((-14, 51.8, 53), (9, 0.8, 11), "sheet", rot=ry(8), edge=0), disc((20, 51, 54), (20, 55, 54), [(0, 1.3), (4, 1.6), (4, 1.3), (1, 1.2)], "trim", 10, (0, 0, 1))]
    says = lines(text("VISITORS: OFFICE", 20), text("DELIVERIES: SHED", 20), text("THE DECEASED: WAIT HERE", 20), gap=0.8)
    finish(parts, "Hut", 1024, 0.9, 14, (0.6, 0.3, 1), [front(says, (0, 28, 50.6), 56, INK, depth=3, worn=0)], 1.4)


def board():
    """The yard's safety record, by the gate. 124 across and 100 high."""
    parts = [post((s * 54, 50, 0), (6, 100, 6), "trim") for s in (-1, 1)] + [box((0, 62, 0), (112, 68, 4), "trim", edge=0.8), box((0, 62, 2.6), (106, 62, 1), "paint_green", edge=0.3), box((0, 57, 3.6), (26, 24, 1.6), "enamel", edge=0.3)]
    marks = [front(text("MORROW FREIGHT", 40, 0.4), (0, 84, 4), 92, CREAM, worn=0), front(text("THIS YARD HAS WORKED", 30), (0, 74, 4), 78, CREAM, worn=0), front(text("0", 60, 0.5), (0, 57, 5), 11, (0.45, 0.06, 0.05), worn=0),
             front(lines(text("DAYS WITHOUT AN ESCAPE", 30), text("SAFETY BEGINS WITH A TIGHT STRAP", 20), gap=0.5), (0, 39, 4), 72, CREAM, worn=0)]
    finish(parts, "Board", 512, 0.5, 7, (0.4, 0.3, 1), marks, 1.0)


def arch():
    """Over the gate: 440 across (x), its feet at the top of the piers."""
    parts = [post((0, y, z), (440, 5, 5), "darksteel") for y in (4, 60) for z in (-9, 9)]
    parts += [bar_((-220 + k * 40, 4 if k % 2 else 60, z), (-180 + k * 40, 60 if k % 2 else 4, z)) for k in range(11) for z in (-9, 9)]
    parts += [box((0, 34, s * 13), (392, 46, 2.4), "enamel", edge=0.6) for s in (-1, 1)] + [box((0, y, s * 14), (396, 3, 4), "paint_red", edge=0.4) for y in (11, 57) for s in (-1, 1)]
    says = lines(text("MORROW FREIGHT", 60, 0.44), text("EVERYBODY ARRIVES", 26, 0.4), gap=0.35)
    finish(parts, "Arch", 1024, 0.8, 10, (0.3, 0.15, 1), [front(says, (0, 34, 14.4), 225, INK, depth=4, worn=0), back(says, (0, 34, -14.4), 225, INK, depth=4, worn=0), drip((-120, 56, 14.4), 26, 2), drip((150, 56, 14.4), 18, 2)], 1.4)


def bar_(a, b, r=2.0):
    return tube([a, b], [r, r], "darksteel", exact=4)


def hanging(word, name):
    """A sign on two chains, read from both sides. 150 across; its origin is what it hangs from, 60 above."""
    parts = [box((0, -46, 0), (150, 30, 3), "paint_green", edge=0.6)] + [box((0, y, 0), (154, 2.6, 4.4), "darksteel", edge=0.4) for y in (-31, -61)] + [rod((s * 60, -31, 0), (s * 60, 0, 0), 0.8, "steel", 6) for s in (-1, 1)]
    says = text(word, 50, 0.42)
    wide = min(130, 18 * says.shape[1] / says.shape[0])
    finish(parts, name, 256, 0.6, 6, (0.3, 0.1, 1), [front(says, (0, -46, 2), wide, CREAM, depth=2, worn=0), back(says, (0, -46, -2), wide, CREAM, depth=2, worn=0)], 0.9)


def mast():
    """Floodlights 470 up, on a lattice."""
    parts, half = [], lambda y: lerp(17, 8, y / 440)
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(bar_((sx * 17, 0, sz * 17), (sx * 8, 440, sz * 8), 2.2))
    levels = [440 * (1 - (1 - k / 11) ** 1.15) for k in range(12)]
    for k, (a, b) in enumerate(zip(levels, levels[1:])):
        p, q = half(a), half(b)
        for s in (-1, 1):
            f = s if k % 2 else -s
            parts += [bar_((s * p, a, -f * p), (s * q, b, f * q), 1.1), bar_((-f * p, a, s * p), (f * q, b, s * q), 1.1), bar_((s * q, b, -q), (s * q, b, q), 1.1), bar_((-q, b, s * q), (q, b, s * q), 1.1)]
    parts += [box((0, 5, 0), (54, 10, 54), "concrete", edge=1.5), box((0, 442, 0), (58, 3, 40), "darksteel", edge=0.4)]
    parts += [rod((x, 443, z), (x, 466, z), 0.8, "steel", 6) for x in (-28, 28) for z in (-19, 19)] + [rod((-28, 466, z), (28, 466, z), 0.8, "steel", 6) for z in (-19, 19)]
    for x in (-20, 0, 20):
        for s in (-1, 1):
            parts += [moved(o, rot=rx(s * 38), about=(x, 456, s * 22)) for o in (disc((x, 456, s * 18), (x, 456, s * 30), [(0, 3), (4, 7), (12, 9), (12, 8)], "darksteel", 14), disc((x, 456, s * 28.6), (x, 456, s * 29.8), [(0, 8), (1.2, 7)], "glow_lamp", 14))]
    finish(parts, "Mast", 512, 0.9, 10, (0.6, 0.2, 1), [], 1.6)


def conveyor():
    """240 of belt along x, 40 wide and 34 up."""
    parts = [box((0, 33.2, 0), (240, 1.6, 34), "rubber", edge=0), box((0, 24, 0), (240, 1, 34), "rubber", edge=0)]
    parts += [box((0, 30, s * 19), (240, 9, 3), "paint_ochre", edge=0.5) for s in (-1, 1)] + [rod((-114 + k * 19, 30.4, -18), (-114 + k * 19, 30.4, 18), 2, "steel", 10) for k in range(13)]
    for x in (-90, 90):
        parts += [post((x, 14, s * 18), (5, 28, 5), "darksteel") for s in (-1, 1)] + [box((x, 9, 0), (4, 4, 34), "darksteel", edge=0.4)] + [box((x, 0.8, s * 18), (10, 1.6, 10), "darksteel", edge=0.3) for s in (-1, 1)]
    parts += [seep((-40, 34, 20.7), 16, 2.4, (0, 0, 1), 2), puddle(-36, 4, 9, 4, 34)]
    finish(parts, "Conveyor", 512, 0.6, 8, (0.5, 0.45, 1), [], 1.0)


ALL = {
    "cargo": cargo, "parcel": parcel, "carriage": carriage, "flatcar": flatcar, "loco": loco, "hut": hut, "board": board, "arch": arch, "mast": mast, "conveyor": conveyor,
    **{f"sign_{w.lower()}": (lambda w=w: hanging(w, "Sign" + w.title())) for w in ("INBOUND", "OUTBOUND", "RETURNS")},
}
