"""The picture on the front: his hand coming up out of a grave with his heart in it, and a headstone that says whose he is.
The arm and the trees are the game's own models; the stone and the ground are made here.
blender -b -P blender/cover.py -- <out.png> [share of full size, 1] [page]
With `page` it's the graveyard without him, wide, to go behind the text of the page.
Then tools/cover.py puts the name on it."""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "blender"))
from glyphs import glyph  # noqa: E402

MODELS = os.path.join(ROOT, "unity", "Assets", "Models")
args = sys.argv[sys.argv.index("--") + 1:]
OUT, SHARE = args[0], float(args[1]) if len(args) > 1 else 1
PAGE = "page" in args
FOG = (0.012, 0.045, 0.055)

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
    picture.image, picture.interpolation = bpy.data.images.get(name) or bpy.data.images.load(os.path.join(MODELS, name + ".png"), check_existing=True), "Closest"
    dye = nodes.new("ShaderNodeVectorMath")
    dye.operation = "MULTIPLY"
    dye.inputs[1].default_value = tint
    links.new(picture.outputs[0], dye.inputs[0])
    links.new(dye.outputs[0], skin.inputs["Base Color"])
    skin.inputs["Roughness"].default_value = 0.62
    if name == "Earth":  # dry, or the moon washes it out
        skin.inputs["Roughness"].default_value, skin.inputs["Specular IOR Level"].default_value = 1, 0
    air.inputs[0].default_value = (*FOG, 1)
    along.inputs["From Min"].default_value, along.inputs["From Max"].default_value = [d + 36 * PAGE for d in fog]  # it's seen from further off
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

COAT = (0.8, 0.82, 0.88)


def held(name, arm, only, elbow, hand, roll):
    """Something out of your own hands into his: the end of its sleeve at `elbow`, the grip at `hand`."""
    parts = bring(name, only=only, tint=COAT, fog=(60, 400))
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
rng = random.Random(7)
HOLE = Vector((8.6, -9, 0))  # where he's coming out


def rough(x, y, size, seed=0):
    return noise.noise(Vector((x / size, y / size, seed * 7.3)))


def paint(name, width, height, colour):
    """A picture, a pixel at a time from the bottom left, in few enough shades to see."""
    picture = bpy.data.images.new(name, width, height)
    rows = np.array([[colour(i, j) for i in range(width)] for j in range(height)])
    rows = np.round(np.clip(rows, 0, 1) * 28) / 28
    picture.pixels = np.concatenate([rows, np.ones((height, width, 1))], -1).ravel()


def shaped(name, bm, skin, uv):
    mesh = bpy.data.meshes.new(name)
    layer = bm.loops.layers.uv.new()
    bm.normal_update()
    for f in bm.faces:
        for loop in f.loops:
            loop[layer].uv = uv(loop.vert.co, f.normal)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(skin)
    o = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(o)
    return o


# The headstone: shoulders and an arch, one shoulder knocked off.
WIDE, HIGH, THICK, FINE = 21, 24, 4.2, 5
words = np.zeros((HIGH * FINE, WIDE * FINE))
for text, unit, weight, top, gap in (("PROPERTY OF", 1.75, 0.45, 5.6, 1), ("MORROW", 3.7, 0.5, 8.7, 2), ("FREIGHT", 2.6, 0.48, 14, 2)):
    letters = [glyph(ch, unit, weight) if ch != " " else np.zeros((1, int(unit * 1.5))) for ch in text]
    at = (words.shape[1] - sum(l.shape[1] + gap for l in letters) + gap) // 2
    for l in letters:
        y = int(top * FINE)
        words[y:y + l.shape[0], at:at + l.shape[1]] = np.maximum(words[y:y + l.shape[0], at:at + l.shape[1]], l)
        at += l.shape[1] + gap
words = words[::-1] > (2 if PAGE else 0.5)


