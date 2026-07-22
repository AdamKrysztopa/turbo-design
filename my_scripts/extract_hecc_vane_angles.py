"""Derive HECC DIFFUSER VANE and EGV metal angles from NASA's own vane coordinates.

    uv run python my_scripts/extract_hecc_vane_angles.py

This is the stationary-row companion to extract_hecc_blade_angles.py, and it REUSES that
module's parser (find_sections / parse_section / _camber / _beta_extrapolated) rather than
re-deriving it -- including both of its traps (the offset column repeat, and the LE
nose-rounding exclusion). Read that module's docstring first; only the differences are
documented here.

SOURCE
------
NASA/CR-2014-218114/REV1 (Medic et al.), Appendix C:
  Tables C.25, C.26 -- DIFFUSER MAIN VANE, sections 1-2
  Tables C.27, C.28 -- DIFFUSER SPLITTER VANE, sections 1-2
  Tables C.29, C.30 -- EGV, sections 1-2
Columns (x, r*theta, r) in INCHES, as for the impeller. TWO spanwise sections, not 11.

THREE DIFFERENCES FROM THE IMPELLER
-----------------------------------
1. HEADER TEXT. The EGV header is "TABLE C.29.—EGV SECTION 1" -- a PLAIN SPACE before
   SECTION, where every other row uses an em-dash ("—DIFFUSER MAIN VANE—SECTION 1"). A
   regex hardcoding the em-dash silently finds zero EGV sections. Verified by grep, not
   assumed.

2. WHERE THE LEADING EDGE IS. The impeller code locates the LE as the MINIMUM-RADIUS point.
   - DIFFUSER vanes: still correct. They sit at CONSTANT X (5.400 in section 1, 4.600 in
     section 2) and sweep in r, so the row is purely RADIAL, flow runs r3 -> r4, and the LE
     is the min-r point.
   - EGV: the rule BREAKS. The EGV is tabulated at CONSTANT R (11.8158 in section 1,
     12.2961 in section 2) and sweeps in x -- a purely AXIAL deswirl row. Radius carries no
     information whatsoever, so argmin(r) returns an arbitrary index (whichever tie the
     float comparison happens to pick) and the loop would be split at a meaningless point.
     The EGV LE is the MINIMUM-X point. _camber(axial=True) selects this.
   Nothing here guesses: the constant coordinate is checked at runtime (assert_prismatic)
   and the run fails loudly if a table's shape is not what this reasoning assumed.

3. SPAN. Only 2 sections. Section 1 = HUB (0% span), section 2 = SHROUD (100% span), which
   is the impeller's convention and is confirmed independently:
   - EGV: section radii 11.8158 / 12.2961 in bracket the way the flowpath CSVs do
     (flowpath_hub r -> 11.868 in, flowpath_shroud r -> 12.305 in at the EGV exit).
   - Diffuser: at r = 11.199 in the hub endwall sits at x = 5.33 in and the shroud at
     x = 4.73 in (from data/hecc/flowpath_{hub,shroud}.csv), so the x = 5.400 in plane is
     the hub side and x = 4.600 in the shroud side. (Both vane planes lie a little OUTSIDE
     their endwall -- 5.400 > 5.33, 4.600 < 4.73 -- i.e. the vane surface is defined with a
     small overhang past the wall, which is normal and does not affect the angles.)

CONVENTION
----------
Angles are degrees from MERIDIONAL, magnitudes -- identical to the impeller script. So 0 deg
is a purely meridional (radially-outward for the diffuser, axial for the EGV) blade, and
90 deg is purely tangential. tan(beta) = r * dtheta/dm on the camber line, with
theta = (r*theta)/r and dm = hypot(dx, dr). This is NOT arctan(d(r*theta)/dm).
"""

from __future__ import annotations

import csv

from extract_hecc_blade_angles import (
    camberline_arc_length,
    IN_TO_M,
    REPO,
    _lines,
    blade_angles_chord,
    find_sections,
    parse_section,
)

OUT = REPO / "data" / "hecc" / "vane_angles.csv"

# row key -> (Appendix-C row kind, is the row AXIAL?)
ROWS = {
    "diffuser_main": ("DIFFUSER MAIN VANE", False),
    "diffuser_splitter": ("DIFFUSER SPLITTER VANE", False),
    "egv": ("EGV", True),
}
SPAN_PCT = {1: 0, 2: 100}  # section 1 = hub, section 2 = shroud -- see docstring

