"""
cabinet v2 -- FLAT JOIN version.  One 4x4 sheet, ONE setup, no flip.

Redesign: all mitres, dados and rabbets removed.  The carcass is a plain
rectangular box, every part a flat rectangle, every edge square.

    cabinet outer      511.4 W x 170 D x 1200 H
    sides  x2          1174.6 x 170 x 12.7     (1200 - 2 x 12.7, unchanged)
    caps   x2          511.4  x 170 x 12.7     (511.4 is the full outer width)

The carcass is widened from 500 to 511.4 so the already-cut 484.8 mm shelves
drop in without trimming: internal width becomes 486.0, giving 1.2 mm of
clearance (0.6 per side).  Only the two caps change size; the sides are the
same 1174.6 mm as before.

CONSEQUENCE: the 486.0 opening is 11.4 mm wider than the 474.6 mm doors the
user already cut.  Fix with two stiles 5.7 x 12.7 running only the door height
(~620 mm) on the inner front edges of the sides, cut from offcut -- they sit
outside the shelf zone, so the shelves are unaffected.

CUTTER: SpeTool 1/4 in compression spiral (B09DTSXTRD, 6.35 mm, 1 in CL).
Every cut here is a through profile, so the bit is used exactly as intended:
two passes, the full-depth second one letting the downcut half clean the top.
Feeds 15000 rpm, 1.8 in/s XY, 0.4 in/s Z -> chipload 0.0036 in.
"""
import os

MM = 25.4
R = 3.175          # 1/4 in cutter radius
T = 12.7           # stock thickness
XY = 1.8; ZF = 0.4; RPM = 15000; SAFE = 0.25
PASSES = (-6.35, -13.2)   # rough 6.35, then through + 0.5 into spoilboard

SIDE_LEN = 1200.0 - 2 * T          # 1174.6
OUTER_W = 511.4                    # widened from 500: internal 486.0
CAP_W, CAP_D = OUTER_W, 170.0

# sheet layout (mm), 12 mm between parts
PARTS = [
    ("side l",   10.0,   10.0, 10.0 + SIDE_LEN, 10.0 + 170.0),
    ("side r",   10.0,  192.0, 10.0 + SIDE_LEN, 192.0 + 170.0),
    ("cap a",    10.0,  374.0, 10.0 + CAP_W,    374.0 + CAP_D),
    ("cap b",   533.4,  374.0, 533.4 + CAP_W,   374.0 + CAP_D),
]


def rect_ccw(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def offset_out(poly, r):
    """offset a CCW convex polygon outward by r"""
    n = len(poly); out = []
    segs = []
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        L = (dx * dx + dy * dy) ** 0.5
        nx, ny = dy / L, -dx / L
        segs.append(((x1 + nx * r, y1 + ny * r), (x2 + nx * r, y2 + ny * r)))
    for i in range(n):
        (ax, ay), (bx, by) = segs[i - 1]
        (cx, cy), (dx_, dy_) = segs[i]
        d1 = (bx - ax, by - ay); d2 = (dx_ - cx, dy_ - cy)
        den = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(den) < 1e-12:
            out.append((cx, cy)); continue
        t = ((cx - ax) * d2[1] - (cy - ay) * d2[0]) / den
        out.append((ax + t * d1[0], ay + t * d1[1]))
    return out


def f(v): return f"{v / MM:.4f}"


HDR = [
    "' cabinet v2 FLAT JOIN -- 4x4 sheet, single setup, no flip",
    "' ShopBot SB3 part file -- ALL COORDINATES IN INCHES",
    "' Sheet 1220 x 1220 mm. X0Y0 = sheet lower-left. Z0 = top of stock.",
    "' Cutter 1/4 in COMPRESSION spiral (SpeTool B09DTSXTRD, 6.35 mm, 2 flute).",
    f"' Spindle {RPM} rpm. Feeds {XY} in/s XY, {ZF} in/s Z (chipload 0.0036 in).",
    "' Parts: 2 sides 1174.6 x 170, 2 caps 511.4 x 170. All profiles, no joinery.",
    f"' Profile passes {PASSES[0]} mm then {PASSES[1]} mm (0.5 into the spoilboard).",
    "' No dados, no rabbets, no mitres, no sheet flip -- everything is square.",
    "' NOTE: each part goes fully free on the finish pass. Add tabs or screw the",
    "' offcuts down if you have seen parts shift. SO,1,1 / SO,1,0 = spindle.",
]


def main():
    L = list(HDR)
    L += ["SA", "VS,3.0,1.0", f"MS,{XY},{ZF},0.4,0.2", f"TR,{RPM}", "SO,1,1"]
    paths = []
    for name, x0, y0, x1, y1 in PARTS:
        poly = rect_ccw(x0, y0, x1, y1)
        off = offset_out(poly, R)
        path = off[::-1]            # keep the direction the old files used
        paths.append((name, path))
        sx, sy = path[0]
        L.append(f"' --- {name} profile  {x1-x0:.1f} x {y1-y0:.1f} mm ---")
        L.append(f"J3,{f(sx)},{f(sy)},{SAFE}")
        for z in PASSES:
            L.append(f"M3,{f(sx)},{f(sy)},{f(z)}")
            for q in path[1:]:
                L.append(f"M2,{f(q[0])},{f(q[1])}")
            L.append(f"M2,{f(sx)},{f(sy)}")
            L.append(f"JZ,{SAFE}")
    L += ["SO,1,0", "J3,0.0000,0.0000,1.0000", "END"]

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cnc", "cabinet-v2-4x4-flat-cut.sbp")
    open(out, "w").write("\n".join(L) + "\n")
    print("wrote", out, len(L), "lines")

    # ---------------- validation ----------------
    print("\npart list:")
    tot = 0.0
    for name, x0, y0, x1, y1 in PARTS:
        a = (x1 - x0) * (y1 - y0)
        tot += a
        print(f"  {name:8s} {x1-x0:7.1f} x {y1-y0:6.1f} mm   area {a/1e6:.3f} m2")
    print(f"  parts total {tot/1e6:.4f} m2 on a {1.220*1.220:.3f} m2 sheet = {100*(tot/1e6)/(1.220*1.220):.1f}%")

    # every toolpath on the sheet
    for name, path in paths:
        xs = [p[0] for p in path]; ys = [p[1] for p in path]
        assert min(xs) > 0 and max(xs) < 1220, (name, "x off sheet")
        assert min(ys) > 0 and max(ys) < 1220, (name, "y off sheet")
    print("\nall toolpaths inside the sheet")

    # clearance between neighbouring profiles
    import itertools
    for (n1, p1), (n2, p2) in itertools.combinations(paths, 2):
        d = min(((a[0]-b[0])**2 + (a[1]-b[1])**2) ** 0.5 for a in p1 for b in p2)
        print(f"  profile spacing {n1}/{n2}: {d:.1f} mm centreline")
        assert d > 0

    # cut time
    total = 0.0
    for name, path in paths:
        per = sum(((path[i][0]-path[i-1][0])**2 + (path[i][1]-path[i-1][1])**2)**0.5
                  for i in range(1, len(path)))
        per += ((path[0][0]-path[-1][0])**2 + (path[0][1]-path[-1][1])**2)**0.5
        total += per * len(PASSES)
    print(f"\nprofile length x2 passes = {total/1000:.2f} m -> {total/(XY*MM)/60:.1f} min cutting")


if __name__ == "__main__":
    main()
