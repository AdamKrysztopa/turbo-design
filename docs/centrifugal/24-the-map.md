# THE MAP — three machines, one frozen coefficient set, and the term that breaks it

**The deliverable was never "does the model match."** It is *a map of where the model is right, where
it is wrong, by how much, and in which direction* (`21-prereg.md` §8). Here it is — and it turned out
to have a **mechanism**, not just a shape.

Frozen ledger blob `2ddced1b98fe10df2b64639c230da8e47ed2000e`, **unchanged across every run below.**
No coefficient was touched. Reproduce:

```bash
uv run python my_scripts/hecc_stage.py
uv run python my_scripts/eckardt_stage.py      # --sensitivity
uv run python my_scripts/cc3_stage.py
```

---

## 1. The map

| machine | splitters | α₂ | measurand | **signed PR error** | verdict |
|---|---|---|---|---|---|
| **Eckardt O** (5 pts) | **none** | 67.9° | impeller-only, **measured, tabulated** | **−1.74 … −7.07 %** | **falsified LOW** |
| **HECC** | 15+15 | 76.3° | stage, **measured, tabulated** | **+5.79 %** (k ≈ 37) | **falsified HIGH** |
| **CC3** | 15+15 | 78.2° | impeller-only, **measured but FIGURE-ONLY (digitized ±2 %)** | **+20.94 %** | **falsified HIGH** ⚠ contaminated, §4 |
| ~~LSCC~~ | — | — | **no measured quantity exists** | — | **NOT RUN** (`23-…`/`22-…`) |
| ~~LUT~~ | 9+9 | — | total-to-static, **past a volute** | — | **NOT RUN** (`23-lut-not-run.md`) |
| ~~Eckardt A~~ | none | — | **no measured target in any held source** | — | **NOT RUN** |

**H_doctrine confirmed** (`22-eckardt-result.md`): the errors do not share a sign, so there is no bias
to calibrate out; and HECC (M_w1s 0.840) and Eckardt @18k (0.857) sit at **the same Mach with opposite
signs**, so it is not compressibility either.

---

## 2a. 🛑 RETRACTION — §2 BELOW WAS WRONG, AND IT WAS WRONG IN THIS PROJECT'S SIGNATURE WAY

**§2 claimed that Oh's recirculation term "explains all three signs" of the PR error. IT DOES NOT.
It cannot. It is a PARASITIC loss, and by `docs/PHYSICS-RULES.md` rule 6 a parasitic loss ADDS WORK
AND NO PRESSURE.**

**Measured, by deleting the entire term** (`ImpellerRecirculationOh` removed from the loss set; every
other model and every coefficient untouched):

| HECC | PR | ψ |
|---|---|---|
| Oh set (as frozen) | 4.9558 | 0.8193 |
| **recirculation DELETED** (−11.8 kJ/kg, 90 % of all parasitic work) | **4.9460** | **0.7759** |
| **change** | **−0.20 %** | **−5.29 %** |

**The PR error is +5.79 %. Deleting the term outright moves PR by 0.20 %.** It is not the cause of the
pressure error. It is the cause of the **work** error.

**And the evidence was already inside this document.** §2 cited the *parasitic probe* — *"deleting 90 %
of HECC's parasitic work moves PR by 0.2 %"* — **as corroboration of a claim that it flatly
contradicts.** The refuting number was quoted in support of the thing it refutes.

> This is the **fourth** time the *explanation* attached to an honest number has been invented here:
> the S4 mechanism was invented once in a commit and again in the review document written to catch the
> first invention (`data/coefficients.md` §3.1b); the pre-registration was wrong in the way it was
> written to prevent (`21-prereg.md` §11); and now the **synthesis document** — written to state the
> mechanism — **stated the wrong one.** *An explanation is part of the provenance system: a wrong one
> propagates into the next reader's reasoning exactly like a wrong coefficient would.*

### 🛑 SECOND RETRACTION — the *corrected* mechanism below is ALSO WRONG (`25-prereg-r2.md` E-R2b)

The corrected account below blames the **pressure** error on the **mixing loss's `1/Z` collapse**
(*"more blades ⇒ smaller ΔW ⇒ less mixing loss"*). **That is refuted by its own pre-registered probe.**

`MixingBoundedLossSet` (**`# UNVERIFIED — THIS PROJECT'S OWN, NOT A PUBLISHED CORRELATION`** — a
diagnostic probe, never a validated model) holds `Z` fixed at 25 for every machine, so the blade-count
collapse **cannot occur by construction**. Result: **PR bit-identical to the frozen set on all three
machines.** Sweeping
`Z` directly through the frozen mixing term at HECC:

