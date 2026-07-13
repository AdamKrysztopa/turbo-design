# E-R6 — PRE-REGISTRATION: the choke experiment

**Status: LOCKED. Committed BEFORE any counterfactual was run.**
Scored in `32-r6-result.md`. Nothing in this document may be edited after commit — it is a
historical record. If it is wrong, it is superseded, never revised.

---

## 0. What was already known when this was written (full disclosure)

A pre-registration is worthless if it hides what its author already knew. Everything below was
established **before** this document was written, and all of it is a **measurement of the current,
unmodified model** or a **read of a source** — no counterfactual has been run.

**Re-verified this session, independently, from the source and by re-solving:**

| # | fact | how re-verified |
|---|---|---|
| C1 | The solver has **NO throat continuity constraint anywhere**. `Choked` is raised at exactly two stations — `solver.py:310` `"impeller inlet"` (the LE **annulus**) and `solver.py:541` `"impeller exit"` — from raise sites `solver.py:179,182,218,220`. The criterion is `Ma_m = 1` (rule 5) via `_sonic_meridional_velocity` (`solver.py:139`), which **takes no area argument at all**. | read of source |
| C2 | `Impeller.throat_area` is read at exactly `solver.py:432` and `:596`, both into `ImpellerLossState`. Its only consumers are **loss-side** (`ImpellerChokeAungier`, `throat_relative_velocity`, `inducer_choke_mdot`). **Continuity never reads it.** | read of source |
| C3 | `ImpellerChokeAungier` = **0.00 J/kg at all 122 points** of the HECC 100 % speedline (mdot 4.60→5.81, 0.01 steps). Its gate is `x = 10·(1.1 − Cr·A_th/A*_th)`, firing only when the ratio drops **below 1.1**. Measured, the ratio **bottoms out at 1.606** — at the inducer's own sonic capacity. **The gate is not merely unmet; it is unreachable at any solvable mass flow for this geometry** (linear extrapolation puts x = 0 near mdot ≈ 8.6 kg/s, ~47 % beyond the inducer's own choke). | re-solved |
| C4 | The model's speedline dies at **mdot = 5.82 kg/s** (last converged **5.81**) inside `VanedDiffuser.solve` (`solver.py:706` → `diffusion.py:688` → `:741`), `ValueError: no subsonic solution … area=0.024602 m2, alpha=46.4 deg`. | re-solved |
| C5 | ⭐ **That area is the vaned diffuser's geometric EXIT ANNULUS**, `area4 = 2π·r4·b·(1−blockage) = 2π(0.284592)(0.014199)(1−0.031) = 0.024602 m²`, at the vane-imposed exit angle `α4 = 46.45°`. It is **NOT the diffuser throat** (0.005983 m²), which `_choke_loss` (`diffusion.py:632-643`) reads but which **never enters continuity either**. No other HECC station matches this area. | re-solved + source |
| C6 | **The inducer throat-sonic oracle is CONFIRMED, and its Vm-independence is MEASURED, not assumed.** `T0R1 = T01 + U1²/2cp` holds `304.860 K` **unchanged** from mdot 3.5 → 5.8. My own closed form, written from first principles, `m = A_th·P0R1/√T0R1·√(γ/R)·(2/(γ+1))^((γ+1)/(2(γ−1)))` = **5.8644 kg/s**, matching the code's `inducer_choke_mdot` to 4 decimals at every point on the speedline. | independent re-derivation |

**Therefore the OBVIOUS HYPOTHESIS IS DEAD, and it is NOT registered here.** A missing *inducer*
throat constraint would bind at **5.864 kg/s** — **above** where the model already dies (5.82). It
could never fire. Adding it changes essentially nothing. **This was refuted before it was registered.**

### And two things were already known that I did not derive — declared, not concealed

- **`data/hecc/throat_areas.csv` already exists** (commit `5bb6c8f`, predating this session), derived
  from NASA Appendix C coordinates at **Cd = 1 (zero blockage)**. Its own header already states the
  verdict: *"the VANED DIFFUSER limits (5.17 kg/s vs measured 5.24, ~1 %). The inducer is 13 % high
  (5.92) and cannot be the choking element."* **I did not predict this. I found it.** It is declared
  here so that the hypothesis below cannot be mistaken for a prediction made in ignorance.
- ⚠️ **That CSV's diffuser figure (5.176 kg/s) is PARTLY DATA-INFORMED and is NOT admissible as a
  prediction.** It uses a `P0₂` at choke onset **inferred from the measured stage PR (4.10)** and the
  design-point recovery (0.876). **The counterfactual registered below does NOT use it** — the model
  computes its own `P0₂` at every mass flow. That is the whole point: the experiment replaces a
  data-informed constant with the model's own converged state.

---

## 1. THE BLOCKAGE QUESTION — SETTLED FIRST, BECAUSE IT IS THE TRAP

