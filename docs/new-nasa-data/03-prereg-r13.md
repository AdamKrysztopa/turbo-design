# PRE-REGISTRATION — E-R13: the HECC archive campaign

> ## ✅ STATUS: **SIGNED 2026-07-17** (PI-authorised, `krysztopa@gmail.com`, this session).
> The blind predictions below are locked as of this commit. Scoring state at signing:
> - **E-R13d** — prediction committed **blind** here (sign `d(PR)/d(clearance) < 0`; slope magnitude is
>   the test). Computed only AFTER this signature lands.
> - **E-R13c** — genuinely blind; cannot run until the P4 bend model exists.
> - **E-R13b** — already **computed** (O1, diffuser localisation) during the residual-tool build, and
>   recorded as a computed result, **not** a blind prediction (§2). Signing does not launder it back to blind.
> - **E-R13a** — housekeeping (no decision).
>
> Its purpose stands: spend our ignorance while we still have it. Every prediction still marked blind
> was written by people who do not know the answer — the only condition under which one is worth anything.
>
> ### ⚠️ Honesty correction (2026-07-17): the instrument-prep run HAS happened.
> P2/P3 **stability prep** (PROMPT-2, explicitly sanctioned as "done and reported BEFORE the
> predictions are committed") re-ran all 574 archive cases for **convergence accounting only**, and
> in doing so uncovered — and fixed — an **instrument bug in our own driver** (not a model finding):
> the campaign was feeding the **corrected** flow `MDOTC` at the **rig-actual plenum inlet**, an
> inconsistent mix that overstates the physical flow at the rig's reduced inlet pressure and
> **fabricated chokes**. Under a self-consistent convention (corrected flow + speed at standard-day
> inlet, `hecc_campaign.DEFAULT_CONVENTION`, matching `hecc_stage.py`), **all 574/574 converge**
> (vaned 18→147). The two facts now on disk are: (a) **full convergence 574/574**, so the archive is
> a complete map-wide validation surface, not a scatter of 270; (b) the standing **+2.05 % design
> anchor** reproduces (stage PR ≈ 4.77 both conventions). **Neither is a scored E-R13 quantity** —
> `TPR30`/`TPR70` outside the anchor have **no stated band** (rule 4 / diagnostic-only), and (b)
> predates this run. **E-R13b (decomposition) has since been COMPUTED** on the corrected map (while
> building the residual tool) and lands on **O1 — the residual localises in the diffuser** (front TPR30
> +1.5 %, stage TPR70 −9 %; §2 E-R13b); it is recorded as a computed result, not a blind prediction.
> **E-R13c (the vaned-vs-vaneless delta) and E-R13d (d(PR)/d(clearance)) have NOT been computed and remain
> genuinely blind.** The earlier "model chokes ~11 % below measured" reading was **retracted** — it was
> the flow-convention artefact, not physics (see §2 E-R13e).
>
> **Gate status as of 2026-07-17 — three closed in our favour (G1, G2, G3), one closed against us (G0), none open:**
> - **G1 — F2** ✅ **CLOSED. The anchor is MEASURED.** Braunscheidel Table 5 prints design intent
>   (4.85/4.80) and measured (4.68) in **different columns**. `docs/centrifugal/37…md` §2 is **wrong**
>   and needs correcting.
> - **G2 — F3** ✅ **CLOSED. The archive states no uncertainty at all**, so it cannot state a wider
>   one. Our ±0.16 % survives — and HECC remains the **only** machine in our set whose source states
>   its coverage factor.
> - **G0 — geometry** 🛑 **CLOSED AGAINST US.** NASA's DI-vs-AM figure is a **real CFD result across
>   two thermal states**; ≈18 % artefact, **≈81 % genuine ≈ 2.3 % of stage PR — commensurate with our
>   +2.05 % residual.** → **`05-phase0-geometry-verdict.md`**
> - **G3 — F4** ✅ **CLOSED.** The question was malformed. "12 mil" = `TCEXSET`, the circumferential
>   **maximum** clearance setpoint (Read-Me §6.2.1-2); `TCEX1` = the single exducer **probe** at the
>   tight side ≈ 9 mil; `TCEXSET = TCEX1 + 0.003 in` exactly, on the eccentric (vaned + BLM-vaneless)
>   builds only — the transition-duct builds have `TCEX1 ≡ TCEXSET`. **Our code already runs the MEAN**
>   `(TCEX1+TCEXSET)/2` (`hecc_cases.py:113`): 10.5 mil vaned/vaneless, ~12 mil tduct — so the feared
>   bias never entered the pipeline, and **E-R13d's 12/18/24/30 abscissa is correct** (tduct-only, where
>   the offset is zero). Adjudication: `appendix-p1-clearance.md`. *Consequence: a "12 mil" LABEL is not
>   one physical gap across builds — panels must print the real per-build mean, which the scorecard does.*
>
> ### 🛑 G0 CHANGES THIS DOCUMENT'S PREMISE.
> E-R13 was drafted to **localise** a residual assumed real. **HECC's falsification leg is now
> SUSPENDED** — an unexcluded, published, CFD-priced input effect of the residual's own size sits in
> our inputs. **P1 · INPUTS must run first.** E-R13b/c/d are downstream of an input correction that
> has not happened, and their predictions below were written against the pre-G0 premise.
>
> **This document is superseded in ordering, not in discipline.** Its §3 rules and §4 pre-commitments
> stand and were **vindicated** by G0: §4 predicted the dangerous outcome in ignorance, and the
> dangerous outcome arrived.

