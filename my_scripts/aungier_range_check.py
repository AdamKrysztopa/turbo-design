"""Aungier (1995) validity-range check -- E1/Q3.

Aungier states his validated range TWICE, verbatim (abstract and Conclusions):

    "Detailed validation of the analysis against experimental data has been
     accomplished for over a hundred stages, including stage flow coefficients
     from 0.009 to 0.15 and pressure ratios up to about 3.5."

His stage flow coefficient is defined in the Nomenclature (p.361):

    phi = mdot / (pi * rho_T0 * r2**2 * U2)

This script places our three machines on BOTH axes of that range. It imports the
frozen case constants -- it never re-types them (standing rule: NEVER duplicate
configuration; IMPORT it).

MEASURED pressure ratios come from the case modules / CURRENT-NUMBERS.md; they are
the machines' own measurands, not model output, so this script does not solve.

Run:  uv run python my_scripts/aungier_range_check.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402

R_GAS = 287.05  # J/(kg K), dry air
GAMMA = 1.4

# Aungier (1995), abstract + Conclusions -- the ONLY two numerical ranges he publishes.
PHI_MIN, PHI_MAX = 0.009, 0.15
PR_MAX = 3.5
PR_MAX_TURBO = 4.2  # "turbocharger stages ... but with test uncertainty much greater"

# Aungier's Table 1 (p.363) is the ONLY stage data he discloses: six stages, M_u 0.50-1.38.
# This is NOT a stated validity bound -- he publishes NO M_u range. It is the maximum
# rotational Mach number among the stages he actually shows. Cited as such, never as a range.
TABLE1_MU_MAX = 1.38


def phi_aungier(mdot: float, r2: float, rpm: float, pt0: float, tt0: float) -> float:
    """Aungier's stage flow coefficient, Nomenclature p.361."""
    rho_t0 = pt0 / (R_GAS * tt0)
    u2 = (rpm * math.pi / 30.0) * r2
    return mdot / (math.pi * rho_t0 * r2**2 * u2)


def main() -> None:
    # Eckardt Rotor O, the DECISIVE point (14 000 rpm, 5.31 kg/s) -- MEASURED, TM-75232.
    n_e, mdot_e, pr_e, _ = eckardt_stage.MEASURED[eckardt_stage.DECISIVE_INDEX]

    cases = [
        (
            "Eckardt Rotor O",
            mdot_e,
            eckardt_stage.R2,
            n_e,
            eckardt_stage.PT0,
            eckardt_stage.TT0,
            pr_e,
        ),
        (
            "NASA HECC",
            hecc_stage.MDOT_DESIGN,
            hecc_stage.IMPELLER["r_te"],
            hecc_stage.RPM,
            hecc_stage.P01,
            hecc_stage.T01,
            4.6847,  # measured stage PR_tt, Braunscheidel 2014 (CURRENT-NUMBERS.md S1)
        ),
        (
            "NASA CC3",
            cc3_stage.DECISIVE_MDOT_CORR,
            cc3_stage.R2,
            cc3_stage.RPM,
            101325.0,  # standard day; mdot is the CORRECTED flow
            288.15,
            4.1667,  # measured impeller PR_tt, digitized (CURRENT-NUMBERS.md S1)
        ),
    ]

    print(f"Aungier (1995) stated range:  phi = {PHI_MIN}-{PHI_MAX},  PR <= ~{PR_MAX}")
    print(f"  (turbocharger stages to PR {PR_MAX_TURBO}, 'test uncertainty much greater')\n")
    hdr = f"{'machine':<18} {'U2 [m/s]':>9} {'phi':>8} {'phi?':>6} {'PR_meas':>8} {'PR?':>5} {'M_u':>6}"
    print(hdr)
    print("-" * len(hdr))

    for name, mdot, r2, rpm, pt0, tt0, pr in cases:
        u2 = (rpm * math.pi / 30.0) * r2
        a0t = math.sqrt(GAMMA * R_GAS * tt0)
        m_u = u2 / a0t
        phi = phi_aungier(mdot, r2, rpm, pt0, tt0)
        phi_ok = "IN" if PHI_MIN <= phi <= PHI_MAX else "OUT"
        pr_ok = "IN" if pr <= PR_MAX else "OUT"
        flag = "" if m_u <= TABLE1_MU_MAX else "  (> Table 1 max)"
        print(
            f"{name:<18} {u2:>9.1f} {phi:>8.4f} {phi_ok:>6} {pr:>8.4f} {pr_ok:>5} {m_u:>6.3f}{flag}"
        )

    print(
        "\nphi is the flow-coefficient axis; PR is the pressure-ratio axis. A machine must be\n"
        "IN on BOTH to sit inside Aungier's published validation domain. M_u is shown for\n"
        f"context only -- Aungier publishes NO M_u bound; {TABLE1_MU_MAX} is merely the largest\n"
        "value among the six stages he discloses in Table 1."
    )


if __name__ == "__main__":
    main()
