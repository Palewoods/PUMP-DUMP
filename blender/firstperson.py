"""What the player holds, in front of the eye: where each weapon sits, its kick and its reload, written down for the
game to play back on the real models (unity/Assets/Models/<name>.json), and pictures of how that looks.

    blender -b -P blender/build.py -- v_shotgun
"""
import json

from lib import *
from mathutils import Quaternion
from hands import TO_BLENDER, bump, open_model, place, span, turn
from variants import CLIP, COMPLAINT, CORD_ARM, DRUM, FLARE_HINGE, IRON, PULLED_AT, WELL
from weapons import ACROSS, CRANE, CYLINDER, HINGE, MAG, QUAD_HINGE, RAISED, ROCKET_ARM, SWUNG, TIPPED, WARHEAD_ARM

STEPS = 90  # poses to a reload; the game slides between them
MODELS_OUT = os.path.join(ROOT, "unity", "Assets", "Models")
LENS = 58  # degrees up and down; the game's camera for held things has the same


def flat(m):
    """A pose as the game wants it: where it is (3), and how it's turned (a quaternion, x y z w)."""
    at, q, _ = m.decompose()
    return [round(v, 4) for v in (*at, q.x, q.y, q.z, q.w)]


def put(objs, whole, pieces, hidden):
    for n, o in objs.items():
        m = whole @ pieces.get(n, Matrix.Identity(4))
        o.matrix_world = TO_BLENDER @ m @ TO_BLENDER.inverted() @ Matrix.Translation(o["home"])
        o.hide_render = n in hidden


def look(name, objs, shots):
    """Pictures from the eye, under a low sun, side by side."""
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            pass
    world = scene.world = bpy.data.worlds.new("dusk")
    world.use_nodes = True
    back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    back.inputs[0].default_value, back.inputs[1].default_value = (0.2, 0.17, 0.2, 1), 1.0
    for o in [o for o in scene.objects if o.type in ("LIGHT", "CAMERA")]:
        bpy.data.objects.remove(o)
    for direction, energy, colour in (((-0.5, 1.0, -0.5), 3.2, (1, 0.82, 0.6)), ((1, 0.4, 0.8), 1.2, (0.6, 0.7, 1))):
        light = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        light.data.energy, light.data.color = energy, colour
        light.rotation_euler = B(direction).to_track_quat("Z", "Y").to_euler()
        scene.collection.objects.link(light)
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    cam.data.sensor_fit, cam.data.angle = "VERTICAL", math.radians(LENS)
    cam.data.clip_start = 0.1
    cam.rotation_euler = (-B((0, 0, 1))).to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y, scene.render.film_transparent = 640, 360, False
    scene.view_settings.view_transform = "Standard"
    strip = []
    for pose in shots:
        put(objs, *pose)
        path = os.path.join(bpy.app.tempdir, "look.png")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path)
        px = np.empty(640 * 360 * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        strip.append(px.reshape(360, 640, 4))
    across = 4 if len(strip) > 2 else len(strip)
    strip += [np.zeros_like(strip[0])] * (-len(strip) % across)
    rows = [np.concatenate(strip[i:i + across], 1) for i in range(0, len(strip), across)][::-1]
    sheet = np.concatenate(rows, 0)
    img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0])
    img.pixels.foreach_set(sheet.ravel())
    img.filepath_raw, img.file_format = os.path.join(PREVIEWS, name + "Held.png"), "PNG"
    img.save()


def mix(a, b, t):
    """Part of the way from one pose to another."""
    (p, q, s), (u, v, _) = a.decompose(), b.decompose()
    return Matrix.Translation(p.lerp(u, t)) @ q.slerp(v, t).to_matrix().to_4x4() @ Matrix.Scale(s.x, 4)


def load(name):
    objs = {n: o for n, o in open_model(name).items() if o.type == "MESH"}
    for o in objs.values():
        o["home"] = o.location.copy()
    return objs


def write(name, **poses):
    with open(os.path.join(MODELS_OUT, name + ".json"), "w") as file:
        json.dump(poses, file)


def clips(name, objs, pose):
    """How far each hand sinks into anything solid during a reload, and when. A hand may dent what it's gripping, but
    must never pass through the gun."""
    skin, solid = {}, {}
    for n, o in objs.items():
        home, me = Vector(o["home"]), o.data
        tag = me.attributes.get("hand")
        is_hand = [d.value > 0.5 for d in tag.data] if tag else [False] * len(me.vertices)
        skin[n] = [me.vertices[i].co + home for i in range(0, len(is_hand), 3) if is_hand[i]]
        faces = [tuple(p.vertices) for p in me.polygons if not is_hand[p.vertices[0]]]
        solid[n] = BVHTree.FromPolygons([v.co + home for v in me.vertices], faces) if faces else None
    worst = {}
    for k in range(STEPS + 1):
        t = k / STEPS
        pieces, gone = pose(t)
        at = {n: TO_BLENDER @ pieces.get(n, Matrix.Identity(4)) @ TO_BLENDER.inverted() for n in objs}
        for a in objs:
            if a in gone or a == "Frame" or not skin[a]:
                continue
            for b, tree in solid.items():
                if b == a or b in gone or tree is None:
                    continue
                m = at[b].inverted() @ at[a]
                for p in skin[a]:
                    q = m @ p
                    hit, normal, _, d = tree.find_nearest(q, 2.5)
                    if hit and (q - hit).dot(normal) < -0.7 * d and d > 0.2:
                        worst.setdefault((a, b), {}).setdefault(k, []).append(d)
    for (a, b), frames in worst.items():
        print("CLIP", name, a, "in", b, " ".join(f"{k / STEPS:.2f}:{max(ds):.1f}x{len(ds)}" for k, ds in frames.items()))


