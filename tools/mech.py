"""Read the ID mechanical DXF (hinge-axis frame) into shapely polygons."""
import ezdxf
from ezdxf import path as ezpath
from shapely.geometry import Polygon, Point
import os

MECH = os.path.join(os.path.dirname(__file__), "..", "mech", "rev2_2", "kicad")


def polys(fn, layer):
    doc = ezdxf.readfile(os.path.join(MECH, fn))
    out = []
    for e in doc.modelspace():
        if e.dxf.layer != layer:
            continue
        if e.dxftype() in ("POLYLINE", "LWPOLYLINE"):
            pts = [(v.x, v.y) for v in ezpath.make_path(e).flattening(0.05)]
            if len(pts) > 2:
                out.append(Polygon(pts).buffer(0))
        elif e.dxftype() == "CIRCLE":
            out.append(Point(e.dxf.center.x, e.dxf.center.y).buffer(e.dxf.radius, 64))
    return out


def texts(fn, layer=None):
    doc = ezdxf.readfile(os.path.join(MECH, fn))
    return [(e.dxf.layer, e.dxf.insert.x, e.dxf.insert.y, e.dxf.text) for e in doc.modelspace()
            if e.dxftype() == "TEXT" and (layer is None or e.dxf.layer == layer)]
