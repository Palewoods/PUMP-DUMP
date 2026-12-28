"""The zombie (seen in third person), the hunters, the practice dummy and the bits people come apart into.

The hunters are the freight firm's collectors: a butcher, a soldier, a docker and a fisherman, each built
to be told apart by outline alone.

Characters stand on the origin facing forwards, 72 tall, already holding their gun. The game animates
them by turning the bones.
"""
from glyphs import lines, text
from lib import *
from remains import blob, bone, limp_hand
from weapons import circle
from weather import fbm, stamp
from hands import pose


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


class Shape:
    """One person's build. Everybody is modelled upright, 72 tall and square to the front, then bent into this:
    long or short legs, wide or narrow, back stooped, shoulders turned side-on to the gun, head put where `aim`
    says. The skeleton goes through the same bend, so the game can pose them all alike."""

    def __init__(self, legs=1.0, torso=1.0, hips=1.0, wide=1.0, lean=0.0, turn=0.0, head=1.0, nod=0.0, tilt=0.0):
        self.legs, self.tall, self.hips, self.wide, self.lean, self.turn, self.big = legs, torso, hips, wide, lean, turn, head
        self.face = rx(nod) @ rz(-tilt)
        self.spine, at = [], V(0, 40 * legs, -0.09 * lean)
        for k in range(81):
            y = 40 + k * 0.4
            self.spine.append(at.copy())
            at += rx(lean * smooth(40, 57, y)) @ V(0, 0.4 * torso, 0)
        self.neck = self.torso(V(0, 60, 0)) + V(0, 0, 0.06 * lean)

    def torso(self, p):
        p = V(*p)
        if p.y <= 40:
            back = -0.09 * self.lean * smooth(22, 40, p.y)
            return V(p.x * self.hips, p.y * self.legs, p.z + back)
        k = min(p.y - 40, 31.9) / 0.4
        a, b = self.spine[int(k)], self.spine[int(k) + 1]
        return a.lerp(b, k - int(k)) + rx(self.lean * smooth(40, 57, p.y)) @ ry(self.turn * smooth(40, 52, p.y)) @ V(p.x * lerp(self.hips, self.wide, smooth(40, 50, p.y)), 0, p.z)

    def head(self, p):
        p = V(*p)
        there = self.neck + self.face @ ((p - V(0, 60, 0)) * self.big)
        w = smooth(55, 60, p.y)
        return there if w >= 1 else self.torso(p).lerp(there, w)

    def scruff(self, p):
        """Collars and scarves: on the shoulders at the bottom, going with the neck at the top."""
        return self.torso(p).lerp(self.neck + self.face @ ((V(*p) - V(0, 60, 0)) * self.big), 0.8 * smooth(55, 61, V(*p).y))

    def sight(self, eye):
        """Put the right eye there."""
        self.neck = V(*eye) - self.face @ (V(1.9, 5.0, 4.4) * self.big)

    def bend(self, obj):
        put = self.head if len(obj.vertex_groups) == 1 and obj.vertex_groups[0].name == "Head" else self.scruff if obj.get("neckwear") else self.torso
        for v in obj.data.vertices:
            c = obj.location + v.co
            v.co = B(put(V(-c.x, c.z, -c.y))) - obj.location


def neckwear(objs):
    for o in objs:
        o["neckwear"] = True
    return objs


def fixed(objs):
    """Already where it belongs: arms, hands and guns are built round the bent body."""
    for o in objs:
        o["fixed"] = True
    return objs


def stance(crouch=1.0, spread=0.0):
    """How they stand: left foot forward, knees bent, weight low. `spread`: degrees more between the feet.
    Actor.Stand in the game is the same pose. Returns the bones' turns and how far the hips drop."""
    c = crouch
    turns = {"Hips": (3 * c, 10, 0), "Spine": (2 * c, -6, 0), "Chest": (0, -4, 0), "Head": (-3 * c, 0, 0), "ThighL": (-37 * c, 0, -6 - spread), "ShinL": (38 * c, 0, 0), "FootL": (-4 * c, 0, 6 + spread),
             "ThighR": (10 * c, 0, 9 + spread), "ShinR": (28 * c, 0, 0), "FootR": (-24 * c, 0, -6 - spread), "TailBL": (6, 0, 0), "TailBR": (12, 0, 0), "TailFL": (-33 * c, 0, 0), "TailFR": (-4, 0, 0)}
    return turns, (0, -3.2 * c * c, 0)


def skeleton(name, shape):
    arm = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(obj)
    activate(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, (parent, head, tail) in BONES.items():
        b = arm.edit_bones.new(bone)
        put = shape.head if bone in ("Neck", "Head") else shape.torso
        b.head, b.tail = B(put(head)), B(put(tail))
        if parent:
            b.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def portrait(name, objs, at):
    """The face, close to."""
    preview(name + "Face", objs, ((-0.35, 0.02, 1, 0.24), (0.75, 0.05, 0.75, 0.24)), 640, target=at)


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


def assemble(name, parts, shape, decals=(), stand=(1.0, 0.0), real=False):
    """Bend the bound parts to `shape`, join, bake, attach to a skeleton and export."""
    for o in parts:
        if not o.get("fixed"):
            shape.bend(o)
    rig = skeleton("Rig", shape)
    body = join(parts, "Body")
    bake([body], os.path.join(MODELS, name), 2048 if real else 1024, 0.25, 4, list(decals), real=real)
    body.parent = rig
    body.modifiers.new("rig", "ARMATURE").object = rig
    pose(rig, *stance(*stand))
    preview(name, [body], ((-0.5, 0.15, 1), (1, 0.2, 0.25), (0.4, 0.2, -1)), 640, pad=0.86)
    portrait(name, [body], shape.head((0, 63.5, 2)) + V(0, -2.6, 1))
    pose(rig, {})
    export([body], name, rig)
    save_blend(name)


# ---- cloth, and what's inside it ----

def around(row, a, puff=0.0, square=0.82):
    """A point on a body at height row[0], `a` radians round from the front. `row`: (y, half width, front, back[, how
    far forward it leans])."""
    y, w, f, b, *lean = row
    s, c = math.sin(a), math.cos(a)
    box_ = lambda v: math.copysign(abs(v) ** square, v)
    return V(box_(s) * (w + puff), y, box_(c) * ((f if c > 0 else b) + puff) + (lean[0] if lean else 0))


def smoothed(keys, step):
    """`around` rows, evenly spaced; the lean may be left out."""
    return curve([(*k, 0)[:5] for k in keys], step)


def trunk(keys, mat, sides=16, step=1.8, folds=0.0, seed=0, square=0.82):
    """A closed body part, smooth all the way up."""
    rows = smoothed(keys, step)
    ripple = lambda y, a: folds * math.sin(y * 1.3 + 2.2 * math.sin(a * 2 + seed)) * (0.6 + 0.4 * math.sin(a * 3 + seed))
    return panel(loft([[around(r, math.tau * k / sides, ripple(r[0], math.tau * k / sides), square) for k in range(sides)] for r in rows], mat, 0), 60)


def shell(keys, gap, mat, thick=0.6, columns=22, step=1.8, puff=None):
    """Cloth wrapped round a body but open down the front. `gap(y)`: radians each side of the middle."""
    rows = smoothed(keys, step)
    verts, n = [], columns
    for r in rows:
        g = gap(r[0])
        for k in range(n):
            a = lerp(g, math.tau - g, k / (n - 1))
            verts.append(around(r, a, puff(r[0], a) if puff else 0))
    faces = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)]
    return thicken(make("shell", verts, faces, mat), thick)


def sleeve(points, radii, mat, sides=14, folds=0.6, seed=0, step=0.09):
    """An arm or leg of cloth: pulled tight over the outside of each bend, and on the inside a few big sharp folds
    that fan out from it. `radii`: one per point."""
    pts = [V(*p) for p in points]
    rows = curve([(i, *p, r) for i, (p, r) in enumerate(zip(pts, radii))], step)
    along = [0]
    for a, b in zip(rows, rows[1:]):
        along.append(along[-1] + (V(*b[1:4]) - V(*a[1:4])).length)
    bends = []
    for i in range(1, len(pts) - 1):
        angle = (pts[i] - pts[i - 1]).angle(pts[i + 1] - pts[i])
        if angle > 0.2:
            inside = (pts[i - 1] - pts[i]).normalized() + (pts[i + 1] - pts[i]).normalized()
            bends.append((along[min(range(len(rows)), key=lambda k: abs(rows[k][0] - i))], inside.normalized(), min(1, angle / 0.9)))
    rings = []
    for k, (t, x, y, z, r) in enumerate(rows):
        ahead = V(*rows[min(k + 1, len(rows) - 1)][1:4]) - V(*rows[max(k - 1, 0)][1:4])
        right, above = frame(ahead, (0.3, 0.2, 1))
        ring_ = []
        for j in range(sides):
            a = math.tau * j / sides
            out = right * math.cos(a) + above * math.sin(a)
            crease = 0.1 * math.sin(2 * a + along[k] * 0.35 + seed)
            for at, inside, much in bends:
                face = out.dot(inside)
                u = along[k] - at
                ridge = 1 - 2 * abs(math.sin(u * 1.05 + 0.9 * math.sin(a + seed))) ** 0.75
                crease += folds * much * (max(0, 0.35 + 0.65 * face) * math.exp(-(u / 4.2) ** 2) * ridge + 0.5 * max(0, -face) ** 2 * math.exp(-(u / 1.5) ** 2))
            ring_.append(V(x, y, z) + out * (r + crease))
        rings.append(ring_)
    return panel(loft(rings, mat, 0), 48)


def collar(base, profile, mat, gap=0.6, wave=0.25, seed=0, torn=0.0, thick=0.4, n=25):
    """A collar cut from cloth: `base` is the row round the neck it's sewn to, `profile` its section as (up, out)
    from there, over the top and down again if it folds. No two bits of its edge are level."""
    y, w, f, b, z = base
    verts = []
    for k in range(n):
        a = lerp(gap, math.tau - gap, k / (n - 1))
        tip = max(0, 1 - min(k, n - 1 - k) / 4)  # the points at the front
        for i, (up, out) in enumerate(profile):
            t = i / (len(profile) - 1)
            up = up * (1 + 0.1 * wave * math.sin(a * 2 + seed)) + wave * t * math.sin(a * 3 + seed * 2) - (torn * t if k % 6 == 2 else 0) - 0.25 * torn * t * (k % 3)
            verts.append(around((y + up, w, f, b, z), a, out + 0.35 * wave * t * math.sin(a * 5 + seed) + 0.5 * tip * t))
    m = len(profile)
    return thicken(make("collar", verts, [(k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i) for k in range(n - 1) for i in range(m - 1)], mat), thick)


POPPED = ((0, 0), (2.0, 0.15), (4.0, 0.7), (5.4, 1.7), (5.7, 2.5))
FOLDED = ((0, 0), (1.5, 0.1), (2.7, 0.5), (2.9, 1.2), (2.0, 2.0), (0.4, 2.9), (-1.0, 3.5))


def on(rows, y, a, lift=0.0):
    """A point on a body's skin."""
    row = min(rows, key=lambda q: abs(q[0] - y))
    return around((y, *row[1:]), a, lift)


def belt(rows, y0, y1, lift, mat="leather"):
    grow = lambda y, k: (y, *(q + k for q in min(rows, key=lambda q: abs(q[0] - y))[1:4]))
    return panel(trunk((grow(y0, lift * 0.6), grow(y0 + 0.2, lift), grow(y1 - 0.2, lift), grow(y1, lift * 0.6)), mat, 22, 0.7), 40)


def strap(rows, points, mat="leather", wide=0.9, lift=0.35):
    """A flat strap lying on a body, through (height, angle) points."""
    pts = [on(rows, y, a, lift) for y, a in points]
    pts = [V(*q[1:]) for q in curve([(i, *q) for i, q in enumerate(pts)], 0.34)]
    return panel(tube(pts, [(wide, 0.26)] * len(pts), mat, up=(0, 0, 1), exact=6), 60)


def flat(points, x0, x1, mat, edge=0.15):
    return chamfer(plate(rounded(points, 2), x0, x1, mat), edge, 1)


def boot(c, mat="boot", tall=10.4):
    """One boot at x = c, toe forwards: heel, instep, a bulled toecap, laces and a thick welted sole."""
    ring_ = lambda z, w, top, low=0.9: [(c + math.cos(t) * w, max(low, lerp(low, top, 0.5) + math.sin(t) * (top - low) * 0.5 * (1 if math.sin(t) > 0 else 1.4)), z) for t in (math.tau * (k + 0.5) / 12 for k in range(12))]
    foot = panel(loft([ring_(*r) for r in curve(((-4.2, 2.0, 4.6), (-3.4, 2.7, 6), (0, 2.8, 6.2), (2.4, 2.9, 4.9), (5, 3.3, 4.1), (7.4, 2.9, 3.6), (8.6, 1.5, 2.4)), 1.3)], mat, 0), 60)
    sole = loft([[(c + x * k, y, z) for x, z in ((-2.4, -4.6), (2.4, -4.6), (2.9, -2), (2.7, 0.8), (3.5, 4.6), (2.9, 7.8), (1.2, 9.2), (-1.2, 9.2), (-2.9, 7.8), (-3.5, 4.6), (-2.7, 0.8), (-2.9, -2))] for y, k in ((0, 1), (1.1, 1.03), (1.25, 0.96))], "rubber", 0)
    shaft = trunk(((4.2, 2.9, 3.0, 3.4, -0.6), (6.5, 2.7, 2.8, 3.0, -0.6), (10.4, 3.0, 3.1, 3.4, -0.7), *(((tall, 3.5, 3.6, 3.7, -0.5),) if tall > 11 else ())), mat, 14, 1.2)
    moved(shaft, by=(c, 0, 0))
    rim = trunk(((tall - 0.5, *((3.75, 3.85, 3.95, -0.5) if tall > 11 else (3.25, 3.35, 3.65, -0.7))), (tall + 0.5, *((3.75, 3.85, 3.95, -0.5) if tall > 11 else (3.25, 3.35, 3.65, -0.7)))), mat, 12, 1)
    moved(rim, by=(c, 0, 0))
    laces = [box((c, 5.2 + k * 1.35, 2.9 - k * 0.1 if k else 3.0), (2.6, 0.4, 0.5), "canvas", rot=rz(14 * (-1) ** k), edge=0) for k in range(4 if tall < 11 else 0)]
    return [shaft, rim], [foot, sole], laces


