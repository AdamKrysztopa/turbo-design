# The decisive run — Eckardt O. **H_doctrine is CONFIRMED.**

> ## ⚠️ CONTROL-ERA DOCUMENT — **THE NUMBERS BELOW ARE PRE-E-R11.**
> This result was measured against the **pre-adoption frozen set** (commit `af7088c`, ledger blob
> `47a5a94f…`). **E-R11 adopted three primary-sourced corrections and every number here moved.**
> **The FINDINGS stand; the FIGURES do not.** Live values: `docs/paper/CURRENT-NUMBERS.md`
> (**generated + guarded**). Eckardt's Mach-gate point is now **−4.14 %** (was −6.99 %); its
> decisive point is **−2.02 %** (was −4.51 %) and is now on the **STALLED** branch (D_eq = 2.0364).
> **DO NOT QUOTE A NUMBER FROM THIS FILE INTO THE PAPER.**

> ## 🛑 SUPERSEDED BY E-R3. THE NUMBERS BELOW ARE PRE-E-R3 AND ARE STALE.
>
> This document records the Eckardt result **as it was run**, and is kept for that reason. Its PR
> errors (−1.74 … −7.07 %, decisive −4.57 %) and its ledger blob were **superseded** by E-R3
> (`26-prereg-r3.md` / `27-r3-result.md`). Current values:
>
> | | 10k/3.81 | 14k/6.07 | **14k/5.31 (decisive)** | 14k/4.53 | 18k/7.40 |
> |---|---|---|---|---|---|
> | **PR error** | −1.70 % | −3.88 % | **−4.51 %** | −4.09 % | −6.99 % |
>
> **The result is unchanged — Eckardt misses LOW at every point, opposite in sign to HECC.** Only
> the digits moved. **CANONICAL: `docs/paper/CURRENT-NUMBERS.md`** (generated + guarded).
> The same-Mach pair is now HECC 0.840 (**+5.30 %**) vs Eckardt @18k 0.857 (**−6.99 %**).


**Pre-registered in `21-prereg.md` §11–§12, before the driver existed. Nothing was tuned.**
Reproduce: `uv run python my_scripts/eckardt_stage.py` (and `--sensitivity`).

---

## 1. The result

Model vs **TM-75232 Table 6.1**, MEASURED, impeller-only, total-to-total, station 0 → 3
(`r = 1.017·r₂ = 0.2034 m`). Gate: **pressure, ±1.5 %** (the *wider* end of Eckardt's 0.5–1.5 % band —
an uncertainty may widen, never narrow). One frozen coefficient set; blob
`2ddced1b98fe10df2b64639c230da8e47ed2000e`.

| n [rpm] | ṁ [kg/s] | **PR model** | **PR measured** | **signed error** | k = err/2σ | M_w1s |
|---|---|---|---|---|---|---|
| 10 000 | 3.81 | 1.5024 | 1.529 | **−1.74 %** | 1.16 | 0.464 |
| 14 000 | 6.07 | 2.1303 | 2.218 | **−3.95 %** | 2.64 | 0.668 |
| **14 000** | **5.31** | **2.1176** | **2.219** | **−4.57 %** | **3.05** | 0.652 |
| 14 000 | 4.53 | 2.1174 | 2.209 | **−4.15 %** | 2.76 | 0.638 |
| 18 000 | 7.40 | 3.2051 | 3.449 | **−7.07 %** | 4.71 | 0.857 |

**The model misses LOW at every one of the five measured points.** Falsified beyond the instrument at
four of them.

**HECC misses HIGH: stage PR +5.79 % (k ≈ 37).**

---

## 2. THE HEADLINE — the one-coefficient-set doctrine is FALSIFIED

**H_doctrine** (`21-prereg.md` §3): *the model misses different machines in different directions
⇒ no single loss set spans the space.* Pre-registered as **"the most consequential possible outcome…
reported as the HEADLINE, never buried."** It is what happened.

### It is not Mach. The two machines sit at the SAME Mach and miss in OPPOSITE directions.

`M_w1s` computed by the **identical function** on both drivers (`eckardt_stage.relative_tip_mach_at`),
so no convention gap can hide in it:

```
  Eckardt O 10k/3.81   M_w1s=0.464   err= -1.74%  LOW
  Eckardt O 14k/4.53   M_w1s=0.638   err= -4.15%  LOW
  Eckardt O 14k/5.31   M_w1s=0.652   err= -4.57%  LOW      <- decisive
  Eckardt O 14k/6.07   M_w1s=0.668   err= -3.95%  LOW
  HECC      design     M_w1s=0.840   err= +5.79%  HIGH     <-- !!
  Eckardt O 18k/7.40   M_w1s=0.857   err= -7.07%  LOW      <-- !!
```

