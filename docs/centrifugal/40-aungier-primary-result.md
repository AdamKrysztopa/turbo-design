# E-R10 — AUNGIER (1995), THE PRIMARY, OPENED AND SCORED

**Source, HELD:** Aungier, R.H. (1995), *"Mean Streamline Aerodynamic Performance Analysis of
Centrifugal Compressors,"* **ASME J. Turbomachinery 117(3):360–366**, doi:10.1115/1.2835669.
`research/papers/AUNGIER_1995_DO-NOT-OPEN-BEFORE-READING-28-AND-29-PREREG.pdf`. Text layer intact;
every equation below was additionally **read off the rendered page image**, because the OCR mangles
subscripts — and subscripts are the entire question.

**Procedure honoured.** `28-prereg-aungier.md` and `29-prereg-aungier-secondary.md` were read **in
full before the PDF was opened**. Neither is edited. Both are **superseded here**, not amended.

> ### ⚠️ WHAT WE HOLD IS **1995**, NOT THE **2000 BOOK**.
> `28` §3 named the **book** as target and Aungier (1995) as its own listed **secondary**. `29` §5
> said either would settle §1b. **We hold the paper.** Everything below is the **1995 primary**.
> Where the book could still differ, it is flagged. **`28` is discharged only as far as 1995
> reaches — and §1b's book-citing source (S1) is now in open conflict with it (§2).**

---

## 1. THE MIXING LOSS — Eq. (26), VERBATIM FROM THE PAGE

> Δq_MIX = 0.5[(W_SEP − W_OUT)/U₂]²
> W_SEP = W₂;  D_eq ≤ 2
> W_SEP = W₂·D_eq/2;  D_eq > 2
> **W²_OUT = [C_m2·A₂/(π·d₂·b₂)]² + W²_u**   (26)
>
> *"where A₂ is the discharge area inside the blades."*

### 1a. The station: **AUNGIER PRINTS NO STATION SUBSCRIPT AT ALL.**

The tangential is bare **`W_u`**. Not `W_u1`. Not `W_u2`. Not `W_u1ξ`. **There is no digit.**

- **Kovář et al. (2021) Eq. (45)'s `W_u1ξ` has NO COUNTERPART IN THE SOURCE.** The subscript `1ξ` is
  **an addition Kovář made**, not a transcription. Our code is byte-faithful to it.
- **Harrison's `W_θ2` is likewise an INTERPRETATION, not a transcription** — but it is the *correct*
  one, and it is forced: **every other symbol in Eq. (26) is at station 2** (`C_m2`, `d₂`, `b₂`,
  `A₂` = *"the discharge area inside the blades"*, and `W_SEP = W₂`). A station-1 tangential inside
  an all-station-2 mixed-out state is incoherent.

**⇒ Q1 (28): CONFIRMED.** Aungier's own form is **NOT** reading A. The inlet-station tangential is
an artefact **introduced downstream of Aungier**. The "acceleration charged as a mixing loss" is
**not Aungier's physics.**

### 1b. The algebraic form: **RELATIVE-difference. The 3–2 head-count was BACKWARDS.**

`29` §1b recorded two incompatible families circulating under Aungier's name and refused to pick a
winner from a head-count. **The primary picks one:**

| family | sources | **is it Aungier 1995?** |
|---|---|---|
| **RELATIVE**: `Δq = ½[(W_SEP − W_OUT)/U₂]²`, `W_OUT = √(Cm_mix² + W_u²)` | S4 Harrison; Kovář | ✅ **YES — this is Eq. (26), exactly.** |
| **MERIDIONAL**: `Δq = ½(Cm_wake − Cm_mix)²`, `Cm_wake = √(W_SEP² − W_u2²)` | S1 Güllü, S2 Sanz, S3 Gong & Chen | ❌ **NO. Not in the 1995 paper.** |

**⇒ Q2 (28): REFUTED.** Aungier's form is not reading C, and not reading D. It is **reading B's
algebra** — the relative-difference form — with the tangential at the exit.

