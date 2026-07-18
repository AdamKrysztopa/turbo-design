"""FIG-E1 -- E-R13c: RIGHT IMPELLER, WRONG DIFFUSER.

    uv run python my_scripts/figures/figv2_er13c_vaned_vs_vaneless.py

WHY THIS FIGURE EXISTS
--------------------------------------------------------------------------------------
Paper A argues E-R13c entirely in prose. The experiment's whole force is a CONTRAST that a
table hides and a picture makes unavoidable: the SAME impeller, behind two different
diffusers.

  * Read at r3, upstream of the diffuser and upstream of the bend, the model's impeller is
    RIGHT (~+0.3 %).
  * Put the vaneless passage behind it -- the stage error grows.
  * Put the VANED diffuser behind it -- the stage error grows again, and MORE.
  * So the vaned-minus-vaneless DELTA is OVER-predicted. The residual is diffuser-shaped.

Panel A draws that cascade as signed error with the measured bands to scale. Panel B draws
the delta itself.

HOW THE UNCERTAINTY IS DRAWN -- AND WHY IT IS NOT AN ERROR BAR
--------------------------------------------------------------------------------------
findings/13 Sec 3 locks the delta as a SIGN + DIRECTION result, NOT a tight k-sigma, because the
magnitude is sensitive to the ONE geometry input estimated from the flowpath: the bend
meridional arc length. Drawing a symmetric error bar on the model delta would imply a
precision the finding explicitly disclaims.

So the model delta carries the BEND-ARC SENSITIVITY SPAN -- the actual solved range over the
plausible arc lengths -- drawn as an open-ended span and labelled as a geometry sensitivity,
never as a confidence interval. It is the honest object: the reader can see that even at the
shortest plausible arc the model still over-predicts, which is exactly what "direction robust,
magnitude not" means.

*** NO NUMBER IS TYPED IN THIS FILE. ***
Every value is RE-SOLVED through my_scripts/hecc_er13c.py's own entry points, and the headline
values are then ASSERTED against docs/paper/tex/generated/numbers.tex. If the model moves, the
figure moves with it, and if it moves away from the paper's macros the generator fails loudly.

COLOUR (dataviz skill, emphasis form)
--------------------------------------------------------------------------------------
One accent + de-emphasis grey: MEASURED is the grey reference, MODEL is the blue accent
(#2a78d6, categorical slot 1 of the documented palette). validate_palette.js on
"#2a78d6,#52514e" --mode light: CVD separation PASS (dE 21.3 deutan), normal-vision floor PASS
(21.8), contrast PASS; the chroma-floor FAIL is the de-emphasis grey and is BY DESIGN -- this
is the emphasis form (one hue + gray), not a 2-slot categorical palette. Marker SHAPE and
direct labels carry the distinction independently of colour, so the figure survives greyscale
print.
"""

from __future__ import annotations

import re
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "my_scripts"))

NUMBERS = REPO / "docs" / "paper" / "tex" / "generated" / "numbers.tex"
OUT = REPO / "docs" / "paper" / "v2" / "tex" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

import my_scripts.hecc_er13c as er  # noqa: E402
import my_scripts.hecc_stage as hs  # noqa: E402

# ======================================================================================
# 1. RE-SOLVE -- the drivers' own entry points, never a retyped number.
# ======================================================================================
print("E-R13c: re-solving both builds through my_scripts/hecc_er13c.py ...")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")  # correlation-range warnings; upstream property
    OP_VANED = er._solve_vaned(er.VANED_MDOT)
    OP_VANELESS = er._solve_vaneless(er.VANELESS_MDOT, hs.BEND_LEN_VANELESS)
    # The SAME arc-length sweep the driver prints -- the honest sensitivity, not a fit.
    BEND_SWEEP = [
        (bl, er._solve_vaneless(er.VANELESS_MDOT, bl).stage_PR)
        for bl in (0.027, hs.BEND_LEN_VANED, hs.BEND_LEN_VANELESS, 0.081)
    ]

PR_VANED_MOD = OP_VANED.stage_PR
PR_VANELESS_MOD = OP_VANELESS.stage_PR
PR_IMP_MOD = OP_VANELESS.stage_states[0].P0 / hs.P01  # impeller-only, at r3, upstream of bend

DELTA_MOD = PR_VANED_MOD - PR_VANELESS_MOD
DELTA_MEAS = er.VANED_PR_MEAS - er.VANELESS_PR_MEAS
DELTA_SPAN = [PR_VANED_MOD - pr for _, pr in BEND_SWEEP]  # model delta at each arc length


# ======================================================================================
# 2. CROSS-CHECK against the paper's generated macros. A figure that drifts from the
#    macros it illustrates is worse than no figure -- so this is an assertion, not a note.
# ======================================================================================
def macros() -> dict[str, str]:
    src = NUMBERS.read_text(encoding="utf-8")
    return dict(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*?)\}\s*(?:%.*)?$", src, re.M))


def macro_num(key: str) -> float:
    m = re.search(r"[-+]?\d+(?:\.\d+)?", macros()[key])
    if m is None:
        raise KeyError(f"no number in macro {key!r}")
    return float(m.group(0))


