"""C2 — Eckardt Rotor O: the machine, and the rig that measured it. ORIGINAL ARTWORK.

    uv run python my_scripts/figures/fig_c2_eckardt_rig.py

WHY THIS FIGURE IS DRAWN AND NOT SCANNED.
-----------------------------------------
Eckardt's own figures live in two ASME papers (J. Fluids Eng. 98(3) 390, 1976; ASME 1980)
and in his RWTH Aachen dissertation. ASME/DLR hold the copyright and we may not reproduce
a single pixel of them. So this figure is REDRAWN -- every line placed from a NUMBER we
hold, in a source we hold, and nothing traced.

A FIGURE IS NOT A PLACE TO ARGUE. An earlier draft of this file carried the reconstruction
provenance, the 26 vs 26.7 mm b2 discrepancy and the full L2F plane list ON the drawing.
Printed at 8 cm it was unreadable -- text through the contour, callout over callout. All of
that prose now lives in the LaTeX caption (see the CAPTION block at the foot of this file,
which is the text C2 should use). The drawing keeps six labels and nothing else.

WHERE EVERY NUMBER ON THE DRAWING COMES FROM (if it is not below, it is not on the figure):

  panel (a) -- geometry
    r1h = 45 mm, r1s = 140 mm, r2 = 200 mm, b2 = 26 mm, Lz = 130 mm
        Kovář, Tater, Mačák, Vampola (2021), *Energies* 14(24) 8545, Table 1, Rotor O column
        -- IMPORTED from my_scripts/eckardt_stage.py, never retyped here.
        TM-75232's own Fig. 4.2 caption gives b2 = 26.7 mm. The 2.6 % gap is unresolved and
        is stated in the CAPTION, not on the drawing.
    hub / shroud contours
        NOT digitised from Eckardt -- RECONSTRUCTED by my_scripts/flowpath_builder.py from
        the scalar table above (superellipse turn, shape = 2), and read here from the SAME
        CSVs the solver reads.
    L2F measuring planes 7, 10, 11, 13, 14 at x/sm = 0.08, 0.43, 0.59, 0.87, 1.01
        TM-75232 nomenclature list + Table 6.2. sm = arc length of the OUTER (shroud)
        contour, LE -> TE; the planes are perpendicular to that contour ("The laser
        measuring planes are perpendicular to the outer contour of the housing"). Drawn as
        five tick marks carrying Eckardt's own plane numbers; the list is in the caption.
    diffuser measuring surfaces I-IV at R/R2 = 1.017, 1.039, 1.089, 1.151
        TM-75232 nomenclature list + Sec. 5.5. THERE IS NO PLANE V: four are published,
        four are drawn.
    RATING STATION R/R2 = 1.017 (= station 3 = plane I)
        TM-75232 Table 6.1 -- the station of the measured impeller-only Pi_t,30 that
        my_scripts/eckardt_stage.py is scored against. The only accent-coloured station.
    station 4 (R/R2 = 1.687) and the throttle ring (R/R2 = 1.91) lie outside the window and
        are named in the caption, not drawn.

  panel (b) -- the test stand
    Every block, every number and every circled index is TM-75232 Fig. 4.3's own numbered
    legend and Sec. 4.2's text: 2 x 750 kW DC motors (0-3000 rpm, pendulum-mounted),
    torque scale, 1:9 planetary gearing, NW 800 intake with >1 um dust filter, NW 500
    Venturi, NW 500 / NW 281 intake working planes, NW 300 annular throttle slide,
    pneumatic membrane valve with pump by-pass, NW 800 hot-air line with cooler and noise
    damper.

WHAT IS DELIBERATELY ABSENT. Eckardt publishes the diffuser as having CONSTANT FLOW AREA
over the radius (Fig. 4.2 caption) -- which fixes the product b*r, but NOT the individual
wall positions. The diffuser walls past the impeller TE are therefore drawn DASHED, and the
caption says why. We do not invent the wall split.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
OUT = REPO / "docs" / "paper" / "tex" / "companions" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

warnings.simplefilter("ignore")

import eckardt_stage as ek  # noqa: E402  -- the SAME scalars the solver uses

# ---------------------------------------------------------------- visual language.
# SHARED, VERBATIM, with fig_c2_srv2_meridional.py: greyscale + ONE accent, and the accent
# is spent on exactly two things -- the station our number has to meet, and the caveat.
WALL = "#111111"
GREY = "#5a5a5a"
FAINT = "#a0a0a0"
ACCENT = "#c0392b"
PASSAGE = "#e8e8e8"

FS_TITLE = 9.5
FS_DIM = 8.0
FS_MARK = 7.0
FS_BLOCK = 6.6
LW_WALL = 1.5
LW_DIM = 0.8

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.linewidth": 0.6})

fig, (axA, axB) = plt.subplots(
    1, 2, figsize=(7.6, 4.1), gridspec_kw=dict(wspace=0.06, width_ratios=[1.0, 1.35])
)
fig.subplots_adjust(left=0.02, right=0.99, top=0.92, bottom=0.03)


# ======================================================================================
# (a)  MERIDIONAL SECTION OF ROTOR O -- shape, five dimensions, one rating station. No prose.
# ======================================================================================
def _read(path: Path) -> tuple[np.ndarray, np.ndarray]:
    d = np.genfromtxt(path, delimiter=",", names=True)
    return np.asarray(d["x_m"], float), np.asarray(d["r_m"], float)


xh, rh = _read(REPO / "data" / "eckardt" / "flowpath_hub_O.csv")
xs, rs = _read(REPO / "data" / "eckardt" / "flowpath_shroud_O.csv")

R2, B2, R1H, R1S, LZ = ek.R2, ek.B2, ek.R1H, ek.R1S, ek.LZ

# The two TE points: invert EACH wall on RADIUS independently (PHYSICS-RULES rule 4 -- at a
# radial station hub and shroud share the radius and are separated in x).
i_h_te = int(np.argmin(np.abs(rh - R2)))
i_s_te = int(np.argmin(np.abs(rs - R2)))
xh_te, xs_te = float(xh[i_h_te]), float(xs[i_s_te])
x_le = float(xh[0]) + ek.INLET_DUCT_LEN

axA.fill(np.r_[xh, xs[::-1]], np.r_[rh, rs[::-1]], color=PASSAGE, lw=0, zorder=0)
axA.plot(xh, rh, color=WALL, lw=LW_WALL, solid_capstyle="round", zorder=3)
axA.plot(xs, rs, color=WALL, lw=LW_WALL, solid_capstyle="round", zorder=3)

axA.axhline(0.0, color=FAINT, lw=0.7, ls=(0, (7, 2, 1, 2)), zorder=1)

# vaneless diffuser -- DASHED: Eckardt publishes b*r = const, which fixes neither wall
R_DRAW = 1.26 * R2
axA.fill_between([xs_te, xh_te], R2, R_DRAW, color=PASSAGE, lw=0, zorder=0)
for x_te in (xh_te, xs_te):
    axA.plot([x_te, x_te], [R2, R_DRAW], color=WALL, lw=1.0, ls=(0, (3, 2)), zorder=3)

axA.plot([x_le, x_le], [R1H, R1S], color=GREY, lw=1.0, ls=(0, (4, 2)), zorder=4)  # inducer LE

# ---- L2F planes: ticks only. Eckardt's plane numbers, no list, no essay.
s_shroud = np.r_[0.0, np.cumsum(np.hypot(np.diff(xs), np.diff(rs)))]
s_le = float(s_shroud[int(np.argmin(np.abs(xs - x_le)))])
sm = float(s_shroud[i_s_te]) - s_le  # TM-75232's sm: LE -> TE outer-contour arc length
L2F = {7: 0.08, 10: 0.43, 11: 0.59, 13: 0.87, 14: 1.01}  # TM-75232 nomenclature / Table 6.2

for num, frac in L2F.items():
    j = int(np.argmin(np.abs(s_shroud - (s_le + frac * sm))))
    px, pr = float(xs[j]), float(rs[j])
    k0, k1 = max(j - 2, 0), min(j + 2, len(xs) - 1)
    tx, tr = xs[k1] - xs[k0], rs[k1] - rs[k0]
    n = np.hypot(tx, tr)
    nx, nr = tr / n, -tx / n  # inward normal: (-r) at the LE, (+x) at the TE
    axA.plot(
        [px, px + 0.036 * nx],
        [pr, pr + 0.036 * nr],
        color=GREY,
        lw=1.0,
        solid_capstyle="butt",
        zorder=5,
    )
    axA.text(  # the number sits OUTSIDE the wall, on the far side from the passage
        px - 0.016 * nx,
        pr - 0.016 * nr,
        f"{num}",
        fontsize=FS_MARK,
        color=GREY,
        ha="center",
        va="center",
        zorder=7,
    )

# ---- diffuser measuring surfaces I-IV. I is the rating station; the rest are plain ticks.
for name, ratio in [("I", 1.017), ("II", 1.039), ("III", 1.089), ("IV", 1.151)]:
    r = ratio * R2
    rating = name == "I"
    axA.plot(
        [xs_te, xh_te],
        [r, r],
        color=ACCENT if rating else GREY,
        lw=1.8 if rating else 1.0,
        zorder=6,
    )


# ---- the five dimensions + the one station label. THAT IS ALL.
def dim_v(x, r0, r1, label, color=WALL, at=0.5):
    axA.annotate(
        "",
        xy=(x, r1),
        xytext=(x, r0),
        arrowprops=dict(arrowstyle="<|-|>", color=color, lw=LW_DIM, mutation_scale=7),
    )
    axA.text(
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


dim_v(x_le - 0.040, 0.0, R1H, f"$r_{{1h}}$ = {R1H * 1e3:.0f}", at=0.62)
dim_v(x_le - 0.014, 0.0, R1S, f"$r_{{1s}}$ = {R1S * 1e3:.0f}", at=0.72)
dim_v(xh_te + 0.020, 0.0, R2, f"$r_2$ = {R2 * 1e3:.0f} mm")

# b2 ALONG X -- PHYSICS-RULES rule 4, the one dimension this project will not get backwards
axA.annotate(
    "",
    xy=(xh_te, R2),
    xytext=(xs_te, R2),
    arrowprops=dict(arrowstyle="<|-|>", color=ACCENT, lw=1.2, mutation_scale=8),
)
axA.annotate(
    f"$b_2$ = {abs(xh_te - xs_te) * 1e3:.0f} mm\n(along $x$)",
    xy=(0.5 * (xs_te + xh_te), R2),
    xycoords="data",
    xytext=(-0.052, 0.246),
    textcoords="data",
    fontsize=FS_DIM,
    color=ACCENT,
    fontweight="bold",
    ha="left",
    va="center",
    linespacing=1.4,
    arrowprops=dict(arrowstyle="-", color=ACCENT, lw=0.9, shrinkA=2, shrinkB=4),
)

axA.annotate(
    "R/R$_2$ = 1.017\nrating station",
    xy=(xh_te + 0.001, 1.017 * R2),
    xycoords="data",
    xytext=(0.150, 0.258),
    textcoords="data",
    fontsize=FS_DIM,
    color=ACCENT,
    fontweight="bold",
    ha="left",
    va="center",
    linespacing=1.4,
    arrowprops=dict(arrowstyle="-", color=ACCENT, lw=0.9, shrinkA=2, shrinkB=3),
)

axA.annotate(
    "",
    xy=(xh_te, -0.036),
    xytext=(x_le, -0.036),
    arrowprops=dict(arrowstyle="<|-|>", color=WALL, lw=LW_DIM, mutation_scale=7),
)
axA.text(
    0.5 * (x_le + xh_te),
    -0.055,
    f"$L_z$ = {LZ * 1e3:.0f} mm",
    fontsize=FS_DIM,
    color=WALL,
    ha="center",
    va="center",
)

axA.set_xlim(-0.070, 0.243)
axA.set_ylim(-0.075, 0.285)
axA.set_aspect("equal")
axA.axis("off")
axA.set_title(
    "(a)  Rotor O — meridional section", fontsize=FS_TITLE, fontweight="bold", loc="left", pad=6
)

# ======================================================================================
# (b)  THE TEST STAND -- TM-75232 Fig. 4.3's numbered legend, as a block schematic
# ======================================================================================
axB.set_xlim(0, 100)
axB.set_ylim(-10, 100)
axB.axis("off")
axB.set_title(
    "(b)  DLR centrifugal compressor test stand",
    fontsize=FS_TITLE,
    fontweight="bold",
    loc="left",
    pad=6,
)


def block(xc, yc, w, h, text, *, ec=WALL, lw=0.9, fs=FS_BLOCK, color=WALL, bold=False):
    axB.add_patch(
        FancyBboxPatch(
            (xc - w / 2, yc - h / 2),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=1.6",
            fc="white",
            ec=ec,
            lw=lw,
            zorder=3,
        )
    )
    axB.text(
        xc,
        yc,
        text,
        ha="center",
        va="center",
        fontsize=fs,
        color=color,
        linespacing=1.45,
        zorder=4,
        fontweight="bold" if bold else "normal",
    )


def arrow(p0, p1, color=WALL, lw=1.0, ls="-"):
    axB.add_patch(
        FancyArrowPatch(
            p0,
            p1,
            arrowstyle="-|>",
            mutation_scale=7,
            lw=lw,
            color=color,
            linestyle=ls,
            shrinkA=0,
            shrinkB=0,
            zorder=2,
        )
    )


# ---- drive train (top rail); the shaft runs down a CLEAR corridor at x = 88
block(16, 89, 30, 17, "① 2 × DC motor\n2 × 750 kW\n0–3000 rpm")
arrow((31, 89), (37, 89))
block(47, 89, 20, 17, "② torque\nscale")
arrow((57, 89), (63, 89))
block(80, 89, 32, 17, "③ planetary\ngearing 1 : 9")
arrow((88, 80.5), (88, 45.5), lw=1.3)
axB.text(89.5, 63, "shaft", fontsize=FS_MARK, color=GREY, ha="left", va="center")

# ---- air path, open circuit
axB.text(
    1, 63, "air in\n(atmos.)", fontsize=FS_MARK, color=GREY, ha="left", va="center", linespacing=1.4
)
arrow((11, 62), (16, 62))
block(32, 62, 32, 17, "⑤ intake NW 800\ndust filter > 1 µm\nstraighteners")
arrow((48, 62), (53, 62))
block(69, 62, 32, 17, "⑥ Venturi NW 500\n⑦ intake planes\nNW 500 / NW 281")
axB.text(80, 51, "station 0", fontsize=FS_MARK, color=GREY, ha="center", va="center")
arrow((62, 53.5), (62, 45.5))
axB.text(60.5, 49, "air", fontsize=FS_MARK, color=GREY, ha="right", va="center")

# ---- the test article
block(
    68,
    37,
    52,
    16,
    "④ CENTRIFUGAL COMPRESSOR\nRotor O + vaneless diffuser  (panel a)",
    ec=ACCENT,
    lw=1.5,
    color=ACCENT,
    bold=True,
)

# ---- surge relief
block(19, 37, 32, 16, "⑨ membrane valve\n+ pump by-pass\n(surge relief)", ec=FAINT, color=GREY)
arrow((42, 37), (35.5, 37), color=FAINT, ls=(0, (3, 2)))

# ---- pressure side (bottom rail, right -> left)
arrow((68, 29), (68, 20.5))
block(68, 12, 40, 17, "⑧ annular throttle slide NW 300\n(sets the operating point)")
arrow((48, 12), (43, 12))
block(24, 12, 36, 17, "⑩ hot-air line NW 800\ncooler + noise damper")
arrow((6, 12), (1, 12))
axB.text(1, -5, "air out (atmos.)", fontsize=FS_MARK, color=GREY, ha="left", va="center")

fig.savefig(OUT / "rig_eckardt_redrawn.png", dpi=300, bbox_inches="tight", facecolor="white")
print(f"wrote {OUT / 'rig_eckardt_redrawn.png'}")
print(
    f"  b2 (measured off the CSVs, ALONG X) = {abs(xh_te - xs_te) * 1e3:.2f} mm "
    f"(published {B2 * 1e3:.1f} mm; TM-75232 Fig. 4.2 caption: 26.7 mm)"
)
print(f"  sm (shroud LE->TE arc length)       = {sm * 1e3:.1f} mm")

# ======================================================================================
# CAPTION FOR C2 -- everything that used to be crammed onto the drawing lives here.
# ======================================================================================
CAPTION = r"""
\caption[Eckardt Rotor O and the DLR test stand, redrawn]{\textbf{Eckardt Rotor~O and the DLR
centrifugal compressor test stand --- original artwork, redrawn from published dimensions; no
pixels of any source figure are reproduced.}
\textbf{(a)} Meridional section. The hub and shroud contours are \emph{our reconstruction}
(\texttt{my\_scripts/flowpath\_builder.py}: superellipse turn, shape~$=2$) from the scalar table of
\citet{kovar2021}, Table~1, Rotor~O column ($r_{1h}=45$~mm, $r_{1s}=140$~mm, $r_2=200$~mm,
$b_2=26$~mm, $L_z=130$~mm) --- they are \emph{not} a digitisation of Eckardt's own drawing, and they
are the same CSVs the solver reads. $b_2$ is dimensioned \emph{along $x$}: at a radial station hub
and shroud share the radius and are separated in $x$. \textbf{Note the one unresolved discrepancy in
our geometry:} TM-75232's Fig.~4.2 caption gives $b_2 = 26.7$~mm, $2.6\%$ above the $26$~mm of
\citet{kovar2021} that we use unmodified. Grey ticks are Eckardt's five L2F laser measuring planes
(7, 10, 11, 13, 14 at $x/s_m = 0.08$, $0.43$, $0.59$, $0.87$, $1.01$ along the shroud contour, each
perpendicular to it); the four ticks in the vaneless diffuser are his measuring surfaces I--IV at
$R/R_2 = 1.017$, $1.039$, $1.089$, $1.151$. There is no plane~V. Surface~I, at $R/R_2 = 1.017$
(red), is the rating station of the measured impeller-only $\Pi_{t,30}$ in TM-75232 Table~6.1 --- the
only number this case is scored against. The diffuser walls are dashed because Eckardt publishes only
that the diffuser has constant flow area over the radius ($b\cdot r$ = const), which fixes neither
wall on its own; it runs on past this window to station~4 at $R/R_2 = 1.687$ and a throttle ring at
$R/R_2 = 1.91$. Rotor~O has $z=20$ full blades, no splitters, and radial-ending blades
($\beta_{s2} = 90^\circ$). \textbf{(b)} The test stand as a block schematic; the circled indices are
Eckardt's own legend numbers from TM-75232 Fig.~4.3. Open air circuit: atmosphere $\rightarrow$ NW~800
intake with a $>1~\mu$m dust filter, straighteners and turbulence screens $\rightarrow$ NW~500 Venturi
(mass flow) $\rightarrow$ NW~500/NW~281 intake working planes (station~0) $\rightarrow$ compressor
$\rightarrow$ NW~300 annular throttle slide, which sets the operating point $\rightarrow$ NW~800
hot-air line with cooler and noise damper $\rightarrow$ atmosphere, with a pneumatic membrane valve and
pump by-pass for surge relief. Drive: two pendulum-mounted DC motors ($2\times750$~kW, 0--3000~rpm)
through a calibrated torque scale and 1:9 planetary gearing. Every test in TM-75232 ran open-circuit at
$n \leq 18\,000$~rpm; the open-circuit motor limit is $\approx 22\,000$~rpm and the closed circuit
reaches the 27\,000~rpm mechanical limit.
All content redrawn from NASA TM-75232 (Eckardt's dissertation, English translation) and
\citet{kovar2021}.}
"""
