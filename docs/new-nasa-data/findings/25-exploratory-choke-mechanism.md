# 25 — EXPLORATORY: why the model does not reproduce the measured choke droop

> ## ⚠️ EXPLORATORY — **NOT PRE-REGISTERED.**
> This is a post-campaign diagnostic. It scores **no** pre-registration, adopts **nothing**,
> changes **no** coefficient, and touches **no** library code (`git diff --stat turbodesign/`
> is empty). It is a **DIAGNOSIS, not a patch.** `docs/DO-NOT-FIT.md` applies throughout: the
> gaps quantified below are **REPORTED**, never closed.
>
> **The P0–P6 and M4 verdicts are LOCKED and are not reopened here.** See
> "What this does and does not change", last section.
>
> **Origin:** the maintainer's inspection of the scorecard map — measured stage speedlines
> (TPR70 vs corrected flow) droop steeply at their high-flow ends while the model's stay
> nearly flat, even though the model tracks the impeller-only channel (TPR30) well.
>
> **Reproduce:** `uv run python my_scripts/hecc_choke_anatomy.py` (new file; read-only).
> Every number below comes from that script or from a cited `file:line`. Nothing is typed
> from memory.
>
> A sibling agent is concurrently writing `24-*.md` on the empirical per-speedline residual
> anatomy. This file deliberately carries **no** residual tables.

---

## 0. TL;DR — three corrections to the framing that prompted this

The investigation was launched with a warning not to assume "the model has no downstream choke
mechanism". That warning was correct. But the evidence corrects the framing in three further
places, and the corrections matter more than the confirmation:

1. **"Roughly 203 inducer-throat and 54 diffuser-throat chokes across campaign runs" is
   STALE.** The current campaign has **ZERO** choked rows — 574/574 converged. Those choke
   counts were part of **304 spurious chokes** manufactured by a flow-convention bug, fixed
   yesterday (2026-07-17) in commit `8822bf2`, whose message states plainly: *"The 'model
   chokes below measured' reading is withdrawn — it was this bug, not physics."*

2. **"Choked rows might be silently dropped from the plotted map" is FALSE, and cannot be
   tested for, because there are none.** All 147 vaned rows are `converged` and carry a model
   TPR70. The flat model speedline is a **real model prediction**, not a plotting artefact.

3. **"The model speedlines stay FLAT" is not quite right, and the imprecision hides the
   actual defect.** The model droops **1.8 – 3.8 %** where the rig droops **15.9 – 25.0 %**.
   More importantly, the model has a **violent choke collapse** — TPR70 4.69 → 1.83 at
   100 % Nc — which is **not absent, but displaced ~7 % to the right in mass flow**, landing
   just beyond the last row the rig ever ran. The mechanism does not fail to exist. **It
   fires in the right way, at the wrong flow.**

The one-line diagnosis: **the choke mechanism is real, correctly shaped, and mis-placed —
because continuity is bracketed on the diffuser's exit annulus (4.11× too large), while the
geometric throat is read only by a loss term whose steep regime is never reached.**

---

## 1. Code audit — every choke mechanism, where it lives, what it does

| # | mechanism | station | `file:line` | quantity vs limit | what it does when triggered |
|---|---|---|---|---|---|
| 1 | Subsonic-branch continuity bracket | any station at fixed swirl | `turbodesign/centrifugal/solver.py:199-208` | meridional `Vm` vs `V_star` (Mm = 1) | **raises `Choked`** with `mdot_choke`; no state returned |
| 2 | Coupled continuity bracket (loss-dependent ρ₂) | impeller exit | `solver.py:244-246` | same, with Cm-dependent ρ | **raises `Choked`** |
| 3 | Vaneless-space continuity | vaneless space | `diffusion.py:139-142` | mass-flux peak | **raises `Choked`** |
| 4 | **Bladed-row continuity** | **vaned diffuser** | **`diffusion.py:847-851`** | `Vm` vs `a·cos α` (**absolute** M = 1, correct for a fixed-angle row) | **raises `Choked`** |
| 5 | Inducer throat capacity | inducer throat | `solver.py:458, 638` (`A_th=self.impeller.throat_area`), `losses.py:1352, 1379` | relative-frame sonic capacity of `A_th = 0.020525 m²` | **raises `Choked`** |
| 6 | `ImpellerChokeAungier` onset **loss** | inducer | `losses.py:1187`; coefficients `coefficients.py:76-81` | `A_th/A*` vs threshold 1.1 | adds Δh; **structurally zero on all three machines** (`CURRENT-NUMBERS.md:207`) |
| 7 | **Diffuser choke-onset loss** | **vaned diffuser throat** | **`diffusion.py:707-738`**, wired at **`:793`**; coefficients `coefficients.py:180-184` | `A_th/A*_th` vs threshold 1.1 | **adds Δh to the diffuser loss; returns 0 and does NOT raise when the throat is open** |

