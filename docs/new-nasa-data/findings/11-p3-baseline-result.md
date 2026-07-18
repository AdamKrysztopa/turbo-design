# 11 — P3 · BASELINE — the result

**Phase:** P3 (the "first shot, as-is"). Run **after** `03-prereg-r13.md` was signed (2026-07-17).
**Governs nothing** — it reports. Every number here is generated (`hecc_stage.py`, `residual_map.py`,
the campaign driver); re-run, never recall. **Nothing was tuned to produce any of it.**

> **One-line result:** the front of the machine is right; the +2.05 % stage over-prediction lives in the
> vaned diffuser; and the impeller clearance-loss+leakage sum is ~2× too weak. The archive **localised**
> the standing residual for the first time — it did not remove it.

---

## 0. The instrument, before any score

The stability-prep run exposed a driver bug: the campaign fed the **corrected** flow `MDOTC` at the
**rig-actual inlet**, fabricating 304 chokes. Fixed to a self-consistent convention (corrected flow +
speed at standard-day inlet). **All 574/574 archive cases now converge**, so P3 scores against the full
map, not a scatter. (Bracket-cap + typed-choke numerics fixes rode along; upstream `turbodesign/`
untouched.) See `03` E-R13e — the earlier "model chokes below measured" reading is **retracted**.

## 1. The anchor — the one k-σ point

The only measurement with a stated uncertainty band (Braunscheidel design-point `TPR70`, ±0.16 % 2σ):

| | value |
|---|---|
| model stage PR (design corrected flow, `hecc_stage.py`) | **4.7805** |
| measured | **4.6847** ± 0.0075 |
| Δ (measured − model) | **−0.0958 = −2.05 %** |
| **k = |Δ|/band** | **12.8 → OUTSIDE the band** |

**The model is falsified at the anchor** — the standing +2.05 % structural residual, now stated as a
formal k-σ result (12.8 σ). This is confirmatory, not new.

## 2. The map diagnostic — model vs measured, all 574 rows

Signed residual `(measured − model)/measured`, speedline medians (`residual_map.py`):

| channel | physics | median residual | reading |
|---|---|---|---|
| **TPR30** | {impeller + vaneless} | **+1.5 %** | front-end within ~1–2 %, every speed/config |
| **TPR70** | full stage (vaned) | **−9 %** (to ~−15 % near design speed) | model over-predicts, worsening with speed |

Front right, stage 9 % high — the whole diagnostic surface says the same thing the anchor does, across
574 points: the error is **not** in the front of the machine.

## 3. E-R13b — the decomposition (COMPUTED, result **O1**)

Two buckets at the two native measured planes, **zero cross-plane propagation** (circularity resolved,
`03` §2):

- **Bucket A {impeller + vaneless}** — `TPR30`: **+1.5 %** (right).
- **Bucket B {vaned diffuser + bend + EGV}** — `TPR70/TPR30`: carries the full **−9 %** over-prediction.

**⇒ O1: the residual localises in the diffuser**, corroborating E-R6's "behaves like a machine with no
vaned diffuser at all." *Computed during the residual-tool build — recorded as a computed result, not a
blind prediction. It reverses the stale E-R9-era (pre-W-bar-fix) hint toward O2/O3.*

## 4. E-R13d — the clearance sweep (blind prediction, result **D3**)

Prediction (locked blind before computing, `03` E-R13d): `d(PR)/d(clearance) < 0`, magnitude is the test.
Result on `TD00_allClearance`, `d(TPR30)/d(clearance)`, controlling for flow and speed:

| | slope |
|---|---|
| measured | **−0.0064 /mil** |
| model | **−0.0033 /mil** |
| **model / measured** | **0.53** (consistent 0.44–0.55 across every speed with signal) |

**Sign confirmed** (both negative — PR falls as clearance opens). **Magnitude: D3 — the model
under-penalises clearance by ~2×.** Per the stated hard limit, this is the internal (Jansen) + leakage
**sum**; with no torque channel it cannot be attributed to either mechanism alone, and is **not tuned**.

## 5. Not run in P3

- **E-R13c** (the vaned-vs-vaneless differential — the prize): **deferred to P4**; needs the 90° bend
  model to make the vaneless stage runnable.
- **E-R13a** (mechanical map extraction): **flagged, not done.** The prereg premise "zero repo code reads
  `map_vaned.csv`" is **contradicted** — 5 `my_scripts` files reference it, so a mechanical replace would
  risk breaking consumers. Needs a compatibility pass before swapping; deliberately not rushed.

## 6. What P3 establishes

1. The model **converges everywhere** on the corrected map (574/574).
2. It is **falsified at the anchor** (−2.05 %, 12.8 σ) — the structural residual stands.
3. The residual is **localised to the vaned diffuser** (O1) — the archive's headline contribution.
4. The impeller **clearance sensitivity is ~half** the measured (D3).

Discipline held throughout: one coefficient set, no retuning; a null (D3's non-separability, E-R13a's
deferral) is reported with the same weight as a hit. **HECC's falsification leg remains SUSPENDED** (G0);
none of the above disturbs that — it localises and characterises, it does not re-open the sign-split claim.
