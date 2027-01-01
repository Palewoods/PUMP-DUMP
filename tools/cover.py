"""The name on the picture blender/cover.py makes: cover.py <picture.png> <out.png>. 1260 by 1000: twice what itch
asks for, or it goes soft on sharp screens."""
import os
import sys

from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDE, TALL, PIXEL = 1260, 1000, 2

art = Image.open(sys.argv[1]).convert("RGB").resize((WIDE // PIXEL, TALL // PIXEL), Image.NEAREST)
shade = Image.new("L", art.size)
shade.putdata([int(255 * min(1, max(0, (0.42 - y / art.height) / 0.42)) * 0.8) for y in range(art.height) for _ in range(art.width)])
art.paste((2, 6, 9), mask=shade)
art = art.resize((WIDE, TALL), Image.NEAREST).convert("RGBA")

logo = Image.open(os.path.join(ROOT, "unity", "Assets", "Interface", "Logo.png")).convert("RGBA")
logo = logo.crop(logo.getchannel("A").point(lambda a: 255 * (a > 60)).getbbox())
tall = round(logo.height * 1190 / logo.width)
logo = logo.resize((logo.width * 12, logo.height * 12), Image.NEAREST).resize((1190, tall), Image.BOX)  # its pixels kept hard
at = ((WIDE - logo.width) // 2, 14)
under = Image.new("RGBA", art.size)
under.paste((0, 0, 0, 255), (at[0], at[1] + 8), logo.getchannel("A"))
for blur in (24, 6):
    art.alpha_composite(under.filter(ImageFilter.GaussianBlur(blur)))
art.alpha_composite(logo, at)
art.convert("RGB").save(sys.argv[2])
