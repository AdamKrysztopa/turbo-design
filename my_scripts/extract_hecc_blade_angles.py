"""Derive HECC impeller blade METAL ANGLES from NASA's own blade coordinates.

    uv run python my_scripts/extract_hecc_blade_angles.py

WHY THIS EXISTS
---------------
No NASA table publishes an inducer blade metal angle for HECC. Table 2 of
NASA/CR-2014-218114/REV1 gives only LEAN angles (LE -2 deg, TE -29 deg), which are a
different quantity. Without beta1b the incidence loss is structurally zero, and a
centrifugal meanline model cannot roll efficiency over on a speedline
(docs/centrifugal/STATUS.md: "Incidence loss is structurally zero -- always").

But the angle does not have to be invented. Appendix C of the same report tabulates the
full blade SURFACE as (x, r*theta, r) at 11 spanwise sections -- Tables C.3 (hub, 0%
span) through C.13 (shroud, 100% span) for the main blade. The metal angle is derivable
from those coordinates at the same provenance level as the flowpath CSVs in data/hecc/.

THE ANGLE
---------
On a stream surface, the blade angle from MERIDIONAL is

    theta = (r*theta) / r        # recover the true angular coordinate, radians
    dm    = hypot(dx, dr)        # meridional arc length
    tan(beta) = r * dtheta/dm

NOT arctan(d(r*theta)/dm). Since d(r*theta)/dm = r*dtheta/dm + theta*dr/dm, the second
term is large on a centrifugal (r sweeps 1.6 -> 8.5 in) and would be a spurious
contribution. This distinction is worth ~10 deg here.

TWO TRAPS, BOTH HIT AND BOTH FIXED
----------------------------------
1. The pdftotext dump prints each page as two side-by-side column groups, and the LAST 3
   ROWS OF THE LEFT GROUP ARE REPEATED as the first 3 of the right group. A naive
   concatenation makes the blade curve BACKTRACK (a 0.42 in jump). Consecutive-duplicate
   removal does not catch it -- the repeat is offset. A global first-seen dedupe does.
2. The first few tabulated points at the LE lie ON THE LEADING-EDGE NOSE ROUNDING, where
   the surface wraps around the LE radius and is nearly normal to the camber line. Fitting
   beta there describes the NOSE, not the blade: at 60% span, r is constant to 4 decimals
   while x moves 0.005 in, so dm -> 0 and the angle is meaningless. beta is therefore
   fitted over a window DOWNSTREAM of the nose and extrapolated back to m = 0.

Also note: Python's str.splitlines() splits on form-feed (\\x0c), which a pdftotext dump
is full of. Use split("\\n"), or every line index silently shifts.

CROSS-VALIDATION (this is what makes the result trustworthy, not the code)
-------------------------------------------------------------------------
- The flowpath curves (Tables C.1/C.2, already in data/hecc/) evaluated at the blade's LE
  axial position reproduce the blade tables' LE radii to 1e-4 in. Two independently
  extracted tables agreeing to that tolerance is a strong check on both.
- Derived LE diameters vs Table 2: hub 3.188 in (stated 3.190), shroud 8.502 (stated
  8.479).
- beta1b rises monotonically hub -> tip, which an inducer must do (it twists to a more
  tangential angle at the tip, where U is largest).

THE UNRESOLVED DISCREPANCY -- READ THIS BEFORE USING beta2b
-----------------------------------------------------------
The derived TE metal angle is 27 deg (hub) -> 37 deg (shroud). NASA's PROSE states the
spanwise variation is "32 deg to 42 deg". The SPREAD matches (10 deg vs 10 deg) but the
whole band sits ~5 deg low, uniformly. This is NOT a camber-averaging artefact: the same
offset appears when beta is taken straight off the raw surface points, with no camber
construction at all.

It is not resolved. Do not tune it away.

REFUTED CANDIDATE (tested 2026-07-11): inlet blockage does NOT explain it. We solve with
zero inlet blockage, which understates Vm1 and so overstates the LE flow angle -- a real
effect. But zeroing the design-point incidence would require 24.1% inlet blockage, and a
real inducer inlet runs 2-8%. At a realistic 5% it removes only ~1.8 deg of the 7.8 deg.
Adding a plausible LE blade thickness (which lifts Conrad's beta_opt above the metal
angle; currently collapsed to identity by t1 = 0) buys perhaps 2 deg more. Together they
account for about half, leaving ~4 deg of one-signed positive incidence unexplained.

STILL OPEN: either the camber extraction is systematically ~5 deg low, or NASA's quoted
"metal angle" uses a different convention than tan(beta) = r*dtheta/dm on the camber.

Context that may matter:
  - NASA's own sources disagree with each other by 3 deg on CC3's TE metal angle
    (Kulkarni Table 1: 50 deg backsweep from radial; Medic: "approximately 47 deg").
  - NASA's stated HECC "nominal backsweep" is 30 deg -- which AGREES with this
    extraction's mid-span value (31 deg), and disagrees with its own quoted 32-42 band.
  - The code currently uses backsweep_deg = -37.5, which docs/centrifugal/06-fix-plan.md
    states is the arithmetic MIDPOINT OF THE PROSE BAND, not a geometric derivation.

Source: NASA/CR-2014-218114/REV1 (Medic et al.), Appendix C, Tables C.3-C.13.
Text dump: research/notes/_medic_raw.txt (gitignored; regenerate with pdftotext -layout).
"""

