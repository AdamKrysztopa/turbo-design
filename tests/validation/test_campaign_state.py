"""Task 6 guard: the solver computes slip factor sigma and a TE continuity residual,
then throws both away (solver.py:392,562,577). Recompute them in the driver from
OperatingPoint's returned state -- NOT by patching turbodesign/ to return them (06
Sec 2b; CLAUDE.md P2a Task 6 brief).

sigma's range (0, 1) is verified against WiesnerSlip's actual formula
(slip.py:130): sigma_b = 1 - sqrt(cos(beta2b))/Z**0.7. For any physical blade
count Z > 1 and |beta2b| < 90deg, sqrt(cos(beta2b)) in (0, 1] and Z**0.7 > 1, so
sigma_b in (0, 1) always -- hecc_stage.py never supplies r1_over_r2, so the
limiting-radius-ratio branch (which could in principle push sigma_b lower) is
never exercised here. The bound is a fact about this configuration, not an
assumption.

NO ``pytest.mark.validation`` on purpose (see conftest.py / test_campaign_run.py):
unmarked = always runs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_campaign import Status, run  # noqa: E402

ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"


def _converged_records(tmp_path) -> list[dict]:
    out = tmp_path / "results.jsonl"
    run(ARCHIVE, out)
    records = [json.loads(line) for line in out.read_text().splitlines()]
    ok = [r for r in records if r["status"] == Status.CONVERGED]
    assert ok, "no case converged -- that is itself the finding, investigate"
    return ok


def test_converged_records_carry_slip_and_residual(tmp_path):
    for r in _converged_records(tmp_path):
        assert 0.0 < r["model"]["slip_factor"] < 1.0
        assert r["model"]["te_residual"] >= 0.0


def test_losses_keep_internal_and_parasitic_apart(tmp_path):
    ok = _converged_records(tmp_path)[0]
    # CLAUDE.md rule 6: different physics, never one number.
    assert "internal" in ok["model"]["losses"]
    assert "parasitic" in ok["model"]["losses"]
    assert "total" not in ok["model"]["losses"]
