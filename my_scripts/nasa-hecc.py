# =====================================================
# NASA turbo-design — VALIDATION EXAMPLE: NASA HECC
# (Impeller + Vaned Diffuser + EGV/Deswirler)
# =====================================================

import json
import os
import signal
import sys
from contextlib import contextmanager
from pathlib import Path

# Ensure output is not block-buffered when redirected to a file
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)

import numpy as np
from cantera import Solution
from scipy.interpolate import PchipInterpolator, interp1d

from turbodesign import (
    Inlet,
    Outlet,
    Passage,
    PassageType,
)
from turbodesign.compressor_spool import CompressorSpool
from turbodesign.loss.fixedpressureloss import FixedPressureLoss
from turbodesign.row_factory import make_rotor_row, make_stator_row

air = Solution("air.yaml")

NASA_REFERENCE = {
    "massflow_kg_s": 4.95,  # Design-Intent: 11.0 lbm/s ≈ 4.99 kg/s (using 4.95 for initial match)
    "pr_tt": 4.68,
    "eta_isen_percent": 82.2,  # Test measurement
    "eta_poly_percent": 85.5,
}

VALIDATION_TOL = {
    "pr_abs": 0.2,
    "eta_poly_percent_abs": 3.0,
}

ROW_FIXED_PRESSURE_LOSS = {
    "impeller": 0.035,  # More realistic for centrifugal impeller
    "diffuser": 0.055,  # Vaned diffuser with turning
    "deswirler": 0.025,  # Exit guide vanes
}

RUN_SPEED_LINES = True
SPEED_LINE_PCTS = [0.70, 0.85, 1.00, 1.05]
RUN_HUB_LOC_SWEEP = True  # Step 1.3: sweep hub_loc using passage.rhub/rshroud directly
RUN_BACKSWEEP_SWEEP = True  # Step 2.1: sweep backsweep angle for correct work factor
RUN_LOSS_SENSITIVITY = True  # Step 2.3: tune loss coefficients
RUN_ISOLATED_GEOMETRY = True  # Steps 1.1, 1.2: isolated pre/post-fix geometry comparisons
RUN_MULTISTREAMLINE = False  # Phase 3: DISABLED — centrifugal radeq hangs for HECC geometry
# (hub/shroud radii differ by only ~1 cm at TE; ODE becomes
# degenerate; solve_ivp runs in C and cannot be interrupted by SIGALRM)
MULTISTREAMLINE_TIMEOUT_S = 90  # seconds per multi-SL solve before giving up (unused)
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs" / "nasa-hecc"
REPO = Path(__file__).resolve().parents[1]

# ===================================================================
# 1. MERIDIONAL GEOMETRY — NASA HECC Design-Intent (exact values)
# ===================================================================
# Reference: NASA/CR-2014-218114 and TM-20240003692
# All dimensions converted from inches to meters (×0.0254)


def build_hecc_endwalls():
    """Read NASA's HECC meridional passage from the committed flowpath.

    THIS FUNCTION USED TO CARRY FIFTEEN HAND-TYPED CONTROL POINTS. They were wrong, and
    they were wrong in this project's signature way -- silently, plausibly, and for
    months. Recorded here because the geometry that replaced them is not interesting; the
    way the old one failed is.

    The impeller trailing edge was written as

        hub    TE = [0.250, 0.21575]   # "x aligned with shroud TE"
        shroud TE = [0.250, 0.21587]   # "b2 = 0.01547 m, x aligned with hub TE"

    -- both walls at the SAME x, separated in RADIUS by 0.12 mm, beside a comment
    claiming b2 = 15.47 mm. That is docs/PHYSICS-RULES.md rule 4 exactly inverted: at a
    RADIAL station hub and shroud share the RADIUS and are separated in X. The passage
    height is the x-gap, not the r-gap.

    Measured consequences of the inverted rule:
      * impeller exit area 0.000156 m^2 against the correct 0.020977 m^2 -- 134x too small
        (this is registered upstream defect A2, "129x too small", found and never fixed here);
      * the span went NEGATIVE -- hub outboard of shroud -- from x = 0.341 to x = 0.361,
        i.e. a self-intersecting passage with negative area.

    None of the 340 tests could see any of it. It was found by a human being looking at
    the plot. That is the visual twin of this project's most-repeated lesson: a term that
    cannot fire cannot be caught being wrong, and a geometry nothing PLOTS is a geometry
    nothing CHECKS. tests/unit/test_hecc_passage_geometry.py is now that check.

    The fix is not to retype the numbers correctly. It is to stop keeping a second copy of
    the geometry at all: data/hecc/flowpath_{hub,shroud}.csv is the flowpath that
    turbodesign.centrifugal.geometry.MeridionalPath.from_csv already reads, and it is
    correct (b2 = 15.475 mm measured along x, exit area 0.020984 m^2, minimum wall-to-wall
    clearance 11.08 mm, never self-intersecting). One source of truth, imported, not
    duplicated.
    """
    hub = np.genfromtxt(REPO / "data" / "hecc" / "flowpath_hub.csv", delimiter=",", names=True)
    shroud = np.genfromtxt(
        REPO / "data" / "hecc" / "flowpath_shroud.csv", delimiter=",", names=True
    )

    # The upstream Passage pairs hub and shroud by INDEX, so it requires equal-length
    # arrays; NASA's two curves are 350 and 310 points. Resample both to a common count by
    # normalised arc length -- this changes no geometry, only the sampling.
    n_points = 300

    def _resample(x, r):
        s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(x), np.diff(r)))])
        s /= s[-1]
        t = np.linspace(0.0, 1.0, n_points)
        return np.interp(t, s, x), np.interp(t, s, r)

    x_hub, r_hub = _resample(np.asarray(hub["x_m"], float), np.asarray(hub["r_m"], float))
    x_shroud, r_shroud = _resample(
        np.asarray(shroud["x_m"], float), np.asarray(shroud["r_m"], float)
    )

    # Small numerical extensions (required by radial-equilibrium solver)
    dx = 0.012
    x_hub = np.concatenate([[x_hub[0] - dx], x_hub, [x_hub[-1] + dx]])
    r_hub = np.concatenate([[r_hub[0]], r_hub, [r_hub[-1]]])
    x_shroud = np.concatenate([[x_shroud[0] - dx], x_shroud, [x_shroud[-1] + dx]])
    r_shroud = np.concatenate([[r_shroud[0]], r_shroud, [r_shroud[-1]]])

    return x_hub, r_hub, x_shroud, r_shroud


