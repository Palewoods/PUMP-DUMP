"""What the player holds, in front of the eye: where each weapon sits, its kick and its reload, written down for the
game to play back on the real models (unity/Assets/Models/<name>.json), and pictures of how that looks.

    blender -b -P blender/build.py -- v_shotgun
"""
import json

from lib import *
from hands import TO_BLENDER, bump, open_model, place, span, turn
from weapons import BREAK, CYLINDER, HINGE, MAG, RAISED, ROCKET_ARM, SHELL_ARM, TIPPED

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
    scene.render.resolution_x, scene.render.resolution_y, scene.render.film_transparent = 960, 540, False
    scene.view_settings.view_transform = "Standard"
    strip = []
    for pose in shots:
        put(objs, *pose)
        path = os.path.join(bpy.app.tempdir, "look.png")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path)
        px = np.empty(960 * 540 * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        strip.append(px.reshape(540, 960, 4))
    strip += [np.zeros_like(strip[0])] * (len(strip) > 1 and len(strip) % 2)
    rows = [np.concatenate(strip[i:i + 2], 1) for i in range(0, len(strip), 2)][::-1]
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
# open, slams the load in, and snaps it shut. Between them nothing drifts: he winds up, and then it goes.
OPEN, LOAD, SHUT = 0.15, 0.5, 0.8
DOWN = 0.2  # when the revolver, lifted first, comes down
PULLED = 0.74  # when the rifle's handle hits the back of its slot


def whip(t, a, b, bounce=0.2):
    """0 to 1 between `a` and `b`, slow off the mark and fastest as it arrives, then a rattle against the stop."""
    if t <= a:
        return 0
    if t < b:
        return ((t - a) / (b - a)) ** 2.6
    v = (t - b) / 0.04
    return 1 - bounce * math.exp(-0.9 * v) * abs(math.sin(1.5 * v))


def effort(t, at, wind, blow, before=0.12):
    """What the whole gun does round a blow: drawn back against it first (for as long as `before`), thrown past it,
    shivering still. Both are (right, up, forward, pitch, yaw, roll)."""
    u, v = (t - at + before) / before, (t - at) / 0.035
    back = math.sin(math.pi * u ** 1.5) if 0 < u < 1 else 0
    thrown = math.exp(-0.75 * v) * math.cos(1.5 * v) if v >= 0 else 0
    return [w * back + b * thrown for w, b in zip(wind, blow)]


def weapon(name, at, aim, muzzle, side, reload_pose, hidden=(), kick=(6, 0.4, 2.4), scale=1.0, flash=15, slam=(0, -0.5, 2.0, -8, 0, 4),
           opening=((-0.4, 1.4, -1.2, 17, 4, -7), (0.4, -2.6, 1.0, -24, -4, 9)), closing=((0.2, -1.9, 0.6, -16, -3, 7), (0, 2.2, -1.6, 22, 3, -9)), opens=OPEN, knocks=(-1.1, -0.7, 1.2), more=()):
    """`at`: from the eye. `aim`: (pitch, yaw, roll) degrees, all but straight ahead. `side`: the pose it's reloaded in.
    `reload_pose(t)`: (its pieces' poses, which are out of sight). `slam`: which way loading it knocks it.
    `opening`, `closing`: the wind-up and the blow (and how long the wind-up is). `more`: (when, wind, blow, knock, sound) of any
    effort of its own."""
    objs = load(name)
    base, over = place(at, turn(*aim), scale=scale), side @ Matrix.Scale(scale, 4)
    blows = ((opens, *opening), (LOAD, (0, 0.6, -0.8, 5, 0, -2), slam), (SHUT, *closing), *(m[:3] for m in more))

    def whole(t):
        pieces, gone = reload_pose(t)
        m = mix(base, over, whip(t, 0.03, opens, 0) * (1 - whip(t, SHUT + 0.02, 0.95, 0)))
        x, y, z, pitch, yaw, roll = (sum(c) for c in zip(*(effort(t, *b) for b in blows)))
        return place((x, y, z), turn(pitch, yaw, roll), m.translation) @ m, pieces, gone
    poses = []
    for k in range(STEPS + 1):
        m, pieces, gone = whole(k / STEPS)
        poses.append({"whole": flat(m), "pieces": [{"name": n, "at": flat(pieces.get(n, Matrix.Identity(4))), "gone": n in gone} for n in objs]})
    clips(name, objs, reload_pose)
    # When each lands: how hard it knocks the view, and what you hear.
    hits = [{"at": opens, "knock": knocks[0], "sound": "Open", "empty": True}, {"at": LOAD, "knock": knocks[1], "sound": "Load", "empty": False}, {"at": SHUT, "knock": knocks[2], "sound": "Close", "empty": False}] + [{"at": at, "knock": knock, "sound": sound, "empty": False} for at, _, _, knock, sound in more]
    write(name, idle=flat(base), scale=scale, muzzle=list(muzzle), kick=list(kick), flash=flash, hidden=list(hidden), reload=poses, hits=hits)
    look(name, objs, [(base, {}, hidden), *(whole(t) for t in (opens * 0.65, opens + 0.03, 0.42, LOAD + 0.01, SHUT - 0.05, SHUT + 0.01))])


def found(name):
    """The gun by itself, for finding in a level: no hands on it, and turning about its middle."""
    objs = load(name)
    keep = []
    for n, o in objs.items():
        tag = o.data.attributes.get("hand")
        hands = {i for i, d in enumerate(tag.data) if d.value > 0.5} if tag else set()
        if n.endswith("Hand") or n in ("Loader", "Shells", "Rocket") or n.startswith("Spent") or len(hands) == len(o.data.vertices):
            continue
        edit(o, lambda bm: bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in hands], context="VERTS"))
        keep.append(o)
    gun = join(keep, "Found" + name)
    corners = [gun.matrix_world @ Vector(c) for c in gun.bound_box]
    gun.location -= sum(corners, Vector()) / 8
    preview("Found" + name, [gun])
    export([gun], "Found" + name, pictures=False)


