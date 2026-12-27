"""The zombie (seen in third person), the hunters, the practice dummy and the bits people come apart into.

Bodies are cut-cornered boxes; faces, pockets and lapels are painted on.

Characters stand on the origin facing forwards, 72 tall, already holding their gun. The game animates
them by turning the bones.
"""
from lib import *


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


def assemble(name, parts, extra=()):
    """Join the bound parts, bake, attach to a skeleton and export."""
    rig = skeleton("Rig")
    body = join(parts, "Body")
    objs = [body, *extra]
    bake(objs, os.path.join(MODELS, name), 256, 0.35, 6)
    for o in objs:
        o.parent = rig
        mod = o.modifiers.new("rig", "ARMATURE")
        mod.object = rig
    preview(name, objs, ((-0.5, 0.15, 1), (1, 0.2, 0.25), (0.4, 0.2, -1)), pad=0.86)
    export(objs, name, rig)
    save_blend(name)


class Canvas:
    """A little painting, in linear colour. Coordinates are pixels from the top left."""

    def __init__(self, w, h, colour):
        self.px = np.ones((h, w, 3), dtype=np.float32) * np.array(colour, dtype=np.float32)
        self.w, self.h = w, h

    def rect(self, x, y, w, h, colour, both=False):
        """`both`: and its mirror image."""
        self.px[max(y, 0):y + h, max(x, 0):x + w] = colour
        if both:
            self.px[max(y, 0):y + h, self.w - x - w:self.w - x] = colour
        return self

    def shade(self, x, y, w, h, k, both=False):
        self.px[max(y, 0):y + h, max(x, 0):x + w] *= k
        if both:
            self.px[max(y, 0):y + h, self.w - x - w:self.w - x] *= k
        return self

    def fade(self, top, bottom):
        self.px *= np.linspace(top, bottom, self.h)[:, None, None]
        return self


def colour(mat, k=1.0):
    return np.array(MATERIALS[mat][0]) * k


def face_picture(name, skin, hair, beard, mood):
    """32 x 40 pixels for a face 9.4 wide, 12.5 high."""
    c, dark = Canvas(32, 40, colour(skin)), colour(hair)
    c.fade(1.06, 0.86)
    c.shade(0, 0, 4, 40, 0.72, True).shade(4, 0, 2, 40, 0.88, True)
    c.shade(6, 13, 8, 6, 0.5, True).shade(5, 15, 10, 4, 0.8, True)  # sockets
    c.rect(7, 15, 6, 3, colour("eyewhite", 0.95), True).rect(9, 15, 3, 3, (0.012, 0.01, 0.01), True).rect(10, 15, 1, 1, (0.7, 0.7, 0.65), True)
    c.rect(6, 14, 8, 1, colour(skin, 0.28), True).shade(7, 18, 6, 1, 0.62, True)
    for k, (x, y, w) in enumerate(((5, 11, 4), (8, 12, 6))) if mood else (((5, 12, 9),) and enumerate(((5, 12, 9),))):  # brows
        c.rect(x, y, w, 2, dark, True)
    c.shade(14, 14, 4, 11, 1.18).shade(13, 23, 6, 2, 0.6).shade(13, 14, 1, 10, 0.75).shade(18, 14, 1, 10, 0.68)  # nose
    c.shade(8, 24, 3, 8, 0.82, True)  # cheeks
    if beard:
        c.rect(4, 24, 4, 16, dark, True).rect(7, 27, 18, 2, dark).rect(6, 32, 20, 8, dark).rect(5, 28, 4, 8, dark, True).shade(5, 30, 22, 10, 1.25)
    else:
        c.shade(6, 27, 20, 12, 0.86)
    c.rect(11, 29, 10, 1, (0.03, 0.01, 0.01)).rect(11, 30, 10, 2, colour("lips")).shade(12, 32, 8, 1, 0.7)
    c.rect(0, 0, 32, 5, dark).rect(0, 5, 4, 12, dark, True)
    return picture(name, c.px, (0, 64), (9.4, 12.5))