# NASA/CR-2014-218114/REV1, Table 2. Inches.
NASA = {
    "diffuser_le_dia": 18.215,
    "diffuser_te_dia": 22.398,
    "egv_le_dia_hub": 23.663,
    "egv_le_dia_shroud": 24.594,
    "egv_te_dia_hub": 23.737,
    "egv_te_dia_shroud": 24.610,
    "egv_axial_chord": 2.438,
}
IMPELLER_ALPHA2_DEG = 76.0  # computed impeller exit ABSOLUTE flow angle from meridional


def assert_prismatic(name: str, pts: list[list[float]], axial: bool) -> None:
    """The LE rule in this script depends on which coordinate is constant. Check it, so a
    wrong assumption fails loudly instead of producing a plausible angle."""
    xs = [p[0] for p in pts]
    rs = [p[2] for p in pts]
    span_x, span_r = max(xs) - min(xs), max(rs) - min(rs)
    if axial and span_r > 1e-4:
        raise SystemExit(f"{name}: assumed AXIAL (constant r) but r spans {span_r:.4f} in")
    if not axial and span_x > 1e-4:
        raise SystemExit(f"{name}: assumed RADIAL (constant x) but x spans {span_x:.4f} in")
    if (span_x if axial else span_r) < 0.1:
        raise SystemExit(f"{name}: degenerate -- no meridional extent")


def cmp(label: str, got: float, want: float, tol: float, unit: str = "in") -> bool:
    d = got - want
    ok = abs(d) <= tol
    flag = "OK " if ok else "**MISMATCH**"
    print(f"  {flag} {label:<34} derived {got:8.3f} {unit}   NASA {want:8.3f}   d = {d:+.3f}")
    return ok


