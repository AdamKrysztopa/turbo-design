# 08 — Reynolds number and the real HECC test condition (Item 5a)

**Status:** analysis complete, no code changed. Patch specification in §7.

---

## VERDICT (read this first)

> **Solving at P0 = 101,325 Pa / T0 = 288.15 K with `mdot = mdot_corrected` and
> `rpm = N_corrected` is CORRECT.** That is exactly what corrected flow and corrected speed
> are *for*. The rig's suppressed inlet (11 psia) is **already normalised out** of every
> number we validate against (PR_tt, η, ψ, ṁ_c). We are not comparing a standard-day model
> to a suppressed-inlet measurement — we are comparing two points on the same corrected map.
>
> **The ONLY residual is Reynolds number, and it is small.** Re-solving the model at the
> true rig condition, with the correctly de-corrected mass flow, and with *every* friction
> coefficient re-evaluated at the true rig Reynolds number, moves stage η_poly by
> **−0.079 points**. Against a ~1.5–1.7 point deficit, **Reynolds closes at most 5 %.**
> It is not where the missing loss is.

---

## 1. The rig inlet condition — primary sources

### 1.1 The suppression is real, and NASA says why

`research/notes/_medic_raw.txt:4093` (NASA/CR—2014-218114/REV1, §8.1):

> "Due to limits on the rig axial thrust balance capability, testing was performed with a
> **suppressed inlet** so that the higher-speeds on the map could be reached. The speedline
> data evaluated here covers 70 percent (RDG 3840 to 3862) … 100 percent (RDG 3616 to 3635)
> and 105 percent (RDG 3693 to 3713) corrected speed."

### 1.2 The magnitude: 11 psia

`_medic_raw.txt:5435–5442` (§9.2, "Impact of Suppressed Inlet"):

> "Since the HECC testing was conducted at suppressed inlet (as discussed in Section 7.0),
> UTCFD was then used to assess the impact of lower inlet total pressure on the performance.
> Figure 140 presents the adiabatic efficiency computed with inlet total pressure of
> **14.7 psi, and with 11 psi** (using the baseline k-ω turbulence model). The performance
> delta that was observed was about **0.6 pt. in total-to-total adiabatic efficiency, which
> roughly corresponds to the performance reduction due to the Reynolds number effect** which
> the reduction in inlet pressure would produce. Note that the **choke flow is also reduced
> by about 1 percent**."

Corroborated in the root-cause summary, `_medic_raw.txt:6917–6919`:

> "These revealed that suppressed inlet plays a detrimental role on the performance — about
> **0.6 pt reduction in peak adiabatic efficiency** was observed, as well as **1 percent
> reduction in choke flow**."

And in the efficiency roll-up, `_medic_raw.txt:6005–6006`:

> "The polytropic efficiency measured in test of 85.5 percent is also shown — note that the
> rig **operates with a suppressed inlet**."

**11 psia × 6894.757 Pa/psi = 75,842 Pa.** The figure quoted in the task is confirmed against
the primary source. δ = 75,842 / 101,325 = **0.74851**.

Figure 106 (`_medic_raw.txt:4400–4415`) plots `Po1/Patm` against inlet corrected flow for every
speedline: it runs from ≈0.95 at 70 % Nc down to ≈0.70 at 105 % Nc, with the 100 % Nc line
(RDG 3616) at ≈0.75. **0.75 × 14.7 = 11.0 psia** — the section-9.2 number and the figure agree,
and the suppression is **speed-dependent**, not a single constant. 11 psia is the 100 % Nc value,
which is the point we validate.

### 1.3 14.7 psia appears in the report — it is NOT the test condition

`_medic_raw.txt:2893–2896` is the **rig-limits / mechanical-design target** table:

> "Inlet Total Pressure, psia — Design Point 14.7 psia
>  Inlet Total Temperature, °F — Design Point 59 °F"

That is a **design-intent** boundary condition (and 59 °F = 288.15 K, i.e. standard day). All
LEO/pre-test CFD used it (`:1217`: "Assumed inlet conditions for all LEO simulations include
standard day conditions"). It is not what the rig ran. Anyone grepping for "inlet total
pressure" lands on this table first; that is the trap.

### 1.4 Inlet total temperature

The report gives **no** measured rig inlet T0. The suppression device is a **pressure**
throttle upstream of the plenum; temperature is ambient. This matches CC3's documented
behaviour exactly (`data/cc3/design_point.yaml:58–60`, quoting Kulkarni et al.):

> "Inlet total temperature was assumed constant 288.15 Kelvin (standard-day temperature;
> only inlet PRESSURE is suppressed on this rig, not temperature)."