def jacket_picture(name, jacket, front):
    """40 x 44 pixels for a chest 23 wide, 25 high."""
    base, web = colour(jacket), colour("webbing")
    c = Canvas(40, 44, base).fade(1.12, 0.8)
    c.shade(0, 0, 4, 44, 0.7, True)
    if front:
        c.rect(19, 6, 2, 38, base * 0.42).rect(20, 6, 1, 38, base * 1.5)
        for k in range(5):  # open collar, down to the shirt
            c.rect(15 + k, 2 * k, 10 - 2 * k, 2, (0.05, 0.04, 0.035)).rect(13 + k, 2 * k, 2, 3, base * 1.55, True)
        for y in (14, 29):
            c.rect(6, y, 10, 9, base * 0.86, True).rect(6, y, 10, 3, base * 1.25, True).rect(6, y + 3, 10, 1, base * 0.4, True).rect(6, y + 9, 10, 1, base * 0.4, True).rect(10, y + 2, 2, 1, colour("brass"), True)
        c.rect(3, 0, 3, 44, web, True).rect(3, 0, 1, 44, web * 0.5, True)
        c.rect(3, 12, 3, 2, colour("steel", 0.8), True)
    else:
        c.rect(19, 0, 1, 44, base * 0.55).rect(8, 0, 3, 44, web, True).rect(8, 0, 1, 44, web * 0.5, True).shade(12, 12, 16, 2, 0.72).shade(12, 28, 16, 2, 0.75)
    return picture(name, c.px, (0, 46.5), (23, 25))


def facing(obj, mat, depth):
    """Repaint the faces that look forwards (depth 1) or backwards (-1)."""
    obj.data.materials.append(material(mat))
    for p in obj.data.polygons:
        if -p.normal.y * depth > 0.72:
            p.material_index = len(obj.data.materials) - 1
    return obj


def legs(mat, boot, wide=1.0):
    parts = []
    hips = prism([((0, 31.5, 0), 6.4, 4.6, 0.3), ((0, 35, 0), 8.6 * wide, 5.4, 0.3), ((0, 40, 0), 8.0 * wide, 5.0, 0.3)], mat)
    bind(hips, "Hips")
    parts.append(hips)
    for side, x in (("L", -1), ("R", 1)):
        c = 4.6 * x
        thigh = prism([((c, 35.5, 0), 4.2 * wide, 4.7, 0.3), ((c, 27, 0.4), 4.1 * wide, 4.3, 0.3), ((c * 1.05, 19.4, 0.9), 3.3 * wide, 3.5, 0.3), ((c * 1.05, 17.2, 0.6), 3.1 * wide, 3.2, 0.3)], mat)
        shin = prism([((c * 1.05, 20.6, 0.9), 3.0 * wide, 3.3, 0.3), ((c * 1.05, 14, -0.4), 3.4 * wide, 3.7, 0.3), ((c * 1.05, 7.4, -0.6), 2.9 * wide, 3.0, 0.3)], mat)
        pad = hull([(c * 1.05 + dx, y, z) for dx in (-2.2, 2.2) for y, z in ((22, 3.6), (17, 3.4), (20.8, 5.2), (18.2, 5.0))], boot)
        bind(thigh, lambda p, s=side: {"Hips": 0.4 * smooth(33, 36, p.y), "Thigh" + s: 1 - 0.4 * smooth(33, 36, p.y)})
        bind([shin, pad], "Shin" + side)
        c *= 1.05
        top = prism([((c, 9.6, -0.7), 3.5, 3.7, 0.3), ((c, 4.4, -0.6), 3.0, 3.4, 0.3)], boot)
        toe = hull([(c + dx, y, z) for dx, y, z in ((-2.7, 0, -4), (2.7, 0, -4), (-2.6, 5, -3.6), (2.6, 5, -3.6), (-2.7, 5.2, 1.4), (2.7, 5.2, 1.4), (-3.1, 0, 5), (3.1, 0, 5), (-2.6, 2.7, 5.4), (2.6, 2.7, 5.4), (-1.7, 0, 8), (1.7, 0, 8), (-1.6, 1.9, 7.6), (1.6, 1.9, 7.6))], boot)
        sole = box((c, 0.35, 1.8), (6.0, 0.9, 12), "rubber")
        bind(top, "Shin" + side)
        bind([toe, sole], "Foot" + side)
        parts += [thigh, shin, pad, top, toe, sole]
    return parts


def limb(shoulder, elbow, wrist, mat, thick, cuff=None):
    """A sleeve: square upper arm, forearm that starts wider than it ends, and a shoulder cap."""
    s, e, w = V(*shoulder), V(*elbow), V(*wrist)
    out = 1 if s.x > 0 else -1
    parts = [prism([(s + V(-out * 0.8, 1.4, 0), thick * 1.18, thick * 1.2, 0.3), (s.lerp(e, 0.45), thick * 1.06, thick * 1.1, 0.3), (s.lerp(e, 1.04), thick * 0.88, thick * 0.92, 0.3)], mat),
             prism([(e.lerp(w, -0.12), thick * 0.92, thick * 0.96, 0.3), (e.lerp(w, 0.35), thick * 1.02, thick * 1.0, 0.3), (w, thick * 0.78, thick * 0.78, 0.3)], mat),
             hull([s + V(out * dx, dy, dz) for dx, dy, dz in ((-3, 3.0, 2.6), (-3, 3.0, -2.6), (2.6, 2.2, 2.6), (2.6, 2.2, -2.6), (3.6, -2.6, 2.8), (3.6, -2.6, -2.8), (-3, -2, 3.4), (-3, -2, -3.4))], mat)]
    if cuff:
        d = (w - e).normalized()
        parts.append(prism([(w - d * 1.4, thick * 0.96, thick * 0.96, 0.3), (w + d * 0.3, thick * 0.98, thick * 0.98, 0.3)], cuff))
    return parts