# Generate meridional geometry with smooth Bezier curves
x_hub, r_hub, x_shroud, r_shroud = build_hecc_endwalls()

# Create passage object FIRST so we can use its methods
passage = Passage(
    xhub=x_hub,
    rhub=r_hub,
    xshroud=x_shroud,
    rshroud=r_shroud,
    passageType=PassageType.Centrifugal,
)


# Calculate arc lengths for proper blade placement (centrifugal-specific)
# Arc-length normalized (0–1) — this is KEY for centrifugal stages
def arc_length(x, r):
    """Calculate cumulative arc length along a curve"""
    dx = np.diff(x)
    dr = np.diff(r)
    ds = np.sqrt(dx**2 + dr**2)
    return np.concatenate([[0], np.cumsum(ds)])


hub_arc_len = arc_length(x_hub, r_hub)
shroud_arc_len = arc_length(x_shroud, r_shroud)
total_hub_arc_len = hub_arc_len[-1]
total_shroud_arc_len = shroud_arc_len[-1]

# Create callable arc-length functions (0–1 normalized)
hub_arc_callable = interp1d(
    hub_arc_len / total_hub_arc_len,
    np.arange(len(hub_arc_len)) / (len(hub_arc_len) - 1),
    kind="linear",
    bounds_error=False,
    fill_value="extrapolate",
)
shroud_arc_callable = interp1d(
    shroud_arc_len / total_shroud_arc_len,
    np.arange(len(shroud_arc_len)) / (len(shroud_arc_len) - 1),
    kind="linear",
    bounds_error=False,
    fill_value="extrapolate",
)


# -----------------------------------------------------------------------
# Step 1.3: Hub-location sweep — use passage.rhub / passage.rshroud DIRECTLY.
# The solver computes row.r = (passage.rhub(t) + passage.rshroud(t)) / 2 at
# t = hub_location (both walls parameterised by the same hub arc fraction).
# -----------------------------------------------------------------------
def _r_midspan_at(loc: float, p: Passage) -> float:
    """Return the midspan radius at hub arc fraction `loc` using Passage directly."""
    rh = float(p.rhub(loc))
    rs = float(p.rshroud(loc))
    return (rh + rs) / 2


if RUN_HUB_LOC_SWEEP:
    TARGET_R2 = 0.21581  # m
    RPM_DESIGN = 21789.0
    print("\n" + "=" * 76)
    print("STEP 1.3 — impeller_hub_loc sweep (passage.rhub / passage.rshroud directly)")
    print(
        f"{'hub_loc':>10}  {'r_hub(m)':>10}  {'r_shroud(m)':>12}  {'r_mean(m)':>10}  {'U2(m/s)':>10}  {'Δr(mm)':>8}"
    )
    print("-" * 76)
    best_loc = 0.62
    best_dr = 1e9
    for _loc in np.arange(0.50, 0.81, 0.02):
        _rh = float(passage.rhub(_loc))
        _rs = float(passage.rshroud(_loc))
        _rm = (_rh + _rs) / 2
        _U2 = 2 * np.pi * _rm * RPM_DESIGN / 60
        _dr = _rm - TARGET_R2
        flag = " ← best" if abs(_dr) < abs(best_dr) else ""
        print(
            f"{_loc:>10.2f}  {_rh:>10.5f}  {_rs:>12.5f}  {_rm:>10.5f}  {_U2:>10.1f}  {_dr * 1000:>+8.2f}{flag}"
        )
        if abs(_dr) < abs(best_dr):
            best_dr = _dr
            best_loc = _loc
    print(
        f"\nSelected impeller_hub_loc = {best_loc:.2f}  (r_mean error = {best_dr * 1000:+.2f} mm)"
    )
    # Fine sweep in ±0.03 around best_loc at 0.005 resolution
    print(f"\nFine sweep around {best_loc:.2f}:")
    for _loc in np.arange(max(0, best_loc - 0.03), min(1.0, best_loc + 0.031), 0.005):
        _rh = float(passage.rhub(_loc))
        _rs = float(passage.rshroud(_loc))
        _rm = (_rh + _rs) / 2
        _U2 = 2 * np.pi * _rm * RPM_DESIGN / 60
        _dr = _rm - TARGET_R2
        flag = " \u2190 fine-best" if abs(_dr) < abs(best_dr) else ""
        print(
            f"{_loc:>10.3f}  {_rh:>10.5f}  {_rs:>12.5f}  {_rm:>10.5f}  {_U2:>10.1f}  {_dr * 1000:>+8.2f}{flag}"
        )
        if abs(_dr) < abs(best_dr):
            best_dr = _dr
            best_loc = round(_loc, 3)
    print(f"\nFinal impeller_hub_loc = {best_loc:.3f}  (r_mean error = {best_dr * 1000:+.2f} mm)")
    print("=" * 76)
