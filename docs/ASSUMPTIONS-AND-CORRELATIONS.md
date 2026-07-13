# ASSUMPTIONS AND CORRELATIONS — what the model believes, and who ever tested it

**This document becomes §3 of the paper.** Four layers:
**A** — model assumptions (not correlations) · **B** — the correlation audit ·
**C** — the out-of-range register · **D** — what is missing entirely.

> ## 🛑 EVERY NUMBER IN LAYER B's "OUR MACHINES" COLUMN COMES FROM `my_scripts/correlation_audit.py`.
> **None of it is transcribed from a prose document.** Regenerate with:
> `uv run python my_scripts/correlation_audit.py`
> Headline errors come from `docs/paper/CURRENT-NUMBERS.md` (**generated + guarded**).
>
> **State: post-E-R11 adoption.** Ledger blob `71c3521a…`. Eckardt **−2.02 %**, HECC **+5.50 %**,
> CC3 **+19.09 %**.

---

## THE ONE-PARAGRAPH VERSION

**The frozen set has ~22 correlations. Exactly ONE of them publishes a numeric validity range.**
That one is **Aungier (1995)**: *"stage flow coefficients from **0.009 to 0.15** and pressure ratios
up to about **3.5**."* **Everything else states NO RANGE AT ALL** — not Oh, not Coppage, not Jansen,
not Wiesner, not Daily & Nece. And on the single published axis that discriminates, **the one machine
inside the range is the one machine carrying the negative sign.**

> ### **THESE CORRELATIONS WERE NEVER SHOWN A MACHINE OF THIS CLASS — AND BECAUSE MOST NEVER PUBLISHED A RANGE, NOBODY USING THEM CAN KNOW THEY ARE EXTRAPOLATING.**

---

# LAYER A — MODEL ASSUMPTIONS (not correlations)

*For each: is it STATED? Is it TESTED? What would FALSIFY it?*