**At M_w1s ≈ 0.85, the same frozen model is +5.79 % on one machine and −7.07 % on the other — a
12.9-percentage-point spread at one Mach number.** Within Eckardt the error *does* grow with Mach
(−1.74 % → −7.07 %), so a Mach story is superficially tempting; but it **reverses sign** at HECC, which
sits *between* Eckardt's two extremes. **H_Mach cannot carry this. H_bias is dead on arrival** (the
errors do not share a sign, so there is no offset to calibrate out).

### And the loss budget errs in OPPOSITE DIRECTIONS — which is why no coefficient can fix it

Decomposing the decisive point (`γ = cp/(cp−R) = 1.39972`; the same algebra reproduces Table 6.1's own
`η_t,s = 0.954` from its PR and ΔT₀ **exactly**, which independently validates the transcription):

| | model | measured | |
|---|---|---|---|
| ΔT₀ (work) | 75.66 K | 77.19 K | **−1.98 %** ⇒ explains **29 %** of the PR gap |
| isentropic η_tt | **0.9099** | **0.9540** | **−4.4 points** ⇒ explains **69 %** of the PR gap |

> **On Eckardt the model has ≈ 4.4 efficiency points TOO MUCH internal loss.**
> **On HECC the model needs 6–7 kJ/kg MORE internal loss** (`docs/paper/00-INDEX.md` §1).

**The same frozen loss set is too lossy on one machine and not lossy enough on the other.** No scaling
of any loss coefficient can close both: every change that helps HECC hurts Eckardt, and vice versa.
**This is a proof, not a hypothesis** — and it is exactly what `docs/PHYSICS-RULES.md` warns a
single-machine fit can never reveal.

---

## 3. The pre-registered prediction was RIGHT, including its arithmetic

Eckardt O has **radial blades (β₂b = 0°)**, so `Vt₂ = σ·U₂` **exactly** — the slip model *is* the work,
with nothing to hide behind.

| pre-registered (§12, by hand) | measured by the driver |
|---|---|
| `σ_Wiesner = 1 − √cos0 / 20^0.7 = 0.87718` | **0.87718** ✅ (exact) |
| primary-source σ ≈ 0.90–0.91 ⇒ Wiesner **under**-predicts ~2.5 % | implied σ = **0.894 – 0.914** ✅ |
| Euler ΔT₀ shortfall −2.74 / −2.84 / −3.72 % (10k/14k/18k) | **−2.69 / −2.79 / −3.66 %** ✅ |
| ψ lands low unless the parasitic budget makes it up | parasitic supplies only **0.20–1.45 K**; **ψ low at every point** ✅ |

**Harrison, Lou & Key (2021) independently report that their one SPLITTER-FREE machine is the one
where Wiesner *under*-predicts σ.** We derived the same statement from primary data, on a *different*
splitter-free machine, **before running anything.** Two independent routes, same conclusion.

---

## 4. ⚠️ The sensitivity gate PASSED — **VACUOUSLY. Do not read it as "the geometry is fine."**

`SENSITIVITY GATE: PASS — spread 0.000 pp` across all ten reconstruction variants (shape ∈ {1.6,
1.9385, 2.0, 2.5, 3.0} × lz ∈ {hub, shroud}). **A spread of exactly zero is a bug signature, not a
pass** (`docs/PHYSICS-RULES.md`: *when a model is insensitive to a first-order physical input, that is
a bug signature*). So it was investigated rather than accepted:

**The arcs move enormously and the model cannot see any of it.** Probing a mid-turn station directly:

| shape | b at r = 0.17 m | φ at r = 0.17 m |
|---|---|---|
| 1.6 | 0.0431–0.0476 m | 50–55° |
| 2.0 | 0.0375–0.0405 m | 59–63° |
| 3.0 | **0.0300**–0.0311 m | 73–76° |

**Passage height varies by 59 % mid-turn; the answer moves by 0.000 %.** The meanline solver reads only
the **endpoints** (r1h, r1s, r₂, b₂ — all *published scalars*) and the **blade lengths** (Lm, Le — also
*published scalars*). It never reads the reconstructed arc between them.

Two consequences, and they point in opposite directions:

1. **✅ The Eckardt result is ROBUST.** Not one geometric input the model consumes is reconstructed;
   every one is a published number from Kovář et al. Table 1. **The −4.57 % miss cannot be blamed on the
   flowpath.** That is precisely what the gate was mandated to establish.
2. **❌ THE GATE, AS AN INSTRUMENT, IS VACUOUS FOR THIS MODEL. It cannot fail.** It would report PASS
   for an absurd reconstruction. **A gate that cannot fire cannot catch anything being wrong** — the
   *ninth* instance of that pattern in this project, and the second at the level of the *test* rather
   than the physics (after `conftest.py` silently skipping every test in `tests/validation/`).
   **It must not be cited as evidence that a reconstruction is adequate for a model that *does* read
   the arc** (a throughflow code would; this meanline code does not).

