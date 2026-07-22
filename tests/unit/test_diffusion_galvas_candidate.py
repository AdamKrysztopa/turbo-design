"""D1 — Galvas (1973) vaned diffuser CANDIDATE. Build-only guards (W3c experiment E1b).

These tests were written BEFORE ``turbodesign/centrifugal/diffusion_candidates.py`` existed
and were watched to fail (import error), per `plans/32` §1 / the `model-bakeoff` skill §3.

WHAT IS BEING GUARDED, and why each one is here:

1. **The stationary-row invariants.** Identical to what
   ``tests/unit/test_diffusion_invariants.py`` asserts for the CONTROL (``VanedDiffuser``):
   T0 conserved EXACTLY, P0 never rises, entropy never falls. A candidate that cannot pass
   the control's own invariants is not a candidate.

2. **``Cp := 0`` at throat choke** — Galvas's own prescription (TN D-7487, printed p.8).

3. **The range guard PROPAGATES and NEVER CLAMPS.** `plans/29` §4.3 declared, before any
   run, that HECC's held-out 85–105 % lines will cross ``M_th = 0.8`` and LEAVE Galvas's
   table. That must surface as ``GalvasRangeError``, not as a table-edge number.

4. **D1 computes NO exit flow angle** — asserted structurally. This is the M2 defect (the
   frozen Carter exit angle, ``\DiffExitAngle``) that D1 removes BY CONSTRUCTION rather than
   by tuning. *(46.445° pre-F1; the chord fix moved it. Quote the macro, not either digit.)*

5. **An analytic limit**: at ``Cp** = 0`` the Galvas loss must equal the throat-to-exit
   kinetic-energy drop exactly, and ``dh_VD >= 0`` everywhere.

6. **The control is untouched.** D1 is a separate object; it does not subclass, wrap or
   share a method with ``VanedDiffuser``.
"""

from __future__ import annotations

import dataclasses
import math

import pytest

from turbodesign.centrifugal.diffusion import VanedDiffuser, state_from_totals
from turbodesign.centrifugal.diffusion_candidates import (
    VanedDiffuserGalvas,
    galvas_area_ratio,
    galvas_throat_blockage,
)
from turbodesign.centrifugal.galvas_tables import GalvasRangeError, cp_star_star
from turbodesign.centrifugal.state import Air

FLUID = Air()

# HECC vaned-diffuser geometry (NASA Appendix C, as already carried by the frozen
# VanedDiffuser and my_scripts/extract_hecc_throat_areas.py).
R3, R4, B_PASSAGE = 0.231331, 0.284455, 0.014199
THROAT_AREA = 0.005983

# TEST INPUTS, not machine values and not coefficients: both are interior NODES of Galvas's
# own axes (BARR = 0.08, PREC3 = AR 3.0), chosen so the table lookup is exercised well inside
# its published range. The machine's own area ratio is a GEOMETRY question flagged in the
# module docstring of diffusion_candidates.py -- it is deliberately not decided here.
TEST_BLOCKAGE = 0.08
TEST_AREA_RATIO = 3.0


def diffuser_inlet(P0: float = 430000.0, T0: float = 475.0):
    """A representative HECC vane-LE (Galvas station 4) state: highly swirled, subsonic
    meridionally. Same construction as tests/unit/test_diffusion_invariants.py."""
    return state_from_totals(P0=P0, T0=T0, Vm=95.0, Vt=330.0, r=R3, b=B_PASSAGE, fluid=FLUID, s=0.0)


def d1(**overrides) -> VanedDiffuserGalvas:
    kwargs = dict(
        r4=R4,
        b=B_PASSAGE,
        throat_area=THROAT_AREA,
        throat_blockage=TEST_BLOCKAGE,
        area_ratio=TEST_AREA_RATIO,
    )
    kwargs.update(overrides)
    return VanedDiffuserGalvas(**kwargs)


def mdot_at_throat_mach(target: float) -> float:
    """Bisect the mass flow that puts the throat at ``target`` Mach, so the range tests
    sit where they are meant to sit rather than where a hand-picked number happens to land."""
    inlet = diffuser_inlet()
    cap = d1().throat_capacity(inlet, FLUID)
    lo, hi = 1e-4, cap
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if d1().throat_state(inlet, mid, FLUID).mach < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


@pytest.fixture(scope="module")
def mdot() -> float:
    """A mass flow that lands the throat comfortably inside Galvas's table (M_th ~ 0.5)."""
    return mdot_at_throat_mach(0.5)


