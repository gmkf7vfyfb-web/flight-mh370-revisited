
# variants_nov24.py -- executed inside a session where U = search_update_atsb (imported), S, PL, J are defined.
import numpy as np, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch, Rectangle
from matplotlib.lines import Line2D
from matplotlib.path import Path as MPath
from matplotlib.legend_handler import HandlerTuple
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

MM = U.MM; WID_MM = 127.0
GAP_MM = 6.4          # distance from the axes bottom to the top of the legend: tick labels (3.9 mm) plus about one character (2.3 mm at 6.6 pt)
ROWH = 3.7            # legend row height, mm
FS = 6.6

def _layer_geom(path):
    polys = [Polygon(q).buffer(0) for q in path.to_polygons(closed_only=True)]
    g = polys[0]
    for q in polys[1:]: g = g.symmetric_difference(q)
    return g
def _geom_path(g):
    verts, codes = [], []
    for p in (g.geoms if hasattr(g, "geoms") else [g]):
        p = orient(p, 1.0)
        for ring in [p.exterior] + list(p.interiors):
            xy = np.asarray(ring.coords); verts.append(xy); codes.append([MPath.MOVETO] + [MPath.LINETO]*(len(xy)-2) + [MPath.CLOSEPOLY])
    return MPath(np.concatenate(verts), np.concatenate(codes))
SEARCHED_GEOM = unary_union([_layer_geom(U.S.LAYERS[k]) for k in ("p2", "bf", "oi2018", "oi2025")]).buffer(0)
SEARCHED_PATH = _geom_path(SEARCHED_GEOM)

def searched_white(ax):
    """All searched ground (ATSB, Bluefin-21, Ocean Infinity 2018, Ocean Infinity 2025-26) as one plain white area with a thin outline."""
    ax.add_patch(PathPatch(SEARCHED_PATH, fc="white", ec="0.2", lw=0.45, zorder=3))

def planned_line(ax, color="black", halo=False, arc=True, dotted=False, solid_thin=False):
    ls = (0, (1, 1.7)) if dotted else ((0, ()) if solid_thin else (0, (3, 1.6))); lw = 1.5 if dotted else (0.45 if solid_thin else 1.1)   # 0.45 pt is the weight of the search-area outlines
    if halo: ax.add_patch(PathPatch(S.PLANNED, fc="none", ec="white", lw=2.6, zorder=7))
    ax.add_patch(PathPatch(S.PLANNED, fc="none", ec=color, lw=lw, ls=ls, zorder=8))
    if arc: ax.plot(S.LO7, S.merc(S.LA7), color="black", lw=0.8, zorder=9)

def draw_unsdens2(ax, D, searched="hatch", planned="black"):
    pu, _ = U.PU[D]
    for sh, col, lw in ((0.99, "#dcdcdc", 0.35), (0.90, "#a8a8a8", 0.5), (0.50, "#555555", 0.7)):
        k, _ = S.kept(pu, sh); d2 = np.where(k, pu, 0.0); lev = S.level(pu, sh)
        ax.contourf(S.gxc, S.YC, d2, levels=[lev, pu.max()*1.01], colors=[col], zorder=1); ax.contour(S.gxc, S.YC, d2, levels=[lev], colors=["#1a1a1a"], linewidths=lw, zorder=2)
    (U.searched_layers if searched == "hatch" else searched_white)(ax)
    planned_line(ax, color=("white" if planned in ("white", "whitedot", "whitesolid") else "black"), halo=(planned == "halo"), dotted=(planned == "whitedot"), solid_thin=(planned == "whitesolid"))

def draw_blocks2(ax, D, blocks, searched="hatch", planned="black", min_rad=0.0):
    pu, _ = U.PU[D]; k, _ = S.kept(pu, 0.99)
    ax.contourf(S.gxc, S.YC, np.where(k, pu, 0.0), levels=[S.level(pu, 0.99), pu.max()*1.01], colors=["#e4e4e4"], zorder=1)
    (U.searched_layers if searched == "hatch" else searched_white)(ax)
    planned_line(ax, color=("white" if planned in ("white", "whitedot", "whitesolid") else "black"), halo=(planned == "halo"), dotted=(planned == "whitedot"), solid_thin=(planned == "whitesolid"))
    for b in blocks:
        bp = U.grid_path(b["mask"]); ax.add_patch(PathPatch(bp, fc="none", ec="white", lw=2.8, zorder=10)); ax.add_patch(PathPatch(bp, fc="none", ec="black", lw=1.3, zorder=11))
        ys, xs = np.where(b["mask"]); b["cx"], b["cy"] = float(np.mean(S.gxc[xs])), S.merc(float(np.mean(S.gyc[ys])))
    place_labels2(ax, blocks, min_rad=min_rad)

