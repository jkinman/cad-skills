---
name: v-carve-inlay
description: Plan and program a CNC V-carve inlay (female pocket + mirrored male plug) using the user's own bits from the tool library: pick bits, compute depths, gaps and tip correction, order toolpaths, check stock, glue-up and finish.
---

# V-Carve Inlay Skill

Follow this file top to bottom. Do every step in order. Do not skip the
checks. All units are inches unless the user gives millimetres (then use mm
everywhere and never mix units).

## 0. What a V-carve inlay is (read once)

- The **female** piece (also called **pocket**, **base**, **socket**) is the
  board that receives the inlay. The design is carved **into** it with a V-bit.
- The **male** piece (also called **plug**, **insert**) is a second board of a
  contrasting wood. The **mirrored** design is carved on it so the design stands
  up as a raised shape with sloped walls.
- The plug is flipped upside down and glued into the pocket. Because both are
  cut with the **same V-bit**, the sloped walls match and wedge together tightly.
- Then the extra plug material is cut off and the top is surfaced flat.

The walls do the fitting. The bottom of the plug must **not** touch the floor of
the pocket. That is why there is a **glue gap** at the bottom.

## 1. Inputs to collect

Ask the user for anything missing. If they do not know, use the default.

| Input | Symbol | Default if unknown |
|---|---|---|
| Design (closed vectors: SVG/DXF) | — | must be supplied |
| Finished design size (W × H) | — | from user |
| V-bit included angle | θ | 60° for general work, 30° for fine detail |
| Clearance (flat area) end mill diameter | — | 1/8" or 3/16" up-cut |
| Pocket flat depth | D | 0.20" (60° bit) / 0.25" (30° bit) |
| Glue gap (floor gap) | G | 0.02" |
| Top gap (surface gap, gap above surface) | F | 0.10" |
| Female stock thickness | Tf | from user |
| Male stock thickness | Tm | from user |
| CAM software | — | ask; see Section 4 for parameter names |
| Collets the user owns | — | ask (1/4" and 1/8" are common; metric 6 mm shanks need a 6 mm collet) |

## 1a. Choose the bits from the tool library

The user's own bits are in the shared library `tools/tool_library.json` at the repo root
(`../../tools/tool_library.json` from this folder; every CAD skill uses the same file). Always pick from it. Never
assume a bit the user does not own.

1. Open `tools/tool_library.json` (repo root). Each tool has `id`, `type`, `roles` and specs.
2. **V-carve bit:** pick a tool whose `roles` contains `vcarve_detail`. If there is more
   than one, prefer a true `v_bit` over a `tapered_ball_nose`, and a 30°–60° included
   angle for normal inlays.
3. **Clearance bit:** pick a tool whose `roles` contains `clearance`. Prefer, in order:
   up-cut end mill > down-cut end mill > compression. For female pockets a down-cut gives
   cleaner top edges.
4. **Cut-out bit (plug profile):** a tool with role `profile_cutout`; compression is best.
5. Read every tool's `angle_per_side_deg`, `tip_diameter`, `cutting_length`, `shank`,
   `warnings` and `assumptions`. Copy the warnings onto the job sheet. If a value you need
   is in `assumptions`, tell the user to confirm it.
6. **Angle convention trap:** the formulas use the **per-side** angle. A "60° V-bit" is
   60° included = 30° per side. Tapered ball-nose bits (e.g. "6.2° tapered") are usually
   listed **per side**. Use the library's `angle_per_side_deg` field, never guess.
7. If the user names a bit not in the library, add it using the `TEMPLATE` entry and ask
   them for any blank fields.

## 2. Formulas (compute every one, show your working)

Let `t = tan(θ / 2)`. Use these values, do not recompute them:

| θ (included) | θ/2 | t = tan(θ/2) |
|---|---|---|
| 30° | 15° | 0.2679 |
| 45° | 22.5° | 0.4142 |
| 60° | 30° | 0.5774 |
| 90° | 45° | 1.0000 |

