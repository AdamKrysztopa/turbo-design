"""HECC validation driver — the whole stage, on the new centrifugal module.

    uv run python my_scripts/hecc_stage.py

Replaces the old nasa-hecc.py, which drove the UPSTREAM axial-oriented solver and
therefore carried every defect that solver has (see docs/centrifugal/00-root-cause-
analysis.md). This one drives turbodesign.centrifugal end to end: inducer -> impeller ->
vaneless space -> vaned diffuser -> exit guide vanes.

EVERY GEOMETRIC NUMBER BELOW IS SOURCED. Nothing is fitted, and nothing is tuned to make
the answer look better. Where the model misses, it misses, and the miss is printed.

Outputs
-------
  my_scripts/outputs/hecc_speedline.png   PR and eta vs mass flow, model vs NASA measured
  my_scripts/outputs/hecc_summary.txt     the design-point table and the honest deltas
"""

from __future__ import annotations

import csv
import math
import warnings
from pathlib import Path

from turbodesign.centrifugal import (
    Air,
    Impeller,
    InletState,
    MeridionalPath,
    OhLossSet,
    Stage,
    WiesnerSlip,
)
from turbodesign.centrifugal.diffusion import ExitGuideVanes, VanedDiffuser, VanelessSpace

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "my_scripts" / "outputs"
IN = 0.0254  # in -> m

# ---------------------------------------------------------------- the machine, sourced
#
# NASA/CR-2014-218114/REV1 (Medic et al.), Table 2, unless noted.
RPM = 21789.0  # data/hecc/design_point.csv
MDOT_DESIGN = 4.9269  # kg/s corrected, ibid.
P01, T01 = 101325.0, 288.15  # standard day; mdot is the CORRECTED flow

# NASA's measured design point (data/hecc/design_point.csv) -- the targets.
NASA = {"psi": 0.81, "PR_tt": 4.6847, "eta_poly": 0.8553}

IMPELLER = dict(
    n_blades=15,
    n_splitters=15,
    r_te=0.21581,  # 16.988/16.998 in exit dia
    splitter_le_r=0.0675,
    tip_clearance=0.000305,  # 0.012 in. HECC's measured schedule is FLAT
    # (0.010/0.0125/0.012 in from 3 tip-capacitance probes) -- the 4x schedule in the
    # literature belongs to CC3, not HECC. See docs/centrifugal/09-tip-clearance.md.
    # --- derived from NASA's own Appendix C blade coordinates, NOT tabulated by NASA ---
    inducer_blade_angle_deg=45.46,  # RMS streamline (60.8% span), blade_angles.csv
    l_main_m=0.209875,  # true meridional camberline length
    l_splitter_m=0.145580,
    throat_area=0.020525,  # min-distance between adjacent MAIN blades; 15 passages
)

# ⚠️ THE ONE NUMBER THAT IS NOT SETTLED.
#
# Our extraction of NASA's Appendix C coordinates gives a span-averaged TE metal angle of
# 32.95 deg. NASA's PROSE states 32-42 deg (nominal backsweep 30 deg). The spread matches
# (10 vs 10) but the band sits ~5 deg low, uniformly -- and it is NOT a camber-averaging
# artefact (the same offset appears on the raw surface points). UNRESOLVED; see
# my_scripts/extract_hecc_blade_angles.py.
#
# It matters: psi has slope 0.0066/deg in backsweep. -37.5 is NASA's band midpoint and is
# what the old (unsourced) model used; -32.95 is what NASA's own coordinates say.
# BOTH are reported below. Neither is "chosen" to make the answer nice.
BACKSWEEP_PROSE = -37.5
BACKSWEEP_GEOMETRY = -32.95


def diffusion_system() -> list:
    """Vaneless space -> vaned diffuser -> EGV. Table 2 + Appendix C vane angles."""
    return [
        VanelessSpace(r3=9.1074 * IN, b3=0.559 * IN),
        VanedDiffuser(
            r3=9.1074 * IN,  # 18.215 in dia
            r4=11.2044 * IN,  # 22.398 in dia
            b=0.559 * IN,  # channel height (a PINCH from the impeller's 0.609)
            n_vanes=20,
            n_splitters=20,
            beta_le_deg=79.64,  # Appendix C C.25/C.26
            beta_te_deg=36.71,
            chord=2.097 * IN,
            blockage=0.031,  # GEOMETRIC vane metal blockage, from the TE thicknesses
            throat_area=0.005983,  # 20 passages; splitters do NOT block it
        ),
        ExitGuideVanes(
            r_mean=12.056 * IN,
            b=0.4803 * IN,
            n_vanes=60,
            chord=2.434 * IN,
            beta_le_deg=48.1,  # Appendix C C.29/C.30
            beta_te_deg=3.2,
        ),
    ]


