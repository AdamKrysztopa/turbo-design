# Code-update plan

**Phase 4 deliverable.** What changes, where, why, and **what it does to the numbers**. Derived from
`13-literature-review.md`. Implementation order is a deliverable, not a detail.

**Module boundary:** every change lands inside `turbodesign/centrifugal/` (plus `data/`, `docs/`,
`my_scripts/`, `tests/`). After every step,
`git diff main..HEAD -- turbodesign/ ':!turbodesign/centrifugal/'` **must remain empty.**

**Baseline (HECC DP, shipped):** ψ 0.8235 (+1.67 %) · stage PR 4.9222 (+5.07 %) · η_poly,rg 0.8610
(+0.7 %) · choke +9.2 %.

---

## ⚠️ The headline, stated before anything else

**S1 and S2 make agreement WORSE.** The expected end state is **stage PR ≈ +5.2 to +6.0 % — worse
than today's headline.**

That is the point. Two masking errors (a fictitious 0.52 m blade; an unsourced K_BL/Z hybrid) are
being removed, and the **true** missing internal loss (≈6–7 kJ/kg) becomes visible instead of
partially hidden. **Failures are reported, not tuned away.**

---

## The steps

| # | change | class | Δψ | ΔPR |
|---|---|---|---|---|
| **S0** | Ledger, citations, retraction | docs | 0 | 0 |
| **S1** | **B1 — camberline: wrong flow coefficient → measured lengths** | bug fix | +0.56 pt | **+1.22 pt (worse)** |
| **S2** | **C1 — Galvas (Z₃=30, K_BL=0.6); retire the unsourced hybrid** | **⚠️ COEFFICIENT** | −0.27 pt | **+0.24 pt (worse)** |
| **S3** | B2 — inducer throat live (Meroni); entrance diffusion un-phantomed | bug fix | 0 at DP | 0 at DP |
| **S4** | Geometric TE metal blockage (1.6 %) **+ mixing-A₂ reconciliation** | geometry | −0.27 pt | −0.36 pt |
| **S5** | B3 — vaned-diffuser station-dependent vane count | bug fix | 0 | **−0.3 to −1.2 pt** (capped) |
| **S6** | B4 — Qiu's real dβ/dm; delete the wrong-signed proxy | bug fix | **bit-identical** | **bit-identical** |
| **S7** | Re-baseline, then freeze for the Eckardt pre-registration | — | — | — |

### S0 — Truth-up (no numeric change; commit asserts bit-identical output)

- **D3 RESOLVED** — Qiu's F-factor: the **Appendix derivation** produces the 2 step by step; the
  body's Eq. (6) is a **typo**. Status: UNVERIFIED DISCREPANCY → **VERBATIM (Appendix)**.
- **Half of D1 RESOLVED** — Δσ_passage dropped is **Qiu's own practice** (§3.3: *"always assumed to
  be zero in all of our validation studies"*).
- **D4 lineage FOUND** — Gambini & Vellini, Springer 2021, Ch. 6 (paywalled; equation number
  **UNVERIFIED**).
- **Citation fix** — the Z_eff formula is credited to "Li et al. 2023"; the authors are **Yang, Liu
  & Zhao**, *Machines* 11(1):118.
- **Retraction** — "Lieblein's wake law contains ln(1−Df)" is **UNVERIFIED** (NACA RM E53D01 not
  held). The substantive out-of-range warning stays.

### S1 — The camberline bug. **Goes first, alone.**

