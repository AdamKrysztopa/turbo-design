# P2a · Case matrix + driver — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the archive's **574 manifest rows** (covering **511 physical points**) into `results.jsonl` — one model solve per test point, paired with its measurement, with no case ever silently dropped.

**Architecture:** A decoder table holds every archive naming convention (never inline). `hecc_cases.py` reads the archive and emits an immutable case matrix keyed by `(source_file, RDG)`. `hecc_campaign.py` solves each case and appends one JSON record. The driver **records**; it never judges. P2b's scorecard consumes `results.jsonl` and is out of scope here.

**Tech Stack:** Python 3.9+, `uv`, pytest, stdlib `json`/`csv`. No new dependencies.

> ### ⚠️ PRE-FLIGHT CORRECTIONS (2026-07-17) — apply these; the task bodies below predate them
> 1. **The decoder table is JSON, not YAML.** `pyyaml` is **NOT installed** and Global Constraints
>    forbid new dependencies. Use `data/hecc/archive_decoder.json` and `json.load`. Wherever a task
>    shows `.yaml` / `yaml.safe_load`, read `.json` / `json.load`.
> 2. **`my_scripts` is NOT a package** — there is no `__init__.py`, and the codebase convention is
>    `sys.path.insert(0, "my_scripts")` then a **bare-name** import (see
>    `tests/unit/test_camberline_length.py:227`: `from hecc_stage import IMPELLER`). Wherever a task
>    shows `from my_scripts.X import Y`, use the established convention instead. **Task 1 Step 0:
>    read `tests/conftest.py` — if it already puts `my_scripts` on `sys.path`, follow that; do not
>    invent a third mechanism.**
> 3. **Ledger:** `.superpowers/sdd/progress.md` holds the **axial** plan's record. **Do not
>    overwrite it.** P2a's ledger is `.superpowers/sdd/progress-p2a.md`.

## Global Constraints

- **SI internally. Convert at the I/O boundary only, never inline in a formula.** The archive is US customary (psia, °R, inches, mils, lbm/s).
- **Angles in radians internally**; degrees only at the user-facing edge.
- **Never hand-type a number.** Every value read from the archive or computed.
- **Key every case by `(source_file, RDG)` — NEVER `RDG` alone.** 63 RDGs appear in two files with 7 disagreeing columns (`08` §1.1).
- **No case is ever dropped.** Statuses are recorded (`06` §2a).
- **New files under `my_scripts/`, `tests/validation/`, `data/` are git-excluded by `.git/info/exclude` (local-only, deliberate — it keeps our work out of a diff against `nasa/turbo-design`). Commit them with `git add -f`.** This is the existing convention; `my_scripts/current_numbers.py` is tracked exactly this way.
- **`turbodesign/` (upstream) must not be touched.** Zero lines. Verify with `git diff --stat turbodesign/` before every commit.
- The physics-guard hook prints a `LossType.Enthalpy` warning on **every** edit. **It is an upstream property, not your change. Ignore it** (CLAUDE.md).

---

### Task 1: The decoder table

**Files:**
- Create: `data/hecc/archive_decoder.yaml`
- Create: `my_scripts/hecc_decoder.py`
- Test: `tests/validation/test_hecc_decoder.py`

**Interfaces:**
- Produces: `load_decoder(path: Path) -> Decoder`; `Decoder.config_of(source_file: str) -> ConfigSpec` where `ConfigSpec` has fields `key: str`, `label: str`, `diffuser: str`, `inlet: str`, `clearance_convention: str`, `b3_in: float`.

**Why this exists:** `08` §6 — every naming convention is a place a bug hides. `HECCtductData_TD00_12MilExitClearance_CLSDP0.csv` is a filename, not a label. **Three different "12 mil" conventions exist** (vaned 10.552, BMI 10.821, tduct ≈12.0 — 13.8% apart). Decoding inline would scatter that across the codebase.

- [ ] **Step 1: Write the failing test**