So **θ ≈ 1.0**, and the correction is effectively **pressure-only**. (If the true rig T0 were,
say, 300 K, θ = 1.041 — this would change nothing in §2 below, because corrected flow removes
it; it would shift Re by −4 % via ρ and +3 % via μ, i.e. ≈ 1 % net. Negligible.)

### 1.5 DO NOT confuse HECC with CC3

| machine | suppressed inlet P0 | source |
|---|---|---|
| **CC3** | **85,360 Pa** (≈12.4 psia) | Kulkarni et al., §IV — `data/cc3/design_point.yaml:49` |
| **HECC** | **75,842 Pa** (11 psia) | Medic §9.2 — `_medic_raw.txt:5438` |

Two different rigs, two different suppression levels. They are not interchangeable, and both
rigs' *corrected* data is what we validate against, so neither number enters the solve.

---

## 2. Is solving at 101,325 / 288.15 with ṁ = ṁ_corr right? — THE ALGEBRA

### 2.1 Definitions (NASA nomenclature, `_medic_raw.txt:994–1005`)

    theta = T01 / 288.15          delta = P01 / 101325
    mdot_corr = mdot * sqrt(theta) / delta            [inlet corrected mass flow]
    N_corr    = N / sqrt(theta)                       [corrected speed]

`data/hecc/design_point.csv` carries `mdot_corr_inlet_kgs = 4.92692` and `rpm = 21789`. Per
`data/hecc/UNCERTAINTY.md:51`, speed is "**corrected to standard** day". Both of the numbers we
feed the solver are therefore already corrected quantities. This matters: the pair must be
consistent, and it is.

### 2.2 The similarity argument

For a fixed-γ ideal gas the compressor's nondimensional solution is a function of exactly four
groups plus geometry:

    PR, eta, psi  =  F( mdot*sqrt(R*T01)/(A*P01),   N*D/sqrt(R*T01),   gamma,   Re )
                         \_______ = f(mdot_corr) _______/  \__ = f(N_corr) __/

    because   mdot*sqrt(R*T01)/(A*P01)  =  [sqrt(R*288.15)/(A*101325)] * mdot_corr
              N*D/sqrt(R*T01)           =  [D/sqrt(R*288.15)]          * N_corr

Fixing `(mdot_corr, N_corr)` fixes both flow groups **exactly**, whatever `(P01, T01)` you
choose to evaluate them at. So the model solved at

    (P0 = 101325, T0 = 288.15, mdot = 4.9269, N = 21789)      [what we do]

and the rig running at

    (P0 =  75842, T0 = 288.15, mdot = 3.6878, N = 21789)      [the real thing; 4.9269*delta]

**must return the same PR, the same η, the same ψ, the same Mach numbers — up to Re.**

### 2.3 It holds in *this* code, not just in principle

Every internal loss in `turbodesign/centrifugal/losses.py` is a Δh in J/kg built from velocities
and *ratios* of densities → invariant under a uniform density scaling. The one parasitic term
that carries an absolute density, disc friction (`Δh_df ∝ ρ̄·D2²·U2³/ṁ`), is *also* invariant,
because ρ̄ ∝ δ and ṁ ∝ δ scale together — the ratio is untouched. Same for the diffusion system:
`VanelessSpace.Cf`, and the vaned-diffuser/EGV loss coefficients, are all pure coefficients.

**Numerically verified** (full Oh-1997 set + full diffusion system, backsweep −37.5, HECC design
point; run at both conditions):

| | 101,325 Pa, ṁ = 4.9269 | 75,842 Pa, ṁ = 3.6878 | Δ |
|---|---|---|---|
| ψ | 0.81252 | 0.81283 | **+0.00031** |
| impeller PR | 5.22557 | 5.22557 | **+0.000000** |
| stage PR | 4.89805 | 4.89810 | **+0.00005** |
| stage η_poly | 0.87430 | 0.87405 | **−0.025 pts** |

The impeller PR is invariant to **six decimal places**. The residual −0.025 pts on η_poly comes
from a *single* place: `ImpellerDiscFrictionDaily`, whose `Kf = 0.102·G^0.1·Re2^-0.2` is the only
Re-dependent coefficient in the whole model. Its loss rises 1250.8 → 1325.4 J/kg (+5.96 %,
= 1.336^0.2 exactly).

### 2.4 VERDICT — unambiguous

**Our practice is CORRECT.** Corrected flow *is* the normalisation to standard day; solving at
standard day with the corrected flow is not an approximation, it is the definition. There is no
"suppressed-inlet bug" in the driver. The measured PR_tt = 4.6847 and η_poly = 0.8553 we compare
against are corrected-map quantities and are the right targets.

