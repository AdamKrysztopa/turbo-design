"""Stage components -- currently just the impeller (slice 1 has no diffuser).

Per ``docs/centrifugal/01-design.md`` S3.5, a centrifugal component owns an LE and a
TE station (unlike upstream's single-cutting-line ``BladeRow``). For the impeller,
the LE station is the inducer eye (found from geometry, see
``turbodesign.centrifugal.geometry.MeridionalPath.inducer_eye``) and the TE station is
the requested exit radius.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Impeller:
    """A centrifugal impeller: blade count, backsweep, and exit radius.

    ``backsweep_deg`` is negative for a backswept blade (the HECC/CC3 convention;
    ``docs/centrifugal/00-root-cause-analysis.md`` S3.C), entering the no-slip exit
    triangle as ``Vt2 = U2 + Cm2*tan(backsweep_deg)``.

    ``blockage`` is the fraction of the *geometric* exit area assumed blocked by
    boundary layers/wakes, applied as ``area = area_geom*(1-blockage)``
    (``CLAUDE.md`` rule 4). Default is **0.0**: slice 1 is pure geometry, with no
    empirical corrections. Real impellers DO have exit blockage (~0.9-0.95 effective
    area) from boundary layers and wakes, but that is an *empirical loss-model*
    quantity -- it must arrive in a later slice WITH A PRIMARY-SOURCE CITATION
    (``CLAUDE.md``: "no magic numbers"), not as a silent geometric fudge here.

    A previous version of this module defaulted ``blockage=0.05``, justified as
    "back-solved to match the exit area NASA's coordinates imply (A2 = 0.020018)".
    That justification was circular: 2*pi*0.21581*0.015539 = 0.021071 m^2, and
    0.020018 = 0.95 * 0.021071 -- i.e. the cited "target" area already contains the 5%
    being solved for. The geometric area implied by NASA's own coordinates
    (0.021071 m^2) is already within 0.45% of NASA's analytic 2*pi*r2*b2 = 0.020977
    m^2, leaving no room for a further 5% blockage. Worse, it was a free knob no test
    could see: blockage 0.00/0.05/0.08 give PR 6.817/6.734/6.679, and all three pass
    the tests' +-2% band -- a fudge that would have silently absorbed slip error once
    slip lands (slice 2).

    ``x_le`` is the axial location of the blade leading edge (impeller inlet / inducer
    eye station). If ``None`` (the default), it falls back to
    :meth:`turbodesign.centrifugal.geometry.MeridionalPath.inducer_eye`'s
    argmin-hub-radius heuristic -- a MODELLING ASSUMPTION, not a geometric fact, that
    is benign in slice 1 but becomes load-bearing from slice 4 (incidence loss, inducer
    relative Mach) onward. Prefer supplying it explicitly once it is known.
    """

    n_blades: int
    backsweep_deg: float
    r_te: float
    blockage: float = 0.0
    x_le: Optional[float] = None