NASA chokes **10.6 % below** the inviscid 1-D inducer limit. That is what **throat blockage** does to a
transonic inducer. Fitting a blockage to reproduce 5.24 kg/s would be **TUNING** — the answer (10.6 %)
is already known. **That is a fit wearing an experiment's clothes.**

**A systematic search of every held source was run. THE ANSWER IS NO.**

| source | what it actually contains | why it cannot be used |
|---|---|---|
| **NASA/CR-2014-218114/REV1** (HELD) | *"inducer"* appears **0 times**. *"throat"* appears only in **diffuser** contexts. No discharge coefficient, no effective area. Its **only** numeric blockage is §8.2.1.2 Eq. (14)'s **0.95**, an **impeller-EXIT** aerodynamic blockage used to reduce probe data into a flow angle, given **with no source and no justification**. | wrong station, wrong quantity, itself unsourced |
| **Braunscheidel 2014** (HELD) | station label *"2.5 = diffuser main-to-main blade throat"*; probe-immersion blockage discussion. **No number.** | no value |
| **Galvas, NASA TN D-7487** (HELD) | predicts inducer choke via a choking-**incidence** correlation, citing **Rodgers (Ref. 9, NOT HELD)**, fitted to p/c = 0.5, t/c = 0.05. Its `BLOCK` input is **metal** blockage. | not a blockage/Cd; from a paper not held; fitted range HECC does not match |
| **Aungier choke loss** via Kovář et al. 2021 Eqs. (19)–(21) (HELD) | uses the **geometric** `A_th` with **no blockage and no Cd** | supplies no factor |
| **Osborne, NASA CR-134782** | throat blockage B₄ vs Cp₂₁₋₄ — **vaned diffuser**, and the chart lives in a reference **not held** | not held; wrong component |
| **Harrison 2020, PhD Purdue** (HELD) | **p.30, verbatim (page image checked):** *"Pampreen's (1981) and Aungier and Cassin's (2003) blockage models are the only approaches known to the author, and both have received minimal attention and validation since publication."* **p.75:** *"blockage was not considered unless explicitly stated otherwise"* — i.e. his baseline is **ZERO**, not a constant 10 %. | **NOT an authoritative negative.** Two blockage models DO exist; Harrison judges them minimally validated and declines to use either. **We hold `pampreen_1981_ASME-JEngPower-103_impeller-blockage-model.pdf` and have not implemented it.** The gap is ours. |

> ### 🛑 AND THIS REPO'S OWN *"real inducers run 2–8 %"* IS **UNCITED FOLKLORE.**
> It recurs in `02-experiment-register.md:282`, `STATUS.md:131`, `11-blade-angle-discrepancy.md:167`
> and **carries no citation anywhere.** Found while searching for a source *for it*. It must never be
> used as one, and the paper must not repeat it.

**RULING, HONOURED: NO INDEPENDENT SOURCED BLOCKAGE EXISTS. NONE IS FITTED. NONE IS ADOPTED.**
The blockage gap is **REPORTED** (P5), never closed.

**One thing IS sourced, and it is quotable** — NASA/CR-2014-218114/REV1 §11.0, p. 143:

> *"The measured choke flow is approximately **11.5 lbm/s**, whereas the **predictions yielded 11.9
> lbm/s** — it is low by about 3.4 percent, which is similar to what was observed when CFD-based
> design process was assessed for NASA CC3 compressor."*

11.5 lbm/s = **5.216 kg/s**. **NASA's own design CFD over-predicted its own choke flow by ~3.5 %.**
Our meanline over-predicts it by **+10.7 %**.

---

## 2. THE HYPOTHESIS ACTUALLY REGISTERED

> ## H_throat — THE MODEL IS CHOKING THE WRONG COMPONENT.
>
> The model's speedline is limited by the vaned diffuser's **geometric EXIT ANNULUS** (0.024602 m², C5).
> The physical limiter is the vaned diffuser's **THROAT** (**0.005983 m²**, NASA Appendix C — already
> extracted, already in the code as `VanedDiffuser.throat_area`, **read only by a loss model, never by
> continuity**, C5). **Wiring throat continuity — Cd = 1, zero blockage, NO fitted parameter — moves the
> model's choke from 5.80 kg/s toward NASA's 5.24 kg/s.**

**This is the SAME structural defect as the inducer's (C1/C2), one component downstream** — a throat
area sitting populated and unused beside a continuity solve that never reads it. The difference is that
**at the inducer it could never bind (5.864 > 5.82), and at the diffuser it can.**

**It costs nothing to be honest here: this hypothesis is not clever, and I did not predict it.**
NASA's published geometry has said it since commit `5bb6c8f` and nobody read the file.

> ### A GEOMETRY NOTHING PLOTS IS A GEOMETRY NOTHING CHECKS — AND A CSV NOBODY READS IS THE SAME BUG.

---

## 3. THE COUNTERFACTUAL — exactly what will be run

