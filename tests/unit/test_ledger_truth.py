"""Slice S0 (docs/centrifugal/17-tdd-plan.md) -- the GUARD that a docs-only slice stayed
docs-only.

S0 touches ONLY docstrings and ``data/coefficients.md``: Qiu's F-factor discrepancy
(D3), the Delta-sigma_passage note, the camberline-length lineage (D4), the Z_eff
citation, and the Lieblein ln(1-Df) retraction. None of those touch a single line of
executable logic. This test builds the HECC stage EXACTLY as ``my_scripts/hecc_stage.py``
does and pins (psi, stage_PR, stage_eta_poly_realgas) to the values captured on the
working tree BEFORE S0's docstring edits, at full float precision.

REFUTED IF any of the three numbers moves at all (rel tolerance 1e-12, i.e. bit-for-bit
modulo the last ULP or two of solver iteration order). If this test fails after S0's
edits, S0 changed a number, and per docs/centrifugal/17-tdd-plan.md that slice is
supposed to be a no-op: find what moved and revert it.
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
    throat_area=0.020525,
    le_blade_thickness=0.00418982,
)

# Design-point truth, captured on the working tree immediately BEFORE the S0 docs-only
# edits (uv run python -c "... repr(op.psi) ..." against my_scripts/hecc_stage.py,
# 2026-07-11). These are the numbers S0 must not move.
PSI_BEFORE_S0 = 0.8235095728817611
STAGE_PR_BEFORE_S0 = 4.9222023416755505
STAGE_ETA_POLY_REALGAS_BEFORE_S0 = 0.8608995924914326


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


def test_hecc_design_point_is_bit_identical_after_s0():
    with warnings.catch_warnings():
        # Same suppression as my_scripts/hecc_stage.py -- this fixture is deep in
        # ImpellerRecirculationOh's exponential-warning region by design (see
        # data/coefficients.md S4); that is not what this test is checking.
        warnings.simplefilter("ignore")
        op = build().solve(mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=P01, T0=T01))

    assert op.psi == pytest.approx(PSI_BEFORE_S0, rel=1e-12)
    assert op.stage_PR == pytest.approx(STAGE_PR_BEFORE_S0, rel=1e-12)
    assert op.stage_eta_poly_realgas == pytest.approx(STAGE_ETA_POLY_REALGAS_BEFORE_S0, rel=1e-12)
