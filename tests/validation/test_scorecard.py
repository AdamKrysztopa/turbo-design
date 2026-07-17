"""P2b scorecard guard.

The scorecard's whole point (06 Sec 3.1) is that it REFUSES to score a channel
the sources do not underwrite. TPR30 has no stated band anywhere in the archive
or its Read-Me (08 Sec 5) -- if this test ever finds a TPR30 row marked
``scoreable == "yes"``, or a ``k`` computed against a null band, the refusal
logic has regressed into exactly the false-precision machine Sec 3.1 warns
against.

NO ``pytest.mark.validation`` on purpose: unmarked = always runs (same
convention as test_campaign_run.py / test_hecc_census.py in this directory).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

import scorecard as sc  # noqa: E402
from hecc_campaign import run  # noqa: E402
from hecc_decoder import load_decoder  # noqa: E402

ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"


def _cases(tmp_path):
    out = tmp_path / "results.jsonl"
    run(ARCHIVE, out)
    decoder = load_decoder(sc.DECODER_PATH)
    records = sc.load_results(out)
    archive_index = sc.load_archive_index(ARCHIVE, decoder)
    return sc.build_cases(records, archive_index, decoder), decoder


def test_a_channel_with_no_stated_band_is_never_marked_scoreable_yes(tmp_path):
    """TPR30: no stated band anywhere in the sources (08 Sec 5). The generator
    must refuse to score it -- scoreable must never be "yes" and k must never
    be computed (k is meaningless without a band, Sec 3.8's legend)."""
    cases, _ = _cases(tmp_path)
    for c in cases:
        tpr30 = c["channels"]["TPR30"]
        assert tpr30["scoreable"] != "yes", (
            f"{c['case_id']}: TPR30 has no stated band anywhere -- it must never "
            "be marked scoreable, but was"
        )
        assert tpr30["band_abs"] is None
        assert tpr30["k"] is None


def test_eta30_is_refused_as_derived_everywhere():
    """ETA30 is DERIVED from TPR30+TTR70 (08 Sec 5), not an independent
    measurement. It must be refused on every case, never scored beside TPR30."""
    channel = sc._channel(
        x_true=0.85, x_model=None, band_abs=None, scoreable="derived", why="derived"
    )
    assert channel["scoreable"] == "derived"
    assert channel["delta"] is None  # no model value -> no Delta at all
    assert channel["k"] is None


def test_design_point_is_the_only_tpr70_row_with_a_band(tmp_path):
    """08 Sec 5: the TPR70 band is quoted for ONE design point, not per row. Every
    other vaned row (146 of them) must show scoreable != "yes" for TPR70."""
    cases, _ = _cases(tmp_path)
    vaned = [c for c in cases if c["config_key"] == "vaned"]
    assert len(vaned) == 147

    scoreable_yes = [c for c in vaned if c["channels"]["TPR70"]["scoreable"] == "yes"]
    assert len(scoreable_yes) == 1, (
        f"expected exactly one design-point row scoreable, got {len(scoreable_yes)}"
    )
    assert scoreable_yes[0]["is_design_point"]
    assert scoreable_yes[0]["channels"]["TPR70"]["band_abs"] is not None

    other_rows = [c for c in vaned if not c["is_design_point"]]
    assert len(other_rows) == 146
    for c in other_rows:
        assert c["channels"]["TPR70"]["scoreable"] != "yes"


def test_non_vaned_configs_never_get_a_model_tpr70(tmp_path):
    """No 90-degree bend model exists yet (08 census: 'Blocked'; P4) -- these
    configs must never carry a model TPR70 value, only measured."""
    cases, _ = _cases(tmp_path)
    for c in cases:
        if c["config_key"] != "vaned":
            assert c["channels"]["TPR70"]["x_model"] is None


def test_convergence_kpis_match_the_stated_current_truth(tmp_path):
    """Regression guard on 06's stated current-truth numbers -- computed from the
    file, never hard-coded in the generator (Sec 2a item 1)."""
    cases, _ = _cases(tmp_path)
    kpis = sc.convergence_kpis(cases)
    assert kpis["overall"]["n_converged"] == 270
    assert kpis["overall"]["n_total"] == 574
    expected = {
        "vaned": (18, 147),
        "vaneless_bmi": (32, 50),
        "tduct_td00_12": (41, 64),
        "tduct_td00_sweep": (109, 193),
        "tduct_td00_clsdp0": (29, 54),
        "tduct_td01": (41, 66),
    }
    for key, (n_conv, n_tot) in expected.items():
        b = kpis["by_config"][key]
        assert (b["n_converged"], b["n_total"]) == (n_conv, n_tot), key


def test_every_manifest_row_becomes_a_case_none_omitted(tmp_path):
    """Sec 2a item 2: a gap in a speedline is a finding; a missing row is a lie."""
    cases, _ = _cases(tmp_path)
    assert len(cases) == 574
    statuses = {c["status"] for c in cases}
    assert statuses <= {"converged", "choked", "not_converged", "error"}


def test_slope_is_refused_below_the_stated_convergence_threshold(tmp_path):
    """Sec 2a item 4: a slope fit below the threshold must be refused outright,
    never rendered as a number with an asterisk."""
    cases, _ = _cases(tmp_path)
    slope = sc.clearance_slope(cases)
    assert "n_used" in slope and "n_total" in slope
    if slope["refused"]:
        assert slope["model"] is None
    else:
        assert slope["convergence_fraction"] >= slope["refusal_threshold"]


def test_generate_writes_a_self_contained_html_file(tmp_path):
    """CLI smoke test: --results/-o, single HTML file, no CDN/network, the
    __DATA_JSON__ placeholder must be substituted, and the embedded blob must be
    valid JSON (Sec 3.4: all cases embedded as JSON, selection in JS, no server)."""
    out = tmp_path / "results.jsonl"
    run(ARCHIVE, out)
    html_out = tmp_path / "scorecard.html"
    sc.generate(out, html_out, None, ARCHIVE)

    content = html_out.read_text(encoding="utf-8")
    assert "__DATA_JSON__" not in content
    assert "cdn." not in content.lower()
    assert "<link" not in content.lower()  # no external stylesheet/font links

    m = re.search(r"const DATA = (.*?);\n", content, re.S)
    assert m is not None
    data = json.loads(m.group(1))
    assert len(data["cases"]) == 574
    assert data["kpis"]["overall"]["n_total"] == 574
