---
name: solidcraft-3d-print
description: Design a part for FDM 3D printing in SolidCraft through its MCP server, then check it and export a print-ready 3MF/STL laid flat on the bed. Use when the user wants something 3D printed, a printable bracket, box, holder, clip, enclosure or replacement part, or asks to make an existing SolidCraft model printable.
---

# SolidCraft 3D Print Skill

Follow this file top to bottom. Do every step in order. Do not skip the
checks. Units are **millimetres** and **degrees**. **Z is up.** The print bed
is the plane Z = 0.

The SolidCraft MCP server drives SolidCraft, a parametric CAD app. You send it
commands (tool calls). It builds solids. You check the numbers it returns
against numbers you worked out yourself. You export a file a slicer can print.

You never guess that a step worked. A step worked only when a `measure` (or a
batch `expect`) matches the number you computed before the step.

---

## 1. Connect the SolidCraft MCP server

Do this once per machine. If the SolidCraft tools already appear in your tool
list (names like `batch`, `measure`, `export`, or `mcp__solidcraft__batch`),
skip to 1.4.

### 1.1 Install

The user installs the SolidCraft desktop app from https://solidcraft.io . It
comes with a command-line program `solidcraft-cli`. If the user has `uv`, no
install is needed for the MCP part: `uvx solidcraft mcp` runs the same server
(`pip install solidcraft` also works).

Do not create accounts or type passwords for the user. If a download or a
sign-up is needed, ask the user to do it.

### 1.2 Add the server to the MCP client

Pick the line for the user's client. Run it in a terminal (or ask the user to).

| Client | Command or config |
|---|---|
| Claude Code | `claude mcp add solidcraft -- solidcraft-cli mcp` |
| Claude Code, with uv | `claude mcp add solidcraft -- uvx solidcraft mcp` |
| Any client with a JSON config (`mcpServers`) | `{"mcpServers": {"solidcraft": {"command": "solidcraft-cli", "args": ["mcp"]}}}` |
| Same, with uv | `{"mcpServers": {"solidcraft": {"command": "uvx", "args": ["solidcraft", "mcp"]}}}` |
| OpenCode (`~/.config/opencode/opencode.json`) | `{"mcp": {"solidcraft": {"type": "local", "command": ["solidcraft-cli", "mcp"], "enabled": true}}}` |
| Let SolidCraft do it | `solidcraft-cli mcp setup` (all clients it finds), or `solidcraft-cli mcp setup --client <name>`; `--dry-run` shows what it would write |

`--client` names: opencode, claude-desktop, claude-code, cursor, codex, gemini,
copilot, windsurf, zed, vscode. On Windows, if `solidcraft-cli` is not on PATH,
give its full path (`"C:\Program Files\SolidCraft\solidcraft-cli.exe"`).

Restart the client after changing its config.

### 1.3 App or headless

The server runs in one of two modes:

- **app**: it drives the SolidCraft window, and the user watches the model
  appear. Needs the app open and, in the app, *Preferences → Assistant →
  Agents through MCP → Let AI agents connect* turned on. Or start the app with
  `solidcraft --control 7878` and the server with
  `solidcraft-cli mcp --connect 127.0.0.1:7878`.
- **headless**: no window; the server builds in the background. Start it with
  `solidcraft-cli mcp --headless`.

Both modes build the same parts. Headless cannot take window screenshots, but
`screenshot {"source":"model"}` still renders.

### 1.4 First three calls (every session)

Call these, in this order, before you build anything:

1. `version {}` → note `mode` (`app` or `headless`) and `version`.
2. `skill_reference {"skill":"solidcraft-modeling"}` → SolidCraft's own command
   reference (command shapes, sketch planes, ids, traps). Read it once. Section
   5 below tells you which parts you need.
3. `inspect_design {"measure":false,"sketches":false,"timeline":"summary","bodies":"names"}`
   → what is open now.

**If step 3 shows timeline features or `"dirty": true`, the user has work open.**
Never call `new_design` without `new_tab` and never call `open` then, because
both throw away unsaved work. Call `new_design {"name":"<part>","new_tab":true}`
instead (app mode); it opens a new tab and leaves the user's design alone. In
headless mode, ask the user first.

