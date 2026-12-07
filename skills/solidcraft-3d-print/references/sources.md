# Sources

Where each fact in `SKILL.md` came from. Print rules are starting values; the
sources disagree on exact numbers, so test on the user's printer.

## SolidCraft MCP (setup, tools, commands)

- SolidCraft MCP page: https://solidcraft.io/mcp/ (install, `claude mcp add`,
  `--control 7878` / `--connect`, tool list).
- SolidCraft MCP guide: https://docs.solidcraft.io/guide/mcp.html (modes: auto,
  bridged, headless, HTTP; `solidcraft-cli mcp setup --client`; allowed folders
  and `--allow-path`; export formats; bundled agent skills).
- SolidCraft's built-in reference, read through the MCP:
  `skill_reference {"skill":"solidcraft-modeling"}` and `file:"SKILL.md"`
  (command shapes, sketch planes, ids, error table). Version checked: 0.51.2.
- Command docs read through the MCP with `list_commands` / `describe_command`:
  `body.print_face`, `body.print_faces`, `file.export` (`lay_on_print_faces`),
  `file.slicers`, `file.send_to_slicer`, `file.open_in_easyprint`.
- Found while building the worked example (2026-12-07): `save`/`export` refuse
  paths outside the allowed folders; volumes match the analytic formulas to
  0.001 %; the exported STL measures about 0.01 % under SolidCraft's volume.

## FDM design rules

- Overhang 45°, bridges, wall ≥ 2 nozzle widths, clearances:
  - Hubs, "How to design parts for FDM 3D printing":
    https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/
  - University of Louisville AMIST, "Design rules for FFF 3D printing cheat sheet"
    (bridges < 10 mm, ~0.15 mm tight / ~0.3 mm loose clearance):
    https://louisville.edu/amist/amist-print-farm/design-rules-for-fff-3d-printing-cheat-sheet
  - UltiMaker, "Design for FFF 3D printing":
    https://ultimaker.com/learn/design-for-fff-3d-printing-maximize-your-success/
  - Onshape, "Top 5 design tips for 3D printing" (≥ 1 mm walls safe):
    https://www.onshape.com/en/resource-center/tech-tips/top-5-design-tips-for-3d-printing
  - Stratasys FDM design guide (wall ≈ 4 × slice thickness):
    https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf
- Heat-set inserts (hole from the insert maker; depth = length + 1 mm; a 4.0 mm
  CAD hole can print under size, 4.2 mm installed easily in one test):
  - Qidi guide: https://qidi3d.com/blogs/guides/heat-set-inserts-3d-prints
  - Prusa M3 inserts (dimension drawing on the page):
    https://www.prusa3d.com/product/heat-set-inserts-m3-standard-100-pcs/
- Screw clearance holes (M2 2.4, M2.5 2.9, M3 3.4, M4 4.5, M5 5.5 mm) follow
  ISO 273 medium fit; SolidCraft's `solid.hole {"clearance":"M3"}` gives the same.
- Bottom-edge chamfer instead of fillet, teardrop holes, text sizes, nut-trap
  oversize: common practice; not from one source. Treat as defaults to test.
