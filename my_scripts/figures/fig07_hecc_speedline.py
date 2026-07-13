"""F7 -- THE HECC SPEEDLINE. Model vs NASA measurement, with the band the rig can resolve.

    uv run python my_scripts/figures/fig07_hecc_speedline.py

WHY IT IS REGENERATED
--------------------------------------------------------------------------------------
The speedline plot that ships inside `my_scripts/hecc_stage.py:main()` PREDATES slices
S0-S7 and E-R3. Every number on it is stale. This script re-solves the whole line from the
driver's own `build()` / constants, so the figure cannot drift from the model again.

WHAT IS DRAWN, AND WITH WHAT AUTHORITY
--------------------------------------------------------------------------------------
LEFT -- stage total-pressure ratio. This is THE measurand the paper's central claim rests
on, and the ONLY quantity falsified beyond its instrument (01-uncertainty.md S4):

    stage PR_tt   model 4.9328   vs   NASA 4.6847 +- 0.0074 (2-sigma, STATED)
                  -> +5.30 %, which is 33x the measurement band.

The 2-sigma band (+-0.16 %, Braunscheidel et al. 2014 Table 5) is drawn on every measured
point. IT IS NARROWER THAN THE MARKER. That is the point: a model cannot be validated
tighter than the rig can resolve, and this rig resolves far tighter than the model misses.

RIGHT -- polytropic efficiency, REAL-GAS (`stage_eta_poly_realgas`, never the constant-cp
value, which inflates eta by ~0.8 points).

    *** eta_poly HAS NO STATED UNCERTAINTY ON HECC. *** 01-uncertainty.md S1: the cell is
    "BLANK. NOT STATED." What Braunscheidel states is a band on eta_tt (+-1.1 points), a
    DIFFERENT quantity. So the +-1.1 pt band is drawn in grey and labelled AS eta_tt's, for
    SCALE ONLY -- it is NOT eta_poly's band and must never be quoted as one. eta sits
    INSIDE it (0.86x), which is exactly why the paper's claim rests on PR ALONE.

Reading a band off the wrong quantity is the same defect class as reading a number out of
our own summary. It is not committed here.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
OUT = REPO / "docs" / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
warnings.simplefilter("ignore")

import hecc_stage  # noqa: E402
from turbodesign.centrifugal import InletState  # noqa: E402

# ---- the STATED 2-sigma measurement bands (docs/paper/01-uncertainty.md S1;
#      Braunscheidel et al. 2014 Table 5 + S IV.B). PR is a RELATIVE band; eta_tt is
#      ABSOLUTE, in efficiency points.
PR_BAND_REL = 0.0074 / 4.6847  # +-0.0074 abs on 4.6847 -> +-0.158 %, STATED
ETA_TT_BAND_PTS = 0.011  # +-1.1 points on eta_tt -- NOT eta_poly. Drawn for scale only.

# --------------------------------------------------------------- RE-SOLVE the speedline
print("re-solving the HECC speedline from the driver's own build() ...")
stage = hecc_stage.build(hecc_stage.BACKSWEEP)

flows, prs, etas = [], [], []
m = 4.60
while m <= 5.90:
    try:
        op = stage.solve(
            mdot=m, rpm=hecc_stage.RPM, inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01)
        )
        if op.stage_PR and op.stage_PR > 1.0:
            flows.append(m)
            prs.append(op.stage_PR)
            etas.append(op.stage_eta_poly_realgas)
    except Exception:  # choked -- the model's map simply ends, and the figure shows where
        break
    m += 0.02

dp = stage.solve(
    mdot=hecc_stage.MDOT_DESIGN,
    rpm=hecc_stage.RPM,
    inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
)
nasa = hecc_stage.nasa_speedline()  # (mdot_corr, PR_tt, eta_poly), from data/hecc/map_vaned.csv

pr_err = 100.0 * (dp.stage_PR / hecc_stage.NASA["PR_tt"] - 1.0)
eta_err = dp.stage_eta_poly_realgas - hecc_stage.NASA["eta_poly"]
k_pr = abs(dp.stage_PR - hecc_stage.NASA["PR_tt"]) / (PR_BAND_REL * hecc_stage.NASA["PR_tt"])
k_eta = abs(eta_err) / ETA_TT_BAND_PTS

# THE CHOKE FLOW. 🛑 NOT a second, independent failure -- the paper WITHDREW that claim.
# mdot_choke ~ P0/sqrt(T0), and the model chokes on the DIFFUSER EXIT ANNULUS (downstream
# of the inflated P0), so the choke error INHERITS the pressure error. ONE DEFECT, TWO
# SIGNATURES -- and it is NOT counted twice. This figure used to assert the opposite,
# IN TYPE, while its own LaTeX caption said the correct thing on the same page.
# The measured map's largest flow IS the rig's choke: the 100 % speedline goes vertical
# there (PR collapses 4.8 -> 3.4 at essentially constant mdot). The model's line ends where
# Stage.solve raises Choked. Both are taken from the data, not asserted.
m_choke_nasa = max(p[0] for p in nasa)
m_choke_model = flows[-1]
choke_err = 100.0 * (m_choke_model / m_choke_nasa - 1.0)

print(f"  model choked at mdot = {flows[-1]:.2f} kg/s   ({len(flows)} points solved)")
print(
    f"  CHOKE FLOW     model {m_choke_model:.2f}  vs NASA {m_choke_nasa:.2f} kg/s"
    f"  -> {choke_err:+.1f} %  *** THE MODEL PASSES {choke_err:+.0f} % MORE FLOW BEFORE CHOKING ***"
)
print(
    f"  DESIGN POINT   PR_tt  model {dp.stage_PR:.6f}  vs NASA {hecc_stage.NASA['PR_tt']:.4f}"
    f"  -> {pr_err:+.2f} %   = {k_pr:.1f}x the 2-sigma band"
)
print(
    f"                 eta_p  model {dp.stage_eta_poly_realgas:.6f}"
    f"  vs NASA {hecc_stage.NASA['eta_poly']:.4f}  -> {eta_err:+.4f}"
    f"   = {k_eta:.2f}x eta_tt's band (eta_poly's own band is NOT STATED)"
)

# --------------------------------------------------------------- the figure
HIGH, MEAS = "#c0392b", "#111"
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.6))

nm = [p[0] for p in nasa]

# ================= LEFT: PR_tt -- THE measurand
npr = [p[1] for p in nasa]
ax1.errorbar(
    nm,
    npr,
    yerr=[p * PR_BAND_REL for p in npr],
    fmt="o",
    ms=6,
    color=MEAS,
    mfc="white",
    mew=1.5,
    capsize=3,
    lw=1.2,
    zorder=5,
    label="NASA measured (Braunscheidel 2014), 2σ = ±0.16 %",
)
ax1.plot(flows, prs, "-", color=HIGH, lw=2.4, zorder=4, label="model, one frozen coefficient set")
ax1.plot(
    [hecc_stage.MDOT_DESIGN],
    [dp.stage_PR],
    "s",
    ms=13,
    color=HIGH,
    mec="white",
    mew=1.6,
    zorder=7,
    label="model design point",
)
ax1.plot(
    [hecc_stage.MDOT_DESIGN],
    [hecc_stage.NASA["PR_tt"]],
    "*",
    ms=19,
    color=MEAS,
    mec="white",
    mew=1.0,
    zorder=7,
    label="NASA design point, 4.6847",
)
ax1.annotate(
    "",
    xy=(hecc_stage.MDOT_DESIGN, dp.stage_PR),
    xytext=(hecc_stage.MDOT_DESIGN, hecc_stage.NASA["PR_tt"]),
    arrowprops=dict(arrowstyle="<->", color=HIGH, lw=2.0),
    zorder=6,
)
ax1.text(
    hecc_stage.MDOT_DESIGN + 0.055,
    0.5 * (dp.stage_PR + hecc_stage.NASA["PR_tt"]),
    f"{pr_err:+.2f} %\n= {k_pr:.0f}× the 2σ band",
    fontsize=10,
    fontweight="bold",
    color=HIGH,
    va="center",
    linespacing=1.5,
    bbox=dict(boxstyle="round,pad=0.4", fc="#fff5f5", ec=HIGH, lw=1.1),
)
# ---- THE CHOKE MISMATCH. Visible only in the plot; no scalar in the register carries it.
for xc, col, lab in (
    (m_choke_nasa, MEAS, f"NASA chokes\n{m_choke_nasa:.2f} kg s⁻¹"),
    (m_choke_model, HIGH, f"model chokes\n{m_choke_model:.2f} kg s⁻¹"),
):
    ax1.axvline(xc, color=col, lw=1.3, ls=(0, (4, 3)), zorder=3, alpha=0.85)
    ax1.text(
        xc,
        2.60,
        lab,
        fontsize=8.0,
        fontweight="bold",
        color=col,
        ha="center",
        va="bottom",
        linespacing=1.4,
        bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=col, lw=0.9),
    )
ax1.annotate(
    "",
    xy=(m_choke_model, 3.35),
    xytext=(m_choke_nasa, 3.35),
    arrowprops=dict(arrowstyle="<->", color="#8a6d0b", lw=1.8),
    zorder=6,
)
ax1.text(
    0.5 * (m_choke_nasa + m_choke_model),
    3.45,
    f"{choke_err:+.0f} % FLOW",
    fontsize=9.4,
    fontweight="bold",
    color="#8a6d0b",
    ha="center",
    va="bottom",
)

ax1.set_xlabel("corrected mass flow   [kg s$^{-1}$]", fontsize=11)
ax1.set_ylabel("stage total-pressure ratio  $PR_{tt}$   [–]", fontsize=11)
ax1.set_title(
    "PR — FALSIFIED beyond the instrument", fontsize=11.5, fontweight="bold", color=HIGH, pad=8
)
ax1.legend(loc="lower left", fontsize=8.0, frameon=False, bbox_to_anchor=(-0.02, -0.02))
ax1.grid(color="#eee", lw=0.8, zorder=0)
ax1.set_axisbelow(True)
ax1.set_ylim(2.4, 5.25)
for s in ("top", "right"):
    ax1.spines[s].set_visible(False)

# ================= RIGHT: eta_poly -- INSIDE its band, and its band is not even its own
neta = [p[2] for p in nasa]
ax2.fill_between(
    [min(nm) - 0.1, max(nm) + 0.1],
    [hecc_stage.NASA["eta_poly"] - ETA_TT_BAND_PTS] * 2,
    [hecc_stage.NASA["eta_poly"] + ETA_TT_BAND_PTS] * 2,
    color="#999",
    alpha=0.22,
    zorder=1,
    label="±1.1 pt — this is $\\eta_{tt}$'s band, NOT $\\eta_{poly}$'s (drawn for SCALE only)",
)
ax2.plot(
    nm,
    neta,
    "o",
    ms=6,
    color=MEAS,
    mfc="white",
    mew=1.5,
    zorder=5,
    label="NASA measured $\\eta_{poly}$ — NO stated uncertainty",
)
ax2.plot(
    flows, etas, "-", color="#1f6feb", lw=2.4, zorder=4, label="model (real-gas $\\eta_{poly}$)"
)
ax2.plot(
    [hecc_stage.MDOT_DESIGN],
    [dp.stage_eta_poly_realgas],
    "s",
    ms=13,
    color="#1f6feb",
    mec="white",
    mew=1.6,
    zorder=7,
    label="model design point",
)
ax2.plot(
    [hecc_stage.MDOT_DESIGN],
    [hecc_stage.NASA["eta_poly"]],
    "*",
    ms=19,
    color=MEAS,
    mec="white",
    mew=1.0,
    zorder=7,
    label="NASA design point, 0.8553",
)
ax2.axvline(m_choke_nasa, color=MEAS, lw=1.3, ls=(0, (4, 3)), zorder=3, alpha=0.85)
ax2.axvline(m_choke_model, color="#1f6feb", lw=1.3, ls=(0, (4, 3)), zorder=3, alpha=0.85)
ax2.text(
    0.5,
    0.985,
    f"$\\eta$ error {eta_err:+.4f}  =  {k_eta:.2f}× that band.\n"
    "η IS INSIDE IT. THE PAPER'S CLAIM RESTS ON PR ALONE.",
    transform=ax2.transAxes,
    ha="center",
    va="top",
    fontsize=9.4,
    fontweight="bold",
    color="#111",
    linespacing=1.5,
    bbox=dict(boxstyle="round,pad=0.45", fc="#fffbe6", ec="#111", lw=1.2),
)
ax2.set_xlabel("corrected mass flow   [kg s$^{-1}$]", fontsize=11)
ax2.set_ylabel("stage polytropic efficiency  $\\eta_{poly}$   [–]", fontsize=11)
ax2.set_title(
    "η — INSIDE its band. Not evidence, in either direction.",
    fontsize=11.5,
    fontweight="bold",
    color="#555",
    pad=8,
)
ax2.set_xlim(min(nm) - 0.08, max(max(nm), max(flows)) + 0.08)
ax2.set_ylim(0.50, 0.955)
ax2.legend(loc="lower left", fontsize=8.0, frameon=False, bbox_to_anchor=(-0.02, -0.02))
ax2.grid(color="#eee", lw=0.8, zorder=0)
ax2.set_axisbelow(True)
for s in ("top", "right"):
    ax2.spines[s].set_visible(False)

fig.suptitle(
    "F7 — the HECC speedline.  One frozen coefficient set, nothing tuned.",
    fontsize=13,
    fontweight="bold",
    y=0.99,
)
fig.text(
    0.5,
    -0.03,
    "Re-solved by this script from `my_scripts/hecc_stage.py`'s own build() and constants. Measured map: data/hecc/map_vaned.csv (Braunscheidel et al. 2014).\n"
    "LEFT: the PR error bars are ±0.16 % (2σ, STATED, Table 5) and are NARROWER THAN THE MARKERS — the rig resolves ~30× tighter than the model misses. "
    'RIGHT: η_poly has NO stated uncertainty on HECC (01-uncertainty.md §1 — the cell reads "BLANK. NOT STATED");\n'
    "the grey band is η_tt's ±1.1 pt, a DIFFERENT quantity, drawn for scale only and never to be quoted as η_poly's. "
    "Only ONE quantity in this project is falsified beyond its instrument, and it is PR.\n"
    f"*** THE SHAPE IS WRONG, NOT ONLY THE DESIGN POINT: the measured line goes vertical into choke at {m_choke_nasa:.2f} kg s⁻¹; the model stays flat and does not choke until {m_choke_model:.2f} — it passes {choke_err:+.0f} % MORE FLOW. "
    "The shape is wrong, not only the design point -- and it is visible ONLY by plotting the line. "
    "It is NOT a second, independent falsification: choke flow scales with the delivered total "
    "pressure, so it INHERITS the pressure error. One defect, two signatures. We do not count it twice.",
    ha="center",
    va="top",
    fontsize=7.6,
    color="#555",
    linespacing=1.65,
)

fig.savefig(OUT / "fig07_hecc_speedline.pdf", bbox_inches="tight", metadata={"CreationDate": None})
fig.savefig(OUT / "fig07_hecc_speedline.png", dpi=190, bbox_inches="tight")
print(f"\nwrote {OUT / 'fig07_hecc_speedline.png'}")
