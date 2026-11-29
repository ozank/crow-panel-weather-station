#!/usr/bin/env python3
"""STEP models of case v3, built from the same parameters as case_v3.py.

    pip install cadquery
    python3 cad_v3.py          # writes out/cad/*.step

Holes, magnet pockets, pins and dog-bones are true cylinders, so the models measure
properly in Fusion, FreeCAD or SolidWorks. Each part is modelled with its front face
up (+Z) and its back face on Z = 0. In the assembly, B2's back (fridge side) is on
Z = 0 and the front of A is on top. X right, Y up, as seen from the front.
"""

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import case_v3 as C  # noqa: E402


def prism(poly, z0, z1):
    """Extrude a shapely polygon (no holes) between z0 and z1."""
    pts = list(poly.exterior.coords)[:-1]
    return (cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0))


def cylinders(centres, r, z0, z1):
    wp = cq.Workplane("XY").workplane(offset=z0).pushPoints(centres).circle(r)
    return wp.extrude(z1 - z0)


def rounded_box(w, h, r, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).rect(w, h).extrude(z1 - z0)
            .edges("|Z").fillet(r))


def build(p):
    faces, slabs, info, checks = C.build(p)
    W, H = info["W"], info["H"]
    br = info["bone_r"]
    mr = info["mr"]
    eps = 0.01                                  # cutters overshoot faces a little
    mt = p["mag_t"] + 0.1

    def blank(t):
        return rounded_box(W, H, p["corner_r"], 0, t)

    # ---- A: window from the front, board pocket from the back ----
    ta = p["stock_a"]
    a = blank(ta)
    wcx, wcy = info["win_c"]
    win = (cq.Workplane("XY").workplane(offset=ta - p["skin"] - 0.4).center(wcx, wcy)
           .rect(p["win_w"], p["win_h"]).extrude(p["skin"] + 0.4 + eps)
           .edges("|Z").fillet(info["win_r"]))
    a = a.cut(win)
    pocket = prism(info["board_pocket"], -eps, ta - p["skin"])
    pocket = pocket.union(cylinders(info["bp_bones"], br, -eps, ta - p["skin"]))
    a = a.cut(pocket)
    if p["win_chamfer"] > 0:
        x0, y0 = wcx - p["win_w"] / 2, wcy - p["win_h"] / 2
        sel = cq.selectors.BoxSelector((x0 - 0.5, y0 - 0.5, ta - 0.01),
                                       (x0 + p["win_w"] + 0.5, y0 + p["win_h"] + 0.5, ta + 0.01))
        try:
            a = a.edges(sel).chamfer(p["win_chamfer"])
        except Exception as e:                  # chamfer is cosmetic; keep the part
            print("  note: window chamfer skipped:", e)

    # ---- B1: cavity through, magnets and pins in the back face ----
    tb = p["stock_b"]
    b1 = blank(tb)
    cav = prism(info["cavity"], -eps, tb + eps)
    cav = cav.union(cylinders(info["bp_bones"] + info["tbones"], br, -eps, tb + eps))
    b1 = b1.cut(cav)
    b1 = b1.cut(cylinders(info["magnets"], mr, -eps, mt))
    if info["pins"]:
        b1 = b1.cut(cylinders(info["pins"], p["pin_d"] / 2, -eps, p["pin_depth"]))

    # ---- B2: everything from the front; back face untouched ----
    tc = p["stock_c"]
    hp = info["hp_depth"]
    b2 = blank(tc)
    hold = prism(info["holder"], tc - hp, tc + eps)
    hold = hold.union(cylinders(info["tbones"], br, tc - hp, tc + eps))
    b2 = b2.cut(hold)
    b2 = b2.cut(cylinders(info["magnets"], mr, tc - info["mag_stack"], tc + eps))
    if info["pins"]:
        b2 = b2.cut(cylinders(info["pins"], p["pin_d"] / 2, tc - p["pin_depth"], tc + eps))

    # dowel pins (for the assembly): glued 4 mm into B2, 3 mm into B1
    dowels = cylinders(info["pins"], p["pin_d"] / 2 - 0.05, tc - p["pin_depth"] + 0.2, tc + 3.0) \
        if info["pins"] else None
    return {"A": (a, ta), "B1": (b1, tb), "B2": (b2, tc)}, dowels, info


def main():
    p = dict(C.PARAMS)
    for arg in sys.argv[1:]:
        k, _, v = arg.partition("=")
        p[k] = float(v)
    parts, dowels, info = build(p)
    out = HERE / "out" / "cad"
    out.mkdir(parents=True, exist_ok=True)
    for name, (solid, t) in parts.items():
        cq.exporters.export(solid, str(out / f"part_{name}.step"))
        cq.exporters.export(solid, str(out / f"part_{name}.stl"), tolerance=0.02, angularTolerance=0.1)

    # assembly: B2 on Z = 0 (fridge), then B1, then A on top
    assy = cq.Assembly(name="case_v3")
    z = 0.0
    colours = {"A": (0.80, 0.62, 0.40), "B1": (0.74, 0.55, 0.34), "B2": (0.68, 0.50, 0.30)}
    for name in ("B2", "B1", "A"):
        solid, t = parts[name]
        assy.add(solid, name=name, loc=cq.Location((0, 0, z)), color=cq.Color(*colours[name], 1))
        z += t
    if dowels is not None:
        assy.add(dowels, name="dowels", color=cq.Color(0.9, 0.8, 0.6, 1))
    assy.save(str(out / "assembly_v3.step"))
    print(f"wrote {out}: part_A/B1/B2 .step and .stl, assembly_v3.step "
          f"({info['W']:.1f} x {info['H']:.1f} x {z:.1f} mm)")


if __name__ == "__main__":
    main()
