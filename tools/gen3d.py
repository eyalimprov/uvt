"""3D bodies (STEP) and custom footprints for the UVT project library.

- bodies for stock footprints that ship without a model (built from the F.Fab outline + pads)
- custom footprints for parts not in the KiCad library; dimensions marked PLACEHOLDER must be
  checked against the manufacturer drawing before layout is released.
"""
import re, os, math
import cadquery as cq

LIB = "/home/claude/uvt/lib"
PRETTY, SHAPES = f"{LIB}/UVT.pretty", f"{LIB}/UVT.3dshapes"
MODEL = "${KIPRJMOD}/../lib/UVT.3dshapes/"


# ----------------------------------------------------------------- helpers
def export(shape, name):
    cq.exporters.export(shape, f"{SHAPES}/{name}.step")


def pads_of(text):
    out = []
    for m in re.finditer(r'\(pad "([^"]*)" (smd|thru_hole|np_thru_hole|connect) (\w+)\s*\(at ([-\d.]+) ([-\d.]+)(?: [-\d.]+)?\)\s*\(size ([-\d.]+) ([-\d.]+)\)', text):
        out.append(dict(num=m.group(1), kind=m.group(2), x=float(m.group(4)), y=float(m.group(5)),
                        w=float(m.group(6)), h=float(m.group(7))))
    return out


def fab_bbox(text):
    xs, ys = [], []
    for m in re.finditer(r'\(fp_(?:line|rect)\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(fp_).)*?\(layer "?F\.Fab"?\)', text, re.S):
        xs += [float(m.group(1)), float(m.group(3))]; ys += [float(m.group(2)), float(m.group(4))]
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def box(x1, y1, x2, y2, z0, z1):
    # KiCad footprint y is down; STEP y is up -> mirror y
    return cq.Workplane("XY").box(abs(x2 - x1), abs(y2 - y1), z1 - z0, centered=False) \
        .translate((min(x1, x2), -max(y1, y2), z0))


def body_from_footprint(fpname, height, pad_h=0.05, lens=None, color_note=""):
    t = open(f"{PRETTY}/{fpname}.kicad_mod").read()
    bb = fab_bbox(t)
    assert bb, fpname
    x1, y1, x2, y2 = bb
    s = box(x1, y1, x2, y2, pad_h, height)
    if lens:  # dome lens (LEDs)
        r = lens
        s = s.union(cq.Workplane("XY").sphere(r).translate(((x1 + x2) / 2, -(y1 + y2) / 2, height))
                    .intersect(box(x1, y1, x2, y2, height, height + r)))
    for p in pads_of(t):
        if p["kind"] in ("smd", "thru_hole") and p["num"] not in ("",):
            s = s.union(box(p["x"] - p["w"] / 2 * 0.9, p["y"] - p["h"] / 2 * 0.9,
                            p["x"] + p["w"] / 2 * 0.9, p["y"] + p["h"] / 2 * 0.9, 0, pad_h))
    export(s, fpname)
    set_model(fpname, f"{fpname}.step")


def set_model(fpname, model_file):
    f = f"{PRETTY}/{fpname}.kicad_mod"
    t = open(f).read()
    t = re.sub(r'\s*\(model [^\n]*\n(?:\s+\((?:offset|scale|rotate)[^\n]*\n)*\s*\)', "", t)
    t = t.rstrip()
    assert t.endswith(")")
    t = t[:-1] + (f'  (model "{MODEL}{model_file}"\n    (offset (xyz 0 0 0))\n    (scale (xyz 1 1 1))\n'
                  f'    (rotate (xyz 0 0 0))\n  )\n)\n')
    open(f, "w").write(t)


