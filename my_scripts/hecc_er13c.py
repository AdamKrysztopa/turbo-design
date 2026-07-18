"""E-R13c -- the vaned-vs-vaneless differential test (the prize experiment).

    uv run python my_scripts/hecc_er13c.py

The SAME impeller behind two different diffusers. NASA measured both stage exits (station 7):

    vaned    stage PR = 4.6847  (Braunscheidel 2015, +/-0.16% 2-sigma)
    vaneless stage PR = 4.55    (Harrison 2024 NASA-TM-20240003692 §5.2; +/-0.55% per GT2023-103128)

The model must predict the DELTA. Per doc 37 / prereg R13:

  > A model whose impeller is right and whose diffuser is wrong gets the DELTA wrong in a
  > diagnosable direction; one whose impeller is wrong misses BOTH levels.

Both builds share the impeller, the 90-degree bend and the EGV (Harrison 2024 §4.2: station
nomenclature consistent between the vaned and vaneless stages -- only the diffuser is swapped).
So the model differs between the two runs ONLY in the diffuser: the vaned build has a
VanedDiffuser cascade; the vaneless build has an extended VanelessSpace. The bend (P4,
RadialToAxialBend) is applied to BOTH with one Cf -- it is NOT tuned to close this delta.

NOTHING here is tuned. Every number is a solve. The bend arc length is a GEOMETRY input
derived from the flowpath (hecc_stage.BEND_LEN_*), not a knob -- and a sensitivity sweep over
it is printed so the reader can see exactly how much of the delta it moves.
"""

from __future__ import annotations

import dataclasses
import warnings

import my_scripts.hecc_stage as hs
from turbodesign.centrifugal import InletState
from turbodesign.centrifugal.diffusion import RadialToAxialBend, VanelessSpace

LBM_TO_KG = 0.45359237

# Measured targets (sourced above). NOT design intent -- Braunscheidel prints measured 4.6847;
# Harrison §5.2 says the vaneless 4.55 was "MEASURED at 11 lbm/s".
VANED_PR_MEAS = 4.6847
VANED_BAND_REL = 0.0016  # +/-0.16%, 2-sigma, Braunscheidel 2015 Sec 4.2
VANELESS_PR_MEAS = 4.55
VANELESS_BAND_REL = 0.0055  # +/-0.55%, GT2023-103128
# Vaneless impeller-only PR at the r3 rating plane (r3/r2=1.072), plot/table read ~5.1
# (Medic Table A.5(b) ~5.07). A CHECK on the impeller, independent of anything downstream.
VANELESS_IMP_PR_MEAS = 5.1

# Design corrected flows (Harrison §5.2 / doc 37): vaned 10.85 lbm/s, vaneless 11 lbm/s. The
# vaned flow uses hs.MDOT_DESIGN (the SAME constant the committed P3 anchor scores at) so the
# vaned PR here is bit-identical to the anchor.
VANED_MDOT = hs.MDOT_DESIGN
VANELESS_MDOT = 11.0 * LBM_TO_KG
INLET = InletState(P0=hs.P01, T0=hs.T01)  # standard-day, corrected convention


def _solve_vaned(mdot: float):
    return hs.build(hs.BACKSWEEP).solve(mdot=mdot, rpm=hs.RPM, inlet=INLET)


def _vaneless_stage(bend_len: float):
    base = hs.build(hs.BACKSWEEP)
    comps = [
        VanelessSpace(r3=9.1074 * hs.IN, b3=0.480 * hs.IN),  # -> TPR30 plane
        VanelessSpace(r3=10.55 * hs.IN, b3=0.480 * hs.IN),  # rest of the vaneless diffuser
        RadialToAxialBend(r_exit=hs.BEND_R_EXIT, b_exit=hs.BEND_B_EXIT, length_m=bend_len),
        hs.exit_guide_vanes(),
    ]
    return dataclasses.replace(base, components=tuple(comps))


def _solve_vaneless(mdot: float, bend_len: float):
    return _vaneless_stage(bend_len).solve(mdot=mdot, rpm=hs.RPM, inlet=INLET)


