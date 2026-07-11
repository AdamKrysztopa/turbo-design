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
# Re-pin these in the SAME COMMIT as any slice that legitimately moves them, and say in the
# commit message why they moved. Never widen the tolerance.
PSI_AFTER_S2 = 0.8268483079164586
STAGE_PR_AFTER_S2 = 5.003970060577394
STAGE_ETA_POLY_REALGAS_AFTER_S2 = 0.8670183506487277


def test_hecc_design_point_is_bit_identical_after_s2():
    with warnings.catch_warnings():
        # Same suppression as my_scripts/hecc_stage.py -- this fixture is deep in
        # ImpellerRecirculationOh's exponential-warning region by design (see
        # data/coefficients.md S4); that is not what this test is checking.
        warnings.simplefilter("ignore")
        op = build(BACKSWEEP).solve(mdot=MDOT_DESIGN, rpm=RPM, inlet=InletState(P0=P01, T0=T01))

    assert op.psi == pytest.approx(PSI_AFTER_S2, rel=1e-12)
    assert op.stage_PR == pytest.approx(STAGE_PR_AFTER_S2, rel=1e-12)
    assert op.stage_eta_poly_realgas == pytest.approx(STAGE_ETA_POLY_REALGAS_AFTER_S2, rel=1e-12)
