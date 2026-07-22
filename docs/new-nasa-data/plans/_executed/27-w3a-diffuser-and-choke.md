# 27 — W3a · Validating the vaned-diffuser losses and the choke mechanism

**Date:** 2026-07-22
**Branch:** `feat/nasa-hecc`
**Status:** PLAN — not started. **Pre-registration NOT yet signed** (§3).
**Adds to:** `plans/README.md` §"Beyond P6". **Supersedes nothing.**
**Sibling plan:** `28-w3b-slip-recommendation.md` — the slip-factor half, **independent of this one.**
**New sources admitted:** Hong, Ban & Qi (2019); Kurz et al. (2013); Dixon & Hall 7th ed. §7.11–7.13.

> **For agentic workers:** REQUIRED SUB-SKILL — `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. **Task order is binding:** A0 → A1 → A2 (instrument) →
> **SIGN §3** → A3/A4 (validate) → A5 (conditional). Do not start A3 before the prereg is signed.

**Goal.** Validate the **vaned-diffuser losses** and the **choke mechanism** against measurements
the archive already contains and the model does not read. Not to close the residual — to find out
what the residual *is*, using instruments rather than correlations.

**Why this is split from the slip work.** Different data (NASA archive vs Dixon/Eckardt), different
component (stationary diffuser vs rotor slip), different question (is the loss right? vs which slip
model where?). They share no task and no gate. **Neither blocks the other; they may run in parallel.**

**Tech stack.** Python 3.9+, `uv`, pytest. **No new dependencies.**

---

> ### 🛑 THIS IS A VALIDATION WAVE. IT ADDS INSTRUMENTS, NOT PHYSICS.
> `inputs/12-station-map.md` lists four measured planes as "available — not wired", two of which
> isolate the component this wave is about. **Wiring a measurement adds no coefficient, so it
> cannot be tuned.** That is why instruments come first.
>
> ### 🛑 NO COEFFICIENT IS CREATED, CHANGED, OR FITTED IN A0 THROUGH A4.
> If those tasks produce a diff to `data/coefficients.md` §10 or a new `FROZEN` key, something has
> gone wrong — stop and re-read this box.

---

> ## 🛑 §0.1 — WHAT "WE VALIDATED THE MODEL" CAN AND CANNOT MEAN HERE
>
> This wave was requested partly in the hope it might let the v2 papers say the model is validated.
> **That sentence is not available from W3a, and the plan is built so nobody can drift into writing
> it.** v2 makes a claim W3a does not test:
>
> | claim | scope | can W3a change it? |
> |---|---|---|
> | **The falsification** — signed stage-PR errors on Eckardt/HECC/CC3 share no sign; the residual is structural; the confound (machine class / Mach / loading / Aungier range) is unbreakable | **three machines, design point** | **NO.** M4 is terminal (`findings/23`); no fourth machine. W3a adds none. |
> | **O1** — residual localised downstream of station 3 (diffuser + bend + EGV, as a **bucket**) | **one machine, component split** | **YES** — `P06` splits that bucket for the first time. |
> | **The 70 % droop** — the model's speedline does not turn over | **one machine, off-design shape** | **YES** — the 96-tap Cp array tests it directly. |
>
> **The best honest outcome is component-level validation that REFINES the falsification** — e.g.
> *"the vaned-diffuser Cp matches measurement across the flow sweep; the residual is in the EGV"*.
> That is a materially stronger paper than the one now drafted, and a real result. **It is not "the
> model is validated."** A component validating does not validate the stage, and one machine's
> off-design shape says nothing about a three-machine sign split.
>
> **Pre-committed, so it cannot be renegotiated later:** *no combination of W3a outcomes licenses
> removing or softening the falsification claim in `docs/paper/v2/`.* W3a may **relocate**,
> **sharpen**, or **partially retract O1**, and nothing more. If a result appears to justify more,
> stop and re-read `plans/03` §4:
>
> > **A model that matches after four input changes, each of whose sign we could predict in
> > advance, has not been validated. It has been fitted through a side channel.**

---

## 0. Where this sits

**"Wave" is new vocabulary in this tree** (grep-verified: no doc under `docs/` uses it). Defined
here against existing terms (phase `P0…P6`, sub-phase, Step, Task):

| this doc says | means, in existing vocabulary | state |
|---|---|---|
| **W1** | the HECC archive campaign, phases **P0 → P6** | ✅ closed |
| **W2** | "Beyond P6": M4 fourth machine → archive v1 → write v2 | ✅ closed — M4 terminal, v2 drafted |
| **W3a** | **this doc** — diffuser losses + choke mechanism | ▶ planned |
| **W3b** | `28-w3b-slip-recommendation.md` — slip factor | ▶ planned, independent |

### What W1/W2 established that W3a must not re-derive
- **O1** — residual localised **downstream of station 3**, i.e. to {diffuser + bend + EGV} as a
  **bucket** (`findings/11`). **A2.1 splits that bucket.**
- **The 90° bend leg is within ±1.1 %** (`findings/24`).
- **M4 is terminal.** No fourth machine. **W3a must not claim the confound is broken.**

---

## 1. The questions

1. **Losses** — *Does the modelled vaned diffuser reproduce the **measured** static-pressure
   recovery through the vanes across the flow sweep? If not, where in the passage does it diverge,
   and in which direction?*
2. **Choking** — *Does the model choke on the **right component** at the **right flow**, at each
   speed?* Hong (2019): *"choking is more likely to occur in the diffuser at low and middle speed
   lines, while … in the impeller inlet at high speed lines."* A falsifiable statement about 70 %.

### 🟡 The motivating mechanisms are EXPLORATORY; their numbers are NOT reproduced here
From an **untracked scratchpad run**. Per CLAUDE.md and `plans/README.md`, **this plan states
mechanisms, not magnitudes.** A0.1 promotes that run into a tracked driver; numbers land in
`findings/29`. To be **confirmed or refuted** by A0.2:

- **M1 — the dominant diffuser loss runs backwards.** Blade loading (Lieblein `Df`) **falls** as
  flow rises: `Df = 1 − V₄/V₃ + (Vt₃−Vt₄)/(2σV₃)`, V₃ pinned, V₄ rising. Largest term at low flow,
  so its decline cancels the terms that grow ⇒ **whole diffuser loss flat** across the sweep.
- **M2 — the diffuser exit angle is frozen.** `_Cascade.exit_flow_angle_deg` (`diffusion.py:412`)
  = β_te + Carter's δ: **metal angles, chord, pitch only — no flow dependence.** The row cannot
  unload; the freeze propagates to EGV incidence.
- **M3 — the choke-onset term fires but stays linear.** `x = 10(1.1 − A_th/A*)` goes positive at
  70 % but never reaches the `x⁷` branch (parity at `x = 0.05^(1/6)`).
- **M4 — LE incidence responds, but incidence stays small.** The vaneless space holds the swirl
  angle nearly constant, so `sin²|i|` cannot carry the droop **at any coefficient.**
- **M5 — `Df ≈ 1` across the 70 % line**, far outside Lieblein's fitted range (< 0.6), where
  **magnitude and sign of derivative are both unwarranted** — an *error, not an extrapolation*
  (`DO-NOT-FIT.md` rule 7); a **stated-limit** problem, not a coefficient problem.

> ⚠️ **M1 + M2 are the structural claim:** the modelled vaned diffuser has **no flow-responsive
> degree of freedom that grows toward choke.** That cannot be fixed by changing a coefficient, and
> **any coefficient change that appears to fix it is fitting.** A3 tests this against the measured
> recovery profile — the only way to distinguish a structural defect from an artifact of stage closure.

---

## Global constraints
- **SI internally**; convert at the I/O boundary, never inline in a formula.
- **Angles in radians internally**; degrees only at the user-facing edge.
- **Never hand-type a number.** Every value read from a source or computed by a solve.
- **One coefficient set. All machines. No per-machine retuning.**
- **No coefficient created or changed in A0…A4.**
- **Train/test separation declared in advance** (§3.5).
- **`turbodesign/` (upstream, non-centrifugal) untouched. Zero lines.** Verify
  `git diff --stat turbodesign/` shows only `turbodesign/centrifugal/` before every commit.
- **Scope ruff:** `uv run ruff format my_scripts tests && uv run ruff check --fix my_scripts tests`.
  **Never `ruff format .`.**
- The physics-guard hook's `LossType.Enthalpy` warning is a property of upstream. **Ignore it.**
- **Rule 5:** choke is on the **meridional** Mach number — criteria on `Ma_m` or a throat-referenced
  capacity, **never on the absolute Mach.**
- **Rule 8:** no slip model in the vaned diffuser.

---

## 2. Architecture

```
  A0 │ speedline_anatomy.py — tracked per-mechanism ledger + guard      │ the instrument
  A1 │ source discipline · Kurz/Hong shelved · Dixon diffuser data      │
  A2 │ WIRE FOUR AVAILABLE PLANES  (adds NO coefficient)                │
     │  2.1 P06 EGV-LE total        → splits diffuser+bend from EGV  VANED
     │  2.2 ~96-tap diffuser statics → measured Cp recovery profile  VANED
     │  2.3 impeller-exit total     → isolates impeller at r₂    ⚠ VANELESS
     │  2.4 impeller-TE static P2400–06                              VANED
     └────────────────────────┬────────────────────────────────────────┘
            ┌─────────────────┴─────────────────┐
            │  §3  PRE-REGISTRATION — SIGNED    │
            └─────────────────┬─────────────────┘
        ┌─────────────────────┴─────────────────────┐
     A3 │ DIFFUSER LOSSES              A4 │ CHOKING
        │ modelled vs measured Cp         │ Dixon 7.57/7.59/7.61 capacity
        │ profile over the flow sweep     │ vs measured max flow per speed;
        │ + P06 diffuser/EGV split        │ Hong's element-switch claim
        └─────────────────────────────────┴──────────────────────────┘
     A5 │ CONDITIONAL — new physics ONLY if a measured gap survives §3 │
