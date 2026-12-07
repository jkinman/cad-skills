# Sources and where each fact came from

## Sienci Labs tutorial (primary source)
"How to Make a Perfect V-Carve Inlay: Step-by-Step CNC Guide" (Rya Drapela, Cutting It Close), 2025-03-11
https://sienci.com/2025/03/11/how-to-make-a-perfect-v-carve-inlay-step-by-step-cnc-guide-rya-drapela-from-cutting-it-close/

Facts taken from it:
- Female light hardwood 1.7" thick; male dark hardwood 0.6" thick; maple/walnut end-grain kit (end grain looks best).
- Bits: 3/16" up-cut (1/4" shank) for clearing, 30° 3-flute V-bit for detail. Same bits on both pieces.
- Female: flat V-carve depth 0.25"; 80 ipm feed, 50 ipm plunge; clearance with the 3/16" up-cut.
- Male: mirror the design; glue gap 0.02"; plug depth 0.23" (0.25 − 0.02); surface gap 0.1".
- Order: clear with end mill → re-zero Z → V-bit. X/Y zero stays. Male: same, then cut out with tabs.
- Clean pockets (stainless brush, compressed air); dry fit, expect the ~0.1" gap.
- Titebond II/III, silicone brush, insert-and-remove to check coverage; inlay press or plywood + weights/clamps.
- Surface with the 3/16" bit (rectangle toolpath), sand, chamfer, mineral oil.
- Mistakes: not re-zeroing Z, different bits, debris, skipping dry fit, missed glue.
- The tutorial does NOT give: stepover, software field names, cure time.

## Vectric documentation
"VCarve Inlay Toolpath - Plug" (Aspire V12.5 help):
https://docs.vectric.com/docs/V12.5/Aspire/ENU/Help/form/vcarve-inlay-toolpath-plug/index.html
- Pocket Depth (D) is locked once generated; delete both parts and remake to change it.
- Plug Stock (P) is derived from Pocket Depth (D) + Glue Gap (G).
(The main inlay page could not be fetched; field names in SKILL.md Section 4 for the v11+ tool
are partly from memory, which is why the skill tells the model to ask the user for the labels.)

## Carbide 3D community (practitioner reports, lower authority)
- "vCarve Inlays with... vCarve Desktop!" https://community.carbide3d.com/t/vcarve-inlays-with-vcarve-desktop-details-and-discoveries/6552
  Classic Vectric method: pocket Flat Depth; plug Start Depth + Flat Depth. Plug should seat on the walls,
  not the floor; wood glue is not gap-filling; re-cut female with slightly larger start depth (~0.005")
  if the plug is too big.
- "Consistent gaps on one side of my inlay" https://community.carbide3d.com/t/consistent-gaps-on-one-side-of-my-inlay/102652?page=2
  Glue gap = female depth − plug depth; runout/slop cuts oversize; 2" square + circle calibration test;
  let the test run off the stock edge to see the glue line.
- "How to determine the top gap, plug depth and socket max depth" https://community.carbide3d.com/t/how-to-determine-the-top-gap-plug-depth-and-socket-max-depth-based-off-material-thickness/99030
  Carbide Create Inlay mode: plug depth is where the vector is traced; top gap = how far the plug sits
  proud, can be sized to the saw kerf.

## Derived in this skill (geometry, not from a source)
- Formulas F4–F9 (cut width, full-depth feature width, thin-detail depth, backing, fit sensitivity) are
  basic V-bit trigonometry.
- Thresholds in checks C3, C5, C6, C7 (0.06" bandsaw gap, 0.125" backing, 0.25" female margin) are
  conservative rules of thumb, not from the tutorial. Overnight clamping is general practice.

## Tool library (tools/tool_library.json at the repo root)
- Amana 46473 (Amazon B07BRZDQ5J): specs from https://www.cncrouterstore.ca/products/amana-tool-46473 and the
  Amazon.com listing title (6.2 deg tapered ball nose, 0.5 mm D, 0.25 mm R, 26.5 mm CH, 6 mm shank, 75 mm, 3 flute, ZrN, up-cut).
  "6.2 deg is per side" is the usual convention for tapered carving bits, not stated on the page.
- SpeTool compression (Amazon B09DTSXTRD): Amazon title (1/4" shank, 1" cutting length, coated); diameter, length,
  flutes and RPM from SpeTool's W02003 page https://spetools.com/products/1-4-compression-spiral-router-bit-w02003.
- SpeTool down-cut (Amazon B09DTVQSY3): Amazon title as indexed by search (1/4" dia, 1/4" shank, 1" cutting
  length, SPE-X coating). Overall length and flute count assumed.
- Amazon pages themselves could not be opened by the tools, so variant choices could not be checked.

## Tip correction (F10-F12)
- Derived from V-bit geometry. Cross-checked against "Using tapered ballnose bits in Carbide Create vcarve inlay"
  https://community.carbide3d.com/t/using-tapered-ballnose-bits-in-carbide-create-vcarve-inlay/88957 :
  a 1/4" pocket used plug depth 0.0498" and total 0.2696" (formula gives 0.049" and 0.270"), and a 6 mm pocket
  used plug depth 0.75-1.25 mm with total = pocket + 1 mm (formula gives ~1.2 mm).