```python
# tests/validation/test_hecc_decoder.py
from pathlib import Path
from my_scripts.hecc_decoder import load_decoder

DECODER = Path("data/hecc/archive_decoder.yaml")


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
    # Three files all labelled "12 mil" that are NOT the same gap (08 §1.2).
    assert len(conventions) == 3


def test_unknown_file_raises_rather_than_guessing():
    d = load_decoder(DECODER)
    try:
        d.config_of("HECCsomethingNew.csv")
    except KeyError as e:
        assert "not in the decoder" in str(e)
    else:
        raise AssertionError("unknown file must raise, never be guessed")
```

- [ ] **Step 2: Run it and watch it fail**

Run: `uv run pytest tests/validation/test_hecc_decoder.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'my_scripts.hecc_decoder'`

- [ ] **Step 3: Write the decoder table**

Read `data/NASA-HECC-Data-Archive/HECC Data Read-Me.pdf` §6.2.1, §7.3.1, §7.3.2, §7.4 and confirm each field below against it. **Every entry cites its source.**

```yaml
# data/hecc/archive_decoder.yaml
# Decoder for NASA HECC Data Archive file naming. GENERATED BY HAND FROM THE READ-ME.
# Source: NASA/TM-20240003692/REV1 (2025-03-04), read 2026-07-17.
# Every archive naming convention lives HERE and nowhere else (08 §6).
#
# clearance_convention: the three "12 mil" labels are NOT the same gap (08 §1.2).
#   TCEXSET := TCEX1 + 0.003 in BY ARITHMETIC (Read-Me §6.2.1 p.14) -- the 3 mil
#   IS the eccentricity, so mean = (TCEX1 + TCEXSET)/2.
configs:
  HECCvanedData_12MilExitClearance.csv:
    key: vaned
    label: "Vaned · metal inlet · 12 mil exit clearance · seal ΔP 0.5 psid"
    diffuser: vaned
    inlet: baseline_metal
    clearance_convention: vaned_eccentric      # mean 10.552 mil
    b3_in: 0.559                               # vaned pinch
  HECCvanelessData_baselineMetalInlet_12MilExitClearance.csv:
    key: vaneless_bmi
    label: "Vaneless · baseline metal inlet · 12 mil exit clearance"
    diffuser: vaneless
    inlet: baseline_metal
    clearance_convention: bmi_eccentric        # mean 10.821 mil -- a THIRD convention
    b3_in: 0.480
  HECCtductData_TD00_12MilExitClearance.csv:
    key: tduct_td00_12
    label: "Vaneless · transition duct TD00 · 12 mil exit clearance"
    diffuser: vaneless
    inlet: transition_duct_td00
    clearance_convention: tduct_concentric     # mean ~12.0; §7.3.1 eccentricity improved
    b3_in: 0.480
  HECCtductData_TD00_allClearance.csv:
    key: tduct_td00_sweep
    label: "Vaneless · transition duct TD00 · clearance sweep 12/18/24/30 mil"
    diffuser: vaneless
    inlet: transition_duct_td00
    clearance_convention: tduct_concentric
    b3_in: 0.480
  HECCtductData_TD00_12MilExitClearance_CLSDP0.csv:
    key: tduct_td00_clsdp0
    label: "Vaneless · transition duct TD00 · 12 mil · seal ΔP ≈ 0"
    diffuser: vaneless
    inlet: transition_duct_td00
    clearance_convention: tduct_concentric
    b3_in: 0.480
  HECCtductData_TD01_12MilExitClearance.csv:
    key: tduct_td01
    label: "Vaneless · transition duct TD01 · 12 mil exit clearance"
    diffuser: vaneless
    inlet: transition_duct_td01
    clearance_convention: tduct_concentric
    b3_in: 0.480
```

- [ ] **Step 4: Write the loader**

