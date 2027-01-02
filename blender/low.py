"""Makes the models the game uses. The other files each describe a thing once, and that description gets built twice:
as they have it, fine enough to be a sculpt; and here with few, clean sides, which is what goes in the game. Then the
sculpt is painted onto the simple one, folds, screws, shade and all, in one small picture.

    blender -b -P blender/low.py -- shotgun constable street_lamp      (needs their detailed FBX, from build.py)

Simple means: every part has a shape you could name, the outline is right, and nothing smaller than a thumb is modelled.
"""
import importlib
import math
import os
import shutil
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import lib
import weather
from lib import B, V, activate, lerp, make, material

SLACK = 0.12  # how far off the true shape is near enough; everything is judged by it
made = {}  # what a builder would have exported: name -> (objects, rig)
OUT = os.path.join(lib.ROOT, "blender", "low")


# ---- few sides ----

def sides(n, r):
    return min(n, 4 if r < 2.2 * SLACK else 6 if r < 5 * SLACK else 8 if r < 14 * SLACK else 10)


def keep(rows, slack):
    """Which of a run of shapes matter: the rest lie within `slack` of a straight line between their neighbours."""
    rows = [np.asarray(r, float) for r in rows]
    picked, todo = {0, len(rows) - 1}, [(0, len(rows) - 1)]
    while todo:
        a, b = todo.pop()
        worst, at = slack, None
        for k in range(a + 1, b):
            d = rows[b] - rows[a]
            t = np.clip(((rows[k] - rows[a]) * d).sum() / max((d * d).sum(), 1e-9), 0, 1)
            off = np.sqrt((((rows[k] - rows[a] - d * t) ** 2).sum(-1)).mean())
            if off > worst:
                worst, at = off, k
        if at:
            picked.add(at)
            todo += [(a, at), (at, b)]
    return sorted(picked)


def girth(ring):
    ring = np.asarray(ring, float)
    return np.linalg.norm(ring - ring.mean(0), axis=1).mean()


def skin(rings, mat, caps=True, name="loft"):
    n = len(rings[0])
    verts = [V(*p) for r in rings for p in r]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)]
    if caps:
        faces += [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return panel(make(name, verts, faces, mat))


def spans(ring):
    """How much a ring goes round."""
    p = np.asarray(ring, float)
    return np.linalg.norm(np.cross(p, np.roll(p, -1, 0)).sum(0)) / 2


def corners(ring, few):
    """Which `few` of its points say the most about its shape: whichever says least goes, until that's all there are."""
    left = list(range(len(ring)))
    p = np.asarray(ring, float)
    while len(left) > few:
        says = [np.linalg.norm(np.cross(p[left[i]] - p[left[i - 1]], p[left[(i + 1) % len(left)]] - p[left[i - 1]])) for i in range(len(left))]
        left.pop(int(np.argmin(says)))
    return left


def loft(sections, mat, edge=1.0):
    sections = [[tuple(p) for p in r] for r in sections]
    n = len(sections[0])
    few = sides(n, max(girth(r) for r in sections))
    if few < n:
        # Corners stay corners: of the ways to pick evenly, the one that keeps the most outline.
        big = np.asarray(max(sections, key=girth), float)
        picks = [sorted({int(round(s + k * n / few)) % n for k in range(few)}) for s in range(max(1, n // few))]
        pick = max((p for p in picks if len(p) == few), key=lambda p: girth(big[p]))
        fair = few * math.sin(math.tau / few) / (n * math.sin(math.tau / n))  # what a round one loses
        if spans(big[pick]) < 0.8 * fair * spans(big):  # one that mattered fell between two picks, and a whole side goes with it
            print("CORNER", mat, n, few, f"{spans(big[pick]) / spans(big):.2f}")
            pick = corners(big, few)
        sections = [[r[k] for k in pick] for r in sections]
    return skin([sections[k] for k in keep(sections, SLACK)], mat)


def tube(points, radii, mat, sides_=10, up=(0, 1, 0), caps=True, smooth=40, wobble=0.0, seed=0, exact=0, **more):
    points = [V(*p) for p in points]
    each = [radii[i] if isinstance(radii, (list, tuple)) else radii for i in range(len(points))]
    each = [r if isinstance(r, tuple) else (r, r) for r in each]
    n = sides(exact or 8, max(max(r) for r in each))
    rows = keep([[(*p,), (r[0], r[1], 0)] for p, r in zip(points, each)], SLACK)
    points, each = [points[k] for k in rows], [each[k] for k in rows]
    first, grow = math.pi / n, {4: 1.2, 6: 1.07}.get(n, 1.03)  # as big round as the one it stands for
    rings = []
    for i, p in enumerate(points):
        right, above = lib.frame(points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)], up)
        rings.append([p + right * (math.cos(first + math.tau * k / n) * each[i][0] * grow) + above * (math.sin(first + math.tau * k / n) * each[i][1] * grow) for k in range(n)])
    return skin(rings, mat, caps, "tube")


def lathe(a, b, profile, mat, sides_=16, up=(0, 1, 0), caps=True, smooth=35, exact=0, **more):
    a, b = V(*a), V(*b)
    d = (b - a).normalized()
    profile = [profile[k] for k in keep([[(x, r)] for x, r in profile], SLACK * 0.8)]
    n = sides(exact or 8, max(r for _, r in profile))
    right, above = lib.frame(d, up)
    at = lambda k: math.tau * (k + 0.5) / n
    return skin([[a + d * x + (right * math.cos(at(k)) + above * math.sin(at(k))) * max(r, 1e-3) * {4: 1.2, 6: 1.07}.get(n, 1.03) for k in range(n)] for x, r in profile], mat, caps, "lathe")


def ball(at, radii, mat, segments=12, rings=8, rot=None):
    r = radii if isinstance(radii, (list, tuple)) else (radii,) * 3
    n = sides(8, max(r))
    ups = (-1, -0.5, 0.5, 1) if n > 4 else (-1, 0, 1)
    return skin([[V(*at) + (lambda q: rot @ q if rot else q)(V(math.cos(math.tau * k / n) * r[0] * math.sqrt(max(1 - u * u, 1e-4)) * 1.1, u * r[1], math.sin(math.tau * k / n) * r[2] * math.sqrt(max(1 - u * u, 1e-4)) * 1.1)) for k in range(n)] for u in ups], mat, True, "ball")


def panel(obj, angle=38):
    obj.data.shade_smooth()
    obj.data.set_sharp_from_angle(angle=math.radians(44))
    return obj


def cut(obj, tool, op="DIFFERENCE"):
    """Notches and grooves are left to the picture."""
    if op == "DIFFERENCE" and min(tool.dimensions) < 14 * SLACK:
        bpy.data.objects.remove(tool)
        return obj
    return real["cut"](obj, tool, op)


def join(objs, name, pivot=(0, 0, 0)):
    """Together, without the crumbs."""
    objs = [o for o in objs if o]
    sizes = [max(o.dimensions) if o.data.vertices else 0 for o in objs]
    bpy.context.view_layer.update()
    sizes = [max(o.dimensions) for o in objs]
    small = [o for o, s in zip(objs, sizes) if s < 5 * SLACK and not any(m and m.name.startswith("glow_") for m in o.data.materials)]
    if len(small) < len(objs):
        for o in small:
            bpy.data.objects.remove(o)
        objs = [o for o, s in zip(objs, sizes) if o not in small]
    return real["join"](objs, name, pivot)


def thin(obj, tris):
    return real["thin"](obj, max(12, min(tris, 160)))


Sculpted = lib.Hand


class Hand(Sculpted):
    """The same hand as the sculpt's, bones and all, carved down: a hand put together from blocks looks like one."""

    def build(self, name, tris=2600, sleeve="duster", **more):
        for k, was in real.items():
            setattr(lib, k, was)
        parts = Sculpted.build(self, name, tris, sleeve, **more)
        for k, now in patched.items():
            setattr(lib, k, now)
        for o in parts[1:]:
            bpy.data.objects.remove(o)
        real["thin"](parts[0], 420)
        parts[0].data.shade_smooth()
        parts[0].data.set_sharp_from_angle(angle=math.radians(52))
        parts = [parts[0]] + (self.rag(sleeve) if sleeve else [])
        for o in parts:
            o.data.attributes.new("hand", "INT", "FACE").data.foreach_set("value", [1] * len(o.data.polygons))
        return parts

    def rag(self, mat):
        """The coat sleeve: eight sides that don't quite agree, and an edge that's been torn."""
        s, d, rng = self.scale, self.elbow - self.wrist, np.random.default_rng(int(self.elbow.length * 100))
        u, v = lib.frame(d, self.e1)
        rings = []
        for t, r in ((0.47, 1.62), (0.6, 2.05), (0.74, 1.95), (0.92, 2.45), (1.12, 2.65)):
            push = rng.uniform(0.9, 1.12, 8)
            rings.append([self.wrist + d * (t + (rng.uniform(-0.05, 0.07) if t < 0.5 else 0)) + (u * math.cos(math.tau * k / 8) + v * math.sin(math.tau * k / 8) * 0.92) * r * s * push[k] for k in range(8)])
        rag = skin(rings, mat, False)
        out = sum((p.center - self.wrist - d * ((p.center - self.wrist).dot(d) / d.length_squared)).dot(p.normal) for p in rag.data.polygons)
        if out < 0:  # inside out, it'd be painted with the inside of the sculpt's
            rag.data.flip_normals()
        rag.data.attributes.new("rag", "INT", "FACE").data.foreach_set("value", [1] * len(rag.data.polygons))
        return [rag]


# ---- people ----

def solid(obj, voxel=0.24, close=6, chin=None):
    """One closed skin round everything somebody is and wears: cloth, straps, hands and gun all grown together. Made of
    separate pieces they look like a box of bricks, however good each one is."""
    import openvdb
    v = np.empty(len(obj.data.vertices) * 3, np.float32)
    obj.data.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    obj.data.calc_loop_triangles()
    t = np.empty(len(obj.data.loop_triangles) * 3, np.int32)
    obj.data.loop_triangles.foreach_get("vertices", t)
    a, b, c = (v[t.reshape(-1, 3)[:, k]] for k in range(3))
    # Dots all over it, close enough together to leave no gaps between voxels.
    much = np.maximum(np.ceil(np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)) / (voxel * 0.7)), 1).astype(int)
    dots = [v]
    for n in np.unique(much):
        here = much == n
        for i in range(n + 1):
            for j in range(n + 1 - i):
                dots.append(a[here] + (b[here] - a[here]) * (i / n) + (c[here] - a[here]) * (j / n))
    dots = np.concatenate(dots)
    low = dots.min(0) - voxel * (close + 3)
    cells = np.round((dots - low) / voxel).astype(int)
    full = np.zeros(cells.max(0) + close + 4, bool)
    full[tuple(cells.T)] = True

    def grown(m, times):
        for _ in range(times):
            out = m.copy()
            for axis in range(3):
                x, y = np.moveaxis(out, axis, 0), np.moveaxis(m, axis, 0)
                x[1:] |= y[:-1]
                x[:-1] |= y[1:]
            m = out
        return m

    def filled(close):
        wall = grown(full, close)
        air = np.zeros_like(wall)
        air[0] = air[-1] = True
        air &= ~wall
        count = -1
        while air.sum() != count:  # what can be got to from outside
            count = air.sum()
            for axis in range(3):
                for flip in (1, -1):
                    x, w = np.moveaxis(air, axis, 0)[::flip], np.moveaxis(wall, axis, 0)[::flip]
                    for k in range(1, len(x)):
                        x[k] |= x[k - 1] & ~w[k]
        return ~grown(air, close) | grown(full, 1)
    inside = filled(close)
    if chin:  # cloth wants its gaps closed; a face wants its eye sockets and its mouth
        top = max(int((chin - low[2]) / voxel), 0)
        inside[..., top:] = filled(1)[..., top:]
    inside = inside.astype(np.float32)
    for axis in range(3):
        for _ in range(2):
            inside = (np.roll(inside, 1, axis) + 2 * inside + np.roll(inside, -1, axis)) / 4
    grid = openvdb.FloatGrid(1.0)
    grid.copyFromArray(0.5 - inside)
    points, quads = grid.convertToQuads(0.0)
    mesh = bpy.data.meshes.new(obj.name + "_solid")
    mesh.from_pydata((points * voxel + low).tolist(), [], quads.tolist())
    new = bpy.data.objects.new(obj.name + "_solid", mesh)
    bpy.context.scene.collection.objects.link(new)
    return new


