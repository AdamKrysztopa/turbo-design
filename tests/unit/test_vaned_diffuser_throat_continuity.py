"""W3c Task C1 -- THE DEFECT: the vaned diffuser's continuity is bracketed on the wrong area.

THE DEFECT, stated precisely. ``VanedDiffuser.solve`` (``diffusion.py``) closes continuity
with ``_vm_at_angle(P0, T0, alpha4, area4, mdot, fluid)`` where

    area4 = 2*pi*r4*b*(1 - blockage)

is the diffuser **EXIT ANNULUS**. ``_vm_at_angle`` is also the only place the row can
declare :class:`Choked` -- it raises when its bracket finds no subsonic root. So the
model's entire statement about "can this row pass this mass flow" is made at the exit
annulus.

Meanwhile ``VanedDiffuser.throat_area`` -- the minimum passage between adjacent main
vanes, and by the field's own docstring *"THE ELEMENT THAT CHOKES THE MACHINE"* -- is
populated (HECC: 0.005983 m^2, 20 passages, NASA Appendix C) and read by exactly one
thing: ``_choke_loss``, as a LOSS term. It never constrains continuity.

For HECC the two areas are:

    exit annulus  2*pi*(11.2044 in)*(0.559 in)*(1 - 0.031)  = 0.024602 m^2
    geometric throat                                         = 0.005983 m^2
                                                     ratio  = 4.11x

**So the model asks whether a passage 4.11x larger than the real minimum can pass the
flow.** It answers yes long after the throat has run out of area. That is not a modelling
choice and not a coefficient -- the code does not implement what the geometry says. It is
a category-1 DEFECT (`model-bakeoff` skill section 0) and is fixed freely.

WHAT THE FIX MAY NOT DO -- this is why these tests are shaped as they are.

  * **Cd = 1. No discharge coefficient. No throat blockage.** A ``Cd`` here has exactly
    one adjustable degree of freedom and closes the measured gap *exactly*; it is
    forbidden **by name** in ``docs/DO-NOT-FIT.md`` section 1a.
    ``test_reported_choke_mass_flow_is_the_analytic_throat_capacity`` is that guard: it
    pins the reported capacity to the textbook 1-D sonic capacity with NO free factor, so
    any Cd or blockage inserted later fails it.
    ``test_no_discharge_coefficient_field_exists`` is the same guard, structurally, so a
    future "helpful" refactor that adds the knob fails loudly rather than quietly.

  * **No coefficient is created or changed.** ``coefficients.FROZEN`` is untouched. The
    throat capacity is geometry (A_th) and thermodynamics (gamma), nothing else.

WHICH STAGNATION STATE THE THROAT CAPACITY IS EVALUATED AT, and why it is stated here.
The throat sits between LE and TE, so its true stagnation pressure is the inlet P0 less
the LE incidence loss. This fix uses the **inlet** stagnation state, for two reasons:
(a) it is the state ``_choke_loss`` already uses to build ``A*``, so the loss term and the
continuity constraint speak about the same throat instead of two different ones; and
(b) ignoring the LE loss RAISES the computed capacity, so the fix declares choke LATER
than a more complete accounting would. It therefore cannot manufacture the measured
collapse -- it errs in the direction that makes the defect fix look smaller.
"""

from __future__ import annotations

import dataclasses
import math

import pytest

from turbodesign.centrifugal.diffusion import VanedDiffuser, state_from_totals
from turbodesign.centrifugal.state import Air, Choked

FLUID = Air()
IN = 0.0254

# The real HECC vaned diffuser (my_scripts/hecc_stage.py::diffusion_system, from
# NASA/CR-2014-218114/REV1 Table 2 + Appendix C). Copied rather than imported so this
# guard states the geometry it is guarding.
R2, B2 = 0.21581, 0.015467


def hecc_vaned_diffuser(**overrides) -> VanedDiffuser:
    kwargs = dict(
        r3=9.1074 * IN,
        r4=11.2044 * IN,
        b=0.559 * IN,
        n_vanes=20,
        n_splitters=20,
        beta_le_deg=79.64,
        beta_te_deg=36.71,
        chord=2.097 * IN,
        chord_splitter=0.0358396286,
        splitter_le_r=0.248797826,
        blockage=0.031,
        throat_area=0.005983,
    )
    kwargs.update(overrides)
    return VanedDiffuser(**kwargs)


def diffuser_inlet():
    """A representative HECC diffuser-inlet state (post-vaneless-space)."""
    return state_from_totals(
        P0=520000.0, T0=475.0, Vm=110.0, Vt=440.0, r=R2, b=B2, fluid=FLUID, s=0.0
    )


