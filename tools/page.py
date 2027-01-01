"""What goes behind the text of the itch page, out of what `blender/cover.py ... page` makes: page.py <picture.png> <out.png> [tall].
3840 by 2160, or as tall as you say. It ends in one flat colour, so the page can go on below it."""
import sys

import numpy as np
from PIL import Image

NIGHT = np.array((0x0B, 0x16, 0x1B))
WIDE, TALL = 3840, 2160

art = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float) * 0.8
tall = art.shape[0]
gone = np.clip((np.arange(tall) / tall - 0.48) / 0.3, 0, 1)
gone = np.round(gone * 12)[:, None, None] / 12  # in steps, like the rest of it
art = art * (1 - gone) + NIGHT * gone
assert (art[-1].round() == NIGHT).all()
page = Image.new("RGB", (WIDE, int(sys.argv[3]) if len(sys.argv) > 3 else TALL), tuple(int(c) for c in NIGHT))
page.paste(Image.fromarray(art.round().astype(np.uint8)).resize((WIDE, TALL), Image.NEAREST))
page.save(sys.argv[2], optimize=True)