# ---- the zombie ----

def coat_picture(name, front):
    """44 x 40 pixels for a chest 25 wide, 23 high."""
    base, dark = colour("coat", 1.25), colour("coat_dark")
    c = Canvas(44, 40, base).fade(1.2, 0.8)
    c.shade(0, 0, 5, 40, 0.68, True)
    if front:
        for k in range(13):  # lapels over the dark inside, then the overlap
            c.rect(21 - k // 2, 26 - 2 * k, k + 1, 2, colour("black") * 1.5).rect(20 - k // 2 - 6, 26 - 2 * k, 6, 2, dark * 1.9, True).rect(20 - k // 2 - 7, 26 - 2 * k, 1, 2, dark * 0.6, True)
        c.rect(21, 27, 1, 13, dark * 0.5).rect(22, 27, 1, 13, base * 1.5)
        for y in (29, 36):
            c.rect(14, y, 2, 2, dark * 0.5, True).rect(14, y, 1, 1, base * 2.2, True)
        c.rect(5, 15, 7, 1, dark * 0.5, True).rect(5, 14, 7, 1, base * 1.5, True)
    else:
        c.rect(21, 8, 2, 32, dark * 0.7).rect(23, 8, 1, 32, base * 1.35).rect(4, 13, 36, 1, dark * 0.6).rect(4, 12, 36, 1, base * 1.35)
    return picture(name, c.px, (0, 48.5), (25, 23))


def zombie():
    parts = legs("trousers", "leather", 0.9)
    top = prism([((0, 37, 0), 9.4, 6.4, 0.3), ((0, 41, 0.1), 8.8, 6.0, 0.3), ((0, 49, 0.5), 11.0, 7.0, 0.3), ((0, 55, 0), 11.2, 6.0, 0.35), ((0, 59, -0.5), 5.4, 4.4, 0.3)], "coat")
    facing(facing(top, coat_picture("coat_front", True), 1), coat_picture("coat_back", False), -1)
    bind(top, torso_weights)
    arms = limb((11, 54.6, 0), (14.4, 46.0, 1), (6.6, 43.6, 10.6), "coat", 2.9, "coat_dark") + limb((-11, 54.6, 0), (-13.0, 46.4, 10), (-4.6, 45.6, 20.6), "coat", 2.9, "coat_dark")
    bind(arms, "Chest")
    # The skirt: ten flat panels flaring to a torn hem, split front and back.
    rng = random.Random(3)
    panels = []
    n = 10
    for k in range(n):
        a, b = [2 * math.pi * (j + 0.0) / n + math.pi / 2 for j in (k, k + 1)]
        verts = []
        for r, y, z in ((9.6, 39.5, 0), (11.2, 28, -0.4), (13.8, 14, -1.2)):
            for t in (a, b):
                gap = 0.05 * (39.5 - y) / 25 * (1 if t == a else -1) if k in (0, n - 1, n // 2, n // 2 - 1) and abs(math.sin(t)) > 0.95 else 0
                verts.append(V(math.cos(t + gap * 3) * r, y + (rng.uniform(-1.5, 2.5) if y < 20 else 0), math.sin(t + gap * 3) * r * 0.72 + z))
        inner = [v * 0.96 + V(0, v.y * 0.04, 0) for v in verts]
        faces = [(0, 1, 3, 2), (2, 3, 5, 4), (6, 8, 9, 7), (8, 10, 11, 9), (4, 5, 11, 10), (0, 2, 8, 6), (2, 4, 10, 8), (1, 7, 9, 3), (3, 9, 11, 5)]
        panels.append(make("panel", verts + inner, faces, "coat"))

    def skirt_weights(p):
        w = smooth(36, 22, p.y)
        l, f = smooth(3, -3, p.x), smooth(-3, 3, p.z)
        return {"Hips": 1 - w, "TailFL": w * l * f, "TailFR": w * (1 - l) * f, "TailBL": w * l * (1 - f), "TailBR": w * (1 - l) * (1 - f)}
    bind(panels, skirt_weights)
    belt = [prism([((0, 37.4, 0), 10.0, 7.2, 0.3), ((0, 40.4, 0), 9.8, 7.0, 0.3)], "coat_dark"), box((0.6, 38.9, 7.2), (3.4, 3.4, 0.7), "brass"), box((0.6, 38.9, 7.45), (1.9, 1.9, 0.5), "coat_dark"),
            moved(box((4.4, 35.2, 7.5), (2.2, 7.5, 0.4), "coat_dark"), rot=rz(-12), about=(3.5, 39, 7))]
    bind(belt, "Hips")
    # Turned-up collar: four slabs leaning out round the face.
    collar = []
    for a, b, high in ((200, 262, 66.2), (278, 340, 66.2), (150, 200, 64.6), (340, 390, 64.6)):
        pts = []
        for t in (math.radians(a), math.radians(b)):
            x, z = math.cos(t), math.sin(t)
            for r, y in ((5.2, 56), (7.6, high)):
                pts += [(x * r, y, z * r * 0.95 - 0.4), (x * (r - 0.9), y, z * (r - 0.9) * 0.95 - 0.4)]
        collar.append(hull(pts, "coat_dark"))
    collar += [hull([(x * 9.0 + dx, 57.6 + dy, dz) for dx, dy in ((-3.2, 1.0), (3.4, -1.0)) for dz in (-1.9, 1.9)] + [(x * 9.0 + dx, 57.0 + dy, dz) for dx, dy in ((-3.2, 1.0), (3.4, -1.0)) for dz in (-1.9, 1.9)], "coat_dark") for x in (1,)]
    collar += [hull([(-9.0 + dx, 57.6 + dy, dz) for dx, dy in ((-3.4, -1.0), (3.2, 1.0)) for dz in (-1.9, 1.9)] + [(-9.0 + dx, 57.0 + dy, dz) for dx, dy in ((-3.4, -1.0), (3.2, 1.0)) for dz in (-1.9, 1.9)], "coat_dark")]
    bind(collar, "Chest")
    # Black under the brim, and the eyes.
    head = [prism([((0, 56.5, -0.2), 2.6, 2.6, 0.3), ((0, 59.2, 0.6), 2.8, 3.4, 0.3), ((0, 61.5, 0.4), 3.9, 4.3, 0.3), ((0, 68, 0), 4.2, 4.6, 0.3)], "black")]
    head += [hull([(x * 0.9, 63.0, 4.7), (x * 2.9, 63.6, 4.5), (x * 2.9, 64.7, 4.5), (x * 0.9, 64.1, 4.7), (x * 0.9, 63.0, 4.3), (x * 2.9, 64.7, 4.1)], "glow_eye") for x in (-1, 1)]
    head += [hull([(x * 2.2, 59.4, 3.6), (x * 0.2, 59.0, 4.5), (x * 2.2, 60.0, 3.6), (x * 0.2, 59.6, 4.5), (x * 1.2, 59.4, 3.2)], "skin") for x in (-1, 1)]
    # Fedora: eight-sided brim dipped front and back, creased crown.
    brim, faces = [], []
    n = 10
    for r, y in ((4.4, 67.4), (10.4, 67.0), (10.4, 67.6), (4.4, 68.2)):
        for k in range(n):
            t = 2 * math.pi * (k + 0.5) / n
            brim.append(V(math.cos(t) * r, y + (1.3 * math.cos(t) ** 2 - 1.5 * max(0, math.sin(t)) if r > 6 else 0), math.sin(t) * r * 1.12))
    faces = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(3) for k in range(n)]
    hat = [make("brim", brim, faces, "hat")]
    hat.append(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((5.3, 67.4, -3.2), (5.3, 67.4, 3.2), (2.8, 67.4, 6.0), (2.8, 67.4, -6.0), (4.4, 73.6, -3.6), (3.4, 73.0, 2.6), (1.5, 72.0, 4.8), (2.4, 73.4, -5.0))], "hat"))
    cut(hat[-1], hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((1.7, 75, 7), (1.7, 75, -4.4), (0.2, 71.6, 6), (0.2, 72.2, -3.4))], "coat_dark"))
    hat.append(prism([((0, 67.6, 0), 5.55, 6.2, 0.45), ((0, 69.4, 0), 5.35, 6.0, 0.45)], "leather"))
    for h in hat:
        moved(h, rot=rx(9), about=(0, 67, 0))
    bind([*head, *hat], "Head")
    # The double barrel, held at the hip.
    grip, fore = V(5.4, 44.2, 12), V(-1.2, 47.2, 24)
    along = (fore - grip).normalized()
    side, over = frame(along)
    gun = [cyl(grip + along * 1 + side * s * 0.95 + over * 0.6, fore + along * 17 + side * s * 0.95 + over * 0.6, 0.95, "gunmetal", 10) for s in (-1, 1)]
    gun += [box(grip + along * 0.2, (3.6, 3.4, 6.5), "gunmetal", rot=V(0, 0, 1).rotation_difference(along).to_matrix()), prism([(grip + along * 6 - over * 0.7, 2.0, 1.1, 0.3), (fore + along * 3 - over * 0.7, 1.7, 0.9, 0.3)], "wood", up=over)]
    gun += [prism([(grip - along * 2.5, 1.1, 1.3, 0.3), (grip - along * 7 - over * 1.6, 1.2, 1.7, 0.3), (grip - along * 14 - over * 3.6, 1.3, 2.8, 0.3)], "wood", up=over)]
    hands = Hand(grip - along * 3.5 - over * 0.6, -along, side, -over, (1.1, 1.3), (6.6, 43.6, 10.0), (14.4, 46, 1), scale=1.25).build("zombie right", 0, None)
    hands += Hand(fore - over * 0.6, -along, -over, side, (1.4, 1.7), (-4.4, 45.6, 21), (-13, 46, 10), sweep=(150, 155, 155, 150), start=42, thumb=(-60, -128), scale=1.25).build("zombie left", 0, None)
    bind([*gun, *hands], "Chest")
    assemble("Zombie", [top, *parts, *arms, *panels, *belt, *collar, *head, *hat, *gun, *hands])


