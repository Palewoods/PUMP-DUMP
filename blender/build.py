"""Builds the game's models: textures, FBX files for Unity, .blend sources and preview pictures.

    blender -b -P blender/build.py -- revolver shotgun      (some)
    blender -b -P blender/build.py -- all                   (everything)
"""
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib

import lib

models = {}
for module in ("weapons", "variants", "heart", "characters", "zombie", "ritual", "effigy", "crew", "neighbours", "company", "city", "metro", "tower", "upstairs", "thrasher", "wards", "hospital", "customer", "props", "scenery", "suburb", "homes", "yard", "ship", "places", "keys", "car", "hands", "firstperson", "interface"):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), module + ".py")):
        models.update(importlib.import_module(module).ALL)
wanted = sys.argv[sys.argv.index("--") + 1:]
if wanted == ["all"]:
    wanted = list(models)
for name in wanted:
    start = time.time()
    if name[:2] not in ("s_", "v_"):
        lib.reset()
    try:
        models[name]()
        print(f"BUILT {name} in {time.time() - start:.1f}s")
    except Exception:  # and on with the rest
        traceback.print_exc()
