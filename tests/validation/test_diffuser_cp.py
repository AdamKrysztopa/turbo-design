"""Guard for ``my_scripts/diffuser_cp.py`` -- W3a Task A2.2, the Cp instrument.

Plan: docs/new-nasa-data/plans/_executed/27-w3a-diffuser-and-choke.md, Task A2.2.

A2.2 wires the ~96-tap vaned-diffuser static-pressure array into a MEASURED static
pressure recovery profile. It adds an INSTRUMENT, not physics: no coefficient is created,
changed or fitted (plan, box above Sec 0.1), and the driver emits a ledger with no
threshold and no verdict (plan [2a]).

THE TWO CONTRACTS THIS FILE EXISTS TO ENFORCE:

1. **The channel list is READ FROM THE ARCHIVE'S OWN DICTIONARY, never hard-coded**
   (plan, Task A2 preamble). `test_tap_channels_are_not_hard_coded` re-derives the tap set
   independently, straight from `*_metaData.csv`, and demands the driver match it. A
   hard-coded list silently goes stale against the archive and cannot be audited.

2. **Tap SCATTER is a distortion measurement, not model error** (plan [2d]). The model is
   meanline -- ONE averaged state per plane -- so a dense tap array validates ENDPOINTS.
   The circumferential spread between taps at the same radius is something the meanline
   cannot reproduce **by construction**. `test_scatter_is_reported_as_a_band` requires the
   driver to report it as a band, and `test_model_supplies_endpoints_only` requires the
   driver not to pretend the model has a continuous profile.

NO ``pytest.mark.validation``: unmarked = always runs (tests/conftest.py).
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

import diffuser_cp as dc  # noqa: E402

SPEED_FRAC = 0.70
CONFIG = "vaned"

# The archive's own description strings. Quoted here, in the TEST, so that the test derives
# the expected tap set independently of whatever the driver does.
_META = (
    REPO
    / "data"
    / "NASA-HECC-Data-Archive"
    / "HECC Vaned Configuration"
    / "Data"
    / "HECCvaned_metaData.csv"
)
_WANTED = {"Diffuser shroud static pressure", "Diffuser hub static pressure"}


def _expected_tap_cns() -> set:
    with open(_META, newline="") as fh:
        return {r["CN"] for r in csv.DictReader(fh) if r["DESCRIPTION"] in _WANTED}


@pytest.fixture(scope="module")
def taps():
    return dc.tap_specs(CONFIG)


@pytest.fixture(scope="module")
def rows():
    return dc.cp_profile(SPEED_FRAC, CONFIG)


# ------------------------------------------------- contract 1: no hard-coded channel list


def test_tap_channels_are_not_hard_coded(taps):
    assert {t.cn for t in taps} == _expected_tap_cns()


def test_the_array_is_the_ninety_six_taps_the_station_map_promises(taps):
    """inputs/12-station-map.md ranks this as the #3 available-not-wired channel and calls
    it '~96 hub+shroud statics'. It is exactly 96."""
    assert len(taps) == 96
    assert sum(t.wall == dc.WALL_SHROUD for t in taps) == 52
    assert sum(t.wall == dc.WALL_HUB for t in taps) == 44


def test_every_tap_carries_its_geometry(taps):
    """A tap without a radius cannot be placed in the passage, so it cannot contribute to a
    recovery PROFILE -- only to an unlocated average."""
    for t in taps:
        assert t.r_m > 0.0
        assert t.wall in (dc.WALL_HUB, dc.WALL_SHROUD)


def test_taps_span_the_vaned_passage(taps):
    """The taps must actually bracket r3 -> r4; a profile over a sub-range would silently
    validate part of the passage while reporting the whole."""
    rs = [t.r_m for t in taps]
    assert min(rs) <= dc.R3_M * 1.005
    assert max(rs) >= dc.R4_M * 0.995


# ---------------------------------------------------------------- the measured Cp itself


def test_cp_is_referenced_to_station_three(rows):
    """Cp = (P_tap - P3)/(P03 - P3). Both the numerator's reference and the normalising
    dynamic head are the DIFFUSER INLET's own, so the front-end offset divides out and this
    is a diffuser measurement rather than a stage one."""
    for r in rows:
        assert r.dyn_head_pa > 0.0
        for t in r.taps:
            expected = (t.p_pa - r.p3_pa) / r.dyn_head_pa
            assert t.cp_measured == pytest.approx(expected, rel=1e-12)


def test_cp_near_the_leading_edge_is_near_zero(rows):
    """A sanity anchor on the reduction: at the vane LE radius the tap static pressure IS
    (near) the station-3 static pressure, so Cp -> 0 there. If this drifts, the reference
    or the unit conversion is wrong."""
    for r in rows:
        le = [t for t in r.taps if t.r_m <= dc.R3_M * 1.01]
        assert le, "no taps at the leading-edge radius"
        assert abs(sum(t.cp_measured for t in le) / len(le)) < 0.25


def test_units_are_si_at_the_boundary(rows):
    """PSIA in the archive, Pa internally, converted once at the I/O boundary."""
    for r in rows:
        assert 1e4 < r.p3_pa < 5e6
        assert r.p03_pa > r.p3_pa


# --------------------------------------------- contract 2: scatter is a band, not an error


def test_scatter_is_reported_as_a_band(rows):
    """Plan [2d]: the dense array's scatter is a DISTORTION measurement the meanline cannot
    reproduce by construction -- never model error."""
    for r in rows:
        assert r.radial_bands
        for b in r.radial_bands:
            assert b.n_taps >= 1
            assert b.cp_max >= b.cp_median >= b.cp_min
            assert b.cp_spread == pytest.approx(b.cp_max - b.cp_min, rel=1e-12)


def test_model_supplies_endpoints_only(rows):
    """The meanline has NO intermediate passage stations (inputs/12-station-map.md). The
    driver must expose exactly the two planes it really has, and must not interpolate a
    profile it does not possess."""
    for r in rows:
        assert len(r.model) == 2
        assert [m.plane for m in r.model] == ["diffuser_LE", "diffuser_TE"]
        assert r.model[0].cp_model == pytest.approx(0.0, abs=1e-12)


# ------------------------------------------------------------------ row hygiene, as A0.1


def test_rows_are_settled_campaign_labelled_and_family_labelled(rows):
    assert rows
    assert all(r.dflag == "1" for r in rows)
    assert all(r.campaign not in (None, "") for r in rows)
    assert all(r.family == dc.FAMILY_VANED for r in rows)


def test_no_row_is_dropped_by_uflag(rows):
    """CLAUDE.md rule 7b: UFLAG is the CAMPAIGN label, never a settling flag."""
    import speedline_anatomy as sa

    assert len(rows) == len(sa.raw_rows_for(SPEED_FRAC, CONFIG))


def test_driver_carries_no_verdict(rows):
    banned = ("verdict", "pass", "fail", "ok", "within_band", "threshold", "residual_ok")
    for holder in (dc.RowCp, dc.TapCp, dc.RadialBand, dc.ModelCp, dc.TapSpec):
        assert not (set(holder.__dataclass_fields__) & set(banned))