**The only thing corrected flow does NOT normalise is Reynolds number** — the classic, known
limitation of corrected-parameter similarity (Re appears in the group list above; ṁ_c and N_c do
not fix it). NASA says so themselves in §9.2: the 0.6 pt they measure between 14.7 and 11 psi
"roughly corresponds to the performance reduction due to the **Reynolds number effect**."

---

## 3. The actual Reynolds numbers

Model state at the HECC design point (backsweep −37.5, full Oh set), μ = 1.81e−5 Pa·s
(`state.py:70`, ISA at 288.15 K, held constant):

| quantity | our solve (101,325 Pa) | true rig (75,842 Pa) | ratio |
|---|---|---|---|
| ρ₁ (inducer, static) | 1.1254 kg/m³ | 0.8424 kg/m³ | 1.336 |
| ρ₂ (impeller exit, static) | 2.7461 kg/m³ | 2.0555 kg/m³ | 1.336 |
| W̄ (Jansen mean rel. velocity) | 103.4 m/s | 103.4 m/s | 1.000 |
| d_h (Jansen hydraulic dia.) | 16.82 mm | 16.82 mm | 1.000 |
| L̃/d_h | 31.26 | 31.26 | 1.000 |
| **Re_passage = ρ̄·W̄·d_h/μ** | **1.86 × 10⁵** | **1.39 × 10⁵** | **1.336** |
| **Re₂ = U₂·D₂·ρ₂/μ** (disc friction) | **3.23 × 10⁷** | **2.41 × 10⁷** | **1.336** |

Both Reynolds numbers are **over-predicted by exactly 1/δ = 1.336×** by solving at standard day.
Everything velocity- and length-based is bit-identical, as §2 requires.

### 3.1 The two Re-using correlations

**`ImpellerSkinFrictionJansen` (`losses.py:290–361`)** — `Cf = 0.004`, Galvas NASA TN D-7487
(1973). **Re-INDEPENDENT as coded.** Δh_sf = 2·Cf·(L̃/d_h)·W̄² = **2676 J/kg = 1.44 % of the
Euler work (185,256 J/kg)**. It is a *small* term.

**`ImpellerDiscFrictionDaily` (`losses.py:702–760`)** — `Kf = 0.102·G^0.1/Re₂^0.2` for
Re₂ > 3e4. **Genuinely Re-dependent.** Re₂ ≈ 3e7, so we are 3 orders above the laminar branch and
the disputed 3e4-vs-3e5 transition point is irrelevant, as the docstring already says. Because
Kf ∝ Re₂^−0.2, the 1.336× Re error → Kf under-predicted by 1.336^0.2 = **5.96 %**, i.e.
Δh_df = 1251 J/kg where the rig Re gives 1325 J/kg. **+75 J/kg on a 197,013 J/kg actual work →
−0.025 η points.** That is the entire pressure-condition effect currently in the model.

### 3.2 A *bigger* Re error than the inlet pressure: constant μ

`state.py:70` holds `μ = 1.81e−5` (ISA, 288.15 K) everywhere. But the impeller-exit **static**
temperature is **397.9 K**, where Sutherland gives μ = 2.276e−5 — **26 % higher**.

    Re2 (ISA mu, 288 K)        = 3.225e7
    Re2 (Sutherland at T2=398) = 2.564e7      ratio 1.258

So the constant-μ assumption over-predicts Re₂ by **1.258×** — nearly as large as the 1.336×
from ignoring the suppressed inlet, and in the same direction. Together they over-predict Re₂ by
**1.68×**, under-predicting Kf by 10.7 %. On the passage Re the same effect (μ at the T-mean of
338 K = 2.021e−5) drops Re_passage from 1.86e5 to **1.67e5**.

**This is a real defect and it is not the one we went looking for.** It costs about the same as
the thing the item was raised about. Neither costs enough to matter (§5).

---

## 4. A Re-dependent skin-friction closure — options and citations

The Fanning coefficient `Cf` is what Jansen's Δh needs (`Δh = 2·Cf·(L̃/d_h)·W̄²`). Beware: most
pipe-flow correlations are quoted for the **Darcy–Weisbach f**, and **Cf = f/4**.