| Z | 15 | 20 | **25** | **25.4** | **30** | **60** | **1 000 000** |
|---|---|---|---|---|---|---|---|
| mixing [J/kg] | 728.2 | 1590.4 | **1725.359155** | **1725.359155** | **1725.359155** | **1725.359155** | **1725.359155** |

**The mixing loss is BIT-IDENTICAL from Z = 25 to Z = one million.** And the reason is a **branch**:

    W_sep = W2                if D_eq <= 2        <-- dW, AND THEREFORE Z, VANISH ENTIRELY
          = W2 * D_eq / 2     if D_eq >  2

**Measured `D_eq` at each machine's decisive point:**

| machine | Z | dW | W2 | **D_eq** | branch |
|---|---|---|---|---|---|
| HECC | 30 | 144.2 | 145.7 | **1.784** | UNSTALLED — `W_sep = W2`; **Z is inert** |
| **Eckardt O** | 20 | 157.8 | 110.3 | **1.997** | UNSTALLED — **by 0.003** |
| CC3 | 30 | 178.8 | 148.4 | **1.871** | UNSTALLED — `W_sep = W2`; **Z is inert** |

**ALL THREE MACHINES ARE ON THE SAME SIDE.** Blade count has **no effect on the mixing loss on any of
them**. The "6.6× collapse driven by Z" was never happening: mixing reduces to `0.5·(W2 − W_out)²` on
every machine, a pure function of the **exit velocity triangle**. **The blade-count story is dead.**

> ⚠️ **AND ECKARDT SITS 0.15 % FROM A DISCONTINUITY.** `D_eq = 1.997` against a threshold of **2.000**.
> Its **largest internal loss term** is on a knife-edge: a perturbation smaller than its own geometric
> uncertainty band flips it into the stalled branch, where `W_sep` jumps and `Z` abruptly becomes
> load-bearing. **A validation case balanced on a discontinuity is not a validated case**, and no
> previous document noticed.

**So: TWO mechanisms proposed, TWO refuted by our own probes.** What survives is the *measurement*,
not the *explanation*:

| | status |
|---|---|
| **THE GAP (E-R2b b1) — the internal loss each measurement REQUIRES** | ✅ **SOLID.** HECC **+6 431 J/kg** (needs more), Eckardt **−4 359 J/kg** (needs less), CC3 **+21 690 J/kg** (needs more). **Opposite signs.** Independently reproduces the long-standing "6–7 kJ/kg missing on HECC" at **+6.43 kJ/kg**. |
| recirculation is the pressure mechanism | ❌ **REFUTED** (a1: deleting it moves PR 0.20 %) |
| mixing's `1/Z` collapse is the pressure mechanism | ❌ **REFUTED** (b2: Z is structurally inert on all three machines) |
| **THE PRESSURE MECHANISM** | ❓ **UNIDENTIFIED. Say so.** |

**The falsification stands and is quantified. The explanation does not exist yet.** Reporting the second
without the first would be the fourth invented mechanism in this project's record — and this section is
what stops it.

### The (also-retracted) TWO-defect account — kept verbatim as the record of the error

They are **correlated, not causally linked.** Both are keyed on the same two geometric facts (**high
blade count**, **high exit swirl**), which is why they move together and why one was mistaken for the
other:

| | driven by | what it breaks | evidence |
|---|---|---|---|
| **1. The INTERNAL collapse** — mixing falls **6.6×** across the three machines, via Aungier's `ΔW = 2πD₂·Cu₂/(Z·L̃)`: **more blades ⇒ smaller ΔW ⇒ less mixing loss** | **blade count Z** (30 vs 20) and `L̃` | **THE PR ERROR.** Internal loss destroys pressure; there is too little of it on the splittered machines and too much on Eckardt. | the `Z_exit` and `L̃` dependence is explicit in the closure |
| **2. The PARASITIC explosion** — Oh's `sinh(3.5·α₂³)`, **15×** across the same three machines | **exit swirl α₂** | **THE ψ AND η ERRORS.** It cannot touch PR (probe above). | −0.20 % PR / −5.29 % ψ on deletion |

**The doctrine failure on PRESSURE lives in the INTERNAL channel — principally MIXING.** The
recirculation term is a *second, separate* defect that breaks *work*, and it is real (ψ +1.14 % on HECC,
model ψ = 0.82 on CC3 against a design 0.60) — but **it is not the pressure mechanism, and this document
said it was.**

**Consequence for the next experiment (§6):** swapping Oh → Coppage will move **ψ and η** and will
**barely move PR**. Any pre-registration that predicted otherwise is void. The pressure fix must be
tested in the **internal** channel. §6 is rewritten accordingly.

