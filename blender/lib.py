"""Modelling toolkit for PUMP&DUMP, run inside Blender (see build.py).

Everything is written in the game's own axes: x right, y up, z forward, 1 unit = 1 inch. B() turns
that into Blender's axes, chosen so the FBX comes into Unity with the same numbers.
"""
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "unity", "Assets", "Models")
PREVIEWS = os.path.join(ROOT, "blender", "previews")
SOURCES = os.path.join(ROOT, "blender", "sources")


def B(p):
    """Game axes to Blender axes."""
    return Vector((-p[0], -p[2], p[1]))


def V(*p):
    return Vector(p)


def rx(d):
    return Matrix.Rotation(math.radians(d), 3, "X")


def ry(d):
    return Matrix.Rotation(math.radians(d), 3, "Y")


def rz(d):
    return Matrix.Rotation(math.radians(d), 3, "Z")


def lerp(a, b, t):
    return a + (b - a) * t


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)


# ---- procedural materials, baked to textures at the end ----

# name: (colour, second colour, noise scale, metallic, smoothness, edge wear colour or None, dirt 0..1)
MATERIALS = {
    "gunmetal": ((0.085, 0.09, 0.105), (0.05, 0.05, 0.06), 0.6, 0.85, 0.5, (0.42, 0.42, 0.42), 0.8),
    "steel": ((0.42, 0.42, 0.41), (0.27, 0.26, 0.25), 0.5, 0.9, 0.55, (0.75, 0.74, 0.7), 0.7),
    "darksteel": ((0.16, 0.16, 0.17), (0.09, 0.085, 0.085), 0.7, 0.8, 0.4, (0.45, 0.43, 0.4), 0.9),
    "brass": ((0.62, 0.42, 0.13), (0.4, 0.24, 0.07), 0.8, 0.9, 0.55, (0.9, 0.7, 0.3), 0.7),
    "wood": ((0.24, 0.105, 0.04), (0.12, 0.045, 0.018), 0.25, 0.0, 0.35, (0.42, 0.24, 0.12), 0.8),
    "leather": ((0.07, 0.042, 0.026), (0.035, 0.02, 0.013), 0.9, 0.0, 0.3, (0.2, 0.13, 0.08), 0.6),
    "olive": ((0.13, 0.15, 0.065), (0.08, 0.09, 0.045), 0.35, 0.2, 0.3, (0.32, 0.31, 0.26), 0.9),
    "red": ((0.42, 0.035, 0.02), (0.25, 0.02, 0.014), 0.6, 0.0, 0.35, (0.6, 0.2, 0.12), 0.6),
    "yellow": ((0.6, 0.36, 0.04), (0.42, 0.22, 0.03), 0.5, 0.0, 0.3, (0.25, 0.2, 0.15), 0.8),
    "black": ((0.006, 0.006, 0.006), (0.003, 0.003, 0.003), 1.0, 0.0, 0.1, None, 0.0),
    "skin": ((0.155, 0.2, 0.1), (0.075, 0.1, 0.045), 0.55, 0.0, 0.3, (0.25, 0.27, 0.14), 0.9),
    "wound": ((0.16, 0.025, 0.02), (0.07, 0.012, 0.01), 1.6, 0.0, 0.6, None, 0.5),
    "bone": ((0.5, 0.44, 0.3), (0.32, 0.26, 0.15), 1.2, 0.0, 0.35, (0.7, 0.64, 0.5), 0.8),
    "nail": ((0.1, 0.085, 0.05), (0.05, 0.04, 0.025), 1.2, 0.0, 0.5, None, 0.5),
    "coat": ((0.05, 0.043, 0.036), (0.026, 0.022, 0.018), 0.22, 0.0, 0.15, (0.13, 0.11, 0.09), 0.8),
    "coat_dark": ((0.024, 0.02, 0.017), (0.013, 0.011, 0.009), 0.3, 0.0, 0.15, (0.08, 0.07, 0.055), 0.6),
    "hat": ((0.03, 0.026, 0.022), (0.016, 0.014, 0.011), 0.4, 0.0, 0.12, (0.08, 0.07, 0.06), 0.6),
    "heart": ((0.4, 0.025, 0.03), (0.2, 0.01, 0.018), 0.35, 0.0, 0.75, (0.6, 0.12, 0.1), 0.8),
    "fat": ((0.55, 0.36, 0.13), (0.38, 0.2, 0.07), 0.9, 0.0, 0.7, None, 0.5),
    "artery": ((0.5, 0.07, 0.07), (0.3, 0.03, 0.04), 0.7, 0.0, 0.7, None, 0.6),
    "vein": ((0.1, 0.035, 0.12), (0.05, 0.02, 0.07), 0.7, 0.0, 0.7, None, 0.6),
    "human_a": ((0.62, 0.36, 0.23), (0.52, 0.27, 0.17), 0.5, 0.0, 0.3, None, 0.6),
    "human_b": ((0.34, 0.17, 0.09), (0.26, 0.12, 0.06), 0.5, 0.0, 0.3, None, 0.6),
    "human_c": ((0.13, 0.06, 0.03), (0.09, 0.04, 0.02), 0.5, 0.0, 0.35, None, 0.6),
    "lips": ((0.3, 0.1, 0.075), (0.24, 0.075, 0.06), 0.8, 0.0, 0.4, None, 0.3),
    "eyewhite": ((0.6, 0.57, 0.5), (0.5, 0.47, 0.4), 1.0, 0.0, 0.6, None, 0.2),
    "hair_dark": ((0.018, 0.012, 0.009), (0.01, 0.007, 0.005), 0.8, 0.0, 0.3, None, 0.4),
    "hair_brown": ((0.085, 0.04, 0.016), (0.05, 0.022, 0.009), 0.8, 0.0, 0.3, None, 0.4),
    "hair_blond": ((0.32, 0.2, 0.07), (0.22, 0.13, 0.045), 0.8, 0.0, 0.3, None, 0.4),
    "jacket_olive": ((0.07, 0.078, 0.03), (0.045, 0.05, 0.02), 0.25, 0.0, 0.15, (0.16, 0.16, 0.09), 0.8),
    "jacket_tan": ((0.2, 0.135, 0.06), (0.13, 0.085, 0.036), 0.25, 0.0, 0.15, (0.34, 0.26, 0.15), 0.8),
    "jacket_navy": ((0.028, 0.038, 0.07), (0.017, 0.022, 0.042), 0.25, 0.0, 0.15, (0.09, 0.11, 0.17), 0.8),
    "jacket_grey": ((0.09, 0.09, 0.09), (0.055, 0.055, 0.056), 0.25, 0.0, 0.15, (0.2, 0.2, 0.2), 0.8),
    "webbing": ((0.055, 0.048, 0.026), (0.034, 0.029, 0.016), 0.6, 0.0, 0.2, (0.15, 0.13, 0.08), 0.8),
    "trousers": ((0.05, 0.043, 0.034), (0.03, 0.026, 0.02), 0.3, 0.0, 0.12, (0.1, 0.09, 0.07), 0.9),
    "helmet": ((0.06, 0.072, 0.034), (0.04, 0.046, 0.023), 0.4, 0.3, 0.3, (0.25, 0.25, 0.2), 0.8),
    "crate": ((0.36, 0.2, 0.085), (0.22, 0.115, 0.045), 0.12, 0.0, 0.15, (0.52, 0.35, 0.18), 0.9),
    "paint_red": ((0.32, 0.055, 0.025), (0.21, 0.035, 0.018), 0.07, 0.3, 0.3, (0.26, 0.1, 0.045), 0.9),
    "paint_blue": ((0.045, 0.1, 0.2), (0.03, 0.065, 0.135), 0.07, 0.3, 0.3, (0.24, 0.1, 0.05), 0.9),
    "paint_green": ((0.05, 0.13, 0.055), (0.034, 0.085, 0.037), 0.07, 0.3, 0.3, (0.24, 0.1, 0.05), 0.9),
    "paint_ochre": ((0.42, 0.22, 0.03), (0.28, 0.14, 0.022), 0.07, 0.3, 0.3, (0.26, 0.11, 0.05), 0.9),
    "rust": ((0.2, 0.07, 0.025), (0.09, 0.034, 0.018), 0.15, 0.4, 0.2, (0.33, 0.16, 0.07), 0.9),
    "iron": ((0.06, 0.055, 0.052), (0.035, 0.03, 0.028), 0.1, 0.6, 0.35, (0.2, 0.16, 0.13), 0.9),
    "concrete": ((0.21, 0.2, 0.18), (0.13, 0.122, 0.11), 0.06, 0.0, 0.1, (0.32, 0.3, 0.27), 0.9),
    "rubber": ((0.014, 0.013, 0.013), (0.008, 0.008, 0.008), 0.5, 0.0, 0.2, (0.05, 0.05, 0.05), 0.5),
    "glass": ((0.02, 0.028, 0.036), (0.012, 0.016, 0.022), 0.3, 0.2, 0.85, None, 0.4),
    "canvas": ((0.3, 0.24, 0.15), (0.2, 0.155, 0.095), 0.2, 0.0, 0.1, None, 0.9),
    "clockface": ((0.75, 0.66, 0.42), (0.6, 0.5, 0.3), 0.1, 0.0, 0.3, None, 0.6),
}