| closure | formula (Fanning Cf) | source | validity | Cf @ Re=1.86e5 | Cf @ Re=1.39e5 |
|---|---|---|---|---|---|
| **Galvas (current)** | `Cf = 0.004` (fixed) | Galvas, M.R., NASA TN D-7487 (1973), "Skin friction loss" input | HECC-scale machines; no Re range stated | 0.00400 | 0.00400 |
| **Blasius (1913)** | `Cf = 0.0791·Re^-0.25` | Blasius, H., "Das Ähnlichkeitsgesetz bei Reibungsvorgängen in Flüssigkeiten", *Forschungsheft* 131, VDI, 1913. (Standard text form: White, *Fluid Mechanics*, 7th ed., Eq. 6.38) | smooth wall, **4e3 < Re < 1e5** — HECC is at 1.4–1.9e5, i.e. **just above the fitted range** | 0.00381 | 0.00409 |
| **Prandtl 1/7-power** | `Cf = 0.046·Re^-0.2` | von Kármán/Prandtl power-law; e.g. White, *Viscous Fluid Flow*, 3rd ed., Eq. 6.59; Schlichting, *Boundary-Layer Theory*, 8th ed., §17.1 | smooth wall, **5e4 < Re < 1e6** — HECC **inside** range | 0.00406 | 0.00431 |
| **Colebrook–White, via Swamee–Jain** | `f = 0.25 / [log10(ks/(3.7·d_h) + 5.74/Re^0.9)]²`, **`Cf = f/4`** | Colebrook, C.F. (1939), *J. Inst. Civ. Eng.* 11, 133–156; explicit form: Swamee, P.K. & Jain, A.K. (1976), "Explicit equations for pipe-flow problems", *ASCE J. Hydraulics Div.* **102**(HY5), 657–664, Eq. 6 | **5e3 ≤ Re ≤ 1e8**, **1e-6 ≤ ks/D ≤ 1e-2** — HECC inside on both | 0.00394 (ks=0)<br>0.00448 (ks=5 µm) | 0.00417 (ks=0)<br>0.00465 (ks=5 µm) |

### 4.1 The finding that matters here

**Galvas's fixed Cf = 0.004 is, at HECC's design-point passage Reynolds number, essentially the
correct smooth-wall value.** Blasius says 0.00381, Colebrook-smooth says 0.00394, the
1/7-power law says 0.00406. Galvas 0.004 sits in the middle of them. **The fixed coefficient is
not wrong at this operating point — it is right by construction, because Galvas fitted it to
machines of this class.** That kills the hypothesis that a Re-blind Cf is hiding a big loss.

### 4.2 What is genuinely NOT justified

- **The roughness `ks` for HECC is unmeasured.** The report gives no surface finish. Any
  Colebrook evaluation needs it, and `ks = 5 µm` (a typical finish-machined/polished impeller,
  Ra ~1–3 µm) is **# UNVERIFIED for this machine**. Do not adopt a closure that silently
  introduces a new unmeasured knob to close a gap — that is knob #4 (`STATUS.md` §8).
- **Blasius is outside its fitted range** at HECC's Re (1.4–1.9e5 vs. a 1e5 ceiling). Per
  docs/PHYSICS-RULES.md ("a correlation outside its fitted range is an error, not an extrapolation") it is
  disqualified. **The 0.046·Re^-0.2 form and Colebrook/Swamee–Jain are both in range.**
- **The fixed Cf is only defensible *at this Re*.** The validation matrix (`03-validation-matrix.md`)
  runs 5 machines at 3 different inlet pressures (Eckardt ~1 atm, CC3 85.4 kPa, HECC 75.8 kPa)
  and out to off-design flows. **A Re-independent Cf silently assumes every machine and every
  operating point shares HECC's Reynolds number.** That is the real reason to add Re dependence
  — *portability across the matrix*, NOT closing HECC's 1.7 points.

### 4.3 Two bugs found in the (unreachable) upstream `otac.py` while checking this

- `otac.py:735` — `Cf = 0.25/(log10(ks/(3.7·Dh) + 5.74/Re^0.9))²` is the **Darcy f**, used
  directly as the **Fanning Cf**. **Missing the /4. This is 4× too much skin friction.**
- `otac.py:702` — `Cf = 0.26/Re^0.25`. Blasius's Fanning coefficient is **0.0791**, not 0.26.
  Neither 0.26 nor any published constant I can find matches; **# UNVERIFIED, probably wrong.**

Both live in the `LossType.Enthalpy` dead path (they compute nothing today). Flagged, not fixed —
they are defects in upstream's own loss suite, out of scope for this item and for this branch.

---

## 5. Does Reynolds close the 1.7-point gap? — NO. Here are the numbers.

Two configurations were run and they agree on every **delta**:

- `my_scripts/hecc_stage.py::build(-37.5)` — the actual driver: **ψ 0.8125 / stage PR 4.8653 /
  η_poly 0.8706** (the task quotes 4.862 / 0.8702; within run-to-run drift).
- an independent reconstruction without the diffuser throat areas: ψ 0.8125 / PR 4.8980 /
  η_poly 0.8743.

