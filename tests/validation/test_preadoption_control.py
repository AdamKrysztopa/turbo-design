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

# docs/centrifugal/42-r11-result.md S1 -- the table as published, from af7088c.
PUBLISHED = {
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