# Every reload is the same three efforts at the same three moments, so they feel like one man's hands: he flicks it
# open, slams the load in, and snaps it shut. In between it never stops: each effort swings the gun into the next.
OPEN, LOAD, SHUT = 0.15, 0.5, 0.8
DOWN = 0.2  # when the revolver, lifted first, is flicked open
PULLED = 0.74  # when the rifle's handle hits the back of its slot


def flow(keys, t):
    """Through every (when, pose) in one smooth sweep, never stopping at any."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    i = next(i for i in range(len(keys) - 1) if t < keys[i + 1][0])
    near = [keys[max(0, min(len(keys) - 1, i + k))] for k in (-1, 0, 1, 2)]
    when, rows = [k[0] for k in near], []
    for _, m in near:
        at, q, _ = m.decompose()
        q = np.array(q)
        rows.append(np.array([*at, *(q if not rows or q @ rows[-1][3:] >= 0 else -q)]))
    span_ = when[2] - when[1]
    leave = (rows[2] - rows[0]) / (when[2] - when[0]) if i > 0 else rows[0] * 0
    arrive = (rows[3] - rows[1]) / (when[3] - when[1]) if i < len(keys) - 2 else rows[0] * 0
    u = (t - when[1]) / span_
    v = (2 * u ** 3 - 3 * u ** 2 + 1) * rows[1] + (u ** 3 - 2 * u ** 2 + u) * span_ * leave + (3 * u ** 2 - 2 * u ** 3) * rows[2] + (u ** 3 - u ** 2) * span_ * arrive
    return Matrix.Translation(v[:3]) @ Quaternion(v[3:]).normalized().to_matrix().to_4x4()


def heft(path, blows, seconds, steps=STEPS):
    """Poses of something with weight, following `path`: it lags, swings past and settles, and its turning trails its
    moving. A blow, (when, (right, up, forward, pitch, yaw, roll)), is a shove in inches and degrees a second."""
    fine = 12
    dt = seconds / steps / fine
    at, q, _ = path(0).decompose()
    going, spin, out, due = Vector(), Vector(), [], sorted(blows)
    for k in range(steps * fine + 1):
        t = k / (steps * fine)
        while due and due[0][0] <= t:
            _, (x, y, z, pitch, yaw, roll) = due.pop(0)
            going += V(x, y, z)
            spin += V(-pitch, yaw, -roll)
        if k % fine == 0:
            m = Matrix.Translation(at) @ q.to_matrix().to_4x4()
            # Home by the end, or it would jump when the reload's over.
            out.append(mix(m, path(1), span(t, 0.9, 1)))
        # Reaching ahead a little makes up for how far it trails.
        to, turned_, _ = path(min(1, t + 0.05 / seconds)).decompose()
        going += ((to - at) * 520 - going * 27) * dt
        at = at + going * dt
        off = turned_ @ q.inverted()
        if off.w < 0:
            off.negate()
        axis, angle = off.to_axis_angle()
        spin += (axis * math.degrees(angle) * 330 - spin * 19) * dt
        if spin.length > 1e-6:
            q = (Quaternion(spin.normalized(), math.radians(spin.length * dt)) @ q).normalized()
    return out


def whip(t, a, b, bounce=0.2):
    """0 to 1 between `a` and `b`, slow off the mark and fastest as it arrives, then a rattle against the stop."""
    if t <= a:
        return 0
    if t < b:
        return ((t - a) / (b - a)) ** 2.6
    v = (t - b) / 0.04
    return 1 - bounce * math.exp(-0.9 * v) * abs(math.sin(1.5 * v))


def held(x, y, z, pitch=0, yaw=0, roll=0):
    """Where the gun is, from the eye, and how it's turned."""
    return place((x, y, z), turn(pitch, yaw, roll))


def weapon(name, base, seconds, path, reload_pose, muzzle, blows, over, hidden=(), kick=(6, 0.4, 2.4), scale=1.0, flash=15, opens=OPEN, knocks=(-1.1, -0.7, 1.2), more=()):
    """`path`: (when, pose) of the whole gun through its reload, `base` before and after. `reload_pose(t)`: (its pieces'
    poses, which are out of sight, how loose each is). A loose hand (1) moves with the player, not with the gun:
    `over` is where the gun was when its arm was modelled. `blows`: the shoves. `more`: (when, knock, sound) of any more."""
    objs = load(name)
    gun = heft(lambda t: flow([(0, base), *path, (0.9, base), (1, base)], t), blows, seconds)

    def whole(t):
        pieces, gone, loose = reload_pose(t)
        m = gun[round(t * STEPS)]
        for n, w in loose.items():
            if w > 0:
                rest = base if n == "ForeHand" else over
                pieces[n] = mix(pieces[n], m.inverted() @ rest @ pieces[n], w)
        return m @ Matrix.Scale(scale, 4), pieces, gone
    poses = []
    for k in range(STEPS + 1):
        m, pieces, gone = whole(k / STEPS)
        poses.append({"whole": flat(m), "pieces": [{"name": n, "at": flat(pieces.get(n, Matrix.Identity(4))), "gone": n in gone} for n in objs]})
    clips(name, objs, lambda t: whole(t)[1:])
    # When each lands: how hard it knocks the view, and what you hear.
    hits = [{"at": opens, "knock": knocks[0], "sound": "Open", "empty": True}, {"at": LOAD, "knock": knocks[1], "sound": "Load", "empty": False}, {"at": SHUT, "knock": knocks[2], "sound": "Close", "empty": False}] + [{"at": at, "knock": knock, "sound": sound, "empty": False} for at, knock, sound in more]
    write(name, idle=flat(base), scale=scale, muzzle=list(muzzle), kick=list(kick), flash=flash, hidden=list(hidden), reload=poses, hits=hits)
    look(name, objs, [(base @ Matrix.Scale(scale, 4), {}, hidden), *(whole(k / 16) for k in range(1, 16))])


