"""C2 — Krain/SRV2 meridional contour: OUR RECONSTRUCTION, and it says so on its face.

    uv run python my_scripts/figures/fig_c2_srv2_meridional.py

THE HONEST REGISTER, DRAWN.
---------------------------
There is NO rig figure for SRV2 in any source this repo holds. GT2011-46505 (Zangeneh, Amarel,
Daneshkhah & Krain, 2011) is a CFD / inverse-design paper: it publishes Table 1, a scalar
geometry table, and nothing that could be called a rig cross-section. The papers that DO carry
the rig and the L2F campaign -- Krain & Hofmann (1998), Eisenlohr et al. (2002) -- are paywalled
and are NOT HELD. So this figure does not pretend to be a rig drawing. It is the impeller
meridional contour RECONSTRUCTED from the published scalars, and the drawing is built so that
the reader cannot mistake it for anything else:

  * every dimension carrying a NUMBER is published (GT2011-46505 Table 1);
  * the AXIAL LENGTH IS NOT PUBLISHED IN ANY SOURCE WE HOLD -- so it is not dimensioned. It is
    swept: the grey band is the family of contours over Lz/r2 = 0.45 ... 0.75, and the solid
    line is the mid-family member. The band IS the missing datum, drawn.

Nothing here is digitised from a plot and nothing is traced. No pixels are reproduced.

PUBLISHED (GT2011-46505 Table 1, "Rotor Design Parameters"; verified against the PDF text and
transcribed into data/srv2/geometry.yaml, which is what this script READS -- no number is
retyped here):
    r1h = 30 mm, r1s = 78 mm, r2 = 112 mm, b2 = 8.7 mm
    beta_1,tip = 26.5 deg, beta_2b = 52 deg (backsweep), z = 13 + 13 splitters
    tip clearance 0.5 mm (inlet) -> 0.3 mm (exit); vaneless diffuser inclined 13 deg from radial
    u2 = 586 m/s, n = 50 000 rpm, mdot = 2.55 kg/s, PR_tt = 6.2

NOT PUBLISHED, AND THEREFORE NOT DRAWN AS A NUMBER:
    axial length Lz            -- swept, see above.
    hub / shroud coordinates   -- the superellipse exponent (shape = 2) is a second free knob.
    inlet stagnation state, absolute efficiency, tabulated speedlines, the rig itself.

WHY SRV2 IS HERE AT ALL. It is a REJECTED validation case (docs/paper/tex/sections/
01-literature-and-experiments.tex): transonic inducer with no validated shock path in our loss
set, no held inlet stagnation state, no published error bar. This figure exists to show the
reader the machine we walked away from, and to show exactly how much of it we would have had to
invent to run it.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
OUT = REPO / "docs" / "paper" / "tex" / "companions" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

warnings.simplefilter("ignore")

from turbodesign.centrifugal.flowpath_builder import build_flowpath  # noqa: E402  -- the SAME builder the drivers use

# ---------------------------------------------------------------- visual language.
# SHARED, VERBATIM, with fig_c2_eckardt_rig.py.
WALL = "#111111"
GREY = "#5a5a5a"
FAINT = "#a0a0a0"
ACCENT = "#c0392b"
PASSAGE = "#e8e8e8"

FS_TITLE = 9.5
FS_DIM = 8.0
FS_MARK = 7.0
LW_WALL = 1.5
LW_DIM = 0.8

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.linewidth": 0.6})

# ---------------------------------------------------------------- the PUBLISHED scalars, READ
# Read out of data/srv2/geometry.yaml -- the file that carries the GT2011-46505 Table 1 citation
# on every line. NOT retyped here: if the data file changes, this figure changes with it. (PyYAML
# is not a dependency of this repo and the impeller block is flat `key: value  # comment`, so a
# four-line reader is honest and adds nothing to install.)
_SRV2 = (REPO / "data" / "srv2" / "geometry.yaml").read_text().splitlines()


def _scalar(key: str) -> float:
    for line in _SRV2:
        stripped = line.strip()
        if stripped.startswith(f"{key}:"):
            return float(stripped.split(":", 1)[1].split("#")[0].strip())
    raise KeyError(f"{key} not found in data/srv2/geometry.yaml")


R1H = _scalar("r_le_hub_m")  # 30 mm
R1S = _scalar("r_le_shroud_m")  # 78 mm
R2 = _scalar("r_te_m")  # 112 mm
B2 = _scalar("b2_m")  # 8.7 mm
BETA1S = _scalar("inducer_tip_blade_angle_deg")  # 26.5 deg
BETA2B = _scalar("backsweep_deg")  # 52 deg
Z_FULL, Z_SPLIT = int(_scalar("n_blades")), int(_scalar("n_splitters"))

# ---------------------------------------------------------------- the UNPUBLISHED one, SWEPT
# GT2011-46505 Table 1 gives no axial length, and no source we hold gives one. It is therefore
# not a dimension on this drawing -- it is a FAMILY. (Sweeping it is the only honest way to draw
# a contour at all: a single line would be a claim we cannot source.)
LZ_OVER_R2 = (0.45, 0.60, 0.75)
INLET_DUCT = 0.012


def contour(lz_over_r2: float):
    hub, shroud = build_flowpath(
        r1h=R1H,
        r1s=R1S,
        r2=R2,
        b2=B2,
        Lz=lz_over_r2 * R2,
        r_exit=R2,  # impeller only: the SRV2 diffuser geometry is not in any held source
        inlet_duct_len=INLET_DUCT,
        shape=2.0,
        n_points=300,
        lz_refers_to="hub",
    )
    return hub, shroud


LO, MID, HI = (contour(f) for f in LZ_OVER_R2)

fig, ax = plt.subplots(figsize=(3.6, 3.5))
fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.02)

hub, shr = MID
x_le = float(hub[0, 0]) + INLET_DUCT
xh_te = float(hub[-1, 0])
xs_te = float(shr[-1, 0])

# ---- the Lz FAMILY: the extreme members, thin and dashed. No fill -- a filled band between
#      two walls of the SAME contour reads as a passage, and it is not one.
for c in (LO[0], LO[1], HI[0], HI[1]):
    ax.plot(c[:, 0], c[:, 1], color=ACCENT, lw=0.8, ls=(0, (3, 2)), alpha=0.75, zorder=2)

# ---- the mid-family passage: the one contour drawn as a solid machine ------------------
ax.fill(
    np.r_[hub[:, 0], shr[::-1, 0]],
    np.r_[hub[:, 1], shr[::-1, 1]],
    color=PASSAGE,
    lw=0,
    zorder=0,
)
ax.plot(hub[:, 0], hub[:, 1], color=WALL, lw=LW_WALL, solid_capstyle="round", zorder=4)
ax.plot(shr[:, 0], shr[:, 1], color=WALL, lw=LW_WALL, solid_capstyle="round", zorder=4)

ax.axhline(0.0, color=FAINT, lw=0.7, ls=(0, (7, 2, 1, 2)), zorder=1)
ax.plot([x_le, x_le], [R1H, R1S], color=GREY, lw=1.0, ls=(0, (4, 2)), zorder=5)  # inducer LE


# ---- the PUBLISHED dimensions ----------------------------------------------------------
def dim_v(x, r0, r1, label, color=WALL, at=0.5):
    ax.annotate(
        "",
        xy=(x, r1),
        xytext=(x, r0),
        arrowprops=dict(arrowstyle="<|-|>", color=color, lw=LW_DIM, mutation_scale=7),
    )
    ax.text(
        x,
        r0 + at * (r1 - r0),
        label,
        fontsize=FS_DIM,
        color=color,
        ha="center",
        va="center",
        rotation=90,
        bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none", alpha=0.95),
    )


dim_v(x_le - 0.024, 0.0, R1H, f"$r_{{1h}}$ = {R1H * 1e3:.0f}")
dim_v(x_le - 0.011, 0.0, R1S, f"$r_{{1s}}$ = {R1S * 1e3:.0f}", at=0.72)
dim_v(0.104, 0.0, R2, f"$r_2$ = {R2 * 1e3:.0f} mm")

# b2 ALONG X -- PHYSICS-RULES rule 4
ax.annotate(
    "",
    xy=(xh_te, R2),
    xytext=(xs_te, R2),
    arrowprops=dict(arrowstyle="<|-|>", color=WALL, lw=1.1, mutation_scale=7),
)
ax.annotate(
    f"$b_2$ = {B2 * 1e3:.1f} mm\n(along $x$)",
    xy=(0.5 * (xs_te + xh_te), R2),
    xycoords="data",
    xytext=(-0.038, 0.128),
    textcoords="data",
    fontsize=FS_DIM,
    color=WALL,
    ha="left",
    va="center",
    linespacing=1.4,
    arrowprops=dict(arrowstyle="-", color=WALL, lw=0.8, shrinkA=2, shrinkB=4),
)

# ---- THE MISSING DATUM ---------------------------------------------------------------
# The TE plane can sit anywhere across this span. Label the extremes WHERE THEY DIFFER -- at
# their own trailing edges -- rather than floating a dimension line through empty passage.
x_lo_te, x_hi_te = float(LO[0][-1, 0]), float(HI[0][-1, 0])
for x_te, tag in ((x_lo_te, "0.45"), (x_hi_te, "0.75")):
    ax.text(
        x_te,
        0.121,
        tag,
        fontsize=FS_MARK,
        color=ACCENT,
        fontweight="bold",
        ha="center",
        va="bottom",
    )
    ax.plot([x_te, x_te], [R2 + 0.002, 0.119], color=ACCENT, lw=0.7, ls=(0, (2, 2)), zorder=3)
ax.text(
    0.048,
    -0.017,
    "$L_z$ NOT PUBLISHED — dashed contours are\nthe family it sweeps, $L_z/r_2$ = 0.45 … 0.75",
    fontsize=FS_MARK,
    color=ACCENT,
    fontweight="bold",
    ha="center",
    va="center",
    linespacing=1.5,
)

ax.text(
    0.112,
    0.070,
    f"$z$ = {Z_FULL} + {Z_SPLIT}\n$\\beta_{{1,tip}}$ = {BETA1S:.1f}°\n$\\beta_{{2b}}$ = {BETA2B:.0f}°",
    fontsize=FS_MARK,
    color=GREY,
    ha="left",
    va="center",
    linespacing=1.6,
)

ax.set_xlim(-0.040, 0.148)
ax.set_ylim(-0.030, 0.137)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(
    "Krain / SRV2 — OUR reconstruction\n(no rig figure exists in any source we hold)",
    fontsize=FS_TITLE,
    fontweight="bold",
    loc="left",
    pad=12,
    linespacing=1.4,
)

fig.savefig(OUT / "rig_srv2_meridional.png", dpi=300, bbox_inches="tight", facecolor="white")
print(f"wrote {OUT / 'rig_srv2_meridional.png'}")
for f, (h, s) in zip(LZ_OVER_R2, (LO, MID, HI)):
    print(
        f"  Lz/r2 = {f:.2f}  ->  Lz = {f * R2 * 1e3:5.1f} mm,  b2(along x) = "
        f"{abs(float(h[-1, 0]) - float(s[-1, 0])) * 1e3:.1f} mm (published {B2 * 1e3:.1f})"
    )

# ======================================================================================
# CAPTION FOR C2.
# ======================================================================================
CAPTION = r"""
\caption[Krain/SRV2 meridional contour --- our reconstruction]{\textbf{Krain/SRV2 impeller
meridional contour --- \emph{our} reconstruction from published coordinates. Original artwork; no
pixels of any source figure are reproduced.} \textbf{No rig figure for SRV2 exists in any source we
hold:} GT2011-46505 \citep{srv2gt2011} is a CFD/inverse-design paper whose Table~1 gives scalars and
no cross-section, and the papers carrying the rig and the L2F campaign (Krain \& Hofmann 1998;
Eisenlohr et al. 2002) are paywalled and not held. Everything dimensioned with a number here is
published in GT2011-46505 Table~1 and read from \texttt{data/srv2/geometry.yaml}: $r_{1h}=30$~mm,
$r_{1s}=78$~mm, $r_2=112$~mm, $b_2=8.7$~mm (dimensioned \emph{along $x$}), $z=13+13$ splitters,
$\beta_{1,\text{tip}} = 26.5^\circ$, $\beta_{2b} = 52^\circ$ backsweep. \textbf{The axial length is
published nowhere we can reach, so it is not dimensioned:} the contour is generated by
\texttt{my\_scripts/flowpath\_builder.py} (superellipse turn, shape~$=2$ --- itself a second free
knob) and the red band is the resulting one-parameter family over $L_z/r_2 = 0.45\ldots0.75$, with
the mid-family member drawn solid. The band is the missing datum, drawn. SRV2 is a \emph{rejected}
validation case (Sec.~\ref{sec:01:gap}): a transonic inducer against a loss set with no validated
shock path, no held inlet stagnation state, and no published error bar --- this figure shows how
much of the machine we would have had to invent to run it.}
"""
