"""Derive the HECC impeller EXIT (trailing-edge) METAL BLOCKAGE from NASA's own blade
coordinates -- docs/centrifugal/17-tdd-plan.md slice S4.

    uv run python my_scripts/extract_hecc_te_blockage.py

WHAT THIS IS, AND WHY IT IS NOT THE AERODYNAMIC BLOCKAGE THIS PROJECT KILLED
-----------------------------------------------------------------------------
This is SOLID METAL occupying the exit passage -- the two blade rows (15 main + 15
splitter, both of which reach the trailing edge) have a nonzero TANGENTIAL thickness
at the TE, and that thickness physically displaces flow area, exactly like the vaned
diffuser's 3.1% vane-metal blockage already in ``my_scripts/hecc_stage.py``
(``blockage=0.031``, TE thickness 0.0900 in main / 0.0192 in splitter). It is NOT the
aerodynamic (boundary-layer/wake) blockage `data/coefficients.md` retired for being a
circular free knob -- that door stays closed (Oh, Yoon & Chung 1997 carries no
blockage anywhere; Eckardt TM-75232 shows the wake is momentum-RICH, so a one-zone
mass-displacing/momentum-neutral blockage model over-corrects work by construction on
a backswept wheel).

THE FORMULA -- same method already accepted here for t1 and the diffuser vane
------------------------------------------------------------------------------
    B_geom = (Z_main * t_main_TE + Z_splitter * t_splitter_TE) / (2*pi*r2)

``t_main_TE``/``t_splitter_TE`` are the blades' own TANGENTIAL thickness
``|r*theta_pressure - r*theta_suction|`` at the trailing edge -- NASA tabulates
``r*theta`` directly (inches), so this needs NO cos(beta) factor: the thickness is
already measured in the tangential direction (unlike a thickness measured normal to
the camber, which WOULD need one). This is exactly the diffuser-vane formula
(``my_scripts/hecc_stage.py``'s ``blockage=0.031`` comment: "GEOMETRIC vane metal
blockage, from the TE thicknesses") applied to the impeller's own two blade rows.

THE STATION CHOICE -- read before trusting the number
-------------------------------------------------------
NASA's tabulated main/splitter blade surfaces close to a near-point at the TE, exactly
like they meet at a point at the LE (`extract_hecc_le_thickness.py`'s finding, mirrored
here at the other end of the blade): the two surfaces are nearly coincident at 100%
chord and pull apart FAST moving upstream --

    main:      t = 0.032 in @ 100% chord,  0.138 in @ 99%,  0.171 in @ 98%
    splitter:  t = 0.024 in @ 100% chord,  0.124 in @ 99%,  0.161 in @ 98%

-- a > 5x lever between 100% and 98% chord. "The TE thickness" is therefore, exactly
like t1, a STATION CHOICE, not a raw measurement, and this script prints all three so
the lever is visible rather than hidden behind one adopted number.

THE DEFENSIBLE CHOICE: 100% chord (the true exit plane), because downstream of r2
there is no metal at all -- the exit-plane blockage the flow actually experiences AT
the impeller TE cut is the thickness exactly at r2, not one blade-station upstream of
it. Adopting 98% or 99% would be measuring the blockage of a DIFFERENT, upstream cut,
not the impeller exit. This is the same reasoning that pinned t1 to the inducer THROAT
(the station where the physical quantity the correction represents is actually
established) rather than to an arbitrary nearby chord fraction -- and the same
discipline `docs/PHYSICS-RULES.md`'s cross-station rule already enforces six times over
in this project (Z_eff at the inlet, A_th := A1, the LE-angle blade-length projection,
...). THE STATION IS CHOSEN BECAUSE IT IS THE EXIT PLANE, NOT BECAUSE OF WHAT IT DOES
TO THE ANSWER -- if the honest number had landed outside 0.010-0.025, this script would
report that, not adjust the station to reach 0.016.

SPAN TREATMENT -- same reasoning as the backsweep angle (data/coefficients.md S1)
-----------------------------------------------------------------------------------
At a RADIAL station, hub and shroud share the same RADIUS r2 and differ only in x
(`docs/PHYSICS-RULES.md` rule 4). So ``dA = 2*pi*r2*dx`` with r2 constant across span,
and the area-average blockage over the passage height IS the plain span-average of the
per-section blockage -- identical logic to Figure 18's backsweep span-average. This
script therefore span-averages t_main_TE and t_splitter_TE across all 11 tabulated
sections of each blade row (not just the RMS streamline) before combining into B_geom.

INDEPENDENT READ -- the t1 standard (agree within ~1%)
---------------------------------------------------------
The adopted method interpolates each surface's own cumulative-arc-length table
(``extract_hecc_le_thickness._surface_arcs``/``_interp``, imported and reused, not
reimplemented) LINEARLY (the nearest bracketing pair of tabulated points) at a target
FRACTION OF ARC LENGTH. The independent cross-check below uses a differently-coded
numerical method on the SAME target station: a local QUADRATIC (3-point Lagrange) fit
through the three nearest tabulated points on each surface, evaluated at that station.

A cruder first attempt (nearest single tabulated row, no interpolation at all) was
tried and REJECTED: it disagreed with the adopted number by 4-9%, not because the
adopted number is wrong, but because the two blade surfaces converge NON-linearly
right at the TE (one surface's r*theta curve nearly plateaus while the other keeps
rising -- the tabulated surfaces do not close to a smooth, symmetric point), so a
discrete nearest-point read is a genuinely cruder estimator exactly where the local
curvature is highest. The quadratic fit captures that curvature and agrees with the
adopted linear read to ~0.3%, which is itself informative: the mismatch was a property
of the CRUDER method, not of the station or the adopted number.

REUSE, NOT COPY-PASTE
----------------------
This script imports ``_surface_arcs``/``_interp`` from ``extract_hecc_le_thickness.py``
(exactly the machinery that derived t1) and ``_lines``/``find_sections``/
``parse_section``/``IN_TO_M`` from ``extract_hecc_blade_angles.py`` -- no parsing logic
is duplicated.

Source: NASA/CR-2014-218114/REV1 (Medic et al.), Appendix C, Tables C.3-C.13 (impeller
main blade, 11 sections) and Tables C.14-C.24 (impeller splitter blade, 11 sections).
Text dump: research/notes/_medic_raw.txt (gitignored; regenerate with
``pdftotext -layout``).
"""