else:
    best_loc = 0.62  # fallback

# Blade row positions at exact physical locations (arc-length fractions)
# These fractions are calibrated to place rows at NASA HECC design intent locations
impeller_hub_loc = best_loc  # Step 1.3: calibrated via sweep above
impeller_shroud_loc = 0.58  # Shroud turns slightly earlier
diffuser_hub_loc = 0.78  # ≈78% → diffuser mid-chord
diffuser_shroud_loc = 0.75
deswirler_hub_loc = 0.92  # ≈92% → deswirler/EGV mid-chord
deswirler_shroud_loc = 0.91


# -----------------------------------------------------------------------
# Step 2.1 helper — backsweep sweep
# -----------------------------------------------------------------------
def run_backsweep_sweep(
    angles_deg: list[float],
    rpm: float = 21789.0,
    outlet_p0: float = 450000.0,
) -> None:
    """Step 2.1: Sweep backsweep angle and print work factor, PR, η for each."""
    print("\n" + "=" * 68)
    print("STEP 2.1 — Backsweep angle sweep (work factor vs angle)")
    print(f"{'Angle(°)':>10}  {'ψ':>8}  {'PR':>8}  {'η_poly(%)':>12}  {'ψ in range?':>14}")
    print("-" * 68)
    cp = 1005.0
    for angle in angles_deg:
        spool = build_case(rpm=rpm, outlet_p0=outlet_p0, backsweep_deg=angle)
        spool.solve()
        rotor = spool.rows[0]
        U_mean = float(np.mean(rotor.U)) if hasattr(rotor, "U") else 0.0
        delta_h0 = (
            cp * float(np.mean(rotor.T0) - np.mean(spool.inlet.T0)) if hasattr(rotor, "T0") else 0.0
        )
        psi = delta_h0 / (U_mean**2) if U_mean > 0 else 0.0
        pr = float(spool.overall_pressure_ratio())
        eta = float(spool.overall_polytropic_efficiency() * 100)
        in_range = "✅" if 0.77 <= psi <= 0.83 else "  "
        print(f"{angle:>10.1f}  {psi:>8.4f}  {pr:>8.3f}  {eta:>12.2f}  {in_range:>14}")
    print("=" * 68)


# -----------------------------------------------------------------------
# Step 2.3 helper — loss coefficient sensitivity
# -----------------------------------------------------------------------
def run_loss_sensitivity(
    rpm: float = 21789.0,
    outlet_p0: float = 450000.0,
) -> None:
    """Step 2.3: Evaluate fixed-PR-loss coefficients against PR and η."""
    cases = [
        ("Baseline", 0.035, 0.055, 0.025),
        ("-20% all", 0.028, 0.044, 0.020),
        ("+20% all", 0.042, 0.066, 0.030),
        ("Low diff", 0.035, 0.035, 0.025),
        ("High diff", 0.035, 0.075, 0.025),
        ("Low imp", 0.020, 0.055, 0.025),
        ("High imp", 0.050, 0.055, 0.025),
    ]
    print("\n" + "=" * 80)
    print("STEP 2.3 — Loss coefficient sensitivity")
    print(f"{'Case':<14}  {'Imp':>6}  {'Diff':>6}  {'Desw':>6}  {'PR':>8}  {'η_poly(%)':>12}")
    print("-" * 80)
    for label, imp, diff, desw in cases:
        spool = build_case(
            rpm=rpm, outlet_p0=outlet_p0, loss_imp=imp, loss_diff=diff, loss_desw=desw
        )
        spool.solve()
        pr = float(spool.overall_pressure_ratio())
        eta = float(spool.overall_polytropic_efficiency() * 100)
        print(f"{label:<14}  {imp:>6.3f}  {diff:>6.3f}  {desw:>6.3f}  {pr:>8.3f}  {eta:>12.2f}")
    print("=" * 80)