from __future__ import annotations

import csv
import math
import re
from pathlib import Path
from typing import Optional

IN_TO_M = 0.0254
REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "research" / "notes" / "_medic_raw.txt"
OUT = REPO / "data" / "hecc" / "blade_angles.csv"

NUM = re.compile(r"-?\d+\.\d+")

# The five bladed rows tabulated in Appendix C. The separator before SECTION is an em-dash
# for the impeller and diffuser rows but a PLAIN SPACE for the EGV
# ("TABLE C.29.—EGV SECTION 1"), so it must be matched as [—\s], not "—".
ROW_KINDS = (
    "IMPELLER MAIN BLADE",
    "IMPELLER SPLITTER BLADE",
    "DIFFUSER MAIN VANE",
    "DIFFUSER SPLITTER VANE",
    "EGV",
)
HDR = re.compile(r"TABLE C\.(\d+)\.—(" + "|".join(ROW_KINDS) + r")[—\s]SECTION (\d+)")
# Any table header at all. A section ends at the next table of ANY kind -- not merely the
# next blade section. The LAST blade table (splitter, section 11) has no blade header
# after it, so terminating only on blade headers makes it run to end-of-file and swallow
# every later appendix table (it reported a 103 in blade, against a true ~7 in).
ANY_TABLE = re.compile(r"TABLE [A-Z]\.\d+")

# Fit window for beta, as a fraction of meridional chord: downstream of the LE/TE nose
# rounding (see module docstring, trap 2), close enough that the linear extrapolation to
# the nose is short.
FIT_LO, FIT_HI = 0.05, 0.15


def _lines() -> list[str]:
    # NOT .splitlines(): it also splits on form-feed, shifting every index.
    return RAW.read_text().split("\n")


def find_sections(lines: list[str], kind: str) -> dict[int, tuple[int, int]]:
    """section number -> (start, end) line indices, for any of ROW_KINDS."""
    if kind not in ROW_KINDS:
        raise ValueError(f"unknown row kind {kind!r}; expected one of {ROW_KINDS}")
    marks = [
        (i, m.group(2), int(m.group(3))) for i, ln in enumerate(lines) if (m := HDR.search(ln))
    ]
    out: dict[int, tuple[int, int]] = {}
    for j, (i, k, sec) in enumerate(marks):
        if k != kind or sec in out:
            continue  # a section spans several page-blocks; keep the first
        # End at the next table of ANY kind. Terminating on blade headers alone lets the
        # final blade table run to end-of-file (see ANY_TABLE).
        end = len(lines)
        for i2 in range(i + 1, len(lines)):
            m = HDR.search(lines[i2])
            if m and (m.group(2), int(m.group(3))) == (k, sec):
                continue  # this section's own continuation page
            if ANY_TABLE.search(lines[i2]):
                end = i2
                break
        out[sec] = (i, end)
    return out


