"""FIG-E2 -- E-R13d: the clearance sensitivity is TOO SHALLOW (verdict D3).

    uv run python my_scripts/figures/figv2_er13d_clearance.py

WHY THIS FIGURE EXISTS
--------------------------------------------------------------------------------------
E-R13d is a two-part verdict and a table flattens it into one row. The figure keeps the
two parts apart, because they point in opposite directions:

  SIGN -- vindicated blind. Both slopes are NEGATIVE: opening the gap lowers PR in the rig
          and in the model, exactly as pre-registered before any number was computed.
  MAGNITUDE -- falsified. The model slope is ~0.54x the measured slope, and the two 95 %
          confidence intervals DO NOT OVERLAP (~3.6 measured-SE apart). D3: too shallow.

Panel A shows the sweep itself with both fits, so the reader sees that the measured line is
visibly steeper -- not a claim, a picture. Panel B puts the two slopes side by side with their
95 % CIs, where the non-overlap IS the finding.

WHY THE SCATTER IS MASS-FLOW-ADJUSTED (and why that is not extra fitting)
--------------------------------------------------------------------------------------
The published slope is the clearance coefficient b of the SAME 2-predictor OLS the driver
already runs (findings/17 Sec 1):

    TPR ~ a + b*clearance_mil + c*MDOTC

A raw TPR-vs-clearance scatter is confounded by corrected mass flow -- 08 Sec 2.1 records that
the raw regression FLIPS SIGN. So the points are drawn as the standard partial-residual
(added-variable) view of that same fit: each point's mass-flow term is removed at the band-mean
flow, which makes the plotted line's slope EQUAL the published b. No new fit, no new
coefficient, no tuning: it is the driver's own regression, drawn.

Both series are expressed as % deviation from their OWN band mean, which is the normalisation
`_fit_with_se` already uses to report %/mil -- so the visible gradient of each line is literally
the number in the paper's macro.

LOCKED CAVEAT (findings/17, reproduced in the caption AND on the figure)
--------------------------------------------------------------------------------------
Clearance moves BOTH an internal loss (Jansen clearance) AND leakage (a parasitic, work-adding
term). There is NO torque channel, so this sweep CANNOT separate them: it scores the SUM only.
D3 says "the clearance+leakage SUM is too weak in the model" -- NEVER that either mechanism
alone is wrong. The figure states this on its face so a cropped screenshot cannot lose it.

*** NO NUMBER IS TYPED IN THIS FILE. ***
Everything is re-solved live through my_scripts/hecc_er13d.py's own helpers (the same
`_band_rows` / `_fit_with_se` that produce the published slopes), then ASSERTED against
docs/paper/tex/generated/numbers.tex.

COLOUR (dataviz skill, emphasis form)
--------------------------------------------------------------------------------------
MEASURED is the de-emphasis grey reference (#52514e); MODEL is the accent blue (#2a78d6,
categorical slot 1). validate_palette.js "#2a78d6,#52514e" --mode light: CVD separation PASS
(dE 21.3 deutan), normal-vision floor PASS (21.8), contrast PASS; the chroma FAIL is the
de-emphasis grey by design (emphasis form = one hue + gray, not a 2-slot categorical palette).
Marker SHAPE (open circle vs filled triangle) and LINE STYLE (solid vs dashed) carry the
distinction independently of colour, so the figure survives greyscale print.
"""

from __future__ import annotations

import re
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "my_scripts"))

NUMBERS = REPO / "docs" / "paper" / "tex" / "generated" / "numbers.tex"
OUT = REPO / "docs" / "paper" / "v2" / "tex" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

import hecc_campaign as hc  # noqa: E402
import hecc_er13d as e13  # noqa: E402
import scorecard_data as sd  # noqa: E402
from hecc_cases import read_map_rows  # noqa: E402