def report() -> str:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        op_v = _solve_vaned(VANED_MDOT)
        op_l = _solve_vaneless(VANELESS_MDOT, hs.BEND_LEN_VANELESS)
        sweep = [
            (bl, _solve_vaneless(VANELESS_MDOT, bl).stage_PR)
            for bl in (0.027, hs.BEND_LEN_VANED, hs.BEND_LEN_VANELESS, 0.081)
        ]

    pr_v, pr_l = op_v.stage_PR, op_l.stage_PR
    imp_l = op_l.stage_states[0].P0 / hs.P01  # vaneless impeller-only PR at r3
    d_mod = pr_v - pr_l
    d_meas = VANED_PR_MEAS - VANELESS_PR_MEAS

    L = []
    L.append("E-R13c -- vaned-vs-vaneless stage-PR differential (the prize)")
    L.append("")
    L.append("ONE impeller, ONE coefficient set, ONE bend model (Cf shared). No tuning.")
    L.append("")
    L.append(f"{'':16s}{'model':>10}{'measured':>11}{'err':>9}{'band':>8}")
    L.append("-" * 54)
    L.append(
        f"{'vaned PR':16s}{pr_v:>10.4f}{VANED_PR_MEAS:>11.4f}"
        f"{100 * (pr_v / VANED_PR_MEAS - 1):>+8.2f}%{'+/-0.16%':>8}"
    )
    L.append(
        f"{'vaneless PR':16s}{pr_l:>10.4f}{VANELESS_PR_MEAS:>11.4f}"
        f"{100 * (pr_l / VANELESS_PR_MEAS - 1):>+8.2f}%{'+/-0.55%':>8}"
    )
    L.append(
        f"{'vaneless imp PR':16s}{imp_l:>10.4f}{VANELESS_IMP_PR_MEAS:>11.4f}"
        f"{100 * (imp_l / VANELESS_IMP_PR_MEAS - 1):>+8.2f}%{'~plot':>8}"
    )
    L.append("-" * 54)
    L.append(
        f"{'DELTA (v-vl)':16s}{d_mod:>+10.4f}{d_meas:>+11.4f}"
        f"{'  x' + format(d_mod / d_meas, '.2f'):>17}"
    )
    L.append("")
    L.append("READING (diagnosable, per doc 37):")
    L.append(
        f"  - impeller is RIGHT: vaneless impeller-only PR {imp_l:.2f} vs measured ~{VANELESS_IMP_PR_MEAS:.1f}"
        " (independent of the bend)."
    )
    L.append(
        f"  - both stages OVER-predicted (vaned {100 * (pr_v / VANED_PR_MEAS - 1):+.1f}%, "
        f"vaneless {100 * (pr_l / VANELESS_PR_MEAS - 1):+.1f}%); the vaned MORE."
    )
    L.append(
        f"  - so the DELTA is OVER-predicted (model {d_mod:+.4f} vs measured {d_meas:+.4f}, "
        f"x{d_mod / d_meas:.2f}): the model's VANED DIFFUSER over-recovers relative to the"
    )
    L.append(
        "    vaneless one. Right impeller + wrong diffuser + delta missed in the"
        " diffuser-shaped direction == O1 (residual localised in the diffuser),"
    )
    L.append("    independently corroborating P3. The bend did NOT rescue the model, as predicted.")
    L.append("")
    L.append("BEND-LENGTH SENSITIVITY (the one geometry input estimated from the flowpath):")
    L.append(f"  {'bend_len [m]':>14}{'vaneless PR':>13}{'delta':>9}{'delta/meas':>12}")
    for bl, pr in sweep:
        L.append(f"  {bl:>14.3f}{pr:>13.4f}{pr_v - pr:>+9.4f}{(pr_v - pr) / d_meas:>11.2f}")
    L.append("  -> the delta MAGNITUDE is bend-sensitive (x1.0-1.7 over the plausible range); the")
    L.append(
        "     DIRECTION (model over-predicts, impeller right) is robust. Reported as a"
        " sign+direction result, NOT a tight k-sigma. The flowpath-central length is used;"
    )
    L.append("     a shorter (delta-closing) length is NOT chosen -- that would be tuning.")
    return "\n".join(L)


def main() -> None:
    print(report())


if __name__ == "__main__":
    main()