def carved(high, tris, fine=None, neck=None, bigger=2.6, voxel=0.24, close=6):
    """`high` in about so many triangles, in one skin. `fine`: a vertex group of it that gets more of the picture. `neck`: a point
    and which way is up from it; what's above is thinned while it's `bigger`, so it keeps finer shapes."""
    from mathutils.kdtree import KDTree
    # With the legs apart, or two big boots grow together; a coat hides the rest of them.
    legs = {g.index: (1 if g.name.endswith("L") else -1) for g in high.vertex_groups if g.name[:-1] in ("Thigh", "Shin", "Foot")}
    apart = [Vector() for _ in high.data.vertices]
    tails = {g.index for g in high.vertex_groups if g.name.startswith("Tail")}
    if any(v.co.z < 20 and any(g.group in tails and g.weight > 0.5 for g in v.groups) for v in high.data.vertices):
        legs = {}  # a long coat hides them all, and they'd come through it
    left = sum(v.co.x * legs[g.group] for v in high.data.vertices for g in v.groups if g.group in legs) > 0
    for i, v in enumerate(high.data.vertices):
        low_down = min(max((30 - v.co.z) / 8, 0), 1)
        apart[i].x = 4 * low_down * sum(g.weight * legs[g.group] for g in v.groups if g.group in legs) * (1 if left else -1)
    for v, by in zip(high.data.vertices, apart if legs else ()):
        v.co += by
    high.data.update()
    # Hands with joints in them keep their fingers apart: one skin round the lot is a mitten, and it can't open.
    wrists = {g.index: g.name[4:5] for g in high.vertex_groups if g.name in ("HandL", "HandR") or g.name.startswith("Finger")}
    wrists = {k: v if v in "LR" else high.vertex_groups[k].name[6] for k, v in wrists.items()}
    gloves = []
    if wrists:
        whose = [next((wrists[g.group] for g in v.groups if g.group in wrists and g.weight > 0.02), "") for v in high.data.vertices]
        most = [max((wrists.get(g.group, "") for g in v.groups if g.weight > 0.6), default="") for v in high.data.vertices]
        high.data.update()
        for side in sorted({*wrists.values(), ""}, reverse=True):  # the rest of them last
            part = high.copy()
            part.data = high.data.copy()
            part.modifiers.clear()
            bpy.context.scene.collection.objects.link(part)
            bm = bmesh.new()
            bm.from_mesh(part.data)
            bm.verts.ensure_lookup_table()
            gone = [f for f in bm.faces if any(whose[v.index] != side for v in f.verts)] if side else [f for f in bm.faces if all(most[v.index] for v in f.verts)]
            bmesh.ops.delete(bm, geom=gone, context="FACES")
            bm.to_mesh(part.data)
            bm.free()
            if side:
                real["thin"](part, 560)
                part.vertex_groups.clear()
                gloves.append(part)
        low = solid(part, voxel, close, neck[0].z + 1.2 if neck else None)
        bpy.data.objects.remove(part)
    else:
        low = solid(high, voxel, close, neck[0].z + 1.2 if neck else None)
    tree = KDTree(len(high.data.vertices))
    for i, v in enumerate(high.data.vertices):
        tree.insert(v.co, i)
    tree.balance()
    index = high.vertex_groups[fine].index if fine and fine in high.vertex_groups else -1
    if neck:
        near = low.vertex_groups.new(name="big")
        for v in low.data.vertices:
            if (v.co - neck[0]).dot(neck[1]) > 0 and any(g.group == index and g.weight > 0.5 for g in high.data.vertices[tree.find(v.co)[1]].groups):
                near.add([v.index], 1, "REPLACE")
                v.co = neck[0] + (v.co - neck[0]) * bigger
    mod = low.modifiers.new("few", "DECIMATE")
    mod.ratio = tris / sum(len(p.vertices) - 2 for p in low.data.polygons)
    activate(low)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for v in low.data.vertices if neck else ():
        k = sum(g.weight for g in v.groups)
        v.co = neck[0] + (v.co - neck[0]) / (1 + (bigger - 1) * min(k, 1))
    # What glows stays a piece of its own: the game lights a muzzle up before it fires.
    lit = {i for i, m in enumerate(high.data.materials) if m and m.name.startswith("glow_")}
    if any(p.material_index in lit for p in high.data.polygons):
        glow = high.copy()
        glow.data = high.data.copy()
        glow.modifiers.clear()
        bpy.context.scene.collection.objects.link(glow)
        bm = bmesh.new()
        bm.from_mesh(glow.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in lit], context="FACES")
        bm.to_mesh(glow.data)
        bm.free()
        real["thin"](glow, 40)
        glow.vertex_groups.clear()
        low.data.materials.append(bpy.data.materials.new("skin"))
        activate(low, [glow])
        bpy.ops.object.join()
    if gloves:
        for part in gloves:
            part.data.materials.clear()
        activate(low, gloves)
        bpy.ops.object.join()
    low.vertex_groups.clear()
    # It moves as whatever it's nearest to does.
    groups = {g.index: low.vertex_groups.new(name=g.name) for g in high.vertex_groups}
    for v in low.data.vertices:
        for g in high.data.vertices[tree.find(v.co)[1]].groups:
            groups[g.group].add([v.index], g.weight, "REPLACE")
    if index >= 0:
        low.data.attributes.new("detail", "FLOAT", "POINT").data.foreach_set("value", [2.6 if any(g.group == index and g.weight > 0.5 for g in v.groups) else 1.8 if any(g.group in wrists and g.weight > 0.5 for g in v.groups) else 1.0 for v in low.data.vertices])
    if high.data.shape_keys:  # and changes shape as that does
        low.shape_key_add(name="Basis", from_mix=False)
        near = [tree.find_n(v.co, 4) for v in low.data.vertices]
        rest = high.data.shape_keys.key_blocks[0].data
        for key in list(high.data.shape_keys.key_blocks)[1:]:
            new = low.shape_key_add(name=key.name, from_mix=False)
            new.value = 0
            for p, v, some in zip(new.data, low.data.vertices, near):
                p.co = v.co + sum((key.data[i].co - rest[i].co for _, i, _ in some), Vector()) / len(some)
    back = [apart[tree.find(v.co)[1]] for v in low.data.vertices]
    for v, by in zip(low.data.vertices, back if legs else ()):
        v.co -= by
    for v, by in zip(high.data.vertices, apart if legs else ()):
        v.co -= by
    high.data.update()
    low.data.shade_smooth()
    low.data.set_sharp_from_angle(angle=math.radians(52))
    return low


