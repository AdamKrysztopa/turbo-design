# E-R3 — result. Scored against `26-prereg-r3.md`, which was committed BEFORE the code was touched.

**Pre-registration:** `docs/centrifugal/26-prereg-r3.md`, commit `c5bfcb2`.
**Reproduce:** `uv run python my_scripts/{hecc,eckardt,cc3}_stage.py`

---

## 1. The scorecard

| # | pre-registered | measured | verdict |
|---|---|---|---|
| **P1** | HECC combined **+5.0 % … +5.6 %** | **+5.30 %** (PR 4.932766316914807) | ✅ **CONFIRMED** |
| **P2** | ⭐ **H_doctrine SURVIVES** — Eckardt NEGATIVE, HECC & CC3 POSITIVE | **−4.51 % / +5.30 % / +19.24 %** | ✅ **CONFIRMED** |
| **P3** | Eckardt **−4.4 % … −4.5 %** | **−4.51 %** | ❌ **MISSED — and the prereg's arithmetic was WRONG. See §2.** |
| **P4** | CC3 **+18.5 % … +20 %** | **+19.24 %** | ✅ **CONFIRMED** |
| **P5** | the net moves HECC **TOWARD** NASA | **+5.79 % → +5.30 %**, −0.49 pp toward | ✅ **CONFIRMED** |
| **P6** | freeze guard stays green | **120/120 green throughout** | ✅ **CONFIRMED — but see §5, this is bad news** |

**Suite: 343 passed, 4 xfailed.** Five pinned-output guards fired and were re-pinned (§4).

## 2. ❌ P3 MISSED — and the error was in OUR OWN PRE-REGISTRATION, not in the model

P3 predicted Eckardt would land in **[−4.5 %, −4.4 %]**. It landed at **−4.51 %** — outside, by 0.01 pp.

**The model is not at fault. The prediction's arithmetic was.** The prereg had the two component
deltas right (D1: **+0.11 pp**; D2: **−0.05 pp**) and then **added them wrong**:

    correct superposition:  −4.57 + 0.11 − 0.05  =  −4.51 %      ← exactly what was measured
    the band written down:  [−4.50, −4.40]                       ← arithmetically unreachable
                                                                    from the prereg's OWN numbers

**The measured value is precisely the linear superposition of the prereg's own component deltas.** So
the *physics* prediction (linear superposition; D2 nearly inert on Eckardt's 3.4 mm vaneless gap) is
**CONFIRMED**, and the *stated band* was simply mis-computed by the author of the pre-registration.

**This is recorded as a miss, not quietly re-derived into a hit.** A pre-registration that is corrected
after seeing the answer is not a pre-registration. The band was wrong; the band stands as written; the
prediction failed. **It is the second time a document written to enforce discipline in this project has
itself carried the error it was written to prevent** (the first: `21-prereg.md` §11).

## 3. ⭐ THE RESULT: H_doctrine SURVIVES BOTH FIXES

| machine | measurand | before E-R3 | **after E-R3** | sign |
|---|---|---|---|---|
| **Eckardt O** (decisive) | impeller-only | −4.57 % | **−4.51 %** | **NEGATIVE** |
| **HECC** | stage | +5.79 % | **+5.30 %** | **POSITIVE** |
| **CC3** (decisive) | impeller-only | +20.94 % | **+19.24 %** | **POSITIVE** |

**The opposite signs are NOT an artefact of either transcription defect.** Both fixes were applied to
**all three machines simultaneously, with one coefficient set, no per-machine value** — and the
falsification is unchanged. **This is the strongest test H_doctrine has survived**, because it is the
first one that could have killed it outright (P2 was written so that any sign flip would have made
*that* the headline and rewritten the paper).

**All three errors shrank slightly.** The gap narrows and **does not close** — as pre-registered, and
as the structural residual (D1 Monte-Carlo: no point in the published coefficient box fits) requires.

## 4. What moved, and the re-pinned controls

| quantity | before | after |
|---|---|---|
| HECC stage `PR_tt` | 4.955847012745787 | **4.932766316914807** |
| HECC `ψ` | 0.8192631815566565 | **0.8202614768286391** |
| HECC `η_poly` (real-gas) | 0.8681262704965542 | **0.8647596926867122** |
| `Δh_sf` (Jansen skin friction) | 1179.3 J/kg | **913.6 J/kg** |
| `d_h` (hydraulic diameter) | 0.016844 m | **0.021686 m** |
| vaned-diffuser LE incidence | −3.844° | **−3.914°** *(NASA measured: −4.4° — it moved TOWARD the measurement)* |

Five pinned-output guards **fired correctly** and were re-pinned with the experiment cited in place:
`test_camberline_length.py`, `test_candidate_loss_sets.py`, `test_diffuser_vane_count.py`,
`test_ledger_truth.py`, `test_qiu_slip.py`. **They did their job** — the controls caught the change and
forced it to be declared.

**P5 CONFIRMED: this is the FIRST net-improving correction since S5.** But note *why*, and do not
oversell it: **D1 alone makes HECC WORSE (+5.79 % → +6.06 %)**, and D2 more than cancels it. The
"honest sourcing makes it worse" tally is now **SEVEN** (D1 joins it). The net improvement is D2's, and
D2 is not a sourcing fix at all — it is an **internal-consistency** repair that needed no source.

## 5. ⚠️ THE FREEZE GUARD COULD NOT HAVE CAUGHT EITHER DEFECT — AND IT STAYED GREEN THE WHOLE TIME

P6 was written expecting the guard to survive a legitimate change. It did. **But the reason it survived
is the finding.**

`test_frozen_coefficients.py` enforces **ledger == code** across **57 named coefficients**, both
directions, 120 assertions. **Neither defect was a named coefficient.** Both were **structural
literals** — a `2.0 *` inside an expression, and a `/ 2.0` in an ODE. The guard has **no view of
them at all**, so it stayed green through two confirmed transcription defects that between them moved
HECC's PR by **1.0 pp**.

> **A coefficient ledger guards the numbers you thought to name.
> Both of these defects were factors of two hiding in the ALGEBRA, not in the ledger.**

This is the same family as the project's standing lessons ("a term that cannot fire cannot be caught
being wrong"; "a test that cannot fire catches nothing"; "a geometry nothing plots is a geometry nothing
checks") — and it is **new**: *a control that watches only the values it enumerates is blind to the
form of the equations those values sit in.* **The guard is not wrong; its scope is narrower than anyone
writing "the coefficient set is frozen" has been assuming.** Say so in the paper.

## 6. What is NOT claimed

- **The gap is not closed and these fixes were never expected to close it.** +5.30 % on HECC is still
  **33× the instrument band** (±0.16 %).
- **Nothing was tuned.** No coefficient *value* was chosen. A factor of 2 was *removed* in each case —
  one against a held source, one against a convention-invariant derivation.
- **D1 remains conditional on an unheld primary.** Jansen (1967) is NOT HELD. If it carries the 2,
  D1 is reversed and the reversal is reported.
- **The mixing-term lead (`03-phase-b-findings.md` §5) is untouched by this experiment** and remains the
  strongest open candidate for the pressure mechanism. It needs Aungier (2000).
