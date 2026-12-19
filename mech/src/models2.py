"""Round 2: normally-closed, spring-clamped concepts (CadQuery).
X = length (rear at x~0, tips at +X), Y = width, Z = up. Units mm.
Each concept returns (parts, meta). parts: (name, shape, rgba, group, finish).
meta["kin"](h) -> {group: 4x4 matrix} for jaw opening h (mm) above the park position.
Park gap between foam pads = 0.5 mm.
"""
import math
import numpy as np
import cadquery as cq

STEEL = (0.72, 0.73, 0.75, 1)
FOAM = (0.13, 0.13, 0.14, 1)
BLACK = (0.10, 0.10, 0.11, 1)
PARK = 0.5

def _f(wp, sel, r):
    try:
        return wp.edges(sel).fillet(r)
    except Exception:
        return wp

def _c(wp, sel, r):
    try:
        return wp.edges(sel).chamfer(r)
    except Exception:
        return wp

def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def _cyl_z(x, y, z0, h, d):
    return cq.Workplane("XY").circle(d / 2).extrude(h).translate((x, y, z0))

def _cyl_y(x, z, y0, y1, d):
    return cq.Workplane("XZ").circle(d / 2).extrude(-(y1 - y0)).translate((x, y0, z))

def _ring_z(x, z0, h, od, idia):
    return cq.Workplane("XY").circle(od / 2).circle(idia / 2).extrude(h).translate((x, 0, z0))

def _coil(axis_pt, axis, r, wire, length, turns):
    """Helical spring. axis 'z' or 'y'."""
    pitch = length / turns
    try:
        path = cq.Wire.makeHelix(pitch, length, r)
        prof = cq.Workplane("XZ").center(r, 0).circle(wire / 2)
        sp = prof.sweep(cq.Workplane(obj=path), isFrenet=True)
    except Exception:
        sp = cq.Workplane("XY").circle(r + wire / 2).circle(r - wire / 2).extrude(length)
    if axis == "y":
        sp = sp.rotate((0, 0, 0), (1, 0, 0), -90)
    return sp.translate(axis_pt)

def optics(tip_x, z_low_top, boss_d=13.0, boss_h=2.0, foam_h=1.6, foam_id=5.0, upper_group="upper",
           boss_col=BLACK):
    """Returns parts and the z of the upper boss top (where the upper jaw starts)."""
    p = []
    lb = _f(_cyl_z(tip_x, 0, z_low_top, boss_h, boss_d), ">Z", 0.5)
    p.append(("boss_low", lb, boss_col, "body", "plastic"))
    zf = z_low_top + boss_h
    p.append(("foam_low", _ring_z(tip_x, zf, foam_h, boss_d, foam_id), FOAM, "body", "foam"))
    p.append(("win_low", _cyl_z(tip_x, 0, zf - 0.01, 0.05, foam_id - 0.4), (0.05, 0.06, 0.09, 1), "body", "glass"))
    zu = zf + foam_h + PARK
    p.append(("foam_up", _ring_z(tip_x, zu, foam_h, boss_d, foam_id), FOAM, upper_group, "foam"))
    p.append(("win_up", _cyl_z(tip_x, 0, zu + foam_h - 0.05, 0.05, foam_id - 0.4), (0.35, 0.2, 0.75, 1), upper_group, "led"))
    ub = _f(_cyl_z(tip_x, 0, zu + foam_h, boss_h, boss_d), "<Z", 0.5)
    p.append(("boss_up", ub, boss_col, upper_group, "plastic"))
    z_meet = zf + foam_h + PARK / 2
    return p, zu + foam_h + boss_h, z_meet

def T(x=0, y=0, z=0):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m

def Ry(deg, cx=0, cz=0):
    """Rotation about a Y-parallel axis through (cx, cz); positive lifts +X side."""
    a = math.radians(-deg)
    R = np.eye(4); R[0, 0] = math.cos(a); R[0, 2] = math.sin(a); R[2, 0] = -math.sin(a); R[2, 2] = math.cos(a)
    return T(cx, 0, cz) @ R @ T(-cx, 0, -cz)

def Rx(deg):
    a = math.radians(deg)
    R = np.eye(4); R[1, 1] = math.cos(a); R[1, 2] = -math.sin(a); R[2, 1] = math.sin(a); R[2, 2] = math.cos(a)
    return R

def Ryr(deg):
    a = math.radians(deg)
    R = np.eye(4); R[0, 0] = math.cos(a); R[0, 2] = math.sin(a); R[2, 0] = -math.sin(a); R[2, 2] = math.cos(a)
    return R

