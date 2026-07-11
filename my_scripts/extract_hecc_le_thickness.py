"""Derive the impeller main-blade LE TANGENTIAL THICKNESS ``t_1xi`` that Conrad's
blockage-corrected optimum-incidence angle needs (``turbodesign/centrifugal/losses.py``,
``ImpellerIncidenceConrad``; ``Impeller.le_blade_thickness`` in
``turbodesign/centrifugal/components.py``), evaluated at the INDUCER THROAT station, on
the RMS streamline (60.8% span).

    uv run python my_scripts/extract_hecc_le_thickness.py

WHAT "LE THICKNESS" MEANS HERE, AND WHY THE THROAT
----------------------------------------------------
NASA's tabulated Appendix C main-blade sections meet the two surfaces (pressure,
suction) at a single mathematical POINT at the tabulated LE: t(m=0) = 0 EXACTLY, at
every span. ``Impeller.le_blade_thickness`` currently defaults to 0.0 -- that is not a
placeholder, it is the literal, correct answer to "thickness AT the tabulated LE", and
it collapses Conrad's blockage correction to the identity (``beta_opt == beta_1b``,
component.py's own comment calls this "the correct BOUNDARY CASE, not a fudge").

But the blade is a real wedge with a finite nose an instant downstream, and t(m) grows
FAST: measured at the RMS span in an earlier pass (claude-mem observation "LE blade
thickness measured and verified...", 2026-07-11 13:32), t = 0.1004 in @0.5% chord,
0.1238 @1%, 0.1432 @2%, 0.1587 @5%, 0.1689 @10%. "LE thickness" is therefore
inescapably a STATION CHOICE -- there is no chord position at which both "t is
nonzero" and "t is the tabulated LE value" are simultaneously true. That earlier pass
picked a fixed, arbitrary 5%-chord station. This script instead pins the station to a
GEOMETRIC FEATURE that is already computed elsewhere for an unrelated reason (choking):
the INDUCER THROAT, i.e. the meridional location where the passage between two adjacent
main blades is narrowest. That is the station at which the incoming flow's PASSAGE
BLOCKAGE is actually established -- which is exactly the physical quantity Conrad's
correction is trying to represent -- so it is a defensible, re-derivable choice, not a
free parameter. If the throat turns out to sit somewhere that makes "LE thickness" a
misnomer (e.g. deep in the passage, not near the LE), this script says so loudly rather
than quietly reporting a number (see the SANITY heading in the printed output).

REUSE, NOT COPY-PASTE
----------------------
The throat's location on the blade (per span section: which point ``P`` on the
UNROTATED main blade the minimum-distance cut touches) is obtained by IMPORTING AND
CALLING ``extract_hecc_throat_areas.inducer_throat()`` directly -- the minimum-distance
search itself is not reimplemented. This script adds only what ``inducer_throat()``
does not compute: WHERE on the blade's own meridional chord that throat point sits
(%m), and the TANGENTIAL THICKNESS of the blade PROFILE at that %m. That is a property
of one blade's two surfaces (pressure vs. suction, same blade); it is a different
quantity from the throat GAP ``o`` between ADJACENT blades that ``inducer_throat()``
already reports as ``o_m`` -- do not confuse the two.

One helper could not be reused as-is. ``extract_hecc_blade_angles._camber()`` merges
the two surfaces into a single, r-NORMALISED camber line (``theta = r*theta/r``) built
for fitting a blade ANGLE. Thickness needs the two surfaces kept SEPARATE and
``r*theta`` left UNDIVIDED, because NASA's own tabulated quantity is directly
``r*theta`` (inches) and t(m) = |r*theta_pressure(m) - r*theta_suction(m)| is exactly
that. So ``_surface_arcs()`` below is a deliberate, minimal reimplementation of
``_camber``'s LE-split / arc-length loop (same ``argmin(r)`` LE convention that
``extract_hecc_blade_angles.py`` validated against NASA's own LE diameters to 1e-4 in)
-- it is not a copy of unrelated code, and it is about 15 lines.

METHOD, PER SPAN SECTION
--------------------------
1. Call ``inducer_throat()`` (unmodified, imported) to get, per section, the throat
   point ``P`` -- a point on the UNROTATED main blade's surface loop, already
   constrained by that function's own mask to lie upstream of the splitter LE.
2. Split the same section's raw (x, r*theta, r) loop into its two surfaces at the LE
   (min-r point, same convention as ``_camber``), and build a cumulative meridional
   arc-length table for each, in the ORIGINAL tabulated inches -- no unit games.
3. Locate which surface, and where along it (meridional arc length ``m``, hence %m of
   the section's meridional chord ``L``), the throat point ``P`` sits, by a
   point-to-segment search against that surface's tabulated vertices -- reusing
   ``extract_hecc_throat_areas._pt_seg``, the SAME point-to-segment primitive the
   throat search itself is built on. ``P`` is guaranteed by construction to lie
   (near-)exactly on this loop, so the residual distance is a direct correctness check,
   printed per section: if it is not ~0, the location is not trustworthy and this
   script says so.
4. Interpolate BOTH surfaces' tabulated r*theta at that same ``m`` and difference them:
   t(m) = |r*theta_A(m) - r*theta_B(m)|.
5. Interpolate t, %m and pitch across span to the RMS streamline (60.8%), between
   section 7 (60% span) and section 8 (70% span), linearly in span_pct.

``RMS_SPAN_PCT = 60.8`` and ``BETA_1B_RMS_DEG = 45.46`` are NOT re-derived here -- they
are taken as given, established facts from
``turbodesign/centrifugal/components.py``'s own docstring (itself sourced from
``data/hecc/blade_angles.csv``). Re-deriving *why* the RMS streamline lands at 60.8%
(as opposed to, e.g., the ~56.9% a naive linear interpolation of hub/shroud LE radii
would give -- printed below as a diagnostic, not used) is a different, already-flagged,
still-open question (see ``extract_hecc_blade_angles.py``'s "UNRESOLVED DISCREPANCY"
section) and is out of scope for this script, which is only about ``t_1xi``.

Source: NASA/CR-2014-218114/REV1 (Medic et al.), Appendix C, Tables C.3-C.13 (impeller
main blade). Text dump: research/notes/_medic_raw.txt (gitignored; regenerate with
``pdftotext -layout``).
"""

