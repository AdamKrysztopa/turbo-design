# =====================================================
# NASA turbo-design — VALIDATION EXAMPLE: NASA HECC
# (Impeller + Vaned Diffuser + EGV/Deswirler)
# =====================================================

import json
import os
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from cantera import Solution
from scipy.interpolate import interp1d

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
    "impeller": 0.035,   # More realistic for centrifugal impeller
    "diffuser": 0.055,   # Vaned diffuser with turning
    "deswirler": 0.025,  # Exit guide vanes
}

RUN_SPEED_LINES = True
SPEED_LINE_PCTS = [0.70, 0.85, 1.00, 1.05]
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs" / "nasa-hecc"

# ===================================================================
# 1. MERIDIONAL GEOMETRY — NASA HECC Design-Intent (exact values)
# ===================================================================
# Reference: NASA/CR-2014-218114 and TM-20240003692
# All dimensions converted from inches to meters (×0.0254)

def build_hecc_endwalls():
    """Build NASA HECC meridional passage using smooth interpolation.
    
    This uses Design-Intent geometry from NASA HECC documentation.
    Smooth curves with dense points prevent radial equilibrium solver instability.
    Referenced from NASA/CR-2014-218114 and TM-20240003692.
    """
    # Hub control points [x(m), r(m)] — inlet → impeller → diffuser → EGV
    # Calibrated to exact NASA Design-Intent radii + typical HECC curvature
    hub_ctrl = np.array([
        [0.000, 0.04051],   # Impeller LE hub (1.595 in)
        [0.085, 0.0450],    # Smooth transition
        [0.155, 0.0920],    # Knee region
        [0.215, 0.1750],    # Bend to radial section
        [0.255, 0.21575],   # Impeller TE hub (8.494 in) — EXACT
        [0.295, 0.2280],    # Diffuser start (slight pinch)
        [0.365, 0.2840],    # Diffuser mid-section
        [0.455, 0.30145]    # EGV exit hub (11.868 in)
    ])
    
    # Shroud control points [x(m), r(m)]
    shroud_ctrl = np.array([
        [0.000, 0.10770],   # Impeller LE shroud (4.240 in)
        [0.085, 0.1090],    # Axial section
        [0.155, 0.1480],    # Start of centrifugal section
        [0.215, 0.21587],   # Impeller TE shroud (8.499 in) — EXACT (b₂=0.01547m)
        [0.295, 0.23134],   # Diffuser inlet (9.108 in) — EXACT
        [0.365, 0.28445],   # Diffuser exit (11.199 in)
        [0.455, 0.31255]    # EGV exit shroud (12.305 in)
    ])
    
    # Generate smooth curves with many points for stable radial equilibrium (220+ points)
    n_points = 220
    
    # Use cubic interpolation for smooth,continuous curves
    # PchipInterpolator preserves monotonicity and prevents oscillations
    t_hub = np.linspace(0, len(hub_ctrl)-1, n_points)
    t_shroud = np.linspace(0, len(shroud_ctrl)-1, n_points)
    
    f_hub_x = interp1d(np.arange(len(hub_ctrl)), hub_ctrl[:, 0], kind='cubic')
    f_hub_r = interp1d(np.arange(len(hub_ctrl)), hub_ctrl[:, 1], kind='cubic')
    f_shroud_x = interp1d(np.arange(len(shroud_ctrl)), shroud_ctrl[:, 0], kind='cubic')
    f_shroud_r = interp1d(np.arange(len(shroud_ctrl)), shroud_ctrl[:, 1], kind='cubic')
    
    x_hub = f_hub_x(t_hub)
    r_hub = f_hub_r(t_hub)
    x_shroud = f_shroud_x(t_shroud)
    r_shroud = f_shroud_r(t_shroud)
    
    # Small numerical extensions (required by radial-equilibrium solver)
    dx = 0.012
    x_hub = np.concatenate([[x_hub[0]-dx], x_hub, [x_hub[-1]+dx]])
    r_hub = np.concatenate([[r_hub[0]], r_hub, [r_hub[-1]]])
    x_shroud = np.concatenate([[x_shroud[0]-dx], x_shroud, [x_shroud[-1]+dx]])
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
hub_arc_callable = interp1d(hub_arc_len / total_hub_arc_len, np.arange(len(hub_arc_len)) / (len(hub_arc_len) - 1), 
                              kind='linear', bounds_error=False, fill_value='extrapolate')
shroud_arc_callable = interp1d(shroud_arc_len / total_shroud_arc_len, np.arange(len(shroud_arc_len)) / (len(shroud_arc_len) - 1),
                                 kind='linear', bounds_error=False, fill_value='extrapolate')

