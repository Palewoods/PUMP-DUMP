"""The picture on the front: him, his heart and what's coming up behind. Posed from the game's own models.
blender -b -P blender/cover.py -- <out.png> [share of full size, 1]
Then tools/cover.py puts the name on it."""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "unity", "Assets", "Models")
args = sys.argv[sys.argv.index("--") + 1:]
OUT, SHARE = args[0], float(args[1]) if len(args) > 1 else 1
FOG = (0.16, 0.012, 0.012)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def painted(name, glow=None, fog=(70, 620), tint=(1, 1, 1)):
    """A model's own paint, its pixels left as pixels, going red with distance."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    if glow:
        shine = nodes.new("ShaderNodeEmission")
        shine.inputs[0].default_value, shine.inputs[1].default_value = (*glow[:3], 1), glow[3]
        links.new(shine.outputs[0], out.inputs[0])
        return mat
    picture, skin, mix, far, along, air = (nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeBsdfPrincipled", "ShaderNodeMixShader", "ShaderNodeCameraData", "ShaderNodeMapRange", "ShaderNodeEmission"))
    picture.image, picture.interpolation = bpy.data.images.load(os.path.join(MODELS, name + ".png"), check_existing=True), "Closest"
    dye = nodes.new("ShaderNodeVectorMath")
    dye.operation = "MULTIPLY"
    dye.inputs[1].default_value = tint
    links.new(picture.outputs[0], dye.inputs[0])
    links.new(dye.outputs[0], skin.inputs["Base Color"])
    skin.inputs["Roughness"].default_value = 0.62
    air.inputs[0].default_value = (*FOG, 1)
    along.inputs["From Min"].default_value, along.inputs["From Max"].default_value = fog
    links.new(far.outputs["View Distance"], along.inputs["Value"])
    links.new(along.outputs[0], mix.inputs[0])
    links.new(skin.outputs[0], mix.inputs[1])
    links.new(air.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs[0])
    return mat


def bring(name, place=Matrix(), only=None, glows={}, **how):
    """A model out of the game. Returns its pieces by name."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(MODELS, name + ".fbx"), axis_forward="-Z", axis_up="Y")
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if only and o.type == "MESH" and o.name.split(".")[0] not in only:
            bpy.data.objects.remove(o)
            continue
        if not o.parent:
            o.matrix_world = place @ o.matrix_world
        if o.type == "MESH":
            for slot in o.material_slots:
                kind = slot.material.name.split(".")[0]
                slot.material = painted(name, glow=glows.get(kind), **how)
    bpy.context.view_layer.update()
    return {o.name.split(".")[0]: o for o in bpy.data.objects if o not in before}


def light(kind, at, power, colour, size=1.0, to=None):
    lamp = bpy.data.lights.new("lamp", kind)
    lamp.energy, lamp.color = power, colour
    if kind == "AREA":
        lamp.size = size
    else:
        lamp.shadow_soft_size = size
    o = bpy.data.objects.new("lamp", lamp)
    o.location = at
    if to:
        o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)


turn = lambda axis, degrees: Matrix.Rotation(math.radians(degrees), 4, axis)
move = lambda x, y, z: Matrix.Translation((x, y, z))

# Him, without the shotgun and the hands that are on it: those are all in front of him, below the chest.
him = bring("Zombie", glows={"glow_eye": (1, 0.85, 0.12, 14)})
mesh = him["Body"].data
bm = bmesh.new()
bm.from_mesh(mesh)
world = him["Body"].matrix_world
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (world @ v.co).y < -9.5 and (world @ v.co).z < 52], context="VERTS")
# His right arm is bent further back than that, so it goes from the elbow.
back, front = Vector((-14.5, 1.5, 46)), Vector((-7, -10, 43.5))
def near(p):
    t = (p - back).dot(front - back) / (front - back).length_squared
    return t > 0.12 and (p - back - (front - back) * min(t, 1)).length < 4.6
bmesh.ops.delete(bm, geom=[v for v in bm.verts if near(world @ v.co)], context="VERTS")
rims = [world @ v.co for v in bm.verts if v.is_boundary and abs((world @ v.co).y + 9.5) < 4 and 30 < (world @ v.co).z < 52 and abs((world @ v.co).x) > 6]
bm.to_mesh(mesh)
bm.free()
elbow = sum((p for p in rims if p.x > 0), Vector()) / sum(p.x > 0 for p in rims)
COAT = (0.75, 0.78, 0.85)


