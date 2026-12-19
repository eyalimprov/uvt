# Rev 2.3 board delta (from the enclosure thread, 2026-12-01)

Same frame and conventions as mech/rev2_2/HANDOFF_electronics_rev2_2.md. Only these items changed.
Rev 2.4 (PLA enclosure) made no board change.

## uvt-lever: 2 new mounting holes

| Centre (x, y) | Finished dia | Keep-out ring (both sides) | Use |
|---|---|---|---|
| (20.0, +10.5), (20.0, -10.5) | 2.4 unplated | dia 5.4, no parts, no copper except an optional GND ring | M2 belly screws into the lower shell, 0.6 mm washer on top |

## uvt-main: no outline or hole change, two notes

- The 4383 holes at (-1.335, 11.365) and (25.335, 11.365) now carry M2 screws from the lid side
  (lid -> 1.6 mm washer -> uvt-main -> spacer -> 4383 -> nut). Keep the dia 4.6 keep-out clear on
  BOTH sides of uvt-main. The washer under the board is 4.4 dia, D-shaped toward the wall.
- Keep these holes unplated, or plated on GND only (the steel screw touches both boards).

## Unchanged

Board thickness 0.8 mm, height zones, all fixed part positions, antenna keep-out, cable slot,
USB-C tab.

## Files in this folder

- kicad/uvt-lever_edge_cuts_R12.dxf - uvt-lever outline plus all holes, incl. the 2 new belly holes at (20.0, +-10.5)
- kicad/uvt-lever_mech_R12.dxf - same layers as rev 2.2, plus the 2 belly holes (HOLES_NPTH) and their dia 5.4 rings (HOLE_KEEPOUT_BOTH)
- kicad/uvt-main_edge_cuts_R12.dxf, kicad/uvt-main_mech_R12.dxf - identical to rev 2.2 (outline and holes unchanged)
- kicad/*.png - previews of the 4 DXFs
- kicad/fixed_parts_and_holes.csv - rev 2.2 table plus 2 uvt-lever HOLE rows for the belly holes

How these were made: the enclosure thread's original rev 2.3 export was lost with its workspace. The files above
are the rev 2.2 files from mech/rev2_2/kicad with the 2 belly holes added at exactly the positions in this README.
Since the only board change in rev 2.3 is those 2 holes, they match what the rev 2.3 model produced.
Frame unchanged: hinge-axis coordinates, KiCad X = 100 + x, KiCad Y = 100 - y.

Not included: the rev 2.3 STEP files (board blanks, enclosure halves, lids, closed assembly) were lost with that
workspace and are not regenerated here. The board blanks are the rev 2.2 ones plus the 2 lever holes; the current
enclosure STEPs are in mech/rev2_4/cad/. Boards are identical in rev 2.3 and rev 2.4.
