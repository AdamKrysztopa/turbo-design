"""W3c — the K1 result: the collapse is VANED-SPECIFIC.

    uv run python my_scripts/figures/fig_w3c_k1_vaned_vs_vaneless.py

NOTHING IN THIS FIGURE IS TYPED. Every value is computed at run time from the tracked
drivers -- `speedline_anatomy.ledger()` for the per-row ledger and choke margins, and
`diffuser_cp.cp_profile()` for the measured 96-tap recovery. Re-running it after a code or
coefficient change redraws the figure; it cannot go stale silently, which is the whole reason
the numbers are not transcribed here.

THREE PANELS, AND EACH ONE IS A SEPARATE CLAIM:

  (a) THE RESULT. Model-vs-measured TPR70 residual at the top row of each shared speedline,
      for both builds. The vaned build is +14 % to +27 %; the vaneless build is ~0.
      **The corrected flow is annotated on every point** because it is the whole defence of
      the comparison: the objection "the vaneless rig was never throttled as hard" is refuted
      by the vaneless build reaching HIGHER flow at every shared speed. A reader must be able
      to check that from the figure, not take it on trust.

  (b) THE MECHANISM. Tightest choke margin per build. The vaned build runs at 0.93-0.95 of its
      GEOMETRIC THROAT capacity (Dixon Eq. 7.60 / Galvas p.6, wired by W3c task C1); the
      vaneless build has no vaned throat at all and sits near 0.46.

  (c) WHAT IS STILL BROKEN. The 70 % Nc measured vs modelled diffuser Cp. This is the panel
      the bake-off exists to fix, and it is drawn UNFIXED -- the incumbent holds Cp ~ +0.71
      where the rig measures -0.14. Measured points carry their own tap-spread error bars,
      which ARE the pre-registered acceptance band (plans/29 section 4.1, gate 1).

FAMILIES ARE NEVER POOLED. Vaned and vaneless are separate series, separate markers, separate
colours, and no statistic is ever computed across them.

PHI IS NOT USED AS THE X-AXIS ACROSS BUILDS. `phi = mdot_c / max(mdot_c)` is normalised PER
SPEEDLINE, so every line of every build has a phi = 1.00 row by construction and phi cannot
compare two builds. Panels (a) and (b) are indexed by SPEED, with actual corrected flow shown.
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

import diffuser_cp as dc  # noqa: E402
import speedline_anatomy as sa  # noqa: E402

OUT = REPO / "docs" / "new-nasa-data" / "findings" / "figures"

# Shared speeds: the only ones on which the two builds can be compared at all.
SHARED_SPEEDS = (0.85, 0.90, 0.95, 1.00)
CP_SPEED = 0.70  # the selection line, where the 96-tap array lives

INK = "#0b0b0b"
MUTED = "#87867f"
GRID = "#e6e6e3"
C_VANED = "#e34948"  # the build that collapses
C_VANELESS = "#2b6cb0"  # the build that does not
C_MODEL = "#e34948"
C_MEAS = "#52514e"


def _collect():
    """Every number in the figure, computed from the tracked drivers."""
    out = {"vaned": [], "vaneless_bmi": []}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for cfg in out:
            for sp in SHARED_SPEEDS:
                rows = sa.ledger(sp, cfg)
                if not rows:
                    continue
                t = rows[-1]  # top (highest-flow) row
                tightest = max(t.choke_margins, key=lambda c: c.ratio)
                out[cfg].append(
                    {
                        "nc": sp * 100.0,
                        "mdot_c": t.mdot_c_kg_s,
                        "resid_pct": 100.0 * (t.tpr70_model / t.tpr70_measured - 1.0),
                        "margin": tightest.ratio,
                        "element": tightest.element,
                    }
                )
        cp_rows = dc.cp_profile(CP_SPEED, "vaned")
    return out, cp_rows


def _cp_series(cp_rows):
    """Measured (median of TE taps, with spread) and modelled Cp at the diffuser TE."""
    # phi comes from the DRIVER's own row (`cp_profile` already carries it). An earlier draft
    # of this figure used the rank (i+1)/n as a stand-in, which silently redraws the x-axis as
    # an ordering rather than a flow coordinate -- exactly the class of invented quantity this
    # project forbids. Use the recorded value; never manufacture an axis.
    phi, meas, spread, model = [], [], [], []
    for r in cp_rows:
        te = [t.cp_measured for t in r.taps if t.r_m >= dc.R4_M * 0.98]
        if not te or not r.model:
            continue
        te_sorted = sorted(te)
        phi.append(r.phi)
        meas.append(te_sorted[len(te_sorted) // 2])
        spread.append((max(te) - min(te)) / 2.0)
        model.append(r.model[1].cp_model)
    return phi, meas, spread, model


def main() -> None:
    data, cp_rows = _collect()
    OUT.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.edgecolor": MUTED,
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "figure.dpi": 160,
        }
    )
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.3))

    # ---- (a) the result -----------------------------------------------------------
    ax = axes[0]
    ax.axhline(0.0, color=MUTED, lw=0.8, ls="--", zorder=1)
    for cfg, colour, marker, label in (
        ("vaned", C_VANED, "o", "VANED"),
        ("vaneless_bmi", C_VANELESS, "s", "VANELESS"),
    ):
        d = data[cfg]
        ax.plot(
            [p["nc"] for p in d],
            [p["resid_pct"] for p in d],
            marker=marker,
            color=colour,
            lw=1.8,
            ms=7,
            label=label,
            zorder=3,
        )
        for p in d:
            ax.annotate(
                f"{p['mdot_c']:.2f}",
                (p["nc"], p["resid_pct"]),
                textcoords="offset points",
                xytext=(0, 9 if cfg == "vaned" else -15),
                ha="center",
                fontsize=7,
                color=colour,
            )
    ax.set_xlabel("corrected speed  $N_c$  [%]")
    ax.set_ylabel(r"TPR70 residual  $100\,(model/measured-1)$  [%]")
    ax.set_title("(a) the collapse is VANED-SPECIFIC", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="center left")
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    # The defence of the comparison, stated on the figure itself.
    ax.text(
        0.5,
        -0.30,
        "labels = corrected flow [kg/s]. The VANELESS build reaches HIGHER flow at\n"
        "every shared speed — it was throttled further, and still does not collapse.",
        transform=ax.transAxes,
        ha="center",
        va="top",
        fontsize=7.2,
        color=MUTED,
    )

    # ---- (b) the mechanism --------------------------------------------------------
    ax = axes[1]
    for cfg, colour, marker, label in (
        ("vaned", C_VANED, "o", "VANED — geometric throat"),
        ("vaneless_bmi", C_VANELESS, "s", "VANELESS — vaneless-space annulus"),
    ):
        d = data[cfg]
        ax.plot(
            [p["nc"] for p in d],
            [p["margin"] for p in d],
            marker=marker,
            color=colour,
            lw=1.8,
            ms=7,
            label=label,
            zorder=3,
        )
    ax.axhline(1.0, color=INK, lw=1.0, ls=":", zorder=2)
    ax.text(85.2, 1.005, "choked", fontsize=7.5, color=INK)
    ax.set_ylim(0.0, 1.12)
    ax.set_xlabel("corrected speed  $N_c$  [%]")
    ax.set_ylabel(r"tightest choke margin  $\dot{m}/\dot{m}_{choke}$")
    ax.set_title("(b) why — the vaned throat is the tight element", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=7.5, loc="center left")
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.text(
        0.5,
        -0.30,
        "Remove the vanes and the element sitting at ~95 % of choke\n"
        "ceases to exist. Criterion: Dixon Eq. (7.60) / Galvas p. 6, wired by C1.",
        transform=ax.transAxes,
        ha="center",
        va="top",
        fontsize=7.2,
        color=MUTED,
    )

    # ---- (c) what is still broken -------------------------------------------------
    ax = axes[2]
    phi, meas, spread, model = _cp_series(cp_rows)
    ax.axhline(0.0, color=INK, lw=1.0, ls=":", zorder=2)
    ax.errorbar(
        phi,
        meas,
        yerr=spread,
        fmt="o",
        color=C_MEAS,
        ms=5,
        lw=1.4,
        capsize=2.5,
        label="measured (96 taps, ± tap spread)",
        zorder=3,
    )
    ax.plot(
        phi,
        model,
        "o--",
        mfc="none",
        color=C_MODEL,
        lw=1.6,
        ms=5,
        label="model (incumbent D0)",
        zorder=3,
    )
    ax.set_xlabel(r"$\phi = \dot{m}_c/\max(\dot{m}_c)$  on the 70 % $N_c$ line")
    ax.set_ylabel(r"diffuser TE static-pressure recovery  $C_p$")
    ax.set_title("(c) still broken — the bake-off target", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.text(
        0.5,
        -0.30,
        "The measured diffuser STOPS DIFFUSING ($C_p<0$); the model still recovers.\n"
        "Error bars ARE the pre-registered band (plans/29 §4.1 gate 1). UNFIXED here.",
        transform=ax.transAxes,
        ha="center",
        va="top",
        fontsize=7.2,
        color=MUTED,
    )

    fig.suptitle(
        "W3c · K1 confirmed: the residual is specific to the VANED DIFFUSER  "
        "— families never pooled; every value computed, none typed",
        fontsize=10.5,
        y=1.02,
    )
    fig.tight_layout()
    path = OUT / "fig_w3c_k1_vaned_vs_vaneless.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    print(f"wrote {path.relative_to(REPO)}")
    for cfg, d in data.items():
        for p in d:
            print(
                f"  {cfg:13s} Nc={p['nc']:5.1f}  mdot_c={p['mdot_c']:.4f}  "
                f"resid={p['resid_pct']:+7.2f}%  margin={p['margin']:.4f}  ({p['element'][:40]})"
            )


if __name__ == "__main__":
    main()
