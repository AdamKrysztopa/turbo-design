"""C3 — the sign split, with the measurement bands drawn to scale.

    uv run python my_scripts/figures/fig_c3_sign_split.py

WHY THIS FIGURE EXISTS.

The whole limitations argument rests on ONE fact: the three signed pressure-ratio errors DO NOT
SHARE A SIGN. No rescaling of any coefficient absorbs a set of errors that straddles zero, and no
ADDED internal loss -- which is non-negative and can only push predicted pressure DOWN -- lifts the
low machine back up. Written out as three numbers in a table, that fact is easy to read past.
Drawn against the measurement bands, it is not.

And the figure is also where the honest caveat lives. NEITHER Eckardt's +/-1.5 % NOR HECC's +/-0.16 %
carries a coverage factor ON THE PROPAGATED PRESSURE RATIO -- Braunscheidel's '2-sigma, 95 %' is
attached to his INSTRUMENTS, never to the Table 5 PR. So the doubled band is hatched on BOTH. Drawing
it on Eckardt alone would put the caveat only on the machine whose sign we need, which is the sin
this document accuses the field of. What separates them is MAGNITUDE: read as 1-sigma, HECC's miss
survives and Eckardt's does not. That is the single largest threat to the load-bearing claim, and it
is drawn, not buried in a footnote.

*** NO NUMBER IS TYPED IN THIS FILE. ***
Every value is parsed out of docs/paper/tex/generated/numbers.tex -- the same macros the LaTeX
sets. If the model moves, this figure moves with it. A figure that hard-codes its own numbers is a
figure that goes on asserting last month's result (which is exactly what fig01 did until it was
caught).
"""

from __future__ import annotations

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
NUMBERS = REPO / "docs" / "paper" / "tex" / "generated" / "numbers.tex"
OUT = REPO / "docs" / "paper" / "tex" / "companions" / "figures"
OUT.mkdir(parents=True, exist_ok=True)


# ======================================================================================
# THE NUMBERS -- PARSED FROM THE GENERATED MACRO FILE, NEVER TYPED.
# ======================================================================================
def macros() -> dict[str, str]:
    src = NUMBERS.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    for name, body in re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}", src):
        out[name] = body
    return out


M = macros()


def pct(key: str) -> float:
    """A percentage macro (e.g. '+5.50\\%' or '1.5\\%  % comment') -> float."""
    raw = M[key]
    m = re.search(r"[-+]?\d+(?:\.\d+)?", raw)
    if m is None:
        raise KeyError(f"no number in macro {key!r}: {raw!r}")
    return float(m.group(0))


ECK, HECC, CC3 = pct("PREck"), pct("PRHecc"), pct("PRCthree")
BAND_ECK, BAND_HECC, BAND_CC3 = pct("EckBand"), pct("PRBandHecc"), pct("CthreeBand")

INK = "#1a1a1a"
GREY = "#8a8a8a"
FAINT = "#d9d9d9"
NEG = "#2166AC"  # the low machine
POS = "#B2182B"  # the high machines
CAVEAT = "#8C6D1F"

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.linewidth": 0.6})

# MARKER SHAPE IS REDUNDANT WITH COLOUR, DELIBERATELY.
# Printed in greyscale the three dots collapse to the same grey and the sign split -- the whole
# point of the figure -- becomes unreadable. Shape carries it independently of colour.
rows = [
    (
        "Eckardt Rotor O",
        "impeller-only, $r/r_2 = 1.017$\nMEASURED (TM-75232 Tab. 6.1)",
        ECK,
        BAND_ECK,
        NEG,
        "v",  # the ONE low machine: a marker that points DOWN
    ),
    ("NASA HECC", "STAGE\nMEASURED (Braunscheidel 2014)", HECC, BAND_HECC, POS, "^"),
    (
        "NASA CC3",
        "impeller-only, $r/r_2 = 1.18$\nDIGITIZED (Kulkarni Fig. 8)",
        CC3,
        BAND_CC3,
        POS,
        "s",
    ),
]


def signed(value: float) -> str:
    """'+2.05 %' / '-2.73 %' -- with a UNICODE MINUS, matching the axis tick labels.

    matplotlib's default formatter renders negative ticks with U+2212. An ASCII hyphen typed into
    a value label sits next to it and reads as a different glyph, because it IS one.
    """
    return f"{value:+.2f} %".replace("-", "\N{MINUS SIGN}")


