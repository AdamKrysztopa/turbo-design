"""F8 -- E-R13c, THE VANED-VS-VANELESS DIFFERENTIAL. The prize experiment (outcome O1).

    uv run python my_scripts/figures/fig08_er13c_differential.py

THE SAME IMPELLER BEHIND TWO DIFFERENT DIFFUSERS. NASA measured both stage exits, so the
model has to predict not just two levels but the DELTA between them, and the delta is the
quantity that isolates the diffuser:

    A model whose impeller is right and whose diffuser is wrong gets the DELTA wrong in a
    DIAGNOSABLE DIRECTION; one whose impeller is wrong misses BOTH levels.
    (docs/centrifugal/37-hecc-vaneless-acquisition.md; prereg plans/_executed/03-prereg-r13.md)

WHAT THIS FIGURE CARRIES, AND WHAT IT MUST NOT BE READ AS

LEFT -- the three measured levels, model against measurement, each with its own band:
  * vaned stage PR      (Braunscheidel 2015, +/-0.16 % 2-sigma, STATED)
  * vaneless stage PR   (Harrison 2024 NASA/TM-20240003692 S5.2; +/-0.55 % per GT2023-103128)
  * vaneless IMPELLER-ONLY PR at the r3 rating plane -- THE IMPELLER CHECK, independent of
    everything downstream of the impeller, including the bend. It is a PLOT-READ target
    (~5.1), NOT a tabulated measurement, and it is drawn with a dashed marker and labelled
    as such: it corroborates a level, it does not score one.

RIGHT -- the DELTA (vaned minus vaneless), model against measured. This is the result:
the model OVER-predicts the delta. Right impeller + over-predicted delta == the residual
is in the VANED DIFFUSER (O1), corroborating the P3 decomposition independently.

*** THE 90-DEGREE BEND DID NOT RESCUE THE MODEL, AND ITS ARC LENGTH IS NOT A KNOB. ***
The bend is applied to BOTH builds with ONE shared Cf. Its arc length is a GEOMETRY input
read from the flowpath, and the bend-length sensitivity is drawn as a grey span on the delta
bar so the reader can see exactly how much of the delta it moves (x1.0-1.7 across the
plausible range). The flowpath-central length is used -- NOT a delta-closing one. Per
docs/DO-NOT-FIT.md rule 8, shortening the arc or inventing a curvature term to close this
delta is FORBIDDEN: both move it in exactly the forbidden direction. This is therefore
reported as a SIGN + DIRECTION result with its sensitivity as a STATED LIMIT, never as a
tight k-sigma. The figure draws the limit rather than hiding it.

Every number is RE-SOLVED here through the committed driver my_scripts/hecc_er13c.py -- the
same entry points paper_numbers_tex.py calls for the macros -- so the figure and the paper's
numbers cannot disagree. Nothing is retyped. Source: findings/13-p4-er13c-result.md.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
sys.path.insert(0, str(REPO))
OUT = REPO / "docs" / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
warnings.simplefilter("ignore")

import hecc_er13c as e13c  # noqa: E402

MODEL_C = "#B2182B"
MEAS_C = "#2166AC"
GREY = "#666666"


def solve() -> dict:
    """Live re-solve through the committed driver. No archive, no tuning, no retyping."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        op_v = e13c._solve_vaned(e13c.VANED_MDOT)
        op_l = e13c._solve_vaneless(e13c.VANELESS_MDOT, e13c.hs.BEND_LEN_VANELESS)
        # The one geometry input estimated from the flowpath -- drawn, not hidden.
        sweep = [
            (bl, e13c._solve_vaneless(e13c.VANELESS_MDOT, bl).stage_PR)
            for bl in (0.027, e13c.hs.BEND_LEN_VANED, e13c.hs.BEND_LEN_VANELESS, 0.081)
        ]
    pr_v, pr_l = op_v.stage_PR, op_l.stage_PR
    return {
        "pr_v": pr_v,
        "pr_l": pr_l,
        "imp_l": op_l.stage_states[0].P0 / e13c.hs.P01,
        "d_mod": pr_v - pr_l,
        "d_meas": e13c.VANED_PR_MEAS - e13c.VANELESS_PR_MEAS,
        "sweep": sweep,
    }