def legs(mat, boots="boot", wide=1.0, folds=0.6, hem="loose"):
    """Trousers and boots. `hem`: loose over the boot, rolled up in a thick cuff, tucked in under wrapped puttees,
    or gone into tall rubber boots."""
    hips = trunk(((30.5, 3.6 * wide, 3.6, 3.8), (33, 7.2 * wide, 4.8, 5.4), (36.5, 8.0 * wide, 5.2, 5.6), (40.5, 7.4 * wide, 4.8, 5.0)), mat, 16, 2)
    parts = [bind(hips, "Hips")]
    for side, x in (("L", -1), ("R", 1)):
        c = 4.7 * x
        # Full in the thigh, a knee that pokes forward, a calf behind.
        low = {"loose": [(8.6, -0.7, 2.95), (6.6, -0.6, 3.55)], "roll": [(10.5, -0.7, 2.8), (9.6, -0.7, 2.8)], "tuck": [(16.2, 0.0, 3.6), (14.2, -0.5, 2.9)], "tall": [(14, -0.5, 3.1), (12, -0.5, 3.0)]}[hem]
        rows = [(36, 0, 4.4 * wide), (29, 0.5, 4.1 * wide), (23, 0.9, 3.3 * wide), (19.6, 1.5, 3.15 * wide), (16.6, 0.4, 2.75 * wide), *(q for q in ((13, -0.7, 3.15 * wide),) if low[0][0] < 12), *low]
        leg = sleeve([(c * lerp(0.98, 1.04, (36 - y) / 28), y, z) for y, z, _ in rows], [q for *_, q in rows], mat, 14, folds * 0.5, x)
        for v in leg.data.vertices:  # the knee's own folds, since the leg is modelled straight
            y, z = v.co.z, -v.co.y
            near = math.exp(-((y - 18.6) / 3.6) ** 2)
            v.co.y += folds * near * (0.55 if z < 0.4 else 0.15) * (1 - 2 * abs(math.sin((y + 0.7 * (-v.co.x - c)) * 1.0)) ** 0.75)
            if hem == "loose":  # it breaks over the boot
                v.co.y -= 0.4 * math.exp(-((y - 8.5) / 2) ** 2) * (1 if z > 0 else 0.3) * math.sin(y * 2.2)
        bind(leg, leg_weights)
        shaft, foot, laces = boot(4.9 * x, boots, 15.5 if hem == "tall" else 10.4)
        extra = []
        if hem == "roll":
            extra = [panel(lathe((c * 1.04, 8.9, -0.7), (c * 1.04, 11.6, -0.7), [(0.3, 2.5), (0, 3.3), (0.2, 3.7), (2.4, 3.75), (2.7, 3.4), (2.5, 2.5)], mat, caps=False, exact=14), 50)]
        elif hem == "tuck":  # strips of blanket wound up the shin
            extra = [panel(lathe((c * 1.04, 9.3 + k * 1.35, -0.7), (c * 1.04, 11.0 + k * 1.35, -0.6), [(0, 3.1), (0.12, 3.75 - 0.07 * k), (1.5, 3.85 - 0.07 * k), (1.7, 3.0)], "canvas", caps=False, exact=16), 45) for k in range(4)]
            for k, o in enumerate(extra):
                moved(o, rot=rz(5 * x), about=(c * 1.04, 10.1 + k * 1.35, -0.7))
        bind([*shaft, *laces, *extra], "Shin" + side)
        bind(foot, "Foot" + side)
        parts += [leg, *shaft, *foot, *laces, *extra]
    return parts


def reach(shoulder, wrist, upper, lower, pole):
    """Where the elbow goes, hanging towards `pole`."""
    s, w = V(*shoulder), V(*wrist)
    d = w - s
    long = min(d.length, (upper + lower) * 0.985)
    a = (upper ** 2 - lower ** 2 + long ** 2) / (2 * long)
    n = d.normalized()
    side = V(*pole) - n * V(*pole).dot(n)
    return s + n * a + side.normalized() * math.sqrt(max(0.1, upper ** 2 - a * a))


def limb(shoulder, elbow, wrist, mat, thick, cuff=None, seed=0, bare=None, folds=0.6, ripped=False):
    """An arm: a shoulder that slopes out of the body, upper arm narrowing to a pointed elbow, full forearm, thin
    wrist. `bare`: skin from the elbow on, sleeve rolled up, or `ripped` off with a starved arm hanging out of it."""
    s, e, w = V(*shoulder), V(*elbow), V(*wrist)
    out = V(1 if s.x > 0 else -1, 0, 0)
    point = e - ((s - e).normalized() + (w - e).normalized()).normalized() * thick * 0.16
    pts = [s - out * 4.6 + V(0, 0.9, 0), s - out * 1.2 + V(0, 0.35, 0), s.lerp(e, 0.2) + out * 0.2, s.lerp(e, 0.55), s.lerp(e, 0.8), point, e.lerp(w, 0.2), e.lerp(w, 0.42), e.lerp(w, 0.78), w]
    radii = [thick * q for q in (0.72, 0.98, 1.04, 0.93, 0.8, 0.8, 0.86, 0.88, 0.7, 0.62)]
    if ripped:
        d = (w - e).normalized()
        top = sleeve(pts[:6] + [e.lerp(w, 0.2), e.lerp(w, 0.36)], radii[:6] + [thick * 0.88, thick * 0.86], mat, 18, 0.8, seed)
        for v in top.data.vertices:  # the end of it hangs in strips
            p = V(-v.co.x, v.co.z, -v.co.y)
            t = (p - e).dot(d) / (w - e).length
            if t > 0.2:
                a = math.atan2((p - e).dot(d.cross(V(0, 1, 0))), p.y - e.lerp(w, t).y)
                v.co += B(d * (0.6 + 1.9 * math.sin(a * 3 + seed) * math.sin(a * 7)) * smooth(0.2, 0.36, t))
        bones_ = [panel(tube([e.lerp(w, q) + d.cross(V(0, 1, 0)).normalized() * o * thick * k for q, k in ((0, 0.12), (0.3, 0.26), (0.7, 0.2), (1, 0.14))], [thick * q for q in (0.46, 0.5, 0.36, 0.3)], bare, exact=12), 80) for o in (-1, 1)]
        return [top, *bones_]
    if bare:
        d = (w - e).normalized()
        parts = [sleeve(pts[:6] + [e.lerp(w, 0.12)], radii[:6] + [thick * 0.86], mat, 14, 0.6, seed), panel(tube([e.lerp(w, q) for q in (0.0, 0.14, 0.3, 0.55, 0.8, 1.0)], [thick * q for q in (0.66, 0.8, 0.86, 0.74, 0.54, 0.5)], bare, exact=14), 80)]
        parts += [panel(lathe(e.lerp(w, 0.06) + d * k * 0.8, e.lerp(w, 0.06) + d * (k * 0.8 + 1.1), [(0, thick * 0.8), (0.1, thick * (1.0 - 0.02 * k)), (0.55, thick * (1.07 - 0.02 * k)), (1.0, thick * 1.0), (1.1, thick * 0.8)], mat, exact=14), 45) for k in range(3)]
        return parts
    parts = [sleeve(pts, radii, mat, 14, folds, seed)]
    if cuff:
        d = (w - e).normalized()
        parts.append(panel(lathe(w - d * 2.6, w + d * 0.4, [(0, thick * 0.66), (0.05, thick * 0.84), (0.4, thick * 0.9), (2.6, thick * 0.98), (3.0, thick * 0.9), (2.7, thick * 0.5)], cuff, exact=14), 45))
    return parts


# ---- heads ----

def bump(p, at, wide, push):
    d = (p - V(*at)).length / wide
    return push * math.exp(-d * d)


# Bones and mood. Widths: skull, cheek, jaw, chin. `lids`, `brows`: his right (x > 0) then his left. Everything else
# is a push, with 0 the plain version.
LOOK = dict(top=1.0, cheek=1.0, jaw=1.0, chin=1.0, drop=0.0, out=0.0, bones=0.75, hollow=0.25, eyes=1.0, gaze=0.15, lids=(0.25, 0.25), brows=(0.3, 0.3), bush=1.0,
            nose=1.0, long=1.0, hook=0.0, bend=0.0, bridge=1.0, ears=1.0, mouth="set", bags=0.0)
BUTCHER = dict(top=1.04, cheek=1.16, jaw=1.3, chin=1.5, drop=-0.2, bones=0.5, hollow=-0.35, eyes=0.82, lids=(0.2, 0.42), brows=(1.0, 0.8), bush=1.5, nose=1.45, long=0.85, bend=0.35, bridge=1.4, ears=0.9, mouth="hidden", bags=0.4)
SOLDIER = dict(top=0.94, cheek=0.9, jaw=0.74, chin=0.7, drop=0.7, out=-0.2, bones=1.1, hollow=0.9, eyes=1.18, lids=(0.0, 0.62), brows=(-0.6, 0.7), bush=0.7, nose=0.8, long=1.25, bridge=0.7, ears=1.35, mouth="grit", bags=0.3)
DOCKER = dict(top=1.0, cheek=1.04, jaw=1.16, chin=1.55, drop=0.5, out=0.6, bones=1.0, hollow=0.45, eyes=0.92, lids=(0.35, 0.5), brows=(-0.5, 0.75), bush=1.15, nose=1.3, long=0.75, bend=-0.5, bridge=1.5, ears=1.0, mouth="smirk")
FISHER = dict(top=0.92, cheek=0.92, jaw=0.84, chin=0.85, drop=0.5, out=0.3, bones=1.3, hollow=1.2, eyes=0.95, lids=(0.3, 0.75), brows=(-0.9, -0.3), bush=1.7, nose=1.15, long=1.45, hook=0.9, bridge=1.0, ears=1.4, mouth="gum", bags=1.0)


