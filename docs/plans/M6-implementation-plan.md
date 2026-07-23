# M6 Correlation Survey — Implementation Plan (Increment 1: survey gate + search harness)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development
> (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use
> checkbox (`- [ ]`) syntax for tracking.

**Goal:** Stand up the M6 correlation-survey gate (the literature library + a signed blind
pre-registration) and a general per-machine search harness (sensitivity → greedy → assemble),
proven end-to-end on the **vaned-diffuser shelf** (incumbent D0 vs D-GAL Galvas) against the two
machines that carry that element — MIT component (Cp band) and HECC vaned stage (TPR70).

**Architecture:** A machine-adapter protocol isolates *how a machine scores a candidate* (component
Cp for MIT, stage TPR70 for HECC) from the *search logic* (sensitivity ranking + greedy per-element
sweep). Element candidate "shelves" are a registry of already-built candidate objects; this
increment registers only the vaned-diffuser shelf (reusing `VanedDiffuserGalvas` and the M5 drivers
`mit_deniz_bakeoff` / `mit_deniz_transfer`). The harness reports **every** candidate's marginal
effect, never only the winner.

**Tech Stack:** Python 3.9+, `uv`, pytest. Reuses `turbodesign/centrifugal/diffusion_candidates.py`
and the M5 drivers. No new `turbodesign/` code in this increment (search lives in `my_scripts/`).

## Global Constraints

- Category-2 selection only: choose between published objects; **never tune a coefficient** (`docs/DO-NOT-FIT.md`).
- `turbodesign/` byte-identical: `git diff --stat turbodesign/` must be **empty** for this increment (no new candidate objects needed — the vaned shelf already exists).
- Report ALL candidates (the count tried is part of the result); select on the COMPONENT measurement where one exists.
- CC3 is diagnostic-only (no measured band) — not in this increment's scored set.
- Honesty contract: a non-converged solve shows the actual solver exception, never a blank.
- Never type a number in the paper; `my_scripts/outputs/*.json` is generated (untracked).
- `ruff` scoped to `my_scripts tests` only (never `ruff format .`). `my_scripts/` and `tests/validation/` are git-excluded → `git add -f` to track.
- Ignore the `[physics guard]` hook warning about `otac.py` LossType.Enthalpy — it is upstream, not this change (CLAUDE.md).

---

### Task 1: The correlation library survey (Phase 0 gate)

Documentation deliverable: the per-element shelf of published correlations, each marked
implementable-held / blocked-with-reason, with equation source + validity range. Guarded by a
structural test so no shelf entry can omit its provenance.

**Files:**
- Create: `data/experiments/CORRELATION-LIBRARY.md`
- Test: `tests/validation/test_correlation_library.py`

**Interfaces:**
- Produces: a Markdown table per element; each row has columns `element | candidate | status | source | validity_range | test`. `status` ∈ {`held`, `blocked`}. A `blocked` row states the reason and the paper needed.

- [ ] **Step 1: Write the failing structural test**

```python
# tests/validation/test_correlation_library.py
from pathlib import Path
import re

LIB = Path(__file__).resolve().parents[2] / "data" / "experiments" / "CORRELATION-LIBRARY.md"

def test_every_shelf_row_has_status_source_and_range():
    text = LIB.read_text(encoding="utf-8")
    # table rows look like: | element | candidate | status | source | range | test |
    rows = [ln for ln in text.splitlines() if ln.count("|") >= 6 and "candidate" not in ln
             and not set(ln.strip()) <= set("|-: ")]
    assert rows, "no shelf rows found"
    for ln in rows:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        status = cells[2].lower()
        assert status in ("held", "blocked"), f"bad status in row: {ln!r}"
        if status == "blocked":
            assert cells[3], f"blocked row must name the source/paper needed: {ln!r}"
        else:  # held rows must carry a source AND a validity range
            assert cells[3] and cells[4], f"held row missing source or range: {ln!r}"
```

- [ ] **Step 2: Run it to verify it fails**

Run: `uv run pytest tests/validation/test_correlation_library.py -q`
Expected: FAIL — file does not exist yet (FileNotFoundError).

- [ ] **Step 3: Write `CORRELATION-LIBRARY.md`**

Follow `model-bakeoff` §1: open each source, transcribe equation + coefficients + validity range +
a reproducing test, mark `held`/`blocked`. Start from the shelves in `M6-correlation-survey.md` §2.
One Markdown table per element (`slip`, `impeller incidence`, `blade loading`, `skin friction`,
`tip clearance`, `disk friction`, `recirculation`, `vaneless diffuser`, `vaned recovery`,
`vaned/throat choke`), each row: `| element | candidate | held|blocked | source | validity_range | test |`.
The vaned-recovery shelf MUST list at least: `annulus (D0)` (held; incumbent; test = the frozen
oracle) and `Galvas Cp** (D-GAL)` (held; NASA TN D-7487; range M_th 0.2–0.8, B 0.02–0.12, AR
1.2–5.0; test = `tests/unit/test_galvas_tables.py`). Aungier/Runstadler–Dean rows: `blocked` with the
paper needed (Aungier 1990; Runstadler & Dolan 1973), exactly as M5 found.

- [ ] **Step 4: Run the test to verify it passes**

Run: `uv run pytest tests/validation/test_correlation_library.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add data/experiments/CORRELATION-LIBRARY.md
git add -f tests/validation/test_correlation_library.py
git commit -m "survey(m6): the correlation library -- per-element shelves, held/blocked-with-reason"
```

---

### Task 2: The signed blind pre-registration

Mirror `docs/plans/prereg/M5-mit_deniz.md`: commit, blind, what each machine's search *would mean*,
the leave-one-out spine, before any search runs. No code; a documentation gate.

**Files:**
- Create: `docs/plans/prereg/M6-correlation-survey.md`

**Interfaces:**
- Produces: a prereg with a `STATUS` box (BLIND, locked at commit, awaiting PI signature), the metric
  per machine (component Cp for MIT; stage TPR70 for HECC; CC3 diagnostic-only), and the cross-machine
  clustering as the declared result — the per-machine best fit is declared a diagnostic in advance.

- [ ] **Step 1: Write the prereg**

Copy the structure of `docs/plans/_executed/03-prereg-r13.md` and `docs/plans/prereg/M5-mit_deniz.md`.
State: (a) the search is per-machine and IS fitting-through-selection, declared now; (b) the metric
per machine and its band; (c) the blind prediction — what a *shared* winner across machines would
mean vs a per-machine-unique winner (the null); (d) leave-one-out (a winner on machine A is tested on
machine B of the same class). Mark it `STATUS: BLIND — locked at this commit, awaiting PI signature`.

- [ ] **Step 2: Commit**

```bash
git add docs/plans/prereg/M6-correlation-survey.md
git commit -m "prereg(m6): blind pre-registration of the correlation survey (awaiting signature)"
```

---

### Task 3: The element-shelf registry

A registry mapping each element to its candidate list. This increment registers ONLY the
vaned-diffuser shelf. A candidate is a lightweight spec (id, label, source) — the *scoring* is the
adapter's job (Task 4), so the registry has no solver dependency.

**Files:**
- Create: `my_scripts/correlation_search.py`
- Test: `tests/validation/test_correlation_search.py`

**Interfaces:**
- Produces: `Candidate = namedtuple("Candidate", "id label source")`; `SHELVES: dict[str, list[Candidate]]`; `VANED_RECOVERY = "vaned_recovery"`. The vaned-recovery shelf is `[Candidate("D0","annulus incumbent","frozen"), Candidate("D_GAL","Galvas Cp**","NASA TN D-7487")]`, with `D0` first (the control).

- [ ] **Step 1: Write the failing test**

```python
# tests/validation/test_correlation_search.py
import sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "my_scripts"))
import correlation_search as cs

def test_vaned_recovery_shelf_lists_incumbent_first():
    shelf = cs.SHELVES[cs.VANED_RECOVERY]
    assert [c.id for c in shelf] == ["D0", "D_GAL"]
    assert shelf[0].id == "D0", "the incumbent/control must be first on every shelf"
    assert all(c.source for c in shelf), "every candidate names its source"
```

- [ ] **Step 2: Run it to verify it fails**

Run: `uv run pytest tests/validation/test_correlation_search.py -q`
Expected: FAIL — `correlation_search` has no `SHELVES`.

- [ ] **Step 3: Write the registry**

```python
# my_scripts/correlation_search.py  (top of file)
"""M6 per-machine correlation SEARCH harness (A-spine ordered by C). READ-ONLY / EXPLORATORY.
Reports EVERY candidate's marginal effect, never only the winner. turbodesign/ untouched.
"""
from __future__ import annotations
from collections import namedtuple

Candidate = namedtuple("Candidate", "id label source")
VANED_RECOVERY = "vaned_recovery"

# This increment registers ONLY the vaned-diffuser shelf (the element M5 proved machinery for).
# Later increments add slip/impeller/clearance/... shelves as their candidate objects are built.
SHELVES: dict[str, list[Candidate]] = {
    VANED_RECOVERY: [
        Candidate("D0", "annulus incumbent", "frozen VanedDiffuser"),
        Candidate("D_GAL", "Galvas Cp**", "NASA TN D-7487"),
    ],
}
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `uv run pytest tests/validation/test_correlation_search.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add -f my_scripts/correlation_search.py tests/validation/test_correlation_search.py
git commit -m "harness(m6): element-shelf registry (vaned-recovery shelf: D0, D-GAL)"
```

---

### Task 4: Machine adapters — score a candidate on a machine

An adapter answers one question: *for element E and candidate C, what is this machine's residual?*
Two adapters, each reusing an existing M5 driver so no physics is re-implemented.

**Files:**
- Modify: `my_scripts/correlation_search.py`
- Test: `tests/validation/test_correlation_search.py`

**Interfaces:**
- Consumes: `mit_deniz_bakeoff.bakeoff(diffuser)` (MIT), `mit_deniz_transfer.collect()` (HECC).
- Produces: `Score = namedtuple("Score", "mean_abs within_band n_scored")`;
  `mit_score(candidate_id) -> Score` (straight-channel Cp residual, from `mit_deniz_bakeoff`);
  `hecc_score(candidate_id) -> Score` (stage TPR70 |err|, from `mit_deniz_transfer`).
  For `candidate_id` not scoreable on a machine, `n_scored == 0`.

- [ ] **Step 1: Write the failing test**

```python
def test_mit_and_hecc_adapters_score_both_candidates():
    for cid in ("D0", "D_GAL"):
        s_mit = cs.mit_score(cid)
        s_hecc = cs.hecc_score(cid)
        assert s_mit.n_scored > 0 and s_hecc.n_scored > 0
        assert s_mit.mean_abs >= 0.0 and s_hecc.mean_abs >= 0.0
    # sanity vs M5: on MIT, D-GAL's Cp residual is smaller than D0's (Galvas recovers more)
    assert cs.mit_score("D_GAL").mean_abs < cs.mit_score("D0").mean_abs
    # ... but on the HECC stage, D-GAL is WORSE (the double null)
    assert cs.hecc_score("D_GAL").mean_abs > cs.hecc_score("D0").mean_abs
```

- [ ] **Step 2: Run it to verify it fails**

Run: `uv run pytest tests/validation/test_correlation_search.py::test_mit_and_hecc_adapters_score_both_candidates -q`
Expected: FAIL — `mit_score` not defined.

- [ ] **Step 3: Implement the adapters**

```python
# my_scripts/correlation_search.py  (append)
import sys, warnings
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
if str(REPO / "my_scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "my_scripts"))

Score = namedtuple("Score", "mean_abs within_band n_scored")

def mit_score(candidate_id: str) -> Score:
    """Component Cp residual on the MIT straight-channel, from the M5 bake-off (mean |meas-model|)."""
    import mit_deniz_bakeoff as bo
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s = bo.bakeoff("straight_channel")["summaries"][candidate_id]
    return Score(mean_abs=abs(s["mean_signed_residual"]) if s["mean_signed_residual"] is not None
                 else float("nan"), within_band=s["n_within_band"], n_scored=s["n_scored"])

def hecc_score(candidate_id: str) -> Score:
    """Stage TPR70 |error| on the HECC vaned map, from the M5 transfer driver."""
    import mit_deniz_transfer as tr
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        t = tr.collect()
    key = {"D0": "d0", "D_GAL": "dgal"}[candidate_id]
    return Score(mean_abs=t[f"{key}_mean_abs_err_tpr70"], within_band=0,
                 n_scored=t["n_scored_both"])
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `uv run pytest tests/validation/test_correlation_search.py::test_mit_and_hecc_adapters_score_both_candidates -q`
Expected: PASS (heavy — HECC transfer re-solves; ~10 s).

- [ ] **Step 5: Commit**

```bash
git add -f my_scripts/correlation_search.py tests/validation/test_correlation_search.py
git commit -m "harness(m6): MIT + HECC machine adapters reuse the M5 drivers to score a candidate"
```

---

### Task 5: Greedy sweep — report every candidate's marginal effect, pick the winner

For one machine + one element, sweep the shelf, record each candidate's Score and its marginal vs the
incumbent (D0), and pick the best. This is the A-spine step; the sensitivity ranking (C) is trivial
here (one element) and generalises in a later increment.

**Files:**
- Modify: `my_scripts/correlation_search.py`
- Test: `tests/validation/test_correlation_search.py`

**Interfaces:**
- Consumes: `SHELVES`, `mit_score`, `hecc_score`.
- Produces: `sweep(scorer, element) -> dict` with keys `element`, `incumbent` (id), `rows` (one per
  candidate: `id`, `label`, `mean_abs`, `within_band`, `n_scored`, `marginal` = incumbent.mean_abs −
  this.mean_abs, positive = improvement), `winner` (id of lowest mean_abs among scoreable), and
  `n_candidates_tried`. `scorer` is `mit_score` or `hecc_score`.

- [ ] **Step 1: Write the failing test**

```python
def test_sweep_reports_all_candidates_and_picks_mit_winner():
    res = cs.sweep(cs.mit_score, cs.VANED_RECOVERY)
    assert res["n_candidates_tried"] == 2
    assert {r["id"] for r in res["rows"]} == {"D0", "D_GAL"}      # ALL reported, not just winner
    assert res["incumbent"] == "D0"
    assert res["winner"] == "D_GAL"                               # Galvas wins on the MIT component
    dgal = next(r for r in res["rows"] if r["id"] == "D_GAL")
    assert dgal["marginal"] > 0                                   # it improves on the incumbent

def test_sweep_on_hecc_keeps_incumbent():
    res = cs.sweep(cs.hecc_score, cs.VANED_RECOVERY)
    assert res["winner"] == "D0"     # on the HECC stage the incumbent wins -- D-GAL fails to transfer
```

- [ ] **Step 2: Run it to verify it fails**

Run: `uv run pytest tests/validation/test_correlation_search.py::test_sweep_reports_all_candidates_and_picks_mit_winner -q`
Expected: FAIL — `sweep` not defined.

- [ ] **Step 3: Implement the sweep**

```python
# my_scripts/correlation_search.py  (append)
def sweep(scorer, element: str) -> dict:
    shelf = SHELVES[element]
    incumbent = shelf[0].id
    scored = {c.id: scorer(c.id) for c in shelf}
    inc = scored[incumbent].mean_abs
    rows = []
    for c in shelf:
        s = scored[c.id]
        rows.append({
            "id": c.id, "label": c.label, "mean_abs": s.mean_abs,
            "within_band": s.within_band, "n_scored": s.n_scored,
            "marginal": (inc - s.mean_abs) if s.n_scored else None,  # + = improvement over incumbent
        })
    scoreable = [r for r in rows if r["n_scored"]]
    winner = min(scoreable, key=lambda r: r["mean_abs"])["id"] if scoreable else incumbent
    return {"element": element, "incumbent": incumbent, "rows": rows,
            "winner": winner, "n_candidates_tried": len(shelf)}
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/validation/test_correlation_search.py -q`
Expected: PASS (all).

- [ ] **Step 5: Commit**

```bash
git add -f my_scripts/correlation_search.py tests/validation/test_correlation_search.py
git commit -m "harness(m6): greedy sweep -- report every candidate's marginal, pick the winner"
```

---

### Task 6: The driver CLI + JSON output, and verify the increment

Wire a CLI that runs the sweep for both machines on the vaned-recovery shelf, prints the full
marginal table, and writes JSON — the first M6 result. Then the full-suite + frozen-tree gate.

**Files:**
- Modify: `my_scripts/correlation_search.py`
- Test: `tests/validation/test_correlation_search.py`

**Interfaces:**
- Consumes: `sweep`, `mit_score`, `hecc_score`.
- Produces: `main(argv)` writing `my_scripts/outputs/correlation_search_vaned.json` with `{"mit": <sweep>, "hecc": <sweep>}`; exit 0.

- [ ] **Step 1: Write the failing test**

```python
def test_main_writes_json_with_both_machines(tmp_path):
    out = tmp_path / "vaned.json"
    rc = cs.main(["--out", str(out)])
    assert rc == 0
    import json
    d = json.loads(out.read_text())
    assert d["mit"]["winner"] == "D_GAL" and d["hecc"]["winner"] == "D0"
```

- [ ] **Step 2: Run it to verify it fails**

Run: `uv run pytest tests/validation/test_correlation_search.py::test_main_writes_json_with_both_machines -q`
Expected: FAIL — `main` not defined.

- [ ] **Step 3: Implement the CLI**

```python
# my_scripts/correlation_search.py  (append)
import argparse, json

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="M6 vaned-recovery correlation search (MIT + HECC)")
    ap.add_argument("--out", type=Path, default=REPO / "my_scripts" / "outputs" / "correlation_search_vaned.json")
    args = ap.parse_args(argv)
    result = {"mit": sweep(mit_score, VANED_RECOVERY), "hecc": sweep(hecc_score, VANED_RECOVERY)}
    for m, r in result.items():
        print(f"\n== {m} ==  incumbent={r['incumbent']}  winner={r['winner']}  "
              f"tried={r['n_candidates_tried']}")
        for row in r["rows"]:
            mg = f"{row['marginal']:+.3f}" if row["marginal"] is not None else "  n/a"
            print(f"   {row['id']:6} mean|err|={row['mean_abs']:.3f}  marginal={mg}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=1))
    print(f"\nwrote {args.out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run the test + the driver**

Run: `uv run pytest tests/validation/test_correlation_search.py::test_main_writes_json_with_both_machines -q`
Expected: PASS.
Run: `uv run python my_scripts/correlation_search.py`
Expected: prints MIT (winner D_GAL) and HECC (winner D0) marginal tables; writes the JSON.

- [ ] **Step 5: Gate — full suite, ruff, frozen tree**

```bash
uv run ruff format my_scripts tests && uv run ruff check my_scripts tests
git diff --stat turbodesign/    # MUST be empty
uv run pytest -q                # green
```
Expected: ruff clean; `turbodesign/` empty; suite green.

- [ ] **Step 6: Commit**

```bash
git add -f my_scripts/correlation_search.py tests/validation/test_correlation_search.py
git commit -m "harness(m6): search CLI+JSON -- first result (MIT->D-GAL, HECC->D0, all reported)"
```

---

## What this increment deliberately leaves to later plans

- **Other element shelves** (slip, impeller incidence/loading/friction/clearance, disk friction,
  recirculation, vaneless) — each needs its own candidate object(s) in a `*_candidates.py` with a
  source-reproducing test (`add-loss-model`), then registration in `SHELVES`. One plan per element
  family.
- **Sensitivity ranking (C) across many elements** — trivial with one element here; generalises once
  ≥2 shelves exist.
- **Eckardt O / CC3 / HECC-vaneless adapters** — added when their sensitive element shelves exist
  (Eckardt/CC3/vaneless have no vaned diffuser, so the vaned-recovery shelf does not apply to them).
- **Cross-machine clustering + "understand why" + the C6 companion** — Phase 2/3, their own plan,
  after ≥2 machines have a full per-machine winning set.

## Self-review

- **Spec coverage:** Phase 0 survey (Task 1) ✓; blind prereg (Task 2) ✓; A-spine greedy sweep +
  report-all (Tasks 3–5) ✓; component-metric-where-it-exists + leave-one-out sign (Task 4/5 tests) ✓;
  `turbodesign/` frozen (Task 6 gate) ✓. Cross-machine/C6 explicitly deferred (scope note) ✓.
- **Placeholders:** none — every code step shows the code; every test shows assertions.
- **Type consistency:** `Candidate(id,label,source)`, `Score(mean_abs,within_band,n_scored)`,
  `sweep(scorer,element)->dict`, `mit_score`/`hecc_score` used consistently across Tasks 3–6.