def place_labels2(ax, blocks, min_rad=0.0):
    placed = []; xl, yl = U.XLW, (S.merc(U.YLW[0]), S.merc(U.YLW[1])); ang = np.deg2rad(np.arange(0, 360, 30))
    for b in blocks:
        cx, cy = b["cx"], b["cy"]; choice = (cx, cy, 0.0)
        for rad in ([0.0] if min_rad == 0 else []) + [r for r in (0.9, 1.3, 1.8, 2.4, 3.0) if r >= min_rad]:
            cands = [(cx+rad*np.cos(a_), cy+rad*np.sin(a_)) for a_ in (ang if rad > 0 else [0.0])]
            ok = [(x, y) for x, y in cands if xl[0]+0.5 < x < xl[1]-0.5 and yl[0]+0.5 < y < yl[1]-0.5 and all(np.hypot(x-px, y-py) >= 1.0 for px, py in placed)]
            if ok: choice = (ok[0][0], ok[0][1], rad); break
        x, y, rad = choice; placed.append((x, y))
        if rad > 0: ax.plot([cx, x], [cy, y], color="black", lw=0.5, zorder=12)
        ax.text(x, y, str(b["rank"]), fontsize=7, ha="center", va="center", zorder=13, bbox=dict(boxstyle="circle,pad=0.12", fc="white", ec="black", lw=0.6))

def draw_rows(fig, rows, W, H, y_top_mm, hw=6.0, gap_item=4.0, gap_hl=1.3):
    r = fig.canvas.get_renderer()
    def tw(s):
        t = fig.text(0, 0, s, fontsize=FS); bb = t.get_window_extent(r); t.remove(); return bb.width/fig.dpi*25.4
    widths = []
    for ri, row in enumerate(rows):
        items = [(it, tw(it[-1])) for it in row]
        total = sum(w + (hw + gap_hl if it[0] != "label" else 0) for it, w in items) + gap_item*(len(items)-1); widths.append(total)
        x = (W - total)/2; y = y_top_mm - ROWH*(ri + 0.5)
        for it, w in items:
            kind = it[0]
            if kind == "label":
                fig.text(x/W, y/H, it[1], fontsize=FS, ha="left", va="center"); x += w + gap_item; continue
            props = it[1]
            if kind == "patch":
                fig.add_artist(Rectangle((x/W, (y-1.25)/H), hw/W, 2.5/H, transform=fig.transFigure, fc=props.get("fc", "white"), ec=props.get("ec", "0.2"), lw=props.get("lw", 0.45), hatch=props.get("hatch")))
            elif kind == "line":
                fig.add_artist(Line2D([x/W, (x+hw)/W], [y/H, y/H], transform=fig.transFigure, color=props["color"], lw=props["lw"], ls=props.get("ls", "-")))
            elif kind == "whiteline":
                fig.add_artist(Rectangle((x/W, (y-1.25)/H), hw/W, 2.5/H, transform=fig.transFigure, fc="0.45", ec="none"))
                fig.add_artist(Line2D([x/W, (x+hw)/W], [y/H, y/H], transform=fig.transFigure, color="white", lw=props["lw"], ls=props.get("ls", "-")))
            fig.text((x+hw+gap_hl)/W, y/H, it[-1], fontsize=FS, ha="left", va="center"); x += hw + gap_hl + w + gap_item
    assert max(widths) < W - 3.0, ("legend row too wide", widths)
    return widths

def make_fig(draw2, Ds, legend, xl=None, yl=None):
    """legend: ('rows', rows) for the compact drawer or ('long', handles, labels, handler_map)."""
    xl = xl or U.XLW; yl = yl or U.YLW
    xr = xl[1]-xl[0]; yr = S.merc(yl[1])-S.merc(yl[0]); aw = 52.0; ah = aw*yr/xr
    if legend[0] == "rows": legH = ROWH*len(legend[1])
    else: legH = 2.91*int(np.ceil(len(legend[1])/2)) + 0.6
    ab = 1.0 + legH + GAP_MM; Hmm = ab + ah + 3.8
    fig = plt.figure(figsize=(WID_MM*MM, Hmm*MM))
    a1 = U.axmm(fig, 10.5, ab, aw, ah); a2 = U.axmm(fig, 10.5+aw+9, ab, aw, ah)
    for ax, D in ((a1, Ds[0]), (a2, Ds[1])):
        U.grid(ax, xl, yl); draw2(ax, D); U.finish_axes(ax, xl, yl, xstep=4)
    a2.set_yticklabels([]); J.letter(a1, "(a)", dx=-0.01, dy=1.01); J.letter(a2, "(b)", dx=-0.01, dy=1.01)
    if legend[0] == "rows": draw_rows(fig, legend[1], WID_MM, Hmm, y_top_mm=1.0+legH)
    else:
        _, handles, labels, hmap = legend
        fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, fontsize=FS, bbox_to_anchor=(0.5, (ab-GAP_MM)/Hmm), borderpad=0, borderaxespad=0, columnspacing=1.2, handlelength=2.6, labelspacing=0.25, handler_map=hmap)
    return fig

def long_legend(base_handles, planned="black"):
    handles = list(base_handles); labels = [h.get_label() for h in handles]; hmap = {}
    if planned == "white":
        for i, h in enumerate(handles):
            if labels[i].startswith("Planned Ocean Infinity"):
                handles[i] = (Patch(fc="0.45", ec="none"), Line2D([], [], color="white", lw=1.1, ls=(0, (3, 1.6)))); hmap = {tuple: HandlerTuple(ndivide=1, pad=0)}
    return ("long", handles, labels, hmap)