def build(backsweep: float) -> Stage:
    path = MeridionalPath.from_csv(
        REPO / "data" / "hecc" / "flowpath_hub.csv",
        REPO / "data" / "hecc" / "flowpath_shroud.csv",
    )
    return Stage(
        path=path,
        impeller=Impeller(backsweep_deg=backsweep, **IMPELLER),
        slip=WiesnerSlip(),
        losses=OhLossSet(),
        fluid=Air(),
        components=diffusion_system(),
    )


def nasa_speedline() -> list[tuple[float, float, float]]:
    with open(REPO / "data" / "hecc" / "map_vaned.csv") as fh:
        rows = list(csv.DictReader(fh))
    pts = [(float(r["mdot_corr_kgs"]), float(r["PR_tt"]), float(r["eta_poly"])) for r in rows]
    return sorted(pts)


def design_point_table() -> str:
    lines = [
        "HECC DESIGN POINT -- model vs NASA measured",
        "",
        "Every geometric input is sourced. No coefficient is tuned. Where it misses, it misses.",
        "",
        f"{'':24s}{'prose bs':>10}{'geometry bs':>13}{'NASA':>10}",
        f"{'':24s}{'(-37.5)':>10}{'(-32.95)':>13}{'':>10}",
        "-" * 60,
    ]
    ops = {}
    for label, bs in (("prose", BACKSWEEP_PROSE), ("geom", BACKSWEEP_GEOMETRY)):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ops[label] = build(bs).solve(
                mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=P01, T0=T01)
            )
    for key, name, fmt in (
        ("psi", "work factor psi", "{:.4f}"),
        ("PR_tt", "stage PR_tt", "{:.4f}"),
        ("eta_poly", "stage eta_poly", "{:.4f}"),
    ):
        a = getattr(
            ops["prose"], {"psi": "psi", "PR_tt": "stage_PR", "eta_poly": "stage_eta_poly"}[key]
        )
        b = getattr(
            ops["geom"], {"psi": "psi", "PR_tt": "stage_PR", "eta_poly": "stage_eta_poly"}[key]
        )
        lines.append(f"{name:24s}{fmt.format(a):>10}{fmt.format(b):>13}{fmt.format(NASA[key]):>10}")
        lines.append(
            f"{'  error vs NASA':24s}{100 * (a / NASA[key] - 1):>+9.1f}%{100 * (b / NASA[key] - 1):>+12.1f}%{'':>10}"
        )
    lines += [
        "",
        "NOTE. NEITHER column is a validation. psi wants -37.5, PR wants -42, eta wants -30:",
        "the three constraints DISAGREE, which means the model still has a real structural",
        "error (~1.7 eta points of missing loss -- the vaned diffuser runs at a diffusion",
        "factor of 1.07, beyond the range of every published cascade correlation, with no",
        "separated-diffuser blockage model). Picking whichever backsweep makes one number",
        "look good is how this project produced a meaningless 'pass' in the first place.",
    ]
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    table = design_point_table()
    print(table)
    (OUT / "hecc_summary.txt").write_text(table + "\n")

    # ---- speedline
    nasa = nasa_speedline()
    stage = build(BACKSWEEP_PROSE)
    flows, prs, etas = [], [], []
    m = 4.60
    while m <= 5.70:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                op = stage.solve(mdot=m, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
            if op.stage_PR and op.stage_PR > 1.0:
                flows.append(m)
                prs.append(op.stage_PR)
                etas.append(op.stage_eta_poly)
        except Exception:  # choked / no subsonic solution -- the map simply ends
            break
        m += 0.02

    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n(matplotlib not installed -- skipping the plot)")
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
    nm = [p[0] for p in nasa]
    ax1.plot(nm, [p[1] for p in nasa], "ko-", ms=4, label="NASA measured")
    ax1.plot(flows, prs, "r-", lw=2, label="meanline model")
    ax1.set_xlabel("corrected mass flow, kg/s")
    ax1.set_ylabel("stage $PR_{tt}$")
    ax1.set_title("Pressure ratio, 100% speed")
    ax1.legend()
    ax1.grid(alpha=0.3)

    ax2.plot(nm, [p[2] for p in nasa], "ko-", ms=4, label="NASA measured")
    ax2.plot(flows, etas, "r-", lw=2, label="meanline model")
    ax2.set_xlabel("corrected mass flow, kg/s")
    ax2.set_ylabel(r"stage $\eta_{poly}$")
    ax2.set_title("Polytropic efficiency, 100% speed")
    ax2.legend()
    ax2.grid(alpha=0.3)

    fig.suptitle(
        "NASA HECC — model vs measurement. The model reproduces the SHAPE "
        "(rollover + choke) but is displaced in flow.",
        fontsize=10,
    )
    fig.tight_layout()
    fig.savefig(OUT / "hecc_speedline.png", dpi=140)
    print(f"\nwrote {(OUT / 'hecc_speedline.png').relative_to(REPO)}")
    print(f"      model chokes near {flows[-1]:.2f} kg/s; NASA chokes at 5.24")


if __name__ == "__main__":
    main()