**⇒ 29's readings D, P1, P3, P5 are MOOT.** Reading D is a probe of a form **no primary supports.**

> ### 🛑 THE METHODOLOGY RESULT, AND IT IS SHARP.
> **The secondary majority was right about the STATION and WRONG about the ALGEBRA — in the same
> equation.** Four of five agreed the tangential sits at station 2 (**right**). Three of five wrote
> a meridional difference (**wrong**). **A head-count of secondaries got one axis right and the
> other backwards, and there was no way to tell which from the head-count.**
>
> And **S1 — the ONLY source that cites the BOOK** and says its correlations are taken from it — is
> in the **wrong** family. Either S1 mis-transcribed the book, **or the book genuinely differs from
> the 1995 paper.** *We hold 1995. We cannot yet distinguish these, and we do not pretend to.*

### 1c. The term is BLOCKAGE-DRIVEN, and `28`'s Q2 rationale was wrong

`28` Q2 reasoned: *"no author publishes a loss model that is structurally zero at its own design
point."* **Aungier does.** With `D_eq ≤ 2` (unstalled) and **zero exit blockage**, `A₂ = π·d₂·b₂`
⇒ `C_m,mix = C_m2` ⇒ `W_OUT = W₂ = W_SEP` ⇒ **Δq_MIX ≡ 0.**

**That is not a degeneracy — it is correct physics: no wake, no mixing loss.** The term is switched
on by (i) **exit blockage**, since `A₂` is the area *inside the blades* and is strictly less than the
full annulus `π·d₂·b₂` whenever the blades have thickness, and (ii) the **`D_eq > 2` stall branch**.
It is a **blockage-and-separation** term, not a design-point term.

> ## 🛑 CORRECTION (added after E-R11 measured it — see `42-r11-result.md` §7)
>
> **The paragraph that stood here was WRONG, and it is left visible rather than deleted.**
>
> It argued: *"⇒ It is NOT a tenth 'term that cannot fire.' `losses.py`'s docstring says the
> corrected form is ANALYTICALLY ZERO … That is true only at zero blockage — a condition no real
> impeller satisfies. The docstring overstates it."*
>
> **MEASURED, at each machine's REAL blockage, with the correction adopted:**
> **Eckardt 2.15 J/kg · HECC 0.54 J/kg · CC3 0.00 J/kg** — down from **2769 / 1735 / 1198**.
>
> **THE DOCSTRING WAS RIGHT. I WAS WRONG.** Exit blockage does **not** rescue the term:
> `W_sep = hypot(Cm₂, W_u2)` vs `W_out = hypot(Cm₂(1−B₂), W_u2)`, and in a backswept impeller
> **W_u2 ≫ Cm₂**, so a few per cent off the *meridional* leg moves the *hypotenuse* by a
> **second-order** amount — which is then **squared**.
>
> **Aungier's mixing loss, at the station his own equation implies, is STRUCTURALLY NEAR-ZERO for
> any attached impeller. It can fire ONLY through the `D_eq > 2` stall branch. It is a stall term
> wearing a mixing term's name — the ELEVENTH "term that cannot fire".**
>
> *I asserted the algebra instead of running it. That is the same error this project has now made
> eleven times, and I made it in the document written to correct the last one.*

### 1d. `D_eq` and `ΔW` — our transcription is CORRECT

Aungier Eq. (11)–(12): `W_max = (W₁ + W₂ + ΔW)/2`, `D_eq = W_max/W₂`, `ΔW = 2π·d₂·U₂·I_B/(z·L_B)`.
With no prewhirl `U₂·I_B = C_u2`, so `ΔW = 2π·d₂·C_u2/(z·L_B)` — **exactly what `losses.py` ships.**
`z = Z_FB + Z_SB·L_SB/L` is **Aungier's own nomenclature** (p.361). Our `Z_eff` is his.

---

## 2. Q3 — **DID HIS CALIBRATION SET CONTAIN SPLITTERS OR TRANSONIC INDUCERS?**

