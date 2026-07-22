"""GUARD: the re-implemented PRE-ADOPTION CONTROL must reproduce the PUBLISHED control.

`my_scripts/preadoption_control.py` recovers the two pre-E-R11 closures from git
(`af7088c`) so that the adoption counterfactual is RE-SOLVABLE rather than transcribed.

A re-implementation is worthless unless it is FAITHFUL. This test is the proof.

*** THE LITERALS BELOW ARE A REGRESSION BASELINE, NOT A TRANSCRIBED RESULT. ***
They are the six-row table published in `docs/centrifugal/42-r11-result.md` §1, produced by
the code AT `af7088c`. Their entire job is to detect the re-implementation drifting from the
history it claims to reproduce. This is the one place in this project where a hand-entered
number is legitimate -- it is the ORACLE, and it is versioned.

NO `pytest.mark.validation`. That marker is skipped by default, and a guard that does not
run is not a guard (defect G4).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

import preadoption_control as pac  # noqa: E402

# ⭐⭐ THIS TABLE WAS RE-DERIVED BY THE SKIN-FRICTION (W-bar) FIX, AND THIS GUARD IS WHAT CAUGHT IT.
#
# The old literals were the six-row table of docs/centrifugal/42-r11-result.md S1, produced by the
# code at af7088c. They no longer reproduce -- and the failure message below named the reason
# correctly on its first firing: "OR a shared closure it depends on has changed underneath it."
# It had. ImpellerSkinFrictionJansen's velocity average was Kovar et al. 2021 Eq. (33),
# W_bar = (2*W2 + W1s - W1h)/4, whose weights sum to 2 over a denominator of 4 -- so it was not a
# mean at all (it returned W/2 for a constant field). It is now Oh, Yoon & Chung (1997) Table 6's
# printed five-term form, which normalises. See docs/centrifugal/45-jansen-skinfriction-fix.md.
#
# 🛑 THE af7088c TABLE IS NOT HISTORY TO BE PRESERVED -- IT IS A COUNTERFACTUAL, AND A
#    COUNTERFACTUAL IS ONLY MEANINGFUL AGAINST THE CURRENT LIBRARY. This control's job is
#    "what would TODAY's model say WITHOUT C1/C2/C3", so when a shared closure is CORRECTED the
#    whole table must move with it -- exactly as the ADOPTED row must, which
#    test_the_adopted_row_matches_todays_frozen_set independently pins to the live frozen set.
#    The literals are therefore RE-PINNED to the re-solved values, NOT relaxed: the tolerance is
#    still abs=0.005.
#
# 🛑 "C3 f_c" / NASA CC3 IS NOW None, AND THAT IS A RESULT, NOT A HOLE. Under f_c alone, the extra
#    internal loss lowers rho2 far enough that CC3's DECISIVE point (mdot_corr = 4.5633 kg/s)
#    CHOKES AT THE IMPELLER EXIT -- the counterfactual has no value there. It published +16.24 %
#    before. The old harness would have SILENTLY scored a neighbouring flow under the decisive
#    point's name (a bare `min` over the surviving points); preadoption_control.solve_cc3 now
#    raises DecisivePointChoked instead, and this cell is honestly empty.
# HECC column shifted ~-0.10 pp by the P4 90-deg bend on the vaned build (added to
# hecc_stage.diffusion_system(); the bend is downstream of the impeller so ONLY the HECC stage
# measurand moves -- Eckardt and CC3 are impeller-only, unchanged). ADOPTED +2.05 -> +1.94.
# W3c F1 (2026-07-22) -- THE HECC COLUMN IS RE-DERIVED ON CORRECTED GEOMETRY.
# The vaned diffuser's `chord` was the MERIDIONAL length (0.053264 m == r4 - r3), not the true
# 3-D camberline arc (0.128920 m, NASA Appendix C). Solidity at r4: 0.596 -> 1.442. sigma sits
# in Df's denominator, so the dominant diffuser loss changes and every HECC stage measurand
# moves with it. See tests/unit/test_diffuser_chord_is_the_true_arc.py, plans/32 section 2.
#
# ONLY THE HECC COLUMN MOVES. Eckardt and CC3 are IMPELLER-ONLY measurands, so a diffuser
# geometry error cannot reach them -- and it does not. That invariance is the check that F1
# touched exactly what it should, and it is the same argument the P4-bend note above makes.
#
# ⚠️ THE CORRECTED GEOMETRY MAKES HECC AGREEMENT WORSE, NOT BETTER: ADOPTED +1.94 -> +2.59 %
# against NASA. That is reported, not tuned away. A defect fix is not conditional on the
# answer it gives; the model now over-predicts HECC by more, on geometry that is finally right.
PUBLISHED = {
    "FROZEN (control)": {"Eckardt Rotor O": -5.12, "NASA HECC": +3.25, "NASA CC3": +16.53},
    "C1 mixing": {"Eckardt Rotor O": -2.32, "NASA HECC": +5.08, "NASA CC3": +18.02},
    "C2 leakage xU2": {"Eckardt Rotor O": -5.12, "NASA HECC": +3.26, "NASA CC3": +16.54},
    "C3 f_c": {"Eckardt Rotor O": -5.82, "NASA HECC": +0.43, "NASA CC3": None},
    "C1+C2": {"Eckardt Rotor O": -2.32, "NASA HECC": +5.09, "NASA CC3": +18.02},
    "C1+C2+C3 (ADOPTED)": {"Eckardt Rotor O": -2.73, "NASA HECC": +2.59, "NASA CC3": +15.52},
}

# The HECC column BEFORE F1, i.e. on the meridional-chord geometry. Retained, like
# PUBLISHED_AT_AF7088C below, so the supersession is auditable from this file and cannot be
# quietly forgotten. NOT asserted.
HECC_BEFORE_F1_MERIDIONAL_CHORD = {
    "FROZEN (control)": +2.58,
    "C1 mixing": +4.37,
    "C2 leakage xU2": +2.60,
    "C3 f_c": -0.18,
    "C1+C2": +4.39,
    "C1+C2+C3 (ADOPTED)": +1.94,
}

# The table as published at af7088c, retained ONLY so the supersession is auditable from this file
# and cannot be quietly forgotten. NOT asserted: it is not reproducible by today's library, and
# that is precisely the finding.
PUBLISHED_AT_AF7088C = {
    "FROZEN (control)": {"Eckardt Rotor O": -4.51, "NASA HECC": +5.30, "NASA CC3": +19.24},
    "C1 mixing": {"Eckardt Rotor O": -1.68, "NASA HECC": +7.21, "NASA CC3": +20.86},
    "C2 leakage xU2": {"Eckardt Rotor O": -4.51, "NASA HECC": +5.31, "NASA CC3": +19.25},
    "C3 f_c": {"Eckardt Rotor O": -5.14, "NASA HECC": +3.17, "NASA CC3": +16.24},
    "C1+C2": {"Eckardt Rotor O": -1.68, "NASA HECC": +7.23, "NASA CC3": +20.86},
    "C1+C2+C3 (ADOPTED)": {"Eckardt Rotor O": -2.02, "NASA HECC": +5.50, "NASA CC3": +19.09},
}


@pytest.fixture(scope="module")
def table():
    return pac.adoption_table()


@pytest.mark.parametrize("variant", list(PUBLISHED))
def test_reproduces_the_published_adoption_table(table, variant):
    """Every cell, to the precision the source published (2 dp)."""
    for machine, expected in PUBLISHED[variant].items():
        got = table[variant][machine]
        if expected is None:
            assert got is None, (
                f"{variant} / {machine}: this cell is expected to be UNSOLVABLE -- the decisive "
                f"point chokes at the impeller exit under this variant -- but it re-solved to "
                f"{got:+.2f} %. If the choke has genuinely gone away, that is a physics change "
                "and must be REPORTED, not quietly filled in."
            )
            continue
        assert got is not None, (
            f"{variant} / {machine}: expected {expected:+.2f} % but the decisive point now "
            "CHOKES and has no solution at all. A cell that used to exist has vanished."
        )
        assert got == pytest.approx(expected, abs=0.005), (
            f"THE PRE-ADOPTION CONTROL NO LONGER REPRODUCES ITS OWN HISTORY.\n"
            f"  {variant} / {machine}: re-solved {got:+.2f} %, published {expected:+.2f} %\n"
            "The re-implementation in my_scripts/preadoption_control.py has drifted from the\n"
            "code at af7088c, OR a shared closure it depends on has changed underneath it.\n"
            "*** EVERY ADOPTION NUMBER IN THE PAPER IS NOW SUSPECT. FIND OUT WHY. ***"
        )


def test_the_adopted_row_matches_todays_frozen_set(table):
    """The C1+C2+C3 row must BE the model the rest of the paper reports.

    If it is not, then `preadoption_control.py` is not reconstructing the same lineage the
    paper's headline numbers come from, and its deltas measure something else entirely.
    """
    import correlation_audit as ca
    from turbodesign.centrifugal.losses import OhLossSet

    adopted = table["C1+C2+C3 (ADOPTED)"]
    for machine, solver in ca.SOLVERS.items():
        op, pr_meas, *_ = solver(OhLossSet())
        live = 100.0 * (op.stage_PR / pr_meas - 1.0)
        assert adopted[machine] == pytest.approx(live, abs=0.005), (
            f"{machine}: the 'ADOPTED' variant ({adopted[machine]:+.2f} %) is NOT the frozen "
            f"set the paper reports ({live:+.2f} %). The counterfactual has a different base."
        )


def test_two_of_the_three_corrections_make_the_model_worse(table):
    """§6'S CENTRAL CLAIM, AS A TEST.

    Scored on HECC -- the anchor, and the only machine whose scored quantity carries a band
    STATED by its own source. If this ever goes red, §6 is wrong and the adoption story has
    changed.
    """
    ctrl = abs(table["FROZEN (control)"]["NASA HECC"])
    worse = [
        label
        for label in ("C1 mixing", "C2 leakage xU2", "C3 f_c")
        if abs(table[label]["NASA HECC"]) > ctrl
    ]
    assert len(worse) == 2, (
        f"§6 claims TWO of the three corrections make the model worse. Re-solved: {len(worse)} "
        f"({worse}). THE PAPER'S PROSE IS NOW WRONG."
    )