from __future__ import annotations

import math

from extract_hecc_blade_angles import IN_TO_M, _lines, find_sections, parse_section
from extract_hecc_le_thickness import _interp, _surface_arcs

# Established elsewhere (my_scripts/hecc_stage.py IMPELLER dict; NASA CR-2014-218114/REV1
# Table 2, "16.988/16.998 in exit dia"). NOT re-derived here.
R2_M = 0.21581
N_MAIN = 15
N_SPLITTER = 15

# The station-choice lever, for the record -- see module docstring. 1.00 is ADOPTED.
CHORD_FRACTIONS = (0.98, 0.99, 1.00)


def _te_thickness_per_section(kind: str) -> list[dict]:
    """Per-span-section TE tangential thickness at each of CHORD_FRACTIONS, for one
    blade row ("IMPELLER MAIN BLADE" or "IMPELLER SPLITTER BLADE").

    Reuses `extract_hecc_le_thickness._surface_arcs` (LE-anchored cumulative
    meridional-arc-length tables per surface, in inches) and `_interp` (linear
    interpolation of a column at a given arc length) -- the SAME machinery that
    derived t1, applied at the OTHER end of the blade (fraction of L near 1.0 instead
    of near 0.0).
    """
    lines = _lines()
    secs = find_sections(lines, kind)
    if sorted(secs) != list(range(1, 12)):
        raise SystemExit(f"{kind}: expected sections 1..11, found {sorted(secs)}")

    out = []
    for sec in sorted(secs):
        pts = parse_section(lines, *secs[sec])
        A, B, L = _surface_arcs(pts)
        row: dict = {"sec": sec, "span_pct": (sec - 1) * 10, "_L": L}
        for frac in CHORD_FRACTIONS:
            m = frac * L
            row[frac] = abs(_interp(A, m, 2) - _interp(B, m, 2))
        row["r_te_in"] = 0.5 * (A[-1][3] + B[-1][3])
        row["_A"], row["_B"] = A, B
        out.append(row)
    return out


