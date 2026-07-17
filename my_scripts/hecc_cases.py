"""Build the HECC case matrix from the NASA archive.

The design space is every test point in the archive, keyed by
(source_file, RDG) -- NEVER RDG alone: 63 RDGs appear in two files with seven
disagreeing temperature-derived columns (docs/new-nasa-data/08-design-space.md
Sec 1.1). The archive is read-only and untracked.

Import convention: my_scripts is NOT a package; consumers put it on sys.path
and import ``hecc_cases`` flat, as tests/validation/test_hecc_decoder.py does.
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

from hecc_decoder import Decoder

_MAP_FILES = (
    "HECC Vaned Configuration/Data/HECCvanedData_12MilExitClearance.csv",
    "HECC Vaneless Configuration/Data - Baseline Metal Inlet/"
    "HECCvanelessData_baselineMetalInlet_12MilExitClearance.csv",
    "HECC Vaneless Configuration/Data - Transition Duct Inlet/"
    "HECCtductData_TD00_12MilExitClearance.csv",
    "HECC Vaneless Configuration/Data - Transition Duct Inlet/HECCtductData_TD00_allClearance.csv",
    "HECC Vaneless Configuration/Data - Transition Duct Inlet/"
    "HECCtductData_TD00_12MilExitClearance_CLSDP0.csv",
    "HECC Vaneless Configuration/Data - Transition Duct Inlet/"
    "HECCtductData_TD01_12MilExitClearance.csv",
)


def read_map_rows(archive: Path, decoder: Decoder) -> list:
    """One dict per archive data row. Raw strings; no conversion here."""
    rows = []
    for rel in _MAP_FILES:
        path = archive / rel
        decoder.config_of(path.name)  # raises early on an undecoded file
        with open(path, newline="") as fh:
            for i, rec in enumerate(csv.DictReader(fh)):
                rec = dict(rec)
                rec["source_file"] = path.name
                rec["row_index"] = i
                rows.append(rec)
    return rows


def census(rows: list, decoder: Decoder) -> dict:
    """Count the design space. Two DIFFERENT true numbers, never conflated.

    n_manifest_rows   574 -- one per (source_file, RDG); every compound key unique
    n_physical_points 511 -- distinct RDGs; 63 readings appear in TWO files with
                             different station-30 reductions (08 Sec 1.1)
    Identity: n_manifest_rows - n_physical_points == n_shared_rdgs == 63

    Config grouping comes from the decoder table, never from substring-matching
    a filename (08 Sec 6).
    """
    keys = {(r["source_file"], r["RDG"]) for r in rows}
    rdg_counts = Counter(r["RDG"] for r in rows)
    per_config = Counter()
    for r in rows:
        per_config[decoder.config_of(r["source_file"]).key] += 1
    return {
        "n_manifest_rows": len(keys),
        "n_physical_points": len(rdg_counts),
        "n_shared_rdgs": sum(1 for n in rdg_counts.values() if n > 1),
        "per_config": dict(per_config),
    }