```

### 🛑 [2a] THE INSTRUMENT CONTRACT
Every driver **emits a ledger and nothing else** — no threshold, no verdict, no pass/fail.
Decisions are made in §3's outcome tables against numbers the drivers printed.
**A driver that decides is a driver that can be tuned until it decides correctly.**

### 🛑 [2b] THE CONFIG-FAMILY CONTRACT — vaned and vaneless are NOT the same machine
`12-station-map.md`: *"Impeller exit TOTAL exists only on the vaneless build; the vaned build has
TE static only."* Therefore:
- **Residuals are never pooled across families.** Every table, figure and finding labels rows
  `VANED` or `VANELESS`.
- **A2.3 is a CONTROL, not part of the diffuser argument** — it answers "is the impeller channel
  clean?" independently, so a diffuser conclusion is not silently carrying an impeller error.
- If the families disagree about the impeller, **that disagreement is a finding**, reported, not averaged.

### 🛑 [2c] THE CAPACITY/LOSS CONTRACT
**A4 is capacity, not loss.** Dixon Eqs. (7.57)/(7.59)/(7.60)/(7.61) give a **choking mass flow**,
not a `Δh`. Wiring a capacity into a `Δh` channel is the same class of error as lumping parasitic
into internal (rule 6). A4 may set/bound where a speedline terminates and report `ṁ/ṁ_choke` per
component. It may **not** invent a `Δh` from a capacity.

### ⚠️ [2d] WHAT THE MEASUREMENTS CANNOT DO — state in every finding
- **Station 3 is pressure-only.** `T03` is derived — no station-3 temperature tap; `TTR30`/`ETA30`
  inherit that. **Diffuser validation is a P₀-destruction validation, not an energy balance.**
- **The model is meanline** — one averaged state per plane. Dense tap arrays validate **endpoints**;
  their **scatter is distortion the meanline cannot reproduce by construction**, not model error.
- **`stage_states[1]` doubles as diffuser-TE and EGV-LE** (the bend has no solve station). When
  validating `P06`, state that **the bend is folded into the diffuser side of the split.**

---

## 3. Pre-registration

> ### 🛑 STATUS: **NOT SIGNED.** Signed between A2 and A3.
> A0/A1/A2 are **deliberately un-pre-registered**, on the P2a precedent: *"P2a builds the
> instrument. Running it against the archive as evidence is P3, and P3 is gated on a prereg."*
> **Anything produced before signing wears the 🟡 EXPLORATORY banner** (copied from `findings/26`),
> in the abstract and at the section opener — **not in a footnote.**
>
> ⚠️ **Honesty disclosure, required at signing.** M1–M5 will already have been observed on HECC
> 70 % data. **The A3 predictions are NOT blind w.r.t. the direction of the HECC discrepancy.**
> They are blind w.r.t. *magnitude*, blind w.r.t. *where in the passage* the divergence sits
> (nobody has looked at the 96-tap array), and blind w.r.t. *Eckardt and CC3 entirely*. Say so in
> those words. **Signing does not launder a sighted prediction into a blind one.**

### 3.1 What must be declared before A3 runs
1. A dated **STATUS blockquote** naming blind vs sighted legs.
2. Any run already performed, disclosed as an **honesty correction**.
3. **Gate status** for every gate in §5, ✅/🛑, with a pointer to its adjudication.
4. Per track: question, **hard limits up front**, committed prediction, pre-committed outcome table.
5. **Train/test separation** (§3.5).
6. **Withdrawal wording** (§3.6).
7. **The acceptance band, declared before the comparison** — including how the 2013/2014 campaign
   spread enters it (gate G5). **A band chosen after seeing the scatter is not a band.**

### 3.2 Pre-committed outcomes — A3, the diffuser losses

| # | outcome | meaning | changes the paper? |
|---|---|---|---|
| **V1** | Measured Cp profile matches the model within the declared band across the sweep | **The modelled diffuser losses are VALIDATED at component level.** M1/M2 are artifacts of stage closure, not defects. Residual is elsewhere | **Yes** — O1 wrong as stated, corrected |
| **V2** | Model **over-recovers at high flow** — keeps diffusing where the rig does not | **M1/M2 CONFIRMED against measurement.** The hole is named *and located* | **Yes** — headline |
| **V3** | Agreement at low flow, divergence beyond a specific chordwise station | Localises the defect **inside the passage** — the sharpest result available | **Yes** — headline, strongest form |
| **V4** | `P06` shows the residual is in the **EGV**, not the diffuser | **O1 REFUTED BY OUR OWN INSTRUMENT.** Reported loudly; papers corrected | **Yes** — retraction, struck not deleted |
| **V5** | Tap scatter too large for a meaningful meanline comparison | The instrument does not support the question — an instrument limit, **not** agreement | **Yes** — a documented limit |

> ### 🛑 V1 AND V4 REFUTE OUR OWN PUBLISHED FINDING. THEY ARE LIVE.
> O1 came from a **stage-level** split with diffuser and EGV lumped. `P06` is the first instrument
> that can separate them. **If it says EGV, we say EGV** — struck-not-deleted, with the weight O1
> was given. `plans/03` §3: *"If HECC crosses zero, we report it."*
> **V1 does NOT license "the model is validated"** — see §0.1.

### 3.3 Pre-committed outcomes — A4, choking

| # | outcome | meaning | changes the paper? |
|---|---|---|---|
| **K1** | Limiting component switches diffuser→inducer with speed **as Hong predicts**, capacity matches measured max flow within band, all three machines | **Choke mechanism validated**; element identity right | **Yes** |
| **K2** | Element identity right, magnitude outside band | Right mechanism, wrong scaling — likely the stagnation reference (G1) | **Yes** |
| **K3** | Model picks the **wrong limiting element** at low speed | **A structural error, located.** Explains why the modelled line does not terminate where the rig's does | **Yes** — headline |
| **K4** | The measured last point is **not a choke** (throttle limit, stress, instability) | **The observable is invalid**; comparison not made at that speed | **Yes** — documented limit |

> **K4 is not a technicality.** A speedline's last recorded point is where the *test* stopped, not
> necessarily where the *machine* choked. **A4.1 establishes which, from the archive's own
> documentation, before any capacity number is compared to it.**

### 3.4 A5 (conditional) — the gate that keeps this a validation wave
**A5 does not run unless A3 returns V2 or V3** — unless a **measured** gap survives.
`DO-NOT-FIT.md` rule 9, added in A1.4, forbids by name: a negative-incidence multiplier, an
`f_inc` asymmetry, a `Df` exponent, a blockage growth law, a "separation onset" coefficient, or a
flow-dependent Carter `m` — **whose value is chosen because it makes the 70 % line droop.** If M1's
backwards-running `Df` is corrected, the correction comes from a source that published it, **not
from the residual it would close.**

**"No published law exists at `Df ≈ 1`" remains an acceptable, publishable, terminal outcome.**

### 3.5 Train/test separation — declared in advance
- **No coefficient is fitted in A0…A4.** If that holds, all machines remain test machines.
- **If A5 fires and any coefficient is fitted on HECC**, HECC **leaves the sign-split test set
  permanently**; Eckardt + CC3 carry the claim. `plans/06` §6 rule 2: *"Undeclared, this is the
  thing that looks like fraud in review."*
- **HECC 70 % is the diagnosis line.** Any choice informed by it makes 70 % **training data**;
  confirming evidence must then come from other speed lines and from Eckardt/CC3. **Declare which
  lines were looked at, per track.**

### 3.6 Pre-committed withdrawal wording
> *The vaned-diffuser residual was closed on HECC by a model whose coefficients did not transfer.
> This is a per-machine fit, not a validation. The sign-split claim is withdrawn to whatever
> survives on the machines that were not used to choose it.*

---

## 4. Tasks — strictly sequential

### 🛑 Task A0.1 — Promote the diagnosis to a tracked, reproducible driver
**Why.** The mechanisms in §1 came from an **untracked scratchpad script**. Under this project's
rules that is not evidence.

**Files** — Create `my_scripts/speedline_anatomy.py`, `tests/validation/test_speedline_anatomy.py`,
`findings/29-w3a-diagnosis.md` (🟡 EXPLORATORY banner).
**Interfaces** — Consumes `hecc_cases.read_map_rows`, `hecc_campaign._solve`. Produces
`ledger(speed_frac, config) -> list[RowLedger]`: per-component/per-mechanism `Δh`,
internal/parasitic split, σ, per-station flow and metal angles, `Ma_m` and absolute `M`, and
`ṁ / ṁ_choke` per candidate choking element.

- [ ] **Step 1: Write the failing guard test.** (a) every row `DFLAG = 1`; (b) rows
      **campaign-segmented** — `UFLAG` is the campaign label, **never** a settling flag (rule 7b);
      (c) per-mechanism `Δh` reconciles to the solver's total to `1e-9` relative — *a ledger that
      does not close is re-deriving, not reporting*; (d) internal/parasitic split preserved;
      (e) rows labelled by **config family** (contract [2b]).
- [ ] **Step 2: Run and watch it fail.** Expected: `ModuleNotFoundError`.
- [ ] **Step 3: Implement.** Read-only w.r.t. `turbodesign/`. **No thresholds, no verdicts.**
- [ ] **Step 4: Run** — green.
- [ ] **Step 5: Regenerate `findings/29` from the driver.** Every number generated.
- [ ] **Step 6: Report the campaign spread explicitly** — where two rows share a corrected flow
      across 2013/2014, **quote both, segmented.** *A residual quoted across an 18-month rebuild is
      not a residual.*
- [ ] **Step 7: Commit.**
```bash
git diff --stat turbodesign/    # ONLY turbodesign/centrifugal/, or nothing
git add -f my_scripts/speedline_anatomy.py tests/validation/test_speedline_anatomy.py \
           docs/new-nasa-data/findings/29-w3a-diagnosis.md