def arc(way, far, bow=(0, 0, 0), swing=(0, 0, 0)):
    """A hand `far` (1 all the way, 0 there) along `way`, bowed out to one side and swung from the elbow."""
    return place(V(*way) * far + V(*bow) * math.sin(math.pi * min(1, far)), turn(*(a * far for a in swing)))


def found(name):
    """The gun by itself, for finding in a level: no hands on it, and turning about its middle."""
    objs = load(name)
    keep = []
    for n, o in objs.items():
        tag = o.data.attributes.get("hand")
        hands = {i for i, d in enumerate(tag.data) if d.value > 0.5} if tag else set()
        if n.endswith("Hand") or n in ("Loader", "Shells", "Line", "Chain1", "Chain2") or n.startswith("Spent") or len(hands) == len(o.data.vertices):
            continue
        edit(o, lambda bm: bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in hands], context="VERTS"))
        keep.append(o)
    gun = join(keep, "Found" + name)
    corners = [gun.matrix_world @ Vector(c) for c in gun.bound_box]
    gun.location -= sum(corners, Vector()) / len(corners)
    preview("Found" + name, [gun])
    export([gun], "Found" + name, pictures=False)


def shotgun(name="Shotgun"):
    double = name == "Shotgun"
    hinge, base, muzzle = (HINGE, held(3.7, -4.6, 12.2, 2.5, -1.5), 31) if double else (QUAD_HINGE, held(3.9, -3.7, 15, 2.5, -1.5), 16.5)
    over = place((0.6, -1.4, 19.5), turn(6, -24, 27) @ turn(3, -15, 7))
    back = (over.to_3x3() @ rx(44)).transposed()

    def reload_pose(t):
        # Flicked down so hard the barrels drop by themselves, and up so hard they clap shut.
        barrels = place((0, 0, 0), rx(44 * whip(t, 0.08, OPEN, 0.3) * (1 - whip(t, SHUT - 0.07, SHUT, 0.12))), hinge)
        # The hand comes in along its own arm, behind the open breech, and drives them at it. It stops short of the gun;
        # the shells don't.
        come, push, leave = 1 - span(t, 0.2, 0.42), 1 - whip(t, 0.4, LOAD, 0), span(t, LOAD + 0.02, 0.72)
        # Up from below and to the left, never back past your eye: the elbow drops as it reaches.
        coming = arc(back @ V(-9, -17, 1), come, back @ (V(-2, 5, 6) if double else V(-1, 9, 10))) @ (back @ turn(38 * bump(come, 0, 1)) @ back.transposed()).to_4x4()
        shells = barrels @ place(V(0, 0.8 * min(1, push * 3), -4.6 * push)) @ coming
        hand = barrels @ place(V(-1, 1.6, 0) * bump(leave, 0, 0.6) + V(0, 0.8 * min(1, push * 3) + 0.5 * (1 - push), -max(4.6 * push, 2.1))) @ coming @ arc(back @ V(-12, -20, 2), leave, back @ V(-3, 2, 0))
        # Off a fore-end sideways; off an upright grip straight down over its end, and not back on until the barrels are shut.
        away = span(t, 0.0, 0.2) * (1 - (span(t, 0.6, SHUT - 0.02) if double else span(t, 0.66, SHUT + 0.08)))
        fore = arc((-7, -24, -6), away, (-5, 0, -2), (-15, 0, -35)) if double else arc((-3, -26, -9), away, (2, 0, 0))
        gone = [n for n, seen in (("Shells", 0.24 < t < SHUT), ("ShellHand", 0.24 < t < 0.67)) if not seen]
        return {"Barrels": barrels, "Shells": shells, "ShellHand": hand, "ForeHand": fore}, gone, {"Shells": span(come, 0.1, 0.7), "ShellHand": max(span(come, 0.1, 0.7), span(leave, 0.0, 0.3)), "ForeHand": span(away, 0.1, 0.8)}
    # Tossed up, cracked over a wrist and swung across to the left; dropped low to the right, and thrown shut on the way up.
    weapon(name, base, 1.15, [(0.07, held(4.6, -2.0, 11, 20, 4, -14)), (0.17, held(0.6, -5.0, 14.5, -16, -16, 22)), (0.31, held(-1.8, -0.4, 18, 20, -38, 44)), (0.46, over), (0.57, held(1.2, -4.0, 18, -2, -30, 20)),
                              (0.7, held(5.0, -7.2, 12.5, -26, -4, -16)), (0.8, held(3.6, -1.0, 11.5, 24, 3, -24))], reload_pose, (0, 0.1, muzzle),
           [(OPEN, (0, -50, 20, -420, -40, 160)), (LOAD, (10, -30, 60, -230, 0, 90)), (SHUT, (0, 60, -45, 460, 30, -260))], over, ("Shells", "ShellHand"), kick=(11, 0.9, 5), flash=19)