def shotgun(name="Shotgun"):
    at = (5.0, -3.4, 15)

    def reload_pose(t):
        # Flicked down so hard the barrels drop by themselves, and up so hard they clap shut.
        barrels = place((0, 0, 0), rx(44 * whip(t, 0.08, OPEN, 0.3) * (1 - whip(t, SHUT - 0.07, SHUT, 0.12))), HINGE)
        # The hand comes in along its own arm, behind the open breech, and drives them at it. It stops short of the gun;
        # the shells don't.
        come, push, leave = 1 - whip(t, 0.24, 0.39, 0), 1 - whip(t, 0.42, LOAD, 0), whip(t, LOAD + 0.02, 0.66, 0)
        arm = SHELL_ARM.normalized()
        shells = barrels @ place(arm * 18 * come + V(0, 0.8 * min(1, push * 3), -4.6 * push))
        hand = barrels @ place(arm * 18 * (come + leave) + V(-3, 3.5, 0) * min(1, 6 * leave) + V(0, 0.8 * min(1, push * 3) + 0.5 * (1 - push), -max(4.6 * push, 2.1)))
        away = whip(t, 0.02, OPEN, 0) * (1 - whip(t, 0.66, SHUT, 0))
        gone = [n for n, seen in (("Shells", 0.24 < t < SHUT), ("ShellHand", 0.24 < t < 0.67)) if not seen]
        return {"Barrels": barrels, "Shells": shells, "ShellHand": hand, "ForeHand": place((-6 * away, -24 * away, -5 * away))}, gone
    side = place((-3.4, 2.4, 3.6), turn(6, -24, 27), pivot=at) @ place(at, turn(3, -15, 7))
    weapon(name, (3.3, -4.3, 12.5), (2.5, -1.5, 0), (0, 0.1, 31), side, reload_pose, ("Shells", "ShellHand"), kick=(11, 0.9, 5), flash=19)