# ------------------------------------------------------------------ stationary invariants


def test_T0_is_conserved_exactly(mdot):
    """U = 0 -> no work -> T0 conserved. A bit-level invariant, not a tolerance
    (docs/PHYSICS-RULES.md rule 2)."""
    inlet = diffuser_inlet()
    out = d1().solve(inlet, mdot, FLUID)
    assert out.T0 == pytest.approx(inlet.T0, rel=1e-12)


def test_P0_never_rises(mdot):
    """Losses destroy P0. A diffuser cannot create it."""
    inlet = diffuser_inlet()
    out = d1().solve(inlet, mdot, FLUID)
    assert out.P0 <= inlet.P0 * (1 + 1e-12)


def test_entropy_does_not_fall(mdot):
    """Second law."""
    inlet = diffuser_inlet()
    out = d1().solve(inlet, mdot, FLUID)
    assert out.s >= inlet.s - 1e-9


def test_it_actually_diffuses(mdot):
    """Its job: trade velocity for static pressure."""
    inlet = diffuser_inlet()
    out = d1().solve(inlet, mdot, FLUID)
    assert out.P > inlet.P
    assert out.V < inlet.V


# ------------------------------------------------------------------ Galvas's Cp := 0 at choke


def test_cp_is_zero_at_throat_choke():
    """Galvas, TN D-7487 printed p.8: *"The vertical portions of the speed lines are
    approximated through the assumption of ZERO STATIC PRESSURE RECOVERY in the vaned
    diffuser for the cases of vaned diffuser choke."* Published, parameter-free."""
    inlet = diffuser_inlet()
    model = d1()
    cap = model.throat_capacity(inlet, FLUID)
    throat = model.throat_state(inlet, cap * 1.01, FLUID)
    assert throat.choked
    assert model.cp_recovery(throat) == 0.0


def test_an_unchoked_throat_reads_the_table_and_nothing_else(mdot):
    """The recovery is the TABLE's value at (M_th, blockage, AR) -- no blend, no fudge."""
    inlet = diffuser_inlet()
    model = d1()
    throat = model.throat_state(inlet, mdot, FLUID)
    assert not throat.choked
    assert model.cp_recovery(throat) == cp_star_star(throat.mach, TEST_BLOCKAGE, TEST_AREA_RATIO)


def test_solve_still_raises_choked_above_the_throat_capacity():
    """The choke CRITERION is held common with D0 (findings/30 §3): the geometric throat,
    1-D continuity, Cd = 1. D1 changes the recovery law, not the choke test."""
    from turbodesign.centrifugal.state import Choked

    inlet = diffuser_inlet()
    model = d1()
    cap = model.throat_capacity(inlet, FLUID)
    with pytest.raises(Choked):
        model.solve(inlet, cap * 1.05, FLUID)


# ------------------------------------------------------------------ range: an ERROR, not an extrapolation


def test_throat_mach_above_the_table_raises_and_does_not_clamp():
    """`plans/29` §4.3, declared BEFORE any run: the held-out 85-105 % lines cross
    M_th = 0.8 and LEAVE Galvas's table. That is a stated-limit failure, reported as one."""
    inlet = diffuser_inlet()
    model = d1()
    m_high = mdot_at_throat_mach(0.9)
    throat = model.throat_state(inlet, m_high, FLUID)
    assert throat.mach > 0.8, "fixture must actually leave the table"
    with pytest.raises(GalvasRangeError):
        model.cp_recovery(throat)
    with pytest.raises(GalvasRangeError):
        model.solve(inlet, m_high, FLUID)


def test_blockage_above_the_table_raises():
    inlet = diffuser_inlet()
    model = d1(throat_blockage=0.13)
    throat = model.throat_state(inlet, mdot_at_throat_mach(0.5), FLUID)
    with pytest.raises(GalvasRangeError):
        model.cp_recovery(throat)


def test_area_ratio_above_the_table_raises():
    inlet = diffuser_inlet()
    model = d1(area_ratio=5.5)
    throat = model.throat_state(inlet, mdot_at_throat_mach(0.5), FLUID)
    with pytest.raises(GalvasRangeError):
        model.cp_recovery(throat)