def head(skin, look=None, dead=False, hair=None):
    """A face you could pick out of a line-up. About 9 wide, chin at 59.5, eyes at 65."""
    k = {**LOOK, **(look or {})}
    if dead:
        k.update(top=0.98, cheek=0.92, jaw=0.86, chin=0.95)
    keys = ((58.9, 1.7 * k["chin"], 3.6, 1.2, 0.9), (59.7, 2.6 * k["chin"], 4.4, 2.2, 0.6), (61.3, 3.9 * k["jaw"], 4.6, 3.6, 0.3), (63.6, 4.4 * k["cheek"], 4.7, 4.6), (66.2, 4.6 * k["top"], 4.8, 5.2), (68.8, 4.5 * k["top"], 4.5, 5.4), (71.0, 3.5 * k["top"], 3.1, 4.3, -0.2), (72.0, 1.4, 1.3, 2.0, -0.4))
    skull = trunk(keys, skin, 32, 0.55, square=0.96)
    sink = lambda y: k["drop"] * max(0, 62 - y) / 3
    for v in skull.data.vertices:
        p = V(-v.co.x, v.co.z, -v.co.y)
        if p.z > 0:
            q = V(abs(p.x), p.y, p.z)
            eye = 1.95
            z = -bump(q, (eye, 65.0, 4.6), 1.2, 1.5 if dead else 1.05) + bump(q, (eye, 66.7, 4.5), 1.0, 0.8) + bump(q, (0, 66.4, 4.8), 1.2, 0.5) + bump(q, (3.1, 63.4, 3.6), 1.1, 0.2 if dead else k["bones"]) - bump(q, (2.9, 61.6, 3.8), 1.3, 1.1 if dead else k["hollow"])
            z += bump(q, (0, 59.6, 5.0), 1.3, 0.7 + k["out"]) - bump(q, (0, 60.5, 5.2), 0.55, 0.25) + bump(q, (1.6, 62.0, 4.6), 0.6, 0.25 if not dead else 0) - bump(q, (1.35, 61.2, 4.9), 0.45, 0.2 if not dead else 0)
            v.co.y -= z
        v.co.z -= sink(p.y)
    parts = [bind(panel(skull, 180), "Head")]
    face = []
    if dead:  # the nose has gone, and so have the lips
        face += [hull([(0, 64.3, 4.9), (-0.75, 62.7, 4.8), (0.75, 62.7, 4.8), (0, 63.4, 3.6)], "black")]
        face += [chamfer(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((2.3, 62.0, 4.6), (2.0, 60.0, 5.0), (2.4, 62.0, 2.4), (2.2, 60.0, 2.4), (0.8, 62.2, 5.5), (0.8, 59.9, 5.6))], "gore"), 0.15, 1)]
        for row, y in ((0, 61.65), (1, 60.5)):
            # Narrow, long at the root, no two level, and some gone.
            face += [chamfer(hull([(x * 0.58 + dx * w, y + dy * (0.5 + 0.09 * ((x * 5 + row) % 3)) + 0.06 * ((x * 3) % 2), 5.7 - abs(x) * 0.2 + dz) for dy, w in ((1 if row == 0 else -1, 0.17), (-1 if row == 0 else 1, 0.24)) for dx in (-1, 1) for dz in (-0.2, 0.2)], "enamel"), 0.05, 1) for x in (-3, -2, -1, 0, 1, 2, 3) if (x, row) not in ((-2, 0), (1, 1), (3, 1))]
    else:
        n, far = k["nose"], k["long"]
        # Bridge, a break in it if he's had one, the ball, and the wings of the nostrils.
        nose = [(61.9 - 0.5 * k["hook"], 0.4 * n, 0.35, 5.1 + 0.5 * k["hook"]), (62.5 - 0.4 * k["hook"], 0.8 * n, 1.1 * far, 5.3), (63.2, 0.86 * n, 1.35 * far, 5.35), (64.4, 0.56 * k["bridge"], 0.95 * (1 + 0.45 * k["hook"]), 5.0), (65.3, 0.52 * k["bridge"], 0.7, 4.8), (66.4, 0.6 * k["bridge"], 0.45, 4.7)]
        face += [panel(loft([[(math.cos(t) * w + k["bend"] * math.exp(-((y - 63.6) / 0.9) ** 2), y, z + math.sin(t) * d) for t in (math.tau * q / 12 for q in range(12))] for y, w, d, z in curve(nose, 0.35)], skin, 0), 80)]
        face += [blob((x * 0.85 * n + 0.4 * k["bend"], 62.55, 5.3), (0.55 * n, 0.5, 0.7), skin, 8) for x in (-1, 1)]
        low = 60.95 - 0.5 * k["drop"]
        line = {"set": (-0.1, 0, -0.1), "hidden": (-0.2, 0, -0.2), "grit": (0.15, 0, -0.1), "smirk": (0.75, 0.05, -0.25), "gum": (-0.55, 0.1, -0.5)}[k["mouth"]]
        wide = {"grit": 1.9, "smirk": 1.95, "gum": 1.5}.get(k["mouth"], 1.7)
        at = lambda u, dy=0.0, dz=0.0: (u * wide, low + dy + (line[0] if u > 0 else line[2]) * u * u + line[1], 5.42 - 0.75 * u * u + dz + 0.3 * k["out"])
        us = (-1, -0.5, 0, 0.5, 1)
        if k["mouth"] == "grit":  # lips drawn back off his teeth
            face += [panel(tube([at(u, 0, -0.18) for u in us], [(0.25, 0.42)] * 5, "black", exact=8), 80)] + [chamfer(box(at(u, 0, 0.02), (0.44, 0.52, 0.3), "enamel", rot=ry(u * 24), edge=0), 0.06, 1) for u in (-0.72, -0.44, -0.15, 0.15, 0.44, 0.72)]
            face += [panel(tube([at(u, dy * (1 - 0.6 * u * u), 0.04) for u in us], [0.14, 0.2, 0.22, 0.2, 0.14], "lips", exact=7), 80) for dy in (0.42, -0.45)]
        else:
            face += [panel(tube([at(u, 0.02, -0.02) for u in us], [(0.24, 0.09)] * 5, "black", exact=6), 80), panel(tube([at(u, 0.24 * (1 - u * u), -0.06) for u in us], [0.1, 0.2, 0.2, 0.2, 0.1], "lips", exact=7), 80), panel(tube([at(u, -0.26 * (1 - u * u), -0.02) for u in us], [0.1, 0.22, 0.28, 0.22, 0.1], "lips", exact=7), 80)]
    for i, x in enumerate((1, -1)):
        if dead:
            face += [blob((x * 1.95, 65.0, 3.7), (1.15, 0.95, 0.6), "black", 10), blob((x * 1.9, 65.0, 4.25), (0.4, 0.36, 0.3), "glow_eye", 8)]
        else:
            e, shut, frown = k["eyes"], k["lids"][i], k["brows"][i]
            c = V(x * 1.92, 65.0, 3.75)
            face += [blob(c, (0.98 * e, 0.8 * e, 0.85), "eyewhite", 12), blob(c + V(k["gaze"], 0.02, 0.72), (0.36 * e, 0.4 * e, 0.2), "black", 8)]
            # Lids: the lower edge of the top one, and the top edge of the lower one, set how open the eye is.
            top, under = 0.55 * e - 0.62 * shut, -0.6 * e + 0.34 * shut
            face += [panel(hull([c + V(x * dx * e, dy, dz) for dx, dy, dz in ((-1.05, top - 0.12 * frown, 0.5), (1.12, top + 0.02, 0.25), (0, top + 0.1, 1.0), (-1.0, 1.05, 0.7), (1.05, 1.05, 0.4), (0, 1.15, 0.85), (0, 1.0, 0.2))], skin), 70)]
            face += [panel(hull([c + V(x * dx * e, dy, dz) for dx, dy, dz in ((-1.0, under + 0.08, 0.42), (1.05, under + 0.12, 0.2), (0, under, 0.92), (-0.8, -1.05, 0.5), (0.9, -1.0, 0.35), (0, -1.15, 0.7), (0, -1.0, 0.1))], skin), 70)]
            if k["bags"]:
                face += [panel(tube([c + V(x * -0.95, -0.95, 0.62), c + V(0, -1.35, 0.95), c + V(x * 1.1, -1.0, 0.45)], [0.16, 0.24 + 0.16 * k["bags"], 0.14], skin, exact=7), 80)]
            if hair:  # brows in three tufts, each lying over the last
                line = [V(x * 0.62, 66.25 - 0.5 * frown, 5.35), V(x * 1.55, 66.62 - 0.12 * frown, 5.42), V(x * 2.6, 66.7 + 0.22 * frown, 4.95), V(x * 3.7, 66.3 + 0.35 * frown, 3.95)]
                b = k["bush"]
                face += [lock([line[q] + V(0, -0.05 * q, 0), line[q].lerp(line[q + 1], 0.6) + V(0, 0.12, 0.12), line[q + 1] + V(x * 0.25, 0.05, 0.02)], 0.36 * b, hair) for q in range(3)]
        big = k["ears"]
        face += [panel(hull([(x * (4.25 * k["cheek"] + dx * big), 64.0 + dy * big, -0.2 + dz) for dx, dy, dz in ((0, 1.3, 0.5), (0, -1.2, 0.7), (0.9, 1.5, -0.6), (1.0, 0.4, -1.0), (0.5, -1.3, -0.2), (0, 1.0, -0.6), (0, -0.6, -0.6))], skin), 70)]
    thick = {True: 0.85}.get(dead, 0.72 + 0.3 * k["jaw"])
    neck = trunk(((54, 3.4 * thick, 3.0, 3.4, -0.8), (57.5, 2.9 * thick, 2.7, 3.0, -0.5), (61, 2.9 * thick, 2.9, 3.4, -0.2)), skin, 14, 1.0)
    return parts + bind(face, "Head") + [bind(neck, "Head")]


def lock(points, r, mat):
    """One thick lock of hair: flat, bent, and running out to a point."""
    pts = [V(*q[1:]) for q in curve([(i, *V(*p)) for i, p in enumerate(points)], 0.4)]
    n = len(pts) - 1
    return panel(tube(pts, [(r * (0.75 + 0.5 * math.sin(math.pi * min(1, 0.25 + q / n * 0.55))) * (1 - (q / n) ** 3 * 0.92), r * 0.62 * (1 - (q / n) ** 3 * 0.9)) for q in range(n + 1)], mat, up=(0, 0, 1), exact=7), 62)


def moustache(hair, wide, fall, r, out=0.0):
    """Three locks a side, combed apart from under the nose."""
    return [lock([(x * 0.12, 62.05 - 0.2 * q, 6.15 + out - 0.1 * q), (x * wide * 0.45, 61.95 - 0.32 * q, 6.05 + out - 0.12 * q), (x * wide * (1 - 0.14 * q), 61.0 - fall * (1 - 0.2 * q), 4.6 + out * 0.6)], r * (1 - 0.12 * q), hair) for x in (-1, 1) for q in range(3)]


def brim(keys, mat, front=0.0, side_=0.0, thick=0.5, n=22):
    """A hat's brim. `keys`: (radius, height); `front` how far it dips, `side_` how far it curls up."""
    verts = []
    for r, y in keys:
        k = ((r - keys[0][0]) / (keys[-1][0] - keys[0][0])) ** 1.5
        verts += [V(math.sin(a) * r, y - front * k * max(0, math.cos(a)) ** 2 + side_ * k * math.sin(a) ** 2 - front * 0.25 * k * max(0, -math.cos(a)), math.cos(a) * r * 1.1 - 0.2) for a in (math.tau * i / n for i in range(n))]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(keys) - 1) for i in range(n)]
    obj = make("brim", verts, faces, mat)
    if sum(p.normal.z for p in obj.data.polygons) < 0:
        obj.data.flip_normals()
    mod = obj.modifiers.new("thick", "SOLIDIFY")
    mod.thickness = thick
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return panel(obj, 60)


def in_gun(at, along):
    """Turns parts made pointing down z, at the origin, into place."""
    side, up = frame(along)
    turn_ = Matrix((side, up, along)).transposed()
    return lambda o: moved(moved(o, rot=turn_), by=at)


DRIED = (0.36, 0.05, 0.04)


def soaked(seed, size=(150, 110), spots=()):
    """Blood in cloth, as a mask: heaviest where he wipes his hands, uneven, thin at the rim, run downwards.
    `spots`: (across, down, radius), as fractions."""
    h, w = size
    y, x = np.mgrid[0:h, 0:w].astype(float)
    p = np.stack([x, y, np.zeros_like(x)], -1)
    rng = random.Random(seed)
    heat = np.zeros(size)
    for u, v, r in spots:
        heat = np.maximum(heat, 1.25 - np.hypot((x - u * w) / 0.8, y - v * h) / (r * w))
        for _ in range(3):  # what ran out of the bottom of it
            cx, long = u * w + rng.uniform(-0.6, 0.6) * r * w, rng.uniform(0.7, 1.5) * r * w
            t = np.clip((y - v * h) / long, 0, 1)
            heat = np.maximum(heat, (0.95 - np.abs(x - cx - 1.5 * np.sin(y * 0.12)) / (0.1 * r * w * (1.35 - t) + 1.2)) * (y > v * h) * (y < v * h + long))
    m = np.clip((heat - 0.55 * (fbm(p, 0.09, seed) - 0.3) - 0.2) * 3.5, 0, 1)
    streaks = 0.62 + 0.55 * fbm(p, (0.22, 0.035, 1), seed + 5)  # dragged on, and it dried patchy
    return np.clip(m * streaks, 0, 0.95)


# ---- the zombie ----