The Cf sweep below is on the reconstruction; **the driver reproduces its deltas exactly**
(driver: rig condition −0.025 pt, fully Re-consistent −0.078 pt; reconstruction: −0.025 pt,
−0.079 pt). The conclusion is configuration-independent.

**NASA measured: ψ = 0.81, stage PR = 4.6847, stage η_poly = 0.8553.**

| case | Cf | ψ | stage PR | η_poly | Δη vs baseline |
|---|---|---|---|---|---|
| **std day, Galvas fixed (CURRENT)** | 0.00400 | 0.8125 | 4.8980 | 0.8743 | — |
| rig condition, Galvas fixed | 0.00400 | 0.8128 | 4.8981 | 0.8740 | **−0.025 pt** |
| rig condition, Blasius Cf(Re_rig) | 0.00409 | 0.8126 | 4.8948 | 0.8739 | **−0.041 pt** |
| rig condition, 0.046·Re^-0.2 | 0.00431 | 0.8120 | 4.8876 | 0.8735 | **−0.076 pt** |
| rig condition, Colebrook ks = 5 µm | 0.00465 | 0.8111 | 4.8758 | 0.8729 | **−0.133 pt** |
| rig condition, Colebrook ks = 10 µm | 0.00502 | 0.8101 | 4.8630 | 0.8723 | **−0.196 pt** |
| **fully Re-consistent** (rig cond., impeller Cf **and** vaneless Cf both scaled Re^-0.2) | 0.00424 | 0.8122 | 4.8886 | 0.8735 | **−0.079 pt** |
| *rig cond., Cf = 0.008 (2×, physically absurd)* | 0.00800 | 0.8023 | 4.7581 | 0.8668 | *−0.746 pt* |
| *rig cond., Cf = 0.020 (5×)* | 0.02000 | — | — | — | ***impeller CHOKES*** (ṁ_sonic = 2.51 kg/s < 3.69 required) |

Same sweep, run on the driver itself (`hecc_stage.py`):

| case | ψ | stage PR | η_poly | Δη |
|---|---|---|---|---|
| std day, Galvas fixed (CURRENT) | 0.8125 | 4.8653 | 0.8706 | — |
| rig condition, Galvas fixed | 0.8128 | 4.8654 | 0.8703 | **−0.025 pt** |
| fully Re-consistent | 0.8122 | 4.8561 | 0.8698 | **−0.078 pt** |

### The arithmetic of why it cannot work

Skin friction is **1.44 % of the Euler work** (2676 of 185,256 J/kg). To buy 1.7 η points you
need ≈ 3,150 J/kg of extra loss — that is **2.2× the entire existing skin-friction term**, i.e.
Cf ≈ 0.0087. **Doubling Cf to 0.008 buys only 0.75 pt and drags ψ down to 0.802** (away from the
measured 0.81, which we currently match). Getting the remaining point requires Cf ≈ 0.02 — **5×
any published value, and the impeller chokes before it gets there.**

**The best defensible Re correction is worth 0.04–0.20 η points. It closes 3–12 % of the gap and
it costs ψ.** Reported, not tuned.

### 5.1 The model under-predicts NASA's own Reynolds sensitivity by ~8×

NASA's CFD says 14.7 → 11 psi costs **0.6 pt** (§9.2). Our fully Re-consistent model says
**0.079 pt**. The model is **~8× less Re-sensitive than the machine**. That is itself a finding,
and it has a clear cause: in the real machine Re affects **every boundary layer in the stage**,
and **85 % of our stage's total-pressure loss is in the diffusion system** (P0: 529.5 kPa at
impeller exit → 525.7 after the vaneless space → **497.8 after the vaned diffuser** → 496.3 after
the EGV; the vaned diffuser alone destroys 27.6 % of P01, seven times the vaneless space's 3.7 %).
Our vaned-diffuser and EGV losses are **cascade-coefficient models with no Re at all**. Making the
impeller's Cf Re-dependent while the diffuser stays Re-blind cannot reproduce a stage-level Re
effect. **Where the loss is, is where the missing Re-sensitivity is — and it is the same place
the missing 1.7 points most likely are.**

---

## 6. What this item does and does not license

- ✅ It **confirms** the 101,325 Pa solve. No driver change is needed for correctness.
- ✅ It **finds** an independent, unrelated Re defect (constant μ, §3.2) worth 1.26× on Re₂.
- ✅ It **finds** two upstream `otac.py` bugs (§4.3).
- ❌ It **does not** explain the 1.7-point deficit. Nothing here is licence to move Cf, and
  **`Cf` must not become the fourth free knob.** Cf = 0.004 is the published Galvas value AND
  it agrees with three independent smooth-wall closures at HECC's Re (§4.1) — it is doubly
  anchored. Leave it anchored.