def test_the_table_edge_is_valid_but_is_never_the_out_of_range_answer():
    """AR = 5.0 is the last published column and must WORK. AR = 5.5 must RAISE -- it must
    not silently return the AR = 5.0 value, which is what clamping would do."""
    inlet = diffuser_inlet()
    m = mdot_at_throat_mach(0.5)
    edge = d1(area_ratio=5.0)
    throat = edge.throat_state(inlet, m, FLUID)
    at_edge = edge.cp_recovery(throat)
    assert 0.0 < at_edge < 1.0
    with pytest.raises(GalvasRangeError):
        d1(area_ratio=5.5).cp_recovery(d1(area_ratio=5.5).throat_state(inlet, m, FLUID))


# ------------------------------------------------------------------ D1 computes NO exit flow angle


FORBIDDEN = ("carter", "deviat", "exit_angle", "exit_flow_angle", "camber", "solidity", "slip")


def test_d1_has_no_exit_flow_angle_field_or_method():
    """THE M2 DEFECT, REMOVED BY CONSTRUCTION.

    The control freezes the diffuser exit flow angle at the TE metal angle plus Carter
    deviation (``\DiffExitAngle`` for HECC; it read 46.445 deg before W3c F1 corrected the
    vane chord, which is exactly why it is a macro). Galvas computes the exit state from ONE-DIMENSIONAL
    CONTINUITY (TN D-7487 printed p.7) and never computes an exit flow angle at all -- his
    nomenclature (p.18) carries alpha only as far as ``AL3 = alpha_4``, the vaned diffuser
    LEADING edge. There is no alpha_5 and no alpha_6.

    So this is structural, not numerical: if a future 'helpful' refactor gives D1 a
    deviation rule, D1 has stopped being D1 and this test says so.
    """
    names = {f.name for f in dataclasses.fields(VanedDiffuserGalvas)}
    names |= {n for n in dir(VanedDiffuserGalvas) if not n.startswith("__")}
    offenders = sorted(n for n in names if any(tok in n.lower() for tok in FORBIDDEN))
    assert not offenders, (
        f"D1 must compute NO exit flow angle and carry no deviation rule; found {offenders}"
    )


def test_the_exit_angle_emerges_from_continuity_alone(mdot):
    """With no angle model, the exit velocity triangle is fixed by mass conservation on TWO
    control surfaces: the channel exit area A6 (Galvas's own 1-D continuity) and the exit
    annulus 2*pi*r4*b (the surface the MERIDIONAL component crosses). At one static density
    that gives cos(alpha6) = A6/A_annulus EXACTLY -- geometry, not a deviation rule."""
    inlet = diffuser_inlet()
    model = d1()
    out = model.solve(inlet, mdot, FLUID)
    assert math.cos(out.alpha) == pytest.approx(model.exit_area / model.annulus_area, rel=1e-6)


def test_d1_is_not_the_control_and_shares_no_method_with_it():
    """The control must stay the control (`model-bakeoff` §3: 'the incumbent stays
    byte-identical. If it changes, the control is gone.')."""
    assert not issubclass(VanedDiffuserGalvas, VanedDiffuser)
    assert VanedDiffuserGalvas.solve is not VanedDiffuser.solve
    assert not hasattr(VanedDiffuserGalvas, "_cascade")


# ------------------------------------------------------------------ the loss equation


def test_the_loss_is_never_negative(mdot):
    """dh_VD = cp*T3'*[(p6/p6')^k - (p6/p5')^k] >= 0 whenever p5' >= p6', which is every
    physical case. Swept across the flow range, not asserted at one point."""
    inlet = diffuser_inlet()
    model = d1()
    # Swept ACROSS Galvas's own Mach axis, endpoints included -- 0.2 and 0.8 are as much a
    # bound as each other, and a sweep that leaves the table at either end is testing the
    # range guard, not the sign of the loss.
    for m_throat in (0.21, 0.35, 0.5, 0.65, 0.79):
        m = mdot_at_throat_mach(m_throat)
        assert model.loss(inlet, m, FLUID) >= 0.0


def test_the_loss_equals_cp_times_the_static_temperature_defect(mdot):
    """The printed two-bracket form is algebraically cp*(T6 - T6,is): T6 is the actual exit
    static temperature and T6,is the one reached isentropically from the THROAT total p5'
    down to the exit static p6. Implemented as printed; checked against the identity."""
    inlet = diffuser_inlet()
    model = d1()
    out = model.solve(inlet, mdot, FLUID)
    k = (FLUID.gamma - 1.0) / FLUID.gamma
    T6_is = inlet.T0 * (out.P / inlet.P0) ** k
    assert model.loss(inlet, mdot, FLUID) == pytest.approx(FLUID.cp * (out.T - T6_is), rel=1e-9)


