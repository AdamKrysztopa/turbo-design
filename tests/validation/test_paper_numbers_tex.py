"""GUARD: docs/paper/tex/generated/numbers.tex must match a fresh re-solve.

`CURRENT-NUMBERS.md` made a stale number DETECTABLE. `numbers.tex` makes it IMPOSSIBLE:
section authors write `\\PRHecc`, never `+5.50\\%`, so there is no literal to rot.

This guard closes the last hole -- somebody hand-editing the generated file.

NO `pytest.mark.validation` HERE. That marker is for the slow rig matrix, and conftest
SKIPS it by default. A guard that does not run is not a guard (defect G4).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

import paper_numbers_tex as pnt  # noqa: E402


def test_generated_numbers_tex_matches_a_fresh_resolve():
    committed = pnt.OUT.read_text()
    fresh = pnt.build()
    assert committed == fresh, (
        "*** docs/paper/tex/generated/numbers.tex IS STALE. ***\n\n"
        "It is GENERATED from a live re-solve of every machine. Do NOT hand-edit it.\n"
        "    uv run python my_scripts/paper_numbers_tex.py\n\n"
        "If a number moved, find out WHY before regenerating (a coefficient? the algebra?),\n"
        "and PRE-REGISTER the change if it is a physics change."
    )


def test_the_headline_macros_exist_and_are_not_empty():
    """The paper cannot be written without these. If one vanishes, fail loudly."""
    doc = pnt.OUT.read_text()
    required = [
        "\\PREck",
        "\\PRHecc",
        "\\PRCthree",  # the three signed errors -- the whole paper
        "\\PhiflowHecc",
        "\\AungierPRMax",  # the range violation
        "\\CoppageShareHecc",
        "\\DhMixHecc",  # the internal-budget finding
        "\\FcHecc",
        "\\KPR",
        "\\KPsi",
        # --- the required-internal-loss gap. A RESTATEMENT of the pressure error in J/kg
        # (see the identity test below) -- NOT a second, independent result.
        "\\GapIntEck",
        "\\GapIntHecc",
        "\\GapIntCthree",
        # --- the parasitic gate. ⚠️ It does NOT "measure rule 6": the solver COMPUTES P02
        # from T02_aero, so parasitic work cannot move impeller pressure BY CONSTRUCTION.
        "\\ParaGateDPRHecc",
        "\\ParaGateDPsiHecc",
        # --- E-R9: the diffusion system is not load-bearing
        "\\ImpOnlyErrHecc",
        # --- the two nines, which MUST stay distinguishable
        "\\NHonestSourcingAway",
        "\\NStaleLiterals",
        # --- EXPLORATORY, post-campaign (findings 24 & 25). NOT pre-registered: they add
        # flow-resolved anatomy to O1 and amend no verdict. Guarded here only so the paper
        # cannot silently lose the macros and fall back to typing a digit.
        "\\AnatTPRthirtyMedian",
        "\\AnatTPRseventyMedian",
        "\\AnatPhiOnsetMedian",
        "\\ChokeNChoked",
        "\\ChokeDisplacement",
        "\\ChokeDownstreamFactorHi",
    ]
    missing = [m for m in required if f"newcommand{{{m}}}" not in doc]
    assert not missing, f"load-bearing macros missing from numbers.tex: {missing}"


def test_the_required_loss_gap_is_the_pressure_error_in_different_units():
    """*** THIS TEST REPLACES ONE THAT COULD NOT FAIL. ***

    The old test asserted "the required-loss gaps do not share a sign" and was presented as
    the paper's surviving result, guarded. An adversarial reviewer collapsed the algebra:

        gap = -R*T2*ln(P0R2_req/P0R2_is) + R*T2*ln(P0R2_model/P0R2_is)
            = R*T2*ln(PR_model / PR_measured)

    Every quantity the inversion "holds fixed" cancels identically. R*T2 > 0, so

        sign(gap) === sign(PR error).   ALWAYS.

    The old test was therefore asserting sign(err) == sign(err). IT WAS A TAUTOLOGY. It
    could not fail, and a guard that cannot fail is not a guard -- the defect this project
    has now found in a loss term, in a probe, in a figure, and here, in its own test.

    So this test guards THE IDENTITY instead, which CAN fail: if the inversion ever stops
    being R*T2*ln(PR_model/PR_meas), it has begun computing something other than what the
    paper says it computes -- and the paper's description of it becomes false.

    The SIGN SPLIT is still real. It is tested where it is not a tautology:
    `test_the_signs_still_do_not_agree` above, on the pressure errors themselves.
    """
    import math

    import loss_channel_experiment as lce
    from turbodesign.centrifugal.losses import OhLossSet

    for mp in (lce._eckardt_point(), lce._hecc_point(), lce._cc3_point()):
        op = lce._solve(mp, OhLossSet())
        inv = lce.invert_required_internal_loss(mp, op)
        rt2 = mp.stage.fluid.R * op.stations.impeller_te.T
        predicted = rt2 * math.log(op.stage_PR / mp.pr_measured)
        assert predicted == pytest.approx(inv.gap, rel=1e-9, abs=1e-6), (
            f"{mp.name}: the required-loss inversion is no longer the identity\n"
            f"    R*T2*ln(PR_model/PR_meas) = {predicted:.4f} J/kg\n"
            f"    invert_required_internal_loss = {inv.gap:.4f} J/kg\n\n"
            "The paper describes this quantity as THE PRESSURE ERROR RESTATED IN J/kg.\n"
            "If that is no longer true, the paper's §7 is WRONG and must be rewritten."
        )


def test_the_signs_still_do_not_agree():
    """H_doctrine, as a TEST. Eckardt NEGATIVE; HECC and CC3 POSITIVE.

    If this ever goes red, the paper's central claim has changed and the prose is wrong.
    It is not a formatting check -- it is the falsification itself.
    """
    doc = pnt.OUT.read_text()

    def macro(name: str) -> float:
        line = next(ln for ln in doc.splitlines() if f"newcommand{{{name}}}" in ln)
        return float(line.split("{")[-1].rstrip("}").replace("\\%", "").replace("+", ""))

    assert macro("\\PREck") < 0.0, "Eckardt is no longer NEGATIVE -- H_doctrine has changed."
    assert macro("\\PRHecc") > 0.0, "HECC is no longer POSITIVE -- H_doctrine has changed."
    assert macro("\\PRCthree") > 0.0, "CC3 is no longer POSITIVE -- H_doctrine has changed."
