# uvt - sunglasses portable UV / VLT tester

Private working repo for the electronics: KiCad projects for uvt-main (4L) and uvt-lever,
the footprint / 3D library, and the mechanical handoffs from the enclosure thread.

## Layout

| Folder | Contents |
|---|---|
| kicad/uvt-main_X01_n | uvt-main, one folder per revision (see docs/REVISIONS.md) |
| kicad/uvt-lever | uvt-lever (A.14 + rev 2.3 holes; not yet re-laid out) |
| kicad/lib | UVT.pretty footprints, UVT.3dshapes STEP bodies |
| kicad/step, kicad/drc | Board STEP exports and DRC reports of the current state |
| mech/rev2_2 | ID package rev 2.2: DXF outlines, mech layers, fixed parts CSV, STEP |
| mech/rev2_3 | ID delta rev 2.3 (lever belly holes, 4383 screw notes) |
| docs | eyal-board-design-guide.md (reusable), uvt-board-spec.md; docs/revA14 = A.14 release notes, layout status, BOMs, schematic PDF, renders |
| tools | Helper scripts (gen3d.py builds the custom footprints and 3D bodies) |

## Working rules

- Claude edits and commits. Eyal reviews in KiCad 11 and never saves or commits board files
  (KiCad 7 cannot read files saved by KiCad 11).
  If something was changed locally by accident: discard it before pulling.
- Feedback: GitHub issues or commit comments, with screenshots and refdes / coordinates.
- One commit per review round, message = what changed.
- Documents are ASCII only.

## Board spec (uvt-main, set by Eyal 2026-12-18)

- 4 layers, 1 oz copper on all layers.
- Trace / space 4 / 4 mil.
- Vias 12 mil drill, 24 mil pad, through-hole only, not tented. Copper to edge 20 mil.
- No autorouter. 45-degree corners only.
- Style: see docs/eyal-board-design-guide.md (general) and docs/uvt-board-spec.md (this board).

## Coordinates

Hinge-axis frame from the ID handoff: KiCad X = 100 + x, KiCad Y = 100 - y (mm).