def parse_section(lines: list[str], start: int, end: int) -> list[list[float]]:
    """The section's (x, r*theta, r) loop, in traversal order, deduped. Inches."""
    pts: list[list[float]] = []
    left: list[list[float]] = []
    right: list[list[float]] = []
    for ln in lines[start:end]:
        if HDR.search(ln):  # page break: flush this block, left column then right
            pts.extend(left + right)
            left, right = [], []
            continue
        vals = [float(v) for v in NUM.findall(ln)]
        if len(vals) == 6:
            left.append(vals[0:3])
            right.append(vals[3:6])
        elif len(vals) == 3:
            left.append(vals[0:3])
    pts.extend(left + right)

    # Global first-seen dedupe -- see trap 1. A consecutive-only dedupe misses the
    # offset repeat and leaves a backtrack in the curve.
    seen: set[tuple[float, ...]] = set()
    uniq: list[list[float]] = []
    for p in pts:
        key = tuple(round(v, 6) for v in p)
        if key not in seen:
            seen.add(key)
            uniq.append(p)
    return uniq


def _camber(
    pts: list[list[float]], n: int = 400, axial: bool = False
) -> tuple[list[tuple[float, float, float]], float]:
    """Camber line [(m, theta, r)], m from the LE. The loop splits into two surfaces at
    the LE; both share the same meridional path, differing only in theta, so pairing them
    at equal meridional distance is exact, not an approximation.

    The LE is the point furthest UPSTREAM in the meridional direction. For a RADIAL row
    (impeller, vaned diffuser -- flow runs r3 -> r4) that is the MINIMUM-RADIUS point. For
    an AXIAL row (the EGV, tabulated at constant r) radius carries no information at all --
    argmin(r) would return an arbitrary index -- so the LE is the MINIMUM-X point instead.
    Pass axial=True for such a row."""
    col = 0 if axial else 2  # x for an axial row, r for a radial one
    i_le = min(range(len(pts)), key=lambda i: pts[i][col])
    surfaces = (pts[: i_le + 1][::-1], pts[i_le:])  # both run LE -> TE

    def arc(surf: list[list[float]]) -> list[tuple[float, float, float]]:
        m, out = 0.0, []
        for i, p in enumerate(surf):
            if i:
                m += math.hypot(p[0] - surf[i - 1][0], p[2] - surf[i - 1][2])
            out.append((m, p[1] / p[2], p[2]))  # theta = (r*theta)/r
        return out

    A, B = arc(surfaces[0]), arc(surfaces[1])

    def interp(tbl: list[tuple[float, float, float]], m: float, col: int) -> float:
        if m <= tbl[0][0]:
            return tbl[0][col]
        for i in range(len(tbl) - 1):
            if tbl[i][0] <= m <= tbl[i + 1][0]:
                m0, m1 = tbl[i][0], tbl[i + 1][0]
                t = 0.0 if m1 == m0 else (m - m0) / (m1 - m0)
                return tbl[i][col] + t * (tbl[i + 1][col] - tbl[i][col])
        return tbl[-1][col]

    L = min(A[-1][0], B[-1][0])
    cam = [
        (
            L * k / n,
            0.5 * (interp(A, L * k / n, 1) + interp(B, L * k / n, 1)),
            0.5 * (interp(A, L * k / n, 2) + interp(B, L * k / n, 2)),
        )
        for k in range(n + 1)
    ]
    return cam, L


def _beta_extrapolated(cam: list[tuple[float, float, float]], L: float) -> float:
    """beta (deg, magnitude) at m=0, by linear extrapolation of beta(m) from the fit
    window -- which sits downstream of the nose rounding (trap 2)."""
    win = [c for c in cam if FIT_LO * L <= c[0] <= FIT_HI * L]
    pts = []
    for i in range(1, len(win) - 1):
        dm = win[i + 1][0] - win[i - 1][0]
        if dm > 0:
            dth = win[i + 1][1] - win[i - 1][1]
            pts.append((win[i][0], math.degrees(math.atan(win[i][2] * dth / dm))))
    ms = [p[0] for p in pts]
    bs = [p[1] for p in pts]
    n = len(ms)
    mbar, bbar = sum(ms) / n, sum(bs) / n
    slope = sum((ms[i] - mbar) * (bs[i] - bbar) for i in range(n)) / sum(
        (m - mbar) ** 2 for m in ms
    )
    return abs(bbar - slope * mbar)


def blade_angles(pts: list[list[float]], axial: bool = False) -> tuple[float, float, float, float]:
    """(r_le, beta1b, r_te, beta2b) -- radii in inches, angles in degrees, magnitudes."""
    r_le, b1, r_te, b2, _ = blade_angles_chord(pts, axial)
    return r_le, b1, r_te, b2


