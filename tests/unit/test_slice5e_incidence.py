"""Item 5e -- the incidence loss, resurrected.

WHAT WAS WRONG
--------------
``ImpellerIncidenceConrad`` returned EXACTLY 0.0 J/kg at every operating point, forever.
Not approximately zero: identically zero, by construction. With no inducer blade-metal-
angle field on ``Impeller``, the model had to define its optimum-incidence angle as the
FLOW angle (``beta_opt := beta_1xi``), which makes ``W* == 0`` for any flow whatsoever.
``f_inc`` was a phantom parameter. The slice-5 tests "verified" the model was present by
checking its name was a key in a dict -- so they passed on a corpse.

That matters beyond bookkeeping: INCIDENCE IS WHAT MAKES EFFICIENCY ROLL OVER on a
speedline. Without it, slices 9-11 cannot produce a correct map -- eta just falls
monotonically, which is the symptom the whole centrifugal effort started from.

WHAT FIXED IT
-------------
NASA publishes no inducer blade metal angle (Table 2 gives LEAN angles, a different
quantity). But Appendix C tabulates the blade SURFACE at 11 spans, so the angle is
DERIVABLE: my_scripts/extract_hecc_blade_angles.py -> data/hecc/blade_angles.csv.
At the RMS inlet streamline (60.8% span), beta1b = 45.46 deg.

WHAT IS STILL WRONG -- READ THIS BEFORE TRUSTING THE MAGNITUDE
--------------------------------------------------------------
The loss is now alive and correctly V-shaped, and eta now peaks and rolls over. But the V
is centred at mdot ~ 6.0 kg/s, which is ~22% ABOVE the 4.927 design point. A real
impeller's shockless (minimum-incidence) point sits AT its design point -- that is what
"design" means. So the model believes HECC runs at ~8 deg of positive incidence at
design, which is not credible.

This is the SAME unresolved ~5 deg discrepancy that appears in the trailing-edge angles
(derived 28.6-37.7 deg vs NASA's stated 32-42), now with a physical consequence instead
of a paper one. Something is systematically low in the derived blade angles, or the inlet
station/Vm1 is wrong (we solve with ZERO inlet blockage, which understates Vm1 and so
overstates the flow angle). Until it is resolved, the incidence loss MAGNITUDE at design
(259.7 J/kg) is not trustworthy -- only its SHAPE is.

Reported, not tuned. Do not "fix" this by adjusting beta1b until the V lands on the
design point: that would be fitting the geometry to the answer, which is exactly the
error that made slice 5's psi gate meaningless.
"""

from __future__ import annotations

import pytest

from turbodesign.centrifugal import (
    Air,
    Impeller,
    InletState,
    MeridionalPath,
    OhLossSet,
    Stage,
    WiesnerSlip,
)
from turbodesign.centrifugal.losses import ImpellerIncidenceConrad, ImpellerLossState

R2 = 0.21581
RPM = 21789.0
MDOT_DESIGN = 4.9269
BETA1B_RMS = 45.46  # deg, data/hecc/blade_angles.csv, RMS streamline (60.8% span)
L_MAIN_M = 0.209875
L_SPLITTER_M = 0.145580


def _stage(path, beta1b=BETA1B_RMS):
    return Stage(
        path=path,
        impeller=Impeller(
            n_blades=15,
            n_splitters=15,
            backsweep_deg=-32.95,
            r_te=R2,
            splitter_le_r=0.0675,
            tip_clearance=0.000305,
            inducer_blade_angle_deg=beta1b,
            l_main_m=L_MAIN_M,
            l_splitter_m=L_SPLITTER_M,
        ),
        diffuser=None,
        slip=WiesnerSlip(),
        losses=OhLossSet(),
        fluid=Air(),
    )


@pytest.fixture(scope="module")
def path(data_dir):
    return MeridionalPath.from_csv(
        data_dir / "hecc" / "flowpath_hub.csv",
        data_dir / "hecc" / "flowpath_shroud.csv",
    )


def _dh_inc(path, mdot):
    op = _stage(path).solve(mdot=mdot, rpm=RPM, inlet=InletState(P0=101325.0, T0=288.15))
    return op.losses.internal["ImpellerIncidenceConrad"]


def test_incidence_loss_is_not_structurally_zero(path):
    """The regression that matters: it used to be 0.0 at EVERY point, by construction."""
    assert _dh_inc(path, MDOT_DESIGN) > 0.0