---

## 1. Prior work — do not re-run it

`docs/centrifugal/37-hecc-vaneless-acquisition.md` pre-registered the vaneless differential test
(**E-R9**) *before* the archive existed on disk, when the vaneless data was HTTP-403'd. `38-prereg-r9.md`
and `39-r9-result.md` exist. **E-R13 must be scoped against what E-R9 already settled, and must not
repeat it.**

**What E-R9 settled (from `38-prereg-r9.md` / `39-r9-result.md`, read in full — not from memory):**

- **Pre-registered (`38` §1-2):** `H_blind` = "the impeller does not care what is downstream of it,"
  which the model asserts *bit-identically* — `Stage.solve` carries no exit boundary condition, so the
  model's vaned-vs-vaneless impeller-PR delta is **exactly zero** by construction (`38` §0 L20-29).
  Five locked predictions; the scored one (**P3**) was declared a **stated computation, not a test**:
  model impeller PR at r/r₂=1.072 vs Medic Table A.5(b) measured **5.072**.
- **Ran (`39`):** `my_scripts/hecc_impeller_only.py` solved the impeller alone against NASA's *measured*
  vaned impeller-only PR (NASA/CR-2014-218114 Table A.5(b), the Data column), 6 flows. Guards green,
  `turbodesign/` unchanged, ledger unchanged.
- **Concluded (`39` §1-2):** **HECC is falsified as an impeller-only measurand** — the model over-predicts
  at *every* flow, **+2.80 % → +5.89 %, +4.40 % at design**, error growing with flow. The stage /
  D_f=1.14 vaned-diffuser confound is therefore **not load-bearing**; the clean opposite-sign pair is now
  **Eckardt Rotor O −4.51 % (r/r₂ 1.017) vs HECC impeller +4.40 % (1.072)**, both impeller-only, both
  measured. **CC3 demoted to corroborating.**
- **Deferred to E-R13 (`39` §4):** (i) **P1 — the genuinely BLIND vaned-vs-vaneless differential — was
  NOT SCORED**: it needs the vaneless impeller PR to better than 2 s.f. (only ≈5.1, plot-read). (ii) **No
  uncertainty band exists** for the impeller-only quantity — the result is a **sign result, not k-σ**.
  (iii) **`H_blind` itself is untested** — "an open question, not a refuted one." (iv) The +4.40 % is
  *relocated* to the impeller, **not explained**.

**Boundary for E-R13:** do NOT re-run the impeller-only sign result, the confound-is-not-load-bearing
finding, or the Eckardt/HECC pairing — E-R9 settled them. E-R13 legitimately picks up **scoring P1**
(now the archive gives vaneless `TPR30` at instrument precision), **sourcing a band** to upgrade the
sign result to k-σ, and **testing `H_blind`**.