```python
# my_scripts/hecc_decoder.py
"""Decode NASA HECC archive filenames into physical configuration.

The archive's own names are not self-explaining and MUST NOT be shown raw or
parsed inline. Every convention lives in data/hecc/archive_decoder.yaml.
See docs/new-nasa-data/08-design-space.md Sec 6.
"""
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class ConfigSpec:
    key: str
    label: str
    diffuser: str
    inlet: str
    clearance_convention: str
    b3_in: float


class Decoder:
    def __init__(self, configs: dict):
        self._configs = configs

    def config_of(self, source_file: str) -> ConfigSpec:
        name = Path(source_file).name
        if name not in self._configs:
            raise KeyError(
                f"{name!r} is not in the decoder table. Add it to "
                f"data/hecc/archive_decoder.yaml with its Read-Me citation. "
                f"Never guess a convention."
            )
        return ConfigSpec(**self._configs[name])

    def source_files(self) -> list:
        return sorted(self._configs)


def load_decoder(path: Path) -> Decoder:
    with open(path) as fh:
        raw = yaml.safe_load(fh)
    return Decoder(raw["configs"])
```

- [ ] **Step 5: Run the tests**

Run: `uv run pytest tests/validation/test_hecc_decoder.py -v`
Expected: 3 passed

- [ ] **Step 6: Commit** (note `-f` — see Global Constraints)

```bash
git diff --stat turbodesign/   # MUST be empty
git add -f data/hecc/archive_decoder.yaml my_scripts/hecc_decoder.py tests/validation/test_hecc_decoder.py
git commit -m "feat(hecc): decoder table for archive naming conventions

The three '12 mil' labels are three different gaps (13.8% apart). Decoding
inline would scatter that across the codebase; it lives in one table, each
entry citing the Read-Me."
```

---

### Task 2: The census guard — lock 511 before anything can drift

**Files:**
- Create: `my_scripts/hecc_cases.py`
- Test: `tests/validation/test_hecc_census.py`

**Interfaces:**
- Consumes: `load_decoder`, `Decoder.config_of` (Task 1).
- Produces: `read_map_rows(archive: Path, decoder: Decoder) -> list[dict]` — one dict per archive row with `source_file`, `row_index`, `RDG` plus every raw channel as a string; `census(rows, decoder) -> dict` with keys `n_manifest_rows` (574), `n_physical_points` (511), `n_shared_rdgs` (63), `per_config: dict[str, int]`.

**Why first:** `08` §1.1 — the naive row sum is 574 and the truth is **511**. A generator that silently double-counts 63 readings would poison every aggregate downstream. **Lock the count before building on it.**

- [ ] **Step 1: Write the failing test**

```python
# tests/validation/test_hecc_census.py
from pathlib import Path

from my_scripts.hecc_cases import census, read_map_rows
from my_scripts.hecc_decoder import load_decoder

ARCHIVE = Path("data/NASA-HECC-Data-Archive")
DECODER = Path("data/hecc/archive_decoder.yaml")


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
```

- [ ] **Step 2: Run it and watch it fail**

Run: `uv run pytest tests/validation/test_hecc_census.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'my_scripts.hecc_cases'`

- [ ] **Step 3: Implement the reader and census**

```python
# my_scripts/hecc_cases.py
"""Build the HECC case matrix from the NASA archive.

The design space is every test point in the archive, keyed by
(source_file, RDG) -- NEVER RDG alone: 63 RDGs appear in two files with seven
disagreeing temperature-derived columns (docs/new-nasa-data/08-design-space.md
Sec 1.1). The archive is read-only and untracked.
"""
import csv
from collections import Counter
from pathlib import Path

from my_scripts.hecc_decoder import Decoder

_MAP_FILES = (
    "HECC Vaned Configuration/Data/HECCvanedData_12MilExitClearance.csv",
    "HECC Vaneless Configuration/Data - Baseline Metal Inlet/"
    "HECCvanelessData_baselineMetalInlet_12MilExitClearance.csv",
    "HECC Vaneless Configuration/Data - Transition Duct Inlet/"
    "HECCtductData_TD00_12MilExitClearance.csv",
    "HECC Vaneless Configuration/Data - Transition Duct Inlet/"
    "HECCtductData_TD00_allClearance.csv",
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


def census(rows: list, decoder) -> dict:
    """Count the design space. Two DIFFERENT true numbers, never conflated.

    n_manifest_rows   574 -- one per (source_file, RDG); every compound key unique
    n_physical_points 511 -- distinct RDGs; 63 readings appear in TWO files with
                             different station-30 reductions (08 Sec 1.1)
    Identity: n_manifest_rows - n_physical_points == n_shared_rdgs == 63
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


```

