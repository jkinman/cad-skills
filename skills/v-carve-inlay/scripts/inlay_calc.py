#!/usr/bin/env python3
"""V-carve inlay calculator with tool-library lookup.

  List tools:   python3 inlay_calc.py --list [--role vcarve_detail]
  Show a tool:  python3 inlay_calc.py --show amana-46473
  Plan a job:   python3 inlay_calc.py --vbit amana-46473 --clear spetool-downcut-1-4 \
                    --D 0.25 --G 0.02 --F 0.04 --Tm 0.5 --Tf 1.0 --wmin 0.05 --sharp-cam

Units: inches (the library is in inches). --angle may be given instead of --vbit
(included angle, sharp tip) for a bit not in the library.
--sharp-cam : your CAM treats the bit as a sharp-pointed V-bit (Carbide Create, most
              V-carve tools). The script then applies the tip correction (F10-F12).
"""
import argparse, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Shared library: $CAD_TOOL_LIBRARY, else <repo>/tools/tool_library.json, else a local copy.
_CANDIDATES = [
    os.environ.get("CAD_TOOL_LIBRARY"),
    os.path.join(HERE, "..", "..", "..", "tools", "tool_library.json"),
    os.path.join(HERE, "..", "references", "tool_library.json"),
]
LIB = next((os.path.normpath(c) for c in _CANDIDATES if c and os.path.exists(c)),
           os.path.normpath(_CANDIDATES[1]))

p = argparse.ArgumentParser()
p.add_argument("--lib", default=LIB)
p.add_argument("--list", action="store_true")
p.add_argument("--role")
p.add_argument("--show")
p.add_argument("--vbit", help="tool id of the V-carve bit")
p.add_argument("--clear", help="tool id of the clearance bit")
p.add_argument("--angle", type=float, help="included angle if no --vbit")
p.add_argument("--tip", type=float, default=0.0, help="tip diameter if no --vbit")
p.add_argument("--cutlen", type=float, help="cutting length if no --vbit")
p.add_argument("--D", type=float)
p.add_argument("--G", type=float, default=0.02)
p.add_argument("--F", type=float, default=0.10, help="REAL top gap wanted after seating")
p.add_argument("--Tm", type=float)
p.add_argument("--Tf", type=float)
p.add_argument("--wmin", type=float, help="thinnest line width in design")
p.add_argument("--surface", type=float, default=0.03)
p.add_argument("--bandsaw", action="store_true")
p.add_argument("--sharp-cam", action="store_true")
p.add_argument("--collets", default="0.25,0.125", help="collet sizes you own, inches, comma list")
a = p.parse_args()

lib = json.load(open(a.lib))
tools = {t["id"]: t for t in lib["tools"]}

if a.list:
    for t in lib["tools"]:
        if a.role and a.role not in t.get("roles", []):
            continue
        ang = t.get("angle_included_deg")
        print(f"{t['id']:28} {t['type']:20} roles={','.join(t['roles'])}"
              + (f" angle={ang}deg incl tip={t.get('tip_diameter')}" if ang else f" dia={t.get('cut_diameter')}"))
    sys.exit(0)
if a.show:
    print(json.dumps(tools[a.show], indent=2)); sys.exit(0)

for need in ("D", "Tm"):
    if getattr(a, need) is None:
        sys.exit(f"--{need} is required to plan a job")

warn = []
if a.vbit:
    vb = tools[a.vbit]
    half = vb["angle_per_side_deg"]
    tip = vb.get("tip_diameter") or 0.0
    cutlen = vb.get("cutting_length")
    warn += vb.get("warnings", [])
    shanks = [vb.get("shank")]
elif a.angle:
    half, tip, cutlen, shanks = a.angle / 2, a.tip, a.cutlen, []
else:
    sys.exit("give --vbit <id> or --angle")
cl = tools.get(a.clear) if a.clear else None
if cl:
    shanks.append(cl.get("shank")); warn += cl.get("warnings", [])

t = math.tan(math.radians(half))
dz = tip / t if (a.sharp_cam and tip > 0) else 0.0
S = a.D - a.G - dz            # programmed plug start depth
Fp = a.F + dz                 # programmed top gap / plug flat depth
Pcut = S + Fp                 # = D - G + F
B = a.Tm - Pcut
H = a.Tm - (a.D - a.G)        # physical: plug seats with walls at D - G
Wfull = tip + 2 * a.D * t
r = lambda x: f"{x:.4f}"

print(f"V-bit: {a.vbit or 'manual'}  per-side angle {half} deg  t = {t:.4f}  tip = {tip}")
if cl: print(f"Clearance bit: {cl['id']} dia {cl['cut_diameter']}")
print(f"Tip correction dz = tip/t = {r(dz)}  ({'applied: CAM treats bit as sharp' if dz else 'not applied'})")
print(f"S (programmed plug start depth) = D - G - dz = {r(S)}")
print(f"F (programmed plug flat depth / top gap) = F_real + dz = {r(Fp)}")
print(f"Pcut = S + F = {r(Pcut)}")
print(f"B = Tm - Pcut = {r(B)}")
print(f"H = Tm - (D - G) = {r(H)}")
print(f"Wfull = tip + 2*D*t = {r(Wfull)}")
print(f"Fit sensitivity: 0.001 in sideways error -> {r(0.001/t)} in depth change")

collets = [float(x) for x in a.collets.split(",")]
checks = [("C1 glue gap > 0", a.G > 0),
          ("C2 S > 0 and S < D", 0 < S < a.D),
          ("C3 top gap room", a.F >= (0.06 if a.bandsaw else 0.03)),
          ("C5 backing >= 0.125", B >= 0.125)]
if cutlen: checks.append(("C4 bit reach", Pcut <= cutlen and a.D <= cutlen))
if a.Tf is not None: checks.append(("C6 female thick enough", a.Tf >= a.D + 0.25))
if a.wmin is not None:
    dmax = max(a.wmin - tip, 0) / (2 * t)
    print(f"dmax(wmin) = (wmin - tip)/(2t) = {r(dmax)}")
    checks.append(("C7 thin detail survives surfacing", dmax > a.surface))
    checks.append(("C12 thinnest line wider than tip", a.wmin > tip))
for s in shanks:
    if s: checks.append((f"C11 collet for {s} in shank", any(abs(s - c) < 0.001 for c in collets)))
if cl and cl.get("cut_diameter"):
    checks.append(("C13 clearance bit wider than Wfull (so it is worth using)", cl["cut_diameter"] > Wfull))
for name, ok in checks:
    print(f"{name}: {'PASS' if ok else 'FAIL'}")
for w in dict.fromkeys(warn):
    print("WARNING:", w)
