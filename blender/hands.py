"""First-person sprites, shot from the Blender models: each weapon's idle, firing and reload frames as
the player sees them, and the heart in your hand. The screen they're drawn for is 640 x 360; each sheet
remembers where it goes. Everything is shot twice: held to the right, and (_mid) up the middle.
"""
import json

from lib import *
from weapons import BREAK, CYLINDER, HINGE, PAN, RAISED, ROCKET, TIPPED

SCREEN = (640, 360)
OUT = os.path.join(ROOT, "unity", "Assets", "Sprites")
TO_BLENDER = Matrix(((-1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def smooth(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def open_model(name):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(SOURCES, name + ".blend"))
    return {o.name: o for o in bpy.context.scene.objects}


def shrink(px, k):
    """Average k by k blocks."""
    h, w = px.shape[0] // k, px.shape[1] // k
    return px[:h * k, :w * k].reshape(h, k, w, k, -1).mean((1, 3))


def blur(a):
    for axis in (0, 1):
        a = (np.roll(a, 1, axis) + 2 * a + np.roll(a, -1, axis)) / 4
    return a


def flatten(rgba, k, contrast=1.22, saturation=1.12, lift=0.02, outline=0.6, steps=52, sharpen=0.45):
    """A big smooth render (sRGB, straight alpha) to a small flat sprite: hard edges, a dark rim, and a
    limited number of brightness steps with the hue left alone, so it bands gently and never speckles."""
    alpha = rgba[..., 3:]
    small = shrink(np.concatenate([rgba[..., :3] * alpha, alpha], -1), k)
    a = small[..., 3:]
    rgb = small[..., :3] / np.maximum(a, 1e-4)
    solid = a[..., 0] > 0.5
    weight = blur(solid[..., None].astype(np.float32))
    rgb = rgb + (rgb - blur(np.where(solid[..., None], rgb, 0)) / np.maximum(weight, 1e-3)) * sharpen
    grey = rgb.mean(-1, keepdims=True)
    rgb = np.clip((grey + (rgb - grey) * saturation - 0.4) * contrast + 0.4 + lift, 0, 1)
    light = rgb.max(-1, keepdims=True)
    rgb = rgb / np.maximum(light, 1e-3) * np.round(light * steps) / steps
    pad = np.pad(solid, 1)
    inside = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    rgb = np.where((solid & ~inside)[..., None], rgb * outline, rgb)
    return np.concatenate([np.where(solid[..., None], np.clip(rgb, 0, 1), 0), solid[..., None].astype(np.float32)], -1)


class Camera:
    """The sprite studio: transparent background, a hot key light, a cold rim."""

    def __init__(self, width, height, scale=4, fov=None, ortho=None, key=3.4, fill=0.9, rim=3.2):
        scene = bpy.context.scene
        self.scene, self.w, self.h, self.k = scene, width, height, scale
        for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try:
                scene.render.engine = engine
                break
            except TypeError:
                pass
        scene.eevee.taa_render_samples = 6
        scene.render.film_transparent = True
        scene.render.resolution_x, scene.render.resolution_y = width * scale, height * scale
        scene.render.resolution_percentage = 100
        scene.view_settings.view_transform = "Standard"
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        world = bpy.data.worlds.new("studio")
        world.use_nodes = True
        world.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.25, 0.42, 1)
        world.node_tree.nodes["Background"].inputs[1].default_value = fill
        scene.world = world
        self.cam = bpy.data.objects.new("studio cam", bpy.data.cameras.new("studio cam"))
        self.cam.data.clip_start, self.cam.data.clip_end = 0.05, 5000
        if ortho:
            self.cam.data.type = "ORTHO"
            self.cam.data.ortho_scale = ortho
        else:
            self.cam.data.sensor_fit = "VERTICAL"
            self.cam.data.angle = math.radians(fov)
        scene.collection.objects.link(self.cam)
        scene.camera = self.cam
        self.lights = []
        # Directions in the camera's own axes (right, up, towards the viewer).
        for at, energy, colour in (((-0.7, 1.0, 0.75), key, (1, 0.86, 0.62)), ((1.0, 0.5, -0.9), rim, (0.55, 0.62, 1)), ((0.6, -0.3, 0.8), key * 0.16, (1, 0.5, 0.35))):
            light = bpy.data.objects.new("studio light", bpy.data.lights.new("studio light", "SUN"))
            light.data.energy, light.data.color, light.data.angle = energy, colour, 0.05
            scene.collection.objects.link(light)
            self.lights.append((light, Vector(at)))

    def aim(self, eye, towards):
        """`eye`, `towards` in game axes."""
        self.cam.location = B(eye)
        self.cam.rotation_euler = (-B(towards)).to_track_quat("Z", "Y").to_euler()
        turn = self.cam.rotation_euler.to_matrix()
        for light, at in self.lights:
            light.rotation_euler = (turn @ at).to_track_quat("Z", "Y").to_euler()

    def shoot(self):
        """The picture as (height, width, 4), top row first."""
        path = os.path.join(bpy.app.tempdir, "shot.png")
        self.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path)
        img.colorspace_settings.name = "Non-Color"
        img.alpha_mode = "STRAIGHT"
        px = np.empty(len(img.pixels), dtype=np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        return px.reshape(self.h * self.k, self.w * self.k, 4)[::-1]


def save(px, name):
    os.makedirs(OUT, exist_ok=True)
    h, w = px.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.ascontiguousarray(px[::-1], dtype=np.float32).ravel())
    img.filepath_raw = os.path.join(OUT, name + ".png")
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def pose(rig, turns, shift=(0, 0, 0)):
    """`turns`: {bone: (pitch, yaw, roll) degrees} about the game's axes. Pitch positive leans forward."""
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    c = TO_BLENDER.to_3x3()
    for bone, (x, y, z, *spin) in turns.items():  # spin: about its own length, before the rest
        pb = rig.pose.bones[bone]
        rest = pb.bone.matrix_local.to_3x3()
        turn = c @ (ry(y) @ rx(x) @ rz(z) @ ry(spin[0] if spin else 0)) @ c.inverted()
        pb.matrix_basis = (rest.inverted() @ turn @ rest).to_4x4()
    hips = rig.pose.bones["Hips"]
    hips.matrix_basis = Matrix.Translation(hips.bone.matrix_local.to_3x3().inverted() @ B(shift)) @ hips.matrix_basis


def span(t, a, b):
    return smooth(a, b, t)


def held(t, rise, drop):
    return span(t, 0, rise) * (1 - span(t, drop, 1))


def bump(t, a, b):
    u = (t - a) / (b - a)
    return math.sin(u * math.pi) if 0 < u < 1 else 0


def turn(pitch=0, yaw=0, roll=0):
    """Degrees. Pitch up, yaw right, roll clockwise, as the player sees it."""
    return ry(yaw) @ rx(-pitch) @ rz(-roll)


def place(at=(0, 0, 0), rot=None, pivot=(0, 0, 0), scale=1.0):
    """A pose: turned about `pivot`, then shifted."""
    r = (rot or Matrix.Identity(3)).to_4x4()
    return Matrix.Translation(V(*at) + V(*pivot)) @ r @ Matrix.Scale(scale, 4) @ Matrix.Translation(-V(*pivot))


class Rig:
    """The loaded weapon: puts its pieces where a frame wants them."""

    def __init__(self, objs):
        self.pieces = {n: o for n, o in objs.items() if o.type == "MESH"}
        self.home = {n: o.location.copy() for n, o in self.pieces.items()}

    def set(self, whole, pieces=None, hidden=()):
        """`whole`: the weapon in front of the eye. `pieces`: extra poses, in the weapon's own space."""
        for n, o in self.pieces.items():
            m = whole @ (pieces or {}).get(n, Matrix.Identity(4))
            o.matrix_world = TO_BLENDER @ m @ TO_BLENDER.inverted() @ Matrix.Translation(self.home[n])
            o.hide_render = n in hidden


class Flash:
    """The muzzle flash: burning powder painted by tools/effects.py, and its light on the gun and hands."""

    def __init__(self, size):
        size *= 1.35
        o = make("flash", [V(-size, -size, 0), V(size, -size, 0), V(size, size, 0), V(-size, size, 0)], [(0, 1, 2, 3)], None)
        self.uv = o.data.uv_layers.new(name="UVMap").data
        mat = bpy.data.materials.new("flash")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        tex, emit, clear, mix, out = (nt.nodes.new("ShaderNode" + n) for n in ("TexImage", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
        tex.image, tex.interpolation = bpy.data.images.load(os.path.join(ROOT, "unity", "Assets", "Textures", "Muzzle.png")), "Closest"
        for a, b in ((tex.outputs[0], emit.inputs[0]), (tex.outputs[1], mix.inputs[0]), (clear.outputs[0], mix.inputs[1]), (emit.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
            nt.links.new(a, b)
        o.data.materials.append(mat)
        self.objs = [o]
        self.light = bpy.data.objects.new("flash light", bpy.data.lights.new("flash light", "POINT"))
        self.light.data.color, self.light.data.shadow_soft_size = (1, 0.6, 0.25), 0.5
        bpy.context.scene.collection.objects.link(self.light)

    def set(self, whole, muzzles, k, brightness=30000):
        """`k`: 0 off, 1 full size."""
        frame = 0 if k > 0.8 else 1 if k > 0.45 else 2  # the picture shrinks as it tears, so it's scaled by less
        for corner, (u, v) in zip(self.uv, ((0, 0), (1, 0), (1, 1), (0, 1))):
            corner.uv = ((frame + u) / 4, v)
        m = whole @ Matrix.Translation(V(*muzzles)) @ rz(40 * k).to_4x4() @ Matrix.Scale(max(math.sqrt(max(k, 0)), 0.01), 4)
        for o in self.objs:
            o.matrix_world = TO_BLENDER @ m @ TO_BLENDER.inverted()
            o.hide_render = k <= 0
        self.light.location = B((whole @ Matrix.Translation(V(*muzzles) + V(0, 1.5, 1)) @ V(0, 0, 0)))
        self.light.data.energy = brightness * k


def eye(key=3.8, depth=15):
    """The camera for held things. It stands back with a longer lens than the game's, so the hands (nearest) aren't
    swollen or cut off; anything `depth` in front of the player is the size it would have been."""
    lens = 40
    back = depth * (math.tan(math.radians(30)) / math.tan(math.radians(lens / 2)) - 1)
    cam = Camera(*SCREEN, 3, fov=lens, key=key, fill=0.75)
    cam.aim(V(0, 0, -back), V(0, 0, 1))
    return cam


def shoot(name, frames, setup, anims, key=3.8, depth=15, **look):
    """Shoot every frame, crop to what's ever used, and pack a sheet. `anims`: {name: [first, count]}."""
    for old in [o for o in bpy.context.scene.objects if o.name.startswith("studio")]:
        bpy.data.objects.remove(old)
    cam = eye(key, depth)
    shots = []
    for f in frames:
        setup(f)
        shots.append(flatten(cam.shoot(), 3, **look))
    used = np.max([s[..., 3] for s in shots], axis=0) > 0
    ys, xs = np.where(used)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    w, h = int(x1 - x0), int(y1 - y0)
    columns = max(1, min(len(shots), 2048 // w))
    rows = (len(shots) + columns - 1) // columns
    sheet = np.zeros((rows * h, columns * w, 4), dtype=np.float32)
    for i, s in enumerate(shots):
        r, c = divmod(i, columns)
        sheet[r * h:(r + 1) * h, c * w:(c + 1) * w] = s[y0:y1, x0:x1]
    save(sheet, name)
    with open(os.path.join(OUT, name + ".json"), "w") as file:
        json.dump({"width": w, "height": h, "x": int(x0), "y": int(y0), "columns": columns, "count": len(shots),
                   "anims": [{"name": k, "first": a, "count": n} for k, (a, n) in anims.items()]}, file, indent=1)
    print(f"SPRITES {name}: {len(shots)} frames of {w}x{h}")


def gun(name, at, aim, muzzle, fire, reload_frames, reload_pose, hidden=(), scale=1.0, flash=3.6, kick=(9, 1.0, 2.6), sink=0.5):
    """`aim`: (pitch, yaw, roll) degrees. `fire`: [(kick 0..1, flash 0..1)]. `reload_pose(t)`: (whole weapon's extra pose, pieces, hidden)."""
    objs = open_model(name)
    rig, star = Rig(objs), Flash(flash)
    frames = [("idle", 0, 0)] + [("fire", *f, (k + 1) / len(fire)) for k, f in enumerate(fire)] + [("reload", (k + 0.5) / reload_frames, 0) for k in range(reload_frames)]

    def setup(f, mid):
        kind, a, b, *done = f
        extra, pieces, gone = Matrix.Identity(4), {}, hidden
        # Held in the middle, it still comes over to the usual side to be reloaded.
        side = held(a, 0.14, 0.86) if mid and kind == "reload" else 0 if mid else 1
        base = place((at[0] * side, at[1] - sink * (1 - side), at[2]), turn(aim[0], aim[1] * side, aim[2] * side), scale=scale)
        if kind == "fire":
            extra = place((0, kick[1] * a, -kick[2] * a), turn(kick[0] * a, 0, -2 * a), pivot=(at[0] * side, at[1], at[2] - 6))
            pieces = {"Bolt": place((0, 0, -2.6 * a)), "Drum": place((0, 0, 0), ry(30 * done[0]), PAN)}  # one rib on: the last looks like the first
        elif kind == "reload":
            extra, pieces, gone = reload_pose(a)
        whole = extra @ base
        rig.set(whole, pieces, gone)
        star.set(whole, muzzle, b)
    for mid in (False, True):
        shoot(name + "_mid" * mid, frames, lambda f: setup(f, mid), {"idle": (0, 1), "fire": (1, len(fire)), "reload": (1 + len(fire), reload_frames)})


def revolver():
    at = (5.0, -2.3, 15)
    back = TIPPED.transposed()

    def reload_pose(t):
        h = held(t, 0.14, 0.9)
        snap = bump(t, 0.84, 0.98)
        extra = place((-4.0 * h, 1.2 * h + 0.5 * snap, 0.5 * h), turn(16 * h + 9 * snap, -14 * h, 12 * h), pivot=at)
        front = place((0, 0, 0), rx(58 * span(t, 0.03, 0.15) * (1 - span(t, 0.8, 0.89))), BREAK)
        # The empties jump out together and fall apart.
        u = max(0, (t - 0.13) / 0.2)
        flung = {}
        for k in range(6):
            a = math.radians(60 * k + 30)
            fall = back @ V((k - 2.5) * 1.5 * u, 7 * u - 24 * u * u, -2 * u)
            flung[f"Spent{k}"] = front @ place(V(0, 0, -3 * min(1, 2.5 * u)) + fall, rx((150 + 60 * k) * u), (math.cos(a) * 0.98, 0.1 + math.sin(a) * 0.98, 0.1))
        push = 1 - span(t, 0.46, 0.56)
        come = 1 - span(t, 0.28, 0.46)
        loader = front @ place(V(0, 0, -2.6 * push) + back @ V(-7 * come, -13 * come, -3 * come), back @ rx(-80 * (1 - span(t, 0.34, 0.5))) @ TIPPED, CYLINDER)  # noses up as it comes, so you see what it is
        leave = span(t, 0.6, 0.76)
        gone = {f"Spent{k}" for k in range(6)} if u == 0 or u >= 1 else set()
        if not 0.28 < t < 0.76:
            gone.add("Loader")
        if 0.03 < t < 0.28:
            gone.add("Rounds")
            if u == 0:
                gone -= {f"Spent{k}" for k in range(6)}
        return extra, {"Barrels": front, "Cylinder": front, "Rounds": loader if 0.28 < t < 0.57 else front, "Loader": loader @ place(V(0, 0, -1.5 * min(1, 3 * leave)) + back @ V(-9 * leave, -15 * leave, -3 * leave)), **flung}, gone
    gun("Revolver", at, (4, -17, 9), (0, 1.02, 16), [(0.55, 1), (1, 0.45), (0.7, 0), (0.35, 0), (0.12, 0)], 20, reload_pose, ("Loader", *(f"Spent{k}" for k in range(6))), kick=(17, 1.2, 1.6), flash=3.4, scale=1.12)


def shotgun(name="Shotgun"):
    at = (5.6, -2.8, 15)

    def reload_pose(t):
        h = held(t, 0.16, 0.86)
        snap = bump(t, 0.86, 1.0)
        extra = place((-3.4 * h, 3.0 * h + 0.5 * snap, 3.6 * h), turn(6 * h + 8 * snap, -24 * h, 27 * h), pivot=at)
        opened = span(t, 0.03, 0.18) * (1 - span(t, 0.82, 0.92))
        barrels = place((0, 0, 0), rx(37 * opened), HINGE)
        slide = 1 - span(t, 0.3, 0.52)
        leave = span(t, 0.56, 0.7)
        shells = barrels @ place((2 * leave, -17 * leave, -8.5 * slide + 1.5 * leave))
        away = span(t, 0.02, 0.16) * (1 - span(t, 0.8, 0.94))
        hand = place((-6 * away, -24 * away, -5 * away))
        return extra, {"Barrels": barrels, "Shells": shells, "ForeHand": hand}, () if 0.22 < t < 0.7 else ("Shells",)
    gun(name, at, (3, -15, 7), (0, 0.1, 31), [(0.6, 1), (1, 0.55), (0.85, 0), (0.5, 0), (0.25, 0), (0.08, 0)], 20, reload_pose, ("Shells",), flash=6.0, kick=(11, 1.0, 3.4))


def lewis(name="Lewis"):
    at = (5.4, -3.6, 15)
    back = RAISED.transposed()

    def reload_pose(t):
        h = held(t, 0.13, 0.9)
        slam = bump(t, 0.84, 0.96)
        extra = place((-3.6 * h, 2.0 * h, 3.0 * h - 1.2 * slam), turn(10 * h - 3 * slam, -10 * h, -18 * h), pivot=at)
        fore = span(t, 0.0, 0.1) * (1 - span(t, 0.76, 0.92))
        if t < 0.41:  # the old pan is lifted off its post and carried away
            up, far = span(t, 0.2, 0.28), span(t, 0.25, 0.41)
        else:
            up, far = 1 - span(t, 0.56, 0.64), 1 - span(t, 0.42, 0.58)
        pan = place(V(0, 1.6 * up, 0) + back @ V(-15 * far, -17 * far, -2 * far), rz(-14 * far), PAN)
        reach = 1 - span(t, 0.08, 0.19) + span(t, 0.67, 0.78)
        # It fires from an open bolt: the handle stays back until the new pan is on, then slams home.
        bolt = place((0, 0, -2.6 * span(t, 0, 0.08) * (1 - span(t, 0.82, 0.87))))
        return extra, {"Drum": pan, "PanHand": pan @ place(back @ V(-9 * reach, -14 * reach, -4 * reach)), "ForeHand": place((-7 * fore, -22 * fore, -6 * fore)), "Bolt": bolt}, () if 0.08 < t < 0.78 else ("PanHand",)
    gun(name, at, (3, -15, 5), (0, 0.1, 25), [(0.7, 1), (0.35, 0.5), (0.1, 0)], 22, reload_pose, ("PanHand",), flash=4.6, kick=(3.5, 0.4, 1.8))


def launcher(name="Launcher"):
    at = (7.0, -2.8, 16)

    def reload_pose(t):
        h = held(t, 0.16, 0.8)
        extra = place((-6.5 * h, 1.6 * h, 7.0 * h), turn(20 * h, 24 * h, -6 * h), pivot=at)
        slide = 1 - span(t, 0.2, 0.56)
        away = span(t, 0.0, 0.15) * (1 - span(t, 0.64, 0.86))
        return extra, {"Rocket": place((0, 0, -26 * slide)), "ForeHand": place((-3 * away, -16 * away, -6 * away))}, () if 0.16 < t < 0.6 else ("Rocket",)
    gun(name, at, (3, -11, 0), (0, 1.5, 22.5), [(0.6, 1), (1, 0.4), (0.7, 0), (0.4, 0), (0.15, 0)], 22, reload_pose, ("Rocket",), scale=0.72, flash=10, kick=(6, 0.6, 4), sink=2.2)


def machete(name="Machete"):
    rig = Rig(open_model(name))
    n = 8
    frames = [("idle", 0)] + [("swing", k / (n - 1)) for k in range(n)]

    def setup(f, mid):
        kind, t = f
        if kind == "idle":
            rig.set(place((1.8, -2.6, 12), turn(46, -42, 8)) if mid else place((5.4, -2.7, 12), turn(38, -36, -4)))
            return
        e = smooth(0, 1, t) ** 0.8
        rig.set(place((lerp(7.5, -8, e), lerp(1.5, -5.0, e), lerp(10, 10.5, e) + 2 * math.sin(e * math.pi)), turn(lerp(42, -12, e), lerp(34, -72, e), lerp(-18, 62, e))))
    for mid in (False, True):
        shoot(name + "_mid" * mid, frames, lambda f: setup(f, mid), {"idle": (0, 1), "swing": (1, n)})


def heart():
    objs = open_model("Heart")
    body, hand = objs["Heart"], objs["HeartHand"]
    # A dial for how much blood is in it: darkens and greys the baked colours.
    nt = body.data.materials[0].node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    bsdf.inputs["Roughness"].default_value = 0.3
    dial = nt.nodes.new("ShaderNodeHueSaturation")
    nt.links.new(tex.outputs[0], dial.inputs["Color"])
    nt.links.new(dial.outputs[0], bsdf.inputs["Base Color"])
    keys, grip = body.data.shape_keys.key_blocks, hand.data.shape_keys.key_blocks["Squeeze"]
    rig = Rig(objs)

    def pulse(t, a, b, c):
        return smooth(a, b, t) if t < b else 1 - smooth(b, c, t)
    full = {"full": (1.05, 1.15), "low": (0.72, 0.55), "dead": (0.32, 0.32)}  # saturation, brightness
    frames, anims = [], {}
    for state in ("full", "low"):
        anims["beat_" + state] = (len(frames), 8)
        frames += [(state, "beat", k / 8) for k in range(8)]
        anims["squeeze_" + state] = (len(frames), 6)
        frames += [(state, "squeeze", k / 5) for k in range(6)]
    anims["dead"] = (len(frames), 4)
    frames += [("dead", "dead", k) for k in range(4)]

    def work(f):
        state, what, t = f
        dial.inputs["Saturation"].default_value, dial.inputs["Value"].default_value = full[state]
        for key in keys[1:]:
            key.value = 0
        grip.value = 0
        shift = 0
        if what == "beat":
            strength = 1 if state == "full" else 0.65
            keys["Atria"].value = 1.0 * strength * pulse(t, -0.02, 0.1, 0.3)
            keys["Ventricles"].value = 1.0 * strength * pulse(t, 0.16, 0.36, 0.85)
            keys["Vessels"].value = 1.0 * strength * pulse(t, 0.3, 0.5, 0.98)
            grip.value = 0.12 * keys["Ventricles"].value
        elif what == "squeeze":
            s = pulse(t, -0.2, 0.3, 1.05)
            keys["Squeeze"].value, grip.value, keys["Vessels"].value = s, s, 0.9 * s
            shift = 0.35 * s
        else:
            keys["Sag"].value = 1
            keys["Ventricles"].value = (0, 0.35, 0.05, 0.25)[t]
        return shift

    def setup(f, mid):
        shift = work(f)
        rig.set(place((0.2 if mid else -1.5, -3.2 + shift, 10.6), turn(4, 2 if mid else 9, 3)))
    for mid in (False, True):
        shoot("Heart" + "_mid" * mid, frames, lambda f: setup(f, mid), anims, depth=10.6)


def icons():
    """HUD art: the zombie's mug, and a small beating heart."""
    objs = open_model("Zombie")
    rig = objs["Rig"]
    cam = Camera(44, 44, 8, ortho=22, key=4.2)
    d = V(0.12, 0.02, 1).normalized()
    cam.aim(V(0, 65.6, 0) + d * 400, -d)
    eyes = [i for i, m in enumerate(objs["Body"].data.materials) if m and m.name.startswith("glow_eye")]
    looks = ((-14, 0, 0), (-14, -30, 0), (-14, 30, 0), (-24, 12, 14), (-8, 8, -8), (8, 0, 16))  # ahead, left, right, hurt, weak, dead
    sheet = np.zeros((44, 44 * len(looks), 4), dtype=np.float32)
    for k, look in enumerate(looks):
        pose(rig, {"Head": look})
        for i in eyes:
            emit = next(n for n in objs["Body"].data.materials[i].node_tree.nodes if n.type == "EMISSION")
            emit.inputs[0].default_value = ((0.85, 1, 0.25), (0.85, 1, 0.25), (0.85, 1, 0.25), (1, 0.12, 0.03), (0.35, 0.2, 0.03), (0.01, 0.01, 0.01))[k] + (1,)
        sheet[:, k * 44:(k + 1) * 44] = flatten(cam.shoot(), 8, 1.3, 1.2, 0.08)
    save(sheet, "Face")

    objs = open_model("Heart")
    objs["HeartHand"].hide_render = True
    cam = Camera(40, 48, 8, ortho=7.6, key=4.4)
    cam.aim(V(0, 0.55, -400), V(0, 0, 1))
    keys = objs["Heart"].data.shape_keys.key_blocks
    sheet = np.zeros((48, 40 * 6, 4), dtype=np.float32)
    for k in range(6):
        t = k / 6
        keys["Atria"].value = max(0, math.sin(min(t / 0.3, 1) * math.pi))
        keys["Ventricles"].value = 1.5 * max(0, math.sin(max(0, min((t - 0.15) / 0.6, 1)) * math.pi))
        keys["Vessels"].value = 1.4 * max(0, math.sin(max(0, min((t - 0.3) / 0.65, 1)) * math.pi))
        sheet[:, k * 40:(k + 1) * 40] = flatten(cam.shoot(), 8, 1.25, 1.15, 0.03)
    save(sheet, "HeartIcon")


ALL = {
    "s_revolver": revolver, "s_shotgun": shotgun, "s_shotgun_quad": lambda: shotgun("ShotgunQuad"), "s_lewis": lewis, "s_lewis_big": lambda: lewis("LewisBig"),
    "s_launcher": launcher, "s_launcher_quad": lambda: launcher("LauncherQuad"), "s_machete": machete, "s_cleaver": lambda: machete("Cleaver"), "s_heart": heart, "s_icons": icons,
}
