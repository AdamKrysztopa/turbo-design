"""Shared plumbing for the v2 (HECC campaign) map figures.

    figv2_map_measured_vs_model.py
    figv2_station_residual.py
    figv2_station_summary.py

ALL THREE read ONE file and nothing else:

    docs/new-nasa-data/scorecard/scorecard-data.json

which is the scorecard's own payload, built by my_scripts/scorecard_data.py from
my_scripts/outputs/results.jsonl. Reading the scorecard's payload -- rather than
re-deriving the campaign from the archive -- is deliberate: the figures in the paper
and the views in the scorecard are then the SAME numbers by construction, and there is
exactly one place a row can be selected or filtered.

NOTHING HERE IS TYPED. Every value rendered in the three figures is read out of that
payload at run time; the row counts, speed buckets, mass-flow range and residual
statistics in the footers are computed, not transcribed.

STEADY ROWS: the payload is already steady-only. scorecard_data.py records the flag it
used (`steady.flag`), and this module ASSERTS it is the DFLAG=1 whitelist and that the
payload claims `steady.all`. UFLAG is campaign-correlated, NOT a settling flag
(CLAUDE.md rule 7b), and is never consulted here. If the upstream selection rule ever
changes, these figures fail loudly instead of quietly drawing transient points.

HULLS: monotone-chain convex hull, a straight port of convexHull() in
docs/new-nasa-data/scorecard/app.js. The hull is the outline of the extreme points
ACTUALLY REACHED. It is never smoothed, never extrapolated, never closed toward
completeness. A small dashed model blob inside a big solid measured one is the finding.

COLOUR: shaft speed is an ORDERED quantity, so it gets a SEQUENTIAL single-hue ramp
(light = 70 % Nc, dark = 105 % Nc), not a categorical wheel -- seven categorical hues
cannot clear the all-pairs colourblind gate in a scatter, and an ordered ramp is the
honest encoding anyway. Colour is never the only cue: speedlines are DIRECT-LABELLED,
and measured-vs-model is carried by MARKER (filled disc vs open ring), which survives
greyscale, print and every form of colour-vision deficiency.
"""

from __future__ import annotations

import json
import textwrap
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_hex

REPO = Path(__file__).resolve().parents[2]
DATA_PATH = REPO / "docs" / "new-nasa-data" / "scorecard" / "scorecard-data.json"
OUT = REPO / "docs" / "paper" / "v2" / "tex" / "figures"

# The build these figures are about. The maintainer's two scorecard views are both the
# HECC VANED build at the 12 mil exit clearance -- the campaign's reference hardware.
HARDWARE_KEY = "vaned_12mil"

# Roles, fixed regardless of speed, exactly as the scorecard assigns them
# (docs/new-nasa-data/scorecard.html: .hull-measured / .hull-model).
INK = "#0b0b0b"
INK_2 = "#52514e"
INK_MUTED = "#87867f"
HULL_MEASURED = "#52514e"  # --text-secondary : neutral, solid
HULL_MODEL = "#e34948"  # --series-8       : red, dashed
GRID = "#e6e6e3"


def style() -> None:
    """Print-quality defaults: sans-serif, thin recessive rules, no chart junk.

    Sizes are chosen for a figure dropped in at ~\\textwidth in an 11 pt article with
    1 in margins (a 6.5 in text block). The generators emit figures ~7 in wide, so the
    LaTeX scale factor is ~0.93 and the smallest type here (6.6 pt) lands at ~6.1 pt on
    the page -- at the legibility floor, not under it.
    """
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Helvetica", "Arial"],
            "font.size": 8.0,
            "axes.titlesize": 8.6,
            "axes.labelsize": 8.0,
            "xtick.labelsize": 7.2,
            "ytick.labelsize": 7.2,
            "legend.fontsize": 6.9,
            "axes.linewidth": 0.7,
            "axes.edgecolor": INK_2,
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": INK_2,
            "ytick.color": INK_2,
            "xtick.major.width": 0.7,
            "ytick.major.width": 0.7,
            "xtick.major.size": 2.6,
            "ytick.major.size": 2.6,
            "grid.color": GRID,
            "grid.linewidth": 0.6,
            "legend.frameon": False,
            "figure.dpi": 110,
            "savefig.dpi": 400,
            "pdf.fonttype": 42,  # embed TrueType, not Type 3 -- LaTeX/print safe
            "ps.fonttype": 42,
        }
    )


