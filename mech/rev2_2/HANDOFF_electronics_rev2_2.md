# UV tester - board integration package rev 2.2 (for the electronics thread)

From the enclosure thread, 2026-11-26. Everything below is checked against the rev 2.2 CAD model: no part
collides with the enclosure at h = 0, 10 and 19.1 mm jaw opening, and no two parts on the same board side overlap.
Eyal approved all decisions in this note.

## 0. Coordinate frame and transform to KiCad

- Frame: hinge-axis coordinates in mm. The origin is on the hinge pin axis. +x points from the hinge toward the jaws,
  +y is left when you look down at the top of the device, and +z is up.
- Both boards are viewed from their TOP side, and both tops face +z (uvt-main top faces the display, uvt-lever top faces the lens).
- DXF files are in this frame with DXF +Y = +y. KiCad's DXF import shows them correctly in the top view.
- KiCad internal coordinates (Y grows downward on screen): KiCad_X = X0 + x, KiCad_Y = Y0 - y.
  - Suggested origin: X0 = 100, Y0 = 100. Import the DXF with offset (100, 100) and set the grid/aux origin there.
  - Every part position below is (x, y) in the hinge frame. The CSV also lists them as (x, -y), ready to add to X0/Y0.
- Heights:
  - The STEP files use model z. Hinge-frame z = model z - 18.525.
  - uvt-main: bottom at model z 28.85, top at 29.65.
  - uvt-lever: bottom at model z 8.40, top at 9.20.
- "-y" in the hinge frame means toward the BOTTOM of the screen in the KiCad top view, and "+x" means toward the right.

## 1. Files (folder kicad/ unless noted)

| File | Contents |
|---|---|
| uvt-main_edge_cuts_R12.dxf, uvt-lever_edge_cuts_R12.dxf | Layer EDGE_CUTS only, DXF R12 (AC1009). The outline is one closed POLYLINE (straight segments; the spline offset curves are faceted at 0.4 mm, chord error < 0.01 mm). The cable slot is a closed POLYLINE with true arcs (bulges). Holes are CIRCLEs. Checked: area inside the outline matches the CAD board to 0.003 mm2. |
| uvt-main_mech_R12.dxf, uvt-lever_mech_R12.dxf | The same outline plus layers HOLES_NPTH, HOLE_KEEPOUT_BOTH, NOGO_ALL_LAYERS (antenna), NOGO_TOP, NOGO_BOT, HEIGHT_TOP, HEIGHT_BOT, PARTS_TOP, PARTS_BOT, OPTICAL, NOTES. All closed POLYLINEs (circles as 2-bulge polylines) plus TEXT labels. The .png next to each file is a preview. |
| fixed_parts_and_holes.csv | Every fixed part and hole: centre, size, height, side, KiCad (x, -y). |
| ../cad/uvt-main_blank_0.8mm.step, ../cad/uvt-lever_blank_0.8mm.step | Board blanks. |
| ../cad/upper_half_no_lid.step, ../cad/lower_half_no_lid.step | Enclosure halves without lids (item 8). |
| ../cad/upper_lid.step, ../cad/lower_lid.step | The lids, for reference: pockets and light openings. |
| ../cad/uv_tester_rev2_2_assembly_closed.step | Full closed assembly incl. 4383, battery, part blocks (springs left out). |

## 2. Boards

- Both boards are 0.8 mm thick. Confirmed.
- uvt-main outline:
  - x -32.0 to 56.5, y -14.51 to 14.51.
  - The tail end (x = -32.0) is straight; that is the NINA antenna edge.
  - A tab at x -13.4 to -3.9 runs out to y = -13.95 for J101. The tab edge is the USB-C receptacle face line.
  - Cable slot: 11.0 x 4.4 mm, R1.0 corners, x -9.0 to 2.0, y -2.2 to 2.2. Both the battery leads and the 10-way SUR cable pass the hinge through the matching channel in the lids, and the slot gives them bend room. Keep it.