def Sz(s, ztop):
    m = np.eye(4); m[2, 2] = s; m[2, 3] = ztop * (1 - s); return m


# =================================================================== GAUGE
def gauge():
    """Sliding optical head on two steel pins, see-saw thumb lever (dial thickness gauge lineage).
    Faceted, chamfered body."""
    W = 22.0
    body_c = (0.80, 0.80, 0.78, 1)
    accent = (0.95, 0.42, 0.10, 1)
    parts = []
    zl = 7.0
    tip = 81.0
    op, z_head_bot, z_meet = optics(tip, zl, boss_d=13.0, boss_h=2.0, foam_h=1.6, upper_group="head")
    # head body 3.4 mm tall above upper boss
    zh1 = z_head_bot + 3.4
    lift = 8.0
    zu0 = zh1 + lift + 0.5       # underside of upper arm
    zu1 = zu0 + 5.5              # top of upper arm
    lower = _box(0, 94, -W / 2, W / 2, 0, zl)
    spine = _box(0, 15, -W / 2, W / 2, 0, zu1)
    upper = _box(0, 94, -W / 2, W / 2, zu0, zu1)
    frame = lower.union(spine).union(upper)
    frame = _c(frame, "|X", 2.2)
    frame = _c(frame, "|Y", 2.2)
    frame = _c(frame, "|Z", 2.2)
    # faceted prow cuts on the tips
    for zc, zz in [(zl, 0), (zu1, zu0)]:
        cut = cq.Workplane("XZ").polyline([(84, zc + 0.01), (95, zc + 0.01), (95, zc - 4.2)]).close().extrude(-W - 2).translate((0, W / 2 + 1, 0)) if zc == zl else None
    prow1 = cq.Workplane("XZ").polyline([(86, zl + 0.01), (95, zl + 0.01), (95, 2.5)]).close().extrude(W + 2, both=True)
    prow2 = cq.Workplane("XZ").polyline([(84, zu1 + 0.01), (95, zu1 + 0.01), (95, zu1 - 4.0)]).close().extrude(W + 2, both=True)
    frame = frame.cut(prow1).cut(prow2)
    # facet grooves along the sides (styling lines)
    for zg in (zl / 2, (zu0 + zu1) / 2):
        g = cq.Workplane("YZ").polyline([(-0.01, -0.6), (0.9, 0), (-0.01, 0.6)]).close().extrude(80).translate((14, 0, zg))
        frame = frame.cut(g.translate((0, -W / 2, 0))).cut(g.mirror("XZ").translate((0, W / 2, 0)))
    # display recess on top, rear
    dx0, dx1, dw = 20, 44, 14
    frame = frame.cut(_box(dx0, dx1, -dw / 2, dw / 2, zu1 - 0.6, zu1 + 1))
    glass = _box(dx0, dx1, -dw / 2, dw / 2, zu1 - 0.6, zu1 - 0.45)
    # guide pin holes / slot for pull rod are implied
    usb = cq.Workplane("YZ").slot2D(9.0, 3.3).extrude(5).translate((-0.5, 0, zu1 * 0.55))
    frame = frame.cut(usb)
    parts.append(("frame", frame, body_c, "body", "plastic"))
    parts.append(("glass", glass, (0.02, 0.02, 0.03, 1), "body", "glass"))
    parts.append(("usbc", _box(-0.2, 0.1, -4, 4, zu1 * 0.55 - 1.3, zu1 * 0.55 + 1.3), (0.03, 0.03, 0.03, 1), "body", "plastic"))
    # sliding head
    head = _box(tip - 9.5, tip + 9.5, -9.5, 9.5, z_head_bot, zh1)
    head = _c(head, "|Z", 2.0); head = _c(head, ">Z", 0.8)
    parts.append(("head", head, BLACK, "head", "plastic"))
    parts += op
    # guide pins (fixed in frame), springs around them
    for yy in (-6.5, 6.5):
        parts.append((f"pin{yy}", _cyl_z(tip, yy, z_head_bot - 0.01, zu1 + 0.8 - z_head_bot, 2.5), STEEL, "body", "metal"))
        parts.append((f"pincap{yy}", _f(_cyl_z(tip, yy, zu1, 0.8, 4.0), ">Z", 0.3), STEEL, "body", "metal"))
        parts.append((f"spring{yy}", _coil((tip, yy, zh1), "z", 2.1, 0.45, zu0 - zh1, 7), STEEL, "spring", "metal"))
    # see-saw thumb lever on top: fulcrum, bar, thumb pad, pull rod to head
    fx, fz = 64.0, zu1 + 3.2
    ped = _box(fx - 3, fx + 3, -4, 4, zu1, fz)
    ped = _c(ped, "|Y", 1.0)
    parts.append(("fulcrum", ped, body_c, "body", "plastic"))
    parts.append(("fulcrum_pin", _cyl_y(fx, fz - 0.6, -5, 5, 2.2), STEEL, "body", "metal"))
    lever = _box(48, 91, -3.5, 3.5, fz - 1.8, fz + 1.4)
    lever = _c(lever, "|X", 0.8)
    pad = _box(46, 56, -7.5, 7.5, fz - 1.8, fz + 1.8)
    pad = _c(pad, "|Y or |X", 1.0)
    for i in range(4):
        pad = pad.cut(_box(47.5 + i * 2.2, 48.5 + i * 2.2, -8, 8, fz + 1.2, fz + 2))
    lever = lever.union(pad)
    parts.append(("lever", lever, accent, "lever", "plastic"))
    rod = _cyl_z(tip + 7.5, 0, zh1 - 0.5, fz - zh1 + 1.0, 2.0)
    parts.append(("rod", rod, STEEL, "head", "metal"))
    meta = dict(name="Gauge", L=94, W=W, H=fz + 1.8, tip=tip, z_meet=z_meet,
                display=dict(x0=dx0 + 1.2, x1=dx1 - 1.2, w=dw - 2.4, z=zu1 - 0.43, res=(256, 140), group="body", style="block"),
                max_open=lift)
    springs_top = zu0
    def kin(h):
        th = math.degrees(math.atan2(h, (tip + 7.5) - fx))
        s = (zu0 - (zh1 + h)) / (zu0 - zh1)
        return {"body": np.eye(4), "head": T(z=h), "lever": Ry(th, fx, fz - 0.6), "spring": Sz(s, springs_top)}
    meta["kin"] = kin
    return parts, meta