# Materials that glow: (colour, strength). They stay their own material in Unity.
GLOWS = {
    "glow_eye": (0.85, 1.0, 0.25),
    "glow_muzzle": (1.0, 0.35, 0.08),
    "glow_lamp": (1.0, 0.75, 0.4),
    "glow_fire": (1.0, 0.3, 0.05),
    "glow_window": (1.0, 0.65, 0.28),
}


def material(name):
    """The Blender material, made on first use. Its graph outputs plain colour (as emission), so a bake
    captures colour, wear and grime without any lighting."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(emit.outputs[0], out.inputs[0])
    if name in GLOWS:
        emit.inputs["Color"].default_value = (*GLOWS[name], 1)
        mat.diffuse_color = (*GLOWS[name], 1)
        return mat
    colour, second, scale, _, _, wear, dirt = MATERIALS[name]
    mat.diffuse_color = (*colour, 1)
    coords = nt.nodes.new("ShaderNodeTexCoord")
    wood = name in ("wood", "crate")
    stretch = nt.nodes.new("ShaderNodeMapping")
    if wood:  # grain runs along the length
        stretch.inputs["Scale"].default_value = (6, 0.6, 6) if name == "wood" else (0.7, 5, 5)
    nt.links.new(coords.outputs["Object"], stretch.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 5
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(stretch.outputs[0], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.66
    ramp.color_ramp.elements[0].color = (*second, 1)
    ramp.color_ramp.elements[1].color = (*colour, 1)
    nt.links.new(noise.outputs[0], ramp.inputs[0])
    last = ramp.outputs[0]

    def mix(kind, factor, a, b):
        node = nt.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        node.blend_type = kind
        sockets = [i for i in node.inputs if i.type == "RGBA"]
        if isinstance(factor, float):
            node.inputs[0].default_value = factor
        else:
            nt.links.new(factor, node.inputs[0])
        nt.links.new(a, sockets[0])
        if isinstance(b, tuple):
            sockets[1].default_value = (*b, 1)
        else:
            nt.links.new(b, sockets[1])
        return next(o for o in node.outputs if o.type == "RGBA")

    def maths(op, a, b):
        node = nt.nodes.new("ShaderNodeMath")
        node.operation = op
        node.use_clamp = True
        for socket, value in zip(node.inputs, (a, b)):
            if isinstance(value, (int, float)):
                socket.default_value = value
            else:
                nt.links.new(value, socket)
        return node.outputs[0]

    if wear:
        # Worn edges: where the bevelled normal differs from the real one, broken up by noise.
        bevel = nt.nodes.new("ShaderNodeBevel")
        bevel.name = "wear"
        bevel.samples = 6
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        nt.links.new(bevel.outputs[0], dot.inputs[0])
        nt.links.new(geo.outputs["Normal"], dot.inputs[1])
        edge = maths("MULTIPLY", maths("SUBTRACT", 1.0, dot.outputs["Value"]), 7.0)
        breakup = nt.nodes.new("ShaderNodeTexNoise")
        breakup.name = "breakup"
        breakup.inputs["Scale"].default_value = scale * 4
        breakup.inputs["Detail"].default_value = 3
        nt.links.new(coords.outputs["Object"], breakup.inputs["Vector"])
        patch = maths("MULTIPLY", maths("SUBTRACT", breakup.outputs[0], 0.38), 5.0)
        last = mix("MIX", maths("MULTIPLY", edge, patch), last, wear)
    if dirt:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.name = "ao"
        ao.samples = 8
        ao.only_local = True
        gamma = maths("POWER", ao.outputs["AO"], 1.4)
        shade = nt.nodes.new("ShaderNodeMapRange")
        shade.inputs["To Min"].default_value = 1 - dirt * 0.8
        nt.links.new(gamma, shade.inputs["Value"])
        grey = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3):
            nt.links.new(shade.outputs[0], grey.inputs[i])
        last = mix("MULTIPLY", 1.0, last, grey.outputs[0])
    nt.links.new(last, emit.inputs["Color"])
    return mat


# ---- shapes. Each returns a new Blender object ----

def make(name, verts, faces, mat, smooth=35):
    """An object from game-axes vertices. `smooth`: edges sharper than this (degrees) stay hard."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([B(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if mat:
        mesh.materials.append(material(mat))
    soften(obj, smooth)
    return obj