git commit -m "instrument(w3a): tracked per-mechanism speedline ledger

The 70% droop diagnosis existed only in an untracked scratchpad run. A
diagnosis that cannot be regenerated is not evidence. The ledger records;
it does not decide."
```

### Task A0.2 — Confirm or refute M1–M5
- [ ] Record ✅ CONFIRMED / ❌ REFUTED / 🟡 PARTIAL per mechanism, with generated numbers.
- [ ] **If M1 or M2 is refuted, STOP and re-plan.** They are the structural premise of A3.
- [ ] Re-check `findings/25` §6.4's pressure-derivative explanation **at 70 %** — its sign may
      reverse. If so, correct struck-not-deleted.

---

### Task A1 — Source discipline
- [ ] **A1.1 — Shelve Hong 2019 and Kurz 2013 properly.** Move into the tracked layout, add rows to
      `my_scripts/sources_manifest.py`, regenerate, confirm `test_sources_manifest.py` green.
      **Held-ness is computed from the filesystem; extractability checked separately.
      A shelf is not a search.**
- [ ] **A1.2 — Record the Hong/Dixon citation hazard.** **Hong 2019 attributes a polytropic
      `n = 1.5` to "Dixon and Hall".** Dixon & Hall use **`γ` and isentropic assumptions
      throughout**; the only irreversibility is a lumped `η_i` in Eq. (7.61). **The `n` is Hong's
      generalisation, not Dixon's.** Cite it as Hong's, or not at all.
- [ ] **A1.3 — Harvest Dixon's DIFFUSER data**, marked `PROXY (digitised figure)` with a stated
      read uncertainty where it comes from a plot:
      - **Figs. 7.25 / 7.27** — Kline–Abbott–Fox (2D) and Sovran–Klomp (conical) measured `Cp`,
        `η_D`, `ω̄`. ⚠️ **Straight/conical diffusers, NOT radial vaned.** **Bound and sanity
        reference only** — *"a 2D diffuser chart is not a radial cascade"* must appear wherever it
        is cited. **Do not score the vaned diffuser against it.**
      - **Fig. 7.9 (p. 279)** — Sovran–Klomp 2D stall-regime map. Same caveat; useful only to ask
        whether our diffuser geometry sits in "large transitory stall" territory at all.
      - **Examples 7.5 (pp. 306–308) / 7.6 (p. 309)** — worked diffuser examples ⇒ unit tests.
        ⚠️ Ex. 7.5 prints `C_p = 1050` in the arithmetic while stating 1005; **the printed results
        match 1005.**
      - **🛑 Appendix B — "preliminary design of a centrifugal compressor for a turbocharger" — is
        referenced (p. 311) but NOT in our extract.** Obtain it (gate G9): a fully worked
        centrifugal design is exactly the end-to-end oracle this library lacks.
- [ ] **A1.4 — Append `DO-NOT-FIT.md` rule 9.** Name the forbidden knobs of §3.4.

---

### 🛑 Task A2 — Wire the four available planes (adds NO coefficient)
Each sub-task extends `12-station-map.md`'s "wired?" column and adds a guard test asserting the
channel is read from the archive's own `*_metaData.csv` dictionary, **never a hard-coded list.**

- [ ] **A2.1 — `P06`, EGV-LE total. `VANED`. THE ONE THAT SPLITS THE BUCKET.**
      Model `stage_states[1].P0` vs rig `P06`. Separates {diffuser + bend} from {EGV}, turning O1
      from "downstream of station 3" into a named component. **State that the bend is folded into
      the diffuser side** (contract [2d]).
- [ ] **A2.2 — the ~96-tap diffuser static array. `VANED`. THE Cp INSTRUMENT.**
      Model `stage_states[0].P` / `stage_states[1].P` vs the measured hub+shroud recovery profile.
      **The direct test of the diffuser losses.** Reduce to a *measured Cp* per operating point;
      report tap scatter as a distortion band, **not** model error. Emit **across the whole 70 %
      flow sweep** — the claim under test (M1) is about how loss changes *with flow*.
- [ ] **A2.3 — impeller-exit total. ⚠️ `VANELESS` BUILD ONLY. A CONTROL.**
      Model `impeller_te.P0`/`P0R` vs `P3011–3024`/`PMV101–205`. Validates the impeller *in
      isolation at r₂*. **Contract [2b] binds.**
- [ ] **A2.4 — impeller-TE static `P2400–06`. `VANED`.** Model `impeller_te.P` vs the 7 TE shroud
      statics — the vaned build's only impeller-exit instrument, and the bridge that lets A2.3's
      vaneless control speak to the vaned configuration.
- [ ] **A2.5 — Update `inputs/12-station-map.md`**, struck-not-deleted. Commit.

**🛑 SIGN THE PRE-REGISTRATION (§3) HERE. Nothing below runs before it is signed and committed.**

---

### Task A3 — Validate the vaned-diffuser losses
- [ ] Score modelled vs measured Cp recovery across the 70 % sweep and the other speed lines,
      **campaign-segmented** (G5).
- [ ] Score the `P06` split — how much of bucket B is diffuser+bend, how much EGV.
- [ ] Run the same comparison on Eckardt and CC3 wherever their data supports it, **same
      coefficient set**. Where it does not, **say so** rather than quietly reporting HECC alone.
- [ ] **Adjudicate against §3.2 V1–V5**, reporting V1/V4 with the same weight as V2/V3.
- [ ] Write `findings/30-w3a-diffuser-validation.md`. Commit.

### Task A4 — Validate the choke mechanism
- [ ] **A4.1 — 🛑 FIRST: establish what the last point of each speedline IS** (choke vs test-stop),
      from the archive's own documentation. **If not a choke, K4 fires** and no capacity comparison
      is made at that speed.
- [ ] **A4.2 — 🛑 GATE G1: read Kovář et al. 2021 Eqs. (19)–(21).** The diffuser's reuse of
      Aungier's choke constants is flagged `undocumented` (`coefficients.py:180-184`); `findings/25`
      T2 asks whether a stagnation-referenced `A*` is valid **at a stationary row.** **Read, not
      held.** If unobtainable → **reported gap**, and A4 proceeds on Dixon's Eqs.
      (7.57)/(7.60)/(7.61), which *are* held and read.
- [ ] **A4.3 — Implement capacity functions** in `turbodesign/centrifugal/choke.py` — **capacity
      only, no `Δh`** (contract [2c]); page and equation number per docstring. Tests: (a) Eq. (7.57)
      reduces to the standard critical-area relation; (b) **Eq. (7.59) capacity RISES with `U`** and
      reduces to (7.57) at `U = 0`; (c) Eq. (7.61) varies with `U₂` as printed; (d) **frame
      discipline** — (7.59) is on the **relative** velocity via rothalpy `I`, (7.57)/(7.60) on the
      absolute; a test that fails if frames are swapped.
      ⚠️ **Dixon supplies NO worked numerical example for choking** (§7.13 ends at Eq. 7.61; no
      end-of-chapter problem exercises it). Say so in the module docstring; build tests from
      analytic limits and monotonicity. **Do not invent a worked example.**
- [ ] **A4.4 — Wire into the ledger as MARGIN ONLY** (`ṁ/ṁ_choke` per component per row per speed).
      **Changes no solve.** Assert not dead: margins must vary across the sweep and rank components
      differently at 70 % than at 100 %.
- [ ] **A4.5 — Test Hong's claim directly:** does the *identity of the limiting component* switch
      diffuser→inducer with speed, at published coefficients, on all three machines?
      Adjudicate against K1–K4.
- [ ] Write `findings/31-w3a-choke-validation.md`. Commit.

---

### Task A5 — CONDITIONAL: new physics, only if a measured gap survives
> **🛑 RUNS ONLY IF A3 RETURNED V2 OR V3.** Otherwise skip to A6 and record that it was skipped and
> why. **Skipping this task is a good outcome, not an incomplete wave.**

- [ ] **A5.1 — Search for a primary source** with M4-1's gates: publishes a coefficient; states a
      fitted range **including** this operating point; supplies a worked example or tabulated data
      we can reproduce. Candidates (from Hong's reference list, none currently held): Tamaki et al.
      (1999); Casey & Rusch (2014); Japikse (1990); Galvas (NASA TN D-7487); Rodgers (2005).
- [ ] **A5.2 — 🛑 GATE G2. The gate does not move for a candidate.** Close-but-failing is a **FAIL**
      (`findings/21` precedent).
- [ ] **A5.3 — If G2 fails (likely): write the gap, and write it hard.** State the magnitude of
      extra loss required, **where in the passage it must act** (now known from A2.2), why each
      existing channel structurally cannot supply it (M1–M5), and that no published correlation
      covers this range.

### Task A6 — Full suite green
- [ ] `uv run pytest -q` — no new skips, no new xfails; **a guard that does not run is not a guard.**
- [ ] `uv run python my_scripts/current_numbers.py`; `test_paper_numbers` green.
- [ ] `uv run python my_scripts/sources_manifest.py`; `test_sources_manifest` green.
- [ ] `test_frozen_coefficients.py` green: no drift, no undocumented knob, no phantom ledger row,
      no unread frozen key, **no bare numeric literal** in a physics module.
- [ ] **Confirm `data/coefficients.md` §10 UNCHANGED** unless A5 fired.
- [ ] `git diff --stat turbodesign/` shows **only** `turbodesign/centrifugal/`.
- [ ] `uv run ruff format my_scripts tests && uv run ruff check --fix my_scripts tests`

### Task A7 — Adjudication and the paper decision
- [ ] Write `findings/32-w3a-adjudication.md`: per track, which pre-committed outcome fired.
- [ ] **Re-read §0.1 before touching `docs/paper/v2/`.** W3a may **relocate, sharpen, or partially
      retract O1** — nothing more. If a result appears to justify more, **stop** and open a new wave
      with a new pre-registration.
- [ ] **If O1 was refined or refuted, the papers change materially.** Correct struck-not-deleted;
      **regenerate every macro, never edit.**
- [ ] **Nothing outward-facing ships without explicit approval.** Show the diff and the body first.

---

## 5. Open gates

| gate | question | blocks | verdict |
|---|---|---|---|
| **G1** | Is Kovář et al. 2021 Eqs. (19)–(21) **read**, and is a stagnation-referenced `A*` valid at a stationary row? | A4.3 | 🛑 open |
| **G2** | Does a **published** vaned-diffuser off-design loss law exist with a fitted range covering `Df ≈ 1`? | A5 | 🛑 open — conditional |
| **G5** | Are the 70 % high-flow rows reproducible **within** each campaign, given the 2013/2014 spread? | A0.1, all scoring | 🛑 open |
| **G6** | Is the last point of each speedline a **choke** or a test-stop? (**K4**) | A4.1 | 🛑 open |
| **G7** | Does the vaneless-build impeller control agree with the vaned build at `P2400–06`? | A2.3/2.4 | 🛑 open |
| **G9** | Can Dixon **Appendix B** (worked turbocharger centrifugal design) be obtained? | end-to-end oracle | 🛑 open |
| **G10** | Do the ~96 diffuser taps reduce to a meanline-comparable Cp, or is scatter too large? (**V5**) | A2.2 | 🛑 open |

---

## 6. The rules this wave runs under
1. **One coefficient set. All machines. No per-machine retuning.**
2. **Train/test separation declared in advance.** Either train or test, never both.
3. **Inputs before coefficients.** **This wave is that rule executed:** wire the measurements
   before touching physics.
4. **Sensitivity probes locate; they never adopt.**
5. **Every number regenerated, never recalled.**
6. **A null is a result.** V1, V5, K4 and a skipped A5 are written up with full weight.
7. **A correlation outside its fitted range is an error, not an extrapolation.**
8. **A shelf is not a search.** G1, G2, G9 are **read/obtain** gates, not possession gates.
9. **Config families are never pooled.** `VANED` / `VANELESS` labelled at row level.
10. **A digitised figure is a PROXY, never a table.**

---

## 7. What this wave deliberately does NOT do
- **It does not reopen the sign-split or claim to break the confound.** M4 is terminal.
- **It does not soften the falsification claim in `docs/paper/v2/`** (§0.1).
- **It does not touch upstream `turbodesign/`.**
- **It does not create or change a coefficient in A0…A4.**
- **It does not apply a slip model to the vaned diffuser** (rule 8).
- **It does not score the radial vaned diffuser against a 2D/conical diffuser chart.**
- **It does not invent a loss to close the gap.** If no published law exists, the gap is the deliverable.
- **It does not pool vaned and vaneless residuals**, or treat tap scatter as model error.
- **It does not touch the slip factor** — that is `28-w3b-slip-recommendation.md`.

---

## Fire-prompts

### ▶ Start / resume W3a — paste into a clean session
```
Branch feat/nasa-hecc, repo turbo-design. Read CLAUDE.md, then
docs/new-nasa-data/plans/_executed/27-w3a-diffuser-and-choke.md IN FULL (especially §0.1), then
docs/new-nasa-data/inputs/12-station-map.md, docs/DO-NOT-FIT.md, and
docs/new-nasa-data/findings/{11,24,25,26}.

