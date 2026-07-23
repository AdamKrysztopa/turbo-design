"""Guards for the MIT/Deniz component bake-off (M5 Step 1c, my_scripts/mit_deniz_bakeoff.py).

Tests the bake-off's INTEGRITY and the selection result, not a candidate's source worked example
(those live per candidate: Galvas in tests/unit/test_diffusion_galvas_candidate.py +
test_galvas_tables.py; D0 in the baseline; D4 IS the measured curve).

Guarded:
  1. All three RUN candidates appear for every scored row; the three BLOCKED are reported with a
     reason (not dropped).
  2. On the straight-channel target, D-GAL (Galvas, channel AR) beats D0 (annulus) on RMS residual
     -- the selection result -- yet BOTH are falsified (0 rows within band): the residual is
     structural. This asserts the driver REPORTS the outcome; it does not assert a model is good.
  3. D4 (MIT angle-collapse) is circular by construction (excluded from the physics selection) and
     reproduces the measured curve within band.
  4. Honesty: a non-converged candidate cell carries its actual solver reason (Choked /
     GalvasRangeError / the energy-consistency error), never a blank.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

import mit_deniz_bakeoff as bo  # noqa: E402


def _straight():
    return bo.bakeoff("straight_channel")


def test_all_run_candidates_present_and_blocked_reported():
    b = _straight()
    assert b["candidates_run"] == ["D0", "D_GAL", "D4"]
    # the three blocked candidates are reported WITH a reason, never silently dropped
    assert set(b["candidates_blocked"]) == {"D1", "D2", "D3"}
    for reason in b["candidates_blocked"].values():
        assert reason and len(reason) > 10
    for r in b["rows"]:
        for cid in ("D0", "D_GAL", "D4"):
            assert cid in r


def test_galvas_beats_d0_but_both_falsified_on_straight_channel():
    """The selection result of record: Galvas (channel AR=2.34) halves the annulus model's
    residual, yet neither published physics model reaches the MIT band."""
    b = _straight()
    d0, dgal = b["summaries"]["D0"], b["summaries"]["D_GAL"]
    # Galvas recovers more -> strictly lower RMS residual than the incumbent
    assert dgal["rms_residual"] < d0["rms_residual"]
    # ... yet BOTH are falsified on the component band
    assert d0["n_within_band"] == 0 and dgal["n_within_band"] == 0
    # both under-recover (measured exceeds model)
    assert d0["mean_signed_residual"] > 0 and dgal["mean_signed_residual"] > 0
    # the winner among the physics candidates is D-GAL, and it does NOT reach the band
    assert b["selection"]["winner"] == "D_GAL"
    assert b["selection"]["reaches_band"] is False


def test_d4_is_circular_and_excluded_from_selection():
    b = _straight()
    # D4 is the measured curve -> within band on (essentially) every row, by construction
    d4 = b["summaries"]["D4"]
    assert d4["n_within_band"] == d4["n_scored"]
    # ... and it is NOT a selection candidate (it is the transfer benchmark)
    assert "D4" in b["selection"]["excluded_circular"]
    assert "D4" not in b["selection"]["among"]


def test_non_converged_candidate_cells_carry_their_reason():
    """Honesty contract: any candidate cell that did not converge shows its solver reason."""
    for diff in ("straight_channel", "discrete_passage"):
        b = bo.bakeoff(diff)
        for r in b["rows"]:
            for cid in ("D0", "D_GAL"):
                cell = r[cid]
                if cell["status"] != "converged":
                    assert cell["cp_model"] is None
                    assert cell["error"], f"{diff} {cid} @ {r['alpha_deg']} missing its reason"
                else:
                    assert cell["cp_model"] is not None