def zombie():
    """A gunslinger seven days dead: coat, hat, and an open chest where his heart was, because he's holding it."""
    shape = Shape(legs=1.05, torso=1.02, lean=11, wide=0.94, head=0.86, nod=7, tilt=-5)
    parts = legs("slacks", "boot", 0.8, hem="loose")
    keys = ((38, 8.3, 5.4, 5.6), (41.5, 7.7, 5.0, 5.2, 0.1), (47, 9.4, 5.8, 6.6), (52.5, 11.4, 5.9, 7.6, -0.2), (56, 10.6, 5.2, 7.4, -0.5), (58.4, 7.2, 4.2, 6.0, -0.6), (59.6, 5.4, 3.8, 5.0, -0.6))
    opened = lambda y: 0.1 + 0.62 * smooth(39, 50, y)
    coat = shell(keys, opened, "duster", 0.6, 24, 1.7, lambda y, a: 0.25 * math.sin(y * 0.9 + 3 * math.sin(a * 2)) * (0.4 + 0.6 * smooth(50, 42, y)))
    bind(coat, torso_weights)
    rows = smoothed(keys, 1.7)
    lapels = []
    for s in (-1, 1):  # folded back from the opening, wide at the chest, notched at the collar
        verts, count = [], 0
        for r in rows:
            if 42 < r[0] < 58.5:
                g = opened(r[0])
                w = 0.42 * smooth(42, 53, r[0]) * (1 if r[0] < 55.5 else 0.72) + 0.06
                for k, lift in ((0, 0.25), (0.5, 1.0), (1, 0.75)):
                    verts.append(around(r, s * (g - 0.05 + w * k), lift))
                count += 1
        lapels.append(thicken(make("lapel", verts, [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(count - 1) for k in (0, 1)], "duster_dark"), 0.4))
    bind(lapels, torso_weights)
    # His chest: skin over a belly gone hollow, ribs, and a hole.
    chest = trunk(((38, 7.4, 4.4, 4.6), (42, 6.4, 3.6, 4.4), (46, 7.6, 4.0, 5.2), (51, 9.6, 4.7, 6), (55, 8.6, 4.2, 5.4), (58.5, 4, 2.8, 3.8)), "rotskin", 16, 1.8)
    ribs = [blob((-2.0, 49.8, 3.7), (3.6, 4.4, 1.6), "black", 12), blob((-2.0, 49.8, 3.3), (4.1, 4.9, 1.75), "gore", 12)]
    ribs.append(chamfer(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((1.0, 54.6, 4.6), (0.7, 46.6, 4.7), (1.0, 54.6, 5.5), (0.6, 46.6, 5.5))], "bone"), 0.2, 1))
    for k in range(4):
        y = 53.2 - k * 2.05
        for s in (-1, 1):
            broken = s < 0 and k in (1, 2)
            pts = [(s * 0.6, y, 5.2), (s * 2.6, y + 0.5, 5.7), (s * 4.8, y + 0.2, 5.1), (s * 6.8, y - 0.9, 3.4)]
            ribs.append(panel(tube(pts[2:] if broken else pts, ([0.3, 0.62] if broken else [0.5, 0.62, 0.62, 0.5]), "bone", up=(0, 1, 0), exact=6), 70))
    tie = [thicken(make("tie", [V(x * w + 0.9 + 0.12 * (57 - y), y, z) for y, w, z in ((57, 0.7, 4.8), (54, 1.1, 6.5), (49, 1.5, 7.0), (45, 1.9, 6.8), (43.2, 0.3, 6.6)) for x in (-1, 0, 1)], [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(4) for k in (0, 1)], "wool"), 0.35), blob((0.7, 57.2, 4.6), (1.2, 1.1, 0.9), "wool", 8)]
    bind([chest, *ribs, *tie], torso_weights)
    arms = []
    for s, wrist, pole in ((1, (6.9, 43.7, 10.0), (1, -0.3, -0.8)), (-1, (-5.0, 45.6, 19.8), (-1, -0.7, 0))):
        shoulder = shape.torso((s * 10.6, 54.8, -0.6))
        arms += fixed(limb(shoulder, reach(shoulder, wrist, 12, 11.5, pole), wrist, "duster", 3.0, seed=s, bare="rotskin", ripped=True))
    # One cape over both shoulders, hanging in folds, its edge torn.
    rows, n = curve(((58.8, 6.6, 4.4, 6.4, -0.6), (56.6, 12.6, 6.0, 7.9, -0.6), (53.0, 14.6, 6.8, 9.0, -0.6), (47.6, 14.9, 7.2, 10.2, -0.6)), 1.6), 33
    verts = []
    for i, (y, w, f, b, z) in enumerate(rows):
        t = i / (len(rows) - 1)
        for k in range(n):
            a = lerp(1.2, math.tau - 1.2, k / (n - 1))
            ragged = (1.3 * math.sin(a * 5 + 1) + (1.8 if k in (9, 22) else 0)) * smooth(0.7, 1, t)
            verts.append(around((y + ragged, w, f, b, z), a, 0.75 * t * math.sin(a * 9)))
    capes = [thicken(make("cape", verts, [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)], "duster"), 0.5)]
    bind([*arms, *capes], "Chest")
    # The skirt: one sheet, deep folds, split up the back, its hem in rags.
    rng = random.Random(3)
    n, m = 41, 8
    verts = []
    tear = [rng.uniform(-1.4, 1.4) + (3.4 if k % 7 == 3 else 0) + (2.2 if k % 5 == 1 else 0) for k in range(n)]
    for j in range(m):
        t = j / (m - 1)
        for k in range(n):
            a = lerp(0.12 + 0.25 * t, math.tau - 0.12 - 0.25 * t, k / (n - 1))
            if j > 2 and k in ((n - 1) // 2, (n + 1) // 2):  # the split opens from nothing to a hand's width
                a = math.pi + (-1 if k == (n - 1) // 2 else 1) * (0.005 + 0.17 * (t - 3 / 7) / (4 / 7))
            fold = (0.25 + 1.5 * t) * math.sin(a * 7 + 0.6)
            y = lerp(39.6, 12.5, t) + (tear[k] if j == m - 1 else 0)
            verts.append(around((y, 8.8 + 6.4 * t ** 1.2, 5.9 + 4.6 * t, 6.2 + 7.6 * t ** 1.2, -1.2 * t), a, fold))
    split = (n - 1) // 2
    faces = [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(m - 1) for k in range(n - 1) if not (j > 2 and k == split)]
    skirt = thicken(make("skirt", verts, faces, "duster"), 0.55)

    def skirt_weights(p):
        w = smooth(37, 22, p.y)
        l, f = smooth(3, -3, p.x), smooth(-3, 3, p.z)
        return {"Hips": 1 - w, "TailFL": w * l * f, "TailFR": w * (1 - l) * f, "TailBL": w * l * (1 - f), "TailBR": w * (1 - l) * (1 - f)}
    bind(skirt, skirt_weights)
    belt = [trunk(((37.8, 8.7, 5.9, 6.2), (38, 8.9, 6.1, 6.4), (40.0, 8.75, 5.95, 6.25), (40.2, 8.5, 5.7, 6.0)), "duster_dark", 20, 1), flat([(6.3, 41.1, 0.4), (7.2, 41.1, 0.4), (7.2, 36.9, 0.4), (6.3, 36.9, 0.4)], -2.1, 2.1, "gilt", 0.3), box((0, 39, 7.25), (2.3, 2.3, 0.3), "duster_dark", edge=0)]
    belt += [panel(tube([(2.6, 38.6, 6.8), (4.4, 36.6, 7.6), (5.0, 33.0, 8.2), (5.6, 29.6, 8.6)], [(1.1, 0.3), (1.0, 0.3), (1.0, 0.3), (0.7, 0.25)], "duster_dark", up=(0, 0, 1), exact=6), 50)]
    bind(belt, "Hips")
    neck_ = collar((57.0, 6.4, 4.6, 5.6, -0.6), [(up * 1.55, out * 1.25) for up, out in POPPED], "duster_dark", 0.72, 0.4, 3, 0.4, 0.5, 31)
    bind(neckwear([neck_]), "Chest")
    skull = head("rotskin", dead=True)
    # Fedora: pinched crown, a red band, the brim snapped down in front.
    crown = loft([[around((y, w * (1 - pinch * max(0, math.cos(a)) ** 1.5 * 0.55), f, b, z), a) for a in (math.tau * k / 24 for k in range(24))] for y, w, f, b, z, pinch in curve(((67.2, 5.3, 5.9, 5.9, -0.1, 0), (70.5, 5.1, 5.7, 5.7, -0.1, 0.25), (74, 4.6, 5.2, 5.3, -0.2, 0.9), (75.6, 3.9, 4.6, 4.7, -0.3, 1.0), (76.2, 2.6, 3.4, 3.6, -0.3, 0.8)), 0.9)], "felt", 0)
    for v in crown.data.vertices:  # the crease along the top
        if v.co.z > 74.8 and abs(v.co.x) < 2.2:
            v.co.z -= 1.5 * (1 - abs(v.co.x) / 2.2)
    hat = [panel(crown, 60), brim(((5.0, 67.4), (7.0, 67.2), (9.2, 67.2), (11.4, 67.7)), "felt", 1.5, 1.9), trunk(((67.4, 5.55, 6.15, 6.15, -0.1), (69.6, 5.45, 6.05, 6.05, -0.1)), "wool", 24, 1.1)]
    for h in hat:
        moved(moved(h, rot=rx(3) @ rz(-4), about=(0, 67, 0)), by=(0, 0.5, 0))
    bind(hat, "Head")
    # The double barrel, held at the hip.
    grip, fore = V(5.4, 44.2, 12), V(-1.2, 47.2, 24)
    along = (fore - grip).normalized()
    side, over = frame(along)
    put = in_gun(grip, along)
    gun = [put(o) for x in (-0.76, 0.76) for o in (turned((x, 0.6, 1), (x, 0.6, 31), [(0, 0.85), (4, 0.8), (28.4, 0.66), (30, 0.64), (30, 0.5), (28, 0.5)], "blued", 12), cyl((x, 0.6, 28.6), (x, 0.6, 28.7), 0.62, "black", 8))]
    gun += [put(flat([(1.4, 1.5, 0.4), (1.4, -1.7, 0.4), (-4, -1.8, 0.6), (-5, 0.3, 0.8), (-2, 1.6, 0.8)], -1.8, 1.8, "blued", 0.3)), put(rod([(0, -0.8, 5.5, 1.7, 1.0), (0, -1.0, 11, 1.9, 1.3), (0, -0.5, 17, 1.4, 0.8)], "wood", 10, step=0.5)), put(rod([(0, -0.4, -4, 1.1, 1.3), (0, -1.6, -8, 1.1, 1.5), (0, -3.6, -15, 1.3, 2.9)], "wood", 10, step=0.5))]
    hands = Hand(grip - along * 3.5 - over * 0.6, -along, side, -over, (1.1, 1.3), (6.9, 43.7, 10.0), (14.8, 46, 0.6), scale=1.12).build("zombie right", 900, None)
    hands += Hand(fore - over * 0.6, -along, -over, side, (1.5, 1.8), (-5.0, 45.6, 19.8), (-13.4, 46.4, 9), sweep=(150, 155, 155, 150), start=42, thumb=(-60, -128), scale=1.12).build("zombie left", 900, None)
    bind(fixed([*gun, *hands]), "Chest")
    assemble("Zombie", [coat, *lapels, chest, *ribs, *tie, *parts, *arms, *capes, skirt, *belt, neck_, *skull, *hat, *gun, *hands], shape, real=True)


# ---- hunters: the freight firm's collectors ----

# Where each gun ends. Hunter.cs has the same numbers: the slug and its light start here.
MUZZLE = {"robe": (0.5, 56, 38), "grill": (3.5, 47, 36), "nightie": (0.5, 53, 38), "hoa": (0.5, 56, 42), "butcher": (3.5, 48, 38), "soldier": (0.5, 56, 42), "docker": (0.5, 58, 41), "fisher": (0.5, 55, 42)}


def firearm(kind, butt):
    """Each hunter's own gun, from his shoulder to its muzzle: a scoped rifle, a
    bell-mouthed elephant gun, a lever gun with its stock roped together, a harpoon gun off a whaler."""
    a, b = V(*butt), V(*MUZZLE[kind])
    along = (b - a).normalized()
    side, up = frame(along)
    p = lambda z, y=0.0, x=0.0: a + along * z + up * y + side * x
    put = in_gun(a, along)
    end = (b - a).length
    pistol = flat([(11.2, -1.2), (13.6, -1.4), (11.7, -6.0, 0.8), (8.6, -5.8, 0.8)], -0.95, 0.95, "wood", 0.3)
    guard = None if kind == "docker" else panel(tube([(0, -1.4, 12.8), (0, -3.2, 13.4), (0, -3.4, 15.0), (0, -1.5, 16.2)], [(0.4, 0.18)] * 4, "blued", up=(1, 0, 0), exact=6), 60)
    if kind in ("robe", "grill", "nightie"):  # the pump gun from over the mantelpiece
        parts = [flat([(1.6, 1.2, 0.5), (1.6, -4.6, 0.8), (5, -3.8, 1.5), (8.6, -1.8, 1.2), (12.5, -1.6), (12.5, 1.0), (7, 0.8, 1.5)], -1.05, 1.05, "wood", 0.35), flat([(1.5, 1.3, 0.3), (0.8, 1.3, 0.3), (0.8, -4.8, 0.3), (1.5, -4.8, 0.3)], -1.0, 1.0, "rubber", 0.2),
                 flat([(11.5, 1.6, 0.4), (21, 1.5, 0.3), (21, -1.7, 0.3), (11.5, -1.9, 0.4)], -1.2, 1.2, "blued", 0.3), pistol, guard, turned((0, 0.8, 20), (0, 0.8, end), [(0, 0.95), (end - 21, 0.82), (end - 20.6, 0.95), (end - 20, 0.95)], "blued", 12),
                 turned((0, -0.9, 20), (0, -0.9, end - 5), [(0, 0.75), (end - 26, 0.75), (end - 25.4, 0.5)], "blued", 10), rod([(0, -0.9, 20.5, 1.35, 1.35), (0, -0.9, 25, 1.5, 1.45), (0, -0.9, 29, 1.3, 1.3)], "wood", 12, step=0.5)]
        parts += [turned((0, -0.9, z), (0, -0.9, z + 0.5), [(0, 1.3), (0.1, 1.62), (0.4, 1.62), (0.5, 1.3)], "wood", 12) for z in (21.6, 23.2, 24.8, 26.4, 28.0)] + [blob((0, 1.9, end - 1.2), 0.3, "gilt", 6)]
        sight, lip = 1.9, 0.95
    elif kind in ("soldier", "hoa"):
        parts = [flat([(1.6, 1.4, 0.5), (1.6, -4.4, 0.8), (5, -3.6, 1.5), (8.6, -1.7, 1.2), (12.5, -1.6), (12.5, 1.1), (7, 0.9, 1.5)], -1.05, 1.05, "wood", 0.35), flat([(1.5, 1.5, 0.3), (0.9, 1.5, 0.3), (0.9, -4.6, 0.3), (1.5, -4.6, 0.3)], -1.15, 1.15, "gilt", 0.15),
                 flat([(11.5, 1.5, 0.4), (20.5, 1.4, 0.3), (20.5, -1.6, 0.3), (11.5, -1.8, 0.4)], -1.2, 1.2, "blued", 0.3), pistol, guard, flat([(15.6, -1.3), (18.8, -1.3), (19.6, -5.2, 0.5), (16.6, -5.8, 0.5)], -0.75, 0.75, "blued", 0.2),
                 rod([(0, -0.3, 20, 1.15, 1.3), (0, -0.4, 26, 1.2, 1.35), (0, -0.2, 33.5, 0.95, 1.0)], "wood", 10, step=0.5), turned((0, 0.2, 20), (0, 0.2, end), [(0, 0.7), (13, 0.62), (13.2, 0.85), (14.2, 0.85), (14.3, 0.55), (end - 24, 0.52), (end - 23.9, 0.95), (end - 20.6, 1.0), (end - 20.3, 0.8)], "blued", 10),
                 turned((0, 2.9, 8.5), (0, 2.9, 22.5), [(0, 1.0), (0.1, 1.3), (2.2, 1.25), (3.2, 0.85), (9.8, 0.85), (11, 1.4), (13.9, 1.45), (14, 1.2), (13.6, 1.1)], "gilt", 14), cyl((0, 2.9, 22.0), (0, 2.9, 22.2), 1.1, "glass", 10)]
        parts += [flat([(z - 0.6, 0.8), (z - 0.6, 2.4), (z + 0.6, 2.4), (z + 0.6, 0.8)], -0.5, 0.5, "blued", 0.1) for z in (12.6, 17.8)] + [panel(tube([(1.2, 0.8, 14.0), (2.4, 0.7, 13.9), (2.9, 0.2, 13.5)], [0.3, 0.3, 0.45], "chrome", exact=6), 60)]
        sight, lip = 2.9, 0.75
    elif kind == "butcher":
        parts = [flat([(1.2, 1.5, 0.6), (1.2, -5.4, 0.9), (5, -4.4, 1.6), (9, -1.9, 1.2), (12.5, -1.9), (12.5, 1.4), (7, 1.1, 1.5)], -1.35, 1.35, "wood", 0.45), flat([(11.5, 1.9, 0.7), (18.5, 1.9, 0.4), (18.5, -2.1, 0.4), (11.5, -2.0, 0.5)], -1.6, 1.6, "blued", 0.4), pistol, guard,
                 rod([(0, -1.0, 18, 1.7, 1.7), (0, -1.2, 24, 1.9, 1.9), (0, -0.7, 30, 1.5, 1.4)], "wood", 12, step=0.5), turned((0, 0.6, 18), (0, 0.4, end), [(0, 1.9), (0.5, 2.0), (6, 1.65), (end - 25, 1.55), (end - 22, 1.9), (end - 19.2, 2.9), (end - 18.4, 3.15), (end - 18, 3.0), (end - 19, 2.2)], "gilt", 18)]
        parts += [turned((0, 0.55, z), (0, 0.55, z + 1.2), [(0, 1.6), (0.05, 1.95), (1.15, 1.95), (1.2, 1.6)], "blued", 16) for z in (22, 32)]
        sight, lip = 2.6, 2.15
    elif kind == "docker":
        parts = [flat([(1.6, 1.0, 0.5), (1.6, -4.6, 0.8), (5, -4.0, 1.5), (8.6, -1.9, 1.2), (12.5, -1.7), (12.5, 1.0), (7, 0.6, 1.5)], -1.1, 1.1, "wood", 0.35), flat([(11.5, 1.6, 0.3), (19.5, 1.6, 0.3), (19.5, -1.9, 0.3), (11.5, -1.9, 0.5)], -1.25, 1.25, "gilt", 0.3), pistol,
                 turned((0, 0.8, 19), (0, 0.8, end), [(0, 1.0), (end - 19.5, 0.85), (end - 19, 0.7)], "blued", 8, 30), turned((0, -0.9, 19), (0, -0.9, 37), [(0, 0.8), (17.6, 0.75), (18, 0.5)], "blued", 12), rod([(0, -0.6, 19.5, 1.3, 1.5), (0, -0.7, 24, 1.4, 1.6), (0, -0.6, 29, 1.2, 1.4)], "wood", 12, step=0.5),
                 panel(tube([(0, -1.6, 17.4), (0, -3.6, 17.2), (0, -5.6, 15.6), (0, -6.0, 13.0), (0, -4.6, 11.2), (0, -2.6, 13.0)], [(0.42, 0.2)] * 6, "blued", up=(1, 0, 0), exact=6), 60), flat([(36.5, 1.3), (37.2, 2.7, 0.2), (38, 1.3)], -0.22, 0.22, "blued", 0.05)]
        for k in range(6):  # split once, and whipped with cord
            z = 5.2 + k * 0.62
            parts.append(panel(tube([(math.cos(t) * 1.25, -1.2 - 0.12 * (5 - k) + math.sin(t) * (2.55 - 0.2 * k), z) for t in (math.tau * q / 14 for q in range(15))], 0.33, "canvas", up=(0, 0, 1), exact=5), 80))
        parts += [turned((0, 0.1, z), (0, 0.1, z + 0.9), [(0, 1.5), (0.05, 1.9), (0.85, 1.9), (0.9, 1.5)], "gilt", 14) for z in (29.2, 35.4)]
        sight, lip = 2.3, 0.8
    else:
        parts = [flat([(1.6, 1.1, 0.5), (1.6, -5.0, 0.8), (5, -4.0, 1.5), (8.6, -1.8, 1.2), (30, -1.4, 0.6), (30, 0.1, 0.4), (12.5, 0.4), (7, 0.7, 1.5)], -1.1, 1.1, "wood", 0.4), pistol, guard, turned((0, 1.0, 10), (0, 1.0, 31), [(0, 1.1), (0.4, 1.3), (6, 1.25), (6.2, 0.95), (20, 0.9), (20.2, 1.2), (21, 1.2)], "blued", 14)]
        # The harpoon sits up the barrel, barbed, its line wound on a drum underneath.
        parts += [turned((0, 1.0, 30), (0, 0.5, end - 1.5), [(0, 0.5), (end - 31.5, 0.42)], "chrome", 8), hull([(0, 0.5, end + 3.0), (0.75, 0.5, end - 2.6), (-0.75, 0.5, end - 2.6), (0, 1.0, end - 2.2), (0, 0.0, end - 2.2)], "chrome", 0.0)]
        parts += [hull([(x * 0.4, 0.5, end - 2.4), (x * 2.5, 0.5, end - 6.2), (x * 2.1, 0.5, end - 6.4), (x * 0.4, 0.75, end - 3.8), (x * 0.4, 0.25, end - 3.8)], "chrome") for x in (-1, 1)]
        parts += [turned((-1.5, -3.2, 18), (1.5, -3.2, 18), [(0, 2.6), (0.3, 2.6), (0.35, 1.9), (2.65, 1.9), (2.7, 2.6), (3.0, 2.6)], "gilt", 16), turned((-1.1, -3.2, 18), (1.1, -3.2, 18), [(0, 2.0), (0.35, 2.35), (0.7, 2.1), (1.1, 2.35), (1.5, 2.1), (1.85, 2.35), (2.2, 2.0)], "canvas", 16)]
        parts += [panel(tube([(0.3, -1.4, 19.8), (1.2, -2.0, 25), (1.3, -1.2, 32), (0.3, 0.4, end - 7)], [0.2] * 4, "canvas", exact=5), 80)]
        sight, lip = 2.6, 0.62
    parts.append(turned((0, 0.3, end - 0.6), (0, 0.3, end + 0.1), [(0, lip * 0.9), (0.1, lip * 1.06), (0.6, lip * 1.06), (0.7, lip * 0.5)], "glow_muzzle", 12))
    return [put(o) for o in parts], p, along, side, up, sight


def buttons(rows, zs, x=0.0, mat="gilt", r=0.6):
    """Down the front of a body made from `rows`."""
    out = []
    for y in zs:
        row = min(rows, key=lambda q: abs(q[0] - y))
        a = math.atan2(x, row[2])
        q = around(row, a, 0.1)
        n = V(x * 0.05, 0, 1).normalized()
        out.append(turned(q, q + n * 0.5, [(0, r), (0.3, r * 0.95), (0.5, r * 0.5)], mat, 8))
    return out


DAD = dict(top=1.02, cheek=1.1, jaw=1.12, chin=1.1, drop=0.1, bones=0.4, hollow=-0.2, eyes=1.22, lids=(-0.1, 0.1), brows=(-0.7, -0.4), bush=1.2, nose=1.3, long=1.0, bridge=1.1, ears=1.25, mouth="gum", bags=0.9)
COOK = dict(top=0.98, cheek=1.12, jaw=1.2, chin=1.3, bones=0.5, hollow=-0.3, eyes=1.0, lids=(0.1, 0.3), brows=(0.5, 0.9), bush=1.3, nose=1.1, long=0.9, bend=0.2, bridge=1.2, ears=1.0, mouth="grit", bags=0.2)
MUM = dict(top=0.98, cheek=0.98, jaw=0.82, chin=0.75, drop=0.2, bones=1.1, hollow=0.3, eyes=1.25, lids=(0.0, 0.0), brows=(0.9, 0.9), bush=0.55, nose=0.75, long=1.05, bridge=0.7, ears=0.85, mouth="grit", bags=0.5)
CHAIR = dict(top=0.98, cheek=0.98, jaw=1.15, chin=1.35, drop=0.1, out=0.2, bones=0.9, hollow=0.2, eyes=0.85, lids=(0.3, 0.3), brows=(0.8, 0.8), bush=0.8, nose=0.95, long=1.0, bridge=1.0, ears=0.95, mouth="smirk")

KIND = {
    # The neighbours: dressing gown, apron, nightdress. Then the association's own.
    "robe": dict(stand=(0.35, 3), shape=dict(legs=0.96, torso=1.0, hips=1.02, wide=0.96, lean=14, turn=18, head=1.04, nod=8, tilt=6), top="robe", legs=("pyjama", "slipper", 0.95, "loose"), look=DAD, arm=(3.3, 12.0, 11.5), shoulder=10.4,
                 body=((37.5, 9.2, 7.2, 5.8), (41, 9.6, 8.6, 6.0), (46, 9.9, 8.2, 6.8), (51, 10.2, 6.6, 7.2), (54.5, 10.0, 5.4, 7.0, -0.2), (57, 7.8, 4.4, 6.0, -0.4), (59.5, 5.0, 3.8, 4.8, -0.5))),
    "grill": dict(stand=(0.4, 5), shape=dict(legs=1.0, torso=1.02, hips=1.0, wide=1.02, lean=7, turn=20, head=1.0, nod=6, tilt=-6), top="polo", legs=("chinos", "boot", 1.04, "loose"), look=COOK, arm=(3.4, 12.0, 11.5), shoulder=11.0,
                  body=((37.5, 9.6, 7.2, 6.0), (41, 10.2, 9.2, 6.3), (46, 10.8, 9.2, 7.0), (51, 11.2, 7.4, 7.5), (54.5, 10.8, 6.0, 7.3, -0.2), (57, 8.2, 4.8, 6.2, -0.4), (59.5, 5.2, 4.0, 5, -0.5))),
    "nightie": dict(stand=(0.7, 1), shape=dict(legs=0.92, torso=0.95, hips=0.94, wide=0.86, lean=16, turn=20, head=0.98, nod=8, tilt=8), top="nightie", legs=("nightie", "slipper", 0.78, "loose"), look=MUM, arm=(2.4, 11.6, 11.4), shoulder=9.0,
                    body=((37.5, 8.6, 6.2, 6.0), (41, 7.4, 5.2, 5.0), (46, 7.6, 5.6, 5.4), (50.5, 8.6, 7.2, 6.0), (54.5, 8.8, 5.0, 6.2), (57, 6.8, 4.0, 5.4), (59.5, 4.4, 3.4, 4.2))),
    "hoa": dict(stand=(0.9, 2), shape=dict(legs=1.04, torso=1.0, hips=0.94, wide=1.0, lean=14, turn=24, head=0.98, nod=10, tilt=10), top="polowhite", legs=("chinos", "boot", 0.94, "tuck"), look=CHAIR, arm=(3.0, 12.6, 12.2), shoulder=10.4,
                body=((35.4, 9.3, 6.5, 6.9), (39, 8.4, 5.8, 6.2), (44, 8.6, 5.8, 6.2), (49, 10.2, 6.6, 7.0), (53.5, 10.9, 6.0, 7.0), (56.4, 9.0, 4.8, 6.2), (59, 5.2, 4.0, 4.8))),
    # A barrel on short legs; a wire; a wedge; a question mark.
    "butcher": dict(stand=(0.5, 6), shape=dict(legs=0.9, torso=1.0, hips=1.06, wide=1.04, lean=9, turn=20, head=1.06, nod=8, tilt=-7), top="moss", legs=("slacks", "boot", 1.16, "loose"), look=BUTCHER, arm=(3.9, 11.5, 11.0), shoulder=11.4,
                    body=((37.5, 11.0, 8.6, 6.2), (41, 12.2, 11.4, 6.6), (46, 12.6, 11.4, 7.4), (51, 12.2, 8.4, 7.8), (54.5, 11.4, 6.4, 7.6, -0.2), (57, 8.4, 5.0, 6.4, -0.4), (59.5, 5.4, 4.2, 5, -0.5))),
    "soldier": dict(stand=(1.25, 0), shape=dict(legs=0.97, torso=0.93, hips=0.84, wide=0.9, lean=20, turn=26, head=0.96, nod=14, tilt=12), top="khaki", legs=("khaki", "boot", 0.8, "tuck"), look=SOLDIER, arm=(2.55, 12.0, 12.0), shoulder=9.2,
                    body=((34, 8.4, 5.2, 5.4), (39, 7.0, 4.4, 4.8), (44, 7.4, 4.8, 5.4), (49, 8.8, 5.4, 6.0), (53.5, 9.6, 5.0, 6.2), (56.4, 7.8, 4.2, 5.6), (59, 4.6, 3.5, 4.2))),
    "docker": dict(stand=(0.85, 2), shape=dict(legs=1.09, torso=1.05, hips=0.98, wide=1.1, lean=11, turn=24, head=1.0, nod=6, tilt=10), top="peacoat", legs=("slacks", "boot", 0.98, "roll"), look=DOCKER, arm=(3.6, 13.0, 12.5), shoulder=11.4,
                   body=((34, 9.0, 5.9, 6.0), (39, 8.2, 5.4, 5.8), (44, 9.2, 6.2, 6.8), (49, 11.2, 7.2, 7.6), (53.5, 12.2, 6.6, 7.6), (56.4, 10.0, 5.2, 6.6), (59, 5.6, 4.2, 5))),
    "fisher": dict(stand=(0.8, 0), shape=dict(legs=1.0, torso=1.02, hips=0.92, wide=0.92, lean=34, turn=18, head=0.98, nod=12, tilt=10), top="slicker", legs=("peacoat", "rubber", 0.84, "tall"), look=FISHER, arm=(3.0, 12.5, 12.0), shoulder=9.4,
                   body=((37.5, 7.8, 5.4, 5.4), (41, 7.6, 5.4, 5.4), (46, 8.4, 5.2, 6.4), (51, 9.2, 4.8, 7.4), (54.5, 9.4, 4.4, 7.4), (57, 7.4, 4.0, 6.2), (59.5, 4.8, 3.6, 4.8))),
}


def hunter(name, kind, skin, hair):
    """`kind`: butcher, soldier, docker or fisher. Four builds, four guns, one skeleton."""
    k = KIND[kind]
    shape, top = Shape(**k["shape"]), k["top"]
    mat, boots, wide, hem = k["legs"]
    parts = legs(mat, boots, wide, hem=hem)
    body = trunk(k["body"], top, 22, 1.4, 0.16, len(kind))
    rows = smoothed(k["body"], 1.4)
    parts.append(bind(body, torso_weights))

    # The gun goes in the hollow of the shoulder, then his eye goes behind it, then the arms reach for it.
    hip = kind in ("butcher", "grill")  # he can't be bothered to aim
    pocket = shape.torso((11.5, 45.5, -1.0) if hip else (4.4, 55.2, 4.0))
    gun, p, along, side, up, sight = firearm(kind, pocket)
    if not hip:
        shape.sight(p(5.4, sight + 0.1))
    grip, fore = p(10.6, -3.4), p(22.5, -0.6)
    rw, lw = grip - along * 2.8 + side * 2.2 - up * 1.2, fore - along * 1.8 - up * 3.6 - side * 1.2
    thick, upper, lower = k["arm"]
    bare = skin if kind in ("butcher", "grill", "nightie", "hoa") else None
    for s, wrist, pole in ((1, rw, (0.9, -1, -0.5) if not hip else (0.8, 0, -1)), (-1, lw, (-0.55, -1, 0.1))):
        shoulder = shape.torso((s * k["shoulder"], 54.6, -0.3))
        parts += bind(fixed(limb(shoulder, reach(shoulder, wrist, upper, lower, pole), wrist, top, thick, top, s + len(kind), bare, 0.3 if kind == "fisher" else 0.55)), "Chest")
    low, high, headgear, marks = [], [], [], []  # what hangs from the hips; what rides on the chest; the head

    if kind in ("butcher", "grill"):
        # An apron, bib to knee, that has seen a day's work.
        bib = [q for q in rows if 38 < q[0] < 53]
        verts, n = [], 11
        for q in bib:
            half = lerp(0.95, 0.5, smooth(43, 52.5, q[0]))
            verts += [around(q, lerp(-half, half, i / (n - 1)), 0.5 + 0.12 * math.sin(i * 1.7 + q[0] * 0.5)) for i in range(n)]
        parts.append(bind(thicken(make("bib", verts, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(bib) - 1) for j in range(n - 1)], "shirt"), 0.45), torso_weights))
        verts, m, n = [], 9, 17
        for j in range(m):
            t = j / (m - 1)
            for i in range(n):
                u = i / (n - 1) * 2 - 1
                verts.append(V(u * (10.2 + 1.4 * t), lerp(39.4, 15.5, t) + (0.7 * math.sin(i * 1.1) + (2.2 if i == 13 else 0) if j == m - 1 else 0), (11.6 - 1.6 * t) * (1 - 0.42 * abs(u) ** 2.4) + 0.9 * t * math.sin(i * 1.25)))
        lap = thicken(make("lap", verts, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)], "shirt"), 0.45)

        def lap_weights(q):
            w = 0.75 * smooth(36, 22, q.y)
            l = smooth(5, -5, q.x)
            return {"Hips": 1 - w, "ThighL": w * l, "ThighR": w * (1 - l)}
        parts.append(bind(lap, lap_weights))
        # He wipes his hands on it, always in the same two places, and something got him across the chest.
        if kind == "grill":
            marks += [stamp(lines(text("KISS", 26), text("THE COOK", 17), gap=0.4), shape.torso((0, 46.5, 11)), (-1, 0, 0), (0, 1, 0), 8.6, (0.4, 0.02, 0.02), 9, worn=0.1)]
            high += [strap(rows, [(51.5, s * 0.5), (54.6, s * 0.72), (57.0, s * 1.2), (57.4, s * 1.9)]) for s in (-1, 1)] + neckwear([collar((57.4, 5.4, 4.2, 5.0, -0.4), FOLDED, "polo", 0.35, 0.2, 2)])
            band = [trunk(((67.6, 5.3, 5.7, 5.9, -0.1), (71.4, 5.4, 5.8, 6.0, -0.2)), "polowhite", 24, 1.2)]  # a cook's hat, gone sideways
            band += [panel(loft([[around((y, w, f, b, z), math.tau * i / 36, 0.32 * math.sin(i * math.tau / 4)) for i in range(36)] for y, w, f, b, z in curve(((71.2, 5.2, 5.6, 5.8, -0.2), (73.2, 7.2, 7.4, 7.8, -0.4), (76.0, 7.4, 7.4, 8.2, -0.8), (78.0, 5.2, 5.0, 6.0, -1.2), (78.6, 1.6, 1.6, 2.0, -1.4)), 0.8)], "polowhite", 0), 60)]
            headgear += [moved(o, rot=rz(7) @ rx(-4), about=(0, 68, 0)) for o in band] + moustache(hair, 3.2, 0.3, 0.7)
        for at, width, seed, spots in () if kind == "grill" else (((0, 27.5, 10), 22, 3, ((0.24, 0.2, 0.2), (0.78, 0.3, 0.16), (0.5, 0.05, 0.12))), ((0.5, 46, 11), 13, 8, ((0.62, 0.3, 0.24), (0.3, 0.55, 0.1)))):
            marks += [stamp(soaked(seed, spots=spots), shape.torso(at), (-1, 0, 0), (0, 1, 0), width, DRIED, 9)]
        low += [belt(rows, 38.2, 40.0, 0.62)]
    if kind == "butcher":
        hang = on(rows, 38.6, 1.75, 1.4)
        low += [moved(flat([(-2, 0, 0.3), (6, 0, 0.6), (6, -5, 0.6), (-1, -5, 0.6)], -0.22, 0.22, "chrome", 0.08), rot=ry(8) @ rx(78), by=hang + V(0, -3.0, -1.5)), rod([(*(hang + V(0, -1.2, 0)), 0.7), (*(hang + V(0, 3.4, -0.8)), 0.8)], "wood", 8, step=0.5)]
        high += [strap(rows, [(51.5, s * 0.5), (54.6, s * 0.72), (57.0, s * 1.2), (57.4, s * 1.9), (54.6, s * 2.55), (49.0, s * 3.0), (43.0, s * 3.5), (39.5, s * 3.9)]) for s in (-1, 1)]
        high += neckwear([collar((57.8, 5.6, 4.2, 5.2, -0.4), ((0, 0), (1.0, 0.1), (1.8, 0.4), (1.7, 0.9)), "moss", 0.45, 0.25, 2)])
        # Flat cap, pulled down over one eye.
        cap = [panel(loft([[around((y, w, f, b, z), math.tau * i / 22) for i in range(22)] for y, w, f, b, z in curve(((67.2, 4.9, 5.2, 5.6, -0.1), (68.4, 6.1, 6.6, 6.7, 0), (70.0, 6.4, 6.9, 6.8, -0.1), (71.6, 4.9, 5.4, 5.4, -0.6), (72.4, 2, 2.2, 2.4, -1.0)), 0.8)], "slacks", 0), 60),
               chamfer(hull([(x * w, y, z) for x in (-1, 1) for w, y, z in ((4.6, 67.5, 3.6), (4.0, 66.6, 8.0), (1.6, 66.7, 9.4), (4.6, 68.4, 3.6), (4.0, 67.3, 8.0), (1.6, 67.5, 9.4))], "slacks"), 0.25, 1), blob((0, 72.5, -1.0), 0.6, "slacks", 7)]
        headgear += [moved(o, rot=rz(-6) @ ry(-7), about=(0, 68, 0)) for o in cap]
        # A beard in thick greasy locks: a long row under the jaw, a short row over it.
        for count, wide_, y0, drop, z0, thick_ in ((9, 1.55, 61.4, 6.2, 5.0, 1.15), (7, 1.05, 60.6, 4.4, 5.7, 1.0)):
            for i in range(count):
                u = i / (count - 1) * 2 - 1
                a = u * wide_
                r0, long = 5.1 - 0.5 * abs(u), drop * (1 - 0.45 * abs(u) ** 1.5) * (0.88 + 0.24 * (i % 2))
                lean = 0.35 * math.sin(i * 2.4)
                headgear.append(lock([(math.sin(a) * r0, y0 + 1.6 * abs(u) ** 2, math.cos(a) * z0), (math.sin(a) * (r0 + 0.3) + lean * 0.4, y0 - long * 0.45, math.cos(a) * (z0 + 1.0) + 0.1), (math.sin(a) * (r0 - 1.4) * 0.75 + lean, y0 - long, math.cos(a) * (z0 + 0.2) + 0.4)], thick_, hair))
        headgear += moustache(hair, 3.9, 0.9, 0.85)
    elif kind == "grill":
        pass
    elif kind == "soldier":
        high += buttons(rows, (37.5, 41.5, 45.5, 49.5), 0, "gilt", 0.5)
        for s in (-1, 1):  # pockets that stand off the cloth
            for y in (49.6, 37.0):
                q = on(rows, y, s * 0.74)
                high += [chamfer(box(q, (3.8, 4.2, 1.3), top, rot=ry(s * 34), edge=0), 0.35, 1), chamfer(box(q + V(0, 1.9, 0), (4.2, 1.3, 1.8), top, rot=ry(s * 34), edge=0), 0.3, 1)]
            high += [strap(rows, [(41, s * 0.9), (47, s * 0.85), (53, s * 0.95), (56.4, s * 1.4), (56, s * 2.1), (51, s * 2.5), (45, s * 2.6)], wide=0.8)]
        low += [belt(rows, 40.0, 42.0, 0.7), flat([(5.4, 42.3, 0.4), (6.2, 42.3, 0.4), (6.2, 39.6, 0.4), (5.4, 39.6, 0.4)], -1.6, 1.6, "gilt", 0.25)]
        # On his back: an ice box, strapped shut, somebody's hand not quite inside.
        high += [chamfer(box((0, 47.5, -10.4), (11.5, 12, 7.4), "paint_blue", edge=0), 0.6, 1), chamfer(box((0, 54.2, -10.4), (12.4, 2.0, 8.2), "enamel", rot=rx(-5), edge=0), 0.5, 1), *(chamfer(box((s * 3.4, 48.0, -10.4), (1.1, 13.4, 8.2), "leather", edge=0), 0.2, 1) for s in (-1, 1))]
        high += limp_hand((1.0, 52.6, -13.8), (0.1, -1, -0.35), (0, -0.2, 1), 0.3, 0.68)
        # A tin hat a size too big, and goggles pushed up on it.
        hat = [panel(loft([[around((y, w, f, b, z), math.tau * i / 24) for i in range(24)] for y, w, f, b, z in curve(((67.0, 5.7, 6.2, 6.3, -0.2), (69.5, 5.6, 6.0, 6.1, -0.2), (72.2, 4.5, 4.9, 5.0, -0.4), (73.7, 2.6, 2.9, 3.0, -0.5), (74.1, 0.8, 0.9, 0.9, -0.5)), 0.7)], "helmet", 0), 60), brim(((5.6, 67.2), (7.2, 66.7), (9.2, 66.2)), "helmet", 0.5, -0.3, 0.4), trunk(((68.0, 5.95, 6.45, 6.45, -0.2), (69.3, 5.9, 6.4, 6.4, -0.2)), "leather", 20, 0.7)]
        for s in (-1, 1):
            hat += [turned((s * 2.3, 69.0, 5.6), (s * 2.6, 69.4, 7.6), [(0, 1.9), (1.7, 1.85), (2, 1.55)], "gilt", 14), turned((s * 2.57, 69.36, 7.4), (s * 2.63, 69.44, 7.8), [(0, 1.62), (0.22, 1.6), (0.36, 1.2)], "glass", 14)]
            headgear += [panel(tube([(s * 4.6, 67.4, 0.6), (s * 4.1, 63, 1.4), (s * 2.2, 59.0, 3.4), (0, 58.0, 4.2)], [(0.42, 0.2)] * 4, "leather", exact=6), 60)]
        headgear += [moved(o, rot=rz(5) @ rx(-13), about=(0, 68, 0)) for o in hat]
        # A scarf wound twice and knotted, its ends blown back over the shoulder.
        high += neckwear([panel(sleeve([on(rows, 57.4 + 0.9 * q + 0.3 * math.sin(a * 2 + q), a, 0.5 + 0.35 * (1 - q)) for a in (math.tau * i / 10 for i in range(11))], [1.25 - 0.2 * q] * 11, "wool", 8, 0.12, q, 0.5), 60) for q in (0, 1)])
        high += [lock([on(rows, 57.2, 2.2, 1.0), on(rows, 56.4, 2.5, 3.6) + V(q, 0.5, 0), on(rows, 53 - 2 * q, 2.6, 5.6) + V(2 * q, 0, -1)], 1.5, "wool") for q in (0, 1)]
    elif kind == "docker":
        for x in (-3.0, 3.0):
            high += buttons(rows, (39, 43.6, 48.2), x, "gilt", 0.8)
        for s in (-1, 1):  # peacoat: huge lapels, collar up round a roll-neck
            verts, sel = [], [q for q in rows if 47.5 < q[0] < 58.0]
            for q in sel:
                w = 0.75 * smooth(47, 54.5, q[0]) * (1 if q[0] < 55.4 else 0.7) + 0.05
                verts += [around(q, s * (0.02 + w * i), 0.3 + lift + 0.15 * math.sin(q[0] * 0.9 + s)) for i, lift in ((0, 0.05), (0.5, 0.8), (1, 0.45))]
            high.append(thicken(make("lapel", verts, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(len(sel) - 1) for j in (0, 1)], "peacoat"), 0.4))
        high += neckwear([collar((57.0, 6.6, 5.0, 5.8, -0.4), POPPED, "peacoat", 0.75, 0.7, 5, 0, 0.45), panel(trunk(((56.4, 5.0, 4.8, 4.8), (57.6, 5.1, 5.0, 5.0), (59.0, 4.4, 4.5, 4.6), (60.0, 3.8, 4.0, 4.0)), "shirt", 14, 0.7, 0.1), 70)])
        # A coil of rope over one shoulder and a meat hook on his belt.
        for q in range(3):
            high.append(panel(tube([on(rows, 46.5 + q * 0.9 + 9.4 * math.sin(t), t, 1.0) for t in (math.tau * i / 32 for i in range(33))], 0.72, "canvas", exact=6), 80))
        hang = on(rows, 38.5, -1.2, 1.6)
        low += [circle(hang + V(0, -6, 0), 3.2, 0.42, "chrome", 180, 430, 14, 6), turned(hang + V(0, -3, 0), hang + V(0, 2, 0), [(0, 0.5), (0.3, 1.0), (1.2, 0.8), (3.8, 0.8), (4.4, 1.0), (5, 0.7)], "wood", 10), belt(rows, 38.0, 40.2, 0.8)]
        # Woollen hat, ribbed, slouched to the back.
        rib = lambda a: 0.16 * (1 if math.sin(a * 16) > 0 else -0.4)
        headgear += [panel(loft([[around((y, w, f, b, z), a, rib(a)) for a in (math.tau * i / 48 for i in range(48))] for y, w, f, b, z in ((66.0, 5.2, 5.6, 6.0, -0.2), (66.5, 5.6, 6.0, 6.4, -0.2), (68.6, 5.6, 6.0, 6.4, -0.2), (69.1, 5.1, 5.5, 5.9, -0.2))], "wool", 0), 40),
                     panel(trunk(((68.4, 5.0, 5.4, 5.8, -0.3), (71.0, 5.0, 5.1, 6.0, -0.7), (73.2, 3.9, 3.6, 5.2, -1.6), (74.6, 1.8, 1.5, 2.8, -3.0)), "wool", 20, 0.8, 0.28, 2), 60)]
        headgear += [panel(tube([(1.5, 60.9, 5.0), (2.5, 60.5, 6.8), (3.0, 60.5, 8.0)], [0.3, 0.3, 0.28], "enamel", exact=7), 60), blob((3.04, 60.5, 8.2), 0.31, "glow_fire", 6)]
    elif kind == "hoa":
        # A plate carrier over the polo shirt, pouches for pens, and the bylaws on a clipboard.
        plate = tuple((y, w + 0.9, f + 1.3, b + 1.3, *z) for y, w, f, b, *z in k["body"][2:5])
        carrier = [panel(o, 50) for o in (trunk(((41.5, 9.1, 6.7, 7.1), *plate[:2], (54.2, 10.2, 6.8, 7.8)), "vest", 26, 1.2, square=0.7),)]
        high += carrier + [strap(rows, [(53, s * 0.62), (56.6, s * 0.95), (57.6, s * 1.6), (56.4, s * 2.3), (53, s * 2.6)], "vest", 1.7, 0.7) for s in (-1, 1)] + neckwear([collar((57.0, 5.6, 4.4, 5.2, -0.4), FOLDED, "polowhite", 0.35, 0.2, 2)])
        for x in (-4.6, -1.5, 1.6, 4.7):
            q = on(rows, 43.6, math.atan2(x, 6), 1.6)
            high += [chamfer(box(q, (2.7, 4.6, 1.7), "vest", rot=ry(x * 5), edge=0), 0.3, 1), chamfer(box(q + V(0, 1.9, 0.2), (2.9, 1.4, 1.9), "webbing", rot=ry(x * 5), edge=0), 0.25, 1)]
        high += [rod([(*(on(rows, 45.4, 0.75, 2.0) + V(0.4 * j, dy, 0)), 0.22) for dy in (0, 2.6)], mat, 6) for j, mat in ((-1, "red"), (0, "gilt"), (1, "paint_blue"))]
        marks += [stamp(text("HOA", 40, 0.5), shape.torso((0, 50.4, 9)), (-1, 0, 0), (0, 1, 0), 8.5, (0.72, 0.62, 0.3), 9, worn=0.1), stamp(text("HOA", 40, 0.5), shape.torso((0, 50, -9)), (1, 0, 0), (0, 1, 0), 12, (0.72, 0.62, 0.3), 9, worn=0.1)]
        hang = on(rows, 38.5, -1.35, 1.8)
        low += [belt(rows, 39.6, 41.4, 0.6), box(hang + V(0, -3, 0), (0.6, 11, 8), "wood", rot=ry(10), edge=0.1), box(hang + V(-0.5, -3.2, 0), (0.4, 9.6, 7), "enamel", rot=ry(10), edge=0.05), box(hang + V(-0.7, 2.0, 0), (0.7, 1.2, 3), "chrome", rot=ry(10), edge=0.1)]
        hat = [panel(loft([[around((y, w, f, b, z), math.tau * i / 28) for i in range(28)] for y, w, f, b, z in curve(((66.0, 5.6, 5.9, 6.6, -0.3), (69.0, 6.0, 6.3, 6.8, -0.3), (72.0, 5.4, 5.7, 6.2, -0.4), (74.0, 3.4, 3.7, 4.2, -0.6), (74.6, 1.2, 1.2, 1.6, -0.6)), 0.7)], "vest", 0), 60), trunk(((66.2, 5.9, 6.2, 6.9, -0.3), (67.0, 6.0, 6.3, 7.0, -0.3)), "webbing", 26, 0.8)]
        hat += [chamfer(box((0, 71.2, 5.9), (2.6, 2.4, 1.6), "darksteel", rot=rx(-20), edge=0), 0.3, 1)]
        headgear += [moved(o, rot=rx(-4), about=(0, 68, 0)) for o in hat] + [panel(tube([(s * 4.9, 66.6, 0.8), (s * 4.3, 62.6, 1.6), (s * 2.0, 58.9, 3.6), (0, 58.2, 4.3)], [(0.4, 0.2)] * 4, "webbing", exact=6), 60) for s in (-1, 1)]
        for s in (-1, 1):  # mirrored glasses, naturally
            headgear += [panel(hull([(s * x, y, z) for x, y, z in ((0.5, 65.9, 5.75), (3.6, 66.0, 4.7), (3.4, 64.3, 4.75), (1.1, 63.9, 5.65), (0.5, 65.9, 5.35), (3.6, 66.0, 4.3), (3.4, 64.3, 4.35), (1.1, 63.9, 5.2))], "chrome", 0.12), 50), rod([(s * 3.5, 65.6, 4.6, 0.16), (s * 4.7, 65.6, 0.4, 0.16)], "gilt", 5)]
    else:
        # An oilskin to the shins, hanging in deep folds, and a sou'wester.
        verts, n, m = [], 45, 9
        for j in range(m):
            t = j / (m - 1)
            for i in range(n):
                a = lerp(-0.1, math.tau - 0.02, i / (n - 1))
                fold = (0.12 + 1.15 * t) * (1 - 2 * abs(math.sin(a * 3.5 + 0.4)) ** 0.8)
                if kind == "nightie":
                    a = math.tau * i / (n - 1)
                    fold = (0.12 + 1.15 * t) * (1 - 2 * abs(math.sin(a * 3.5)) ** 0.8)
                if kind == "robe":  # hangs open over the pyjamas
                    a = lerp(0.3 + 0.2 * t, math.tau - 0.3 - 0.2 * t, i / (n - 1))
                verts.append(around((lerp(41.5, 13 if kind == "nightie" else 19 if kind == "robe" else 15.5, t) + (0.8 * math.sin(i * 0.9) if j == m - 1 else 0), 8.0 + 4.6 * t, 6.0 + 4.4 * t, 5.8 + 5.0 * t, -0.4 * t), a, fold))
        skirt = thicken(make("skirt", verts, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)], top), 0.5)

        def tails(q):
            w = 0.9 * smooth(37, 24, q.y)
            l, f = smooth(3, -3, q.x), smooth(-3, 3, q.z)
            return {"Hips": 1 - w, "ThighL": w * l * f, "ThighR": w * (1 - l) * f, "TailBL": w * l * (1 - f), "TailBR": w * (1 - l) * (1 - f)}  # the front is buttoned, so the knees carry it
        parts.append(bind(skirt, tails))
    if kind == "robe":
        for s in (-1, 1):  # quilted lapels, all the way down
            sel, verts = [q for q in rows if 40 < q[0] < 58], []
            for q in sel:
                verts += [around(q, s * (0.05 + 0.34 * smooth(40, 56, q[0]) + w), 0.35 + lift) for w, lift in ((0, 0.1), (0.2, 0.6), (0.4, 0.2))]
            high.append(thicken(make("lapel", verts, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(len(sel) - 1) for j in (0, 1)], "coat"), 0.45))
        low += [belt(rows, 40.4, 42.0, 0.6, "coat"), panel(tube([on(rows, 41, 0.3, 1.0), on(rows, 39, 0.34, 1.8) + V(0, -2, 0), on(rows, 38, 0.4, 2.2) + V(0.4, -9, 0)], [0.6, 0.55, 0.7], "coat", exact=6), 60)]
        high += neckwear([collar((57.2, 5.6, 4.4, 5.2, -0.4), ((0, 0), (1.4, 0.3), (2.0, 1.0), (0.8, 1.7), (-0.8, 2.1)), "coat", 0.5, 0.3, 3)])
        headgear += moustache(hair, 2.6, 0.4, 0.75) + [lock([(q * 1.3, 70.6, -1.5), (q * 1.6 + 0.6, 73.4, -0.5), (q * 1.9 + 2.0, 74.0, 1.0)], 0.5, hair) for q in (-1, 0, 1)]
    elif kind == "nightie":
        high += neckwear([collar((57.2, 5.0, 3.9, 4.6, -0.3), ((0, 0), (0.8, 0.5), (0.4, 1.3), (-0.6, 2.0)), "polowhite", 0.2, 0.7, 6)])
        dome = curve(((64.0, 4.9, 3.6, 5.7, -0.3), (67.5, 5.2, 5.2, 6.0, -0.2), (70.6, 4.6, 4.7, 5.4, -0.3), (72.4, 2.6, 2.6, 3.2, -0.4), (72.8, 0.8, 0.8, 1.0, -0.4)), 0.8)
        headgear.append(panel(loft([[around(q, math.tau * i / 24) for i in range(24)] for q in dome if q[0] > 66.8], hair, 0), 60))
        for y, n_, r in ((68.2, 9, 1.35), (71.0, 6, 1.3), (73.0, 2, 1.25)):  # still in her curlers
            for i in range(n_):
                a = (i / max(1, n_ - 1) * 2 - 1) * 2.5 if n_ > 2 else (0.3, math.pi)[i]
                p_ = around(min(dome, key=lambda q: abs(q[0] - min(y, 72))), a, 0.5)
                side_ = V(math.cos(a), 0, -math.sin(a))
                headgear.append(panel(turned(p_ - side_ * 1.5, p_ + side_ * 1.5, [(0, r * 0.7), (0.1, r), (2.9, r), (3.0, r * 0.7)], "curler", 10), 50))
    if kind == "fisher":
        sel = [q for q in rows if 40 < q[0] < 58]
        high += [thicken(make("placket", [around(q, a, 0.45) for q in sel for a in (-0.16, 0.04, 0.24)], [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(len(sel) - 1) for j in (0, 1)], "slicker"), 0.4)] + buttons([(q[0], *(e + 0.6 for e in q[1:4]), q[4]) for q in rows], (43, 47.6, 52.2), 0.2, "gunmetal", 0.75)
        high += neckwear([collar((57.0, 6.2, 4.4, 5.4, -0.4), FOLDED, "slicker", 0.4, 0.5, 4, 0, 0.45)]) + [belt(rows, 40.6, 42.2, 0.55, "canvas")]
        # A line strung across him with today's catch: ears and fingers on fish hooks.
        high.append(panel(tube([on(rows, y, a, 0.7) for y, a in ((55.8, -1.2), (53.4, -0.75), (50.4, -0.3), (47.8, 0.2), (45.6, 0.7), (44, 1.2))], 0.24, "black", exact=5), 80))
        for y, a, what in ((53.6, -0.8, "f"), (51.0, -0.4, "e"), (48.4, 0.1, "f"), (46.0, 0.62, "f")):
            x, y, z = on(rows, y, a, 0.9)
            high.append(circle((x, y - 0.8, z), 0.7, 0.13, "chrome", 0, 300, 8, 5))
            if what == "f":
                high += [panel(tube([(x, y - 1.2, z + 0.5), (x, y - 2.8, z + 0.55), (x + 0.1, y - 4.2, z + 0.5), (x + 0.15, y - 4.9, z + 0.45)], [0.62, 0.62, 0.52, 0.2], "deadskin", exact=8), 80), blob((x, y - 1.1, z + 0.5), (0.6, 0.35, 0.6), "gore", 7)]
            else:
                high += [panel(hull([(x + dx, y - 1 + dy, z + dz) for dx, dy, dz in ((-1.1, -0.2, 0.2), (0.9, -0.1, 0.3), (1.2, -1.6, 0.4), (-0.7, -2.2, 0.4), (0.2, -3.0, 0.4), (-0.9, -0.9, 0.9), (0.9, -1.2, 0.9))], "deadskin"), 70)]
        headgear += [panel(loft([[around((y, w, f, b, z), math.tau * i / 24) for i in range(24)] for y, w, f, b, z in curve(((67.0, 5.2, 5.6, 5.8, -0.2), (70, 5.0, 5.4, 5.7, -0.3), (73, 3.9, 4.2, 4.6, -0.6), (74.4, 1.6, 1.8, 2.0, -0.8)), 0.8)], "slicker", 0), 60)]
        rim = []
        for r, y in ((5.0, 67.3), (6.8, 66.6), (8.8, 65.6)):  # turned up in front, long down the neck
            q = (r - 5) / 3.8
            rim += [V(math.sin(a) * r, y - 2.6 * q * max(0, -math.cos(a)) + 2.0 * q * max(0, math.cos(a)) + 0.4 * q * math.sin(a * 3 + 1), math.cos(a) * (r + (3.2 * q if math.cos(a) < 0 else -0.6 * q)) - 0.2) for a in (math.tau * i / 28 for i in range(28))]
        hat = make("rim", rim, [(j * 28 + i, j * 28 + (i + 1) % 28, (j + 1) * 28 + (i + 1) % 28, (j + 1) * 28 + i) for j in range(2) for i in range(28)], "slicker")
        if sum(q.normal.z for q in hat.data.polygons) < 0:
            hat.data.flip_normals()
        mod = hat.modifiers.new("thick", "SOLIDIFY")
        mod.thickness = 0.45
        activate(hat)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        headgear += [panel(hat, 60), *moustache(hair, 4.3, 2.6, 0.8)]
        headgear += [lock([(x * 4.3, 66, 1.6), (x * 4.9, 63.4, 1.9), (x * 4.2, 60.6, 2.2)], 0.95, hair) for x in (-1, 1)]
    parts += bind(low, "Hips") + bind(high, "Chest") + bind(headgear, "Head")
    face = head(skin, k["look"], hair=hair)
    w = k["look"]["top"]
    # Hair showing under the hat.
    parts += [bind(shell(((62.6, 4.5 * w, 4.6, 4.9, -0.1), (65, 4.9 * w, 4.9, 5.5, -0.1), (68.4, 4.9 * w, 4.9, 5.7, -0.1)), lambda y: 1.66 if y > 64 else 1.95, hair, 0.5, 22, 1.2, lambda y, a: 0.22 * math.sin(a * 11) * (y < 65.5)), "Head")]
    flesh = dict(rotten=False, skin=skin)
    hands = Hand(grip, -up, -along + side * 0.4, side, (1.1, 0.95), rw, rw + (rw - grip), sweep=(235, 245, 245, 235), start=60, scale=1.3, index=[grip + side * 1.2 + up * 1.6 + along * 0.2, grip + side * 1.35 + up * 1.75 + along * 1.6, grip + side * 0.95 + up * 1.65 + along * 2.6, grip + side * 0.4 + up * 1.5 + along * 3.2]).build(name + " right", 800, None, **flesh)
    hands += Hand(fore, -along, -up, side, (1.6, 1.5), lw, lw + (lw - fore) * 1.4, sweep=(150, 155, 155, 150), start=42, thumb=(-60, -128), scale=1.3).build(name + " left", 800, None, **flesh)
    bind(fixed([*gun, *hands]), "Chest")
    assemble(name, [*parts, *face, *hands, *gun], shape, marks, k["stand"])