def load() -> dict[str, Any]:
    """Load the scorecard payload and REFUSE it unless it is the steady-only set."""
    if not DATA_PATH.exists():
        raise SystemExit(
            f"missing {DATA_PATH}\n"
            "  regenerate it with:  uv run python my_scripts/scorecard_data.py"
        )
    data = json.loads(DATA_PATH.read_text())

    steady = data.get("steady") or {}
    if steady.get("flag") != "DFLAG=1" or not steady.get("all"):
        raise SystemExit(
            "REFUSING TO PLOT: the payload does not declare the DFLAG=1 steady whitelist.\n"
            f"  steady = {steady!r}\n"
            "  CLAUDE.md rule 7b: only settled rows may be validated, and UFLAG is campaign,\n"
            "  NOT settling. Fix the selection in my_scripts/scorecard_data.py, not here."
        )
    return data


def rows(data: dict[str, Any], hardware_key: str = HARDWARE_KEY) -> list[dict[str, Any]]:
    """The scored rows for one build, in the payload's own order.

    This mirrors app.js drawOneMap(): filter map_points by hardware_key, with no
    speed/clearance/architecture filter applied (the scorecard's filters all default to
    everything selected). Only converged rows carry a model value, and the model hull in
    app.js is built from converged rows only -- the payload happens to be all-converged,
    which is asserted rather than assumed.
    """
    sel = [p for p in data["map_points"] if p["hardware_key"] == hardware_key]
    if not sel:
        raise SystemExit(f"no map_points for hardware_key={hardware_key!r}")
    bad = sorted({p["status"] for p in sel} - {"converged"})
    if bad:
        raise SystemExit(
            f"REFUSING TO PLOT: non-converged rows present ({bad}). The model hull must be\n"
            "  built from converged rows only (app.js line 226); add the filter before drawing."
        )
    return sel


def channel(data: dict[str, Any], row: dict[str, Any], name: str) -> dict[str, Any]:
    """One station channel for one row, out of the payload's per-case channel block."""
    ch = data["cases"][row["case_id"]]["channels"]
    if name not in ch:
        raise SystemExit(f"channel {name!r} absent from case {row['case_id']!r}")
    return ch[name]


def speed_buckets(sel: list[dict[str, Any]]) -> list[float]:
    """The speed buckets actually present in the drawn rows -- computed, not assumed."""
    return sorted({p["speed_bucket"] for p in sel if p["speed_bucket"] is not None})


def speed_ramp(buckets: list[float]) -> dict[float, str]:
    """Sequential single-hue ramp, light (slowest) -> dark (fastest).

    The lower end is clipped at 0.38 so even the palest step clears 3:1 against white;
    the upper end stops short of black so the darkest speedline still reads as blue.
    """
    n = max(len(buckets), 2)
    return {
        b: to_hex(plt.get_cmap("Blues")(0.38 + 0.56 * i / (n - 1))) for i, b in enumerate(buckets)
    }


