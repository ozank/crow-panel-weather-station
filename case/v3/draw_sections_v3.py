#!/usr/bin/env python3
"""Dimensioned side sections of case v3, from case_v3.py.

    python3 draw_sections_v3.py      # out/sections_v3.png and .svg

Section A-A: horizontal cut through the middle (window, board, battery).
Section B-B: horizontal cut through the top row of magnets.
Front of the case at the top, fridge side at the bottom; left and right as seen from the front.
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPoly, Rectangle
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import case_v3 as C  # noqa: E402

WOOD = {"A": "#d9b98c", "B1": "#cfa977", "B2": "#c39b68"}
EDGE = "#6b4a1f"


def intervals(geom, y, x0=-60, x1=60):
    """x-intervals where a horizontal line at y lies inside geom."""
    g = geom.intersection(LineString([(x0, y), (x1, y)]))
    out = []
    for s in getattr(g, "geoms", [g]):
        if s.is_empty or s.geom_type != "LineString":
            continue
        xs = [c[0] for c in s.coords]
        out.append((min(xs), max(xs)))
    return sorted(out)


def build_bands(p, info):
    """(part, z0, z1, removed geometry) bands, z from the front face (0) to the back."""
    faces, _, _, _ = C.build(p)
    get = lambda part, face, op: next(g for n, g, d, _ in next(
        f for f in faces if f["part"] == part and f["face"] == face)["ops"] if n == op)
    win = get("A", "front", "WINDOW")
    bp = get("A", "back", "BOARD_POCKET")
    cav = get("B1", "back", "CAVITY")
    mags = get("B1", "back", "MAGNET")
    pins = get("B1", "back", "PIN") if info["pins"] else Point(999, 999).buffer(0.1)
    hold = get("B2", "front", "HOLDER_POCKET")
    ta, tb, tc = p["stock_a"], p["stock_b"], p["stock_c"]
    skin, mt, pd = p["skin"], p["mag_t"] + 0.1, p["pin_depth"]
    hp = info["hp_depth"]
    wd = skin + 0.4
    z = ta
    bands = [
        ("A", 0, skin, win),
        ("A", skin, wd, unary_union([win, bp])),
        ("A", wd, ta, bp),
    ]
    # B1: cavity through; magnets (3.1) and pins (4) from its back face
    cuts = sorted({0, tb - pd, tb - mt, tb})
    for a, b in zip(cuts[:-1], cuts[1:]):
        m = (a + b) / 2
        rem = [cav] + ([mags] if m > tb - mt else []) + ([pins] if m > tb - pd else [])
        bands.append(("B1", z + a, z + b, unary_union(rem)))
    z += tb
    # B2: holder pocket, magnets, pins from the front; magnets from the back
    ms = info["mag_stack"]
    cuts = sorted({0, ms, pd, hp, tc})
    for a, b in zip(cuts[:-1], cuts[1:]):
        m = (a + b) / 2
        rem = ([hold] if m < hp else []) + ([mags] if m < ms else []) + ([pins] if m < pd else [])
        bands.append(("B2", z + a, z + b, unary_union(rem) if rem else Point(999, 999).buffer(0.1)))
    return bands


def arrow_dim(ax, x1, y1, x2, y2, text, side=0, fs=10, color="#1f3b73", ext=None, tpos=0.5,
              rot=None):
    """Dimension line between two points with arrowheads and a centred label.
    ext: (dx, dy) extension lines from the measured points to the dimension line."""
    ax.annotate("", xy=(x1, y1), xytext=(x2, y2),
                arrowprops=dict(arrowstyle="<|-|>", color=color, lw=0.9, shrinkA=0, shrinkB=0,
                                mutation_scale=9))
    tx, ty = x1 + (x2 - x1) * tpos, y1 + (y2 - y1) * tpos
    vertical = abs(x2 - x1) < 1e-6
    if rot is None:
        rot = 90 if vertical else 0
    off = (-1.4, 0) if vertical and side <= 0 else (1.4, 0) if vertical else (0, 1.2 if side >= 0 else -1.2)
    ax.text(tx + off[0], ty + off[1], text, ha="center", va="center", fontsize=fs, color=color,
            rotation=rot, bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.9))


def ext_line(ax, x1, y1, x2, y2):
    ax.plot([x1, x2], [y1, y2], color="#1f3b73", lw=0.5, alpha=0.7)


def draw_section(ax, p, info, bands, y_cut, title, contents=True):
    W = info["W"]
    ax.set_title(title, fontsize=13, loc="left", pad=10, fontweight="bold")
    outer = info["outer"]
    solids = []
    for part, z0, z1, rem in bands:
        out_iv = intervals(outer, y_cut)
        rem_iv = intervals(rem, y_cut)
        # solid = outer minus removed, on this line
        solid = []
        for a, b in out_iv:
            cur = a
            for ra, rb in rem_iv:
                if rb <= cur or ra >= b:
                    continue
                if ra > cur:
                    solid.append((cur, ra))
                cur = max(cur, rb)
            if cur < b:
                solid.append((cur, b))
        for a, b in solid:
            ax.add_patch(Rectangle((a, z0), b - a, z1 - z0, fc=WOOD[part], ec="none"))
            # outline every solid piece; shared edges between bands of one part stay faint
            ax.plot([a, a], [z0, z1], color=EDGE, lw=0.8)
            ax.plot([b, b], [z0, z1], color=EDGE, lw=0.8)
        solids.append((part, z0, z1, solid))
    part_edges = {}
    for part, z0, z1, solid in solids:
        lo, hi = part_edges.get(part, (z0, z1))
        part_edges[part] = (min(lo, z0), max(hi, z1))
    for part, z0, z1, solid in solids:
        for zz in (z0, z1):
            if zz in part_edges[part]:      # top or bottom face of a part
                for a, b in solid:
                    ax.plot([a, b], [zz, zz], color=EDGE, lw=0.8)
    # window chamfer (cosmetic triangle cut at the front face)
    ch = p["win_chamfer"]
    wiv = intervals(info["window"], y_cut)
    for a, b in wiv:
        for x, s in ((a, -1), (b, 1)):
            ax.add_patch(MplPoly([(x, 0), (x + s * ch, 0), (x, ch)], fc="white", ec="none"))
    # magnets
    mt = p["mag_t"]
    for x, y in info["magnets"]:
        if abs(y - y_cut) < info["mr"]:
            half = (info["mr"] ** 2 - (y - y_cut) ** 2) ** 0.5 - 0.1
            zb1 = p["stock_a"] + p["stock_b"]
            zstack = info["D"] - p["mag_skin"]           # stacks rest on the bottom of the pocket
            for z0 in [zb1 - mt - 0.1] + [zstack - (k + 1) * mt for k in range(info["n_stack"])]:
                ax.add_patch(Rectangle((x - half, z0 + 0.05), 2 * half, mt - 0.1, fc="#9aa3ad",
                                       ec="#4b5563", lw=0.6))
    # contents
    if contents:
        za = p["skin"]
        bw = p["pcb_w"]
        ax.add_patch(Rectangle((-bw / 2 + 2, za), bw - 4, 1.4, fc="#e8e8e2", ec="#555", lw=0.5))
        ax.add_patch(Rectangle((-bw / 2, za + 1.4), bw, 1.4, fc="#1f6f45", ec="#123", lw=0.5))
        ax.add_patch(Rectangle((-bw / 2 + 4, za + 2.8), bw - 8, p["back_parts"], fc="none",
                               ec="#1f6f45", lw=0.6, ls=(0, (2, 2))))
        zh = p["stock_a"]
        hl, hh = p["holder_l"], p["holder_h"]
        ax.add_patch(Rectangle((-hl / 2, zh), hl, hh, fc="none", ec="#111", lw=1.0))
        ax.add_patch(Rectangle((-hl / 2, zh), 3.5, hh, fc="#222", ec="none"))
        ax.add_patch(Rectangle((hl / 2 - 3.5, zh), 3.5, hh, fc="#222", ec="none"))
        ax.add_patch(Rectangle((-hl / 2, zh), hl, 1.5, fc="#222", ec="none"))
        ax.add_patch(Rectangle((-32.5, zh + 1.5 + 0.2), 65, 18.4 - 1.5, fc="#9cc3e6", ec="#2b5c8a",
                               lw=0.6, alpha=0.85))
        ax.text(0, zh + 10, "18650 in holder\n77 × 21 × 19", ha="center", va="center", fontsize=9,
                color="#123")
        ax.text(0, za + 2.1, "board + e-paper", ha="center", va="center", fontsize=7.5, color="white")
    ax.set_aspect("equal")
    ax.axis("off")


def main():
    p = dict(C.PARAMS)
    faces, slabs, info, checks = C.build(p)
    bands = build_bands(p, info)
    W, D = info["W"], info["D"]
    ta, tb, tc = p["stock_a"], p["stock_b"], p["stock_c"]
    my = info["magnets"][1][1]

    fig, axes = plt.subplots(2, 1, figsize=(12, 12.5))
    ax = axes[0]
    draw_section(ax, p, info, bands, 0.0,
                 "Section A–A: through the middle (window, board, battery)")
    bp = info["board_pocket"].bounds
    hb = info["holder"].bounds
    wb = info["window"].bounds
    # labels for parts
    for name, z0, z1 in (("A", 0, ta), ("B1", ta, ta + tb), ("B2", ta + tb, D)):
        ax.text(-W / 2 - 13, (z0 + z1) / 2, name, ha="center", va="center", fontsize=13,
                fontweight="bold", color=EDGE)
    # right: part thicknesses + total
    xr = W / 2 + 4
    for z0, z1 in ((0, ta), (ta, ta + tb), (ta + tb, D)):
        ext_line(ax, W / 2, z1, xr + 9, z1)
        arrow_dim(ax, xr, z0, xr, z1, f"{z1 - z0:g}", side=1)
    ext_line(ax, W / 2, 0, xr + 9, 0)
    arrow_dim(ax, xr + 8, 0, xr + 8, D, f"{D:.1f}", side=1)
    # left: skin, board pocket, cavity, back wall
    xl = -W / 2 - 4
    hp = info["hp_depth"]
    arrow_dim(ax, -27.5, 0, -27.5, p["skin"], "", side=-1)
    ax.text(-30.5, -1.6, f"{p['skin']:g} skin", fontsize=9, color="#1f3b73", ha="center")
    arrow_dim(ax, -33.0, p["skin"], -33.0, ta, f"{ta - p['skin']:.1f}", side=1)
    arrow_dim(ax, -42, ta, -42, ta + tb + hp, f"{tb + hp:.1f} cavity", side=-1)
    ext_line(ax, -W / 2, D - p["back_wall"], xl - 1, D - p["back_wall"])
    arrow_dim(ax, xl, ta + tb, xl, ta + tb + hp, f"{hp:g}", side=-1)
    ax.text(xl - 2.2, D + 0.2, f"{p['back_wall']:g} wall", fontsize=9, color="#1f3b73", ha="right",
            va="center")
    # bottom: overall, window; top: holder pocket, board pocket
    arrow_dim(ax, -W / 2, -7.5, W / 2, -7.5, f"{W:.1f}", side=-1)
    ext_line(ax, -W / 2, 0, -W / 2, -8.5)
    ext_line(ax, W / 2, 0, W / 2, -8.5)
    arrow_dim(ax, wb[0], -3.8, wb[2], -3.8, f"window {wb[2] - wb[0]:.1f}  (+{p['win_chamfer']:g} chamfer)",
              side=-1, fs=9)
    ext_line(ax, wb[0], 0, wb[0], -4.6)
    ext_line(ax, wb[2], 0, wb[2], -4.6)
    arrow_dim(ax, hb[0], D + 3.5, hb[2], D + 3.5, f"holder pocket / cavity {hb[2] - hb[0]:.1f}", side=1, fs=9)
    ext_line(ax, hb[0], ta, hb[0], D + 4.3)
    ext_line(ax, hb[2], ta, hb[2], D + 4.3)
    arrow_dim(ax, bp[0], D + 7.5, bp[2], D + 7.5,
              f"board pocket {bp[2] - bp[0]:.1f}  (incl. {p['edge_relief']:g} dial notch, left)", side=1, fs=9)
    ext_line(ax, bp[0], ta, bp[0], D + 8.3)
    ext_line(ax, bp[2], ta, bp[2], D + 8.3)
    ax.text(0, D + 11.5, "fridge side", ha="center", fontsize=10, color="#555", style="italic")
    ax.text(0, -11.5, "front (screen)", ha="center", fontsize=10, color="#555", style="italic")
    for x0, x1 in ((hb[0], bp[0]), (bp[2], hb[2])):
        ax.text((x0 + x1) / 2, ta - 0.9, f"shoulder\n{x1 - x0:.1f}", ha="center", va="bottom",
                fontsize=7.5, color="#1f3b73", linespacing=0.95)
    ax.set_xlim(-W / 2 - 18, W / 2 + 22)
    ax.set_ylim(D + 14, -14)

    ax = axes[1]
    draw_section(ax, p, info, bands, my,
                 f"Section B–B: through the top magnets ({my:.1f} mm above centre)", contents=False)
    mx = info["magnets"][3][0]
    mr = info["mr"]
    for name, z0, z1 in (("A", 0, ta), ("B1", ta, ta + tb), ("B2", ta + tb, D)):
        ax.text(-W / 2 - 13, (z0 + z1) / 2, name, ha="center", va="center", fontsize=13,
                fontweight="bold", color=EDGE)
    mt = p["mag_t"] + 0.1
    zb1 = ta + tb
    ms = info["mag_stack"]
    xr = W / 2 + 4
    arrow_dim(ax, xr, zb1 - mt, xr, zb1, f"{mt:.1f}", side=1)
    arrow_dim(ax, xr, zb1, xr, zb1 + ms, f"{ms:.1f}", side=1)
    if info["mag_recess"] > 0.05:
        ax.text(-W / 2 + 13.5, zb1 + info["mag_recess"] / 2, f"← {info['mag_recess']:.1f} gap",
                fontsize=8, color="#1f3b73", va="center", ha="left")
    arrow_dim(ax, xr, zb1 + ms, xr, D, "", side=1)
    ax.text(xr + 1.6, D + 1.6, f"{p['mag_skin']:g} skin", fontsize=9, color="#1f3b73", ha="left")
    for z in (zb1 - mt, zb1, zb1 + ms, D):
        ext_line(ax, W / 2, z, xr + 1, z)
    arrow_dim(ax, mx - mr, ta - 3.2, mx + mr, ta - 3.2, f"Ø{2 * mr:.1f}", side=-1, fs=9)
    ext_line(ax, mx - mr, zb1 - mt, mx - mr, ta - 4)
    ext_line(ax, mx + mr, zb1 - mt, mx + mr, ta - 4)
    arrow_dim(ax, -mx, D + 3.5, mx, D + 3.5, f"magnet centres {2 * mx:.1f}", side=1, fs=9)
    ext_line(ax, -mx, D, -mx, D + 4.3)
    ext_line(ax, mx, D, mx, D + 4.3)
    relief_x = [x for x in (-31.6 + 1.5875, 31.6 - 1.5875)]
    for rx in relief_x:
        ax.annotate("", xy=(rx, ta + 2), xytext=(rx * 0.72, ta - 4.5),
                    arrowprops=dict(arrowstyle="->", color="#555", lw=0.7))
    ax.text(0, ta - 4.5, "corner reliefs (dog-bones) of the board pocket and cavity",
            ha="center", va="center", fontsize=8.5, color="#555")
    ax.text(0, D + 13,
            f"magnets Ø{p['mag_d']:g} × {p['mag_t']:g}: 1 in B1's back + a stack of {info['n_stack']} in B2 per corner "
            f"({4 * (1 + info['n_stack'])} total); B2's back face is not machined\n"
            f"corner centres ±{mx:.1f} × ±{my:.1f} mm\n"
            f"dowel pins Ø{p['pin_d']:g}: {p['pin_depth']:g} deep in B1 back and B2 front, "
            f"at ({info['pins'][0][0]:+.1f}, {info['pins'][0][1]:+.1f}) and "
            f"({info['pins'][1][0]:+.1f}, {info['pins'][1][1]:+.1f})",
            ha="center", va="center", fontsize=8.5, color="#333",
            bbox=dict(fc="white", ec="#bbb", pad=3))
    ax.text(0, D + 7.5, "fridge side", ha="center", fontsize=10, color="#555", style="italic")
    ax.text(0, -3.5, "front", ha="center", fontsize=10, color="#555", style="italic")
    ax.set_xlim(-W / 2 - 18, W / 2 + 22)
    ax.set_ylim(D + 18, -6)

    fig.suptitle(f"Case v3 — side sections, {W:.1f} × {info['H']:.1f} × {D:.1f} mm (all mm)\n"
                 "front at the top, fridge at the bottom; left and right as seen from the front",
                 fontsize=13, y=0.995)
    fig.tight_layout()
    out = HERE / "out"
    fig.savefig(out / "sections_v3.png", dpi=170)
    fig.savefig(out / "sections_v3.svg")
    print("wrote", out / "sections_v3.png")


if __name__ == "__main__":
    main()