def revolver():
    base = held(2.9, -3.5, 12.6, 2, -2)
    over = place((1.4, 0.2, 16.0), TIPPED)
    back = TIPPED.transposed()
    spent = [f"Spent{k}" for k in range(6)]
    middle = V(*CYLINDER)

    def reload_pose(t):
        open_ = whip(t, DOWN - 0.045, DOWN, 0.2) * (1 - whip(t, SHUT - 0.05, SHUT, 0.1))
        front = place((0, 0, 0), rz(SWUNG * open_), CRANE)
        # The empties are jerked out backwards by the blow, all at once, and tumble.
        u = max(0, (t - DOWN) / 0.2)
        flung = {}
        for k in range(6):
            a = math.radians(60 * k + 30)
            fall = V((k - 2.5) * 1.6 * u - 5 * u, (7 + 2 * (k % 3)) * u - 26 * u * u, -9 * u)
            flung[spent[k]] = front @ place(V(0, 0, -3 * min(1, 3 * u)) + fall, rx((260 + 80 * k) * u), (math.cos(a) * 0.76, 0.1 + math.sin(a) * 0.76, 0.1))
        push, come, leave = 1 - whip(t, 0.42, LOAD, 0), 1 - span(t, 0.24, 0.42), span(t, LOAD + 0.03, 0.7)
        bow = math.sin(math.pi * come)
        # To wherever the cylinder has swung, but not turned with it, or the arm would come from the wrong side.
        out = Matrix.Translation(front @ middle - middle)
        loader = out @ place(V(0, 0, -2.8 * push) + back @ V(-7 * come - 3 * bow, -13 * come + 3 * bow, -3 * come), back @ rx(-80 * span(come, 0, 0.6)) @ rz(30 * come) @ TIPPED, CYLINDER)  # noses up as it comes, so you see what it is
        gone = set(spent) if u >= 1 or t < DOWN - 0.045 else set()
        if not 0.24 < t < 0.68:
            gone.add("Loader")
        if DOWN - 0.045 <= t < 0.24:
            gone.add("Rounds")
        seat = front if t >= LOAD or t < 0.24 else loader @ place((0, 0, 0), rz(SWUNG), CYLINDER)
        return {"Crane": front, "Cylinder": front, "Rounds": seat, "Loader": loader @ place(V(0, 0, -1.5 * min(1, 3 * leave)) + back @ V(-9 * leave, -15 * leave, -3 * leave)), **flung}, gone, {"Loader": max(span(come, 0.1, 0.7), span(leave, 0.1, 0.7)), "Rounds": span(come, 0.1, 0.7) if 0.24 <= t < LOAD else 0}
    # Hoisted up past your eye, rolled left so hard the cylinder flies out and the brass with it, nosed down to be loaded,
    # swung out low to the right and flicked over so hard it shuts.
    weapon("Revolver", base, 1.4, [(0.1, held(3.0, -4.6, 11.5, -10, 6, 24)), (0.2, held(1.2, 0.6, 12.5, 44, -14, -38)), (0.33, held(-0.6, 0.2, 14.5, -8, -30, -10)), (0.47, over), (0.57, held(1.6, -3.2, 15.5, -10, -22, 10)),
                                   (0.69, held(5.4, -6.4, 12.5, -20, 4, -34)), (0.8, held(3.6, -0.6, 11.0, 26, 4, 30))], reload_pose, (0, 0.86, 13),
           [(DOWN, (-40, 60, -20, 260, -160, -460)), (LOAD, (10, -50, 60, -330, 0, 130)), (SHUT, (50, 70, -30, 380, 120, 520))], over, ("Loader", *spent), kick=(24, 1.5, 2.6), scale=0.92, flash=11, opens=DOWN, knocks=(-1.9, -1.0, 1.9))


def rifle(name="Rifle"):
    back = RAISED.transposed()
    base = held(3.3, -4.0, 11.8, 2, -1.5)
    over = place((1.6, -1.2, 17), RAISED)

    def reload_pose(t):
        fore = span(t, 0.0, 0.1) * (1 - span(t, 0.84, 0.95))
        # The empty magazine is rocked loose, torn out and thrown down; the next is rammed home from below.
        if t < 0.34:
            out, far = whip(t, 0.09, OPEN, 0), whip(t, OPEN, 0.31, 0)
        else:
            out, far = 1 - whip(t, 0.42, LOAD, 0), 1 - span(t, 0.32, 0.46)
        bow = math.sin(math.pi * far)
        mag = place(V(0, -2.4 * out, 0.8 * out) + back @ V(-9 * far - 1.5 * bow, -17 * far - 2 * bow, -3 * far + 3 * bow), rx(-26 * out - 24 * far) @ rz(-38 * far), MAG)
        reach = 1 - span(t, 0.0, 0.09) + span(t, LOAD + 0.02, 0.61)
        # Then the same hand comes over the top, hooks the handle, hauls it right back and lets it fly.
        pull = whip(t, 0.66, PULLED, 0.05)
        bolt = place((0, 0, -4.2 * pull * (1 - whip(t, SHUT - 0.025, SHUT, 0.1))))
        come, leave = 1 - span(t, 0.5, 0.63), span(t, SHUT, 0.93)
        lift = max(1 - span(t, 0.61, 0.655), span(t, SHUT - 0.025, SHUT + 0.02))  # clear of the gun before it goes sideways
        yank = place(V(0, 3.2 * lift + 6 * min(1, 3 * leave) + 4 * min(1, 3 * come), -4.2 * pull) + back @ V(-9 * come - 12 * leave, -13 * come - 13 * leave, -5 * come - 9 * leave))
        return {"Magazine": mag, "MagazineHand": mag @ place(back @ V(-9 * reach, -14 * reach, -4 * reach)), "ForeHand": arc((-7, -22, -6), fore, (-4, 0, -2), (-15, 0, -30)), "Bolt": bolt, "BoltHand": yank}, tuple(n for n, seen in (("MagazineHand", 0.01 < t < 0.6), ("BoltHand", 0.52 < t < 0.92)) if not seen), {
            "ForeHand": span(fore, 0.1, 0.8), "Magazine": span(far, 0.1, 0.8), "MagazineHand": max(span(far, 0.1, 0.8), span(reach, 0.1, 0.8)), "BoltHand": max(span(come, 0.15, 0.8), span(leave, 0.05, 0.5))}
    # Heaved over on its side, the magazine torn off it; up in front of your face for the next; then hauled back into
    # your shoulder by its own handle, and let go.
    weapon(name, base, 2, [(0.07, held(2.4, -5.4, 13, -12, -8, 10)), (0.15, place((3.2, -1.0, 15), turn(5, 4, 10) @ RAISED)), (0.27, place((0.2, -2.6, 17.5), turn(-6, -8, -10) @ RAISED)), (0.4, place((2.4, -2.0, 17), turn(4, 2, 6) @ RAISED)),
                           (0.48, over), (0.56, place((1.8, 1.0, 16), turn(8, -4, -6) @ RAISED)), (0.65, place((2.6, -2.4, 17), turn(-6, -2, 8) @ RAISED)), (0.75, place((3.2, -1.6, 11.8), turn(9, 6, 4) @ RAISED)),
                           (0.82, held(2.2, -3.4, 15.5, -4, -10, 14))], reload_pose, (0, 0.05, 27.4),
           [(OPEN, (25, 35, -10, 230, 60, -160)), (LOAD, (-10, 90, 0, 330, 0, -120)), (PULLED, (-10, 20, -110, 300, -90, -190)), (SHUT, (0, -10, 90, -260, 0, 120))], over, ("MagazineHand", "BoltHand"), kick=(2.6, 0.3, 2.2), scale=0.9, flash=13,
           more=((PULLED, -0.8, "Pull"),))