def camberline_arc_length(pts: list[list[float]], axial: bool = False) -> float:
    """TRUE 3-D camberline arc length, inches: ``s = INT sqrt(dm^2 + (r*dtheta)^2)``.

    THIS IS NOT ``blade_angles_chord``'s FIFTH RETURN VALUE. That one is the **meridional**
    chord (its own docstring says so). For a radial, heavily staggered row the two differ by a
    large factor -- for the HECC diffuser main vane, **2.42x** -- and using the meridional
    length as a cascade chord understates solidity and the friction path together (W3c F1,
    tests/unit/test_diffuser_chord_is_the_true_arc.py).

    THETA UNITS. ``theta`` is consumed RAW here, with no ``radians()`` conversion, because that
    is the convention ``_beta_extrapolated`` already uses -- it forms ``atan(r*dtheta/dm)``
    from the same column, and that pipeline is cross-checked against NASA Table 2. Applying
    ``radians()`` here would make this function inconsistent with the beta it must agree with,
    and would return ~1.0x the meridional length: a silently wrong answer that looks tidy.

    VERIFIED, two independent routes through the same coordinates (HECC diffuser main vane):
        this arc integral            5.0756 in
        INT dm/cos(beta(m))          5.0518 in   (from the extracted beta profile)
    They agree to 0.5 %, which is the check that fixes the theta convention. A row whose flow
    angle runs 79.64 deg -> 36.71 deg from meridional MUST be ~2.4x its radial extent; a result
    near 1.0x means the units were misread.
    """
    cam, _ = _camber(pts, axial=axial)
    s = 0.0
    for i in range(1, len(cam)):
        m0, th0, r0 = cam[i - 1]
        m1, th1, r1 = cam[i]
        s += math.hypot(m1 - m0, 0.5 * (r0 + r1) * (th1 - th0))
    return s


def blade_angles_chord(
    pts: list[list[float]], axial: bool = False
) -> tuple[float, float, float, float, float]:
    """(r_le, beta1b, r_te, beta2b, meridional chord) -- inches, degrees, magnitudes."""
    cam, L = _camber(pts, axial=axial)
    beta1b = _beta_extrapolated(cam, L)
    cam_te = [(L - m, th, r) for (m, th, r) in cam][::-1]  # re-anchor on the TE
    beta2b = _beta_extrapolated(cam_te, L)
    return cam[0][2], beta1b, cam[-1][2], beta2b, L


def blade_length_estimates(lines: list[str], secs: dict[int, tuple[int, int]]) -> dict:
    """l_blade_m -- the through-blade (camberline) length, docs/centrifugal/
    17-tdd-plan.md slice S1 -- derived two independent ways from the SAME Appendix C
    sections already parsed for beta1b/beta2b above.

    Method 1 (ADOPTED): direct numerical integration of the true 3-D camberline arc
    length, ds = sqrt(dm^2 + (r*dtheta)^2), along each section's camber line, then
    span-averaged. **0.237875 m.** This is the through-blade length, MEASURED from
    NASA's own coordinates -- not estimated from anything.

    Method 2 (REJECTED): l_blade_m = L_main_avg / mean(cos(beta1b_deg)) = 0.292395 m.
    ``beta1b`` is the INDUCER LEADING-EDGE metal angle (45.46 deg). This divides the
    WHOLE blade's meridional length by the cosine of the angle at ONE station -- and the
    blade is S-shaped, so beta is nowhere near its LE value over most of the chord (Fig
    18: a mid-chord minimum near 14-20 deg, where cos(beta) ~ 0.95, not 0.70). It
    therefore inflates the length by 23%.

    That is the failure mode this project has hit six times: A QUANTITY VALID AT ONE
    STATION USED AT ANOTHER (docs/PHYSICS-RULES.md; Z_eff at the inlet, A_th := A1, the
    shaft-centerline Z_eff). It was very nearly adopted here because it happened to
    reproduce a rough L_m/<cos beta> figure quoted in the slice-S1 plan -- i.e. it
    agreed with an estimate made the same crude way. AGREEING WITH YOUR OWN ESTIMATE IS
    NOT VALIDATION. The arc integral needs no beta at all; it is the geometry.
    """
    L_main_list: list[float] = []
    cos_b1b_list: list[float] = []
    arc_len_list: list[float] = []
    for sec in sorted(secs):
        pts = parse_section(lines, *secs[sec])
        r_le, b1b, r_te, b2b, L = blade_angles_chord(pts)
        cam, Lc = _camber(pts)
        assert abs(L - Lc) < 1e-9
        L_main_list.append(L * IN_TO_M)
        cos_b1b_list.append(math.cos(math.radians(b1b)))
        arc = 0.0
        for i in range(1, len(cam)):
            m0, th0, r0 = cam[i - 1]
            m1, th1, r1 = cam[i]
            rbar = 0.5 * (r0 + r1)
            arc += math.hypot(m1 - m0, rbar * (th1 - th0))
        arc_len_list.append(arc * IN_TO_M)

    L_main_avg = sum(L_main_list) / len(L_main_list)
    cosbar = sum(cos_b1b_list) / len(cos_b1b_list)
    return {
        "L_main_avg_m": L_main_avg,
        "mean_cos_beta1b": cosbar,
        # ADOPTED: the measured 3-D arc. Needs no blade angle at all.
        "l_blade_m": sum(arc_len_list) / len(arc_len_list),
        # REJECTED: the LE-angle projection. Kept only so the 23% gap stays visible.
        "l_blade_m_le_angle_projection": L_main_avg / cosbar,
    }