from __future__ import annotations

import math

from extract_hecc_blade_angles import IN_TO_M, blade_angles
from extract_hecc_throat_areas import Z_IMP_MAIN, _pt_seg, inducer_throat, load

# Established elsewhere (turbodesign/centrifugal/components.py docstring; sourced from
# data/hecc/blade_angles.csv). NOT re-derived here -- see module docstring.
BETA_1B_RMS_DEG = 45.46
RMS_SPAN_PCT = 60.8
SEC_LO, SEC_HI = 7, 8  # span 60%, 70% -- the two tabulated sections bracketing the RMS
SPAN_LO, SPAN_HI = 60.0, 70.0


def _surface_arcs(
    pts: list[list[float]],
) -> tuple[list[tuple[float, float, float, float]], list[tuple[float, float, float, float]], float]:
    """Split a section's raw (x, r*theta, r) loop into its two surfaces at the LE and
    build a cumulative meridional arc-length table for each, entries (m, x, r*theta, r),
    all in the ORIGINAL tabulated inches. See module docstring for why this cannot just
    call ``extract_hecc_blade_angles._camber`` (which merges the surfaces and normalises
    r*theta by r; we need both kept apart and undivided).

    LE convention: the min-r point, IDENTICAL to ``_camber``'s "radial row" rule
    (impeller main blade), validated there against NASA's own LE diameters to 1e-4 in.
    """
    i_le = min(range(len(pts)), key=lambda i: pts[i][2])
    surfaces = (pts[: i_le + 1][::-1], pts[i_le:])  # both LE -> TE

    def arc(surf: list[list[float]]) -> list[tuple[float, float, float, float]]:
        m, out = 0.0, []
        for i, p in enumerate(surf):
            if i:
                m += math.hypot(p[0] - surf[i - 1][0], p[2] - surf[i - 1][2])
            out.append((m, p[0], p[1], p[2]))  # (m_in, x_in, rtheta_in, r_in)
        return out

    A, B = arc(surfaces[0]), arc(surfaces[1])
    L = min(A[-1][0], B[-1][0])  # meridional chord, same convention as blade_angles_chord
    return A, B, L


def _interp(tbl: list[tuple[float, float, float, float]], m: float, col: int) -> float:
    """Linear interpolation of column `col` of an arc table at meridional distance m."""
    if m <= tbl[0][0]:
        return tbl[0][col]
    for i in range(len(tbl) - 1):
        if tbl[i][0] <= m <= tbl[i + 1][0]:
            m0, m1 = tbl[i][0], tbl[i + 1][0]
            t = 0.0 if m1 == m0 else (m - m0) / (m1 - m0)
            return tbl[i][col] + t * (tbl[i + 1][col] - tbl[i][col])
    return tbl[-1][col]


