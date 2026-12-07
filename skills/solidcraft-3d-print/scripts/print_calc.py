#!/usr/bin/env python3
"""Numbers and checks for FDM 3D printing. Python 3 standard library only.

Subcommands
-----------
  wall   --nozzle 0.4 [--target 1.6]
         Wall widths that print as whole perimeters, and the nearest to a target.

  layers --layer 0.2 [--first 0.2] --height 25
         Snap a height (or a thickness) to a whole number of layers.

  fit    --size 8 --kind hole|peg|slot|press|slide [--clearance 0.2]
         Model size for a part that must fit a real size (hole for a pin, peg for a hole).

  check  part.stl [--bed 220 220 250] [--overhang 45]
         Mesh check of an exported STL: triangle count, bbox, volume, watertight,
         sits on the bed (z min = 0), fits the bed, bed contact area, overhang area.

Examples
--------
  python3 print_calc.py wall --nozzle 0.4 --target 1.5
  python3 print_calc.py layers --layer 0.2 --height 25.1
  python3 print_calc.py fit --size 3 --kind hole
  python3 print_calc.py check tray.stl --bed 256 256 256
"""
import argparse
import math
import struct
import sys
from collections import Counter

# Default clearances (mm, per side unless noted), for a 0.4 mm nozzle on a
# tuned printer. They are starting values: print the fit test in SKILL.md 6.
FIT = {
    # kind: (clearance per side, what it is for)
    "press": (0.05, "press fit, needs force, no glue"),
    "slide": (0.20, "sliding fit, moves freely (lids, drawers)"),
    "hole":  (0.20, "a hole for a pin or screw shank (radius grows by this)"),
    "peg":   (0.20, "a peg into a printed hole (radius shrinks by this)"),
    "slot":  (0.25, "a slot or rail, per side"),
}


def cmd_wall(a):
    n = a.nozzle
    print(f"nozzle {n} mm, line width ~{n:.2f} mm (slicer default = nozzle)")
    print("perimeters  wall mm")
    for k in range(1, 7):
        print(f"  {k}          {k * n:.2f}")
    if a.target:
        k = max(1, round(a.target / n))
        print(f"target {a.target} mm -> use {k * n:.2f} mm ({k} perimeters)")
        if k < 2:
            print("WARNING: a 1-perimeter wall is weak and may have gaps; use >= 2.")


def cmd_layers(a):
    first = a.first if a.first is not None else a.layer
    h = a.height
    if h <= first:
        print(f"height {h} <= first layer {first}: use {first} mm (1 layer)")
        return
    k = round((h - first) / a.layer)
    snapped = first + k * a.layer
    print(f"layer {a.layer} (first {first}): {h} mm -> {snapped:.3f} mm "
          f"({k + 1} layers)")
    if abs(snapped - h) > 1e-9:
        print("Use the snapped value so the top face lands on a layer boundary.")


def cmd_fit(a):
    c, what = FIT[a.kind]
    if a.clearance is not None:
        c = a.clearance
    s = a.size
    if a.kind in ("hole", "slide", "slot"):
        model = s + 2 * c
        print(f"{a.kind}: real {s} mm -> model {model:.2f} mm "
              f"(+{c} per side; {what})")
        if a.kind == "hole":
            print("A horizontal hole (axis parallel to the bed) prints oval: "
                  "use a teardrop or a flat-top hole, or add 0.1 mm more.")
    elif a.kind in ("peg", "press"):
        model = s - 2 * c
        print(f"{a.kind}: real hole {s} mm -> model peg {model:.2f} mm "
              f"(-{c} per side; {what})")


def read_stl(path):
    data = open(path, "rb").read()
    tris = []
    if data[:5] == b"solid" and b"facet" in data[:400]:
        verts = []
        for line in data.decode("ascii", "replace").splitlines():
            line = line.strip()
            if line.startswith("vertex"):
                verts.append(tuple(float(v) for v in line.split()[1:4]))
                if len(verts) == 3:
                    tris.append(verts)
                    verts = []
        return tris
    n = struct.unpack("<I", data[80:84])[0]
    if len(data) != 84 + n * 50:
        sys.exit(f"{path}: size {len(data)} does not match {n} triangles")
    off = 84
    for _ in range(n):
        v = struct.unpack("<12f", data[off:off + 48])
        tris.append([v[3:6], v[6:9], v[9:12]])
        off += 50
    return tris


