---
name: validate
description: Run the centrifugal validation matrix (5 machines, ~40 operating points, one frozen coefficient set) and regenerate VALIDATION_RESULTS.md. Use when the user asks to validate, check against test data, run the matrix, or verify a physics change didn't regress a case.
disable-model-invocation: true
---

# Validate

Runs the validation matrix in `docs/centrifugal/03-validation-matrix.md` and regenerates
`docs/centrifugal/VALIDATION_RESULTS.md`.

## The rule this enforces

> **One coefficient set. All machines. No per-machine retuning.**

A meanline code with ~10 loss correlations plus a slip model has enough free parameters to hit
*any single design point* by tuning. Passing one point proves the code can be **tuned**.
Passing the matrix proves it models the **physics**. Those are different claims.

## Usage

```
/validate              # full matrix
/validate cc3          # one machine
/validate --tier 1     # design points only
```

## Procedure

1. **Freeze the coefficients.** Read the active slip model and loss set. Record them. They must
   be identical for every case in the run — no per-machine branch, no per-speed branch.
   If you find one, **stop and report it**. That is an automatic FAIL, not a caveat.

2. **Run the tiers** (see `03-validation-matrix.md` for the full grid):
   - **Tier 1** — design point: CC3 vaneless/vaned, HECC vaneless/vaned, Eckardt O, Eckardt A, SRV2
   - **Tier 2** — speedline: ≥6 points surge→choke at 100% N (CC3 ×2, HECC)
   - **Tier 3** — full map: multiple speeds (HECC 70–105% Nc, CC3, SRV2)
   - **Tier 4** — station-level: spanwise exit surveys (CC3 rake, HECC impeller-exit + inlet)

3. **Acceptance**: PR ±0.15 · η_poly ±2 pts · ψ ±0.03 · choke ±3% · surge ±8% ·
   exit swirl ±3°.

4. **Write `VALIDATION_RESULTS.md`**: one row per matrix cell — predicted, measured, error,
   pass/fail — and **stamp the coefficient set into every row** so a silent retune is visible
   on inspection.

## Sanity checks — run these before believing any pass

These catch a model that hits the number by a wrong route:

- **Is η > 1, or < 50%?** Both are nonsense. Investigate rather than record.
- **Are PR, η, and ψ all right simultaneously?** They are not independent. High ψ with low PR
  means work is being destroyed — that demands an explanation, not a checkmark.
- **Does η peak near design speed?** Monotonically falling η across a speed range is an
  artifact. (The pre-fix code went 60.3% → 54.5% from 70% to 105% N.)
- **Is the model responsive?** PR must move when backsweep, back-pressure, and loss
  coefficients move. **Insensitivity is a bug signature, not a tuning problem** — it once
  showed up as PR changing by 0.001 across 3° of backsweep, and by 0.000 across ±20% of
  diffuser loss.
- **Measured, not design-intent?** HECC's measured exit swirl is 34.3° against a 14° design
  intent. A model "predicting" 14° is matching the intent, not the machine.

## Reporting failures

**Report them. Do not tune them away.**

HECC is expected to be the hardest case and may not pass: its work factor (0.81) is outside
the range the published slip/loss correlations were fitted to, and its own design CFD missed
measured efficiency by 2.7 points. **A CC3-pass / HECC-miss is a physics-regime finding worth
writing up**, not a defect to be coefficient-fitted into submission.

For a deeper audit of whether a pass is genuine, dispatch the `validation-auditor` subagent.