### 1.5 Where files may be written

`save` and `export` only write inside the server's allowed folders: the folder
of a design opened or saved in this session, SolidCraft's recovery folder, a
temporary scratch folder, and folders added with `--allow-path DIR`. A path
elsewhere fails with `outside the folders this agent may use (...)`; the error
lists the allowed folders.

Fix, pick one:
- Write into the scratch folder named in that error, then copy the files with
  your own file tools (or ask the user to).
- Or ask the user to add `--allow-path <their project folder>` to the server's
  arguments in the client config, and restart the client.

---

## 2. Tool map: which tool for what

| You want to | Call | Notes |
|---|---|---|
| See what is open | `inspect_design` | use the small form from 1.4 |
| Start a part | `new_design` | `new_tab: true` if anything is open |
| Build (many steps) | `batch` | all-or-nothing; give `expect` |
| One command | `execute {command, params}` | prefer `batch` |
| Find a command's id | `list_commands {"filter":"<word>"}` | **never unfiltered** (350 KB) |
| One command's docs | `describe_command {"id":"..."}` | |
| Check size and volume | `measure {"summary":true}` | after every stage |
| Where holes and bosses are | `body_topology {"body":"...","faces":"cylinders"}` | small; full form is 25-45 KB |
| Try a parameter value | `check_parameters {"set":{...}}` | puts the design back |
| Change a parameter | `set_parameter {"name","value"}` | |
| Look at it | `screenshot {"source":"model","view":"iso","width":480,"height":320}` | always `source:"model"` |
| Undo | `undo {}` | |
| Save the design | `save {"path":".../part.sc"}` | see 1.5 |
| Write the print file | `export {"path":".../part.3mf","lay_on_print_faces":true}` | see section 8 |
| A call said `still running:` | `pending` | **do not send the call again** |

Printing commands (run them through `batch` or `execute`):

| Command | What it does |
|---|---|
| `body.print_face {"body":"Tray","point":[x,y,z]}` | marks the flat face the body is printed on. Export with `lay_on_print_faces: true` turns the body so this face is down at Z = 0. |
| `body.print_faces {}` | checks every body has a print face (`all_set: true`). |
| `file.slicers {}` | lists slicers installed on this computer. |
| `file.send_to_slicer {"slicer":"<id>","bodies":["Tray"]}` | opens the part in that slicer (app mode). |
| `file.open_in_easyprint` | uploads to Printables' web slicer. **Only with `consent: true` after the user says yes to the upload.** |

---

## 3. Inputs to collect

Ask the user for anything missing. If they do not know, use the default and
say which defaults you used.

| Input | Default if unknown |
|---|---|
| What the part does, and what it touches or holds | must be supplied |
| Key sizes (the real object it must fit, measured with calipers) | must be supplied |
| Printer bed size X × Y × Z | 220 × 220 × 250 mm |
| Nozzle diameter | 0.4 mm |
| Layer height | 0.2 mm |
| Material | PLA (PETG for outdoor/hot car/load; ABS/ASA for heat) |
| Screws, inserts or magnets it uses | ask; see 4.4 |
| Strength direction (where load pulls) | ask; see 4.6 |

Then state the numbers you will use back to the user in one short list before
building, so they can change them cheaply.

---

## 4. Design-for-printing rules

These are starting values for a 0.4 mm nozzle and 0.2 mm layers on a tuned
printer. Sources are in `references/sources.md`. Use
`scripts/print_calc.py` to compute them (section 4.8).

### 4.1 Walls and floors

| Rule | Value |
|---|---|
| Wall width | a whole number of nozzle widths: 0.8, 1.2, **1.6** (default), 2.0 mm |
| Thinnest wall | 0.8 mm (2 perimeters). Never below. |
| Wall for a part that takes load | ≥ 2.0 mm, or add ribs |
| Floor / top thickness | ≥ 1.2 mm (6 layers at 0.2 mm) |
| Part heights | a whole number of layers (25.0, not 25.1) |
| Smallest feature (pin, rib, letter stroke) | ≥ 0.8 mm wide, ≥ 2 × nozzle |

