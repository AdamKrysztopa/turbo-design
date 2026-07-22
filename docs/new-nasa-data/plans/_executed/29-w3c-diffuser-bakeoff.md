# 29 — W3c · The vaned-diffuser BAKE-OFF: selection among published models

**Date:** 2026-07-22
**Branch:** `feat/nasa-hecc`
**Status:** PLAN — not started. **Pre-registration NOT signed** (§4).
**Follows:** `27-w3a-diffuser-and-choke.md` (A0 and A2.2 are DONE — see §1).
**Sibling:** `28-w3b-slip-recommendation.md` — independent, unaffected.
**Required skill:** **`model-bakeoff`** (`.claude/skills/model-bakeoff/SKILL.md`). Read it first.

> ### WHY THIS PLAN EXISTS — a methodological correction, made by the maintainer
> W3a was built to *score one frozen model against a measurement*. That is the data-science
> definition of validation, and applied to a **first-shot** model it can only ever return
> "the first shot was wrong" — which we already knew.
>
> **The engineering definition is model SELECTION:** implement the published alternatives,
> find which actually works against a component-level measurement, then show the choice
> survives on machines and settings that did not pick it.
>
> The project's anti-overfitting doctrine had been applied so broadly that it forbade
> *selection among published models* as well as *coefficient tuning*. **Those are not the
> same act**, and conflating them is why the map never moved. See `model-bakeoff` §0.

---

## 1. What W3a already established — do NOT re-derive

**A0.1 (done, tracked):** `my_scripts/speedline_anatomy.py` + `tests/validation/test_speedline_anatomy.py`
(17 tests). Per-mechanism ledger, closing on the solver's own `P0` bit-for-bit.
Finding: `findings/29-w3a-diagnosis.md`.

**A0.2 (done):** M2, M3, M4, M5 **CONFIRMED**; **M1 PARTIAL — its structural clause REFUTED.**
The diffuser's internal loss is *not* flat: it falls to a minimum at φ = 0.958 then **rises
17.79 %** to φ = 1.00, driven by `choke_onset` (0 → 831.2 J/kg) and incidence (48.3 → 327.4 J/kg).

**A2.2 (done, tracked):** `my_scripts/diffuser_cp.py` + `tests/validation/test_diffuser_cp.py`
(12 tests). All **96 taps** (52 shroud + 44 hub) wired from the archive's own metaData
dictionary, with per-tap radius.

> ### ⭐ THE MEASUREMENT THAT MAKES THIS PLAN POSSIBLE
> Vaned-diffuser static-pressure recovery, `Cp = (P_tap − P3)/(P03 − P3)`, HECC 70 % Nc:
>
> | φ | measured `Cp` at TE | modelled `Cp` at TE | tap spread |
> |---|---|---|---|
> | 0.756 | **+0.6572** | +0.7800 | 0.0411 |
> | 1.000 | **−0.1430** | +0.7141 | 0.1050 |
>
> **The measured diffuser stops diffusing** — `Cp` goes NEGATIVE, i.e. it is losing static
> pressure, the signature of a choked/stalled channel. The model still recovers at 0.714.
> Gap: −0.12 → **−0.86**.
>
> **Gate G10 is CLOSED, favourably:** exit-plane tap scatter is 0.04–0.105 against a signal
> swing of 0.80, so the array *does* reduce to a meanline-comparable number at the endpoint.
> (Scatter *inside* the passage reaches 1.76 and is distortion — see §6.)

**Baseline map snapshot logged:** `findings/MAP-TRACKER.md`, commit `13e2c40`, ledger `48d41294223c`.

---

## 2. The three categories — classify before touching anything

Per `model-bakeoff` §0. **One commit, one category.**

| # | category | in this plan |
|---|---|---|
| **1 DEFECT** | continuity bracketed on the diffuser **exit annulus** (0.024602 m²) while the geometric throat (0.005983 m², **4.11× smaller**) is read only by a loss term | **Task C1** |
| **2 SELECTION** among published models | D0/D1/D2/D3 below | **Tasks C2–C4** |
| **3 COEFFICIENT TUNING** | — | **FORBIDDEN.** `docs/DO-NOT-FIT.md` |

---