# ======================================================================================
# 1. LIVE SOLVE -- the same pipeline as e13.clearance_slopes_live(), so the fits below
#    are the fits the paper's macros carry. Nothing here is re-derived.
# ======================================================================================
print("E-R13d: live-solving the tduct_td00_sweep rows through the frozen model ...")
decoder = sd.load_decoder(sd.DECODER_PATH)
archive_index = sd.load_archive_index(sd.ARCHIVE_DEFAULT, decoder)
rows = read_map_rows(sd.ARCHIVE_DEFAULT, decoder)
sweep = [r for r in rows if decoder.config_of(r["source_file"]).key == "tduct_td00_sweep"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")  # correlation-range warnings; upstream property
    records = [hc.solve_case(r) for r in sweep]
cases = sd.build_cases(records, archive_index, decoder)

# THE STEADY/BAND SELECTION IS THE DRIVER'S, NOT OURS: NC >= 97 near-design band, measured
# side = all band rows, model side = converged rows only.
BAND = e13._band_rows(cases)
CONV = [c for c in BAND if c["status"] == "converged"]
print(f"  band rows {len(BAND)}   converged {len(CONV)}")

FITS = {
    ch: {
        "measured": e13._fit_with_se(BAND, ch, "x_true"),
        "model": e13._fit_with_se(CONV, ch, "x_model"),
    }
    for ch in ("TPR30", "TPR70")
}


# ======================================================================================
# 2. The partial-residual view of the SAME regression (no new fit).
# ======================================================================================
def partial_residual(rows_: list[dict], channel: str, x_key: str) -> dict:
    """Re-run the driver's own OLS to recover ALL THREE coefficients, then remove the
    mass-flow term at the band-mean flow. The clearance coefficient is ASSERTED equal to
    the driver's published one, so this can never silently drift into a different fit."""
    usable = [
        r
        for r in rows_
        if r["clearance_mean_mil"] is not None
        and r["MDOTC"] is not None
        and r["channels"][channel][x_key] is not None
    ]
    clr = np.array([r["clearance_mean_mil"] for r in usable])
    mdc = np.array([r["MDOTC"] for r in usable])
    y = np.array([r["channels"][channel][x_key] for r in usable])
    X = np.column_stack([np.ones(len(y)), clr, mdc])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    mean_y, mean_m = float(y.mean()), float(mdc.mean())
    y_adj = y - beta[2] * (mdc - mean_m)  # <- the added-variable adjustment
    return {
        "clr": clr,
        "pct": 100.0 * (y_adj - mean_y) / mean_y,  # % deviation from this series' band mean
        "beta": beta,
        "mean_y": mean_y,
        "mean_m": mean_m,
        "pct_per_mil": 100.0 * float(beta[1]) / mean_y,
    }


PR_MEAS = partial_residual(BAND, "TPR30", "x_true")
PR_MOD = partial_residual(CONV, "TPR30", "x_model")

for label, pr, fit in (
    ("measured", PR_MEAS, FITS["TPR30"]["measured"]),
    ("model", PR_MOD, FITS["TPR30"]["model"]),
):
    if abs(pr["pct_per_mil"] - fit["pct_per_mil"]) > 1e-9:
        raise SystemExit(
            f"partial-residual fit drifted from the driver's on {label}: "
            f"{pr['pct_per_mil']} vs {fit['pct_per_mil']}"
        )


# ======================================================================================
# 3. CROSS-CHECK against the paper's generated macros.
# ======================================================================================
def macro_num(key: str) -> float:
    src = NUMBERS.read_text(encoding="utf-8")
    body = dict(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*?)\}\s*(?:%.*)?$", src, re.M))[key]
    m = re.search(r"[-+]?\d+(?:\.\d+)?", body)
    if m is None:
        raise KeyError(f"no number in macro {key!r}")
    return float(m.group(0))


