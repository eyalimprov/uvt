"""Placement checks for uvt-main: courtyard overlaps (per side, THT on both), outline / edge
clearance, ID keep-outs and height zones.
Usage: python3 placecheck.py <board.kicad_pcb> [mech_dxf]"""
import sys, os, re
import pcbnew
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(__file__))
from mech import polys

mm = pcbnew.ToMM
X = lambda v: mm(v) - 100
Y = lambda v: 100 - mm(v)

# part heights (mm) by footprint name pattern; first match wins
HEIGHTS = [
    (r"C_1206", 1.8), (r"R_1206", 0.65), (r"C_0805", 1.35), (r"R_0805", 0.65), (r"C_0603|R_0603", 0.9),
    (r"LED_0603", 0.8), (r"C_0402|R_0402", 0.55), (r"SOT-23-[56]", 1.45), (r"SOT-23", 1.25),
    (r"SOT-563", 0.6), (r"SOT-353|SC-70", 1.1), (r"TSSOP", 1.2), (r"VSSOP", 1.1), (r"SOD-523", 0.7),
    (r"SOD-323", 1.1), (r"SOD-123", 1.1), (r"L_1008", 1.2), (r"Crystal_SMD_3215", 0.9),
    (r"TestPoint", 0.05), (r"LTST-C195", 0.6), (r"AS7331", 1.09), (r"S1227", 2.0),
    (r"SKRPABE010", 2.5), (r"TL3342", 1.5), (r"B3U-1000P", 1.6), (r"CMT-5023S", 2.0),
    (r"SM04B-SRSS", 2.95), (r"SM10B-SURS", 1.75), (r"USB4105", 3.31), (r"S2B-PH-K", 4.8),
    (r"NINA-B4", 2.2), (r"PinSocket_1x11", 2.54), (r"TC2030", 0.05), (r"MountingHole|NPTH", 0),
]
def height(fpid):
    for pat, h in HEIGHTS:
        if re.search(pat, fpid):
            return h
    return None

def courtyard(f, side):
    sp = f.GetCourtyard(pcbnew.F_CrtYd if side == "top" else pcbnew.B_CrtYd)
    ps = []
    for i in range(sp.OutlineCount()):
        o = sp.Outline(i)
        pts = [(X(o.CPoint(j).x), Y(o.CPoint(j).y)) for j in range(o.PointCount())]
        if len(pts) > 2:
            ps.append(Polygon(pts).buffer(0))
    return unary_union(ps) if ps else None

def body(f, side):
    """bounding box of the fab-layer drawing = package body (falls back to the courtyard)"""
    lay = pcbnew.F_Fab if side == "top" else pcbnew.B_Fab
    xs, ys = [], []
    for g in f.GraphicalItems():
        if g.GetLayer() == lay:
            bb = g.GetBoundingBox()
            xs += [X(bb.GetLeft()), X(bb.GetRight())]; ys += [Y(bb.GetTop()), Y(bb.GetBottom())]
    if not xs:
        return courtyard(f, side)
    return box(min(xs), min(ys), max(xs), max(ys))

def copper(f, side):
    cu = pcbnew.F_Cu if side == "top" else pcbnew.B_Cu
    ps = []
    for p in f.Pads():
        if not p.IsOnLayer(cu):
            continue
        sp = p.GetEffectivePolygon()
        for i in range(sp.OutlineCount()):
            o = sp.Outline(i)
            ps.append(Polygon([(X(o.CPoint(j).x), Y(o.CPoint(j).y)) for j in range(o.PointCount())]).buffer(0))
    return unary_union(ps) if ps else None

