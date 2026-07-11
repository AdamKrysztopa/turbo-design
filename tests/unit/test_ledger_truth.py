"""Post-S1 baseline guard (docs/centrifugal/17-tdd-plan.md).

**Renamed from the S0 guard.** This test used to pin (psi, stage_PR,
stage_eta_poly_realgas) to the values captured BEFORE slice S0's docstring-only edits,
as a guard that a docs-only slice stayed docs-only. Slice S1 (the camberline-length
bug: ``_camberline_length``'s dominant term used the LE flow coefficient ``Vm1/U1``
where Gambini & Vellini's own closure uses the GLOBAL flow coefficient, 12.5x smaller
-- ``data/coefficients.md``, ``docs/centrifugal/17-tdd-plan.md`` slice S1) is NOT a
no-op: it is a pre-registered, numeric-affecting bug fix, and it correctly changed
these three numbers. The S0 pins are therefore RETIRED (they would fail forever now,
for the RIGHT reason) and replaced with the post-S1 baseline below.

**Rename reflects new purpose.** This is no longer "did docs stay docs-only" -- it is
"does the honest, geometry-measured camberline length still produce these numbers".
The next numeric-affecting slice (S2, Galvas's K_BL) retires this pinning in turn.

REFUTED IF any of the three numbers moves at all (rel tolerance 1e-12, i.e. bit-for-bit
modulo the last ULP or two of solver iteration order) without a corresponding,
pre-registered slice justifying the move.
"""

from __future__ import annotations

import warnings
from pathlib import Path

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
from turbodesign.centrifugal.diffusion import ExitGuideVanes, VanedDiffuser, VanelessSpace

REPO = Path(__file__).resolve().parents[2]
IN = 0.0254  # in -> m

RPM = 21789.0
MDOT_DESIGN = 4.9269  # kg/s corrected
P01, T01 = 101325.0, 288.15
BACKSWEEP = -36.0  # NASA CR-2014-218114/REV1 Fig 18, span-averaged

# Same IMPELLER dict as my_scripts/hecc_stage.py -- kept byte-identical so this test
# builds the exact same machine the driver does.
IMPELLER = dict(
    n_blades=15,
    n_splitters=15,
    r_te=0.21581,
    splitter_le_r=0.0675,
    tip_clearance=0.000305,
    inducer_blade_angle_deg=45.46,
    l_main_m=0.209875,
    l_splitter_m=0.145580,
    # TRUE through-blade (camberline) length, slice S1 -- see my_scripts/hecc_stage.py
    # for the full derivation. Feeds skin friction + mixing; l_main_m above (a
    # DIFFERENT, meridional quantity) feeds leakage.
    l_blade_m=0.292394,
    throat_area=0.020525,
    le_blade_thickness=0.00418982,
)

# Design-point truth, captured on the working tree AFTER slice S1's camberline-length
# fix (uv run python -c "... repr(op.psi) ..." against my_scripts/hecc_stage.py,
# 2026-07-11). Slice S1 raised stage_PR from 4.9222 (+5.07%) to 4.9795 (+6.29%) --
# WORSE, and pre-registered as such (docs/centrifugal/17-tdd-plan.md slice S1,
# 15-experiments-prereg.md E1): the shipped closure's L_tilde = 0.522 m was inflating
# Jansen skin friction (2580 -> 1429 J/kg), masking 1.2-1.7 points of the true PR gap.
PSI_AFTER_S1 = 0.8280937158524817
STAGE_PR_AFTER_S1 = 4.979486269079158
STAGE_ETA_POLY_REALGAS_AFTER_S1 = 0.8633487115909645


def diffusion_system() -> list:
    """Vaneless space -> vaned diffuser -> EGV. Identical to hecc_stage.py's."""
    return [
        VanelessSpace(r3=9.1074 * IN, b3=0.559 * IN),
        VanedDiffuser(
            r3=9.1074 * IN,
            r4=11.2044 * IN,
            b=0.559 * IN,
            n_vanes=20,
            n_splitters=20,
            beta_le_deg=79.64,
            beta_te_deg=36.71,
            chord=2.097 * IN,
            blockage=0.031,
            throat_area=0.005983,
        ),
        ExitGuideVanes(
            r_mean=12.056 * IN,
            b=0.4803 * IN,
            n_vanes=60,
            chord=2.434 * IN,
            beta_le_deg=48.1,
            beta_te_deg=3.2,
        ),
    ]


def build() -> Stage:
    path = MeridionalPath.from_csv(
        REPO / "data" / "hecc" / "flowpath_hub.csv",
        REPO / "data" / "hecc" / "flowpath_shroud.csv",
    )
    return Stage(
        path=path,
        impeller=Impeller(backsweep_deg=BACKSWEEP, **IMPELLER),
        slip=WiesnerSlip(),
        losses=OhLossSet(),
        fluid=Air(),
        components=diffusion_system(),
    )


def test_hecc_design_point_is_bit_identical_after_s1():
    with warnings.catch_warnings():
        # Same suppression as my_scripts/hecc_stage.py -- this fixture is deep in
        # ImpellerRecirculationOh's exponential-warning region by design (see
        # data/coefficients.md S4); that is not what this test is checking.
        warnings.simplefilter("ignore")
        op = build().solve(mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=P01, T0=T01))

    assert op.psi == pytest.approx(PSI_AFTER_S1, rel=1e-12)
    assert op.stage_PR == pytest.approx(STAGE_PR_AFTER_S1, rel=1e-12)
    assert op.stage_eta_poly_realgas == pytest.approx(STAGE_ETA_POLY_REALGAS_AFTER_S1, rel=1e-12)