- [ ] **Step 4: Run the tests**

Run: `uv run pytest tests/validation/test_hecc_census.py -v`
Expected: all passing. **If the counts differ from 574 manifest rows / 511 physical points, STOP** — the census is the foundation; **do not adjust the assertion to match the code.** Re-read `08` §1.1 and establish whether the analysis or the archive changed.

- [ ] **Step 5: Commit**

```bash
git diff --stat turbodesign/   # MUST be empty
git add -f my_scripts/hecc_cases.py tests/validation/test_hecc_census.py
git commit -m "test(hecc): lock the census at 511 unique cases

The naive row sum is 574; td00_all and td00_12 share 63 RDGs whose seven
temperature-derived columns disagree. Keyed by (source_file, RDG) they are
distinct cases. One test asserts the collision HAZARD still exists, so
'simplifying' the key back to RDG fails loudly."
```

---

### Task 3: Boundary conditions, per reading, in SI

**Files:**
- Modify: `my_scripts/hecc_cases.py`
- Test: `tests/validation/test_hecc_bcs.py`

**Interfaces:**
- Consumes: `read_map_rows` (Task 2), `Decoder.config_of` (Task 1).
- Produces: `bcs_of(row: dict) -> BCs` — frozen dataclass with `p0_pa: float`, `t0_k: float`, `n_rpm: float`, `clearance_mean_m: float`, `clearance_convention: str`, `seal_dp_pa: float`.

**Why:** `08` — inlet P₀ spans **9.71–13.79 psia** across the map and drifts within a speedline; `NCRPM` does **not** (≤0.35% within-line). The clearance mean is `(TCEX1 + TCEXSET)/2` because `TCEXSET := TCEX1 + 0.003 in` **by arithmetic** (Read-Me §6.2.1) — the 3 mil **is** the eccentricity.

- [ ] **Step 1: Write the failing test**

```python
# tests/validation/test_hecc_bcs.py
from pathlib import Path

from my_scripts.hecc_cases import bcs_of, read_map_rows
from my_scripts.hecc_decoder import load_decoder

ARCHIVE = Path("data/NASA-HECC-Data-Archive")
DECODER = Path("data/hecc/archive_decoder.yaml")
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
```

- [ ] **Step 2: Run it and watch it fail**

Run: `uv run pytest tests/validation/test_hecc_bcs.py -v`
Expected: FAIL — `ImportError: cannot import name 'bcs_of'`

- [ ] **Step 3: Implement**

Append to `my_scripts/hecc_cases.py`:

```python
from dataclasses import dataclass

from my_scripts.hecc_decoder import load_decoder

# --- unit conversion: the I/O boundary, and the ONLY place it happens ---
PSI_TO_PA = 6894.757293168361
RANKINE_TO_KELVIN = 5.0 / 9.0
IN_TO_M = 0.0254
MIL_TO_M = 1e-3 * IN_TO_M

_DECODER_PATH = Path("data/hecc/archive_decoder.yaml")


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
    """
    cfg = load_decoder(_DECODER_PATH).config_of(row["source_file"])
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
```

- [ ] **Step 4: Run the tests**

Run: `uv run pytest tests/validation/test_hecc_bcs.py -v`
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git diff --stat turbodesign/   # MUST be empty
git add -f my_scripts/hecc_cases.py tests/validation/test_hecc_bcs.py
git commit -m "feat(hecc): per-reading BCs in SI, with the mean clearance

