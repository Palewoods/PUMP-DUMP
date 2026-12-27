"""Judge a shape before it gets any texture: clay from three sides, and its black outline.

    blender -b -P blender/clay.py -- car:car out.png"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

what, out = sys.argv[sys.argv.index("--") + 1:][:2]
module, name = what.split(":")
reset()
obj = join(getattr(importlib.import_module(module), name)(), name)
tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
shade = scene.display.shading
shade.light, shade.show_cavity, shade.cavity_type, shade.show_shadows = "STUDIO", True, "BOTH", True
scene.display.render_aa = "8"
scene.render.resolution_x, scene.render.resolution_y = 800, 520
scene.view_settings.view_transform = "Standard"
world = scene.world = bpy.data.worlds.new("w")
cam = scene.camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.data.clip_end = 1e5
cam.data.angle = math.radians(32)
pts = [Vector(c) for c in obj.bound_box]
mid = (Vector(map(min, zip(*pts))) + Vector(map(max, zip(*pts)))) / 2
radius = max((p - mid).length for p in pts)
tiles = []
for view, black in (((1, 0.45, 1.1), 0), ((-1, 0.3, 0.75), 0), ((0.8, 0.5, -1.2), 0), ((1, 0.06, 0), 1)):
    shade.color_type = "SINGLE"
    shade.light = "FLAT" if black else "STUDIO"
    shade.show_cavity = shade.show_shadows = not black
    shade.single_color = (0.01,) * 3 if black else (0.8, 0.76, 0.7)
    shade.background_type, shade.background_color = "VIEWPORT", (0.8, 0.77, 0.7) if black else (0.2, 0.19, 0.21)
    d = B(view).normalized()
    cam.location, cam.rotation_euler = mid + d * radius * (3.0 if black else 3.7), d.to_track_quat("Z", "Y").to_euler()
    scene.render.filepath = out + "_.png"
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(out + "_.png")
    px = np.empty(800 * 520 * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    tiles.append(px.reshape(520, 800, 4))
    bpy.data.images.remove(img)
os.remove(out + "_.png")
sheet = np.concatenate([np.concatenate(tiles[2:], 1), np.concatenate(tiles[:2], 1)], 0)
img = bpy.data.images.new("sheet", 1600, 1040)
img.pixels.foreach_set(sheet.ravel())
img.filepath_raw, img.file_format = out, "PNG"
img.save()
print("CLAY", name, tris, "triangles")
