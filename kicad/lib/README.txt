UVT project footprint library (rev A.14 work in progress, 2026-11-21)

UVT.pretty     footprints used by uvt-main and uvt-lever (plus a few left over from earlier revisions)
UVT.3dshapes   STEP (and WRL where KiCad ships one) for every footprint with a body

Both projects have an fp-lib-table pointing at ${KIPRJMOD}/../lib/UVT.pretty, and every model path is
${KIPRJMOD}/../lib/UVT.3dshapes/..., so keep the folder layout: <rev>/uvt-main, <rev>/uvt-lever, <rev>/lib.

Where the footprints come from
- Stock KiCad 7 library (copied, renamed into UVT, model paths re-pointed): passives (0402/0603/0805/1206),
  SOT/SC-70/SOT-563, TSSOP/VSSOP, crystal 3215, JST PH/SH/SUR, USB4105, B3U/TL3342, 0603 LEDs, SOD-323/523,
  Tag-Connect TC2030, pin socket 1x11, 1 mm test pad.
- U.FL_Hirose_U.FL-R-SMT-1_Vertical_3pad: stock Hirose footprint with the second shield pad renumbered 3
  (one symbol pin per pad).  Stock STEP.
- ublox_NINA-B4_10x15mm (U201, NINA-B406-00B): 71 pads (1-55 signal, 56-67 EGP, 68-71 EAGP, all extra pads GND).
  Pad positions taken from the SparkFun Thing Plus NINA-B306 board and CHECKED against NINA-B40 data sheet R09
  Table 22 (D, E, F, H-U, Y, ZA1, ZA2, ZB, ZL all match) and Fig. 3 pin numbering (KiCad view = DS top view
  rotated 180 deg).  Antenna end at -Y.  Apply the SIM antenna keep-out at layout.
- Custom footprints + bodies (CadQuery).  LAND PATTERNS ARE PLACEHOLDERS - the vendor drawings could not be read
  from here.  Check each against the drawing, or swap in the vendor footprint, before placement is frozen:

  footprint                              part                          what to verify
  Buzzer_SameSky_CMT-5023S-SMT           Same Sky CMT-5023S-SMT-TR     pad size/position, which pad is +, sound hole
  LED_LiteOn_LTPL-C034UV_3.5x3.5mm       LITE-ON LTPL-C034UVH365       K / A / thermal pad sizes, polarity, height
  LED_Vishay_VLMU35A10_3.45x3.45mm       Vishay VLMU35A10-395-130      1 K / 2 A / 3 thermal, polarity
  LED_3030_Generic_3.0x3.0mm             Lumileds L130-5090HA30000B1   replace with the Lumileds 3030 HE Plus land pattern
  LED_LiteOn_LTST-C195_1.6x1.5mm         Lite-On LTST-C195KGKFKT       green 1/3, orange 2/4: which pin is anode
  Vishay_VEMD5080X01_5x4mm               Vishay VEMD5080X01            corner pads, exposed pad (cathode), NC pad, window
  ams_AS7331_OLGA16_4x4mm                ams OSRAM AS7331              LCSC lists OLGA-16 3.65 x 2.6 mm: REDO from the DS
  Hamamatsu_S1227-33BR                   Hamamatsu S1227-33BR          lead spacing and position

Checks run
- Every symbol pin number exists as a pad in its footprint, for all parts (pincheck.py): 0 errors.
- kicad-cli loads both projects with this library.
- Still TBD: SH301 (EMI shield clips, DNP, after placement).
