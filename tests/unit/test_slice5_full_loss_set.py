"""Slice 5 -- the full loss set: Oh, Yoon & Chung (1997) + Aungier's two additions.

Slices 3-4 proved the internal/parasitic MECHANISM with one loss of each kind.
This slice supplies the MAGNITUDE.

WHY OH 1997 IS NOT ENOUGH ON ITS OWN
------------------------------------
Oh's canonical set omits a CHOKE loss and an ENTRANCE-DIFFUSION loss, which
"largely overestimates efficiency near choke" (Zhang et al. 2021, Energies 14(24)).
We validate speedlines OUT TO CHOKE in slices 9-11, so Aungier's two are not
optional here.

THE PSI MAGNITUDE GATE LIVES HERE
---------------------------------
    slip only (Euler)            psi = 0.776
    + disc friction (slice 4)    psi = 0.778
    NASA MEASURED                psi = 0.81

The residual must be supplied by the OTHER TWO parasitic terms -- recirculation and
leakage -- which exist only in this slice. Slice 4 could not reach 0.81 and correctly
did not pretend to.

ANTI-TUNING
-----------
Every coefficient is frozen at its PUBLISHED value. If psi or eta miss with published
coefficients, that is a FINDING and it gets reported. It is not licence to adjust a
number until the answer is pretty. This project has already had to kill two free knobs
(blockage=0.05, and Z_eff=22.5 which lands psi exactly on the measured value).
"""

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

R2 = 0.21581
RPM = 21789.0
MDOT = 4.9269
PSI_MEASURED = 0.81  # NASA/CR-2014-218114/REV1, Table A.4a

# Exit blade metal angle, from NASA's OWN blade coordinates (Appendix C Tables C.3-C.13),
# extracted by my_scripts/extract_hecc_blade_angles.py -> data/hecc/blade_angles.csv.
# Span-average of the camber TE angle: 28.59 deg (hub) .. 37.72 deg (shroud) -> 32.95.
#
# This REPLACES the previous -37.5, which docs/centrifugal/06-fix-plan.md:107 admits was
# the arithmetic collapse of NASA's PROSE band ("32 to 42 deg") -- a number picked from a
# range, not measured from the machine. That distinction turned out to decide the result:
# an overfitting audit showed psi is a one-parameter family in backsweep (span 0.081,
# against a gate half-width of 0.030), and that the gate passed ONLY at the unsourced
# -37.5. At the geometry the impeller actually has, the model MISSES. See below.
BACKSWEEP_FROM_GEOMETRY = -32.95

# True meridional camberline lengths, same source (splitter tables C.14-C.24). Aungier/Li's
# splitter formula calls for these; the old radial-extent proxy measured the blade from the
# shaft centerline (r=0). Numerically within 1% (Z_eff 25.31 -> 25.41), so this is a
# correctness fix, not a rescue.
L_MAIN_M = 0.209875  # 8.2628 in, span-averaged
L_SPLITTER_M = 0.145580  # 5.7315 in, span-averaged

# Inducer BLADE metal angle at the RMS inlet streamline (60.8% span), same source. This
# is the field whose absence made ImpellerIncidenceConrad return EXACTLY ZERO at every
# operating point -- with no blade angle, beta_opt had to be defined as the flow angle,
# so W* == 0 identically. Item 5e. Not tabulated by NASA (Table 2 gives only LEAN
# angles); derived from the blade coordinates.
BETA1B_RMS = 45.46


@pytest.fixture(scope="module")
def path(data_dir):
    return MeridionalPath.from_csv(
        data_dir / "hecc" / "flowpath_hub.csv",
        data_dir / "hecc" / "flowpath_shroud.csv",
    )


@pytest.fixture(scope="module")
def op(path):
    """HECC design point, full Oh-1997 loss set, PUBLISHED coefficients."""
    stage = Stage(
        path=path,
        impeller=Impeller(
            n_blades=15,
            n_splitters=15,
            backsweep_deg=BACKSWEEP_FROM_GEOMETRY,  # measured, NOT picked from a band
            r_te=R2,
            splitter_le_r=0.0675,
            tip_clearance=0.000305,  # 0.012 in, NASA Table 1
            inducer_blade_angle_deg=BETA1B_RMS,
            l_main_m=L_MAIN_M,
            l_splitter_m=L_SPLITTER_M,
        ),
        diffuser=None,
        slip=WiesnerSlip(),
        losses=OhLossSet(),
        fluid=Air(),
    )
    return stage.solve(mdot=MDOT, rpm=RPM, inlet=InletState(P0=101325.0, T0=288.15))


# ------------------------------------------------------- THE PSI MAGNITUDE GATE


