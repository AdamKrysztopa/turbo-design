# 13 — P4 · THE 90° BEND & E-R13c — the result

**Phase:** P4 (build the 90° bend → make the vaneless stage runnable → score the vaned-vs-vaneless
differential). Runs after `03-prereg-r13.md` (signed) and `11-p3-baseline-result.md`.
**Governs nothing** — it reports. Every number is generated (`my_scripts/hecc_er13c.py`,
`hecc_stage.py`, the campaign driver); **re-run, never recall.** Nothing was tuned.

> **One-line result:** the model gets the vaned-vs-vaneless stage-PR **delta wrong in the
> diffuser-shaped direction** (over-predicts it ~1.4×) while getting the vaneless **impeller-only**
> PR right (5.11 vs ~5.1). That is the diagnosable signature of a **right impeller, wrong diffuser**
> — independently corroborating P3's O1. The bend did **not** rescue the model, exactly as
> pre-registered.

---

## 0. What P4 built (and how it was validated BEFORE it scored anything)

`turbodesign/centrifugal/diffusion.py :: RadialToAxialBend` — the stationary 90° radial-to-axial
turn between the diffuser exit and the EGV inlet. It does two things, both load-bearing:

1. **Turns and re-areas the flow** (continuity resets the meridional velocity) — a total↔static
   *conversion*, not a loss. The vaned and vaneless builds arrive at the bend at different
   velocities, and the bend converts them differently; that is what the delta keys off.
2. **Dissipates by wall friction** (angular-momentum decay + P₀ loss) — the SAME curved-friction-duct
   physics as `VanelessSpace`, integrated along the meridional arc so the passage may turn to axial.

**Loss source.** No held paper publishes a dedicated 90° bend loss law (the real one is the **un-held
Aungier 1993, ASME 93-GT-101**). Modelled as an annular friction duct per **Agromayor et al. 2019
(IJTPP 4-31, Eq. 21;** τ = C_f·ρV²/2, D_h = b), **C_f = 0.005 — the same value already frozen for the
vaneless space**, not a new fitted knob. The **curvature/secondary-flow loss is deliberately OMITTED**
(unsourced), so the bend is a friction-only **lower bound** on the true loss, marked `# UNVERIFIED`.

**Validated in isolation first (8 tests, `tests/unit/test_bend.py`, `tests/oracle/test_bend_oracle.py`):**
T₀ conserved exactly; C_f=0 free-vortex analytic limit; friction strictly degrades; internal-loss
classification; total→static conversion; and an **independent oracle** (analytic frictionless exit +
a from-scratch midpoint integration of the friction ODE). *New code written to make a downstream test
pass is not evidence — this is why the bend was proven on its own worked physics before it scored.*

## 1. The vaneless stage is now runnable — 574/574 converge

Both HECC builds physically share the impeller, the 90° bend and the EGV (Harrison 2024
NASA-TM-20240003692 §4.2: "station nomenclature is **consistent** between the vaned and vaneless
diffuser stages"; bend statics 61/62, EGV statics 63/64). **Only the diffuser is swapped.** So the
bend + EGV are modelled the SAME way in both builds (one C_f), and the vaneless chain is
`VanelessSpace → VanelessSpace → RadialToAxialBend → EGV → station 7`. Under the corrected-flow
convention, **all 574/574 archive cases converge** (vaned 147, vaneless-BMI 50, tduct 377).

## 2. E-R13c — the differential (`my_scripts/hecc_er13c.py`)

Same impeller, two diffusers. Measured stage exits (station 7): vaned **4.6847** (Braunscheidel,
±0.16 % 2σ), vaneless **4.55** (Harrison §5.2; ±0.55 %, GT2023-103128).

| | model | measured | error | band |
|---|---|---|---|---|
| **vaned PR** | **4.7758** | 4.6847 | **+1.94 %** | ±0.16 % |
| **vaneless PR** | **4.5868** | 4.55 | **+0.81 %** | ±0.55 % |
| **vaneless impeller-only PR** (r₃, r₃/r₂=1.072) | **5.114** | ~5.1 | +0.28 % | plot-read |
| **DELTA (vaned − vaneless)** | **+0.1891** | +0.1347 | **×1.40** | — |

**Reading (diagnosable, per doc 37 / prereg):**

- **The impeller is right.** Vaneless impeller-only PR 5.11 vs measured ~5.1 — and this is
  **independent of the bend** (it is read at r₃, upstream of the turn).
- **Both stages are over-predicted**, and the **vaned more** (+1.94 % vs +0.81 %). The model is more
  accurate *without* a vaned diffuser — E-R6's "behaves like a machine with no vaned diffuser."
- **So the delta is over-predicted** (×1.40): the model's **vaned diffuser over-recovers** relative to
  the vaneless passage. Right impeller + wrong diffuser + delta missed **in the diffuser-shaped
  direction** = **O1 (residual localised in the diffuser)**, independently corroborating P3. A
  wrong-impeller model would have missed *both* levels; it did not.

## 3. The honest caveat — bend-length sensitivity

The delta **magnitude** is sensitive to the one geometry input estimated from the flowpath (the bend
meridional arc length):

| bend_len [m] | vaneless PR | delta | delta/measured |
|---|---|---|---|
| 0.027 | 4.6351 | +0.1417 | 1.05 |
| 0.037 | 4.6168 | +0.1601 | 1.19 |
| **0.054** (flowpath-central, used) | **4.5868** | **+0.1891** | **1.40** |
| 0.081 | 4.5420 | +0.2348 | 1.74 |

The **direction is robust** (model over-predicts the delta, impeller right) across the whole plausible
range; the **magnitude (×1.0–1.7) is not**. This is reported as a **sign + direction** result, **not a
tight k-σ**. The flowpath-central length is used — a shorter (delta-closing) length is **not** chosen;
that would be tuning.

## 4. The vaned anchor, re-reported honestly

Adding the bend to the vaned build (the physically-faithful choice — both builds have one) shifts the
committed anchor from **4.7805 (+2.05 %)** to **4.7758 (+1.94 %)**. The bend loss on the vaned build is
**tiny** (~0.1 pp of PR) because the vaned diffuser already slowed the flow, so the V³ friction is
small. **This is added missing physics, NOT un-falsification:** the coefficient is sourced-and-fixed,
the anchor is still ~12 σ outside its ±0.16 % band, and the residual **stands**. Reported per the
prereg's standing rule that a model made to look better by a change whose sign we could predict has
not been vindicated.

## 5. What P4 establishes

1. The 90° bend model exists, is **sourced** (Agromayor friction; Aungier-1993 curvature honestly
   omitted), and was **validated in isolation** before scoring.
2. The **vaneless stage is runnable** — 574/574 converge; the archive is a complete map for both builds.
3. **E-R13c: the model over-predicts the vaned-vaneless delta (~1.4×) in the diffuser-shaped
   direction, with the impeller right** — O1, independently corroborated. The bend did not remove the
   residual.
4. Discipline held: one C_f (shared with the vaneless space), no per-build tuning, the delta's
   bend-length sensitivity reported as a limit rather than hidden.

**HECC's falsification leg remains SUSPENDED** (G0, input-side). P4 localises and corroborates; it does
not re-open the sign-split claim — it adds the differential, as the prereg scoped.
