# cad-skills

Skills for CNC, CAD and 3D printing work, written so any model or agent harness can use them.
Each skill is a plain Markdown instruction file plus optional data and scripts.
The repo also holds the projects those skills were used on: models, toolpaths,
print files and renders.

## Layout

```
cad-skills/
├── tools/
│   └── tool_library.json        # your bits, shared by every skill
├── projects/                    # one folder per build, see Projects below
└── skills/
    ├── v-carve-inlay/
    │   ├── SKILL.md             # the instructions (start here)
    │   ├── references/
    │   │   └── sources.md       # where each fact came from
    │   └── scripts/
    │       └── inlay_calc.py    # calculator, Python 3 standard library only
    └── solidcraft-3d-print/
        ├── SKILL.md             # setup, tool order, print rules, checklists
        ├── references/sources.md
        ├── examples/            # the worked example's batch files
        └── scripts/
            └── print_calc.py    # wall/layer/fit sizes and STL mesh check
```

- **One folder per skill** under `skills/`. `SKILL.md` has YAML front matter
  (`name`, `description`) followed by the instructions.
- **`tools/tool_library.json`** is the single source of truth for the bits you
  own. Add a bit here once and every skill sees it.

## Skills

| Skill | What it does |
|---|---|
| [v-carve-inlay](skills/v-carve-inlay/SKILL.md) | Plans a V-carve inlay: picks bits from your library, computes depths, gaps and tip correction, orders toolpaths, and runs the fit checks. |
| [solidcraft-3d-print](skills/solidcraft-3d-print/SKILL.md) | Designs a part for FDM printing in SolidCraft through its MCP server: connecting the server, the order of tool calls, design-for-printing rules (walls, overhangs, fits, inserts), staged builds checked against computed volumes, print-face orientation and 3MF/STL export, with a worked example. |

## Projects

Each project folder groups its files by kind: `model/` (SolidCraft `.sc`, STEP,
Fusion `.f3d`), `cnc/` (ShopBot `.sbp` toolpaths), `layouts/` (DXF sheet layouts),
`print/` (STL), `scripts/` (generators), and `images/` or `renders/`.
Toolpaths that were replaced live in `cnc/superseded/`. `.bak` files are not committed.

| Project | What's in it |
|---|---|
| [art-deco-chair](projects/art-deco-chair/) | SolidCraft model, STEP, GLB and a hero render. |
| [cabinet-v2](projects/cabinet-v2/) | Fusion/STEP model, 4×4 sheet layouts, ShopBot toolpaths, the Python generators that write them, and the [cut plan](projects/cabinet-v2/cabinet-v2-4x4-plan.html). |
| [cutters](projects/cutters/) | Thin-wall cutters (wine bottle, wine glass, WWDD): SolidCraft models, STLs and renders. |
| [dyson-v6-gap-bracket](projects/dyson-v6-gap-bracket/) | SolidCraft model, STEP, print-ready STLs (as modelled and `-laid` for printing) and renders. |
| [print-tray](projects/print-tray/) | Worked example of the `solidcraft-3d-print` skill: parametric tray, SolidCraft model, 3MF/STL laid on its print face, render. |
| [flip-top-desk](projects/flip-top-desk/) | SolidCraft model and the [design and build sheet](projects/flip-top-desk/flip-top-desk.md). |

The cabinet scripts write their `.sbp` files into `../cnc/` relative to themselves:

```sh
python3 projects/cabinet-v2/scripts/cabinet-v2-flat-join.py
```

## Using a skill with a model

**Harness with skill support** (Claude Code, Claude apps, or anything that reads
`SKILL.md` folders): clone the repo and point the harness's skills directory at
`skills/`, or copy a skill folder into it. Keep `tools/` at the repo root next to
`skills/` so the shared library resolves.

**Any other model or harness:**

1. Paste the skill's `SKILL.md` into the system prompt (or attach it).
2. Give the model file access to the repo so it can read `tools/tool_library.json`
   and `references/`, and, if it can run code, `scripts/`.
3. If it cannot read files, paste `tools/tool_library.json` into the prompt too.

**Running the calculators directly:**

```sh
python3 skills/v-carve-inlay/scripts/inlay_calc.py --list
python3 skills/v-carve-inlay/scripts/inlay_calc.py --show amana-46473
python3 skills/solidcraft-3d-print/scripts/print_calc.py fit --size 3 --kind hole
python3 skills/solidcraft-3d-print/scripts/print_calc.py check projects/print-tray/print/print-tray.stl --bed 220 220 250
```

**Skills that drive an app through MCP** (`solidcraft-3d-print`): the model also
needs the app's MCP server connected. Section 1 of the skill gives the setup
commands for Claude Code, JSON-config clients and OpenCode.

The inlay script finds the library in this order: the `CAD_TOOL_LIBRARY` environment
variable, `tools/tool_library.json` at the repo root, then a `references/tool_library.json`
copy inside the skill folder. `--lib <path>` overrides all of them.

## Adding a skill

1. Create `skills/<skill-name>/SKILL.md` with `name` and `description` front matter.
2. Put supporting data in `references/` and code in `scripts/` (standard library only
   if possible, so it runs anywhere).
3. Read bits from `tools/tool_library.json`; don't keep a private copy.
4. Add a row to the Skills table above.

## Safety

Feeds, speeds, depths, clearances and print settings produced by these skills are
starting values. Check them against your machine, material and the maker's data, and
run a test cut or test print first.
