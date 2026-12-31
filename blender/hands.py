"""Posing helpers, and the little pictures the interface is drawn from: the player's mug and his heart."""
from lib import *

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


def mug():
    """His head for the monitor: the one he wears in the game, drawn bolder, since it's only forty-four pixels across.
    Ahead, glancing left and right, hurt, fading, dead."""
    bpy.ops.wm.open_mainfile(filepath=os.environ.get("MUG") or os.path.join(ROOT, "blender", "low", "blends", "Zombie.blend"))
    objs = {o.name: o for o in bpy.context.scene.objects}
    for o in objs.values():
        o.hide_render = o.type == "MESH" and o.name != "Body"
    rig, body = objs["Rig"], objs["Body"].data
    cam = Camera(44, 44, 8, ortho=12, key=2.0, fill=1.15, rim=2.6)
    cam.lights[0] = cam.lights[0][0], Vector((-0.8, 0.1, 0.75))  # in under the brim of his hat
    cam.lights[0][0].data.color = (0.82, 1, 0.62)
    cam.lights[1][0].data.color = (0.35, 1, 0.6)  # the monitor's own green down one side of him
    d = V(0.1, -0.12, 1).normalized()
    cam.aim(V(0.1, 67.6, 0) + d * 400, -d)
    eye = next(m for m in body.materials if m.name.startswith("glow_eye"))
    glow = next(n for n in eye.node_tree.nodes if n.type == "EMISSION")
    lit = {k for p in body.polygons if body.materials[p.material_index] == eye for k in p.vertices}
    for s in (-1, 1):  # two pixels each, or nobody would see where he's looking
        mine = [body.vertices[k] for k in lit if body.vertices[k].co.x * s > 0]
        middle = sum((v.co for v in mine), Vector()) / len(mine)
        for v in mine:
            v.co = middle + (v.co - middle) * 1.35 + Vector((0, -0.15, 0))
    #         turned           eyes              strong  colour  light
    looks = (((-16, 0, 0), (0.9, 1, 0.25), 1.5, 1.3, 0.05), ((-16, -28, 0), (0.9, 1, 0.25), 1.5, 1.3, 0.05), ((-16, 28, 0), (0.9, 1, 0.25), 1.5, 1.3, 0.05),
             ((-28, 14, 16), (1, 0.14, 0.03), 1.5, 1.2, 0.05), ((-6, 8, -9), (0.4, 0.24, 0.04), 1.3, 0.75, -0.02), ((6, 0, 20), (0.02, 0.02, 0.02), 1.3, 0.35, -0.03))
    sheet = np.zeros((44, 44 * len(looks), 4), dtype=np.float32)
    for k, (turned, light, strong, colour, lift) in enumerate(looks):
        pose(rig, {"Head": turned})
        glow.inputs[0].default_value = (*light, 1)
        px = flatten(cam.shoot(), 8, strong, colour, lift, outline=0.25, steps=18, sharpen=0.4)
        if k == 3:  # that hurt
            px[..., 1:3] *= 0.8
            px[..., 0] = np.minimum(px[..., 0] * 1.2, 1)
        sheet[:, k * 44:(k + 1) * 44] = px
    save(sheet, "Face")


def icons():
    """HUD art: a small beating heart."""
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


ALL = {"s_mug": mug, "s_icons": icons}