def _locate(
    arc_tbl: list[tuple[float, float, float, float]], target_xyz: tuple[float, float, float]
) -> tuple[float, float]:
    """Where on this surface (meridional arc length m, inches) does `target_xyz` sit?

    `target_xyz` is guaranteed BY CONSTRUCTION (it is the throat point `P` returned by
    `inducer_throat()`'s own min-distance search) to lie on ONE of a section's two
    surfaces, either exactly at a tabulated vertex or linearly between two adjacent
    ones. This function finds the closest segment of THIS surface (reusing
    `extract_hecc_throat_areas._pt_seg`, the identical point-to-segment primitive the
    throat search itself uses) and returns (residual distance in metres, m in inches).
    A large residual means `target_xyz` is NOT on this surface (try the other one) --
    or, if neither surface matches, the location is untrustworthy and must be reported,
    not silently accepted.
    """
    xyz = [
        (x * IN_TO_M, r * IN_TO_M * math.cos((rth / r)), r * IN_TO_M * math.sin((rth / r)))
        for (_m, x, rth, r) in arc_tbl
    ]
    best = (float("inf"), arc_tbl[0][0])
    for i in range(1, len(xyz)):
        d, q = _pt_seg(target_xyz, xyz[i - 1], xyz[i])
        if d < best[0]:
            seg_len = math.dist(xyz[i - 1], xyz[i])
            frac = 0.0 if seg_len == 0.0 else math.dist(xyz[i - 1], q) / seg_len
            m0, m1 = arc_tbl[i - 1][0], arc_tbl[i][0]
            best = (d, m0 + frac * (m1 - m0))
    return best


def per_section_thickness() -> list[dict]:
    """For every one of the 11 tabulated main-blade sections: locate the throat (via
    `inducer_throat()`, imported/called, not reimplemented), find its %m of meridional
    chord, and measure the tangential blade thickness t there."""
    rows, _A_th, _m_abs, _m_rel, _r_split_le = inducer_throat()
    main = load("IMPELLER MAIN BLADE")

    out = []
    for row in rows:
        s = row["sec"]
        pts = main[s]
        A, B, L = _surface_arcs(pts)
        P = row["P"]  # Cartesian point on the UNROTATED blade, upstream-of-splitter masked

        dA, mA = _locate(A, P)
        dB, mB = _locate(B, P)
        if dA <= dB:
            surf_id, resid, m_th = "pressure-or-suction[0]", dA, mA
        else:
            surf_id, resid, m_th = "pressure-or-suction[1]", dB, mB

        t_in = abs(_interp(A, m_th, 2) - _interp(B, m_th, 2))
        pct_m = 100.0 * m_th / L
        pitch_m = 2.0 * math.pi * row["r_th"] / Z_IMP_MAIN
        out.append(
            {
                "sec": s,
                "span_pct": row["span_pct"],
                "surf": surf_id,
                "resid_m": resid,
                "m_th_in": m_th,
                "L_in": L,
                "pct_m": pct_m,
                "t_in": t_in,
                "t_m": t_in * IN_TO_M,
                "o_gap_in": row["o_m"] / IN_TO_M,
                "pitch_m": pitch_m,
                "pitch_in": pitch_m / IN_TO_M,
                "r_th_m": row["r_th"],
            }
        )
    return out


def _lerp(lo: float, hi: float, frac: float) -> float:
    return lo + frac * (hi - lo)


