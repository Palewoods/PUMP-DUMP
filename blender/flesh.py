"""Bodies and clothes by sculpting: flesh as soft shapes melted into one skin, cloth cut to fit over it, dropped, and
left to hang by itself. All in game axes."""
import openvdb

from lib import *
from weather import fbm


class Lump:
    """A solid that is a distance from every point of space, so shapes can be blended into it and scooped out."""

    def __init__(self):
        self.steps = []

    def add(self, shape, k=0.3, both=False):
        self.steps.append((1, shape, k, both))
        return self

    def cut(self, shape, k=0.2, both=False):
        self.steps.append((-1, shape, k, both))
        return self

    def __call__(self, p):
        d = np.full(len(p), 1e3, np.float32)
        other = p * np.array((-1, 1, 1), np.float32)
        for sign, shape, k, both in self.steps:
            e = np.minimum(shape(p), shape(other)) if both else shape(p)
            if sign < 0:
                h = np.clip(0.5 - 0.5 * (d + e) / k, 0, 1)
                d = d * (1 - h) - e * h + k * h * (1 - h)
            else:
                h = np.clip(0.5 + 0.5 * (d - e) / k, 0, 1)
                d = d * (1 - h) + e * h - k * h * (1 - h)
        return d

    def mesh(self, lo, hi, voxel, mat, tris=None, grow=0.0, rough=0.0, seed=0):
        """Its skin, `grow` out from the surface. `rough`: how far a fine unevenness pushes it about."""
        axes = [np.arange(a, b, voxel, np.float32) for a, b in zip(lo, hi)]
        shape = tuple(len(a) for a in axes)
        p = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
        d = self(p) - grow
        if rough:
            near = np.abs(d) < 4 * voxel
            q = p[near].astype(float)
            d[near] += rough * (2 * fbm(q, 1.1, seed, 3) + 0.8 * fbm(q, 4.5, seed + 1, 2) - 1.4)
        grid = openvdb.FloatGrid(1e3)
        grid.copyFromArray(d.reshape(shape).astype(np.float32))
        points, quads = grid.convertToQuads(0.0)
        return dress(points * voxel + np.array(lo), quads.tolist(), mat, tris)


def dress(points, faces, mat, tris=None):
    obj = make("flesh", [V(*map(float, q)) for q in points], faces, mat)
    if tris:
        thin(obj, tris)
    return panel(obj, 180)


def cone(a, b, r0, r1=None):
    """A round limb from a to b."""
    a, b, r1 = np.array(a, np.float32), np.array(b, np.float32), r0 if r1 is None else r1
    ab = b - a

    def shape(p):
        t = np.clip((p - a) @ ab / (ab @ ab), 0, 1)
        return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (r0 + (r1 - r0) * t)
    return shape


def egg(at, r, turn=None):
    at, r = np.array(at, np.float32), np.array(r if isinstance(r, (tuple, list)) else (r, r, r), np.float32)
    back = np.array(turn, np.float32) if turn else np.eye(3, dtype=np.float32)

    def shape(p):
        q = (p - at) @ back
        k0, k1 = np.linalg.norm(q / r, axis=1), np.linalg.norm(q / (r * r), axis=1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-4)
    return shape


# ---- cloth ----

def spots(obj):
    """Where an object's corners are, in game axes, as an array."""
    co = np.empty(len(obj.data.vertices) * 3, np.float32)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(float)
    return np.stack([-co[:, 0], co[:, 2], -co[:, 1]], -1)


def put_back(obj, p):
    obj.data.vertices.foreach_set("co", np.stack([-p[:, 0], -p[:, 2], p[:, 1]], -1).astype(np.float32).ravel())
    obj.data.update()