| # | assumption | stated? | tested? | what would falsify it |
|---|---|---|---|---|
| **A1** | ⭐ **NO EXIT BOUNDARY CONDITION EXISTS.** The stationary rows solve **one-way**; nothing downstream can react upstream. | now | ⭐ **YES — E-R8.** Delete the ENTIRE downstream flow path and **the impeller is BIT-IDENTICAL** | Any machine whose impeller responds to its diffuser. **Eckardt's rig was deliberately built so it cannot** (a throttle ring **choked by design**: *"downstream disturbances cannot react on the bladeless diffuser"*). **HECC's and CC3's were NOT.** ⚠️ **A LEAD, NOT A MECHANISM — and not claimed as one.** |
| **A2** | **NO impeller↔diffuser matching iteration.** | now | partially (A1) | as A1 |
| **A3** | **NO transonic / shock path.** Aungier's own analysis HAS one (normal-shock relations at the inducer + a supercritical-Mach loss, Eqs. 27–28). **We have neither.** | now | **YES — the Mach gate.** At matched `M_w1s ≈ 0.85`, Eckardt is **−4.14 %** *(post-E-R11; the control-era value was −6.99 %)* and HECC **+5.50 %**. A missing shock loss would push **BOTH high**. It did not | A machine with `M_w1s ≫ 1`. **Ours are 0.65 / 0.84 / 0.83 — ALL SUBSONIC**, so the term could not fire anyway. **This is why the GALVAS/shock argument is REJECTED** (F8) |
| **A4** | **Parasitic heat is generated OUTSIDE the passage** — it raises T₀₂ but adds no pressure (rule 6). | yes | **YES — G7/D2.** Deleting 90 % of parasitic work moves PR **−0.20 %**; ψ moves −5.29 % | **PRIMARY-SOURCED**: Oh (1997) Eq. (1) contains **internal losses only**; parasitic enters **Eq. (2) alone**. **Rule 6 is not our convention — it is Oh's algebra.** |
| **A5** | **NO volute.** | yes | no | HECC/CC3 have none in the modelled path; Eckardt's rig ends at a throttle ring |
| **A6** | **NO prewhirl** (`C_u1 = 0`). | yes | n/a | true for all three rigs |
| **A7** | ⭐ **SINGLE STREAMLINE (meanline).** Hub/shroud distortion is never resolved. | yes | **NO** | Aungier evaluates incidence + shock at **hub, shroud AND mean**, weighted **10:1:1**. **We evaluate one.** A hub–shroud-distorted machine would break this and **we could not see it** |
| **A8** | ⭐ **The IMPELLER is blind to its own reconstructed flowpath arc.** | ⭐ **only after G5** | ⭐ **YES, and the gate was VACUOUS** | The Eckardt reconstruction gate returned a spread of **exactly 0.000 pp** — because the solver reads only the **endpoints** (`r1h, r1s, r2, b2`) and blade lengths. **Passage height varies 59 % mid-turn and NOTHING READS IT.** *(Recurred independently on CC3: 24 variants, 0.0000 pp.)* **A GATE THAT CANNOT FAIL IS NOT A GATE.** |
| **A9** | **Rothalpy is conserved across the rotor.** | yes | yes (unit) | — |
| **A10** | **Choke is on the MERIDIONAL Mach number** (`Ma_m = 1`). | yes | yes | — |
| **A11** | ⭐ **The model chokes on the diffuser's geometric EXIT ANNULUS.** **Two throat areas sit populated and UNREAD by continuity.** | ⭐ **only after E-R6** | **YES — E-R6** | Wiring the throat in moves choke only **5.80 → 5.78 kg/s**. **The choke error IS the pressure error** (`mdot_choke ∝ P₀`). **ONE DEFECT, TWO SIGNATURES — the paper must NOT double-count it** |
| **A12** | **Slip is a VELOCITY deficit, not an additive angle**; a slip model is never applied to a vaned diffuser. | yes | yes | — |
| **A13** | ⭐ **Wiesner's `Z` is treated as well-defined on a SPLITTERED machine.** **IT IS NOT.** | now | **NO — and it cannot be** | Wiesner is a fit to **Busemann's 1928 INVISCID, 2-D, NO-SPLITTER** theory. On HECC/CC3 we feed it `Z_eff` — **a convention we chose.** ⚠️ **On a STALLED point this is worth ~2 pp of PR** (E-R7) |
| **A14** | **Ideal-gas + real-gas cp(T) table; Sutherland viscosity.** | yes | yes | — |
| **A15** | **Exit blockage `B₂` is a geometric metal blockage only** (no aerodynamic blockage model). | yes | partially | Aungier MODELS aerodynamic tip blockage (his Eq. 7, *"the product of many years of development"*). **We do not.** |
| **A16** | **Losses are ADIABATIC HEAD losses, imposed at the impeller TIP.** | ⭐ **only after E-R11** | ⭐ **YES — and Aungier says it is WRONG without `f_c`** | *"strictly valid for incompressible flow, only … the losses occur in the blade passage, but are imposed at the impeller tip … the consequence is a **deterioration in prediction accuracy as rotational Mach number (or pressure ratio) increases**."* **We now carry `f_c`. It helps, and it does not save the model** (F9) |
| **A17** | ⭐ **The loss SET is a HYBRID that no published paper ever validated as a set.** | ⭐ **only after E2** | **NO — AND IT CANNOT BE** | Oh's nine terms contain **NO choke and NO entrance-diffusion loss**, and his mixing loss is **Johnston & Dean's, not Aungier's**. **We swapped one term and added two.** *(And then applied Aungier's `f_c`, whose own Eq. (33) says it scales "the loss coefficients **presented in this paper**." **That is an ASSUMPTION, ours, not Aungier's.**)* |
| **A18** | **`η = (Δh_Euler − Δh_int)/(Δh_Euler + Δh_par)`** | yes | — | ⚠️ **Oh NEVER writes `Δh_act` explicitly** — only *"including the parasitic works"* in prose. **Our formula is a faithful RECONSTRUCTION, not Oh's printed equation. Do not cite it to him.** |
| **A19** | **The camberline-length closure (Gambini & Vellini) is correct.** | yes, as **`# UNVERIFIED`** | no | **Debt D4.** Primary paywalled; equation number unconfirmed. Feeds skin friction, mixing, **and** leakage. |

---

# LAYER B — THE CORRELATION AUDIT

**Columns:** `PHYSICS or FIT?` · source experiment · **fitted range as PUBLISHED** · our three machines ·
**IN / OUT / UNKNOWN**.

### The evidence table (`my_scripts/correlation_audit.py`)