# Who you see up close, or for long: triangles, pixels.
CLOSE = {"Zombie": (2400, 512), "Dangling": (2000, 512), "Thrasher": (1800, 512), "Customer": (1800, 512), "Morrow": (1400, 512), "Nick": (1500, 512), **{k: (1500, 512) for k in ("Seymour", "SeymourTakes", "Doctor", "Sister", "Surgeon", "Porter", "Gasser", "SisterPush")}, **{"Hunter" + k: (1500, 512) for k in "EFGH"}, "DevoutA": (1500, 512), "DevoutB": (1500, 512)}
INSIDE = ("LiftCab", "CarCommuter", "CarBuffet", "CarPost", "CarClosed", "CarGuards", "CarCab", "Ambulance")  # you stand in these, with a wall at your elbow


# Lumps of flesh, stone and leaves, with no plain shapes in them to build again: triangles for each piece, or for all.
STATUES = {
    "Laid": 1800, "Gibs": 120, "Dummy": 400, "Stuck": 550, "Effigy": 1800, "Chairman": 1100, "Boulder": 60, "Menhir": 70,
    "GiantBody": 1400, "GiantFore": 500, "GiantHand": 900, "GiantHead": 1400, "GiantUpper": 500, "Ox": 900, "Walrus": 900, "Pelican": 900,
    "Heart": {"Heart": 700, "HeartHand": 480}, "Flamingo": 260, "InHands": 3200,
}


def statue(name):
    lib.reset()
    highs, lows = detailed(name, True), []
    for called, high in highs.items():
        activate(high)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    whole = sum(len(o.data.polygons) for o in highs.values())
    for called, high in highs.items():
        high.name += "_high"
        size = max(high.dimensions)
        tris = STATUES[name] if not isinstance(STATUES[name], dict) else STATUES[name][called]
        if name not in ("Gibs", "Stuck", "Heart"):
            tris = max(int(tris * len(high.data.polygons) / whole), 24)
        low = carved(high, tris, voxel=size / 170, close=2)
        low.name = low.data.name = called
        low.matrix_world = high.matrix_world.copy()
        lows.append(low)
    inches = sum(p.area for o in lows for p in o.data.polygons)
    held = name in ("Stuck", "Heart")
    close = held or name == "Laid"
    pixels = 256 if close else min(512, max(64, 2 ** round(math.log2(1.9 * math.sqrt(inches)))))
    for o in highs.values():
        o.name = o.name.split("_high")[0] + "_high"
    picture(name, lows, highs, pixels, reach=max(max(o.dimensions) for o in lows) * 0.025, along=2 if held else 1, below=1.0)
    print("LOW", name, sum(len(p.vertices) - 2 for o in lows for p in o.data.polygons), "triangles", pixels, "pixels")
    for o in highs.values():
        o.hide_render = True
    for o in lows:
        o.hide_render = False
    look(name, lows, "prop")
    game(name, lows, None)
    if held:
        found(name, lows)


def found(name, objs):
    """The same, lying in a level for you to find: no hands, and turning about its middle."""
    if not os.path.exists(os.path.join(lib.ROOT, "unity", "Assets", "Models", "Found" + name + ".fbx")):
        return
    keep = []
    for o in objs:
        if o.type != "MESH" or o.name.endswith("Hand") or o.name in ("Loader", "Shells", "Line", "Chain1", "Chain2") or o.name.startswith("Spent"):
            continue
        new = o.copy()
        new.data = o.data.copy()
        bpy.context.scene.collection.objects.link(new)
        if new.data.shape_keys:
            new.shape_key_clear()
        bm = bmesh.new()
        bm.from_mesh(new.data)
        mark = bm.faces.layers.int.get("hand")
        if mark:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[mark]], context="FACES")
        bm.to_mesh(new.data)
        left = len(bm.faces)
        bm.free()
        if left:
            keep.append(new)
    activate(keep[0], keep[1:])
    if len(keep) > 1:
        bpy.ops.object.join()
    gun = keep[0]
    gun.name = gun.data.name = "Found" + name
    corners = [gun.matrix_world @ Vector(c) for c in gun.bound_box]
    gun.location -= sum(corners, Vector()) / 8
    print("FOUND", name, len(gun.data.polygons))
    for o in bpy.data.objects:
        o.hide_render = o != gun
    look("Found" + name, [gun], "prop")
    game("Found" + name, [gun], None)


