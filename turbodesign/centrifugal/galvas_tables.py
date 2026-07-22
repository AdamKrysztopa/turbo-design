"""Galvas 1973 vaned-diffuser recovery tables — **transcribed from the scan, not from OCR.**

SOURCE. M. R. Galvas, *"FORTRAN Program for Predicting Off-Design Performance of Centrifugal
Compressors"*, **NASA TN D-7487** (1973), Program Listing, **p. 26**. The five ``PREC`` arrays
and their two axes ``AMT`` / ``BARR`` are read directly off the printed ``DATA`` statements.

WHAT THE TABLE IS. ``Cp**`` — the maximum static-pressure recovery coefficient at a given area
ratio — as a function of (throat Mach number, aerodynamic blockage, area ratio). 120 values:
4 Mach × 6 blockage × 5 area ratio.

GALVAS'S METHOD, IN HIS OWN WORDS (p. 6), because it is the boundary of what this table means:

    "Curves of maximum static pressure recovery coefficient at a given area ratio were
     extrapolated from the test data for SQUARE THROAT DIFFUSERS reported in reference 8 ...
     These data were recorded for channel diffusers with SYMMETRICAL PRESSURE LOADINGS about
     the channel centerline. The vaned diffuser in a centrifugal compressor is loaded with a
     PRESSURE GRADIENT ACROSS THE CHANNEL. In this analysis IT WAS ASSUMED that the difference
     in the loadings ... would have NO EFFECT on calculated diffuser recovery."

⚠️ **That assumption is Galvas's, is declared by him, and travels with every number below.**
This table is measured on straight square-throat channels and applied to a radial cascade by
assumption. Any result obtained with it inherits that, and it must be stated, not buried.

STATED VALIDITY RANGE — read off the axes themselves, not inferred:
    throat Mach   ``AMT``  : 0.2 … **0.8**
    blockage      ``BARR`` : 0.02 … **0.12**
    area ratio    ``PREC`` : 1.2 … **5.0**
Outside these, `docs/DO-NOT-FIT.md` rule 7 applies: **an error, not an extrapolation.**
:func:`cp_star_star` raises rather than extrapolating. Widening the table to make a held-out
case pass is forbidden — the range is the source's, not ours.

────────────────────────────────────────────────────────────────────────────────────────────
TRANSCRIPTION DISCIPLINE — read this before "correcting" any digit below.

**1. The scan decides, not the plausibility argument.** ``PREC3`` at blockage 0.10, Mach 0.2 is
   **``0.652``**. A prior note in `plans/29` §3 recorded OCR as ``.652`` but hypothesised
   ``.642`` on the grounds that it is "the monotone-consistent value". **The page was re-read at
   300 dpi, cropped and magnified: it is ``0.652``.** And the monotonicity premise is false —
   ``PREC4`` (0.842, 0.838, 0.833, 0.828) and ``PREC5`` (0.878, 0.865, 0.852, 0.838) both
   **fall** with Mach, so a non-monotone row at AR = 3.0 is unremarkable. `Cp**` rises with Mach
   at low area ratio and falls at high area ratio; AR = 3.0 sits in the transition.
   **Changing 0.652 to 0.642 would be correcting a primary source to match an expectation** —
   fitting, performed in the one place no reviewer looks. Guarded by a test, by value.

**2. FORTRAN FIXED-FORM CONTINUATION SPLITS NUMBERS ACROSS CARDS.** Column 6 holds the
   continuation character, and a literal may straddle the card boundary. In ``PREC4`` the first
   card ends ``...,.8,.8,.75`` and the next begins ``1`` (marker) then ``2,.756,...`` — so the
   value is **``0.752``**, not ``0.75`` followed by a stray ``2``. Contrast ``PREC5``, whose
   card ends ``.818,`` (comma-complete) and whose next begins ``1`` then ``.812`` — there the
   ``1`` is only the marker. **Reading these as plain text produces wrong numbers silently.**
   Every array below was reconstructed under the fixed-form rule and the element counts checked.

**3. Element count is asserted, not assumed.** ``DATA((PRECn(I,J),I=1,4),J=1,6)`` — **I varies
   fastest**, so each consecutive group of four is one blockage row across the four Mach values.
   Transposing I and J silently produces a plausible table that is wrong everywhere.
────────────────────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Mapping, Sequence, Tuple

__all__ = ["AMT", "BARR", "AREA_RATIOS", "PREC", "cp_star_star", "GalvasRangeError"]


class GalvasRangeError(ValueError):
    """Raised when a query leaves Galvas's published axes.

    NOT a warning. `docs/DO-NOT-FIT.md` rule 7: a correlation outside its fitted range is an
    error, not an extrapolation. The caller must handle this and report the row as out of
    range -- never clamp it to the edge, which would silently manufacture a prediction.
    """


# Axis 1 -- vaned diffuser THROAT MACH NUMBER. `DATA(AMT(I),I=1,4)/.2,.4,.6,.8/`
AMT: Tuple[float, ...] = (0.2, 0.4, 0.6, 0.8)

# Axis 2 -- vaned diffuser THROAT AERODYNAMIC BLOCKAGE.
# `DATA(BARR(I),I=1,6)/.02,.04,.06,.08,.10,.12/`
BARR: Tuple[float, ...] = (0.02, 0.04, 0.06, 0.08, 0.10, 0.12)

# Axis 3 -- GEOMETRIC AREA RATIO, one PREC array each (nomenclature, listing pp. 24-25).
AREA_RATIOS: Tuple[float, ...] = (1.2, 2.0, 3.0, 4.0, 5.0)

# Each tuple is one BLOCKAGE row (J), holding the four MACH values (I) in AMT order.
# 6 rows x 4 columns per array, 5 arrays = 120 values.
_PREC1 = (  # AR = 1.2
    (0.234, 0.244, 0.257, 0.269),
    (0.215, 0.224, 0.233, 0.243),
    (0.207, 0.215, 0.223, 0.232),
    (0.193, 0.199, 0.206, 0.212),
    (0.183, 0.190, 0.196, 0.202),
    (0.169, 0.176, 0.182, 0.188),
)
_PREC2 = (  # AR = 2.0
    (0.644, 0.670, 0.696, 0.722),
    (0.620, 0.638, 0.656, 0.674),
    (0.590, 0.606, 0.623, 0.639),
    (0.562, 0.576, 0.590, 0.605),
    (0.538, 0.551, 0.564, 0.578),
    (0.510, 0.524, 0.538, 0.552),
)
_PREC3 = (  # AR = 3.0
    (0.782, 0.789, 0.796, 0.802),
    (0.750, 0.756, 0.762, 0.768),
    (0.708, 0.716, 0.724, 0.732),
    (0.672, 0.680, 0.687, 0.695),
    # ↓ 0.652 IS AS PRINTED. See TRANSCRIPTION DISCIPLINE §1. Do not "fix" to 0.642.
    (0.652, 0.648, 0.654, 0.660),
    (0.604, 0.612, 0.619, 0.626),
)
_PREC4 = (  # AR = 4.0
    (0.842, 0.838, 0.833, 0.828),
    (0.800, 0.800, 0.800, 0.800),
    # ↓ 0.752 is a literal SPLIT ACROSS CARDS (".75" + "2"). See §2.
    (0.752, 0.756, 0.760, 0.763),
    (0.710, 0.713, 0.716, 0.719),
    (0.675, 0.678, 0.680, 0.683),
    (0.630, 0.635, 0.640, 0.646),
)
_PREC5 = (  # AR = 5.0
    (0.878, 0.865, 0.852, 0.838),
    (0.832, 0.825, 0.818, 0.812),
    (0.780, 0.780, 0.780, 0.780),
    (0.736, 0.735, 0.735, 0.734),
    (0.692, 0.694, 0.695, 0.696),
    (0.644, 0.647, 0.650, 0.652),
)

PREC: Mapping[float, Tuple[Tuple[float, ...], ...]] = MappingProxyType(
    dict(zip(AREA_RATIOS, (_PREC1, _PREC2, _PREC3, _PREC4, _PREC5)))
)


def _interp1(x: float, xs: Sequence[float], ys: Sequence[float]) -> float:
    """Linear interpolation on an ascending axis. Callers guarantee ``xs[0] <= x <= xs[-1]``."""
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            t = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + t * (ys[i] - ys[i - 1])
    return ys[-1]


def cp_star_star(mach_throat: float, blockage: float, area_ratio: float) -> float:
    """``Cp**`` by trilinear interpolation on Galvas's own axes. **No extrapolation.**

    Galvas's program interpolates this table with ``LININT`` (listing, `CALL LININT(XMACH,BT,
    AMT,BARR,PREC3,4,6,F3)`); linear interpolation on each axis is therefore the source's own
    treatment, not a choice made here.

    Raises :class:`GalvasRangeError` outside the published axes. **It does not clamp.** Clamping
    would turn "we have no data here" into a confident number at the table edge -- which is the
    failure mode this project calls an error rather than an extrapolation.
    """
    if not AMT[0] <= mach_throat <= AMT[-1]:
        raise GalvasRangeError(
            f"throat Mach {mach_throat:.4f} is outside Galvas's published axis "
            f"[{AMT[0]}, {AMT[-1]}] (NASA TN D-7487 p.26, array AMT). This is an ERROR, not an "
            f"extrapolation (docs/DO-NOT-FIT.md rule 7): report the row as OUT OF RANGE. Do not "
            f"clamp, and do not widen the table."
        )
    if not BARR[0] <= blockage <= BARR[-1]:
        raise GalvasRangeError(
            f"blockage {blockage:.4f} is outside Galvas's published axis "
            f"[{BARR[0]}, {BARR[-1]}] (array BARR). ERROR, not extrapolation."
        )
    if not AREA_RATIOS[0] <= area_ratio <= AREA_RATIOS[-1]:
        raise GalvasRangeError(
            f"area ratio {area_ratio:.4f} is outside Galvas's published set "
            f"[{AREA_RATIOS[0]}, {AREA_RATIOS[-1]}] (arrays PREC1..PREC5). ERROR, not "
            f"extrapolation."
        )

    # Per area ratio: interpolate over blockage (rows), then over Mach (columns).
    per_ar = []
    for ar in AREA_RATIOS:
        rows = PREC[ar]
        at_mach = [_interp1(mach_throat, AMT, row) for row in rows]
        per_ar.append(_interp1(blockage, BARR, at_mach))
    return _interp1(area_ratio, AREA_RATIOS, per_ar)