RATIO30 = FITS["TPR30"]["model"]["pct_per_mil"] / FITS["TPR30"]["measured"]["pct_per_mil"]
CHECKS = [
    ("\\ERdMeasSlope", "ERdMeasSlope", FITS["TPR30"]["measured"]["pct_per_mil"], 5e-4),
    ("\\ERdModelSlope", "ERdModelSlope", FITS["TPR30"]["model"]["pct_per_mil"], 5e-4),
    ("\\ERdSlopeRatio", "ERdSlopeRatio", RATIO30, 5e-3),
]
print("  macro cross-check (rendered vs docs/paper/tex/generated/numbers.tex):")
for shown, key, live, tol in CHECKS:
    ref = macro_num(key)
    ok = abs(live - ref) <= tol
    print(f"    {shown:18s} macro {ref:+.4f}   rendered {live:+.4f}   {'OK' if ok else 'MISMATCH'}")
    if not ok:
        raise SystemExit(f"FIGURE/MACRO DRIFT on {shown}: {live} vs {ref}")

# ======================================================================================
# 4. THE FIGURE
# ======================================================================================
MEAS = "#52514e"
MODEL = "#2a78d6"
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

fig, (axA, axB) = plt.subplots(
    1, 2, figsize=(6.5, 3.35), gridspec_kw={"width_ratios": [1.55, 1.0], "wspace": 0.34}
)

# --------------------------------------------------------------------------- PANEL A
axA.set_axisbelow(True)
axA.grid(color=GRID, lw=0.55, zorder=0)
axA.axhline(0.0, color="#c3c2b7", lw=0.8, zorder=1)

xs = np.linspace(11.0, 31.0, 2)
for pr, fit, col, mk, ls, fill, lab in (
    (PR_MEAS, FITS["TPR30"]["measured"], MEAS, "o", "-", "none", "rig (measured)"),
    (PR_MOD, FITS["TPR30"]["model"], MODEL, "^", "--", MODEL, "model"),
):
    axA.plot(
        pr["clr"],
        pr["pct"],
        mk,
        ms=4.2,
        mfc=fill,
        mec=col,
        mew=0.9,
        alpha=0.80,
        ls="",
        zorder=3,
        # The slope rides in the LEGEND, not on the line: the two lines converge at the
        # band-mean clearance, so any on-line label collides with the other series or with
        # the point cloud. The legend is the collision-free channel (marks-and-anatomy.md).
        label=f"{lab}   {fit['pct_per_mil']:+.3f} %/mil".replace("-", "\N{MINUS SIGN}"),
    )
    # the fitted line IS the published slope, evaluated at the band-mean flow
    line = (
        100.0
        * (pr["beta"][0] + pr["beta"][1] * xs + pr["beta"][2] * pr["mean_m"] - pr["mean_y"])
        / pr["mean_y"]
    )
    axA.plot(xs, line, ls, lw=1.8, color=col, zorder=4, solid_capstyle="round")
    # Label each line in an EMPTY clearance column (the levels are 12/18/24/30 mil, so
    # x = 15 and x = 27 carry no points) and on opposite sides, so the two labels can
    # never collide with each other or with the data.

axA.set_xlabel("impeller exit running clearance  [mil]", fontsize=7.6)
axA.set_ylabel(
    "TPR30, mass-flow-adjusted\n[% deviation from band mean]", fontsize=7.6, linespacing=1.4
)
axA.set_xlim(10.6, 31.4)
axA.tick_params(axis="both", labelsize=7.0, length=3, colors=MUTED)
for s in ("top", "right"):
    axA.spines[s].set_visible(False)
axA.set_title(
    f"A · the sweep, mass-flow-controlled  (n = {FITS['TPR30']['measured']['n']})",
    fontsize=8.0,
    color=INK,
    loc="left",
    pad=6,
)
axA.legend(
    loc="upper right",
    frameon=False,
    fontsize=7.0,
    handlelength=1.6,
    labelcolor=INK,
    borderpad=0.2,
)

# --------------------------------------------------------------------------- PANEL B
# The slopes with their 95 % CIs. THE NON-OVERLAP IS THE FINDING.
axB.set_axisbelow(True)
axB.grid(axis="x", color=GRID, lw=0.55, zorder=0)
axB.axvline(0.0, color="#c3c2b7", lw=0.8, zorder=1)

