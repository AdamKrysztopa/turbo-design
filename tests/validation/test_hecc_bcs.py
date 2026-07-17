"""Per-reading boundary conditions in SI, with the MEAN clearance.

07 Sec 2: TCEXSET := TCEX1 + 0.003 in BY ARITHMETIC (Read-Me Sec 6.2.1 p.14) --
the 3 mil IS the eccentricity, so the circumferential mean is the midpoint
(TCEX1 + TCEXSET)/2. Jansen is LINEAR in eps (losses.py:936, eps appears once,
in the prefactor eps/b2), so the mean is the EXACT integral, not a weighting
choice. Feeding the max overstates clearance loss by 14.3%. Full disclosure per
07 Sec 2.1: this correction WORSENS agreement and is adopted anyway.

NO ``pytest.mark.validation`` on purpose: the marker check once matched the
*directory name* and silently skipped everything in tests/validation/ (see
conftest.py). Unmarked = always runs. Keep it that way.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_cases import bcs_of, read_map_rows  # noqa: E402
from hecc_decoder import load_decoder  # noqa: E402

ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"
DECODER = REPO / "data" / "hecc" / "archive_decoder.json"
PSI_TO_PA = 6894.757293168361
IN_TO_M = 0.0254


def _vaned_rows():
    rows = read_map_rows(ARCHIVE, load_decoder(DECODER))
    return [r for r in rows if r["source_file"] == "HECCvanedData_12MilExitClearance.csv"]


def test_inlet_pressure_is_test_day_not_standard_day():
    p = [bcs_of(r).p0_pa for r in _vaned_rows()]
    # 08: the rig ran well below standard day. Never 101325 Pa.
    assert max(p) < 101325.0
    assert 66_000 < min(p) < 96_000


def test_clearance_mean_is_the_midpoint_of_the_eccentric_gap():
    r = _vaned_rows()[0]
    b = bcs_of(r)
    expected = (float(r["TCEX1"]) + float(r["TCEXSET"])) / 2.0 * 1e-3 * IN_TO_M
    assert abs(b.clearance_mean_m - expected) < 1e-12


def test_vaned_clearance_mean_is_about_10_5_mil_not_12():
    means_mil = [bcs_of(r).clearance_mean_m / IN_TO_M * 1e3 for r in _vaned_rows()]
    avg = sum(means_mil) / len(means_mil)
    # 07 Sec 2: max 12.0 / min 9.0 / MEAN 10.5. Feeding 12 overstates loss 14.3%.
    assert 10.3 < avg < 10.8, f"got {avg} mil"


def test_bcs_carry_their_clearance_convention():
    b = bcs_of(_vaned_rows()[0])
    # Three "12 mil" conventions exist; a bare number is not enough (08 Sec 1.2).
    assert b.clearance_convention == "vaned_eccentric"
