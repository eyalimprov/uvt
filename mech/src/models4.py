"""Clip v2 - print-ready concept for the UV tester.
Clothespin layout: hinge near the middle (x=0), jaws forward (pads at x=TIP), squeeze tails behind.
Visible round knuckle hinge with exposed torsion springs. Gimbal pads. Split shells (body + lid) with
M2 heat-set inserts. Real parts: Adafruit 4383 1.14in TFT breakout, Adafruit 3898 (400 mAh) or 258 (1200 mAh) LiPo.
All units mm. X length, Y width, Z up.
"""
import math
import numpy as np
import cadquery as cq
import models2 as M2   # patches clean=False on cut/union
from models2 import _box, _f, _c, _cyl_z, _cyl_y, _coil, T, Ry, STEEL, FOAM

X0, X1 = -36.0, 60.0          # tail end, nose end
TIP = 50.0                    # optical axis
WALL = 1.6
LID = 1.6
FIT = 0.15                    # print clearance per side for moving fits
CUP_H, CAR_H, FOAM_H, PARK = 1.4, 1.6, 1.6, 0.5
G = 2 * (CUP_H + CAR_H + FOAM_H) + PARK     # closed gap between lids = 9.7
KR = 4.7                      # knuckle radius (fits inside the gap)

BAT = {"3898": dict(L=35.6, W=15.2, H=7.6, mah=400), "258": dict(L=62.0, W=34.0, H=5.0, mah=1200)}
DISP = dict(L=32.0, W=27.8, H=5.7, aw=25.2, ah=14.2)   # 4383 breakout, active area approx from 1.14in 240x135

COL = dict(upper=(0.96, 0.96, 0.95, 1), lower=(0.36, 0.39, 0.45, 1), accent=(0.42, 0.30, 0.86, 1),
           knuckle=(0.96, 0.96, 0.95, 1))

def outline(W, inset=0.0):
    hw = W / 2 - inset
    hn = 10.0 - inset
    x0, x1 = X0 + inset, X1 - inset
    half = [(x0 + 1.5, hw - 4.5), (x0 + 6.5, hw), (-8.0, hw), (34.0, hw), (47.0, max(hn + 1.8, hw * 0.66)),
            (x1 - 3.5, hn - 1.0)]
    pts = [(x0, 0.0)] + [(x, -y) for x, y in half] + [(x1, 0.0)] + [(x, y) for x, y in reversed(half)]
    e = cq.Edge.makeSpline([cq.Vector(x, y, 0) for x, y in pts], periodic=True)
    return cq.Wire.assembleEdges([e])

def slab(W, z0, z1, inset=0.0):
    return cq.Workplane("XY").add(outline(W, inset)).toPending().extrude(z1 - z0).translate((0, 0, z0))

