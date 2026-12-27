"""Frames of a first-person sheet on the 640 x 360 screen they're for: python blender/film.py out.png Sheet columns frame..."""
import json
import os
import sys

from PIL import Image

out, name, columns, *frames = sys.argv[1:]
root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "unity", "Assets", "Sprites", name)
sheet, info = Image.open(root + ".png").convert("RGBA"), json.load(open(root + ".json"))
columns, frames = int(columns), [int(f) for f in frames] or range(info["count"])
w, h = info["width"], info["height"]
film = Image.new("RGB", (columns * 640, -(-len(frames) // columns) * 360))
for i, f in enumerate(frames):
    r, c = divmod(f, info["columns"])
    screen = Image.new("RGBA", (640, 360), (72, 58, 60, 255))
    screen.alpha_composite(sheet.crop((c * w, r * h, c * w + w, r * h + h)), (info["x"], info["y"]))
    film.paste(screen.convert("RGB"), (i % columns * 640, i // columns * 360))
film.save(out)
