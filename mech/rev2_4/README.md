# UV tester clip - rev 2.4 (PLA)

Rev 2.3 with Eyal's 2026-12-01 follow-ups, set up for PLA.
- Checked in CAD: no collisions at 0, 5, 10, 15 and 19.1 mm pad opening.
- Both V stops touch only on their V faces, closed and fully open.
- Board outlines and holes are the same as rev 2.3 (mech/rev2_3/kicad/: uvt-lever with the 2 belly holes at
  (20.0, +-10.5)). No board-facing file differs between rev 2.3 and rev 2.4, so the electronics thread needs
  nothing new. Frame unchanged: hinge-axis coordinates, KiCad X = 100 + x, KiCad Y = 100 - y.

## Changes from rev 2.3

| Item | Rev 2.4 |
|---|---|
| Hinge pulled in | See "Hinge" below. |
| Display fit | See "Display fit" below. |
| Foam rings | 16.0 mm outside, 10.0 mm hole, 1.6 mm (1/16 in) black adhesive-backed neoprene, cut with metric hollow punches. 2 needed. |
| Window cover | window_cover_0.8mm_acrylic_R12.dxf: 30.6 x 19.4 mm, rounded corners. Laser-cut from 1/32 in (0.8 mm) clear acrylic or polycarbonate; fix with thin double-sided tape (e.g. 3M 467MP). |
| PLA fits | Upper (free) knuckle holes 4.15 -> 4.17. Lower (press) holes 3.95 -> 3.97, with a 0.45 mm lead-in chamfer at the outer end. Carrier snap lip 0.3 -> 0.2 mm per side; skirt lip 0.1 -> 0.07 mm per side. |

### Hinge
- A single 4 mm bore, 24 mm long (y -12.2..+12.2), entirely inside the lid outline. The notches in the lower shell walls are gone.
- **Pins:**
  - Now: two 4 x 12 mm pins, one from each end. They meet at the centre, in the cable gap.
  - Later: one 4 x 24 mm dowel in the same holes, no changes needed.
- **Knuckles along the pin, from -y to +y:**
  - lower 3.35 (press)
  - upper 6.15 (free)
  - cable gap
  - spring (y +2.7..5.7)
  - upper 2.85 (free)
  - lower 3.35 (press)
- Both outer lower knuckles grip a pin, so each 12 mm pin is held on its own side.
- The upper (free) knuckles span 17.4 mm. That is less than rev 2.3's 19.3, but still far more than rev 2.2.

### Display fit
- The upper shell wall is relieved around the display PCB: a 32.2 x 28.2 envelope (covers the 4383 and the 3533) plus 0.6 mm per side.
- Modelled clearance from the 4383 PCB to the wall is now 0.8 mm per side (was 0.16).
- The wall at the waist is 1.0 mm thick there; the rest of the shell keeps its 1.6 mm wall.

## What to print (folder print_PLA)

| File | Qty | Notes |
|---|---|---|
| lower_body.stl, upper_body_flipped.stl | 1 each | As oriented. |
| lower_lid_R24.stl, upper_lid_R24_flipped.stl | 1 each | Inner face on the bed. |
| piston_upper, piston_lower_flipped, carrier_upper, carrier_lower_flipped, button_flipped | 1 each | |
| display_spacers_x2.stl | 1 | |
| uvt-main_washers_1.6mm_x6.stl | 1 | 4 round + 2 D-shaped (the D-shaped ones go at the 4383 holes, flat side toward the wall). |
| uvt-lever_washers_0.6mm_x4.stl | 1 | |

## Optional hinge check (folder hinge_test_kit)

- stub_lower_press_3.97.stl and stub_upper_free_4.17_flipped.stl: the hinge area of each lid, about 24 mm long.
- Print them first if you want to try the two 12 mm pins and the PLA fits before committing to the full set.

## Hardware (same as rev 2.3, except the pin)

| Item | Qty |
|---|---|
| M2 heat inserts (hole 3.2 x 5.5 deep). In PLA, use about 200-220 C on the iron. | 12 |
| M2x6 screws (upper lid 4, lower front 2, lower belly 2) | 8 |
| M2x5 screws (lower rear 2 + rear-centre 2) | 4 |
| M2x8 screws + M2 hex nuts (display) | 2 + 2 |
| 4 x 12 mm pins (or one 4 x 24 mm dowel) | 2 (1) |
| Lee LTML100J07S spring | 1 |
| Foam rings 16 / 10 mm, 1.6 mm black neoprene | 2 |
| Window cover, 0.8 mm clear acrylic | 1 |

## PLA assembly notes
- **Pins:** press them in slowly with a vise, chamfered end first, not with a hammer. If a knuckle cracks, ream it to 4.0 and use a drop of CA glue.
- **Snaps:** press the carriers and pistons together gently.
- **Order:** build each half first, then join them with the pins and spring. Once the pins are in, the hinge covers the display screws.
- **Heat:** PLA softens around 55-60 C. Fine on the bench; don't leave the clip in a hot car.

## Files in this folder

- print_PLA/ - the full PLA print set (table above)
- hinge_test_kit/ - stub_lower_press_3.97.stl, stub_upper_free_4.17_flipped.stl
- window_cover_0.8mm_acrylic_R12.dxf - cover outline for laser cutting
- cad/ - upper_body.step, lower_body.step, upper_lid.step, lower_lid.step (enclosure parts, model frame z),
  models9_rev2_4_source.py (the model that produced everything here; needs mech/src/models2.py and models4.py)
- renders/ - exploded, hero, open, section, section_tip, side_closed, side_open, xray
- mock_pcbs_green/, optional_mocks/ - mock boards, battery, display and a printable window cover for fit checks