def right_way_out(mesh):
    """Turn round whatever piece of it is inside out: it'd be painted black. Blender's own way of doing it can be fooled by a
    coat, which has an inside of its own."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    left = set(bm.faces)
    while left:
        piece, edge = [], [left.pop()]
        while edge:
            face = edge.pop()
            piece.append(face)
            near = {f for e in face.edges for f in e.link_faces} & left
            left -= near
            edge += near
        holds = sum(f.verts[0].co.dot(a.co.cross(b.co)) for f in piece for a, b in zip(f.verts[1:], f.verts[2:]))
        if holds < 0:
            print("INSIDE OUT", len(piece))
            bmesh.ops.reverse_faces(bm, faces=piece)
    bm.to_mesh(mesh)
    bm.free()


def together(lows):
    """A cap and a mask are part of whoever's wearing them: the game lights up, and sees through walls, one skin of his."""
    mine = [o for o in lows if o.name.split(".")[0] != "Shield"]
    body = next(o for o in mine if o.name.split(".")[0] == "Body")
    if len(mine) > 1:
        activate(body, [o for o in mine if o != body])
        bpy.ops.object.join()
    return [body] + [o for o in lows if o not in mine]


def somebody(name):
    """Anyone with bones, from the file their sculpt was saved in."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(lib.SOURCES, name + ".blend"))
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    tris, pixels = CLOSE.get(name, (1000, 256))
    if name in bpy.data.materials:  # its new picture wants the name
        bpy.data.materials[name].name = name + "_sculpt"
    highs, lows = {}, []
    for high in [o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups]:  # not what was left lying about in the file
        for m in high.modifiers:
            m.show_viewport = m.show_render = False
        right_way_out(high.data)
        called = high.name
        high.name += "_high"
        bone = rig.data.bones["Neck"]
        low = carved(high, tris if called == "Body" else 60, "Head", (bone.head_local.copy(), (bone.tail_local - bone.head_local).normalized()) if called == "Body" else None)
        low.name = low.data.name = called
        low.parent = rig
        low.modifiers.new("rig", "ARMATURE").object = rig
        highs[called] = high
        lows.append(low)
    for m in bpy.data.materials:  # less of a mirror
        for n in m.node_tree.nodes if m.node_tree else ():
            if n.type == "BSDF_PRINCIPLED":
                for l in list(m.node_tree.links):
                    if l.to_node == n and l.to_socket.name == "Metallic":
                        metal = l.from_socket
                        m.node_tree.links.remove(l)
                        if n.inputs["Base Color"].links:
                            dark(m.node_tree, n, n.inputs["Base Color"].links[0].from_socket, metal)
                n.inputs["Metallic"].default_value = 0.08
    hd = rig.data.bones["Head"].head_local
    if name == "Zombie":  # a pixel each, and they're what you see of him in the dark
        body = lows[0].data
        lit = {i for p in body.polygons if body.materials[p.material_index].name.startswith("glow_eye") for i in p.vertices}
        for s in (-1, 1):
            eye = [body.vertices[i] for i in lit if body.vertices[i].co.x * s > 0]
            middle = sum((v.co for v in eye), Vector()) / len(eye)
            mine = [p for p in body.polygons if p.vertices[0] not in lit]
            skin_ = BVHTree.FromPolygons([v.co for v in body.vertices], [tuple(p.vertices) for p in mine])
            hit = skin_.ray_cast(middle + Vector((0, -6, 0)), Vector((0, 1, 0)))[0]
            to = Vector((middle.x, hit.y if hit and abs(hit.y - middle.y) < 2 else middle.y, middle.z))
            print("EYE at", middle[:], "skin", hit)
            for v in eye:
                v.co = to + (v.co - middle) * 1.5
    picture(name, lows, highs, pixels, 64 if name in CLOSE else 44, 1.1, below=1.25, face=((-hd.x, hd.z + 2.9, -hd.y), 4.4, (1.0, 1.02, 0.86) if name == "Zombie" else (1, 1, 1)))  # nobody's face is in the dark under their hat
    lows = together(lows)
    print("LOW", name, sum(len(p.vertices) - 2 for o in lows for p in o.data.polygons), "triangles")
    for o in highs.values():
        o.hide_render = True
    for o in lows:
        o.hide_render = False
    from characters import stance
    from hands import pose
    pose(rig, *stance(0.8, 1))
    look(name, lows, "person")
    if name in CLOSE:
        at = rig.pose.bones["Head"].tail
        real["preview"]("Low" + name + "Face", lows, ((-0.35, 0.02, 1, 0.2), (0.75, 0.05, 0.75, 0.2)), 400, target=(-at.x, at.z - 4, -at.y))
    pose(rig, {})
    for o in lows:
        for i, m in enumerate(o.data.materials):
            on = [o.data.vertices[k].co for p in o.data.polygons if p.material_index == i for k in p.vertices]
            print("MATERIAL", name, o.name, m.name, len(on), [[round(f(c[a] for c in on), 1) for a in range(3)] for f in (min, max)] if on else "")
    os.makedirs(os.path.join(OUT, "blends"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "blends", name + ".blend"), compress=True)
    want = {m.name.split(".")[0] for o in highs.values() for m in o.data.materials if m and m.name.startswith("glow_")}
    assert want <= {m.name.split(".")[0] for o in lows for m in o.data.materials}, f"{name} lost a glow the game looks for: {want}"
    game(name, lows, rig)


# ---- the picture ----

def dark(nt, bsdf, colour, metal):
    """Bare metal is mostly what it reflects, and here that's nothing: painted as pale as it's meant to be, it's plaster."""
    less, times = nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeVectorMath")
    less.inputs["To Min"].default_value, less.inputs["To Max"].default_value = 1, 0.2
    times.operation = "MULTIPLY"
    nt.links.new(metal, less.inputs["Value"])
    nt.links.new(colour, times.inputs[0])
    nt.links.new(less.outputs[0], times.inputs[1])
    nt.links.new(times.outputs[0], bsdf.inputs["Base Color"])


def detailed(name, lit=False):
    """The sculpt, as the game had it, with its paint."""
    before = set(bpy.data.objects)
    folder = os.path.join(lib.ROOT, "blender", "sculpts")
    if not os.path.exists(os.path.join(folder, name + ".fbx")):  # still where the game had it
        os.makedirs(folder, exist_ok=True)
        for end in (".fbx", ".png", "_m.png", "_n.png"):
            there = os.path.join(lib.ROOT, "unity", "Assets", "Models", name + end)
            if os.path.exists(there):
                shutil.copy(there, os.path.join(folder, name + end))
    bpy.ops.import_scene.fbx(filepath=os.path.join(folder, name + ".fbx"), axis_forward="-Z", axis_up="Y", ignore_leaf_bones=False)
    new = [o for o in bpy.data.objects if o not in before]
    picture = lambda suffix: bpy.data.images.load(os.path.join(folder, name + suffix + ".png"), check_existing=True) if os.path.exists(os.path.join(folder, name + suffix + ".png")) else None
    mat = bpy.data.materials.new("sculpt")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    colour = nt.nodes.new("ShaderNodeTexImage")
    colour.image = picture("")
    nt.links.new(colour.outputs[0], bsdf.inputs["Base Color"])
    if picture("_m"):
        shine, split, rough = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeInvert")
        shine.image = picture("_m")
        shine.image.colorspace_settings.name = "Non-Color"
        shine.image.alpha_mode = "CHANNEL_PACKED"
        split.operation = "MULTIPLY"
        split.inputs[1].default_value = 0.08  # all the way to metal and it'd be a mirror, in a picture that can't move
        nt.links.new(shine.outputs[0], split.inputs[0])
        dark(nt, bsdf, colour.outputs[0], shine.outputs[0])
        nt.links.new(split.outputs[0], bsdf.inputs["Metallic"])
        nt.links.new(shine.outputs[1], rough.inputs["Color"])
        nt.links.new(rough.outputs[0], bsdf.inputs["Roughness"])
    if picture("_n"):
        bump, turn = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeNormalMap")
        bump.image = picture("_n")
        bump.image.colorspace_settings.name = "Non-Color"
        nt.links.new(bump.outputs[0], turn.inputs["Color"])
        nt.links.new(turn.outputs[0], bsdf.inputs["Normal"])
    meshes = {}
    for o in new:
        if o.type == "MESH":
            for m in o.modifiers:
                m.show_viewport = m.show_render = False
            for i in range(len(o.data.materials)):
                called = o.data.materials[i].name.split(".")[0] if o.data.materials[i] else ""
                o.data.materials[i] = material(called) if lit and called.startswith("glow_") else mat
            meshes[o.name.split(".")[0]] = o
    return meshes