**F1. Plug start depth:** `S = D − G`
  (how deep the plug's walls go into the pocket; the outline is traced at this depth on the plug)

**F2. Plug flat depth (below start depth):** `F` (this equals the top gap: how far the plug's background face stays above the female surface when fully seated)

**F3. Total plug cut depth from plug top:** `Pcut = S + F`

In F4–F6 and F10–F12, `tip` is the bit's tip diameter (0 for a sharp V-bit; from the
tool library otherwise). Here `t = tan(per-side angle)`, which is the same as tan(θ/2).

**F4. Width a V-bit cuts at depth d:** `w = tip + 2 × d × t`

**F5. Narrowest feature that reaches full depth D:** `Wfull = tip + 2 × D × t`
  (features narrower than this are pure V-grooves and never reach D)

**F6. Max depth of a thin feature of width w:** `dmax = (w − tip) / (2 × t)`
  (if you surface/sand more than `dmax` off the top, that feature disappears)

**F7. Plug backing left after carving:** `B = Tm − Pcut`

**F8. Height of plug's back face above female surface after glue-up:** `H = Tm − S`

**F9. Fit sensitivity:** a sideways error `e` per side (runout, worn bit) changes
  how deep the plug seats by `Δz = e / t`. Smaller angle = bigger Δz.

**Tip correction (only when tip > 0 AND the CAM treats the bit as a sharp V-bit,
which Carbide Create and most V-carve tools do):** a flat or ball tip makes the pocket
wider by tip/2 per side and the plug narrower by tip/2 per side, so the plug sinks deeper
than programmed. Correct for it:

**F10.** `dz = tip / t`
**F11.** Programmed plug start depth `S = D − G − dz` (must stay > 0)
**F12.** Programmed plug flat depth / top gap `F_prog = F + dz` (F is the real gap you want)
  Total plug cut `Pcut = S + F_prog = D − G + F` (unchanged by the correction).

Check of F10–F12 against real practice: a 6.2°/side, 0.5 mm-tip tapered ball nose,
D = 0.25", G ≈ 0.02" gives S = 0.049", Pcut = 0.27". A Carbide 3D forum user reported
plug depth 0.0498" and total 0.2696" for a 1/4" pocket with that kind of bit.
If your CAM models the tip diameter itself, set dz = 0.

## 3. Checks (every one must PASS before writing toolpaths)

| # | Check | Rule | If it fails |
|---|---|---|---|
| C1 | Glue gap positive | `G > 0` (0.01–0.03" typical) | Set G = 0.02 |
| C2 | Start depth less than pocket depth | `S < D` | Recompute S = D − G |
| C3 | Top gap room for removal | `F ≥ 0.06"` if sawing off with a bandsaw; `F ≥ 0.03"` if only surfacing | Increase F |
| C4 | V-bit can reach | `Pcut ≤ V-bit cutting length` and `D ≤ cutting length` | Lower D, or use a longer bit |
| C5 | Male stock thick enough | `B ≥ 0.125"` (keep the plug rigid; leave room for tabs/clamping) | Thicker male stock or smaller D/F |
| C6 | Female stock thick enough | `Tf ≥ D + 0.25"` and ≥ the finished board thickness + surfacing allowance | Thicker stock |
| C7 | Detail survives finishing | For the thinnest line width `wmin` in the design: `dmax(wmin) > planned surfacing s` (s is usually 0.02–0.05" below original surface after removing F) | Thicken the line, use a smaller-angle bit, or plan less surfacing |
| C8 | Same V-bit | Exact same bit (same angle, same tip) on both pieces | Change toolpath bit |
| C9 | Plug is mirrored | Plug design is mirrored (flipped) left-right, or the CAM's inlay tool mirrors it for you | Mirror it |
| C10 | Vectors are clean | All shapes closed, no overlaps, no duplicate lines, no self-intersections | Fix vectors before toolpathing |
| C11 | Collet fits shank | Every bit's `shank` matches a collet the user owns (6 mm ≠ 1/4") | Get the right collet; never run a 6 mm shank in a 1/4" collet |
| C12 | Tip fits the design | Thinnest line `wmin` > `tip` and, with tip correction, `S > 0` | Thicken lines, reduce dz (sharper bit) or increase D |
| C13 | Bits are in the library | Every bit on the job sheet has an `id` from `tool_library.json` | Add it with the TEMPLATE, or pick another |

## 4. Parameter names by software

Different programs use different words for the same numbers. Map them like this.

| Concept | This skill | Vectric VCarve/Aspire (classic two-toolpath method) | Vectric v11+ "VCarve Inlay" toolpath | Carbide Create "Inlay" mode |
|---|---|---|---|---|
| Pocket depth | D | Pocket: Flat Depth (start depth 0) | Pocket Depth (D) | Female: Max Depth |
| Floor glue gap | G | (implicit: D − plug Start Depth) | Glue Gap (G) | (implicit: female depth − plug depth) |
| Plug start depth | S | Plug: Start Depth | computed from D and G | Male: Plug Depth (depth where the vector is traced) |
| Top / surface gap | F | Plug: Flat Depth | gap above surface setting | Male: Top Gap |
| Mirror | — | Mirror plug vectors yourself | done by the tool | done by the mode |

Vectric's own docs say the plug's back stock (P) is derived from Pocket Depth + Glue Gap
and that Pocket Depth is locked once generated; to change D, delete both parts and remake
the inlay toolpath. If a name here does not match the user's software version, ask the
user to read out the field labels and map them by meaning, not by name.

## 5. Toolpath order (generate exactly these, in this order)

### Female (pocket) file
1. **Clearance pass** – end mill (e.g. 3/16" up-cut) clears the flat floor at depth D.
   In Vectric this is the "Flat Area Clearance" tool inside the V-carve toolpath.
2. **V-carve pass** – V-bit (θ), start depth 0, flat depth D.
3. Save as two G-code files (one per tool) unless the machine has a tool changer.

### Male (plug) file (use the **mirrored** design)
1. **Clearance pass** – same end mill, clears background down to `Pcut = S + F`.
2. **V-carve pass** – same V-bit, start depth S, flat depth F (total S + F).
3. **Optional profile cut-out with tabs** – cut the plug block free to a rectangle a little
   larger than the design so it is easy to handle. Remove tabs carefully afterwards.
4. Save one file per tool.

Feeds and speeds are machine-specific. The tutorial's example on an Altmill used
**80 ipm feed, 50 ipm plunge** for both bits. If the user gives no values, use the bit
maker's chart and tell the user they are starting values to test.

## 6. Machining procedure (give these steps to the user)

1. Clamp female stock flat. Set X/Y zero and **Z zero on the top surface**.
2. Run the clearance file with the end mill.
3. Change to the V-bit. **Re-zero Z** (bit lengths differ). Do NOT move X/Y zero.
4. Run the V-carve file.
5. Repeat 1–4 on the male stock with the plug files. Then run the cut-out (if any) and
   remove the tabs.

## 7. Glue-up and finishing (give these steps to the user)

1. Clean every pocket: stiff/stainless brush and compressed air. Chips stop the plug seating.
2. **Dry fit** with no glue. You should see a gap of about F between the boards. If the plug
   will not go in, see Failure table rows 1–2.
3. Glue: Titebond II or III. Brush (silicone brush) onto the walls of the pocket and plug.
   Push the plug in and pull it out once to check that every wall is coated, then reseat.
4. Press: inlay press, or a flat plywood caul with weights or clamps. Even pressure over the
   whole design. Leave overnight (general practice; the tutorial does not give a time).
5. Remove plug backing: bandsaw through the F gap, or surface it all off with the CNC/planer.
6. Surface the top with an end mill or surfacing bit (rectangle pocket toolpath) until the
   whole design is flush. Remove only what is needed (see check C7).
7. Sand, add chamfers/edges, apply finish (mineral oil for cutting boards).

## 8. Failure table

| # | Symptom | Likely cause | Fix |
|---|---|---|---|
| 1 | Plug will not go in far, big gap stays | Pocket and plug cut with different bits, or debris in pocket, or runout making plug too large | Use the identical bit; clean pocket; check runout; re-cut the female with a slightly larger start depth (e.g. 0.005") keeping the same D |
| 2 | Plug bottoms out, gaps around edges | S ≥ D (no floor gap) | Set S = D − G with G > 0 |
| 3 | Gaps on one side only | Machine squareness/backlash/belt slack, or stock moved | Square the machine, tighten belts, clamp better; cut a test (below) |
| 4 | Pocket edges ragged/torn | Dull bit, wrong feed, weak grain | New bit, adjust feeds, try end-grain or tighter-grain wood |
| 5 | Inlay offset/shifted | X/Y zero moved during bit change | Only re-zero Z at a bit change |
| 6 | Cut too deep/shallow after bit change | Forgot to re-zero Z | Re-zero Z after every bit change |
| 7 | Design is backwards | Plug not mirrored | Mirror plug vectors (check C9) |
| 8 | Thin lines vanish after sanding | Surfaced deeper than dmax of the thin lines | Check C7 before cutting |
| 9 | Glue voids / weak joint | Missed walls with glue | Coat all walls, do the in/out test |
| 10 | Plug cracks under clamps | Backing B too thin | Keep B ≥ 0.125" |

**Calibration test (do this first with a new bit or machine):** cut a 2" square and a 2"
circle as an inlay pair in scrap. Measure the pocket width at the top, assemble, and
measure the actual top gap and floor gap. The difference from the programmed values is
your correction for future jobs. Letting the test design run off the edge of the stock
lets you see the glue line without cutting the piece apart.

## 9. Output: the job sheet

Always finish by writing this sheet, filled in with numbers. Do not leave a field blank;
write "n/a" with a reason if it does not apply.

```
V-CARVE INLAY JOB SHEET
Design: ____  Size: ____ × ____  Units: ____
Female wood: ____  Tf = ____
Male wood:   ____  Tm = ____
V-bit: θ = ____°  t = ____  cutting length = ____
Clearance bit (id): ____   Cut-out bit (id): ____
Tool warnings copied from library: ____
Tip correction dz = tip/t = ____ (or 0 if CAM models the tip)
D (pocket depth)          = ____
G (glue gap)              = ____
S = D − G − dz (plug start, programmed) = ____
F_prog = F + dz (plug flat, programmed) = ____
Pcut = S + F_prog        = ____
B = Tm − Pcut (backing)   = ____
H = Tm − (D − G)          = ____
Wfull = 2·D·t             = ____
Thinnest line wmin = ____  dmax = wmin/(2t) = ____
Checks C1–C13: [PASS/FAIL each]
Female toolpaths: 1) ____ 2) ____
Male toolpaths:   1) ____ 2) ____ 3) ____
Feeds/speeds: ____
Notes/risks: ____
```

## 10. Worked example (from the Sienci tutorial)

Inputs: θ = 30°, D = 0.25, G = 0.02, F = 0.10, Tf = 1.7, Tm = 0.6, clearance 3/16" up-cut,
maple base, walnut plug (end grain), 18" × 12" design, 80 ipm feed, 50 ipm plunge.

- t = 0.2679
- S = 0.25 − 0.02 = **0.23**
- Pcut = 0.23 + 0.10 = **0.33**
- B = 0.6 − 0.33 = **0.27** → C5 PASS (≥ 0.125)
- H = 0.6 − 0.23 = **0.37** (plug back sits 0.37 above the maple before removal)
- Wfull = 2 × 0.25 × 0.2679 = **0.134** (features narrower than 0.134 are pure V)
- If the thinnest line is 0.05": dmax = 0.05 / (2 × 0.2679) = **0.093**. Planned surfacing
  0.03" below original surface → C7 PASS.
- C3: F = 0.10 ≥ 0.06 → PASS (room to bandsaw). C6: 1.7 ≥ 0.25 + 0.25 → PASS.
- Female: 1) 3/16" clearance to 0.25  2) 30° V-carve, start 0, flat 0.25.
- Male (mirrored): 1) 3/16" clearance to 0.33  2) 30° V-carve, start 0.23, flat 0.10
  3) profile cut-out with tabs.

## 11. Second example (60° bit, thinner stock)

Inputs: θ = 60°, D = 0.20, G = 0.02, F = 0.08, Tm = 0.5, thinnest line 0.04".
- t = 0.5774; S = 0.18; Pcut = 0.26; B = 0.24 (PASS); H = 0.32
- Wfull = 2 × 0.20 × 0.5774 = 0.231
- dmax(0.04) = 0.04 / 1.1548 = 0.035 → with 0.03" surfacing this barely passes; warn
  the user or switch to a 30° bit (dmax would be 0.075).

## 11a. Third example (jk's own bits)

Tools from the library: V-carve `amana-46473` (6.2°/side tapered ball nose, tip 0.0197",
cutting length 1.043", 6 mm shank); clearance `spetool-downcut-1-4` (1/4" down-cut);
cut-out `spetool-compression-1-4`. CAM: Carbide Create (treats the bit as sharp → dz applies).
Inputs: D = 0.25, G = 0.02, F = 0.04 (surfacing only, no bandsaw), Tm = 0.5, Tf = 1.0,
thinnest line 0.06".

- t = tan(6.2°) = 0.1086
- dz = 0.0197 / 0.1086 = **0.181**
- S = 0.25 − 0.02 − 0.181 = **0.049** (program this as plug depth / start depth)
- F_prog = 0.04 + 0.181 = **0.221** (program this as top gap / plug flat depth)
- Pcut = 0.049 + 0.221 = **0.270**; B = 0.5 − 0.27 = **0.23** (PASS)
- Wfull = 0.0197 + 2 × 0.25 × 0.1086 = **0.074** (the 1/4" clearance bit only helps in
  areas wider than ~0.32")
- dmax(0.06) = (0.06 − 0.0197) / 0.2172 = **0.186** (PASS; steep bits keep thin lines deep)
- Fit sensitivity: 0.001" sideways error → 0.009" depth change. **Cut the calibration
  test first** and adjust S: plug too loose → lower S and raise F_prog by the same amount;
  too tight → the reverse (keep Pcut the same).
- C11: the Amana has a **6 mm shank**. FAIL unless the user has a 6 mm collet.
- Female: 1) down-cut clearance to 0.25, passes ≤ 0.125  2) Amana V-carve, start 0, flat 0.25.
- Male (mirrored): 1) down-cut or compression clearance to 0.270  2) Amana V-carve,
  start 0.049, flat 0.221  3) compression profile cut-out with tabs.
- Recommend to the user: a true 30° or 60° V-bit (1/4" shank) is far more forgiving
  for inlays than this tapered bit.

## 12. Rules for the model using this skill

- Show each formula with numbers substituted. Round to 3 decimals.
- Never invent a software field name. Use Section 4 or ask.
- If any check fails, stop, say which one and why, and propose the fix.
- Feeds/speeds: say they are starting values unless the user supplied them.
- Sources and which facts came from where: see `references/sources.md`.
- The calculator is `scripts/inlay_calc.py`. Use it if you can run code; otherwise compute
  by hand with the same formulas.
  - List bits: `python3 scripts/inlay_calc.py --list` (add `--role clearance` to filter)
  - Show one: `python3 scripts/inlay_calc.py --show amana-46473`
  - Plan: `python3 scripts/inlay_calc.py --vbit amana-46473 --clear spetool-downcut-1-4 --D 0.25 --G 0.02 --F 0.04 --Tm 0.5 --Tf 1.0 --wmin 0.06 --sharp-cam --collets 0.25,0.125`
  - A bit not in the library: `--angle 30` (included) `--tip 0` instead of `--vbit`.
