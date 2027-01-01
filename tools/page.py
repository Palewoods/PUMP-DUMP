"""What goes behind the text of the itch page, out of what `blender/cover.py ... page` makes: page.py <picture.png> <out.png>.
1920 by 1080, and it ends in one flat colour, so the page can go on below it."""
import sys

import numpy as np
from PIL import Image

NIGHT = np.array((0x0B, 0x16, 0x1B))

art = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float) * 0.8
tall = art.shape[0]
gone = np.clip((np.arange(tall) / tall - 0.72) / 0.26, 0, 1)
gone = np.round(gone * 12)[:, None, None] / 12  # in steps, like the rest of it
art = art * (1 - gone) + NIGHT * gone
assert (art[-1].round() == NIGHT).all()
Image.fromarray(art.round().astype(np.uint8)).resize((1920, 1080), Image.NEAREST).save(sys.argv[2])
