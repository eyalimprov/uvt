"""uvt-main hand placement. Hinge-axis coordinates (mm), rotation in degrees, side T/B.
Every part is listed explicitly. Run: python3 tools/place_main.py
Groups follow the schematic pages; comments say why a part sits where it does."""
import sys, pcbnew

FN = "/home/claude/uvt/kicad/uvt-main_X01_1/uvt-main_X01_1.kicad_pcb"

P = {}
def put(ref, x, y, rot=0, side="T"):
    P[ref] = (x, y, rot, side)

# ================================================================ fixed by the ID (rev 2.2 / 2.3)
put("U201", -24.5, 0.0, 90)                 # NINA-B406, antenna end on x = -32
put("J101", -8.43, -10.85, 0)               # USB-C (footprint origin)
put("J102", -7.90, 11.05, 0)                # battery JST PH (footprint origin; body centre (-6.9, 8.6))
put("J701", -0.705, -11.495, 90)            # 4383 header row, pin 1 at the tail end (verify)
put("D603", 29.22, -2.50, 0)
put("D104", 29.36, 1.06, 0)
put("SW201", 30.71, -7.84, 0)
put("J902", 33.0, 9.625, 180)
put("J201", 36.75, -3.10, 0)                # inside the J201 keep-out box
put("D301", 45.80, 0.0, 90, "B")
put("U304", 51.0, 0.0, 180, "B")
put("SW601", 48.0, 7.0, 180, "B")
put("J401", -11.76, 0.0, -90, "B")
# conflicts resolved (report to the enclosure thread):
put("SW602", -13.75, 0.00, 90)  # ID (-14, 0) rot 0: pads hit the NINA pads and the cable slot. Rotated 90, +0.25 x
put("BZ601", 33.65, 3.55, 0)  # ID body (32.8, 3.9) -> (33.36, 3.34): pad 1 hit D104, courtyard hit J902

# ================================================================ MCU support (mcu page)
# 32k crystal right above XL1 / XL2 (U201 pads 2 / 3 at x -19.8 / -20.8, y 4.12), top, outside the antenna zone
put("Y202", -14.30, 5.60, 0)
put("C209", -11.35, 5.00, 0)
put("C210", -11.35, 6.20, 0)
# reset RC next to the module end; series R + ESD at the TC2030 end
put("C215", -15.70, -4.75, 0)
put("R203", -15.70, -5.75, 0)
put("R202", 34.20, -7.40, 90)
put("D202", 35.50, -7.00, 90)
# module-side passives on the bottom, column beside J401 (bottom antenna zone ends at x -18)
put("C202", -16.90, 4.80, 90, "B")          # +3V3 bulk for VCC / VCC_IO (pads 9 / 10)
put("C201", -15.10, 4.20, 90, "B")
put("R105", -17.30, -6.60, 90, "B")         # VBAT_SENSE divider (pad 18)
put("R106", -16.20, -6.60, 90, "B")
put("C106", -15.10, -6.60, 90, "B")
put("R111", -17.30, -4.40, 90, "B")         # CHG_STAT divider (pad 25)
put("R112", -16.20, -4.40, 90, "B")
put("R903", -17.30, -2.20, 90, "B")         # HWREV strap (pad 27)
put("R904", -16.20, -2.20, 90, "B")
put("C903", -15.10, -2.20, 90, "B")
put("R406", -17.30, 0.40, 90, "B")          # MEAS_SW2 (J401 pin 6) RC + ESD
put("R407", -16.20, 0.40, 90, "B")
put("C450", -15.10, 0.40, 90, "B")
put("D402", -15.00, -4.40, 90, "B")
put("R408", -15.10, 1.90, 0, "B")           # LEV_SPARE series (J401 pin 5)

# ================================================================ power page
# USB: ESD right at the data pins (top), CC + TVS + VBUS cap at the connector (bottom)
put("U103", -6.90, -4.20, 0)
put("R101", -10.30, -6.90, 0, "B")
put("R102", -6.40, -7.20, 0, "B")
put("D105", -8.45, -8.85, 0, "B")
put("C101", -1.40, -5.60, 90, "B")
put("R108", -2.20, -9.20, 0, "B")  # shield RC
put("C107", -2.20, -8.10, 0, "B")
# charger + LDO under the display, battery side (top, 2.3 mm zone)
put("U101", 2.90, 7.40, 0)
put("R103", 3.00, 9.90, 0)
put("C102", -0.40, 7.15, 90)
put("C103", 3.00, 11.20, 0)
put("C203", 7.00, 7.00, 0)  # VBUS at the charger
put("U102", 7.60, 10.60, 0)
put("C105", 10.70, 10.60, 90)
# charge LED drive at D104, status LED
put("R107", 27.10, 1.50, 90)
put("R113", 27.10, -0.40, 90)
put("R605", 27.10, -2.50, 90)