### The answer is: **HE DOES NOT SAY. AND WE MUST NOT CLAIM HE HAD NONE.**

- **Table 1 is the ONLY stage data disclosed** — six stages, A–F. Columns: `φ_DES` (0.0093–0.125),
  `M_u` (0.50–1.38), discharge (return channel / volute), diffuser (vaneless / vaned).
  **NO splitter column. NO blade count. NO backsweep. NO tip Mach.**
- The ~100-stage validation set is **never characterised** beyond φ and PR.
- **His METHOD does support splitters** — nomenclature `z = Z_FB + Z_SB·L_SB/L`, and p.360:
  *"When splitter blades are present, the effect of the limiting radius ratio is checked
  independently for full and splitter blades. Hence, extremely short splitter blades will be
  recognized as ineffective in contributing to the impeller work input."*
- **His method also HAS a transonic path** we lack: *"If any of the three entrance relative
  velocities exceeds sonic conditions, normal shock wave relations are used to reduce it to a
  subsonic value and compute a shock loss, Δq_sh"* — plus a supercritical-Mach loss, Eq. (27)–(28).

> **Corrected claim for the paper.** We may **NOT** write *"Aungier's set had no splitters."* The
> defensible statement is: **"Aungier discloses no blade configuration for his validation set at
> all; the only stage data he publishes (Table 1, six stages) omits it. His stated envelope is φ and
> PR — and nothing else."** *That is a weaker claim about splitters and a STRONGER claim about the
> canon: the range that would tell a user whether they are extrapolating was never published.*

### The range, CONFIRMED VERBATIM — and he states it TWICE (abstract **and** Conclusions)

> *"Detailed validation of the analysis against experimental data has been accomplished for over a
> hundred stages, including **stage flow coefficients from 0.009 to 0.15 and pressure ratios up to
> about 3.5.** Its application to turbocharger stages includes pressure ratios up to 4.2, **but with
> test uncertainty much greater than for the data used in the detailed validation studies.**"*

And the Conclusions close with:

> *"**Application of this analysis significantly beyond this range of experience would require
> additional validation studies.**"*

### Our three machines on BOTH axes — `my_scripts/aungier_range_check.py`

| machine | U₂ [m/s] | **φ** | φ in 0.009–0.15? | measured PR | **PR ≤ 3.5?** | M_u |
|---|---|---|---|---|---|---|
| **Eckardt Rotor O** | 293.2 | 0.1176 | ✅ IN | 2.2190 | ✅ **IN** | 0.862 |
| **NASA HECC** | 492.4 | 0.0558 | ✅ IN | 4.6847 | ❌ **OUT** | 1.447 |
| **NASA CC3** | 491.7 | 0.0519 | ✅ IN | 4.1667 | ❌ **OUT** | 1.445 |

- **φ does NOT discriminate.** All three are comfortably inside. **We must stop implying it does.**
- **PR discriminates cleanly, and it is the ONLY published axis that does.**
- **HECC (4.685) exceeds even the turbocharger bound of 4.2** — the bound Aungier himself brackets
  with *"test uncertainty much greater."* CC3 (4.167) is under 4.2 but over 3.5.
- **M_u is context only** — Aungier publishes **no M_u bound**; 1.38 is merely the largest value
  among the six stages he shows. HECC and CC3 exceed it. **Cite it as such, never as a range.**

> # ⭐ THE ONE MACHINE INSIDE AUNGIER'S PUBLISHED RANGE IS THE ONE MACHINE CARRYING THE NEGATIVE SIGN.
> **Confirmed, from the primary, on the PR axis — the only axis he bounds.**

---

## 3. Q/E1.4 — THE LEAKAGE MISSING FACTOR. **SETTLED. AND THE OBVIOUS GUESS WAS WRONG.**

Aungier Eq. (10), **open impellers** (all three of our machines are open/unshrouded):

> I_DF + I_L = C_MD·ρ₂·U₂·r₂²/(2ṁ)  +  **ṁ_CL·U_CL/(2·ṁ·U₂)**   (10)