def soften(obj, angle):
    mesh = obj.data
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(angle))


def edit(obj, fn):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    fn(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def bevel(obj, width, segments=1, angle=30, smooth=35):
    if width <= 0:
        return obj

    def fn(bm):
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
        bmesh.ops.bevel(bm, geom=sharp, offset=width, segments=segments, profile=0.6, affect="EDGES", clamp_overlap=True)
    edit(obj, fn)
    soften(obj, smooth)
    return obj


def box(at, size, mat, rot=None, edge=None, segments=1, taper=None):
    """`taper`: (x, z) scale of the top face."""
    h = V(*size) * 0.5
    verts = []
    for y in (-1, 1):
        k = taper if taper and y > 0 else (1, 1)
        for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = V(x * h.x * k[0], y * h.y, z * h.z * k[1])
            verts.append((rot @ p if rot else p) + V(*at))
    faces = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    obj = make("box", verts, faces, mat)
    return bevel(obj, min(size) * 0.12 if edge is None else edge, segments)


def frame(direction, up=(0, 1, 0)):
    """Two unit vectors across `direction`: roughly right and up."""
    d = V(*direction).normalized()
    u = V(*up)
    if abs(d.dot(u.normalized())) > 0.98:
        u = V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)
    right = u.cross(d).normalized()
    return right, d.cross(right).normalized()