def studio(sky=1.0, below=0.62):
    """Light for the picture: from above and a little in front, dull from below, with something bright for metal to show."""
    scene = bpy.context.scene
    world = scene.world = bpy.data.worlds.new("studio")
    world.use_nodes = True
    nt = world.node_tree
    coords, split, lift, ramp = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB"))
    lift.inputs["From Min"].default_value = -1
    nt.links.new(coords.outputs["Generated"], split.inputs[0])
    nt.links.new(split.outputs[2], lift.inputs[0])
    nt.links.new(lift.outputs[0], ramp.inputs[0])
    stops = ramp.color_ramp.elements
    stops[0].color, stops[1].color = (below, below * 0.97, below * 0.97, 1), (1, 1, 1, 1)
    for at, v in ((0.48, 0.66), (0.58, 0.9), (0.66, 1.15), (0.78, 0.95)):
        stops.new(at).color = (v, v, v, 1)
    back = next(n for n in nt.nodes if n.type == "BACKGROUND")
    back.inputs["Strength"].default_value = 1.7 * sky
    nt.links.new(ramp.outputs[0], back.inputs["Color"])


def limited(px, n, clean, seed=3):
    """Down to `n` colours: the ones in the `clean` picture, so however rough the paint, steel's still steel."""
    rng = np.random.default_rng(seed)
    flat = px.reshape(-1, 3)
    from_ = clean.reshape(-1, 3)
    from_ = from_[from_.max(1) < 0.97]  # not what glows
    # Half of them the strongest colours: or a red hat band and a tie, a hundredth of the picture, go as grey as the coat.
    strong = (from_.max(1) - from_.min(1)) ** 2 + 1e-6
    which = np.concatenate([rng.integers(0, len(from_), 4000), rng.choice(len(from_), 2000, p=strong / strong.sum())])
    some = from_[which] * rng.uniform(0.62, 1.3, (6000, 1))
    pick = some[rng.integers(0, len(some), n)]

    def seen(a):  # how bright, and more than that what colour, or grey felt goes yellow in spots
        t = a @ (0.3, 0.59, 0.11)
        return np.stack([t, (a[..., 0] - t) * 1.7, (a[..., 2] - t) * 1.3], -1)
    near = lambda a: ((seen(a)[:, None] - seen(pick)[None]) ** 2).sum(-1).argmin(1)
    for _ in range(12):
        which = near(some)
        pick = np.array([some[which == i].mean(0) if (which == i).any() else some[rng.integers(len(some))] for i in range(n)])
    return np.concatenate([pick[near(flat[i:i + 8192])] for i in range(0, len(flat), 8192)]).reshape(px.shape)


def speckled(px, noise, amount=1.0, firm=0.7):
    """Painted fast with a big brush and then squeezed into too few colours. `noise(size, seed)`: 0 to 1, in lumps of
    (across, along, across) pixels. The brush goes along the form; neighbouring pixels disagree about what colour it is."""
    tone = lambda a: a @ (0.3, 0.59, 0.11)
    # What's drawn on it, firmly: every seam a dark line with a pale edge.
    wide = px
    for step in (1, 2, 4):
        wide = (wide * 2 + sum(np.roll(wide, s, a) for s, a in ((step, 0), (-step, 0), (step, 1), (-step, 1)))) / 6
    px = px * np.clip((tone(px) + 0.03) / (tone(wide) + 0.03), 0.45, 1.9)[..., None] ** firm
    rng = np.random.default_rng(5)
    streak, blot, warm, green = noise((2.2, 11, 2.2), 3) - 0.5, noise((16, 24, 16), 5) - 0.5, noise((1.7, 5, 1.7), 7) - 0.5, noise((1.7, 4, 1.7), 11) - 0.5
    light = 1 + amount * (0.6 * streak + 0.4 * blot + rng.normal(0, 0.045, px.shape[:2]))
    much = amount * (0.012 + 0.085 * tone(px))
    tint = np.stack([warm, green * 0.75 - warm * 0.25, -warm * 0.8 - green * 0.3], -1) * 2.2
    return np.clip(px * light[..., None] + tint * much[..., None], 0, 1)


def alight(px, lows):
    """What glows shines through its paint, so none of it can be black: every glowing face at least this bright."""
    n = len(px)
    at = np.stack(np.meshgrid(np.arange(n) + 0.5, np.arange(n) + 0.5), -1)
    done = 0
    for low in lows:
        glows = {i for i, m in enumerate(low.data.materials) if m and "glow_" in m.name}
        for p in low.data.polygons:
            if p.material_index not in glows:
                continue
            c = np.array([low.data.uv_layers.active.data[i].uv for i in p.loop_indices]) * n
            x, y = np.clip(c.mean(0).astype(int), 0, n - 1)
            (l, b), (r, t) = np.clip(np.floor(c.min(0)).astype(int), 0, n - 1), np.clip(np.ceil(c.max(0)).astype(int) + 1, 1, n)
            here = at[b:t, l:r]
            off = [((here - a) @ (-e[1], e[0])) / max(math.hypot(*e), 1e-6) for a, e in zip(c, np.roll(c, -1, 0) - c)]
            on = np.zeros((n, n), bool)
            on[b:t, l:r] = (np.min(off, 0) > -0.3) | (np.max(off, 0) < 0.3)
            on[y, x] = True
            bright = px[on].max(1).mean()
            if bright < 0.5:
                px[on] = np.clip(px[on] * 0.7 / bright, 0, 1) if bright > 0.12 else (0.75, 0.66, 0.46)
                done += 1
    return done