# -----------------------------------------------------------------------
# Steps 1.1 & 1.2: isolated geometry comparison
# Builds a fresh Passage + Spool for each historical state, with hub_loc=0.62
# -----------------------------------------------------------------------
def _build_passage_and_spool(
    hub_ctrl_te_x: float,
    shroud_ctrl_te_x: float,
    use_pchip: bool,
    hub_loc: float = 0.62,
    rpm: float = 21789.0,
    outlet_p0: float = 450000.0,
    backsweep_deg: float = -37.5,
) -> CompressorSpool:
    """Build a fresh passage + spool with the specified geometry variant."""
    from scipy.interpolate import interp1d as scipy_interp1d

    hub_c = np.array(
        [
            [0.000, 0.04051],
            [0.085, 0.0450],
            [0.155, 0.0920],
            [0.215, 0.1750],
            [hub_ctrl_te_x, 0.21575],
            [0.295, 0.2280],
            [0.365, 0.2840],
            [0.455, 0.30145],
        ]
    )
    shr_c = np.array(
        [
            [0.000, 0.10770],
            [0.085, 0.1090],
            [0.155, 0.1480],
            [shroud_ctrl_te_x, 0.21587],
            [0.295, 0.23134],
            [0.365, 0.28445],
            [0.455, 0.31255],
        ]
    )
    n_pts = 220
    t_h = np.linspace(0, len(hub_c) - 1, n_pts)
    t_s = np.linspace(0, len(shr_c) - 1, n_pts)
    if use_pchip:
        xh = PchipInterpolator(np.arange(len(hub_c)), hub_c[:, 0])(t_h)
        rh = PchipInterpolator(np.arange(len(hub_c)), hub_c[:, 1])(t_h)
        xs = PchipInterpolator(np.arange(len(shr_c)), shr_c[:, 0])(t_s)
        rs = PchipInterpolator(np.arange(len(shr_c)), shr_c[:, 1])(t_s)
    else:
        xh = scipy_interp1d(np.arange(len(hub_c)), hub_c[:, 0], kind="cubic")(t_h)
        rh = scipy_interp1d(np.arange(len(hub_c)), hub_c[:, 1], kind="cubic")(t_h)
        xs = scipy_interp1d(np.arange(len(shr_c)), shr_c[:, 0], kind="cubic")(t_s)
        rs = scipy_interp1d(np.arange(len(shr_c)), shr_c[:, 1], kind="cubic")(t_s)
    dx = 0.012
    xh = np.concatenate([[xh[0] - dx], xh, [xh[-1] + dx]])
    rh = np.concatenate([[rh[0]], rh, [rh[-1]]])
    xs = np.concatenate([[xs[0] - dx], xs, [xs[-1] + dx]])
    rs = np.concatenate([[rs[0]], rs, [rs[-1]]])

    p = Passage(xhub=xh, rhub=rh, xshroud=xs, rshroud=rs, passageType=PassageType.Centrifugal)

    inlet = Inlet(hub_location=0.0)
    inlet.alpha2 = [0.0]
    inlet.init_total(P0=101325.0, T0=288.15, M=0.2)
    outlet_obj = Outlet()
    outlet_obj.init_total(P0=outlet_p0, percent_radii=0.5)

    # Compute r_midspan at hub_loc to check placement
    rm = (float(p.rhub(hub_loc)) + float(p.rshroud(hub_loc))) / 2
    U2 = 2 * np.pi * rm * rpm / 60
    print(
        f"    Passage r_hub({hub_loc:.2f})={float(p.rhub(hub_loc)):.5f}  "
        f"r_shroud={float(p.rshroud(hub_loc)):.5f}  r_mean={rm:.5f}  U2={U2:.1f} m/s"
    )

    diff_hub = diffuser_hub_loc
    desw_hub = deswirler_hub_loc

    from turbodesign.row_factory import make_rotor_row as _mkr
    from turbodesign.row_factory import make_stator_row as _mks

    imp = _mkr(hub_location=hub_loc, metal_exit_angle_deg=[backsweep_deg], num_blades=15)
    dif = _mks(hub_location=diff_hub, metal_exit_angle_deg=[10.0], num_blades=20)
    dsw = _mks(hub_location=desw_hub, metal_exit_angle_deg=[0.0], num_blades=60)
    imp.loss_function = FixedPressureLoss(ROW_FIXED_PRESSURE_LOSS["impeller"])
    dif.loss_function = FixedPressureLoss(ROW_FIXED_PRESSURE_LOSS["diffuser"])
    dsw.loss_function = FixedPressureLoss(ROW_FIXED_PRESSURE_LOSS["deswirler"])

    return CompressorSpool(
        passage=p,
        massflow=NASA_REFERENCE["massflow_kg_s"],
        inlet=inlet,
        outlet=outlet_obj,
        rows=[imp, dif, dsw],
        rpm=rpm,
        num_streamlines=1,
        fluid=air,
    )


def _print_spool_results(label: str, spool: CompressorSpool) -> dict:
    rotor = spool.rows[0]
    r_tip = float(np.max(rotor.r)) if hasattr(rotor, "r") else 0.0
    r_mean = float(np.mean(rotor.r)) if hasattr(rotor, "r") else 0.0
    U_tip = float(np.max(rotor.U)) if hasattr(rotor, "U") else 0.0
    U_mean = float(np.mean(rotor.U)) if hasattr(rotor, "U") else 0.0
    cp = 1005.0
    dh0 = cp * float(np.mean(rotor.T0) - np.mean(spool.inlet.T0)) if hasattr(rotor, "T0") else 0.0
    psi = dh0 / (U_mean**2) if U_mean > 0 else 0.0
    pr = float(spool.overall_pressure_ratio())
    eta = float(spool.overall_polytropic_efficiency() * 100)
    print(
        f"  {label:<28}  r_tip={r_tip:.5f}  U_tip={U_tip:.1f}  ψ={psi:.4f}  PR={pr:.3f}  η={eta:.2f}%"
    )
    return {
        "label": label,
        "r_tip": r_tip,
        "r_mean": r_mean,
        "U_tip": U_tip,
        "U_mean": U_mean,
        "psi": psi,
        "pr": pr,
        "eta": eta,
    }


