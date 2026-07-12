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
        # --- the required-internal-loss gap: THE SURVIVING RESULT OF THE PROJECT.
        # Without these the paper literally cannot state its own conclusion.
        "\\GapIntEck",
        "\\GapIntHecc",
        "\\GapIntCthree",
        # --- the parasitic gate: the measurement that FORBIDS the alpha_2 mechanism
        "\\ParaGateDPRHecc",
        "\\ParaGateDPsiHecc",
        # --- E-R9: the diffusion system is not load-bearing
        "\\ImpOnlyErrHecc",
        # --- the two nines, which MUST stay distinguishable
        "\\NHonestSourcingAway",
        "\\NStaleLiterals",
    ]
    missing = [m for m in required if f"newcommand{{{m}}}" not in doc]
    assert not missing, f"load-bearing macros missing from numbers.tex: {missing}"


def test_the_required_loss_gaps_still_do_not_share_a_sign():
    """THE SURVIVING RESULT, AS A UNIT TEST.

    Eckardt's measured pressure demands LESS internal loss than the frozen set supplies;
    HECC's and CC3's demand MORE. One coefficient set cannot move in two directions at
    once -- which is why there is no bias to calibrate out, and why this is a
    FALSIFICATION rather than a tuning problem.

    If this ever goes green-to-red, the paper's conclusion has changed.
    """
    doc = pnt.OUT.read_text()

    def macro(name: str) -> float:
        line = next(ln for ln in doc.splitlines() if f"newcommand{{{name}}}" in ln)
        return float(line.split("{")[-1].rstrip("}").replace("\\%", "").replace("+", ""))

    assert macro("\\GapIntEck") < 0.0, "Eckardt no longer requires LESS internal loss."
    assert macro("\\GapIntHecc") > 0.0, "HECC no longer requires MORE internal loss."
    assert macro("\\GapIntCthree") > 0.0, "CC3 no longer requires MORE internal loss."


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