def relit(name):
    """The same for one that's been painted already."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    folder = os.path.join(lib.ROOT, "unity", "Assets", "Models")
    bpy.ops.import_scene.fbx(filepath=os.path.join(folder, name + ".fbx"))
    img = bpy.data.images.load(os.path.join(folder, name + ".png"))
    n = img.size[0]
    px = np.empty(n * n * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(n, n, 4)
    rgb = px[..., :3].copy()
    many = alight(rgb, [o for o in bpy.data.objects if o.type == "MESH" and o.data.uv_layers])
    print("RELIT", name, many)
    if many:
        px[..., :3] = rgb
        img.pixels.foreach_set(px.ravel())
        img.save()


def picture(name, lows, highs, pixels, colours=44, reach=None, along=1, below=0.62, face=None):
    """Unwrap `lows` together and paint `highs` on them, piece by piece. Leaves them with one material, `name`."""
    scene = bpy.context.scene
    each = 2 if name in INSIDE else 4  # so many of the baker's pixels to one of ours, each way
    big = pixels * each
    for low in lows:
        while low.data.uv_layers:
            low.data.uv_layers.remove(low.data.uv_layers[0])
        low.data.uv_layers.new(name="UVMap")
    activate(lows[0], lows[1:])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.5 / pixels, area_weight=0.6)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.align_rotation(method="AUTO")
    bpy.ops.object.mode_set(mode="OBJECT")
    for low in lows:  # a face gets more of it than a coat
        finer = low.data.attributes.get("detail")
        for p in low.data.polygons if finer else ():
            for i in p.loop_indices:
                low.data.uv_layers.active.data[i].uv *= finer.data[p.vertices[0]].value or 1
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=1.0 / pixels, rotate=True, rotate_method="CARDINAL", shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    scene.render.engine = "CYCLES"
    scene.cycles.use_denoising = False
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA") if os.environ.get("FAST") else ():  # the graphics card's what makes the whole computer stutter
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            for device in prefs.devices:
                device.use = device.type == kind
            scene.cycles.device = "GPU"
            break
        except TypeError:
            pass
    studio(below=below)
    if name == "Ambulance":  # the last thing you see is the inside of it
        bulb = bpy.data.objects.new("bulb", bpy.data.lights.new("bulb", "POINT"))
        bulb.data.energy, bulb.data.shadow_soft_size, bulb.location = 30000, 8, (0, 40, 62)
        scene.collection.objects.link(bulb)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    img = bpy.data.images.new(name + "_big", big, big, alpha=True, float_buffer=True)
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = img
    nt.nodes.active = node
    for low in lows:
        slots = [m.name.split(".")[0] if m else "" for m in low.data.materials]
        glows = [n for n in dict.fromkeys(slots) if n.startswith("glow_")]
        index = [p.material_index for p in low.data.polygons]
        low.data.materials.clear()
        low.data.materials.append(mat)
        for g in glows:
            low.data.materials.append(material(g))
        for p, i in zip(low.data.polygons, index):
            n = slots[i] if i < len(slots) else ""
            p.material_index = 1 + glows.index(n) if n in glows else 0
        for m in low.data.materials:  # the baker wants somewhere to put every face
            if m != mat and not any(k.type == "TEX_IMAGE" for k in m.node_tree.nodes):
                there = m.node_tree.nodes.new("ShaderNodeTexImage")
                there.image = img
                m.node_tree.nodes.active = there
    size = max(max(l.dimensions) for l in lows)
    reach = reach or size * 0.03
    scene.cycles.samples = 32
    scene.render.bake.use_selected_to_active = True
    out = np.zeros((big, big, 4), dtype=np.float32)
    for o in scene.objects:
        o.hide_render = o.type == "MESH"
    for low in lows:
        high = highs.get(low.name.split(".")[0])
        if not high:
            print("NO SCULPT for", low.name, "in", list(highs))
            continue
        low.hide_render = high.hide_render = False
        activate(low, [high])
        mine = np.zeros_like(out)
        for far in (1, 3, 6):  # black is the inside of a sleeve or a coat: look again from further out
            bpy.ops.object.bake(type="COMBINED", use_clear=True, cage_extrusion=reach * far, max_ray_distance=reach * far * 2.6, margin=0)
            px = np.empty(big * big * 4, dtype=np.float32)
            img.pixels.foreach_get(px)
            px = px.reshape(big, big, 4)
            blank = (mine[..., 3:] < 0.5) | ((mine[..., :3].max(-1, keepdims=True) < 0.035) & (name not in INSIDE))  # in there it's only dark
            mine = np.where(blank & (px[..., 3:] > 0.5), np.maximum(px, mine), mine)
        out = np.where((mine[..., 3:] > 0.5) & (out[..., 3:] < 0.5), mine, out)
        low.hide_render = high.hide_render = True
    cuffs, at = np.zeros((big, big), bool), np.stack(np.meshgrid(np.arange(big) + 0.5, np.arange(big) + 0.5), -1)
    for low in lows:  # the sculpt's cuffs are full of shadow, which on something this plain is a black band round his arm
        rag = low.data.attributes.get("rag")
        for p in low.data.polygons if rag else ():
            if rag.data[p.index].value:
                c = np.array([low.data.uv_layers.active.data[i].uv for i in p.loop_indices]) * big
                e = np.roll(c, -1, 0) - c
                off = [((at - a) @ (-b[1], b[0])) / max(math.hypot(*b), 1e-6) for a, b in zip(c, e)]
                cuffs |= (np.min(off, 0) > -1) | (np.max(off, 0) < 1)
    cuffs &= (out[..., 3] > 0.5)
    if cuffs.any():
        cloth = out[cuffs][:, :3]
        cloth = np.median(cloth[cloth.mean(1) >= np.median(cloth.mean(1))], axis=0)  # the lit half's: on the knife's, more than half is shadow
        light = out[cuffs][:, :3].mean(1, keepdims=True) / cloth.mean()
        coat = np.array((0.146, 0.107, 0.078))  # the same one whatever he's holding
        out[cuffs, :3] = coat * np.where(light < 0.7, 0.6 + light * 0.15, np.minimum(out[cuffs][:, :3] / cloth, 1.6))
    for low in lows:  # a hand that opens was painted shut: the inside of it is all its own shadow
        grips = {g.index for g in low.vertex_groups if g.name in ("HandL", "HandR") or g.name.startswith("Finger")}
        shut = []
        for p in low.data.polygons if grips else ():
            if all(any(g.group in grips and g.weight > 0.5 for g in low.data.vertices[v].groups) for v in p.vertices):
                c = np.array([low.data.uv_layers.active.data[i].uv for i in p.loop_indices]) * big
                e = np.roll(c, -1, 0) - c
                off = [((at - a) @ (-b[1], b[0])) / max(math.hypot(*b), 1e-6) for a, b in zip(c, e)]
                here = ((np.min(off, 0) > -1) | (np.max(off, 0) < 1)) & (out[..., 3] > 0.5)
                if here.any():
                    shut.append((here, out[here][:, :3].mean()))
        if shut:
            lit = np.percentile([light for _, light in shut], 75)
            for here, light in shut:
                out[here, :3] *= min(max(0.8 * lit / max(light, 1e-3), 1), 6)
    # Where on the model each pixel is, in pixels, for the brush to follow.
    scene.render.bake.use_selected_to_active = False
    scene.cycles.samples = 1
    nodes = [low.data.materials for low in lows]
    for m in {m for ms in nodes for m in ms}:
        t = m.node_tree
        emit, geo, to = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeNewGeometry"), next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
        m["was"] = to.inputs[0].links[0].from_node.name
        t.links.new(geo.outputs["Position"], emit.inputs["Color"])
        t.links.new(emit.outputs[0], to.inputs[0])
    for low in lows:
        low.hide_render = False
    activate(lows[0], lows[1:])
    bpy.ops.object.bake(type="EMIT", use_clear=True, margin=4)
    px = np.empty(big * big * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    for m in {m for ms in nodes for m in ms}:
        t = m.node_tree
        t.links.new(t.nodes[m["was"]].outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    where = px.reshape(big, big, 4)[each // 2::each, each // 2::each, :3].astype(float)
    where = np.stack([-where[..., 0], where[..., 2], -where[..., 1]], -1)
    on_face = np.linalg.norm(where - np.array(face[0]), axis=-1) < face[1] if face else np.zeros(where.shape[:2], bool)
    robe = where[..., 1] < face[0][1] - 9 if name.startswith("Devout") else np.zeros(where.shape[:2], bool)
    far = np.linalg.norm(where - np.roll(where, 1, 1), axis=-1)
    where /= max(np.median(far[far > 1e-5]), 1e-4)
    held = (out[..., 3:] > 0.5).astype(np.float32)
    print(f"PAINTED {name}: {held.mean():.0%} of the picture")
    block = lambda a: a.reshape(pixels, each, pixels, each, -1).mean((1, 3))
    much = block(held)
    small = block(np.clip(out[..., :3], 0, 1) * held) / np.maximum(much, 1e-3)
    # What nothing was behind takes after what's next to it.
    known = (much[..., 0] > 0.2) & ~(robe & (small.max(-1) < 0.012))  # nor is a black slit in a robe anything but a miss
    for _ in range(pixels):
        if known.all():
            break
        total, count = np.zeros_like(small), np.zeros(known.shape)
        for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            k = np.roll(known, s, a)
            total += np.roll(small, s, a) * k[..., None]
            count += k
        new = ~known & (count > 0)
        small[new] = total[new] / count[new][:, None]
        known |= new
    small = np.where(small <= 0.0031308, small * 12.92, 1.055 * np.maximum(small, 1e-6) ** (1 / 2.4) - 0.055)
    if name.startswith("Car") and name in INSIDE:  # hardly any of the studio's light finds its way in
        small = np.maximum(small, 0) ** 0.75
    # A face is drawn, not scrubbed: clean, and light enough to read across a street.
    clear = small.copy()
    if face:
        clear[on_face] = np.clip(np.clip(clear[on_face], 0, 1) ** 0.72 * face[2], 0, 1)
        rough = speckled(clear, lambda k, seed: weather.fbm(where / k, 1.0, seed, 2), 0.3, 1.0)
    small = limited(np.where(on_face[..., None], rough if face else 0, speckled(small, lambda k, seed: weather.fbm(where / (k if along == 1 else (k[0], k[2], k[1])), 1.0, seed, 2), *((0.55, 0.45) if along == 2 else (1.0, 0.7)))), colours, clear)  # what's right in front of you, more gently
    alight(small, lows)
    done = bpy.data.images.new(name + "_small", pixels, pixels, alpha=False)
    done.pixels.foreach_set(np.concatenate([small, np.ones((pixels, pixels, 1))], -1).astype(np.float32).ravel())
    done.filepath_raw = os.path.join(OUT, name + ".png")
    done.file_format = "PNG"
    done.save()
    node.image, node.interpolation = done, "Closest"
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    nt.links.new(node.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value, bsdf.inputs["Specular IOR Level"].default_value = 1, 0


# ---- taking over the other files ----

def handed(objs, name, armature=None, pictures=True):
    made[name] = objs, armature


real = {k: getattr(lib, k) for k in ("cut", "join", "thin", "export", "make", "preview", "bevel", "loft", "tube", "lathe", "ball", "panel", "rounded", "chamfer", "turned", "rod")}
patched = {}


def take_over():
    """Before the others are imported, so that what they build with is what's here."""
    nothing = lambda *a, **k: a[0] if a else None
    lib.loft, lib.tube, lib.lathe, lib.ball, lib.panel, lib.cut, lib.join, lib.thin, lib.Hand = loft, tube, lathe, ball, panel, cut, join, thin, Hand
    lib.rounded = lambda points, n=4: [tuple(p[:2]) for p in points]
    lib.chamfer = lambda obj, width, segments=2, angle=32: panel(obj)
    lib.bevel = lambda obj, width, segments=1, angle=30, smooth=35: panel(obj)
    lib.turned = lambda a, b, profile, mat, sides=20, angle=40: lathe(a, b, profile, mat, exact=sides)
    lib.rod = lambda keys, mat, sides=12, up=(0, 0, 1), step=0.25, angle=60: tube([k[:3] for k in keys], [(k[3], k[-1]) for k in keys], mat, up=up, exact=sides)
    lib.bake, lib.preview, lib.save_blend, lib.export = nothing, nothing, nothing, handed
    lib.LOW = True
    patched.update({k: getattr(lib, k) for k in real if k not in ("export", "preview")})


