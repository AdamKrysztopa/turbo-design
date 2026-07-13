"""Derive CC3 impeller blade lengths (L_main, L_blade, L_splitter, Z_eff) from NASA's own
McKain & Holbrook coordinate tables (CR-204134, Tables II/III) -- SAME method as HECC's
``extract_hecc_blade_angles.py`` (true meridional-arc / true 3-D-camberline integration,
NOT a chord or a projection), reused per the task brief.

    uv run python my_scripts/extract_cc3_blade_geometry.py

READ THIS FIRST -- THIS SCRIPT DOES NOT PRODUCE A TRUSTWORTHY L_main / L_blade / L_splitter
=============================================================================================
The source scan (``research/papers/mckain_1997_NASA-CR-204134_cc3-coordinates.pdf``) has NO
text layer and tesseract OCR "produces garbage" on it (confirmed again this pass). The table
layout was reverse-engineered and the digit-encoding decoded (see
``research/notes/09-cc3.md``), and dozens of individual stations WERE read correctly and
cross-checked -- but full 41-row x 9-column (Table II) + ~29-row x 5-column (Table III)
transcription at the reliability this project demands was NOT completed in this pass.
Concretely, ``data/cc3/blade_geometry.csv`` (this script's only input) holds:

  - all 41 %M/MO stations (trivial, deterministic)
  - R_HUB:        41% coverage -> actually stations 1-24 (0-57.5% M/M0) + the TE anchor
  - THETA_SHROUD: full 41-station run (medium confidence -- not individually zoom-verified
                  digit by digit, only self-consistency + endpoint-anchor checked)
  - Z_HUB, R_SHROUD, Z_SHROUD, THETA_HUB: LE + TE ANCHORS ONLY (2 of 41 stations each)
  - Table III (splitter): ZERO rows -- not attempted

This means there is NO station in the CSV, other than the two endpoints (station 1 and
station 41), where R_HUB, Z_HUB, R_SHROUD and Z_SHROUD are ALL four present. A true
meridional arc-length integral needs a dense, PAIRED (hub, shroud) sequence; a true
camberline integral needs a dense, paired (R, THETA) sequence. Neither exists here.

WHAT THIS SCRIPT DOES DO, HONESTLY
-----------------------------------
1. Computes a 2-POINT CHORD across the mean line (LE anchor -> TE anchor) for the main
   blade. A chord is a LOWER BOUND on the true arc length for any curve (straight line is
   the shortest path between two points) -- it is reported as exactly that, a floor, not an
   estimate of L_main.
2. Computes a PARTIAL, HUB-ONLY meridional run (stations 1-24, i.e. 0-57.5% of the true
   0-100% M/M0 range) using the one quantity that DOES have dense coverage (R_HUB). This is
   NOT L_main (it is not mean-line, and it stops at 57.5%) -- it exists only to demonstrate
   the integration method and give an HECC-style independent cross-check (two numerically
   different routes to the same partial integral, reported as a percentage agreement).
3. Reports L_splitter and Z_eff as UNAVAILABLE (Table III has zero transcribed rows) --
   printed as "NOT COMPUTABLE", not defaulted to any fallback number.
4. Prints, explicitly, the McKain-implied Z_eff bound that is ALREADY in
   ``my_scripts/cc3_stage.py`` (25.5, from the stated 30%-M/M0 splitter-start fact) next to
   the naive 30.0 -- not a new result, just repeated here so this script's output is
   self-contained.

Bottom line, stated in the module docstring so it cannot be missed: **this extraction is
NOT trustworthy enough to wire into a validation run as a replacement for the
``l_main_m=None`` / ``l_splitter_m=None`` / ``l_blade_m=None`` fallback in
``my_scripts/cc3_stage.py``.** See ``research/notes/09-cc3.md`` for the full accounting of
what was read, what cross-checked, and what remains illegible without a cleaner scan or a
licensed table-extraction tool.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

IN_TO_M = 0.0254
REPO = Path(__file__).resolve().parent.parent
CSV_PATH = REPO / "data" / "cc3" / "blade_geometry.csv"

# What's already committed (not derived here) in my_scripts/cc3_stage.py -- repeated so
# this script's printout is self-contained, per the task's request to show Z_eff context.
N_BLADES = 15
N_SPLITTERS = 15
MCKAIN_SPLITTER_LE_FRACTION = 0.30  # McKain Table III's own starting row (%M/M0 = 30.0)
Z_EFF_NAIVE = float(N_BLADES + N_SPLITTERS)
Z_EFF_MCKAIN_BOUND = N_BLADES + N_SPLITTERS * (1.0 - MCKAIN_SPLITTER_LE_FRACTION)


def load_rows() -> list[dict]:
    if not CSV_PATH.exists():
        raise SystemExit(f"{CSV_PATH} not found -- run the extraction pass first")
    with open(CSV_PATH, newline="") as fh:
        data_lines = [ln for ln in fh if not ln.lstrip().startswith("#")]
    return list(csv.DictReader(data_lines))


def pivot(rows: list[dict], table: str) -> dict[int, dict[str, float]]:
    """station -> {quantity: value_in}."""
    out: dict[int, dict[str, float]] = {}
    for r in rows:
        if r["table"] != table:
            continue
        st = int(r["station"])
        out.setdefault(st, {})[r["quantity"]] = float(r["value"])
    return out


def chord_mean_line(stations: dict[int, dict[str, float]]) -> tuple[float, list[int]] | None:
    """2-point chord across the mean line, using only stations where R_HUB, Z_HUB,
    R_SHROUD and Z_SHROUD are ALL present. Returns (chord_length_m, [station_ids_used])."""
    complete = [
        st
        for st, vals in stations.items()
        if {"R_HUB", "Z_HUB", "R_SHROUD", "Z_SHROUD"} <= vals.keys()
    ]
    if len(complete) < 2:
        return None
    complete.sort()
    lo, hi = complete[0], complete[-1]

    def mean_pt(st: int) -> tuple[float, float]:
        v = stations[st]
        return (0.5 * (v["R_HUB"] + v["R_SHROUD"]), 0.5 * (v["Z_HUB"] + v["Z_SHROUD"]))

    r0, z0 = mean_pt(lo)
    r1, z1 = mean_pt(hi)
    chord_in = math.hypot(r1 - r0, z1 - z0)
    return chord_in * IN_TO_M, complete


def partial_hub_run(
    stations: dict[int, dict[str, float]],
) -> tuple[float, float, int, int] | None:
    """Meridional arc length of R_HUB alone (NOT mean-line, NOT full-range) over whatever
    contiguous run of stations has BOTH R_HUB and Z_HUB. Two independent numerical routes:
    (a) direct consecutive-station trapezoidal sum of sqrt(dR^2+dZ^2);
    (b) same points, but summed in REVERSE station order (an independent re-accumulation --
        floating-point summation order is the only thing that differs, so near-exact
        agreement is expected; this is a weaker check than HECC's two-METHOD cross-check,
        which this data does not support -- see module docstring: no dense THETA/R_HUB
        pairing exists to enable a genuinely different second method here).
    Returns (arc_m_forward, arc_m_reverse, station_lo, station_hi).
    """
    have = sorted(st for st, v in stations.items() if "R_HUB" in v and "Z_HUB" in v)
    # longest contiguous run
    runs: list[list[int]] = []
    cur: list[int] = []
    for st in have:
        if cur and st != cur[-1] + 1:
            runs.append(cur)
            cur = []
        cur.append(st)
    if cur:
        runs.append(cur)
    if not runs:
        return None
    run = max(runs, key=len)
    if len(run) < 2:
        return None

    pts = [(stations[st]["R_HUB"], stations[st]["Z_HUB"]) for st in run]

    def arc(seq: list[tuple[float, float]]) -> float:
        total = 0.0
        for i in range(1, len(seq)):
            total += math.hypot(seq[i][0] - seq[i - 1][0], seq[i][1] - seq[i - 1][1])
        return total * IN_TO_M

    fwd = arc(pts)
    rev = arc(list(reversed(pts)))
    return fwd, rev, run[0], run[-1]


def main() -> None:
    rows = load_rows()
    main_st = pivot(rows, "MAIN")
    splitter_st = pivot(rows, "SPLITTER")

    print("=" * 78)
    print("CC3 blade geometry extraction -- McKain & Holbrook CR-204134, Tables II/III")
    print("=" * 78)
    print(
        f"\nRows loaded: {len(rows)}  (MAIN stations: {len(main_st)}, SPLITTER stations: {len(splitter_st)})"
    )

    # ---------------------------------------------------------------- L_main (chord floor)
    print("\n--- L_main: MEAN-LINE meridional length, %M/M0 = 0 -> 100 ---")
    chord = chord_mean_line(main_st)
    if chord is None:
        print("  NOT COMPUTABLE -- no station has all four of R_HUB/Z_HUB/R_SHROUD/Z_SHROUD.")
    else:
        chord_m, used = chord
        print(f"  Stations with complete (R_HUB,Z_HUB,R_SHROUD,Z_SHROUD): {used}")
        print(f"  2-point CHORD across the mean line (LE->TE): {chord_m:.6f} m")
        print(
            "  THIS IS A LOWER BOUND, NOT L_main. A chord is <= the true arc length for any\n"
            "  curved path; McKain's own hub/shroud contours are visibly curved (the R_HUB\n"
            "  run below is NOT linear in %M/M0), so the true L_main is LARGER than this\n"
            "  number by an unknown amount. DO NOT use this value as l_main_m."
        )

    # ---------------------------------------------------------- partial hub-only run
    print("\n--- Partial, HUB-ONLY meridional run (demonstration + cross-check only) ---")
    partial = partial_hub_run(main_st)
    if partial is None:
        print("  NOT COMPUTABLE.")
    else:
        fwd, rev, lo, hi = partial
        pct_lo = main_st[lo]["PCT_M_M0"]
        pct_hi = main_st[hi]["PCT_M_M0"]
        agree_pct = 100.0 * (1.0 - abs(fwd - rev) / max(fwd, 1e-12))
        print(f"  Contiguous run: stations {lo}-{hi} (%M/M0 = {pct_lo:.1f} -> {pct_hi:.1f})")
        print(f"  Route A (forward trapezoidal sum over R_HUB,Z_HUB):  {fwd:.6f} m")
        print(f"  Route B (same points, reverse accumulation order):  {rev:.6f} m")
        print(
            f"  Agreement: {agree_pct:.4f}%  (expected ~100% -- this checks arithmetic, not data quality)"
        )
        print(
            f"  This covers only {pct_hi - pct_lo:.1f} of the true 100% M/M0 range, on the HUB\n"
            "  contour alone (no shroud, no mean-line average). It is NOT l_main_m."
        )

    # -------------------------------------------------------------------- L_blade
    print("\n--- L_blade: true 3-D camberline length (needs paired R + THETA, dense) ---")
    theta_and_r = [
        st for st, v in main_st.items() if "THETA_SHROUD" in v and "R_HUB" in v and "R_SHROUD" in v
    ]
    print(
        f"  Stations with BOTH a THETA and an R value present simultaneously: {sorted(theta_and_r)}"
    )
    print(
        "  NOT COMPUTABLE as a real integral -- only the 2 endpoint stations qualify, and a\n"
        "  2-point camberline integral degenerates to the same chord-floor problem as L_main\n"
        "  (worse, here, since THETA_HUB/THETA_SHROUD bodies were not transcribed at all\n"
        "  between the endpoints). l_blade_m is left UNAVAILABLE by this script."
    )

    # ----------------------------------------------------------------- L_splitter / Z_eff
    print("\n--- L_splitter and Z_eff ---")
    if not splitter_st:
        print("  Table III (splitter) was NOT transcribed this pass -- zero rows in the CSV.")
        print("  l_splitter_m: NOT COMPUTABLE.")
    print(
        f"\n  For reference (already committed in my_scripts/cc3_stage.py, NOT derived by this\n"
        f"  script): Z_eff naive (splitters full-length) = {Z_EFF_NAIVE:.1f}; McKain-implied\n"
        f"  bound (splitter LE at {MCKAIN_SPLITTER_LE_FRACTION * 100:.0f}% M/M0 of the main blade,\n"
        f"  i.e. L_SB/L_FB = {1 - MCKAIN_SPLITTER_LE_FRACTION:.2f} exactly) "
        f"= {Z_EFF_MCKAIN_BOUND:.1f}.\n"
        f"  This script CANNOT independently confirm the L_SB/L_FB=0.70 ratio numerically\n"
        f"  (would need L_main and L_splitter as absolute lengths, both unavailable) -- it can\n"
        f"  only repeat McKain's stated fact that Table III's own first row is %M/M0=30.0."
    )

    print("\n" + "=" * 78)
    print("VERDICT: l_main_m, l_blade_m, l_splitter_m, Z_eff are NOT wireable from this")
    print("extraction. See research/notes/09-cc3.md for what would be needed to complete it.")
    print("=" * 78)


if __name__ == "__main__":
    main()