def tube(points, radii, mat, sides=10, up=(0, 1, 0), caps=True, smooth=40, wobble=0.0, seed=0):
    """A tube through `points`. `radii`: one per point, a number or (across, up). `wobble` dents it."""
    rng = random.Random(seed)
    points = [V(*p) for p in points]
    verts, faces = [], []
    for i, p in enumerate(points):
        ahead = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        right, above = frame(ahead, up)
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        a, b = r if isinstance(r, tuple) else (r, r)
        for k in range(sides):
            t = 2 * math.pi * k / sides
            j = 1 + rng.uniform(-wobble, wobble)
            verts.append(p + right * (math.cos(t) * a * j) + above * (math.sin(t) * b * j))
    n = len(points)
    for i in range(n - 1):
        for k in range(sides):
            m = (k + 1) % sides
            faces.append((i * sides + k, i * sides + m, (i + 1) * sides + m, (i + 1) * sides + k))
    if caps:
        faces += [tuple(range(sides)), tuple(range((n - 1) * sides, n * sides))]
    return make("tube", verts, faces, mat, smooth)


def cyl(a, b, r, mat, sides=14, r2=None, edge=0.0, up=(0, 1, 0)):
    obj = tube([a, b], [r, r if r2 is None else r2], mat, sides, up)
    return bevel(obj, edge, angle=50) if edge else obj


def lathe(a, b, profile, mat, sides=16, up=(0, 1, 0), caps=True, smooth=35):
    """Spun around the line a to b: `profile` is (distance along, radius) pairs."""
    a, b = V(*a), V(*b)
    d = (b - a).normalized()
    right, above = frame(d, up)
    verts, faces = [], []
    for along, r in profile:
        for k in range(sides):
            t = 2 * math.pi * k / sides
            verts.append(a + d * along + (right * math.cos(t) + above * math.sin(t)) * max(r, 1e-3))
    for i in range(len(profile) - 1):
        for k in range(sides):
            m = (k + 1) % sides
            faces.append((i * sides + k, i * sides + m, (i + 1) * sides + m, (i + 1) * sides + k))
    if caps:
        faces += [tuple(range(sides)), tuple(range((len(profile) - 1) * sides, len(profile) * sides))]
    return make("lathe", verts, faces, mat, smooth)