# ================================================================ LED power page (top, under the display)
put("U401", 12.60, 2.30, 0)                 # boost
put("L401", 12.60, -0.50, 0)
put("C401", 9.60, 1.60, 90)                 # VIN
put("C402", 15.80, 3.20, 90)  # VOUT
put("C403", 15.80, -0.60, 90)
put("R401", 12.60, 4.40, 0)                 # FB divider
put("R402", 10.40, 4.40, 0)
put("R403", 17.40, 1.00, 90)  # BST_EN pull-down
put("R460", 17.50, 3.20, 90)                # 0R BOOST_EN direct (fitted)
put("R409", 18.70, 3.20, 90)                # 0R gated (DNP)
put("U402", 19.10, 8.40, 0)  # one-shots
put("C404", 24.50, 6.40, 90)  # 220n C0G window, at pins 14 / 15
put("R404", 22.40, 4.90, 0)
put("C470", 14.00, 8.60, 90)  # 1u C0G lockout, at pins 6 / 7
put("R470", 13.60, 5.40, 0)
put("R405", 14.00, 11.90, 0)
put("C405", 21.00, 12.20, 0)
put("U406", 20.80, 2.40, 0)  # BOOST_EN gate
put("C451", 20.80, 0.40, 0)
put("U405", -7.55, 4.55, 90, "B")  # ESD on the J401 CATH / SPARE lines, in the J401 lid pocket
put("U302", -7.55, -4.55, 90, "B")  # monitor TIA at the cable (MON_K is high impedance), lid pocket
put("R306", -4.75, -4.10, 90, "B")
put("C306", -3.15, -4.10, 90, "B")

# ================================================================ LED sinks (bottom)
put("Q401", -3.60, 4.20, 0, "B")
put("Q402", 0.90, 4.20, 0, "B")
put("Q403", 5.40, 4.20, 0, "B")
put("R413", -3.55, 7.60, 0, "B")  # 10R sense, below each FET source
put("R423", 1.05, 7.60, 0, "B")
put("R433", 5.65, 7.60, 0, "B")
put("U404", 11.60, 6.60, 90, "B")  # OPA4392
put("R412", 2.00, 9.40, 0, "B")  # gate R
put("R422", 4.00, 9.40, 0, "B")
put("R432", 6.00, 9.40, 0, "B")
put("R414", 2.00, 10.50, 0, "B")  # Kelvin feedback from the sense node
put("R424", 4.00, 10.50, 0, "B")
put("R434", 6.00, 10.50, 0, "B")
put("C411", 15.00, 7.20, 90, "B")
put("C421", 16.20, 7.20, 90, "B")
put("C431", 17.40, 7.20, 90, "B")
put("R415", 2.00, 11.60, 0, "B")  # ISENSE summing
put("R425", 4.00, 11.60, 0, "B")
put("R435", 6.00, 11.60, 0, "B")
put("C407", 15.00, 4.00, 90, "B")  # U404 V+
put("C408", 16.20, 4.00, 90, "B")
put("C409", 8.00, 11.60, 0, "B")  # ISENSE filter
put("U403", 11.60, -5.40, 90, "B")  # AND gates (ARM_WIN gating)
put("C406", 16.40, -5.40, 90, "B")
put("R410", 4.40, -3.40, 90, "B")  # setpoint dividers + filters
put("R411", 4.40, -5.40, 90, "B")
put("C410", 4.40, -7.40, 90, "B")
put("R420", 5.60, -3.40, 90, "B")
put("R421", 5.60, -5.40, 90, "B")
put("C420", 5.60, -7.40, 90, "B")
put("R430", 6.80, -3.40, 90, "B")
put("R431", 6.80, -5.40, 90, "B")
put("C430", 6.80, -7.40, 90, "B")
put("R416", 15.20, -3.40, 90, "B")  # EN pull-downs
put("R426", 15.20, -5.40, 90, "B")
put("R436", 15.20, -7.40, 90, "B")