`I` is a **work-input coefficient**, `I ≡ Δh/U₂²` (Eq. 1 + nomenclature). Therefore:

```
I_L   = mdot_cl * U_cl / (2 * mdot * U2)              [dimensionless]
Δh_L  = I_L * U2**2  =  mdot_cl * U_cl * U2 / (2*mdot)     [J/kg]   ✅
```

**What `ImpellerLeakageAungier` ships (`losses.py:1445`):**

```
Δh_lk = mdot_cl * U_cl / (2 * mdot)                   [m/s]    ❌  — short by exactly one U2
```

> ## 🛑 THE MISSING FACTOR IS **U₂**. IT IS **NOT** `U_cl`.
> `losses.py:1470` records the guess we refused to make:
> *"A `* Ucl` (giving `mdot_cl * Ucl**2 / (2*mdot)`, true J/kg) is the **structurally obvious
> candidate** but is NOT adopted here without a primary source."*
>
> **THE STRUCTURALLY OBVIOUS CANDIDATE IS THE WRONG ONE.** Both `×U_cl` and `×U₂` restore J/kg.
> Only `×U₂` is Aungier's. And they are not close: **U₂ = 492.4 m/s on HECC**, while `U_cl` is a
> gap throughflow velocity an order of magnitude smaller. **Guessing would have been wrong by
> roughly the ratio U₂/U_cl.**
>
> ### **DIMENSIONAL ANALYSIS DID NOT DETERMINE THE MISSING FACTOR. TWO DIFFERENT VELOCITIES RESTORE THE UNITS; ONLY ONE IS THE PHYSICS. THE REFUSAL TO GUESS IS VINDICATED — AND THIS IS A HEADLINE METHODOLOGY RESULT, NOT A FOOTNOTE.**

**Rule-6 note, stated now so it cannot be spun later:** `I_L` is a **work input** term (Eq. 1:
`I = I_B + I_DF + I_L + I_R`). It is **PARASITIC**. Our `kind = "parasitic"` is **correct**. By rule
6 it **CANNOT move pressure.** Repairing it will move **ψ and η**, and it will **not** be the
pressure mechanism. **Do not re-propose it as one.** *(Magnitude counterfactual: E4. Not computed
here.)*

**Aungier's CLEARANCE loss is a different term** — Eq. (25), **internal**:
`Δq_CL = ṁ_CL·ΔP_CL/(ṁ·ρ·U₂²)` (dimensionless ✓). We use **Jansen** for clearance, not this. Noted
for the E3 audit: our set mixes Jansen's clearance with Aungier's leakage.

Supporting chain, verbatim (Appendix, p.366): `U_CL = 0.816·√(2·ΔP_CL/ρ₂)` (39);
`ΔP_CL = ṁ(r₂C_u2 − r₁C_u1)/(z·r̄·b̄·L)`, `r̄ = (r₁+r₂)/2`, `b̄ = (b₁+b₂)/2` (40);
`ṁ_CL = ρ·z·s·L·U_CL` (41). **Our transcription of (39)–(41) is correct.** Only the final
assembly was short a `U₂`.

---

## 4. ⭐⭐ THE FIND WE DID NOT GO LOOKING FOR — **f_c, AND WE DO NOT HAVE IT**

`28` §3 forbids fishing: *"Do not read the rest of the book for ideas before this experiment is
scored."* **The experiment above is scored.** This section is therefore admissible — and it is
declared as what it is: **a NEW, UNTESTED, SIXTH candidate mechanism.**

### What Aungier writes (p.363), verbatim:

> *"Largely due to historical reasons, the impeller loss models have been developed as **adiabatic
> head (enthalpy) losses. This is strictly valid for incompressible flow, only.** … In this
> analysis, the losses occur in the blade passage, but are **imposed at the impeller tip**. Similarly,
> the loss formulations are based on relevant **velocity heads**, rather than the more correct
> **velocity pressure**, P_t − P. Again, this is strictly correct only for incompressible flow.
> **The consequence of these two factors is a deterioration in prediction accuracy as rotational
> Mach number (or pressure ratio) increases.**"*