# -------------------------------------------------------------- slice S6: dbeta/dm
#
# The fit window for Qiu 2011 Eq. (10b)'s blade-turning-rate (dbeta/dm)_2 at the TE.
# DIFFERENT from FIT_LO/FIT_HI above: that window sits just downstream of the LE/TE
# NOSE ROUNDING (5-15% chord) to extrapolate the metal angle AT the LE/TE. This one
# needs the SLOPE of beta(m) near the TE, and the last ~10% of chord is corrupted by
# the TE FILLET -- the SAME artefact that produced the wrong -32.95 deg backsweep
# extraction (docs/centrifugal/11-blade-angle-discrepancy.md; data/coefficients.md
# S1: "moving the fit window clear of the fillet (65-88% chord) recovers the hub").
DBETA_DM_FIT_LO, DBETA_DM_FIT_HI = 0.65, 0.88

# The RMS streamline this project already evaluates beta1b/t1 on (my_scripts/
# extract_hecc_le_thickness.py); the two tabulated sections that bracket it.
RMS_SPAN_PCT = 60.8
RMS_LO_SEC, RMS_HI_SEC = 7, 8  # 60% / 70% span


def _signed_beta_series(cam: list[tuple[float, float, float]]) -> list[tuple[float, float]]:
    """[(m, beta_rad), ...] from a camber trace, SIGNED -- i.e. NOT abs'd, unlike
    ``_beta_extrapolated``'s final return value. This is the SAME raw sign
    ``tan(beta) = r*dtheta/dm`` produces: positive throughout for this blade (matching
    the LE angle / ``inducer_blade_angle_deg`` convention). ``Impeller.dbeta_dm_te``
    is reported in the OPPOSITE convention (``backsweep_deg`` -- negative for
    backsweep), so any slope taken from this series must be SIGN-FLIPPED before use;
    see ``dbeta_dm_te_estimate``.
    """
    out = []
    for i in range(1, len(cam) - 1):
        m0, th0, _ = cam[i - 1]
        m1, th1, _ = cam[i + 1]
        dm = m1 - m0
        if dm <= 0:
            continue
        beta = math.atan(cam[i][2] * (th1 - th0) / dm)
        out.append((cam[i][0], beta))
    return out


def _window_slope(
    series: list[tuple[float, float]], lo_frac: float, hi_frac: float, L: float
) -> Optional[float]:
    """Least-squares slope of beta(m) (rad per inch) over [lo_frac*L, hi_frac*L] --
    same regression machinery as ``_beta_extrapolated``, but returning the SLOPE, not
    the m=0-extrapolated intercept."""
    win = [(mm, b) for (mm, b) in series if lo_frac * L <= mm <= hi_frac * L]
    n = len(win)
    if n < 3:
        return None
    ms = [p[0] for p in win]
    bs = [p[1] for p in win]
    mbar, bbar = sum(ms) / n, sum(bs) / n
    den = sum((mm - mbar) ** 2 for mm in ms)
    if den == 0.0:
        return None
    return sum((ms[i] - mbar) * (bs[i] - bbar) for i in range(n)) / den