- 👉 It **redirects** the search: the loss is in the **diffusion system** (85 % of the stage's
  ΔP0), not in the impeller's wetted wall.

---

## 7. PATCH SPECIFICATION (exact; apply manually, nothing below has been applied)

Three patches. **P1 and P2 are corrections. P3 is documentation. None of them changes the frozen
coefficient set: Cf's default stays 0.004, Galvas, published.**

---

### P1 — `turbodesign/centrifugal/state.py`: Sutherland viscosity (a real Re error, §3.2)

**File:** `turbodesign/centrifugal/state.py`
**Lines:** 64–70 (inside `class Air`), plus a new method after `speed_of_sound` (line 83).

**BEFORE** (lines 64–70):
```python
    # Dynamic viscosity, Pa*s. ISA standard-atmosphere value for air at 288.15 K
    # (ISO 2533:1975 / Sutherland's law reference point -- e.g. White, "Viscous Fluid
    # Flow", Table 1.3). Held CONSTANT, consistent with this class's existing
    # constant-cp/constant-R simplification. Needed from slice 3/4 onward for the
    # Reynolds numbers in the Jansen skin-friction and Daily & Nece disc-friction
    # correlations (turbodesign.centrifugal.losses); slices 1/2 never reference it.
    mu: float = 1.81e-5
```

**AFTER**:
```python
    # Dynamic viscosity, Pa*s. ISA standard-atmosphere value for air at 288.15 K
    # (ISO 2533:1975 -- e.g. White, "Viscous Fluid Flow", Table 1.3). This is the
    # REFERENCE value only; use `viscosity(T)` for the local value.
    #
    # HOLDING mu CONSTANT IS A REAL Re ERROR, NOT A ROUNDING ONE. The HECC impeller-exit
    # STATIC temperature is 398 K, where Sutherland gives mu = 2.276e-5 -- 26% above the
    # 288 K value. Using mu(288 K) at the impeller exit over-predicts
    #     Re2 = U2*D2*rho2/mu   by 1.258x (3.23e7 -> the true 2.56e7),
    # which under-predicts Daily & Nece's Kf ~ Re2^-0.2 by 4.7%. That is the SAME ORDER as
    # the error from ignoring the rig's suppressed inlet (1.336x on Re; see
    # docs/centrifugal/08-reynolds-and-test-condition.md S3.2). Neither is large enough to
    # matter at the HECC design point (0.03 eta pts each), but both are wrong, and both grow
    # as the validation matrix spans machines at different inlet pressures and temperatures.
    mu_ref: float = 1.81e-5

    @property
    def mu(self) -> float:
        """DEPRECATED alias for the 288.15 K reference viscosity. Kept so existing
        call sites (losses.ImpellerDiscFrictionDaily) do not break silently; they
        should move to `viscosity(T)` -- see P2."""
        return self.mu_ref
```

and append to `class Air`, after `speed_of_sound` (currently ends line 83):
```python
    def viscosity(self, T: float) -> float:
        """Sutherland's law for air, mu(T) in Pa*s.

            mu = 1.458e-6 * T**1.5 / (T + 110.4)

        Sutherland, W. (1893), "The viscosity of gases and molecular force",
        Philosophical Magazine S.5, 36:223, 507-531. Constants for air (S = 110.4 K,
        C1 = 1.458e-6 kg/(m*s*sqrt(K))): White, F.M., "Viscous Fluid Flow", 3rd ed.,
        Eq. (1-36) and Table 1-2. Validity: 100 K < T < 1900 K, low pressure -- the
        HECC range (278-500 K) is comfortably inside.

        Returns 1.7894e-5 at 288.15 K, within 1.1% of the ISA value in `mu_ref`.
        """
        return 1.458e-6 * T**1.5 / (T + 110.4)
```

---

### P2 — `turbodesign/centrifugal/losses.py`: evaluate Re at the LOCAL viscosity

**File:** `turbodesign/centrifugal/losses.py`
**Lines:** 738 and 749–752 (`ImpellerDiscFrictionDaily`).

**BEFORE** (line 738):
```python
    mu: Optional[float] = None  # Pa*s; None -> state.fluid.mu (ISA constant, state.py)
```
**AFTER**:
```python
    mu: Optional[float] = None  # Pa*s; None -> state.fluid.viscosity(state.T2), Sutherland
```