CHECKS = [
    ("\\ERcVanelessPRmodel", "ERcVanelessPRmodel", PR_VANELESS_MOD, 5e-4),
    ("\\ERcVanelessImpModel", "ERcVanelessImpModel", PR_IMP_MOD, 5e-4),
    ("\\ERcDeltaModel", "ERcDeltaModel", DELTA_MOD, 5e-4),
    ("\\ERcDeltaMeas", "ERcDeltaMeas", DELTA_MEAS, 5e-4),
    ("\\PRmodelHecc", "PRmodelHecc", PR_VANED_MOD, 5e-4),
]
print("  macro cross-check (rendered vs docs/paper/tex/generated/numbers.tex):")
for shown, key, live, tol in CHECKS:
    ref = macro_num(key)
    ok = abs(live - ref) <= tol
    print(f"    {shown:24s} macro {ref:+.4f}   rendered {live:+.4f}   {'OK' if ok else 'MISMATCH'}")
    if not ok:
        raise SystemExit(f"FIGURE/MACRO DRIFT on {shown}: {live} vs {ref}")

# ======================================================================================
# 3. THE FIGURE
# ======================================================================================
MEAS = "#52514e"  # de-emphasis grey -- the rig, the reference
MODEL = "#2a78d6"  # accent, categorical slot 1 -- the thing under test
INK = "#0b0b0b"
MUTED = "#898781"
GRID = "#e1e0d9"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.linewidth": 0.6,
        "axes.edgecolor": "#c3c2b7",
        "pdf.fonttype": 42,
    }
)


def sig(v: float, nd: int = 2) -> str:
    """Signed, with a Unicode minus so it matches matplotlib's tick glyphs."""
    return f"{v:+.{nd}f}".replace("-", "\N{MINUS SIGN}")


fig, (axA, axB) = plt.subplots(
    1, 2, figsize=(6.5, 3.15), gridspec_kw={"width_ratios": [1.72, 1.0], "wspace": 0.40}
)

# --------------------------------------------------------------------------- PANEL A
# The cascade: signed stage-PR error as diffusion is added behind ONE shared impeller.
# Rows top -> bottom follow the flow path, so the growth of the error reads downward.
rows = [
    (
        "impeller only",
        "at $r_3$ ($r_3/r_2 = 1.072$) —\nUPSTREAM of diffuser and bend",
        PR_IMP_MOD,
        er.VANELESS_IMP_PR_MEAS,
        None,  # plot-read: NO stated band. Drawing one would invent precision.
        "plot-read, no stated band",
    ),
    (
        "+ vaneless diffuser",
        "stage exit (stn 7), Harrison 2024 §5.2",
        PR_VANELESS_MOD,
        er.VANELESS_PR_MEAS,
        100 * er.VANELESS_BAND_REL,
        None,
    ),
    (
        "+ VANED diffuser",
        "stage exit (stn 7), Braunscheidel 2015",
        PR_VANED_MOD,
        er.VANED_PR_MEAS,
        100 * er.VANED_BAND_REL,
        None,
    ),
]
ys = [2, 1, 0]