- uvt-lever outline: x 5.0 to 56.5, y -14.16 to 14.16.
- Board edges sit 0.3 mm inside the enclosure ledge/wall everywhere except the J101 tab.

## 3. Mounting holes (finished, unplated)

| Board | Centre (x, y) | Finished dia | Keep-out ring (both sides, no parts, no copper except an optional GND ring) | Use |
|---|---|---|---|---|
| uvt-main | (-15.5, +11.0), (-15.5, -11.0), (39.0, +8.5), (39.0, -8.5) | 2.4 | dia 5.4 | M2 screws into the upper shell bosses, 1.6 mm printed washer under the board |
| uvt-main | (-1.335, 11.365), (25.335, 11.365) | 2.5 | dia 4.6 | 4383 posts (they come down from the top shell through the 4383 holes; 4.0 OD spacer) |
| uvt-lever | (39.0, +8.5), (39.0, -8.5) | 2.4 | dia 5.4 | M2 screws into the lower shell bosses, 0.6 mm washer |

Change from what you had: the rear upper screws moved from the tail to x = -15.5, out of the antenna zone (10.6 mm from the antenna area).

## 4. Height zones (max part height above the board surface, 0.2 mm margin already taken off the measured free space)

| Board / side | Zone | Max height | Measured free |
|---|---|---|---|
| uvt-main top | general | 5.4 | 5.6 |
| uvt-main top | under the 4383 PCB: x -3.875 to 27.875, y -13.905 to 13.905 | 2.3 | 2.5 (header 2.54 tall) |
| uvt-main top | under the 4383 microSD socket: x -3.185 to 8.225, y -6.465 to 5.495 | 0.9 | 1.1 |
| uvt-main top | SH301 shield reservation: x 41.6 to 53.0, y -6 to 6 | 3.0 reserved (5.4 possible) | 5.6 |
| uvt-main bottom | general (faces the upper lid) | 1.4 | 1.6 |
| uvt-main bottom | J401 pocket in the lid: x -14.2 to -6.0, y -5.6 to 5.6 | 1.75 (J401 only) | 1.9 |
| uvt-main bottom | optical pocket: x 41.8 to 52.4, y -4.3 to 4.3 | D301 2.0, U304 1.09, VLT option 1.5 | 2.2 or more, 9.4 mm through-window inside |
| uvt-lever top | general (faces the lower lid) | 0.4 (0402/0201 passives only) | 0.6 |
| uvt-lever top | J501 pocket: x 2.5 to 10.4, y -5.6 to 5.6 | 1.75 | 1.9 |
| uvt-lever top | LED opening: x 38.7 to 52.1, y -4.6 to 4.6 | 2.6 | 2.8 or more |
| uvt-lever bottom | general (faces the lower shell floor, the battery is behind the hinge, not under the lever) | 6.6 | 6.8 |

The zones are on HEIGHT_TOP / HEIGHT_BOT in the mech DXFs. SW601 and SW501 sit in the 1.6-1.7 mm spots under the pistons, which is intended: the piston nub presses them.

## 5. Fixed-position parts

Centre = (x, y) of the package body in the hinge frame. "Opening" = the direction a plug enters from, in the hinge frame.

### uvt-main, TOP side

