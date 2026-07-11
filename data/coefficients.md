# Coefficient ledger — `turbodesign/centrifugal/`

**Mandated by `docs/PHYSICS-RULES.md`:** *"If a coefficient is changed from its published value, it goes in
`data/coefficients.md` with a justification and the cases it was validated against."* and
*"One coefficient set. All machines. No per-machine retuning."*

Compiled 2026-07-11 against the working tree (branch `feat/nasa-hecc`). Every number below was
read from the code, not from a summary, and every load-bearing claim was re-run.

---

## How to use this file

1. **Any change to a value here requires a written justification and the cases it was
   re-validated against.** Add a row/edit the row; do not change the code silently.
2. **A coefficient tuned to rescue a single case has not fixed anything — it has hidden
   something.** If a value moves and one case goes green, the file must say what happened to the
   *other* cases. If there are no other cases (see §5 — there are not), a coefficient change is
   not evidence of anything at all.
3. `Status` is one of:
   - **VERBATIM** — traceable to a primary source, unchanged.
   - **DERIVED** — computed from primary-source data; the row says how.
   - **UNVERIFIED** — no primary source found for the number itself.
   - **PROXY** — a stand-in for a quantity the model does not carry.
4. A **PHANTOM** tag in Notes means the coefficient *cannot affect the answer at all* in the
   current model — its driving term is identically zero. It is not a validated coefficient; it
   is dead weight with a citation.

---

## 1. The single most leveraged number in the model: `backsweep_deg`

| Symbol | Value | Status | Primary source | Deviates from published? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `beta2b` (`Impeller.backsweep_deg`, `components.py:52`) | **−32.95°** (validation driver, `tests/unit/test_slice5_full_loss_set.py:54`) | **DERIVED** — span-average of the camber TE metal angle extracted from NASA's OWN Appendix C blade coordinates (`my_scripts/extract_hecc_blade_angles.py` → `data/hecc/blade_angles.csv`: 28.59° hub → 37.72° shroud, 11 sections, mean 32.95°) | NASA's *prose* states a 32–42° band. The extraction sits ~5° below it — **unresolved**, see §2 | HECC design point only. **The gate MISSES**: ψ = 0.8437 vs measured 0.81 ± 0.03 → recorded as a `strict=True` xfail, `test_slice5_full_loss_set.py:99` | **The model's largest known risk.** See below. |
| `beta2b` — *legacy value still in three fixtures* | **−37.5°** (`tests/unit/test_slice3_internal_loss.py:63`, `test_slice4_parasitic_loss.py:62`, `test_loss_set_is_not_vacuous.py:62`; also `my_scripts/nasa-hecc.py:322,483,578`) | **UNVERIFIED — NOT GEOMETRIC** | **Yes, and it has no source at all.** `docs/centrifugal/06-fix-plan.md:107` states plainly that −37.5 is the collapse of NASA's PROSE band (32–42°) to its arithmetic midpoint | It is the ONLY value at which the ψ gate passes (ψ = 0.8135) | A number picked from a range, not measured from a machine. It must not be reintroduced into the slice-5 gate. |

**Why this row is first.** ψ is a one-parameter family in backsweep. Measured, on the current
code (full `OhLossSet`, Wiesner slip, `Z_eff` from true camberline lengths):

| `backsweep_deg` | ψ | PR | η_poly | provenance of the angle |
|---|---|---|---|---|
| −28.59 | 0.8708 | — | — | extracted, hub |
| −32.00 | 0.8498 | 5.434 | 0.900 | NASA prose band, low end |
| **−32.95** | **0.8437** | **5.402** | **0.9013** | **extracted, span-average — the geometry the impeller actually has** |
| −37.50 | 0.8135 | 5.240 | 0.911 | **unsourced** midpoint of the prose band |
| −42.00 | 0.7808 | 5.054 | 0.920 | NASA prose band, high end |