### 4.2 Overhangs and bridges

An **overhang** is a surface that faces down and is not on the bed. The printer
lays each layer on the one below. It can lean out only so far.

| Rule | Value |
|---|---|
| Steepest overhang without support | **45° from vertical**. 45° is fine; 50° is not. |
| Horizontal hole or ceiling over air (bridge) | ≤ 10 mm span is safe; longer sags or needs support |
| Bottom edges on the bed | **chamfer 0.4-0.6 mm at 45°, never fillet**. A fillet there starts at 90° overhang and also hides elephant's foot badly. |
| Top edges and vertical edges | fillet freely (any radius) |
| Downward-facing fillet away from the bed | change to a 45° chamfer |
| Horizontal hole (axis parallel to bed) | ≤ 5 mm: leave round, it bridges. Larger: **teardrop** (45° roof) or flat top |
| Vertical hole (axis along Z) | prints round; no fix needed |

### 4.3 Fits and clearances (per side)

Printed holes come out small and printed pegs come out big.

| Fit | Clearance per side | Example |
|---|---|---|
| Press fit (needs force) | 0.05-0.10 mm | 5.0 mm hole → 4.9 mm peg |
| Snug / tight slide | 0.15 mm | |
| Sliding fit (lids, drawers) | **0.20 mm** | 5.0 mm hole → 4.6 mm peg |
| Loose / parts printed already assembled | 0.30-0.40 mm | hinges printed in place |
| Hole for a screw shank | use `solid.hole {"clearance":"M3"}` (gives 3.4 mm) | |

### 4.4 Screws, nuts, inserts, magnets

| Hardware | Model size |
|---|---|
| M2 / M2.5 / M3 / M4 / M5 clearance hole | 2.4 / 2.9 / 3.4 / 4.5 / 5.5 mm (`clearance:"M3"` etc.) |
| Screw cut straight into plastic (self-tap), M3 | 2.5 mm pilot, ≥ 2 mm wall around it |
| Heat-set insert, M3 | hole = the insert maker's figure (often 4.0-4.2 mm), depth = insert length + 1 mm. Ask which inserts the user has. |
| Hex nut trap, M3 (5.5 mm across flats) | 5.7-5.8 mm across flats, depth = nut height + 0.2 mm |
| Round magnet, diameter d | d + 0.2 mm hole (press) or + 0.4 mm (glue) |
| Counterbore for socket head | `solid.hole` with `type:"counterbore"`, `head:"ISO 4762"`, `clearance:"M3"` |
| Countersink on a face that prints facing **up** | fine. Facing **down** onto the bed: fine too (it is a 45° cone). |

### 4.5 Text and fine detail

| Rule | Value |
|---|---|
| Embossed (raised) text height | 0.6-1.0 mm (3-5 layers) |
| Engraved (cut) text depth | 0.4-0.6 mm |
| Letter stroke width | ≥ 0.8 mm (letters ≥ about 6 mm tall) |
| Best place for text | the top face, or a vertical wall |

### 4.6 Orientation and strength

- Layers bond weakest **between** layers. A part pulled along Z breaks first.
  Turn the part so the load runs **along the layers** (in X/Y).
- Choose the largest flat face as the print face. It gives bed grip and needs
  no support.
- A hook, clip or snap-fit arm: print it lying down, so its bending arm lies
  in the X/Y plane.
- If no single orientation works, split the part into two pieces that each
  print flat, joined with screws or a dovetail.

### 4.7 Size limits

- The part, **as it lies on the bed**, must fit the bed size from section 3.
- Leave 5 mm margin on each side for a brim or skirt.

### 4.8 The calculator

`scripts/print_calc.py` (Python 3, standard library only):

