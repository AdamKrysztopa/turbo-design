"""Independent-calculation oracle for the radial-to-axial bend.

CLAUDE.md: *"Verify against an independent calculation before trusting the library."*
No held paper publishes a worked 90-degree-bend loss example (the dedicated model is the
un-held Aungier 1993), so the oracle here is a FROM-SCRATCH re-derivation of the bend's two
jobs, coded independently of ``RadialToAxialBend.solve``:

1. FRICTIONLESS the exit state is ANALYTIC -- angular momentum r*Vt is conserved and P0/T0
   are untouched, so the exit velocity triangle and statics follow in closed form (only a
   1-D continuity root remains, solved here by an independent bisection). The component must
   match it to machine precision.

2. WITH FRICTION the P0 loss and swirl decay are an ODE with no closed form; the oracle
   integrates it on a much finer grid with the midpoint rule (a different scheme from the
   component's forward-Euler), and the component at its shipped step count must agree to a
   few tenths of a percent -- proving the discretisation has converged and nothing was
   mis-transcribed.

These numbers are computed here, not recalled. If the oracle and the library disagree, one
of them is wrong and the disagreement is the finding.
"""

from __future__ import annotations

import math

import pytest

from turbodesign.centrifugal.diffusion import RadialToAxialBend, state_from_totals
from turbodesign.centrifugal.state import Air

FLUID = Air()
CP, GAMMA, R_GAS = FLUID.cp, FLUID.gamma, FLUID.R
MDOT = 4.9269

# HECC-like bend: vaned-diffuser exit (r4 = 11.2044 in, b = 0.559 in) -> EGV inlet annulus
# (r ~ 12.056 in, b ~ 0.4803 in).
R_IN, B_IN = 0.284592, 0.014199
R_EXIT, B_EXIT = 0.306222, 0.012200
LENGTH_M = 0.076
CF = 0.005
N = 50


def _inlet():
    return state_from_totals(
        P0=430000.0, T0=475.0, Vm=95.0, Vt=210.0, r=R_IN, b=B_IN, fluid=FLUID, s=0.0
    )


def _vm_from_continuity(P0, T0, Vt, area, mdot):
    """Subsonic meridional velocity satisfying rho(Vm)*Vm*area = mdot at fixed P0,T0,Vt.
    Independent bisection -- deliberately NOT the library's solver."""

    def flux(Vm):
        V2 = Vm * Vm + Vt * Vt
        T = T0 - V2 / (2.0 * CP)
        if T <= 1.0:
            return -1.0
        P = P0 * (T / T0) ** (GAMMA / (GAMMA - 1.0))
        return (P / (R_GAS * T)) * Vm * area - mdot

    lo, hi = 1e-6, math.sqrt(GAMMA * R_GAS * max(T0 - Vt * Vt / (2 * CP), 1.0))
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if flux(lo) * flux(mid) <= 0.0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def test_oracle_frictionless_exit_is_analytic():
    """Cf = 0: r*Vt is conserved and P0/T0 are fixed, so the whole exit state is closed-form
    (bar the continuity root). The component must reproduce it to machine precision."""
    inlet = _inlet()
    Vt_exit = inlet.r * inlet.Vt / R_EXIT  # angular momentum conserved, exactly
    area_exit = 2.0 * math.pi * R_EXIT * B_EXIT
    Vm_exit = _vm_from_continuity(inlet.P0, inlet.T0, Vt_exit, area_exit, MDOT)

    out = RadialToAxialBend(r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=0.0).solve(
        inlet, MDOT, FLUID
    )
    assert out.Vt == pytest.approx(Vt_exit, rel=1e-9)
    assert out.Vm == pytest.approx(Vm_exit, rel=1e-6)
    assert out.P0 == pytest.approx(inlet.P0, rel=1e-12)
    assert out.T0 == pytest.approx(inlet.T0, rel=1e-12)


