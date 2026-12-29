"""Rebuild SH010's 14 PC2 files without changing a Blender project or its live caches.

Blender 4.5.17, from 03_cache:
    blender -b SilkLab.blend --python-exit-code 1 -P rebuild.py
    blender -b SilkLab.blend --python-exit-code 1 -P rebuild.py -- --only Ribbon --out cloth_test
For the three procedural meshes, standalone Python 3.12 + NumPy 2.2.6:
    python -B rebuild.py --only Surface SprayFine Burst --out particles_test
"""
from pathlib import Path
import argparse, hashlib, runpy, struct, sys
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "rebuild"
PARTS = [(max(1, i*40), min(240, (i+1)*40+1)) for i in range(6)]
NAMES = {"Ribbon":469, "Surface":99456, "SprayFine":17940, "Burst":32552}
HEADER = struct.Struct("<12siiffi")


def load(name, **external):
    return runpy.run_path(str(SOURCE / (name + ".py")), init_globals=external)


def remapped(index, name, clock):
    t = clock(index)
    if name in ("Surface", "SprayFine") and 208 < index < 214:
        # Reach the first water impact on frame 211 despite the retimed shutter.
        b = 1-abs(index-211)/3.
        t -= (clock(211)-206)*(b*b*(3-2*b))
    if not 1 <= t <= 240:
        raise ValueError("Source sample outside 1-240")
    return t


def build(name, outdir, flight):
    if name == "Ribbon":
        original = load("ribbon")["result"]
        raw = lambda k: original[k-1]
    elif name == "Surface":
        raw = load("surface")["motion"]
    elif name == "SprayFine":
        spray = load("spray")["frame"]
        raw = lambda k: spray(k-1)
    else:
        raw = load("burst", motion=flight["motion"])["make_frames"]()
    from functools import lru_cache
    fetch = lru_cache(maxsize=4)(raw)
    def at(i):
        if name == "Burst":
            q = fetch(i)
        else:
            t = remapped(i, name, flight["clock"])
            k = int(t)
            v = t-k
            q = fetch(k) if not v else (1-v)*fetch(k)+v*fetch(k+1)
        q = np.asarray(q, dtype="<f4").reshape(-1, 3)
        if len(q) != NAMES[name] or not np.isfinite(q).all():
            raise ValueError("Invalid sample %s, %d" % (name, i))
        return q

    ranges = PARTS if name in ("Surface", "Burst") else [(1, 240)]
    for n, (first, last) in enumerate(ranges, 1):
        filename = ("%s_%02d.pc2" % (name,n)) if len(ranges)>1 else (name+".pc2")
        path = outdir / filename
        with path.open("xb") as dst:
            dst.write(HEADER.pack(b"POINTCACHE2\0",1,NAMES[name],1.,1.,last-first+1))
            for i in range(first,last+1):
                dst.write(at(i).tobytes())
        sha = hashlib.sha256()
        with path.open("rb") as src:
            for block in iter(lambda: src.read(1<<20), b""):
                sha.update(block)
        print("%s  %3d-%3d  %s" % (filename, first, last, sha.hexdigest()), flush=True)


def main():
    in_blender = "bpy" in sys.modules
    opts = argparse.ArgumentParser(description=__doc__)
    opts.add_argument("--out",default="rebuilt",help="New output folder, relative to this file")
    opts.add_argument("--only",nargs="+",choices=list(NAMES),default=list(NAMES))
    args = opts.parse_args((sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []) if in_blender else sys.argv[1:])
    if "Ribbon" in args.only and not in_blender:
        opts.error("Ribbon requires Blender. Open SilkLab.blend or pass --only Surface SprayFine Burst.")
    folder = (HERE / args.out).resolve()
    folder.mkdir(exist_ok=False)
    print("NumPy", np.__version__, flush=True)
    flight = load("flight")
    for name in dict.fromkeys(args.only):
        build(name, folder, flight)


if __name__ == "__main__":
    main()