def stone(i, j):
    x, y = i / FINE, j / FINE
    k = 0.47 + 0.16 * rough(x, y, 5) + 0.1 * rough(x, y, 1.3, 1) + 0.13 * rough(x, y * 0.12, 0.9, 2) + rng.uniform(-0.03, 0.03)
    grey = np.array((0.93, 1, 0.94)) * k
    moss = y / HIGH * 0.55 + 0.9 * rough(x, y, 3.2, 3) - 0.78
    if moss > 0 and not 8 < y < 19.5 or y + 2.5 * rough(x, y, 2, 4) < 2.4:
        grey = np.array((0.2, 0.27, 0.1)) * (0.8 + k * 0.7)
    if words[j, i]:
        return np.array((0.035, 0.04, 0.045))
    if j + 1 < words.shape[0] and words[j + 1, i]:  # the lower lip of each cut catches the light
        return grey * 1.5
    return grey


paint("Stone", WIDE * FINE, HIGH * FINE, stone)
half = [(10.5, -3), (10.5, 15.6), (9.6, 16.9), (8.3, 17.3), (7.7, 18.6)]
arch = [(8 * math.cos(t), 18.4 + 5.2 * math.sin(t)) for t in np.linspace(0.12, math.pi - 0.12, 9)]
outline = half + arch[1:-1] + [(-7.7, 18.6), (-7.9, 16.2), (-9.3, 14.9), (-10.4, 12.6), (-10.5, -3)]


def headstone(place, skin):
    bm = bmesh.new()
    front = [bm.verts.new((x, -THICK / 2, z)) for x, z in outline]
    face = bm.faces.new(front)
    push = bmesh.ops.extrude_face_region(bm, geom=[face])
    bmesh.ops.translate(bm, verts=[v for v in push["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, THICK, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rims = [e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) < 0.01]
    bmesh.ops.bevel(bm, geom=rims, offset=0.55, segments=1, affect="EDGES")
    o = shaped("Headstone", bm, skin, lambda p, n: ((p.x + WIDE / 2) / WIDE, p.z / HIGH) if abs(n.y) > 0.5 else ((p.y + 8) / WIDE, (p.z if abs(n.z) < 0.7 else p.x + 11) / HIGH))
    o.matrix_world = place


def hill(x, y):
    """How high the ground is: turned earth all over the grave, heaped up round the hole."""
    r = math.hypot(x - HOLE.x, (y - HOLE.y) * 1.1)
    heap = 0 if PAGE else 2.9 * math.exp(-((r - 4.3) / 2.1) ** 2) - 5 * math.exp(-(r / 2.1) ** 4)
    return heap + 0.9 * rough(x, y, 9) + 0.55 * rough(x, y, 2.6, 1) * (1 + 1.6 * math.exp(-(r / 8) ** 2))


SPAN, GROUND = 130, 520


def earth(i, j):
    x, y = (i / GROUND - 0.5) * SPAN, (j / GROUND - 0.2) * SPAN
    r = math.hypot(x - HOLE.x + 1.5, (y - HOLE.y) * 0.75) + 4 * rough(x, y, 3, 5)
    k = 0.75 + 0.5 * rough(x, y, 1.1, 6) + 0.35 * rough(x, y, 5, 7) + rng.choice((-0.34, -0.1, 0, 0, 0.1, 0.4))
    return np.array((0.2, 0.125, 0.075) if r < 11 and not PAGE else (0.1, 0.16, 0.085)) * k


paint("Earth", GROUND, GROUND, earth)
bm = bmesh.new()
# Close squares near him, wide ones behind.
across = np.linspace(-210, 210, 150) if PAGE else [x for x in np.concatenate([np.linspace(-65, -14, 18, endpoint=False), np.linspace(-14, 24, 48, endpoint=False), np.linspace(24, 65, 14)])]
deep = np.linspace(-64, 110, 110) if PAGE else [y for y in np.concatenate([np.linspace(-26, 12, 48, endpoint=False), np.linspace(12, 104, 30)])]
grid = [[bm.verts.new((x + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.2, 0.2), hill(x, y))) for x in across] for y in deep]
for j in range(len(deep) - 1):
    for i in range(len(across) - 1):
        bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
bmesh.ops.triangulate(bm, faces=bm.faces)
soil = painted("Earth", fog=(45, 130))
on_ground = lambda p, n: (p.x / SPAN + 0.5, p.y / SPAN + 0.2)
shaped("Ground", bm, soil, on_ground)


def clod(at, size):
    bm = bmesh.new()
    for _ in range(11):
        bm.verts.new(Vector([rng.gauss(0, 1) for _ in range(3)]).normalized() * size * rng.uniform(0.7, 1.15))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    shaped("Clod", bm, soil, lambda p, n: ((HOLE.x + p.x + p.y * 0.6) / SPAN + 0.5, (HOLE.y + p.z) / SPAN + 0.2)).location = at


rng.seed(int(num("SEED", "3")[0]))
for _ in range(0 if PAGE else 75):  # the earth he's shoved out of the way, biggest nearest the hole
    r, t = 2.6 + abs(rng.gauss(0, 3.2)), rng.uniform(0, math.tau)
    x, y = HOLE.x + r * math.cos(t), HOLE.y + r * math.sin(t)
    clod((x, y, hill(x, y) + 0.1), max(0.22, rng.uniform(0.5, 1.5) * (1.15 - r / 11)))
for _ in range(0 if PAGE else 16):  # and some that hasn't landed
    t, up = rng.uniform(0, math.tau), rng.uniform(4, 11)
    r = 2 + up * rng.uniform(0.2, 0.75)
    clod((max(HOLE.x + r * math.cos(t), 3 + up * 0.15), HOLE.y + r * math.sin(t) * 0.6, up), rng.uniform(0.14, 0.5))

bm = bmesh.new()  # grass, in tufts, and none where it's been dug
for _ in range(5200 if PAGE else 900):
    x, y = (rng.uniform(-120, 120), rng.uniform(-50, 50)) if PAGE else (rng.uniform(-45, 50), rng.uniform(-24, 50))
    if not PAGE and math.hypot(x - HOLE.x + 1.5, (y - HOLE.y) * 0.75) < 10.5 or rough(x, y, 6, 9) < -0.05:
        continue
    for _ in range(4):
        t, tall, wide = rng.uniform(0, math.tau), rng.uniform(0.8, 2.4), rng.uniform(0.12, 0.24)
        base = Vector((x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), hill(x, y) - 0.2))
        side, lean = Vector((math.cos(t), math.sin(t), 0)) * wide, Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), tall))
        bm.faces.new([bm.verts.new(p) for p in (base - side, base + side, base + lean)])
