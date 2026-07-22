"""F9 -- E-R13d, THE CLEARANCE SWEEP. Sign predicted BLIND; magnitude too shallow (D3).

    uv run python my_scripts/figures/fig09_er13d_clearance.py

THE ONE GENUINELY BLIND LEG OF THE CAMPAIGN. Before the slope was computed, the prereg
(plans/_executed/03-prereg-r13.md Sec E-R13d) committed the SIGN:

    d(PR)/d(clearance) < 0

The model reproduces that sign. What it does NOT reproduce is the MAGNITUDE: the modelled
slope is a fraction of the measured one, with NON-OVERLAPPING 95 % confidence intervals.
That is verdict D3 -- correct sign, under-stated magnitude -- and it is the third
independent corroboration of O1 (the residual is in the diffuser).

METHOD (findings/17-er13d-result.md; the fit is NOT re-implemented here)
    OLS   TPR ~ a + b*clearance_mil + c*MDOTC,   restricted to NC >= 97
so the corrected speed band cancels omega and MASS FLOW IS CONTROLLED -- a raw
PR-vs-clearance scatter would confound the throttle with the clearance. Measured side: all
band rows. Model side: converged rows only. Both channels are drawn:
    TPR30 -- the impeller-exit plane
    TPR70 -- the full-stage plane
This script CALLS hecc_er13d.clearance_slopes_live(), the same self-contained entry point
paper_numbers_tex.py calls for \\ERdModelSlope / \\ERdMeasSlope / \\ERdSlopeRatio, so the
figure cannot drift from the paper's macros. It re-solves the archive sweep rows live
through the frozen model; nothing is tuned and no coefficient is touched.

*** THE LOCKED CAVEAT IS DRAWN ON THE FIGURE, NOT BURIED IN THE CAPTION. ***
Clearance moves BOTH an internal loss (Jansen clearance) AND leakage (parasitic). There is
NO TORQUE CHANNEL anywhere in the HECC archive, so parasitic work cannot be separated from
internal loss BY MEASUREMENT. This sweep therefore scores the clearance-loss + leakage SUM
ONLY. A D3 verdict says "the SUM is too weak in the model" -- it is NEVER evidence about
either mechanism alone, and it neither validates nor falsifies either one. CLAUDE.md rule 6
stands unaided by this experiment, and the figure says so on its face.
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
sys.path.insert(0, str(REPO))
OUT = REPO / "docs" / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
warnings.simplefilter("ignore")

import hecc_er13d as e13d  # noqa: E402

MODEL_C = "#B2182B"
MEAS_C = "#2166AC"
GREY = "#666666"

CHANNEL_LABEL = {
    "TPR30": "TPR30\nimpeller-exit plane",
    "TPR70": "TPR70\nfull-stage plane",
}


def main() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = e13d.clearance_slopes_live()

    channels = ["TPR30", "TPR70"]
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.4), sharey=False)
    fig.suptitle(
        "F9 — E-R13d: the clearance sweep.  Sign committed BLIND and reproduced; "
        "magnitude too shallow (D3).",
        fontsize=12.5,
        fontweight="bold",
    )

    for ax, ch in zip(axes, channels):
        d = res[ch]
        meas, mod = d["measured_pct_per_mil"], d["model_pct_per_mil"]
        mlo, mhi = d["meas_ci95"]
        clo, chi = d["model_ci95"]

        ax.axvline(0, color="black", lw=1.2, zorder=2)
        ax.axvspan(0, max(0.02, abs(meas) * 0.55), color="#B2182B", alpha=0.045, zorder=0)
        ax.text(
            max(0.004, abs(meas) * 0.02),
            1.42,
            "wrong sign\n(model does not go here)",
            fontsize=7.6,
            color="#B2182B",
            style="italic",
            va="center",
        )

        ax.errorbar(
            meas,
            1.0,
            xerr=[[meas - mlo], [mhi - meas]],
            fmt="*",
            ms=20,
            color=MEAS_C,
            capsize=6,
            capthick=2,
            lw=2.4,
            zorder=4,
            mec="white",
            mew=0.9,
        )
        ax.errorbar(
            mod,
            0.0,
            xerr=[[mod - clo], [chi - mod]],
            fmt="s",
            ms=12,
            color=MODEL_C,
            capsize=6,
            capthick=2,
            lw=2.4,
            zorder=4,
            mec="white",
            mew=0.9,
        )

        ax.text(
            meas,
            1.30,
            f"measured  {meas:+.3f} %/mil",
            ha="center",
            color=MEAS_C,
            fontweight="bold",
            fontsize=10,
        )
        ax.text(
            mod,
            -0.34,
            f"model  {mod:+.3f} %/mil",
            ha="center",
            color=MODEL_C,
            fontweight="bold",
            fontsize=10,
        )

        # The gap between the two CIs is the result -- draw it.
        gap_lo, gap_hi = min(chi, mhi), max(clo, mlo)
        if gap_lo < gap_hi:
            ax.annotate(
                "",
                xy=(gap_lo, 0.5),
                xytext=(gap_hi, 0.5),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.7),
            )
            ax.text(
                (gap_lo + gap_hi) / 2,
                0.60,
                "95 % CIs DO NOT OVERLAP",
                ha="center",
                fontsize=8.8,
                fontweight="bold",
                color="#333333",
            )

        ax.set_yticks([0, 1])
        ax.set_yticklabels(["model", "measured"], fontsize=10)
        ax.set_ylim(-0.72, 1.78)
        ax.set_xlabel(r"clearance slope  $d(\mathrm{PR})/d(\mathrm{clearance})$   [%/mil]")
        ax.set_title(
            f"{CHANNEL_LABEL[ch]}      model is {d['ratio']:.2f}× the measured slope",
            fontsize=10.5,
        )
        ax.grid(axis="x", alpha=0.25)

    # NO in-axes legend on purpose: the y-axis already names measured/model, the value
    # labels are colour-coded to match, and the CI bars are explained in the footer. A
    # legend box here has nowhere to sit that does not cover one of those labels.

    fig.text(
        0.5,
        0.105,
        "BOTH SIGNS ARE NEGATIVE — the blind-committed prediction held. The model is not "
        "wrong about the DIRECTION; it is too SHALLOW about the AMOUNT.",
        ha="center",
        fontsize=9.4,
        fontweight="bold",
        color="#333333",
    )
    fig.text(
        0.5,
        0.062,
        "Fit: OLS  TPR ~ a + b·clearance_mil + c·MDOTC  restricted to NC ≥ 97, so mass flow is "
        "CONTROLLED and ω cancels. Re-solved live via hecc_er13d.clearance_slopes_live() — the "
        "same entry point the paper's macros use. Bars are 95 % CIs on the clearance coefficient.",
        ha="center",
        fontsize=8.2,
        color=GREY,
    )
    fig.text(
        0.5,
        0.022,
        "LOCKED CAVEAT: clearance moves an INTERNAL loss AND a PARASITIC leakage together, and "
        "the archive has NO TORQUE CHANNEL — so this scores their SUM ONLY, and is evidence "
        "about NEITHER mechanism alone.",
        ha="center",
        fontsize=8.2,
        color="#B2182B",
        style="italic",
    )

    fig.tight_layout(rect=[0, 0.135, 1, 0.93])
    fig.savefig(
        OUT / "fig09_er13d_clearance.pdf", bbox_inches="tight", metadata={"CreationDate": None}
    )
    fig.savefig(OUT / "fig09_er13d_clearance.png", dpi=190, bbox_inches="tight")
    for ch in channels:
        d = res[ch]
        print(
            f"{ch}: measured {d['measured_pct_per_mil']:+.4f}  "
            f"model {d['model_pct_per_mil']:+.4f}  ratio {d['ratio']:.3f}"
        )
        print(f"      meas CI {d['meas_ci95']}   model CI {d['model_ci95']}")
    print(f"wrote {OUT / 'fig09_er13d_clearance.pdf'}")


if __name__ == "__main__":
    main()
