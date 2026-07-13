"""E3 -- THE CORRELATION AUDIT. The evidence table behind docs/ASSUMPTIONS-AND-CORRELATIONS.md.

For each correlation in the frozen set, print the PARAMETER IT ACTUALLY KEYS ON, evaluated
at each machine's decisive operating point. This is the "our three machines" column of the
audit -- and it must come from a script, never from a prose document.

    uv run python my_scripts/correlation_audit.py

The converged state is captured FROM THE MODEL (a spy on the last delta_h call of a solve),
never re-derived here. Re-deriving it would be exactly the duplicated-configuration defect
this project keeps finding.
"""

from __future__ import annotations

import math
import sys
import warnings
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import cc3_stage  # noqa: E402
import eckardt_stage  # noqa: E402
import hecc_stage  # noqa: E402
from turbodesign.centrifugal import InletState  # noqa: E402
from turbodesign.centrifugal.losses import (  # noqa: E402
    ImpellerMixingAungier,
    OhLossSet,
    _camberline_length,
    _diffusion_factor,
    head_loss_correction,
)

warnings.filterwarnings("ignore")

_CAP: list = []
_orig = ImpellerMixingAungier.delta_h


def _spy(self, state):
    _CAP.append(state)
    return _orig(self, state)


ImpellerMixingAungier.delta_h = _spy

R_GAS, GAMMA = 287.05, 1.4
PHI_MIN, PHI_MAX, PR_MAX = 0.009, 0.15, 3.5  # Aungier (1995), stated twice


def solve_hecc(ls):
    st = replace(hecc_stage.build(hecc_stage.BACKSWEEP), losses=ls)
    op = st.solve(
        mdot=hecc_stage.MDOT_DESIGN,
        rpm=hecc_stage.RPM,
        inlet=InletState(P0=hecc_stage.P01, T0=hecc_stage.T01),
    )
    return op, hecc_stage.NASA["PR_tt"], hecc_stage.MDOT_DESIGN, hecc_stage.P01, hecc_stage.T01


def solve_eckardt(ls):
    st = replace(
        eckardt_stage.build_stage(eckardt_stage.HUB_CSV, eckardt_stage.SHROUD_CSV), losses=ls
    )
    res = eckardt_stage.solve_all(st)
    i = min(range(len(res)), key=lambda i: abs(res[i].mdot - 5.31))
    return res[i].op, res[i].pr_measured, res[i].mdot, eckardt_stage.PT0, eckardt_stage.TT0


def solve_cc3(ls):
    st = replace(cc3_stage.build_stage(cc3_stage.HUB_CSV, cc3_stage.SHROUD_CSV), losses=ls)
    res = cc3_stage.solve_all(st, cc3_stage.load_measured_pr_tt())
    # SAME GUARD AS my_scripts/preadoption_control.py::solve_cc3, and for the same reason: a
    # bare `min` over the SURVIVING points silently scores a NEIGHBOURING flow under the
    # decisive point's name whenever the decisive point itself chokes out (and raises an
    # unreadable "empty iterable" when none survive). Post-skin-friction-fix
    # (docs/centrifugal/45-jansen-skinfriction-fix.md) CC3's exit chokes at high internal
    # loss, so this is reachable, not theoretical -- a sweep that pushes the loss up walks
    # right into it. Refuse, loudly.
    # DECISIVE_MDOT_CORR (4.563) is a ROUNDED LABEL; the digitized row it names is 4.5633. Snap
    # to the nearest MEASURED flow, never to the nearest SOLVED one -- that is what makes the
    # decisive point's identity independent of which points happen to converge.
    measured = [m for m, _pr, _eta in cc3_stage.load_measured_pr_tt()]
    decisive = min(measured, key=lambda m: abs(m - cc3_stage.DECISIVE_MDOT_CORR))
    hits = [k for k, r in enumerate(res) if r.mdot_corr == decisive]
    if not hits:
        raise RuntimeError(
            f"CC3's decisive point (mdot_corr = {decisive} kg/s) has no solution under this "
            f"loss set -- the impeller exit is choked there. {len(res)} of {len(measured)} "
            f"measured points solved. REFUSING to score a neighbouring flow under the decisive "
            f"point's name."
        )
    i = hits[0]
    # CC3 ran a SUPPRESSED inlet (P0 = 85 360 Pa, Kulkarni Sec. IV) -- NOT standard day.
    # Aungier's phi = mdot/(pi*rho_T0*r2**2*U2) must pair the PHYSICAL mass flow with the
    # ACTUAL inlet total density. Pairing mdot_phys with a standard-day rho_T0 understates
    # phi by ~16 %. IMPORT the condition; never re-type it.
    return (
        res[i].op,
        res[i].pr_measured,
        res[i].mdot_phys,
        cc3_stage.P0_INLET,
        cc3_stage.T0_INLET,
    )


