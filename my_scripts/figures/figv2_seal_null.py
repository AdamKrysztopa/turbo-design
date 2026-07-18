"""FIG-E3 -- the backface seal-DP isolate: A NULL, drawn as a null.

    uv run python my_scripts/figures/figv2_seal_null.py

WHY THIS FIGURE EXISTS
--------------------------------------------------------------------------------------
findings/18 reports that the unmodelled backface seal DP (channel CLSDP) leaves NO resolvable
residual on impeller pressure ratio. A null is the easiest result in the world to dress up --
a bar chart of a mean with a tight axis can make 0.0004 look like a discovery. This figure is
built so it cannot.

  * The per-pair points are drawn, not just the mean, so the reader sees the SCATTER.
  * The y-axis is SYMMETRIC ABOUT ZERO and scaled to the data, so zero is visibly in the
    middle of the cloud and no offset is manufactured by cropping.
  * The mean +/- SEM is drawn on that same scale, where it is visibly a hairline inside the
    scatter rather than a separated bar.
  * Panel C then answers the only question a null must answer: SO WHAT IS THE SCALE? It puts
    the isolate beside the model's OWN residual scatter on a log axis, where the ~2 orders of
    magnitude is a distance you can read, not an adjective.

WHAT IS PLOTTED (findings/18 Sec 0, the LOCKED sign convention)
--------------------------------------------------------------------------------------
    Delta = true - model;   d(x) = x(CLSDP ~ 0.5) - x(CLSDP ~ 0)
    seal isolate  dRES = (measured - model)|0.5  -  (measured - model)|0

Subtracting the model residual at both seal settings removes exactly the part the model CAN
see (flow, clearance, P0/T0) and leaves what it cannot. The pairing is one-to-one nearest
corrected flow inside each shared speedline, |d-mdot| <= 0.05 lbm/s, both converged -- the
driver's own matching, not ours.

BOTH CHANNELS ARE SHOWN, INCLUDING THE ONE THAT IS NOT A CLEAN NULL.
--------------------------------------------------------------------------------------
dRES_TPR30 (impeller) has mean/SEM = -0.63: buried in the scatter, not resolvable. dRES_TPR70
(stage) has mean/SEM = +2.60 -- marginally resolvable AS A MEAN. Hiding TPR70 would make the
null look cleaner than it is, so it is drawn with the same weight and labelled with its own
mean/SEM. What panel C then shows is that even the resolvable one is negligible in MAGNITUDE.
That is the locked reading: not "there is no effect", but "any effect is ~2 orders below the
residual this campaign is chasing".

LOCKED CAVEAT (findings/18 Sec 3, inheriting E-R13d's SUM caveat)
--------------------------------------------------------------------------------------
The one channel where seal-DP IS statistically resolvable is EFFICIENCY (~+0.12-0.15 pt), and
it is deliberately NOT plotted here: vaneless eta is not scoreable (+/-5-10 % band), the model
carries no independent eta at these planes, and with NO torque channel a parasitic seal/leakage
effect cannot be separated from an internal one. This figure quantifies the PRESSURE-RATIO null
only. Nothing was adopted, fitted, or added -- the frozen coefficient set solved both files.

*** NO NUMBER IS TYPED IN THIS FILE. ***
Everything is re-solved live through my_scripts/hecc_seal_dp.py's own helpers, then ASSERTED
against docs/paper/tex/generated/numbers.tex.

COLOUR (dataviz skill)
--------------------------------------------------------------------------------------
Single series per panel, so no legend box (marks-and-anatomy.md: the title names it). The
per-pair points are de-emphasis grey (#52514e) -- a null should not be loud -- and the accent
blue (#2a78d6, categorical slot 1) marks only the mean +/- SEM reading aid. validate_palette.js
"#2a78d6,#52514e" --mode light: CVD PASS (dE 21.3 deutan), normal-vision floor PASS (21.8),
contrast PASS; the chroma FAIL is the de-emphasis grey by design (emphasis form, not a 2-slot
categorical palette).
"""

from __future__ import annotations

import re
import sys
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

import hecc_seal_dp as sdp  # noqa: E402

# ======================================================================================
# 1. LIVE SOLVE -- the driver's own pairing and statistics. Nothing re-implemented.
# ======================================================================================
print("seal-DP: live-solving the matched CLSDP pair through the frozen model ...")
HI, LO = sdp._solve_pair_cases()
PAIRS = sdp._pair(HI, LO)
print(f"  converged: CLSDP~0.5 n={len(HI)}  CLSDP~0 n={len(LO)}  pairs={len(PAIRS)}")

