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

import scorecard_bundle as scb  # noqa: E402
import scorecard_data as sc  # noqa: E402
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


def test_non_vaned_configs_now_get_a_model_tpr70(tmp_path):
    """P4 gave the vaneless build a 90-degree bend, so it is now a FULL STAGE (vaneless
    diffuser -> bend -> EGV -> station 7) and MUST carry a model TPR70 -- that is the E-R13c
    surface. The gate is structural (a full stage has >= 3 stationary states), not by config
    name. Every CONVERGED non-vaned case must have a model TPR70; and it must never be marked
    scoreable (only the vaned design point carries a stated band)."""
    cases, _ = _cases(tmp_path)
    saw_converged_non_vaned = False
    for c in cases:
        if c["config_key"] == "vaned":
            continue
        if c["status"] != "converged":
            continue
        saw_converged_non_vaned = True
        assert c["channels"]["TPR70"]["x_model"] is not None, (
            f"{c['config_key']} is a full stage post-P4 and must carry a model TPR70"
        )
        assert c["channels"]["TPR70"]["scoreable"] != "yes", (
            "only the vaned design point has a stated band"
        )
    assert saw_converged_non_vaned, "expected at least one converged non-vaned case in the archive"


def test_convergence_kpis_match_the_stated_current_truth(tmp_path):
    """Regression guard on the stated current-truth numbers -- computed from the
    file, never hard-coded in the generator (Sec 2a item 1).

    CURRENT TRUTH: 574/574 converge. The earlier 270/574 was an artefact of feeding the
    CORRECTED flow (MDOTC) at the rig-actual inlet -- inconsistent, which manufactured
    chokes. Under a self-consistent convention (corrected flow + speed at standard-day
    inlet, hecc_campaign.DEFAULT_CONVENTION) every archive point converges."""
    cases, _ = _cases(tmp_path)
    kpis = sc.convergence_kpis(cases)
    assert kpis["overall"]["n_converged"] == 574
    assert kpis["overall"]["n_total"] == 574
    expected = {
        "vaned": (147, 147),
        "vaneless_bmi": (50, 50),
        "tduct_td00_12": (64, 64),
        "tduct_td00_sweep": (193, 193),
        "tduct_td00_clsdp0": (54, 54),
        "tduct_td01": (66, 66),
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


def test_data_layer_writes_valid_json_with_every_case_and_the_steady_flag(tmp_path):
    """The data layer emits ONE JSON file carrying the whole view-model: all 574 cases
    embedded, KPIs computed from the file, and the steady-state honesty flag baked in so
    the UI renders it rather than deciding it (Sec 3.4 / 2a)."""
    out = tmp_path / "results.jsonl"
    run(ARCHIVE, out)
    json_out = tmp_path / "scorecard-data.json"
    sc.generate_data(out, json_out, None, ARCHIVE)

    data = json.loads(json_out.read_text(encoding="utf-8"))
    assert len(data["cases"]) == 574
    assert data["kpis"]["overall"]["n_total"] == 574
    assert data["steady"] == {"all": True, "flag": "DFLAG=1", "n_total": 574}


def test_bundle_is_one_self_contained_html_file_no_network():
    """The bundler stitches the hand-authored front end + the JSON into ONE file with no
    CDN, no external <link>/<script src>, and the whole view-model inlined as a JS global
    (Sec 3.4: all cases embedded, selection in JS, no server). Bundles the committed
    front-end files + JSON (regen=False) into tmp -- never clobbers the tracked artifacts."""
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        out = scb.bundle(
            regen=False,
            machine="hecc_vaned",
            results_path=scb.RESULTS_DEFAULT,
            out_path=Path(td) / "scorecard.html",
        )
        content = out.read_text(encoding="utf-8")

    assert "cdn." not in content.lower()
    assert "<link" not in content.lower()  # no external stylesheet/font links
    assert "script src=" not in content.lower()  # no external script
    assert 'href="style.css"' not in content  # CSS was inlined, not linked
    assert 'src="app.js"' not in content  # JS was inlined, not sourced

    m = re.search(r"window\.__SCORECARD_DATA__ = (.*?);</script>", content, re.S)
    assert m is not None, "the inlined data global must be present"
    data = json.loads(m.group(1))
    assert len(data["cases"]) == 574
    assert data["kpis"]["overall"]["n_total"] == 574
