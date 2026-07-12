# Measurement uncertainty — derived, stated, and (where necessary) SCALED

**Paper component.** Every band in the paper traces to one of three tiers. **The tier is always
printed next to the number.** A model cannot be validated tighter than the rig can resolve, and a
number without a tier is a number without meaning.

| tier | meaning |
|---|---|
| **STATED** | published by the test report, with a page/table. |
| **DERIVED** | propagated from *stated* quantities. Traceable, re-computable, not a guess. |
| **SCALED** | ⚠️ **ASSUMED from a similar rig.** Not a measurement. Governed by §3. |

---

## 1. STATED — what the reports actually publish

### HECC — Braunscheidel et al. (2014), Table 5 + §IV.B. The **only** HECC source with an uncertainty analysis.
*(Medic's CR has **CFD** uncertainty — turbulence-model spread — which is a different thing. Do not conflate.)*

| quantity | uncertainty (2σ, 95 %) |
|---|---|
| **stage PR_tt** | **±0.0074 abs (±0.16 %)** on 4.6847 |
| η_tt | ±1.1 points |
| inlet corrected ṁ | ±0.92 % |
| T₀ (inlet / exit) | **±1.28 K / ±1.39 K** |
| rotational speed | ±17 rpm (±0.078 %) |
| **ψ, η_poly** | **BLANK. NOT STATED.** |

### Other machines

| machine | stated | source |
|---|---|---|
| **NASA LSCC** | **PR ±0.042 %, ṁ ±0.3 %** (95 % CI) | TM-103710 Table 4 |
| **LUT** | **PR_tt ±0.70 %, η_poly ±0.75 %** | ETC2023-109 |
| **Eckardt** | p_t3 ±0.5–1.5 %; ṁ ±1 %; N ±0.03 % — but **velocity ±3.5 %, flow angle up to ±8°** | TM-75232 §5.6 / Table 5.1 |
| **CC3** | ❌ **NONE STATED** | Kulkarni 2014 |
| **SRV2** | ❌ **NONE STATED** | GT2011-46505 |

> **Eckardt's direction channel is his weak one.** Never gate on his velocities or angles — only on
> pressures and mass flow.

---

## 2. DERIVED — ψ's uncertainty, and it changes the argument

**ψ has no stated uncertainty on ANY machine in the matrix.** It does not need one: it is derivable
from quantities HECC *does* state.

```
ψ = cp·ΔT₀ / U₂²

σ(ΔT₀) = √(σ_T01² + σ_T02²) = √(1.28² + 1.39²) = 1.89 K        (2σ)
ΔT₀    = T₀₁·(T₀r − 1) = 288.15 × (1.671 − 1) = 193.3 K
⇒ rel σ(ΔT₀)  = 1.89 / 193.3            = 0.98 %
   rel σ(U₂²) = 2 × (17/21789)          = 0.156 %
⇒ rel σ(ψ)    = √(0.98² + 0.156²)       = 0.99 %   (2σ)

ψ_measured = 0.8100 ± 0.0080  (2σ, DERIVED)
```

### The consequence — and it is a headline result, not a footnote

**⚠️ CURRENT values, post-E-R3** (`docs/centrifugal/26-prereg-r3.md` prereg, `27-r3-result.md` result,
2026-07-12): two transcription defects repaired — a spurious `2.0 *` in Jansen's skin-friction `d_h`,
and two `VanelessSpace` friction ODEs that disagreed by exactly 2. Neither was a coefficient-value
change; both were structural-literal fixes. The frozen HECC design point moved; the table below
supersedes the pre-E-R3 numbers (PR 4.955847012745787 / ψ 0.8192631815566565 /
η_poly 0.8681262704965542, themselves superseding the still-earlier S0–S6 figures kept here as history).

| quantity | model | measured | error | **error / (2σ)** |
|---|---|---|---|---|
| **stage PR_tt** | 4.932766316914807 | 4.6847 ± 0.0074 | +0.24806631691480696 | **33.5×** |
| **ψ** | 0.8202614768286391 | **0.8100 ± 0.0080** | +0.010261476828639093 | **1.28×** |
| η_poly | 0.8647596926867122 | 0.8553 | +0.009459692686712207 | *(η_tt band ±1.1 pt: 0.86×)* |

> **ψ is BARELY falsified — it sits just past the edge of the measurement noise. PR is falsified
> by 33.5×.**
>
> This is **independent, quantitative confirmation of the parasitic probe** (deleting 90 % of the
> parasitic work moves PR by 0.2 %): **ψ and PR do not share a cause, and the PR error is the real
> one.** The two arguments are methodologically unrelated — one is a sensitivity probe on the model,
> the other is instrument metrology — and they agree.
>
> **It also retires a target.** Every ψ gate this project has passed and failed against (±0.03,
> engineering judgement) was arguing about a quantity whose true 2σ band is **±0.008** and whose
> residual is **1.1σ**. *ψ is not evidence of anything, in either direction. Stop quoting it as a
> validation.*

---

## 3. ⚠️ SCALED — the policy, because an assumed uncertainty is a liability

CC3 and SRV2 publish **no** uncertainty. Rather than treat them as having *none* (which would let any
miss look significant), their bands are **SCALED from the most similar rig with a stated one.**

### The rules — non-negotiable

1. **A SCALED band may only WIDEN, never narrow.** If scaling would produce a *tighter* band than the
   donor rig's, use the donor's. An assumption must never buy resolution.
2. **A SCALED band can NEVER be used to claim a machine PASSED.** It may only be used to judge whether
   a **miss is significant**. A "pass" inside an assumed band is not evidence — it is an assumption
   agreeing with itself.
3. **Every SCALED number is tagged `# SCALED — UNVERIFIED` in the ledger and in the paper**, with its
   donor rig named. It never appears without the tag.
4. **If a conclusion depends on a SCALED band, the conclusion is SUSPENDED** until the real number is
   found, and the paper says so.

### The scaled bands

| machine | donor | basis | **assumed 2σ** |
|---|---|---|---|
| **CC3** | **HECC** | **The strongest scaling available: SAME rig (NASA GRC CE-18), same shared hardware, same instrumentation family, same design speed (21 789 rpm), same scanning-pressure system.** This is closer to a transfer than an extrapolation. | **PR ±0.16 %, η_tt ±1.1 pt, ψ ±1.0 %** *(SCALED)* |
| **SRV2** | **Eckardt** | Same lab lineage (DLR), but **decades apart and a different rig**. Weak. Widened accordingly, and SRV2's transonic regime is harder to instrument than Eckardt's subsonic one. | **PR ±1.5 %** *(SCALED — WEAK)* |

> **CC3's scaling is defensible; SRV2's is thin.** Say so both times. And note the irony recorded in
> `19-validation-matrix.md`: **CC3's shared rig, which makes its uncertainty scaling strong, is exactly
> what disqualifies it from testing rig bias.** The same fact cuts both ways, and the paper must not
> use it in one direction while ignoring the other.

---

## 4. The floor under every claim in the paper

- **A model cannot be validated tighter than the rig can resolve.** HECC's PR floor is ±0.16 %; a band
  tighter than that is unverifiable *by the instrument*, whatever the model says.
- **NASA's own design CFD missed HECC's measured efficiency by 2.7 points.** A meanline model claiming
  ±1 % would be claiming to **beat NASA's CFD** — which should provoke suspicion, not confidence.
- **Only ONE quantity in this project is falsified beyond the instrument: stage PR (33.5×, post-E-R3).**
  η is inside its band. ψ is at 1.28×. **The paper's central claim rests on PR alone, and it must say so.**