def revolver():
    at = (5.0, -2.3, 15)
    back = TIPPED.transposed()
    spent = [f"Spent{k}" for k in range(6)]

    def reload_pose(t):
        front = place((0, 0, 0), rx(66 * whip(t, DOWN - 0.045, DOWN, 0.35) * (1 - whip(t, SHUT - 0.05, SHUT, 0.1))), BREAK)
        # The empties are jerked out by the blow, all at once, and tumble.
        u = max(0, (t - DOWN) / 0.2)
        flung = {}
        for k in range(6):
            a = math.radians(60 * k + 30)
            fall = back @ V((k - 2.5) * 3.4 * u + 2 * u, (21 + 2 * (k % 3)) * u - 38 * u * u, -5 * u)
            flung[spent[k]] = front @ place(V(0, 0, -3 * min(1, 3 * u)) + fall, rx((260 + 80 * k) * u), (math.cos(a) * 0.98, 0.1 + math.sin(a) * 0.98, 0.1))
        push, come, leave = 1 - whip(t, 0.42, LOAD, 0), 1 - whip(t, 0.24, 0.41, 0.06), whip(t, LOAD + 0.04, 0.68, 0)
        loader = front @ place(V(0, 0, -2.8 * push) + back @ V(-7 * come, -13 * come, -3 * come), back @ rx(-80 * (1 - span(t, 0.3, 0.42))) @ TIPPED, CYLINDER)  # noses up as it comes, so you see what it is
        gone = set(spent) if u >= 1 or t < DOWN - 0.045 else set()
        if not 0.24 < t < 0.68:
            gone.add("Loader")
        if DOWN - 0.045 <= t < 0.24:
            gone.add("Rounds")
        return {"Barrels": front, "Cylinder": front, "Rounds": loader if 0.24 <= t < LOAD else front, "Loader": loader @ place(V(0, 0, -1.5 * min(1, 3 * leave)) + back @ V(-9 * leave, -15 * leave, -3 * leave)), **flung}, gone
    side = place((-4.0, 1.2, 0.5), turn(16, -14, 12), pivot=at) @ place(at, turn(4, -17, 9))
    weapon("Revolver", (3.4, -3.9, 13.5), (2, -2, 0), (0, 1.02, 16), side, reload_pose, ("Loader", *spent), kick=(24, 1.5, 2.6), scale=0.92, flash=11, slam=(0.3, -1.6, 2.6, -20, 0, 7), opens=DOWN,
           # Picked right up, slammed down so hard it breaks open, and flung back up so hard it shuts.
           opening=((-0.6, 5.2, -2.6, 34, 5, -12), (0.8, -5.4, 2.2, -36, -7, 13), 0.2), closing=((0.4, -4.4, 1.6, -26, -4, 9), (-0.4, 4.6, -2.4, 40, 5, -14), 0.2), knocks=(-1.9, -1.0, 1.9))


def rifle(name="Rifle"):
    back = RAISED.transposed()

    def reload_pose(t):
        fore = whip(t, 0.0, 0.07, 0) * (1 - whip(t, 0.88, 0.97, 0))
        # The empty magazine is rocked loose, torn out and thrown down; the next is rammed home from below.
        if t < 0.34:
            out, far = whip(t, 0.09, OPEN, 0), whip(t, OPEN, 0.31, 0)
        else:
            out, far = 1 - whip(t, 0.42, LOAD, 0), 1 - whip(t, 0.34, 0.46, 0)
        mag = place(V(0, -2.4 * out, 0.8 * out) + back @ V(-9 * far, -15 * far, -3 * far), rx(-26 * out - 10 * far) @ rz(-14 * far), MAG)
        reach = 1 - whip(t, 0.01, 0.09, 0) + whip(t, LOAD + 0.02, 0.59, 0)
        # Then the same hand comes over the top, hooks the handle, hauls it right back and lets it fly.
        pull = whip(t, 0.66, PULLED, 0.05)
        bolt = place((0, 0, -4.2 * pull * (1 - whip(t, SHUT - 0.025, SHUT, 0.1))))
        come, leave = 1 - whip(t, 0.52, 0.62, 0), whip(t, SHUT, 0.92, 0)
        lift = max(1 - span(t, 0.61, 0.655), span(t, SHUT - 0.025, SHUT + 0.02))  # clear of the gun before it goes sideways
        yank = place(V(0, 3.2 * lift + 6 * min(1, 3 * leave) + 4 * min(1, 3 * come), -4.2 * pull) + back @ V(-9 * come - 12 * leave, -13 * come - 13 * leave, -5 * come - 9 * leave))
        return {"Magazine": mag, "MagazineHand": mag @ place(back @ V(-9 * reach, -14 * reach, -4 * reach)), "ForeHand": place((-6 * fore, -22 * fore, -5 * fore)), "Bolt": bolt, "BoltHand": yank}, tuple(n for n, seen in (("MagazineHand", 0.01 < t < 0.6), ("BoltHand", 0.52 < t < 0.92)) if not seen)
    side = place((1.6, -1.2, 17), RAISED)
    weapon(name, (3.6, -4.2, 13), (2, -1.5, 0), (0, 0.05, 27.4), side, reload_pose, ("MagazineHand", "BoltHand"), kick=(2.6, 0.3, 2.2), scale=0.9, flash=13, slam=(-0.2, 2.6, 0, 11, 0, -4),
           more=((PULLED, (0, 0.3, 1.2, -4, 0, 2), (-0.6, 0.6, -3.2, 13, -5, -10), -0.8, "Open"),))