# ---- which ones ----

# How forgiving, and how big a picture. People: seventy at a time, so small.
SIZES = {"held": (0.14, 256), "prop": (1.0, 128)}
MODULES = ("weapons", "variants", "city", "props", "scenery", "suburb", "homes", "yard", "ship", "places", "metro", "tower", "upstairs", "hospital", "keys", "car", "ritual", "customer")


def build(name, models):
    global SLACK
    kind = "held" if models[name].__module__ in ("weapons", "variants") else "prop"
    SLACK, pixels = SIZES[kind]
    lib.reset()
    made.clear()
    proud = {"held": 0.18}.get(kind)
    if kind == "prop":  # by how big it is, which only building it tells
        models[name]()
        size = max(max(o.dimensions) for objs, _ in made.values() for o in objs if o.type == "MESH")
        SLACK, proud = min(max(size * 0.011, 0.4), 3.5), min(max(size * 0.035, 0.9), 11)
        lib.reset()
        made.clear()
    models[name]()
    for label, (objs, rig) in list(made.items()):
        leaves = [o for o in objs if o.type == "MESH" and o.data.materials[0].name.startswith("cut_")]  # have a picture of their own
        meshes = [o for o in objs if o.type == "MESH" and o not in leaves]
        for o in meshes:
            flattened(o, proud)
            if kind == "held":  # half of it is sleeves, and nobody's looking at those
                soft_ = [any(o.data.materials[p.material_index].name.startswith(k) for k in ("duster", "rotskin")) for p in o.data.polygons]
                much = [2.0] * len(o.data.vertices)
                for p, soft in zip(o.data.polygons, soft_):
                    if soft:
                        for v in p.vertices:
                            much[v] = 0.7 if o.data.materials[p.material_index].name.startswith("duster") else 1.3
                o.data.attributes.new("detail", "FLOAT", "POINT").data.foreach_set("value", much)
        highs = detailed(label)
        if kind == "prop":  # so a crate and a house front have pixels about the same size
            pixels = min(512, max(64, 2 ** round(math.log2(1.7 * math.sqrt(sum(p.area for o in meshes for p in o.data.polygons))))))
            pixels = 1024 if label in INSIDE else 256 if label == "HeartBox" else pixels  # you have to be able to read it
            print("PIXELS", label, pixels)
        picture(label, meshes, highs, pixels, reach=max(proud * 1.5, {"held": 0.35, "prop": 2}[kind]), along=2 if kind == "held" else 1)
        for o in highs.values():
            bpy.data.objects.remove(o)
        print("LOW", label, sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons), "triangles", {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes})
        for o in bpy.data.objects:
            o.hide_render = o.type == "MESH" and o not in meshes + leaves
        for o in meshes + leaves:
            o.hide_render = False
        look(label, meshes + leaves, kind)
        game(label, objs, rig)
        if kind == "held":
            found(label, meshes)