def _integrate_bend_midpoint(inlet, cf, n):
    """Independent midpoint-rule integration of the bend friction ODE:

        d(r*Vt)/ds = -Cf * r * V * Vt / (b * Vm)
        dP0/ds     = -Cf * rho * V**3 / (b * Vm)

    Different quadrature from the component's forward-Euler, so agreement is evidence the
    discretisation has converged, not that two copies of one bug agree.
    """
    P0, T0 = inlet.P0, inlet.T0
    rVt = inlet.r * inlet.Vt
    ds = LENGTH_M / n

    def deriv(s, rVt_local, P0_local):
        frac = s / LENGTH_M
        r = inlet.r + (R_EXIT - inlet.r) * frac
        b = inlet.b + (B_EXIT - inlet.b) * frac
        area = 2.0 * math.pi * r * b
        Vt = rVt_local / r
        Vm = _vm_from_continuity(P0_local, T0, Vt, area, MDOT)
        V = math.hypot(Vm, Vt)
        T = T0 - V * V / (2.0 * CP)
        P = P0_local * (T / T0) ** (GAMMA / (GAMMA - 1.0))
        rho = P / (R_GAS * T)
        return (-cf * r * V * Vt / (b * Vm), -cf * rho * V**3 / (b * Vm))

    s = 0.0
    for _ in range(n):
        k1_rvt, k1_p0 = deriv(s, rVt, P0)
        mid_rvt = rVt + 0.5 * ds * k1_rvt
        mid_p0 = P0 + 0.5 * ds * k1_p0
        k2_rvt, k2_p0 = deriv(s + 0.5 * ds, mid_rvt, mid_p0)
        rVt += ds * k2_rvt
        P0 += ds * k2_p0
        s += ds
    return P0, rVt


def test_oracle_friction_loss_matches_independent_integration():
    """Transcription check: at a MATCHED (converged) step count the component's forward-Euler
    and the oracle's midpoint integration must agree tightly on BOTH the P0 loss and the
    swirl decay. Comparing at matched n isolates a formula/transcription error from the
    discretisation error the two schemes carry differently."""
    inlet = _inlet()
    n_fine = 2000
    P0_ref, rVt_ref = _integrate_bend_midpoint(inlet, CF, n_fine)

    out = RadialToAxialBend(
        r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=CF, n_steps=n_fine
    ).solve(inlet, MDOT, FLUID)

    dP0_lib = inlet.P0 - out.P0
    dP0_ref = inlet.P0 - P0_ref
    assert dP0_lib == pytest.approx(dP0_ref, rel=1e-3), (
        f"bend P0 loss {dP0_lib:.1f} Pa vs independent {dP0_ref:.1f} Pa -- a formula mismatch"
    )
    assert out.r * out.Vt == pytest.approx(rVt_ref, rel=1e-3), "swirl decay must match too"
    # And the loss is real and of a sane size: a friction-only bend here loses <~3% of P0.
    assert 0.0 < dP0_lib < 0.03 * inlet.P0


def test_oracle_shipped_step_count_is_converged():
    """Adequacy of the shipped n_steps: the forward-Euler bend at 50 steps must already be
    within 0.5% of the fine-grid answer, so the discretisation error is far below any physics
    signal it feeds (here ~0.3% of a loss that is itself ~2% of P0 -> < 0.01% of P0)."""
    inlet = _inlet()
    coarse = RadialToAxialBend(
        r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=CF, n_steps=N
    ).solve(inlet, MDOT, FLUID)
    fine = RadialToAxialBend(
        r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=CF, n_steps=4000
    ).solve(inlet, MDOT, FLUID)
    assert (inlet.P0 - coarse.P0) == pytest.approx(inlet.P0 - fine.P0, rel=5e-3)


def test_oracle_loss_grows_with_the_friction_factor_but_sub_linearly():
    """Structural check on the dissipation line. The P0 loss RISES with Cf (tau ~ Cf) but
    SUB-linearly: more friction decays the swirl faster, which lowers V downstream and hence
    the V**3 dissipation -- a real feedback, not a bug. Doubling Cf raises the loss by a
    factor in (1, 2). A ratio near 1 (loss insensitive to Cf) or >= 2 (super-linear) would
    signal a transcription error -- e.g. dropping the swirl-decay coupling, or a Cf**2."""
    inlet = _inlet()
    lo = RadialToAxialBend(r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=0.005).solve(
        inlet, MDOT, FLUID
    )
    hi = RadialToAxialBend(r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=0.010).solve(
        inlet, MDOT, FLUID
    )
    ratio = (inlet.P0 - hi.P0) / (inlet.P0 - lo.P0)
    assert 1.6 < ratio < 2.0, f"loss should grow with Cf but sub-linearly, got x{ratio:.3f}"