def main() -> None:
    print("=" * 92)
    print("HECC IMPELLER MAIN-BLADE LE TANGENTIAL THICKNESS -- at the INDUCER THROAT station")
    print("=" * 92)

    rows = per_section_thickness()

    print(
        "\n### 1. PER-SECTION: throat location on the blade's own meridional chord, and the\n"
        "###    blade's tangential thickness t there (NOT the throat GAP o between adjacent\n"
        "###    blades -- that is a different quantity, printed alongside for contrast)."
    )
    hdr = (
        f"{'sec':>4}{'span%':>7}{'throat %m':>11}{'t (in)':>9}{'t (mm)':>9}{'|':>3}"
        f"{'o_gap(in)':>11}{'pitch(in)':>11}{'|':>3}{'resid(m)':>11}"
    )
    print(hdr)
    print("-" * len(hdr))
    for g in rows:
        print(
            f"{g['sec']:>4}{g['span_pct']:>7}{g['pct_m']:>11.3f}{g['t_in']:>9.4f}"
            f"{g['t_m'] * 1e3:>9.3f}{'|':>3}{g['o_gap_in']:>11.4f}{g['pitch_in']:>11.4f}"
            f"{'|':>3}{g['resid_m']:>11.2e}"
        )

    max_resid = max(g["resid_m"] for g in rows)
    print(f"\n  max locate() residual across all 11 sections: {max_resid:.3e} m")
    if max_resid > 1e-6:
        print(
            "  *** SANITY WARNING: residual is not ~0. The throat point P is not landing\n"
            "  *** cleanly on the reconstructed surface loop -- treat the %m/t numbers below\n"
            "  *** with caution; this is a blocking finding, not massaged away."
        )
    else:
        print("  residual ~ machine precision: the throat point P is confirmed to lie exactly")
        print("  on the reconstructed blade surface, so the %m / t location is trustworthy.")

    pct_m_all = [g["pct_m"] for g in rows]
    print(
        f"\n  Throat %m spread across span: {min(pct_m_all):.3f}% .. {max(pct_m_all):.3f}%"
        f" of meridional chord."
    )
    if max(pct_m_all) > 20.0:
        print(
            "  *** LOUD CAVEAT: at least one span section's throat sits beyond 20% chord --"
            "\n  *** far enough downstream that calling this an 'LE thickness' is a stretch."
            "\n  *** Reported anyway, not suppressed."
        )
    else:
        print(
            "  All within the near-LE region (< 20% chord): 'LE thickness at the throat' is"
            "\n  not a misnomer for this geometry."
        )

    # ------------------------------------------------------------------ RMS interpolation
    print(f"\n### 2. INTERPOLATE TO THE RMS STREAMLINE ({RMS_SPAN_PCT}% span)")
    g_lo = next(g for g in rows if g["sec"] == SEC_LO)
    g_hi = next(g for g in rows if g["sec"] == SEC_HI)
    frac = (RMS_SPAN_PCT - SPAN_LO) / (SPAN_HI - SPAN_LO)
    print(
        f"  bracketing sections: sec {SEC_LO} (span {g_lo['span_pct']}%) and "
        f"sec {SEC_HI} (span {g_hi['span_pct']}%); linear-in-span_pct weight = {frac:.4f}"
    )
    print(f"    sec {SEC_LO}: throat at {g_lo['pct_m']:.3f}% m, t = {g_lo['t_in']:.4f} in")
    print(f"    sec {SEC_HI}: throat at {g_hi['pct_m']:.3f}% m, t = {g_hi['t_in']:.4f} in")

    pct_m_rms = _lerp(g_lo["pct_m"], g_hi["pct_m"], frac)
    t_in_rms = _lerp(g_lo["t_in"], g_hi["t_in"], frac)
    t_m_rms = t_in_rms * IN_TO_M
    pitch_in_rms = _lerp(g_lo["pitch_in"], g_hi["pitch_in"], frac)

    print(f"\n  RMS throat location   : {pct_m_rms:.3f}% of meridional chord")
    print(f"  RMS local pitch       : {pitch_in_rms:.4f} in = {pitch_in_rms * IN_TO_M:.6f} m")
    print(f"\n  le_blade_thickness (t_1xi @ RMS, at the throat) = {t_m_rms:.6g} m")
    print(f"                                                   = {t_in_rms:.4f} in")

    # ------------------------------------------------------------------ blockage / beta_opt
    print("\n### 3. IMPLIED INLET BLOCKAGE AND CONRAD beta_opt")
    main_sec = load("IMPELLER MAIN BLADE")
    r1h_in, _b1, _rte, _b2 = blade_angles(main_sec[1])  # hub LE radius, sec 1 (0% span)
    r1s_in, _b1, _rte, _b2 = blade_angles(main_sec[11])  # shroud LE radius, sec 11 (100% span)
    r1h_m, r1s_m = r1h_in * IN_TO_M, r1s_in * IN_TO_M
    # D_1xi = RMS inlet diameter, IDENTICAL formula to
    # turbodesign/centrifugal/losses.py:428 (ImpellerIncidenceConrad.delta_h).
    D_1xi = 2.0 * math.hypot(r1h_m, r1s_m) / math.sqrt(2.0)
    print(f"  r1h (hub LE radius, sec 1)    = {r1h_m:.6f} m ({r1h_in:.4f} in)")
    print(f"  r1s (shroud LE radius, sec 11) = {r1s_m:.6f} m ({r1s_in:.4f} in)")
    print(f"  D_1xi = 2*hypot(r1h,r1s)/sqrt(2) (RMS inlet diameter) = {D_1xi:.6f} m")
    print(
        "  (cross-check, NOT used: naive linear interpolation of blade_angles.csv's r_le\n"
        "   column to 60.8% span lands the RMS streamline at a DIFFERENT span fraction than\n"
        "   60.8% -- flagged as an open, unrelated discrepancy; see module docstring.)"
    )

    Z = Z_IMP_MAIN
    blockage = Z * t_m_rms / (math.pi * D_1xi)
    beta_1b_rad = math.radians(BETA_1B_RMS_DEG)
    beta_opt_rad = math.atan(math.tan(beta_1b_rad) / (1.0 - blockage))
    beta_opt_deg = math.degrees(beta_opt_rad)

    print(f"\n  Z (main blades)        = {Z}")
    print(f"  t_1xi (at throat, RMS) = {t_m_rms:.6g} m")
    print(f"  blockage = Z*t/(pi*D_1xi) = {Z}*{t_m_rms:.6g}/(pi*{D_1xi:.6f}) = {blockage:.5f}")
    print(f"  beta_1b (RMS, given, NOT re-derived here) = {BETA_1B_RMS_DEG:.2f} deg")
    print(f"  beta_opt = atan(tan(beta_1b)/(1-blockage)) = {beta_opt_deg:.3f} deg")
    print(
        f"  incidence added by the blockage correction = {beta_opt_deg - BETA_1B_RMS_DEG:+.3f} deg"
    )

    # ------------------------------------------------------------------ sensitivity block
    print("\n### 4. SENSITIVITY -- t and beta_opt across all 11 span sections")
    print(
        "  Same global D_1xi (fixed, whole-annulus RMS diameter) throughout; beta_1b and t\n"
        "  vary per section (beta_1b from data/hecc/blade_angles.csv / BETA1B_DEG, t from\n"
        "  this script's own throat-station measurement at that section). This is NOT the\n"
        "  RMS answer above -- it exists to show the SPREAD, not to substitute for it."
    )
    from extract_hecc_throat_areas import BETA1B_DEG

    hdr2 = f"{'sec':>4}{'span%':>7}{'t (in)':>9}{'t (mm)':>9}{'beta1b(deg)':>13}{'beta_opt(deg)':>15}{'d_inc(deg)':>12}"
    print(hdr2)
    print("-" * len(hdr2))
    sens = []
    for g in rows:
        b1b = math.radians(BETA1B_DEG[g["sec"] - 1])
        t_m = g["t_m"]
        blk = Z * t_m / (math.pi * D_1xi)
        b_opt = math.degrees(math.atan(math.tan(b1b) / (1.0 - blk)))
        d_inc = b_opt - BETA1B_DEG[g["sec"] - 1]
        sens.append((g, t_m, b_opt, d_inc))
        print(
            f"{g['sec']:>4}{g['span_pct']:>7}{g['t_in']:>9.4f}{t_m * 1e3:>9.3f}"
            f"{BETA1B_DEG[g['sec'] - 1]:>13.2f}{b_opt:>15.3f}{d_inc:>12.3f}"
        )

    t_ins = [g["t_in"] for g in rows]
    b_opts = [s[2] for s in sens]
    print(
        f"\n  spread: t = {min(t_ins):.4f}..{max(t_ins):.4f} in "
        f"({min(t_ins) * IN_TO_M * 1e3:.3f}..{max(t_ins) * IN_TO_M * 1e3:.3f} mm)"
    )
    print(f"  spread: beta_opt = {min(b_opts):.3f}..{max(b_opts):.3f} deg")

    print("\n" + "=" * 92)
    print("### FINAL ANSWER")
    print("=" * 92)
    print("  le_blade_thickness (t_1xi), RMS streamline, at the INDUCER THROAT station:")
    print(f"    {t_m_rms:.6g} m   ({t_in_rms:.4f} in)")
    print(f"  throat location: {pct_m_rms:.3f}% of the main blade's meridional chord")
    print(f"  implied blockage = {blockage:.5f}  ->  beta_opt = {beta_opt_deg:.3f} deg")
    print("=" * 92)


if __name__ == "__main__":
    main()