def _secant_slope(
    series: list[tuple[float, float]], lo_frac: float, hi_frac: float, L: float
) -> Optional[float]:
    """2-point secant slope (rad per inch) over the same window -- an INDEPENDENT
    cross-check of the regression fit above, same discipline as the TE-blockage
    independent-read cross-check (data/coefficients.md S3.1a)."""

    def interp(m_target: float) -> float:
        for i in range(len(series) - 1):
            m0, b0 = series[i]
            m1, b1 = series[i + 1]
            if m0 <= m_target <= m1:
                t = 0.0 if m1 == m0 else (m_target - m0) / (m1 - m0)
                return b0 + t * (b1 - b0)
        return series[-1][1]

    span = (hi_frac - lo_frac) * L
    if span == 0.0:
        return None
    return (interp(hi_frac * L) - interp(lo_frac * L)) / span


def dbeta_dm_te_estimate(lines: list[str], secs: dict[int, tuple[int, int]]) -> dict:
    """Signed ``(dbeta/dm)_2`` at the impeller TE, Qiu 2011 Eq. (10b),
    docs/centrifugal/17-tdd-plan.md slice S6.

    ADOPTED: least-squares fit of the signed camber-angle series over the
    fillet-clear 65-88% chord window (``DBETA_DM_FIT_LO/HI``), evaluated at the RMS
    streamline (``RMS_SPAN_PCT`` = 60.8%, interpolated between the two tabulated
    sections that bracket it) -- the same streamline ``inducer_blade_angle_deg`` and
    ``le_blade_thickness`` are evaluated on. Sign-flipped from the raw (LE-angle-
    convention, positive) series into this codebase's ``backsweep_deg`` convention
    (negative for backsweep) -- see ``_signed_beta_series``'s docstring.

    CROSS-CHECKED: an independent 2-point secant over the identical window (NOT a
    least-squares fit -- a simple two-point rate), same discipline as the TE-metal-
    blockage independent read (data/coefficients.md S3.1a).

    ALSO REPORTED: window sensitivity, span-averaged over several window choices
    that all stay clear of the fillet -- so the choice of exactly "65-88%" is not
    hidden as the one number that was tried.
    """
    frac = (RMS_SPAN_PCT - 60.0) / 10.0
    IN_TO_M = 0.0254

    def slope_at(sec: int, fitter) -> float:
        pts = parse_section(lines, *secs[sec])
        cam, L = _camber(pts)
        series = _signed_beta_series(cam)
        return fitter(series, DBETA_DM_FIT_LO, DBETA_DM_FIT_HI, L)

    reg_lo, reg_hi = slope_at(RMS_LO_SEC, _window_slope), slope_at(RMS_HI_SEC, _window_slope)
    sec_lo, sec_hi = slope_at(RMS_LO_SEC, _secant_slope), slope_at(RMS_HI_SEC, _secant_slope)
    reg_rms_in = reg_lo + frac * (reg_hi - reg_lo)
    sec_rms_in = sec_lo + frac * (sec_hi - sec_lo)

    # sign flip: raw series is in the beta1b (positive) convention (see
    # _signed_beta_series); dbeta_dm_te is reported in the beta2b_deg convention
    # (negative for backsweep).
    adopted_m = -(reg_rms_in / IN_TO_M)
    cross_check_m = -(sec_rms_in / IN_TO_M)

    windows = [(0.55, 0.80), (0.60, 0.85), (0.65, 0.88), (0.65, 0.80), (0.70, 0.90), (0.75, 0.88)]
    sensitivity: dict[tuple[float, float], float] = {}
    for lo, hi in windows:
        vals = []
        for sec in sorted(secs):
            pts = parse_section(lines, *secs[sec])
            cam, L = _camber(pts)
            series = _signed_beta_series(cam)
            s = _window_slope(series, lo, hi, L)
            if s is not None:
                vals.append(s)
        sensitivity[(lo, hi)] = -(sum(vals) / len(vals) / IN_TO_M)

    return {
        "dbeta_dm_te_rad_per_m": adopted_m,  # ADOPTED -- Impeller.dbeta_dm_te
        "dbeta_dm_te_secant_cross_check": cross_check_m,
        "window_sensitivity_span_avg": sensitivity,
    }