def _quadratic_interp(tbl: list[tuple[float, float, float, float]], m: float, col: int) -> float:
    """Local QUADRATIC (Lagrange, 3-point) interpolation of column `col` at arc length
    `m` -- a differently-CODED, differently-ORDERED numerical method from the adopted
    LINEAR ``extract_hecc_le_thickness._interp`` (2-point, bracketing segment only).
    Used ONLY for the independent cross-check below, never for the adopted number.
    """
    nearest3 = sorted(tbl, key=lambda p: abs(p[0] - m))[:3]
    nearest3.sort(key=lambda p: p[0])
    x0, x1, x2 = nearest3[0][0], nearest3[1][0], nearest3[2][0]
    y0, y1, y2 = nearest3[0][col], nearest3[1][col], nearest3[2][col]
    L0 = (m - x1) * (m - x2) / ((x0 - x1) * (x0 - x2))
    L1 = (m - x0) * (m - x2) / ((x1 - x0) * (x1 - x2))
    L2 = (m - x0) * (m - x1) / ((x2 - x0) * (x2 - x1))
    return y0 * L0 + y1 * L1 + y2 * L2


def _independent_quadratic_check(rows: list[dict], frac: float) -> float:
    """Independent cross-check, span-averaged: local QUADRATIC (3-point Lagrange)
    interpolation of each surface's r*theta at the SAME common-chord target station
    the adopted method uses (``frac * row["_L"]``) -- a genuinely different numerical
    method (curved local fit vs the adopted 2-point linear segment), not a repeat of
    the same algorithm.

    WHY NOT "NEAREST TABULATED ROW" (tried first, rejected): snapping to the single
    closest tabulated point, rather than interpolating, disagreed with the adopted
    number by ~4-9% -- not because the adopted number is wrong, but because right at
    the TE the two surfaces' r*theta curves are converging non-linearly (one nearly
    plateaus, the other keeps rising -- see this script's git history / session notes),
    so a discrete nearest-point read is a genuinely cruder estimator exactly where the
    curvature is highest. Quadratic interpolation captures that curvature and reproduces
    the adopted (linear) result far more tightly, which is itself informative: it shows
    the mismatch was a property of the CRUDER method, not of the adopted one.

    WHY NOT "each surface's own full length" (also tried, also rejected): the two
    surfaces are tabulated to slightly DIFFERENT total arc lengths (their true endpoints
    are close but not coincident, by construction of the digitization) -- evaluating
    each surface at its OWN 100% is evaluating them at two DIFFERENT physical stations,
    not the same cut across the passage, and gives thickness values 2-3x smaller than
    the common-station read. That is not an independent measurement of the same
    quantity; it is a measurement of a different quantity. The common target station
    (`row["_L"]`, the SHORTER surface's own length -- the same convention
    ``extract_hecc_blade_angles._camber`` already uses to define "the meridional chord")
    is the only choice under which "thickness at 100% chord" means the same physical
    cut for both surfaces, and it is what the adopted method and this check both use.
    """
    vals = []
    for row in rows:
        A, B = row["_A"], row["_B"]
        target = frac * row["_L"]
        vals.append(abs(_quadratic_interp(A, target, 2) - _quadratic_interp(B, target, 2)))
    return sum(vals) / len(vals)