@pytest.mark.xfail(
    strict=True,
    reason=(
        "THE MODEL MISSES, AND THAT IS THE HONEST RESULT. At the backsweep the impeller "
        "ACTUALLY HAS (-32.95 deg, from NASA's own Appendix C blade coordinates), psi ~ "
        "0.85 against a measured 0.81 -- a miss of ~0.04 on a +-0.03 gate. This test was "
        "GREEN until 2026-07-11 only because backsweep was set to -37.5, which "
        "docs/centrifugal/06-fix-plan.md:107 admits is the arithmetic collapse of NASA's "
        "PROSE band, not a measurement. An overfitting audit showed psi is a "
        "one-parameter family in backsweep (span 0.081 vs a gate half-width of 0.030), "
        "so the old pass was evidence about a number we chose, not about the physics. "
        "docs/PHYSICS-RULES.md: 'Failures are reported, not tuned away.' DO NOT widen the gate and DO "
        "NOT retune to restore green -- the miss is the finding. It is also the EXPECTED "
        "finding: HECC's work factor (0.81) sits outside the range Oh's correlations were "
        "fitted to, and HECC's own design CFD missed measured efficiency by 2.7 points. A "
        "meanline code landing exactly on 0.81 with published coefficients and correct "
        "geometry would be suspiciously good. strict=True: if this ever passes, the "
        "physics genuinely improved -- prove it, then remove the marker."
    ),
)
def test_the_work_factor_reaches_the_measured_value(op):
    """⛔ With ALL THREE parasitic terms present, psi must reach the measured 0.81.

    Tier C, +-0.03. NOTE (data/hecc/UNCERTAINTY.md): NASA states NO uncertainty for
    psi anywhere in any source, so this band is engineering judgement, not traceable
    to the rig. Flagged, not filled.

    Fails LOW  -> parasitic work under-modelled (recirculation/leakage too small).
    Fails HIGH -> work is being double-counted; check no internal loss leaks into T02.
    """
    assert op.psi == pytest.approx(PSI_MEASURED, abs=0.03)


def test_all_three_parasitic_terms_are_present(op):
    """Disc friction alone gave +0.005 where +0.035 was needed. The other two matter."""
    names = set(op.losses.parasitic)
    assert any("DiscFriction" in n for n in names)
    assert any("Recirculation" in n for n in names)
    assert any("Leakage" in n for n in names)


# ------------------------------------------------------- the internal set


def test_the_impeller_efficiency_is_physically_plausible(op):
    """With ONE internal loss (slice 3) eta_poly was 98.8% -- absurd for a real impeller.

    The full internal set (incidence, blade loading, skin friction, clearance, mixing)
    must bring the IMPELLER-level efficiency into a believable range. The STAGE
    efficiency (85.5% measured) is lower still, because the diffuser and EGV add their
    own losses -- those arrive in slices 6-7.
    """
    assert 0.86 < op.eta_poly < 0.96, (
        "impeller-only polytropic efficiency should sit above the 85.5% STAGE value "
        "(the diffusion system has not yet taken its cut) but well below 98%"
    )


def test_the_canonical_internal_losses_are_all_present(op):
    names = set(op.losses.internal)
    for expected in ("Incidence", "BladeLoading", "SkinFriction", "Clearance", "Mixing"):
        assert any(expected in n for n in names), f"missing internal loss: {expected}"


def test_aungier_choke_and_entrance_diffusion_are_included(op):
    """Oh 1997 omits both, which 'largely overestimates efficiency near choke'
    (Zhang 2021). We sweep to choke in slice 10, so these are not optional.
    """
    names = set(op.losses.internal)
    assert any("Choke" in n for n in names)
    assert any("EntranceDiffusion" in n or "Entrance" in n for n in names)


# ------------------------------------------------------- invariants still hold


def test_the_internal_parasitic_split_survives_the_full_set(op):
    """Tier A. The energy bookkeeping must remain exact with 10+ losses active."""
    assert op.work_actual == pytest.approx(op.work_euler + op.losses.parasitic_total, rel=1e-9)
    assert op.losses.internal_total > 0.0
    assert op.losses.parasitic_total > 0.0


def test_entropy_rises(op):
    le, te = op.stations.impeller_le, op.stations.impeller_te
    assert te.s > le.s


def test_no_single_loss_dominates(op):
    """A sanity check on the coefficients. If one term is >60% of the internal total,
    it is probably mis-scaled -- a units error in a correlation looks exactly like this.
    """
    total = op.losses.internal_total
    for name, dh in op.losses.internal.items():
        assert dh / total < 0.6, f"{name} is {dh / total:.0%} of all internal loss -- suspicious"


# ------------------------------------------------------- the sensitivity that was FLAT


def test_pressure_ratio_responds_to_backsweep(path):
    """The bug signature, gone.

    The original model moved PR by 0.001 across a 3-degree backsweep change. That
    flatness WAS the bug -- a model insensitive to a first-order physical input is not
    mis-tuned, it is disconnected. Its disappearance is the fix signature.
    """

    def pr(beta):
        return (
            Stage(
                path=path,
                impeller=Impeller(
                    n_blades=15,
                    n_splitters=15,
                    backsweep_deg=beta,
                    r_te=R2,
                    splitter_le_r=0.0675,
                    tip_clearance=0.000305,
                    inducer_blade_angle_deg=BETA1B_RMS,
                    l_main_m=L_MAIN_M,
                    l_splitter_m=L_SPLITTER_M,
                ),
                diffuser=None,
                slip=WiesnerSlip(),
                losses=OhLossSet(),
                fluid=Air(),
            )
            .solve(mdot=MDOT, rpm=RPM, inlet=InletState(P0=101325.0, T0=288.15))
            .PR
        )

    assert abs(pr(-35.0) - pr(-38.0)) > 0.05, (
        "PR must respond to backsweep -- the original moved by 0.001 over 3 degrees"
    )
