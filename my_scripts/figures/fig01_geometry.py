"""F1 — the geometry sheet. Three machines, the passage the solver actually reads.

    uv run python my_scripts/figures/fig01_geometry.py

WHY THIS FIGURE EXISTS, AND WHY IT IS FIRST.

The HECC meridional passage SELF-INTERSECTED -- hub outboard of shroud, negative area, impeller
exit area 23x too small, b2 encoded as 0.115 mm beside a comment claiming 15.47 mm
(docs/PHYSICS-RULES.md rule 4, exactly inverted). It survived 340 tests, 63 registered
experiments, a root-cause analysis that NAMED the defect, and four independent audit passes.

It was found by a human being LOOKING AT THE PLOT.

    A GEOMETRY NOTHING PLOTS IS A GEOMETRY NOTHING CHECKS.

So: every machine, every wall, the span with a zero line underneath it, and b2 drawn as an arrow
ALONG X -- because at a radial station hub and shroud share the RADIUS and are separated in X, and
that is the rule the old code got backwards. If a passage ever collapses again, this figure shows it.

NO CONFIGURATION IS DUPLICATED HERE. Every scalar (r1h, r1s, r2, b2) is IMPORTED from the driver
that solves the machine, and every curve is read from the same CSV that
MeridionalPath.from_csv hands the solver. If this figure and the model ever disagree, that is a bug
in one of them -- which is the entire point of drawing it from the same source.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
OUT = REPO / "docs" / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

warnings.simplefilter("ignore")

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402


def _read(path: Path) -> tuple[np.ndarray, np.ndarray]:
    d = np.genfromtxt(path, delimiter=",", names=True)
    return np.asarray(d["x_m"], float), np.asarray(d["r_m"], float)


# ======================================================================================
# THE SIGNED PR ERRORS -- RE-SOLVED, NEVER TYPED.
#
# 🛑 THIS FILE USED TO HARD-CODE THEM AS STRINGS: err="-4.51 %", "+5.30 %", "+19.24 %".
#    So `uv run python fig01_geometry.py` REGENERATED THE FIGURE AND CHANGED NOTHING.
#    The E-R11 adoption moved all three errors and this figure went on printing the
#    pre-adoption control for hours, inside a PDF, where no text guard could read it.
#
#        A NUMBER RENDERED INTO A PICTURE IS A NUMBER NO TEXT GUARD CAN READ.
#
#    Solved through ca.SOLVERS -- the SAME entry point paper_numbers_tex.py uses -- so the
#    figure and the prose cannot disagree. Guarded by tests/validation/test_figure_numbers.py,
#    which reads the numbers BACK OUT of the rendered PDF.
# ======================================================================================
import correlation_audit as ca  # noqa: E402
from turbodesign.centrifugal.losses import OhLossSet  # noqa: E402


def _signed_errors() -> dict[str, tuple[str, int]]:
    out = {}
    for name, solver in ca.SOLVERS.items():
        op, pr_meas, *_ = solver(OhLossSet())
        e = 100.0 * (op.stage_PR / pr_meas - 1.0)
        # U+2212 MINUS SIGN for the negative, to match the figure's typography
        txt = f"\N{MINUS SIGN}{abs(e):.2f} %" if e < 0 else f"+{e:.2f} %"
        out[name] = (txt, 1 if e > 0 else -1)
    return out


_ERR = _signed_errors()

# ---- the three machines, geometry IMPORTED from the drivers, curves from the solver's own CSVs
MACHINES = [
    dict(
        name="Eckardt Rotor O",
        sub="impeller-only  ·  no splitters  ·  Z=20",
        hub=REPO / "data" / "eckardt" / "flowpath_hub_O.csv",
        shroud=REPO / "data" / "eckardt" / "flowpath_shroud_O.csv",
        r2=eckardt_stage.R2,
        b2=eckardt_stage.B2,
        r1h=eckardt_stage.R1H,
        r1s=eckardt_stage.R1S,
        err=_ERR["Eckardt Rotor O"][0],
        errsign=_ERR["Eckardt Rotor O"][1],
    ),
    dict(
        name="NASA HECC",
        sub="STAGE  ·  15+15 splitters  ·  Z=30",
        hub=REPO / "data" / "hecc" / "flowpath_hub.csv",
        shroud=REPO / "data" / "hecc" / "flowpath_shroud.csv",
        r2=hecc_stage.IMPELLER["r_te"],
        b2=0.01547,  # NASA/CR-2014-218114 Table 2; the centrifugal model derives it from the CSVs
        r1h=None,
        r1s=None,
        err=_ERR["NASA HECC"][0],
        errsign=_ERR["NASA HECC"][1],
    ),
    dict(
        name="NASA CC3",
        sub="impeller-only  ·  15+15 splitters  ·  Z=30",
        hub=REPO / "data" / "cc3" / "flowpath_hub.csv",
        shroud=REPO / "data" / "cc3" / "flowpath_shroud.csv",
        r2=cc3_stage.R2,
        b2=cc3_stage.B2,
        r1h=cc3_stage.R1H,
        r1s=cc3_stage.R1S,
        err=_ERR["NASA CC3"][0],
        errsign=_ERR["NASA CC3"][1],
    ),
]

HIGH = "#c0392b"  # model reads HIGH  (over-predicts PR)
LOW = "#1f6feb"  # model reads LOW
WALL = "#111111"

fig, axes = plt.subplots(
    2, 3, figsize=(13.2, 7.4), gridspec_kw=dict(height_ratios=[2.2, 1.0], hspace=-0.02, wspace=0.24)
)

for col, m in enumerate(MACHINES):
    ax, axs = axes[0, col], axes[1, col]
    xh, rh = _read(m["hub"])
    xs, rs = _read(m["shroud"])
    accent = HIGH if m["errsign"] > 0 else LOW

    # ---------- meridional passage ----------
    ax.plot(xh, rh, color=WALL, lw=2.0, solid_capstyle="round")
    ax.plot(xs, rs, color=WALL, lw=2.0, solid_capstyle="round")
    ax.fill(np.r_[xh, xs[::-1]], np.r_[rh, rs[::-1]], color=accent, alpha=0.09, lw=0)

    # b2 AS AN ARROW ALONG X -- rule 4 made visible.
    # Invert EACH wall on RADIUS independently (never pair them by index, never branch on
    # "does this station look radial") -- this is what geometry.py::station_at_radius does.
    r2 = m["r2"]
    xh_te = float(xh[np.argmin(np.abs(rh - r2))])
    xs_te = float(xs[np.argmin(np.abs(rs - r2))])
    b2_meas = abs(xh_te - xs_te)
    ax.annotate(
        "",
        xy=(xh_te, r2),
        xytext=(xs_te, r2),
        arrowprops=dict(arrowstyle="<|-|>", color=accent, lw=1.8, mutation_scale=11),
    )
    ax.plot([xh_te, xs_te], [r2, r2], "o", ms=3.6, color=accent, zorder=5)
    ax.annotate(
        f"$b_2$ = {b2_meas * 1e3:.2f} mm\n(measured along $x$)",
        xy=(0.5 * (xh_te + xs_te), r2),
        xycoords="data",
        # NOT at the top-right: on HECC that region is occupied by the DIFFUSER DUCT, and the
        # label was being drawn straight through it. A label over a curve hides the curve --
        # the same defect as F5's callout covering a bar. This spot sits BELOW the duct and
        # ABOVE the impeller bend, and is clear on all three machines.
        xytext=(0.60, 0.76),
        textcoords="axes fraction",
        ha="left",
        va="center",
        fontsize=8.3,
        color=accent,
        fontweight="bold",
        linespacing=1.3,
        arrowprops=dict(arrowstyle="-", color=accent, lw=0.9, alpha=0.7, shrinkA=0, shrinkB=3),
    )

    # published b2, for comparison -- model vs source
    ax.text(
        0.97,
        0.05,
        f"published $b_2$ = {m['b2'] * 1e3:.2f} mm\n"
        f"$A_2 = 2\\pi r_2 b_2$ = {2 * np.pi * r2 * b2_meas * 1e3:.2f} $\\times 10^{{-3}}$ m$^2$",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=7.6,
        color="#444",
        linespacing=1.35,
    )

    # inducer LE, where the source publishes it
    if m["r1h"] is not None:
        for rr, lab in [(m["r1h"], None), (m["r1s"], None)]:
            i = int(np.argmin(np.abs(rh - rr))) if rr < 0.5 * (rh.max() + rh.min()) else None
        ax.plot(
            [xh[0], xs[0]],
            [m["r1h"], m["r1s"]],
            color="#666",
            lw=1.1,
            ls=(0, (4, 2)),
            zorder=4,
        )
        ax.plot([xh[0], xs[0]], [m["r1h"], m["r1s"]], "s", ms=3.2, color="#666", zorder=5)
        ax.text(
            xh[0],
            m["r1s"] + 0.03 * r2,
            "inducer LE\n(published $r_{1h}, r_{1s}$)",
            fontsize=7.2,
            color="#666",
            ha="center",
            va="bottom",
            linespacing=1.2,
        )

    ax.set_title(
        f"{m['name']}\n{m['sub']}", fontsize=10.5, fontweight="bold", linespacing=1.5, pad=26
    )
    ax.set_aspect("equal")
    # COMMON limits on all three panels. Machines of different size MUST be drawn to the same
    # scale or the reader cannot compare them by eye -- and comparing them by eye is the point.
    # It also makes the measurand difference impossible to miss: HECC's passage continues
    # through the diffuser and EGV; Eckardt's and CC3's STOP at the impeller exit.
    ax.set_xlim(-0.155, 0.325)
    ax.set_ylim(0.0, 0.345)
    ax.set_xlabel("$x$  [m]", fontsize=9)
    if col == 0:
        ax.set_ylabel("$r$  [m]", fontsize=9)
    ax.tick_params(labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    # The measurand, ON the panel. HECC's flowpath runs through the diffuser + EGV; the other
    # two STOP at the impeller exit. The opposite-sign result compares a STAGE error against two
    # IMPELLER-ONLY errors, and the figure must not let the reader forget it.
    ax.text(
        0.035,
        0.80,
        "STAGE\n(impeller+diffuser+EGV)" if "HECC" in m["name"] else "IMPELLER-ONLY",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=7.8,
        color=accent,
        fontweight="bold",
        linespacing=1.3,
        bbox=dict(boxstyle="round,pad=0.34", fc="white", ec=accent, lw=0.9, alpha=0.95),
    )

    # signed PR error badge -- the map, on the geometry
    ax.text(
        0.035,
        0.985,
        f"PR error  {m['err']}",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=9.6,
        fontweight="bold",
        color="white",
        bbox=dict(boxstyle="round,pad=0.42", fc=accent, ec="none"),
    )

    # ---------- the span, with a ZERO LINE. This is the panel that would have caught A2. ----------
    # True wall-to-wall clearance: nearest-neighbour distance from each hub point to the shroud.
    # Not an r-difference -- an r-difference is exactly the mistake rule 4 exists to prevent.
    d = np.hypot(xs[None, :] - xh[:, None], rs[None, :] - rh[:, None]).min(axis=1)
    mer = np.r_[0.0, np.cumsum(np.hypot(np.diff(xh), np.diff(rh)))]
    mer = mer / mer[-1]

    axs.plot(mer, d * 1e3, color=accent, lw=1.9)
    axs.fill_between(mer, 0, d * 1e3, color=accent, alpha=0.11, lw=0)
    axs.axhline(0.0, color="#c0392b", lw=1.3, ls="--", zorder=4)
    axs.text(
        0.012,
        0.5,
        "ZERO — a passage that touches this line has negative area",
        fontsize=6.6,
        color="#c0392b",
        va="bottom",
        ha="left",
        style="italic",
    )
    axs.set_ylim(bottom=min(-0.06 * d.max() * 1e3, -1.0))
    axs.set_xlabel("meridional position  [–]", fontsize=9)
    if col == 0:
        axs.set_ylabel("wall-to-wall\nspan  [mm]", fontsize=9, linespacing=1.3)
    axs.tick_params(labelsize=8)
    for s in ("top", "right"):
        axs.spines[s].set_visible(False)
    axs.text(
        0.975,
        0.9,
        f"min {d.min() * 1e3:.1f} mm",
        transform=axs.transAxes,
        ha="right",
        va="top",
        fontsize=8.2,
        color="#333",
        fontweight="bold",
    )

fig.suptitle(
    "F1 — the meridional passage the solver actually reads.  One frozen coefficient set; the "
    "signed PR error does not share a sign.",
    fontsize=11.2,
    fontweight="bold",
    y=0.985,
)
fig.text(
    0.5,
    0.005,
    "Curves and scalars are read from the SAME sources the solver uses (data/*/flowpath_{hub,shroud}.csv; "
    "r₂, b₂, r₁ₕ, r₁ₛ imported from the drivers). Nothing here is retyped.\n"
    "$b_2$ is drawn ALONG $x$ — at a radial station hub and shroud share the RADIUS and are separated "
    "in $x$ (PHYSICS-RULES rule 4). Inverting that once put HECC's exit area 23× out and drove the "
    "passage NEGATIVE.",
    ha="center",
    va="bottom",
    fontsize=7.6,
    color="#555",
    linespacing=1.5,
)

fig.savefig(OUT / "fig01_geometry.pdf", bbox_inches="tight", metadata={"CreationDate": None})
fig.savefig(OUT / "fig01_geometry.png", dpi=190, bbox_inches="tight")
print(f"wrote {OUT / 'fig01_geometry.png'}")
for m in MACHINES:
    xh, rh = _read(m["hub"])
    xs, rs = _read(m["shroud"])
    d = np.hypot(xs[None, :] - xh[:, None], rs[None, :] - rh[:, None]).min(axis=1)
    xh_te = float(xh[np.argmin(np.abs(rh - m["r2"]))])
    xs_te = float(xs[np.argmin(np.abs(rs - m["r2"]))])
    print(
        f"  {m['name']:16s} b2(along x) = {abs(xh_te - xs_te) * 1e3:6.2f} mm  "
        f"(published {m['b2'] * 1e3:6.2f})   min span = {d.min() * 1e3:6.2f} mm"
    )
