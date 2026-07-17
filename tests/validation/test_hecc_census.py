"""Census guard: 574 manifest rows covering 511 physical points. Both. Always.

08 Sec 1.1: td00_all and td00_12 share 63 RDGs (202-460) -- the same readings
under two station-30 reductions. The two true numbers are NOT the same quantity:

    574 MANIFEST ROWS      one per (source_file, RDG); every compound key unique
    511 PHYSICAL POINTS    distinct RDGs
    identity               574 - 511 == n_shared_rdgs == 63

An earlier draft of the plan conflated them into one field and demanded
n_unique_keys == 511, which is unsatisfiable for any implementation (adjudicated
in commits bbc58a6, a241cb1). census() now returns both, plus the identity.

NO ``pytest.mark.validation`` on purpose: the marker check once matched the
*directory name* and silently skipped everything in tests/validation/ (see
conftest.py). Unmarked = always runs. Keep it that way.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_cases import census, read_map_rows  # noqa: E402
from hecc_decoder import load_decoder  # noqa: E402

ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"
DECODER = REPO / "data" / "hecc" / "archive_decoder.json"


def _rows():
    return read_map_rows(ARCHIVE, load_decoder(DECODER))


def _census():
    # census() takes the decoder: config grouping comes from the decoder table,
    # never from substring-matching a filename (08 Sec 6).
    return census(_rows(), load_decoder(DECODER))


def test_manifest_rows_and_physical_points_are_different_numbers():
    c = _census()
    # BOTH are true and they are NOT the same quantity:
    #   574 MANIFEST ROWS      -- one per (source_file, RDG); all compound keys unique
    #   511 PHYSICAL POINTS    -- distinct RDGs; 63 readings appear in TWO files with
    #                             different station-30 reductions (08 Sec 1.1)
    # An earlier draft of this plan conflated them into one field and demanded
    # n_unique_keys == 511, which is unsatisfiable for any implementation.
    assert c["n_manifest_rows"] == 574, f"census drifted: {c}"
    assert c["n_physical_points"] == 511, f"census drifted: {c}"


def test_the_identity_that_ties_them_together():
    c = _census()
    # The 63 duplicates are the WHOLE difference. If this identity breaks, either
    # the archive changed or the keying did -- and we must know which.
    assert c["n_manifest_rows"] - c["n_physical_points"] == c["n_shared_rdgs"] == 63


def test_vaned_map_is_147_rows():
    c = _census()
    assert c["per_config"]["vaned"] == 147


def test_the_63_shared_rdgs_are_present_and_distinct_under_the_key():
    rows = _rows()
    c = _census()
    assert c["n_shared_rdgs"] == 63
    # Keyed by (source_file, RDG) the duplicates are DISTINCT cases, not collisions.
    keys = [(r["source_file"], r["RDG"]) for r in rows]
    assert len(keys) == len(set(keys)), "keys must be unique"


def test_the_key_is_compound_not_rdg_alone():
    rows = _rows()
    c = _census()
    n_rdg_only = len({r["RDG"] for r in rows})
    # A real tripwire: if census() is ever "simplified" to key on RDG alone, the
    # manifest silently collapses to the physical-point count and loses the 63
    # second station-30 reductions (08 Sec 1.1).
    assert c["n_manifest_rows"] == 574
    assert n_rdg_only == c["n_physical_points"] == 511
    assert n_rdg_only < c["n_manifest_rows"], (
        f"RDG-only keying would give {n_rdg_only} rows, losing "
        f"{c['n_manifest_rows'] - n_rdg_only} station-30 reductions"
    )