His fix — a **multiplier on the entire loss sum**:

> **f_c = [ 2·T′_T2 / (T′_T1 + T′_T2) ] · [ 2·(P′_T1 − P₁) / (ρ₁·W₁²) ]**   (32)
> **μ_2T = I_B − f_c·Σ Δq**   (33)

> *"With this head loss correction procedure, the analysis has been used for **stage pressure ratios
> up to 3.5 with no observable difference in prediction accuracy for different pressure ratios.
> Without this procedure, the deterioration of prediction accuracy with pressure ratio was quite
> noticeable.**"*

### `grep -n "f_c\|head_loss_correction" turbodesign/centrifugal/losses.py` → **NOTHING.**

**We have no counterpart to f_c anywhere in the model.** Our losses are `LossType.Enthalpy` head
losses, applied at the tip — **precisely the configuration Aungier says degrades with pressure
ratio, running without the correction he wrote to fix it.**

Both factors of `f_c` exceed 1 and **grow with PR and Mach**: `T′_T2 > T′_T1` in a compressor, and
`(P′_T1 − P₁) > ½ρ₁W₁²` in compressible flow. So `f_c > 1` ⇒ **more loss ⇒ LOWER predicted PR**,
by an amount that **grows with PR**.

### Why this is NOT the Galvas pattern-match — and where it still falls short

|  | **GALVAS (REJECTED)** | **f_c (candidate)** |
|---|---|---|
| gated on a condition we fail? | **YES** — needs M′ *"appreciably in excess of unity"*; ours are 0.65/0.84/0.83, **all subsonic** | **NO gate.** Applies to all compressible flow; scales with PR |
| killed by the Mach gate? | **YES** — at matched M_w1s, Eckardt −4.14 % vs HECC +5.50 % *(control-era: −6.99 / +5.30)*; a shock loss would push **both** high | **Not addressed by it** — f_c is PR-scaled, not Mach-gated, and PR is where our machines split |
| is it a missing term we can point at? | inferred | **YES — Eq. (32)–(33), absent from our code, verifiable by grep** |
| author's own words | a caveat | *"deterioration of prediction accuracy **with pressure ratio**"* — **our exact failure axis** |

> ### 🛑 AND HERE IS WHAT IT **CANNOT** DO — SAID NOW, BEFORE ANY NUMBER IS RUN.
> `f_c > 1` **lowers** predicted PR **on every machine.** HECC and CC3 are **over**-predicted, so it
> moves them **toward** measurement. **Eckardt is UNDER-predicted (−4.51 %), so f_c moves it AWAY —
> MORE negative.**
>
> **f_c THEREFORE CANNOT BE A SINGLE MECHANISM EXPLAINING ALL THREE.** At best it explains the
> **PR-scaled, positive-sign** component. **It makes the machine that already fails low, fail
> lower.** *If anything, it STRENGTHENS the opposite-sign split rather than dissolving it.*
>
> **AND A SECOND, HARDER CAVEAT:** Eq. (33)'s `Σ Δq` is *"the various loss coefficients **presented
> in this paper**."* **Our set is a HYBRID** — Oh + Aungier + Jansen + Coppage + Conrad. **Applying
> Aungier's f_c to a loss set Aungier never wrote is NOT sanctioned by the primary, and that must be
> pre-registered as the assumption it is.**

**NOTHING IS ADOPTED. NO COUNTERFACTUAL IS COMPUTED HERE.** f_c goes to **E4** as a
**third, separately pre-registered** code-update candidate. **Five mechanisms have been invented and
refuted in this project; two of them by the documents written to catch the first. This is the sixth,
and it gets the same treatment: pre-register, then look.**

---

## 5. SCORECARD

### `28-prereg-aungier.md` (superseded, NOT edited)

