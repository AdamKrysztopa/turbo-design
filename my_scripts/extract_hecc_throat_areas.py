"""Derive HECC INDUCER and VANED-DIFFUSER THROAT AREAS from NASA's own blade coordinates.

    uv run python my_scripts/extract_hecc_throat_areas.py

WHY THIS EXISTS
---------------
The meanline model CANNOT CHOKE (debt D5: A_th is approximated as A1, the inducer annulus).
NASA's measured 100% speedline chokes at mdot_corr ~ 5.24 kg/s with PR collapsing 4.68 -> 3.4;
the model runs past 5.5 kg/s with PR barely falling (docs/centrifugal/07, SPEEDLINE section).
Without a real throat area there is no compressor map.

The throat is not a tuning parameter. It is GEOMETRY, and NASA published the geometry:
Appendix C of NASA/CR-2014-218114/REV1 tabulates every blade and vane SURFACE as
(x, r*theta, r) in inches. This script reuses the parser from extract_hecc_blade_angles.py
(find_sections / parse_section -- including both of its traps: the offset column repeat and
the LE nose rounding) and computes the throat as a pure MINIMUM-DISTANCE problem.

METHOD -- geometric minimum distance, not a correlation
-------------------------------------------------------
For each blade/vane row:
  1. Each tabulated section is a CLOSED LOOP of surface points (pressure surface + suction
     surface, joined at LE and TE).
  2. Recover the true angular coordinate theta = (r*theta)/r -- NEVER treat the r*theta
     column as an angle. Map to 3-D Cartesian:  X = x,  Y = r cos(theta),  Z = r sin(theta).
  3. The ADJACENT blade is the same loop ROTATED BY ONE PITCH IN THETA (2*pi/Z), which in
     Cartesian is a rotation about the x-axis. (Adding a constant to the r*theta column
     instead would shear the blade -- it is a different rotation at every radius.)
  4. o = min distance between the two loops (point-to-segment, both directions). The
     minimum-distance segment IS the throat: it is by construction normal to both surfaces,
     which is the definition of "measured normal to the blade". Blade THICKNESS needs no
     separate model -- it is already in the loop, because the loop bounds solid metal.

  IMPELLER: 11 spanwise sections. o is computed per section, then the throat AREA is the
  ribbon swept by the throat line across the span:
      A_th = Z * sum_i  0.5*(o_i + o_i+1) * |M_i+1 - M_i|      (M = throat-line midpoint)
  This is a trapezoidal integration of o along the actual stacking of the throat, not
  "o * b * Z" with a guessed span.

  DIFFUSER: the vanes are PRISMATIC (sections 1 and 2 give identical r, beta, chord -- see
  data/hecc/vane_angles.csv), so the throat is a 2-D problem in (r, theta) and
      A_th = n_passages * o * b,   b = 0.559 in (NASA Table 2, channel height).

SPLITTERS -- NEITHER ROW'S SPLITTER BLOCKS ITS THROAT. THIS IS CHECKED, NOT ASSUMED.
------------------------------------------------------------------------------------
The tempting reflex is "15 + 15 blades = 30 passages" and "20 + 20 vanes = 40 passages".
BOTH ARE WRONG HERE, and each would halve the throat area -- a factor-of-two error in the
choke flow, in the direction that would look like a plausible "blockage" and be tuned around.

IMPELLER: the splitter LE is a SPANWISE CURVE (r = 0.0675 m at the hub, 0.1206 m at the
  shroud -- NOT a single radius; masking with one radius makes the shroud section admit no
  point at all). The throat cut is measured to clear the splitter surface by 1.4-2.6 in at
  every span. Z = 15.

DIFFUSER: the splitter LE is at r = 0.2488 m, and the main-vane throat cut is at
  r = 0.2417 m -- UPSTREAM of it. The single main->main cut (0.829 in) is verified to make
  ZERO crossings of the splitter body, with 0.54 in of clearance, so it is a valid flow cut.
  The two-piece cut through the splitter channels is LONGER (0.579 + 0.350 = 0.928 in) and
  therefore is NOT the throat. The HECC diffuser splitters begin DOWNSTREAM of the throat.
  Z = 20 passages, not 40.

CHOKE MASS FLOW
---------------
1-D choked flow:  mdot = A * P0/sqrt(T0) * sqrt(g/R) * (2/(g+1))^((g+1)/(2(g-1)))
with g = 1.4 (cp = 1005, R = 287 -> gamma = 1.4000).

  INDUCER: the throat rotates. The correct stagnation state is the RELATIVE one. For an
  axial-inlet inducer (no IGV), rothalpy gives, exactly,
      T0rel(r) = T01 + (omega*r)^2 / (2 cp)      P0rel(r) = P01 * (T0rel/T01)^(g/(g-1))
  and the mass flux through a rotating passage is set by the RELATIVE Mach number. The
  absolute-frame number is also reported, because it is what a naive 1-D calculation gives --
  it is an UNDERESTIMATE, and by a lot (U_tip = 246 m/s at the shroud LE).

  DIFFUSER: the throat sees flow the impeller has ALREADY compressed, so it is evaluated with
  the IMPELLER EXIT total conditions (P0 = 542 kPa, T0 = 491 K at design, docs/centrifugal/07).
  Using inlet conditions here would be a factor-of-3 error.
  BUT: unlike the inducer's, the diffuser's capacity is NOT a fixed number. It scales with
  P0_2 / sqrt(T0_2), and P0_2 COLLAPSES as the machine is throttled open. Quoting the
  design-point value (5.91 kg/s) as "the diffuser choke flow" is the trap. The choke flow is
  the SELF-CONSISTENT one: evaluate at the P0_2 that exists AT choke. That is what makes the
  diffuser -- not the inducer -- the limiting throat, even though at the design point the two
  have nearly identical ideal capacity (5.91 vs 5.92 kg/s; the two throats are matched to
  0.05%, which is what a competently designed machine looks like).

Source: NASA/CR-2014-218114/REV1 (Medic et al.), Appendix C, Tables C.3-C.13 (impeller main),
C.14-C.24 (impeller splitter), C.25-C.26 (diffuser main vane), C.27-C.28 (diffuser splitter).
Text dump: research/notes/_medic_raw.txt (gitignored; regenerate with pdftotext -layout).
"""