### Rule 5 compliance — checked, and clean

Every barrier is on a **mass-flux peak**, never on a raw absolute Mach:

- `solver.py:192-199` states the bound explicitly and gives the reason: *"at the impeller exit
  M2 can be ~1.08 while Mm2 is ~0.22, so bounding on |V| would reject perfectly valid,
  unchoked operating points."*
- `diffusion.py:833-838` uses `Vm_peak = a·cos α` for the **bladed** row — the analytic flux
  peak at fixed vane angle — and records that stopping at `Vm = a` previously produced *"a
  FALSE choke"*.
- `state.py:36-39` documents the distinction on the exception itself.

**No rule-5 violation was found.** Nothing in this finding rests on treating M > 1 at the
impeller exit as choke.

### The structural defect: `throat_area` never reaches continuity

`VanedDiffuser.throat_area = 0.005983 m²` (NASA App. C, `hecc_stage.py:220`) is read at
**exactly two lines** — `diffusion.py:727` and `:733` — both inside `_choke_loss`. Continuity
in `VanedDiffuser.solve` instead uses

```
area4 = 2π·r4·b·(1 − blockage)     # diffusion.py:765
```

and passes that to `_vm_at_angle` (`diffusion.py:806+`), which is where barrier #4 fires.

```
vaned diffuser geometric throat A_th = 0.005983 m²
vaned diffuser EXIT ANNULUS   A_exit = 0.024602 m²
A_exit / A_th = 4.112×          ← continuity is bracketed on A_exit
```