```sh
python3 scripts/print_calc.py wall   --nozzle 0.4 --target 1.5   # -> 1.60 mm (4 perimeters)
python3 scripts/print_calc.py layers --layer 0.2 --height 25.1   # -> 25.000 mm
python3 scripts/print_calc.py fit    --size 3 --kind hole        # -> 3.40 mm
python3 scripts/print_calc.py fit    --size 5 --kind peg         # -> 4.60 mm
python3 scripts/print_calc.py check  part.stl --bed 220 220 250  # mesh check, section 7
```

If you cannot run code, use the tables above.

---

## 5. Plan before the first build call

Write this plan in your reply (or in your notes) **before** any `batch`:

1. **Parameters**: one name per key size, e.g. `L`, `W`, `H`, `wall`, `R`.
2. **Placement**: centre the part on the origin in X and Y, bottom on Z = 0.
   Then every corner is at `±L/2, ±W/2` and edge picks are easy to compute.
3. **Features in order** (the order matters):
   1. base solid (sketch + extrude, or `solid.box`)
   2. outside fillets on **vertical** edges
   3. `solid.shell` (if hollow)
   4. holes, cuts, pockets, bosses
   5. **bottom-edge chamfer** (last, so the shell and cuts do not undo it)
4. **Picks**: for every fillet, chamfer, shell and hole, the exact world point
   `[x,y,z]` you will give. An edge pick is the **midpoint** of the edge
   (vertical corner edge of a centred box: `[L/2, W/2, H/2]`). A face pick is
   any point on the face (top face: `[0, 0, H]`).
5. **Expected numbers after each stage**: volume in mm³, bounding box
   `min`/`max`, number of bodies (almost always 1).

Useful volume formulas:

| Shape | Volume |
|---|---|
| Box | `L·W·H` |
| Box with 4 vertical edges filleted radius R | `(L·W − (4 − π)·R²)·H` |
| Cylinder | `π·r²·h` |
| Hole through a plate | subtract `π·r²·T` |
| Open box shelled to wall t (top removed), corners R | outer − `((L−2t)(W−2t) − (4−π)(R−t)²)·(H−t)` |
| 45° chamfer c along an edge of length s | subtract `0.5·c²·s` |
| Same chamfer round a corner fillet R (quarter circle) | subtract `0.5·c²·(π/2)·(R − c/3)` per corner |

SolidCraft's own reference (`skill_reference`) has the command shapes. The
parts you need for printable parts: **Sketch planes**, **Ids**, the
**Features** table (`solid.extrude`, `solid.box`, `solid.cylinder`,
`solid.fillet`, `solid.chamfer`, `solid.shell`, `solid.hole`, patterns,
`solid.mirror`), and **Errors**.

---

## 6. Build

Use one `batch` per stage. Always pass `"verbose": false` and an `expect` with
your planned numbers:

```json
{"verbose": false,
 "commands": [ {"command": "...", "params": {...}}, ... ],
 "expect": {"volume_mm3": 10860.72, "bodies": 1,
            "bbox": {"min": [-30,-20,0], "max": [30,20,25]}}}
```

Rules:

1. **Stage 1:** `parameters.add` for every parameter, the sketch, its
   dimensions, `sketch.finish`, the first extrude, outside fillets, shell.
2. **Stage 2:** holes, cuts, bosses, patterns.
3. **Stage 3:** bottom chamfer, `body.rename`, `body.print_face`,
   `body.print_faces`.
4. Give every feature a `name`. Use expressions (`"L/2 - 6"`) for any size
   that must follow a parameter. Picks (`edges`, `faces`) must be plain numbers.
5. Put a step you have never done before in a batch of its own, so its failure
   does not undo the rest.
6. **If a batch fails:** the reply has `failed.index` and `failed.error`.
   Nothing was kept. Fix **only** that step (see section 10), send the same
   batch again.
7. **If `expect` reports a mismatch:** the design was kept. Stop. Find which
   number is off and why (wrong pick? cut that missed? wrong formula?). Fix with
   `undo` or `timeline.edit`, then measure again. Do not carry on with a wrong
   stage.
8. A cut or hole that leaves the volume **unchanged** missed the part, even if
   it said `ok: true`.

---

## 7. Verify (checklist)

Tick every line. If one fails, fix it before exporting.