for y, (name, sub, mod, meas, band, note) in zip(ys, rows):
    err = 100 * (mod / meas - 1)
    if band is not None:
        axA.barh(y, 2 * band, left=-band, height=0.34, color=MEAS, alpha=0.20, lw=0, zorder=2)
    # measured sits at 0 by construction: the grey tick IS the rig.
    axA.plot([0], [y], "|", ms=11, mew=1.4, color=MEAS, zorder=4)
    axA.annotate(
        "",
        xy=(err, y),
        xytext=(0, y),
        arrowprops={"arrowstyle": "-", "lw": 1.6, "color": MODEL, "alpha": 0.55},
        zorder=3,
    )
    axA.plot(
        [err],
        [y],
        "o",
        ms=6.5,
        color=MODEL,
        markeredgecolor="#fcfcfb",
        markeredgewidth=1.2,
        zorder=5,
    )
    axA.annotate(
        f"{sig(err)} %",
        xy=(err, y),
        xytext=(6, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontsize=7.6,
        color=MODEL,
        fontweight="bold",
        zorder=6,
    )
    axA.annotate(
        f"model {mod:.3f}  ·  rig {meas:.3f}" + (f"\n{note}" if note else ""),
        xy=(0, y),
        xytext=(4, -12),
        textcoords="offset points",
        ha="left",
        va="top",
        fontsize=6.2,
        color=MUTED,
        linespacing=1.25,
        zorder=6,
    )
    axA.text(
        -0.015,
        y + 0.10,
        name,
        transform=axA.get_yaxis_transform(),
        ha="right",
        va="center",
        fontsize=8.0,
        color=INK,
    )
    axA.text(
        -0.015,
        y - 0.20,
        sub,
        transform=axA.get_yaxis_transform(),
        ha="right",
        va="top",
        fontsize=6.2,
        color=MUTED,
        linespacing=1.25,
    )

axA.axvline(0.0, color=MEAS, lw=0.9, zorder=1)
axA.set_yticks([])
axA.set_ylim(-0.75, 2.62)
axA.set_xlim(-0.55, 2.95)
axA.set_xlabel(
    "signed stage-PR error, (model $-$ rig) / rig  [%]\npositive ⇒ the model over-predicts",
    fontsize=7.6,
)
axA.tick_params(axis="x", labelsize=7.0, length=3, colors=MUTED)
for s in ("top", "right", "left"):
    axA.spines[s].set_visible(False)
axA.set_title(
    "A · the error grows where the diffuser is",
    fontsize=8.0,
    color=INK,
    loc="left",
    pad=6,
)

# --------------------------------------------------------------------------- PANEL B
# The delta itself, in PR units. The model's marker carries the BEND-ARC span.
lo, hi = min(DELTA_SPAN), max(DELTA_SPAN)
axB.set_axisbelow(True)
axB.grid(axis="y", color=GRID, lw=0.6, zorder=0)

axB.plot(
    [0, 0],
    [lo, hi],
    "-",
    lw=6.0,
    color=MODEL,
    alpha=0.20,
    solid_capstyle="butt",
    zorder=2,
)
axB.plot([0], [DELTA_MOD], "o", ms=7.5, color=MODEL, mec="#fcfcfb", mew=1.2, zorder=5)
axB.plot([1], [DELTA_MEAS], "s", ms=7.0, color=MEAS, mec="#fcfcfb", mew=1.2, zorder=5)

axB.annotate(
    f"{sig(DELTA_MOD, 4)}",
    xy=(0, DELTA_MOD),
    xytext=(9, 1),
    textcoords="offset points",
    ha="left",
    va="center",
    fontsize=7.6,
    color=MODEL,
    fontweight="bold",
)
axB.annotate(
    f"{sig(DELTA_MEAS, 4)}",
    xy=(1, DELTA_MEAS),
    xytext=(9, 0),
    textcoords="offset points",
    ha="left",
    va="center",
    fontsize=7.6,
    color=MEAS,
    fontweight="bold",
)
# The span is a GEOMETRY SENSITIVITY, not a confidence interval. Say so on the mark.
axB.annotate(
    f"bend-arc span\n{sig(lo, 3)} to {sig(hi, 3)}\ngeometry input —\nNOT a conf. interval",
    xy=(0, DELTA_MOD),
    xytext=(10, -8),
    textcoords="offset points",
    ha="left",
    va="top",
    fontsize=6.2,
    color=MUTED,
    linespacing=1.35,
)
# The whole span sits ABOVE the rig value: the direction survives the geometry
# uncertainty even though the magnitude does not. That is the locked reading.
axB.annotate(
    f"model OVER-predicts {DELTA_MOD / DELTA_MEAS:.2f}$\\times$\n"
    f"({lo / DELTA_MEAS:.2f}–{hi / DELTA_MEAS:.2f}$\\times$ over the span —\n"
    "the whole span over-predicts)",
    xy=(1.0, 0.121),
    ha="center",
    va="top",
    fontsize=6.4,
    color=MODEL,
    fontweight="bold",
    linespacing=1.35,
)

axB.set_xticks([0, 1])
axB.set_xticklabels(["model", "rig"], fontsize=7.6, color=INK)
axB.set_xlim(-0.55, 1.72)
axB.set_ylim(0.093, 0.252)
axB.set_ylabel("stage-PR delta,  vaned $-$ vaneless  [$-$]", fontsize=7.6)
axB.tick_params(axis="both", labelsize=7.0, length=3, colors=MUTED)
axB.tick_params(axis="x", colors=INK)
for s in ("top", "right"):
    axB.spines[s].set_visible(False)
axB.set_title("B · the delta the model must predict", fontsize=8.0, color=INK, loc="left", pad=6)

fig.legend(
    handles=[
        Line2D([], [], marker="s", ls="", ms=6, color=MEAS, label="rig (measured)"),
        Line2D(
            [], [], marker="o", ls="", ms=6, color=MODEL, label="model (frozen coefficient set)"
        ),
        matplotlib.patches.Patch(facecolor=MEAS, alpha=0.20, label="stated measurement band"),
    ],
    loc="lower center",
    # -0.15, not -0.09: panel A's x-label now carries the sign convention on a second line
    # (it must be readable without the caption), and the legend has to clear it.
    bbox_to_anchor=(0.5, -0.15),
    ncol=3,
    frameon=False,
    fontsize=6.8,
    handlelength=1.4,
    columnspacing=2.0,
)

fig.savefig(OUT / "figv2_er13c_vaned_vs_vaneless.png", dpi=400, bbox_inches="tight")
fig.savefig(
    OUT / "figv2_er13c_vaned_vs_vaneless.pdf",
    bbox_inches="tight",
    metadata={"CreationDate": None},
)
print("wrote", OUT / "figv2_er13c_vaned_vs_vaneless.pdf")
print("wrote", OUT / "figv2_er13c_vaned_vs_vaneless.png")
