"""Stage components -- currently just the impeller (slice 1 has no diffuser).

Per ``docs/centrifugal/01-design.md`` S3.5, a centrifugal component owns an LE and a
TE station (unlike upstream's single-cutting-line ``BladeRow``). For the impeller,
the LE station is the inducer eye (found from geometry, see
``turbodesign.centrifugal.geometry.MeridionalPath.inducer_eye``) and the TE station is
the requested exit radius.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Impeller:
    """A centrifugal impeller: blade count, backsweep, and exit radius.

    ``backsweep_deg`` is negative for a backswept blade (the HECC/CC3 convention;
    ``docs/centrifugal/00-root-cause-analysis.md`` S3.C), entering the no-slip exit
    triangle as ``Vt2 = U2 + Cm2*tan(backsweep_deg)``.

    ``blockage`` is the fraction of the *geometric* exit area assumed blocked by
    boundary layers/wakes, applied as ``area = area_geom*(1-blockage)``
    (``CLAUDE.md`` rule 4). # UNVERIFIED: 0.05 (95% effective area) is back-solved to
    match the exit area NASA's own HECC coordinates imply (b2 = 15.54 mm -> A2 =
    0.020018 m^2 at r2 = 0.21581 m, ``docs/centrifugal/02-tdd-plan.md`` Slice 1 spec)
    -- not independently traceable to a primary source. Flagged here rather than
    silently trusted.
    """

    n_blades: int
    backsweep_deg: float
    r_te: float
    blockage: float = 0.05