def cmd_check(a):
    tris = read_stl(a.stl)
    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    edges = Counter()
    vol = 0.0
    over_area = 0.0
    total_area = 0.0
    cos_lim = math.sin(math.radians(a.overhang + 1.0))  # |nz| of a face tilted this far from vertical; 1 deg slack for mesh facets
    for t in tris:
        for p in t:
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
        for i, j in ((0, 1), (1, 2), (2, 0)):
            e = tuple(sorted((tuple(round(c, 4) for c in t[i]),
                              tuple(round(c, 4) for c in t[j]))))
            edges[e] += 1
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = t
        vol += (x1 * (y2 * z3 - y3 * z2) - x2 * (y1 * z3 - y3 * z1)
                + x3 * (y1 * z2 - y2 * z1)) / 6.0
        ux, uy, uz = x2 - x1, y2 - y1, z2 - z1
        vx, vy, vz = x3 - x1, y3 - y1, z3 - z1
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz)
        if ln == 0:
            continue
        area = ln / 2
        total_area += area
        nz /= ln
        if -0.999 <= nz < -cos_lim:
            over_area += area  # facing down, steeper than the limit, not flat
    # flat down-facing area at z min is bed contact; above it, bridges
    zmin = lo[2]
    bed_area = 0.0
    for t in tris:
        if all(abs(p[2] - zmin) < 1e-3 for p in t):
            (x1, y1, _), (x2, y2, _), (x3, y3, _) = t
            bed_area += abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2
    flat_down_not_bed = 0.0
    for t in tris:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = t
        ux, uy, uz = x2 - x1, y2 - y1, z2 - z1
        vx, vy, vz = x3 - x1, y3 - y1, z3 - z1
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz)
        if ln and nz / ln < -0.999 and min(z1, z2, z3) > zmin + 1e-3:
            flat_down_not_bed += ln / 2

    bad = sum(1 for c in edges.values() if c != 2)
    size = [hi[i] - lo[i] for i in range(3)]
    print(f"file:        {a.stl}")
    print(f"triangles:   {len(tris)}")
    print(f"bbox min:    {[round(v, 3) + 0.0 for v in lo]}")
    print(f"bbox max:    {[round(v, 3) for v in hi]}")
    print(f"size mm:     {[round(v, 3) for v in size]}")
    print(f"volume mm3:  {abs(vol):.1f}  (compare with SolidCraft measure)")
    print(f"open edges:  {bad}  -> {'WATERTIGHT' if bad == 0 else 'NOT WATERTIGHT'}")
    ok = bad == 0
    if abs(zmin) > 0.01:
        print(f"ON BED:      NO, z min = {zmin:.3f}. Export with "
              f"lay_on_print_faces: true after body.print_face, or move the part.")
        ok = False
    else:
        print("on bed:      yes (z min = 0)")
    print(f"bed contact: {bed_area:.1f} mm2")
    if bed_area < 100:
        print("WARNING: bed contact under 100 mm2; add a brim or a flat base.")
    print(f"overhang:    {over_area:.1f} mm2 facing down steeper than "
          f"{a.overhang} deg from vertical (needs support or a redesign)")
    print(f"bridges:     {flat_down_not_bed:.1f} mm2 of flat down-facing area "
          f"above the bed (bridged or supported)")
    if a.bed:
        fits = all(size[i] <= a.bed[i] for i in range(3))
        print(f"bed {a.bed}: {'fits' if fits else 'DOES NOT FIT'}")
        ok = ok and fits
    print("RESULT:      " + ("PASS" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("wall")
    w.add_argument("--nozzle", type=float, default=0.4)
    w.add_argument("--target", type=float)
    l = sub.add_parser("layers")
    l.add_argument("--layer", type=float, default=0.2)
    l.add_argument("--first", type=float)
    l.add_argument("--height", type=float, required=True)
    f = sub.add_parser("fit")
    f.add_argument("--size", type=float, required=True)
    f.add_argument("--kind", choices=sorted(FIT), required=True)
    f.add_argument("--clearance", type=float)
    c = sub.add_parser("check")
    c.add_argument("stl")
    c.add_argument("--bed", type=float, nargs=3)
    c.add_argument("--overhang", type=float, default=45.0,
                   help="largest unsupported angle from vertical (default 45)")
    a = p.parse_args()
    {"wall": cmd_wall, "layers": cmd_layers, "fit": cmd_fit, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
