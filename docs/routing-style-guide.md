# Routing style guide - uvt-main / uvt-lever

Rev 2 (2026-12-18): Eyal's answers folded in. Measured basis: his own ODB++ boards PCA-0105-003 (4L),
PCA-0107-002 (2L), Kestrel2 RevX01 (2L). Vulture2 is NOT his routing and is ignored.
(The example boards are client work and are not stored in this repo.)

## Order of work (Eyal, 2026-12-18)
Main steps, each reviewed by Eyal before the next:
1. Placement.
2. Fanout (incl. a via next to every GND pad).
3. Specific signals: diff pairs, switching regulators, and anything with layout
   recommendations in its datasheet (TIA inputs, sense resistors, crystal, NINA, USB).
4. Planes (L2 GND, L3 power).
5. All remaining signals.
The board must be 100% DRC clean before the finishing steps:
1. GND pours on the outer layers (top and bottom, always, but only at this stage).
2. Via stitching: perimeter and area.
3. All silkscreen: ref des, nice things, board label / logo.
4. Teardrops (optional).
- Never use an autorouter.
- Placement conflicts (ID fixed parts vs footprints) are resolved by Claude; report what moved.

## Fab spec
- 4 layers, 1 oz on all layers, 0.8 mm board.
- Trace / space: 4 / 4 mil (signals at 4 mil).
- Vias: 12 mil drill, 24 mil pad, through-hole only. NOT tented.
- Copper to board edge: 20 mil.
- Teardrops: optional finishing step only.

## Layers
- L1 (top) and L4 (bottom): all routing.
- L2: solid GND. No tracks.
- L3: power. Polygons or split plane, either is fine.
  Signals on L3 only in rare cases where L1 / L4 are not enough and the plane can take the cut.
- Prefer planes / polygons over tracks for power wherever possible.

## Track widths
- Signals: 4 mil.
- Power with no significant current: 10 mil.
- Anything carrying significant current: wider, sized for the current (battery, VBUS, +5V_LED,
  boost switch node, LED cathodes, sink FET to sense resistor path).
- Neck down to 4 mil only at fine-pitch pads.

## Corners and pad entry
- 45-degree corners only. No arcs.
- Leave pads along their long axis where possible. No tracks between a part's own pads.

## GND
- One GND for everything, no split.
- A via next to every GND pad (his boards: via centre about 35-45 mil from the pad centre on
  decoupling caps). No via-in-pad.
- Boost loop and LED current return kept tight and away from the analog front end.
- Stitching and outer-layer GND pours: finishing steps only (see Order of work).

## Analog
- Photodiode TIA inputs (S1227 on main, VEMD5080 on lever): short input trace, GND guard ring
  around the input node and the feedback parts, no other copper under the feedback network on the
  adjacent layer. No driven guard.
- Sense resistors: Kelvin taps from the resistor pads to the op-amp inputs.
- PED / MON_K: short, guarded, J401 pins 8 / 9 routed away from pin 1 (+5V_LED).

## USB
- Full speed, run under 15 mm: short, length-matched, side by side. No impedance control.

## Observed habits from the example boards (keep unless told otherwise)
- Buses run as tight parallel groups at minimum spacing.
- Power 8-20 mil by current.
- No strict H/V layer direction; the bottom layer tends to run along the board's long axis.
- Decoupling via right next to the cap's GND pad.
- Both sides populated on 4L boards.

## Silkscreen
- Finishing step only. It does not drive copper.