---

## 2b. THE GEOMETRY GATE — the errors survive it; the *ordering* does not

`my_scripts/geometry_sensitivity.py`. The **previous** sensitivity gate was **vacuous** (it perturbed the
flowpath arc, which the meanline model never reads — `22-eckardt-result.md` §4). This one perturbs what
the solver **actually reads** — `r1h, r1s, r2, b2, tip_clearance, backsweep_deg, inducer_blade_angle_deg,
le_blade_thickness, blockage, Z_eff, l_blade_m` — each within **its own published band**, and re-solves.

| machine | reported PR error | RSS geometric band | linear worst case | ratio | **verdict** |
|---|---|---|---|---|---|
| **HECC** | +5.79 % | 1.61 pp | 2.67 pp | **3.59×** | **ROBUST — not geometry** |
| **Eckardt O** | −4.57 % | 0.62 pp | 1.24 pp | **7.38×** | **ROBUST — not geometry** |
| **CC3** | +20.94 % | 3.98 pp | 9.49 pp | **5.27×** | **ROBUST — not geometry** |

**No machine's PR-error sign can be flipped by its geometric band. H_doctrine survives.**

**Dominant input per machine** — and note that on *two of three* it is the **backsweep**:
HECC → `Z_eff` (25.4048 measured vs 30 naive — **knob #6**, 1.30 pp); Eckardt → `backsweep` (0.47 pp);
**CC3 → `backsweep` (2.94 pp) — NASA's own documents disagree (Kulkarni/McKain 50° vs Medic ~47°), and
that disagreement is the single largest geometric uncertainty in the campaign.**

### ⚠️ But the MONOTONIC ORDERING is NOT robust, and two of §2's numbers were stale

- **Geometry alone can reorder the HECC↔CC3 pair.** Internal loss: CC3 [1.93, 3.03] % overlaps HECC
  [2.82, 3.28] %. Recirculation: HECC [3.74, 4.93] % overlaps CC3 [4.89, 9.86] %.
  **Eckardt stays cleanly separated from both, in both trends** — so the *qualitative* split
  (splitter-free vs splittered) holds, but **"monotonic across three machines" does not have margin,
  and §2 should not have claimed it.**
- **§2's HECC row was assembled from the LEDGER'S TEXT, not from a fresh solve.** A re-solve gives
  internal **3.05 %** and recirculation **4.34 %**, not 3.49 % / 4.85 % — the table predates the R9/R10
  fixes (`e10b665`, `7c826b4`). The stage PR error (+5.79 %) is unaffected and matches exactly.
  **Reading a number out of our own document instead of re-running the model is the same defect this
  project has now recorded five times.** It is corrected here rather than quietly re-pinned.

---

## 2. ⚠️ THE MECHANISM — and it is ONE TERM  *(RETRACTED — see §2a and §2b. Kept verbatim as the record of the error. Its HECC row is ALSO numerically stale: 3.49 %/4.85 % should be 3.05 %/4.34 %.)*

Normalise every loss by `U₂²`, so machines of different size and speed become comparable:

| machine | α₂ | PR error | **INTERNAL loss** (destroys pressure) | **RECIRCULATION** (adds work, no pressure) |
|---|---|---|---|---|
| **Eckardt O** | 67.9° | **−4.57 %** | **6.48 %** | **0.49 %** |
| **HECC** | 76.3° | **+5.79 %** | **3.49 %** | **4.85 %** |
| **CC3** | 78.2° | **+20.94 %** | **2.48 %** | **7.38 %** |

**Monotonic, and the two columns move in OPPOSITE directions.** As exit swirl rises, the internal
channel **collapses 2.6×** while Oh's recirculation **explodes 15×**. **The PR error tracks it exactly.**

**`ImpellerRecirculationOh` is `8e-5 · sinh(3.5·α₂³) · D_f² · U₂²` — EXPONENTIAL in the exit swirl
angle.** By `docs/PHYSICS-RULES.md` **rule 6**, a parasitic loss **adds work and no pressure**. So as α₂
grows, the frozen loss set **silently migrates the loss budget out of the pressure-destroying channel
and into the work-adding one.** The consequence is forced:

- pressure is **under**-destroyed ⇒ **PR too HIGH** (HECC +5.79 %, CC3 +20.94 %)
- work is **over**-added ⇒ **ψ too HIGH** (HECC +1.14 %; CC3's model ψ = 0.82 against a *design* 0.60)
- on a **low-swirl, splitter-free** wheel the internal channel stays fat and recirculation is
  negligible ⇒ pressure is **over**-destroyed ⇒ **PR too LOW** (Eckardt −4.57 %)

**One term, exponential in a computed (never measured) angle, explains all three signs.**

### The internal collapse is led by MIXING

| term (% of U₂²) | Eckardt | HECC | CC3 |
|---|---|---|---|
| **mixing** | **3.22 %** | **0.71 %** | **0.49 %** | ⬅ **6.6× collapse** |
| blade loading | 1.80 % | 1.40 % | 1.27 % |
| skin friction | 0.54 % | 1.00 % | 0.41 % |
| clearance | 0.86 % | 0.36 % | 0.19 % |
| incidence | 0.07 % | 0.03 % | 0.12 % |
| **recirculation** | **0.49 %** | **4.85 %** | **7.38 %** | ⬅ **15× explosion** |
| disc friction | 0.23 % | 0.52 % | 0.58 % |

Aungier's mixing loss is driven by `ΔW = 2πD₂·Cu₂ / (Z · L̃)`: **more blades ⇒ smaller ΔW ⇒ less mixing
loss.** The splittered machines carry `Z = 30` against Eckardt's `20`. So **the same two geometric
facts — high exit swirl and a high blade count — simultaneously starve the internal channel and gorge
the parasitic one.** They are not independent failures; they are one failure seen twice.

### This corroborates two results already in the record, by an independent route

- The **parasitic probe** (`docs/paper/00-INDEX.md` §5.2): deleting 90 % of HECC's parasitic work moves
  PR by **0.2 %**. Of course it does — parasitic work cannot move pressure. **The pressure error and the
  work error have different causes, and the pressure error is the real one.**
- **Falsification #4**: ψ needs blockage ≈ 0.09, PR needs ≈ 0.18 — *"the lever is the wrong shape"*,
  because blockage reaches ψ through the parasitic channel. **Same rule-6 asymmetry, third sighting.**

**The 6–7 kJ/kg of "missing internal loss" on HECC was never missing. It was MISFILED — sitting in the
parasitic column, adding work instead of destroying pressure.**

---

## 3. What is NOT claimed

- **This is a hypothesis with three data points, not a proof.** It is written down *now*, before any
  coefficient is touched, so that if it is tested it cannot be presented as a discovery made after the
  fact. **Nothing was tuned. The set stays frozen.**
- **α₂ is a computed output, not a measurement** — `data/coefficients.md` §4 has warned for weeks that
  `sinh(3.5·α₂³)` sits so deep in its exponential region that **a 1° error in α₂ swings the term by
  ~32 %**, and that α₂ is set by slip × backsweep × blockage × Cm₂, *none of which is independently
  validated*. **That warning is now a measured failure across three machines.** The tripwire
  (`alpha2_warn_deg = 70.0`) fires on HECC and CC3 and **not** on Eckardt — exactly the split above.
- **Oh's correlation states no validity range for α₂** (the 70° threshold is our own engineering
  judgement, `# UNVERIFIED`). Running it at 76–78° is running it **outside any fitted range**, which
  `docs/PHYSICS-RULES.md` calls *an error, not an extrapolation*. **We are not entitled to it, and the
  map is what that costs.**

---

## 4. ⚠️ CC3 is CONTAMINATED — its sign is robust, its magnitude is not

CC3 amplifies the trend; **it does not establish it.** HECC and Eckardt both carry **measured** blade
lengths and **alone** produce the 6.48 % → 3.49 % internal collapse. CC3 adds a third point, but with
three untraceable inputs, and they must be stated:

1. **No measured blade lengths.** `l_blade_m = None` ⇒ skin friction, mixing and leakage fall back to
   the **`# UNVERIFIED` Gambini & Vellini closure** (debt D4). **Those are two of the three terms in the
   internal collapse** — so CC3's internal numbers are **partly an artefact of a fallback**, not a
   measurement of the model's physics.
2. **`Z_eff = 30` (naive).** McKain's splitter-at-30 %-chord fact implies **25.5**. The value used
   **overstates solidity by 17.6 %** — reported, not corrected (correcting it needs the untranscribed
   McKain table body).
3. **The target is DIGITIZED from a figure (±1–2 %)** — wider than the entire SCALED-from-HECC
   instrument band (±0.16 %). And per `docs/paper/01-uncertainty.md` **rule 2, a SCALED band can never
   buy a PASS: CC3 can only FAIL or be INCONCLUSIVE. It is never cited as a pass.**
   *(Provenance of `data/cc3/speedline_digitized.csv` **is** established — `data/DIGITIZED_README.md`,
   vector-extracted from Kulkarni Fig. 8, CFD series excluded, calibrated against the independently
   known 4.54 kg/s design flow. The 13 `PR_ts` vaned-config rows are **excluded**: Kulkarni never says
   where that configuration's rating station is — **the LUT failure mode, caught a second time.**)*
4. **The inducer LE blade angle is a LOWER-CONFIDENCE 2-point secant** (45.0° from meridional, hub +
   shroud at 0 → 5 % chord, RMS-interpolated; cross-checked to 1.3° against a narrower window). It is a
   **real geometric derivation** — *not* the circular 56.6° velocity-triangle estimate in
   `geometry.yaml`, which was **rejected** for being backed into from an assumed flow condition. But it
   is **not** HECC's multi-station fit: McKain's Table II is a dense scan, OCR produced garbage, and a
   multi-row least-squares fit could not be trusted without risking misassigned digits. **Said, not
   smoothed over.**

> **⚠️ A correction to this document's own brief.** The CC3 task was written assuming that leaving the
> blade angle `None` would make `ImpellerIncidenceConrad` a harmless phantom, as it once was. **It does
> not: the frozen code now RAISES on a missing blade angle.** The assumption was stale — the term was
> repaired in slice S5e and the brief still described the old behaviour. **The plan was wrong again, and
> about our own code this time.** The fallback that was supposed to be the safe option would have
> crashed the run.

**Its +20.94 % is far outside any of these**, so the *direction* stands. **The number does not.**

**And note what the reconstruction gate found here:** CC3 has **no published axial length at all**, so
`Lz` itself was swept alongside `shape` and `lz_refers_to` — **24 variants, 0.0000 pp spread.** The
model is blind to the entire reconstruction, exactly as on Eckardt (§4 of `22-eckardt-result.md`). That
makes CC3's number **independent of the undetermined flowpath** — and it makes the gate, once again,
**incapable of failing.**

---

## 5. The honest state of the matrix

**Three machines ran. Three were cancelled — every one of them for the same reason.**

| | our summary said | **the source said** |
|---|---|---|
| **LSCC** | measured PR 1.17 ± 0.042 % | **"Estimated"** — a design prediction |
| **Eckardt** | measured PR 2.683 | **1969 Daimler-Benz design-code output** *(but Table 6.1 IS measured ⇒ it ran)* |
| **LUT** | measured PR_tt 2.34, impeller in isolation | **total-to-STATIC, past a VOLUTE** |
| **CC3** | measured PR_tt 4.0, ψ 0.60 | **"TABLE 1.—DESIGN REQUIREMENTS"**, and the efficiency cell reads **"≥ 86"** — *you cannot measure "≥ 86 %"* |
| **Eckardt A** | backsweep axis | **no measured data in any held source** |

**Five machines. Five times, the number this project called "measured" was not.** Not one was caught by
a test, a review, or a plan — **only by opening the source and reading the caption.** *Verify against
the source, not against our own summary — and the summary was ours.*

**Consequences for the matrix, stated plainly:**
- the **backsweep axis is unmeasurable** (Eckardt A, LUT and CC3-vs-HECC all fail to isolate it);
- the **splitters-at-low-Mach cell is empty** (it was LUT's, and LUT is gone);
- **n = 3.** `21-prereg.md` §4 requires ≥ 4 runs before a *shape* verdict (BIAS/SLOPE/SCATTER) may be
  declared. **No shape verdict is declared.** H_doctrine needs only a sign disagreement, and it has one.

---

## 6. The next experiment — pre-registered here, NOT performed

**If the recirculation split is the cause, then removing that one term's α₂ dependence should move all
three machines TOWARD their measurements, in three different directions, at once.** No other single
change can do that — which is what makes it a test rather than a fit.

**Falsifiable prediction, recorded before the run:** replacing `sinh(3.5·α₂³)` with any α₂-bounded form
will (a) *raise* Eckardt's PR toward its measurement, (b) *lower* HECC's and CC3's, and (c) do it
**without any per-machine coefficient.** If it does not — if it needs a different coefficient on each
machine — **the doctrine is falsified more deeply than reported here**, and that is the result.

⚠️ **This requires CHANGING A FROZEN COEFFICIENT, which by construction FAILS CI and INVALIDATES the
pre-registration** (`21-prereg.md` §0, §7). **That is the correct behaviour, not an obstacle.** It must
be done as an explicitly re-declared, newly pre-registered experiment with a new ledger blob — **never
as a quiet edit that makes a case go green.**

**A coefficient changed to rescue a case has hidden something, not fixed it.**
