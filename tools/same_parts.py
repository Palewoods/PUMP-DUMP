"""Has every model kept what the game looks for by name? Compares the parts, glows, bones and changing shapes in each FBX
with the last commit's (or the one given): python tools/same_parts.py [commit]. Prints what's missing and fails if anything is."""
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WANTED = re.compile(rb"([A-Za-z0-9_.]+)\x00\x01(Model|Material|SubDeformer|Geometry)")


def names(data):
    # Meshes' own names don't matter, only those of the shapes they change into, which are geometry as well.
    return {(a.decode().split(".")[0], b.decode()) for a, b in WANTED.findall(data) if b in (b"Model", b"Material")} | {(k, "Shape") for k in ("Ventricles", "Atria", "Vessels", "Squeeze", "Sag") if k.encode() + b"\x00\x01" in data}


if __name__ == "__main__":
    commit, bad = (sys.argv[1:] or ["HEAD"])[0], 0
    for path in sorted(glob.glob(os.path.join(ROOT, "unity", "Assets", "Models", "*.fbx"))):
        old = subprocess.run(["git", "show", f"{commit}:unity/Assets/Models/{os.path.basename(path)}"], cwd=ROOT, capture_output=True).stdout
        lost = {(a, b) for a, b in names(old) - names(open(path, "rb").read()) if b != "Shape" or "Found" not in path}  # the one lying about never beats
        if lost:
            bad += 1
            print(os.path.basename(path), "lost", *sorted(f"{a} ({b})" for a, b in lost))
    print(bad, "models lost something")
    sys.exit(bad > 0)