# ---- dummy and gibs ----

def dummy():
    """A practice target: a dead man's shirt stuffed with straw, with his heart painted where it ought to be."""
    parts = [chamfer(box((0, 20, -0.5), (4.4, 40, 4.4), "wood", edge=0), 0.5, 1), chamfer(box((0, 1.6, 0), (36, 3.2, 6), "wood", edge=0), 0.5, 1), chamfer(box((0, 1.4, 0), (6, 2.8, 36), "wood", edge=0), 0.5, 1), chamfer(box((0, 54.5, -1), (52, 3.4, 3.4), "wood", rot=rz(-3), edge=0), 0.45, 1)]
    parts += [chamfer(box((0, 9, z), (3.2, 19, 3.2), "wood", rot=rx(40 * (1 if z < 0 else -1)), edge=0), 0.4, 1) for z in (-7, 7)]
    shirt = trunk(((25, 8.6, 6.4, 6.0), (29, 11.6, 8.4, 7.2), (36, 11.2, 8.8, 7.4), (46, 11.8, 8.4, 7.4), (54, 12.6, 7.2, 6.8), (58, 9.0, 5.4, 5.4), (60.5, 4.4, 3.8, 3.8)), "shirt", 20, 2, 0.4, 2)
    parts += [shirt, trunk(((26.6, 10.4, 7.6, 7.0), (27.8, 10.8, 7.9, 7.3), (28.8, 11.2, 8.2, 7.3)), "canvas", 14, 0.8)]
    rng = random.Random(4)

    def straw(at, way, n, long):
        out = []
        for _ in range(n):
            d = (V(*way) + V(rng.uniform(-0.6, 0.6), rng.uniform(-0.5, 0.5), rng.uniform(-0.6, 0.6))).normalized()
            q = V(*at) + V(rng.uniform(-1.6, 1.6), rng.uniform(-1, 1), rng.uniform(-1.6, 1.6))
            out.append(tube([q, q + d * long * rng.uniform(0.6, 1.1)], [0.42, 0.16], "crate", exact=4))
        return out
    for s_ in (-1, 1):
        d = -3 * math.radians(1) * s_ * 17
        parts += [sleeve([(s_ * 8, 55.5, -0.5), (s_ * 13, 54.9 + d * 0.8, -0.8), (s_ * 18, 54.0 + d, -1.0), (s_ * 22.5, 53.6 + d * 1.2, -1.0)], [4.6, 4.8, 4.2, 3.4], "shirt", 12, 0.5, s_), panel(tube([(s_ * 21.4, 53.7 + d * 1.2, -1), (s_ * 22.6, 53.6 + d * 1.2, -1)], [3.9, 3.8], "canvas", exact=10), 60)]
        parts += straw((s_ * 23, 53.4 + d * 1.2, -1), (s_ * 1, -0.5, 0), 11, 5.5)
    parts += straw((0, 26, 0), (0, -1, 0), 16, 6)
    # A flour-sack head on a crooked neck: button eye, crossed-out eye, sewn mouth.
    sack = trunk(((58.5, 5.4, 4.8, 4.8), (60.4, 3.6, 3.4, 3.4), (62.2, 5.4, 5.2, 5.0), (67, 7.2, 6.8, 6.6), (72.5, 6.6, 6.2, 6.4), (76.0, 3.6, 3.4, 3.6), (77.4, 1.8, 1.6, 1.8), (80.5, 3.0, 2.0, 2.2)), "canvas", 18, 1.1, 0.25, 1)
    face = [sack, panel(tube([around((60.6, 3.7, 3.5, 3.5), math.tau * k / 14, 0.15) for k in range(15)], 0.55, "crate", exact=6), 80), panel(tube([around((77.2, 1.9, 1.7, 1.9), math.tau * k / 10, 0.15) for k in range(11)], 0.4, "crate", exact=6), 80)]
    face += [turned((2.8, 69.4, 5.8), (3.0, 69.5, 7.2), [(0, 1.5), (0.9, 1.45), (1.1, 1.1), (0.8, 0.7)], "black", 12)] + [panel(tube([(-2.8 + u * 1.3, 69.4 + v * 1.3, 6.5), (-2.8, 69.4, 7.0), (-2.8 - u * 1.3, 69.4 - v * 1.3, 6.4)], 0.28, "black", exact=5), 80) for u, v in ((1, 1), (1, -1))]
    face += [panel(tube([(x, 65.6 - 0.06 * x * x * -1 - 0.6, 7.0 - 0.07 * x * x) for x in (-3.6, -1.8, 0, 1.8, 3.6)], 0.2, "black", exact=5), 80)] + [tube([(x, 65.9 + 0.06 * x * x, 7.05 - 0.07 * x * x), (x + 0.2, 64.2 + 0.06 * x * x, 7.05 - 0.07 * x * x)], 0.17, "black", exact=5) for x in (-3, -1.5, 0, 1.5, 3)]
    for o in face:
        moved(o, rot=rz(-9), about=(0, 60, 0))
    body = join(parts + face, "Dummy")
    h, w = 96, 96
    y, x = np.mgrid[0:h, 0:w]
    u, v = (x - 47.5) / 25, (52 - y) / 25
    heart_ = np.clip(-((u * u + v * v - 1) ** 3 - u * u * v ** 3) * 30, 0, 1)
    ring_ = np.clip(3.0 - np.abs(np.hypot(x - 47.5, y - 47.5) - 43), 0, 1)
    bake([body], os.path.join(MODELS, "Dummy"), 512, 0.35, 6, [stamp(np.maximum(heart_, ring_), (0, 44, 8), (-1, 0, 0), (0, 1, 0), 15, (0.55, 0.06, 0.05), 5)])
    preview("Dummy", [body], ((-0.5, 0.15, 1), (1, 0.2, 0.25), (0.4, 0.2, -1)), 640, 1.0, ground=True)
    export([body], "Dummy")
    save_blend("Dummy")