def launcher():
    base = held(4.4, -3.9, 17, 3, -5)
    over = place((4.4, -4.6, 14.5), ACROSS)

    def reload_pose(t):
        away = span(t, 0.0, 0.16) * (1 - span(t, 0.62, SHUT - 0.02))
        out, leave = 1 - whip(t, 0.24, LOAD, 0), span(t, LOAD + 0.08, 0.74)
        # Shoved in down the barrel, then given a turn until it catches.
        rocket = place((0, 0, 13 * out), rz(-50 * (1 - span(t, LOAD - 0.02, LOAD + 0.07))), (0, 1.5, 0))
        hand = place(V(0, 0, 13 * out) + WARHEAD_ARM.normalized() * 20 * leave)
        gone = [n for n, seen in (("Rocket", t > 0.22), ("RocketHand", 0.22 < t < 0.72)) if not seen]
        return {"Rocket": rocket, "RocketHand": hand, "ForeHand": arc((-4, -17, -6), away, (-4, 0, -2), (-12, 0, -25))}, gone, {"ForeHand": span(away, 0.1, 0.8), "RocketHand": span(leave, 0.1, 0.8)}
    # Heaved off the shoulder and swung across you with its nose up, then thrown back up there.
    weapon("Launcher", base, 1.1, [(0.12, held(5.4, -5.6, 12.5, -8, 4, 10)), (0.28, place((3.4, -5.6, 14), turn(12, -34, 4))), (0.47, over), (0.6, place((4.6, -6.0, 14), turn(14, -40, 12))),
                                    (0.7, held(5.8, -7.0, 13, -14, -6, 14)), (0.8, held(5.0, -2.2, 12, 12, -3, -10))], reload_pose, (0, 1.5, 13),
           [(OPEN, (0, -40, -20, -160, 0, 90)), (LOAD, (60, -30, -90, -120, 160, 60)), (SHUT, (0, -60, -30, -190, 0, 110))], over, ("RocketHand",), scale=0.8, kick=(10, 1.0, 6), flash=20)


def flash():
    base = held(5.4, -4.4, 16.5, 2, -3)
    over = held(0.6, -1.4, 23, 22, 13, -6)

    def reload_pose(t):
        away = span(t, 0.0, 0.16) * (1 - span(t, 0.6, SHUT - 0.02))
        back, leave = 26 * (1 - whip(t, 0.24, LOAD, 0)), span(t, LOAD + 0.02, 0.7)
        # The hand shoves the clip as far as the rim and lets it run home.
        hand = place(ROCKET_ARM.normalized() * 18 * leave + V(0, 0, -max(back, 1.5)))
        gone = [n for n, seen in (("Rocket", t > 0.22), ("RocketHand", 0.22 < t < 0.67)) if not seen]
        return {"Rocket": place((0, 0, -back)), "RocketHand": hand, "ForeHand": arc((-4, -17, -6), away, (-4, 0, -2), (-12, 0, -25))}, gone, {"ForeHand": span(away, 0.1, 0.8), "RocketHand": span(leave, 0.1, 0.8)}
    # Heaved off the shoulder and swung across you with its mouth in the air, then hoisted back up there.
    weapon("LauncherQuad", base, 1.1, [(0.08, held(6.2, -2.4, 11.5, 14, 2, -10)), (0.19, held(2.6, -5.6, 18, -8, 6, 12)), (0.32, held(-1.2, -0.6, 22.5, 28, 16, -10)), (0.47, over), (0.57, held(1.0, -4.0, 24, 10, 10, 4)),
                                       (0.69, held(6.0, -8.2, 15.5, -20, 0, 14)), (0.8, held(6.4, -2.2, 11.5, 17, -4, -14))], reload_pose, (0, 1.5, 15.5),
           [(OPEN, (0, 40, -20, 160, 0, -90)), (LOAD, (0, 20, 110, 160, 0, 50)), (SHUT, (0, -60, -30, -190, 0, 110))], over, ("RocketHand",), scale=0.5, kick=(10, 1.0, 6), flash=20)


def bladed(at, tip, edge):
    """The knife with its point and its cutting edge each facing a given way (right, up, forward)."""
    z = V(*tip).normalized()
    y = -(V(*edge) - z * V(*edge).dot(z)).normalized()
    x = y.cross(z)
    return place(at, Matrix((x, y, z)).transposed())


def knife(name="Knife"):
    objs = load(name)
    base = bladed((5.0, -2.9, 12), (-0.3, 0.72, 0.62), (-0.55, -0.2, 0.8))  # the edge towards them, the back towards you
    # Hauled back over the shoulder, then cut right through and past. The edge leads all the way.
    keys = [(0, base), (0.2, bladed((9.5, 2.6, 10), (0.72, 0.68, 0.1), (-0.4, 0.3, 0.87))), (0.34, bladed((6, 1.6, 14), (0.45, 0.5, 0.75), (-0.8, -0.1, 0.5))), (0.44, bladed((0.5, -1.0, 16.5), (-0.15, 0.12, 1), (-0.95, -0.3, -0.1))),
            (0.55, bladed((-6, -3.6, 14.5), (-0.85, -0.12, 0.5), (-0.45, -0.3, -0.85))), (0.72, bladed((-11, -6.5, 11), (-0.96, -0.35, 0), (0, -0.4, -0.9))), (1, bladed((-12, -13, 9), (-0.8, -0.6, 0), (0, -0.4, -0.9)))]
    swing = [flow(keys, k / 28) for k in range(29)]
    write(name, idle=flat(base), scale=1, muzzle=[0, 0, 0], kick=[0, 0, 0], flash=0, hidden=[], reload=[], hits=[], swing=[{"whole": flat(m), "pieces": []} for m in swing])
    look(name, objs, [(base, {}, ()), *((swing[k], {}, ()) for k in (3, 6, 8, 10, 12, 14, 17))])