What doc 37 flagged as blocked on the archive, and is now unblocked:

| doc 37 said | archive status |
|---|---|
| "The impeller-only vaneless PR (≈ 5.1) is currently only readable **from a PLOT**." | **Closed** — `TPR30` measured on every row |
| "The exact speedline is in the 403'd archive." | **Closed** — 147 vaned rows, 7 speeds |
| "What is in hand: an exact design point, a stated PR band, and **digitizable plots**." | **Superseded** — plots → measurements |

**This is the archive's real contribution: it converts our plot-readings into instrument readings.
That makes every test HARDER, not easier. It is the opposite of fitting.**

---

## 2. The experiments

### E-R13a — Replace the digitised map (housekeeping, not an experiment)

Replace `data/hecc/map_vaned.csv` (20 digitised rows, no provenance) with a mechanical extraction
from the archive (147 rows, 7 speeds, provenance header, guarded by a test).

**Not pre-registered, because it is not a decision:** no coefficient moves, no result depends on the
file (`01` F1 — zero repo code reads it). **Constraint: it is a mechanical extraction. If anyone finds
themselves choosing rows, stop — that is fitting, and it belongs in a prereg.**

### E-R13b — The decomposition: where does the +2.05 % live?

**The question.** The stage residual sums impeller error and diffuser error. Where does the +2.05 % live?

**Circularity — RESOLVED, and the framing corrected.** The old premise *"`TPR30` measures the impeller
alone"* was **false**. `TPR30` is measured at r=9.108 in (r₃/r₂ = 1.072), which is **not** the impeller
TE (r₂) — it is one vaneless gap downstream, at the vaned-diffuser LE. The model **does** propagate
r₂→r₃, through a real `VanelessSpace` component (`diffusion.py`, free-vortex + wall friction). So
`TPR30` reflects **{impeller + vaneless space}**, not the impeller. Trying to isolate the impeller
*alone* would require a measurement at r₂ (there is none on the vaned build) reached only by the
diffusion model under test — **that finer question is circular and is pre-committed to O4.**

**Redesign — a TWO-BUCKET decomposition at the two native measured planes, zero cross-plane
propagation** (both buckets computed on the corrected-convention map):

- **Bucket A = {impeller + vaneless space}** — model `_model_tpr30` (P0 at r₃) vs measured `TPR30`. Same
  plane both sides; nothing propagated; **not circular.**
- **Bucket B = {vaned diffuser + bend + EGV}** — model `TPR70/TPR30` vs measured `TPR70/TPR30`.

| outcome | what it would mean | does it change the paper? |
|---|---|---|
| **O1** — residual in **Bucket B** (`TPR70/TPR30`); Bucket A clean | corroborates E-R6's "behaves like a machine with no vaned diffuser at all" (doc 37 §4). Localised for the first time. | **Strengthens.** |
| **O2** — residual in **Bucket A** (`TPR30`, labelled *impeller+vaneless*) | the front of the machine carries it; diffuser incidental | **Changes the story.** Reconcile with E-R6/R12. |
| **O3** — **split** across both | no localisation; "missing physics, not a better number" | **Neutral** — a null. |
| **O4** — the impeller-**alone** question | unscoreable (no r₂ measurement; needs the model under test) | **Reported as a null, by construction.** |

**Two preconditions (or it slides back to O4):** (i) `TPR30` carries **no stated band** — so O1/O2 are
**directional** unless a defensible band is imported; report Bucket A as sign/magnitude, not k-σ.
(ii) Stay **intra-config** — `TPR30` and `TPR70` on the *same vaned rows*; never reach for the
vaneless/TD surveys to "isolate the impeller" (that crosses three hardware gaps, `appendix-audit.md`).

**RESULT — COMPUTED, not blind (`my_scripts/residual_map.py`, corrected convention).** This decomposition
was **computed** while building the map-residual tool that replaced the retracted choke map. It is
therefore **not a blind prediction** and is recorded as a computed result. The map-wide medians:

- **Bucket A — TPR30 {impeller + vaneless}: +1.5 %** (model within ~1–2 % of measured, every speed/config).
- **Bucket B — full-stage TPR70: −9 %** (model over-predicts, growing to ~−15 % near design speed).