def convex_hull(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Monotone-chain convex hull -- a port of convexHull() in app.js.

    The ENVELOPE IS THE OUTLINE OF THE EXTREME POINTS, computed from them. It is not a
    fit, not a spline, not padded outward. If the model reached fewer corners of the map
    than the rig did, the model's hull is smaller, and it is drawn smaller.
    """
    p = sorted(set(pts))
    if len(p) <= 2:
        return p

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: list[tuple[float, float]] = []
    for q in p:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    upper: list[tuple[float, float]] = []
    for q in reversed(p):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    return lower[:-1] + upper[:-1]


# --------------------------------------------------------------- the envelope error metric
#
# THE ENVELOPES ALREADY EXIST; THIS IS THEIR SCALAR ERROR.
#
# Two hulls are drawn on every map panel -- the region the RIG reached and the region the
# MODEL reached. Until now the comparison was left to the eye. IoU = |A n B| / |A u B| is
# the scalar version of exactly what the eye is doing, and it is the right one here because
# it punishes BOTH failure directions with one number:
#
#   UNDER-COVERAGE  the model hull is smaller -- the model refuses flows the rig reached;
#   OVER-REACH      the model hull spills into a region the rig never visited.
#
# An area ratio, or a droop-deficit column, sees neither: a model hull of exactly the right
# AREA sitting in the WRONG PLACE scores 1.00 on an area ratio and near 0 here. IoU is also
# scale-free and bounded [0, 1], so vaned and vaneless -- and panel TPR30 against panel
# TPR70 -- are on one comparable scale without any normalising constant being chosen.
#
# IT RECORDS. There is no threshold in this module and none in the figure that uses it.
# Whether an IoU is "good" is a human judgement against a pre-registered outcome.
#
# THE FRAME. IoU is a ratio of areas in the plane it is computed in, so the plane must be
# stated. `hull_iou` normalises BOTH hulls into the MEASURED hull's bounding box, i.e. the
# measured data defines the frame. Note honestly what that does and does not buy: IoU is
# invariant under ANY affine map applied to both polygons, so this normalisation cannot
# change the number (tests/unit/test_iou_metric.py asserts exactly that). It pins the frame
# to the data rather than to the plotting units, so a reader who works in lbm/s instead of
# kg/s recovers the same value -- a reproducibility guarantee, not a correction.


def polygon_area(poly: list[tuple[float, float]]) -> float:
    """Absolute shoelace area. Orientation-blind: a hull is a region, not a direction."""
    if len(poly) < 3:
        return 0.0
    s = 0.0
    for i, (x1, y1) in enumerate(poly):
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def _ccw(poly: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Orient a polygon counter-clockwise (positive signed area)."""
    s = 0.0
    for i, (x1, y1) in enumerate(poly):
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return poly if s >= 0.0 else list(reversed(poly))


def polygon_intersection_area(a: list[tuple[float, float]], b: list[tuple[float, float]]) -> float:
    """Area of the intersection of two CONVEX polygons (Sutherland-Hodgman clipping).

    Convexity is not an assumption we are sneaking in: the only polygons this project
    feeds it are convex hulls, by construction. Degenerate input (fewer than 3 vertices,
    or collinear points) has zero area and is returned as 0.0 rather than raising --
    a speedline with two settled rows is a real thing in this archive.
    """
    if len(a) < 3 or len(b) < 3:
        return 0.0
    subject = _ccw(list(a))
    clip = _ccw(list(b))

    for i, cp1 in enumerate(clip):
        cp2 = clip[(i + 1) % len(clip)]
        ex, ey = cp2[0] - cp1[0], cp2[1] - cp1[1]

        def inside(p, cp1=cp1, ex=ex, ey=ey):
            # >= 0 keeps points ON the edge: touching hulls intersect in zero area, not
            # in a negative one.
            return ex * (p[1] - cp1[1]) - ey * (p[0] - cp1[0]) >= 0.0

        out: list[tuple[float, float]] = []
        if not subject:
            return 0.0
        s = subject[-1]
        for e in subject:
            if inside(e):
                if not inside(s):
                    out.append(_edge_cross(s, e, cp1, cp2))
                out.append(e)
            elif inside(s):
                out.append(_edge_cross(s, e, cp1, cp2))
            s = e
        subject = out
    return polygon_area(subject)


def _edge_cross(s, e, cp1, cp2) -> tuple[float, float]:
    """Intersection of segment s->e with the infinite line cp1->cp2."""
    dcx, dcy = cp1[0] - cp2[0], cp1[1] - cp2[1]
    dpx, dpy = s[0] - e[0], s[1] - e[1]
    n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
    n2 = s[0] * e[1] - s[1] * e[0]
    den = dcx * dpy - dcy * dpx
    if den == 0.0:  # parallel -- keep the endpoint rather than divide by zero
        return e
    return ((n1 * dpx - n2 * dcx) / den, (n1 * dpy - n2 * dcy) / den)


def iou(a: list[tuple[float, float]], b: list[tuple[float, float]]) -> float:
    """|A n B| / |A u B| for two convex polygons. Bounded [0, 1]; 0 for degenerate input.

    Symmetric by construction. Invariant under any affine map applied to BOTH polygons,
    because intersection and union areas both pick up the same |det| factor.
    """
    inter = polygon_intersection_area(a, b)
    union = polygon_area(a) + polygon_area(b) - inter
    if union <= 0.0:
        return 0.0
    return inter / union


def normalise_to_bbox(
    pts: list[tuple[float, float]], reference: list[tuple[float, float]]
) -> list[tuple[float, float]]:
    """Map `pts` into the frame in which `reference`'s bounding box is the unit square.

    The reference is always the MEASURED point set: the rig's own extent defines the
    frame, and the model is measured against it. Returns [] if the reference collapses
    on either axis (a speedline at a single flow, or at a single pressure ratio).
    """
    if not reference:
        return []
    xs = [p[0] for p in reference]
    ys = [p[1] for p in reference]
    dx, dy = max(xs) - min(xs), max(ys) - min(ys)
    if dx <= 0.0 or dy <= 0.0:
        return []
    return [((p[0] - min(xs)) / dx, (p[1] - min(ys)) / dy) for p in pts]


def hull_iou(measured: list[tuple[float, float]], model: list[tuple[float, float]]) -> float:
    """IoU of the measured and model CONVEX HULLS, in the measured hull's bbox frame.

    This is the entry point the figures use. Hulls are built by the same monotone-chain
    routine the scorecard draws with, so the number reported is the number plotted --
    there is no second, kinder hull anywhere.
    """
    hm = convex_hull(list(measured))
    hx = convex_hull(list(model))
    ref = normalise_to_bbox(hm, hm)
    if not ref:
        return 0.0
    return iou(ref, normalise_to_bbox(hx, hm))


def draw_hull(ax, pts, color, dashed: bool, zorder: int) -> None:
    """Draw a hull as an outline (+ a whisper of fill). Never closed toward completeness."""
    hull = convex_hull(pts)
    if len(hull) < 2:
        return
    style_kw = dict(
        color=color,
        lw=1.15,
        zorder=zorder,
        ls=(0, (5.0, 3.0)) if dashed else "solid",
        solid_capstyle="round",
    )
    if len(hull) == 2:
        ax.plot([hull[0][0], hull[1][0]], [hull[0][1], hull[1][1]], **style_kw)
        return
    ax.fill(
        [q[0] for q in hull],
        [q[1] for q in hull],
        facecolor=color,
        alpha=0.055,
        edgecolor="none",
        zorder=zorder - 1,
    )
    closed = hull + [hull[0]]
    ax.plot([q[0] for q in closed], [q[1] for q in closed], **style_kw)


def tidy(ax, xgrid: bool = False) -> None:
    """Recessive frame: two spines, horizontal grid only, grid behind the data."""
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="both" if xgrid else "y", zorder=0)
    ax.set_axisbelow(True)


def provenance(fig, extra: str, y: float = -0.012, width: int = 132) -> None:
    """Footer: where every number on the figure came from. Rendered under the axes.

    The text is HARD-WRAPPED before it is drawn. A footer longer than the figure is not
    merely ugly: savefig(bbox_inches="tight") grows the canvas to contain it, which
    shrinks the axes and pads the figure with white space -- so an unwrapped footer
    silently degrades every panel above it. Wrap width is in characters at 6.6 pt, which
    is about a 7 in measure; each explicit "\\n" starts a new wrapped paragraph.
    """
    wrapped = "\n".join(
        "\n".join(textwrap.wrap(para, width=width)) if para.strip() else ""
        for para in extra.split("\n")
    )
    fig.text(
        0.5,
        y,
        wrapped,
        ha="center",
        va="top",
        fontsize=6.6,
        color=INK_MUTED,
        linespacing=1.55,
    )


def save(fig, stem: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pdf, png = OUT / f"{stem}.pdf", OUT / f"{stem}.png"
    fig.savefig(pdf, bbox_inches="tight", metadata={"CreationDate": None})
    fig.savefig(png, bbox_inches="tight")
    print(f"wrote {pdf}")
    print(f"wrote {png}")