def main(fn, dxf="uvt-main_mech_R12.dxf", quiet=False):
    b = pcbnew.LoadBoard(fn)
    edge = sorted(polys(dxf, "EDGE_CUTS"), key=lambda p: -p.area)
    board = edge[0]
    for s in edge[1:]:
        board = board.difference(s)
    inner = board.buffer(-0.508)                      # 20 mil copper to edge
    zones = {"top": [], "bottom": []}
    for L, sides in (("NOGO_ALL_LAYERS", ("top", "bottom")), ("HOLE_KEEPOUT_BOTH", ("top", "bottom")),
                     ("NOGO_TOP", ("top",)), ("NOGO_BOT", ("bottom",))):
        for p in polys(dxf, L):
            for s in sides:
                zones[s].append((L, p))
    hz = {"top": [], "bottom": []}
    for L, s in (("HEIGHT_TOP", "top"), ("HEIGHT_BOT", "bottom")):
        for p in polys(dxf, L):
            hz[s].append(p)
    # height limits: smallest zone containing a point wins; generic side limits
    GEN = {"top": 5.4, "bottom": 1.4}
    named = {"top": [(box(-3.875, -13.905, 27.875, 13.905), 2.3), (box(-3.185, -6.465, 8.225, 5.495), 0.9),
                     (box(41.6, -6.0, 53.0, 6.0), 3.0)],
             "bottom": [(box(-14.2, -5.6, -6.0, 5.6), 1.75), (box(41.8, -4.3, 52.4, 4.3), 2.0)]}
    FIXED = {"U201", "J101", "J102", "J701", "D603", "D104", "SW201", "J902", "J201", "D301", "U304",
             "SW601", "J401", "SW602", "BZ601"}
    SH301 = box(41.6, -6.0, 53.0, 6.0)
    J201Z = box(32.5, -5.6, 41.0, -0.6)
    zones["top"] = [(L, z) for L, z in zones["top"] if not (L == "NOGO_TOP" and z.equals_exact(z, 0) and abs(z.area - SH301.area) < 0.5)]
    errs = []
    parts = {"top": {}, "bottom": {}}
    for f in b.GetFootprints():
        ref = f.GetReference()
        side = "bottom" if f.IsFlipped() else "top"
        tht = any(p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) for p in f.Pads())
        cy = courtyard(f, side)
        if cy is None:
            continue
        parts[side][ref] = (cy, f)
        if tht and not ref.startswith("H"):
            other = "top" if side == "bottom" else "bottom"
            cu = copper(f, other)
            if cu is not None:
                parts[other][ref + "(pins)"] = (cu.buffer(0.25), f)
    for side in ("top", "bottom"):
        items = list(parts[side].items())
        for i in range(len(items)):
            ri, (ci, fi) = items[i]
            base = ri.replace("(pins)", "")
            if base.startswith("H"):
                continue
            # outline
            cu = copper(fi, side)
            if base in FIXED and "(pins)" not in ri:
                pass
            elif cu is not None and not inner.contains(cu):
                errs.append(f"{side}: {base} copper closer than 20 mil to the board edge")
            if not board.buffer(0.01).contains(ci) and "(pins)" not in ri and base not in FIXED:
                errs.append(f"{side}: {base} courtyard outside the board")
            # keep-outs
            for L, z in zones[side]:
                if base == "U201" and L == "NOGO_ALL_LAYERS":
                    continue
                if base in FIXED:
                    continue
                if L == "NOGO_TOP" and z.intersects(J201Z) and z.intersection(J201Z).area > 0.9 * J201Z.area and base == "J201":
                    continue
                if ci.intersects(z) and ci.intersection(z).area > 0.01:
                    errs.append(f"{side}: {base} in {L} ({ci.intersection(z).area:.2f} mm2)")
            # height
            if "(pins)" not in ri and base not in FIXED:
                bd = body(fi, side)
                h = height(fi.GetFPIDAsString())
                if h is None:
                    errs.append(f"{side}: {base} unknown height ({fi.GetFPIDAsString()})")
                else:
                    lim = GEN[side]
                    for zb, zl in named[side]:
                        if bd.intersects(zb) and bd.intersection(zb).area > 0.02:
                            lim = min(lim, zl) if not (side == "bottom" and zl > GEN[side]) else lim
                    # bottom pockets allow MORE height only if the whole part is inside the pocket
                    if side == "bottom":
                        for zb, zl in named[side]:
                            if zb.contains(bd):
                                lim = max(lim, zl)
                    if h > lim + 1e-6:
                        errs.append(f"{side}: {base} height {h} > {lim}")
            for j in range(i + 1, len(items)):
                rj, (cj, fj) = items[j]
                if rj.replace("(pins)", "").startswith("H"):
                    continue
                if "(pins)" in ri and "(pins)" in rj:
                    continue
                if ci.intersects(cj):
                    a = ci.intersection(cj).area
                    if a > 0.005:
                        errs.append(f"{side}: overlap {ri} / {rj} ({a:.2f} mm2)")
    if not quiet:
        for e in errs:
            print(e)
        print(len(errs), "issues")
    return errs

if __name__ == "__main__":
    main(*sys.argv[1:])
