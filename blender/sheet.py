"""Stacks preview pictures into one: python blender/sheet.py out.png width a b c"""
import os
import sys

from PIL import Image

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "previews")
out, width, names = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
images = [Image.open(os.path.join(here, n + ".png")).convert("RGB") for n in names]
images = [i.resize((width, i.height * width // i.width)) for i in images]
sheet = Image.new("RGB", (width, sum(i.height for i in images)))
y = 0
for i in images:
    sheet.paste(i, (0, y))
    y += i.height
sheet.save(out)
