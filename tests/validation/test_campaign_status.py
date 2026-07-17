"""Task 4 guard: a solve outcome is always RECORDED as a typed status, never dropped.

Deliberately UNMARKED (no ``pytest.mark.validation``): conftest skips only tests
that carry the marker, and this guard must run on every plain ``pytest`` invocation.
The repo has already lost one guard to a collected-but-skipped-and-green shape
(see conftest.py on ``test_frozen_coefficients.py``).
"""

import sys
from pathlib import Path

from turbodesign.centrifugal.solver import Choked, NotConverged

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_campaign import Status, classify  # noqa: E402

# Choked requires (station, mdot, mdot_choke) -- solver.py:33. The task brief's
# one-arg construction ``Choked("choked")`` is a TypeError; build a real one.
CHOKED = Choked("impeller_exit", 1.0, 0.5)


def test_success_is_converged():
    assert classify(None) is Status.CONVERGED


def test_choke_is_distinct_from_failure():
    assert classify(CHOKED) is Status.CHOKED


def test_not_converged_is_distinct_from_error():
    assert classify(NotConverged("residual")) is Status.NOT_CONVERGED


def test_bare_valueerror_is_recorded_not_swallowed():
    # Choke sites (stationary rows, inducer throat) now raise the typed Choked, so a
    # bare ValueError means a genuinely UNFORESEEN failure. It must still be RECORDED
    # as ERROR, never swallowed -- hecc_stage.py does `except Exception`, the driver
    # MUST NOT drop it.
    assert classify(ValueError("something unforeseen")) is Status.ERROR


def test_every_status_is_recordable_none_is_a_drop():
    # There is no code path that yields "no record". Absence is not a status.
    for exc in (None, CHOKED, NotConverged("n"), ValueError("v"), RuntimeError("r")):
        assert classify(exc) in set(Status)


def test_classify_accepts_any_baseexception():
    # The driver catches only Exception (KeyboardInterrupt must stay fatal on a
    # 574-case run), but classify() itself must be total over BaseException.
    assert classify(KeyboardInterrupt()) is Status.ERROR
