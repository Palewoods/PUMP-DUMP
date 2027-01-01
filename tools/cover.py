"""The name on the picture blender/cover.py makes: cover.py <picture.png> <out.png>. 630 by 500, which is what itch asks for."""
import os
import sys

from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDE, TALL, PIXEL = 630, 500, 2

art = Image.open(sys.argv[1]).convert("RGB").resize((WIDE // PIXEL, TALL // PIXEL), Image.BOX)
shade = Image.new("L", art.size)
shade.putdata([int(255 * min(1, max(0, (y / art.height - 0.55) / 0.4)) ** 1.2 * 0.85) for y in range(art.height) for _ in range(art.width)])
art.paste((9, 2, 4), mask=shade)
art = art.resize((WIDE, TALL), Image.NEAREST).convert("RGBA")

logo = Image.open(os.path.join(ROOT, "unity", "Assets", "Interface", "Logo.png")).convert("RGBA")
logo = logo.crop(logo.getbbox())
tall = round(logo.height * 596 / logo.width)
logo = logo.resize((logo.width * 4, logo.height * 4), Image.NEAREST).resize((596, tall), Image.LANCZOS)
at = ((WIDE - 596) // 2, TALL - tall - 8)
under = Image.new("RGBA", art.size)
under.paste((0, 0, 0, 255), (at[0], at[1] + 4), logo.getchannel("A"))
for blur in (12, 4):
    art.alpha_composite(under.filter(ImageFilter.GaussianBlur(blur)))
art.alpha_composite(logo, at)
art.convert("RGB").save(sys.argv[2])
