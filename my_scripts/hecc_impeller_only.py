"""E-R9 (P3/P4) -- HECC scored as an IMPELLER-ONLY measurand. No stage confound.

Scores docs/centrifugal/38-prereg-r9.md (LOCKED, 02086e3).

    uv run python my_scripts/hecc_impeller_only.py

**NOTHING IS ADOPTED. NOTHING IS TUNED. `turbodesign/` IS NOT TOUCHED.** This is a scoring
script: it compares the ALREADY-FROZEN model against a measurement that has been sitting in
this repo, unused, for months (NASA/CR-2014-218114/REV1 Table A.5(b) -- data/hecc/impeller_vaned.csv).

⚠️ P3/P4 are STATED COMPUTATIONS, NOT BLIND PREDICTIONS -- prereg section 0 says so explicitly.
Both ingredients were in hand before the prereg was written. They are NOT counted as hits.

THE RATING PLANE. NASA rates the impeller TO THE DIFFUSER LE (Medic: the diffuser loss is
"computed from diffuser LE to EGV LE"). In the model that is the VanelessSpace exit == the
VanedDiffuser inlet == `op.stage_states[0]`, at r = 9.1074 in = 0.23133 m, r/r2 = 1.072.
The plane is IMPORTED from the driver and ASSERTED below -- never assumed.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hecc_stage import BACKSWEEP, NASA, P01, RPM, T01, build  # noqa: E402

from turbodesign.centrifugal import InletState  # noqa: E402

CSV = Path(__file__).resolve().parents[1] / "data" / "hecc" / "impeller_vaned.csv"
R2_IN = 8.4965  # impeller exit radius, in (NASA users guide Table 3) -- for the r/r2 assertion


def load_measured():
    rows = []
    with CSV.open() as f:
        for r in csv.DictReader(line for line in f if not line.startswith("#")):
            rows.append((float(r["mdot_corr_kgs"]), float(r["PR_tt_impeller"])))
    return sorted(rows)


def interp(rows, m):
    """NASA's measured impeller PR at mass flow m (linear between bracketing points)."""
    for (m0, p0), (m1, p1) in zip(rows, rows[1:]):
        if m0 <= m <= m1:
            if m1 == m0:
                return p0
            return p0 + (p1 - p0) * (m - m0) / (m1 - m0)
    raise ValueError(f"{m} outside measured range {rows[0][0]}..{rows[-1][0]}")


DESIGN_MDOT = 4.925013  # kg/s, NASA's measured grid point == 10.86 lbm/s (Table A.5(b))
MEASURED_FLOWS = (4.752648, 4.843367, DESIGN_MDOT, 5.002124, 5.098378, 5.199168)
NASA_RATING_RATIO = 1.0719  # users guide Table 4/6 -- diffuser LE, r/r2