**BEFORE** (lines 749–752):
```python
        mu = self.mu if self.mu is not None else state.fluid.mu
        rho_bar = 0.5 * (state.rho1 + state.rho2)

        Re2 = max(abs(U2) * D2 * state.rho2 / mu, 1.0)
```
**AFTER**:
```python
        # Re2 is a DISC-FACE Reynolds number, so it is evaluated on the impeller-exit
        # STATIC state -- density AND viscosity. Using the 288 K reference viscosity here
        # over-predicts Re2 by 1.26x at HECC (T2 = 398 K) and hence under-predicts
        # Kf ~ Re2^-0.2 by 4.7%. See docs/centrifugal/08-reynolds-and-test-condition.md S3.2.
        mu = self.mu if self.mu is not None else state.fluid.viscosity(state.T2)
        rho_bar = 0.5 * (state.rho1 + state.rho2)

        Re2 = max(abs(U2) * D2 * state.rho2 / mu, 1.0)
```

> **Expected effect, so it can be checked:** `Re2` 3.225e7 → 2.564e7, `Δh_df` 1251 → 1310 J/kg,
> stage η_poly −0.020 pt, ψ +0.0002. If the numbers move by more than that, the patch is wrong.

**Also update the docstring claim at `losses.py:723`** ("HECC's Re2 is ~3e7 either way") →
"~2.6e7 (Sutherland) / 3.2e7 (ISA-constant mu); three decades above either candidate transition,
so the choice remains immaterial here."

---

### P3 — `turbodesign/centrifugal/losses.py`: document *why* Cf = 0.004 stays, and its limit

**File:** `turbodesign/centrifugal/losses.py`
**Lines:** 320–328 (`ImpellerSkinFrictionJansen` docstring tail + the `Cf` field).

**BEFORE** (lines 320–328):
```python
    ``Cf = 0.004`` is Galvas's fixed input (NASA TN D-7487 (1973), "Skin friction loss",
    verified verbatim) -- notes S5.0: "a perfectly defensible default for a preliminary
    code", chosen over the UNVERIFIED Blasius-type fit CIMdes uses because it carries an
    actual primary citation. Overridable via the constructor for a case with a known
    Moody/Colebrook roughness.
    """

    kind: ClassVar[Literal["internal", "parasitic"]] = "internal"
    Cf: float = 0.004  # Galvas TN D-7487 (1973), verified verbatim; see class docstring.
```

**AFTER**:
```python
    ``Cf = 0.004`` is Galvas's fixed input (NASA TN D-7487 (1973), "Skin friction loss",
    verified verbatim) -- notes S5.0: "a perfectly defensible default for a preliminary
    code", chosen over the UNVERIFIED Blasius-type fit CIMdes uses because it carries an
    actual primary citation. Overridable via the constructor for a case with a known
    Moody/Colebrook roughness.

    WHY IT IS NOT MADE Re-DEPENDENT (item 5a, docs/centrifugal/08-reynolds-and-test-condition.md)
    ---------------------------------------------------------------------------------------
    Cf = 0.004 is DOUBLY anchored at HECC's design point. The Jansen passage Reynolds number
    there is Re = rho_bar*W_bar*d_h/mu = 1.9e5 (1.4e5 at the rig's true suppressed inlet), and
    the published smooth-wall closures all land on Galvas's number:

        Blasius (1913)          Cf = 0.0791*Re^-0.25  -> 0.00381   (Re range 4e3-1e5:
                                                                    HECC is ABOVE it -- do
                                                                    not use, docs/PHYSICS-RULES.md)
        Prandtl 1/7-power       Cf = 0.046 *Re^-0.2   -> 0.00406   (5e4-1e6: in range)
        Colebrook-White (1939),
        Swamee-Jain (1976) expl. Cf = f/4, f = 0.25/[log10(ks/(3.7 d_h) + 5.74/Re^0.9)]^2
                                                      -> 0.00394   (smooth, ks=0)
                                                      -> 0.00448   (ks = 5 um, UNVERIFIED
                                                                    for this machine)

    NOTE the /4: Swamee-Jain returns the DARCY f; Jansen's dh needs the FANNING Cf = f/4.
    (turbodesign/loss/compressor/otac.py:735 omits it -- 4x too much friction. Dead code
    today, and an upstream defect: out of scope for this branch.)

    So a Re-dependent Cf changes essentially nothing HERE: re-solving at the true rig
    condition with Cf(Re_rig) moves stage eta_poly by 0.04-0.13 pt and moves psi AWAY from
    the measured 0.81. It cannot supply the ~1.7 pt of missing loss: skin friction is only
    1.44% of the Euler work, so 1.7 pt needs Cf ~ 0.0087 (2.2x any published value), and
    Cf = 0.02 chokes the impeller.

    THE LIMIT OF THIS DEFENCE: Cf = 0.004 is right *at HECC's Reynolds number*. It is a
    frozen constant, so it silently assumes every machine in 03-validation-matrix.md shares
    that Re -- they do not (Eckardt ~1 atm, CC3 85.4 kPa, HECC 75.8 kPa, plus off-design).
    If a machine in the matrix lands outside Re ~ 1e5-1e6, THAT is when this must become
    Cf = 0.046*Re^-0.2 (in-range, primary-cited) -- as a portability fix across the matrix,
    never as a tuning knob for a single point.
    """

    kind: ClassVar[Literal["internal", "parasitic"]] = "internal"
    Cf: float = 0.004  # Galvas TN D-7487 (1973), verified verbatim; see class docstring.
    # DO NOT tune this to close an efficiency gap. It is a published value that independently
    # agrees with three smooth-wall closures at HECC's Re (see docstring). It is not a knob.
```