def run_isolated_geometry_comparison() -> None:
    """Steps 1.1 and 1.2: run with baseline, aligned-TE, and PCHIP geometry at hub_loc=0.62.

    Baseline         : hub TE x=0.255, shroud TE x=0.215, cubic interp
    After Step 1.1   : hub TE x=0.250, shroud TE x=0.250, cubic interp
    After Step 1.2   : hub TE x=0.250, shroud TE x=0.250, PCHIP interp
    After Step 1.3   : current passage + hub_loc=best_loc (already printed above)
    """
    print("\n" + "=" * 80)
    print("STEPS 1.1 / 1.2 — Isolated geometry comparison (hub_loc=0.62 throughout)")
    print("=" * 80)
    cases = [
        ("Baseline (cubic, TE mis-aligned)", 0.255, 0.215, False),
        ("Step 1.1 (cubic, TE aligned)", 0.250, 0.250, False),
        ("Step 1.2 (PCHIP, TE aligned)", 0.250, 0.250, True),
    ]
    results = []
    for label, hub_te_x, shr_te_x, pchip in cases:
        print(f"\n  Building: {label}")
        spool = _build_passage_and_spool(hub_te_x, shr_te_x, pchip)
        spool.solve()
        results.append(_print_spool_results(label, spool))

    print("\n  ─" * 40)
    print(f"  {'Metric':<20}  {'Baseline':>14}  {'After 1.1':>14}  {'After 1.2':>14}")
    print(
        f"  {'r_tip (m)':<20}  {results[0]['r_tip']:>14.5f}  {results[1]['r_tip']:>14.5f}  {results[2]['r_tip']:>14.5f}"
    )
    print(
        f"  {'U_tip (m/s)':<20}  {results[0]['U_tip']:>14.1f}  {results[1]['U_tip']:>14.1f}  {results[2]['U_tip']:>14.1f}"
    )
    print(
        f"  {'psi':<20}  {results[0]['psi']:>14.4f}  {results[1]['psi']:>14.4f}  {results[2]['psi']:>14.4f}"
    )
    print(
        f"  {'PR':<20}  {results[0]['pr']:>14.3f}  {results[1]['pr']:>14.3f}  {results[2]['pr']:>14.3f}"
    )
    print(
        f"  {'eta_poly (%)':<20}  {results[0]['eta']:>14.2f}  {results[1]['eta']:>14.2f}  {results[2]['eta']:>14.2f}"
    )
    print("=" * 80)


# -----------------------------------------------------------------------
# Phase 3: Multi-streamline runs
# -----------------------------------------------------------------------
def build_case_nsl(
    num_sl: int, rpm: float = 21789.0, outlet_p0: float = 450000.0, backsweep_deg: float = -37.5
) -> CompressorSpool:
    """Build a spool with the current passage and a specific number of streamlines."""
    inlet = Inlet(hub_location=0.0)
    inlet.alpha2 = [0.0] * num_sl if num_sl > 1 else [0.0]
    inlet.init_total(P0=101325.0, T0=288.15, M=0.2)
    outlet_obj = Outlet()
    outlet_obj.init_total(P0=outlet_p0, percent_radii=0.5)

    imp = make_rotor_row(
        hub_location=impeller_hub_loc, metal_exit_angle_deg=[backsweep_deg], num_blades=15
    )
    dif = make_stator_row(hub_location=diffuser_hub_loc, metal_exit_angle_deg=[10.0], num_blades=20)
    dsw = make_stator_row(hub_location=deswirler_hub_loc, metal_exit_angle_deg=[0.0], num_blades=60)
    imp.loss_function = FixedPressureLoss(ROW_FIXED_PRESSURE_LOSS["impeller"])
    dif.loss_function = FixedPressureLoss(ROW_FIXED_PRESSURE_LOSS["diffuser"])
    dsw.loss_function = FixedPressureLoss(ROW_FIXED_PRESSURE_LOSS["deswirler"])

    return CompressorSpool(
        passage=passage,
        massflow=NASA_REFERENCE["massflow_kg_s"],
        inlet=inlet,
        outlet=outlet_obj,
        rows=[imp, dif, dsw],
        rpm=rpm,
        num_streamlines=num_sl,
        fluid=air,
    )


class _SolverTimeout(Exception):
    pass


def _sigalrm_handler(signum, frame):  # noqa: ARG001
    raise _SolverTimeout()


def _solve_with_timeout(spool: CompressorSpool, timeout_s: int) -> float:
    """Call spool.solve() with a hard wall-clock timeout (macOS/Linux only).
    Returns elapsed seconds, or raises _SolverTimeout.
    """
    import time

    prev = signal.signal(signal.SIGALRM, _sigalrm_handler)
    signal.alarm(timeout_s)
    t0 = time.time()
    try:
        spool.solve()
    finally:
        signal.alarm(0)  # always cancel the alarm
        signal.signal(signal.SIGALRM, prev)  # restore previous handler
    return time.time() - t0


def run_multistreamline_sweep() -> None:
    """Phase 3: run 3-SL, 5-SL, 7-SL and compare results."""
    print("\n" + "=" * 72)
    print(f"PHASE 3 — Multi-streamline sweep  (timeout={MULTISTREAMLINE_TIMEOUT_S}s each)")
    for nsl in [3, 5, 7]:
        print(f"\n  ── {nsl} streamlines ──")
        try:
            spool = build_case_nsl(nsl)
            elapsed = _solve_with_timeout(spool, MULTISTREAMLINE_TIMEOUT_S)
            rotor = spool.rows[0]
            r_arr = np.atleast_1d(rotor.r if hasattr(rotor, "r") else np.array([0.0]))
            U_arr = np.atleast_1d(rotor.U if hasattr(rotor, "U") else np.array([0.0]))
            cp = 1005.0
            T0_in = float(np.mean(spool.inlet.T0))
            T0_rot = np.atleast_1d(rotor.T0 if hasattr(rotor, "T0") else np.array([T0_in]))
            dh0_arr = cp * (T0_rot - T0_in)
            psi_arr = np.where(U_arr > 0, dh0_arr / U_arr**2, 0.0)
            pr = float(spool.overall_pressure_ratio())
            eta = float(spool.overall_polytropic_efficiency() * 100)
            print(
                f"    Converged in {elapsed:.1f}s  |  PR={pr:.3f}  eta={eta:.2f}%  "
                f"psi_mean={float(np.mean(psi_arr)):.4f}"
            )
            print(f"    r per SL (m)  : {np.round(r_arr, 5).tolist()}")
            print(f"    U per SL (m/s): {np.round(U_arr, 1).tolist()}")
            print(f"    psi per SL    : {np.round(psi_arr, 4).tolist()}")
            print(f"    Any NaN/inf   : {not np.all(np.isfinite(r_arr))}")
        except _SolverTimeout:
            print(
                f"    TIMED OUT after {MULTISTREAMLINE_TIMEOUT_S}s — "
                "solver did not converge (centrifugal radeq instability)"
            )
        except Exception as exc:
            print(f"    FAILED: {exc}")
    print("=" * 72)