# ---- hunters ----

def headgear(kind, mat):
    if kind == "helmet":
        parts = [prism([((0, 66.4, -0.3), 6.0, 6.6, 0.35), ((0, 69.4, -0.3), 5.7, 6.2, 0.38), ((0, 72.2, -0.5), 4.0, 4.4, 0.4), ((0, 73.3, -0.6), 1.8, 2.0, 0.4)], "helmet"),
                 prism([((0, 65.7, -0.2), 6.7, 7.5, 0.35), ((0, 66.8, -0.2), 6.1, 6.7, 0.35)], "helmet"), prism([((0, 67.4, -0.3), 6.1, 6.65, 0.36), ((0, 68.5, -0.3), 5.95, 6.5, 0.37)], "webbing")]
        return parts + [box((x * 2.1, 68.6, 6.2), (3.5, 2.6, 1.4), "leather") for x in (-1, 1)] + [box((x * 2.1, 68.6, 6.9), (2.6, 1.7, 0.3), "glass") for x in (-1, 1)]
    if kind == "cap":
        return [prism([((0, 66.8, -0.2), 5.0, 5.4, 0.35), ((0, 69.6, -0.3), 4.9, 5.2, 0.35), ((0, 71.6, -0.5), 3.2, 3.6, 0.4)], mat), box((0, 68.8, 5.05), (3.0, 2.2, 0.5), "yellow"),
                hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((4.3, 67.2, 4.0), (3.6, 66.4, 9.0), (4.3, 67.9, 4.0), (3.6, 66.9, 9.0))], mat)]
    if kind == "beanie":
        return [prism([((0, 66.0, -0.2), 5.2, 5.6, 0.35), ((0, 68.3, -0.2), 5.2, 5.6, 0.35)], "coat_dark"), prism([((0, 68.0, -0.2), 4.8, 5.2, 0.35), ((0, 71.0, -0.6), 4.2, 4.6, 0.38), ((0, 73.0, -1.0), 1.8, 2.2, 0.4)], "jacket_navy")]
    brim, n = [], 8
    for r, y in ((4.4, 67.2), (8.6, 66.0), (8.6, 66.6), (4.4, 67.9)):
        brim += [V(math.cos(t) * r, y + 0.9 * math.cos(2 * t) * (r > 6), math.sin(t) * r) for t in [2 * math.pi * (k + 0.5) / n for k in range(n)]]
    return [make("brim", brim, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(3) for k in range(n)], mat),
            prism([((0, 67.2, -0.2), 4.9, 5.3, 0.35), ((0, 71.4, -0.4), 4.0, 4.4, 0.38)], mat), prism([((0, 67.5, -0.2), 5.1, 5.5, 0.35), ((0, 68.7, -0.2), 5.0, 5.4, 0.35)], "webbing")]