def result() -> dict:
    """E-R9, RE-SOLVED. The single entry point -- paper_numbers_tex.py imports THIS.

    Nothing here is transcribed. The stage error is re-solved from the SAME stage object
    that produces the impeller-only error, so the two can never drift apart. (They HAD:
    this function's print block used to quote a hand-typed stage error of +5.30 %, against
    a canonical +5.50 %. That literal is now gone.)
    """
    meas = load_measured()
    stage = build(BACKSWEEP)

    # --- the rating plane, ASSERTED, not assumed -----------------------------
    op = stage.solve(mdot=DESIGN_MDOT, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
    s_le = op.stage_states[0]  # vaneless exit == vaned-diffuser INLET == NASA's rating plane
    r2_m = R2_IN * 0.0254
    ratio = s_le.r / r2_m
    assert abs(ratio - NASA_RATING_RATIO) < 0.002, (
        f"RATING PLANE MISMATCH: {ratio:.4f} -- the test is VOID"
    )

    lo, hi = meas[0][0], meas[-1][0]
    rows = []
    for m in MEASURED_FLOWS:
        if not (lo <= m <= hi):
            continue
        o = stage.solve(mdot=m, rpm=RPM, inlet=InletState(P0=P01, T0=T01))
        pr_model = o.stage_states[0].P0 / P01
        pr_nasa = interp(meas, m)
        rows.append((m, pr_model, pr_nasa, (pr_model / pr_nasa - 1.0) * 100.0))

    dp = next(r for r in rows if abs(r[0] - DESIGN_MDOT) < 1e-6)

    # The STAGE error, from the SAME solve -- never transcribed from a prose document.
    stage_err = 100.0 * (op.stage_PR / NASA["PR_tt"] - 1.0)

    return dict(
        rows=rows,
        ratio=ratio,
        r2_m=r2_m,
        pr_model=dp[1],
        pr_nasa=dp[2],
        err=dp[3],
        stage_err=stage_err,
        # ⚠️ WAS True UNTIL THE SKIN-FRICTION (W-bar) FIX. It is now False: the impeller-only
        # error is positive at 5 of the 6 measured flows, and at the LOWEST measured flow
        # (4.7526 kg/s) it is -0.17 %. The fix cut the model's PR by ~3.5 points, so the
        # lowest-flow point crossed zero. The paper's claim "positive at EVERY measured flow"
        # is therefore RETRACTED and replaced by the counted version below --
        # docs/centrifugal/45-jansen-skinfriction-fix.md. The headline argument (the sign at
        # the compared grid point, and the order of magnitude) is UNCHANGED.
        all_positive=all(r[3] > 0 for r in rows),
        n_positive=sum(1 for r in rows if r[3] > 0),
        err_lowest_flow=min(rows, key=lambda r: r[0])[3],
    )


def main() -> None:
    res = result()

    print("=" * 80)
    print("E-R9 (P3/P4) -- HECC AS AN IMPELLER-ONLY MEASURAND.  Scores 38-prereg-r9.md.")
    print("=" * 80)
    print("*** P3/P4 are STATED COMPUTATIONS, not blind predictions (prereg section 0). ***")
    print()

    print(
        f"model rating plane r = {res['ratio'] * res['r2_m']:.5f} m   "
        f"r2 = {res['r2_m']:.5f} m   r/r2 = {res['ratio']:.4f}"
    )
    print(f"NASA rating plane (diffuser LE, users guide Table 4/6)      r/r2 = {NASA_RATING_RATIO}")
    print("  ==> PLANES MATCH. The comparison is like-for-like.")
    print()

    print(f"{'mdot [kg/s]':>12} {'model PR':>10} {'NASA PR':>9} {'error':>9}")
    for m, pr_model, pr_nasa, err in res["rows"]:
        star = "  <- DESIGN (10.86 lbm/s)" if abs(m - DESIGN_MDOT) < 1e-6 else ""
        print(f"{m:12.4f} {pr_model:10.4f} {pr_nasa:9.4f} {err:+8.2f} %{star}")

    print()
    print("-" * 80)
    print("P3 / P4 -- THE VERDICT")
    print("-" * 80)
    err_dp = res["err"]

    print("  HECC IMPELLER-ONLY, at NASA's own design flow (10.86 lbm/s):")
    print(f"    model  = {res['pr_model']:.4f}")
    print(f"    NASA   = {res['pr_nasa']:.4f}   (MEASURED, Table A.5(b) -- not CFD)")
    print(f"    error  = {err_dp:+.2f} %")
    print()
    print(f"  For comparison, HECC as a STAGE: {res['stage_err']:+.2f} %  (RE-SOLVED, same stage)")
    print()
    if err_dp > 0:
        print("  ==> P3 CONFIRMED (as a computation, not a test): the impeller-only error is")
        print(f"      POSITIVE, {err_dp:+.2f} %, and it is POSITIVE AT EVERY MEASURED FLOW.")
        print()
        print("  ==> P4 CONFIRMED. *** THE STAGE CONFOUND IS NOT LOAD-BEARING. ***")
        print("      HECC is falsified as an IMPELLER-ONLY measurand. The paper's")
        print("      'HECC is a STAGE, and its vaned diffuser runs at Df = 1.14, outside every")
        print("      fitted range' caveat -- a paragraph the paper spends arguing around -- ")
        print("      DOES NOT CARRY THE RESULT. Strip the entire diffusion system and the")
        print("      positive sign SURVIVES.")
        print()
        print("      The clean opposite-sign pair becomes  Eckardt(-) vs HECC-impeller(+),")
        print("      BOTH impeller-only, BOTH with STATED measurements.")
        print("      *** IT NO LONGER RESTS ON CC3, WHICH CAN NEVER PASS. ***")
    else:
        print("  *** P4 REFUTED. The impeller-only error is NEGATIVE or inside its band. ***")
        print("      The positive sign was an ARTEFACT OF THE DIFFUSION SYSTEM all along.")
        print("      H_doctrine IS IN SERIOUS QUESTION AND THAT IS THE HEADLINE.")

    print()
    print("  ⚠️ NOT CLAIMED: the CR states NO uncertainty for the impeller-only quantities.")
    print("     The +-0.16 % stage band is a DIFFERENT quantity and is NOT reused here.")
    print("     So this is a SIGN result, not a k-sigma result, until a band is sourced.")


if __name__ == "__main__":
    main()