# =================================================================== PANTOGRAPH
def pantograph():
    """Parallelogram four-bar: two pairs of orange links carry the optical head; pinch the rear tab."""
    W = 22.0
    body_c = (0.22, 0.23, 0.25, 1)
    head_c = (0.93, 0.93, 0.91, 1)
    link_c = (0.96, 0.44, 0.12, 1)
    parts = []
    zl = 7.0
    tip = 80.0
    op, z_head_bot, z_meet = optics(tip, zl, boss_d=13.0, boss_h=2.0, foam_h=1.6, upper_group="head")
    ax, bx = 12.0, 67.0           # pivot x on post / head
    za1, za2 = 30.0, 21.0         # upper / lower link heights
    L = bx - ax
    # body: lower jaw + rear post + rear thumb tail
    lower = _box(-14, 90, -W / 2, W / 2, 0, zl)
    lower = _f(lower, "|Z", 4.0); lower = _f(lower, ">Z", 1.5); lower = _f(lower, "<Z", 1.0)
    post = _box(4, 20, -7, 7, 2, za1 + 4)
    post = _f(post, "|Y", 3.0)
    body = lower.union(post)
    usb = cq.Workplane("YZ").slot2D(9.0, 3.3).extrude(5).translate((-14.5, 0, 3.5))
    body = body.cut(usb)
    # grip ribs on the tail
    for i in range(5):
        body = body.cut(_box(-12 + i * 2.4, -11 + i * 2.4, -W / 2 - 1, W / 2 + 1, zl - 0.6, zl + 1))
    parts.append(("body", body, body_c, "body", "plastic"))
    parts.append(("usbc", _box(-14.3, -14.0, -4, 4, 2.2, 4.8), (0.02, 0.02, 0.02, 1), "body", "plastic"))
    # head (coupler): hammer block
    hx0, hx1 = 60.0, 88.0
    head = _box(hx0, hx1, -7, 7, z_head_bot, za1 + 4)
    head = _f(head, "|Y", 3.5)
    head = _f(head, ">Z", 1.2)
    dx0, dx1, dw = 63.0, 85.0, 12.0
    head = head.cut(_f(_box(dx0, dx1, -dw / 2, dw / 2, za1 + 3.4, za1 + 6), "|Z", 1.5))
    glass = _f(_box(dx0, dx1, -dw / 2, dw / 2, za1 + 3.4, za1 + 3.55), "|Z", 1.5)
    parts.append(("head", head, head_c, "head", "plastic"))
    parts.append(("glass", glass, (0.02, 0.02, 0.03, 1), "head", "glass"))
    parts += op
    # links: plates on both sides, upper links extend rearward into the pinch tab
    def link(z, tail):
        x0 = -12 if tail else ax - 4
        sl = _box(x0, bx + 4, 0, 3, z - 3, z + 3)
        sl = _f(sl, "|Y", 2.9)
        return sl
    for side in (-1, 1):
        y0 = 7.2 if side > 0 else -10.2
        up = link(za1, True).translate((0, y0, 0))
        lo = link(za2, False).translate((0, y0, 0))
        parts.append((f"link_up{side}", up, link_c, "link_up", "plastic"))
        parts.append((f"link_lo{side}", lo, link_c, "link_lo", "plastic"))
        for (px, pz, grp) in [(ax, za1, "body"), (ax, za2, "body"), (bx, za1, "head"), (bx, za2, "head")]:
            yc = 10.2 if side > 0 else -10.8
            parts.append((f"pin{px}{pz}{side}", _f(_cyl_y(px, pz, yc, yc + 0.6, 4.0), ">Y or <Y", 0.25), STEEL, grp, "metal"))
        # torsion spring at the upper rear pivot, outside the link
        yc = 10.9 if side > 0 else -14.6
        parts.append((f"tspring{side}", _coil((ax, yc, za1), "y", 3.0, 0.7, 3.6, 4), STEEL, "body", "metal"))
    # pinch tab bridging the upper links at the rear
    tab = _box(-12, -2, -10.2, 10.2, za1 + 1, za1 + 4)
    tab = _f(tab, "|Z", 2.0); tab = _f(tab, ">Z", 1.0)
    for i in range(4):
        tab = tab.cut(_box(-11 + i * 2.4, -10 + i * 2.4, -11, 11, za1 + 3.4, za1 + 5))
    parts.append(("tab", tab, link_c, "link_up", "plastic"))
    meta = dict(name="Pantograph", L=104, W=W, H=za1 + 4, tip=tip, z_meet=z_meet,
                display=dict(x0=dx0 + 1.5, x1=dx1 - 1.5, w=dw - 2.6, z=za1 + 3.57, res=(256, 140), group="head", style="block"),
                max_open=8.0)
    def kin(h):
        th = math.degrees(math.asin(min(h / L, 0.99)))
        dx = L * (math.cos(math.radians(th)) - 1)
        return {"body": np.eye(4), "head": T(dx, 0, h), "link_up": Ry(th, ax, za1), "link_lo": Ry(th, ax, za2)}
    meta["kin"] = kin
    return parts, meta


