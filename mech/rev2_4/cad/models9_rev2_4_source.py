"""Clip rev 2.4 (PLA) - 24 mm hinge inside the lid outline (2 x 4x12 or 1 x 4x24 pin), display wall relief,
foam 16/10, PLA fits.
Rev 2.3 - 1 spring, full-length knuckles, 10 mm barrel, GP 12.9, 2.0 mm lids with built-in washers and
sunk screw heads, belly screws, interlocking bar stops (shell taper deferred: fillets fail).
Rev 2.2 - uvt-main raised 1.0 mm (UG1 pocket), 9.4 mm window, NINA-B406 at the tail, new fixed-part layout.
Rev 2 - 4 springs, 20 mm pad opening, V tails (closed halves at -4.5 deg), recessed lids on a ledge.
Based on rev 1 (v3) - full enclosure + board integration for the UV tester, Adafruit 3898 battery.
Same hinge as v2.1 (knuckles, Lee LTML100J07S springs, now ONE 4 x 30 mm pin).
Upper half: main board (photodiode + AS7331 + measure switch 1 on the bottom side at the tip, display stacked on top).
Lower half: 3898 battery + LED breakout (4 LEDs, monitor PD, measure switch 2).
Each pad: printed piston (slides 0.6 mm in a skirt on the lid) with a nub that presses a B3U switch, a gimbal
carrier on a dome that snaps through the piston, then the foam ring. All units mm. X length, Y width, Z up.
"""
import math
import numpy as np
import cadquery as cq
import models2 as M2   # patches clean=False on cut/union
from models2 import _box, _f, _cyl_z, _cyl_y, _coil, STEEL
from models4 import outline, slab, X0, X1, TIP, WALL, LID, FIT, CUP_H, CAR_H, FOAM_H, PARK, G, PIN_D, PIN_PRESS, \
    PIN_FREE, SPR_OD, SPR_WIRE, SPR_BODY, LEG_L, OPEN_MAX, KR, COL
LID = 2.4                                   # rev 2.3: 1.6 -> 2.4 (3.4x stiffer, screw heads sink 2.0 with a 0.4 floor)
KR = 5.0                                    # rev 2.3: knuckle barrel 12 -> 10 mm
PIN_FREE = 4.17                             # rev 2.4 PLA: 4.15 worked in PETG, +0.02 for PLA
PIN_PRESS = 3.97                            # rev 2.4 PLA: 3.95 -> 3.97 + lead-in chamfer (PLA cracks)
FOAM_OD, FOAM_ID = 16.0, 10.0               # rev 2.4: metric hollow punches
DISP_ENV = (32.2, 28.2)                     # rev 2.4: envelope over the 4383 (and 3533) PCB incl. tolerance
DISP_CLR = 0.6                              # rev 2.4: clearance per side to the shell wall
STOP_SGN = 1.0
CB_D, CB_H = 4.0, 2.0                       # counterbore for M2 pan/cap heads 3.6 x 1.8
INS_D, INS_H = 3.2, 5.5                     # M2 heat insert hole (lets M2x6 screws run full depth)

W = 32.0
BAT = dict(L=35.6, W=15.2, H=7.6)          # Adafruit 3898
# Adafruit 4383 (from Adafruit_CAD_Parts STEP): PCB 31.75 x 27.81 x 1.57, panel 31.66 x 17.55 x 1.52 at y 4.93..22.48,
# 11-pin header row at y 2.41 (x 3.17 + n*2.54), 2.5 mm holes at (2.54, 25.27) and (29.21, 25.27).
D4383 = dict(L=31.75, W=27.81, T=1.57, glass_t=1.52, gy0=4.93, gy1=22.48, hdr_y=2.41, hdr_x0=3.17,
             holes=[(2.54, 25.27), (29.21, 25.27)], aa=(24.91, 14.86))
HDR = 2.54                                  # header plastic between main board and 4383
PCB = 0.8
GAP_B = 0.6                                 # uvt-lever top to lower lid inner face
GAP_BU = 1.6                                # uvt-main bottom to upper lid inner face (raised 1.0 for the UG1 glass)
DXC = 12.0                                  # display centre x
C = (48.0, 0.0)                             # optical axis (pads), 2 mm behind TIP so the skirt fits the recessed lid
LEV = C[0]                                  # hinge-to-pad lever
SK_OD, SK_ID, LIP_ID = 18.6, 17.2, 16.66    # skirt (PLA: lip 0.07/side, was 0.1)
PIST_OD, PAD_OD = 16.8, 15.6                # piston, carrier and foam
PIST_T, PIST_GAP = 0.8, 0.6                 # piston thickness, travel gap at rest (CUP_H = 1.4 = 0.8 + 0.6)
SW_Y = 7.0                                  # B3U offset from the optical axis
BOSS = [(-25.0, 11.0), (-25.0, -11.0), (39.0, 8.5), (39.0, -8.5)]          # lower half
BOSS_UP = [(-15.5, 11.0), (-15.5, -11.0), (39.0, 8.5), (39.0, -8.5)]      # upper half (rear pair moved out of the antenna zone)
APER = 9.4                                  # optical aperture (carrier bore)
PD_X = -2.2                                 # D301 centre, relative to the optical axis
AS_X = 3.0                                  # U304 centre, relative to the optical axis
MB_TAIL = -32.0                             # straight tail edge of uvt-main (NINA antenna end flush)
BOSS_LO_EXTRA = [(-7.0, 11.8), (-7.0, -11.8)]
BOSS_LO_BELLY = [(20.0, 10.5), (20.0, -10.5)]      # rev 2.3: through uvt-lever, new holes
GP = 12.9                                  # lid gap at the hinge in the build frame
TIP_GAP_CLOSED = 10.1                       # lid gap at the pads when closed (pad centres 0.9 apart)
OPEN_PAD = 20.0                             # pad gap at full opening
PHI0 = math.atan((TIP_GAP_CLOSED - GP) / 48.0)
PHIMAX = math.atan((OPEN_PAD + 9.2 - GP) / 48.0)
LEG = 5.2
BINSET = 2.9                                # board edge inset from the outline (wall 1.6 + ledge 1.0 + 0.3)