## 3. The candidate set — ⛔ **SUPERSEDED by `findings/30-w3c-source-audit.md` §2**

> ### 🛑 THE TABLE BELOW WAS FROZEN BEFORE THE SOURCES WERE OPENED. IT IS WRONG.
> Every paper has now been read. **`findings/30-w3c-source-audit.md` §2 is the authoritative
> candidate table.** What changed, and why:
>
> | was | now | reason |
> |---|---|---|
> | **D3 — Dixon §7.13**, a separate candidate | **already in the code** | C1's `throat_capacity` **IS** Dixon Eq. (7.60), and Galvas p. 6 prescribes it independently. Scoring D0+D3 vs D0 would score the code against itself |
> | **D2 — Rodgers 1964 Fig. 6**, a `PROXY` candidate | **BLOCKED** | a digitised *figure*; the read uncertainty is itself an adjustable quantity. Blocked unless a tabulated form appears |
> | Hong 2019, Kurz 2013 as admitted sources | **not models** | Kurz has **no equation** for diffuser recovery or loss; Hong is a **design** method whose two governing equations are Dixon's (7.59)/(7.60). Both move to a second, non-scored column |
>
> **The contest is D0 vs D1 on the recovery law, choke criterion held common.**
> **G11 is CLOSED at `.652`** — see `findings/30` §1.4; the `.642` hypothesis below is refuted.
>
> The original text is kept below, struck, so the change is visible rather than silent.

### ~~3.1 The original table (superseded)~~

| id | model | recovery law | exit closure | choke criterion | source status |
|---|---|---|---|---|---|
| **D0** | **incumbent (control)** | Lieblein `Df`, `0.05·Df²·V²` | Carter deviation — **flow-independent** | exit annulus | held; runs at `Df` 0.996–1.13, **outside** Lieblein's ≤0.6 range |
| **D1** | **Galvas 1973, NASA TN D-7487** | `Cp**`(M_th, blockage, AR), **120 tabulated values** (`PREC1..PREC5`, listing p.26) | **throat continuity × area ratio — computes NO exit angle** | throat flow function; **`Cp** := 0` at choke | **HELD.** States its range (subsonic, M_th ≤ 0.8, AR ≤ 5.0, blockage ≤ 0.12). Worked example present. |
| **D2** | **Rodgers 1964, ASME J.Eng.Power 86** | `η_D/η_D,peak` vs `R_WD` radial-diffuser characteristic (Fig. 6 — **digitised PROXY**) | — | `R_WD = 1`; stall at `0.80·R_WD,max` | HELD. Partial range (`U_C/√T1 > 50`). Figure, not table. |
| **D3** | **Dixon & Hall §7.13** | — (choke only; composes with D0) | — | Eqs (7.57)/(7.59) | HELD. Worked examples present. |

**Blocked, recorded, not silently dropped:**
- **Gong 2014 Eqs (28)/(29)** — two-branch stall loss. `C_3S` (*"absolute stall velocity"*)
  and `C*_3` are **never defined anywhere in the paper**; Eq. (29)'s second term is
  un-squared, inconsistent with (28). **Not implementable as published.**
- **Aungier's 1990 vaned-diffuser paper** ("Aerodynamic Performance Analysis of Vaned
  Diffusers") — the true source of the vaned-diffuser equations that downstream papers
  (Gong, Yang) mis-attribute to the 1995 paper. **That 1990 paper is not in
  `research/papers/`; only the 1995 one is**, and the 1995 paper is **impeller-only** by its
  own scope statement: *"The present paper provides a description of the impeller
  performance prediction methods"*. So the equations exist, but not in what we hold.
- **Yang 2023** — coefficients obtained by NSGA-II optimisation of the correlations.
  **Must not be imported**; that is precisely what `DO-NOT-FIT.md` forbids.