def rifle_parts():
    """The hunters' semi-automatic rifle, from the shoulder to the muzzle at (-1, 52.5, 42)."""
    a, b = V(6.9, 53.2, -3.0), V(-1, 52.5, 42)
    along = (b - a).normalized()
    side, up = frame(along)
    at = Matrix((side, up, along)).transposed()
    p = lambda z, y=0.0, x=0.0: a + along * z + up * y + side * x

    def bit(obj):
        return moved(moved(obj, rot=at), by=a)
    parts = [plate([(-0.5, 1.2), (12, 1.0), (12, -1.4), (8, -1.5), (-0.5, -4.4)], -0.95, 0.95, "wood"), plate([(11.5, 1.2), (22.5, 1.2), (22.5, -1.4), (11.5, -1.6)], -1.05, 1.05, "gunmetal"),
             plate([(11.2, -1.2), (13.4, -1.4), (11.6, -5.6), (8.8, -5.4)], -0.85, 0.85, "wood"), plate([(15.4, -1.3), (18.6, -1.3), (19.4, -6.0), (16.4, -6.6)], -0.7, 0.7, "darksteel"),
             plate([(22.4, 0.9), (34, 0.6), (34, -1.2), (22.4, -1.7)], -1.1, 1.1, "wood"), cyl((0, 0.2, 21), (0, 0.2, 45), 0.6, "gunmetal", 6), cyl((0, 0.2, 42.4), (0, 0.2, 45.4), 0.95, "darksteel", 6), cyl((0, 0.2, 45.2), (0, 0.2, 45.9), 0.75, "glow_muzzle", 6),
             cyl((0, 2.6, 10), (0, 2.6, 23), 0.95, "gunmetal", 12), cyl((0, 2.6, 20.6), (0, 2.6, 23.4), 1.35, "gunmetal", 12), box((0, 1.6, 13.4), (0.9, 1.4, 1.2), "darksteel"), box((0, 1.6, 19), (0.9, 1.4, 1.2), "darksteel"),
             plate([(40, 0.6), (40.8, 2.3), (41.6, 0.6)], -0.16, 0.16, "gunmetal")]
    return [bit(o) for o in parts], p, along, side, up


