"""Guard for the M5 leave-one-out transfer test (my_scripts/mit_deniz_transfer.py).

Asserts the driver REPORTS the transfer outcome honestly -- it does NOT assert a model is good.
The result of record: the MIT-selected winner (D-GAL full Galvas recovery) FAILS to transfer to
the HECC stage (makes it worse), under one coefficient set. `turbodesign/` is untouched.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

import mit_deniz_transfer as mt  # noqa: E402

_T = None


def _transfer():
    global _T
    if _T is None:
        _T = mt.collect()  # heavy: two full HECC stage solves per row -- cache across tests
    return _T


def test_hecc_galvas_area_ratio_is_in_galvas_published_range():
    t = _transfer()
    assert 1.2 <= t["ar_galvas_hecc"] <= 5.0  # Galvas's published AR axis


def test_winner_fails_to_transfer_to_the_hecc_stage():
    """D-GAL beat D0 on the MIT component; on the HECC stage it is WORSE -- opposite corrections."""
    t = _transfer()
    assert t["n_scored_both"] > 50
    assert t["transfers"] is False
    assert t["dgal_mean_abs_err_tpr70"] > t["d0_mean_abs_err_tpr70"]  # worse, not better
    # a large majority of rows get worse under D-GAL
    assert t["n_dgal_worse_than_d0"] >= 0.8 * t["n_scored_both"]
    # both models OVER-predict the stage (signed error > 0); D-GAL over-predicts more
    assert t["d0_mean_signed_err"] > 0 and t["dgal_mean_signed_err"] > t["d0_mean_signed_err"]
    assert t["verdict"].startswith("FAILURE OF TRANSFER")


def test_out_of_range_rows_carry_their_reason():
    """Honesty: HECC rows outside Galvas's throat-Mach axis are reported, not silently dropped."""
    t = _transfer()
    assert t["dgal_out_of_range"] > 0  # HECC's high-flow rows exceed Galvas's 0.8 throat-Mach axis
    for recs in t["speed_lines"].values():
        for r in recs:
            if r["dgal_status"] in ("out_of_range", "choked", "error"):
                assert r["dgal_tpr70"] is None
                assert r["dgal_error"], "a non-converged D-GAL row must carry its reason"
