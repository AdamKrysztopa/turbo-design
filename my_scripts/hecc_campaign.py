"""Solve every HECC archive case. Record; never judge.

The driver writes a typed status and moves on. It NEVER decides whether a case
counts -- that decision is the scorecard's, made visibly, by a human. If the
model fails to converge on 90% of the design space, that IS the result, and a
driver that dropped those cases would render a tidy scorecard over a model that
barely runs. See docs/new-nasa-data/06-campaign-design.md Sec 2a.

The driver must catch ``Exception`` only (a blanket ``except`` already turned
real failures into map-truncation in hecc_stage.py:312, and ``BaseException``
would make a 574-case run un-interruptible) -- but ``classify`` itself is total
over ``BaseException``, so whatever the driver caught is classifiable.
"""

from __future__ import annotations

from enum import Enum

from turbodesign.centrifugal.solver import Choked, NotConverged


class Status(str, Enum):
    CONVERGED = "converged"
    CHOKED = "choked"
    NOT_CONVERGED = "not_converged"
    ERROR = "error"


def classify(exc: BaseException | None) -> Status:
    """Map a solve outcome to a status. Absence is NOT a status."""
    if exc is None:
        return Status.CONVERGED
    if isinstance(exc, Choked):
        return Status.CHOKED
    if isinstance(exc, NotConverged):
        return Status.NOT_CONVERGED
    # Bare ValueError from diffusion.py:741 (stationary-row choke) lands here,
    # and so does anything unforeseen. Recorded, never swallowed.
    return Status.ERROR