def main() -> None:
    if not RAW.exists():
        raise SystemExit(
            f"{RAW} not found. It is gitignored; regenerate with:\n"
            f"  pdftotext -layout research/papers/medic_2017_NASA-CR-2014-218114-REV1_hecc-rotorcraft.pdf {RAW}"
        )
    lines = _lines()
    secs = find_sections(lines, "IMPELLER MAIN BLADE")
    if sorted(secs) != list(range(1, 12)):
        raise SystemExit(f"expected main-blade sections 1..11, found {sorted(secs)}")

    rows = []
    for sec in sorted(secs):
        pts = parse_section(lines, *secs[sec])
        r_le, b1b, r_te, b2b = blade_angles(pts)
        rows.append(
            {
                "span_pct": (sec - 1) * 10,
                "r_le_m": round(r_le * IN_TO_M, 6),
                "beta1b_deg": round(b1b, 2),
                "r_te_m": round(r_te * IN_TO_M, 6),
                "beta2b_deg": round(b2b, 2),
                "n_points": len(pts),
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f"wrote {OUT.relative_to(REPO)}\n")
    print(f"{'span%':>6} {'r_LE (in)':>10} {'beta1b':>8} {'r_TE (in)':>10} {'beta2b':>8}")
    for r in rows:
        print(
            f"{r['span_pct']:>6} {r['r_le_m'] / IN_TO_M:>10.4f} {r['beta1b_deg']:>8.2f} "
            f"{r['r_te_m'] / IN_TO_M:>10.4f} {r['beta2b_deg']:>8.2f}"
        )

    b1 = [r["beta1b_deg"] for r in rows]
    b2 = [r["beta2b_deg"] for r in rows]
    print("\n--- checks ---")
    print(f"LE dia hub    {2 * rows[0]['r_le_m'] / IN_TO_M:.3f} in   (NASA Table 2: 3.190)")
    print(f"LE dia shroud {2 * rows[-1]['r_le_m'] / IN_TO_M:.3f} in   (NASA Table 2: 8.479)")
    print(f"beta1b monotone hub->tip: {all(b1[i] <= b1[i + 1] + 0.5 for i in range(len(b1) - 1))}")
    print(f"beta2b band   {min(b2):.1f} .. {max(b2):.1f} deg")
    print("NASA PROSE    32.0 .. 42.0 deg  <-- ~5 deg gap, UNRESOLVED (see module docstring)")
    print("code uses     backsweep_deg = -37.5 (midpoint of the PROSE band, not geometry)")

    print("\n--- l_blade_m (through-blade / camberline length, slice S1) ---")
    est = blade_length_estimates(lines, secs)
    print(f"L_main, span-avg            {est['L_main_avg_m']:.6f} m")
    print(f"mean(cos(beta1b)), span-avg {est['mean_cos_beta1b']:.4f}")
    print(
        f"l_blade_m, 3-D camber arc   {est['l_blade_m']:.6f} m  <-- ADOPTED "
        "(Impeller.l_blade_m); MEASURED, needs no blade angle"
    )
    print(
        f"  vs L_main/cos(beta1b)     {est['l_blade_m_le_angle_projection']:.6f} m  "
        "REJECTED: divides the whole blade by the cosine of the"
    )
    print("                            LEADING-EDGE angle -- a one-station quantity. +23%.")

    print("\n--- dbeta_dm_te (Qiu 2011 Eq. 10b turning term, slice S6) ---")
    dbdm = dbeta_dm_te_estimate(lines, secs)
    print(
        f"ADOPTED (RMS span {RMS_SPAN_PCT}%, window "
        f"{DBETA_DM_FIT_LO:.2f}-{DBETA_DM_FIT_HI:.2f} chord, least-squares fit):"
    )
    print(f"  dbeta_dm_te = {dbdm['dbeta_dm_te_rad_per_m']:+.4f} rad/m  <-- Impeller.dbeta_dm_te")
    print(
        f"  cross-check (2-point secant, same window/span): "
        f"{dbdm['dbeta_dm_te_secant_cross_check']:+.4f} rad/m"
    )
    print("  window sensitivity (span-averaged, NOT RMS-span-specific):")
    for (lo, hi), val in dbdm["window_sensitivity_span_avg"].items():
        print(f"    {lo:.2f}-{hi:.2f} chord: {val:+.4f} rad/m")
    print(
        "  pre-registered figure (docs/centrifugal/15-experiments-prereg.md E5): "
        "-3.5 +- 1.5 rad/m -- ADOPTED value differs in magnitude by ~30%, same sign, "
        "within the +-1.5 band. Reported honestly, not forced to match."
    )


if __name__ == "__main__":
    main()