---

### P4 (documentation, no code) — record the test condition next to the data

**File:** `data/hecc/design_point.csv`
**Line:** 1 (prepend a comment header; the file currently starts straight at the CSV header row).

**BEFORE** (line 1):
```
speed_pct,rpm,mdot_corr_inlet_kgs,mdot_corr_exit_kgs,PR_tt,eta_tt,eta_poly,work_factor,M_exit,alpha_exit_deg,stall_margin_pct
```
**AFTER**:
```
# HECC 100% Nc design point, NASA/CR-2014-218114/REV1 Table 5 / Table A.4(a).
#
# TEST CONDITION: the rig ran with a SUPPRESSED INLET, p0,1 = 11 psia = 75,842 Pa, NOT
# standard day. Medic et al. S9.2 (_medic_raw.txt:5438): "the adiabatic efficiency computed
# with inlet total pressure of 14.7 psi, and with 11 psi"; S8.1 (:4093): "Due to limits on
# the rig axial thrust balance capability, testing was performed with a suppressed inlet".
# The 14.7 psia / 59 F pair that appears at _medic_raw.txt:2893 is the MECHANICAL-DESIGN
# TARGET, not the test condition. Inlet T0 is ambient (only pressure is suppressed) -> theta ~ 1.
# DO NOT confuse this with CC3's suppressed inlet of 85,360 Pa (data/cc3/design_point.yaml:49).
#
# EVERY NUMBER BELOW IS A CORRECTED-MAP QUANTITY. mdot_corr = mdot*sqrt(theta)/delta and
# rpm is the CORRECTED speed. Therefore solving the model at standard day (101,325 Pa /
# 288.15 K) with mdot = mdot_corr_inlet_kgs and rpm = rpm is CORRECT and is what
# corrected parameters exist to permit -- it is not an approximation. See
# docs/centrifugal/08-reynolds-and-test-condition.md S2 for the algebra and the numerical
# proof (impeller PR invariant to 6 decimals between the two conditions).
#
# THE ONE THING CORRECTED FLOW DOES NOT NORMALISE IS REYNOLDS NUMBER. Solving at standard
# day over-predicts Re by 1/delta = 1.336x. NASA's own CFD puts the 14.7->11 psi Reynolds
# penalty at 0.6 pt of adiabatic efficiency (S9.2) and 1% of choke flow; our model reproduces
# only 0.08 pt of that, because 85% of the stage's P0 loss is in the Re-blind diffusion system.
speed_pct,rpm,mdot_corr_inlet_kgs,mdot_corr_exit_kgs,PR_tt,eta_tt,eta_poly,work_factor,M_exit,alpha_exit_deg,stall_margin_pct
```

> ⚠️ **Check the loader first.** If anything parses `data/hecc/design_point.csv` without
> `comment='#'` / `skiprows`, this header will break it. `data/hecc/vane_angles.csv` already
> carries `#` comments, so the convention exists — but verify before applying P4.

---

## 8. Open items this analysis creates

| | item | where |
|---|---|---|
| 1 | **The diffusion system carries 85 % of the stage ΔP0 and has no Reynolds number at all.** This is where the model's missing 8× Re-sensitivity lives, and probably where the 1.7 pts live. | `turbodesign/centrifugal/diffusion.py` |
| 2 | `VanelessSpace.Cf = 0.005` is `# UNVERIFIED` (diffusion.py:184–197) and Re-blind — same defect as the impeller's, without the Galvas anchor to defend it. | `diffusion.py:197` |
| 3 | The suppression is **speed-dependent** (Figure 106: 0.95 → 0.70 across 70–105 % Nc). When slices 9–11 run the multi-speed map, each speedline sits at a **different Re**. A Re-blind model cannot get the *shape* of the map right across speeds even if it gets each point's corrected flow right. | `03-validation-matrix.md` |
| 4 | `otac.py:735` Darcy-vs-Fanning (4×); `otac.py:702` `Cf = 0.26/Re^0.25` unciteable. | upstream's own loss suite — out of scope here |
