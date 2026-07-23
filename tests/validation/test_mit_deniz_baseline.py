"""Guards for the MIT/Deniz component baseline (M5 Step 1a, my_scripts/mit_deniz_baseline.py).

These test the BASELINE DRIVER's integrity -- the honesty contract and the transcribed geometry
-- NOT a candidate's source worked example (those tests live with the candidates, Step 1c).

What is guarded:
  1. Every scoreable CSV row is accounted for in the output -- no silent drops (the scorecard's
     whole honesty premise: a missing row is a lie).
  2. The MIT geometry in the driver matches the transcribed Table 2.2 (Deniz 1997 GTL #225);
     a drift here would silently change the machine under test.
  3. Non-converged rows carry the ACTUAL solver exception, never a blank (honesty contract).
  4. Cp is referenced to the diffuser INLET frame (the D-2 rule) and a converged value is
     regression-pinned, so the frozen D0 model cannot drift unnoticed on this branch.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

import mit_deniz_baseline as mdb  # noqa: E402


def _baseline():
    return mdb.build_baseline()


def test_every_csv_curve_row_is_accounted_for():
    """No silent drops: the count of output curve rows equals the count of CSV curve rows."""
    rows = mdb.load_rows()
    n_curve = {}
    for r in rows:
        if r["kind"] == "curve":
            n_curve[r["diffuser"]] = n_curve.get(r["diffuser"], 0) + 1
    base = _baseline()
    for diff, blk in base["diffusers"].items():
        assert len(blk["rows"]) == n_curve[diff], f"{diff}: rows dropped between CSV and output"
        assert blk["summary"]["n_curve_rows"] == n_curve[diff]


def test_geometry_matches_transcribed_table_2_2():
    """Table 2.2 (Deniz 1997 GTL #225 p.78) -> mit_deniz_geometry.md -> the driver. Pin it so a
    silent edit cannot change the hardware under test."""
    g = mdb.GEOMETRY["straight_channel"]
    assert g["r3"] == 0.203  # r1, inlet radius
    assert g["r4"] == 0.303  # r2, exit radius
    assert g["b"] == 0.009
    assert g["n_vanes"] == 30
    assert g["n_splitters"] == 0
    assert g["beta_le_deg"] == 69.0 and g["beta_te_deg"] == 69.0
    assert g["chord"] == 0.138  # channel length L
    # total geometric throat = Z * W_th * b
    assert abs(g["throat_area"] - 30 * 0.014 * 0.009) < 1e-12
    assert abs(g["throat_area"] - 0.00378) < 1e-6


def test_non_converged_rows_carry_the_solver_exception():
    """Honesty contract: a row whose D0 solve did not converge shows the ACTUAL exception, and a
    scored row carries a computed delta/k. A blank is never acceptable."""
    base = _baseline()
    for blk in base["diffusers"].values():
        for r in blk["rows"]:
            if r["status"] == "converged":
                assert r["cp_model"] is not None
                assert r["delta"] is not None and r["k"] is not None
            else:
                assert r["cp_model"] is None
                assert r["error"], "a non-converged row MUST show its solver exception"
            # Every row's Mach sweep records a status for every swept Mach (nothing dropped).
            assert len(r["sweep"]) == len(mdb.MACH_SWEEP)
            for p in r["sweep"]:
                if p["status"] != "converged":
                    assert p["error"], "a choked/errored sweep point must carry its reason"


def test_cp_is_diffuser_inlet_frame_and_pinned():
    """Cp is formed on the diffuser-INLET total/static (D-2 frame rule). Recompute one converged
    row's Cp straight from the frozen solve and confirm the driver reports the same value, and
    pin it so the frozen D0 model cannot drift on this branch."""
    fluid = mdb._fluid()
    vd = mdb.VanedDiffuser(**mdb.GEOMETRY["straight_channel"])
    base = _baseline()
    blk = base["diffusers"]["straight_channel"]
    ref_mach = blk["summary"]["reference_mach"]
    # the highest-angle scored row (nearest design / alpha_crit)
    scored = [r for r in blk["rows"] if r["status"] == "converged"]
    assert scored, "expected at least one converged straight-channel row"
    row = max(scored, key=lambda r: r["alpha_deg"])

    inlet, mdot = mdb._inlet_state(vd, row["alpha_deg"], ref_mach, fluid)
    out = vd.solve(inlet, mdot, fluid)
    cp_recomputed = (out.P - inlet.P) / (inlet.P0 - inlet.P)  # diffuser-INLET frame
    assert abs(cp_recomputed - row["cp_model"]) < 1e-9

    # Regression pin (frozen D0 on MIT geometry). If this moves, the frozen model changed.
    assert abs(row["cp_model"] - 0.490) < 0.01, f"D0 Cp drifted to {row['cp_model']:.4f}"


def test_baseline_is_falsified_and_says_so_honestly():
    """The result of record: on the component measurement the frozen model is FALSIFIED (0 rows
    within band) and under-recovers. This is the humbling snapshot, not a bug -- the test asserts
    the driver REPORTS it, it does not assert the model is good."""
    base = _baseline()
    sc = base["diffusers"]["straight_channel"]["summary"]
    assert sc["n_within_band"] == 0
    # residual = meas - model; POSITIVE means measured exceeds model, i.e. D0 UNDER-recovers.
    assert sc["mean_signed_residual"] is not None and sc["mean_signed_residual"] > 0
    # D0 chokes below the MIT inlet-Mach ceiling (the collapse-failure).
    assert sc["choke_onset_min_mach"] is not None
    assert sc["choke_onset_min_mach"] < sc["mit_mach_ceiling"]