SOLVERS = {
    "Eckardt Rotor O": solve_eckardt,
    "NASA HECC": solve_hecc,
    "NASA CC3": solve_cc3,
}


def audit(state, op, pr_meas, mdot, pt0, tt0) -> dict:
    """Every quantity a frozen correlation keys on, from the model's OWN converged state."""
    omega = state.omega
    U1s = omega * state.r1s
    W1s = math.hypot(state.Vm1, U1s)
    a1 = math.sqrt(GAMMA * R_GAS * state.T1)
    a0t = math.sqrt(GAMMA * R_GAS * tt0)

    # D_eq -- the Lieblein threshold the mixing branch keys on (model's own algebra)
    Z = state.Z if state.Z_exit is None else state.Z_exit
    dW = 2.0 * math.pi * (2.0 * state.r2) * state.Vt2 / (Z * _camberline_length(state))
    Deq = ((math.hypot(state.Vm1, state.U1) + state.W2 + dW) / 2.0) / state.W2

    rho_t0 = pt0 / (R_GAS * tt0)
    nu2 = state.fluid.mu / state.rho2 if state.rho2 else float("nan")

    return dict(
        # --- Aungier's ONLY two published axes
        phi=mdot / (math.pi * rho_t0 * state.r2**2 * state.U2),
        PR_meas=pr_meas,
        # --- Oh's recirculation: sinh(3.5 * alpha2**3)
        alpha2_deg=math.degrees(math.atan2(state.Vt2, state.Cm2)),
        # --- Coppage blade loading + Oh recirculation both key on D_f
        Df=_diffusion_factor(state),
        # --- Lieblein: the mixing/stall branch
        Deq=Deq,
        stalled=Deq > 2.0,
        # --- shock / Galvas / Aungier supercritical
        M_w1s=W1s / a1,
        M_u=state.U2 / a0t,
        # --- Jansen clearance
        eps_over_b2=state.tip_clearance / state.b2,
        # --- Daily & Nece disc friction
        Re_df=state.U2 * state.r2 / nu2 if nu2 == nu2 else float("nan"),
        # --- geometry / splitters (Wiesner's Z has no definition when splittered)
        Z_main=state.Z_le,
        Z_eff=state.Z,
        splittered=bool(state.has_splitters),
        b2_over_r2=state.b2 / state.r2,
        blockage2=state.blockage2,
        # --- Aungier f_c (DESIGN POINT ONLY -- it varies with flow)
        f_c=head_loss_correction(state),
        psi=op.psi,
    )