Front right, stage 9 % high ⇒ the over-prediction lives in **Bucket B (vaned diffuser + bend + EGV)** —
**outcome O1, the residual localised in the diffuser**, corroborating E-R6's "behaves like a machine with
no vaned diffuser at all." **This REVERSES the E-R9-era hint** (impeller +4.40 %, which suggested O2/O3):
the W-bar skin-friction fix cut the model's PR ~3.5 points, moving the front from over- to on-target, so
the E-R9 direction is **stale**. Numbers are generated — re-run `residual_map.py`, never recall them.

### E-R13c — The differential test (E-R9's descendant)

**The prize, per doc 37:** the *same impeller* behind two diffusers — vaned stage PR **4.6847**,
vaneless stage PR **4.55** (measured; ±0.55 % PR per GT2023-103128). **The model must predict the
delta.**

> A model whose impeller is right and whose diffuser is wrong will get the *delta* wrong in a
> diagnosable way; one whose impeller is wrong will miss both.

**Doc 37's own warnings, which E-R13c inherits and must not paper over:**
- The two "stage" exits are **DIFFERENT HARDWARE** (vaned → bend → EGV → station 3; vaneless → bend
  → station 7). **This is NOT clean common-mode cancellation and must not be sold as one.**
- Design flows differ (10.85 vs 11 lbm/s).
- The vaneless rating plane is a **third, different radius** (r₃/r₂ = 1.072), between Eckardt (1.017)
  and CC3 (1.18). "Same measurand" is **still not exactly true** and **must be quantified, not asserted.**

**Requires:** a vaneless configuration to be runnable at all.
<!-- PENDING: physics review is checking turbodesign/centrifugal/diffusion.py + components.py. If the
     vaneless space is NOT implemented, E-R13c is a CODE task first (log-spiral angular-momentum decay
     + wall friction), and that code needs its own TDD + validation before it can score anything.
     New code written to make a test pass is not evidence. -->

### E-R13d — The clearance sweep

12/18/24/30 mil, 193 points, **vaneless only** (no vaned clearance sweep exists). A within-machine
test of the clearance loss model: **d(PR)/d(clearance)** is a falsifiable prediction with the machine
held fixed and no confound.

**Hard limit, stated up front:** clearance moves **both** an internal loss **and** leakage (parasitic).
CLAUDE.md rule 6 says these are different physics — and **with no torque channel, this sweep cannot
separate them** (`02` §3). E-R13d therefore tests the **sum**, and may not be written up as a
validation of either mechanism alone.

**G3 UNBLOCKED** (F4 closed, above): the 193-point sweep is the transition-duct `TD00_allClearance`
build, where `TCEX1 ≡ TCEXSET`, so the 12/18/24/30 abscissa is the true gap — no offset. The sweep is
still on a **no-vaned-diffuser** build; the impeller clearance-loss model is what it exercises.

**PREDICTION — committed BLIND, before the slope is computed (locked at signing).** As clearance opens,
both the Jansen clearance loss (internal) and leakage (parasitic) grow, so PR falls: **d(PR)/d(clearance)
< 0**, sign committed. The **falsifiable quantity is the slope magnitude** (ΔPR per mil), model vs
measured, on the `TD00_allClearance` sweep at matched corrected flow and speed. Outcomes, pre-committed:
- **D1** — model slope within measured's scatter ⇒ the clearance-loss+leakage *sum* is right (cannot
  credit either mechanism alone — no torque channel, §2 hard limit).
- **D2** — model **too steep** ⇒ over-penalises clearance; **D3** — model **too shallow** ⇒ under-penalises.
- **D4** — measured scatter swamps the slope ⇒ unscoreable, reported as a null, not retried.

*(Honesty note: the map-residual tool has already produced TPR30/TPR70 residuals grouped by clearance,
but at mixed speeds — the clearance SLOPE at matched conditions is NOT yet computed. This prediction is
committed before that computation.)*

### E-R13e — The flow convention *(a RETRACTED choke finding — an instrument bug, now fixed)*