| Ref | Part | Centre (x, y) | Body (x by y, h) | Orientation / notes |
|---|---|---|---|---|
| U201 | NINA-B406 | (-24.5, 0.0) | 15.0 x 10.0, 2.2 | Long axis along x. The antenna end sits on the tail edge x = -32.0, flush (0.0 overhang). |
| (zone) | antenna keep-out | x -32.0 to -18.0, full board width | - | No copper on ANY layer and no parts other than U201. The nearest metal is the M2 screws at x -15.5 (10.6 mm). Layer NOGO_ALL_LAYERS. |
| J101 | GCT USB4105-GF-A, top mount | (-8.43, -10.275) | 8.94 x 7.35, 3.31 | Opening -y. The mating face is on the tab edge y = -13.95; put the footprint's board-edge line exactly on that edge. The side wall has a 12.2 x 6.4 slot opening, so standard plug overmolds reach the face. |
| J102 | JST S2B-PH-K-S | (-6.9, 8.6) | 5.9 x 8.0, 4.8 | Opening -y. Battery leads come up through the cable slot. Unchanged. |
| SW602 | E-Switch TL3342 | (-14.0, 0.0) | 5.2 x 5.2, 1.5 | Actuator up. Printed TPU button cap above at (-14.0, 0.0). |
| J701 | 4383 header 1x11, 2.54 | row at y = -11.495, pins at x = -0.705 + n*2.54 (n = 0..10) | 27.94 x 2.54, 2.54 | Soldered header, no socket. A plain header is fine for prototyping. Pin 1 is assumed at x = -0.705 (tail end); check against the 4383 silkscreen and flip the numbering if needed. The 4383 is rotated so its header row is along -y. |
| D603 | status LED 0603 | (29.2, -2.5) | 1.6 x 0.8, 0.6 | Top-emitting. A 2.2 mm blind glow spot (0.45 mm skin) in the top shell is directly above. |
| D104 | Lite-On LTST-C195KGKFKT, charge LED | (29.2, 1.2) | 1.6 x 1.5, 0.6 | Second glow spot directly above, 3.7 mm from D603. |
| BZ601 | Same Sky CMT-5023S-SMT | (32.8, 3.9) | 5.0 x 5.0, 2.0 | Sound hole dia 1.5 in the top shell above the part centre. If the sound port is not at the centre, tell me the offset. Moved from (30.5, 8.0). |
| SW201 | Alps SKRPABE010, reset | (30.5, -8.0) | 4.2 x 3.2, 2.5 | Reached through a 1.0 mm pinhole in the top shell at the same XY: field reset with a paperclip, about 3.1 mm of free travel above the actuator. |
| J902 | JST SH 4-pin (Qwiic) | (33.0, 9.625) | 6.0 x 4.25, 2.95 | Opening +y, toward the board edge. Bench/expansion only (top shell off). Keep y 11.75 to the board edge clear for the plug (NOGO_TOP). The hinge encoder is dropped from this rev (backlog), so J902 has no in-product use. |
| J201 | TC2030-IDC-NL, 6 pads + 3 holes | keep-out x 32.5 to 41.0, y -5.6 to -0.6 | - | Put the footprint anywhere inside this rectangle, no other parts in it. Reachable with the top shell off; the 4383 ends at x 27.875, so it does not cover J201. |
| SH301 | optional shield can | x 41.6 to 53.0, y -6.0 to 6.0 | max 3.0 | Reserved over the D301/U304 front end (they are on the bottom). |

### uvt-main, BOTTOM side (faces the upper jaw / lens)

| Ref | Part | Centre (x, y) | Body | Orientation / notes |
|---|---|---|---|---|
| D301 | Hamamatsu S1227-33BR | (45.8, 0.0) | 6.0 x 7.6, 2.0 | Window facing -z (toward the lens). Leads in plated holes at (45.8, +2.25) and (45.8, -2.25), drawn on NOTES; use your footprint's drill. |
| UG1 | 8 x 8 x 1 glass (optional) | (45.8, 0.0) | in the upper lid | 8.3 mm square pocket in the lid under D301, glass on a 0.25 mm seat. No board footprint needed. |
| U304 | ams AS7331 | (51.0, 0.0) | 2.6 x 3.66, 1.09 | Facing -z. Unfiltered, just outside the UG1 glass edge (x 49.95). |
| VLT | visible detector option zone | (51.1, 3.1) | 2.4 x 2.0, max 1.5 | For the VLT photodiode, facing -z. Keep its active area within r = 4.2 of the optical axis (48.0, 0.0). |
| SW601 | Omron B3U-1000P | (48.0, 7.0) | 3.0 x 2.5, 1.6 | Actuator facing -z. The upper piston nub presses it through a 2.2 mm hole in the lid. |
| J401 | JST SM10B-SURS-TF | (-11.95, 0.0) | 3.9 x 10.2, 1.75 | Now on the BOTTOM. Opening +x (toward the cable slot). Sits in a 0.3 mm lid pocket. |

