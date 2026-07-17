"""The 90-degree radial-to-axial bend: invariants and analytic limits.

The bend is the stationary component that turns the flow from radial (impeller/diffuser
exit) to axial (EGV inlet / stage exit). Like every stationary component here it does NO
work (U = 0), so:

1. T0 IS CONSERVED, exactly. A bend that changes T0 is a frame error, not a loss
   (docs/PHYSICS-RULES.md rule 2).
2. LOSS-FREE MUST REDUCE TO THE ANALYTIC ANSWER. With Cf = 0 the bend must conserve
   angular momentum r*Vt EXACTLY (free vortex) and leave P0 untouched. A component that
   cannot reproduce its own analytic limit is not trustworthy with friction on.
3. FRICTION DESTROYS P0 AND REMOVES ANGULAR MOMENTUM -- never the reverse (second law).

The bend's ONLY empirical input is the skin-friction Cf, shared with the vaneless space
(Agromayor 2019 IJTPP-4-31 Eq. 21, tau_w = Cf*rho*V^2/2, annular D_h = b; Cf in the
Johnston-Dean/Dubitsky-Japikse 0.003-0.010 band). The curvature/secondary-flow loss of a
real 90-degree bend is NOT sourced in any held paper (the dedicated model is the un-held
Aungier 1993, ASME 93-GT-101) and is therefore OMITTED, not invented -- so the bend is a
friction-only lower bound on the true loss, and it is documented as such.
"""

from __future__ import annotations


import math

import pytest

from turbodesign.centrifugal.diffusion import RadialToAxialBend, state_from_totals
from turbodesign.centrifugal.state import Air

FLUID = Air()
MDOT = 4.9269

# A representative HECC vaned-diffuser exit state feeding the bend: diffused (lower V than
# the impeller exit), still swirled, comfortably subsonic. r4 = 11.2044 in, b = 0.559 in.
R_IN, B_IN = 0.284592, 0.014199
# The axial-exit annulus at the EGV inlet: r ~ 12.056 in, b ~ 0.4803 in.
R_EXIT, B_EXIT = 0.306222, 0.012200
LENGTH_M = 0.076  # meridional arc length of the 90-degree turn (order of the flowpath arc)


def bend_inlet() -> "object":
    return state_from_totals(
        P0=430000.0, T0=475.0, Vm=95.0, Vt=210.0, r=R_IN, b=B_IN, fluid=FLUID, s=0.0
    )


def test_frictionless_bend_is_a_free_vortex():
    """Cf = 0 -> r*Vt = const EXACTLY and P0 untouched, all the way around the turn.

    This is the bend's equivalent of the loss-free vaneless-space / impeller checks. The
    radius CHANGES through a bend (unlike a pure vaneless space it need not be monotone
    radial), so conserving r*Vt while r moves is the non-trivial content here.
    """
    inlet = bend_inlet()
    out = RadialToAxialBend(r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=0.0).solve(
        inlet, MDOT, FLUID
    )

    assert out.r == pytest.approx(R_EXIT, rel=1e-12), "the bend must land on its exit radius"
    assert out.r * out.Vt == pytest.approx(inlet.r * inlet.Vt, rel=1e-9), (
        "with no friction, angular momentum MUST be conserved around the turn"
    )
    assert out.P0 == pytest.approx(inlet.P0, rel=1e-9), "no friction -> no P0 loss"
    assert out.T0 == pytest.approx(inlet.T0, rel=1e-12), "a stationary row does no work"


def test_friction_removes_swirl_and_total_pressure():
    """Friction on must STRICTLY degrade the free-vortex result, in the right direction:
    it removes angular momentum and destroys P0. It can do neither in reverse (second law).
    """
    inlet = bend_inlet()
    ideal = RadialToAxialBend(r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=0.0).solve(
        inlet, MDOT, FLUID
    )
    real = RadialToAxialBend(r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=0.005).solve(
        inlet, MDOT, FLUID
    )
    assert real.r * real.Vt < ideal.r * ideal.Vt, "friction must REMOVE angular momentum"
    assert real.P0 < ideal.P0, "friction must destroy total pressure"
    assert real.T0 == pytest.approx(ideal.T0, rel=1e-12), "but it cannot change T0"


def test_the_bend_loss_is_internal_not_parasitic():
    """The bend's friction is an INTERNAL loss (add-loss-model step 1): it lowers P0 and
    leaves T0 untouched, EXACTLY. A stationary turning duct does no work; anything that
    raised T0 here would be a frame error (docs/PHYSICS-RULES.md rule 2), not a loss."""
    inlet = bend_inlet()
    out = RadialToAxialBend(r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M).solve(
        inlet, MDOT, FLUID
    )
    assert out.P0 < inlet.P0, "friction must lower P0 (the loss is not dead)"
    assert out.T0 == pytest.approx(inlet.T0, rel=1e-12), "internal loss changes NO work -> T0 fixed"
    assert out.s >= inlet.s - 1e-9, "entropy cannot fall (second law)"


def test_the_bend_converts_total_to_static_by_continuity():
    """The bend is a turning DIFFUSER, not only a loss: the meridional velocity is reset by
    continuity at the exit annulus, so total<->static tracks the real velocity change.

    Turning outward to a larger radius drops the free-vortex swirl (r*Vt = const), so the
    absolute velocity falls and dynamic head is recovered as STATIC pressure -- a
    total->static conversion, not a loss. We assert (a) continuity closes at the exit
    annulus (the bend re-areas the flow), and (b) frictionlessly the bend DIFFUSES: V down,
    static P up, at fixed P0. A pure 'apply a P0 decrement at constant velocity' model would
    get both wrong.
    """
    inlet = bend_inlet()
    area_exit = 2.0 * math.pi * R_EXIT * B_EXIT

    out = RadialToAxialBend(r_exit=R_EXIT, b_exit=B_EXIT, length_m=LENGTH_M, Cf=0.0).solve(
        inlet, MDOT, FLUID
    )
    assert out.rho * out.Vm * area_exit == pytest.approx(MDOT, rel=1e-6), (
        "continuity must close at the exit annulus -- the bend re-areas the flow"
    )
    assert out.V < inlet.V, "turning outward recovers dynamic head: absolute velocity falls"
    assert out.P > inlet.P, "the recovered dynamic head appears as STATIC pressure (P0 fixed)"
    assert out.P == pytest.approx(
        out.P0 * (out.T / out.T0) ** (FLUID.gamma / (FLUID.gamma - 1.0)), rel=1e-9
    ), "static pressure is the isentropic total->static image of the local velocity"