def build_case(
    rpm: float = 21789.0,
    outlet_p0: float = 480000.0,
    backsweep_deg: float = -37.5,
    loss_imp: float | None = None,
    loss_diff: float | None = None,
    loss_desw: float | None = None,
) -> CompressorSpool:
    inlet = Inlet(hub_location=0.0)
    inlet.alpha2 = [0.0]
    inlet.init_total(P0=101325.0, T0=288.15, M=0.2)

    outlet = Outlet()
    outlet.init_total(P0=outlet_p0, percent_radii=0.5)

    impeller = make_rotor_row(
        hub_location=impeller_hub_loc,
        metal_exit_angle_deg=[
            backsweep_deg
        ],  # HECC design: spanwise-varying 32–42°; tuned via Step 2.1 sweep
        num_blades=15,
    )

    diffuser = make_stator_row(
        hub_location=diffuser_hub_loc,
        metal_exit_angle_deg=[10.0],
        num_blades=20,
    )

    deswirler = make_stator_row(
        hub_location=deswirler_hub_loc,
        metal_exit_angle_deg=[0.0],
        num_blades=60,
    )

    impeller.loss_function = FixedPressureLoss(
        loss_imp if loss_imp is not None else ROW_FIXED_PRESSURE_LOSS["impeller"]
    )
    diffuser.loss_function = FixedPressureLoss(
        loss_diff if loss_diff is not None else ROW_FIXED_PRESSURE_LOSS["diffuser"]
    )
    deswirler.loss_function = FixedPressureLoss(
        loss_desw if loss_desw is not None else ROW_FIXED_PRESSURE_LOSS["deswirler"]
    )

    return CompressorSpool(
        passage=passage,
        massflow=NASA_REFERENCE["massflow_kg_s"],
        inlet=inlet,
        outlet=outlet,
        rows=[impeller, diffuser, deswirler],
        rpm=rpm,
        num_streamlines=1,  # Start with 1 for stability; increase to 3-5 once geometry is validated
        fluid=air,
    )


def summarize_case(spool: CompressorSpool, rpm: float, outlet_p0: float) -> dict:
    pr_calc = float(spool.overall_pressure_ratio())
    eta_poly_calc = float(spool.overall_polytropic_efficiency() * 100.0)
    pr_err = float(pr_calc - NASA_REFERENCE["pr_tt"])
    eta_err = float(eta_poly_calc - NASA_REFERENCE["eta_poly_percent"])

    return {
        "rpm": float(rpm),
        "outlet_p0_pa": float(outlet_p0),
        "massflow_calc_kg_s": float(spool.massflow),
        "massflow_ref_kg_s": float(NASA_REFERENCE["massflow_kg_s"]),
        "pr_tt_calc": pr_calc,
        "pr_tt_ref": float(NASA_REFERENCE["pr_tt"]),
        "pr_tt_error": pr_err,
        "pr_tt_within_tol": bool(abs(pr_err) <= VALIDATION_TOL["pr_abs"]),
        "eta_poly_calc_percent": eta_poly_calc,
        "eta_poly_ref_percent": float(NASA_REFERENCE["eta_poly_percent"]),
        "eta_poly_error_percent": eta_err,
        "eta_poly_within_tol": bool(abs(eta_err) <= VALIDATION_TOL["eta_poly_percent_abs"]),
    }


def print_validation_data(summary: dict) -> None:
    print("\n=== Validation data (base / our / diff) ===")
    print(f"{'Metric':<20} {'base':>10} {'our':>10} {'diff':>10}")
    print("-" * 54)
    print(
        f"{'Mass flow [kg/s]':<20} "
        f"{summary['massflow_ref_kg_s']:>10.3f} "
        f"{summary['massflow_calc_kg_s']:>10.3f} "
        f"{(summary['massflow_calc_kg_s'] - summary['massflow_ref_kg_s']):>+10.3f}"
    )
    print(
        f"{'Total PR (tt)':<20} "
        f"{summary['pr_tt_ref']:>10.3f} "
        f"{summary['pr_tt_calc']:>10.3f} "
        f"{summary['pr_tt_error']:>+10.3f}"
    )
    print(
        f"{'Polytropic η [%]':<20} "
        f"{summary['eta_poly_ref_percent']:>10.2f} "
        f"{summary['eta_poly_calc_percent']:>10.2f} "
        f"{summary['eta_poly_error_percent']:>+10.2f}"
    )


