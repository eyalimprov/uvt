# uvt board spec (uvt-main / uvt-lever)

Board-specific numbers. The general rules and the order of work are in
docs/eyal-board-design-guide.md; only what is specific to this project is here.

## Fab spec (Eyal, 2026-12-18)
- 4 layers, 1 oz on all layers, 0.8 mm board.
- Trace / space: 4 / 4 mil. Signals at 4 mil; power without real current 10 mil.
- Vias: 12 mil drill, 24 mil pad, through-hole only, not tented.
- Copper to board edge: 20 mil.
- Stackup use: L1 / L4 routing, L2 GND, L3 power (+3V3, VBAT, +5V_LED, ...).

## Project-specific nets
- High current: battery, VBUS, +5V_LED, boost switch node, LED cathodes, sink FET to
  sense resistor path - size the tracks for the current.
- PED / MON_K: short, guarded; J401 pins 8 / 9 routed away from pin 1 (+5V_LED).
- TIA inputs: D301 S1227 (main), D505 VEMD5080 (lever).
- Sense resistors R413 / R423 / R433: Kelvin taps to U404.
- USB from J101 to the NINA: full speed, under 15 mm.

## Mechanical
- Frame, fixed parts, height zones, keep-outs: mech/rev2_2 handoff + mech/rev2_3 delta.
- KiCad X = 100 + x, KiCad Y = 100 - y.