- [ ] Each stage: `expect` ok, or `measure {"summary":true}` volume within 0.2 %
      of your number and bbox within 0.05 mm.
- [ ] `bodies` = the number you planned (a join that made 2 bodies did not touch).
- [ ] `inspect_design {"measure":false,"sketches":false,"timeline":"summary"}`:
      no feature has `error` or `warning`.
- [ ] Holes and bosses are where planned:
      `body_topology {"body":"<name>","faces":"cylinders"}` (radius, origin, axis).
- [ ] Parametric: `check_parameters {"set":{"L":"<other value>"}}` gives
      `errors: []` and the volume your formula predicts for that value.
- [ ] Every wall ≥ 0.8 mm, every floor ≥ 1.2 mm (section 4.1).
- [ ] No overhang steeper than 45° that is not supported (section 4.2). Bottom
      edges are chamfered, not filleted.
- [ ] Fits use the clearances in 4.3 / 4.4.
- [ ] `body.print_faces {}` returns `all_set: true`.
- [ ] Look: `screenshot {"source":"model","view":"iso","width":480,"height":320}`.
      Add `"view":"top"` or `"bottom"` for features the iso view hides.
- [ ] After export (section 8): `python3 scripts/print_calc.py check <file>.stl --bed X Y Z`
      prints `RESULT: PASS` (watertight, z min = 0, fits the bed), and its
      volume is within 0.5 % of SolidCraft's (the mesh is slightly smaller).
      Read its `overhang` and `bridges` lines: large numbers mean supports.

---

## 8. Orient and export

1. Pick the print face (section 4.6). Mark it:
   `body.print_face {"body":"<name>","point":[x,y,z]}` with a point on that
   flat face. Check: `body.print_faces {}` → `all_set: true`.
2. Save the design: `save {"path":"<folder>/<part>.sc"}`.
3. Export the print file, laid on the print face:
   - `export {"path":"<folder>/<part>.3mf","lay_on_print_faces":true}`
     (3MF is preferred: units are stored in the file.)
   - `export {"path":"<folder>/<part>.stl","lay_on_print_faces":true}`
     (STL for older slicers, and for `print_calc.py check`).
   - Keep `quality` at its default (`standard`). `fine` makes big files for no
     gain on printed parts.
4. Run `print_calc.py check` on the STL (section 7).
5. Optional, app mode: `file.slicers {}` then
   `file.send_to_slicer {"slicer":"<id>","bodies":["<name>"]}`.
6. Tell the user: file paths, part size as it lies, the print face, material,
   wall/perimeter count, and whether supports are needed.

Slicer settings to suggest: perimeters = wall ÷ nozzle (1.6 mm → 4), top/bottom
layers = floor ÷ layer height, infill 15-20 % (40 %+ for load), supports off
unless section 4.2 says otherwise.

---

## 9. Worked example: parametric storage tray (built and checked)

Built in SolidCraft 0.51.2. The batch files are in `examples/`. The output is in
`projects/print-tray/` at the repo root.

**Ask:** "A small open tray for my desk, 60 × 40 mm, 25 mm tall."

**Inputs (defaults used):** PLA, 0.4 mm nozzle, 0.2 mm layers, bed 220 × 220 × 250.

**Numbers:**
- `wall` = 1.6 mm (4 perimeters; `print_calc.py wall --target 1.5`). The shell
  makes the floor 1.6 mm too (8 layers) ✓.