Each case takes its own P00/T00/NCRPM. The clearance mean is (TCEX1+TCEXSET)/2
because TCEXSET := TCEX1 + 0.003 in by arithmetic (Read-Me 6.2.1) -- the 3 mil
IS the eccentricity. Jansen is linear in eps, so the mean is the exact integral,
not a weighting choice. It also WIDENS our over-prediction; adopted anyway."
```

---

### Task 4: The status taxonomy — prove the driver cannot silently swallow a failure

**Files:**
- Create: `my_scripts/hecc_campaign.py`
- Test: `tests/validation/test_campaign_status.py`

**Interfaces:**
- Produces: `Status` (str enum: `CONVERGED`, `CHOKED`, `NOT_CONVERGED`, `ERROR`); `classify(exc: BaseException | None) -> Status`.

**Why before the driver:** `06` §2a. The solver raises typed `Choked` (`solver.py:33`) and `NotConverged` (`solver.py:209`) — **but stationary-row choke raises a bare `ValueError`** (`diffusion.py:741`), which is why `hecc_stage.py:312` does `except Exception: break`. **A driver inheriting that pattern converts real failures into absences across 511 cases, and an absence looks like a clean scorecard.**

- [ ] **Step 1: Read the exception sites first**

Run: `uv run python -c "import inspect, turbodesign.centrifugal.solver as s; print(inspect.getsource(s.Choked)); print(inspect.getsource(s.NotConverged))"`
Confirm the class names and import path before writing the test. If they differ, use the real ones.

- [ ] **Step 2: Write the failing test**

```python
# tests/validation/test_campaign_status.py
import pytest

from turbodesign.centrifugal.solver import Choked, NotConverged

from my_scripts.hecc_campaign import Status, classify


def test_success_is_converged():
    assert classify(None) is Status.CONVERGED


def test_choke_is_distinct_from_failure():
    assert classify(Choked("choked")) is Status.CHOKED


def test_not_converged_is_distinct_from_error():
    assert classify(NotConverged("residual")) is Status.NOT_CONVERGED


def test_bare_valueerror_is_recorded_not_swallowed():
    # diffusion.py:741 raises a BARE ValueError for stationary-row choke.
    # hecc_stage.py:312 does `except Exception: break` -- the driver MUST NOT.
    assert classify(ValueError("stationary row choked")) is Status.ERROR


def test_every_status_is_recordable_none_is_a_drop():
    # There is no code path that yields "no record". Absence is not a status.
    for exc in (None, Choked("c"), NotConverged("n"), ValueError("v"), RuntimeError("r")):
        assert classify(exc) in set(Status)
```

- [ ] **Step 3: Run it and watch it fail**

Run: `uv run pytest tests/validation/test_campaign_status.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'my_scripts.hecc_campaign'`

- [ ] **Step 4: Implement**

```python
# my_scripts/hecc_campaign.py
"""Solve every HECC archive case. Record; never judge.

The driver writes a typed status and moves on. It NEVER decides whether a case
counts -- that decision is the scorecard's, made visibly, by a human. If the
model fails to converge on 90% of the design space, that IS the result, and a
driver that dropped those cases would render a tidy scorecard over a model that
barely runs. See docs/new-nasa-data/06-campaign-design.md Sec 2a.
"""
from enum import Enum

from turbodesign.centrifugal.solver import Choked, NotConverged


class Status(str, Enum):
    CONVERGED = "converged"
    CHOKED = "choked"
    NOT_CONVERGED = "not_converged"
    ERROR = "error"


def classify(exc: BaseException) -> Status:
    """Map a solve outcome to a status. Absence is NOT a status."""
    if exc is None:
        return Status.CONVERGED
    if isinstance(exc, Choked):
        return Status.CHOKED
    if isinstance(exc, NotConverged):
        return Status.NOT_CONVERGED
    # Bare ValueError from diffusion.py:741 (stationary-row choke) lands here,
    # and so does anything unforeseen. Recorded, never swallowed.
    return Status.ERROR
```

- [ ] **Step 5: Run the tests**

Run: `uv run pytest tests/validation/test_campaign_status.py -v`
Expected: 5 passed

- [ ] **Step 6: Commit**

```bash
git diff --stat turbodesign/   # MUST be empty
git add -f my_scripts/hecc_campaign.py tests/validation/test_campaign_status.py
git commit -m "feat(hecc): status taxonomy — the driver records, it never judges