def main() -> None:
    print("=" * 96)
    print("HECC IMPELLER EXIT (TE) METAL BLOCKAGE -- from NASA Appendix C coordinates")
    print("=" * 96)

    main_rows = _te_thickness_per_section("IMPELLER MAIN BLADE")
    split_rows = _te_thickness_per_section("IMPELLER SPLITTER BLADE")

    print("\n### 1. PER-SECTION tangential thickness at 98/99/100% chord (main blade)")
    hdr = f"{'sec':>4}{'span%':>7}{'t@98%':>9}{'t@99%':>9}{'t@100%':>9}{'r_te(in)':>10}"
    print(hdr)
    print("-" * len(hdr))
    for r in main_rows:
        print(
            f"{r['sec']:>4}{r['span_pct']:>7}{r[0.98]:>9.4f}{r[0.99]:>9.4f}{r[1.00]:>9.4f}"
            f"{r['r_te_in']:>10.4f}"
        )

    print("\n### 2. PER-SECTION tangential thickness at 98/99/100% chord (splitter blade)")
    print(hdr)
    print("-" * len(hdr))
    for r in split_rows:
        print(
            f"{r['sec']:>4}{r['span_pct']:>7}{r[0.98]:>9.4f}{r[0.99]:>9.4f}{r[1.00]:>9.4f}"
            f"{r['r_te_in']:>10.4f}"
        )

    print("\n### 3. SPAN-AVERAGED thickness (radial TE -> plain span average is exact,")
    print("###    same reasoning as Figure 18's backsweep span-average, data/coefficients.md S1)")
    t_main = {f: sum(r[f] for r in main_rows) / len(main_rows) for f in CHORD_FRACTIONS}
    t_split = {f: sum(r[f] for r in split_rows) / len(split_rows) for f in CHORD_FRACTIONS}
    r2_in = R2_M / IN_TO_M
    for f in CHORD_FRACTIONS:
        num = N_MAIN * t_main[f] + N_SPLITTER * t_split[f]
        B = num / (2.0 * math.pi * r2_in)
        marker = "  <-- ADOPTED (true exit plane)" if f == 1.00 else ""
        print(
            f"  chord={f * 100:5.1f}%  t_main={t_main[f]:.4f} in  t_split={t_split[f]:.4f} in  "
            f"B_geom={B:.5f}{marker}"
        )

    print(
        "\n  LEVER: moving the station from 100% to 98% chord changes B_geom by "
        f"{100 * ((N_MAIN * t_main[0.98] + N_SPLITTER * t_split[0.98]) / (2 * math.pi * r2_in) / ((N_MAIN * t_main[1.00] + N_SPLITTER * t_split[1.00]) / (2 * math.pi * r2_in)) - 1):.0f}%"
        " -- consistent with t1's finding that a near-point blade closure makes the "
        "'thickness at the tabulated end' inescapably a station choice, not a measurement."
    )

    print("\n### 4. INDEPENDENT READ -- local quadratic (3-point) interpolation, t1's standard")
    B_adopted = (N_MAIN * t_main[1.00] + N_SPLITTER * t_split[1.00]) / (2.0 * math.pi * r2_in)
    t_main_indep = _independent_quadratic_check(main_rows, 1.00)
    t_split_indep = _independent_quadratic_check(split_rows, 1.00)
    B_indep = (N_MAIN * t_main_indep + N_SPLITTER * t_split_indep) / (2.0 * math.pi * r2_in)
    rel_diff = abs(B_indep - B_adopted) / B_adopted * 100.0
    print(
        f"  adopted (linear, 2-point)    : t_main={t_main[1.00]:.4f} in, "
        f"t_split={t_split[1.00]:.4f} in -> B = {B_adopted:.5f}"
    )
    print(
        f"  independent (quadratic, 3-point): t_main={t_main_indep:.4f} in, "
        f"t_split={t_split_indep:.4f} in -> B = {B_indep:.5f}"
    )
    print(
        f"  agreement: {rel_diff:.2f}%  ({'PASS' if rel_diff <= 1.0 else 'FAIL'} -- t1 standard is <=1%)"
    )

    print("\n" + "=" * 96)
    print("### FINAL ANSWER")
    print("=" * 96)
    print(f"  B_geom (TE metal blockage, at the exit plane, 100% chord) = {B_adopted:.5f}")
    print(f"  ({N_MAIN} main + {N_SPLITTER} splitter blades, r2 = {R2_M} m = {r2_in:.4f} in)")
    print("  This is SOLID METAL -- geometric, per-machine, NOT a coefficient. Aerodynamic")
    print("  (boundary-layer/wake) blockage remains FORBIDDEN -- see module docstring.")
    print("=" * 96)


if __name__ == "__main__":
    main()
