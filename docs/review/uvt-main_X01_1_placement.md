# uvt-main X01_1 - step 1: placement (for review)

Board: kicad/uvt-main_X01_1/uvt-main_X01_1.kicad_pcb. No copper yet (all A.14 tracks, vias and pours removed).
Placement source: tools/place_main.py (every part has an explicit position, with a comment).
Images: uvt-main_X01_1_placement-top.png, uvt-main_X01_1_placement-bottom.png (bottom drawn as seen from the top).

Rules now in the board: 4/4 mil, via 24/12 mil, 20 mil copper to edge.

## How it is grouped
- MCU (top, tail): NINA-B406 at the ID position. 32 kHz crystal right above XL1/XL2, outside the
  antenna zone. Reset RC and SW602 debounce below SW602. Module-side passives (VCC bulk, VBAT_SENSE,
  CHG_STAT and HWREV dividers, MEAS_SW2 RC/ESD, LEV_SPARE R) on the bottom in a column beside J401.
  Nothing in the antenna zone (x < -18) except U201, so the VCC caps sit ~10 mm from VCC pads 9/10.
- USB (top): USBLC6 right at the J101 data pins; CC resistors, VBUS TVS and VBUS cap on the bottom
  at the connector; shield RC at the shield tab.
- Charger + LDO (top, under the display, battery side of the board).
- Boost (top): U401, L401, C401 in, C402/C403 out in one tight loop; FB divider next to FB.
- Limiter (top): U402 with its C0G timing caps on the pins they belong to (C404 at 14/15, C470 at 6/7).
- LED sinks (bottom, next to J401): three FETs in a row, 10R sense resistors under them, gate R,
  Kelvin feedback R, summing R in rows toward U404; U403 AND gates + setpoint dividers below the slot.
- Cable side (bottom, J401 lid pocket, 1.75 mm allowed): U302 monitor TIA right at J401 pins 8/9
  (MON_K is the high-impedance node, so the TIA sits at the cable, not at the ADC), U405 ESD on the
  CATH/SPARE lines.
- Front end (top, SH301 zone over D301): U301 with -INA facing the D301 cathode lead, R301/C301
  feedback next to it, PED buffer + divider below, ADS1115 left of the anode lead with its RC filters
  at the AIN pins, AS7331 REXT and supply caps above U304.
- Display interface (top): load switch, ESD and the 33R series resistors in a row above the header,
  each resistor at its header pin.
- Buzzer driver (bottom, under BZ601). SW601 debounce (bottom, beside SW601).
- Test points (bottom, 11 x 1 mm pads in a grid).

## Height rules applied
- Bottom is 1.4 mm max: no SOT-23-5/6 (1.45 mm max) on the bottom except U302 and U405, which sit
  fully inside the J401 lid pocket (1.75 mm).
- Under the 4383: 2.3 mm; under its microSD: 0.9 mm (only 0402 parts there).
- 1206 C0G timing caps (up to 1.8 mm) on the top only.

## Fixed parts I moved (please pass to the enclosure thread)
1. SW602: rotated 90 deg and moved from (-14.0, 0) to (-13.75, 0). At rot 0 its pads hit the NINA pads
   (0.10 mm) and the cable slot (0.28 mm to the edge); rotated, it clears both. The actuator moves
   0.25 mm in +x.
2. BZ601: body centre (32.8, 3.9) -> (33.36, 3.34). Its pad 1 was 0.05 mm from D104 and its courtyard
   ran into J902. The sound hole moves +0.56 x, -0.56 y.

## Still open - mechanical (enclosure thread)
1. J101 notch: the rev 2.2 DXF has a NOTCH at x -13.4..-3.9 (board edge at y = -10.0) where the handoff
   describes a TAB out to y = -13.95. With the notch, the two rear shield legs of J101 (y = -11.92)
   have no board under them. The outline needs the tab.
2. Fixed parts closer than 20 mil to the edge: J101 shield legs (0.15 / 0.25 mm, from item 1),
   J701 pins 1/2 (0.38 / 0.43 mm, header row y = -11.495), J902 MP tab (0.34 mm, move J902 0.17 mm
   inward), SW601 pad 1 (0.14 mm, move SW601 0.37 mm inward), NINA GND pads 69/70 at the antenna edge
   (0.30 mm, inherent: the module sits flush on the edge).
3. Courtyards inside hole keep-outs: J101 into H1 (shield leg copper 2.0 mm from the hole centre),
   J902 into H6 (0.6 mm), J102 into H4 (0.18 mm).
4. J101 NPTH pegs 0.194 mm from its own GND pads (rule 0.2): stock GCT footprint, accept.

## Questions for you
1. NINA VCC decoupling 10 mm from pads 9/10 because of the antenna zone: OK, or do you want 0402
   caps under the module end on the bottom (x -18..-17)?
2. Monitor TIA at the cable end (U302 near J401) instead of near the ADC: OK?
3. The 4383 header pin 1 is still assumed at the tail end (x = -0.705).