Stationary-row choke raises a bare ValueError (diffusion.py:741); the existing
speedline script does `except Exception: break`. Across 511 cases that turns
real failures into absences, and an absence looks like a clean scorecard."
```

---

### Task 5: The driver — solve 511 cases, drop none

**Files:**
- Modify: `my_scripts/hecc_campaign.py`
- Test: `tests/validation/test_campaign_run.py`

**Interfaces:**
- Consumes: `bcs_of` (Task 3), `classify`/`Status` (Task 4), `read_map_rows` (Task 2).
- Produces: `solve_case(row: dict) -> dict` — a record with `case_id`, `source_file`, `row_index`, `RDG`, `status`, `bcs`, `model` (or `None`), `error`; `run(archive: Path, out: Path) -> int` returning the number of records written.

**Why:** `08` §3 — **0.0154–0.0157 s/case, no hard-case tail, bit-for-bit deterministic**. So: dumb serial loop, append-as-you-go (crash-resume for free), ledger once per file + hash per record.

- [ ] **Step 1: Confirm the solver's entry point**

Run: `uv run python -c "import my_scripts.hecc_stage as h; import inspect; print([n for n in dir(h) if not n.startswith('_')]); print(inspect.signature(h.build))"`
Use the real signature in Step 3. **Do not invent one.**

- [ ] **Step 2: Write the failing test**

```python
# tests/validation/test_campaign_run.py
import json
from pathlib import Path

from my_scripts.hecc_campaign import Status, run

ARCHIVE = Path("data/NASA-HECC-Data-Archive")


def test_run_writes_one_record_per_case_and_drops_none(tmp_path):
    out = tmp_path / "results.jsonl"
    n = run(ARCHIVE, out)
    records = [json.loads(line) for line in out.read_text().splitlines()]
    # 574 MANIFEST ROWS, covering 511 physical points: the 63 duplicated
    # readings each get their own record because their MEASURED station-30
    # reduction differs (08 Sec 1.1). The model side will be identical --
    # which is a free determinism check, see test below.
    assert len(records) == n == 574, "a dropped case is a lie (06 Sec 2a)"


def test_every_record_carries_a_status(tmp_path):
    out = tmp_path / "results.jsonl"
    run(ARCHIVE, out)
    records = [json.loads(line) for line in out.read_text().splitlines()]
    assert all(r["status"] in set(Status) for r in records)


def test_failed_cases_are_present_with_their_error(tmp_path):
    out = tmp_path / "results.jsonl"
    run(ARCHIVE, out)
    records = [json.loads(line) for line in out.read_text().splitlines()]
    failed = [r for r in records if r["status"] != Status.CONVERGED]
    for r in failed:
        assert r["error"], "a non-converged case must say why"
        assert r["model"] is None


def test_keys_are_unique_under_source_file_and_rdg(tmp_path):
    out = tmp_path / "results.jsonl"
    run(ARCHIVE, out)
    records = [json.loads(line) for line in out.read_text().splitlines()]
    keys = [(r["source_file"], r["RDG"]) for r in records]
    assert len(keys) == len(set(keys))
```

- [ ] **Step 3: Run it and watch it fail**

Run: `uv run pytest tests/validation/test_campaign_run.py -v`
Expected: FAIL — `ImportError: cannot import name 'run'`

- [ ] **Step 4: Implement**

Append to `my_scripts/hecc_campaign.py`. **Use the real `build(...)` signature from Step 1.**

```python
import json
from dataclasses import asdict
from pathlib import Path

from my_scripts.hecc_cases import bcs_of, read_map_rows
from my_scripts.hecc_decoder import load_decoder

_DECODER_PATH = Path("data/hecc/archive_decoder.yaml")