entries = []
for ch in ("TPR30", "TPR70"):
    for side, col, mk, fill in (
        ("measured", MEAS, "o", MEAS),
        ("model", MODEL, "^", MODEL),
    ):
        f = FITS[ch][side]
        entries.append((f"{ch}\n{side}", f, col, mk, fill, ch, side))

ys = list(range(len(entries)))[::-1]
for y, (lab, f, col, mk, fill, ch, side) in zip(ys, entries):
    ci = f["ci95_pct_per_mil"]
    axB.plot(ci, [y, y], "-", lw=1.6, color=col, alpha=0.55, solid_capstyle="butt", zorder=3)
    axB.plot([ci[0], ci[1]], [y, y], "|", ms=6, mew=1.3, color=col, alpha=0.75, zorder=4, ls="")
    axB.plot([f["pct_per_mil"]], [y], mk, ms=6.2, color=fill, mec="#fcfcfb", mew=1.0, zorder=5)
    axB.annotate(
        f"{f['pct_per_mil']:+.3f}".replace("-", "\N{MINUS SIGN}"),
        xy=(f["pct_per_mil"], y),
        xytext=(0, 7),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=6.8,
        color=col,
        fontweight="bold",
    )

axB.set_yticks(ys)
axB.set_yticklabels([e[0] for e in entries], fontsize=6.8, color=INK, linespacing=1.25)
axB.set_ylim(-2.35, len(entries) - 0.30)
axB.set_xlim(-0.245, 0.012)
axB.set_xlabel("d(PR)/d(clearance)  [%/mil], 95 % CI", fontsize=7.6)
axB.tick_params(axis="x", labelsize=7.0, length=3, colors=MUTED)
axB.tick_params(axis="y", length=0)
for s in ("top", "right", "left"):
    axB.spines[s].set_visible(False)
axB.set_title("B · non-overlapping CIs — verdict D3", fontsize=8.0, color=INK, loc="left", pad=6)

# The gap between the two TPR30 intervals, drawn. This is what "D3" means.
gap_lo = FITS["TPR30"]["measured"]["ci95_pct_per_mil"][1]
gap_hi = FITS["TPR30"]["model"]["ci95_pct_per_mil"][0]
axB.annotate(
    "",
    xy=(gap_lo, 2.5),
    xytext=(gap_hi, 2.5),
    arrowprops={"arrowstyle": "<->", "lw": 0.9, "color": INK, "shrinkA": 0, "shrinkB": 0},
)
axB.annotate(
    "gap",
    xy=(0.5 * (gap_lo + gap_hi), 2.5),
    xytext=(0, 3),
    textcoords="offset points",
    ha="center",
    va="bottom",
    fontsize=6.2,
    color=INK,
)
# The callout lives BELOW the rows, where nothing can collide with it.
axB.text(
    0.52,
    0.16,
    f"the two TPR30 CIs DO NOT OVERLAP\nmodel is {RATIO30:.2f}$\\times$ the measured slope\n"
    "— TOO SHALLOW (under-penalises clearance)",
    transform=axB.transAxes,
    ha="center",
    va="center",
    fontsize=6.6,
    color=INK,
    fontweight="bold",
    linespacing=1.4,
)

# The locked caveat, on the face of the figure -- a cropped screenshot must not lose it.
fig.text(
    0.5,
    -0.085,
    "SIGN vindicated blind (both slopes < 0); MAGNITUDE falsified.  "
    "LOCKED CAVEAT: clearance moves an internal loss (Jansen) AND parasitic leakage;\n"
    "with NO torque channel this sweep scores their SUM and attributes to NEITHER alone.",
    ha="center",
    va="top",
    fontsize=6.3,
    color=MUTED,
    linespacing=1.4,
)

fig.savefig(OUT / "figv2_er13d_clearance.png", dpi=400, bbox_inches="tight")
fig.savefig(OUT / "figv2_er13d_clearance.pdf", bbox_inches="tight", metadata={"CreationDate": None})
print("wrote", OUT / "figv2_er13d_clearance.pdf")
print("wrote", OUT / "figv2_er13d_clearance.png")
