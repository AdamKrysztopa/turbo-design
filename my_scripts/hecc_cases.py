"""Build the HECC case matrix from the NASA archive.

The design space is every test point in the archive, keyed by
(source_file, RDG) -- NEVER RDG alone: 63 RDGs appear in two files with seven
disagreeing temperature-derived columns (docs/new-nasa-data/inputs/08-design-space.md
Sec 1.1). The archive is read-only and untracked.

Import convention: my_scripts is NOT a package; consumers put it on sys.path
and import ``hecc_cases`` flat, as tests/validation/test_hecc_decoder.py does.
"""

from __future__ import annotations

import csv
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from hecc_decoder import Decoder, load_decoder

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


# --- unit conversion: the I/O boundary, and the ONLY place it happens ---
PSI_TO_PA = 6894.757293168361
RANKINE_TO_KELVIN = 5.0 / 9.0
IN_TO_M = 0.0254
MIL_TO_M = 1e-3 * IN_TO_M

# Anchored to the repo root, not the cwd (this file lives in REPO/my_scripts).
_DECODER_PATH = Path(__file__).resolve().parents[1] / "data" / "hecc" / "archive_decoder.json"


@lru_cache(maxsize=1)
def _decoder() -> Decoder:
    return load_decoder(_DECODER_PATH)


@dataclass(frozen=True)
class BCs:
    p0_pa: float
    t0_k: float
    n_rpm: float
    clearance_mean_m: float
    clearance_convention: str
    seal_dp_pa: float


def bcs_of(row: dict) -> BCs:
    """Boundary conditions for ONE reading, from that reading's own channels.

    P00 spans 9.71-13.79 psia across the map and drifts within a speedline;
    NCRPM does not (<=0.35% within-line). See 08-design-space.md.

    Units per HECCvaned_metaData.csv: P00 PSIA, T00 DEG R, NCRPM RPM,
    TCEX1/TCEXSET mil, CLSDP PSID. Converted to SI here and nowhere else.
    """
    cfg = _decoder().config_of(row["source_file"])
    # TCEXSET := TCEX1 + 0.003 in BY ARITHMETIC (Read-Me Sec 6.2.1 p.14) --
    # the 3 mil IS the eccentricity, so the circumferential mean is the midpoint.
    # Jansen is LINEAR in eps, so the mean is the EXACT integral (07 Sec 2.1).
    clearance_mil = (float(row["TCEX1"]) + float(row["TCEXSET"])) / 2.0
    return BCs(
        p0_pa=float(row["P00"]) * PSI_TO_PA,
        t0_k=float(row["T00"]) * RANKINE_TO_KELVIN,
        n_rpm=float(row["NCRPM"]),
        clearance_mean_m=clearance_mil * MIL_TO_M,
        clearance_convention=cfg.clearance_convention,
        seal_dp_pa=float(row["CLSDP"]) * PSI_TO_PA,
    )