def solve_case(row: dict) -> dict:
    bcs = bcs_of(row)
    record = {
        "case_id": f"{row['source_file']}::{row['RDG']}",
        "source_file": row["source_file"],
        "row_index": row["row_index"],
        "RDG": row["RDG"],
        "bcs": asdict(bcs),
        "status": None,
        "model": None,
        "error": None,
    }
    try:
        model = _solve(bcs, row)
    except Exception as exc:  # noqa: BLE001 -- classify(), never swallow
        # Exception, NOT BaseException: every solver failure (Choked,
        # NotConverged, the bare ValueError from diffusion.py:741) is an
        # Exception. BaseException would also swallow KeyboardInterrupt --
        # un-interruptible across 511 cases.
        record["status"] = classify(exc).value
        record["error"] = f"{type(exc).__name__}: {exc}"
    else:
        record["status"] = Status.CONVERGED.value
        record["model"] = model
    return record


def _solve(bcs, row):
    """Solve one case. Replace the body with the real build(...) call from Step 1."""
    raise NotImplementedError("wire to my_scripts.hecc_stage.build per Step 1")


def run(archive: Path, out: Path) -> int:
    rows = read_map_rows(archive, load_decoder(_DECODER_PATH))
    n = 0
    with open(out, "w") as fh:  # append-as-you-go: crash-resume for free
        for row in rows:
            fh.write(json.dumps(solve_case(row)) + "\n")
            fh.flush()
            n += 1
    return n
```

- [ ] **Step 5: Wire `_solve` to the real solver**

Using the signature from Step 1, call the model with `bcs.p0_pa`, `bcs.t0_k`, `bcs.n_rpm`, `bcs.clearance_mean_m` and the row's corrected mass flow. Return a plain dict of the `OperatingPoint`'s fields (`solver.py:71-131`) — impeller PR, ψ, η, both impeller `ThermoState`s and the stationary `FlowState`s, plus the per-model loss dicts **already split internal/parasitic** (`losses.py:309-310`) — **never summed across the two** (rule 6).

- [ ] **Step 6: Run the tests**

Run: `uv run pytest tests/validation/test_campaign_run.py -v`
Expected: 4 passed, in roughly 10 s (511 × ~16 ms).
**If the run takes minutes, STOP** — something re-reads the flowpath CSV per case (`geometry.py:142`). Hoist it; do not accept the cost.

- [ ] **Step 7: Commit**

```bash
git diff --stat turbodesign/   # MUST be empty
git add -f my_scripts/hecc_campaign.py tests/validation/test_campaign_run.py
git commit -m "feat(hecc): the driver — 511 cases, ~10s, none dropped

Dumb serial loop: 0.0155 s/case measured, no hard-case tail, bit-for-bit
deterministic, so no parallelism and no resume machinery. Append-as-you-go
gives crash-resume for free. A non-converged case is a record, not an absence."
```

---

### Task 6: Surface σ and the residual

**Files:**
- Modify: `my_scripts/hecc_campaign.py`
- Test: `tests/validation/test_campaign_state.py`

**Interfaces:**
- Produces: each converged record's `model` dict gains `slip_factor: float` and `te_residual: float`.

**Why:** `06` §2b — σ (`solver.py:392,562`) and the TE iteration residual (`solver.py:577`) are **computed and thrown away**. σ is **not optional**: R12's entire argument is about slip, and P2b's station panel exists to expose it. The residual is the only per-case convergence *quality* signal.

- [ ] **Step 1: Write the failing test**

```python
# tests/validation/test_campaign_state.py
import json
from pathlib import Path

from my_scripts.hecc_campaign import Status, run

ARCHIVE = Path("data/NASA-HECC-Data-Archive")


def test_converged_records_carry_slip_and_residual(tmp_path):
    out = tmp_path / "results.jsonl"
    run(ARCHIVE, out)
    records = [json.loads(line) for line in out.read_text().splitlines()]
    ok = [r for r in records if r["status"] == Status.CONVERGED]
    assert ok, "no case converged — that is itself the finding, investigate"
    for r in ok:
        assert 0.0 < r["model"]["slip_factor"] < 1.0
        assert r["model"]["te_residual"] >= 0.0


def test_losses_keep_internal_and_parasitic_apart(tmp_path):
    out = tmp_path / "results.jsonl"
    run(ARCHIVE, out)
    records = [json.loads(line) for line in out.read_text().splitlines()]
    ok = [r for r in records if r["status"] == Status.CONVERGED][0]
    # CLAUDE.md rule 6: different physics, never one number.
    assert "internal" in ok["model"]["losses"]
    assert "parasitic" in ok["model"]["losses"]
    assert "total" not in ok["model"]["losses"]