def complaint():
    """Heavy: hauled up over the shoulder and dropped through whatever it is. And its cord: across you, braced, and ripped."""
    objs = load("Complaint")
    base, over = bladed(*COMPLAINT), bladed(*PULLED_AT)
    keys = [(0, base), (0.14, bladed((8.6, -3.0, 12), (0.24, 0.93, 0.28), (-0.5, -0.1, 0.85))), (0.27, bladed((9.6, 0.2, 9.5), (0.36, 0.88, -0.3), (-0.3, 0.3, 0.85))), (0.34, bladed((7.2, 0.2, 12.5), (0.42, 0.62, 0.66), (-0.75, -0.1, 0.6))),
            (0.41, bladed((1.2, -1.6, 15), (-0.05, 0.1, 1), (-0.97, -0.28, -0.02))), (0.49, bladed((-6.5, -4.8, 14), (-0.84, -0.18, 0.5), (-0.48, -0.36, -0.8))), (0.62, bladed((-12, -8.5, 10.5), (-0.95, -0.42, -0.05), (0.05, -0.4, -0.9))),
            (1, bladed((-13, -17, 8), (-0.8, -0.6, 0), (0, -0.4, -0.9)))]
    swing = [flow(keys, k / 40) for k in range(41)]
    out = (over.to_3x3().transposed() @ CORD_ARM).normalized()  # which way the cord goes, from the sword
    grab, rip = 0.4, 0.5
    # Shoved away from the hand that's pulling, so the two of them come apart like a chest expander.
    path = [(0, bladed((4.5, -9, 12), (0.1, 0.5, 0.86), (-0.2, -0.7, 0.6))), (0.3, over), (grab, bladed((0.6, -5.0, 15.2), (0.42, 0.64, 0.64), (0.1, -0.7, 0.65))), (rip, bladed((5.4, -2.6, 15.0), (0.32, 0.82, 0.48), (0.05, -0.5, 0.85))),
            (0.62, bladed((6.0, -4.4, 14.2), (0.12, 0.74, 0.66), (-0.3, -0.5, 0.8))), (0.8, bladed((5.2, -6.8, 13.0), (-0.12, 0.6, 0.79), (-0.42, -0.5, 0.75))), (1, base)]

    def start(t):
        come, pulled, back, leave = 1 - span(t, 0.06, 0.32), whip(t, grab, rip, 0.05), whip(t, 0.54, 0.62, 0.1), span(t, 0.52, 0.8)
        hand = place(out * (22 * come + 13.5 * pulled + 14 * leave) + V(0, -3 * bump(come, 0, 1), 0))
        gone = [n for n, seen in (("PullHand", 0.05 < t < 0.8), ("Line", 13.5 * (pulled - back) > 8.0)) if not seen]
        return flow(path, t), {"Handle": place(out * 13.5 * (pulled - back)), "Line": place(out * 13.5 * (pulled - back)), "PullHand": hand}, gone
    frames = [start(k / 40) for k in range(41)]
    write("Complaint", idle=flat(base), scale=1, muzzle=[0, 0, 0], kick=[0, 0, 0], flash=0, hidden=["PullHand", "Line"], hits=[], swing=[{"whole": flat(m), "pieces": []} for m in swing],
          reload=[{"whole": flat(m), "pieces": [{"name": n, "at": flat(pieces.get(n, Matrix.Identity(4))), "gone": n in gone} for n in objs if not n.startswith("Chain")]} for m, pieces, gone in frames])
    rest = ("PullHand", "Line", "Chain1", "Chain2")
    look("Complaint", objs, [(base, {}, rest), *((m, pieces, (*gone, "Chain1", "Chain2")) for m, pieces, gone in (frames[k] for k in (6, 12, 16, 18, 20, 24))), *((swing[k], {}, rest) for k in (10, 15, 17, 20))])


def harpoon():
    base = held(3.6, -4.4, 13.5, 2.5, -1.5)
    over = place((4.6, -5.2, 14.5), ACROSS)

    def reload_pose(t):
        away = span(t, 0.0, 0.16) * (1 - span(t, 0.62, SHUT - 0.02))
        # Up from below by its own arm, held out past the muzzle; fed in with a turn, and rammed.
        come, out, leave = 1 - span(t, 0.14, 0.3), 1 - whip(t, 0.28, LOAD, 0), span(t, LOAD + 0.08, 0.74)
        reach = V(0, 0, 9 * out) + WARHEAD_ARM.normalized() * 24 * come + V(-3, 0, 5) * bump(come, 0, 1)
        iron = place(reach, rz(-40 * (1 - span(t, 0.28, 0.44))), IRON)
        hand = place(reach + WARHEAD_ARM.normalized() * 20 * leave)
        gone = [n for n, seen in (("Rocket", t > 0.14), ("Line", 9 * out < 4.6), ("RocketHand", 0.14 < t < 0.74)) if not seen]
        return {"Rocket": iron, "Line": place((0, 0, 9 * out)), "RocketHand": hand, "ForeHand": arc((-7, -24, -6), away, (-5, 0, -2), (-15, 0, -35))}, gone, {"ForeHand": span(away, 0.1, 0.8), "RocketHand": span(leave, 0.1, 0.8)}
    # Swung across you with its nose up, rammed so hard it drops, then thrown back up to the shoulder.
    weapon("Harpoon", base, 1.25, [(0.12, held(4.8, -5.8, 11.5, -8, 4, 10)), (0.28, place((3.6, -5.8, 14), turn(12, -34, 4))), (0.47, over), (0.6, place((4.8, -6.4, 14), turn(14, -40, 12))),
                                   (0.7, held(5.4, -7.0, 12, -14, -6, 14)), (0.8, held(4.4, -2.4, 11.5, 14, -3, -12))], reload_pose, (0, 0, 17.5),
           [(OPEN, (0, -40, -20, -160, 0, 90)), (LOAD, (60, -30, -90, -120, 160, 60)), (SHUT, (0, -60, -30, -190, 0, 110))], over, ("RocketHand",), kick=(13, 1.1, 5.5), scale=0.9, flash=15)