# ================================================================ front end (top, SH301 shield zone, over D301)
put("U301", 50.30, -2.90, 0)  # TIA (A) + PED buffer (B); -INA (pin 2) faces the D301 K lead
put("R301", 48.40, -0.35, 0)  # 200k 0603 feedback
put("C301", 48.40, 1.20, 0)  # 10p 0603
put("R302", 43.05, -1.30, 90)  # AIN0 RC
put("C302", 41.95, -1.30, 90)
put("R303", 52.60, -5.30, 0)  # PED 100R + 1u
put("C303", 50.60, -5.30, 0)
put("R304", 48.60, -5.20, 0)  # PED reference divider
put("R305", 48.60, -6.30, 0)
put("C304", 46.60, -5.60, 90)
put("C305", 54.30, -1.80, 90)  # U301 V+
put("U303", 43.10, 3.10, 90)  # ADS1115
put("C308", 46.40, 6.40, 0)  # U303 VDD
put("R307", 45.60, 4.60, 90)  # AIN2 RC (monitor)
put("C307", 46.80, 4.60, 90)
put("R308", 43.10, -3.40, 90)  # AIN1 RC (LED current)
put("C309", 42.00, -3.40, 90)
put("R309", 42.60, 6.90, 0)  # ADC_RDY pull-up
put("R310", 50.45, 2.70, 90)  # AS7331 REXT, above U304 pin 4
put("C323", 51.50, 2.70, 90)                # AS7331 VDDA
put("C321", 52.70, 2.70, 90)                # AS7331 VDDD
put("C322", 50.80, 4.70, 0)                 # +3V3A bulk
put("FB301", 48.90, 6.30, 0)
put("C310", -8.30, -7.20, 0, "B")  # U302 V+ (+3V3A), at U302
put("C311", 53.70, 4.20, 90)

# ================================================================ peripherals
put("U305", 24.00, -3.60, 0)  # +3V3_SNS load switch
put("C324", 22.60, -6.00, 0)
put("C320", 25.00, -6.00, 0)
put("C904", 22.60, -0.90, 0)
put("C312", 25.00, -0.90, 0)
put("U902", 28.60, 4.20, 0)  # EEPROM
put("U903", 39.20, 2.30, 0)  # Qwiic ESD
put("R311", 38.00, 4.70, 0)
put("R312", 40.20, 4.70, 0)

# ================================================================ UI page
# display interface between the header and the microSD zone (top, y -9.6 .. -6.6)
put("U701", 0.80, -8.00, 0)  # VDISP load switch
put("C701", -2.40, -8.10, 90)
put("C702", 3.40, -8.10, 90)
put("C703", 4.60, -8.10, 90)
put("R706", 5.80, -8.10, 90)
put("R701", 7.00, -8.10, 90)                # TFT_SCK
put("U702", 9.70, -8.00, 0)  # ESD on SCK / MOSI / CS / DC
put("R702", 12.30, -8.10, 90)               # TFT_MOSI
put("R703", 14.50, -8.10, 90)               # TFT_CS
put("R707", 17.10, -8.10, 90)               # TFT_NRST
put("R704", 19.60, -8.10, 90)               # TFT_DC
put("R705", 24.70, -8.10, 90)               # TFT_LIT
put("D701", 26.30, -8.10, 90)
# buzzer driver under the buzzer (bottom)
put("Q601", 33.50, 4.00, 0, "B")
put("D604", 33.50, 7.20, 0, "B")
put("R606", 29.80, 4.20, 90, "B")
put("R607", 36.40, 4.00, 90, "B")
put("R608", 37.60, 4.00, 90, "B")
put("C603", 29.80, 8.10, 0, "B")
# switches
put("R603", 43.80, 6.20, 90, "B")  # SW601 debounce, beside SW601
put("R601", 42.60, 6.20, 90, "B")
put("C601", 45.00, 6.20, 90, "B")
put("D601", 43.40, 8.60, 0, "B")
put("D602", -12.40, -5.15, 0)  # SW602 debounce, below SW602
put("R602", -10.00, -5.15, 0)
put("R604", -15.70, -6.75, 0)
put("C602", -15.70, -7.75, 0)

# ================================================================ test points (bottom, spare GPIO + UART)
for i, r in enumerate(["TP203", "TP204", "TP202", "TP205", "TP206", "TP208", "TP209", "TP210", "TP211", "TP213", "TP214"]):
    put(r, 18.0 + 2.2 * (i % 4), -1.0 + 2.2 * (i // 4), 0, "B")

if __name__ == "__main__":
    b = pcbnew.LoadBoard(FN)
    MM = pcbnew.FromMM
    seen = set()
    for f in b.GetFootprints():
        ref = f.GetReference()
        if ref.startswith("H"):
            continue
        if ref not in P:
            print("NOT PLACED:", ref); continue
        x, y, rot, side = P[ref]
        want_bot = side == "B"
        pos = pcbnew.VECTOR2I(MM(100 + x), MM(100 - y))
        if f.IsFlipped() != want_bot:
            f.Flip(f.GetPosition(), False)
        f.SetPosition(pos)
        f.SetOrientationDegrees(rot)
        seen.add(ref)
    for r in P:
        if r not in seen:
            print("NOT ON BOARD:", r)
    b.Save(FN)
    print("placed", len(seen))