def build(battery="3898"):
    b = BAT[battery]
    W = 32.0 if battery == "3898" else 38.0
    HL = WALL + b["H"] + 0.6 + LID                      # lower shell height
    HU = LID + 0.6 + 1.6 + 2.2 + DISP["H"] + WALL         # upper shell height
    zL1 = HL                                              # top of lower lid (jaw face)
    zU0 = zL1 + G                                         # bottom of upper lid (jaw face)
    zU1 = zU0 + HU
    hz = zL1 + G / 2                                      # hinge axis height
    parts = []

    # ------------------------------------------------------------------ lower shell
    lo_out = slab(W, 0, zL1 - LID)
    lo_out = _f(lo_out, "<Z", 3.2)
    lo_body = lo_out.cut(slab(W, WALL, zL1, WALL))
    lo_lid = slab(W, zL1 - LID, zL1)
    lo_lid = _f(lo_lid, ">Z", 0.8)
    # ------------------------------------------------------------------ upper shell
    up_out = slab(W, zU0 + LID, zU1)
    up_out = _f(up_out, ">Z", 3.4)
    up_body = up_out.cut(slab(W, zU0, zU1 - WALL, WALL))
    up_lid = slab(W, zU0, zU0 + LID)
    up_lid = _f(up_lid, "<Z", 0.8)

    # display window: active-area opening + recess for a 0.8 mm clear cover
    dxc = 8.0
    aw, ah = DISP["aw"], DISP["ah"]
    up_body = up_body.cut(_f(_box(dxc - aw / 2 - 2.5, dxc + aw / 2 + 2.5, -ah / 2 - 2.5, ah / 2 + 2.5, zU1 - 0.8, zU1 + 3), "|Z", 2.5))
    up_body = up_body.cut(_f(_box(dxc - aw / 2, dxc + aw / 2, -ah / 2, ah / 2, zU1 - 3, zU1), "|Z", 1.0))
    cover = _f(_box(dxc - aw / 2 - 2.3, dxc + aw / 2 + 2.3, -ah / 2 - 2.3, ah / 2 + 2.3, zU1 - 0.8, zU1 - 0.02), "|Z", 2.3)
    # user button and USB-C on the upper tail
    up_body = up_body.cut(_cyl_z(-14.0, 0, zU1 - 3, 4, 6.4))
    button = _f(_cyl_z(-14.0, 0, zU1 - 1.2, 1.5, 5.8), ">Z", 0.5)
    up_body = up_body.cut(cq.Workplane("YZ").slot2D(9.2, 3.4).extrude(6).translate((X0 - 1, 0, zU0 + LID + 0.6 + 1.6 + 1.7)))
    # grip ribs on both tails
    for i in range(6):
        xr = -33.5 + i * 2.6
        up_body = up_body.cut(_box(xr, xr + 1.1, -20, 20, zU1 - 0.55, zU1 + 1))
        lo_body = lo_body.cut(_box(xr, xr + 1.1, -20, 20, -1, 0.55))

    # ------------------------------------------------------------------ hinge: knuckles, springs, pins
    yk = dict(lo=[(11.0, 15.4), (-15.4, -11.0)], up=[(3.6, 7.4), (-7.4, -3.6)], spr=[(7.6, 10.8), (-10.8, -7.6)])
    def knuckle(y0, y1, attach_z0, attach_z1):
        k = _cyl_y(0, hz, y0, y1, 2 * KR)
        web = _box(-KR * 0.75, KR * 0.75, y0, y1, attach_z0, attach_z1)
        k = k.union(web)
        return k.cut(_cyl_y(0, hz, y0 - 1, y1 + 1, 3.0 + 2 * FIT))
    for (y0, y1) in yk["lo"]:
        lo_lid = lo_lid.union(knuckle(y0, y1, zL1 - LID, hz))
    for (y0, y1) in yk["up"]:
        up_lid = up_lid.union(knuckle(y0, y1, hz, zU0 + LID))
    # central cable channel through both lids
    for lid_name in ("lo", "up"):
        ch = _f(_box(-5.0, -1.0, -3.0, 3.0, zL1 - LID - 1, zU0 + LID + 1), "|Z", 1.0)
        if lid_name == "lo":
            lo_lid = lo_lid.cut(ch)
        else:
            up_lid = up_lid.cut(ch)
    pins = []
    for s in (1, -1):
        pins.append(_f(_cyl_y(0, hz, (3.6 if s > 0 else -15.6), (15.6 if s > 0 else -3.6), 3.0), ">Y or <Y", 0.3))
    springs = []
    for (y0, y1) in yk["spr"]:
        c = _coil((0, 0, 0), "y", 2.35, 0.9, (y1 - y0) - 0.3, 3)
        springs.append(c.translate((0, y0 + 0.15, hz)))

    # park stop rib (lower lid, just ahead of the hinge, outside the lens path)
    stop = _f(_box(9.0, 13.0, -10.0, 10.0, zL1, zU0 - 0.02), "|Y", 1.2)
    stop = stop.cut(_box(8, 14, -4, 4, zL1 - 1, zU0 + 1))      # leave the center open
    lo_lid = lo_lid.union(stop)

    # ------------------------------------------------------------------ gimbal pads
    def pad_stack(z_face, up):
        sgn = -1 if up else 1
        p = []
        # cup (part of lid) - ring with spherical seat implied
        cup = cq.Workplane("XY").circle(9.0).circle(5.6).extrude(CUP_H * sgn).translate((TIP, 0, z_face))
        p.append(("cup", cup))
        zc0 = z_face + sgn * CUP_H
        car = cq.Workplane("XY").circle(7.6).circle(2.6).extrude(CAR_H * sgn).translate((TIP, 0, zc0))
        dome = cq.Workplane("XY").sphere(7.0).intersect(_box(TIP - 8, TIP + 8, -8, 8, -40, 40).translate((0, 0, 0)))
        dome = cq.Workplane("XY").sphere(6.2).translate((TIP, 0, zc0 + sgn * (CAR_H - 6.2 + 1.2)))
        dome = dome.intersect(_box(TIP - 7, TIP + 7, -7, 7, min(zc0, zc0 - sgn * 1.2), max(zc0, zc0 - sgn * 1.2)))
        car = car.union(dome).cut(_cyl_z(TIP, 0, zc0 - 3, 6, 5.2))
        p.append(("carrier", car))
        zf0 = zc0 + sgn * CAR_H
        foam = cq.Workplane("XY").circle(7.0).circle(3.0).extrude(FOAM_H * sgn).translate((TIP, 0, zf0))
        p.append(("foam", foam))
        win = _cyl_z(TIP, 0, (zc0 + sgn * 0.3) if not up else (zc0 + sgn * 0.3) - 0.05, 0.05, 5.0)
        p.append(("win", win))
        return p, zc0
    lo_pad, lo_pc = pad_stack(zL1, False)
    up_pad, up_pc = pad_stack(zU0, True)
    lo_lid = lo_lid.union(lo_pad[0][1]).cut(_cyl_z(TIP, 0, zL1 - LID - 1, LID + 2, 5.2))
    up_lid = up_lid.union(up_pad[0][1]).cut(_cyl_z(TIP, 0, zU0 - 1, LID + 2, 5.2))
    z_meet = zL1 + CUP_H + CAR_H + FOAM_H + PARK / 2

    # ------------------------------------------------------------------ screw bosses + holes (M2 inserts)
    bosses = [(-29.0, 0.0), (-6.0, 11.0), (-6.0, -11.0), (38.0, 0.0)]
    for (bx, by) in bosses:
        lo_body = lo_body.union(_cyl_z(bx, by, WALL - 0.2, zL1 - LID - WALL + 0.2, 4.6)).cut(_cyl_z(bx, by, zL1 - LID - 4.2, 4.3, 3.2))
        lo_lid = lo_lid.cut(_cyl_z(bx, by, zL1 - LID - 0.5, LID + 1, 2.3)).cut(_cyl_z(bx, by, zL1 - 0.9, 1.0, 4.0))
        up_body = up_body.union(_cyl_z(bx, by, zU0 + LID, zU1 - WALL - zU0 - LID + 0.2, 4.6)).cut(_cyl_z(bx, by, zU0 + LID - 0.1, 4.3, 3.2))
        up_lid = up_lid.cut(_cyl_z(bx, by, zU0 - 0.5, LID + 1, 2.3)).cut(_cyl_z(bx, by, zU0 - 0.1, 1.0, 4.0))

    # ------------------------------------------------------------------ internals
    ints = []
    bx0 = -31.0 if battery == "3898" else -30.0
    batt = _f(_box(bx0, bx0 + b["L"], -b["W"] / 2, b["W"] / 2, WALL + 0.2, WALL + 0.2 + b["H"]), "|Z", 1.5)
    ints.append(("int_battery", batt, (0.72, 0.74, 0.78, 1), "body", "metal"))
    ledb = _box(TIP - 7, TIP + 7, -6.5, 6.5, zL1 - LID - 1.2 - 1.6, zL1 - LID - 1.2)
    ints.append(("int_ledboard", ledb, (0.10, 0.42, 0.24, 1), "body", "plastic"))
    ints.append(("int_led", _box(TIP - 1.5, TIP + 1.5, -1.5, 1.5, zL1 - LID - 1.2, zL1 - LID - 0.2), (0.55, 0.35, 0.95, 1), "body", "led"))
    ints.append(("int_switch", _box(TIP - 6.5, TIP - 3.0, -1.8, 1.8, zL1 - LID - 1.2, zL1 - LID - 0.1), (0.15, 0.15, 0.16, 1), "body", "plastic"))
    mb_z = zU0 + LID + 0.6
    mb = slab(W, mb_z, mb_z + 1.6, WALL + 0.8).intersect(_box(X0 + 3.5, TIP + 7.5, -40, 40, mb_z - 1, mb_z + 3))
    ints.append(("int_mainboard", mb, (0.10, 0.42, 0.24, 1), "upper", "plastic"))
    ints.append(("int_pd", _box(TIP - 1.5, TIP + 1.5, -1.5, 1.5, mb_z - 0.9, mb_z), (0.08, 0.08, 0.10, 1), "upper", "plastic"))
    ints.append(("int_mcu", _box(-22, -15, -3.5, 3.5, mb_z + 1.6, mb_z + 2.5), (0.12, 0.12, 0.13, 1), "upper", "plastic"))
    ints.append(("int_usbc", _box(X0 + 1.2, X0 + 8.5, -4.5, 4.5, mb_z + 1.6, mb_z + 4.8), STEEL, "upper", "metal"))
    dz = zU1 - WALL - DISP["H"]
    dpcb = _box(dxc - DISP["L"] / 2, dxc + DISP["L"] / 2, -DISP["W"] / 2, DISP["W"] / 2, dz, dz + 1.6)
    dglass = _box(dxc - 15.0, dxc + 15.0, -9.0, 9.0, dz + 1.6, dz + DISP["H"] - 0.4)
    ints.append(("int_disp_pcb", dpcb, (0.10, 0.10, 0.11, 1), "upper", "plastic"))
    ints.append(("int_disp_mod", dglass, (0.25, 0.25, 0.27, 1), "upper", "plastic"))
    cable = _box(-4.4, -3.8, -2.5, 2.5, WALL + 1.0, mb_z + 0.2)
    ints.append(("int_cable", cable, (0.85, 0.55, 0.15, 1), "body", "plastic"))

    parts += [("lower_body", lo_body, COL["lower"], "body", "soft"),
              ("lower_lid", lo_lid, COL["lower"], "body", "soft"),
              ("upper_body", up_body, COL["upper"], "upper", "plastic"),
              ("upper_lid", up_lid, COL["upper"], "upper", "plastic"),
              ("cover", cover, (0.02, 0.02, 0.03, 1), "upper", "glass"),
              ("button", button, COL["accent"], "upper", "plastic")]
    parts += [(f"pin{i}", p, STEEL, "body", "metal") for i, p in enumerate(pins)]
    parts += [(f"spring{i}", s, STEEL, "body", "metal") for i, s in enumerate(springs)]
    parts += [("carrier_lo", lo_pad[1][1], COL["accent"], "body", "plastic"), ("foam_lo", lo_pad[2][1], FOAM, "body", "foam"),
              ("win_lo", lo_pad[3][1], (0.35, 0.2, 0.75, 1), "body", "led"),
              ("carrier_up", up_pad[1][1], COL["accent"], "pad_up", "plastic"), ("foam_up", up_pad[2][1], FOAM, "pad_up", "foam"),
              ("win_up", up_pad[3][1], (0.05, 0.06, 0.09, 1), "pad_up", "glass")]
    parts += ints
    meta = dict(name=f"Clip v2 ({battery})", battery=battery, W=W, L=X1 - X0, xc=(X0 + X1) / 2, H=zU1, tip=TIP,
                z_meet=z_meet, hz=hz, zL1=zL1, zU0=zU0, zU1=zU1, HL=HL, HU=HU, max_open=8.0,
                display=dict(x0=dxc - aw / 2 + 0.3, x1=dxc + aw / 2 - 0.3, w=ah - 0.6, z=zU1 - 0.8 - 0.25,
                             res=(320, 180), group="upper", style="block"),
                shells=["lower_body", "lower_lid", "upper_body", "upper_lid", "cover"],
                cup_up=(TIP, up_pc))
    def kin(h):
        th = math.degrees(math.atan2(h, TIP))
        A = Ry(th, 0, hz)
        return {"body": np.eye(4), "upper": A, "pad_up": A @ Ry(-th, TIP, zU0 - CUP_H)}
    meta["kin"] = kin
    return parts, meta

CONCEPTS = {"A": lambda: build("3898"), "B": lambda: build("258")}
