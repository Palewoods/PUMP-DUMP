"""The Penitent's hands and head, sculpted, and photographed in white clay under one hard light for tools/penitent.py to ink:
blender -b -P blender/penitent.py -- <hand 0-3 | face 0-2>

Its mask is its own hands, and they've healed on. Seen from the front you see the backs of them: little fingers in the
middle, thumbs on the outside."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from flesh import Lump, cone, egg  # noqa: E402
from ritual import face  # noqa: E402

OUT = os.path.join(HERE, "sculpts", "penitent")
# A hand about as long as a face (nine, chin to hairline): each finger's knuckle, two joints and tip, and how thick it is,
# the little one first; and the thumb.
FINGERS = [
    (((0.78, 62.75), (0.66, 63.95), (0.54, 64.75), (0.46, 65.35)), 0.32),
    (((1.56, 63.2), (1.96, 64.7), (1.98, 65.65), (1.88, 66.35)), 0.365),
    (((2.3, 63.4), (2.74, 65.0), (2.72, 66.05), (2.56, 66.8)), 0.38),
    (((3.0, 63.15), (3.44, 64.6), (3.42, 65.55), (3.24, 66.2)), 0.365),
]
THUMB = [(3.1, 60.5), (3.82, 61.7), (3.98, 62.8), (3.86, 63.6)]
SMALL = 0.83  # the hands are made big and brought down to size, about the gap it looks through
# How the fingers on the face shift from picture to picture: each one's end, sideways and along.
SHIFTS = [[(0, 0)] * 4, [(-0.05, 0.05), (0.12, 0), (-0.06, 0.1), (0.1, -0.05)], [(0.06, 0), (-0.1, 0.06), (0.08, -0.06), (-0.05, 0.1)]]
# And how far the ones on the halo close, and spread.
CURLS = [(0.0, 0.0), (0.22, -0.03), (0.5, -0.07), (0.16, 0.07)]


def digit(h, points, r, k):
    a, b, c, d = points
    out = np.array((0, 0, 1.0))
    for p, q, r0, r1 in ((a, b, r * 1.02, r * 0.93), (b, c, r * 0.92, r * 0.84), (c, d, r * 0.83, r * 0.7)):
        m = (p + q) / 2
        h.add(cone(p, m, r0, (r0 + r1) * 0.48), k).add(cone(m, q, (r0 + r1) * 0.48, r1), 0.05)
    for p, z in ((b, 0.99), (c, 0.88)):
        h.add(egg(p + out * r * 0.13, (r * z, r * z * 1.15, r * 0.92)), 0.07)
    along = (d - a) / np.linalg.norm(d - a)
    side = np.array((along[1], -along[0], 0))
    for p in (b, c):  # the loose skin over a joint
        for o in (-0.13, 0, 0.13):
            at = p + along * o * r * 3 + out * r * 1.06
            h.cut(cone(at - side * r * 0.55, at + side * r * 0.55, 0.022), 0.05)
    end = (d - c) / np.linalg.norm(d - c)
    h.cut(egg(d - end * r * 0.25 + out * r * 0.74, (r * 0.62, r * 0.9, r * 0.2)), 0.04)
    h.add(egg(d - end * r * 0.12 + out * r * 0.5, (r * 0.47, r * 0.8, r * 0.24)), 0.02)


def hand(h, put, s, shift=SHIFTS[0], k=0.1):
    """The back of one. `put`: where something this thick rests, at x, y; `s`: which side. Gives back where the fingers went."""
    fingers = []
    for (points, r), (dx, dy) in zip(FINGERS, shift):
        bent = [(x + dx * t, y + dy * t) for (x, y), t in zip(points, (0, 0.2, 0.7, 1))]
        fingers.append([put(s * x, y, r) for x, y in bent])
    wrist, middle = put(s * 2.2, 59.0, 0.9), put(s * 1.95, 61.2, 0.75)
    wrist[2] = max(wrist[2], middle[2] - 0.3)
    for i, p in enumerate(fingers):  # the bones in the back of it, and what's between them
        h.add(cone(wrist + (s * (i - 1.5) * 0.34, 0, 0), p[0] - (0, 0, 0.06), 0.5, 0.36), 0.35)
    h.add(egg(middle - (0, 0, 0.15), (1.5, 1.95, 0.66)), 0.5)
    h.add(cone(wrist + (s * 0.5, 0.5, 0), put(s * 3.0, 61.5, 0.55), 0.62, 0.5), 0.5)
    h.add(cone(wrist, wrist + (s * 2.3, -7.5, -0.3), 0.82, 1.0), 0.5)
    h.add(egg(wrist + (-s * 0.62, 0.05, 0.25), (0.36, 0.42, 0.34)), 0.3)
    for i, p in enumerate(fingers):
        r = FINGERS[i][1]
        h.add(egg(p[0] + (0, 0, r * 0.34), (r * 1.1, r * 1.2, r * 0.95)), 0.2)
        h.add(cone(wrist + (s * (i - 1.5) * 0.2, 0.3, 0.72), p[0] + (0, -0.1, r * 1.02), 0.075, 0.085), 0.2)
    for p, q in zip(fingers, fingers[1:]):
        h.cut(cone((p[0] + q[0]) / 2 + (0, 0.1, 0.55), (p[0] + q[0]) / 2 * 0.55 + middle * 0.45 + (0, 0, 0.62), 0.07), 0.35)
    for p, (_, r) in zip(fingers, FINGERS):
        digit(h, p, r, k)
    digit(h, [put(s * x, y, 0.36) for x, y in THUMB], 0.37, k)
    return fingers


def head(shift):
    _, skull = face(wide=0.98, old=0.35, seed=12)
    for o in list(bpy.data.objects):
        if o.type == "MESH" and (len(o.data.vertices) > 3000 or "brow" in o.name):
            bpy.data.objects.remove(o)
    far = np.linspace(7, -3, 400)

    def put(x, y, r):
        near = skull(np.stack([np.full(400, x), np.full(400, y), far], -1).astype(np.float32)) < r * 0.82
        return np.array((x, y, max(far[np.argmax(near)] if near.any() else 0.6, 0.9)))

    h = Lump()
    h.steps = list(skull.steps)
    h.add(egg((0, 61.55, 2.7), (1.5, 1.15, 0.98)), 0.5)  # no mouth: it's healed over
    for s in (-1, 1):
        c, first = np.array((s * 1.28, 64.6)), len(h.steps)

        def big(x, y, r):
            p = put(*(c + (np.array((x, y)) - c) * SMALL), r * SMALL)
            return np.array((*(c + (p[:2] - c) / SMALL), p[2] / SMALL))

        def shrunk(shape, c=c):
            return lambda p: shape(np.concatenate([(p[:, :2] - c) / SMALL + c, p[:, 2:] / SMALL], 1).astype(np.float32)) * SMALL

        fingers = [[np.array((*(c + (p[:2] - c) * SMALL), p[2] * SMALL)) for p in f] for f in hand(h, big, s, shift)]
        h.steps[first:] = [(a, shrunk(f), k * SMALL, b) for a, f, k, b in h.steps[first:]]
        rng = np.random.RandomState(7 + s)
        for i, p in enumerate(fingers):  # the tips have gone in, and the skin's come up to meet them
            tip, r = p[3], FINGERS[i][1] * SMALL
            way = (p[3] - p[2]) / np.linalg.norm(p[3] - p[2])
            h.add(egg((tip + put(tip[0] + way[0] * 0.75, tip[1] + 0.75, 0.0)) / 2 - (0, 0, 0.12), (r * 0.95, 0.55, 0.26)), 0.42)
            for _ in range(4):
                a, far_ = rng.uniform(-1.1, 1.1) * (0.22 if i == 0 else 1), rng.uniform(0.7, 1.5)
                x, y = tip[0] + math.sin(a) * far_, tip[1] + math.cos(a) * far_
                if abs(x) < 2.5:
                    h.add(cone(tip - (0, 0, 0.1), put(x, y, -0.02), 0.13, 0.03), 0.2)
        for _ in range(9):
            y = rng.uniform(60.6, 63.4)
            x = s * rng.uniform(2.5, 2.8)
            h.add(cone(put(x, y, 0.1), put(s * rng.uniform(1.9, 2.4), y + rng.uniform(-0.1, 1.2), 0.5), 0.05, 0.1), 0.25)
    h.mesh((-6.2, 54, -5), (6.2, 70, 7), 0.08, "living", rough=0.03, seed=3)
    return 0, 62.6, 12, 16


def alone(curl, spread):
    h = Lump()

    def put(x, y, r):
        # Past the knuckles it turns away from you, and closes.
        past = max(0, y - 63.2)
        turn = spread * past * (x - 2)
        return np.array((x - 2.2 + turn, y - past * curl * 0.42, 0.25 * math.sin((y - 60) * 0.45) - past * curl * 0.75))

    hand(h, put, 1)
    h.mesh((-4, 53, -4), (5, 69, 3), 0.07, "living", rough=0.03, seed=3)
    return 0, 62.8, 7, 10


def photograph(path, cx, cy, wide, high):
    scene = bpy.context.scene

    def clay(v):
        m = bpy.data.materials.new("clay")
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (v, v, v, 1)
        b.inputs["Roughness"].default_value = 0.5
        return m

    looks = {"black": clay(0.01), "iris": clay(0.22), "eyewhite": clay(1)}
    skin = clay(0.8)
    for o in list(bpy.data.objects):
        if o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o)
            continue
        names = [m.name for m in o.data.materials if m]
        o.hide_render = any("hair" in n for n in names) or o.name == "Cube"
        o.data.materials.clear()
        o.data.materials.append(next((look for key, look in looks.items() if any(key in n for n in names)), skin))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 4, 0.04
    sun.rotation_euler = Vector((1, 0.95, -0.95)).to_track_quat("-Z", "Y").to_euler()
    eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    eye.data.type, eye.data.ortho_scale, eye.data.clip_end = "ORTHO", max(wide, high), 1000
    eye.location, eye.rotation_euler = (cx, -100, cy), (math.pi / 2, 0, 0)
    for o in (sun, eye):
        scene.collection.objects.link(o)
    scene.camera = eye
    scene.world = bpy.data.worlds.new("dim")
    scene.world.use_nodes = True
    next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.05, 0.05, 0.05, 1)
    r = scene.render
    r.engine = "CYCLES"
    scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CPU", 32, False
    r.film_transparent = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = int(1000 * wide / high), 1000, 100
    r.threads_mode, r.threads = "FIXED", 4
    scene.view_settings.view_transform = "Standard"
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    r.filepath = path
    bpy.ops.render.render(write_still=True)


what, which = sys.argv[sys.argv.index("--") + 1], int(sys.argv[sys.argv.index("--") + 2])
os.makedirs(OUT, exist_ok=True)
seen = alone(*CURLS[which]) if what == "hand" else head(SHIFTS[which])
photograph(os.path.join(OUT, f"{what}{which}.png"), *seen)
