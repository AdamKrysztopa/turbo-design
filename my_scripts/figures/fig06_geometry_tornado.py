"""F6 -- THE GEOMETRY GATE, drawn. No machine's sign can be flipped by its own geometry.

    uv run python my_scripts/figures/fig06_geometry_tornado.py

THE ESCAPE THIS FIGURE CLOSES
--------------------------------------------------------------------------------------
The second way to rescue a loss set that fails across three machines is to blame the
GEOMETRY: "the published dimensions are uncertain, we reconstructed the flowpaths, and
the errors are just input uncertainty."

They are not. `my_scripts/geometry_sensitivity.py` perturbs EVERY geometric input the
solver ACTUALLY READS -- r1h, r1s, r2, b2, tip clearance, backsweep, inducer blade angle,
LE blade thickness, blockage, Z_eff, blade lengths -- ONE AT A TIME, each within ITS OWN
PUBLISHED BAND, and re-solves the machine. This figure plots that computation. It does
not recompute it: `geometry_sensitivity` is IMPORTED and its own `run_hecc`/`run_eckardt`/
`run_cc3` are called. Nothing is duplicated and nothing is retyped.

(The gate it replaced was VACUOUS: it perturbed the reconstructed flowpath ARC, which the
meanline solver never reads, and reported a spread of EXACTLY 0.0000 pp. A test that
cannot fire catches nothing.)

WHAT TO LOOK AT
--------------------------------------------------------------------------------------
Per machine, a tornado: each input's |dPR| contribution, largest first. Behind it, the
RSS band. Against it, the RE-SOLVED PR error. The error is 3.3x / 7.1x / 5.1x its own
RSS band, and NO machine's interval crosses zero:

    HECC        +5.30 %   +- 1.60 pp   ->  [ +3.70,  +6.89] %   never touches 0
    Eckardt O   -4.51 %   +- 0.63 pp   ->  [ -5.14,  -3.87] %   never touches 0
    CC3        +19.24 %   +- 3.80 pp   ->  [+15.45, +23.04] %   never touches 0

THE SIGNS ARE NOT AN ARTEFACT OF THE GEOMETRY. That is the whole point.

WHAT IS *NOT* CLAIMED, AND THE FIGURE SAYS SO
--------------------------------------------------------------------------------------
The MONOTONIC ORDERING across the three machines is NOT robust -- the internal-loss and
recirculation bands of HECC and CC3 OVERLAP, so geometry alone can reorder that pair
(24-the-map.md S2b). Only the SIGNS are robust, and only the signs are claimed.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
OUT = REPO / "docs" / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
warnings.simplefilter("ignore")

import geometry_sensitivity as gs  # noqa: E402 -- THE GATE ITSELF. Imported, not reimplemented.

# --------------------------------------------------------------- RUN THE GATE
print("running the geometry gate (my_scripts/geometry_sensitivity.py) ...\n")
RESULTS = [gs.run_eckardt(), gs.run_hecc(), gs.run_cc3()]

# Short labels, keyed on the gate's OWN Row.name (the source of truth). Anything not
# listed falls through verbatim, so a new row in the gate can never be silently mislabelled.
SHORT = {
    "r1h": "$r_{1h}$  inducer hub radius",
    "r1s": "$r_{1s}$  inducer shroud radius",
    "r2": "$r_2$  impeller exit radius",
    "b2": "$b_2$  impeller exit width",
    "tip_clearance": "tip clearance",
    "backsweep_deg": "backsweep angle",
    "inducer_blade_angle_deg": "inducer blade angle",
    "le_blade_thickness (t1)": "LE blade thickness",
    "blockage": "exit metal blockage",
    "Z_eff": "$Z_{eff}$  effective blade count",
    "l_blade_m/l_main_m": "blade lengths",
    # CC3 publishes NO measured blade lengths, so its L_tilde falls back to the UNVERIFIED
    # Gambini & Vellini closure (debt D4). That caveat rides on the label, not in a footnote.
    "l_blade_m/l_main_m (L_tilde, UNVERIFIED Gambini fallback)": (
        "blade lengths  ⚠ UNVERIFIED fallback"
    ),
}

HIGH, LOW = "#c0392b", "#1f6feb"
fig, axes = plt.subplots(1, 3, figsize=(16.0, 6.4), gridspec_kw={"wspace": 0.78})

summary = []
for ax, mr in zip(axes, RESULTS):
    rows = sorted(mr.rows, key=lambda r: r.absmax_pr, reverse=True)
    rows = [r for r in rows if r.absmax_pr > 0.0]  # a row with zero effect has nothing to draw
    rss = gs._rss([r.absmax_pr for r in mr.rows])
    err = mr.base[0]  # THE RE-SOLVED error -- never the published one
    ratio = abs(err) / rss
    lo, hi = err - rss, err + rss
    summary.append((mr.name, err, rss, ratio, lo, hi))

    c = HIGH if err > 0 else LOW
    y = np.arange(len(rows))[::-1]
    ax.barh(y, [r.absmax_pr for r in rows], height=0.68, color=c, alpha=0.85, zorder=3)
    for yy, r in zip(y, rows):
        ax.text(
            r.absmax_pr + rss * 0.03,
            yy,
            f"{r.absmax_pr:.2f}",
            va="center",
            ha="left",
            fontsize=7.6,
            color="#333",
        )
    ax.set_yticks(y)
    ax.set_yticklabels([SHORT.get(r.name, r.name) for r in rows], fontsize=8.2)

    # the RSS band and the re-solved error, on the SAME axis (both are pp on PR)
    ax.axvline(rss, color="#111", lw=1.5, ls=(0, (4, 2)), zorder=5)
    ax.text(
        rss,
        len(rows) - 0.25,
        f"  RSS band\n  {rss:.2f} pp",
        fontsize=8.0,
        fontweight="bold",
        color="#111",
        va="top",
        ha="left",
    )
    ax.axvline(abs(err), color=c, lw=2.4, zorder=5)
    ax.text(
        abs(err),
        -1.15,
        f"|PR error| = {abs(err):.2f} %\n{ratio:.1f}× the RSS band",
        fontsize=8.6,
        fontweight="bold",
        color=c,
        va="center",
        ha="center",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=c, lw=1.0),
    )

    ax.set_xlim(0, max(abs(err), rss) * 1.34)
    ax.set_ylim(-2.0, len(rows) - 0.3)
    ax.set_xlabel("|ΔPR| contribution   [percentage points]", fontsize=9.4)
    ax.set_title(
        f"{mr.name}\nre-solved PR error {err:+.2f} %",
        fontsize=11,
        fontweight="bold",
        color=c,
        linespacing=1.5,
    )
    ax.grid(axis="x", color="#eee", lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="x", labelsize=8.4)

print("\n  THE GATE, as drawn:")
for name, err, rss, ratio, lo, hi in summary:
    print(
        f"    {name:10} re-solved {err:+7.2f} %   RSS +-{rss:5.2f} pp"
        f"   ratio {ratio:.2f}x   range [{lo:+7.2f}, {hi:+7.2f}] %"
        f"   crosses zero: {'YES' if lo <= 0.0 <= hi else 'NO'}"
    )

crosses = any(lo <= 0.0 <= hi for _, _, _, _, lo, hi in summary)
assert not crosses, "A SIGN CAN FLIP INSIDE ITS GEOMETRY BAND -- H_doctrine would be DEAD."

fig.suptitle(
    "F6 — the geometry gate.  Every input the solver reads, perturbed in its own published band.",
    fontsize=12.8,
    fontweight="bold",
    y=1.0,
)
fig.text(
    0.5,
    -0.055,
    "Computed by `my_scripts/geometry_sensitivity.py`, IMPORTED and run by this script — not reimplemented, not retyped. Each input is perturbed ONE AT A TIME within ITS OWN published band and the machine is RE-SOLVED.\n"
    "The bar is that input's |ΔPR|; the dashed line is the RSS of all of them; the solid coloured line is the machine's re-solved PR error. "
    + "  |  ".join(f"{n}: {r:.1f}× the RSS band" for n, _, _, r, _, _ in summary)
    + ".\n"
    "NO MACHINE'S ERROR INTERVAL CROSSES ZERO — "
    + ";  ".join(f"{n} [{lo:+.2f}, {hi:+.2f}] %" for n, _, _, _, lo, hi in summary)
    + " — so no sign can be flipped by geometry, and the opposite signs are not an input-uncertainty artefact.\n"
    "NOT CLAIMED: the monotonic ORDERING across the three machines is NOT robust — HECC's and CC3's internal-loss and recirculation bands overlap, so geometry alone can reorder that pair (24-the-map.md §2b). Only the SIGNS are claimed.",
    ha="center",
    va="top",
    fontsize=7.5,
    color="#555",
    linespacing=1.65,
)

fig.savefig(
    OUT / "fig06_geometry_tornado.pdf", bbox_inches="tight", metadata={"CreationDate": None}
)
fig.savefig(OUT / "fig06_geometry_tornado.png", dpi=190, bbox_inches="tight")
print(f"\nwrote {OUT / 'fig06_geometry_tornado.png'}")