def nail_gun():
    back = RAISED.transposed()
    base = held(3.2, -4.6, 17, 3.5, -2)
    over = place((2.2, 0.4, 19), RAISED)

    def reload_pose(t):
        # The empty drum is twisted off its catch and thrown down to the left; the next is slammed in from the same side,
        # and wrenched round until it locks.
        turned_ = whip(t, 0.05, 0.12, 0) * (1 - whip(t, 0.66, SHUT, 0.12))
        if t < 0.34:
            out, far = whip(t, 0.09, OPEN, 0), whip(t, OPEN, 0.31, 0)
        else:
            out, far = 1 - whip(t, 0.42, LOAD, 0), 1 - span(t, 0.32, 0.46)
        bow = math.sin(math.pi * far)
        drum = place(V(-4.6 * out, 0, 0) + back @ V(-9 * far - 1.5 * bow, -15 * far - 2 * bow, -3 * far), rz(32 * turned_ + 12 * far) @ ry(20 * far), DRUM)
        reach = max(1 - span(t, 0.0, 0.09), span(t, SHUT + 0.02, 0.93))
        hand = drum @ place(V(-2.5 * bump(reach, 0, 0.7), 0, 0) + back @ V(-9 * reach, -15 * reach, -4 * reach), rz(16 * reach), DRUM)
        return {"Magazine": drum, "MagazineHand": hand}, () if 0.01 < t < 0.92 else ("MagazineHand",), {"Magazine": span(far, 0.1, 0.8), "MagazineHand": max(span(far, 0.1, 0.8), span(reach, 0.1, 0.8))}
    # Wrenched over on its side so the drum flies off it, held up for the next, knocked across by it, and twisted against it.
    weapon("NailGun", base, 1.6, [(0.07, held(2.6, -4.6, 15.5, -10, -6, 12)), (0.15, place((3.6, 0.4, 17), turn(6, 6, 12) @ RAISED)), (0.27, place((1.2, -1.0, 19), turn(-5, -8, -10) @ RAISED)), (0.4, place((2.6, -0.2, 18.5), turn(3, 2, 4) @ RAISED)),
                                  (0.48, over), (0.57, place((3.6, 0.0, 18.5), turn(2, 10, 8) @ RAISED)), (0.68, place((2.0, 0.6, 19), turn(3, -4, 12) @ RAISED)), (0.8, place((2.8, -0.8, 18), turn(0, 4, -8) @ RAISED))], reload_pose, (0, 1.6, 6.8),
           [(OPEN, (45, 20, -10, 120, 160, -240)), (LOAD, (90, 10, 0, 60, 260, 160)), (SHUT, (30, 50, 0, 160, 60, -380))], over, ("MagazineHand",), kick=(3.4, 0.35, 1.5), scale=0.82, flash=0, knocks=(-0.8, -0.9, 1.3))


def flare_gun():
    # Broken open with a snap of the wrist, one fat round thumbed in, and flicked shut: it only ever holds the one.
    base = held(3.5, -3.6, 14.5, 3, -2)
    over = place((0.8, -1.6, 18.5), turn(6, -24, 27) @ turn(3, -15, 7))
    back = (over.to_3x3() @ rx(44)).transposed()

    def reload_pose(t):
        barrels = place((0, 0, 0), rx(44 * whip(t, 0.08, OPEN, 0.3) * (1 - whip(t, SHUT - 0.07, SHUT, 0.12))), FLARE_HINGE)
        come, push, leave = 1 - span(t, 0.2, 0.42), 1 - whip(t, 0.4, LOAD, 0), span(t, LOAD + 0.02, 0.72)
        coming = arc(back @ V(-9, -17, 1), come, back @ V(-1, 9, 10)) @ (back @ turn(38 * bump(come, 0, 1)) @ back.transposed()).to_4x4()
        shells = barrels @ place(V(0, 0.8 * min(1, push * 3), -4.8 * push)) @ coming
        hand = barrels @ place(V(-1, 1.6, 0) * bump(leave, 0, 0.6) + V(0, 0.8 * min(1, push * 3) + 0.5 * (1 - push), -max(4.8 * push, 2.1))) @ coming @ arc(back @ V(-12, -20, 2), leave, back @ V(-3, 2, 0))
        gone = [n for n, seen in (("Shells", 0.24 < t < SHUT), ("ShellHand", 0.24 < t < 0.67)) if not seen]
        return {"Barrels": barrels, "Shells": shells, "ShellHand": hand}, gone, {"Shells": span(come, 0.1, 0.7), "ShellHand": max(span(come, 0.1, 0.7), span(leave, 0.0, 0.3))}
    weapon("FlareGun", base, 0.95, [(0.07, held(4.4, -1.6, 13, 22, 4, -14)), (0.17, held(1.0, -4.4, 15.5, -16, -14, 20)), (0.31, held(-1.2, -0.8, 18, 18, -34, 40)), (0.46, over), (0.57, held(1.4, -3.6, 18, -2, -28, 18)),
                                    (0.7, held(4.8, -6.4, 14, -26, -4, -16)), (0.8, held(3.4, -1.2, 13.5, 24, 3, -24))], reload_pose, (0, 0, 6.5),
           [(OPEN, (0, -50, 20, -420, -40, 160)), (LOAD, (10, -30, 60, -230, 0, 90)), (SHUT, (0, 60, -45, 460, 30, -260))], over, ("Shells", "ShellHand"), kick=(13, 0.9, 4), scale=1.0, flash=14)


