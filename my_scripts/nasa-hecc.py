# =====================================================
# NASA turbo-design — VALIDATION EXAMPLE: NASA HECC
# (Impeller + Vaned Diffuser + EGV/Deswirler)
# =====================================================

import json
from contextlib import contextmanager
from pathlib import Path
import os

import numpy as np
from cantera import Solution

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
    "massflow_kg_s": 4.54,
    "pr_tt": 4.68,
    "eta_poly_percent": 85.5,
}

VALIDATION_TOL = {
    "pr_abs": 0.2,
    "eta_poly_percent_abs": 3.0,
}

ROW_FIXED_PRESSURE_LOSS = {
    "impeller": 0.07,
    "diffuser": 0.07,
    "deswirler": 0.07,
}

RUN_SPEED_LINES = True
SPEED_LINE_PCTS = [0.70, 0.85, 1.00, 1.05]
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs" / "nasa-hecc"

# ===================================================================
# 1. MERIDIONAL GEOMETRY — scaled exactly from NASA HECC reports
# ===================================================================
# Radii from NASA/CR-2014-218114 and TM-20240003692 (Design-Intent)
r_le_hub    = 0.0405   # 1.595 in
r_le_shroud = 0.1077   # 4.240 in
r_imp_exit  = 0.2158   # 8.497 in (average)
r_diff_in   = 0.2313   # 9.108 in (diffuser LE)
r_diff_exit = 0.2845   # 11.199 in
r_egv_exit  = 0.312    # approximate stage exit (EGV turns flow axial)

# Approximate axial lengths (from typical HECC meridional plots)
L_inlet   = 0.120
L_imp     = 0.140
L_diff    = 0.110
L_egv     = 0.080

# Build hub & shroud (same style as radial_turbine-1D.ipynb)
x_in = np.linspace(0, L_inlet, 30)
hub_in = np.full_like(x_in, r_le_hub)
shroud_in = np.full_like(x_in, r_le_shroud)

x_imp = np.linspace(L_inlet, L_inlet+L_imp, 50)
frac = (x_imp - x_imp[0]) / (x_imp[-1]-x_imp[0])
r_hub_imp = r_le_hub + (r_imp_exit*0.68 - r_le_hub) * frac**1.3
r_shroud_imp = r_le_shroud + (r_imp_exit - r_le_shroud) * frac**0.9

x_diff = np.linspace(x_imp[-1], x_imp[-1]+L_diff, 40)
r_diff = np.linspace(r_imp_exit, r_diff_exit, len(x_diff))
hub_diff = r_diff * 0.92
shroud_diff = r_diff

x_egv = np.linspace(x_diff[-1], x_diff[-1]+L_egv, 30)
r_hub_egv = np.linspace(hub_diff[-1], r_egv_exit*0.96, len(x_egv))
r_shroud_egv = np.linspace(shroud_diff[-1], r_egv_exit, len(x_egv))

# Concatenate
x_hub = np.concatenate([x_in, x_imp[1:], x_diff[1:], x_egv[1:]])
r_hub = np.concatenate([hub_in, r_hub_imp[1:], hub_diff[1:], r_hub_egv[1:]])
x_shroud = x_hub.copy()
r_shroud = np.concatenate([shroud_in, r_shroud_imp[1:], shroud_diff[1:], r_shroud_egv[1:]])

# Small numerical extensions (same as official notebooks)
dx = 0.01
x_hub    = np.concatenate([[x_hub[0]-dx], x_hub, [x_hub[-1]+dx]])
r_hub    = np.concatenate([[r_hub[0]], r_hub, [r_hub[-1]]])
x_shroud = x_hub.copy()
r_shroud = np.concatenate([[r_shroud[0]], r_shroud, [r_shroud[-1]]])

passage = Passage(
    xhub=x_hub,
    rhub=r_hub,
    xshroud=x_shroud,
    rshroud=r_shroud,
    passageType=PassageType.Centrifugal,
)

def build_case(rpm: float = 21789.0, outlet_p0: float = 450000.0) -> CompressorSpool:
    inlet = Inlet(hub_location=0.0)
    inlet.alpha2 = [0.0]
    inlet.init_total(P0=101325.0, T0=288.15, M=0.2)

    outlet = Outlet()
    outlet.init_total(P0=outlet_p0, percent_radii=0.5)

    impeller = make_rotor_row(
        hub_location=(L_inlet + 0.95 * L_imp) / x_hub[-1],
        metal_exit_angle_deg=[-30.0],
        num_blades=15,
    )

    diffuser = make_stator_row(
        hub_location=(x_imp[-1] + 0.5 * L_diff) / x_hub[-1],
        metal_exit_angle_deg=[18.0],
        num_blades=20,
    )

    deswirler = make_stator_row(
        hub_location=(x_diff[-1] + 0.5 * L_egv) / x_hub[-1],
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
        num_streamlines=1,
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
design_spool.solve()
design_summary = summarize_case(design_spool, rpm=21789.0, outlet_p0=450000.0)

print("\n=== NASA HECC VALIDATION RESULTS (Original vs Calculated) ===")
print(f"Mass flow [kg/s]   : ref={design_summary['massflow_ref_kg_s']:.3f}, calc={design_summary['massflow_calc_kg_s']:.3f}")
print(f"Total PR (tt)      : ref={design_summary['pr_tt_ref']:.3f}, calc={design_summary['pr_tt_calc']:.3f}, Δ={design_summary['pr_tt_error']:+.3f}")
print(f"Polytropic η [%]   : ref={design_summary['eta_poly_ref_percent']:.2f}, calc={design_summary['eta_poly_calc_percent']:.2f}, Δ={design_summary['eta_poly_error_percent']:+.2f}")
print(f"PR within ±{VALIDATION_TOL['pr_abs']:.2f}: {design_summary['pr_tt_within_tol']}")
print(f"η within ±{VALIDATION_TOL['eta_poly_percent_abs']:.1f}%: {design_summary['eta_poly_within_tol']}")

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