- `H` = 25.0 mm (whole layers ✓). `R` = 4 mm vertical corner fillets.
- Bottom chamfer 0.6 mm at 45° (anti elephant's foot, no overhang).
- Print face: the bottom, point `[0,0,0]`. No supports: the only down-facing
  surface off the bed is the 45° chamfer.

**Picks:** vertical corner edges `[±30, ±20, 12.5]`; top face (removed by the
shell) `[0, 0, 25]`; bottom outer edge `[0, -20, 0]` (one pick takes the whole
tangent chain round the tray).

**Expected volumes:**
- Outer: `(60·40 − (4−π)·4²)·25` = 2386.2655 · 25 = **59656.64**
- Cavity: `(56.8·36.8 − (4−π)·2.4²)·23.4` = 2085.2956 · 23.4 = **48795.92**
- After shell: 59656.64 − 48795.92 = **10860.72 mm³**
- Chamfer: straight `0.18·(2·52 + 2·32)` = 30.24; corners
  `0.18·2π·(4 − 0.2)` = 4.30; total 34.54
- Final: **10826.18 mm³**, bbox `[-30,-20,0]` to `[30,20,25]`, 1 body.

**Calls, in order:**

1. `version {}` → `mode: app`.
2. `skill_reference {"skill":"solidcraft-modeling"}`.
3. `inspect_design {...small form...}` → another design was open and unsaved,
   so: `new_design {"name":"print-tray-example","new_tab":true}`.
4. `batch` with `examples/print-tray.stage1.json` (parameters, sketch, extrude
   `Block`, fillet `Corners`, shell `Shell`) and
   `expect {"volume_mm3":10860.72,"bodies":1,"bbox":{"min":[-30,-20,0],"max":[30,20,25]}}`
   → measured **10860.72** ✓.
5. `batch` with `examples/print-tray.stage2.json` (chamfer `FootChamfer`,
   rename to `Tray`, print face, check) and `expect {"volume_mm3":10826.18,...}`
   → measured **10826.18** ✓, `all_set: true` ✓.
6. `check_parameters {"set":{"L":"80 mm"}}` → `errors: []`, volume
   **13596.58** (formula: 13596.58 ✓). Design restored.
7. `save` and `export` (3MF and STL, `lay_on_print_faces: true`) into the
   scratch folder (the project folder was not allowed, see 1.5), then copied.
8. `print_calc.py check print-tray.stl --bed 220 220 250` → 14584 triangles,
   watertight, on bed, volume 10825.2 (0.01 % under, mesh), bed contact
   2271 mm², overhang 0.4 mm² (mesh noise), `RESULT: PASS`.
9. `screenshot {"source":"model","view":"iso","width":640,"height":420}`.

Slicer hint given to the user: 4 perimeters, 8 bottom layers, 15 % infill, no
supports.

---

## 10. Errors and traps

| You see | Do this |
|---|---|
| `outside the folders this agent may use` | Section 1.5. |
| `still running:` | Do not resend. Call `pending` (or `running`). |
| `the nearest edge is N mm away` | Your edge pick is wrong. Recompute the edge **midpoint**. |
| `... is where 2 edges meet` | You picked a corner. Pick the middle of one edge. |
| `no sketch is being edited` | `sketch.create` first. |
| `unknown sketch entity 'p1'` | Read ids from the `created` list in the reply. |
| `offset: only bodies with planes, cylinders, ...` | Shell before the fillet between curved faces. |
| `boolean Cut ... planar faces only` | Cut with a sketch + `solid.extrude` (`operation:"cut"`) instead of a box/cylinder. |
| Volume unchanged after a cut | The cut missed. Check the sketch plane and `direction`. |
| 2 bodies after a join | The new solid did not touch. Move it so it overlaps 0.01 mm or more. |
| Fillet on a bottom edge | Replace with a chamfer (`timeline.edit` the feature, or undo). |
| STL `z min` not 0 | No print face set, or exported without `lay_on_print_faces: true`. |
| `open` shows old geometry | The app keeps the open copy. `new_design` then `open` to read from disk. |

---

## 11. Final checklist (copy into your reply to the user)

- [ ] Inputs stated back to the user (section 3).
- [ ] Every stage matched its planned volume and bbox.
- [ ] No timeline errors or warnings.
- [ ] Walls, floors, fits, overhangs follow section 4.
- [ ] Print face set; exported 3MF + STL with `lay_on_print_faces: true`.
- [ ] `print_calc.py check` → `RESULT: PASS`.
- [ ] Design saved as `.sc` next to the print files.
- [ ] Told the user: files, size on the bed, supports yes/no, slicer hints.

Print a small test piece (one corner, one hole, one fit) before a long print
when a fit matters.