> **D1 removes two diagnosed defects structurally, not by tuning:** it never computes a
> diffuser exit angle (so M2's frozen 46.445° ceases to exist), and its choke is on the
> throat (so C1's defect cannot recur).

> ⚠️ **Digit to verify before it becomes a constant:** Galvas `PREC3` at blockage 0.10,
> M_th 0.2 reads `.652` in OCR and `.642` on the scan. **Re-read the scan.** `.642` is the
> monotone-consistent value but must be confirmed by eye, not assumed.

---

## 4. Pre-registration — ✅ **SIGNED 2026-07-22**, after C1 (`61a5ff0`), before any candidate ran

> **Signed at:** commit `61a5ff0` + `findings/30-w3c-source-audit.md`. **Nothing in §2's
> candidate set has been executed at signing time.** D1 is not implemented; no candidate has
> been scored; the only numbers in hand are the incumbent's own anatomy (`findings/29`), the
> measured `Cp` (A2.2) and the source audit (`findings/30`).
> **Band and outcome table set by the maintainer's instruction, before results exist.**

### 4.1 The selection metric and band, declared in advance
- **Metric:** measured vs modelled **`Cp` at the diffuser TE**, across the **whole 70 % Nc
  flow sweep** — the shape, not one point.
- **Why component-level, not stage PR:** a stage number is contaminated by every component
  upstream, so selecting on it picks the candidate that best *cancels other errors*. That
  is fitting through a side channel.

#### 🔒 THE BAND — two gates, and a candidate must pass BOTH to score B1

**Gate 1 — MAGNITUDE, per-point, against the data's own reproducibility.**

> `|Cp_model − Cp_measured| ≤ (that row's own exit-plane tap spread)` at **every settled
> (`DFLAG=1`) row** of the 70 % Nc line.

The band is the measurement's reproducibility **at that point**, so it tightens where the
array agrees (0.0411 at φ = 0.756) and loosens where it does not (0.1050 at φ = 1.000). It is
not a single number chosen for convenience, and it cannot be gamed by picking a favourable
row. **The incumbent's gap at φ = 1.000 is 0.857 — 8.2× its band.**
Cross-check on the same line, from gate G5: the measured **TPR70 campaign spread is 4.94 %**
across an 18-month rebuild, and **only the 70 % number is trustworthy** (§6).

**Gate 2 — SHAPE, promoted to its own gate so magnitude cannot stand in for physics.**

> The model must reproduce **the sign of `dCp/dφ`** across the sweep **and actually reach
> `Cp ≤ 0` at φ = 1.000.**

The measured diffuser *stops diffusing* — `Cp` goes **negative**. A candidate that merely
flattens `Cp` without reversing it has not reproduced the mechanism, however close its
magnitude lands. **Such a candidate scores B3, never B1.** Recording this separately is the
whole point: it is the difference between a model that is right and a model that is close.

**Neither gate may be restated, widened or reinterpreted after any candidate has run.**

### 4.2 Pre-committed outcomes

| # | outcome | meaning | paper |
|---|---|---|---|
| **B1** | A candidate reproduces the measured `Cp` collapse within the declared band, **and transfers** to other speed lines + Eckardt + CC3 at the SAME coefficients | The diffuser loss model is corrected by a **published** law. The strongest available result | headline |
| **B2** | A candidate matches on HECC but **does not transfer** | **A per-machine fit.** Reported as a failure of transfer, in those words — never as "success with a caveat" | reported as such |
| **B3** | Candidates improve the shape but none reaches the band | Partial. Report the ranking and the residual gap | reported |
| **B4** | **All four fail**, and no published law covers `Cp` at this operating range | **A null, and a publishable one.** The gap is the deliverable | reported with full weight |
| **B5** | C1 (the defect fix) alone moves the map materially | The problem was a **defect, not a modelling choice** — the cheapest and most embarrassing outcome, and it must be reported first | reported first |

### 4.3 Train/test separation
- **HECC 70 % Nc is the SELECTION line ⇒ it becomes TRAINING DATA the moment it picks a winner.**
- Held-out: HECC 75/85/90/95/100/105 % Nc, the **vaneless** build, **Eckardt**, **CC3**.
- **One coefficient set across all machines. No per-machine retuning.**

#### 🔒 DECLARED IN ADVANCE: D1 WILL LEAVE ITS OWN VALIDITY RANGE ON THE HELD-OUT LINES

Galvas's table is bounded at **`M_th ≤ 0.8`**. On the selection line HECC runs `M_th`
**0.4622 → 0.7660** (`findings/30` §1.5) — inside. **`M_th` rises with speed, so the 85–105 %
lines will cross 0.8 and leave the table.**

> When that happens it is a **STATED-LIMIT FAILURE, REPORTED AS ONE.** Per `CLAUDE.md`, a
> correlation outside its fitted range is **an error, not an extrapolation**. It is **not** a
> licence to widen the table, extend the interpolation, or add a high-Mach branch. The range
> guard must fire, and the affected rows are reported as *out of range*, never as *predictions*.
>
> **This is written down BEFORE the runs precisely so that a convenient result at 105 % cannot
> later be reinterpreted as valid.**

### 4.4 The second column — PREDICTIONS tested, never scored on the metric

Per `findings/30` §2.2. These carry **no equation**, so they can never enter §4.1's band; they
are tested against data and reported separately.

| id | source | prediction | test |
|---|---|---|---|
| **K1** | Kurz et al. 2013 | the collapse is **vaned-specific**; *"vaneless diffusers offer no particular challenge for operations in choke"* | the **vaneless build**, already in the archive. **VANED and VANELESS rows are never pooled** — two segregated families, compared, never merged |
| **K2** | Kurz et al. 2013 | vaned diffusers choke *"at high negative incidence angles"* | already **consistent** (LE incidence −2.88° → −7.72°, `findings/29` E′). **Consistency on one line is not confirmation** and must not be quoted as such |
| **H1** | Hong 2019 Eq. (3)/(4) | impeller and diffuser choke together at `α = 1`; else one element governs | does the **governing element switch with speed**? (`findings/29` §5 deferred this) |

> **If K1 is refuted — if the vaneless build collapses too — the vaned diffuser is not the
> seat of the problem, and D1 winning on the vaned build would be a coincidence to distrust,
> not a result.** K1 is therefore run **before** any winner is promoted.

### 4.4 §0.1 of `plans/27` STILL BINDS
W3c may **relocate, sharpen or partially retract O1**. It may **not** conclude "the model is
validated", and **no outcome licenses softening the three-machine falsification claim** —
that confound needs a fourth machine we do not hold (M4 terminal).

---

## 5. Tasks

### Task C0 — Commit the W3a instruments
- [ ] `speedline_anatomy.py` + test, `diffuser_cp.py` + test, `map_tracker.py` + `MAP-TRACKER.md`,
      `findings/29-w3a-diagnosis.md`, this plan.
- [ ] `uv run pytest -q` full suite green. `git diff --stat turbodesign/` shows **nothing**.
- [ ] ⚠️ `my_scripts/` **and `tests/validation/`** are both in `.git/info/exclude` on this
      checkout → **`git add -f`** for all five code/test files.

> ### ❌ The `model-bakeoff` skill is NOT committed — deliberately, and this is the record of why.
> This task originally listed `.claude/skills/model-bakeoff/SKILL.md`. **`.git/info/exclude`
> excludes all of `.claude/`** under an explicit banner — *"assistant tooling: never commit …
> so nothing here can leak into a diff against `nasa/turbo-design`"* — and nothing under
> `.claude/` is tracked today. Committing the skill would make `.claude/` partially tracked for
> the first time and put it in every upstream diff. **The exclude rule wins** (maintainer
> decision, 2026-07-22). The skill remains local-only, exactly like `CLAUDE.md`.
>
> **Consequence to carry, not to forget:** the bake-off methodology this plan is governed by is
> **not in the repository**. Every rule of it that this plan actually relies on — the three
> categories (§2), the candidate-admission criteria (§3), the advance-declared metric and band
> (§4.1), report-all-candidates-including-losers (§5 C4), and selection-consumes-its-data
> (§4.3) — is **restated in full in this plan**, so the tracked record stands alone.

### Task C1 — The DEFECT: wire the geometric throat into continuity *(category 1)*
- [ ] Guard test FIRST, watched to fail.
- [ ] `VanedDiffuser.solve` must bracket continuity on the **geometric throat**, not the exit annulus.
- [ ] **`Cd = 1`. No blockage. No discharge coefficient.** A `Cd` here would close the gap
      *exactly* and is forbidden by name (`DO-NOT-FIT.md` §1a).
- [ ] **No coefficient added.** `data/coefficients.md` §10 unchanged.
- [ ] `map_tracker.py --append --note "C1 throat continuity defect"` — **before and after**.
- [ ] Expect it to be small: E-R6 moved choke only 5.80 → 5.78 kg/s. **If it is large, that is
      outcome B5 and it is reported first.**

### 🛑 SIGN THE PRE-REGISTRATION (§4) HERE.

### Task C2 — Implement D1 (Galvas) as a candidate *(category 2)*
- [ ] **New named object**, `candidates.py` pattern. **`VanedDiffuser` stays byte-identical.**
- [ ] Constants in `coefficients.CANDIDATES`, never `FROZEN`.
- [ ] Transcribe `PREC1..PREC5` from the listing; **verify the `.642`/`.652` digit on the scan**.
- [ ] Test reproducing Galvas's own worked example; test that `Cp** → 0` at throat choke;
      **range guard** that raises/warns outside M_th ≤ 0.8, AR ≤ 5.0, blockage ≤ 0.12.
- [ ] `map_tracker --append`.

### Task C3 — Implement D2 (Rodgers) and D3 (Dixon) as candidates
- [ ] D2's Fig. 6 marked **`PROXY (digitised figure)`** with a stated read uncertainty.
- [ ] D3 tested against Dixon's worked examples; **frame discipline** test — (7.59) is
      relative-frame via rothalpy, (7.57) absolute; a test that fails if frames are swapped.
- [ ] `map_tracker --append` per candidate.

### Task C4 — Run ALL candidates against the measured `Cp`; report ALL
- [ ] D0 (control), D1, D2, D0+D3 — **every one gets a row, including losers.**
- [ ] Score against §4.1's metric and band **as declared**.
- [ ] Write `findings/30-w3c-bakeoff.md`.

### Task C5 — Held-out transfer test
- [ ] Winner → other HECC speed lines, vaneless build, **Eckardt**, **CC3**. Same coefficients.
- [ ] **If it fails to transfer, the winner is NOT promoted.** Report the split (outcome B2).

### Task C6 — Adjudicate, regenerate, and only then write
- [ ] Adjudicate against §4.2 B1–B5.
- [ ] `current_numbers.py`, `sources_manifest.py`, `test_frozen_coefficients.py` all green.
- [ ] **Re-read `plans/27` §0.1 before touching `docs/paper/`.** Regenerate every macro; never edit.
- [ ] **Nothing outward-facing ships without explicit approval.**

---

## 6. Gates

| gate | question | blocks | status |
|---|---|---|---|
| **G5** | 2013/2014 campaign spread — what band is even meaningful? | §4.1 | ⚠️ **partly answered: 4.94 % at 70 % Nc.** ⚠️ **The tracker's high-speed spread values (up to 19.1 %) are NOT trustworthy** — at 90–105 % the speedline is near-vertical, so matching two rows on corrected flow does not match operating point. **Use the 70 % number; treat the rest as an artefact of the metric.** |
| **G10** | do the 96 taps reduce to a meanline-comparable `Cp`? | A2.2 | ✅ **CLOSED at the ENDPOINT** (spread 0.04–0.105 vs 0.80 signal). ❌ **NOT closed inside the passage** — spread reaches 1.76, so the *profile* is distortion-dominated. Validate endpoints only. |
| **G11** | Galvas `PREC3` digit `.642` vs `.652` | C2 | 🛑 open — **re-read the scan** |
| **G12** | Does any candidate transfer to Eckardt + CC3 at one coefficient set? | C5 | 🛑 open — **the whole claim rests here** |

---

## 7. What this plan deliberately does NOT do
- It does **not** tune a coefficient. Ever.
- It does **not** touch upstream `turbodesign/` outside `turbodesign/centrifugal/`.
- It does **not** "fix" the `LossType.Enthalpy` dead models — **that is a different topic on a
  different branch and is finished and sent.** The hook's warning is noise here.
- It does **not** apply a slip model to the vaned diffuser (rule 8).
- It does **not** score the radial vaned diffuser against a 2-D/conical diffuser chart —
  Dixon Figs 7.9/7.25/7.27 are **2-D and conical**, not radial cascades.
- It does **not** claim the three-machine confound is broken. M4 is terminal.
- It does **not** report only the winner.