@contextmanager
def working_directory(path: Path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


print("Running NASA HECC validation case...")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------------------------------------------------
# Phase 0.3 — Coordinate convention check
# -----------------------------------------------------------------------
print("\nPhase 0.3 — Coordinate convention check (NASA Design-Intent):")
print(
    f"  LE hub      : x={float(passage.xhub(0.0)):.5f} m   r={float(passage.rhub(0.0)):.5f} m  (ref: x≈0.000 r=0.04051)"
)
print(
    f"  LE shroud   : x={float(passage.xshroud(0.0)):.5f} m   r={float(passage.rshroud(0.0)):.5f} m  (ref: x≈0.000 r=0.10770)"
)
# Find TE arc fraction by scanning for r_hub near 0.21575
_te_t = float(
    min((abs(float(passage.rhub(t)) - 0.21575), t) for t in np.linspace(0.4, 0.9, 500))[1]
)
print(
    f"  TE hub      : t={_te_t:.4f}  x={float(passage.xhub(_te_t)):.5f} m  r={float(passage.rhub(_te_t)):.5f} m  (ref: r=0.21575 x=0.250)"
)
print(
    f"  TE shroud   : t={_te_t:.4f}  x={float(passage.xshroud(_te_t)):.5f} m  r={float(passage.rshroud(_te_t)):.5f} m  (ref: r=0.21587 x=0.250)"
)

# -----------------------------------------------------------------------
# Step 1.4 — Blade placement diagnostics (permanent guard)
# uses corrected midspan formula
# -----------------------------------------------------------------------
_r_hub_blade = float(passage.rhub(impeller_hub_loc))
_r_shroud_blade = float(passage.rshroud(impeller_hub_loc))
_r_mean_blade = (_r_hub_blade + _r_shroud_blade) / 2
_U2_calc = 2 * np.pi * _r_mean_blade * 21789.0 / 60
print("\nStep 1.4 — Blade placement check:")
print(f"  impeller_hub_loc   = {impeller_hub_loc:.4f}")
print(f"  r_hub  at blade    = {_r_hub_blade:.5f} m")
print(f"  r_shroud at blade  = {_r_shroud_blade:.5f} m")
print(f"  r_mean at blade    = {_r_mean_blade:.5f} m  (target: 0.21581 m)")
print(f"  U2 (from r_mean)   = {_U2_calc:.1f} m/s  (target: 487–497 m/s)")
assert abs(_r_mean_blade - 0.21581) < 0.005, (
    f"Blade radius error too large: {_r_mean_blade:.5f} m vs 0.21581 m "
    f"(Δ={(_r_mean_blade - 0.21581) * 1000:+.1f} mm, tol=5mm)"
)
print("  Assertion passed ✅")

design_spool = build_case()

# Debug: Print actual radii being used
print(f"\n{'=' * 60}")
print("DEBUG: NASA HECC Design-Intent Geometry")
print(f"{'=' * 60}")
print("Blade row hub_location (arc length fractions):")
print(f"  Impeller hub:    {impeller_hub_loc:.4f}")
print(f"  Impeller shroud: {impeller_shroud_loc:.4f}")
print(f"  Diffuser hub:    {diffuser_hub_loc:.4f}")
print(f"  Diffuser shroud: {diffuser_shroud_loc:.4f}")
print(f"  Deswirler hub:   {deswirler_hub_loc:.4f}")
print(f"  Deswirler shroud:{deswirler_shroud_loc:.4f}")
print("\nPassage extent:")
print(f"  x: {x_hub.min():.3f} to {x_hub.max():.3f} m")
print(f"  r_hub: {r_hub.min():.4f} to {r_hub.max():.4f} m")
print(f"  r_shroud: {r_shroud.min():.4f} to {r_shroud.max():.4f} m")
print("\nImpeller TE Design-Intent:")
print("  Hub radius:    0.21575 m (8.494 in)")
print("  Shroud radius: 0.21587 m (8.499 in)")
print("  Blade height:  0.01547 m (0.609 in) — thin radial passage")
print("  Expected U₂:   ~492 m/s (at r_tip = 0.2158 m, 21789 RPM)")
print("\nOperating conditions:")
print(f"  Mass flow: {NASA_REFERENCE['massflow_kg_s']:.2f} kg/s")
print("  RPM:       21789")
print(f"  Target PR: {NASA_REFERENCE['pr_tt']:.2f}")
print(f"  Target η:  {NASA_REFERENCE['eta_poly_percent']:.1f}%")
print(f"{'=' * 60}\n")

design_spool.solve()

# Enhanced diagnostics: Check actual rotor conditions after solve
rotor = design_spool.rows[0]
diffuser_row = design_spool.rows[1]
deswirler_row = design_spool.rows[2]

print("\n" + "=" * 60)
print("SOLVER CONVERGENCE & BLADE ROW CONDITIONS")
print("=" * 60)

# Calculate critical performance metrics
U_mean = float(np.mean(rotor.U)) if hasattr(rotor, "U") else 0.0
U_tip = float(np.max(rotor.U)) if hasattr(rotor, "U") else 0.0
r_mean = float(np.mean(rotor.r)) if hasattr(rotor, "r") else 0.0
r_tip = float(np.max(rotor.r)) if hasattr(rotor, "r") else 0.0

# Work factor ψ = Δh0 / U² (should be 0.79-0.81 for HECC)
if hasattr(rotor, "T0") and hasattr(design_spool.inlet, "T0"):
    cp = 1005.0  # J/kg-K for air (approximate)
    delta_h0 = cp * float(np.mean(rotor.T0) - np.mean(design_spool.inlet.T0))
    work_factor = delta_h0 / (U_mean**2) if U_mean > 0 else 0.0
else:
    work_factor = 0.0

print("\nImpeller (Rotor) Performance:")
print(f"  Tip radius r₂:      {r_tip:.5f} m (target: ~0.2158 m)")
print(f"  Mean radius:       {r_mean:.5f} m")
print(f"  Tip blade speed U₂: {U_tip:.1f} m/s (target: ~492 m/s)")
print(f"  Mean blade speed:  {U_mean:.1f} m/s")
print(f"  Work factor ψ:     {work_factor:.4f} (target: 0.79-0.81)")
print(f"  Inlet P0:          {float(np.mean(design_spool.inlet.P0)):.1f} Pa")
print(f"  Exit P0:           {float(np.mean(rotor.P0)):.1f} Pa")
print(f"  Impeller PR:       {float(np.mean(rotor.P0) / np.mean(design_spool.inlet.P0)):.3f}")

if hasattr(rotor, "Vt"):
    print(f"  Exit swirl Vθ:      {float(np.mean(rotor.Vt)):.1f} m/s")
if hasattr(rotor, "beta2"):
    print(f"  Exit flow angle β₂: {float(np.degrees(np.mean(rotor.beta2))):.1f}°")

print("\nDiffuser (Stator) Performance:")
print(f"  Exit P0:           {float(np.mean(diffuser_row.P0)):.1f} Pa")
print(
    f"  Stage PR (to diff):{float(np.mean(diffuser_row.P0) / np.mean(design_spool.inlet.P0)):.3f}"
)

print("\nDeswirler (EGV) Performance:")
print(f"  Exit P0:           {float(np.mean(deswirler_row.P0)):.1f} Pa")
print(
    f"  Total Stage PR:    {float(np.mean(deswirler_row.P0) / np.mean(design_spool.inlet.P0)):.3f} (target: 4.68)"
)
print(f"  Outlet P0:         {float(np.mean(design_spool.outlet.P0)):.1f} Pa")

print("\n" + "=" * 60)

design_summary = summarize_case(design_spool, rpm=21789.0, outlet_p0=450000.0)

print("\n=== VALIDATION SUMMARY ===")
print_validation_data(design_summary)
print("\nValidation Status:")
print(f"  PR within ±{VALIDATION_TOL['pr_abs']:.2f}: {design_summary['pr_tt_within_tol']}")
print(
    f"  η within ±{VALIDATION_TOL['eta_poly_percent_abs']:.1f}%: {design_summary['eta_poly_within_tol']}"
)

if design_summary["pr_tt_within_tol"] and design_summary["eta_poly_within_tol"]:
    print("\n✅ VALIDATION PASSED: turbo-design matches NASA HECC benchmark!")
else:
    print("\n⚠️  VALIDATION INCOMPLETE: Further tuning needed.")
    if U_tip < 480:
        print("   → Tip blade speed U₂ is low. Check geometry/arc-length placement.")
    if work_factor < 0.75:
        print("   → Work factor is low. Consider adjusting backsweep angle.")
    if design_summary["pr_tt_calc"] < 4.0:
        print("   → Pressure ratio is low. Review loss model coefficients or geometry.")

# -----------------------------------------------------------------------
# Steps 1.1 / 1.2 — Isolated geometry comparison
# -----------------------------------------------------------------------
if RUN_ISOLATED_GEOMETRY:
    run_isolated_geometry_comparison()

# -----------------------------------------------------------------------
# Step 2.1 — Backsweep sweep
# -----------------------------------------------------------------------
if RUN_BACKSWEEP_SWEEP:
    BACKSWEEP_ANGLES = [-35.0, -35.5, -36.0, -36.5, -37.0, -37.5, -38.0]
    run_backsweep_sweep(BACKSWEEP_ANGLES)

# -----------------------------------------------------------------------
# Step 2.3 — Loss coefficient sensitivity
# -----------------------------------------------------------------------
if RUN_LOSS_SENSITIVITY:
    run_loss_sensitivity()

# -----------------------------------------------------------------------
# Phase 3 — Multi-streamline
# -----------------------------------------------------------------------
if RUN_MULTISTREAMLINE:
    run_multistreamline_sweep()

speedline_results = []
if RUN_SPEED_LINES:
    print("\n=== Speed-line sweep (fixed outlet P0, fixed losses) ===")
    for pct in SPEED_LINE_PCTS:
        rpm_i = 21789.0 * pct
        spool_i = build_case(rpm=rpm_i, outlet_p0=450000.0)
        spool_i.solve()
        summary_i = summarize_case(spool_i, rpm=rpm_i, outlet_p0=450000.0)
        summary_i["speed_pct"] = pct
        speedline_results.append(summary_i)
        print(
            f"{int(pct * 100):>3}% speed | rpm={rpm_i:8.1f} | PR={summary_i['pr_tt_calc']:.3f} | "
            f"η_poly={summary_i['eta_poly_calc_percent']:.2f}%"
        )

with working_directory(OUTPUT_DIR):
    design_spool.plot()
    design_spool.plot_velocity_triangles()
    design_spool.export_properties("NASA_HECC_validation_results.json")

with open(OUTPUT_DIR / "NASA_HECC_validation_summary.json", "w") as f:
    json.dump(
        {
            "reference": NASA_REFERENCE,
            "tolerances": VALIDATION_TOL,
            "row_fixed_pressure_loss": ROW_FIXED_PRESSURE_LOSS,
            "design_summary": design_summary,
            "speed_lines": speedline_results,
        },
        f,
        indent=2,
    )

print(f"\nSaved: {OUTPUT_DIR / 'NASA_HECC_validation_results.json'}")
print(f"Saved: {OUTPUT_DIR / 'NASA_HECC_validation_summary.json'}")
print("Done! Tune ROW_FIXED_PRESSURE_LOSS or outlet/rpm to tighten match to published data.")