def plate(outline, x0, x1, mat, edge=0.0, segments=1, smooth=35, inset=None):
    """A side-on outline of (z, y) points, extruded from x0 to x1. `inset` narrows it: a function of (z, y)
    giving the half-width scale at that point."""
    n = len(outline)
    mid = (x0 + x1) / 2
    verts = []
    for x in (x0, x1):
        for z, y in outline:
            k = inset(z, y) if inset else 1
            verts.append(V(mid + (x - mid) * k, y, z))
    faces = [tuple(range(n)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return bevel(make("plate", verts, faces, mat, smooth), edge, segments, smooth=smooth)


def ball(at, radii, mat, segments=12, rings=8, rot=None):
    verts, faces = [], []
    r = radii if isinstance(radii, (list, tuple)) else (radii,) * 3
    for i in range(rings + 1):
        a = math.pi * i / rings
        for k in range(segments):
            t = 2 * math.pi * k / segments
            p = V(math.sin(a) * math.cos(t) * r[0], math.cos(a) * r[1], math.sin(a) * math.sin(t) * r[2])
            verts.append((rot @ p if rot else p) + V(*at))
    for i in range(rings):
        for k in range(segments):
            m = (k + 1) % segments
            faces.append((i * segments + k, i * segments + m, (i + 1) * segments + m, (i + 1) * segments + k))
    return make("ball", verts, faces, mat, 60)


def hull(points, mat, edge=0.0, smooth=35):
    mesh = bpy.data.meshes.new("hull")
    bm = bmesh.new()
    for p in points:
        bm.verts.new(B(p))
    result = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[g for g in result["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("hull", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(material(mat))
    soften(obj, smooth)
    return bevel(obj, edge)


def activate(obj, others=()):
    bpy.ops.object.select_all(action="DESELECT")
    for o in (*others, obj):
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj


def cut(obj, tool, op="DIFFERENCE"):
    """Boolean `tool` out of (or into) `obj`, and throw the tool away."""
    mod = obj.modifiers.new("cut", "BOOLEAN")
    mod.object = tool
    mod.operation = op
    mod.solver = "EXACT"
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool)
    soften(obj, 35)
    return obj


def join(objs, name, pivot=(0, 0, 0)):
    """One object from many, turning about `pivot`."""
    objs = [o for o in objs if o]
    activate(objs[0], objs[1:])
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = obj.data.name = name
    p = B(pivot)
    obj.data.transform(Matrix.Translation(-p))
    obj.location = p
    return obj


def fuse(objs, name, voxel, tris, smooth_steps=4, mat=None, displace=0.0, seed=0):
    """Melt overlapping shapes into one continuous skin: voxel remesh, relax, then thin out."""
    obj = join(objs, name)
    mod = obj.modifiers.new("remesh", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = voxel
    relax = obj.modifiers.new("relax", "SMOOTH")
    relax.factor = 0.5
    relax.iterations = smooth_steps
    if displace:
        tex = bpy.data.textures.new("lumps", "CLOUDS")
        tex.noise_scale = displace * 7
        lumps = obj.modifiers.new("lumps", "DISPLACE")
        lumps.texture = tex
        lumps.strength = displace
        lumps.mid_level = 0.5
    activate(obj)
    for m in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    thin(obj, tris)
    if mat:
        obj.data.materials.clear()
        obj.data.materials.append(material(mat))
    obj.data.shade_smooth()
    return obj


def thin(obj, tris):
    count = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    if count > tris:
        mod = obj.modifiers.new("thin", "DECIMATE")
        mod.ratio = tris / count
        activate(obj)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def mirror_x(obj):
    copy = obj.copy()
    copy.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(copy)
    copy.data.transform(Matrix.Scale(-1, 4, V(1, 0, 0)))
    copy.location.x *= -1
    copy.data.flip_normals()
    return copy


def moved(obj, by=(0, 0, 0), rot=None, about=(0, 0, 0), scale=1.0):
    """Turn (game axes) about a point, scale, then shift."""
    to_blender = Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0)))
    r = (to_blender @ (rot or Matrix.Identity(3)) @ to_blender.inverted()).to_4x4()
    m = Matrix.Translation(B(about) + B(by)) @ r @ Matrix.Scale(scale, 4) @ Matrix.Translation(-B(about))
    obj.data.transform(m)
    return obj


def paint(obj, mat, where):
    """Give the faces whose centre passes `where` (game axes) another material."""
    obj.data.materials.append(material(mat))
    index = len(obj.data.materials) - 1
    for p in obj.data.polygons:
        c = obj.location + p.center
        if where(V(-c.x, c.z, -c.y)):
            p.material_index = index
    return obj


# ---- hands ----

class Hand:
    """A hand wrapped round a grip.

    `centre`, `axis`: the middle of the grip and the way the fingers are lined up along it (index
    finger first). `palm`: which way the palm is from the grip. `over`: which way the fingers set off
    round it. `size`: the grip's half-thickness (towards the palm, towards `over`).
    `wrist`, `elbow`: where the arm goes.
    """

    def __init__(self, centre, axis, palm, over, size, wrist, elbow, sweep=(215, 225, 225, 215), start=55,
                 index=None, thumb=(-70, -160), thumb_rise=1.9, scale=1.0, squeeze=None):
        self.c, self.a = V(*centre), V(*axis).normalized()
        e1 = V(*palm)
        self.e1 = (e1 - self.a * e1.dot(self.a)).normalized()
        e2 = V(*over)
        self.e2 = (e2 - self.a * e2.dot(self.a) - self.e1 * e2.dot(self.e1)).normalized()
        self.size = size
        self.wrist, self.elbow = V(*wrist), V(*elbow)
        self.scale = scale
        self.squeeze = squeeze
        self.start, self.sweep, self.index = start, sweep, index
        self.thumb, self.thumb_rise = thumb, thumb_rise

    def at(self, degrees, out, along, grip=0.0):
        t = math.radians(degrees)
        a, b = self.size[0] * (1 - grip) + out, self.size[1] * (1 - grip) + out
        return self.c + self.e1 * (math.cos(t) * a) + self.e2 * (math.sin(t) * b) + self.a * along

    def digits(self, grip=0.0):
        """Skeleton: for each digit, its joints and thicknesses. `grip` closes the hand further."""
        s = self.scale
        out = []
        for i in range(4):
            along = (1.5 - i) * -1.02 * s
            thick = (0.5, 0.52, 0.5, 0.43)[i] * s
            if i == 0 and self.index:
                pts = [V(*p) for p in self.index]
            else:
                pts = [self.at(lerp(self.start, self.sweep[i], k / 4), thick * 0.9, along * (1 - 0.06 * k), grip) for k in range(5)]
            radii = [thick * f for f in (1.12, 1.0, 1.1, 0.92, 0.7)][:len(pts)]
            out.append((pts, radii))
        pts = [self.at(lerp(self.thumb[0], self.thumb[1], k / 3), 0.55 * s, lerp(-0.6, -self.thumb_rise, k / 3) * s, grip) for k in range(4)]
        out.append((pts, [0.8 * s, 0.68 * s, 0.66 * s, 0.46 * s]))
        return out

    def build(self, name, tris=900, sleeve="coat", rotten=True, skin="skin", detail=True):
        """[hand, extras...]: the hand as one skin, plus nails, bone and the sleeve."""
        s = self.scale
        palm = [self.at(d, out * s, along * s) for d in (-75, -35, 0, 35, 62) for out in (0.1, 1.5) for along in (-1.95, 1.75)]
        heel = self.at(-20, 1.3 * s, 0.6 * s)
        shapes = [hull(palm, skin)]
        middle = self.at(-10, 0.9 * s, 0)
        shapes.append(tube([middle, heel.lerp(self.wrist, 0.5), self.wrist, self.wrist.lerp(self.elbow, 0.35)],
                           [(1.7 * s, 1.3 * s), (1.45 * s, 1.2 * s), (1.2 * s, 1.1 * s), (1.45 * s, 1.35 * s)], skin, 10, up=self.a))
        digits = self.digits()
        for pts, radii in digits:
            shapes.append(tube(pts, radii, skin, 8, up=self.a))
            shapes.append(ball(pts[-1], radii[-1] * 1.05, skin, 8, 6))
            shapes.append(ball(pts[2], radii[2] * 1.12, skin, 8, 6))
            shapes.append(ball(pts[0], radii[0] * 1.2, skin, 8, 6))
        hand = fuse(shapes, name, 0.16 * s, tris, 3, skin, displace=0.1 * s if rotten else 0)
        extras = []
        if detail:
            for pts, radii in digits:
                tip, before = pts[-1], pts[-2]
                ahead = (tip - before).normalized()
                away = (tip - self.c)
                away = (away - self.a * away.dot(self.a)).normalized() if not (pts is digits[0][0] and self.index) else V(0, 1, 0)
                nail = tip + ahead * radii[-1] * 0.7 + away * radii[-1] * 0.55
                extras.append(ball(nail, (0.27 * s, 0.16 * s, 0.42 * s), "nail" if rotten else "bone", 6, 4,
                                   rot=V(0, 0, 1).rotation_difference(ahead).to_matrix()))
            if rotten:
                rng = random.Random(name)
                # A couple of knuckles worn through to the bone, and open sores.
                for i in rng.sample(range(4), 2):
                    pts, radii = digits[i]
                    away = (pts[2] - self.c).normalized()
                    extras.append(ball(pts[2] + away * radii[2] * 0.5, radii[2] * 0.8, "bone", 7, 5))
                sores = [self.at(rng.uniform(-40, 50), 1.6 * s, rng.uniform(-1.4, 1.4) * s) for _ in range(4)]
                paint(hand, "wound", lambda c: any((c - p).length < 0.75 * s for p in sores))
        if self.squeeze:
            self.shape_key(hand, "Squeeze", self.digits(self.squeeze), digits)
        if sleeve:
            extras += self.sleeve(sleeve, rotten, name)
        return [hand, *extras]

    def shape_key(self, obj, name, closed, opened):
        """Each vertex follows the nearest bit of finger as the hand closes."""
        obj.shape_key_add(name="Basis")
        key = obj.shape_key_add(name=name)
        for i, vert in enumerate(obj.data.vertices):
            g = V(-vert.co.x, vert.co.z, -vert.co.y)
            best, shift = 1e9, V(0, 0, 0)
            for (a, ra), (b, _) in zip(opened, closed):
                for k in range(len(a) - 1):
                    seg = a[k + 1] - a[k]
                    t = max(0, min(1, (g - a[k]).dot(seg) / max(seg.length_squared, 1e-6)))
                    d = (g - a[k].lerp(a[k + 1], t)).length
                    if d < best:
                        best = d
                        fade = min(1, (k + t) / 1.2) * max(0, min(1, 1.6 - d / (ra[k] * 1.4)))
                        shift = (b[k].lerp(b[k + 1], t) - a[k].lerp(a[k + 1], t)) * fade
            key.data[i].co = vert.co + B(shift)

    def sleeve(self, mat, ragged, name):
        s = self.scale
        d = self.elbow - self.wrist
        rng = random.Random(name + "sleeve")
        pts, radii = [], []
        for k in range(9):
            t = 0.1 + 0.9 * k / 8
            pts.append(self.wrist + d * t + V(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0))
            fold = 1 + (0.09 if k % 2 else -0.05)
            r = lerp(2.05, 3.5, t) * s * fold
            radii.append((r, r * 0.95))
        arm = tube(pts, radii, mat, 14, caps=False, wobble=0.05, seed=3, smooth=80)
        cuff = tube([pts[0] - d.normalized() * 0.35, pts[0] + d.normalized() * 1.5], [(2.35 * s, 2.25 * s), (2.45 * s, 2.35 * s)],
                    mat + "_dark" if mat + "_dark" in MATERIALS else mat, 14, caps=False, wobble=0.04, seed=5, smooth=80)
        parts = []
        for shell in (arm, cuff):
            mod = shell.modifiers.new("thick", "SOLIDIFY")
            mod.thickness = 0.28 * s
            mod.offset = -1
            activate(shell)
            bpy.ops.object.modifier_apply(modifier=mod.name)
            parts.append(shell)
        if ragged:  # the cuff's edge is torn
            edge = B(pts[0] - d.normalized() * 0.35)
            for v in cuff.data.vertices:
                if (v.co - edge).length < 2.6 * s and (v.co - edge).dot(B(d.normalized())) < 0.3:
                    v.co += B(d.normalized()) * rng.uniform(0, 0.8) * s
        return parts


# ---- texture baking ----

def bake(objs, path, size=256, wear=0.12, ao=2.5):
    """Unwrap `objs` together and bake their materials into one colour texture and one metal/smoothness
    texture, then leave them with a single material named after the file. Glowing materials stay."""
    objs = [o for o in objs if o.type == "MESH"]
    name = os.path.basename(path)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = False
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            for device in prefs.devices:
                device.use = device.type == kind
            scene.cycles.device = "GPU"
            break
        except TypeError:
            pass

    glow_faces = {}
    for o in objs:
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="UVMap")
    activate(objs[0], objs[1:])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=1.5 / size, area_weight=0.3, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=2.0 / size, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")

    used = {m.name.split(".")[0] for o in objs for m in o.data.materials if m}
    used_real = [u for u in used if u in MATERIALS]
    for u in used_real:
        nodes = material(u).node_tree.nodes
        if "wear" in nodes:
            nodes["wear"].inputs["Radius"].default_value = wear
        if "ao" in nodes:
            nodes["ao"].inputs["Distance"].default_value = ao

    def shoot(label, colour_space):
        img = bpy.data.images.new(name + label, size, size, alpha=False)
        img.colorspace_settings.name = colour_space
        for u in used:
            nt = material(u).node_tree
            node = nt.nodes.get("bake") or nt.nodes.new("ShaderNodeTexImage")
            node.name = "bake"
            node.image = img
            nt.nodes.active = node
        activate(objs[0], objs[1:])
        bpy.ops.object.bake(type="EMIT", margin=3, use_clear=True)
        px = np.empty(size * size * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        return px.reshape(size, size, 4)

    colour = shoot("_c", "sRGB")
    # Second pass: metal and smoothness as flat colours.
    saved = {}
    for u in used:
        nt = material(u).node_tree
        emit = next(n for n in nt.nodes if n.type == "EMISSION")
        links = [(l.from_socket, l.to_socket) for l in nt.links if l.to_node == emit]
        saved[u] = links
        for l in [l for l in nt.links if l.to_node == emit]:
            nt.links.remove(l)
        metal, smooth = (MATERIALS[u][3], MATERIALS[u][4]) if u in MATERIALS else (0, 0)
        emit.inputs["Color"].default_value = (metal, smooth, 0, 1)
    masks = shoot("_m", "Non-Color")
    for u in used:
        nt = material(u).node_tree
        for a, b in saved[u]:
            nt.links.new(a, b)

    def save(px, suffix, colour_space):
        img = bpy.data.images.new(name + suffix, size, size, alpha=True)
        img.colorspace_settings.name = colour_space
        img.alpha_mode = "CHANNEL_PACKED"
        img.pixels.foreach_set(px.astype(np.float32).ravel())
        img.filepath_raw = path + suffix + ".png"
        img.file_format = "PNG"
        img.save()
        return img

    os.makedirs(os.path.dirname(path), exist_ok=True)
    colour[..., 3] = 1
    img = save(colour, "", "sRGB")
    packed = np.zeros_like(masks)
    packed[..., 0:3] = masks[..., 0:1]
    packed[..., 3] = masks[..., 1]
    save(packed, "_m", "Non-Color")

    # One material for the lot, showing the bake.
    baked = bpy.data.materials.new(name)
    baked.use_nodes = True
    nt = baked.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.6
    for o in objs:
        slots = [m.name.split(".")[0] if m else "" for m in o.data.materials]
        glows = [n for n in dict.fromkeys(slots) if n in GLOWS]
        index = [p.material_index for p in o.data.polygons]
        o.data.materials.clear()
        o.data.materials.append(baked)
        for g in glows:
            o.data.materials.append(material(g))
        for p, i in zip(o.data.polygons, index):
            n = slots[i] if i < len(slots) else ""
            p.material_index = 1 + glows.index(n) if n in glows else 0
    return baked


# ---- output ----

def export(objs, name, armature=None):
    os.makedirs(MODELS, exist_ok=True)
    root = bpy.context.scene.collection
    activate(objs[0], objs[1:])
    if armature:
        armature.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(MODELS, name + ".fbx"), use_selection=True, object_types={"MESH", "ARMATURE", "EMPTY"},
        apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=armature is None,
        use_mesh_modifiers=armature is not None, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP")
    os.makedirs(SOURCES, exist_ok=True)
    tris = sum(len(p.vertices) - 2 for o in objs if o.type == "MESH" for p in o.data.polygons)
    print(f"EXPORTED {name}: {tris} triangles, {len(objs)} pieces")


def save_blend(name):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SOURCES, name + ".blend"), compress=True)


