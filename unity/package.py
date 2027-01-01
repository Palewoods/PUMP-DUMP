"""Packs the built game (kit.cmd Player) for other people: dist/PUMP-DUMP-demo-windows.zip."""
import os
import re
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD, OUT = os.path.join(HERE, "Build"), os.path.join(ROOT, "dist", "PUMP-DUMP-demo-windows.zip")
EXTRA = {
    "README.txt": os.path.join(HERE, "README-demo.txt"), "LICENSE.txt": os.path.join(ROOT, "LICENSE"),
    "FiraMono-LICENSE.txt": os.path.join(HERE, "Assets", "Fonts", "FiraMono-LICENSE.txt"),
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as pack:
    for folder, inside, files in os.walk(BUILD):
        inside[:] = [d for d in inside if not d.endswith("_DoNotShip")]
        for name in files:
            path = os.path.join(folder, name)
            inside_zip = "PUMP&DUMP/" + os.path.relpath(path, BUILD).replace(os.sep, "/")
            if name == "PumpDump.dll":  # says where on this computer it was built, which is nobody's business
                with open(path, "rb") as file:
                    code = re.sub(rb"[A-Z]:\\[^\0]*?([^\\\0]+\.pdb)", lambda m: m[1].ljust(len(m[0]), b"\0"), file.read())
                assert b"Users" + b"\\" not in code
                pack.writestr(inside_zip, code, zipfile.ZIP_DEFLATED, 9)
                continue
            pack.write(path, inside_zip)
    for name, path in EXTRA.items():
        pack.write(path, "PUMP&DUMP/" + name)
    assert "PUMP&DUMP/PUMP&DUMP.exe" in pack.namelist(), "build it first: kit.cmd Player"
print(f"{OUT}: {os.path.getsize(OUT) / 1e6:.0f} MB")
