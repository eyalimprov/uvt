# UV tester - backlog for next revision

Items deferred from the current build. Newest at the bottom. Current build: rev 2.4 (PLA), see claude/rev2-4-enclosure-PLA.md.

## 1. Near-constant-force hinge: soft, heavily pre-wound torsion springs

Update 2026-12-01: rev 2.3 runs ONE Lee spring. Eyal's build says that force (about 0.8-1.3 N at the pads, a quarter
of the 4-spring design) feels right. Re-size the numbers below for about 1 N, not 4 N.

Replace the Lee LTML100J07S / LTMR100J07S springs with a softer, longer torsion spring that is wound up a lot at
assembly. A spring wound about 55 deg at rest only adds about 26 deg more at full opening. The clamp force then stays
almost constant over the 1-6 mm measuring range, and the 25 mm pad opening becomes possible.

- Why: the Lee spring maxes out at 127 N-mm after 32 deg of wind. With it, 25 mm is not reachable at a usable pad
  force, and 20 mm needs 4 springs, a V tail and a +-21% force spread.
- Candidate: Zoro Select 3HPG4. Music wire, 0.309 in OD, 0.040 in wire, 4.25 coils, 90 deg legs, 1.473 in-lb max,
  rod up to 0.187 in (keeps the 4 mm pin), left-hand wind, about $4 for a pack of 6.
  - To do: confirm the coil body length, find the right-hand twin, and check the stress at full opening.
- Expected with 2 springs, about 54 deg pre-wind, hinge in today's position:
  - pad force about 4.1-4.5 N for 1-6 mm lenses (about +-5%)
  - full-open spring torque about 89% of rated
  - tail squeeze about 9-10 N at full opening
- Backup: McMaster 9271K355 (0.38 in OD, 0.039 in wire, 5.17 coils, 90 deg, 1.22 in-lbf). Needs a 6 mm pin.
- Rejected for now: a true constant-force (flat strip) spring, a cam or a negative-stiffness linkage. Each adds parts
  and friction (5-10% hysteresis on strip springs) and is no flatter over the 1-6 mm range.
- Knock-on changes:
  - hinge knuckle spacing for the longer coil
  - spring leg grooves re-cut for the new pre-wind angle
  - tail V and the opening stop re-set for 25 mm
  - cable flex check at the larger swing

## 2. Hinge angle sensing (lens thickness / jaw opening)

Deferred from rev 2.2 by Eyal. Rev 2.2 has no encoder.
- J902 Qwiic stays on uvt-main as a bench/expansion port only.
- How the MacBook Pro does it: a small magnet sits in the hinge and a sensor on a flex next to it reads the lid angle (iFixit teardown).
- Preferred approach: the same idea. Put a magnet in one hinge knuckle and a 3D Hall sensor (TMAG5273 class, I2C) on uvt-main near the hinge.
  - No extra board or cable is needed. The angle comes from the field direction.
  - Calibrate against the 1-6 mm lens range.
- Alternative: an on-axis AS5600 / AS5048-class sensor reading a diametric magnet at the pin end.
  - Needs a non-metallic (or non-magnetic) pin, or a magnet carrier on the pin end.
  - Needs the sensor facing the pin end on a small board.
- Off-the-shelf Qwiic AS5600 boards are too big to fit inside the clip. Use the chip on uvt-main.
- Knock-on changes: magnet pocket in a knuckle, a sensor keep-out on uvt-main near x = 0, and a check of the steel pin's effect on the field (stainless 304 is fine; avoid magnetic steel).

## 3. Sculpted shells: tapered nose and tail

Planned for rev 2.3, dropped because the CAD kernel will not round the edges where a tapered top meets the sides.
- Target:
  - upper top drops about 1.5-2.0 mm over the last 16 mm at the tail (over the NINA) and the nose
  - lower bottom rises about 1.5-2.0 mm at the nose
  - interior clearances already checked: NINA, the SH301 zone and the lever all still fit
- Way to do it: build the shells from lofted cross-sections, or from a side profile with its own rounds, instead of a filleted slab cut by a profile.

## 4. Gap between the arms vs. pad opening

- With flat lids, the lid gap at the hinge cannot drop below about 12.9 mm at a 20 mm pad opening; below that the tails collide at full opening. Rev 2.3/2.4 run 12.9.
- Each 2 mm of opening given up buys about 1 mm of gap.
- A bigger change: lids that kink near the hinge, so the tails flare away. This needs space under the lid tail, which the battery (lower) and NINA (upper) currently use.

## Done in rev 2.4 (2026-12-06), kept for reference

- 24 mm hinge inside the lid outline; two 4 x 12 mm pins or one 4 x 24 dowel; no shell-wall notches.
- Display wall relief: 0.8 mm per side to the 4383 PCB (was 0.16). The 4383 (ST7789 1.14") stays the display.
- Foam rings 16 / 10 mm, 1.6 mm black neoprene, metric hollow punches.
- Window cover DXF for laser cutting.
- PLA fits: free 4.17, press 3.97 + chamfer, gentler snap lips.
