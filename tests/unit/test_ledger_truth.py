"""The design-point guard: the HECC number, pinned, so no slice moves it by accident.

WHY THIS FILE IMPORTS THE DRIVER INSTEAD OF COPYING IT
-----------------------------------------------------
The first version of this guard COPIED ``my_scripts/hecc_stage.py``'s ``IMPELLER`` dict,
with the comment *"kept byte-identical so this test builds the exact same machine the
driver does"*. That is a promise the code cannot keep, and it broke within the hour: slice
S1 corrected ``l_blade_m`` in the driver (0.292394 -> 0.237875 m), the copy kept the old
value, and this test went on **passing at rel=1e-12** while the machine it claimed to be
guarding had changed underneath it.

A regression guard that duplicates the configuration it guards **cannot fail for the
reason it exists**. It certifies a machine that no longer exists. That is precisely this
project's signature defect -- a term that cannot fire cannot be caught being wrong
(docs/PHYSICS-RULES.md) -- reproduced inside the very test written to prevent it.

So: import the driver. One machine, one definition. If the driver's geometry changes, this
test FAILS, loudly, and someone has to decide whether the change was intended and re-pin
the number in the same commit. That failure is the whole point of the file.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import pytest

from turbodesign.centrifugal import InletState

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_stage import BACKSWEEP, MDOT_DESIGN, P01, RPM, T01, build  # noqa: E402

# Design-point truth, captured on the working tree after slice S1's camberline-length fix,
# with l_blade_m = 0.237875 m -- NASA's MEASURED 3-D camberline arc (Appendix C), not the
# leading-edge-angle projection (0.292395 m) that S1 first adopted and that this project's
# cross-station rule rejects.
#
# Slice S1 moved stage_PR from 4.9222 (+5.07%) to 4.9930 (+6.58%). THE MODEL GOT WORSE, and
# that is the finding: the buggy closure (L~ = 0.522 m -- an impeller longer than it is
# wide) was inflating Jansen skin friction (2580 -> 1160 J/kg) and MASKING ~1.5 points of
# the true pressure-ratio gap. The missing internal loss is ~6-7 kJ/kg, not ~4.75.
#
# Slice S2 (docs/centrifugal/17-tdd-plan.md; data/coefficients.md S3.1) moves stage_PR AGAIN,
# from 4.9930 (+6.58%) to 5.0040 (+6.82%) -- WORSE AGAIN, and pre-registered as such
# (docs/centrifugal/15-experiments-prereg.md E4). ``_diffusion_factor``'s K_BL/Z were an
# unsourced hybrid: Coppage/Galvas's D_f + the NO-SPLITTER constant 0.75, applied
# unconditionally, + Aungier's FRACTIONAL Z_eff (25.4048) borrowed from a DIFFERENT loss
# framework (wetted area / hydraulic diameter). Galvas himself (NASA TN D-7487 (1973), Eq.
# B59 + FORTRAN ``CONST1=0.75; IF(SPLT.EQ.1) CONST1=0.6``) prescribes K_BL = 0.6 for a
# SPLITTERED impeller and an INTEGER blade count at the exit (Z_exit = n_blades +
# n_splitters = 30 for HECC's 15+15) -- never a fractional count. The sourced
# (Z_exit=30, K_BL=0.6) pair lowers D_f (0.546 -> 0.529), which lowers the internal
# blade-loading loss (3618.4 -> 3397.7 J/kg, raising PR) and lowers the parasitic
# recirculation loss (12411.2 -> 11775.2 J/kg, lowering psi) -- psi and PR move in
# OPPOSITE directions, the signature docs/PHYSICS-RULES.md rule 6 predicts for one D_f
# driving one internal and one parasitic term.
#
# Slice S3 (docs/centrifugal/17-tdd-plan.md; tests/unit/test_inducer_throat.py) moves
# stage_PR AGAIN, from 5.0040 (+6.82%) to 4.9914 (+6.55%) -- BETTER this time, and NOT
# pre-registered: the plan predicted the design point would be UNCHANGED (Delta h_edf =
# 0 +- 50 J/kg, "the throat is matched to 0.3%"). That null is REFUTED --
# ``ImpellerEntranceDiffusionAungier`` was un-phantomed (Meroni et al. 2018 Eqs. 3-5;
# Wth solved from ``A_th = 0.020525 m2`` instead of the old ``Wth := W1xi`` stand-in)
# and it fires a real 248.3 J/kg at design, not the predicted ~0. See
# tests/unit/test_inducer_throat.py's module docstring for the full accounting: the
# pre-registered numbers (Wth=217.4, Kosuge=1.33) reconstruct almost exactly if the
# rothalpy's U1 term uses the MEAN of the hub/shroud blade speeds instead of the RMS
# ("area-representative") radius this codebase has used for the identical symbol since
# slice S1 -- a convention mismatch in the pre-registration's own independent solve,
# not a defect in this implementation. This slice keeps the codebase's established RMS
# convention (consistent with the guard and the ``- Delta h_inc`` term inside the SAME
# ``delta_h``), and reports the disagreement rather than adjusting the code to hit the
# predicted null.
#
# Slice S4 (docs/centrifugal/17-tdd-plan.md; tests/unit/test_exit_blockage.py) moves
# stage_PR AGAIN, from 4.9914 (+6.55%) to 4.9798 (+6.30%) -- BETTER again, and this time
# TOWARD the measurement by CONSTRUCTION, not by tuning: two changes shipped in one
# commit, because shipping the first without the second would silently decouple them
# (docs/centrifugal/12-model-as-implemented.md S7.4's exact prediction). (1) A real,
# GEOMETRIC trailing-edge metal blockage (B = 0.015837, both blade rows' own tangential
# thickness at the true exit plane, derived from NASA Appendix C by the same method
# already accepted for the LE thickness t1 -- my_scripts/extract_hecc_te_blockage.py).
# (2) ``ImpellerMixingAungier`` had been computing its own exit area as the UNBLOCKED
# ``2*pi*r2*b2``, hardcoded, while the velocity triangle itself was already using the
# BLOCKED area (``Impeller.blockage`` existed and fed ``te_geom`` but ``ImpellerLossState``
# never carried it) -- a silent decoupling the instant blockage != 0.
# ``ImpellerLossState.blockage2``, populated from ``Impeller.blockage`` at BOTH
# ``Stage.solve`` construction sites, closes it.
#
# The pre-registered prediction (docs/centrifugal/17-tdd-plan.md S4) was psi ~ -0.27 pt,
# stage PR ~ -0.36 pt (+6.55% -> ~+6.2%). What was MEASURED: PR moved -0.25 pt
# (+6.55% -> +6.30%, matching the prediction closely) but psi moved -0.85 pt
# (+1.96% -> +1.11%) -- about 3x the predicted magnitude, though in the SAME direction
# (both toward the measurement). REPORTED, not adjusted to match the prereg: psi is not
# directly touched by an INTERNAL loss (docs/PHYSICS-RULES.md rule 6 -- internal losses
# do not add a work term), but the mixing loss's larger A2-driven delta_h feeds into the
# coupled continuity solve's Cm2, which -- via ``Vt2 = sigma*U2 + Cm2*tan(beta2b)`` on a
# BACKSWEPT blade -- moves Vt2, and hence Euler work and T02, more than the prereg's
# order-of-magnitude estimate anticipated. That indirect channel is real physics (the
# same mechanism ``_internal_losses_at``'s docstring documents), not a sign of a bug;
# the direction (toward the measurement, on BOTH psi and PR) is exactly the prereg's
# qualifying condition ("REFUTED IF a zero-blockage run is not bit-identical... or the
# mixing loss does not respond to blockage"), and both hold.
#
# ``blockage=0.0`` reproduces the S3 numbers above BIT-FOR-BIT
# (test_exit_blockage.py::test_zero_blockage_is_bit_identical, and verified directly
# against a full Stage.solve with Impeller.blockage forced to 0.0).
#
# Re-pin these in the SAME COMMIT as any slice that legitimately moves them, and say in the
# commit message why they moved. Never widen the tolerance.
PSI_AFTER_S4 = 0.8189773721629675
STAGE_PR_AFTER_S4 = 4.97982454148359
STAGE_ETA_POLY_REALGAS_AFTER_S4 = 0.8709848786574335


def test_hecc_design_point_is_bit_identical_after_s4():
    with warnings.catch_warnings():
        # Same suppression as my_scripts/hecc_stage.py -- this fixture is deep in
        # ImpellerRecirculationOh's exponential-warning region by design (see
        # data/coefficients.md S4); that is not what this test is checking.
        warnings.simplefilter("ignore")
        op = build(BACKSWEEP).solve(mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=P01, T0=T01))

    assert op.psi == pytest.approx(PSI_AFTER_S4, rel=1e-12)
    assert op.stage_PR == pytest.approx(STAGE_PR_AFTER_S4, rel=1e-12)
    assert op.stage_eta_poly_realgas == pytest.approx(STAGE_ETA_POLY_REALGAS_AFTER_S4, rel=1e-12)