**This section previously registered a "model chokes ~11 % below measured" finding. It is
RETRACTED.** That behaviour was **not physics** — it was our own driver feeding the **corrected**
flow `MDOTC` (a standard-day-referenced quantity) at the **rig-actual plenum inlet** `P00/T00`. The
two flow columns are distinct (`metaData`: `MDOT` = physical, `MDOTC` = corrected to station 0), and
mixing corrected flow with the actual reduced-pressure inlet overstates the physical flow by ~35 % at
the anchor, which manufactured chokes across 63 speedlines.

- **The fix (numerics, not tuning):** `hecc_campaign` now solves under an internally consistent
  convention (`DEFAULT_CONVENTION = "corrected"`: `MDOTC` + `NCRPM` at standard-day inlet, matching
  `hecc_stage.py`; a `"physical"` convention — `MDOT` + physical speed at rig inlet — is available for
  cross-check). **Result: 574/574 converge; the two conventions agree at the anchor (stage PR ≈ 4.77).**
- **Consequence for E-R13:** the archive is a **complete map-wide validation surface** (574 rows,
  every speed and config), not a choke study. There is **no choke finding** — the model passes the flow
  the rig passed, everywhere.
- **Anchor selection (still a real methodological fix):** the scorecard picks the anchor row by
  **nearest measured `TPR70`** (RDG 8787), which under the correct convention is fine but conflates the
  band-scored point with a PR-value match. **Score the anchor at the design corrected flow**
  (`hecc_stage.py`, where stage PR ≈ 4.77 vs measured 4.685, the standing +2.05 %), and treat every
  other row as a diagnostic on the map.

---

## 3. The rules for this campaign

1. **One coefficient set. All machines. No per-machine retuning.** Unchanged. The archive does not
   buy an exemption; it is one machine.
2. **The four input upgrades are a BLOCK** (`02` §2.1) — adopted or rejected together, on physics
   alone, decided in writing before the block runs. **Never one at a time.**
3. **If HECC crosses zero, we report it.** A falsification that dies to better inputs was an input
   error, and we would rather know.
4. **Efficiency is not a validation channel here** — ±5–10 % plus a 1.2-point heat-transfer bias.
5. **Every number regenerated, never recalled.** `uv run python my_scripts/current_numbers.py`.
   STATUS.md: *"the pre-adoption figures were 14.4 % / 9.8 % / +6.5 %. Two of the three had drifted;
   the verdict did not. This is why the number is re-run and never recalled."*
6. **A null is a result.** O3 and O4 get written up with the same weight as O1.

---

## 4. What we predict, in advance, for the campaign as a whole

**Signed prediction, before any run:** the residual is structural (STATUS.md: a 400-sample
Monte-Carlo over the physically-admissible published parameter box found **no point** reproducing the
measured speedline; the best sample still missed PR by **15.4 % RMS**). **We therefore predict the
archive will LOCALISE the residual and will NOT remove it.** Specifically: **O1**, and E-R13c's delta
missed in the diffuser-shaped direction.

> ✅ **RESOLVED by computation (was flagged as a tension).** The E-R13b decomposition has since been
> **computed** on the corrected map (§2 E-R13b): Bucket A (impeller+vaneless) TPR30 **+1.5 %**, full-stage
> TPR70 **−9 %** ⇒ the residual localises in the **diffuser** = **O1**. This **confirms** the O1 prediction
> above. The earlier E-R9-era hint toward O2/O3 was **stale** (pre-W-bar-fix). E-R13b is now recorded as a
> **computed result, not a blind prediction** — see §2. Nothing was rewritten to match a peek: the O1
> prediction stood *before* the computation, and the computation agreed with it.

**The dangerous outcome is the good one.** If the block of input upgrades brings HECC inside its band
and the model suddenly looks right, the temptation to quietly un-falsify will be at its maximum. So,
committed now, in ignorance:

> **A model that matches after four input changes, each of whose sign we could predict in advance, has
> not been validated. It has been fitted through a side channel.** If that happens, the honest write-up
> is: *the falsification was contingent on inputs we had assumed rather than measured* — which is a
> retraction of the claim's strength, not a vindication of the model. **It must be reported that way,
> in those words, and the sign-split claim withdrawn to whatever survives.**