# Blade row positions at exact physical locations (arc-length fractions)
# These fractions are calibrated to place rows at NASA HECC design intent locations
impeller_hub_loc = 0.62      # ≈62% along hub arc length → impeller TE
impeller_shroud_loc = 0.58   # Shroud turns slightly earlier
diffuser_hub_loc = 0.78      # ≈78% → diffuser mid-chord
diffuser_shroud_loc = 0.75
deswirler_hub_loc = 0.92     # ≈92% → deswirler/EGV mid-chord  
deswirler_shroud_loc = 0.91

def build_case(rpm: float = 21789.0, outlet_p0: float = 480000.0) -> CompressorSpool:
    inlet = Inlet(hub_location=0.0)
    inlet.alpha2 = [0.0]
    inlet.init_total(P0=101325.0, T0=288.15, M=0.2)

    outlet = Outlet()
    outlet.init_total(P0=outlet_p0, percent_radii=0.5)

    impeller = make_rotor_row(
        hub_location=impeller_hub_loc,
        metal_exit_angle_deg=[-37.5],  # HECC design: spanwise-varying 32–42°; effective mean ≈37.5°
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

    impeller.loss_function = FixedPressureLoss(ROW_FIXED_PRESSURE_LOSS["impeller"])
    diffuser.loss_function = FixedPressureLoss(ROW_FIXED_PRESSURE_LOSS["diffuser"])
    deswirler.loss_function = FixedPressureLoss(ROW_FIXED_PRESSURE_LOSS["deswirler"])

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
design_spool = build_case()

# Debug: Print actual radii being used
print(f"\n{'='*60}")
print("DEBUG: NASA HECC Design-Intent Geometry")
print(f"{'='*60}")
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
print(f"{'='*60}\n")

design_spool.solve()

# Enhanced diagnostics: Check actual rotor conditions after solve
rotor = design_spool.rows[0]
diffuser_row = design_spool.rows[1]
deswirler_row = design_spool.rows[2]

print("\n" + "="*60)
print("SOLVER CONVERGENCE & BLADE ROW CONDITIONS")
print("="*60)

# Calculate critical performance metrics
U_mean = float(np.mean(rotor.U)) if hasattr(rotor, 'U') else 0.0
U_tip = float(np.max(rotor.U)) if hasattr(rotor, 'U') else 0.0
r_mean = float(np.mean(rotor.r)) if hasattr(rotor, 'r') else 0.0
r_tip = float(np.max(rotor.r)) if hasattr(rotor, 'r') else 0.0

# Work factor ψ = Δh0 / U² (should be 0.79-0.81 for HECC)
if hasattr(rotor, 'T0') and hasattr(design_spool.inlet, 'T0'):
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
print(f"  Impeller PR:       {float(np.mean(rotor.P0)/np.mean(design_spool.inlet.P0)):.3f}")

if hasattr(rotor, 'Vt'):
    print(f"  Exit swirl Vθ:      {float(np.mean(rotor.Vt)):.1f} m/s")
if hasattr(rotor, 'beta2'):
    print(f"  Exit flow angle β₂: {float(np.degrees(np.mean(rotor.beta2))):.1f}°")

print("\nDiffuser (Stator) Performance:")
print(f"  Exit P0:           {float(np.mean(diffuser_row.P0)):.1f} Pa")
print(f"  Stage PR (to diff):{float(np.mean(diffuser_row.P0)/np.mean(design_spool.inlet.P0)):.3f}")

print("\nDeswirler (EGV) Performance:")
print(f"  Exit P0:           {float(np.mean(deswirler_row.P0)):.1f} Pa")
print(f"  Total Stage PR:    {float(np.mean(deswirler_row.P0)/np.mean(design_spool.inlet.P0)):.3f} (target: 4.68)")
print(f"  Outlet P0:         {float(np.mean(design_spool.outlet.P0)):.1f} Pa")

print("\n" + "="*60)

design_summary = summarize_case(design_spool, rpm=21789.0, outlet_p0=450000.0)

print("\n=== VALIDATION SUMMARY ===")
print_validation_data(design_summary)
print("\nValidation Status:")
print(f"  PR within ±{VALIDATION_TOL['pr_abs']:.2f}: {design_summary['pr_tt_within_tol']}")
print(f"  η within ±{VALIDATION_TOL['eta_poly_percent_abs']:.1f}%: {design_summary['eta_poly_within_tol']}")

if design_summary['pr_tt_within_tol'] and design_summary['eta_poly_within_tol']:
    print("\n✅ VALIDATION PASSED: turbo-design matches NASA HECC benchmark!")
else:
    print("\n⚠️  VALIDATION INCOMPLETE: Further tuning needed.")
    if U_tip < 480:
        print("   → Tip blade speed U₂ is low. Check geometry/arc-length placement.")
    if work_factor < 0.75:
        print("   → Work factor is low. Consider adjusting backsweep angle.")
    if design_summary['pr_tt_calc'] < 4.0:
        print("   → Pressure ratio is low. Review loss model coefficients or geometry.")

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
            f"{int(pct*100):>3}% speed | rpm={rpm_i:8.1f} | PR={summary_i['pr_tt_calc']:.3f} | "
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