---

## 5. Two loss models are PHANTOMS on this machine — and it does not rescue the result

`throat_area` is **not published** for Eckardt, so it was left `None` (**not invented**):

- **`ImpellerEntranceDiffusionAungier` — STRUCTURAL phantom.** With `A_th = None` its fallback returns
  `Wth = W1ξ` exactly, so its own sign guard is trivially satisfied: **exactly 0.0, by construction,
  at every point.**
- **`ImpellerChokeAungier` — empirically 0.0** at all five points (its `A_th := A1` fallback is a real,
  ṁ-dependent number). Zero here, but not zero *by construction*. The distinction is kept.

**Does the missing entrance-diffusion loss explain the miss? No — it deepens it.** On HECC that term
contributes **248 J/kg at design** and grows off-design. It is an **INTERNAL** loss: firing it would
*add* loss, *lower* the delivered pressure, and drive Eckardt's PR **further below** the measurement.
**The model is already too lossy here.** The true error is therefore **at least** as negative as
reported. The conclusion is robust to this gap — and the gap is reported rather than quietly closed
with an invented throat.

---

## 6. What this does to each hypothesis

| | verdict |
|---|---|
| **H_bias** (constant offset) | ❌ **DEAD.** The errors do not share a sign. There is no offset to calibrate out. |
| **H_Mach** (error grows with Mach) | ❌ **DEAD as a cross-machine explanation.** HECC (M_w1s 0.840) and Eckardt @18k (0.857) sit at the same Mach and miss by +5.79 % and −7.07 %. |
| **H_loading** (error grows with ψ) | ⚠️ **Not supported.** Eckardt's ψ ≈ 0.88–0.89 is *higher* than HECC's 0.819, yet its error is the opposite sign. |
| **H_ours** (a defect in OUR code) | ⚠️ **LIVE, and sharpened.** We miss the very case Kovář et al. *fitted this loss set to*, by −4.57 %. But a single defect cannot make us over-lossy on Eckardt and under-lossy on HECC — **unless it is a defect in something that DIFFERS between them.** |
| **H_doctrine** (different directions) | ✅ **CONFIRMED. THE HEADLINE.** |

### The one thing that differs, and it is the obvious next experiment

**Eckardt O has NO splitters (Z = 20, `K_BL = 0.75`). HECC has 15 + 15 (`Z_eff = 25.4048`,
`Z_exit = 30`, `K_BL = 0.6`).** The splitter branch is *the* structural difference between the two
machines, it touches the largest internal term (blade loading) **and** the dominant parasitic one
(recirculation, via the shared `D_f`), and it is the axis the freeze audit already flagged as carrying
an **UNVERIFIED CHOICE** (knob #6, the slip model's `Z`).

**This is a hypothesis, not a finding, and it is NOT acted on here.** It is written down now, before it
is tested, so that if it is tested it cannot be presented as a discovery made after the fact.
**No coefficient was changed. The set stays frozen.**

---

## 7. Honest caveats — the ones a referee will raise

1. **The two errors are on DIFFERENT QUANTITIES.** HECC's +5.79 % is a **STAGE** PR (impeller + vaned
   diffuser + EGV). Eckardt's −4.57 % is an **IMPELLER-ONLY** PR. They are not the same measurand, and
   the doctrine claim must not rest on comparing them naively.
   **Why it does not rescue the conclusion:** the doctrine claim rests on the **internal-loss budget**,
   which is an *impeller* quantity in both cases — too little on HECC, too much on Eckardt. And HECC's
   diffuser is separately constrained: NASA **measured** the diffusion-system total-pressure loss at
   **7.168 %**, and the model produces **6.84 %** (`data/coefficients.md` §3.4a). The diffuser is *not*
   where HECC's overshoot lives, so removing it does not flip HECC's sign.
2. **Eckardt's η is not a clean measurement** (his `Tt3` is computed from the Euler equation of
   moments, not measured). **It is reported and never scored.** All gating is on **pressure**, his
   strong channel (±0.5–1.5 %); never on his velocities or angles (±3.5 %, up to ±8°).
3. **Rotor A is not run.** No measured target exists in any held source. **The backsweep axis of the
   matrix remains unmeasurable**, and no claim here rests on it.
4. **n = 2 machines.** `21-prereg.md` §4 requires ≥ 4 runs before a *shape* verdict (BIAS/SLOPE/SCATTER)
   is declared. **H_doctrine does not need the fit** — it needs only a sign disagreement, which is
   established. But **the shape of the error remains undetermined**, and LUT and CC3 are still owed.