| # | prediction | verdict |
|---|---|---|
| **Q1** | Aungier's form is NOT reading A | ✅ **CONFIRMED** — he prints no station subscript; `1ξ` is Kovář's addition |
| **Q2** | Aungier's form is reading C (meridional-only) | ❌ **REFUTED** — it is the **relative-difference** form (reading B's algebra) |
| **Q3** | H_doctrine survives | ⏳ **NOT SCORED HERE** — E4 |
| **Q4** | the correct form does NOT close the HECC gap | ✅ **CONFIRMED so far** — E-R5 measured the exit-tangential form: HECC **+5.30 → +7.21 %**. The gap **WIDENS**. *(To be re-run in E4 against the primary-confirmed form.)* |
| **Q5** | no per-machine coefficient needed | ⏳ **NOT SCORED HERE** — E4 |

### `29-prereg-aungier-secondary.md` (superseded, NOT edited)

| # | prediction | verdict |
|---|---|---|
| §1a | station is 2; Kovář is the sole outlier | ✅ **VINDICATED IN SUBSTANCE** — though Aungier prints **no digit at all** |
| §1b | genuine ambiguity, no winner from a head-count | ✅ **RIGHT TO REFUSE** — and **the majority was WRONG.** The primary prints the **minority** form |
| **P1, P3, P5** | properties of **reading D** | ⚪ **MOOT** — reading D is **not Aungier 1995's form** |
| **P2** | H_doctrine survives reading D | ⚪ **MOOT** (same) |
| **P4** | no per-machine coefficient | ⏳ E4 |

---

## 6. WHAT CHANGES, AND WHAT DOES NOT

**Does not change.** The frozen coefficient set is untouched. `CURRENT-NUMBERS.md` is untouched.
Eckardt **−4.51 %**, HECC **+5.30 %**, CC3 **+19.24 %** stand. **H_doctrine is not affected by this
document.** No coefficient moved; nothing was tuned.

**Changes (all deferred to E4/E5, none applied here):**

1. **`ImpellerMixingAungier`'s tangential is WRONG**, and the primary now says so. It is no longer
   *"byte-faithful to a published source we cannot check"* — **it is faithful to a subscript the
   author never wrote.** The docstring's *"DO NOT FIX IT HERE"* rationale (*"the primary is STILL
   NOT HELD"*) is **now void.**
2. **`ImpellerLeakageAungier` is repairable: the factor is `× U₂`.** Debt **D6 can close.**
3. **`f_c` is missing entirely** — a candidate, pre-registered in E4, adopted by nobody yet.
4. **The docstring's *"TENTH term that cannot fire"* claim is an overstatement** (§1c) — true only
   at zero blockage.
5. **Citation, for E5:** Aungier cites **Lieblein (1959),** *ASME J. Basic Eng.* **81**:387–400 for
   `D_eq`, and writes *"The blade stall limit of Lieblein (D_eq = 2) **has been found to be
   appropriate for impellers also**."* — **he ADOPTED an axial-cascade threshold into a radial
   machine, explicitly.** This is direct primary support for E5's downgrade of `D_eq = 2` from
   *"VERIFIED"* to **a calculation choice.**
6. **Aungier's inducer-stall criterion is `W₁ₛ/W_th > 1.75`** (Eq. 18), and he **cites Kosuge et al.
   (1982)** — which we hold — for the same parameter. We have **no counterpart term.**
7. **Missing physics, for E3 layer D:** the discharge profile-distortion loss
   `Δq_λ = 0.5·(λ−1)²·φ₂²` (Eq. 24); the shock/supercritical-Mach path (Eqs. 27–28); hub/shroud/mean
   **three-point** incidence weighting (10:1:1); the splitter-aware limiting-radius-ratio slip
   correction (Eqs. 3–5).

---

## 7. STILL NOT HELD

**Aungier (2000), the BOOK** (ISBN 0-7918-0093-8). It matters for exactly one open question: **S1
cites the book and prints the MERIDIONAL form, which the 1995 paper contradicts.** Either S1
mis-transcribed, or **Aungier changed the mixing loss between 1995 and 2000.** *We do not know
which, and this document does not guess.*