def flattened(obj, proud):
    """Whatever stands out less than `proud` from the bigger pieces goes: it'll be in the picture instead."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    seen, parts = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        stack, part = [v], []
        seen.add(v)
        while stack:
            a = stack.pop()
            part.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        parts.append(part)
    skins = lambda part: {f for v in part for f in v.link_faces}
    for part in parts:  # a closed piece that's inside out is unseen from outside, and takes its paint from across the way
        mine = skins(part)
        if all(e.is_manifold for f in mine for e in f.edges) and sum(f.calc_area() * f.normal.dot(f.calc_center_median() - part[0].co) for f in mine) < 0:
            bmesh.ops.reverse_faces(bm, faces=list(mine))
    parts.sort(key=lambda p: -sum(f.calc_area() for f in skins(p)))
    points, faces, glows, gone, kept = [], [], [], [], []
    tree = None

    def hangs(part, tree):  # a sign over an opening: there's nothing there to paint it on
        if not all(obj.data.materials[f.material_index].name.startswith("enamel") for f in skins(part)):
            return False
        big = max(skins(part), key=lambda f: f.calc_area())
        low = big.calc_center_median() + min((v.co - big.calc_center_median() for v in big.verts), key=lambda d: d.z) * 0.6
        return not any(tree.ray_cast(low, big.normal * way, proud * 1.5)[0] for way in (1, -1))
    for part in parts:
        # Its middles as well as its corners: a big panel can have all its corners on a frame.
        probes = [v.co for v in part] + [f.calc_center_median() for f in skins(part)]
        probes += [f.calc_center_median().lerp(v.co, 0.5) for f in skins(part) if f.calc_area() > 40 * proud * proud for v in f.verts]  # a wall with a chimney up the middle
        lit = any(obj.data.materials[f.material_index].name.startswith("glow_") for f in skins(part))
        if tree and not lit and not hangs(part, tree) and all((tree.find_nearest(p)[3] or 0) < proud for p in probes):
            if sum(glows[tree.find_nearest(p)[2]] for p in probes) * 2 <= len(probes):
                gone.append(part)
                continue
            print("AGAINST A LIGHT", obj.name)  # which has no paint for it to be in: a clock's hands
        kept.append(part)
        at = {v: len(points) + i for i, v in enumerate(part)}
        points += [v.co.copy() for v in part]
        faces += [tuple(at[v] for v in f.verts) for f in skins(part)]
        glows += [obj.data.materials[f.material_index].name.startswith("glow_") for f in skins(part)]
        tree = BVHTree.FromPolygons(points, faces)
    # But not what holds something up: a lamp's arm is thin, and the lamp would float without it.
    def shell(part):
        at = {v: i for i, v in enumerate(part)}
        return BVHTree.FromPolygons([v.co for v in part], [tuple(at[v] for v in f.verts) for f in skins(part)])

    def box(part):
        co = np.array([v.co for v in part])
        return co.min(0) - proud * 0.3, co.max(0) + proud * 0.3
    trees = {id(p): (shell(p), *box(p)) for p in kept + gone}

    def touch(a, b):
        (ta, la, ha), (tb, lb, hb) = trees[id(a)], trees[id(b)]
        if (la > hb).any() or (lb > ha).any():
            return False
        near = lambda part, tree: any((tree.find_nearest(v.co)[3] or 0) < proud * 0.3 for v in part)
        return bool(ta.overlap(tb)) or near(a, tb) or near(b, ta)
    group = {id(p): i for i, p in enumerate(kept)}

    def together(part, others):
        found = {group[id(o)] for o in others if touch(part, o)}
        return found

    def merge(part, found):
        first = min(found | {group.get(id(part), 1 << 30)})
        group[id(part)] = first
        for k, g in group.items():
            if g in found:
                group[k] = first
    for i, part in enumerate(kept):
        merge(part, together(part, kept[:i]) | {group[id(part)]})
    back = []
    for part in gone:
        found = together(part, kept + back)
        if len(found) > 1:
            back.append(part)
            merge(part, found)
    # A chain of them can hold something up too, and none of those touches both ends.
    ends = {}
    for part in kept + back:
        ends.setdefault(group[id(part)], []).append(part)
    ends = sorted(ends.values(), key=len)
    for few in ends[:-1] if len(parts) < 1500 else []:
        spare, front, came, link = [p for p in gone if p not in back], list(few), {}, None
        while front and not link:
            part = front.pop(0)
            if id(part) in came and any(touch(part, o) for o in kept + back if not any(o is q for q in few)):
                link = part
            for o in [o for o in spare if touch(part, o)]:
                came[id(o)] = part
                spare.remove(o)
                front.append(o)
        while link and id(link) in came:
            back.append(link)
            link = came[id(link)]
    print("FLAT", obj.name, len(parts), "parts,", len(kept) + len(back), "kept,", len(back), "of them for holding on")
    lost = {id(p) for p in back}
    bmesh.ops.delete(bm, geom=[v for p in gone if id(p) not in lost for v in p], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()


def game(name, objs, rig):
    """Into Unity: the shape and its one picture."""
    if os.environ.get("LOOK_ONLY"):
        return
    folder = os.path.join(lib.ROOT, "unity", "Assets", "Models")
    activate(objs[0], objs[1:])
    if rig:
        rig.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(folder, name + ".fbx"), use_selection=True, object_types={"MESH", "ARMATURE", "EMPTY"},
        apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=rig is None,
        use_mesh_modifiers=rig is not None, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP")
    if name.startswith("Found"):  # wears the paint of what it is
        return
    shutil.copy(os.path.join(OUT, name + ".png"), os.path.join(folder, name + ".png"))
    for end in ("_m.png", "_n.png", "_m.png.meta", "_n.png.meta"):  # it has the one picture now; the sculpt's are with the sculpt
        old = os.path.join(folder, name + end)
        if os.path.exists(old):
            assert end.endswith("meta") or name[0].isupper() and os.path.exists(os.path.join(lib.SOURCES, name + ".blend")) or os.path.exists(os.path.join(lib.ROOT, "blender", "sculpts", name + end)), old
            os.remove(old)


def look(name, objs, kind):
    """Nothing but its paint and a soft light, at about the size it's seen."""
    views = ((0.35, 0.3, -1), (-0.9, 0.3, -0.7)) if kind == "held" else ((-0.5, 0.15, 1), (1, 0.2, 0.25), (0.4, 0.2, -1))
    bpy.context.scene.render.filter_size = 0.01  # hard pixels
    real["preview"]("Low" + name, objs, views, 400, 0.8)


# ---- walls and floors ----

def surface(name):
    """One of the level's surfaces, from the detailed picture of it: a pixel to an inch."""
    folder = os.path.join(lib.ROOT, "blender", "sculpts", "surfaces")
    there, kept = os.path.join(lib.ROOT, "unity", "Assets", "Textures", name + ".png"), os.path.join(folder, name + ".png")
    os.makedirs(folder, exist_ok=True)
    if not os.path.exists(kept):
        shutil.copy(there, kept)
    img = bpy.data.images.load(kept)
    big = img.size[0]
    px = np.empty(big * big * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    n = min(big, 256 if os.path.exists(there.replace(".png", "_n.png")) else 128)
    px = px.reshape(big, big, 4)[..., :3].reshape(n, big // n, n, big // n, 3).mean((1, 3))
    y, x = np.mgrid[0:n, 0:n] / n * math.tau

    def noise(k, seed):  # round a ring both ways, so it still repeats without a seam
        fx, fy = n / math.tau / k[0], n / math.tau / (k[1] * 0.6)
        a = weather.fbm(np.stack([np.cos(x) * fx, np.sin(x) * fx, np.cos(y) * fy], -1), 1.0, seed, 2)
        return (a + weather.fbm(np.stack([np.sin(y) * fy, np.cos(x) * fx + 9, np.sin(x) * fx], -1), 1.0, seed + 1, 2)) / 2
    px = limited(speckled(px, noise, 0.9, 0.3), 32, px)
    done = bpy.data.images.new(name, n, n, alpha=False)
    done.pixels.foreach_set(np.concatenate([px, np.ones((n, n, 1))], -1).astype(np.float32).ravel())
    done.filepath_raw, done.file_format = there, "PNG"
    done.save()


def foliage(name):
    """A cut-out picture of leaves: 64 pixels, each of them there or not."""
    kept, there = (os.path.join(lib.ROOT, *p, name + ".png") for p in (("blender", "sculpts", "surfaces"), ("unity", "Assets", "Textures")))
    if not os.path.exists(kept):
        shutil.copy(there, kept)
    img = bpy.data.images.load(kept)
    big, n = img.size[0], 64
    px = np.empty(big * big * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(n, big // n, n, big // n, 4)
    much = px[..., 3:].mean((1, 3))
    rgb = (px[..., :3] * px[..., 3:]).sum((1, 3)) / np.maximum(px[..., 3:].sum((1, 3)), 1e-6)
    there_ = much[..., 0] > 0.38
    levels = np.quantile(rgb[there_].mean(-1), np.linspace(0.06, 0.94, 6))  # half a dozen greens, dark to light
    lum = rgb.mean(-1)
    near = np.abs(lum[..., None] - levels).argmin(-1)
    greens = np.stack([rgb[there_ & (near == k)].mean(0) for k in range(6)])
    greens = np.clip(greens.mean(0) + (greens - greens.mean(0)) * 1.5, 0, 1)
    done = bpy.data.images.new(name, n, n, alpha=True)
    done.alpha_mode = "CHANNEL_PACKED"
    done.pixels.foreach_set(np.concatenate([greens[near], there_[..., None]], -1).astype(np.float32).ravel())
    done.filepath_raw, done.file_format = there, "PNG"
    done.save()


SURFACES = "Asphalt Ballast Brick Cabin Carpet Ceiling Concrete Corrugated Deck Dirt Grass Grating Hull Lino Marble Mint Paving Planks Plaster Plates Roof Slabs Tiles Veneer Wall Weave White".split()

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.platform == "win32":  # whatever else is running goes first
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x40)
    take_over()
    models = {}
    for module in MODULES:
        models.update(importlib.import_module(module).ALL)
    for name in sys.argv[sys.argv.index("--") + 1:]:
        start = time.time()
        if name.startswith("relit:"):
            relit(name[6:])
            continue
        if name == "leaves":
            foliage("Hedge")
            foliage("Sprig")
            continue
        if name == "surfaces":
            for each in SURFACES:
                surface(each)
            continue
        try:
            if name in STATUES:
                statue(name)
            elif name[0].isupper():
                somebody(name)
            else:
                build(name, models)
            print(f"BUILT {name} in {time.time() - start:.1f}s", flush=True)
        except Exception:
            traceback.print_exc()