So the model's hard capacity limit sits on a passage **4.11× larger than the real throat**.
This is already on the record (`CURRENT-NUMBERS.md:107-111`: *"two throat areas … sit
populated and unused beside a continuity solve that reads NEITHER"*). This finding does not
re-discover it; it measures what it costs **across the whole map**.

---

## 2. How choked rows are handled — and whether they reach the plots

The handling path is sound, and it is **not** the explanation:

- `hecc_campaign.py:56-57` classifies a `Choked` exception as `Status.CHOKED`.
- `hecc_campaign.py:247-255` explicitly preserves a choked case as **structured data, not a
  null**: station, `mdot_requested`, `mdot_choke`, `margin_frac` — commented *"a choked case
  is NOT a null … so choke flow can be plotted vs measured."*
- `scorecard_data.py:502-530` gates every model channel on `status == "converged"`, so a
  choked row would carry `tpr70_model = None` and would not draw. `scorecard_data.py:734-743`
  tallies `n_choked` per config, so it could never vanish silently.

**Measured tally on the current campaign (`my_scripts/outputs/results.jsonl`):**

```
574 records total
{'converged': 574}          ← zero choked, zero not_converged, zero error
HECCvanedData_12MilExitClearance.csv : 147 rows, 147 converged
```

**Conclusion: no row is dropped, because no row chokes.** The scored vaned map is
147/147 model points, and the flat line the maintainer saw is the model's honest prediction at
every flow the rig ran.

The historical counts in the investigation brief trace to commit `8822bf2` (2026-07-17), which
fed `MDOTC` (corrected flow) at the **rig-actual** inlet — inconsistent, and it *"MANUFACTURED
chokes: 304 of 574 cases 'choked' spuriously."* Both self-consistent conventions now converge
574/574.

---

## 3. Where the speedlines actually end

**Measured and model end at the same flow, by construction** — the campaign solves exactly the
rows the rig ran, and all of them converge. The model speedline has **no** high-flow
termination on the map at all.

Pushing the model *past* the last measured row (design-point inlet, nominal clearance —
indicative of capacity, not a per-row restatement):

| Nc | last **measured** settled row | model terminates at | limiting station | model runs past measured end |
|---|---|---|---|---|
| 100 % | 5.244 kg/s | **5.624 kg/s** | `bladed diffuser row (α = 46.4°, area = 0.024602 m²)` — the **exit annulus** | **+7.1 %** |
| 105 % | 5.680 kg/s | **5.970 kg/s** | `inducer throat (A_th = 0.020525 m²)` | **+4.9 %** |

Two things follow.

**(a) At 100 % the collapse exists — it is just displaced.** The model-only extension:

```
mdot   5.244  5.294  5.344  5.394  5.444  5.494  5.544  5.594  | 5.614
TPR70  4.688  4.663  4.631  4.573  4.437  4.121  3.485  2.431  | 1.828  → CHOKED at 5.624
```

That is a violent, near-vertical collapse of the same character as the measured one. It sits
entirely in the ~0.37 kg/s band **beyond the last row the rig ever ran**, which is why the
scorecard shows a flat line: the map window ends before the model's collapse begins.

This is consistent with the generated figure of record —
`docs/paper/CURRENT-NUMBERS.md:67` gives choke flow **5.60 kg/s model vs 5.24 kg/s measured,
+6.9 %** — and this finding adds only that the collapse *shape* is present and correctly
steep once you look past the map's right-hand edge.

**(b) At 105 % the diffuser collapse never appears at all.** The run terminates on the
**inducer** throat at 5.970 kg/s before diffuser loss can build, and TPR70 falls only
5.35 → 5.16 (−3.6 %) over the whole extension. The limiting station **changes with speed**,
and at the top speed the model is limited by a different component than the rig is.

---

## 4. Throat numbers at the high-flow settled points

At the highest-flow settled row of each speedline, evaluated on the model's own converged
diffuser-inlet total state, with `Cd = 1` (no fitted blockage — see `choke_probe.py` P5):

| Nc | ṁ [kg/s] | A\*_th [m²] | A_th/A\* | x | Δh_choke [J/kg] | M_throat | throat capacity [kg/s] | ṁ / capacity |
|---|---|---|---|---|---|---|---|---|
| 70 % | 2.873 | 0.005677 | 1.054 | +0.461 | 831 | 0.766 | 3.028 | 0.949 |
| 75 % | 3.198 | 0.005707 | 1.048 | +0.516 | 1245 | 0.777 | 3.353 | 0.954 |
| 85 % | 3.918 | 0.005701 | 1.049 | +0.506 | 1528 | 0.775 | 4.112 | 0.953 |
| 90 % | 4.326 | 0.005668 | 1.056 | +0.444 | 1296 | 0.763 | 4.567 | 0.947 |
| 95 % | 4.770 | 0.005615 | 1.066 | +0.344 | 1006 | 0.744 | 5.083 | 0.938 |
| **100 %** | **5.244** | 0.005537 | **1.081** | **+0.194** | **611** | **0.720** | **5.666** | **0.925** |
| **105 %** | **5.680** | 0.005380 | **1.112** | **−0.122** | **0 (INERT)** | **0.677** | **6.318** | **0.899** |

`x = choke_onset_scale·(choke_onset_threshold − A_th/A*_th)`, exactly as `diffusion.py:733`
computes it; the loss fires only for `x > 0`.

### Three findings from this table

**(i) The model's throat is nowhere near sonic where the rig chokes.** At the highest settled
flow of the 100 % line the throat sits at **M ≈ 0.72** with **7.5 % capacity margin**; at
105 %, **M ≈ 0.68** with **10.1 % margin**. The rig is choking at these very points. The
model's diffuser throat is comfortably open.

**(ii) The choke-onset loss is ANTI-CORRELATED with speed — it is inert exactly where the
measured droop is strongest.** `A_th/A*` rises monotonically 1.054 → 1.112 from 70 % to
105 % Nc, so `x` falls monotonically and goes **negative at 105 %**. The single term that
reads the real throat area **switches off at the top speed.** The reason is structural:
`A* = ṁ/(ρ₀a₀)·const` is referenced to the *stagnation* state, and as speed rises P₀ (hence
ρ₀) grows faster than ṁ, shrinking A\* and opening the ratio. Whatever the merits of that
scaling, its consequence here is that the mechanism's sensitivity runs **backwards** against
the observation it would have to explain.

**(iii) The 7th-power term — the part that is supposed to produce the collapse — never
engages.** `diffusion.py:713` describes the coefficients as *"rises as the 7th power
thereafter — which is what turns a flat speedline into the observed collapse."* The linear and
7th-power terms reach parity only at `x ≈ 0.607` (i.e. `A_th/A* ≈ 1.039`). The **largest x
anywhere on the map is 0.516** (75 % Nc), where `x⁷ = 0.0097` against `0.05x = 0.0258` — the
linear term still dominates by 2.7×. Along the 100 % line the loss reaches only **6.2 %** of
the diffuser's total loss at the very last row:

```
mdot    A_th/A*     x    dh_ch   dh_tot_vd  share   TPR70_meas  TPR70_model
5.153     1.100  -0.005     0.0     9262.9   0.0%       4.3978       4.7248
5.165     1.095  +0.046   144.4     9366.5   1.5%       4.2996       4.7060
5.206     1.085  +0.151   473.6     9644.6   4.9%       4.1010       4.6841
5.244     1.081  +0.194   611.1     9798.3   6.2%       3.9032       4.6958
```

The term switches on only in the **last 14 of 29 rows**, and over that span moves model TPR70
by **−0.6 %** while the measurement moves **−11 %**.

---

## 5. Droop, quantified — and localised

### Stage droop (TPR70), peak of speedline → highest-flow settled row

| Nc | n rows | ṁ at end | measured droop | model droop | **deficit factor** |
|---|---|---|---|---|---|
| 70 % | 14 | 2.873 | −19.85 % | −3.79 % | 5.2× |
| 75 % | 13 | 3.198 | −17.64 % | −3.55 % | 5.0× |
| 85 % | 23 | 3.918 | −24.99 % | −3.08 % | 8.1× |
| 90 % | 27 | 4.326 | −21.41 % | −2.77 % | 7.7× |
| 95 % | 24 | 4.770 | −15.92 % | −2.91 % | 5.5× |
| 100 % | 29 | 5.244 | −19.05 % | −2.35 % | 8.1× |
| 105 % | 17 | 5.680 | −21.72 % | −1.79 % | **12.1×** |

The model droops in the right direction on every speedline. It is short by **5–12×**, and
**the deficit grows monotonically with speed** (5.2× at 70 % → 12.1× at 105 %) — the same
direction as the choke-onset term going inert (§4 ii).

### Decomposition — the droop is missing entirely downstream of station 3

Splitting the stage at the TPR30 plane (r = 9.108 in), change from first to last settled row:

| Nc | TPR30 measured | TPR30 model | **TPR70/TPR30 measured** | **TPR70/TPR30 model** |
|---|---|---|---|---|
| 70 % | −2.84 % | −3.39 % | −17.50 % | −0.41 % |
| 75 % | −2.96 % | −2.77 % | −15.13 % | −0.80 % |
| 85 % | −1.85 % | −2.06 % | −24.26 % | −1.03 % |
| 90 % | −2.99 % | −1.97 % | −18.99 % | −0.81 % |
| 95 % | −4.77 % | −2.36 % | −11.71 % | −0.56 % |
| 100 % | −4.95 % | −2.09 % | −14.83 % | −0.27 % |
| 105 % | −6.07 % | −1.92 % | −16.66 % | **+0.13 %** |

**This is the sharpest result in the file.** The impeller channel is tracked — model and
measured TPR30 droop agree to within ~1–4 points, and the model's sign is right everywhere.
The downstream section (vaned diffuser + bend + EGV) loses **11.7 – 24.3 %** of its recovery
ratio across every measured speedline, and the model reproduces **0.27 – 1.03 %** of it — a
factor of **18.9× to 55.6×**, over the six speedlines (70–100 % Nc) on which the model at
least has the **correct sign**.

**The 105 % Nc line is excluded from that ratio, and is a sharper result on its own: at the
top speed the model gets the DIRECTION wrong.** Its downstream section **improves** by
**+0.13 %** while the rig's **collapses by −16.66 %**. A measured/model ratio across a sign
inversion is meaningless, so this speedline is reported separately rather than folded into an
inflated upper bound.

The maintainer's read — model tracks TPR30, misses the stage droop — is **confirmed and
sharpened**: essentially **100 % of the missing droop is downstream of station 3**, and it is
missing across the whole map, not only at top speed.

---

## 6. Conclusion

Following the evidence where it leads, and not where the framing pointed:

1. **A downstream choke mechanism EXISTS, is correctly formulated under rule 5, and is
   wired.** Barrier #4 (`diffusion.py:847`) and loss #7 (`diffusion.py:707`, wired at `:793`)
   are both live on the HECC vaned build. The audit found **no rule-5 violation** anywhere in
   the choke path.

2. **It never fires on the scored map.** Zero of 574 campaign rows choke. No row is dropped;
   no plot is truncated. The flat model speedline is a genuine prediction.

3. **The model DOES droop, and at 100 % Nc it DOES collapse** — TPR70 4.69 → 1.83 — but the
   collapse is displaced **+7.1 %** in mass flow, landing beyond the map's right-hand edge.
   **The failure is one of placement, not of absence.** Calling the model "flat" understates
   how close the mechanism is to being right and misdirects toward "add a mechanism" when the
   evidence says "the mechanism is mis-located".

4. **The mis-placement has a named structural cause, already on the record:** continuity is
   bracketed on the diffuser **exit annulus** (0.024602 m²), **4.11×** the geometric throat
   (0.005983 m²), which is read only by a loss term. But — and this is the part that is **new
   here** — **fixing that alone does not fix the droop.** E-R6 already showed wiring the
   throat into continuity moves choke only 5.80 → 5.78 kg/s (`CURRENT-NUMBERS.md:110-111`),
   and the numbers in §4 say why: at the measured choke point the model's throat sits at
   M ≈ 0.72 with 7.5 % capacity margin, because the **pressure feeding it is too high**. E-R6
   measured that directly (*"THE MODEL'S P0_3 IS +8.0 % TOO HIGH"*, `choke_probe.py` output).
   **The choke defect is a symptom of the pressure defect, not an independent fault.**

5. **The one term that reads the true throat runs backwards in speed.** `A_th/A*` rises
   1.054 → 1.112 across 70 → 105 % Nc, so the choke-onset loss is strongest at low speed and
   **inert at 105 %**, precisely where the measured droop is largest and the model's deficit
   worst (12.1×). Its 7th-power regime — the documented source of the collapse — is **never
   reached anywhere on the map** (max x = 0.516 vs the x ≈ 0.607 needed for parity with the
   linear term). As shipped, this term is effectively a small linear correction, not a
   collapse mechanism.

6. **The droop is missing downstream of station 3, on every speedline, at every speed** — by
   **18.9× to 55.6×** on the six speedlines (70–100 % Nc) where the model has the correct sign.
   **At 105 % Nc the model has the wrong SIGN outright** — its downstream section improves by
   **+0.13 %** where the rig's collapses by **−16.66 %** — so no ratio is quoted there. This is a
   whole-map structural shortfall in the stationary passages, not a top-speed choke artefact.

> **Carefully stated:** the model does not reproduce the choke droop **not** because it lacks
> a choke mechanism, and **not** because choked points are hidden from the map, but because
> **(a)** the diffuser-inlet total pressure it delivers is too high, which pushes every
> capacity limit to too high a flow, and **(b)** the loss term that would produce a
> pre-choke collapse is confined to its linear regime and switches off entirely at top speed.
> The result is a mechanism that is real, correctly shaped, and consistently late.

### Proposed mechanism / what would test this — **NOT IMPLEMENTED, out of scope**

Each of these is a **new pre-registration**, not a regeneration. None is adopted; none should
be attempted without the PI's sign-off, and none may be tuned to a target.

- **T1 (cleanest discriminator).** Re-run the §4 table at the model's *measured-matched*
  diffuser-inlet pressure — i.e. force P0₃ to the rig value and recompute `A_th/A*`. If the
  throat then reaches M → 1 at the measured choke flow on every speedline, conclusion 4 is
  established and the choke defect is fully derivative of the pressure defect. **This is
  E-R6b**, already named in `CURRENT-NUMBERS.md:100-103` as pre-registered-and-owed
  post-adoption. This finding raises its priority: it is now the single highest-value
  outstanding experiment.
- **T2.** Score whether the choke-onset term's speed inversion (§4 ii) is intrinsic to
  Aungier's stagnation-referenced `A*`, or an artefact of applying an inducer correlation at a
  stationary row. Kovář et al. 2021 Eqs. (19)–(21) must be **read**, not shelved — the
  reuse at the diffuser is flagged as *"undocumented"* at `coefficients.py:180-184`.
- **T3.** The §5 decomposition says the shortfall is in the stationary passages generally, not
  the throat specifically. A term absent from the vaned-diffuser suite entirely — vane-row
  shock loss, or a Df-driven stall/separation loss with a steep high-incidence branch — is a
  candidate the current suite has no representative of. **This must not become a fitting
  exercise:** any such term needs a primary source, a published coefficient, and validation on
  Eckardt and CC3 under the one-coefficient-set rule.

---

## 7. What this does and does not change about the locked verdicts

**Does NOT change — nothing here reopens anything:**

- **The model remains FALSIFIED on the map.** This finding makes the falsification *stronger*
  and *broader*: the shortfall is on all 7 speedlines and localised downstream of station 3.
  Nothing here un-falsifies anything.
- **P0–P6 and M4 verdicts stand.** No verdict was scored on choke droop or on any quantity in
  this file. The M4 conclusion — that breaking the Eckardt-vs-{HECC, CC3} confound needs a
  **fourth machine we do not hold** — is untouched; a droop defect on a machine already inside
  the confound cannot break it.
- **R12's refutation of slip stands.** Nothing here implicates slip, and §5 localises the
  defect **downstream** of the impeller, further away from slip.
- **The "ONE defect, TWO signatures" ruling stands** (`CURRENT-NUMBERS.md:74-88`). §4 and §6.4
  independently support it: the throat's 7.5–10.1 % capacity margin at the measured choke
  points is a *pressure* symptom. **The paper must still not double-count choke as a second
  falsification.** This finding gives no licence to.
- **No coefficient, correlation, area, or line of `turbodesign/` was changed.**
  `git diff --stat turbodesign/` is empty.

**DOES change — three corrections to what is currently believed:**

1. **The choke-count figures (~203 inducer / ~54 diffuser) must not be cited.** They are
   pre-`8822bf2` artefacts of the flow-convention bug. The live number is **zero chokes in
   574 cases**. Any document still carrying those counts is stale.
2. **"The model speedline is flat" should be restated as "the model's collapse is displaced
   ~7 % in ṁ, beyond the measured map's edge."** `CURRENT-NUMBERS.md:69-70` currently reads
   *"the model stays nearly flat"* — true within the map window, but it invites the wrong
   repair. The distinction is load-bearing for §6.3.
3. **The droop shortfall is now quantified across the full map, not just the 100 % line**
   (5–12× on stage TPR70; **18.9×–55.6×** on the downstream section over the six speedlines
   where the model's sign is correct; **and a SIGN INVERSION at 105 %**, where the model's
   downstream section improves +0.13 % against a measured −16.66 % — reported as its own result,
   never absorbed into the ratio). The existing record covers only the 100 % speedline. This is
   **new scope** for an existing defect, not a new defect.

**Numbers in this file are EXPLORATORY.** **Update (2026-07-18): they ARE now wired as
generated macros**, under the **`\Choke*`** family in `docs/paper/tex/generated/numbers.tex`
(regenerate with `uv run python my_scripts/paper_numbers_tex.py`; computed by a live re-solve in
`my_scripts/hecc_choke_anatomy.py::choke_anatomy_live()`, so the guard reproduces on a clean
checkout). Being generator-backed makes them reproducible and guarded — it does **not** make
them pre-registered. Every drafter using a `\Choke*` macro **MUST label the material
EXPLORATORY in the text** (abstract and section opener, not a footnote), and per CLAUDE.md must
quote the macro, **never type the number from memory.**

⚠️ **`\Choke*` (this finding, mechanistic) and `\Anat*` (finding 24, empirical) are ONE defect
seen twice** — two views of the same downstream deficit. They corroborate each other; they
**DO NOT ADD UP.** Never present a `\Choke*` number and an `\Anat*` number as two independent
results.

---

*Probe: `my_scripts/hecc_choke_anatomy.py` (new, read-only; note `my_scripts/` is listed in
`.git/info/exclude` on this checkout, so the file is untracked by local policy).
Campaign data: `my_scripts/outputs/results.jsonl` (574 records, ledger hash
`48d41294…`). Prior art, not superseded: `my_scripts/choke_probe.py` (E-R6),
`docs/centrifugal/32-r6-result.md`, `docs/centrifugal/31-prereg-choke.md`.*
