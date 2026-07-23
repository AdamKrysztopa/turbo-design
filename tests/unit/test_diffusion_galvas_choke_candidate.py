"""D-GAL — Galvas (1973) THROAT-BLOCKAGE choke candidate. Guards for W3d (`plans/30`).

D-GAL (:class:`VanedDiffuserGalvasChoke`) is a THIN SUBCLASS of the control that changes
exactly one thing: the throat area continuity and the Aungier choke-onset loss see is reduced
to ``A5·(1 − B5)`` with Galvas's own 1/7-power endwall blockage. Everything else -- the four
internal losses, the Carter exit angle, the whole of ``VanedDiffuser.solve`` -- is inherited
byte-for-byte.

WHAT IS GUARDED (prereg `plans/30` §5, model-bakeoff skill §3):

1. **B5 sits inside Galvas's published ``BARR`` axis (blockage ≤ 0.12)** at the representative
   HECC diffuser-inlet state -- the candidate operates where Galvas fitted it.
2. **``A5·(1 − B5)`` < ``A5``**, so the capacity drops and CHOKE ADVANCES to a lower flow than
   the control's -- the whole point of the candidate.
3. **The control is UNCHANGED.** ``VanedDiffuser.throat_capacity`` still returns the bare-area,
   Cd = 1, no-blockage textbook value (Dixon & Hall Eq. (7.60)); D-GAL is a separate object and
   does not touch it.
"""

from __future__ import annotations


import pytest

from turbodesign.centrifugal.diffusion import VanedDiffuser, state_from_totals
from turbodesign.centrifugal.diffusion_candidates import (
    VanedDiffuserGalvasChoke,
    galvas_throat_blockage,
)
from turbodesign.centrifugal.state import Air

FLUID = Air()

# HECC vaned-diffuser geometry (NASA Appendix C, as carried by the frozen VanedDiffuser in
# my_scripts/hecc_stage.py: r3=9.1074 in, r4=11.2044 in, b=0.559 in, A5=0.005983 m2) and the
# impeller exit radius r2 = r_te (my_scripts/hecc_stage.py IMPELLER["r_te"]).
R3, R4, B_PASSAGE = 0.231331, 0.284455, 0.014199
THROAT_AREA = 0.005983
R2_IMPELLER = 0.21581
BETA_LE_DEG, BETA_TE_DEG = 79.64, 36.71
N_VANES, N_SPLITTERS = 20, 20


def hecc_inlet(P0: float = 430000.0, T0: float = 475.0):
    """A representative HECC vane-LE (Galvas station 4) state: highly swirled, subsonic
    meridionally -- the same construction the D1 candidate test uses."""
    return state_from_totals(P0=P0, T0=T0, Vm=95.0, Vt=330.0, r=R3, b=B_PASSAGE, fluid=FLUID, s=0.0)


def d0() -> VanedDiffuser:
    return VanedDiffuser(
        r3=R3,
        r4=R4,
        b=B_PASSAGE,
        n_vanes=N_VANES,
        n_splitters=N_SPLITTERS,
        beta_le_deg=BETA_LE_DEG,
        beta_te_deg=BETA_TE_DEG,
        blockage=0.031,
        throat_area=THROAT_AREA,
    )


def dgal(**overrides) -> VanedDiffuserGalvasChoke:
    kwargs = dict(
        r3=R3,
        r4=R4,
        b=B_PASSAGE,
        n_vanes=N_VANES,
        n_splitters=N_SPLITTERS,
        beta_le_deg=BETA_LE_DEG,
        beta_te_deg=BETA_TE_DEG,
        blockage=0.031,
        throat_area=THROAT_AREA,
        r2=R2_IMPELLER,
    )
    kwargs.update(overrides)
    return VanedDiffuserGalvasChoke(**kwargs)


# ------------------------------------------------------------------ (1) B5 is in Galvas's range


def test_b5_sits_inside_galvas_published_blockage_axis():
    """Galvas's BARR blockage axis runs 0.02-0.12. The derived B5 at the HECC state must sit
    inside it -- D-GAL operates where Galvas fitted his throat-blockage method."""
    inlet = hecc_inlet()
    b5 = dgal().galvas_blockage(inlet, FLUID)
    assert 0.0 < b5 <= 0.12, f"B5={b5:.4f} left Galvas's published 0.02-0.12 axis"
    # It is the published flat-plate term, recomputed independently of the method under test.
    assert b5 == pytest.approx(galvas_throat_blockage(inlet, R2_IMPELLER, FLUID), rel=1e-12)


