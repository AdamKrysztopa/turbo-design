# 10 — P3 · BASELINE — the validation plan

**Phase:** P3 (of P0→P1→P2→**P3**→P4→P5→P6, `06-campaign-design.md`).
**Written:** 2026-07-17, after the P3 stability-prep fixes and the gate closures.
**Revised:** same day, after the **flow-convention fix** turned 270/574 into 574/574 (see §1).
**Governs:** how the baseline is scored once `03-prereg-r13.md` is signed. It does **not** authorise a
scored run — the prereg does.

---

## 0. Gate status — the prereg is SIGNABLE

| gate | verdict |
|---|---|
| G0 geometry | 🛑 closed **against us** — HECC falsification leg SUSPENDED (`05`) |
| G1 anchor measured | ✅ |
| G2 uncertainty | ✅ |
| G3/F4 clearance | ✅ closed — "12 mil" = TCEXSET setpoint; code runs the mean; no bias |
| §1 E-R9 scope | ✅ filled from docs 38/39 |
| E-R13b circularity | ✅ **resolved** — reframed as a two-bucket decomposition (below) |

The §4 O1-vs-O2/O3 tension is **resolved**: E-R13b was computed on the corrected map and lands on **O1**
(residual localises in the diffuser — front TPR30 +1.5 %, stage TPR70 −9 %; `residual_map.py`), recorded
as a computed result, not a blind prediction. E-R13c still cannot score in P3 (needs the **P4 bend model**).

## 1. What P3 BASELINE runs — and the instrument fix that made it a real map

**All 574 cases converge (574/574).** The earlier 270/574 was an **instrument bug in our driver**,
not physics: it fed the **corrected** flow `MDOTC` at the **rig-actual plenum inlet**, an inconsistent
mix that overstated the physical flow at reduced inlet pressure and **fabricated 304 chokes**. Fixed by
`hecc_campaign.DEFAULT_CONVENTION = "corrected"` (MDOTC + NCRPM at standard-day inlet, matching
`hecc_stage.py`; a `"physical"` convention is available for cross-check — the two **agree** at the
anchor, stage PR ≈ 4.77). **There is no choke finding.** The vaneless *stage* is still recorded
`NOT RUNNABLE — no bend model` (unblocks in P4); everything else runs.

## 2. What we can validate — the whole map, not one point

The archive is now a **complete validation surface**: 574 rows × ~7 pressure/temperature channels.
Two grades of comparison:

| grade | what | coverage |
|---|---|---|
| **k-σ** (delta vs a *stated* band) | design-anchor `TPR70`, ±0.16 % | **one point** |
| **diagnostic** (sign / magnitude / shape / speed-trend) | `TPR70`, `TPR30`, `TTR70`, `TTR30`, `P03`, `P07` across all 574 rows | **the whole map** |

So "one point" is only the *formal pass/fail*. The diagnostic surface is large — e.g. the vaned
stage-PR residual (measured−model)/measured runs a median ≈ **−5 %** across 147 rows (model
over-predicts PR, the standing direction), with structure vs flow and speed. Efficiency stays
**excluded** (rule 4: ±5–10 % + heat-transfer bias).

## 3. The anchor, scored correctly

Score `TPR70` at the **design corrected flow** (`hecc_stage.py`), where the model converges at
stage PR ≈ **4.77** vs measured **4.685** — the standing **+2.05 %**, structural. Confirmatory, not a
new prediction. Do **not** anchor on the nearest-PR archive row (RDG 8787): under the correct
convention it converges, but selecting by PR-value conflates the band-scored point with a value match.
*(Scorecard action item, §6.)*

## 4. The experiments (prereg §2 → concrete P3 actions)

| exp | runs in P3? | what |
|---|---|---|
| **E-R13a** map extraction | ✅ now | mechanical 147-row replacement, guarded |
| **E-R13b** decomposition — **two buckets** | ✅ now (computable) | Bucket A {impeller+vaneless} vs `TPR30`; Bucket B {diffuser+bend+EGV} vs `TPR70/TPR30`. Both at native planes, no circular propagation. Impeller-alone → O4. `TPR30` has no band → directional |
| **E-R13d** clearance sweep | ✅ now | G3 unblocked; tduct `TD00_allClearance`, tests the internal+leakage **sum** |
| **E-R13c** vaned-vs-vaneless delta | ⛔ needs **P4** bend model | the prize; deferred |

## 5. What P3 delivers now vs what waits

- **Now:** the full **map diagnostic** (model vs measured, all 574 rows, TPR70/TPR30/TTR); the anchor
  **k-σ** point (confirmatory); **E-R13a**; the **two-bucket decomposition** (E-R13b — **computed, result
  O1**: front TPR30 +1.5 %, stage TPR70 −9 %, residual in the diffuser, `residual_map.py`); **E-R13d**.
- **Waits:** **E-R13c** (P4 bend model) — the vaneless stage isn't runnable until then.

## 6. Action items before / around the scored run

1. **Sign `03-prereg-r13.md`** — the §4 O1-vs-O2/O3 tension is resolved (E-R13b computed = O1); nothing
   blocks signing.
2. **Regenerate the scorecard** on the corrected-convention `results.jsonl` (numbers shifted — all 574
   now converge) and **simplify the x-section detail**: inlet BC, exit BC, one `P30` measured/model/diff,
   `b₂` measured-along-x note.
3. **Fix the scorecard anchor** selection to the design corrected flow (§3).
4. **E-R13a**: replace the digitised `map_vaned.csv` with the mechanical 147-row extraction (guarded).
5. Flag the upstream bracket/typing fix for its **own PR** — it edits our `centrifugal/` module, not the
   NASA library; the zero-lines invariant on upstream `turbodesign/` holds (verified).

## 7. Reporting discipline (inherited)

One coefficient set, all machines, **no retuning**. Nulls (O3/O4) carry the weight of a hit. Every
number regenerated (`current_numbers.py`), never recalled. If input upgrades bring HECC inside its
band, that is reported as *the falsification was contingent on assumed inputs* — a retraction of
strength, not a vindication (prereg §4).