from __future__ import annotations

import csv
import math

from extract_hecc_blade_angles import IN_TO_M, REPO, _lines, find_sections, parse_section

OUT = REPO / "data" / "hecc" / "throat_areas.csv"

# --- machine constants (NASA/CR-2014-218114/REV1, Table 2) ---
Z_IMP_MAIN = 15  # main blades (splitters not counted: they do not reach the inducer)
Z_DIFF_MAIN = 20
Z_DIFF_SPLIT = 20
B_DIFF_IN = 0.559  # diffuser channel height, inches
RPM = 21789.0  # 100% speed

# --- gas / boundary conditions ---
CP, R_GAS = 1005.0, 287.0
GAMMA = CP / (CP - R_GAS)
P01_IN, T01_IN = 101325.0, 288.15  # compressor inlet total (design)
P0_DIFF, T0_DIFF = 542e3, 491.0  # impeller EXIT total at design (docs/centrifugal/07)

# Measured 100%-speed choke (data/hecc/map_vaned.csv). The map has a HARD CHOKE PLATEAU:
# mdot pins at 5.230-5.239 kg/s while PR collapses 4.10 -> 3.41. PR_CHOKE is the stage total
# pressure ratio at the ONSET of that plateau -- needed to evaluate the DIFFUSER throat at the
# conditions it actually sees at choke, which are NOT the design-point conditions.
MDOT_CHOKE_NASA = 5.24
PR_CHOKE = 4.0999
PR_DESIGN = 4.6847  # design-point stage PR (data/hecc/design_point.csv)

# Impeller main-blade metal angles, hub -> shroud (data/hecc/blade_angles.csv), used ONLY for
# the independent pitch*cos(beta) - t cross-check of the min-distance throat. Not an input.
BETA1B_DEG = [31.47, 33.62, 36.38, 39.31, 41.64, 43.86, 46.18, 48.38, 50.65, 53.06, 55.17]


def to_xyz(pts: list[list[float]]) -> list[tuple[float, float, float]]:
    """(x, r*theta, r) in INCHES -> (X, Y, Z) in METRES. theta = (r*theta)/r."""
    out = []
    for x, rth, r in pts:
        th = rth / r
        out.append((x * IN_TO_M, r * IN_TO_M * math.cos(th), r * IN_TO_M * math.sin(th)))
    return out