`phi = Vm1/U1 = 0.759` where the source has the **global** flow coefficient `φ_t = 0.0608`. **12.5×
too large.** L_z = 0.580 m vs NASA's true 0.162 m. **The bug exists in TWO copies** (`_camberline_
length` and the deliberate inline duplicate inside `ImpellerSkinFrictionJansen`) — unify them.

**Decision: replace the closure with measured geometry, don't merely correct it.** The closure is an
*estimator for when geometry is unknown*; NASA Appendix C gives the geometry. Same reasoning that
retired `A_th := A1` and the centerline Z_eff proxy: **a proxy for a derivable quantity is a defect.**

**Length per consumer — a decision that must be documented:**

| consumer | quantity wanted | value |
|---|---|---|
| Jansen skin friction | **through-blade (camberline)** length | new `l_blade_m` ≈ **0.2925 m** |
| Aungier mixing (`ΔW = 2πD₂Cu₂/(Z·L̃)`) | same | `l_blade_m` |
| Aungier leakage (`Lm`) | **meridional** — *a different quantity* (audit §7.2) | `l_main_m` = **0.209875 m** |

**Effect:** Δh_sf 2 580 → **1 430 J/kg**; ψ → 0.8281 (+2.23 %); **stage PR → 4.9795 (+6.29 %).**
**Worse by 1.22 points. Expected, correct, reported.**

### S2 — Galvas's contradiction. **The one true coefficient change.**

Galvas TN D-7487 (Eq. B59; FORTRAN `CONST1=0.75; IF(SPLT.EQ.1) CONST1=0.6`): **K_BL = 0.6 for
splittered impellers**, and **Z is an INTEGER** ("blades at exit"). He *considered* varying Z for
splitters and **rejected it** in favour of the constant.

Our expression — Coppage's Df + the **no-splitter** constant 0.75 + **Aungier's fractional Z_eff**
from a different framework — **appears in no source.** Adopt the one pair Galvas's own code executes
for a splittered machine: **Z₃ = 30, K_BL = 0.6.**

**Effect: PR +5.07 → ≈+6.5 % (WORSE), ψ +1.67 → ≈+1.95 %.** The sourced value moves PR the wrong
way. **Reported, not avoided.**

**Unsplittered machines are bit-identical** (0.75, Z = n_blades) ⇒ **Eckardt is untouched by this
change**, which matters for the pre-registration.

*Open, recorded, not changed:* Jansen clearance and Aungier mixing also use `Z_eff = 25.4` at the
exit where 30 blades exist. Blessed as "exit — legal" by the audit, but the *value* is knob-#6
shaped. Churning three Z's in one step would make the effects inseparable.

### S3 — Make the inducer throat live

`W_th := W₁ξ` ⇒ identically zero, while `A_th = 0.020525 m²` sits populated next to it. Implement
**Meroni et al. 2018 Eqs. (3)–(5)** (continuity + rothalpy + isentropic; needs only `A_th`).
**Verified target: W_th = 217.4 m/s.**

**Guard (plan it, mark it UNVERIFIED):** Kovář et al. Eq. (22) as printed fires on **acceleration** too
(~1 700 J/kg of spurious loss near choke, where the choke loss already owns the physics). Apply only
when `W₁ξ > W_th`.

**Effect: ≈0 at the design point** — *not because the term is dead, but because HECC's throat is
MATCHED* (`A₁·cos β₁` = 0.02058 vs `A_th` = 0.020525 — **0.3 %**). Observable **off-design**: +151
J/kg at 90 % flow, +815 at 70 %. **Free from the same solve:** the inducer choke flow and **Kosuge's
stall criterion** (`W₁s/W_th > 1.75`; HECC = 1.33 at design).

### S4 — Geometric TE metal blockage + the mixing-A₂ fix **(one commit, inseparable)**

**Adopt ONLY because it is true.** `Z_exit·t₂/(2πr₂·cos β₂b)` ≈ **1.6 %**, re-derived from Appendix
C by the method already accepted for `t₁`. This is **solid metal**, not the aerodynamic wake blockage
the review demolished (Eckardt TM-75232: the wake is **momentum-rich**, so one-zone aerodynamic
blockage over-corrects work *by construction* — **that door stays closed**).

**Mandatory companion:** `ImpellerMixingAungier` hardcodes `A₂ = 2πr₂b₂`, ignoring blockage. Ship the
blockage without this and the mixing loss **silently decouples** from the blocked triangle — audit
§7.4's exact prediction. **Same commit.**

**Effect:** ψ ≈ −0.27 pt, PR ≈ −0.36 pt. *Toward* the measurement — which is exactly why it carries
its own derivation and its own commit, so nobody can claim it was adopted for what it does.

### S5 — The vaned diffuser's station-dependent vane count

40 vanes at the LE where **only 20 exist** (splitter LE at r = 0.2488 m). Solidity is in Lieblein's
Df **denominator** ⇒ 40 **understates** the loading loss.

- **Deviation** (`exit_flow_angle_deg`): keeps **40** — a TE quantity. **Legal, unchanged.**
- **Df / loading loss**: spans LE→TE ⇒ length-weighted `Z_eff,vd ≈ 33.4`, chords from Appendix C.

**Effect:** impeller bit-identical; **stage PR −0.3 to −1.2 pt.**

> **THE HARD CAP, ASSERTED — NOT HOPED.** NASA **measured** the diffuser P₀ loss: **7.17 %**; we give
> 6.31 %. Headroom is **0.86 pt ≈ 1 270 J/kg**. **If the converged loss exceeds 7.17 %, that is an
> OVERSHOOT FINDING to report** — a compensating-error signature — **not a success.**

### S6 — Qiu's real dβ/dm. **Delete the proxy; do NOT adopt Qiu.**

Real signed `(dβ/dm)₂ = −3.5 ± 1.5 rad/m`. Proxy gives **+0.028**; geometry gives **−0.008** — wrong
sign, ~3× magnitude, **inverts σ(φ₂)**.

**The proxy is DELETED, not kept as a fallback** (absent `dβ/dm`, `Δσ_turn = 0` — Qiu's own treatment
of unavailable gradient terms). **A wrong-signed stand-in must not survive as a default path**, and
deleting it makes the compensating-error configuration **unreproducible**.

**Wiesner remains the default.** With the real geometry Qiu gives σ = 0.9327 ⇒ ψ +6.4 %, PR +8.9 % —
**substantially worse.** *No model is adopted or rejected for what it does to the answer.* This is the
**fourth** time honest inputs move the model away from the measurement (after backsweep, slip-Z, B1).

**Effect on shipped outputs: zero, bit-for-bit** (Qiu is unused). Load-bearing at slice 9.

---

## Bug fix vs coefficient change — **the crux**

| step | class | prereg constraint |
|---|---|---|
| S1 | formula/geometry bug fix | numeric ⇒ **before Commit 1** |
| **S2** | **⚠️ COEFFICIENT CHANGE** (published value restored, but a value moves) | **before Commit 1, or not at all** |
| S3 | bug fix (phantom → live) | before Commit 1 |
| S4 | **geometry input** (per-machine, DERIVED) — *not* a coefficient | before Commit 1 |
| S5 | formula bug fix (blade count at station) | before Commit 1 |
| S6 | formula bug fix, **output-invariant** | any time |
| S0 | documentation | any time |

**The frozen-coefficient snapshot is taken AFTER S1–S6, not before.**

---

## Risks — where a change could HIDE a defect

1. **S1 ⊕ S2 on ψ:** S1 raises ψ (+0.56), S2 lowers it (−0.27). **Bundled, ψ moves only +0.3 and a
   sign error in either passes unnoticed.** ⇒ separate commits, intermediate (ψ, PR) recorded.
2. **S4/S5 vs S1/S2:** the second pair *lowers* PR after the first pair *raised* it. **Bundling any
   cross-pair manufactures a "no net change" commit — the exact pattern that hid the −37.5°
   backsweep.**
3. **S5 tuned into the gap:** the loading-loss increase points *toward* the measurement. ⇒ chords
   from Appendix C only (no radial-extent proxy in the shipped path), **and the 7.17 % cap asserted.**
4. **S3's guard vs the choke loss:** guarding entrance diffusion off during acceleration leaves
   near-choke physics solely to `ImpellerChokeAungier`, whose own transcription is flagged (Kovář et al.
   Eq. 19 prints W to the **first power**; Eq. 21 prints a **square root** our catalog dropped — both
   UNVERIFIED). ⇒ a near-choke sweep asserting the **total** inducer loss is continuous and monotone
   through the switch point, with per-model attribution printed.
5. **S4 without the mixing-A₂ fix** ⇒ silent decoupling. ⇒ same commit; blockage = 0 must reproduce
   today bit-for-bit.
6. **Qiu-as-coded's seductive σ = 0.8854** (near the "wanted" 0.89, by a wrong-signed proxy). ⇒ S6
   **deletes** it.

---

## Expected running numbers — committed verbatim at each step

| after | ψ (vs 0.8100) | stage PR (vs 4.6847) |
|---|---|---|
| baseline | 0.8235 (+1.67 %) | 4.9222 (+5.07 %) |
| **S1** | **0.8281 (+2.23 %)** | **4.9795 (+6.29 %)** |
| S2 | ≈ +1.95 % | ≈ +6.5 % |
| S3 | unchanged at DP | unchanged at DP |
| S4 | ≈ +1.7 % | ≈ +6.1 % |
| S5 | unchanged (impeller) | ≈ **+5.0 to +5.9 %** |
| S6 | bit-identical | bit-identical |

**Net: the honest model ends WORSE than the shipped headline.** The residual it exposes — **≈6–7
kJ/kg of missing internal loss, or excess Euler work** — is the structural finding that the Eckardt
experiment then arbitrates.