| quantity a correlation keys on | Eckardt O | NASA HECC | NASA CC3 |
|---|---|---|---|
| **φ** (Aungier's axis) | **0.1176** | **0.0558** | **0.0519** |
| **PR measured** (Aungier's axis) | **2.219** | **4.685** | **4.167** |
| **α₂ [deg]** (Oh's recirculation) | 68.5 | **76.4** | **78.2** |
| **D_f** (Coppage; Oh) | 0.609 | 0.524 | 0.504 |
| **D_eq** (Lieblein threshold = 2) | ⭐ **2.0364** | 1.7885 | 1.8723 |
| → **stalled branch?** | ⭐ **YES** | no | no |
| **M_w1s** (shroud relative) | 0.652 | 0.840 | 0.826 |
| **M_u = U₂/a₀T** | 0.862 | **1.447** | **1.445** |
| **ε/b₂** (Jansen clearance) | 0.0192 | 0.0196 | 0.0120 |
| **Re_df** (Daily & Nece) | 5.37×10⁶ | 1.62×10⁷ | 1.35×10⁷ |
| **Z main / Z_eff** | 20 / 20 | 15 / **25.405** | 15 / **30.000** |
| **SPLITTERED?** | **no** | **YES** | **YES** |
| **f_c** (design point) | 1.1198 | 1.2883 | 1.2859 |

> ### 🛑 NEW, AND IT MATTERS: **ECKARDT'S DECISIVE POINT IS NOW ON THE STALLED BRANCH.**
> `D_eq = 2.0364 > 2.0`. **Pre-adoption it was 1.9986 — 0.07 % BELOW the threshold** (finding F6, the
> "knife-edge"). **The E-R11 adoption pushed it ACROSS.** Consequences, stated plainly:
> - The mixing loss now fires on Eckardt **only** through the stall branch (2.15 J/kg).
> - **`Z` is LIVE on Eckardt's decisive point** (E-R7: Z is dormant *only* on the unstalled branch).
> - **Eckardt is UNSPLITTERED, so its `Z = 20` is a COUNT, not a convention** — there is no
>   Z-convention ambiguity there, and **the Mach gate is unaffected.** *(On HECC/CC3, `Z_eff` IS a
>   convention — but they are unstalled, so it stays dormant.)*
> - **The knife-edge was real and we have now crossed it.** It must be reported, not smoothed.

### B.1 — Impeller INTERNAL losses (destroy P₀, add no work)

| correlation | PHYSICS or FIT? | source experiment | **published range** | our machines | verdict |
|---|---|---|---|---|---|
| **`ImpellerBladeLoadingCoppage`** `0.05·D_f²·U₂²` ⚠️ *(Coppage calls it the **DIFFUSION AND blade-loading** loss, `Δq_DBL` — our class name drops half the physics)* ⭐ **NOW THE LARGEST INTERNAL LOSS ON ALL THREE MACHINES: 58.2 % / 61.4 % / 66.8 %** | **FIT** | Coppage et al., **WADC TR 55-257** (1956) | 🛑 **VERIFIED VERBATIM, WADC TR 55-257 p.11** *(§2.4)*: **"In the cases of the diffusion and blade loading loss, and the recirculation loss, **experimental results were too meager to be of much assistance**. The expressions for these losses **can only be regarded as hypotheses**."** ⚠️ **SCOPE, EXACTLY:** he disowns **the EXPRESSIONS for TWO losses** — diffusion-and-blade-loading, and recirculation — **NOT "his coefficients" as a class**; he explicitly defends disk friction and skin friction as *"already well-established"*. **The blade-loading loss IS one of the two he names, so the claim STANDS — but it must be quoted this way.** The coefficient itself (**Eq. 2.34, p.16: `Δq_DBL = 0.050·Δ²`**) is introduced with *"based on **AiResearch experience**"* and carries **NO data, NO figure, NO range, NO uncertainty.** | D_f = 0.61 / 0.52 / 0.50; **Δh = 1788 / 4295 / 3950 J/kg** | 🛑 **UNKNOWN — AND IT IS THE LARGEST INTERNAL LOSS ON EVERY MACHINE.** *The single most load-bearing number in the internal budget rests on an expression its own author called a **hypothesis**, fitted to data he called **"too meager to be of much assistance."*** |
| **`ImpellerSkinFrictionJansen`** `2·Cf·(L̃/d_h)·W̄²`, **Cf = 0.004** | **PHYSICS** (pipe friction) + **FIT** (Cf) | Jansen (1967) — ⚠️ **NOT the NASA SP-304 paper.** Cf from **Galvas, TN D-7487** | **NONE stated** | — | **UNKNOWN** |
| **`ImpellerClearanceJansen`** `0.6·(ε/b₂)·V_u2·{…}` | **FIT** | Jansen (1967) | **NONE stated** | ε/b₂ = 0.019 / 0.020 / 0.012 | **UNKNOWN** |
| **`ImpellerIncidenceConrad`** `f_inc·W_ui²/2` | **FIT** | Conrad et al. | **`f_inc = 0.5–0.7`** *(an interval, not a range)* ⚠️ **Oh never says which value he used** — an undisclosed free parameter **in his own results** | — | **partial** |
| **`ImpellerMixingAungier`** (Eq. 26) ⭐ **ANNIHILATED BY ITS OWN CORRECT STATION** | **PHYSICS** (Borda–Carnot) | Aungier (1995) | ✅ **φ 0.009–0.15, PR ≤ 3.5** | **2.15 / 0.54 / 0.00 J/kg** | 🛑 **OUT (HECC, CC3)** — and **structurally inert**: it fires only through the `D_eq > 2` stall branch. **The 11th "term that cannot fire", and it is IN THE CANON** |
| **`ImpellerChokeAungier`** (Eq. 21) | **FIT** | Aungier (1995) | ✅ **PR ≤ 3.5** | **0.0 J/kg on ALL THREE** | 🛑 **STRUCTURALLY ZERO.** Eckardt/CC3 have **no published throat area**; HECC's is populated but **unread by continuity** (A11). **A term that cannot fire cannot be caught being wrong** |
| **`ImpellerEntranceDiffusionAungier`** (Eq. 17) | **FIT** | Aungier (1995) | ✅ **PR ≤ 3.5** | **319.8 J/kg (HECC)** *(raw 248.3, ×f_c)*; **0.0 on Eckardt AND CC3** | 🛑 **OUT (HECC)**; **STRUCTURALLY ZERO on the other two** (no published throat area) |
| **`f_c`** (Eq. 32) ⭐ **ADOPTED E-R11** | **PHYSICS** (thermodynamic; **zero free parameters**) | Aungier (1995) | ✅ **PR ≤ 3.5** | 1.12 / 1.29 / 1.29 | 🛑 **OUT (HECC, CC3)** — *we are applying the compressibility correction itself outside the range it was validated in* |

### B.2 — Impeller PARASITIC (add work, add no pressure)

| correlation | PHYSICS or FIT? | source | **published range** | our machines | verdict |
|---|---|---|---|---|---|
| **`ImpellerDiscFrictionDaily`** | **PHYSICS** + fit | Daily & Nece (1960), **enclosed rotating disks** | **Re regimes** (a piecewise branch at Re = 3×10⁵, **not a validity limit**) | Re_df ≈ **10⁶–10⁷** | **UNKNOWN** — *an enclosed-disk experiment applied to an open impeller back-face* |
| **`ImpellerRecirculationOh`** `8e-5·sinh(3.5·α₂³)·D_f²·U₂²` | 🛑 **PURE FIT — Oh's OWN, undocumented** | Oh (1997). Justified in **two sentences**: *"adopting **higher power** to the flow angle contribution"* + *"a **hyperbolic functional form**"*. **No derivation, no fit statistics.** Tuned to sit **between Coppage and Aungier** on **three Eckardt efficiency plots** | 🛑 **NONE. OH STATES NO BOUND ON α₂ ANYWHERE.** *(All 8 journal pages read.)* | **α₂ = 68.5 / 76.4 / 78.2°** | 🛑 **UNKNOWN — AND WE ARE ~12× UP AN UNBOUNDED EXPONENTIAL.** From 70° to 78.2°, `3.5·α₂³` goes 6.39 → 8.90, i.e. the loss ×≈12. **Our 70° guard is OURS** — *"a TRIPWIRE, NOT PHYSICS. Do not cite it as Oh's."* **CONFIRMED against the primary.** ⚠️ **But rule 6 binds: it CANNOT move pressure. NOT the mechanism.** |
| **`ImpellerLeakageAungier`** ⭐ **REPAIRED E-R11 (×U₂)** | **PHYSICS** | **TWO primaries agree:** Aungier Eq. (10) **and** Oh Table 6 | ✅ **PR ≤ 3.5** (Aungier) | 936 J/kg (HECC) | **OUT (HECC, CC3)**, but **dimensionally correct at last.** Debt **D6 CLOSED** |

### B.3 — Slip and deviation

| correlation | PHYSICS or FIT? | source | **published range** | our machines | verdict |
|---|---|---|---|---|---|
| **`WiesnerSlip`** (the DEFAULT) | 🛑 **A FIT TO A THEORY, NOT TO DATA** | Wiesner (1967) — **a curve-fit to Busemann's 1928 INVISCID, 2-D, NO-SPLITTER solution** | **limiting radius ratio `ε_LIM`** *(Aungier applies a splitter-aware correction to it — **WE DO NOT**)* | **HECC/CC3 are SPLITTERED** | 🛑 **UNDEFINED.** **A splittered impeller has NO well-defined `Z` for Wiesner.** We feed `Z_eff` = **25.405 / 30.000** — **a convention we invented.** Worth **~2 pp** on a stalled point (E-R7) |
| **Carter's rule**, `m = 0.26` (vaned diffuser + EGV deviation) | **FIT** | Carter (1950), **ARC CP-29 — a low-speed AXIAL cascade** | **NONE stated for radial use** | — | **UNKNOWN.** *An axial-cascade deviation rule setting the exit angle of both stationary radial rows.* **Once had ZERO ledger rows — "the most consequential of the eleven"** |
| **`D_eq = 2`** (Lieblein stall threshold) | 🛑 **A CALCULATION CHOICE** | **Lieblein (1959)**, *ASME JBE* **81**:387–400. **His own words: stall was "TAKEN" to occur at 2.0 … "considerably larger values" occur** | **low-speed 2-D AXIAL cascade, Re = 2–4.5×10⁵** | ⭐ **Eckardt 2.0364 — NOW STALLED** | 🛑 **NOT "VERIFIED".** The attribution is right; **the CHARACTERISATION was wrong.** **Aungier ADOPTED it explicitly**: *"The blade stall limit of Lieblein (D_eq = 2) **has been found to be appropriate for impellers also**."* — an **axial-cascade threshold moved into a radial machine, by assertion** |

### B.4 — Stationary rows

| correlation | source | **published range** | verdict |
|---|---|---|---|
| Vaneless-diffuser `Cf` | Stanitz / Aungier (1993) | none stated | **UNKNOWN** |
| Vaned-diffuser cascade `cf`, `f_inc`, `blade_loading_k`, `Df` guard | mixed | none stated | **UNKNOWN** |
| Diffuser choke constants | Aungier | PR ≤ 3.5 | **OUT (HECC/CC3)** — ⚠️ **and this is the copy that ACTUALLY FIRES**; the impeller's copy is inert |
| EGV `cf`, `f_inc` | mixed | none stated | **UNKNOWN** |

### 🛑 THE COUNT

**~22 correlations. ONE published a numeric validity range: Aungier's φ and PR.**
Everything else: **NO RANGE STATED.** *(Conrad's `f_inc = 0.5–0.7` is a coefficient interval, not a
validity range — and the value actually used is undisclosed even by Oh.)*

---

# LAYER C — THE OUT-OF-RANGE REGISTER

**Where we MUST fail, and it is not a bug.**

| # | violation | who | magnitude | consequence |
|---|---|---|---|---|
| **C1** | ⭐ **PR > 3.5** — Aungier's ONLY published bound | **HECC 4.685, CC3 4.167** *(Eckardt 2.219 is IN)* | HECC is **+34 %** past it, **and past even the 4.2 turbocharger bound** Aungier brackets with *"test uncertainty much greater"* | **Every Aungier term is extrapolating on HECC and CC3: mixing, choke, entrance diffusion, leakage, AND `f_c` itself.** *The compressibility correction is being used outside the range in which it was validated.* |
| **C2** | ⭐ **α₂ ≈ 76–78° in an UNBOUNDED `sinh(3.5·α₂³)`** | Oh | **~12×** the loss vs 70° | Corrupts **ψ and η**. ⚠️ **BY RULE 6 IT CANNOT MOVE PRESSURE — D2/G7 measured it: deleting the whole term moves PR −0.20 % against a +5.30 % error. IT IS NOT THE PRESSURE MECHANISM. DO NOT RE-PROPOSE IT AS ONE.** |
| **C3** | ⭐ **SPLITTERED impellers fed to a NO-SPLITTER slip fit** | Wiesner/Busemann | **`Z` is UNDEFINED**; `Z_eff` is our convention | **~2 pp of PR on a stalled point** (E-R7). **Uncertainty budget has NO LINE FOR THIS.** |
| **C4** | **An AXIAL-cascade stall threshold in a RADIAL impeller** | Lieblein | Eckardt now **2.0364**, i.e. **ACROSS** the threshold | The mixing loss's on/off switch. **A knife-edge we have now crossed.** |
| **C5** | **An AXIAL-cascade deviation rule setting both radial stationary rows' exit angle** | Carter | — | **UNKNOWN, unquantified** |
| **C6** | **An ENCLOSED-DISK friction law on an open impeller back-face** | Daily & Nece | — | Parasitic ⇒ **cannot move pressure** |
| **C7** | ⭐ **A LOSS SET NO PAPER EVER VALIDATED AS A SET** | us | — | Oh's set has **no choke, no entrance diffusion**, and a **different mixing loss**. **We cannot cite "Oh's set" for what we run.** *(And `f_c` is applied to that hybrid — **our assumption, not Aungier's**.)* |

> ## THE SPINE OF §3, IN ONE LINE
> ### **THE ONE MACHINE INSIDE EVERY SOURCE'S STATED RANGE IS THE ONE MACHINE WITH THE NEGATIVE SIGN.**
> **And `φ` — the other axis Aungier publishes — does NOT discriminate: all three machines are inside
> it. The violation is on PRESSURE RATIO, and PRESSURE RATIO ALONE. Say exactly that, and no more.**

---

# LAYER D — WHAT IS MISSING (no term at all)

| # | physics with **NO TERM** in our model | who has one | why it matters here |
|---|---|---|---|
| **D1** | ⭐ **An EXIT BOUNDARY CONDITION.** | everyone with a real rig | **E-R8.** The impeller is **configuration-blind**. **A LEAD, NOT A MECHANISM.** |
| **D2** | **Inducer SHOCK loss / supercritical-Mach loss** | **Aungier has BOTH** (normal-shock relations; Eqs. 27–28) | ⚠️ **Our `M_w1s` are 0.65/0.84/0.83 — ALL SUBSONIC, so it would NOT FIRE.** **This does NOT rescue the GALVAS hypothesis (F8, REJECTED).** |
| **D3** | **Aerodynamic TIP BLOCKAGE model** | **Aungier Eq. (7)** — *"the product of many years of development … for over a hundred different impellers"* | We carry **geometric metal blockage only**. And ⭐ **it is exactly what the corrected mixing loss now depends on entirely** — a term whose only remaining driver we do not model. |
| **D4** | **Discharge PROFILE-DISTORTION loss** `Δq_λ = 0.5(λ−1)²·φ₂²` | Aungier Eq. (24) | no counterpart |
| **D5** | **HUB / SHROUD / MEAN three-point incidence + shock weighting (10:1:1)** | Aungier | **We are single-streamline (A7).** |
| **D6** | **Splitter-aware limiting-radius-ratio slip correction** | **Aungier Eqs. (3)–(5)**: *"When splitter blades are present, the effect of the limiting radius ratio is checked independently for full and splitter blades"* | ⭐ **We have splittered machines and do NOT do this.** Directly relevant to **C3** |
| **D7** | **Inducer-stall criterion `W₁ₛ/W_th > 1.75`** | Aungier Eq. (18), citing **Kosuge (1982)** — *both held* | no counterpart |
| **D8** | **A VOLUTE** | — | not needed for these three rigs |
| **D9** | **Inducer THROAT BLOCKAGE / discharge coefficient** | 🕳️ **NOBODY. It DOES NOT EXIST in the open literature** | **`Cd = 0.9066` would close the choke gap EXACTLY. IT IS NOT ADOPTED.** Fitting it would **hide an 11.9 % pressure error behind a plausible number.** *(Harrison, an expert on these machines, simply assumes a constant.)* |

---

## WHAT THIS SECTION CLAIMS — AND WHAT IT DOES NOT

**CLAIMS:**
1. **One frozen coefficient set cannot span three centrifugal machines.** The errors **do not share a
   sign** ⇒ **there is no bias to calibrate out.**
2. **The correlations were never shown a machine of this class** — and **most never published a range
   at all**, so **a user cannot know they are extrapolating.**
3. **The falsification survives every correction the sources themselves publish** — including
   `f_c`, the one written specifically to stop accuracy degrading with pressure ratio.

**DOES NOT CLAIM:**
- ❌ **That the pressure mechanism is identified. IT IS NOT.** Six proposed, six refuted.
- ❌ **That the out-of-range parasitic terms (Oh's α₂) explain the pressure error.** **Rule 6 forbids
  it and D2/G7 measured it.**
- ❌ **That Aungier's calibration set contained no splitters.** ⚠️ **He never says.** The honest — and
  stronger — claim is that **he never published the information that would tell you.**
- ❌ **That η or ψ are falsified.** **ONLY PR is falsified beyond its instrument** (33.5×). η is inside
  its band; ψ is at 1.3σ. **The central claim rests on PR ALONE, and the paper must say so.**