- Slope ≈ **0.0066 ψ per degree**. Across NASA's own 32–42° band ψ spans **0.069**; across the
  extracted hub→shroud range (28.6–37.7°) it spans **0.059**; across the union, **0.090**.
- The gate is ψ = 0.81 ± **0.03** (half-width). *Every one of those spans exceeds it.*
  (The audit brief quoted a span of 0.081 — the reproducible figures are the three above; the
  conclusion is unchanged and, at 0.069 over NASA's own band alone, already decisive.)
- **The gate passes ONLY at the unsourced −37.5.** At the geometric value it misses by 0.034.
  Passing at all requires |β₂b| ≳ 33.5°, which is above the span-average of NASA's own
  coordinates.

This is recorded, not repaired. `docs/PHYSICS-RULES.md`: *"Failures are reported, not tuned away."*

---

## 2. The unresolved ~5° discrepancy (read before using any β₂b)

`my_scripts/extract_hecc_blade_angles.py:60-73` (docstring, verbatim finding):

- Derived TE metal angles: **28.6° (hub) → 37.7° (shroud)**. NASA's prose: **"32° to 42°"**.
- **The SPREAD matches (10° vs 10°); the whole band sits ~5° LOW, uniformly.**
- **Not a camber-averaging artefact** — the same offset appears on the raw surface points, with
  no camber construction at all.
- Cross-validation that the extraction itself is sound: derived LE diameters vs Table 2 —
  hub 3.188 in (stated 3.190), shroud 8.502 in (stated 8.479); the independently extracted
  flowpath curves reproduce the blade tables' LE radii to 1e-4 in; β₁b rises monotonically
  hub→tip, as an inducer must.
- Context, not resolution: **NASA's own sources disagree with each other.** On CC3 they differ
  by 3° (Kulkarni Table 1: 50° backsweep from radial; Medic: "approximately 47°"). And NASA's
  stated HECC **nominal** backsweep of **30°** agrees with the *extraction's* mid-span
  (32.8°, and 31° near 30–40% span) — and disagrees with NASA's own quoted 32–42° band.

**Do not tune this away.** It is a data conflict in the primary source, and it sits directly on
top of the most leveraged parameter in the model (§1).

---

## 3. Loss coefficients — `turbodesign/centrifugal/losses.py`

Internal losses destroy P₀ and add no work; parasitic losses add work and no pressure
(`docs/PHYSICS-RULES.md` rule 6). Contributions below are at the HECC design point, β₂b = −32.95°,
`OhLossSet()`, re-run 2026-07-11.

### 3.1 Internal

| Symbol | Value | Status | Primary source (author, year, eq.) | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `Cf` (Jansen skin friction) `losses.py:320` | 0.004 | VERBATIM | Galvas, NASA TN D-7487 (1973), "Skin friction loss" | No | HECC DP; contributes **2415 J/kg** | Chosen over CIMdes's UNVERIFIED Blasius-type fit *because* it carries a citation. Constructor-overridable. |
| Skin-friction form `Δh = 2·Cf·(L̃/d_h)·W̄²`, `W̄=(2W₂+W1s−W1h)/4` `losses.py:350-351` | — | VERBATIM | Jansen (1967) via Zhang et al. 2021 Eqs. (29),(32)-(33); confirmed by CIMdes `loss.py::SkinFricLoss` | No | " | Upstream `otac.py` drops the `L/d_h` term entirely — not reused here. |
| Blade-loading coefficient `0.05` `losses.py:420` | 0.05 | VERBATIM | Galvas TN D-7487 (1973), `Δh_BL = 0.05·D_f²·u₃²` | No | HECC DP; **3784 J/kg** (largest internal term) | — |
| Diffusion factor `D_f` prefactor `0.75` `losses.py:278` | 0.75 | VERBATIM | Coppage (1956) / Galvas; Zhang 2021 Eq. (26) | No | drives blade loading AND recirculation | One number feeding both the largest internal AND the dominant parasitic term — a shared single point of failure. |
| Jansen clearance coefficient `0.6` `losses.py:470` | 0.6 | VERBATIM | Jansen (1967); Zhang 2021 Eq. (37); confirmed by CIMdes, `radcomp/impeller.py:98`, Li 2023 Eq. (8) — **four independent confirmations** | No | HECC DP; **971 J/kg** | Uses the *trial isentropic* ρ₂ to avoid circularity (documented, `ImpellerLossState` docstring). |
| Mixing: `0.5`, Lieblein `D_eq = 2` threshold `losses.py:522,527` | 0.5, 2.0 | VERBATIM | Aungier (2000) via Zhang 2021 Eqs. (43)-(45) | **Model substitution, not a coefficient change:** Oh 1997's literal choice is Johnston & Dean (1966), which needs a two-zone jet/wake split this single-zone code cannot supply. The catalog's own guidance: *"If you are single-zone, prefer 7b"* | HECC DP; **2085 J/kg** | Documented deviation from the literal Oh set. Manufacturing ζ/λ from an unsourced correlation was the alternative — rejected. |
| `A₂ ≈ 2πr₂b₂` inside mixing `losses.py:523` | — | PROXY | — | — | exact at `blockage = 0.0` (the default) | Loss state does not carry the configured blockage. |
| `L_z` closure `2·r₂·(0.014 + 0.023·r₂/r1h + 1.58·φ)` and `L̃` `losses.py:249-254, 343-347` | 0.014, 0.023, 1.58, π/4 | **UNVERIFIED** | **None found.** CIMdes/Aungier-lineage, code-only (research notes 02 §5.0) | Unknown — cannot compare to a source that does not exist | Used by skin friction, mixing, AND leakage | **Debt D4.** Three of ten loss models depend on an empirical closure with no primary citation. |
| `f_inc` (Conrad incidence) `losses.py:391` | 0.6 | VERBATIM (value) / **PHANTOM (effect)** | Conrad (1979); Zhang 2021 Eq. (13), "commonly 0.6" | No | HECC DP: **0.0 J/kg — EXACTLY ZERO** | **PHANTOM.** No inducer blade-metal-angle field exists, so `beta_opt := beta_1xi` ⇒ `W* ≡ 0` ⇒ `Δh_inc ≡ 0` at every point. The coefficient is unreachable. `blade_angles.csv` now HAS β₁b (31.5°→55.2°) — it is not yet wired in. |
| Choke: `0.05`, 7th power, onset scale `10`, threshold `1.1` `losses.py:614-618` | as printed | VERBATIM (values) / **PHANTOM (effect)** | Aungier (2000) via Zhang 2021 Eqs. (19)-(21) | **Ratio INVERTED vs the catalog's literal transcription** (`losses.py:545-562`): the literal form fires deep subsonic (x = +6.5, Δh ≈ 5.5e7 J/kg at HECC — an obvious blow-up); the reciprocal matches the source's own prose and gives x = −11.1. **No published NUMBER changed.** | HECC DP: **0.0 J/kg** | **PHANTOM.** `A_th := A1` (no throat station exists — debt D5) ⇒ the driving difference is 0. Becomes load-bearing in slice 10 (sweep to choke). |
| Entrance diffusion: `0.4` (and unimplemented Kosuge `0.5`, `1.75`) `losses.py:657` | 0.4 | VERBATIM (value) / **PHANTOM (effect)** | Aungier (2000) via Zhang 2021 Eqs. (22)-(24) | No | HECC DP: **0.0 J/kg** | **PHANTOM.** Same `A_th := A1` stand-in ⇒ `W1xi − Wth ≡ 0`, and `Δh_inc ≡ 0`, so `max(0, 0−0) = 0`. |

### 3.2 Parasitic

| Symbol | Value | Status | Primary source | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| Daily & Nece `0.25·…/4`, `3.7`, `0.102`, `G^0.1`, `Re^-0.2` `losses.py:717-721` | as printed | VERBATIM | Daily & Nece (1960), ASME J. Basic Eng. 82(1), via Zhang 2021 Eqs. (52)-(53) | No | HECC DP; **1254 J/kg** | Notes §8a flags the leading `0.25·(…/4)` double factor as a possible transcription artefact in Zhang. **Reproduced exactly, not "fixed"** — per the no-tuning rule. |
| Daily & Nece transition `Re₂ = 3e4` `losses.py:717` | 3e4 | **UNVERIFIED / disputed** | Zhang 2021: 3e4. radcomp/CIMdes: **3e5** | Literature disagrees with itself | HECC Re₂ ≈ 3e7 — turbulent either way | Immaterial *here*; not resolved. Will matter for a small/low-speed machine. |
| `G` = back-face clearance ratio `losses.py:700` | **0.05** | **UNVERIFIED for this machine** | Daily & Nece tested `G = 0.0127–0.217`; 0.05 is the order-of-magnitude midpoint of that range | **Yes — no measured value exists.** Neither `Impeller` nor `MeridionalPath` carries a back-face cavity | Sensitivity checked numerically: across the ENTIRE Daily & Nece tested range, ψ moves 0.7803 → 0.7819 (≈0.002, ~5% of the gate) | Exponent 0.1 makes this a weak knob. Low risk — but it is still an unmeasured input. |
| Recirculation `8e-5`, `sinh`, `3.5`, cubic `losses.py:798` | as printed | VERBATIM | Oh, Yoon & Chung (1997); Zhang 2021 Eq. (49); confirmed by CIMdes `loss.py::RecirculationLoss` | No | HECC DP: **13 183 J/kg = 91.3% of ALL parasitic work** | ⚠ **THE MODEL'S SECOND-LARGEST RISK — see §4.** Upstream `otac.py:669` double-converts α₂ to radians and silently zeroes this term; not reused here. |
| `alpha2_warn_deg` (tripwire, not physics) `losses.py:774` | 70.0 | **UNVERIFIED — engineering judgement** | **None.** Oh 1997 states no validity range for α₂ | N/A (a guard, not a term) | Fires at the HECC DP (α₂ = 76.3°) | Correctly labelled in-code as *"a tripwire, not a physical limit. Do not cite it as Oh's."* |
| Leakage discharge coefficient `0.816` (= √(2/3)) `losses.py:851` | 0.816 | VERBATIM | Aungier, gap discharge coefficient (notes 02 §6d) | No | HECC DP: **1.9 J/kg = 0.01% of parasitic work** | **Debt D6: effectively INERT.** A configured model contributing 2 J/kg out of 14 439 is not validated by this case — it is merely not zero. |
| `Lm := L̃` inside leakage `losses.py:845` | — | **PROXY** | — | — | — | The impeller meridional length is not carried; the **UNVERIFIED** `L̃` closure stands in for it. A proxy built on an unsourced closure. |
| `b1 := r1s − r1h` `losses.py:844` | — | exact | — | — | — | Genuinely exact geometry, not an approximation. |

---

## 4. The parasitic budget is one term (debt D7 — documented, NOT fixed)

At the HECC design point: recirculation **13 183 J/kg**, disc friction **1254**, leakage **1.9**.
`ImpellerRecirculationOh` is **91.3% of all parasitic work**, and the entire ψ result rests on it
(delete it and ψ → 0.769).

Its argument is `sinh(3.5·α₂³)` = sinh(8.26) ≈ 1930 — deep in the exponential region, where a
**1° error in α₂ swings the term by ~32%** (`losses.py:753-774` tabulates this). And **α₂ is not
a measurement**: it is a computed output of slip × backsweep × blockage × Cm₂, none of which is
independently validated.

The audit brief lists D7 as *"now fixed"* — **it is not.** `tests/unit/test_loss_set_is_not_vacuous.py`
adds the guard, and the guard **fails**: `test_no_parasitic_loss_dominates` is a `strict=True`
xfail at a 60% threshold (89–91% actual). `test_every_configured_loss_actually_contributes` is
also a strict xfail (three loss models return exactly 0.0 — the phantoms of §3.1). The tests make
the defect *visible and un-ignorable*. They do not remove it. Expected to resolve only with the
Japikse two-zone model (fix-plan item 5c), which replaces recirculation *and* mixing — two proxies
for the same missing jet/wake physics.

---

## 5. Slip — `turbodesign/centrifugal/slip.py`

| Symbol | Value | Status | Primary source | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| Wiesner `σ_B = 1 − √cos β₂b / Z^0.7` `slip.py:120` | exponent 0.7 | VERBATIM | Wiesner (1967), via Zhang 2021 Eq. (9) | No | HECC DP (the default slip model in every validation fixture) | The industry-standard fit to Busemann. |
| Wiesner limiting radius ratio: **`8.16`**, **exponent `3`** `slip.py:123,127` | 8.16, 3 | **UNVERIFIED** | **None.** Wiesner (1967) is paywalled (ASME); only the *existence and shape* of the two-branch behaviour is corroborated (ETC2023-167; Qiu 2011 §3.1) | Unknown | **Never exercised** — `r1_over_r2` defaults to `None`, so the correction is skipped in every current test and driver | **Debt D2.** Inert today, load-bearing near the limiting radius ratio. Verify against Wiesner (1967) / Dixon & Hall §7 / Aungier (2000) before relying on it. |
| Stanitz `0.63` `slip.py:152` | 0.63 | CITED-ONLY (consistent across every secondary source; Stanitz 1952 itself not obtained) | Stanitz (1952) | No | not used in any validation fixture | Validity ≈ −45° ≤ β₂b ≤ +45°. |
| `BusemannSlip` | delegates to Wiesner's basic form `slip.py:179` | PROXY | Busemann (1928) is published as CHARTS only | — | not used | **Debt D4 (fix-plan's numbering):** cosmetic, but say so — this class is not Busemann. |
| Qiu `F`-factor leading **`2`** `slip.py:258` | 2 | **UNVERIFIED DISCREPANCY** | Qiu, Japikse, Zhao & Anderson (2011): the paper's **body (Eq. 6) omits the 2; the Appendix includes it** | **A choice was made.** This code uses the **2**, matching CIMdes and reproducing the paper's own Stodola-reduction sanity check | not used in any validation fixture (Wiesner is the default everywhere) | **Debt D3.** The primary source contradicts itself. Bites at slice 9 (speedlines), where Qiu is meant to become the default *because* it varies with operating point. |
| Qiu `Δσ_turn ≈ F·φ₂·tan(β₂b)/4` `slip.py:267` | — | **PROXY, UNVERIFIED** | **Not in Qiu 2011.** Substitutes `tan(β₂b)` for `s₂·(dβ/dm)₂/cos β₂b` | **Yes** — the real model needs `dβ/dm`, which `Impeller` does not carry | — | **Debt D1.** Qiu was chosen as the default *because* it responds to the operating point; a proxy weakens exactly that claim. `Δσ_passage` (needs `d(ρb)/dm`) is **dropped entirely**. `γ₂ = 90°` and `t₂/s₂ = 0` are further documented stand-ins. |

