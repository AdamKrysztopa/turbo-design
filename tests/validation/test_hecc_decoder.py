"""The archive-filename decoder is the only place naming conventions live.

`HECCtductData_TD00_12MilExitClearance_CLSDP0.csv` is a filename, not a label.
Three different "12 mil" conventions exist in the archive (vaned mean 10.552 mil,
BMI 10.821 mil, tduct ~12.0 mil -- 13.8% apart, identical labels; see
docs/new-nasa-data/inputs/08-design-space.md Sec 1.2). Decoding inline would scatter
that across the codebase; it lives in data/hecc/archive_decoder.json and nowhere
else (08 Sec 6).

NO ``pytest.mark.validation`` here on purpose: this test reads one JSON table,
costs milliseconds, and guards every downstream P2a consumer. It must always run.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_decoder import load_decoder  # noqa: E402

DECODER = REPO / "data" / "hecc" / "archive_decoder.json"


def test_vaned_file_decodes_to_physical_label():
    d = load_decoder(DECODER)
    c = d.config_of("HECCvanedData_12MilExitClearance.csv")
    assert c.key == "vaned"
    assert c.diffuser == "vaned"
    assert c.inlet == "baseline_metal"
    assert "Vaned" in c.label and "12 mil" in c.label


def test_three_distinct_clearance_conventions_are_named():
    d = load_decoder(DECODER)
    conventions = {
        d.config_of(f).clearance_convention
        for f in (
            "HECCvanedData_12MilExitClearance.csv",
            "HECCvanelessData_baselineMetalInlet_12MilExitClearance.csv",
            "HECCtductData_TD00_12MilExitClearance.csv",
        )
    }
    # Three files all labelled "12 mil" that are NOT the same gap (08 Sec 1.2).
    assert len(conventions) == 3


def test_unknown_file_raises_rather_than_guessing():
    d = load_decoder(DECODER)
    try:
        d.config_of("HECCsomethingNew.csv")
    except KeyError as e:
        assert "not in the decoder" in str(e)
    else:
        raise AssertionError("unknown file must raise, never be guessed")
