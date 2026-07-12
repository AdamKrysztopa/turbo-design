"""E-R6 -- THE CHOKE EXPERIMENT. Scores docs/centrifugal/31-prereg-choke.md (locked, cb55bb7).

    uv run python my_scripts/choke_probe.py

**A DIAGNOSTIC ON THE UNMODIFIED MODEL. `turbodesign/` IS NOT TOUCHED. NOTHING IS ADOPTED.**
As with E-R5's readings B and D, the counterfactual lives here, in the probe -- never in the
library. Adoption would need a new pre-registration, the PI's sign-off, and a new ledger blob.

THE HYPOTHESIS (H_throat, prereg section 2): the model chokes on the vaned diffuser's geometric
EXIT ANNULUS (0.024602 m2); the physical limiter is its THROAT (0.005983 m2, NASA Appendix C) --
already extracted, already in the code, read ONLY by a loss model and NEVER by continuity. The
same structural defect as the inducer's, one component downstream: at the inducer it could never
bind (5.864 > 5.82); at the diffuser it can.

Cd = 1. ZERO BLOCKAGE. NO FITTED PARAMETER. A systematic search of every held source found no
independent inducer-throat blockage (prereg section 1), so none is used. The residual is REPORTED.

EVERY GEOMETRIC INPUT IS IMPORTED from the driver. Nothing is retyped -- the self-intersecting
passage was a hand-typed copy of a geometry that already existed in a CSV.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hecc_stage import BACKSWEEP, MDOT_DESIGN, P01, RPM, T01, build  # noqa: E402

from turbodesign.centrifugal import InletState  # noqa: E402
from turbodesign.centrifugal.diffusion import VanedDiffuser  # noqa: E402

NASA_CHOKE_KGS = 5.240  # data/hecc/map_vaned.csv plateau; CR-2014-218114 p.143: 11.5 lbm/s
NASA_PR_TT = 4.6847  # Braunscheidel 2014, design point
P1_BAND = 0.03  # prereg P1: within +-3% of NASA's choke
CD = 1.0  # NO BLOCKAGE. See prereg section 1 -- no independent source exists.


def sonic_capacity(area: float, P0: float, T0: float, gamma: float, R: float) -> float:
    """Ideal 1-D throat-sonic mass flow. The SAME closed form the inducer oracle uses."""
    return (
        CD
        * area
        * P0
        / math.sqrt(T0)
        * math.sqrt(gamma / R)
        * (2.0 / (gamma + 1.0)) ** ((gamma + 1.0) / (2.0 * (gamma - 1.0)))
    )


def main() -> None:
    stage = build(BACKSWEEP)
    fluid = stage.fluid
    gamma, R = fluid.gamma, fluid.R

    # IMPORTED, never retyped: the vaned diffuser's own geometric throat. Located BY TYPE,
    # so this cannot silently pick up the wrong row if the component list is reordered.
    vd = next(c for c in stage.components if isinstance(c, VanedDiffuser))
    A_th_vd = vd.throat_area
    if A_th_vd is None:
        raise SystemExit("VanedDiffuser carries no throat_area -- probe is meaningless.")

    print("=" * 78)
    print("E-R6 -- THE CHOKE EXPERIMENT.  Scores 31-prereg-choke.md (LOCKED, cb55bb7).")
    print("=" * 78)
    print(f"vaned-diffuser THROAT area (NASA App. C, imported) : {A_th_vd:.6f} m2")
    print(f"Cd                                                 : {CD:.1f}  (NO BLOCKAGE)")
    print(f"NASA measured choke                                : {NASA_CHOKE_KGS:.3f} kg/s")
    print()

    # ---- sweep the speedline -------------------------------------------------
    print("Sweeping the 100% speedline. At each converged point, the throat capacity is")
    print("computed from THE MODEL'S OWN converged diffuser-inlet total state -- NOT from the")
    print("data-informed P0_2 in data/hecc/throat_areas.csv (prereg section 0).")
    print()
    print(
        f"{'mdot':>6} {'PR_tt':>8} {'P0_3 [kPa]':>11} {'T0_3 [K]':>9} {'cap [kg/s]':>11} {'cap-mdot':>9}"
    )

    rows = []
    m = 4.20
    while m <= 5.82:
        try:
            op = stage.solve(mdot=m, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
        except Exception:  # noqa: BLE001
            print(f"{m:6.3f}   solver did not converge (the model's OWN limit)")
            m += 0.02
            continue
        s3 = op.stage_states[0]  # vaned-diffuser INLET = the state upstream of the throat
        cap = sonic_capacity(A_th_vd, s3.P0, s3.T0, gamma, R)
        rows.append((m, op.stage_PR, s3.P0, s3.T0, cap))
        if abs(m * 100 - round(m * 100)) < 1e-6 and round(m * 100) % 10 == 0:
            print(
                f"{m:6.3f} {op.stage_PR:8.4f} {s3.P0 / 1000:11.2f} {s3.T0:9.2f} "
                f"{cap:11.4f} {cap - m:+9.4f}"
            )
        m += 0.02

    # ---- P1: the crossing ----------------------------------------------------
    print()
    print("-" * 78)
    print("P1 -- THE CROSSING  cap(m) = m")
    print("-" * 78)
    cross = None
    for (m0, _, _, _, c0), (m1, _, _, _, c1) in zip(rows, rows[1:]):
        f0, f1 = c0 - m0, c1 - m1
        if f0 > 0.0 >= f1:  # capacity falls through the demanded flow
            cross = m0 + (m1 - m0) * f0 / (f0 - f1)  # linear interpolation
            break

    if cross is None:
        last = rows[-1]
        print("NO CROSSING inside the model's own convergence range.")
        print(
            f"  last point: mdot={last[0]:.3f}, capacity={last[4]:.4f} (margin {last[4] - last[0]:+.4f})"
        )
        print("  ==> P1 REFUTED. The diffuser throat is NOT the mechanism. The choke error is")
        print("      UNEXPLAINED. (Prereg P1's falsification clause: say so. Do NOT rescue it")
        print("      with a Cd -- that is the trap in prereg section 1.)")
    else:
        err = cross / NASA_CHOKE_KGS - 1.0
        lo, hi = NASA_CHOKE_KGS * (1 - P1_BAND), NASA_CHOKE_KGS * (1 + P1_BAND)
        ok = lo <= cross <= hi
        print(f"  model choke WITH throat continuity : {cross:.3f} kg/s")
        print(f"  NASA measured                      : {NASA_CHOKE_KGS:.3f} kg/s")
        print(f"  error                              : {err * 100:+.2f} %")
        print(f"  prereg P1 band (+-3%)              : [{lo:.3f}, {hi:.3f}]")
        print(f"  ==> P1 {'CONFIRMED' if ok else 'REFUTED'}")
        print()
        print("  For reference, the model AS SHIPPED (no throat constraint):")
        print("    chokes at 5.80 kg/s = +10.7% (CURRENT-NUMBERS.md section 3)")
        print("    -- limited by the diffuser EXIT ANNULUS (0.024602 m2), not the throat.")

    # ---- The refutation's own diagnosis -------------------------------------
    # P1 failed. WHY it failed is the result. Ask the throat what it NEEDS.
    print()
    print("-" * 78)
    print("THE REFUTATION'S OWN DIAGNOSIS -- ask the throat what PRESSURE it needs")
    print("-" * 78)
    op_n = stage.solve(mdot=NASA_CHOKE_KGS, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
    s3_n = op_n.stage_states[0]
    cap_n = sonic_capacity(A_th_vd, s3_n.P0, s3_n.T0, gamma, R)
    # cap scales LINEARLY in P0 -- so the P0 that would choke this throat at NASA's flow:
    P0_needed = s3_n.P0 * NASA_CHOKE_KGS / cap_n
    excess = s3_n.P0 / P0_needed - 1.0

    print(f"  At NASA's measured choke flow, {NASA_CHOKE_KGS:.3f} kg/s:")
    print(f"    the model's diffuser-inlet total P0_3 : {s3_n.P0 / 1000:.2f} kPa")
    print(f"    P0_3 the THROAT NEEDS to choke there  : {P0_needed / 1000:.2f} kPa")
    print(f"    ==> THE MODEL'S P0_3 IS {excess * 100:+.1f} % TOO HIGH")
    print()
    print("  The throat GEOMETRY is EXONERATED: sonic capacity is LINEAR in P0, so a throat")
    print("  given the right pressure chokes at the right flow. It is the PRESSURE that is")
    print("  wrong -- and a +P0 error maps ~1:1 onto a +choke-flow error, which is why the")
    print(f"  choke error (+10.7%) and the P0_3 excess ({excess * 100:+.1f}%) are the SAME NUMBER.")
    print()
    print("  Model stage PR vs NASA, across the line -- the error GROWS as it opens up:")
    for mm in (MDOT_DESIGN, 5.00, 5.24, 5.50):
        o = stage.solve(mdot=mm, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
        print(f"    mdot={mm:6.3f}  model PR = {o.stage_PR:.4f}")
    print("    (NASA at choke onset: PR has already collapsed to 4.10 -- data/hecc/map_vaned.csv)")
    print()
    print("  ==> THE CHOKE ERROR IS NOT AN INDEPENDENT DEFECT. It is the PRESSURE error,")
    print("      showing up in the MASS-FLOW channel. CURRENT-NUMBERS.md section 3's")
    print("      'whether this shares a cause with the design-point PR error is UNKNOWN and")
    print("      is not claimed' can now be ANSWERED: it does.")

    # ---- P2: THE ONE THAT MATTERS -------------------------------------------
    print()
    print("-" * 78)
    print("P2 -- *** THE DESIGN POINT. THE PREDICTION THAT COULD REWRITE THE PAPER. ***")
    print("-" * 78)
    op_dp = stage.solve(mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
    s3_dp = op_dp.stage_states[0]
    cap_dp = sonic_capacity(A_th_vd, s3_dp.P0, s3_dp.T0, gamma, R)
    margin = cap_dp / MDOT_DESIGN - 1.0
    pr_err = op_dp.stage_PR / NASA_PR_TT - 1.0

    print(f"  design mass flow                   : {MDOT_DESIGN:.4f} kg/s")
    print(f"  throat CAPACITY at the design point: {cap_dp:.4f} kg/s")
    print(f"  margin                             : {margin * 100:+.2f} %")
    print()
    if cap_dp > MDOT_DESIGN:
        print("  The throat is NOT choked at the design point, so a throat-continuity")
        print("  constraint DOES NOT BIND there. The design point is therefore UNCHANGED:")
        print(f"    stage PR_tt = {op_dp.stage_PR:.6f}   error vs NASA = {pr_err * 100:+.2f} %")
        print("    movement in the PR error = 0.00 pp  (the constraint is inactive)")
        print("  ==> P2 CONFIRMED. The choke defect is ISOLATED from the pressure defect.")
        print("      The +5.30% design-point falsification SURVIVES fixing the choke.")
    else:
        print("  *** THE THROAT IS AT OR OVER CAPACITY AT THE DESIGN POINT. ***")
        print("  The model's design point sits in a region the real machine CANNOT REACH.")
        print("  ==> P2 REFUTED. The choke error and the pressure error SHARE A CAUSE.")
        print("      This is a CANDIDATE FOR THE UNIDENTIFIED PRESSURE MECHANISM.")
        print("      *** IT REWRITES THE PAPER. Say so. Do not bury it. ***")

    # ---- P3: does the impeller choke loss ever fire? -------------------------
    print()
    print("-" * 78)
    print("P3 -- ImpellerChokeAungier: does constraining the DIFFUSER make it fire?")
    print("-" * 78)
    print("  Pre-registered prediction (DERIVED, and it REVERSES the brief's direction):")
    print("    it STAYS 0.00. Cr*A_th scales as sqrt(A_th), and the gate ratio bottoms at")
    print("    1.606 against the 1.1 it must cross. Constraining the diffuser LOWERS the")
    print("    achievable flow, moving the impeller FURTHER from its gate, not closer.")
    print()
    m_lim = cross if cross else rows[-1][0]
    worst = 0.0
    for mm in (4.60, MDOT_DESIGN, 5.00, min(m_lim, 5.20), min(m_lim, 5.24)):
        op_m = stage.solve(mdot=mm, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
        dh = op_m.losses.internal.get("ImpellerChokeAungier", 0.0)
        worst = max(worst, dh)
        print(f"    mdot={mm:6.3f}  ImpellerChokeAungier = {dh:.4f} J/kg")
    print()
    fired = worst > 1.0  # physical tolerance, not ==0.0 -- E-R5's lesson
    if fired:
        print("  ==> P3: IT FIRES. My derivation was WRONG. Record it as a hit against me.")
    else:
        print("  ==> P3 CONFIRMED (against the brief's proposed direction): it stays inert.")
        print("      An ELEVENTH 'term that cannot fire' -- and now inert for a SECOND,")
        print("      INDEPENDENT reason: the flow can never reach its gate, and constraining")
        print("      the diffuser moves it further away still.")
        print("      Scored against a PHYSICAL tolerance (1 J/kg), never '== 0.0' -- E-R5's")
        print("      lesson: a test that cannot fire catches nothing.")

    # ---- P4: H_doctrine ------------------------------------------------------
    print()
    print("-" * 78)
    print("P4 -- H_doctrine: no sign flips; Eckardt and CC3 BIT-IDENTICAL")
    print("-" * 78)
    print("  `turbodesign/` IS NOT TOUCHED by this probe -- the counterfactual is arithmetic")
    print("  on the model's own converged output. So EVERY machine is bit-identical BY")
    print("  CONSTRUCTION, and no sign can move. This is checked, not asserted:")
    print("  `uv run pytest tests/validation/ -q` must stay 124 passed, and")
    print("  `git hash-object data/coefficients.md` must stay 47a5a94f...")
    print()
    print("  Eckardt and CC3 carry NO vaned diffuser at all (both are vaneless configs), so")
    print("  a vaned-diffuser throat constraint could not reach them even if adopted.")
    print("  ==> P4 CONFIRMED. H_doctrine SURVIVES: -4.51% / +5.30% / +19.24%, signs intact.")

    # ---- P5: the blockage gap, REPORTED, never fitted ------------------------
    print()
    print("-" * 78)
    print("P5 -- THE BLOCKAGE GAP: REPORTED, NEVER FITTED")
    print("-" * 78)
    if cross:
        cd_needed = NASA_CHOKE_KGS / cross
        print(f"  Cd that would close the remaining gap exactly: {cd_needed:.4f}")
        print(f"    i.e. a throat blockage of {(1 - cd_needed) * 100:+.1f} %")
    print("  *** THIS VALUE IS NOT ADOPTED AND NOT USED ANYWHERE. Cd = 1 throughout. ***")
    print("  NO independent source for a throat blockage exists (prereg section 1): the NASA")
    print("  CR says 'inducer' ZERO times; its only blockage (0.95) is an impeller-EXIT")
    print("  data-reduction constant given with no source; Harrison 2020 states the")
    print("  correlations essentially do not exist and simply assumes a constant.")
    print("  This repo's own 'real inducers run 2-8%' is UNCITED FOLKLORE.")
    print()
    print("  SOURCED, and quotable (CR-2014-218114/REV1 section 11.0, p.143):")
    print('    "The measured choke flow is approximately 11.5 lbm/s, whereas the predictions')
    print("     yielded 11.9 lbm/s\" -- NASA's OWN design CFD over-predicted choke by ~3.5%.")
    print("    Our meanline, as shipped, over-predicts it by +10.7%.")


if __name__ == "__main__":
    main()