def _ss(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def z_top_drop(x):
    """rev 2.3 taper: how far the upper shell top drops below zU1 (tail 2.0 over 16 mm, nose 1.5 over 16 mm)"""
    return 2.0 * _ss((-20.0 - x) / 16.0) + 1.5 * _ss((x - 44.0) / 16.0)


def z_bot_rise(x):
    """rev 2.3 taper: how far the lower shell bottom rises above 0 at the nose (2.0 over 20 mm)"""
    return 2.0 * _ss((x - 40.0) / 20.0)


def prism_below(f, z_ref, sgn, zfar):
    """XZ region on one side of z = z_ref - sgn*f(x), extruded across y. sgn +1: keep below a top surface."""
    xs = np.linspace(-40, 64, 53)
    pts = [(float(x), float(z_ref - sgn * f(x))) for x in xs]
    w = cq.Workplane("XZ").moveTo(-40, zfar).lineTo(*pts[0]).spline(pts[1:], includeCurrent=True).lineTo(64, zfar).close()
    return w.extrude(25, both=True)


def rbox(x0, x1, y0, y1, z0, z1, r=0.0):
    b = _box(x0, x1, y0, y1, z0, z1)
    return _f(b, "|Z", r) if r > 0 else b

def build(preload=8.6):
    HL = WALL + BAT["H"] + 0.6 + LID
    HU = LID + GAP_BU + PCB + HDR + D4383["T"] + D4383["glass_t"] + WALL
    zL1 = HL
    zU0 = zL1 + GP
    zU1 = zU0 + HU
    hz = zL1 + GP / 2
    mb0 = zU0 + LID + GAP_BU         # main board bottom
    mb1 = mb0 + PCB                  # main board top
    bb1 = zL1 - LID - GAP_B          # breakout top
    bb0 = bb1 - PCB
    Z = dict(zL1=zL1, zU0=zU0, zU1=zU1, hz=hz, mb0=mb0, mb1=mb1, bb0=bb0, bb1=bb1, HL=HL, HU=HU)
    parts, keep = [], {}

    # ------------------------------------------------------------------ shells
    # shells wrap the lids: lids sit recessed in the wall opening on a 1.0 mm ledge -> closed box when screwed
    lo_body = _f(_f(slab(W, 0, zL1), "<Z", 3.2), ">Z", 0.6).cut(slab(W, WALL, zL1 + 1, WALL))
    lo_body = lo_body.union(slab(W, zL1 - LID - GAP_B, zL1 - LID, WALL - 0.01).cut(slab(W, zL1 - LID - GAP_B - 1, zL1, WALL + 1.0)))
    lo_lid = _f(slab(W, zL1 - LID, zL1, WALL + 0.15), ">Z", 0.5)
    up_body = _f(_f(slab(W, zU0, zU1), ">Z", 3.4), "<Z", 0.6).cut(slab(W, zU0 - 1, zU1 - WALL, WALL))
    up_body = up_body.union(slab(W, zU0 + LID, zU0 + LID + GAP_BU, WALL - 0.01).cut(slab(W, zU0, zU0 + LID + GAP_BU + 1, WALL + 1.0)))
    up_lid = _f(slab(W, zU0, zU0 + LID, WALL + 0.15), "<Z", 0.5)

    # display window over the active area (+1 mm each side for AA position tolerance) + 0.8 mm cover recess
    d0x, d0y = DXC - D4383["L"] / 2, -D4383["W"] / 2           # 4383 PCB origin in device coords
    gyc = d0y + (D4383["gy0"] + D4383["gy1"]) / 2               # panel centre y
    # rev 2.4: wall relief around the display PCB (build feedback: 0.16 mm per side was an interference fit).
    # Envelope 32.2 x 28.2 + 0.6 per side; only the shell walls are touched (cavity is empty there, top wall kept).
    ex, ey = DISP_ENV[0] / 2 + DISP_CLR, DISP_ENV[1] / 2 + DISP_CLR
    up_body = up_body.cut(rbox(DXC - ex, DXC + ex, -ey, ey, mb1 + 0.5, zU1 - WALL, 1.0))
    aw, ah = D4383["aa"][0] + 2.0, D4383["aa"][1] + 0.8
    up_body = up_body.cut(rbox(DXC - aw / 2 - 2.0, DXC + aw / 2 + 2.0, gyc - ah / 2 - 2.0, gyc + ah / 2 + 2.0, zU1 - 0.8, zU1 + 3, 2.0))
    up_body = up_body.cut(rbox(DXC - aw / 2, DXC + aw / 2, gyc - ah / 2, gyc + ah / 2, zU1 - 3, zU1, 0.8))
    cover = rbox(DXC - aw / 2 - 1.85, DXC + aw / 2 + 1.85, gyc - ah / 2 - 1.85, gyc + ah / 2 + 1.85, zU1 - 0.8, zU1 - 0.02, 1.85)
    # display posts: locate the 4383 far edge, press it down onto printed spacers
    dposts = []
    for (hx, hy) in D4383["holes"]:
        px, py = d0x + hx, d0y + hy
        dtop = mb1 + HDR + D4383["T"]
        up_body = up_body.union(_cyl_z(px, py, dtop, zU1 - WALL - dtop + 0.2, 5.5))
        nut = cq.Workplane("XY").polygon(6, 4.1 / math.cos(math.pi / 6)).extrude(1.7).rotate((0, 0, 0), (0, 0, 1), 30).translate((px, py, dtop - 0.01))
        up_body = up_body.cut(_box(px - 4, -3.9, py - 4, py + 4, dtop - 0.1, zU1 - WALL + 0.1)) if px < 0 else up_body  # clear J102
        up_body = up_body.cut(nut).cut(_cyl_z(px, py, dtop, 2.1, 2.3))          # M2 hex nut (flats toward +-y) + screw tip room
        dposts.append((px, py))

    # ------------------------------------------------------------------ main board parts (positions = layout)
    MB = {}
    MB["U201 u-blox NINA-B406 (antenna end at the tail edge)"] = (_box(MB_TAIL, MB_TAIL + 15.0, -5.0, 5.0, mb1, mb1 + 2.2), "top")
    MB["J101 USB-C GCT USB4105-GF-A (top mount, opening -y)"] = (rbox(-12.9, -3.96, -13.95, -6.6, mb1, mb1 + 3.31, 0.8), "top")
    MB["J102 JST S2B-PH-K-S (opening -y)"] = (_box(-9.85, -3.95, 4.6, 12.6, mb1, mb1 + 4.8), "top")
    MB["SW602 E-Switch TL3342"] = (_box(-16.6, -11.4, -2.6, 2.6, mb1, mb1 + 1.5), "top")
    MB["BZ601 Same Sky CMT-5023S-SMT"] = (_box(30.3, 35.3, 1.4, 6.4, mb1, mb1 + 2.0), "top")
    MB["SW201 Alps SKRPABE010 reset (pinhole)"] = (_box(28.4, 32.6, -9.6, -6.4, mb1, mb1 + 2.5), "top")
    MB["D603 status LED 0603"] = (_box(28.4, 30.0, -2.9, -2.1, mb1, mb1 + 0.6), "top")
    MB["D104 Lite-On LTST-C195KGKFKT charge LED"] = (_box(28.4, 30.0, 0.45, 1.95, mb1, mb1 + 0.6), "top")
    MB["J902 JST SH 4-pin Qwiic (opening +y, bench only)"] = (_box(30.0, 36.0, 7.5, 11.75, mb1, mb1 + 2.95), "top")
    MB["J201 TC2030-IDC-NL (keep-out, lab only)"] = (_box(32.5, 41.0, -5.6, -0.6, mb1, mb1 + 0.1), "top")
    MB["SH301 shield zone (h<=3.0)"] = (_box(41.6, 53.0, -6.0, 6.0, mb1, mb1 + 3.0), "top")
    MB["J701 4383 header 1x11"] = (_box(d0x + D4383["hdr_x0"] - 1.27, d0x + D4383["hdr_x0"] + 10 * 2.54 + 1.27,
                                        d0y + D4383["hdr_y"] - 1.27, d0y + D4383["hdr_y"] + 1.27, mb1, mb1 + HDR), "top")
    MB["D301 Hamamatsu S1227-33BR"] = (_box(C[0] + PD_X - 3.0, C[0] + PD_X + 3.0, -3.8, 3.8, mb0 - 2.0, mb0), "bot")
    MB["U304 ams AS7331"] = (_box(C[0] + AS_X - 1.3, C[0] + AS_X + 1.3, -1.83, 1.83, mb0 - 1.09, mb0), "bot")
    MB["VLT detector option zone (h<=1.5)"] = (_box(C[0] + 1.9, C[0] + 4.3, 2.1, 4.1, mb0 - 1.5, mb0), "bot")
    MB["J401 JST SM10B-SURS-TF (bottom, opening +x)"] = (_box(-13.9, -10.0, -5.1, 5.1, mb0 - 1.75, mb0), "bot")
    MB["SW601 Omron B3U-1000P"] = (_box(C[0] - 1.5, C[0] + 1.5, SW_Y - 1.25, SW_Y + 1.25, mb0 - 1.6, mb0), "bot")
    BB = {}
    BB["J501 JST SM10B-SURS-TF"] = (_box(6.0, 9.9, -5.1, 5.1, bb1, bb1 + 1.75), "top")
    # LEDs in a triangle on a 2.5 mm radius around the optical axis
    for name, (dx, dy), (sz, h) in (("D501 LITE-ON LTPL-C034UVH365", (0.0, 2.5), (3.5, 2.13)),
                                    ("D502 Vishay VLMU35A10-395-130", (-2.165, -1.25), (3.45, 2.1)),
                                    ("D503 Lumileds 3030 white", (2.165, -1.25), (3.0, 0.65))):
        cx, cy = C[0] + dx, C[1] + dy
        BB[name] = (_box(cx - sz / 2, cx + sz / 2, cy - sz / 2, cy + sz / 2, bb1, bb1 + h), "top")
    BB["D505 Vishay VEMD5080X01 monitor"] = (_box(C[0] - 9.0, C[0] - 5.0, -2.5, 2.5, bb1, bb1 + 0.9), "top")
    BB["SW501 Omron B3U-1000P"] = (_box(C[0] - 1.5, C[0] + 1.5, SW_Y - 1.25, SW_Y + 1.25, bb1, bb1 + 1.6), "top")

    # ------------------------------------------------------------------ boards
    mb = slab(W, mb0, mb1, BINSET).intersect(_box(MB_TAIL, 56.5, -40, 40, mb0 - 1, mb1 + 1))
    mb = mb.union(slab(W, mb0, mb1, WALL + 0.2).intersect(_box(-13.4, -3.9, -13.95, -10.0, mb0, mb1)))   # USB-C tab over the ledge, edge flush with the receptacle face
    mb = mb.cut(rbox(-9.0, 2.0, -2.2, 2.2, mb0 - 1, mb1 + 1, 1.0))                 # cable slot
    for (bx, by) in BOSS_UP:
        mb = mb.cut(_cyl_z(bx, by, mb0 - 1, 4, 2.4))
    for (px, py) in dposts:
        mb = mb.cut(_cyl_z(px, py, mb0 - 1, 4, 2.5))
    mb = mb.cut(_cyl_z(C[0] + PD_X, -2.25, mb0 - 1, 4, 0.8)).cut(_cyl_z(C[0] + PD_X, 2.25, mb0 - 1, 4, 0.8))   # D301 leads 4.5 apart along the 7.6 side
    bbrd = slab(W, bb0, bb1, BINSET).intersect(_box(5.0, 56.5, -40, 40, bb0 - 1, bb1 + 1))
    for (bx, by) in BOSS[2:] + BOSS_LO_BELLY:
        bbrd = bbrd.cut(_cyl_z(bx, by, bb0 - 1, 4, 2.4))
    keep["mainboard"] = mb
    keep["breakout"] = bbrd

    # openings in the upper shell
    up_body = up_body.cut(cq.Workplane("XZ").slot2D(12.2, 6.4).extrude(6).translate((-8.43, -13.98, mb1 + 1.65)))   # through-opening sized for the plug overmold     # USB-C, -y side wall
    BX = -14.0
    up_body = up_body.cut(_cyl_z(BX, 0, zU1 - WALL - 0.5, 3, 6.4))                                                # button
    button = _cyl_z(BX, 0, zU1 - WALL - 0.6, 0.6, 7.6).union(_f(_cyl_z(BX, 0, zU1 - WALL, WALL - 0.15, 5.8), ">Z", 0.5)) \
        .union(_cyl_z(BX, 0, mb1 + 1.5 + 0.1, zU1 - WALL - 0.6 - (mb1 + 1.6), 3.0))
    for (gx, gy) in ((29.2, -2.5), (29.2, 1.2)):                                                                   # D603 / D104 glow spots
        up_body = up_body.cut(_cyl_z(gx, gy, zU1 - WALL - 0.5, WALL + 0.5 - 0.45, 2.2))
    up_body = up_body.cut(_cyl_z(32.8, 3.9, zU1 - WALL - 0.5, WALL + 1.5, 1.5))                                    # buzzer sound hole
    up_body = up_body.cut(_cyl_z(30.5, -8.0, zU1 - WALL - 0.5, WALL + 1.5, 1.0))                                   # reset pinhole
    for i in range(5):
        xr = -33.5 + i * 2.6
        up_body = up_body.cut(_box(xr, xr + 1.1, -20, 20, zU1 - 0.55, zU1 + 1))
        lo_body = lo_body.cut(_box(xr, xr + 1.1, -20, 20, -1, 0.55))

    # ------------------------------------------------------------------ hinge (unchanged geometry, one 4 x 30 pin)
    # rev 2.3: one spring at +y beside the central cable gap; knuckles fill the rest of the pin (0.15 axial gaps)
    # rev 2.4: 24 mm bore inside the lid outline. Two 4x12 pins (meeting at y = 0 in the cable gap) or one 4x24.
    yk = dict(lo=[(8.85, 12.2), (-12.2, -8.85)], up=[(5.85, 8.7), (-8.7, -2.55)],
              spr=[(2.7, 5.7)])
    def knuckle(y0, y1, za, zb, hole):
        k = _cyl_y(0, hz, y0, y1, 2 * KR).union(_box(-KR * 0.9, KR * 0.9, y0, y1, za, zb))
        k = k.cut(_cyl_y(0, hz, y0 - 1, y1 + 1, hole))
        if hole < 4.0:   # press fit: 0.4 x 45 deg lead-in at the outer end
            yo = y1 if y0 > 0 else y0
            sgn = 1 if y0 > 0 else -1
            cone = cq.Solid.makeCone(hole / 2, hole / 2 + 0.45, 0.45, cq.Vector(0, yo - sgn * 0.45, hz), cq.Vector(0, sgn, 0))
            k = k.cut(cq.Workplane(obj=cone))
        return k
    for (y0, y1) in yk["lo"]:
        lo_lid = lo_lid.union(knuckle(y0, y1, zL1 - LID, hz, PIN_PRESS))      # both ends grip (2 x 12 mm pins)
    for (y0, y1) in yk["up"]:
        up_lid = up_lid.union(knuckle(y0, y1, hz, zU0 + LID, PIN_FREE))
    pin = _f(_cyl_y(0, hz, -12.0, 0.0, PIN_D), ">Y or <Y", 0.3).union(_f(_cyl_y(0, hz, 0.0, 12.0, PIN_D), ">Y or <Y", 0.3))   # 2 x 4x12
    springs, legs, grooves = [], [], []
    rm = (SPR_OD - SPR_WIRE) / 2
    a = math.radians((90 - preload - abs(math.degrees(PHI0))) / 2)
    for (y0, y1) in yk["spr"]:
        yc0 = (y0 + y1) / 2 - SPR_BODY / 2
        springs.append(_coil((0, 0, 0), "y", rm, SPR_WIRE, SPR_BODY - SPR_WIRE, 2.25).translate((0, yc0 + SPR_WIRE / 2, hz)))
        for up, yl in ((True, yc0 + SPR_BODY - SPR_WIRE / 2), (False, yc0 + SPR_WIRE / 2)):
            sz = 1 if up else -1
            p0 = cq.Vector(rm * math.sin(a), yl, hz + sz * rm * math.cos(a))
            d = cq.Vector(-math.cos(a), 0, sz * math.sin(a))
            leg = cq.Workplane(obj=cq.Solid.makeCylinder(SPR_WIRE / 2, LEG, p0, d)).union(
                cq.Workplane(obj=cq.Solid.makeSphere(SPR_WIRE / 2, p0 + d * LEG, angleDegrees1=-90, angleDegrees2=90)))
            legs.append(("up" if up else "lo", leg))
            g = cq.Workplane(obj=cq.Solid.makeCylinder(SPR_WIRE / 2 + 0.25, LEG + 0.6, p0 - d * 0.3, d))
            if up:
                up_lid = up_lid.cut(g)
            else:
                lo_lid = lo_lid.cut(g)
    for (y0, y1) in yk["lo"]:
        ya, yb = (y0 - 0.3, 30.0) if y0 > 0 else (-30.0, y1 + 0.3)
        up_lid = up_lid.cut(_cyl_y(0, hz, ya, yb, 2 * KR + 0.6))
    for (y0, y1) in yk["up"]:
        lo_lid = lo_lid.cut(_cyl_y(0, hz, y0 - 0.3, y1 + 0.3, 2 * KR + 0.6))
    lo_lid = lo_lid.cut(_cyl_y(0, hz, 2.55, 5.85, SPR_OD + 1.0))      # spring cavity
    up_lid = up_lid.cut(_cyl_y(0, hz, 2.55, 5.85, SPR_OD + 1.0))
    # rev 2.3 stops: full-width bars with a V ridge (lower) / V groove (upper) running along x -> centre the
    # halves sideways and stop roll. Park bar meets when closed (PHI0), tail bar at full opening (PHIMAX).
    # Flats keep 0.15 mm each side of the contact so only the V flanks touch.
    def stop_bar(x0, x1, phi):
        xm = x1 if phi < 0 else x0
        g = GP + xm * math.tan(phi)                       # lid gap at the contact edge in that pose
        mid = zL1 + g / 2
        lo = _box(x0, x1, -10.0, 10.0, zL1 - 0.2, mid - 0.15)
        ridge = cq.Workplane("YZ").polyline([(-1.1, mid - 0.15), (1.1, mid - 0.15), (0.0, mid + 0.95)]).close().extrude(x1 - x0).translate((x0, 0, 0))
        lo = _f(lo, ">Z", 0.4).union(ridge)
        up = _box(x0, x1, -10.0, 10.0, mid + 0.15, zL1 + g + 3.0)
        up = _f(up, "<Z", 0.4)
        # groove = the ridge, carried into the upper lid frame (rotate by -phi about the hinge axis), +0.05 clearance
        grv = cq.Workplane("YZ").polyline([(-1.2, mid - 0.2), (1.2, mid - 0.2), (0.0, mid + 1.05)]).close().extrude(x1 - x0 + 2).translate((x0 - 1, 0, 0))
        up = up.cut(grv)
        up = up.translate((0, 0, -hz)).rotate((0, 0, 0), (0, 1, 0), STOP_SGN * math.degrees(phi)).translate((0, 0, hz))
        return lo, up
    for (x0, x1, phi) in ((31.5, 34.5, PHI0), (-31.0, -28.0, PHIMAX)):
        lo_b, up_b = stop_bar(x0, x1, phi)
        up_b = up_b.intersect(_box(x0 - 3, x1 + 3, -12, 12, zU0 - 8, zU0 + 0.2))
        if x0 < 0:   # tail bar: slot for the spring legs that lie along the lid faces
            lo_b = lo_b.cut(_box(x0 - 4, x1 + 4, 2.3, 6.1, zL1 + 0.01, zL1 + 10))
            up_b = up_b.cut(_box(x0 - 4, x1 + 4, 2.3, 6.1, zU0 - 10, zU0 - 0.01))
        lo_lid = lo_lid.union(lo_b)
        up_lid = up_lid.union(up_b)

    # rev 2.4: knuckles end inside the lid outline -> no notches in the shell walls

    # cable channel through both lids (fits a SUR 10 plug, 11 x 4.4) + routing in the lower lid underside
    ch = rbox(-9.0, 2.0, -2.2, 2.2, zL1 - LID - 1, zU0 + LID + 1, 1.0)
    lo_lid = lo_lid.cut(ch); up_lid = up_lid.cut(ch)
    lo_lid = lo_lid.cut(rbox(-9.0, 3.0, -2.8, 2.8, zL1 - LID - 0.1, zL1 - LID + 1.0, 0.8))           # ribbon groove over battery
    lo_lid = lo_lid.cut(rbox(2.5, 10.4, -5.6, 5.6, zL1 - LID - 0.1, zL1 - LID + 1.3, 0.8))          # J501 + plug pocket

    # ------------------------------------------------------------------ pads: skirt (lid), piston, carrier, foam
    def pad(face_z, sgn, lid):
        """sgn = +1 lower jaw (pad grows up from zL1), -1 upper jaw (pad grows down from zU0). d = distance from the lid face."""
        def band(d0, d1):
            za, zb = face_z + sgn * d0, face_z + sgn * d1
            return min(za, zb), abs(zb - za)
        def ring(d0, d1, od, idd):
            z0, h = band(d0, d1)
            r = _cyl_z(C[0], 0, z0, h, od)
            return r.cut(_cyl_z(C[0], 0, z0 - 1, h + 2, idd)) if idd > 0 else r
        # skirt with a 0.3 mm inward snap lip at its end, 4 relief slots (part of the lid)
        skirt = ring(0, CUP_H + 0.25, SK_OD, SK_ID).union(ring(CUP_H, CUP_H + 0.25, SK_ID + 0.01, LIP_ID))
        z0, h = band(0, CUP_H + 0.25)
        for ang in (45, 135, 225, 315):
            skirt = skirt.cut(_box(LIP_ID / 2 - 0.2, SK_OD / 2 + 0.2, -0.6, 0.6, z0 - 0.1, z0 + h + 0.1).rotate((0, 0, 0), (0, 0, 1), ang).translate((C[0], 0, 0)))
        lid = lid.union(skirt)
        # piston: 0.8 thick, 0.6 travel to the lid face; counterbore for the carrier snap lip on its lid side; nub to the B3U
        pist = ring(PIST_GAP, PIST_GAP + PIST_T, PIST_OD, APER + 2.4).cut(ring(PIST_GAP - 0.01, PIST_GAP + 0.4, APER + 3.6, 0))
        zn, hn = band(-(LID + (GAP_BU if sgn < 0 else GAP_B) - 1.6) + 0.1, PIST_GAP + 0.01)
        pist = pist.union(_f(_cyl_z(C[0], SW_Y, zn, hn, 1.6), ("<Z" if sgn > 0 else ">Z"), 0.3))
        # carrier: spherical face toward the piston (R 28, rocks about 8 deg), stem with 4 slots and a snap lip
        zc, hc = band(CUP_H, CUP_H + CAR_H)
        sph_c = face_z + sgn * (CUP_H + math.sqrt(28.0 ** 2 - 6.6 ** 2))
        car = _cyl_z(C[0], 0, zc, hc, PAD_OD).intersect(cq.Workplane("XY").sphere(28.0).translate((C[0], 0, sph_c)))
        car = car.union(ring(PIST_GAP, CUP_H + CAR_H * 0.6, APER + 1.8, 0)).union(ring(PIST_GAP, PIST_GAP + 0.35, APER + 2.8, 0))   # PLA: snap lip 0.2/side (was 0.3)
        car = car.cut(ring(-1, CUP_H + CAR_H + 1, 7.6 * 2 / 2, 0).cut(ring(-2, -1.5, 1, 0)) if False else _cyl_z(C[0], 0, min(zc, face_z) - 3, CUP_H + CAR_H + 6, APER))
        zs, hs = band(PIST_GAP - 0.1, CUP_H + 0.3)
        for ang in (0, 90, 180, 270):
            car = car.cut(_box(-0.4, 0.4, APER / 2 - 0.2, APER / 2 + 1.1, zs, zs + hs).rotate((0, 0, 0), (0, 0, 1), ang).translate((C[0], 0, 0)))
        foam = ring(CUP_H + CAR_H, CUP_H + CAR_H + FOAM_H, FOAM_OD, FOAM_ID)
        return lid, pist, car, foam

    up_lid, pist_up, car_up, foam_up = pad(zU0, -1, up_lid)
    lo_lid, pist_lo, car_lo, foam_lo = pad(zL1, +1, lo_lid)
    # lid openings: detectors / LEDs + monitor PD, switch pocket + nub hole
    # upper lid: D301 package pocket (0.6 from the inner face), optional UG1 8 x 8 x 1 glass pocket under D301
    # (seat 0.25 above the jaw face), through-window = the 9.4 aperture, nub hole
    up_lid = up_lid.cut(rbox(C[0] + PD_X - 3.4, C[0] + AS_X + 1.6, -4.2, 4.2, zU0 + LID - 0.6, zU0 + LID + 1, 0.6))
    up_lid = up_lid.cut(rbox(C[0] + PD_X - 4.15, C[0] + PD_X + 4.15, -4.15, 4.15, zU0 + 0.25, zU0 + LID + 1, 0.4))
    up_lid = up_lid.cut(_cyl_z(C[0], 0, zU0 - 1, LID + 2, APER))
    up_lid = up_lid.cut(_cyl_z(C[0], SW_Y, zU0 - 1, LID + 2, 2.2))
    up_lid = up_lid.cut(rbox(-14.2, -6.0, -5.6, 5.6, zU0 + LID - 0.3, zU0 + LID + 1, 0.6))     # J401 + plug under uvt-main
    lo_lid = lo_lid.cut(rbox(C[0] - 9.3, C[0] + 4.1, -4.6, 4.6, zL1 - LID - 1, zL1 + 1, 0.8))
    lo_lid = lo_lid.cut(_cyl_z(C[0], 0, zL1 - LID - 1, LID + 2, APER))
    lo_lid = lo_lid.cut(_box(C[0] - 1.8, C[0] + 1.8, SW_Y - 1.55, SW_Y + 1.55, zL1 - LID - 0.1, zL1 - LID + 1.05))
    lo_lid = lo_lid.cut(_cyl_z(C[0], SW_Y, zL1 - LID - 1, LID + 2, 2.2))

    # ------------------------------------------------------------------ bosses, screws, board standoffs
    washers = []          # loose printed washers (the lids print inner face down, so no bosses on them)
    def cbore(lid, bx, by, face, sgn):
        """through hole + counterbore from the jaw face (sgn +1: face is the top of a lower lid)"""
        lid = lid.cut(_cyl_z(bx, by, face - 8 if sgn > 0 else face - 1, 9, 2.3))
        return lid.cut(_cyl_z(bx, by, face - CB_H if sgn > 0 else face - 0.5, CB_H + 0.5, CB_D))
    for (bx, by) in BOSS_UP:
        up_body = up_body.union(_cyl_z(bx, by, mb1, zU1 - WALL - mb1 + 0.2, 5.0)).cut(_cyl_z(bx, by, mb1 - 0.1, INS_H, INS_D))
        washers.append((_cyl_z(bx, by, zU0 + LID, GAP_BU, 4.6).cut(_cyl_z(bx, by, zU0, 6, 2.5)), "upper"))
        up_lid = cbore(up_lid, bx, by, zU0, -1)
    for (px, py) in dposts:                                # belly screws: M2x8 through the 4383 holes into the hex nut
        washers.append((_cyl_z(px, py, zU0 + LID, GAP_BU, 4.4).cut(_cyl_z(px, py, zU0, 6, 2.5))
                        .intersect(slab(W, zU0, zU0 + 10, WALL + 1.05)), "upper"))      # D-shaped where it meets the ledge
        up_lid = cbore(up_lid, px, py, zU0, -1)
    for i, (bx, by) in enumerate(BOSS + BOSS_LO_BELLY):
        thru = i >= 2                                      # front + belly: through uvt-lever, 0.6 washer
        top = bb0 if thru else zL1 - LID
        lo_body = lo_body.union(_cyl_z(bx, by, WALL - 0.2, top - WALL + 0.2, 5.0)).cut(_cyl_z(bx, by, top - INS_H, INS_H + 0.1, INS_D))
        if thru:
            washers.append((_cyl_z(bx, by, bb1, GAP_B, 4.6).cut(_cyl_z(bx, by, bb0, 4, 2.5)), "body"))
        lo_lid = cbore(lo_lid, bx, by, zL1, +1)
    for (bx, by) in BOSS_LO_EXTRA:
        top = zL1 - LID
        lo_body = lo_body.union(_cyl_z(bx, by, WALL - 0.2, top - WALL + 0.2, 5.0)).cut(_cyl_z(bx, by, top - INS_H, INS_H + 0.1, INS_D))
        lo_lid = cbore(lo_lid, bx, by, zL1, +1)
    # lid bosses stop at the shell ledge
    up_lid = up_lid.cut(slab(W, zU0 + LID + 0.001, zU0 + LID + GAP_BU + 1, 0).cut(slab(W, zU0, zU0 + 10, WALL + 1.05)))
    lo_lid = lo_lid.cut(slab(W, zL1 - LID - 3, zL1 - LID - 0.001, 0).cut(slab(W, zL1 - 10, zL1, WALL + 1.05)))
    # battery cradle rails
    bx0 = -32.3
    for yy in (BAT["W"] / 2 + 0.3, -BAT["W"] / 2 - 0.3 - 1.0):
        lo_body = lo_body.union(_box(bx0 + 4, bx0 + BAT["L"] - 4, yy, yy + 1.0, WALL - 0.2, WALL + 3.0))

    # preload tag
    try:
        lo_lid = lo_lid.cut(cq.Workplane("XY", origin=(-17, 0, zL1 - LID + 0.4)).transformed(rotate=(180, 0, 0)).text("R23", 5, 0.5, combine=False))
        up_lid = up_lid.cut(cq.Workplane("XY", origin=(-17, 0, zU0 + LID - 0.4)).text("R23", 5, 0.5, combine=False))
    except Exception as e:
        print("engrave failed", e)

    # display spacers (printed tubes between main board and 4383 at the post positions)
    spacers = [_cyl_z(px, py, mb1, HDR, 4.0).cut(_cyl_z(px, py, mb1 - 1, HDR + 2, 2.5)) for (px, py) in dposts]

    # ------------------------------------------------------------------ assemble part list
    # (name, shape, rgba, group, finish)
    parts += [("lower_body", lo_body, COL["lower"], "body", "plastic"), ("lower_lid", lo_lid, COL["lower"], "body", "plastic"),
              ("upper_body", up_body, COL["upper"], "upper", "plastic"), ("upper_lid", up_lid, COL["upper"], "upper", "plastic"),
              ("button", button, (0.20, 0.20, 0.22, 1), "upper", "plastic"),
              ("cover", cover, (0.75, 0.85, 0.95, 0.35), "upper", "glass"),
              ("piston_up", pist_up, (0.15, 0.15, 0.16, 1), "upper", "plastic"), ("carrier_up", car_up, (0.15, 0.15, 0.16, 1), "upper", "plastic"),
              ("foam_up", foam_up, (0.12, 0.12, 0.12, 1), "upper", "foam"),
              ("piston_lo", pist_lo, (0.15, 0.15, 0.16, 1), "body", "plastic"), ("carrier_lo", car_lo, (0.15, 0.15, 0.16, 1), "body", "plastic"),
              ("foam_lo", foam_lo, (0.12, 0.12, 0.12, 1), "body", "foam"),
              ("pin", pin, STEEL, "body", "metal")]
    parts += [(f"spring{i}", s, STEEL, "body", "metal") for i, s in enumerate(springs)]
    parts += [(f"spring{i // 2}_leg_{w}", l, STEEL, "body" if w == "lo" else "upper", "metal") for i, (w, l) in enumerate(legs)]
    parts += [(f"washer{i}", w, (0.2, 0.2, 0.2, 1), g, "plastic") for i, (w, g) in enumerate(washers)]
    parts += [(f"disp_spacer{i}", s, (0.2, 0.2, 0.2, 1), "upper", "plastic") for i, s in enumerate(spacers)]
    ints = [("int_mainboard", mb, (0.10, 0.42, 0.24, 1), "upper", "plastic"), ("int_breakout", bbrd, (0.10, 0.42, 0.24, 1), "body", "plastic")]
    batt = _f(_box(bx0, bx0 + BAT["L"], -BAT["W"] / 2, BAT["W"] / 2, WALL + 0.2, WALL + 0.2 + BAT["H"]), "|Z", 1.5)
    ints.append(("int_battery", batt, (0.72, 0.74, 0.78, 1), "body", "metal"))
    dpcb = _box(d0x, d0x + D4383["L"], d0y, d0y + D4383["W"], mb1 + HDR, mb1 + HDR + D4383["T"])
    for (hx, hy) in D4383["holes"]:
        dpcb = dpcb.cut(_cyl_z(d0x + hx, d0y + hy, mb1, 6, 2.5))
    ints.append(("int_disp_pcb", dpcb, (0.10, 0.10, 0.11, 1), "upper", "plastic"))
    ints.append(("int_disp_glass", _box(DXC - 15.83, DXC + 15.83, d0y + D4383["gy0"], d0y + D4383["gy1"], mb1 + HDR + D4383["T"], mb1 + HDR + D4383["T"] + D4383["glass_t"]),
                 (0.05, 0.05, 0.07, 1), "upper", "glass"))
    ints.append(("int_disp_sd", _box(d0x + 0.69, d0x + 12.1, d0y + 7.44, d0y + 19.4, mb1 + HDR - 1.45, mb1 + HDR), (0.6, 0.6, 0.62, 1), "upper", "metal"))
    for n, (s, side) in MB.items():
        ints.append(("cmp_mb_" + n, s, (0.12, 0.12, 0.13, 1) if "keep" not in n and "zone" not in n else (0.9, 0.4, 0.2, 0.25), "upper", "plastic"))
    for n, (s, side) in BB.items():
        ints.append(("cmp_bb_" + n, s, (0.55, 0.35, 0.95, 1) if n.startswith("D50") else (0.12, 0.12, 0.13, 1), "body", "plastic"))
    ints.append(("int_cable", rbox(-8.0, -3.0, -1.0, 1.0, zL1 - LID + 0.4, mb1 + 0.2, 0.4), (0.85, 0.55, 0.15, 1), "body", "plastic"))
    parts += ints

    def kin(h):
        phi = math.degrees(math.atan((TIP_GAP_CLOSED + h - GP) / LEV))
        return {"body": np.eye(4), "upper": M2.Ry(phi, 0, hz)}

    meta = dict(C=C, APER=APER, BOSS_UP=BOSS_UP, BOSS_LO=BOSS + BOSS_LO_BELLY + BOSS_LO_EXTRA, display=dict(x0=DXC - D4383["aa"][0] / 2, x1=DXC + D4383["aa"][0] / 2, w=D4383["aa"][1], z=zU1 - 0.06, y=gyc,
                             res=(320, 180), group="upper", style="block"),
                shells=["lower_body", "lower_lid", "upper_body", "upper_lid", "cover"],
                name="Clip rev 2.4 PLA (3898)", Z=Z, MB=MB, BB=BB, kin=kin, keep=keep, dposts=dposts, d0=(d0x, d0y), hz=hz,
                zL1=zL1, zU0=zU0, zU1=zU1, max_open=OPEN_PAD - 0.9, preload=preload)
    return parts, meta