def hunter(name, jacket, skin, hair, gear, beard=False, pack=True, mood=True):
    parts = legs("trousers", "leather", 1.0)
    gun, p, along, side, up = rifle_parts()
    grip, fore = p(10.6, -3.4), p(27, -0.5)
    rw, lw = grip - along * 2.8 + side * 2.2 - up * 1.2, fore - along * 2.0 - up * 3.6 - side * 1.0
    coat = prism([((0, 33.4, 0), 9.6, 6.4, 0.3), ((0, 38.4, 0), 8.9, 5.8, 0.3), ((0, 46.5, 0.4), 10.4, 6.8, 0.3), ((0, 54, 0), 10.8, 5.8, 0.35), ((0, 58.6, -0.4), 5.0, 4.2, 0.3)], jacket)
    facing(facing(coat, jacket_picture(name + "_front", jacket, True), 1), jacket_picture(name + "_back", jacket, False), -1)
    bind(coat, torso_weights)
    arms = limb((10.4, 54.2, 0), (14.8, 46.2, 1.5), rw, jacket, 2.75, "webbing") + limb((-10.4, 54.2, 0), (-11.4, 45.6, 12), lw, jacket, 2.75, "webbing")
    bind(arms, "Chest")
    kit = [prism([((0, 36.8, 0), 9.7, 6.7, 0.3), ((0, 39.6, 0), 9.6, 6.6, 0.3)], "webbing"), box((0, 38.2, 6.9), (3.0, 2.6, 0.6), "steel")]
    for x, z, a in ((-5.6, 6.6, -14), (5.6, 6.6, 14), (-9.4, 1.6, -80), (9.4, 1.6, 80)):
        kit += [box((x, 37.4, z), (3.8, 5.0, 2.6), "webbing", rot=ry(a)), box((x, 39.4, z), (4.1, 1.6, 3.0), "leather", rot=ry(a))]
    bind(kit, "Hips")
    chest = []
    if pack:
        chest += [box((0, 47.6, -9.6), (12.5, 13, 6), "canvas", taper=(0.9, 0.85)), box((0, 45, -13.1), (8.5, 6.5, 1.8), "canvas"), box((0, 48.8, -13.2), (9, 1.6, 2.0), "leather"), cyl((-8.6, 56, -9.2), (8.6, 56, -9.2), 2.4, "olive", 10)]
        chest += [box((x * 5.0, 56, -9.2), (1.0, 5.2, 5.2), "leather") for x in (-1, 1)]
    else:
        chest += [box((0, 49, -7.6), (9, 9, 3), "olive"), box((3, 57, -7.8), (0.5, 9, 0.5), "darksteel")]  # a field radio
    scarf = "red" if gear == "cap" else "canvas" if gear == "boonie" else None
    if scarf:
        chest += [prism([((0, 57.2, -0.2), 5.0, 4.8, 0.3), ((0, 60.0, 0.1), 4.0, 4.2, 0.3)], scarf), hull([(-1.8, 58.6, 4.2), (1.8, 58.6, 4.2), (0, 53.6, 6.6), (0, 57, 5.8)], scarf)]
    else:
        chest += [prism([((0, 57.0, -0.4), 5.4, 5.0, 0.3), ((0, 60.0, -0.8), 4.6, 4.6, 0.3)], jacket)]
    bind(chest, "Chest")
    head = [prism([((0, 56.5, -0.6), 2.6, 2.6, 0.3), ((0, 60, -0.4), 2.6, 2.6, 0.3)], skin)]
    skull = prism([((0, 58.2, 1.2), 2.5, 2.9, 0.3), ((0, 60.4, 0.9), 3.7, 4.0, 0.3), ((0, 64.2, 0.4), 4.3, 4.6, 0.28), ((0, 67.4, 0.1), 4.4, 4.7, 0.28), ((0, 70.4, -0.3), 3.2, 3.6, 0.35)], skin)
    paint(skull, hair, lambda c: c.z < -0.6 and c.y > 60.5 or abs(c.x) > 3.4 and c.y > 65)
    head.append(facing(skull, face_picture(name + "_face", skin, hair, beard, mood), 1))
    head += [hull([(-0.7, 65.0, 4.6), (0.7, 65.0, 4.6), (-1.25, 62.4, 4.6), (1.25, 62.4, 4.6), (0, 62.5, 6.4), (0, 65.0, 5.1)], skin)] + [box((x * 4.45, 63.6, -0.2), (0.7, 2.4, 1.6), skin) for x in (-1, 1)]
    if beard:
        head.append(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((3.6, 61.0, 2.8), (2.6, 60.2, 5.4), (2.2, 57.4, 4.8), (2.8, 57.8, 1.8))], hair))
    bind(head, "Head")
    hat = headgear(gear, jacket)
    bind(hat, "Head")
    flesh = dict(rotten=False, skin=skin, detail=False)
    hands = Hand(grip, -up, -along + side * 0.4, side, (1.1, 0.95), rw, (14.8, 46, 1), sweep=(235, 245, 245, 235), start=60, scale=1.15, index=[grip + side * 1.2 + up * 1.5 + along * 0.3, grip + side * 1.2 + up * 1.7 + along * 1.8, grip + side * 0.6 + up * 1.5 + along * 2.9]).build(name + " right", 0, None, **flesh)
    hands += Hand(fore, -along, -up, side, (1.4, 1.35), lw, (-11.4, 46, 12), sweep=(150, 155, 155, 150), start=42, thumb=(-60, -128), scale=1.15).build(name + " left", 0, None, **flesh)
    bind([*gun, *hands], "Chest")
    assemble(name, [coat, *parts, *arms, *kit, *chest, *head, *hat, *hands, *gun])