```

- [ ] **Step 2: Run it and watch it fail**

Run: `uv run pytest tests/validation/test_campaign_state.py -v`
Expected: FAIL — `KeyError: 'slip_factor'`

- [ ] **Step 3: Recompute σ and the residual in the driver**

Read `solver.py:392` and `solver.py:562` to see how σ is produced, and `solver.py:577` for the residual. **Recompute them in `_solve` from the returned state rather than modifying `turbodesign/`** — upstream stays at zero lines changed. Add both to the `model` dict, and emit `losses` as `{"internal": {...}, "parasitic": {...}}` from `losses.py:309-310`.

- [ ] **Step 4: Run the tests**

Run: `uv run pytest tests/validation/test_campaign_state.py -v`
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git diff --stat turbodesign/   # MUST be empty — recomputed, not patched upstream
git add -f my_scripts/hecc_campaign.py tests/validation/test_campaign_state.py
git commit -m "feat(hecc): surface slip factor and TE residual per case

Both were computed and discarded. Slip is not optional: R12's whole argument is
about it. Losses stay split internal/parasitic and are never summed (rule 6)."
```

---

### Task 7: Full-suite green + the census assertion holds end to end

**Files:**
- Test: `tests/validation/test_hecc_census.py` (extend)

- [ ] **Step 1: Add the end-to-end assertion**

```python
def test_results_file_covers_the_whole_design_space(tmp_path):
    import json

    from my_scripts.hecc_campaign import run

    out = tmp_path / "results.jsonl"
    run(Path("data/NASA-HECC-Data-Archive"), out)
    records = [json.loads(line) for line in out.read_text().splitlines()]
    assert len(records) == 574          # manifest rows
    assert len({r["RDG"] for r in records}) == 511   # physical points
    # Report the convergence rate rather than asserting it: if the model fails
    # on 90% of the space, that is the RESULT, not a test failure (06 Sec 2a).
    n_ok = sum(1 for r in records if r["status"] == "converged")
    print(f"\nconvergence: {n_ok}/{len(records)} = {100 * n_ok / len(records):.1f}%")
```

- [ ] **Step 2: Run the whole suite**

Run: `uv run pytest -q`
Expected: the pre-existing **415 passed, 2 skipped, 6 xfailed** plus the new tests, all passing. **Any pre-existing test that breaks is a regression — stop and fix it, do not adjust it.**

- [ ] **Step 3: Confirm upstream is untouched**

Run: `git diff --stat turbodesign/`
Expected: **empty output.** CLAUDE.md: the separation is the whole design.

- [ ] **Step 4: Format and lint**

Run: `uv run ruff format . && uv run ruff check --fix .`

- [ ] **Step 5: Commit**

```bash
git add -f tests/validation/test_hecc_census.py
git commit -m "test(hecc): end-to-end — the results file covers all 511 cases

The convergence rate is PRINTED, not asserted. If the model fails on most of
the design space, that is the result and the scorecard must show it, not a test
that goes red and gets tuned until it goes green."
```

---

## What P2a deliberately does NOT do

- **No scoring.** No Δ, no k, no `scoreable?`. The driver never compares model to measurement — that is P2b's job, and keeping the seam sharp is what lets a model change re-solve without re-rendering.
- **No slopes.** They are a scorecard concern (`08` §5).
- **No surveys.** They are `NOT COMPARABLE` (`08` §4) — arithmetic mean vs our mass-averaged RMS state, ~10% apart in radius at rh/rt = 0.375. They enter P2b's matrix as a labelled non-comparable, not as data.
- **No vaneless/tduct STAGE.** Blocked on the 90° bend model (P4). Those cases still get a record, with `status = error` and the reason.
- **No pre-registration.** P2a builds the instrument. **Running it against the archive as evidence is P3, and P3 is gated on a prereg.** Building the instrument first — against the current model, before we know what it will say — is the point.
