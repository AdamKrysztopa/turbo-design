"""Guards for the thin STAGE-card drivers (Eckardt O, CC3) and their xy view-model.

Tests the honesty contract and the xy render fields -- NOT that a model is good. Eckardt is
scoreable (a stated, coverage-factor-less band); CC3 is diagnostic-only (no measured band -> can
only fail or be inconclusive). `turbodesign/` is untouched by these drivers.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

import scorecard_data as sd  # noqa: E402
import stage_scorecard as ss  # noqa: E402


def test_eckardt_baseline_is_scoreable_and_honest():
    d = ss.build("eckardt_O")
    rows = d["panels"]["all"]["rows"]
    assert len(rows) == 5  # Eckardt TM-75232 Table 6.1, 5 measured points -- none dropped
    for r in rows:
        assert r["scoreable"] == "yes"  # a stated (coverage-factor-less) band exists
        assert r["band"] > 0
        if r["status"] == "converged":
            assert r["y_model"] is not None and r["delta"] is not None and r["k"] is not None
        else:
            assert r["error"], "a non-converged point must carry its solver exception"


def test_cc3_baseline_is_diagnostic_only_no_pass():
    """CC3 has no measured band (scaled from HECC) -> every row is diagnostic, never scoreable as a
    pass (DO-NOT-FIT §1c)."""
    d = ss.build("cc3")
    rows = d["panels"]["all"]["rows"]
    assert len(rows) == 16  # the 16 PR_tt rows; the 13 PR_ts rows are excluded upstream
    assert all(r["scoreable"] == "no_band" for r in rows)


def test_xy_view_model_adds_render_fields_and_verdict():
    """scorecard_data.build_xy_view_model bakes the flags the front end must not decide."""
    import json
    import tempfile

    for machine, want_in_verdict in (("eckardt_O", "within band"), ("cc3", "DIAGNOSTIC")):
        base = ss.build(machine)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(base, fh)
            path = Path(fh.name)
        vm = sd.build_xy_view_model(path)
        assert vm["kind"] == "xy"
        panel = vm["panels"]["all"]
        assert "axis" in panel and panel["axis"]["x_max"] > panel["axis"]["x_min"]
        assert want_in_verdict in panel["verdict"]
        for r in panel["rows"]:
            assert "within_band" in r  # baked per row
        # a diagnostic (no_band) machine can never report a within-band pass
        if machine == "cc3":
            assert all(r["within_band"] is False for r in panel["rows"])