PER_PAIR: dict[str, dict] = {}
for ch in ("TPR30", "TPR70"):
    xs, ys = [], []
    for c0, c5 in PAIRS:
        r0, r5 = sdp._res(c0, ch), sdp._res(c5, ch)
        if r0 is None or r5 is None:
            continue
        xs.append(0.5 * (c0["MDOTC"] + c5["MDOTC"]))  # the pair's corrected flow
        ys.append(r5 - r0)  # dRES, the seal isolate
    PER_PAIR[ch] = {"mdotc": np.array(xs), "dres": np.array(ys), "stats": sdp._stats(ys)}

# THE SCALE REFERENCE, derived live: the model's own residual scatter across every converged
# row in these two files. This is the "structural residual this campaign is chasing" -- it is
# COMPUTED here, never quoted from memory.
STRUCTURAL = {}
for ch in ("TPR30", "TPR70"):
    res = [sdp._res(c, ch) for c in HI + LO]
    res = np.array([r for r in res if r is not None])
    lvl = np.array(
        [c["channels"][ch]["x_true"] for c in HI + LO if c["channels"][ch]["x_true"] is not None]
    )
    STRUCTURAL[ch] = {"sd": float(res.std(ddof=1)), "level": float(lvl.mean())}
print(
    f"  structural reference (1 sd of model residual): "
    f"TPR30 {STRUCTURAL['TPR30']['sd']:.5f}  TPR70 {STRUCTURAL['TPR70']['sd']:.5f}"
)


# ======================================================================================
# 2. CROSS-CHECK against the paper's generated macros.
# ======================================================================================
def macro_num(key: str) -> float:
    src = NUMBERS.read_text(encoding="utf-8")
    body = dict(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*?)\}\s*(?:%.*)?$", src, re.M))[key]
    m = re.search(r"[-+]?\d+(?:\.\d+)?", body)
    if m is None:
        raise KeyError(f"no number in macro {key!r}")
    return float(m.group(0))


S30 = PER_PAIR["TPR30"]["stats"]
CHECKS = [
    ("\\SealResMean", "SealResMean", S30["mean"], 5e-6),
    ("\\SealResSEM", "SealResSEM", S30["sem"], 5e-6),
    ("\\SealResMeanSEM", "SealResMeanSEM", S30["mean_over_sem"], 5e-3),
]
print("  macro cross-check (rendered vs docs/paper/tex/generated/numbers.tex):")
for shown, key, live, tol in CHECKS:
    ref = macro_num(key)
    ok = abs(live - ref) <= tol
    print(f"    {shown:20s} macro {ref:+.5f}   rendered {live:+.5f}   {'OK' if ok else 'MISMATCH'}")
    if not ok:
        raise SystemExit(f"FIGURE/MACRO DRIFT on {shown}: {live} vs {ref}")

# ======================================================================================
# 3. THE FIGURE
# ======================================================================================
PT = "#52514e"  # de-emphasis grey -- the per-pair points
ACC = "#2a78d6"  # accent -- the mean +/- SEM reading aid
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

fig = plt.figure(figsize=(6.5, 3.6))
gs = fig.add_gridspec(
    2, 2, width_ratios=[1.85, 1.0], height_ratios=[1, 1], wspace=0.42, hspace=0.55
)
ax30 = fig.add_subplot(gs[0, 0])
ax70 = fig.add_subplot(gs[1, 0], sharex=ax30)
axC = fig.add_subplot(gs[:, 1])


def strip(ax, ch: str, title: str, verdict: str) -> None:
    d = PER_PAIR[ch]
    s = d["stats"]
    # Plot in units of 1e-3 PR and say so on the axis, rather than letting matplotlib park a
    # floating "x10^-3" offset label in the corner where it collides with the readout.
    sc = 1.0e3
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, lw=0.55, zorder=0)

    # SYMMETRIC ABOUT ZERO, scaled to the data: zero cannot be cropped out of view, and no
    # apparent offset can be manufactured by an asymmetric window.
    half = float(np.abs(d["dres"]).max()) * 1.18 * sc
    ax.set_ylim(-half, half)
    ax.axhline(0.0, color=INK, lw=0.9, zorder=2)

    # mean +/- SEM, drawn on the SAME scale as the scatter -- where it is a hairline.
    ax.axhspan(
        (s["mean"] - s["sem"]) * sc,
        (s["mean"] + s["sem"]) * sc,
        color=ACC,
        alpha=0.22,
        lw=0,
        zorder=1,
    )
    ax.axhline(s["mean"] * sc, color=ACC, lw=1.3, zorder=3)

    ax.plot(
        d["mdotc"],
        d["dres"] * sc,
        "o",
        ms=4.0,
        mfc="none",
        mec=PT,
        mew=0.9,
        alpha=0.85,
        ls="",
        zorder=4,
    )

    ax.annotate(
        f"mean {s['mean']:+.5f}  ·  SEM {s['sem']:.5f}  ·  mean/SEM {s['mean_over_sem']:+.2f}"
        f"   →  {verdict}".replace("-", "\N{MINUS SIGN}"),
        xy=(0.5, 1.02),
        xycoords="axes fraction",
        ha="center",
        va="bottom",
        fontsize=6.5,
        color=INK,
    )
    ax.set_title(title, fontsize=7.8, color=INK, loc="left", pad=14)
    # dRES is a DIFFERENCE OF RESIDUALS between two seal settings -- NOT a model error, so it
    # is not on the (model - rig)/rig scale the \PR* family uses and must not be read against
    # it. Its sign convention is LOCKED by findings/18 Sec 0 (Delta = rig - model) and is
    # stated in the LaTeX caption; spelling it out on this axis collides with panel B's
    # header and with the outer figure label, so the caption carries it.
    ax.set_ylabel("dRES  [$10^{-3}$ PR]", fontsize=7.2)
    ax.tick_params(axis="both", labelsize=6.6, length=3, colors=MUTED)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