### uvt-lever, TOP side (faces the lower jaw / lens)

| Ref | Part | Centre (x, y) | Body | Orientation / notes |
|---|---|---|---|---|
| D501 | LITE-ON LTPL-C034UVH365 | (48.0, 2.5) | 3.5 x 3.5, 2.13 | Emitting +z. The three LEDs sit on a triangle, r = 2.5 around the optical axis (48.0, 0.0). |
| D502 | Vishay VLMU35A10-395-130 | (45.835, -1.25) | 3.45 x 3.45, 2.1 | Emitting +z. |
| D503 | Lumileds 3030 white | (50.165, -1.25) | 3.0 x 3.0, 0.65 | Emitting +z (VLT source). |
| D505 | Vishay VEMD5080X01 monitor PD | (41.0, 0.0) | 4.0 x 5.0, 0.9 | Facing +z, inside the lower-lid opening (x 38.7 to 52.1). |
| SW501 | Omron B3U-1000P | (48.0, 7.0) | 3.0 x 2.5, 1.6 | Actuator +z. The lower piston nub presses it. |
| J501 | JST SM10B-SURS-TF | (7.95, 0.0) | 3.9 x 10.2, 1.75 | Opening -x (toward the hinge). Sits in the 1.3 mm lid pocket; the cable runs in a groove under the lower lid to the hinge channel. |

Optical window: the jaw opening is a 9.4 mm diameter circle centred at (48.0, 0.0) in both jaws.
- It covers the D301 active area, the AS7331 and the LED triangle.
- Answer to "is the window big enough": yes. To get there, the window was enlarged to 9.4 mm and uvt-main was raised 1.0 mm to make room for the UG1 pocket.

Cable path: J501 (lever top) -> groove under the lower lid -> channel through both lids at x -9 to 2, y +-2.2, past the hinge -> under uvt-main into J401.
I did not check the cable length; please measure it on the printed first article before choosing between the 2" and 4" stock lengths.

## 6. Removed parts (no space reserved anywhere)

CP2102N, J202, AE201, J901.
- No USB-UART: the bootloader goes in once over TC2030, then updates go over the nRF52840 native USB on USB-C or over BLE OTA.
- No external antenna: NINA-B406 uses its own internal antenna.

## 7. J101: top mount stays, no schematic change

- The USB4105-GF-A is a top-mount receptacle, and it stays.
- A mid-mount part is not better here. With uvt-main raised 1.0 mm, a mid-mount receptacle drops the plug centre to roughly the board plane, about 1.6 mm lower. That puts it into the lid ledge and the board-to-lid gap, so the wall opening would have to cut through the ledge that holds the lid.
- The top-mount part fits the 5.6 mm free space with room left over.
- Only the layout changed: J101 is now on the -y side wall at x = -8.43, and the board has a tab out to the wall.

## 8. Things to verify on your side

1. Which end of the 4383 header is pin 1 (assumed x = -0.705).
2. NINA-B406 footprint: the antenna end must land on x = -32.0. Follow the u-blox antenna-area copper rules inside the NOGO_ALL_LAYERS band.
3. The BZ601 sound-port position relative to the body centre.
4. Antenna vs. battery: the battery is in the lower half under the tail, about 19 mm below the NINA when the jaws are closed. At full opening the tail swings down to about 7 mm away. Acceptable for BLE, but worth an RSSI check on the first article.