# ----------------------------------------------------------------- footprint writer
def write_fp(name, descr, pads, body, height, tht=False, pin1=None, extra=""):
    """pads: list of (num, x, y, w, h, shape, kind[, drill]); body: (w, h) centred at origin."""
    bw, bh = body
    L = [f'(footprint "{name}" (version 20221018) (generator uvt_gen3d)',
         '  (layer "F.Cu")',
         f'  (descr "{descr}")',
         f'  (attr {"through_hole" if tht else "smd"})',
         f'  (fp_text reference "REF**" (at 0 {-bh / 2 - 1.2:.3f}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         f'  (fp_text value "{name}" (at 0 {bh / 2 + 1.2:.3f}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
         f'  (fp_rect (start {-bw / 2:.3f} {-bh / 2:.3f}) (end {bw / 2:.3f} {bh / 2:.3f}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))']
    # courtyard: body or pads + 0.25
    xs = [-bw / 2, bw / 2] + [p[1] - p[3] / 2 for p in pads] + [p[1] + p[3] / 2 for p in pads]
    ys = [-bh / 2, bh / 2] + [p[2] - p[4] / 2 for p in pads] + [p[2] + p[4] / 2 for p in pads]
    c = 0.25
    L.append(f'  (fp_rect (start {min(xs) - c:.3f} {min(ys) - c:.3f}) (end {max(xs) + c:.3f} {max(ys) + c:.3f}) '
             f'(stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))')
    # silkscreen: body outline clear of pads (corners only) + pin-1 dot
    s = 0.12
    hx, hy = bw / 2 + s, bh / 2 + s
    for (ax, ay) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        L.append(f'  (fp_line (start {ax * hx:.3f} {ay * hy:.3f}) (end {ax * (hx - 0.6):.3f} {ay * hy:.3f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
        L.append(f'  (fp_line (start {ax * hx:.3f} {ay * hy:.3f}) (end {ax * hx:.3f} {ay * (hy - 0.6):.3f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
    if pin1:
        L.append(f'  (fp_circle (center {pin1[0]:.3f} {pin1[1]:.3f}) (end {pin1[0] + 0.15:.3f} {pin1[1]:.3f}) (stroke (width 0.3) (type solid)) (fill solid) (layer "F.SilkS"))')
    for p in pads:
        num, x, y, w, h, shape, kind = p[:7]
        if kind == "thru_hole":
            L.append(f'  (pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {w:.3f} {h:.3f}) (drill {p[7]:.3f}) (layers "*.Cu" "*.Mask"))')
        else:
            L.append(f'  (pad "{num}" smd {shape} (at {x:.3f} {y:.3f}) (size {w:.3f} {h:.3f}) (layers "F.Cu" "F.Paste" "F.Mask"))')
    L.append(extra + ")")
    open(f"{PRETTY}/{name}.kicad_mod", "w").write("\n".join(L) + "\n")


def smd_body(name, bw, bh, h, pads, lens=None, window=None, leads=None):
    s = box(-bw / 2, -bh / 2, bw / 2, bh / 2, 0.05, h)
    if lens:
        s = s.union(cq.Workplane("XY").sphere(lens).translate((0, 0, h - lens * 0.45))
                    .intersect(box(-bw / 2, -bh / 2, bw / 2, bh / 2, h, h + lens)))
    if window:  # recessed optical window marker
        ww, wh = window
        s = s.cut(box(-ww / 2, -wh / 2, ww / 2, wh / 2, h - 0.05, h + 0.01))
    for p in pads:
        if p[6] == "smd":
            s = s.union(box(p[1] - p[3] / 2 * 0.9, p[2] - p[4] / 2 * 0.9, p[1] + p[3] / 2 * 0.9, p[2] + p[4] / 2 * 0.9, 0, 0.05))
    if leads:
        for (x, y, d, ln) in leads:
            s = s.union(cq.Workplane("XY").circle(d / 2).extrude(ln).translate((x, -y, -ln + 0.3)))
    export(s, name)
    set_model(name, f"{name}.step")


# ----------------------------------------------------------------- custom parts
PH = "PLACEHOLDER land pattern - verify against the manufacturer drawing before layout"


def custom():
    out = []
    # Same Sky CMT-5023S-SMT-TR magnetic buzzer, 5 x 5 x 2 mm, 2 pads (1 = +, 2 = -)
    n = "Buzzer_SameSky_CMT-5023S-SMT"
    pads = [("1", -1.9, 2.05, 1.2, 0.9, "rect", "smd"), ("2", 1.9, 2.05, 1.2, 0.9, "rect", "smd"),
            ("", -1.9, -2.05, 1.2, 0.9, "rect", "smd"), ("", 1.9, -2.05, 1.2, 0.9, "rect", "smd")]
    write_fp(n, f"Same Sky CMT-5023S-SMT-TR 5x5x2 mm magnetic buzzer. {PH}", pads, (5.0, 5.0), 2.0, pin1=(-3.0, 2.8))
    s = box(-2.5, -2.5, 2.5, 2.5, 0.05, 2.0).cut(cq.Workplane("XY").circle(0.5).extrude(0.3).translate((0, 0, 1.8)))
    for p in pads:
        s = s.union(box(p[1] - 0.5, p[2] - 0.4, p[1] + 0.5, p[2] + 0.4, 0, 0.05))
    export(s, n); set_model(n, n + ".step"); out.append(n)

    # LITE-ON LTPL-C034UVH365: 3.5 x 3.5 ceramic, K / A / thermal pad (3, neutral)
    n = "LED_LiteOn_LTPL-C034UV_3.5x3.5mm"
    pads = [("1", -1.35, 0, 0.7, 3.0, "rect", "smd"), ("2", 1.35, 0, 0.7, 3.0, "rect", "smd"),
            ("3", 0, 0, 1.4, 3.0, "rect", "smd")]
    write_fp(n, f"LITE-ON LTPL-C034UVH365 UV LED 3.5x3.5 mm, pad 3 = thermal (neutral). {PH}", pads, (3.5, 3.5), 1.6, pin1=(-2.2, -2.0))
    smd_body(n, 3.5, 3.5, 1.0, pads, lens=1.4); out.append(n)

    # Vishay VLMU35A10-395-130: 3.45 x 3.45 x 2.1 ceramic with silicone lens, K / A + thermal (no net)
    n = "LED_Vishay_VLMU35A10_3.45x3.45mm"
    pads = [("1", -1.3, 0, 0.6, 3.0, "rect", "smd"), ("2", 1.3, 0, 0.6, 3.0, "rect", "smd"),
            ("", 0, 0, 1.3, 3.0, "rect", "smd")]
    write_fp(n, f"Vishay VLMU35A10-xxx-130 UV LED 3.45x3.45x2.1 mm, centre pad thermal (no net). {PH}", pads, (3.45, 3.45), 2.1, pin1=(-2.2, -2.0))
    smd_body(n, 3.45, 3.45, 0.75, pads, lens=1.45); out.append(n)

    # Generic 3030 white LED (part TBD): K / A + thermal (no net)
    n = "LED_3030_Generic_3.0x3.0mm"
    pads = [("1", -1.05, 0, 0.6, 2.6, "rect", "smd"), ("2", 1.05, 0, 0.6, 2.6, "rect", "smd"),
            ("", 0, 0, 1.0, 2.6, "rect", "smd")]
    write_fp(n, f"Generic 3030 LED (white part TBD). {PH}", pads, (3.0, 3.0), 0.65, pin1=(-1.9, -1.7))
    smd_body(n, 3.0, 3.0, 0.65, pads, window=(2.6, 2.6)); out.append(n)

    # Vishay VEMD5080X01: 5 x 4 x 0.9; 1 K, 3 A, 4 NC, 2 = exposed pad (cathode)
    n = "Vishay_VEMD5080X01_5x4mm"
    pads = [("1", -2.1, -1.55, 0.6, 0.65, "rect", "smd"), ("4", 2.1, -1.55, 0.6, 0.65, "rect", "smd"),
            ("3", -2.1, 1.55, 0.6, 0.65, "rect", "smd"), ("", 2.1, 1.55, 0.6, 0.65, "rect", "smd"),
            ("2", 0, 0, 3.1, 2.5, "rect", "smd")]
    write_fp(n, f"Vishay VEMD5080X01 PIN photodiode 5x4x0.9 mm, pad 2 = exposed pad (cathode). {PH}", pads, (5.0, 4.0), 0.9, pin1=(-3.0, -2.2))
    smd_body(n, 5.0, 4.0, 0.9, pads, window=(3.2, 2.6)); out.append(n)

    # ams AS7331 OLGA16: 16 pads, 4 per side, 0.65 mm pitch (assumed 4 x 4 mm body)
    n = "ams_AS7331_OLGA16_4x4mm"
    pads = []
    pitch, k = 0.65, 1.875
    for i in range(4):
        o = (i - 1.5) * pitch
        pads.append((str(1 + i), -k, o, 0.75, 0.35, "rect", "smd"))       # left, top-down
        pads.append((str(5 + i), o, k, 0.35, 0.75, "rect", "smd"))        # bottom, left-right
        pads.append((str(9 + i), k, -o, 0.75, 0.35, "rect", "smd"))       # right, bottom-up
        pads.append((str(13 + i), -o, -k, 0.35, 0.75, "rect", "smd"))     # top, right-left
    write_fp(n, f"ams AS7331 OLGA16 UV sensor (assumed 4x4 mm, 0.65 mm pitch). {PH}", pads, (4.0, 4.0), 1.0, pin1=(-2.6, -1.6))
    smd_body(n, 4.0, 4.0, 1.0, pads, window=(1.6, 1.6)); out.append(n)

    # Hamamatsu S1227-33BR: ceramic 6.0 x 7.6 x 2.0 mm, 2 leads 0.5 mm through the board
    n = "Hamamatsu_S1227-33BR"
    pads = [("1", -1.27, 0, 1.4, 1.4, "rect", "thru_hole", 0.8), ("2", 1.27, 0, 1.4, 1.4, "circle", "thru_hole", 0.8)]
    write_fp(n, f"Hamamatsu S1227-33BR Si photodiode, ceramic 6.0x7.6x2.0 mm, 2 leads. Lead positions {PH}", pads,
             (6.0, 7.6), 2.0, tht=True, pin1=(-3.6, -3.2))
    smd_body(n, 6.0, 7.6, 2.0, [], window=(2.4, 2.4), leads=[(-1.27, 0, 0.5, 4.0), (1.27, 0, 0.5, 4.0)]); out.append(n)
    return out


STOCK_NO_MODEL = {"Crystal_SMD_2016-4Pin_2.0x1.6mm": 0.5, "Crystal_SMD_3215-2Pin_3.2x1.5mm": 0.9,
                  "JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal": 2.9,
                  "JST_SUR_SM10B-SURS-TF_1x10-1MP_P0.80mm_Horizontal": 2.6,
                  "QFN-48-1EP_6x6mm_P0.4mm_EP4.6x4.6mm": 0.85}

if __name__ == "__main__":
    for n, h in STOCK_NO_MODEL.items():
        body_from_footprint(n, h); print("model", n)
    for n in custom():
        print("custom", n)
