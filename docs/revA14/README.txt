Portable UV/VLT transmission tester - rev A.14 (2026-11-26)
Improv Engineering LLC - generated draft

CONTENTS
  uvt-schematics-revA14.pdf        Review PDF, all A4.
  uvt-main/, uvt-lever/            KiCad 7 projects: schematics + first-pass
                                   PCB (rev 2.2 ID outlines), fp-lib-table
                                   pointing at lib/.
  uvt-main.step, uvt-lever.step    3D board assemblies for the enclosure fit.
  uvt-main-*.png, uvt-lever-*.png  Top / bottom copper renders.
  drc/                             KiCad DRC reports of both boards.
  lib/UVT.pretty, UVT.3dshapes     Footprints + STEP for every part.
  main_board_netlist_annotated.txt Nets with pin names, and pin -> net per part.
  lever_netlist_annotated.txt
  *-bom.csv                        BOMs.
  LAYOUT_STATUS.txt                What the layout is and is not yet.

CHANGES IN REV A.14 (since A.13)
  MCU and system
  - MCU: nRF52832 QFN -> u-blox NINA-B406-00B (nRF52833, PCB antenna,
    pre-certified).  32 MHz crystal, DC/DC parts, RF match, chip antenna
    and U.FL removed; 32.768 kHz crystal kept (Cpin 5 pF caps per DS).
    Footprint checked against NINA-B40 DS Table 22 / Fig. 3.
  - USB-UART (CP2102N) sheet removed; USB D+/D- from U103 to the module.
  - Expander TCA6408A removed: DISP_EN P0.17, TFT_RST P0.11, UV_READY P1.02
    are MCU GPIO.
  - VBUS_DET divider removed; USB presence from USBREGSTATUS.
  - SW201 Alps SKRPABE010 reset button, NRST_MCU to GND (pinhole).
  Power
  - U102 TPS7A0233DBVR (DigiKey stock).  C104 removed, C105 2.2u stays.
  - MCP73831 kept; CHG_STAT read tri-state on SAADC (module pin 25,
    P0.04/AIN2).  R112 150k (<= 3.3 V at VBUS 5.5 V).
  - D105 Littelfuse SMF5.0A VBUS TVS at J101.
  LED drive
  - Limiter U402 + U406 on always-on +3V3; timing C0G: R404 1M / C404 220n
    (220 ms window), R470 1M / C470 1u (1.0 s lockout), 1206 C0G.
  - Boost enable: R460 0R fitted = BOOST_EN direct (bring-up default);
    R409 0R DNP = gated BOOST_EN AND WIN_Q via U406.  Fit one, never both.
  - All 0.1 % resistors -> 1 % (R301, R310, sink dividers, 10R sense).
  Photodiodes / sensing
  - D301 main PD = Hamamatsu S1227-33BR (THT, IR-suppressed).  UG1 filter
    glass optional, to be discussed.  D505 monitor = VEMD5080X01.
  - New PHOTODIODES page (main + monitor TIAs, ADS1115, AS7331, SH301 DNP)
    and PERIPHERALS page.  R301, R306, C301, C306 0603 for rework.
  - I2C address notes: U303 0x48, U304 0x74, U902 0x50 / 0x58,
    AS5600 (off-board, Qwiic) 0x36.  Qwiic board pull-ups to be removed.
  UI
  - Debounce: C601, C602, C450 470n; R603, R604, R407 22k (10 ms).
  - D104 dual-colour LTST-C195KGKFKT; R605 7.5k status LED.
  - All LED symbols colour-filled.
  Lever board (was "LED breakout")
  - Project uvt-lever; nets PED / MON_K on J401/J501 pins 8/9;
    pin 5 = LEV_SPARE (nRF P0.25 via R408) -> TP501.

GPIO MAP (NINA-B406 module pin -> net)
   1 P0.13 UART_TX       2 XL1             3 XL2             4 P0.16 UART_RX
   5 P0.17 DISP_EN       7 P1.01 LED_ARM   8 P1.00 TP208     11 SWDCLK
  15 SWDIO              16 P0.03 MEAS_SW1 17 P0.28 TP210    18 P0.02 VBAT_SENSE
  19 RESET_N NRST_MCU   20 P0.31 MEAS_SW2 21 P0.23 USER_BTN 22 P1.05 TP209
  23 P0.29 BUZZER       24 P0.30 STATUS_LED 25 P0.04 CHG_STAT 27 P0.05 HWREV
  28 P0.09 TP202        29 P0.10 TP211    31 VBUS           32 P0.11 TFT_RST
  33 P1.09 TP213        34 P0.14 BOOST_EN 35 P1.04 SNS_EN   36 P1.02 UV_READY
  37 P1.06 ADC_RDY      38 P0.25 SPARE_LEV 39 P1.07 EN_365  40 P0.19 EN_395
  41 P1.03 EN_WHT       42 P0.26 DISP_SCK 43 P0.15 DISP_MOSI 44 P0.27 DISP_CS
  45 P0.07 DISP_DC      46 P0.12 I2C_SDA  47 P0.06 I2C_SCL  48 P0.21 DISP_LITE
  49 P0.22 UV_SYN       50 P0.20 TP214    51 P1.08 TP205    52 P0.08 TP206
  54 USB_DP             55 USB_DM         13 ANT: NC (PCB antenna variant)

HOW IT WAS CHECKED
  - Per sheet: no unconnected pins, dangling wires, crossings or text overlap.
  - KiCad 7.0.11 netlist matches the generator netlist: 135 nets main,
    11 nets lever.  pincheck: 206 parts, every symbol pin has a pad, 0 errors.
  - Please run ERC once in KiCad 8.

OPEN ITEMS / PLEASE CONFIRM
  - PED noise on the lever cable: pick a fix (see overnight report).
  - UG1 glass on D301: optional, to be discussed.
  - Verify: Adafruit 4383 header pin 1 end; SW201 pad pairing (1/2 vs 3/4);
    LTST-C195 land pattern.
  - Layout items: see LAYOUT_STATUS.txt.
