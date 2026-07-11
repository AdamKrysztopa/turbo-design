"""Slice S1 (docs/centrifugal/17-tdd-plan.md) -- the camberline-length bug.

THE BUG. ``_camberline_length`` (and, before this slice, a deliberate inline duplicate
inside ``ImpellerSkinFrictionJansen``) computed its dominant term as
``phi = Vm1/U1`` = **0.759** for HECC -- the LE flow coefficient. The source (Gambini &
Vellini, *Turbomachinery: Fundamentals, Selection and Preliminary Design*, Springer
(2021), Ch. 6 -- paywalled, equation number UNVERIFIED) uses the GLOBAL flow
coefficient instead, ``phi_t = ((r1s/r2)**2 - (r1h/r2)**2) * (Vm1/U2)`` = **0.0608** for
HECC -- **12.5x smaller**. The shipped code's ``L_z = 0.580 m`` exceeds the impeller's
own diameter (``D2 = 0.432 m``): the model believed the impeller was longer than it is
wide.

THE DECISION (data/coefficients.md, docs/centrifugal/16-code-update-plan.md S1):
replace the closure with MEASURED geometry (NASA Appendix C gives it), falling back to
the CORRECTED closure only when no measurement is supplied. Two length quantities,
one bug: the through-blade length (``Impeller.l_blade_m``, feeds skin friction +
mixing) and the meridional length (``Impeller.l_main_m``, feeds leakage) are DIFFERENT
quantities that a single unsourced closure used to serve simultaneously.

REFUTED IF (docs/centrifugal/17-tdd-plan.md slice S1 / 15-experiments-prereg.md E1):
stage PR does not rise by >= 1.0 point when L~ is set to the measured blade length, or
Delta_h_sf does not fall by >= 900 J/kg. Either result would mean the loss is not
scaling as ``Delta_h_sf = 2*Cf*(L~/d_h)*W_bar**2`` requires, and the bug is not where
this slice's diagnosis says it is.
"""

from __future__ import annotations

import ast
import csv
import dataclasses
import inspect
import math
import sys
import warnings
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

from turbodesign.centrifugal import Air, InletState  # noqa: E402
from turbodesign.centrifugal.losses import (  # noqa: E402
    ImpellerLeakageAungier,
    ImpellerLossState,
    _axial_length_Lz,
    _camberline_length,
    _global_flow_coefficient,
)

# ---------------------------------------------------------------------------------
# A real, self-consistent HECC design-point operating state: LE/TE velocity triangle
# and geometry captured from a converged Stage.solve (my_scripts/hecc_stage.py's own
# machine, backsweep -36.0 deg NASA Fig 18, WiesnerSlip, OhLossSet, design mdot/rpm).
# Hardcoded here (rather than re-solving in every test) so these tests exercise the
# CLOSURE in isolation, independent of whatever the full stage solve's loss
# configuration happens to be at the time -- the numbers themselves are real, not
# invented; re-derive with:
#   uv run python -c "import sys; sys.path.insert(0,'my_scripts'); from hecc_stage \
#       import build, BACKSWEEP, MDOT_DESIGN, RPM, P01, T01; from \
#       turbodesign.centrifugal import InletState; import warnings; \
#       warnings.simplefilter('ignore'); op = build(BACKSWEEP).solve(mdot=MDOT_DESIGN, \
#       rpm=RPM, inlet=InletState(P0=P01, T0=T01)); print(op.stations.impeller_le.U, ...)"
# ---------------------------------------------------------------------------------
R1H = 0.037959334799999994
R1S = 0.10705720191138392
R2 = 0.21581
B2 = 0.015539618656433121
U1 = 183.26606553953252
VM1 = 139.06718837987157
T1 = 278.5282672219489
RHO1 = 1.12542622137953
U2 = 492.4220384078722
CM2 = 91.81813852158302
VT2 = 379.6997719089894
W2 = 145.38528098199544
T2 = 398.27068854902996
RHO2 = 2.5465574233145536
Z_EFF = 25.404764740917212
BACKSWEEP_DEG = -36.0
TIP_CLEARANCE = 0.000305
MDOT = 4.9269
OMEGA = 21789.0 * math.pi / 30.0

D2 = 2.0 * R2  # 0.43162 m -- the impeller's own exit diameter