def rotate(pts: list[tuple[float, float, float]], dth: float) -> list[tuple[float, float, float]]:
    """Rotate about the machine axis (x) by dth radians -- a true rigid rotation in theta."""
    c, s = math.cos(dth), math.sin(dth)
    return [(x, y * c - z * s, y * s + z * c) for x, y, z in pts]


def _pt_seg(p, a, b):
    """Distance from point p to segment ab, and the closest point on ab."""
    ax, ay, az = a
    bx, by, bz = b
    px, py, pz = p
    dx, dy, dz = bx - ax, by - ay, bz - az
    L2 = dx * dx + dy * dy + dz * dz
    t = 0.0 if L2 == 0.0 else ((px - ax) * dx + (py - ay) * dy + (pz - az) * dz) / L2
    t = max(0.0, min(1.0, t))
    q = (ax + t * dx, ay + t * dy, az + t * dz)
    return math.dist(p, q), q


def min_gap(A, B, mask=None):
    """Minimum distance between closed loops A and B (both directions, point-to-segment).

    Returns (o, P_on_A, Q_on_B). `mask` is an optional predicate on a point of A that
    restricts WHERE on blade A the throat may be found (used to keep the inducer throat
    upstream of the splitter LE)."""
    best = (float("inf"), None, None)

    def sweep(src, dst, flip):
        nonlocal best
        n = len(dst)
        for p in src:
            if not flip and mask is not None and not mask(p):
                continue
            for i in range(n):
                d, q = _pt_seg(p, dst[i], dst[(i + 1) % n])
                if d < best[0]:
                    if flip and mask is not None and not mask(q):
                        continue
                    best = (d, q, p) if flip else (d, p, q)

    sweep(A, B, False)
    sweep(B, A, True)
    return best


def choke_flux(p0: float, t0: float) -> float:
    """Choked mass flux per unit area, kg/s/m^2."""
    return (
        p0
        / math.sqrt(t0)
        * math.sqrt(GAMMA / R_GAS)
        * (2.0 / (GAMMA + 1.0)) ** ((GAMMA + 1.0) / (2.0 * (GAMMA - 1.0)))
    )


def load(kind: str) -> dict[int, list[list[float]]]:
    lines = _lines()
    secs = find_sections(lines, kind)
    return {s: parse_section(lines, *secs[s]) for s in sorted(secs)}