def test_b5_varies_with_state_and_is_never_pinned():
    """B5 is a function of the LIVE state (rho, V, alpha, T). If it were constant, D-GAL would
    have a free parameter -- exactly what DO-NOT-FIT forbids."""
    hot = hecc_inlet()
    less_swirl = state_from_totals(
        P0=430000.0, T0=475.0, Vm=140.0, Vt=330.0, r=R3, b=B_PASSAGE, fluid=FLUID, s=0.0
    )
    assert dgal().galvas_blockage(hot, FLUID) != dgal().galvas_blockage(less_swirl, FLUID)


# ------------------------------------------------------------------ (2) choke advances


def test_effective_throat_area_is_smaller_than_geometric():
    """A5·(1 − B5) < A5, so the effective throat is smaller -- the reduction that advances choke."""
    inlet = hecc_inlet()
    model = dgal()
    a_eff = model.effective_throat_area(inlet, FLUID)
    assert a_eff < THROAT_AREA
    assert a_eff == pytest.approx(THROAT_AREA * (1.0 - model.galvas_blockage(inlet, FLUID)))


def test_dgal_capacity_is_below_the_control_by_exactly_one_minus_b5():
    """The blocked capacity is the control's capacity times (1 − B5): choke advances to a lower
    flow, and by exactly the blockage -- no other change to the 1-D criterion."""
    inlet = hecc_inlet()
    b5 = dgal().galvas_blockage(inlet, FLUID)
    cap0 = d0().throat_capacity(inlet, FLUID)
    cap_g = dgal().throat_capacity(inlet, FLUID)
    assert cap_g < cap0
    assert cap_g == pytest.approx(cap0 * (1.0 - b5), rel=1e-12)


def test_choke_loss_fires_earlier_than_the_control():
    """At a flow where the control's onset loss is still zero (throat comfortably open), the
    blocked throat can already be firing -- the 7th-power onset advances with the smaller area."""
    inlet = hecc_inlet()
    # A flow just below the control's capacity: the control is not yet choking here.
    mdot = 0.98 * d0().throat_capacity(inlet, FLUID)
    loss0 = d0()._choke_loss(inlet, mdot, FLUID)
    loss_g = dgal()._choke_loss(inlet, mdot, FLUID)
    assert loss_g >= loss0
    assert loss_g > 0.0


def test_r2_is_required_to_derive_b5():
    """Without r2 the blockage cannot be derived; D-GAL raises rather than silently reducing to
    the control (which would make it look like a null when it is really under-specified)."""
    inlet = hecc_inlet()
    with pytest.raises(ValueError, match="r2"):
        dgal(r2=None).throat_capacity(inlet, FLUID)


# ------------------------------------------------------------------ (3) the control is unchanged


def test_control_throat_capacity_is_the_bare_area_textbook_value():
    """D0 stays Cd = 1, NO blockage: its capacity is the plain Dixon & Hall Eq. (7.60) sonic
    capacity of the GEOMETRIC throat. Recomputed here independently of the method under test, so
    this pins 'the control is unchanged' behaviourally without a stale hand-typed float."""
    inlet = hecc_inlet()
    g = FLUID.gamma
    rho0 = inlet.P0 / (FLUID.R * inlet.T0)
    a0 = FLUID.speed_of_sound(inlet.T0)
    expected = THROAT_AREA * rho0 * a0 * (2.0 / (g + 1.0)) ** ((g + 1.0) / (2.0 * (g - 1.0)))
    assert d0().throat_capacity(inlet, FLUID) == pytest.approx(expected, rel=1e-12)


def test_dgal_inherits_the_control_solve_and_conserves_T0():
    """D-GAL reuses VanedDiffuser.solve unchanged; the stationary-row invariant (T0 conserved,
    U = 0) must still hold. A flow well below the blocked capacity so it converges."""
    inlet = hecc_inlet()
    model = dgal()
    mdot = 0.6 * model.throat_capacity(inlet, FLUID)
    out = model.solve(inlet, mdot, FLUID)
    assert out.T0 == pytest.approx(inlet.T0, rel=1e-12)
    assert out.P0 <= inlet.P0 * (1.0 + 1e-12)


def test_dgal_is_a_subclass_but_shares_only_the_intended_overrides():
    """D-GAL is DELIBERATELY a thin subclass (unlike D1). It must override exactly the throat
    methods and inherit solve, so the bake-off isolates the choke mechanism."""
    assert issubclass(VanedDiffuserGalvasChoke, VanedDiffuser)
    assert VanedDiffuserGalvasChoke.solve is VanedDiffuser.solve  # inherited, not reimplemented
    assert VanedDiffuserGalvasChoke.throat_capacity is not VanedDiffuser.throat_capacity
    assert VanedDiffuserGalvasChoke._choke_loss is not VanedDiffuser._choke_loss
