# Routing style guide (DRAFT, measured from Eyal's ODB++ examples, 2026-12-18)

Status: draft for Eyal to mark up. Measured from 4 Altium ODB++ exports:
PCA-0105-003 (4L), Vulture2 RevX01 (4L), PCA-0107-002 (2L), Kestrel2 RevX01 (2L).
(The example boards themselves are client work and are not stored in this repo.)

## Board spec for uvt-main (stated by Eyal)
- 4 layers, 1 oz on all layers.
- Minimum trace / space 4 mil.
- Minimum via: 12 mil drill, 24 mil pad, through-hole only (no blind / buried / micro).
- No autorouter. 45-degree corners only (no arcs).

## What the example boards show
Tracks
- Signals: 5 mil, about 70% of all routed length.
- Power: 8 / 10 / 15 / 20 mil by current (3V3 rails 10-20, USB 5V 15, VBAT 15, LED supply 8-10).
- Track-to-track 5 mil in tight parallel bundles (buses run as groups at 5 mil gap).
- Track-to-pad typically 10-12 mil, 5 mil minimum.
- Track-to-pour 10 mil.

Corners and direction
- 45-degree only on straight copper.
- Arcs only to follow a curved board outline (PCA-0105) or as rounded corners on the 2L boards.
- No strict H/V layer scheme. The bottom layer tends to run along the board's long axis.

Vias
- 20/10, 18/8 and 22/11.8 mil in the examples. This board: 24/12.
- No via-in-pad.
- GND vias are the largest group: 118 of 309 on Vulture2, 38 of 130 on PCA-0105.
- Decoupling cap GND pad to its GND via: median 34-43 mil centre to centre (via right next to the pad).

Stackup usage (4L)
- L2: solid GND plane.
- L3: power polygons (Vulture2: 4 polygons, no tracks). PCA-0105 also has a few tracks on L2 and L3.
- Outer pours: GND on top and bottom on Vulture2, none on PCA-0105.

Placement
- Both sides populated on the 4L boards.

## Open questions (2026-12-18)
1. Which examples are Eyal's own routing (Vulture2 may be contractor work)?
2. Default 5/5 with 4/4 only for escapes, or 4/4 everywhere?
3. All vias 12/24 incl. stitching? Tented both sides?
4. Copper to edge 12 mil (0.3 mm)?
5. Teardrops?
6. Power widths per rail?
7. L3 use: power polygons only, or signals too? Any routing on L2?
8. Outer GND pours?
9. Single GND, any special return for boost / LED current?
10. Stitching: local only, grid, edge row?
11. TIA inputs (S1227, VEMD): guard ring (driven / GND), plane cutout under the feedback network?
12. Kelvin taps on sense resistors?
13. USB: short and matched, or 90 ohm controlled (needs fab stackup for 0.8 mm)?
14. Neck-down into fine-pitch pads; pad exit rules?
15. Redo placement by hand and review it first?
16. ID conflicts: SW602 vs NINA, BZ601 vs D104, antenna zone reading.
17. Silkscreen refdes size, or fab layer only?