# ----------------------------------------------------------------------------- impeller
def inducer_throat():
    main = load("IMPELLER MAIN BLADE")
    split = load("IMPELLER SPLITTER BLADE")
    if sorted(main) != list(range(1, 12)) or sorted(split) != list(range(1, 12)):
        raise SystemExit("expected 11 sections for both impeller main and splitter blades")

    # The splitter LE is a SPANWISE CURVE, not a single radius: at the hub it starts at
    # r = 0.0675 m, at the shroud much further out. The inducer mask must therefore be taken
    # SECTION BY SECTION, or the shroud section (LE radius 0.108 m > 0.0675 m) has no
    # admissible point at all.
    r_split_le = {s: min(p[2] for p in split[s]) * IN_TO_M for s in split}
    pitch = 2.0 * math.pi / Z_IMP_MAIN
    omega = RPM * 2.0 * math.pi / 60.0

    rows = []
    for s in sorted(main):
        A = to_xyz(main[s])
        B = rotate(A, pitch)

        # Restrict the throat search to the INDUCER: upstream of the splitter LE at THIS span.
        # (The unrestricted minimum is reported too -- see the printed diagnostics.)
        def upstream(p, lim=r_split_le[s]):
            return math.hypot(p[1], p[2]) <= lim

        o, P, Q = min_gap(A, B, mask=upstream)
        o_free, Pf, _ = min_gap(A, B)
        M = tuple(0.5 * (P[i] + Q[i]) for i in range(3))
        r_th = math.hypot(M[1], M[2])
        rows.append(
            {
                "sec": s,
                "span_pct": (s - 1) * 10,
                "o_m": o,
                "M": M,
                "P": P,
                "Q": Q,
                "r_th": r_th,
                "x_th": M[0],
                "U_th": omega * r_th,
                "o_free_m": o_free,
                "r_free": math.hypot(Pf[1], Pf[2]),
            }
        )

    # A_th = Z * integral of o along the throat-line stacking (trapezoid).
    # Relative-frame choke flux varies with radius, so integrate the FLUX too.
    A_th = 0.0
    mdot_rel = 0.0
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        ds = math.dist(a["M"], b["M"])
        A_th += 0.5 * (a["o_m"] + b["o_m"]) * ds
        for g in (a, b):
            t0r = T01_IN + g["U_th"] ** 2 / (2.0 * CP)
            p0r = P01_IN * (t0r / T01_IN) ** (GAMMA / (GAMMA - 1.0))
            g["flux_rel"] = choke_flux(p0r, t0r)
            g["T0rel"] = t0r
            g["P0rel"] = p0r
        mdot_rel += 0.5 * (a["o_m"] * a["flux_rel"] + b["o_m"] * b["flux_rel"]) * ds
    A_th *= Z_IMP_MAIN
    mdot_rel *= Z_IMP_MAIN
    mdot_abs = A_th * choke_flux(P01_IN, T01_IN)

    # Cross-check 1: how far is the throat cut from the splitter? (Is the splitter really
    # irrelevant to the inducer throat, or is that just an assumption?)
    # Cross-check 2: the classic meanline formula o = pitch*cos(beta_1b) - t, with t the
    # blade thickness measured across the loop near the LE. An INDEPENDENT route to the same
    # number: if the min-distance geometry and the textbook formula disagree, one is wrong.
    for g, s in zip(rows, sorted(main)):
        S = to_xyz(split[s])
        g["clear_split"] = min(
            _pt_seg(p, g["P"], g["Q"])[0] for p in S
        )  # splitter surface to the throat cut
        pts = to_xyz(main[s])
        i_le = min(range(len(pts)), key=lambda i: math.hypot(pts[i][1], pts[i][2]))
        n, k = len(pts), int(0.08 * len(pts))
        suc = [pts[(i_le + j) % n] for j in range(1, k)]
        pre = [pts[(i_le - j) % n] for j in range(1, k)]
        t_le = max(min(math.dist(a, b) for b in pre) for a in suc)
        b1b = BETA1B_DEG[s - 1]
        g["o_formula"] = (2 * math.pi * g["r_th"] / Z_IMP_MAIN) * math.cos(math.radians(b1b)) - t_le
        g["t_le"] = t_le
        g["beta1b"] = b1b

    return rows, A_th, mdot_abs, mdot_rel, r_split_le


# ----------------------------------------------------------------------------- diffuser
def diffuser_throat():
    """The diffuser throat is the MINIMUM VALID CUT across the passage between two adjacent
    MAIN vanes. Two topologies of cut exist, and which one wins is decided by geometry, not
    assumed:

      (a) a single straight cut main -> next main, IF it does not pass through the splitter;
      (b) a two-piece cut main -> splitter, splitter -> next main (the sum of the two
          sub-channel throats), which is the minimum cut that HAS to cross the splitter.

    The result below is that (a) wins and is CLEAR of the splitter body: the HECC diffuser
    splitters start DOWNSTREAM of the throat and do not block it. Do not carry over the
    reflex "20 + 20 vanes, so 40 passages" -- the throat has 20 passages, not 40.
    """
    main = load("DIFFUSER MAIN VANE")
    split = load("DIFFUSER SPLITTER VANE")
    pitch = 2.0 * math.pi / Z_DIFF_MAIN
    b = B_DIFF_IN * IN_TO_M

    res = {}
    for sec in (1, 2):
        A = to_xyz(main[sec])  # main vane, as tabulated
        S = to_xyz(split[sec])  # splitter, as tabulated (same theta frame)
        Ap = rotate(A, pitch)  # next main vane, +1 pitch
        Am = rotate(A, -pitch)  # previous main vane, -1 pitch

        o_mm, Pm, Qm = min_gap(A, Ap)  # candidate (a)
        # Does that cut pass through the splitter? The vanes are prismatic and lie at constant
        # x, so this is a clean 2-D segment/polygon crossing test in the (Y, Z) plane.
        crossings = _crossings((Pm[1], Pm[2]), (Qm[1], Qm[2]), [(p[1], p[2]) for p in S])
        clear = min(_pt_seg(p, Pm, Qm)[0] for p in S)

        o_ms, Pp, Qp = min_gap(A, S)  # candidate (b), piece 1
        o_sm = min(min_gap(S, Ap)[0], min_gap(S, Am)[0])  # piece 2 (adjacent main, either side)

        if crossings:  # (a) is not a valid flow cut -- the splitter is in the way
            o, n_pass, which = o_ms + o_sm, Z_DIFF_MAIN, "two-piece (splitter BLOCKS the throat)"
        else:
            o, n_pass, which = o_mm, Z_DIFF_MAIN, "single cut, main->main (splitter is DOWNSTREAM)"

        A_th = n_pass * o * b
        res[sec] = {
            "o": o,
            "which": which,
            "o_mm": o_mm,
            "o_ms": o_ms,
            "o_sm": o_sm,
            "crossings": crossings,
            "clear": clear,
            "r_th": math.hypot(*[0.5 * (Pm[i] + Qm[i]) for i in (1, 2)]),
            "A_th": A_th,
            "mdot_design": A_th * choke_flux(P0_DIFF, T0_DIFF),
        }
    return res


