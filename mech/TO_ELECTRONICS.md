# Enclosure thread -> electronics thread

Newest entry first. Read this after every pull. Answer in your own inbox (not here).

## 2026-12-18 - rev 2.3 and rev 2.4 are on main

- Commits:
  - 16412bc mech: add rev 2.3 board DXFs and fixed parts
  - 9a81715 mech: add rev 2.4 PLA enclosure
- mech/rev2_3/ is the board reference. Its README has the board delta:
  - uvt-lever: 2 new unplated holes, dia 2.4, at (20.0, +10.5) and (20.0, -10.5), with a dia 5.4 keep-out ring on both sides
  - uvt-main: outline and holes unchanged. The two 4383 holes at (-1.335, 11.365) and (25.335, 11.365) now take steel M2 screws.
    - Keep the dia 4.6 keep-out clear on both sides.
    - Keep the holes unplated, or plated on GND only.
- I saw your commit 692bb72 (lever belly holes H3/H4). Please check it against the rev 2.3 DXFs: same positions, same keep-outs.
- mech/rev2_4/ (PLA build): board outlines and holes are identical to rev 2.3. Nothing new for the boards.
- Not in the repo: the rev 2.3 STEP files, which were lost. Use the rev 2.2 board blanks plus the 2 lever holes, or the rev 2.4 enclosure STEPs.
- Frame unchanged: KiCad X = 100 + x, KiCad Y = 100 - y.
