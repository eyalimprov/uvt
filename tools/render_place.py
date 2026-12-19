"""Placement review render: one PNG per board side.
Usage: python3 render_place.py <board.kicad_pcb> <out_prefix> [mech_dxf]
Draws the outline, the ID zones, courtyards and pads (this side solid, other side faint),
ref des, and a ratsnest (minimum spanning tree per net; GND left out, power faint)."""
import sys, math, re, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
import pcbnew
sys.path.insert(0, os.path.dirname(__file__))
from mech import polys

fn, out = sys.argv[1], sys.argv[2]
dxf = sys.argv[3] if len(sys.argv) > 3 else "uvt-main_mech_R12.dxf"
b = pcbnew.LoadBoard(fn)
mm = pcbnew.ToMM
X = lambda v: mm(v) - 100
Y = lambda v: 100 - mm(v)
POWER = re.compile(r'(\+3V3|VBAT|VBUS|\+5V_LED|3V3A|3V3_SNS|VDISP)$')

def poly_xy(sp):
    res = []
    for i in range(sp.OutlineCount()):
        o = sp.Outline(i)
        res.append([(X(o.CPoint(j).x), Y(o.CPoint(j).y)) for j in range(o.PointCount())])
    return res

def zone_style(layer):
    return {"NOGO_ALL_LAYERS": ("#ff0000", 0.10), "HOLE_KEEPOUT_BOTH": ("#ff0000", 0.15),
            "NOGO_TOP": ("#ff6600", 0.12), "NOGO_BOT": ("#ff6600", 0.12),
            "HEIGHT_TOP": ("#0066ff", 0.06), "HEIGHT_BOT": ("#0066ff", 0.06), "OPTICAL": ("#00aa00", 0.10)}[layer]

for side, cu, cy, lay_list in (("top", pcbnew.F_Cu, pcbnew.F_CrtYd, ["NOGO_ALL_LAYERS", "HOLE_KEEPOUT_BOTH", "NOGO_TOP", "HEIGHT_TOP"]),
                              ("bottom", pcbnew.B_Cu, pcbnew.B_CrtYd, ["NOGO_ALL_LAYERS", "HOLE_KEEPOUT_BOTH", "NOGO_BOT", "HEIGHT_BOT", "OPTICAL"])):
    fig, ax = plt.subplots(figsize=(22, 8.5))
    for L in lay_list:
        try:
            for p in polys(dxf, L):
                c, a = zone_style(L)
                ax.add_patch(MPoly(list(p.exterior.coords), closed=True, fc=c, ec=c, alpha=a, lw=0.6))
        except Exception:
            pass
    for p in polys(dxf, "EDGE_CUTS"):
        xs, ys = p.exterior.xy
        ax.plot(xs, ys, "k", lw=1.2)
    # parts
    padpos = {}
    for f in b.GetFootprints():
        mine = (f.IsFlipped() == (side == "bottom"))
        ref = f.GetReference()
        crt = f.GetCourtyard(cy if mine else (pcbnew.B_CrtYd if side == "top" else pcbnew.F_CrtYd))
        for pts in poly_xy(crt):
            ax.add_patch(MPoly(pts, closed=True, fc="#999999" if mine else "none",
                               ec="#333333" if mine else "#bbbbbb", alpha=0.35 if mine else 0.8, lw=0.5,
                               ls="-" if mine else ":"))
        for p in f.Pads():
            on = p.IsOnLayer(cu)
            pos = p.GetPosition()
            padpos.setdefault(p.GetNetname(), []).append((X(pos.x), Y(pos.y)))
            if not on:
                continue
            sp = p.GetEffectivePolygon()
            col = "#c0392b"
            if p.GetNetname() == "GND": col = "#27ae60"
            elif POWER.search(p.GetNetname() or ""): col = "#e67e22"
            for pts in poly_xy(sp):
                ax.add_patch(MPoly(pts, closed=True, fc=col, ec="none", alpha=0.9 if mine or p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else 0.3))
        if mine and not ref.startswith("H"):
            c = f.GetPosition()
            fs = 6 if len(f.Pads()) <= 3 else 8
            ax.text(X(c.x), Y(c.y), ref, fontsize=fs, ha="center", va="center", color="#000080", weight="bold")
    # ratsnest: MST per net
    for net, pts in padpos.items():
        if not net or net == "GND" or len(pts) < 2:
            continue
        col, lw, al = ("#e67e22", 0.5, 0.35) if POWER.search(net) else ("#2244aa", 0.5, 0.55)
        done = {0}; rest = set(range(1, len(pts)))
        while rest:
            best = min(((math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]), i, j) for i in done for j in rest))
            _, i, j = best
            ax.plot([pts[i][0], pts[j][0]], [pts[i][1], pts[j][1]], color=col, lw=lw, alpha=al)
            done.add(j); rest.discard(j)
    ax.set_xlim(-33, 57.5); ax.set_ylim(-15.5, 15.5); ax.set_aspect("equal")
    ax.set_xticks(range(-32, 58, 4)); ax.set_yticks(range(-14, 16, 2)); ax.grid(alpha=0.15)
    title = f"{os.path.basename(fn)} - {side.upper()} side" + (" (viewed from TOP, i.e. not mirrored)" if side == "bottom" else "")
    ax.set_title(title)
    plt.tight_layout(); plt.savefig(f"{out}-{side}.png", dpi=110); plt.close(fig)
print("ok")