# ---- dummy and gibs ----

def dummy():
    sack = fuse([tube([(0, 26, 0), (0, 32, 0), (0, 46, 0), (0, 58, 0), (0, 62, 0)], [(8, 6), (10.5, 8), (10, 7.5), (12, 8), (6, 5)], "canvas", 16, up=(0, 0, 1)), ball((0, 71, 0), (6.4, 7.4, 6.4), "canvas"),
                 tube([(-22, 54, 0), (-12, 55, 0), (12, 55, 0), (22, 54, 0)], [3.2, 4.2, 4.2, 3.2], "canvas", 10)], "sack", 0.7, 1400, 2, "canvas", displace=0.9)
    parts = [sack, box((0, 14, 0), (4, 28, 4), "wood", edge=0.4), box((0, 1.5, 0), (34, 3, 6), "wood", edge=0.4), box((0, 1.5, 0), (6, 3, 34), "wood", edge=0.4)]
    parts += [box((0, 9, z), (3, 18, 3), "wood", rot=rx(40 * (1 if z < 0 else -1)), edge=0.3) for z in (-7, 7)]
    parts += [tube([(0, y, 0), (0, y + 1.6, 0)], [(r, r * 0.76)] * 2, "leather", 16, up=(0, 0, 1)) for y, r in ((28, 9.6), (62, 6.4))]
    for r, mat in ((6.8, "red"), (4.6, "canvas"), (2.4, "red")):
        parts.append(cyl((0, 47, 7.4 + (6.8 - r) * 0.12), (0, 47, 8.1 + (6.8 - r) * 0.12), r, mat, 20))
    parts += [moved(box((x, 72.5, 6.2), (3.2, 0.8, 0.8), "black"), rot=rz(a), about=(x, 72.5, 6.2)) for x in (-2.6, 2.6) for a in (45, -45)]
    parts += [box((0, 67.6, 6.0), (4.6, 0.8, 0.8), "black")]
    body = join(parts, "Dummy")
    bake([body], os.path.join(MODELS, "Dummy"), 256, 0.3, 6)
    preview("Dummy", [body], ((-0.5, 0.15, 1), (1, 0.2, 0.25)))
    export([body], "Dummy")
    save_blend("Dummy")