def main() -> None:
    r = solve()
    ratio = r["d_mod"] / r["d_meas"]
    deltas = [r["pr_v"] - pr for _, pr in r["sweep"]]

    fig, (axL, axR) = plt.subplots(
        1, 2, figsize=(13.2, 5.6), gridspec_kw={"width_ratios": [1.85, 1.0]}
    )
    fig.suptitle(
        "F8 — E-R13c: one impeller, two diffusers.  The model over-predicts the delta.",
        fontsize=13,
        fontweight="bold",
    )

    # ---- LEFT: the three levels, model vs measured, each with its own band ---------------
    levels = [
        (
            "vaned stage PR\n(vaned diffuser)",
            r["pr_v"],
            e13c.VANED_PR_MEAS,
            e13c.VANED_BAND_REL,
            "STATED  ±0.16 %",
            True,
        ),
        (
            "vaneless stage PR\n(vaneless diffuser)",
            r["pr_l"],
            e13c.VANELESS_PR_MEAS,
            e13c.VANELESS_BAND_REL,
            "STATED  ±0.55 %",
            True,
        ),
        (
            "vaneless IMPELLER-ONLY PR\n(at $r_3$ — the impeller check)",
            r["imp_l"],
            e13c.VANELESS_IMP_PR_MEAS,
            None,
            "plot-read target, not tabulated",
            False,
        ),
    ]
    ypos = [2.0, 1.0, 0.0]
    for y, (label, mod, meas, band, bandtxt, tabulated) in zip(ypos, levels):
        if band is not None:
            axL.barh(
                y,
                2 * band * meas,
                left=meas - band * meas,
                height=0.30,
                color=MEAS_C,
                alpha=0.30,
                zorder=1,
            )
        # A tabulated measurement is a filled star; the plot-read impeller target is drawn
        # HOLLOW so it can never be mistaken for one. It corroborates a level, not scores it.
        axL.plot(
            [meas],
            [y],
            marker="*",
            ms=19,
            zorder=3,
            linestyle="none",
            mfc=MEAS_C if tabulated else "none",
            mec=MEAS_C if not tabulated else "white",
            mew=1.6 if not tabulated else 0.8,
        )
        axL.plot([mod], [y], marker="s", ms=11, color=MODEL_C, zorder=3, mec="white", mew=0.8)
        axL.annotate(
            "",
            xy=(mod, y),
            xytext=(meas, y),
            arrowprops=dict(arrowstyle="-", color=GREY, lw=1.0, ls=":"),
        )
        err = 100 * (mod / meas - 1)
        axL.text(
            max(mod, meas) + 0.055,
            y + 0.15,
            f"{err:+.2f} %",
            color=MODEL_C,
            fontweight="bold",
            fontsize=10.5,
            va="center",
        )
        axL.text(
            min(mod, meas) - 0.055,
            y - 0.22,
            bandtxt,
            color=GREY,
            fontsize=8.2,
            ha="right",
            va="center",
            style="italic",
        )

    axL.set_yticks(ypos)
    axL.set_yticklabels([lv[0] for lv in levels], fontsize=9.5)
    axL.set_xlabel("total-pressure ratio  [–]")
    axL.set_title("the three measured levels", fontsize=11)
    axL.grid(axis="x", alpha=0.25)
    axL.set_ylim(-0.62, 2.62)
    axL.legend(
        handles=[
            Line2D([], [], marker="s", ls="none", color=MODEL_C, ms=10, label="model (frozen set)"),
            Line2D([], [], marker="*", ls="none", color=MEAS_C, ms=15, label="NASA measured"),
            Line2D([], [], lw=7, color=MEAS_C, alpha=0.30, label="measurement band"),
        ],
        # centre-right is the one region free of markers, callout and value labels
        loc="center right",
        fontsize=8.6,
        framealpha=0.95,
    )

    axL.text(
        0.015,
        0.965,
        "THE IMPELLER IS RIGHT — so a wrong impeller cannot explain the delta.",
        transform=axL.transAxes,
        fontsize=9.2,
        fontweight="bold",
        va="top",
        bbox=dict(boxstyle="round,pad=0.42", fc="#FFF8E1", ec="#8C6D1F", lw=1.0),
    )

    # ---- RIGHT: the delta, and the bend-length sensitivity drawn as a stated limit -------
    axR.bar(0, r["d_meas"], width=0.52, color=MEAS_C, alpha=0.85, label="measured")
    axR.bar(1, r["d_mod"], width=0.52, color=MODEL_C, alpha=0.85, label="model")
    axR.vlines(1, min(deltas), max(deltas), color="#333333", lw=2.4, zorder=4)
    axR.hlines([min(deltas), max(deltas)], 0.86, 1.14, color="#333333", lw=2.4, zorder=4)
    axR.text(
        1.20,
        max(deltas),
        "bend-length\nsensitivity\n(stated LIMIT,\nnot a knob)",
        fontsize=8.4,
        va="top",
        color="#333333",
    )
    axR.text(
        0,
        r["d_meas"] + 0.012,
        f"{r['d_meas']:+.4f}",
        ha="center",
        fontweight="bold",
        color=MEAS_C,
        fontsize=10,
    )
    axR.text(
        1,
        max(deltas) + 0.012,
        f"{r['d_mod']:+.4f}",
        ha="center",
        fontweight="bold",
        color=MODEL_C,
        fontsize=10,
    )
    axR.set_xticks([0, 1])
    axR.set_xticklabels(["measured", "model"], fontsize=10)
    axR.set_ylabel("stage-PR delta,  vaned − vaneless  [–]")
    axR.set_title(f"the DELTA — over-predicted  ({ratio:.2f}×)", fontsize=11)
    axR.grid(axis="y", alpha=0.25)
    axR.set_xlim(-0.55, 1.95)
    axR.set_ylim(0, max(deltas) * 1.22)

    fig.text(
        0.5,
        0.055,
        "Both solves are LIVE through my_scripts/hecc_er13c.py — the same entry points "
        "paper_numbers_tex.py calls for the macros. Nothing is retyped.",
        ha="center",
        fontsize=8.3,
        color=GREY,
    )
    fig.text(
        0.5,
        0.028,
        "The bend is applied to BOTH builds with ONE shared $C_f$ and its arc length is a "
        "flowpath geometry input, NOT tuned to close the delta (DO-NOT-FIT rule 8). Reported as "
        "SIGN + DIRECTION with its sensitivity stated — never as a tight $k$-sigma.",
        ha="center",
        fontsize=8.3,
        color=GREY,
    )

    fig.tight_layout(rect=[0, 0.085, 1, 0.945])
    fig.savefig(
        OUT / "fig08_er13c_differential.pdf", bbox_inches="tight", metadata={"CreationDate": None}
    )
    fig.savefig(OUT / "fig08_er13c_differential.png", dpi=190, bbox_inches="tight")
    print(f"vaned    {r['pr_v']:.4f} vs {e13c.VANED_PR_MEAS:.4f}")
    print(f"vaneless {r['pr_l']:.4f} vs {e13c.VANELESS_PR_MEAS:.4f}")
    print(f"imp-only {r['imp_l']:.4f} vs ~{e13c.VANELESS_IMP_PR_MEAS:.1f}")
    print(f"DELTA    {r['d_mod']:+.4f} vs {r['d_meas']:+.4f}  = x{ratio:.2f}")
    print(f"wrote {OUT / 'fig08_er13c_differential.pdf'}")


if __name__ == "__main__":
    main()