shaped("Grass", bm, painted("Earth", fog=(45, 130), tint=(1.5, 1.7, 1.3)), lambda p, n: (0.06 + p.x / SPAN * 0.1, 0.8 + p.y / SPAN * 0.1))

paint("Blank", 16, 16, lambda i, j: np.array((0.4, 0.44, 0.42)) * rng.uniform(0.8, 1.1))
if PAGE:  # near ones, either side of the words
    near = painted("Stone", fog=(20, 100))
    for x, y, lean in ((-27, 11, -6), (29, 16, 5), (-44, 30, 4), (47, 32, -7), (-58, 13, 5), (63, 10, -4), (-82, 26, -5), (86, 28, 6)):
        headstone(move(x, y, hill(x, y)) @ turn("Z", -x * 0.35) @ turn("Y", lean) @ Matrix.Scale(0.85, 4), near)
else:
    headstone(move(-7.5, 9, 0.2) @ turn("Z", 17) @ turn("Y", -5) @ turn("X", 4), painted("Stone", fog=(60, 400)))
# Everybody else they own, in rows, like stock.
blank = painted("Stone" if PAGE else "Blank", fog=(38, 105))
for row in range(3):
    for i in range(-8, 9) if PAGE else range(-3, 4):
        x = i * 24 + 8 + row * 5
        headstone(move(x, 40 + row * 17, hill(x, 40 + row * 17)) @ turn("Z", 17 + rng.uniform(-6, 6)) @ turn("Y", rng.uniform(-7, 7)) @ Matrix.Scale(0.85, 4), blank)
for x, y, tall in ((-62, 96, 0.5), (-45, 110, 0.62), (-30, 122, 0.5), (91, 98, 0.62), (20, 124, 0.4), (-80, 104, 0.6), (92, 100, 0.55), *(((-128, 100, 0.6), (-106, 112, 0.5), (-150, 106, 0.66), (122, 106, 0.64), (144, 100, 0.5), (108, 116, 0.45)) if PAGE else ())):
    tree = bring("Pine", fog=(30, 118))
    size = Matrix.Scale(tall * 62 / max(o.dimensions.z for o in tree.values()), 4)
    for o in tree.values():
        o.matrix_world = move(x, y, -2) @ turn("Z", rng.uniform(0, 360)) @ size @ o.matrix_world