def _hecc_state(**overrides) -> ImpellerLossState:
    base = dict(
        fluid=Air(),
        mdot=MDOT,
        omega=OMEGA,
        Z=Z_EFF,
        backsweep_deg=BACKSWEEP_DEG,
        r1h=R1H,
        r1s=R1S,
        U1=U1,
        Vm1=VM1,
        T1=T1,
        rho1=RHO1,
        r2=R2,
        b2=B2,
        tip_clearance=TIP_CLEARANCE,
        U2=U2,
        Cm2=CM2,
        Vt2=VT2,
        W2=W2,
        T2=T2,
        rho2=RHO2,
    )
    base.update(overrides)
    return ImpellerLossState(**base)


# ------------------------------------------------------------- L_z: the geometric absurdity


def test_Lz_cannot_exceed_the_impeller_diameter():
    """The falsifiable claim at the heart of this slice: the impeller cannot be longer
    (axially) than it is wide. Shipped: L_z = 0.580 m > D2 = 0.432 m. FAILS TODAY.
    """
    state = _hecc_state()
    L_z = _axial_length_Lz(state)
    assert L_z <= D2, (
        f"L_z = {L_z:.4f} m exceeds the impeller's own exit diameter D2 = {D2:.4f} m -- "
        "the model believes this impeller is longer (axially) than it is wide"
    )


def test_camberline_uses_the_global_flow_coefficient():
    """phi_t (the GLOBAL flow coefficient) must replace phi = Vm1/U1 (the LE one).

    phi_t = ((r1s/r2)**2 - (r1h/r2)**2) * (Vm1/U2) = 0.0608 for HECC (vs the shipped
    Vm1/U1 = 0.759 -- 12.5x too large). The corrected closure gives L_z ~ 0.104 m.
    """
    state = _hecc_state()

    phi_t = _global_flow_coefficient(state)
    assert phi_t == pytest.approx(0.0608, rel=0.03)

    phi_shipped = state.Vm1 / state.U1  # the BUG's flow coefficient, for comparison only
    assert phi_shipped == pytest.approx(0.759, rel=0.02)
    assert phi_shipped / phi_t == pytest.approx(12.5, rel=0.05), (
        "the whole point of this slice: the shipped flow coefficient is ~12.5x the "
        "correct (global) one"
    )

    L_z = _axial_length_Lz(state)
    assert L_z == pytest.approx(0.104, rel=0.05)


def test_the_old_flow_coefficient_form_is_unreachable():
    """No code path may return the shipped phi = Vm1/U1 form any more.

    ``_axial_length_Lz`` (the only function that computes L_z) must equal what you get
    by feeding it the GLOBAL flow coefficient, never the LE one -- checked by
    reconstructing both candidate L_z values from the closure's own published formula
    and asserting the function's return matches only the corrected candidate.
    """
    state = _hecc_state()
    r1h, r2 = state.r1h, state.r2

    def Lz_from_phi(phi: float) -> float:
        return 2.0 * r2 * (0.014 + 0.023 * r2 / r1h + 1.58 * phi)

    L_z_shipped_bug = Lz_from_phi(state.Vm1 / state.U1)
    L_z_corrected = Lz_from_phi(_global_flow_coefficient(state))

    L_z_actual = _axial_length_Lz(state)
    assert L_z_actual == pytest.approx(L_z_corrected, rel=1e-9)
    assert L_z_actual != pytest.approx(L_z_shipped_bug, rel=1e-3)


# ------------------------------------------------------------- l_blade_m: measured, not proxied


def test_blade_length_matches_nasa_appendix_c():
    """Impeller.l_blade_m (HECC) ~ 0.2925 m +- 5%, DERIVED from NASA Appendix C.

    Re-derived here independently of my_scripts/extract_hecc_blade_angles.py's own
    internals: l_blade_m = l_main_m / mean(cos(beta1b_deg)), span-averaged over the 11
    main-blade sections already published in data/hecc/blade_angles.csv (itself
    extracted from NASA/CR-2014-218114/REV1 Appendix C, Tables C.3-C.13).
    """
    L_MAIN_M = 0.209875  # span-averaged meridional camberline length, Impeller.l_main_m
    rows = list(csv.DictReader(open(REPO / "data" / "hecc" / "blade_angles.csv")))
    assert len(rows) == 11, "expected the 11 main-blade spans (0-100%, step 10%)"
    cosbar = sum(math.cos(math.radians(float(r["beta1b_deg"]))) for r in rows) / len(rows)
    derived = L_MAIN_M / cosbar

    assert derived == pytest.approx(0.2925, rel=0.05)

    from hecc_stage import IMPELLER  # my_scripts/hecc_stage.py's wired-in value

    assert "l_blade_m" in IMPELLER, (
        "my_scripts/hecc_stage.py's IMPELLER dict must supply l_blade_m -- without it "
        "skin friction and mixing fall back to the UNVERIFIED closure, not NASA's "
        "measured geometry"
    )
    assert IMPELLER["l_blade_m"] == pytest.approx(derived, rel=0.02)