# ------------------------------------------------- the TWO DERIVED INPUTS (E1b, ambiguities C/D)

BETA_TE_DEG, BLOCKAGE_GEOM, R2_IMPELLER = 36.71, 0.031, 0.21581


def test_the_area_ratio_is_the_annulus_PROJECTED_BY_THE_TE_METAL_ANGLE():
    """Ambiguity (C). ``AR = A6/A5`` with ``A6`` the CHANNEL exit, so the bare annulus is
    projected by ``cos(beta_te)``. Pure geometry -- every input is measured hardware."""
    annulus = 2 * math.pi * R4 * B_PASSAGE * (1 - BLOCKAGE_GEOM)
    ar = galvas_area_ratio(R4, B_PASSAGE, BLOCKAGE_GEOM, math.radians(BETA_TE_DEG), THROAT_AREA)
    assert ar == pytest.approx(annulus * math.cos(math.radians(BETA_TE_DEG)) / THROAT_AREA)
    # It must be SMALLER than the bare-annulus value findings/30 §1.5 used, and both sit
    # inside Galvas's 1.2-5.0 -- so the range guard cannot arbitrate between them.
    assert ar < annulus / THROAT_AREA
    assert 1.2 <= ar <= 5.0


def test_the_throat_blockage_VARIES_WITH_THE_STATE_and_is_never_pinned():
    """Ambiguity (D). ``B5`` is Galvas's own 1/7-power endwall displacement thickness on the
    vaneless spiral path, so it is a function of the LIVE state. **If this test ever passes
    with a constant, D1 has acquired a free parameter** -- the one thing the module docstring
    warns is the place a fit could be smuggled in."""
    hot = state_from_totals(
        P0=430000.0, T0=475.0, Vm=95.0, Vt=330.0, r=R3, b=B_PASSAGE, fluid=FLUID, s=0.0
    )
    less_swirl = state_from_totals(
        P0=430000.0, T0=475.0, Vm=140.0, Vt=330.0, r=R3, b=B_PASSAGE, fluid=FLUID, s=0.0
    )
    b_hot = galvas_throat_blockage(hot, R2_IMPELLER, FLUID)
    b_less = galvas_throat_blockage(less_swirl, R2_IMPELLER, FLUID)
    assert b_hot != b_less
    # Less swirl -> a SHORTER spiral path -> a thinner boundary layer -> less blockage.
    assert b_less < b_hot


def test_the_throat_blockage_is_the_published_flat_plate_law_term_for_term():
    """Reproduced independently of the implementation: delta = 0.37x/Re_x^0.2, delta* =
    delta/8 (1/7-power), B = 2 delta*/b (two endwalls), x = (r3-r2)/cos(alpha)."""
    st = state_from_totals(
        P0=430000.0, T0=475.0, Vm=95.0, Vt=330.0, r=R3, b=B_PASSAGE, fluid=FLUID, s=0.0
    )
    x = (st.r - R2_IMPELLER) / math.cos(st.alpha)
    re_x = st.rho * st.V * x / FLUID.viscosity(st.T)
    expected = 2.0 * (0.37 * x / re_x**0.2 / 8.0) / st.b
    assert galvas_throat_blockage(st, R2_IMPELLER, FLUID) == pytest.approx(expected, rel=1e-12)
    # Sutherland, not the 288.15 K constant: the vaneless space runs ~475 K.
    assert FLUID.viscosity(st.T) > FLUID.mu


def test_at_zero_recovery_the_loss_is_the_throat_to_exit_kinetic_energy_drop():
    """THE ANALYTIC LIMIT. With Cp** = 0 the exit static pressure equals the throat static
    pressure, so T6,is = T5 and

        dh_VD = cp*(T6 - T5) = (V5**2 - V6**2)/2

    -- the entire throat-to-exit kinetic-energy drop is lost. This is exactly the state
    Galvas prescribes at vaned-diffuser choke, and it is checkable in closed form.
    """
    inlet = diffuser_inlet()
    model = d1()
    m = mdot_at_throat_mach(0.5)
    throat = model.throat_state(inlet, m, FLUID)
    exit_state = model._exit_state(inlet, throat, m, FLUID, cp_recovery=0.0)
    dh = model._loss_from_states(inlet, throat, exit_state, FLUID)
    assert dh == pytest.approx(0.5 * (throat.V**2 - exit_state.V**2), rel=1e-9)
    assert dh > 0.0
