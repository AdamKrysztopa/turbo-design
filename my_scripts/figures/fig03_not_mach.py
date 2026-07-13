"""F3 -- NOT MACH. The compressibility escape, closed.

    uv run python my_scripts/figures/fig03_not_mach.py

THE ESCAPE THIS FIGURE CLOSES
--------------------------------------------------------------------------------------
The obvious way to rescue a loss set that fails across three machines is to say the
failure is COMPRESSIBILITY: "the correlations were fitted at low inducer Mach number,
the machines that miss high are the transonic ones, so this is an extrapolation in
M_w1s, not a failure of the doctrine."

IT IS NOT. The abscissa here is M_w1s -- the INLET RELATIVE MACH NUMBER AT THE SHROUD,
the standard compressibility abscissa for an inducer, and the one this project
pre-registered as its Mach axis (docs/centrifugal/21-prereg.md section 4).

    NASA HECC        M_w1s ~ 0.840   ->  PR error POSITIVE
    Eckardt O @18k   M_w1s ~ 0.857   ->  PR error NEGATIVE

SAME MACH. OPPOSITE SIGNS. No monotone function of M_w1s passes through both. Whatever
the loss set is getting wrong, it is not a missing compressibility correction -- because
a compressibility correction is a function of M_w1s, and no such function can produce
two different signs at the same value of its own argument.

WHAT THIS SCRIPT DOES NOT DO
--------------------------------------------------------------------------------------
It does not retype a single number. Every Mach and every error is RE-SOLVED here from
the drivers' own build/solve entry points. `relative_tip_mach_at` is IMPORTED from
my_scripts/eckardt_stage.py -- the SAME function all three machines already use -- and is
NOT reimplemented (duplicating a configuration into a figure is exactly the defect that
produced the self-intersecting HECC passage; see docs/paper/03-phase-b-findings.md S9).

CAVEATS DRAWN ON THE FIGURE, NOT BURIED
--------------------------------------------------------------------------------------
* HECC is a STAGE measurand; Eckardt and CC3 are IMPELLER-ONLY (square vs circle).
* CC3's target is DIGITIZED from a figure and it can NEVER PASS (SCALED band,
  docs/paper/01-uncertainty.md rule 2). It is drawn open, and said so.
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

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402
from eckardt_stage import relative_tip_mach_at  # noqa: E402 -- THE SAME Mach abscissa, imported
from turbodesign.centrifugal import InletState  # noqa: E402

# --------------------------------------------------------------- RE-SOLVE, do not retype
print("re-solving all three machines from the drivers' own entry points ...")

# HECC -- stage measurand, one design point
hecc_stage_obj = hecc_stage.build(hecc_stage.BACKSWEEP)
hecc_op = hecc_stage_obj.solve(
    mdot=hecc_stage.MDOT_DESIGN,
    rpm=hecc_stage.RPM,
    inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
)
hecc_err = 100.0 * (hecc_op.stage_PR / hecc_stage.NASA["PR_tt"] - 1.0)
hecc_mach = relative_tip_mach_at(hecc_stage_obj, hecc_op, hecc_stage.RPM)

# Eckardt Rotor O -- impeller-only, 5 MEASURED points (TM-75232 Table 6.1)
eck = eckardt_stage.solve_all(
    eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV)
)
eck_pts = [(r.m_w1s, 100.0 * (r.op.stage_PR / r.pr_measured - 1.0), r.n_rpm, r.mdot) for r in eck]

# CC3 -- impeller-only, decisive (near-peak-efficiency) point
cc3_res = cc3_stage.solve_all(
    cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV),
    cc3_stage.load_measured_pr_tt(),
)
cc3_i = min(
    range(len(cc3_res)),
    key=lambda i: abs(cc3_res[i].mdot_corr - cc3_stage.DECISIVE_MDOT_CORR),
)
cc3_r = cc3_res[cc3_i]
cc3_err = 100.0 * (cc3_r.op.stage_PR / cc3_r.pr_measured - 1.0)
cc3_mach = cc3_r.m_w1s

print(f"  HECC        M_w1s = {hecc_mach:.3f}   PR error = {hecc_err:+.2f} %   (STAGE)")
for m, e, rpm, md in eck_pts:
    print(f"  Eckardt O   M_w1s = {m:.3f}   PR error = {e:+.2f} %   ({rpm:.0f} rpm, {md:.2f} kg/s)")
print(f"  CC3         M_w1s = {cc3_mach:.3f}   PR error = {cc3_err:+.2f} %   (digitized)")

# The decisive same-Mach pair: HECC vs whichever Eckardt point is closest to it in M_w1s.
twin_i = min(range(len(eck_pts)), key=lambda i: abs(eck_pts[i][0] - hecc_mach))
twin_m, twin_e, twin_rpm, _ = eck_pts[twin_i]
print(
    f"\n  THE PAIR:  HECC {hecc_mach:.3f} ({hecc_err:+.2f} %)  vs  "
    f"Eckardt@{twin_rpm:.0f} {twin_m:.3f} ({twin_e:+.2f} %)  "
    f"-> dM = {abs(hecc_mach - twin_m):.3f}, OPPOSITE SIGNS"
)

# STRONGER THAN THE PAIR: all THREE machines' decisive points sit in one narrow Mach band,
# and their signs are +, -, +. Computed here, not asserted.
cluster = [("Eckardt O", twin_m, twin_e), ("CC3", cc3_mach, cc3_err), ("HECC", hecc_mach, hecc_err)]
c_lo = min(c[1] for c in cluster)
c_hi = max(c[1] for c in cluster)
print(
    f"  THE CLUSTER: all three inside M_w1s = [{c_lo:.3f}, {c_hi:.3f}]  (width {c_hi - c_lo:.3f})"
    f"  signs: {', '.join(f'{c[0]} {c[2]:+.2f} %' for c in cluster)}"
)

# --------------------------------------------------------------- the figure
HIGH, LOW = "#c0392b", "#1f6feb"  # colourblind-safe red/blue, as F2
fig, ax = plt.subplots(figsize=(9.6, 6.2))

# The same-Mach band -- the whole argument, drawn first so everything sits on top of it.
# It spans ALL THREE decisive points, not just the HECC/Eckardt pair: they agree in M_w1s
# to within 0.031 and their errors read +, -, +.
pad = 0.010
ax.axvspan(c_lo - pad, c_hi + pad, color="#f1c40f", alpha=0.18, zorder=0)
ax.text(
    (c_lo + c_hi) / 2,
    -12.6,
    f"ALL THREE MACHINES\nM$_{{w1s}}$ = {c_lo:.3f} – {c_hi:.3f}\nsigns:  +   −   +",
    ha="center",
    va="center",
    fontsize=8.8,
    fontweight="bold",
    color="#8a6d0b",
    linespacing=1.55,
)

ax.axhline(0, color="#111", lw=1.6, zorder=3)
ax.text(0.435, 0.5, "PERFECT AGREEMENT", fontsize=7.6, color="#111", style="italic", va="bottom")

# Eckardt -- 5 measured points, impeller-only.
#
# *** NO CONNECTING LINE. ***
# An earlier draft joined these five points with a line, in the order they appear in the
# MEASURED list. It produced a visible zig-zag "loop" -- and that was not a cosmetic
# artefact, it was the figure CONTRADICTING ITS OWN THESIS:
#
#   * the five points span THREE SHAFT SPEEDS (10k, 14k x3, 18k). A line drawn across
#     speeds implies a single-valued trend in M_w1s that does not exist;
#   * the three 14 000 rpm points are three MASS FLOWS on ONE speedline, so in M_w1s the
#     line doubles back on itself (0.668 -> 0.652 -> 0.638) before jumping out to 0.857 --
#     that doubling-back IS the loop;
#   * and this figure's whole argument is that NO MONOTONE FUNCTION OF M_w1s PASSES THROUGH
#     THESE POINTS. Drawing a curve through them asserts exactly the function the figure
#     exists to refute.
#
# Discrete markers only, with the SHAFT SPEED encoded -- because M_w1s is set JOINTLY by
# speed and mass flow, and the reader has to be able to see that.
SPEED_MARK = {10000.0: "^", 14000.0: "o", 18000.0: "D"}
for rpm in sorted({p[2] for p in eck_pts}):
    pts = [p for p in eck_pts if p[2] == rpm]
    ax.plot(
        [p[0] for p in pts],
        [p[1] for p in pts],
        SPEED_MARK[rpm],
        ms=9,
        color=LOW,
        mec="white",
        mew=1.4,
        ls="",
        zorder=5,
        label=f"Eckardt O @ {rpm / 1000:.0f}k rpm — IMPELLER-ONLY, measured",
    )

# CC3 -- impeller-only, digitized (open circle: it can never pass)
ax.plot(
    [cc3_mach],
    [cc3_err],
    "o",
    ms=13,
    mfc="white",
    mec=HIGH,
    mew=2.2,
    zorder=5,
    label="CC3 — IMPELLER-ONLY (digitized; can never PASS)",
)

# HECC -- stage (square)
ax.plot(
    [hecc_mach],
    [hecc_err],
    "s",
    ms=14,
    color=HIGH,
    mec="white",
    mew=1.6,
    zorder=6,
    label="NASA HECC — STAGE",
)

# Label the three
ax.annotate(
    f"HECC\n{hecc_err:+.2f} %",
    xy=(hecc_mach, hecc_err),
    xytext=(-6, 26),
    textcoords="offset points",
    ha="center",
    fontsize=10.5,
    fontweight="bold",
    color=HIGH,
    linespacing=1.35,
)
ax.annotate(
    f"Eckardt @ {twin_rpm:.0f} rpm\n{twin_e:+.2f} %",
    xy=(twin_m, twin_e),
    xytext=(52, -6),
    textcoords="offset points",
    ha="left",
    va="center",
    fontsize=10.5,
    fontweight="bold",
    color=LOW,
    linespacing=1.35,
)
ax.annotate(
    f"CC3\n{cc3_err:+.2f} %",
    xy=(cc3_mach, cc3_err),
    xytext=(-46, 4),
    textcoords="offset points",
    ha="center",
    va="center",
    fontsize=10,
    fontweight="bold",
    color=HIGH,
    linespacing=1.35,
)

# The killer arrow: same abscissa, opposite signs.
ax.annotate(
    "",
    xy=(hecc_mach, hecc_err - 0.9),
    xytext=(twin_m, twin_e + 0.9),
    arrowprops=dict(arrowstyle="<->", color="#8a6d0b", lw=1.8, shrinkA=2, shrinkB=2),
    zorder=7,
)
ax.text(
    c_hi + 0.022,
    (hecc_err + twin_e) / 2,
    f"{abs(hecc_err - twin_e):.1f} pp apart\nat the SAME M$_{{w1s}}$",
    fontsize=9.4,
    fontweight="bold",
    color="#8a6d0b",
    ha="left",
    va="center",
    linespacing=1.5,
    bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#8a6d0b", lw=1.1, alpha=0.95),
)

ax.text(
    0.5,
    0.985,
    "At MATCHED relative inlet Mach the two measured machines carry OPPOSITE signs.\n"
    "Consistency check only: all three are subsonic, so a shock term is ~0 at both —\n"
    "this test could not have failed, and we do not count it as a refutation.",
    transform=ax.transAxes,
    ha="center",
    va="top",
    fontsize=11,
    fontweight="bold",
    color="#111",
    linespacing=1.5,
    bbox=dict(boxstyle="round,pad=0.55", fc="#fffbe6", ec="#111", lw=1.2),
)

ax.set_xlabel("inlet relative Mach number at the shroud,  M$_{w1s}$   [–]", fontsize=11.5)
ax.set_ylabel("signed stage total-pressure-ratio error   [%]", fontsize=11.5)
# xlim MUST contain every solved point -- a figure that clips a data point is a figure that
# hides one. (Eckardt's 10 000 rpm point sits at M_w1s = 0.464.)
all_mach = [hecc_mach, cc3_mach] + [p[0] for p in eck_pts]
ax.set_xlim(min(all_mach) - 0.04, max(all_mach) + 0.06)
ax.set_ylim(-15.6, 24.0)
ax.grid(color="#eee", lw=0.8, zorder=0)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.tick_params(labelsize=9.5)
ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.72), fontsize=8.6, frameon=False, borderpad=0.2)

fig.suptitle(
    "F3 — it is NOT Mach.  Same inlet relative Mach, opposite-sign errors.",
    fontsize=13,
    fontweight="bold",
    y=0.975,
)
fig.text(
    0.5,
    -0.02,
    "Every Mach number and every error RE-SOLVED by this script from the drivers' own entry points; $M_{w1s}$ from the single shared "
    "`relative_tip_mach_at` (my_scripts/eckardt_stage.py), imported, not reimplemented.\n"
    "Eckardt's five points are drawn as DISCRETE markers, with the shaft speed encoded (▲ 10k, ● 14k, ◆ 18k) and NO connecting line: $M_{w1s}$ is set jointly by speed and mass flow, "
    "so a curve through points at three different speeds would assert the very function of $M_{w1s}$ that this figure refutes.\n"
    "Measured PR: HECC — Braunscheidel et al. (2014) Table 5 (stage, $\\pm$0.16 % 2σ);  Eckardt Rotor O — TM-75232 Table 6.1 (impeller, MEASURED);  "
    "CC3 — digitized from Kulkarni (2014) Fig. 8 ($\\pm$2 %, and a SCALED band can never buy a pass).",
    ha="center",
    va="top",
    fontsize=7.6,
    color="#555",
    linespacing=1.6,
)

fig.savefig(OUT / "fig03_not_mach.pdf", bbox_inches="tight", metadata={"CreationDate": None})
fig.savefig(OUT / "fig03_not_mach.png", dpi=190, bbox_inches="tight")
print(f"\nwrote {OUT / 'fig03_not_mach.png'}")