def preview(name, objs, views=((0.9, 0.5, -1.2), (-1.4, 0.35, 0.3)), size=520, pad=1.1):
    """Renders of `objs` from a few directions (game axes, from the target towards the eye)."""
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            pass
    hidden = [o for o in scene.objects if o not in objs and o.type == "MESH" and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    world = scene.world or bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.19, 0.18, 1)
    extras = []
    for direction, energy, colour in (((1, 1.4, -0.6), 4, (1, 0.9, 0.75)), ((-1, 0.4, -0.8), 1.6, (0.6, 0.75, 1)), ((0, 0.6, 1), 2.5, (1, 0.8, 0.6))):
        light = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        light.data.energy = energy
        light.data.color = colour
        light.rotation_euler = B(direction).to_track_quat("Z", "Y").to_euler()
        scene.collection.objects.link(light)
        extras.append(light)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    centre, radius = (lo + hi) / 2, (hi - lo).length / 2
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.angle = math.radians(35)
    cam.data.clip_end = 1e5
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.view_settings.view_transform = "Standard"
    shots = []
    os.makedirs(PREVIEWS, exist_ok=True)
    for i, view in enumerate(views):
        d = B(view).normalized()
        cam.location = centre + d * radius * pad / math.sin(cam.data.angle / 2)
        cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        path = os.path.join(PREVIEWS, f"_{name}_{i}.png")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        shots.append(path)
    strip = []
    for path in shots:
        img = bpy.data.images.load(path)
        px = np.empty(size * size * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        strip.append(px.reshape(size, size, 4))
        bpy.data.images.remove(img)
        os.remove(path)
    sheet = np.concatenate(strip, axis=1)
    img = bpy.data.images.new("sheet", sheet.shape[1], size)
    img.pixels.foreach_set(sheet.ravel())
    img.filepath_raw = os.path.join(PREVIEWS, name + ".png")
    img.file_format = "PNG"
    img.save()
    for o in (*extras, cam):
        bpy.data.objects.remove(o)
    for o in hidden:
        o.hide_render = False