def test_incidence_loss_rises_on_BOTH_sides_of_its_minimum(path):
    """A V, not a slope.

    This is the property that makes eta roll over. A loss that only ever rises with
    falling flow would deepen the surge side without ever producing a peak. The minimum
    must be interior, with the loss climbing away from it in both directions.
    """
    flows = [4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0]
    dh = [_dh_inc(path, m) for m in flows]
    i_min = min(range(len(dh)), key=lambda i: dh[i])

    assert 0 < i_min < len(dh) - 1, (
        f"the incidence minimum is at the edge of the sweep (index {i_min}), so no V is "
        f"demonstrated: {list(zip(flows, [round(x, 1) for x in dh]))}"
    )
    assert dh[i_min - 1] > dh[i_min] < dh[i_min + 1], "not a strict minimum"
    # and it must climb substantially, not just wobble
    assert dh[0] > 10.0 * dh[i_min] or dh[0] > 100.0
    assert dh[-1] > 10.0 * dh[i_min] or dh[-1] > 100.0


def test_incidence_is_zero_when_the_blade_matches_the_flow(path):
    """The model's own boundary case: set the blade angle TO the relative flow angle and
    the loss must vanish. This pins the sign/datum convention -- if beta1b were measured
    from tangential rather than meridional, or with the opposite sign, this would fail.
    """
    op = _stage(path).solve(mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=101325.0, T0=288.15))
    import math

    le = op.stations.impeller_le
    beta_flow_deg = math.degrees(math.atan2(le.U, le.Vm))

    op2 = _stage(path, beta1b=beta_flow_deg).solve(
        mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=101325.0, T0=288.15)
    )
    assert op2.losses.internal["ImpellerIncidenceConrad"] == pytest.approx(0.0, abs=1e-6)


def test_a_missing_blade_angle_RAISES_rather_than_returning_zero(path):
    """The anti-defect-D guard.

    A loss model with no blade angle cannot compute incidence. It must SAY SO, not
    quietly return 0.0 -- a silent zero is indistinguishable from "no loss here", and
    that is exactly how this model stayed dead through five slices with green tests.
    """
    state = ImpellerLossState(
        fluid=Air(),
        mdot=4.9,
        omega=2281.6,
        Z=25.4,
        backsweep_deg=-32.95,
        r1h=0.0405,
        r1s=0.108,
        U1=186.0,
        Vm1=139.0,
        T1=278.5,
        rho1=1.2,
        r2=R2,
        b2=0.0155,
        tip_clearance=0.000305,
        U2=492.0,
        Cm2=110.0,
        Vt2=430.0,
        W2=200.0,
        T2=430.0,
        beta1b_deg=None,  # <-- the whole point
    )
    with pytest.raises(ValueError, match="inducer blade metal angle"):
        ImpellerIncidenceConrad().delta_h(state)


@pytest.mark.xfail(
    strict=True,
    reason=(
        "KNOWN, UNRESOLVED (item 5e, open). The incidence minimum sits at mdot ~ 6.0 "
        "kg/s, ~22% ABOVE the 4.927 design point -- i.e. the model believes HECC runs at "
        "~8 deg positive incidence at its own design point, which is not credible. A real "
        "impeller is shockless AT design. Same signature as the unresolved ~5 deg gap "
        "between the derived TE metal angles (28.6-37.7) and NASA's stated band (32-42). "
        "Candidate causes: (a) the derived beta1b is systematically low; (b) we solve with "
        "ZERO inlet blockage, understating Vm1 and so overstating the flow angle. "
        "DO NOT close this by tuning beta1b until the V lands on the design point -- that "
        "is fitting geometry to the answer, the exact error that made the psi gate "
        "meaningless. Resolve the discrepancy, then delete this marker."
    ),
)
def test_the_impeller_is_shockless_at_its_design_point(path):
    """A well-designed inducer has its minimum incidence AT the design point."""
    flows = [4.5, 4.75, MDOT_DESIGN, 5.25, 5.5, 6.0, 6.5]
    dh = [_dh_inc(path, m) for m in flows]
    i_min = min(range(len(dh)), key=lambda i: dh[i])
    assert flows[i_min] == pytest.approx(MDOT_DESIGN, rel=0.05), (
        f"incidence minimum at mdot = {flows[i_min]} vs design {MDOT_DESIGN} "
        f"({100 * (flows[i_min] / MDOT_DESIGN - 1):+.0f}%)"
    )