**A DIAGNOSTIC ON THE UNMODIFIED MODEL. `turbodesign/` IS NOT TOUCHED.** As with E-R5's readings B and
D, the probe lives in a script. **Nothing is adopted.**

At each converged point of the HECC 100 % speedline, take the model's **own** converged
diffuser-inlet total state (`P0`, `T0`) — *not* an inferred one — and compute the ideal 1-D throat-sonic
capacity through the geometric throat:

```
mdot_cap(m) = Cd · A_th,vd · P0_2(m)/sqrt(T0_2(m)) · sqrt(g/R) · (2/(g+1))^((g+1)/(2(g-1)))
              Cd = 1        A_th,vd = 0.005983 m^2 (NASA App. C)      NOTHING FITTED
```

The model's **true** choke is the mass flow where `mdot_cap(m) = m`. Because `P0_2` **falls** as the
machine opens up, `mdot_cap` falls while `m` rises: the crossing is transversal and unique.

---

## 4. PREDICTIONS — LOCKED

| # | prediction | FALSIFIED IF |
|---|---|---|
| **P1** | The crossing `mdot_cap(m) = m` lands **within ±3 % of NASA's 5.24 kg/s** (i.e. 5.08–5.40), using Cd = 1 and no fitted parameter. | it does not ⇒ **the diffuser throat is not the mechanism either, and the choke error is UNEXPLAINED. Say so.** A near-miss must NOT be rescued by introducing a Cd — that is the trap in §1. |
| **P2** | ⭐ **The DESIGN-POINT PR error moves by < 0.5 pp** — because the design point (4.927 kg/s) sits **below** the throat's capacity, so the constraint does not bind there, and the choke defect is **ISOLATED** from the pressure defect. | ⚠️ **the throat is AT or OVER capacity at the design point** ⇒ the model's own design point sits in a region the real machine **cannot reach**, the PR error and the choke error **SHARE A CAUSE**, and this is a **CANDIDATE FOR THE UNIDENTIFIED PRESSURE MECHANISM. IT REWRITES THE PAPER.** ***I will say so. I will not bury it because the falsification is the story already drafted. BOTH OUTCOMES ARE PUBLISHABLE.*** |
| **P3** | ⚠️ **`ImpellerChokeAungier` STAYS 0.00 J/kg — it does NOT start to firing.** *(This REVERSES the direction the PHASE-D brief proposed, and the reversal is DERIVED, not guessed: the gate needs `Cr·A_th/A*_th ≤ 1.1`; since `Cr = √(A₁ sin β₁ξ/A_th)`, the product `Cr·A_th` scales only as `√A_th`, and the ratio measured at the inducer's own sonic limit is **1.606** (C3). Constraining the DIFFUSER lowers the achievable mass flow, moving the impeller **further** from its own gate, not closer.)* ⇒ **an ELEVENTH "term that cannot fire", inert for a second, independent reason.** | it fires ⇒ my derivation is wrong and the gate is reachable. **Record it as a hit against me.** |
| **P4** | **H_doctrine SURVIVES. No sign flips on any machine.** Eckardt and CC3 carry **no vaned diffuser throat**, so both must be **BIT-IDENTICAL**. | **ANY sign flips ⇒ H_doctrine is DEAD and THAT is the headline.** Eckardt/CC3 moving **at all** ⇒ the probe leaked into machines it must not touch — a defect in the probe, not a result. |
| **P5** | **The residual blockage is REPORTED, NEVER FITTED.** Whatever `Cd` would be needed to close any remaining gap is stated as **UNSOURCED**, with §1's negative search result attached. | — *(not falsifiable; a discipline commitment. Violating it voids the experiment.)* |

---

## 5. What this experiment CANNOT do

- **It cannot fix the PR error.** If P2 confirms, the choke defect is a **separate, identified,
  structural defect** that leaves the design-point falsification **exactly where it was**. That is the
  expected outcome, and it **strengthens** the paper: a critic who says *"your model is simply broken"*
  is answered by *"we found the break, it is in the diffuser throat, and the +5.30 % PR error survives
  fixing it."*
- **It cannot be adopted here.** Adoption requires a **new pre-registration**, the **PI's sign-off**,
  and a **new ledger blob**. This document authorises a **diagnostic probe only**.
- **It does not explain the measured speedline's vertical collapse into choke.** Reproducing the choke
  *flow* is not the same as reproducing the *shape*, and no claim is made that it is.

---

## 6. Frozen controls at time of locking

```
HEAD                       86ebb9a
git status --short         (empty)
uv run pytest -q           347 passed, 4 xfailed
uv run pytest tests/validation/ -q   124 passed
git hash-object data/coefficients.md 47a5a94f9512825e05e2796f2d39e727ad8b8279
git diff main..HEAD -- turbodesign/ ':!turbodesign/centrifugal/'   (empty)
```

**The frozen coefficient set is a CONTROL. Nothing is tuned. Failures are reported.**