def gibs():
    """What's left: lumps with a bone through them, a rack of ribs, a boot with the foot in, an arm."""
    rng = random.Random(9)

    def meat(name, size, bones=1):
        lumps = [blob((rng.uniform(-1, 1) * size * 0.45, rng.uniform(-1, 1) * size * 0.35, rng.uniform(-1, 1) * size * 0.45), size * rng.uniform(0.5, 0.75), "wound", 8, k, 0.12) for k in range(4)]
        body = panel(fuse(lumps, name, size * 0.1, 260, 3, "wound", displace=size * 0.12), 180)
        extras = [blob(V(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)).normalized() * size * 0.62, size * 0.26, "fat", 7) for _ in range(2)]
        for _ in range(bones):
            d = V(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)).normalized()
            extras += bone(d * -size * 0.3, d * size * 1.35, size * 0.17)
        return join([body, *extras], name)
    pieces = {f"Meat{i}": meat(f"Meat{i}", s, b) for i, (s, b) in enumerate(((3.0, 0), (4.2, 1), (5.2, 2), (2.2, 0)))}
    ribs = [panel(fuse([blob((0, y, -0.8), (3.4 - 0.1 * y, 2.2, 2.4), "wound", 8) for y in (-3.4, -1, 1.4, 3.6)], "torso", 0.6, 300, 3, "wound", displace=0.7), 180)]
    ribs += [turned((0, y + 0.8, -3.0), (0, y - 0.8, -3.0), [(0, 0.7), (0.15, 0.95), (0.8, 0.7), (1.45, 0.95), (1.6, 0.7)], "bone", 7) for y in (4.6, 2.7, 0.8, -1.1, -3.0, -4.9)]
    for k in range(4):
        for x in (-1, 1):
            y, short = 3.8 - k * 2.3, 0.55 if (k, x) in ((1, 1), (3, -1)) else 1
            pts = [V(0, y, -3.0), V(x * 3.2, y + 0.3, -2.4), V(x * 4.9, y - 0.4, 0.2), V(x * 3.9, y - 1.3, 3.0), V(x * 1.4, y - 1.8, 4.2)]
            ribs.append(panel(tube(pts[:3] if short < 1 else pts, [(0.42, 0.62)] * (2 if short < 1 else 4) + [(0.12, 0.2) if short < 1 else (0.36, 0.5)], "bone", exact=6), 75))
    pieces["Ribs"] = join(ribs, "Ribs")
    shaft, foot, laces = boot(0)
    stump = [trunk(((9.6, 2.9, 3.0, 3.0, -0.7), (12.2, 2.6, 2.7, 2.7, -0.7), (13.0, 2.0, 2.1, 2.1, -0.7), (13.3, 1.0, 1.0, 1.0, -0.7)), "wound", 10, 0.9, 0.2), *bone((0, 9, -0.8), (0, 16.2, -0.3), 0.75), blob((1.3, 13.1, -1.4), 0.7, "fat", 7)]
    pieces["Boot"] = moved(join([*shaft, *foot, *laces, *stump], "Boot"), by=(0, -5, 0))
    glove = Hand((0, 0, 0), (1, 0, 0), (0, -0.4, -1), (0, 1, 0), (1.4, 1.4), (0, -1, -4), (0, -1, -9), sweep=(120, 130, 125, 115), start=40).build("gib hand", 700, None, rotten=False, skin="human_a")
    glove += [panel(tube([(0, -1, -4.6), (0, -1, -6), (0, -1, -9.6)], [1.9, 2.1, 2.3], "moss", exact=10), 60), panel(tube([(0, -1, -9.3), (0, -1, -10.4), (0, -1, -10.8)], [2.0, 1.7, 0.8], "wound", exact=9), 75), *bone((0, -1, -9), (0.2, -0.8, -13.4), 0.5)]
    pieces["Arm"] = moved(join(glove, "Arm"), by=(0, 0, 5))
    objs = list(pieces.values())
    for i, o in enumerate(objs):
        o.location.x = i * 15
    bake(objs, os.path.join(MODELS, "Gibs"), 512, 0.15, 2, [], 0.3, dusty=False)
    preview("Gibs", objs[:4], ((0, 0.5, -1),))
    preview("GibsB", objs[4:], ((0, 0.5, -1), (0.4, 0.4, 1)))
    for o in objs:
        o.location.x = 0
    export(objs, "Gibs")
    save_blend("Gibs")


ALL = {
    "zombie": zombie,
    "hunter_a": lambda: hunter("HunterA", "butcher", "human_a", "hair_brown"),
    "hunter_b": lambda: hunter("HunterB", "soldier", "human_b", "hair_dark"),
    "hunter_c": lambda: hunter("HunterC", "docker", "human_c", "hair_dark"),
    "hunter_d": lambda: hunter("HunterD", "fisher", "human_a", "hair_blond"),
    "neighbour_a": lambda: hunter("HunterE", "robe", "human_a", "hair_grey"), "neighbour_b": lambda: hunter("HunterF", "grill", "human_a", "hair_brown"),
    "neighbour_c": lambda: hunter("HunterG", "nightie", "human_b", "hair_dark"), "association": lambda: hunter("HunterH", "hoa", "human_a", "hair_blond"),
    "dummy": dummy, "gibs": gibs,
}
