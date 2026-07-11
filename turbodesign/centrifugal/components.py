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
    n_splitters: int = 0
    splitter_le_r: Optional[float] = None
    # Radial (shroud) blade tip gap, m -- the unshrouded clearance ``eps`` feeding the
    # Jansen clearance loss (research notes 02 S6a) and the Aungier leakage loss
    # (research notes 02 S10a) in turbodesign.centrifugal.losses. Default 0.0
    # (shrouded / no-clearance impeller, matching slices 1-4's assumption). Slice 5's
    # HECC point supplies 0.000305 m = 0.012 in, NASA CR-2014-218114/REV1 Table 1
    # (verified).
    tip_clearance: float = 0.0

    @property
    def Z_eff(self) -> float:
        """Splitter-aware effective blade count for slip (research/notes/
        01-centrifugal-meanline-methodology.md S3.6, S11; docs/centrifugal/
        02-tdd-plan.md).

        Aungier's simplified splitter treatment, as transcribed by Li et al. 2023
        (*Machines* 11(1), 118), S1, attributed to Aungier [7]
        (``research/papers/li-2023-machines-loss-models-splitter.pdf``, verified):

            Z_eff = Z_FB + Z_SB * (L_SB / L_FB)

        with ``Z_FB``/``Z_SB`` the full/splitter blade counts and ``L_FB``/``L_SB``
        their MERIDIONAL LENGTHS (LE to TE, along the camberline). This dataclass does
        not carry that camberline length -- it needs the LE station from a
        :class:`turbodesign.centrifugal.geometry.MeridionalPath`, which ``Impeller``
        does not own (``Stage`` owns both and could join them, but the field/property
        contract for this slice is Impeller-only). Per this slice's brief ("...using
        the splitter LE radius"), ``L`` is approximated here by the RADIAL EXTENT the
        blade spans: a full blade is treated as spanning the whole radius from the
        shaft centerline (``r=0``) to ``r_te``, and a splitter as spanning from
        ``splitter_le_r`` to ``r_te``. This is a coarser proxy than the true meridional
        arc length (it ignores the 90-degree turn and the real, nonzero inducer-eye
        radius of the full blade) -- it is the same FORMULA as Aungier/Li 2023, applied
        to the one radius this class actually has, not their verbatim length. Treat the
        resulting number accordingly; it is not re-derived to hit any particular ψ
        (see docs/centrifugal/04-acceptance-criteria.md and the module docstring of
        ``tests/unit/test_slice2_slip.py`` -- Z_eff = 22.5 for HECC's 15+15 is a
        DOCUMENTED TRAP, not a target).

        If ``splitter_le_r`` is not supplied there is no length information at all.
        The fallback (``splitter_le_r`` treated as ``0.0``, i.e. "starts at the
        centerline like the full blade") makes ``L_SB/L_FB = 1``, the naive upper
        bound ``Z_eff = Z_FB + Z_SB``. This is a boundary case of the SAME formula, not
        a separate tuned constant -- but it is a poor estimate and callers who need an
        accurate Z_eff must supply ``splitter_le_r`` (HECC/CC3: 0.0675 m at the hub,
        NASA/CR-2014-218114/REV1 Appendix C -- see
        ``docs/centrifugal/00-root-cause-analysis.md`` S7).
        """
        if self.n_splitters <= 0:
            return float(self.n_blades)
        le_r = 0.0 if self.splitter_le_r is None else self.splitter_le_r
        L_full = self.r_te
        L_split = self.r_te - le_r
        if L_full <= 0.0:
            return float(self.n_blades)
        return self.n_blades + self.n_splitters * (L_split / L_full)
