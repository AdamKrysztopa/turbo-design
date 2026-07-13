"""F2 — THE MAP. One frozen coefficient set; the errors do not share a sign.

    uv run python my_scripts/figures/fig02_the_map.py

This is the paper's central figure. It carries the entire claim:

    A meanline loss set with ONE frozen coefficient set cannot span three centrifugal machines.
    The errors have OPPOSITE SIGNS, so there is NO BIAS TO CALIBRATE OUT.

Every error here is RE-SOLVED by this script from the drivers' own build/solve entry points. No
number is retyped from a document. (Reading a number out of our own summary instead of re-running
the model is a defect this project has recorded FIVE times.)

Two bands are drawn on every machine, and the distinction is the whole argument:

  * MEASUREMENT band (2-sigma) -- what the RIG can resolve. A model cannot be validated tighter
    than this, whatever it says.
  * GEOMETRY band (RSS) -- how far the error could move if every geometric input the solver
    ACTUALLY READS were perturbed within its own published uncertainty (my_scripts/
    geometry_sensitivity.py). If an error survives its own geometry band, geometry is not the cause.

AND THE CONFOUND IS DRAWN, NOT BURIED: HECC is a STAGE measurand; Eckardt and CC3 are IMPELLER-ONLY.
The clean, same-measurand opposite-sign pair is Eckardt(-) vs CC3(+) -- and CC3 CAN NEVER PASS
(SCALED band, docs/paper/01-uncertainty.md rule 2). The figure says so on its face.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
OUT = REPO / "docs" / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
warnings.simplefilter("ignore")

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402
from turbodesign.centrifugal import InletState  # noqa: E402

# ----------------------------------------------------------------- RE-SOLVE, do not retype
print("re-solving all three machines from the drivers' own entry points ...")

# HECC -- stage
op = hecc_stage.build(hecc_stage.BACKSWEEP).solve(
    mdot=hecc_stage.MDOT_DESIGN,
    rpm=hecc_stage.RPM,
    inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
)
hecc_err = 100.0 * (op.stage_PR / hecc_stage.NASA["PR_tt"] - 1.0)

# Eckardt Rotor O -- impeller-only, 5 measured points
eck = eckardt_stage.solve_all(
    eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV)
)
eck_errs = [100.0 * (r.op.stage_PR / r.pr_measured - 1.0) for r in eck]
eck_decisive = min(range(len(eck)), key=lambda i: abs(eck[i].mdot - 5.31))
eck_err = eck_errs[eck_decisive]

# CC3 -- impeller-only, decisive (near-peak-efficiency) point
cc3_res = cc3_stage.solve_all(
    cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV),
    cc3_stage.load_measured_pr_tt(),
)
cc3_i = min(
    range(len(cc3_res)),
    key=lambda i: abs(cc3_res[i].mdot_corr - cc3_stage.DECISIVE_MDOT_CORR),
)
cc3_err = 100.0 * (cc3_res[cc3_i].op.stage_PR / cc3_res[cc3_i].pr_measured - 1.0)

print(f"  Eckardt O  {eck_err:+7.2f} %   (5 pts: {', '.join(f'{e:+.2f}' for e in eck_errs)})")
print(f"  HECC       {hecc_err:+7.2f} %")
print(f"  CC3        {cc3_err:+7.2f} %")

# ----------------------------------------------------------------- the bands
# 2-sigma MEASUREMENT bands (docs/paper/01-uncertainty.md):
#   HECC    +-0.16 %  STATED   (Braunscheidel 2014 Table 5: +-0.0074 abs on 4.6847)
#   Eckardt +-1.5  %  STATED   (TM-75232 Table 5.1, the WIDER end -- a band may widen, never narrow)
#   CC3     +-2.0  %  the DIGITIZATION floor, wider than the SCALED instrument band. A SCALED band
#                     can NEVER buy a pass: CC3 may only FAIL or be INCONCLUSIVE (rule 2).
# GEOMETRY bands (RSS) -- COMPUTED by running the gate, never retyped.
#
# These used to be three hardcoded literals (0.62 / 1.61 / 3.98) copied out of
# 24-the-map.md. They were stale: the gate's own current values are 0.632 / 1.598 / 3.795,
# and CC3's was off by 0.19 pp. A figure carrying a number that no script produces is
# exactly the defect this pack exists to make impossible, so the gate is now IMPORTED and
# RUN, and its RSS is read straight off the result.
import geometry_sensitivity as gs  # noqa: E402 -- THE GATE. Imported, not transcribed.

print("running the geometry gate for the RSS bands (this re-solves each machine) ...")
_GEOM = {
    mr.name: gs._rss([r.absmax_pr for r in mr.rows])
    for mr in (gs.run_eckardt(), gs.run_hecc(), gs.run_cc3())
}
print(f"  RSS geometry bands [pp]: {', '.join(f'{k} {v:.4f}' for k, v in _GEOM.items())}")

MACHINES = [
    dict(
        name="Eckardt\nRotor O",
        err=eck_err,
        meas=1.5,
        geom=_GEOM["Eckardt O"],
        measurand="IMPELLER-ONLY",
        pts=eck_errs,
        note="5 measured points\ntabulated (TM-75232 Table 6.1)",
    ),
    dict(
        name="NASA\nHECC",
        err=hecc_err,
        meas=0.16,
        geom=_GEOM["HECC"],
        measurand="STAGE",
        pts=None,
        note="measured, tabulated\n(Braunscheidel 2014)",
    ),
    dict(
        name="NASA\nCC3",
        err=cc3_err,
        meas=2.0,
        geom=_GEOM["CC3"],
        measurand="IMPELLER-ONLY",
        pts=None,
        note="digitized from a figure\nCAN NEVER PASS (rule 2)",
    ),
]

HIGH, LOW = "#c0392b", "#1f6feb"
fig, ax = plt.subplots(figsize=(9.6, 6.4))
xs = np.arange(len(MACHINES))

for i, m in enumerate(MACHINES):
    c = HIGH if m["err"] > 0 else LOW

    # geometry band -- the wide one. If the error escapes it, geometry is not the cause.
    ax.add_patch(
        plt.Rectangle(
            (i - 0.30, m["err"] - m["geom"]),
            0.60,
            2 * m["geom"],
            fc=c,
            alpha=0.13,
            ec=c,
            lw=0.8,
            ls=(0, (3, 2)),
            zorder=2,
        )
    )
    # measurement band, drawn ON ZERO -- this is what the rig can resolve
    ax.add_patch(
        plt.Rectangle(
            (i - 0.42, -m["meas"]), 0.84, 2 * m["meas"], fc="#444", alpha=0.30, ec="none", zorder=3
        )
    )

    # the individual measured points, where more than one exists
    if m["pts"]:
        ax.plot(
            np.full(len(m["pts"]), i) + np.linspace(-0.16, 0.16, len(m["pts"])),
            m["pts"],
            "o",
            ms=5.2,
            mfc="white",
            mec=c,
            mew=1.5,
            zorder=5,
        )

    # the error itself. Marker encodes the MEASURAND -- square = stage, circle = impeller-only.
    mk = "s" if m["measurand"] == "STAGE" else "o"
    ax.plot([i], [m["err"]], mk, ms=15, color=c, zorder=6, mec="white", mew=1.6)
    ax.annotate(
        f"{m['err']:+.2f} %",
        xy=(i, m["err"]),
        xytext=(0, 22 if m["err"] > 0 else -30),
        textcoords="offset points",
        ha="center",
        fontsize=12,
        fontweight="bold",
        color=c,
    )
    ax.text(
        i,
        -8.6,
        m["measurand"],
        ha="center",
        va="center",
        fontsize=8.4,
        fontweight="bold",
        color=c,
        bbox=dict(boxstyle="round,pad=0.34", fc="white", ec=c, lw=1.0),
    )
    ax.text(
        i, -10.9, m["note"], ha="center", va="center", fontsize=7.4, color="#555", linespacing=1.4
    )

ax.axhline(0, color="#111", lw=1.6, zorder=4)
ax.text(
    -0.60,
    0.35,
    "PERFECT AGREEMENT",
    fontsize=7.6,
    color="#111",
    style="italic",
    va="bottom",
    ha="left",
)

ax.set_xticks(xs)
ax.set_xticklabels([m["name"] for m in MACHINES], fontsize=11.5, fontweight="bold", linespacing=1.4)
ax.set_ylabel("signed stage total-pressure-ratio error   [%]", fontsize=11)
ax.set_ylim(-12.4, 25.5)
ax.set_xlim(-0.72, 2.72)
ax.tick_params(axis="y", labelsize=9.5)
ax.tick_params(axis="x", length=0, pad=8)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", color="#eee", lw=0.8, zorder=0)
ax.set_axisbelow(True)

# THE claim, on the figure
ax.annotate(
    "",
    xy=(0.0, eck_err - 1.9),
    xytext=(2.0, cc3_err + 2.2),
    arrowprops=dict(arrowstyle="-", color="#888", lw=1.0, ls=(0, (4, 3)), alpha=0.7),
)
# y was 16.0. The skin-friction (W-bar) fix moved CC3 from +19.09 % to +15.52 %, which brought
# its "+15.52 %" data label DOWN into this box -- pdftotext extracted the two as one run
# ("THE ERRORS DO NOT SHARE+15.52"), and tests/validation/test_figure_numbers.py caught it. That
# guard exists because a figure that OVERPRINTS its own number is a figure that mis-reports it.
# The box moves DOWN, away from CC3's label; it is a layout fix, and no plotted value changed.
ax.text(
    1.42,
    10.5,
    "THE ERRORS DO NOT SHARE A SIGN.\nThere is no bias to calibrate out.",
    fontsize=11,
    fontweight="bold",
    color="#111",
    ha="center",
    linespacing=1.5,
    bbox=dict(boxstyle="round,pad=0.55", fc="#fffbe6", ec="#111", lw=1.2),
)

ax.legend(
    handles=[
        Patch(
            fc="#444",
            alpha=0.30,
            ec="none",
            label="measurement band — NOT the same kind of object on all three (see caption)",
        ),
        Patch(
            fc="#999",
            alpha=0.16,
            ec="#666",
            ls=(0, (3, 2)),
            label="geometry band (RSS) — every input, its own published range",
        ),
        plt.Line2D(
            [], [], marker="s", ls="", color="#c0392b", ms=10, mec="white", label="STAGE measurand"
        ),
        plt.Line2D(
            [],
            [],
            marker="o",
            ls="",
            color="#1f6feb",
            ms=10,
            mec="white",
            label="IMPELLER-ONLY measurand",
        ),
        plt.Line2D(
            [],
            [],
            marker="o",
            ls="",
            mfc="white",
            mec="#1f6feb",
            mew=1.5,
            ms=7,
            label="individual measured points",
        ),
    ],
    loc="upper left",
    fontsize=8.3,
    frameon=False,
    borderpad=0.2,
)

fig.suptitle(
    "F2 — the map.  One frozen coefficient set, three machines, nothing tuned.",
    fontsize=13,
    fontweight="bold",
    y=0.975,
)
fig.text(
    0.5,
    -0.015,
    "Every error RE-SOLVED by this script from the drivers, not copied from a document. No machine's sign can be flipped inside its own geometry band "
    + "("
    + " / ".join(f"{abs(m['err']) / m['geom']:.1f}×" for m in MACHINES)
    + " the RSS band).\n"
    "The confound is stated, not buried: HECC is a STAGE measurand routed through a vaned diffuser at "
    "$D_f$ = 1.14 — outside every fitted range. The pair that carries the claim is Eckardt(−) vs HECC(+); CC3 can never adjudicate.",
    ha="center",
    va="top",
    fontsize=7.8,
    color="#555",
    linespacing=1.6,
)

fig.savefig(OUT / "fig02_the_map.pdf", bbox_inches="tight", metadata={"CreationDate": None})
fig.savefig(OUT / "fig02_the_map.png", dpi=190, bbox_inches="tight")
print(f"wrote {OUT / 'fig02_the_map.png'}")