fig, ax = plt.subplots(figsize=(7.2, 2.9))
ys = [2, 1, 0]

# NEITHER Eckardt's NOR HECC's band carries a stated coverage factor on the PROPAGATED pressure
# ratio -- Braunscheidel's '2-sigma, 95 %' sentence is attached to the INSTRUMENTS, never to the
# Table 5 PR. So the doubled band is drawn on BOTH, or the figure is special pleading: it would
# show the caveat only on the machine whose sign we need. What separates them is MAGNITUDE, and
# the figure must let the reader see that: doubled, HECC's miss survives and Eckardt's does not.
for y, err, band in ((ys[0], ECK, BAND_ECK), (ys[1], HECC, BAND_HECC)):
    ax.barh(
        y,
        2 * 2 * band,
        left=err - 2 * band,
        height=0.30,
        color="none",
        edgecolor=CAVEAT,
        hatch="////",
        lw=0.7,
        zorder=2,
    )

for y, (_, _, err, band, col, marker) in zip(ys, rows):
    ax.barh(y, 2 * band, left=err - band, height=0.30, color=col, alpha=0.22, lw=0, zorder=3)
    ax.plot(
        [err],
        [y],
        marker,
        ms=7.0,
        color=col,
        markeredgecolor=INK,
        markeredgewidth=0.5,
        zorder=5,
    )
    ax.annotate(
        signed(err),
        xy=(err, y),
        xytext=(0, 9),
        textcoords="offset points",
        ha="center",
        fontsize=8.5,
        color=col,
        fontweight="bold",
        zorder=6,
    )

ax.axvline(0.0, color=INK, lw=0.9, zorder=4)

ax.annotate(
    "MODEL LOW\n(needs LESS loss)",
    xy=(-3.6, 2.50),
    ha="center",
    fontsize=7.4,
    color=NEG,
    fontweight="bold",
    linespacing=1.3,
)
ax.annotate(
    "MODEL HIGH\n(needs MORE loss)",
    xy=(11.0, 2.50),
    ha="center",
    fontsize=7.4,
    color=POS,
    fontweight="bold",
    linespacing=1.3,
)

ax.set_yticks(ys)
ax.set_yticklabels([n for n, _, _, _, _, _ in rows], fontsize=9.5)
for y, (name, sub, _, _, _, _) in zip(ys, rows):
    ax.text(
        -0.012,
        y - 0.22,
        sub,
        transform=ax.get_yaxis_transform(),
        ha="right",
        va="top",
        fontsize=6.2,
        color=GREY,
        linespacing=1.25,
    )

ax.set_xlim(-6.5, 23.0)
ax.set_ylim(-0.55, 3.05)
ax.set_xlabel(
    "signed error in total-to-total pressure ratio, (model $-$ measured) / measured  [%]",
    fontsize=8.5,
)
ax.tick_params(axis="x", labelsize=8, length=3)
ax.tick_params(axis="y", length=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)

ax.legend(
    handles=[
        Patch(facecolor=GREY, alpha=0.22, label="stated / assigned measurement band"),
        Patch(
            facecolor="none",
            edgecolor=CAVEAT,
            hatch="////",
            label=r"band DOUBLED. NEITHER source states a coverage factor on its PR."
            "\n"
            r"Read as 1$\sigma$: HECC's miss survives, Eckardt's does NOT.",
        ),
    ],
    loc="upper center",
    bbox_to_anchor=(0.52, -0.30),
    ncol=2,
    frameon=False,
    fontsize=6.6,
    handlelength=1.7,
    handleheight=1.3,
    columnspacing=1.8,
)

fig.savefig(OUT / "fig_c3_sign_split.png", dpi=300, bbox_inches="tight")
fig.savefig(OUT / "fig_c3_sign_split.pdf", bbox_inches="tight", metadata={"CreationDate": None})
print("wrote", OUT / "fig_c3_sign_split.png")
print(
    f"  Eckardt {ECK:+.2f} +/-{BAND_ECK}   HECC {HECC:+.2f} +/-{BAND_HECC}   CC3 {CC3:+.2f} +/-{BAND_CC3}"
)