---

## 6. Geometry and gas — `components.py`, `state.py`

| Symbol | Value | Status | Primary source | Deviates? | Validated against | Notes / risk |
|---|---|---|---|---|---|---|
| `Z_eff` `components.py:80-146` | **25.4048** (HECC, 15 + 15) | **DERIVED** | Aungier's splitter treatment as transcribed by Li et al. 2023, *Machines* 11(1) 118, §1: `Z_eff = Z_FB + Z_SB·(L_SB/L_FB)` (verified against the paper PDF) | No | HECC DP | `L_FB = 0.209875 m` (8.2628 in), `L_SB = 0.145580 m` (5.7315 in) — **TRUE meridional camberline lengths, span-averaged from NASA Appendix C** (main C.3-C.13, splitter C.14-C.24) via `extract_hecc_blade_angles.py`. Ratio **0.6937**. |
| `Z_eff` fallback (radial-extent proxy) `components.py:138-146` | 25.308 (HECC) | PROXY | — | — | — | The **old** proxy measured `L_FB` from **r = 0, the shaft centerline** — where no blade exists. Wrong in principle; **within 1% in practice** (25.308 vs 25.405). Fixed because it is wrong, **not because it moves a number**. An earlier audit's estimate of ~29.3 is refuted by direct measurement. The proxy is still the default when lengths are not supplied — and three fixtures (slices 3/4, vacuous-loss) still hit it. |
| `blockage` `components.py:54` | **0.0** | — (no empirical correction) | — | — | slices 1-5 | A previous version defaulted to **0.05**, "justified" by a target area that already contained the 5% being solved for — circular, and a free knob no test could see (blockage 0.00/0.05/0.08 → PR 6.817/6.734/6.679, all passing). **Killed. Do not restore without a primary source.** |
| `tip_clearance` ε `components.py:64` | 0.000305 m (0.012 in) in HECC fixtures | VERBATIM | NASA CR-2014-218114/REV1, Table 1 | No | HECC DP | **Fix-plan B4:** real clearance is a *schedule*, not a number (CC3's measured LE/knee/TE = 0.006/0.024/0.008 in — a **4× variation**), and Jansen's clearance loss is linear in it. A single value is a known approximation error. |
| `x_le` `components.py:55` | `None` → argmin-hub-radius heuristic | **PROXY** | — | — | — | A **modelling assumption, not a geometric fact.** Benign in slice 1; load-bearing from slice 4 (incidence, inducer relative Mach) on. |
| `Air.cp` `state.py:62` | 1005.0 J/(kg·K) | VERBATIM | standard air | No | all | |
| `Air.R` `state.py:63` | 287.0 J/(kg·K) | VERBATIM | standard air | No | all | |
| `Air.gamma` `state.py:73` | **1.39972 — DERIVED, never an input** | **DERIVED** | `γ = cp/(cp − R)` | — | `test_entropy_does_not_decrease` | Supplying cp=1005, γ=1.4, R=287 **over-determines the gas** and manufactures ds = +0.185 J/(kg·K) across a *lossless* impeller. **Do not "restore" γ as an input field.** |
| `Air.mu` `state.py:70` | 1.81e-5 Pa·s | VERBATIM | ISA @ 288.15 K (ISO 2533:1975; White, *Viscous Fluid Flow*, Table 1.3) | No | HECC DP | Held **constant** (consistent with constant cp/R). Feeds Jansen + Daily & Nece Reynolds numbers. |

## 7. Solver settings — `turbodesign/centrifugal/solver.py`

Numerics, not physics; listed for completeness. `brentq` `xtol = 1e-10` (`solver.py:166,204`),
`residual_tol = 1e-8` relative to mdot, `max_iter = 200` (`solver.py:181-182`). The solver
**raises `NotConverged`** rather than returning an unconverged answer. Choke is tested on the
**meridional** Mach number (`solver.py:152`) — at the HECC exit M₂ ≈ 1.08 while Mm₂ ≈ 0.22
(`docs/PHYSICS-RULES.md` rule 5). No tunable coefficient lives here.

---

## 8. The validation reality — stated without euphemism

`docs/centrifugal/03-validation-matrix.md` claims **5 machines / ~40 operating points / one frozen
coefficient set**. What actually exists today:

> **1 machine. 1 operating point. 1 constrained scalar (ψ). And ψ currently MISSES.**

- **CC3 CANNOT RUN.** `data/cc3/` holds only `README.md`, `design_point.yaml`, `geometry.yaml`,
  `speedline_digitized.csv` — **no `flowpath_hub.csv` / `flowpath_shroud.csv`**, which is the only
  geometry format `MeridionalPath.from_csv` accepts. **There is no YAML loader anywhere in
  `turbodesign/centrifugal/`** (`grep -rn yaml turbodesign/centrifugal/` → nothing). **No test and
  no driver references CC3** (`grep -rln cc3 tests/ my_scripts/ turbodesign/` → nothing). SRV2 and
  Eckardt are in the same state.
- **`diffuser=None`** in every fixture (`test_slice5_full_loss_set.py:91`). The model's
  **impeller** PR = 5.402 and η_poly = 0.9013 are therefore **NOT comparable** to NASA's **STAGE**
  values (PR 4.68, η 0.855). No assertion in the suite compares them; the eta test asserts only a
  100-point-wide plausibility band, `0.86 < eta_poly < 0.96`
  (`test_slice5_full_loss_set.py:134`). **ψ is the ONLY constrained output. Everything else floats
  free.**
- Therefore: **one scalar, one point, ~15 coefficients, plus a slip model and a geometric angle.**
  Even if ψ hit exactly, that would be an underdetermined fit, not a validation. It is precisely
  the situation `docs/PHYSICS-RULES.md` warns about: *"A meanline code with ~10 loss correlations plus a slip
  model has enough free parameters to hit any single design point by tuning. Hitting one point
  proves nothing."*
- An overfitting audit (2026-07-11) reached the same conclusion independently: **the model is
  UNIDENTIFIABLE** — a continuous one-parameter family of (`Z_eff`, `backsweep`) hits ψ = 0.81
  exactly, and PR and η cannot distinguish between the solutions, because neither is constrained
  by anything.

**Nothing in this ledger is validated in the sense the matrix means. Until a second machine runs
on the same frozen coefficients, every "Validated against" cell above reads: *one point, and it
misses*.**

---

## 9. Open debt, collated

| # | Debt | Where | Status today |
|---|---|---|---|
| D1 | `QiuSlip` lacks `dβ/dm` and `d(ρb)/dm`; `tan(β₂b)` proxy | `slip.py:267` | **Open** — UNVERIFIED proxy. Bites at slice 9. |
| D2 | Wiesner limiting radius-ratio constants 8.16 / exponent 3 | `slip.py:123,127` | **Open** — UNVERIFIED, source paywalled. Inert (never invoked) today. |
| D3 | Qiu F-factor: factor-of-2, paper body vs appendix | `slip.py:256-264` | **Open** — a choice made (the `2`), documented, matching CIMdes. |
| D4 | Blade camberline length `L̃` — code-only closure, no primary source | `losses.py:230-254` | **Open** — feeds skin friction, mixing, AND leakage. |
| D5 | `A_th ≈ A1` — no throat station exists | `losses.py:605,654` | **Open** — makes choke + entrance-diffusion PHANTOM. |
| D6 | Leakage contributes 1.9 J/kg (0.01% of parasitic) | `losses.py:855` | **Open** — effectively inert; not exercised by this case. |
| D7 | No parasitic dominance guard | `tests/unit/test_loss_set_is_not_vacuous.py:101-129` | **Guard EXISTS and FAILS (strict xfail).** The defect is *documented*, **not fixed**: recirculation is 91.3% against a 60% threshold. |
| — | Incidence loss structurally zero | `losses.py:392-399` | **Open** — β₁b now exists in `data/hecc/blade_angles.csv` (31.5°→55.2°) but is not wired into `Impeller`. |
| — | ψ gate misses at the true geometry | `test_slice5_full_loss_set.py:99` | **Reported as a strict xfail. Do not widen the gate; do not retune.** |