# =================================================================== SARRUS
SAR = dict(a=9.0, g0=None, xs0=6.0, xs1=30.0, yh=8.5, ry=7.0, t=2.0)

def sarrus():
    """Sarrus straight-line clamp: side knees are the pinch points; squeeze them in to lift the top plate."""
    body_c = (0.90, 0.88, 0.83, 1)
    panel_c = (0.80, 0.40, 0.27, 1)
    parts = []
    W = 22.0
    zl = 7.0
    tip = 80.0
    op, z_up_plate, z_meet = optics(tip, zl, boss_d=13.0, boss_h=2.0, foam_h=1.6, upper_group="top")
    g0 = z_up_plate - zl
    SAR["g0"] = g0
    def plate(z0, z1, top):
        p = _box(-2, 90, -W / 2, W / 2, z0, z1)
        p = _f(p, "|Z", 6.0)
        p = _f(p, ">Z" if top else "<Z", 2.6)
        p = _f(p, "<Z" if top else ">Z", 1.2)
        # sculpted rib grooves along both sides, front 2/3
        for k in range(3):
            zc = z0 + (z1 - z0) * (0.3 + 0.2 * k)
            for s in (-1, 1):
                gr = cq.Workplane("YZ").circle(0.55).extrude(48).translate((34, s * W / 2, zc))
                p = p.cut(gr)
        return p
    bottom = plate(0, zl, False)
    usb = cq.Workplane("XZ").slot2D(9.0, 3.3).extrude(5).translate((50, -W / 2 - 0.5 + 5, 3.5))
    bottom = bottom.cut(cq.Workplane("XZ").slot2D(9.0, 3.3).extrude(-4).translate((50, -W / 2 - 0.5, 3.5)))
    top = plate(z_up_plate, z_up_plate + 7.0, True)
    dx0, dx1, dw = 8.0, 32.0, 14.0
    ztop = z_up_plate + 7.0
    top = top.cut(_f(_box(dx0, dx1, -dw / 2, dw / 2, ztop - 0.6, ztop + 2), "|Z", 2.0))
    glass = _f(_box(dx0, dx1, -dw / 2, dw / 2, ztop - 0.6, ztop - 0.45), "|Z", 2.0)
    btn = _f(_cyl_z(42, 0, ztop - 0.3, 0.8, 6.0), ">Z", 0.35)
    parts += [("bottom", bottom, body_c, "body", "soft"),
              ("usbc", _box(45.5, 54.5, -W / 2 - 0.05, -W / 2 + 0.3, 2.0, 5.0), (0.02, 0.02, 0.02, 1), "body", "plastic"),
              ("top", top, body_c, "top", "soft"),
              ("glass", glass, (0.02, 0.02, 0.03, 1), "top", "glass"),
              ("button", btn, panel_c, "top", "plastic")]
    parts += op
    # hinge barrels on the plates (static relative to their plate)
    a, xs0, xs1, yh, ry, t = SAR["a"], SAR["xs0"], SAR["xs1"], SAR["yh"], SAR["ry"], SAR["t"]
    for s in (-1, 1):
        parts.append((f"hb_lo{s}", _cyl_x(xs0, xs1, s * yh, zl, 2.6), STEEL, "body", "metal"))
        parts.append((f"hb_up{s}", _cyl_x(xs0, xs1, s * yh, z_up_plate, 2.6), STEEL, "top", "metal"))
    parts.append(("hr_lo", _cyl_y(0.0, zl, -ry, ry, 2.6), STEEL, "body", "metal"))
    parts.append(("hr_up", _cyl_y(0.0, z_up_plate, -ry, ry, 2.6), STEEL, "top", "metal"))
    # panels: built in local frames, posed by kin()
    side_l = _box(xs0 + 0.5, xs1 - 0.5, 0, a, -t / 2, t / 2)
    side_l = _f(side_l, "|X", 0.9)
    for k in range(3):
        side_l = side_l.cut(_box(xs0 + 3 + k * 6.5, xs0 + 5 + k * 6.5, 1.5, a - 1.5, t / 2 - 0.5, t / 2 + 1))
    side_r = side_l.mirror("XZ")
    rear = _box(-a, 0, -ry + 0.5, ry - 0.5, -t / 2, t / 2)
    rear = _f(rear, "|Y", 0.9)
    parts += [("p_ll", side_l, panel_c, "p_ll", "plastic"), ("p_lu", side_l, panel_c, "p_lu", "plastic"),
              ("p_rl", side_r, panel_c, "p_rl", "plastic"), ("p_ru", side_r, panel_c, "p_ru", "plastic"),
              ("p_bl", rear, panel_c, "p_bl", "plastic"), ("p_bu", rear, panel_c, "p_bu", "plastic")]
    # knee pins (local to the lower panels' far edge)
    kn_l = _cyl_x(xs0, xs1, a, 0, 2.2)
    kn_r = _cyl_x(xs0, xs1, -a, 0, 2.2)
    kn_b = _cyl_y(-a, 0, -ry, ry, 2.2)
    parts += [("kn_l", kn_l, (0.35, 0.30, 0.26, 1), "p_ll", "metal"), ("kn_r", kn_r, (0.35, 0.30, 0.26, 1), "p_rl", "metal"),
              ("kn_b", kn_b, (0.35, 0.30, 0.26, 1), "p_bl", "metal")]
    meta = dict(name="Sarrus", L=92, W=W + 2 * a, H=ztop, tip=tip, z_meet=z_meet,
                display=dict(x0=dx0 + 1.6, x1=dx1 - 1.6, w=dw - 3.0, z=ztop - 0.43, res=(256, 140), group="top", style="block"),
                max_open=8.0)
    def kin(h):
        g = g0 + h
        al = math.degrees(math.asin(min((g / 2) / a, 0.999)))
        return {"body": np.eye(4), "top": T(z=h),
                "p_ll": T(0, yh, zl) @ Rx(al), "p_lu": T(0, yh, zl + g) @ Rx(-al),
                "p_rl": T(0, -yh, zl) @ Rx(-al), "p_ru": T(0, -yh, zl + g) @ Rx(al),
                "p_bl": T(0, 0, zl) @ Ryr(al), "p_bu": T(0, 0, zl + g) @ Ryr(-al)}
    meta["kin"] = kin
    return parts, meta

def _cyl_x(x0, x1, y, z, d):
    return cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0).translate((x0, y, z))

CONCEPTS = {"G": gauge, "P": pantograph, "S": sarrus}