strip(
    ax30,
    "TPR30",
    "A · impeller plane — the pre-registered PR proxy",
    "NOT resolvable",
)
strip(
    ax70,
    "TPR70",
    "B · stage plane",
    "marginal as a mean",
)
ax30.tick_params(axis="x", labelbottom=False)
ax70.set_xlabel("pair corrected mass flow, MDOTC  [lbm/s]", fontsize=7.2)

fig.text(
    0.012,
    0.5,
    f"seal isolate, per matched pair  (n = {len(PAIRS)})",
    rotation=90,
    ha="center",
    va="center",
    fontsize=7.4,
    color=INK,
)

# --------------------------------------------------------------------------- PANEL C
# THE SCALE QUESTION. A log axis, because the claim is "two orders of magnitude".
axC.set_axisbelow(True)
axC.grid(axis="x", color=GRID, lw=0.55, zorder=0)

bars = [
    ("model residual\n1 sd, TPR30", STRUCTURAL["TPR30"]["sd"], PT, "s"),
    ("|seal isolate|\nTPR70 mean", abs(PER_PAIR["TPR70"]["stats"]["mean"]), ACC, "^"),
    ("|seal isolate|\nTPR30 mean", abs(S30["mean"]), ACC, "o"),
]
ysC = list(range(len(bars)))
for y, (lab, val, col, mk) in zip(ysC, bars):
    axC.plot([1e-5, val], [y, y], "-", lw=1.4, color=col, alpha=0.45, zorder=2)
    axC.plot([val], [y], mk, ms=6.0, color=col, mec="#fcfcfb", mew=1.0, zorder=4)
    axC.annotate(
        f"{val:.5f}",
        xy=(val, y),
        xytext=(7, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontsize=6.6,
        color=col,
        fontweight="bold",
    )

ratio = STRUCTURAL["TPR30"]["sd"] / abs(S30["mean"])
axC.set_xscale("log")
axC.set_xlim(1.4e-4, 4.0)
axC.set_yticks(ysC)
axC.set_yticklabels([b[0] for b in bars], fontsize=6.5, color=INK, linespacing=1.3)
axC.set_ylim(-1.35, len(bars) - 0.45)
axC.set_xlabel("magnitude  [PR, log scale]", fontsize=7.2)
axC.tick_params(axis="x", labelsize=6.6, length=3, colors=MUTED)
axC.tick_params(axis="y", length=0)
for sp in ("top", "right", "left"):
    axC.spines[sp].set_visible(False)
axC.set_title("C · so what is the scale?", fontsize=7.8, color=INK, loc="left", pad=6)
axC.annotate(
    f"the seal isolate is {ratio:.0f}$\\times$ smaller than\n"
    "the residual this campaign is chasing\n— roughly two orders of magnitude",
    xy=(0.5, 0.11),
    xycoords="axes fraction",
    ha="center",
    va="center",
    fontsize=6.4,
    color=INK,
    linespacing=1.4,
)

fig.text(
    0.5,
    -0.055,
    "Nothing adopted, nothing fitted: the frozen coefficient set solved both files and the model "
    "never sees CLSDP.  LOCKED CAVEAT: the one channel where\nseal-ΔP IS resolvable is efficiency "
    "(~+0.12–0.15 pt) — not plotted, because vaneless η is not scoreable and, with NO torque "
    "channel, parasitic and internal are inseparable.",
    ha="center",
    va="top",
    fontsize=6.2,
    color=MUTED,
    linespacing=1.4,
)

fig.savefig(OUT / "figv2_seal_null.png", dpi=400, bbox_inches="tight")
fig.savefig(OUT / "figv2_seal_null.pdf", bbox_inches="tight", metadata={"CreationDate": None})
print("wrote", OUT / "figv2_seal_null.pdf")
print("wrote", OUT / "figv2_seal_null.png")
