# How to design a board for Eyal

Reusable guide for any board, not only the UV tester. It grows as Eyal reviews work:
every correction that is a rule (not a one-off) gets added here, with the date.
Board-specific numbers (stackup, fab limits, fixed parts) live in that board's own spec,
e.g. docs/uvt-board-spec.md.

Basis so far: Eyal's own Altium boards PCA-0105-003 (4L), PCA-0107-002 (2L), Kestrel2 RevX01 (2L),
and his answers of 2026-12-18. (Vulture2 is not his routing and is not a reference.)

## 1. Working method
- Eyal reviews; he does not drive the CAD. Claude edits, Eyal views (KiCad) and comments.
- Never use an autorouter.
- Each main step is reviewed before the next one starts.
- Every board-level fab spec (layers, copper, trace / space, vias, edge clearance) is set by
  Eyal at the start. Ask for it if it is missing.
- Resolve placement conflicts yourself and report what moved and why.
- Everything goes in a git repo, one commit per review round.

## 2. Order of work
Main steps:
1. Placement.
2. Fanout, including a GND via next to every GND pad.
3. Specific signals: diff pairs, switching regulators, and anything with layout
   recommendations in its datasheet.
4. Planes.
5. All remaining signals.

The board must be 100% DRC clean before the finishing steps:
1. GND pour on the outer layers (always, but only now, not from the start).
2. Via stitching: perimeter and area.
3. All silkscreen: ref des, nice things, board label / logo.
4. Teardrops (optional).

Silkscreen never drives copper; ignore it until the finishing steps.

## 3. Layers (4-layer default)
- L1 top and L4 bottom: all routing.
- L2: solid GND, no tracks.
- L3: power, as polygons or a split plane.
- Route on L3 only in rare cases where L1 / L4 are not enough and the plane can take the cut.
- Prefer planes / polygons over tracks for power wherever possible.

## 4. Tracks
- Signals at the board's minimum width (PCA-0105: 5 mil; uvt: 4 mil).
- Power with no significant current: 10 mil. Wider when it carries real current, sized for it.
- Buses run as tight parallel groups at minimum spacing.
- 45-degree corners only. No arcs (KiCad does not do curved tracks well).
  (On his Altium boards arcs appear only to follow a curved board outline.)
- No strict H/V layer direction. The bottom layer tends to run along the board's long axis.
- Neck down only at fine-pitch pads. Leave pads along their long axis where possible.
  No tracks between a part's own pads.

## 5. Vias
- Through-hole only unless the board spec says otherwise.
- Not tented.
- No via-in-pad.
- A GND via right next to every GND pad (his boards: about 35-45 mil centre to centre from a
  decoupling cap's GND pad).

## 6. Ground
- One GND, no analog / digital split.
- Keep switching loops and high-current returns tight and away from analog front ends.

## 7. Analog
- TIA / photodiode inputs: short input trace, GND guard ring around the input node and the
  feedback parts, no other copper under the feedback network on the adjacent layer.
  No driven guard.
- Sense resistors: Kelvin taps from the resistor pads to the amplifier inputs.

## 8. Placement
- Both sides are used on 4-layer boards.
- Decoupling caps against their pins, with room for the GND via next to the cap.
- Placement is always reviewed before any routing starts.

## 9. Interfaces
- Full-speed USB with a short run: short, length-matched, side by side, no impedance control.

## Change log
- 2026-12-18: first version, from the example boards and Eyal's answers.