def gibs():
    rng = random.Random(9)

    def meat(name, size, bones=1):
        lumps = [ball((rng.uniform(-1, 1) * size * 0.5, rng.uniform(-1, 1) * size * 0.4, rng.uniform(-1, 1) * size * 0.5), size * rng.uniform(0.45, 0.75), "wound", 10, 8) for _ in range(4)]
        body = fuse(lumps, name, size * 0.12, 160, 1, "wound", displace=size * 0.18)
        extras = []
        for _ in range(bones):
            d = V(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)).normalized()
            extras += [cyl(d * size * 0.2, d * size * 1.25, size * 0.14, "bone", 7), ball(d * size * 1.25, size * 0.2, "bone", 7, 5)]
        return join([body, *extras], name)
    pieces = {f"Meat{i}": meat(f"Meat{i}", s, b) for i, (s, b) in enumerate(((3.0, 0), (4.2, 1), (5.2, 2), (2.2, 0)))}
    ribs = [fuse([ball((0, 0, 0), (3.6, 5.4, 2.6), "wound")], "torso", 0.6, 120, 1, "wound", displace=0.9)]
    for k in range(4):
        for x in (-1, 1):
            y = 3.6 - k * 2.3
            ribs.append(tube([(0, y, -2.4), (x * 4.4, y - 0.4, -1.0), (x * 4.6, y - 1.0, 2.4), (x * 1.8, y - 1.6, 4.0)], [0.55, 0.6, 0.55, 0.35], "bone", 6))
    pieces["Ribs"] = join(ribs, "Ribs")
    boot = [tube([(0, 6, -0.7), (0, 2.9, -0.6), (0, 1.9, 0.2)], [(3.0, 3.3), (3.0, 3.4), (3.0, 4.0)], "leather", 10, up=(0, 0, 1)), tube([(0, 2.6, -2.8), (0, 2.5, 0.5), (0, 1.9, 4), (0, 1.55, 6.8)], [(2.3, 2.2), (2.7, 2.4), (2.9, 1.8), (2.1, 1.3)], "leather", 10)]
    boot = [fuse(boot, "boot", 0.45, 220, 2, "leather"), box((0, 0.35, 1.6), (5.4, 0.75, 11), "rubber", edge=0.25), tube([(0, 5.6, -0.7), (0, 9.5, -0.8)], [2.7, 2.3], "trousers", 9), ball((0, 9.6, -0.8), (2.0, 0.8, 2.0), "wound", 8, 5), cyl((0, 9, -0.8), (0, 11.4, -0.6), 0.7, "bone", 7)]
    pieces["Boot"] = moved(join(boot, "Boot"), by=(0, -5, 0))
    glove = Hand((0, 0, 0), (1, 0, 0), (0, -0.4, -1), (0, 1, 0), (1.4, 1.4), (0, -1, -4), (0, -1, -9), sweep=(120, 130, 125, 115), start=40).build("gib hand", 420, None, rotten=False, skin="human_a", detail=False)
    glove += [cyl((0, -1.0, -4.8), (0, -1.0, -9.5), 1.7, "jacket_olive", 9), ball((0, -1.0, -9.6), (1.4, 1.4, 0.7), "wound", 8, 5), cyl((0, -1, -9), (0, -1, -11.4), 0.5, "bone", 7)]
    pieces["Arm"] = moved(join(glove, "Arm"), by=(0, 0, 5))
    objs = list(pieces.values())
    bake(objs, os.path.join(MODELS, "Gibs"), 256, 0.15, 2)
    for i, o in enumerate(objs):
        o.location.x = i * 14
    preview("Gibs", objs, ((0, 0.5, -1),))
    for o in objs:
        o.location.x = 0
    export(objs, "Gibs")
    save_blend("Gibs")


ALL = {
    "zombie": zombie,
    "hunter_a": lambda: hunter("HunterA", "jacket_olive", "human_a", "hair_dark", "cap", beard=True),
    "hunter_b": lambda: hunter("HunterB", "jacket_tan", "human_b", "hair_dark", "helmet", pack=False),
    "hunter_c": lambda: hunter("HunterC", "jacket_navy", "human_c", "hair_dark", "beanie", pack=True, mood=False),
    "hunter_d": lambda: hunter("HunterD", "jacket_grey", "human_a", "hair_blond", "boonie", beard=False),
    "dummy": dummy, "gibs": gibs,
}
