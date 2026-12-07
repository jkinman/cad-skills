"""
cabinet v2 -- 45 deg end-mitre toolpath for the 4 CNC parts, one 4x4 sheet.

Cut with a 90 deg V-groove bit (YONICO 14996: 1.000 in / 25.4 mm diameter,
1/2 in shank, 2 flute). Run in SETUP A on the same sheet as side-a, after it
and before the sheet is flipped for side-b.

Geometry taken from the model (body_topology of the four "Cut" bodies):
every mitre is a full-thickness 45 deg bevel, sharp corner on the BOTTOM face
and the top face set back 12.7 mm, i.e.
    left  end, x = x0 : plane x - z = x0          (z = 0 at the bottom face)
    right end, x = x1 : plane x + z = x1
so in every case the bit's apex sits on the part's bottom outer edge and the
flank facing into the part cuts the bevel.

Why a V-bit and not a chamfer router bit: the bevel runs the whole 12.7 mm
thickness corner to corner. A 90 deg cone reaches its full 25.4 mm diameter
exactly 12.7 mm above the apex, so the apex has to be at the bottom face; any
higher and the top edge is left with a land.

To keep the point off the table the apex stops LIFT above the bottom face,
which leaves a LIFT-thick film along the bottom edge. That film also holds the
part in the sheet until side-b profiles it out. Set T below to the measured
stock thickness: the plane and the finished bevel are corner-to-corner for
whatever T is, because the apex x is derived from T each pass.
"""
import math
import os
MM = 25.4

T     = 12.7     # measured stock thickness, mm -- CHECK THE ACTUAL SHEET
LIFT  = 0.2      # apex height above the bottom face (film left on the edge)
PASSES = (0.2, 0.4, 0.6, 0.8, 1.0)   # fraction of (T-LIFT) per pass
XY    = 1.0      # in/s
ZF    = 0.3      # in/s plunge
RPM   = 13000
SAFE  = 0.25     # in

# (part, side, X, y0, y1) -- y range is the bevel's extent on the TOP face;
# it is also the full width of the part at that end.  Sheet coords, mm.
MITRES = [
    ("frame l",      "L",   10.0,   10.0, 144.4038405),
    ("frame l",      "R", 1210.0,   10.0, 180.0),
    ("frame r",      "L",   10.0,  192.0, 362.0),
    ("frame r",      "R", 1210.0,  192.0, 326.4038405),
    ("frame top",    "L",   10.0,  374.0, 544.0),
    ("frame top",    "R",  510.0,  374.0, 544.0),
    ("frame bottom", "L",  522.0,  374.0, 508.4038405),
    ("frame bottom", "R", 1022.0,  374.0, 508.4038405),
]


def f(v): return f"{v/MM:.4f}"


def apex_x(side, X, z_t):
    """x of the apex for a pass whose apex is at z_t, so the flank stays on
    the model plane.  right end plane x+z = X-T ; left end plane x-z = X+T."""
    return X - T - z_t if side == "R" else X + T + z_t


HDR = [
    "' cabinet v2 -- 4x4 sheet, SETUP A, MITRES (8 x 45 deg bevels)",
    "' ShopBot SB3 part file -- ALL COORDINATES IN INCHES",
    "' Run on the same setup as side-a: same X0Y0, Z0 on the top face.",
    "' Cutter 90 deg V-groove bit, 1.000 in dia, 1/2 in shank (YONICO 14996).",
    f"' Spindle {RPM} rpm. Feeds {XY} in/s XY, {ZF} in/s Z.",
    f"' Stock {T:.2f} mm. Apex stops {LIFT:.1f} mm above the bottom face: the point",
    "' never touches the table and a film is left on the edge to hold the part.",
    "' If the whole sheet is thicker than Z0+12.7 the point reaches further, so",
    "' RE-ZERO Z0 IF THE SHEET HAS BEEN RE-SEATED SINCE side-a.",
    "' Cut order: 5 depth passes, shallowest first. Then flip for side-b.",
    "' SO,1,1 / SO,1,0 = spindle output 1. Air-cut first.",
]


def main():
    L = list(HDR)
    L += ["SA", "VS,3.0,1.0", f"MS,{XY},{ZF},0.4,0.15", f"TR,{RPM}", "SO,1,1"]

    for pi, frac in enumerate(PASSES):
        z_t = -(T - LIFT) * frac
        L.append(f"' ===== pass {pi+1}/{len(PASSES)}  apex {z_t:.2f} mm =====")
        for name, side, X, y0, y1 in MITRES:
            xt = apex_x(side, X, z_t)
            # outer reach of the far flank at the top face, for the record
            far = (xt - z_t) if side == "R" else (xt + z_t)
            L.append(f"' {name} {side} end  x {X:.1f}  apex x {xt:.2f}  "
                     f"far flank reaches x {far:.2f}")
            a, b = (y0, y1) if pi % 2 == 0 else (y1, y0)
            L.append(f"J3,{f(xt)},{f(a)},{SAFE}")
            L.append(f"M3,{f(xt)},{f(a)},{f(z_t)}")
            L.append(f"M2,{f(xt)},{f(b)}")
            L.append(f"JZ,{SAFE}")

    L += ["SO,1,0", "J3,0.0000,0.0000,1.0000", "END"]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cnc", "cabinet-v2-4x4-mitres.sbp")
    open(out, "w").write("\n".join(L) + "\n")
    print("wrote", out, len(L), "lines")

    # ---------------- validation ----------------
    print(f"\nstock T={T}  lift={LIFT}  passes={len(PASSES)}")
    print(f"{'part':13s}{'end':4s}{'plane':>22s}{'y range':>18s}{'far reach':>10s}")
    for name, side, X, y0, y1 in MITRES:
        z_t = -(T - LIFT)
        xt = apex_x(side, X, z_t)
        plane = f"x - z = {X:g}" if side == "L" else f"x + z = {X:g}"
        far = (xt - z_t) if side == "R" else (xt + z_t)
        print(f"{name:13s}{side:4s}{plane:>22s}{y0:8.1f}..{y1:<8.1f}{far:10.2f}")
        # the apex must sit inside the part's own bottom face
        if side == "R":
            assert X - T - 1e-6 <= xt <= X + 1e-6, (name, side, xt)
        else:
            assert X - 1e-6 <= xt <= X + T + 1e-6, (name, side, xt)
        assert 0 <= y0 < y1 <= 1220
        # and it must not run off the sheet's low-y edge
        assert y0 >= 0
    print("\nall apexes inside their part's bottom face; y runs on the sheet")

    # total path length and time
    tot = sum((y1 - y0) for _, _, _, y0, y1 in MITRES)
    print(f"bevel length {tot:.0f} mm x {len(PASSES)} passes = {tot*len(PASSES)/1000:.2f} m")
    print(f"at {XY} in/s = {XY*MM:.1f} mm/s -> {tot*len(PASSES)/(XY*MM)/60:.1f} min of cutting")


if __name__ == "__main__":
    main()