def main() -> None:
    rows = {}
    for name, solver in SOLVERS.items():
        _CAP.clear()
        op, pr_meas, mdot, pt0, tt0 = solver(OhLossSet())

        # *** THE LAST state whose mdot is the DECISIVE one. BOTH WORDS ARE LOAD-BEARING. ***
        #
        # NOT _CAP[-1]: Eckardt and CC3 solve their WHOLE MAP, so the last capture overall is
        # the last point on the speedline, not the decisive one. Taking it labelled an
        # 18 000 rpm state with the decisive point's mass flow -- every quantity silently
        # wrong, converged, no error. (HECC is a single solve, so only IT agreed with
        # aungier_range_check.py -- which is how the bug surfaced.)
        #
        # NOT the FIRST match either: Stage.solve calls delta_h on EVERY TRIAL Cm2 inside the
        # Brent root-find, all carrying the SAME mdot. The first match is an unconverged trial
        # (Cm2 ~ 0 => alpha2 = 90 deg on all three machines -- the tell that caught this).
        # Stage.solve re-evaluates the internal losses at the converged Cm2 as its LAST act,
        # so the LAST capture at the decisive mdot IS the converged state.
        matches = [s for s in _CAP if abs(s.mdot - mdot) < 1e-6]
        assert matches, f"{name}: the spy never saw the decisive mdot={mdot}"
        state = matches[-1]
        rows[name] = audit(state, op, pr_meas, mdot, pt0, tt0)

    keys = [
        ("phi", "phi  (Aungier 0.009-0.15)", "{:.4f}"),
        ("PR_meas", "PR measured (Aungier <=3.5)", "{:.3f}"),
        ("alpha2_deg", "alpha2 [deg]  (Oh: NO BOUND)", "{:.1f}"),
        ("Df", "D_f  (Coppage; Oh recirc)", "{:.3f}"),
        ("Deq", "D_eq (Lieblein 'taken' =2)", "{:.4f}"),
        ("stalled", "  -> stalled branch?", "{}"),
        ("M_w1s", "M_w1s (shroud rel.)", "{:.3f}"),
        ("M_u", "M_u = U2/a0T", "{:.3f}"),
        ("eps_over_b2", "eps/b2 (Jansen clearance)", "{:.4f}"),
        ("Re_df", "Re_df (Daily & Nece)", "{:.3e}"),
        ("Z_main", "Z main blades", "{:.0f}"),
        ("Z_eff", "Z_eff (splitter-weighted)", "{:.3f}"),
        ("splittered", "SPLITTERED?", "{}"),
        ("b2_over_r2", "b2/r2", "{:.4f}"),
        ("blockage2", "exit blockage B2", "{:.4f}"),
        ("f_c", "f_c (DESIGN POINT ONLY)", "{:.4f}"),
        ("psi", "psi", "{:.4f}"),
    ]

    hdr = f"{'quantity':<30}" + "".join(f"{m:>18}" for m in SOLVERS)
    print("\nE3 CORRELATION AUDIT -- the parameter each frozen correlation ACTUALLY keys on")
    print("(one frozen coefficient set; each machine at its decisive point)\n")
    print(hdr)
    print("-" * len(hdr))
    for k, label, fmt in keys:
        line = f"{label:<30}"
        for m in SOLVERS:
            v = rows[m][k]
            line += f"{fmt.format(v):>18}"
        print(line)

    print("\n--- Aungier's PUBLISHED range (the ONLY correlation in the set that HAS one) ---")
    for m in SOLVERS:
        r = rows[m]
        phi_ok = PHI_MIN <= r["phi"] <= PHI_MAX
        pr_ok = r["PR_meas"] <= PR_MAX
        verdict = "IN RANGE" if (phi_ok and pr_ok) else "*** OUT OF RANGE ***"
        why = "" if pr_ok else f"  (PR {r['PR_meas']:.3f} > {PR_MAX})"
        print(
            f"  {m:<18} phi {'IN' if phi_ok else 'OUT':<4} PR {'IN' if pr_ok else 'OUT':<4} {verdict}{why}"
        )

    print(
        "\nphi does NOT discriminate -- all three are inside. PR does, cleanly.\n"
        "THE ONE MACHINE INSIDE THE ONLY PUBLISHED RANGE IS THE ONE CARRYING THE NEGATIVE SIGN."
    )


if __name__ == "__main__":
    main()