# ------------------------------------------------------------- the pre-registered result


def test_skin_friction_at_hecc_design_point():
    """Delta_h_sf: 2580 J/kg (shipped) -> ~1430 J/kg, at the full HECC design point.

    REFUTED IF this does not land inside 1430 +- 150 J/kg: the loss would not be
    scaling with L~ the way Jansen's own form requires.
    """
    from hecc_stage import BACKSWEEP, MDOT_DESIGN, P01, RPM, T01, build

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        op = build(BACKSWEEP).solve(mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=P01, T0=T01))

    dh_sf = op.losses.internal["ImpellerSkinFrictionJansen"]
    assert dh_sf == pytest.approx(1430.0, abs=150.0), (
        f"Delta_h_sf = {dh_sf:.1f} J/kg -- expected ~1430 +- 150 (shipped: 2580). If "
        "this misses, the loss is not scaling as Delta_h_sf = 2*Cf*(L~/d_h)*W_bar**2 "
        "requires, and the bug is not where this slice's diagnosis says it is."
    )


# ------------------------------------------------------------- leakage: a DIFFERENT quantity


def test_leakage_uses_the_meridional_length():
    """Leakage consumes L_meridional (Impeller.l_main_m), NOT L_blade -- two DIFFERENT
    quantities (docs/centrifugal/12-model-as-implemented.md S7.2; data/coefficients.md
    closes the old "Lm := L_tilde" proxy row).

    Two things are checked, for a specific reason stated here rather than hidden: this
    module's own Aungier-leakage algebra makes ``Delta_h_lk`` EXACTLY invariant to the
    numeric value of Lm (dP_cl ~ 1/Lm, Ucl ~ Lm**-0.5, mdot_cl ~ Lm**+0.5, and their
    product in Delta_h_lk cancels Lm identically -- verified both analytically and
    numerically: Delta_h_lk is bit-identical from Lm = 0.05 m to Lm = 5.0 m). So the
    WIRING (which field leakage reads) cannot be proven by its effect on the output --
    only by source inspection, which is what the second assertion does.
    """
    base = _hecc_state()

    # 1. Leakage must be insensitive to L_blade -- proving it does not read that field.
    state_small = dataclasses.replace(base, L_blade=0.05, L_meridional=0.209875)
    state_large = dataclasses.replace(base, L_blade=9.0, L_meridional=0.209875)
    dh_small = ImpellerLeakageAungier().delta_h(state_small)
    dh_large = ImpellerLeakageAungier().delta_h(state_large)
    assert dh_small == pytest.approx(dh_large, rel=1e-9), (
        "ImpellerLeakageAungier's output must not depend on L_blade at all"
    )

    # 2. The implementation must actually read state.L_meridional (not merely tolerate
    #    it being absent) -- checked by source inspection, since Delta_h_lk's own
    #    algebra is provably invariant to Lm's numeric value (see docstring above), so
    #    no behavioural test on the RETURNED NUMBER can distinguish the source field.
    src = inspect.getsource(ImpellerLeakageAungier.delta_h)
    assert "state.L_meridional" in src, (
        "ImpellerLeakageAungier.delta_h must read state.L_meridional for its Lm -- the "
        "MERIDIONAL length, a different quantity from the through-blade L_blade that "
        "skin friction and mixing use"
    )

    # 3. And the SHARED closure skin friction/mixing call must not itself read
    #    L_meridional -- the two consumers stay on separate fields. Walk the AST (not
    #    a raw substring check) so the docstring's prose -- which necessarily discusses
    #    both field names -- cannot trip the assertion.
    tree = ast.parse(inspect.getsource(_camberline_length))
    accessed = {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute) and node.attr == "L_meridional"
    }
    assert not accessed, "_camberline_length must not read state.L_meridional"