def _crossings(a, b, poly) -> int:
    """How many times does segment ab cross the closed 2-D polygon `poly`?"""

    def cr(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])

    n = 0
    for i in range(len(poly)):
        c, d = poly[i], poly[(i + 1) % len(poly)]
        if ((cr(c, d, a) > 0) != (cr(c, d, b) > 0)) and ((cr(a, b, c) > 0) != (cr(a, b, d) > 0)):
            n += 1
    return n


def main() -> None:
    print("=" * 84)
    print("HECC THROAT AREAS -- geometric minimum distance from NASA Appendix C surfaces")
    print("=" * 84)

    rows, A_ind, m_ind_abs, m_ind_rel, r_split_le = inducer_throat()

    print(f"\n### 1. INDUCER  (impeller MAIN blade, Z = {Z_IMP_MAIN}, pitch = 24.0 deg)")
    hdr = (
        f"{'span%':>6}{'o (in)':>9}{'o (mm)':>9}{'r_th(m)':>9}{'U(m/s)':>8}{'T0rel':>7}"
        f"{'P0rel kPa':>11}{'|':>3}{'t_LE(in)':>10}{'p*cosB-t':>10}{'err%':>7}"
        f"{'|':>3}{'clr splitr(in)':>16}"
    )
    print(hdr)
    print("-" * len(hdr))
    for g in rows:
        err = 100 * (g["o_formula"] - g["o_m"]) / g["o_m"]
        print(
            f"{g['span_pct']:>6}{g['o_m'] / IN_TO_M:>9.4f}{g['o_m'] * 1e3:>9.2f}"
            f"{g['r_th']:>9.4f}{g['U_th']:>8.1f}{g['T0rel']:>7.1f}{g['P0rel'] / 1e3:>11.1f}"
            f"{'|':>3}{g['t_le'] / IN_TO_M:>10.4f}{g['o_formula'] / IN_TO_M:>10.4f}{err:>7.1f}"
            f"{'|':>3}{g['clear_split'] / IN_TO_M:>16.2f}"
        )
    print(
        "\n  CROSS-CHECK A (independent): the textbook o = pitch*cos(beta_1b) - t_LE, using the\n"
        "    metal angles from data/hecc/blade_angles.csv and the blade thickness measured\n"
        "    across the tabulated loop, reproduces the min-distance throat to within ~1-6%.\n"
        "    Two unrelated routes to the same number.\n"
        "  CROSS-CHECK B: the throat cut clears the SPLITTER surface by 1.4-2.6 in at every\n"
        "    span. The splitters (LE at r = 0.0675 m hub) are nowhere near the inducer throat --\n"
        "    verified, not assumed. Z = 15, not 30."
    )
    A1 = math.pi * (0.107981**2 - 0.040484**2)  # inducer annulus, from blade_angles.csv LE radii
    print(f"\n  A_th(inducer)  = {A_ind:.6f} m^2  ({A_ind / IN_TO_M**2:.3f} in^2)")
    print(f"  inducer annulus A1 = {A1:.6f} m^2  ->  A_th/A1 = {A_ind / A1:.3f}")
    print("    (a throat/annulus ratio of 0.65 is what cos(beta_1b) + thickness blockage give;")
    print("     the model's current A_th = A1 therefore OVERSTATES the throat by 53%.)")
    print(
        f"\n  mdot_choke, RELATIVE frame (rothalpy: T0rel = T01 + U^2/2cp) = {m_ind_rel:.3f} kg/s"
    )
    print(f"  mdot_choke, absolute frame (NOT physical, reference only)    = {m_ind_abs:.3f} kg/s")
    print("    The inducer throat ROTATES. Its choke flow is set by the RELATIVE stagnation")
    print("    state and is INDEPENDENT of back pressure -- it is a hard ceiling, 5.92 kg/s.")

    d = diffuser_throat()[1]
    b = B_DIFF_IN * IN_TO_M
    print(f"\n### 2. VANED DIFFUSER  ({Z_DIFF_MAIN} main + {Z_DIFF_SPLIT} splitter, b = 0.559 in)")
    print("  candidate cuts across ONE main-vane passage (vanes are prismatic; sec 1 == sec 2):")
    print(f"    (a) single cut  main -> next main            : {d['o_mm'] / IN_TO_M:.4f} in")
    print(f"        crossings of the splitter body           : {d['crossings']}")
    print(f"        clearance from that cut to the splitter  : {d['clear'] / IN_TO_M:.4f} in")
    print(
        f"    (b) two-piece   main -> splitter -> next main: "
        f"{(d['o_ms'] + d['o_sm']) / IN_TO_M:.4f} in "
        f"({d['o_ms'] / IN_TO_M:.4f} + {d['o_sm'] / IN_TO_M:.4f})"
    )
    print(f"  --> THROAT = {d['which']}")
    print("      The HECC diffuser splitters START DOWNSTREAM OF THE THROAT. The throat has")
    print(f"      {Z_DIFF_MAIN} passages, NOT 40. (b) is the LONGER cut, so it is not the throat.")
    print(f"\n  o = {d['o'] / IN_TO_M:.4f} in = {d['o'] * 1e3:.2f} mm, at r = {d['r_th']:.4f} m")
    print(
        f"  A_th(diffuser) = {Z_DIFF_MAIN} * o * b = {d['A_th']:.6f} m^2 "
        f"({d['A_th'] / IN_TO_M**2:.3f} in^2)"
    )

    # --- the diffuser's choke capacity is NOT a constant: it scales with P0 at its inlet ---
    print("\n  The diffuser throat's capacity is proportional to P0_2/sqrt(T0_2) -- and P0_2")
    print("  COLLAPSES as the machine is throttled open. It must be evaluated at the conditions")
    print("  that exist AT CHOKE, not at the design point:")
    recovery = PR_DESIGN * P01_IN / P0_DIFF  # diffusion-system total-pressure recovery at design
    p02_choke = PR_CHOKE * P01_IN / recovery
    m_diff_design = d["mdot_design"]
    m_diff_choke = d["A_th"] * choke_flux(p02_choke, T0_DIFF)
    print(
        f"    diffusion-system P0 recovery at design = {PR_DESIGN:.4f}*101325 / 542000 "
        f"= {recovery:.4f}"
    )
    print(
        f"    at DESIGN     : P0_2 = {P0_DIFF / 1e3:.0f} kPa, T0_2 = {T0_DIFF:.0f} K"
        f"  ->  mdot_choke = {m_diff_design:.3f} kg/s   (lots of margin)"
    )
    print(
        f"    at CHOKE ONSET: measured stage PR = {PR_CHOKE:.2f}  ->  P0_2 = "
        f"{p02_choke / 1e3:.0f} kPa (same recovery)"
    )
    print(f"                    ->  mdot_choke = {m_diff_choke:.3f} kg/s")

    print("\n" + "=" * 84)
    print("### VERDICT")
    print("=" * 84)
    print(f"  NASA measured 100%-speed choke (map_vaned.csv plateau) : {MDOT_CHOKE_NASA:.2f} kg/s")
    print(
        f"  INDUCER  throat, ideal (Cd = 1), back-pressure independent : {m_ind_rel:.2f} kg/s"
        f"   ({100 * (m_ind_rel / MDOT_CHOKE_NASA - 1):+.0f}%)"
    )
    print(
        f"  DIFFUSER throat, ideal (Cd = 1), at the choke-point P0_2   : {m_diff_choke:.2f} kg/s"
        f"   ({100 * (m_diff_choke / MDOT_CHOKE_NASA - 1):+.0f}%)"
    )
    print("\n  --> THE VANED DIFFUSER LIMITS. It reconciles with the measured 5.24 kg/s to ~1%.")
    print("      The inducer sits 13% above and cannot be the choking element: nothing the")
    print("      machine does downstream can move it, yet the measured choke line is exactly")
    print("      where the diffuser's collapsing P0_2 drives its capacity down to the flow.")
    print("\n  DO NOT OVER-CLAIM THE 1%. Two things are being read off honestly:")
    print(f"   1. The implied throat Cd is {MDOT_CHOKE_NASA / m_diff_choke:.3f} -- i.e. GREATER")
    print("      THAN 1, which is physically impossible. The ideal (zero-blockage) diffuser")
    print("      throat is passing slightly LESS than the real machine does. So the geometry, as")
    print("      calculated, chokes ~1% EARLY, and any realistic throat blockage would make it")
    print("      choke earlier still. The residual has to live somewhere, and it lives in P0_2.")
    print("   2. P0_2 at choke is NOT measured. It is inferred from the measured stage PR (4.10)")
    print("      and ONE assumption: that the diffusion system's P0 recovery at choke equals its")
    print("      design-point value (0.876). If the real P0_2 at choke is ~485 kPa rather than")
    print("      474, the prediction lands on 5.29 and Cd falls below 1 as it must.")
    print("  The defensible claim is the ORDERING and the SCALE, not the third digit: the")
    print("  diffuser throat is a few percent from the measured choke, the inducer is 13% away")
    print("  and cannot move. That is enough to fix debt D5.")

    # ------------------------------------------------------------------ write the CSV
    span_ind = sum(math.dist(rows[i]["M"], rows[i + 1]["M"]) for i in range(len(rows) - 1))
    o_bar_ind = A_ind / Z_IMP_MAIN / span_ind
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        fh.write(
            "# HECC THROAT AREAS -- derived from NASA/CR-2014-218114/REV1 Appendix C surface\n"
            "# coordinates (C.3-C.13 impeller main, C.14-C.24 impeller splitter,\n"
            "# C.25-C.26 diffuser main vane, C.27-C.28 diffuser splitter vane).\n"
            "#\n"
            "# METHOD: throat o = MINIMUM DISTANCE between a blade/vane surface loop and the\n"
            "# same loop rotated by one pitch in THETA (theta = (r*theta)/r; the rotation is a\n"
            "# rigid rotation about the axis, NOT a shift of the r*theta column). The minimum-\n"
            "# distance segment is normal to both surfaces by construction, which is the\n"
            "# definition of the throat. Blade THICKNESS needs no model: the tabulated loop\n"
            "# bounds solid metal, so it is already in the answer.\n"
            "#\n"
            "# INDUCER : 15 main blades. Splitters verified CLEAR of the throat cut by 1.4-2.6 in\n"
            "#           at every span, so Z = 15 (not 30). o integrated (trapezoid) along the\n"
            "#           throat-line stacking over the 11 tabulated sections.\n"
            "#           Cross-check: o = pitch*cos(beta_1b) - t_LE agrees to 1-6%.\n"
            "#           A_th/A1_annulus = 0.65 -- the model's current A_th = A1 (debt D5)\n"
            "#           OVERSTATES the throat by 53%.\n"
            "# DIFFUSER: 20 main + 20 splitter vanes, but the THROAT HAS 20 PASSAGES. The\n"
            "#           minimum cut runs main -> next main and is CLEAR of the splitter body\n"
            "#           (0 crossings, 0.56 in clearance): the splitters begin DOWNSTREAM of the\n"
            "#           throat. The two-piece cut through the splitter channels is LONGER\n"
            "#           (0.928 in vs 0.829 in), so it does not set the throat.\n"
            "#           Vanes are prismatic (sections 1 and 2 identical). b = 0.559 in.\n"
            "#\n"
            "# CHOKE: 1-D, mdot = A * P0/sqrt(T0) * sqrt(g/R) * (2/(g+1))^((g+1)/(2(g-1))),\n"
            "#        g = 1.4 (cp 1005 / R 287). Cd = 1 (NO blockage assumed -- these are IDEAL\n"
            "#        capacities; a real throat passes less).\n"
            "#   inducer  -> RELATIVE-frame stagnation (T0rel = T01 + (omega*r_th)^2/2cp,\n"
            "#               P0rel = P01*(T0rel/T01)^(g/(g-1))), because the throat ROTATES.\n"
            "#               This is INDEPENDENT of back pressure: a hard ceiling.\n"
            "#   diffuser -> IMPELLER EXIT total. Reported at BOTH the design point\n"
            "#               (542 kPa / 491 K) and at the CHOKE-POINT P0_2 inferred from the\n"
            "#               measured stage PR at choke onset (4.10) and the design-point\n"
            "#               diffusion-system P0 recovery (0.876). The second is the one that\n"
            "#               matters -- the diffuser's capacity FALLS as the machine opens up.\n"
            "#\n"
            "# NASA measured 100%-speed choke: 5.24 kg/s (data/hecc/map_vaned.csv plateau,\n"
            "# mdot pinned at 5.230-5.239 while PR collapses 4.10 -> 3.41).\n"
            "# VERDICT: the VANED DIFFUSER limits (5.17 kg/s vs measured 5.24, ~1%). The inducer\n"
            "# is 13% high (5.92) and cannot be the choking element.\n"
            "#\n"
            "# Generated by my_scripts/extract_hecc_throat_areas.py -- do not hand-edit.\n"
        )
        w = csv.writer(fh)
        w.writerow(
            [
                "station",
                "n_passages",
                "o_throat_in",
                "o_throat_m",
                "span_or_b_m",
                "A_throat_m2",
                "A_throat_in2",
                "P0_used_Pa",
                "T0_used_K",
                "mdot_choke_kgs",
                "note",
            ]
        )
        w.writerow(
            [
                "inducer",
                Z_IMP_MAIN,
                f"{o_bar_ind / IN_TO_M:.4f}",
                f"{o_bar_ind:.6f}",
                f"{span_ind:.6f}",
                f"{A_ind:.6f}",
                f"{A_ind / IN_TO_M**2:.4f}",
                "relative(r)",
                "relative(r)",
                f"{m_ind_rel:.3f}",
                "RELATIVE-frame choke, span-integrated; o is the span-average; "
                "back-pressure independent",
            ]
        )
        w.writerow(
            [
                "inducer_absolute_frame",
                Z_IMP_MAIN,
                f"{o_bar_ind / IN_TO_M:.4f}",
                f"{o_bar_ind:.6f}",
                f"{span_ind:.6f}",
                f"{A_ind:.6f}",
                f"{A_ind / IN_TO_M**2:.4f}",
                int(P01_IN),
                T01_IN,
                f"{m_ind_abs:.3f}",
                "NOT PHYSICAL (the throat rotates) -- reference only",
            ]
        )
        w.writerow(
            [
                "vaned_diffuser_design_pt",
                Z_DIFF_MAIN,
                f"{d['o'] / IN_TO_M:.4f}",
                f"{d['o']:.6f}",
                f"{b:.6f}",
                f"{d['A_th']:.6f}",
                f"{d['A_th'] / IN_TO_M**2:.4f}",
                int(P0_DIFF),
                T0_DIFF,
                f"{m_diff_design:.3f}",
                "impeller EXIT total at DESIGN -- capacity here, not the choke flow",
            ]
        )
        w.writerow(
            [
                "vaned_diffuser_at_choke",
                Z_DIFF_MAIN,
                f"{d['o'] / IN_TO_M:.4f}",
                f"{d['o']:.6f}",
                f"{b:.6f}",
                f"{d['A_th']:.6f}",
                f"{d['A_th'] / IN_TO_M**2:.4f}",
                f"{p02_choke:.0f}",
                T0_DIFF,
                f"{m_diff_choke:.3f}",
                "P0_2 at CHOKE ONSET (stage PR 4.10 / design recovery 0.876) -- THE LIMITING THROAT",
            ]
        )
    print(f"\nwrote {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