def analytic_throat_capacity(inlet, area: float, fluid: Air) -> float:
    """The textbook 1-D sonic capacity of a fixed geometric area, at Cd = 1.

        mdot_max = A * rho0 * a0 * [2/(gamma+1)] ** ((gamma+1) / (2*(gamma-1)))

    NO discharge coefficient and NO blockage: those are the two knobs this whole task is
    forbidden to introduce. This is the inverse of the ``A*`` that ``_choke_loss`` already
    forms, so the loss term and the continuity constraint are the same statement about the
    same throat, read in opposite directions.
    """
    g = fluid.gamma
    rho0 = inlet.P0 / (fluid.R * inlet.T0)
    a0 = fluid.speed_of_sound(inlet.T0)
    return area * rho0 * a0 * (2.0 / (g + 1.0)) ** ((g + 1.0) / (2.0 * (g - 1.0)))


# ------------------------------------------------------- the geometry that makes it matter


def test_the_geometric_throat_is_far_tighter_than_the_exit_annulus():
    """The premise of the defect, asserted rather than asserted-in-prose.

    If these two areas were close, bracketing on the annulus would be a harmless
    approximation. They are not close.
    """
    d = hecc_vaned_diffuser()
    annulus = 2.0 * math.pi * d.r4 * d.b * (1.0 - d.blockage)
    assert d.throat_area is not None
    ratio = annulus / d.throat_area
    assert ratio > 4.0, (
        f"exit annulus {annulus:.6f} m2 vs geometric throat {d.throat_area:.6f} m2 "
        f"= {ratio:.2f}x -- if this ever falls near 1 the defect has changed character "
        f"and this whole test module must be re-read, not re-tuned."
    )


# ------------------------------------------------------- continuity is on the THROAT


def test_the_choke_names_the_throat_not_the_exit_annulus():
    """THE DEFECT TEST, part 1 -- IDENTITY. Above the throat capacity the row must declare
    :class:`Choked` **against the throat**, by name.

    Naming matters operationally, not cosmetically: a campaign that classifies rows as
    CHOKED needs to know *which element* ran out of area, and the incumbent answers
    ``area=0.024602 m2`` -- the exit annulus -- for every row it ever rejects.
    """
    d = hecc_vaned_diffuser()
    inlet = diffuser_inlet()

    with pytest.raises(Choked) as excinfo:
        d.solve(inlet, 1.05 * analytic_throat_capacity(inlet, d.throat_area, FLUID), FLUID)
    assert "throat" in str(excinfo.value).lower(), (
        "the choke must NAME the throat, so a campaign can tell a throat choke from an "
        f"annulus choke: got {excinfo.value!r}"
    )


def test_the_reported_capacity_scales_exactly_with_the_throat_area():
    """THE DEFECT TEST, part 2 -- MECHANISM. This is the test that actually separates the
    fixed model from the broken one, and it exists because the magnitudes nearly coincide.

    MEASURED ON THE INCUMBENT, before the fix, at the state above: the row first chokes at
    5.7752 kg/s while the analytic throat capacity is 5.7693 kg/s -- 0.10 % apart. That
    agreement is an ACCIDENT. The incumbent reaches it by collapsing P0 through the loss
    loop until the 4.11x-larger annulus, at alpha = 46.4 deg, happens to peak nearby; it
    is not reading the throat at all. **A defect whose magnitude is currently small is
    still a defect, and a test that only checked the number would have passed it.**

    So pin the mechanism instead. Throat capacity is ``A_th * rho0 * a0 * k(gamma)``:
    strictly LINEAR in the throat area. Halve the area, halve the capacity, exactly.
    The incumbent cannot do this -- ``throat_area`` reaches only ``_choke_loss`` there, so
    halving it moves a loss term and leaves the reported capacity essentially where it was.
    """
    inlet = diffuser_inlet()
    full = hecc_vaned_diffuser()
    half = hecc_vaned_diffuser(throat_area=full.throat_area / 2.0)

    # ONE mass flow, held FIXED across both configurations, above the FULL throat's
    # capacity so that both must choke. Varying mdot with the area is what makes this test
    # vacuous: the incumbent's annulus ceiling tracks mdot through the loss loop and then
    # scales by 0.5 too, for entirely the wrong reason.
    mdot = 1.05 * analytic_throat_capacity(inlet, full.throat_area, FLUID)

    caps = {}
    for label, d in (("full", full), ("half", half)):
        with pytest.raises(Choked) as excinfo:
            d.solve(inlet, mdot, FLUID)
        caps[label] = excinfo.value.mdot_choke

    assert caps["half"] == pytest.approx(0.5 * caps["full"], rel=1e-6), (
        f"halving the throat area moved the reported capacity {caps['full']:.4f} -> "
        f"{caps['half']:.4f} kg/s, a factor {caps['half'] / caps['full']:.4f} instead of "
        f"0.5. The capacity is therefore NOT being read from the throat, whatever number "
        f"it happens to land on."
    )


