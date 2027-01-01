"""What goes behind the text of the itch page, out of what `blender/cover.py ... page` makes: page.py <picture.png> <out.png>.
The picture's 1920 by 1080, with one flat colour under it down to LONG, so it doesn't start again on a long page."""
import sys

import numpy as np
from PIL import Image

NIGHT = np.array((0x0B, 0x16, 0x1B))
LONG = 8000

art = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float) * 0.8
tall = art.shape[0]
gone = np.clip((np.arange(tall) / tall - 0.72) / 0.26, 0, 1)
gone = np.round(gone * 12)[:, None, None] / 12  # in steps, like the rest of it
art = art * (1 - gone) + NIGHT * gone
assert (art[-1].round() == NIGHT).all()
page = Image.new("RGB", (1920, LONG), tuple(int(c) for c in NIGHT))
page.paste(Image.fromarray(art.round().astype(np.uint8)).resize((1920, 1080), Image.NEAREST))
page.save(sys.argv[2], optimize=True)
