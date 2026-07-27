---
name: validate
description: Run the centrifugal validation drivers on one frozen coefficient set and regenerate the numbers of record. Use when the user asks to validate, run the matrix, check against test data, refresh CURRENT-NUMBERS, or verify a physics change did not regress a machine.
disable-model-invocation: true
argument-hint: "[hecc|cc3|eckardt|all]"
---

# Validate

Runs the validation drivers and regenerates `docs/paper/CURRENT-NUMBERS.md`, which is the generated
source of truth for every number in the paper and is guarded by a test.

**Argument** selects the machine; default `all`.

## The rule this enforces

> **One coefficient set. All machines. No per-machine retuning.**

A meanline code with ~10 loss correlations plus a slip model has enough free parameters to hit *any
single design point* by tuning. Passing one point proves the code can be **tuned**. Passing across
machines proves it models the **physics**. Those are different claims, and only the second is worth
reporting.

## Where the live truth lives

Read these rather than restating their contents here — they move, and a copy in this skill would go
stale silently.

| What | Document |
|---|---|
| The matrix and why it *is* the design space | `docs/centrifugal/19-validation-matrix.md` |
| The live facts (supersedes claims made in 19) | `docs/centrifugal/21-prereg.md` |
| What "close enough" means — the four tolerance tiers | `docs/centrifugal/04-acceptance-criteria.md` |
| Current state, headline result | `docs/centrifugal/STATUS.md` |
| The generated numbers of record | `docs/paper/CURRENT-NUMBERS.md` |

`03-validation-matrix.md` is **superseded** — `19` labels it "aspirational, 5 machines, never run".
Do not validate against it.

## Procedure

1. **Freeze the coefficients.** The active set is `coefficients.FROZEN`; candidates live separately
   in `coefficients.CANDIDATES`. They must be identical for every case in the run — no per-machine
   branch, no per-speed branch. If you find one, **stop and report it.** That is an automatic FAIL,
   not a caveat.

2. **Run the drivers** for the requested machine:

   ```bash
   uv run python my_scripts/nasa-hecc.py      # HECC   -> my_scripts/outputs/nasa-hecc/*.json
   uv run python my_scripts/cc3_stage.py      # CC3    (--help for options)
   uv run python my_scripts/eckardt_stage.py  # Eckardt (--help for options)
   ```

3. **Run the tests.** `uv run pytest -q` — the xfails are documented defects and `strict=True`, so
   an unexpected pass is as much a signal as a failure.

4. **Regenerate the numbers of record.**

   ```bash
   uv run python my_scripts/current_numbers.py     # -> docs/paper/CURRENT-NUMBERS.md
   ```

   If the map moved, log the snapshot too:

   ```bash
   uv run python my_scripts/map_tracker.py --append --note "<what changed>"
   ```

5. **Report from the generated file, never from memory.** Quote `CURRENT-NUMBERS.md`. A hand-typed
   number has gone stale in this project ten times, including inside the paragraph written to warn
   about hand-typed numbers.

## Sanity checks — run these before believing any pass

These catch a model that hits the number by a wrong route.

- **Is η > 1, or implausibly low?** Both are nonsense. Investigate rather than record.
- **Are PR, η, and ψ all right simultaneously?** They are not independent. High ψ with low PR means
  work is being destroyed — that demands an explanation, not a checkmark.
- **Does η peak near design speed?** Monotonically falling η across a speed range is an artifact of
  lumped losses, not a machine characteristic.
- **Is the model responsive?** PR must move when backsweep, back-pressure, and loss coefficients
  move. **Insensitivity is a bug signature, not a tuning problem** — it has shown up here as PR
  changing in the third decimal across several degrees of backsweep.
- **Measured, not design-intent?** Where a machine's measured value differs from its design intent,
  a model that "predicts" the intent is matching the drawing, not the machine. Check which one you
  are scoring against.
- **Settled points only.** A throttle point is real at the *end* of its dwell; pressure
  instrumentation lags. Scoring a steady-state model against a transient reading is meaningless in
  both directions. See CLAUDE.md rule 7b — `UFLAG` tracks campaign, not settling.

## Reporting failures

**Report them. Do not tune them away.**

The current result is a multi-machine falsification on one frozen coefficient set, and the signed
errors do not share a sign — that is the finding, not a defect awaiting a coefficient. A machine that
misses while others pass is a physics-regime result worth writing up. If a change makes a case pass,
check what it did to the others before calling it an improvement.

If a coefficient is changed from its published value it goes in `data/coefficients.md` with a
justification and the cases it was validated against. `docs/DO-NOT-FIT.md` lists what must never be
fitted at all.

For a deeper audit of whether a pass is genuine, dispatch the `validation-auditor` subagent.