def test_reported_choke_mass_flow_is_the_analytic_throat_capacity():
    """THE Cd GUARD. The reported capacity must be the textbook 1-D sonic capacity of the
    geometric throat -- no discharge coefficient, no blockage, no fitted factor.

    A ``Cd`` inserted anywhere in the throat path shifts ``mdot_choke`` by exactly that
    factor and fails here. That is the point: ``docs/DO-NOT-FIT.md`` section 1a forbids it
    by name, and a rule that is only written down is not a guard.
    """
    d = hecc_vaned_diffuser()
    inlet = diffuser_inlet()
    expected = analytic_throat_capacity(inlet, d.throat_area, FLUID)

    with pytest.raises(Choked) as excinfo:
        d.solve(inlet, 1.05 * expected, FLUID)

    assert excinfo.value.mdot_choke == pytest.approx(expected, rel=1e-6), (
        f"throat capacity {excinfo.value.mdot_choke:.6f} kg/s vs the Cd=1 analytic "
        f"{expected:.6f} kg/s -- ratio {excinfo.value.mdot_choke / expected:.6f}. A ratio "
        f"that is not 1 IS a discharge coefficient, whatever it is called."
    )


def test_a_flow_the_throat_can_pass_still_solves():
    """The fix must constrain, not break. Below the throat capacity the row solves as
    before, and the ordinary invariants still hold."""
    d = hecc_vaned_diffuser()
    inlet = diffuser_inlet()
    mdot = 0.60 * analytic_throat_capacity(inlet, d.throat_area, FLUID)

    out = d.solve(inlet, mdot, FLUID)
    assert out.T0 == pytest.approx(inlet.T0, rel=1e-12), "stationary row: T0 is conserved"
    assert out.P0 <= inlet.P0 * (1 + 1e-12), "a loss cannot create P0"


def test_an_absent_throat_area_stays_inert():
    """``throat_area=None`` is the documented 'no throat supplied' path (debt D5) and must
    remain byte-for-byte the old behaviour -- otherwise this defect fix silently changes
    every configuration that never measured a throat."""
    d = hecc_vaned_diffuser(throat_area=None)
    inlet = diffuser_inlet()
    mdot = 1.05 * analytic_throat_capacity(inlet, 0.005983, FLUID)

    out = d.solve(inlet, mdot, FLUID)  # must NOT raise: no throat -> no throat constraint
    assert out.T0 == pytest.approx(inlet.T0, rel=1e-12)


def test_the_constraint_fires_exactly_where_aungiers_onset_variable_reaches_one():
    """The continuity constraint and ``_choke_loss`` must describe the SAME throat.

    ``_choke_loss`` already forms the 1-D critical area for this mass flow,

        A* = mdot / (rho0 * a0) * [(gamma+1)/2] ** ((gamma+1) / (2*(gamma-1)))

    and drives Aungier's onset variable ``x = 10 * (1.1 - A_th/A*)``. The throat is full
    exactly when ``A_th = A*``, i.e. at ``x = 1.0``. So the capacity used by continuity is
    not a second, independent statement about the throat -- it is the same equation read
    the other way, and this test fails if the two ever drift apart.

    That matters beyond tidiness: if the constraint fired at some ``x != 1``, the offset
    would be a free parameter in all but name.
    """
    d = hecc_vaned_diffuser()
    inlet = diffuser_inlet()
    g = FLUID.gamma
    rho0 = inlet.P0 / (FLUID.R * inlet.T0)
    a0 = FLUID.speed_of_sound(inlet.T0)

    cap = analytic_throat_capacity(inlet, d.throat_area, FLUID)
    A_star = (cap / (rho0 * a0)) * ((g + 1.0) / 2.0) ** ((g + 1.0) / (2.0 * (g - 1.0)))
    x = d.choke_onset_scale * (d.choke_onset_threshold - d.throat_area / A_star)

    assert x == pytest.approx(1.0, rel=1e-9), (
        f"at the continuity capacity Aungier's onset variable is x={x:.9f}, not 1.0. The "
        f"loss term and the continuity constraint are describing different throats."
    )


# ------------------------------------------------------- the knobs that must never appear


def test_no_discharge_coefficient_field_exists():
    """``docs/DO-NOT-FIT.md`` section 1a, enforced structurally.

    A throat discharge coefficient closes the measured Cp gap EXACTLY and is the single
    most tempting number in this task. There must be nowhere to put it.
    """
    fields = {f.name.lower() for f in dataclasses.fields(VanedDiffuser)}
    forbidden = [
        f for f in fields if ("cd" == f or "discharge" in f or ("throat" in f and "area" not in f))
    ]
    assert not forbidden, (
        f"VanedDiffuser grew {forbidden} -- a throat discharge coefficient or throat "
        f"blockage is forbidden by name (docs/DO-NOT-FIT.md section 1a). The throat is "
        f"GEOMETRY: the only legal throat field is the measured area."
    )


def test_the_throat_constraint_adds_no_frozen_coefficient():
    """Category-1 defect fixes create no coefficient. If this fix ever needs a FROZEN key
    it has stopped being a defect fix and become model selection or tuning -- and those
    are different commits under different rules (`model-bakeoff` skill section 0)."""
    from turbodesign.centrifugal.coefficients import FROZEN

    throat_keys = [k for k in FROZEN if "throat" in k.lower()]
    assert throat_keys == [], (
        f"FROZEN grew throat keys {throat_keys}. The geometric throat area is measured "
        f"geometry supplied per machine, never a frozen coefficient."
    )