AT = Vector((8, -11, 14))
if not PAGE:
    heart = held("Heart", "HeartHand", None, num("ELBOW", "10,-7.5,-6.5"), num("HAND", "7.6,-10.5,13.5"), *num("HROLL", "125"))
    beating = heart["Heart"]
    beating.data.materials[0] = painted("Heart", tint=(1.7, 0.66, 0.6), fog=(60, 400))
    skin = next(n for n in beating.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    skin.inputs["Emission Color"].default_value, skin.inputs["Emission Strength"].default_value = (1, 0.03, 0.02, 1), 0.05
    AT = beating.matrix_world.translation

# The moon, painted in squares like everything else.
size = 64
moon = bpy.data.images.new("Moon", size, size)
spots = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.04, 0.16), rng.uniform(0.1, 0.35)) for _ in range(26)]
pixels = []
for j in range(size):
    for i in range(size):
        u, v = (i + 0.5) / size, (j + 0.5) / size
        dark = sum(d for a, b, r, d in spots if (a - u) ** 2 + (b - v) ** 2 < r * r)
        k = (1 - min(dark, 0.6)) * rng.uniform(0.9, 1.06) * (0.62 + 0.5 * v)
        pixels += [0.86 * k, 0.93 * k, 0.66 * k, 1]
moon.pixels = pixels
mat = bpy.data.materials.new("Moon")
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
nodes.clear()
out, shine, picture = (nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeEmission", "ShaderNodeTexImage"))
picture.image, picture.interpolation = moon, "Closest"
shine.inputs[1].default_value = 0.8
links.new(picture.outputs[0], shine.inputs[0])
links.new(shine.outputs[0], out.inputs[0])
bpy.ops.mesh.primitive_circle_add(vertices=40, radius=245, fill_type="NGON", location=(285, 900, 215), rotation=(math.pi / 2, 0, 0), calc_uvs=True)
bpy.context.object.data.materials.append(mat)

world = scene.world = bpy.data.worlds.new("Night")
world.use_nodes = True
next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.006, 0.022, 0.03, 1)

light("AREA", (-26, -30, 26), 15000, (1, 0.72, 0.42), 7, (-5, 6, 10))  # somebody's lantern, for the stone
light("AREA", (30, 34, 40), 42000, (0.62, 0.95, 0.85), 14, (4, 0, 8))  # the moon, from behind
light("AREA", (16, -30, 22), 9000, (0.75, 0.95, 0.9), 9, tuple(AT))  # enough from in front to see the hand
if not PAGE:
    light("POINT", (AT.x - 3.5, AT.y - 2.5, AT.z - 1), 260, (1, 0.12, 0.06), 1)  # and his heart

eye = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
scene.collection.objects.link(eye)
scene.camera = eye
eye.location = (0, -34, 6.5)
eye.rotation_euler = (Vector((0, 0, 13)) - eye.location).to_track_quat("-Z", "Y").to_euler()
eye.data.lens, eye.data.sensor_width, eye.data.clip_end = 30, 36, 3000

scene.render.engine = "CYCLES"
scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CPU", 500, False  # cleaning it up smears the paint
scene.cycles.filter_width, scene.cycles.sample_clamp_indirect = 0.6, 2
scene.render.threads_mode, scene.render.threads = "FIXED", max(2, (os.cpu_count() or 8) // 2)
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 630, 500, int(100 * SHARE)
scene.view_settings.view_transform = "Standard"
if PAGE:  # the middle of it's for a screen 1920 wide, and the rest for wider ones
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    eye.location, eye.rotation_euler, eye.data.lens, eye.data.shift_y = (0, -70, 6.5), (math.pi / 2, 0, 0), 21.6, -70 / 1280
    bpy.data.objects["Circle"].location, bpy.data.objects["Circle"].scale = (262, 900, 222), (0.335,) * 3
    for x in (-72, 72):
        light("AREA", (x, -40, 30), 22000, (1, 0.78, 0.5) if x < 0 else (0.7, 0.95, 0.9), 9, (x, 15, 8))
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