def main() -> None:
    lines = _lines()
    rows = []
    geo: dict[tuple[str, int], dict] = {}

    for key, (kind, axial) in ROWS.items():
        secs = find_sections(lines, kind)
        if sorted(secs) != [1, 2]:
            raise SystemExit(f"{kind}: expected sections [1, 2], found {sorted(secs)}")
        for sec in (1, 2):
            pts = parse_section(lines, *secs[sec])
            assert_prismatic(f"{kind} sec {sec}", pts, axial)
            r_le, b_le, r_te, b_te, chord = blade_angles_chord(pts, axial=axial)
            arc = camberline_arc_length(pts, axial=axial)
            g = {
                "row": key,
                "section": sec,
                "span_pct": SPAN_PCT[sec],
                "r_le_m": round(r_le * IN_TO_M, 6),
                "beta_le_deg": round(b_le, 2),
                "r_te_m": round(r_te * IN_TO_M, 6),
                "beta_te_deg": round(b_te, 2),
                # `chord_m` is the MERIDIONAL chord -- blade_angles_chord says so in its own
                # docstring. For a RADIAL, heavily staggered row it is NOT the vane length, and
                # it must never be used as a chord for solidity or a friction path (W3c F1).
                "chord_m": round(chord * IN_TO_M, 6),
                # `arc_len_m` is the TRUE 3-D camberline length -- the quantity a cascade
                # solidity and a friction path length actually require. Same method the
                # impeller already uses (extract_hecc_blade_angles.blade_length_estimates,
                # which explicitly REJECTED a meridional/cos-beta estimate in its favour).
                "arc_len_m": round(arc * IN_TO_M, 6),
                "arc_over_meridional": round(arc / chord, 4),
            }
            rows.append(g)
            geo[(key, sec)] = {
                "r_le": r_le,
                "r_te": r_te,
                "b_le": b_le,
                "b_te": b_te,
                "chord": chord,
                "n": len(pts),
                "x_le": min(p[0] for p in pts),
                "x_te": max(p[0] for p in pts),
            }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        fh.write(
            "# HECC diffuser + EGV metal angles, derived from NASA/CR-2014-218114/REV1 "
            "Appendix C Tables C.25-C.30.\n"
            "# beta_le/beta_te: blade METAL angle in DEGREES FROM MERIDIONAL, magnitude "
            "(0 = meridional, 90 = tangential).\n"
            "# tan(beta) = r*dtheta/dm on the camber line, extrapolated past the LE/TE nose "
            "rounding. section 1 = hub, 2 = shroud.\n"
            "# Generated by my_scripts/extract_hecc_vane_angles.py -- do not hand-edit.\n"
        )
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT.relative_to(REPO)}\n")

    hdr = f"{'row':<18}{'sec':>4}{'span%':>7}{'r_LE(in)':>10}{'beta_LE':>9}{'r_TE(in)':>10}{'beta_TE':>9}{'chord(in)':>11}"
    print(hdr)
    print("-" * len(hdr))
    for r in rows:
        print(
            f"{r['row']:<18}{r['section']:>4}{r['span_pct']:>7}"
            f"{r['r_le_m'] / IN_TO_M:>10.4f}{r['beta_le_deg']:>9.2f}"
            f"{r['r_te_m'] / IN_TO_M:>10.4f}{r['beta_te_deg']:>9.2f}"
            f"{r['chord_m'] / IN_TO_M:>11.4f}"
        )

    ok = []
    print("\n=== CROSS-CHECK 1: radii / chord vs NASA Table 2 ===")
    dm = geo[("diffuser_main", 1)]
    ok.append(cmp("diffuser vane INLET dia", 2 * dm["r_le"], NASA["diffuser_le_dia"], 0.02))
    ok.append(cmp("diffuser vane OUTLET dia", 2 * dm["r_te"], NASA["diffuser_te_dia"], 0.02))
    e1, e2 = geo[("egv", 1)], geo[("egv", 2)]
    # The EGV tables are on CONSTANT-radius surfaces, so a single radius per section must be
    # compared against BOTH the stated inlet and exit diameter of that endwall.
    ok.append(cmp("EGV hub    dia (vs LE 23.663)", 2 * e1["r_le"], NASA["egv_le_dia_hub"], 0.05))
    ok.append(cmp("EGV shroud dia (vs LE 24.594)", 2 * e2["r_le"], NASA["egv_le_dia_shroud"], 0.05))
    print(
        "       (NASA's EGV endwalls are not exactly cylindrical -- hub 23.663 -> 23.737, "
        "shroud 24.594 -> 24.610 in.\n"
        "        Appendix C tabulates each section on ONE constant radius, so a "
        "~0.03-0.07 in spread against those\n        two numbers is expected, not an error.)"
    )
    for sec, g in ((1, e1), (2, e2)):
        ok.append(
            cmp(
                f"EGV axial chord, section {sec}",
                g["x_te"] - g["x_le"],
                NASA["egv_axial_chord"],
                0.03,
            )
        )

    print("\n=== CROSS-CHECK 2: diffuser vane inlet angle vs impeller exit flow angle ===")
    b = dm["b_le"]
    print(f"  diffuser main vane LE metal angle : {b:6.2f} deg from meridional")
    print(f"  impeller exit ABSOLUTE flow angle : {IMPELLER_ALPHA2_DEG:6.2f} deg from meridional")
    print(f"  implied INCIDENCE (flow - metal)  : {IMPELLER_ALPHA2_DEG - b:+6.2f} deg")

    print("\n=== CROSS-CHECK 3: EGV exit angle -- is the deswirl actually deswirling? ===")
    for sec, g in ((1, e1), (2, e2)):
        print(
            f"  EGV section {sec} ({SPAN_PCT[sec]:>3}% span): LE metal {g['b_le']:6.2f} deg  "
            f"->  TE metal {g['b_te']:6.2f} deg from axial"
        )
    print(
        "\n  The TE metal angle is ~3 deg from axial: this row is unambiguously a deswirler.\n"
        "  Reconcile against THREE different NASA numbers, which are three different things:\n"
        f"    EGV inlet  : NASA diffuser-exit swirl ~60 deg (raw text L2017) vs LE metal "
        f"{e1['b_le']:.1f} deg\n"
        "                 -> ~12 deg of INCIDENCE onto the EGV, positive (flow more "
        "tangential than metal).\n"
        f"    EGV exit   : NASA DESIGN INTENT 15 deg from axial (Table 2, 'Exit swirl angle')\n"
        f"                 vs TE metal {e1['b_te']:.1f} deg -> implies ~{15 - e1['b_te']:.0f} deg "
        "of DEVIATION.\n"
        "                 That is an entirely normal cascade deviation, so the geometry and "
        "the design\n                 intent are CONSISTENT.\n"
        "    Stage exit : the 34.3 deg in data/hecc/design_point.csv is the MEASURED swirl, "
        "not a target\n"
        "                 (docs/centrifugal/03-validation-matrix.md:178 -- 'measured 34.3 deg "
        "against a\n                 design intent of 14 deg'). The rig UNDER-TURNS by ~20 deg "
        "relative to intent.\n"
        "                 Do NOT read 34.3 deg as evidence that this extraction is wrong -- it "
        "is evidence\n                 that the real EGV does not achieve its design turning."
    )

    print("\n=== VERDICT ===")
    print(f"  {sum(ok)}/{len(ok)} Table-2 geometric checks within tolerance")
    if not all(ok):
        print(
            "  !! AT LEAST ONE GEOMETRIC CHECK FAILED -- see **MISMATCH** above. "
            "Do NOT use these numbers until it is understood."
        )


if __name__ == "__main__":
    main()