def held(name, arm, only, elbow, hand, roll):
    """Something out of your own hands into his: the end of its sleeve at `elbow`, the grip at `hand`."""
    parts = bring(name, only=only, tint=COAT)
    points = sorted((parts[arm].matrix_world @ v.co for v in parts[arm].data.vertices), key=lambda p: p.length)
    sleeve = points[-len(points) // 12:]
    end = sum(sleeve, Vector()) / len(sleeve)
    way = Vector(hand) - Vector(elbow)
    spin = Matrix.Rotation(math.radians(roll), 4, way) @ (-end).rotation_difference(way).to_matrix().to_4x4()
    place = Matrix.Translation(Vector(elbow) + way.normalized() * end.length) @ spin
    for o in parts.values():
        if not o.parent:
            o.matrix_world = place @ o.matrix_world
    bpy.context.view_layer.update()
    return parts


num = lambda key, usual: [float(a) for a in os.environ.get(key, usual).split(",")]
heart = held("Heart", "HeartHand", None, elbow + Vector((0, 2.5, 0)), num("HEART", "9,-21,59"), *num("HROLL", "85"))
held("Revolver", "Frame", ("Frame", "Cylinder", "Crane"), num("ELBOW", "-14,-0.5,45.5"), num("GUN", "-16.5,-13,59"), *num("GROLL", "140"))

beating = heart["Heart"]
beating.data.materials[0] = painted("Heart", tint=(2.1, 0.75, 0.7))
skin = next(n for n in beating.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
skin.inputs["Emission Color"].default_value, skin.inputs["Emission Strength"].default_value = (1, 0.03, 0.02, 1), 0.4
AT = beating.matrix_world.translation

# Everybody from head office, and where they work.
rng = random.Random(4)
for i, (x, y) in enumerate(((-27, 26), (29, 30), (-52, 58), (54, 62), (-15, 92), (20, 100), (-88, 104), (90, 108), (-46, 128), (52, 134))):
    face = math.degrees(math.atan2(x, 60 + y)) * 0.8
    bring("DevoutA" if i % 2 == 0 else "DevoutB", move(x, y, rng.uniform(-3, 1)) @ turn("Z", -face + rng.uniform(-8, 8)) @ Matrix.Scale(rng.uniform(0.97, 1.06), 4), glows={"glow_muzzle": (1, 0.5, 0.12, 25)}, fog=(50, 330))
    light("POINT", (x * 0.95, y - 20, 50), 2600, (1, 0.5, 0.18), 2)

# The moon, a bad one: painted in squares like everything else.
size = 64
moon = bpy.data.images.new("Moon", size, size)
spots = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.04, 0.16), rng.uniform(0.1, 0.35)) for _ in range(26)]
pixels = []
for j in range(size):
    for i in range(size):
        u, v = (i + 0.5) / size, (j + 0.5) / size
        dark = sum(d for a, b, r, d in spots if (a - u) ** 2 + (b - v) ** 2 < r * r)
        k = (1 - min(dark, 0.6)) * rng.uniform(0.9, 1.06) * (0.62 + 0.5 * v)
        pixels += [k, 0.17 * k, 0.07 * k, 1]
moon.pixels = pixels
mat = bpy.data.materials.new("Moon")
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
nodes.clear()
out, shine, picture = (nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeEmission", "ShaderNodeTexImage"))
picture.image, picture.interpolation = moon, "Closest"
shine.inputs[1].default_value = 0.62
links.new(picture.outputs[0], shine.inputs[0])
links.new(shine.outputs[0], out.inputs[0])
bpy.ops.mesh.primitive_circle_add(vertices=40, radius=300, fill_type="NGON", location=(0, 900, 330), rotation=(math.pi / 2, 0, 0), calc_uvs=True)
bpy.context.object.data.materials.append(mat)

world = scene.world = bpy.data.worlds.new("Night")
world.use_nodes = True
next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.022, 0.003, 0.005, 1)

light("AREA", (-30, -62, 84), 95000, (0.72, 0.88, 0.72), 22, (0, 0, 62))  # enough of a cold one to see his face by
light("AREA", (48, 42, 84), 110000, (1, 0.12, 0.05), 26, (0, 0, 60))  # the moon, round both his edges
light("AREA", (-46, 44, 80), 80000, (1, 0.16, 0.06), 26, (0, 0, 60))
light("POINT", (AT.x - 6, AT.y - 5, AT.z + 3), 9000, (1, 0.2, 0.08), 2)  # and his heart, from underneath

eye = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
scene.collection.objects.link(eye)
scene.camera = eye
eye.location = (-1.5, -66, 51)
eye.rotation_euler = (Vector((-1.5, 0, 54.5)) - eye.location).to_track_quat("-Z", "Y").to_euler()
eye.data.lens, eye.data.sensor_width, eye.data.clip_end = 40, 36, 3000

scene.render.engine = "CYCLES"
scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CPU", 64, True
scene.render.threads_mode, scene.render.threads = "FIXED", max(2, (os.cpu_count() or 8) // 2)
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1260, 1000, int(100 * SHARE)
scene.view_settings.view_transform = "Standard"
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
