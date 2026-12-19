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

TODO: add the rev 2.3 DXFs (uvt-lever_edge_cuts_R12.dxf, uvt-lever_mech_R12.dxf, re-exported
uvt-main files, fixed_parts_and_holes.csv) and cad/*.step here.