def homobonus():
    """All in one hand until it's empty: the magazine drops out by itself, the next is slapped up into the grip, and the same hand
    comes over the top and rips the slide back."""
    back = RAISED.transposed()
    base = held(2.9, -3.3, 13.2, 2, -2)
    over = place((1.0, 0.4, 17), RAISED)

    def reload_pose(t):
        if t < 0.33:
            slid, far = whip(t, 0.07, OPEN, 0), whip(t, OPEN, 0.31, 0)
            clip = place(WELL * (6.2 * slid + 15 * far), rx(-30 * far) @ rz(-14 * far), CLIP)
        else:
            out, far = 1 - whip(t, 0.42, LOAD, 0), 1 - span(t, 0.33, 0.46)
            bow = math.sin(math.pi * far)
            clip = place(WELL * 6.2 * out + back @ V(-9 * far - 1.5 * bow, -15 * far - 2 * bow, -3 * far), rx(-20 * far) @ rz(-26 * far), CLIP)
        reach = span(t, LOAD + 0.02, 0.62)
        hand = clip @ place(WELL * 2 * min(1, 4 * reach) + back @ V(-9 * reach, -14 * reach, -4 * reach))
        pull = whip(t, 0.66, PULLED, 0.05)
        slide = place((0, 0, -1.8 * pull * (1 - whip(t, SHUT - 0.025, SHUT, 0.1))))
        come, leave = 1 - span(t, 0.5, 0.64), span(t, SHUT, 0.93)
        lift = max(1 - span(t, 0.61, 0.655), span(t, SHUT - 0.03, SHUT + 0.02))
        yank = place(V(0, 2.6 * lift + 6 * min(1, 3 * leave) + 9 * min(1, 3 * come), -1.8 * pull - 0.6 * leave) + back @ V(-9 * come - 12 * leave, -13 * come - 13 * leave, -5 * come - 9 * leave))
        gone = [n for n, seen in (("Magazine", not 0.3 < t < 0.34), ("MagazineHand", 0.34 < t < 0.63), ("SlideHand", 0.52 < t < 0.92)) if not seen]
        return {"Slide": slide, "Magazine": clip, "MagazineHand": hand, "SlideHand": yank}, gone, {
            "Magazine": span(far, 0.1, 0.8) if t > 0.33 else 0, "MagazineHand": max(span(far, 0.1, 0.8) if t > 0.33 else 0, span(reach, 0.1, 0.8)), "SlideHand": max(span(come, 0.15, 0.8), span(leave, 0.05, 0.5))}
    # Flicked over so the empty one flies out, held up in front of your face for the next, then hauled back against your own pull.
    weapon("Homobonus", base, 1.25, [(0.06, held(3.4, -2.0, 12.0, 16, 4, -16)), (0.15, held(1.6, -3.6, 15, -10, -10, 22)), (0.27, place((0.2, -0.6, 17), turn(4, -8, -8) @ RAISED)), (0.4, place((1.4, 0.2, 17), turn(3, 2, 6) @ RAISED)),
                                     (0.48, over), (0.56, place((1.2, 1.4, 16.5), turn(7, -4, -6) @ RAISED)), (0.65, place((2.0, -0.6, 17.5), turn(-6, -2, 8) @ RAISED)), (0.75, place((2.6, 0.2, 13.2), turn(9, 6, 4) @ RAISED)),
                                     (0.82, held(2.0, -2.8, 16, -4, -8, 12))], reload_pose, (0, 0.93, 7.1),
           [(OPEN, (25, 40, -10, 260, 60, -260)), (LOAD, (-10, 90, 0, 360, 0, -120)), (PULLED, (-10, 20, -90, 300, -90, -170)), (SHUT, (0, -10, 80, -260, 0, 140))], over, ("MagazineHand", "SlideHand"), kick=(11, 0.8, 1.9), scale=0.92, flash=9,
           knocks=(-0.7, -1.0, 1.0), more=((PULLED, -0.7, "Pull"),))


def heart():
    objs = load("Heart")
    base = place((-0.6, -3.6, 14), turn(4, 5, 2))
    write("Heart", idle=flat(base), scale=1, muzzle=[0, 0, 0], kick=[0, 0, 0], flash=0, hidden=[], reload=[], hits=[])
    base = place((-5.4, -3.8, 19), turn(4, 5, 2))  # about where Held.cs moves it, in front of your left shoulder
    keys = [o.data.shape_keys.key_blocks for o in objs.values()]
    look("Heart", objs, [(base, {}, ())])
    for k in keys:
        k["Squeeze"].value = 1
    look("HeartSqueezed", objs, [(base, {}, ())])


ALL = {
    **{"v_found_" + n.lower(): (lambda n=n: found(n)) for n in ("Revolver", "Shotgun", "Rifle", "Launcher", "Complaint", "Harpoon", "NailGun", "FlareGun", "Homobonus", "Heart")},
    "v_shotgun": shotgun, "v_shotgun_quad": lambda: shotgun("ShotgunQuad"), "v_revolver": revolver, "v_rifle": rifle, "v_rifle_big": lambda: rifle("RifleBig"),
    "v_launcher": launcher, "v_launcher_quad": flash, "v_knife": knife, "v_knife_grand": lambda: knife("KnifeGrand"), "v_heart": heart, "v_complaint": complaint, "v_harpoon": harpoon, "v_nail_gun": nail_gun, "v_flare_gun": flare_gun, "v_homobonus": homobonus,
}