def launcher(name="Launcher"):
    at = (7.0, -2.8, 16)

    def reload_pose(t):
        away = whip(t, 0.0, 0.12, 0) * (1 - whip(t, 0.62, SHUT, 0))
        back, leave = 26 * (1 - whip(t, 0.24, LOAD, 0)), whip(t, LOAD + 0.02, 0.66, 0)
        # The hand shoves it as far as the rim and lets it run home.
        hand = place(ROCKET_ARM.normalized() * 18 * leave + V(0, 0, -max(back, 5.5)))
        gone = [n for n, seen in (("Rocket", 0.22 < t < LOAD + 0.05), ("RocketHand", 0.22 < t < 0.67)) if not seen]
        return {"Rocket": place((0, 0, -back)), "RocketHand": hand, "ForeHand": place((-3 * away, -16 * away, -6 * away))}, gone
    side = place((-6.5, 1.6, 7.0), turn(20, 24, -6), pivot=at) @ place(at, turn(3, -11, 0))
    weapon(name, (5.4, -4.9, 15), (2, -1.5, 0), (0, 1.5, 22.5), side, reload_pose, ("Rocket", "RocketHand"), scale=0.62, kick=(10, 1.0, 6), flash=20, slam=(0, 0.6, 3.6, 6, 0, 0),
           closing=((0.2, -1.0, 0.5, -8, -2, 5), (0, 0.9, -0.8, 9, 2, -6)))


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
    keys = [(0, base), (0.2, bladed((9, 1.5, 11), (0.72, 0.68, 0.1), (-0.4, 0.3, 0.87))), (0.36, bladed((5.5, 0.2, 14.5), (0.4, 0.4, 0.83), (-0.85, -0.2, 0.45))),
            (0.47, bladed((0, -1.8, 16), (-0.15, 0.12, 1), (-0.95, -0.3, -0.1))), (0.58, bladed((-6, -4.2, 14), (-0.85, -0.12, 0.5), (-0.45, -0.3, -0.85))), (1, bladed((-9.5, -6.5, 11), (-0.96, -0.35, 0), (0, -0.4, -0.9)))]
    swing = []
    for k in range(29):
        t = k / 28
        (a, p), (b, q) = next(pair for pair in zip(keys, keys[1:]) if t <= pair[1][0])
        u = (t - a) / (b - a)
        swing.append(mix(p, q, span(u, 0, 1) if b == 0.2 else 1 - (1 - u) ** 2 if b == 1 else u))
    write(name, idle=flat(base), scale=1, muzzle=[0, 0, 0], kick=[0, 0, 0], flash=0, hidden=[], reload=[], hits=[], swing=[{"whole": flat(m), "pieces": []} for m in swing])
    look(name, objs, [(base, {}, ()), *((swing[k], {}, ()) for k in (5, 10, 13, 16, 20))])


def heart():
    objs = load("Heart")
    base = place((-0.6, -3.1, 11), turn(4, 5, 2))
    write("Heart", idle=flat(base), scale=1, muzzle=[0, 0, 0], kick=[0, 0, 0], flash=0, hidden=[], reload=[], hits=[])
    keys = [o.data.shape_keys.key_blocks for o in objs.values()]
    look("Heart", objs, [(base, {}, ())])
    for k in keys:
        k["Squeeze"].value = 1
    look("HeartSqueezed", objs, [(base, {}, ())])


ALL = {
    **{"v_found_" + n.lower(): (lambda n=n: found(n)) for n in ("Revolver", "Shotgun", "Rifle", "Launcher")},
    "v_shotgun": shotgun, "v_shotgun_quad": lambda: shotgun("ShotgunQuad"), "v_revolver": revolver, "v_rifle": rifle, "v_rifle_big": lambda: rifle("RifleBig"),
    "v_launcher": launcher, "v_launcher_quad": lambda: launcher("LauncherQuad"), "v_knife": knife, "v_knife_grand": lambda: knife("KnifeGrand"), "v_heart": heart,
}