def snip(obj, field):
    """Cut the cloth away wherever `field` (of the array of its corners) is under 0, along a clean line."""
    f = field(spots(obj))
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    level = {v: float(x) for v, x in zip(bm.verts, f)}
    for e in list(bm.edges):
        a, b = e.verts
        if level[a] * level[b] < 0:
            v = bmesh.utils.edge_split(e, a, max(0.02, min(0.98, level[a] / (level[a] - level[b]))))[1]
            level[v] = 0.0
    for face in list(bm.faces):
        edge = [v for v in face.verts if level[v] == 0.0]
        if len(edge) == 2 and not any(set(e.verts) == set(edge) for e in face.edges):
            bmesh.utils.face_split(face, *edge)
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if min(level[v] for v in q.verts) < 0], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def ragged(u, seed, deep=2.0, fray=0.35):
    """How far a torn edge is eaten away, along it (`u`, in units): a few deep rips with frayed cloth between."""
    p = np.stack([u, np.zeros_like(u), np.zeros_like(u)], -1)
    rips = np.clip((fbm(p, 0.32, seed, 2) - 0.52) * 5, 0, 1) ** 2
    return deep * rips + fray * (fbm(p, 2.2, seed + 1, 2) - 0.3) * 2


def drape(obj, over, held, frames=50, more=0.05, stiff=1.0, gap=0.12):
    """Let cloth fall on what is `over`-lapped by it. `held`: 0..1 for each corner, how firmly it's sewn in place. `more`:
    how much too big it is, which is where the folds come from. Kept in metres while it falls, at about twice life size."""
    k = 0.05
    scene = bpy.context.scene
    scene.gravity = (0, 0, -9.8)
    group = obj.vertex_groups.new(name="held")
    for i, w in enumerate(held(spots(obj))):
        if w > 0.01:
            group.add([i], float(min(w, 1)), "REPLACE")
    obj.data.transform(Matrix.Scale(k, 4))
    blocks = []
    for o in over:
        block = o.copy()
        block.data = o.data.copy()
        scene.collection.objects.link(block)
        block.data.transform(Matrix.Scale(k, 4))
        block.vertex_groups.clear()
        thin(block, 9000)
        block.modifiers.new("in the way", "COLLISION")
        block.collision.thickness_outer, block.collision.thickness_inner, block.collision.cloth_friction = gap * k, 0.02, 12
        blocks.append(block)
    mod = obj.modifiers.new("cloth", "CLOTH")
    c = mod.settings
    c.quality, c.mass, c.air_damping = 8, 0.4, 2
    c.tension_stiffness = c.compression_stiffness = 20
    c.shear_stiffness, c.bending_stiffness = 8, 0.6 * stiff
    c.tension_damping = c.compression_damping = 10
    c.vertex_group_mass, c.shrink_min = "held", -more
    mod.collision_settings.collision_quality, mod.collision_settings.distance_min = 3, gap * k * 0.5
    mod.collision_settings.use_self_collision, mod.collision_settings.self_distance_min = True, gap * k * 0.6
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        scene.frame_set(f)
    done = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co = np.empty(len(obj.data.vertices) * 3, np.float32)
    done.data.vertices.foreach_get("co", co)
    assert np.isfinite(co).all() and np.abs(co).max() < 200 * k, "the cloth blew up"
    obj.modifiers.remove(mod)
    obj.data.vertices.foreach_set("co", co)
    obj.data.transform(Matrix.Scale(1 / k, 4))
    obj.data.update()
    obj.vertex_groups.clear()
    for b in blocks:
        bpy.data.objects.remove(b)
    scene.frame_set(1)
    return obj


def sewn(obj, thick, tris):
    """Cloth with a thickness, cut down to a budget."""
    mod = obj.modifiers.new("thick", "SOLIDIFY")
    mod.thickness, mod.offset = thick, 0
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return panel(thin(obj, tris), 62)


def sheet(rows, mat):
    """An open sheet of cloth through a grid of points."""
    n = len(rows[0])
    return make("sheet", [q for r in rows for q in r], [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)], mat)


def laid(points, on, lift):
    """Points moved to lie `lift` above the nearest cloth of `on`."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in on.data.vertices], [tuple(q.vertices) for q in on.data.polygons])
    out = []
    for p in points:
        at, normal, _, _ = tree.find_nearest(B(p))
        way = B(p) - at
        normal = normal if way.dot(normal) >= 0 or way.length < 1e-4 else -normal
        q = at + normal * lift
        out.append(V(-q.x, q.z, -q.y))
    return out