W2 is terminal (M4 closed at findings/23; v2 papers drafted). W3a is a VALIDATION wave with
two tracks: diffuser losses (96-tap Cp array) and choking (Dixon capacity vs measured max
flow). It adds instruments, not physics. The slip half is a separate, independent plan
(28-w3b) — do not do slip work here.

Your next action is Task A0.1: promote the untracked 70%-speedline diagnosis into a tracked
driver my_scripts/speedline_anatomy.py plus a guard test, and regenerate findings/29 from
it. The driver RECORDS; it contains no threshold and no verdict.

Hard rules: never type a number — quote the generator. One coefficient set, all machines.
NO coefficient is created or changed in A0 through A4. VANED and VANELESS rows are never
pooled. git diff --stat turbodesign/ must show only turbodesign/centrifugal/. Never
`ruff format .`. The pre-registration in §3 is NOT signed — A3/A4 do not run until it is.

§0.1 IS BINDING: W3a cannot produce "the model is validated". It can relocate, sharpen or
partially retract O1, and nothing more. V1 and V4 (our own O1 refuted) are live outcomes.

STOP and show me before: signing the prereg, adding any FROZEN coefficient, or committing.
When A2 completes, emit the fire-prompt for the pre-registration.
```

### ▶ When W3a reaches its terminal state → hand off to the papers
```
W3a is terminal. Read findings/32-w3a-adjudication.md, §0.1 of plans/27, and
docs/paper/PAPERS-V2-PLAN.md. O1 is a headline finding in both v2 papers — if W3a refined or
refuted it, the correction is struck-not-deleted and EVERY macro regenerates via
my_scripts/current_numbers.py, never edited. The falsification claim itself does not move.
If A5 was skipped because no measured gap survived, say so explicitly — a validation wave
that added no physics is a result, not an incomplete one.
Show the diff and the body before anything ships.
```
