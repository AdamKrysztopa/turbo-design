"""Task 5 guard: the driver solves every case and drops none.

574 MANIFEST ROWS, covering 511 physical points: the 63 duplicated readings each get
their own record because their MEASURED station-30 reduction differs (08 Sec 1.1). The
model side will be identical for a shared RDG across its two files -- a free
determinism check (see test_shared_rdgs_get_identical_model_output below).

NO ``pytest.mark.validation`` on purpose: the marker check once matched the *directory
name* and silently skipped everything in tests/validation/ (see conftest.py).
Unmarked = always runs. Keep it that way.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))

from hecc_campaign import Status, run  # noqa: E402

ARCHIVE = REPO / "data" / "NASA-HECC-Data-Archive"


def _run(tmp_path) -> list[dict]:
    out = tmp_path / "results.jsonl"
    n = run(ARCHIVE, out)
    records = [json.loads(line) for line in out.read_text().splitlines()]
    assert len(records) == n, "run()'s return value must match what it wrote"
    return records


def test_run_writes_one_record_per_case_and_drops_none(tmp_path):
    records = _run(tmp_path)
    # 574 MANIFEST ROWS, not 511 physical points and not 573 -- a dropped case is a
    # lie (06 Sec 2a).
    assert len(records) == 574, "a dropped case is a lie (06 Sec 2a)"


def test_every_record_carries_a_status(tmp_path):
    records = _run(tmp_path)
    valid = {s.value for s in Status}
    assert all(r["status"] in valid for r in records)


def test_failed_cases_are_present_with_their_error(tmp_path):
    records = _run(tmp_path)
    failed = [r for r in records if r["status"] != Status.CONVERGED.value]
    for r in failed:
        assert r["error"], "a non-converged case must say why"
        assert r["model"] is None


def test_keys_are_unique_under_source_file_and_rdg(tmp_path):
    records = _run(tmp_path)
    keys = [(r["source_file"], r["RDG"]) for r in records]
    assert len(keys) == len(set(keys))


def test_shared_rdgs_get_identical_model_output(tmp_path):
    """The 63 RDGs shared between td00_all and td00_12 differ in their MEASURED
    station-30 reduction (08 Sec 1.1) but the model side only sees bcs_of(row) --
    same P00/T00/NCRPM/clearance channels, same geometry -- so if both converge their
    `model` dict must be bit-for-bit identical. This is the free determinism check
    the module docstring promises.
    """
    records = _run(tmp_path)
    by_rdg = defaultdict(list)
    for r in records:
        by_rdg[r["RDG"]].append(r)
    shared = [rs for rs in by_rdg.values() if len(rs) > 1]
    assert shared, "expected at least one RDG shared across two source files"
    checked = 0
    for rs in shared:
        converged = [r for r in rs if r["status"] == Status.CONVERGED.value]
        if len(converged) < 2:
            continue
        first = converged[0]["model"]
        for other in converged[1:]:
            assert other["model"] == first
        checked += 1
    assert checked > 0, "no shared RDG had >=2 converged records to compare"
