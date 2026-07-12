# Paper — component index

> ## 🛑 CANONICAL NUMBERS LIVE IN `docs/paper/CURRENT-NUMBERS.md`
> That file is **GENERATED** by `my_scripts/current_numbers.py` from a full re-solve, and
> `tests/validation/test_current_numbers.py` **fails if it drifts by a single digit**. Any number in
> *this* document that disagrees with it is stale. **Cite the generated file, never a prose summary.**
> Rows below marked *(post-E-R3)* are current; rows recording an experiment **as it was run** keep
> their original numbers on purpose — they are the historical record, not a status report.


**Status:** collecting components. **The paper is NOT being written yet.**

**⚠️ THIS FILE REFERENCES. IT DOES NOT COPY.**
Every number below lives in exactly one place, and this index points at it. The most instructive bug
of 2026-07-11 was a regression guard that *copied* the driver's configuration: it drifted within the
hour and went on passing at `rel=1e-12` while guarding a machine that no longer existed. **A paper
folder full of copied numbers rots the same way.** Re-derive; never transcribe.

**Reproduce every number in this index:**
```bash
uv run python my_scripts/hecc_stage.py     # the design point + speedline
uv run python my_scripts/current_numbers.py  # THE CANONICAL NUMBERS (generated, guarded)
uv run pytest -q                            # 347 passed, 4 xfailed
```

---

## 1. The claim

> **A centrifugal meanline model, built from published correlations with ONE frozen coefficient set
> and NO tuning, over-predicts the delivered pressure of a modern high-loading backswept impeller by
> ~6 %. Six independently-sourced corrections made the disagreement WORSE, not better. The residual
> is structural, it is an INTERNAL loss of ≈6–7 kJ/kg, and no coefficient, blade count, slip model or
> blockage in its published range can supply it.**

**The methodological claim is the stronger one:** every input is traceable to a published coordinate
table or figure; every failure is reported; and **the model was made worse, on purpose, six times,
because each change was true.**

---

## 2. Headline numbers — HECC design point

**⚠️ Superseded 2026-07-12 by E-R3** (`docs/centrifugal/26-prereg-r3.md` prereg, `27-r3-result.md`
result): two transcription defects repaired (a spurious `2.0 *` in Jansen's skin-friction `d_h`; two
`VanelessSpace` friction ODEs that disagreed by exactly 2). **Neither was a coefficient value change —
both were structural-literal fixes.** The `model (after S0–S6)` and the intermediate S7-freeze columns
below are kept as **history**; the rightmost model column is CURRENT.

| | model (start) | model (after S0–S6, historical) | **model (CURRENT — post-E-R3)** | NASA measured ± 2σ | **error / 2σ (current)** |
|---|---|---|---|---|---|
| **stage PR_tt** | 4.9222 (+5.07 %) | 4.9502 (+5.67 %) *(historical)* | **4.932766316914807 (+5.30 %)** | 4.6847 **± 0.0074** *(STATED)* | **33.5× — FALSIFIED** |
| ψ (work factor) | 0.8235 (+1.67 %) | 0.8190 (+1.11 %) *(historical)* | **0.8202614768286391 (+1.27 %)** | 0.8100 **± 0.0080** *(**DERIVED**, §7)* | **1.28× — just past the noise floor** |
| η_poly (real-gas) | 0.8609 (+0.66 %) | 0.8678 (+1.46 %) *(historical)* | **0.8647596926867122 (+1.10 %)** | 0.8553 *(η_tt band ±1.1 pt)* | **0.86× — inside the bars** |

> **ONE quantity is falsified beyond the instrument: stage PR, by 33.5×.** η is *inside* its error bars.
> **ψ sits at 1.28× its (derived) 2σ band — just past the noise floor.**
>
> **The paper's central claim rests on PR alone, and it says so.** Sources: `data/hecc/UNCERTAINTY.md`
> (Braunscheidel et al. 2014), `docs/paper/01-uncertainty.md` (ψ's propagated band), and
> `docs/centrifugal/27-r3-result.md` (E-R3, the CURRENT numbers — 2026-07-12).

---

## 3. Components — where each lives

| # | component | file | status |
|---|---|---|---|
| A | **The model, as implemented** — stations, triangles, every loss, every coefficient, the cross-station audit | `docs/centrifugal/12-model-as-implemented.md` | ✅ |
| B | **Literature review** — 5 candidates, 5 closed negative, with citations | `docs/centrifugal/13-literature-review.md` | ✅ (contains a **retraction**, §1.1) |
| C | **Pre-registered experiments** — refutation criteria, and **one prediction that was REFUTED** | `docs/centrifugal/15-experiments-prereg.md` | ✅ |
| D | **The code-update plan** | `docs/centrifugal/16-code-update-plan.md` | ✅ |
| E | **The TDD plan** — RED/GREEN per slice | `docs/centrifugal/17-tdd-plan.md` | ✅ |
| F | **Multi-machine campaign** | `docs/centrifugal/18-multi-machine-campaign.md` | ✅ |
| G | **THE VALIDATION MATRIX = THE DESIGN SPACE** | `docs/centrifugal/19-validation-matrix.md` | ✅ **the paper's spine** |
| H | **Coefficient ledger** — every number, its source, its status | `data/coefficients.md` | ✅ |
| I | **Rig uncertainty** — traced to Braunscheidel 2014 | `data/hecc/UNCERTAINTY.md` | ✅ |
| **I2** | **UNCERTAINTY: stated / DERIVED / SCALED** — ψ's band derived; the scaling policy for rigs that publish none | **`docs/paper/01-uncertainty.md`** | ✅ **changes the argument** |
| J | **Physics rules** — the normative reference | `docs/PHYSICS-RULES.md` | ✅ |
| K | Figure: speedline, model vs NASA | `my_scripts/outputs/hecc_speedline.png` | ⚠️ **regenerate — predates S0–S6** |
| L | Multi-machine results | — | ⏳ **not run yet** |

**The implementation:** `turbodesign/centrifugal/{state,geometry,slip,components,losses,diffusion,solver}.py`
Upstream NASA `turbodesign/` is **byte-identical to main** — verify:
`git diff main..HEAD -- turbodesign/ ':!turbodesign/centrifugal/'` (must be empty).

---

## 4. The six corrections — each made the model WORSE or bought nothing

| slice | the defect | ΔPR | commit |
|---|---|---|---|
| **S1** | `_camberline_length` used the **wrong flow coefficient** (`Vm1/U1 = 0.759` vs the source's global `φ_t = 0.0608` — **12.5×**). `L_z = 0.580 m` on an impeller **0.432 m in diameter** — *longer than it is wide*. Inflated skin friction 2580 J/kg, **masking 1.5 points of the PR error.** | **+1.5 pt WORSE** | `e960979` `29ff008` |
| **S2** | `_diffusion_factor` was an **unsourced hybrid**: Coppage's D_f + the **no-splitter** constant 0.75 + Aungier's **fractional** Z_eff — a combination **appearing in no source.** Galvas (TN D-7487 B59 + FORTRAN `CONST1`) prescribes **K_BL = 0.6** for splittered impellers and an **integer** blade count. | **+0.24 pt WORSE** | `34b828f` |
| **S3** | `ImpellerEntranceDiffusionAungier` was **identically zero, forever** (`W_th := W₁ξ`). | −0.27 pt | `e4815cc` |
| **S4** | Exit **metal blockage** (1.58 %) absent; and `ImpellerMixingAungier` **could not see blockage at all** (hardcoded `A₂`). | −0.25 pt | `4cb610e` |
| **S5** | Vaned diffuser counted **40 vanes where only 20 exist** over the first third. | −0.63 pt | `978595f` |
| **S6** | Qiu's `Δσ_turn` proxy had the **WRONG SIGN** (+0.028 where the geometry gives −0.008). Its σ = 0.885 sat near the "wanted" value **by compensating error.** | 0 (unused) | `531c2e1` |

**Net: PR +5.07 % → +5.67 %.** Pre-registered as such (`15-experiments-prereg.md`).

---

## 5. The five falsifications — nothing in the model can close the gap

1. **Monte-Carlo identifiability** — 400 samples over the *published-range* box. No point fits.
2. **Parasitic probe** — deleting Oh's recirculation (**90 % of all parasitic work**) moves PR by **0.2 %.** ⇒ rule 6: *parasitic adds work, not pressure.* **ψ and PR have different causes.**
3. **Slip-Z probe** — no blade count reconciles ψ, PR, η and choke. **Z = 30 (the defensible reading) makes everything worse.**
4. **Exit blockage** — ψ needs B ≈ 0.09; **PR needs B ≈ 0.18.** The lever is the wrong *shape*.
   *(Items 2 and 4 have a common cause, measured independently in `data/coefficients.md` §3.1b:
   blockage reaches ψ mainly through a **parasitic** channel, which by rule 6 adds work, not pressure.)*
5. **D_f envelope** — across *every* defensible (Z, K_BL), PR spans 0.64 points. **Supplies 8 % of the requirement.**

**And even a perfectly free slip factor fails: ψ demands σ = 0.898, PR demands σ = 0.872.**

---

## 6. The methodology findings — the transferable part

1. **A term that cannot fire cannot be caught being wrong.** **Eight** bugs of this class:
   identically-zero incidence; a dimensionally-wrong choke loss (**missing its square** — returned m/s
   where J/kg was needed); `Z_eff` from the shaft centerline; `Z_eff` blocking the **inlet** where the
   splitters *do not exist*; `W_th := W₁ξ`; **40 vanes at a 20-vane station**; a blade length taken
   from the **leading-edge angle**; and `ImpellerLeakageAungier`'s leakage loss, dimensionally m/s
   where J/kg was needed (R1) — **the EIGHTH instance**, flagged `# BROKEN` rather than repaired
   because fixing it would require inventing an unsourced factor (`docs/paper/02-experiment-register.md`
   §C, R1).
2. **Sourcing an input honestly moved the model AWAY from the measurement — SEVEN times now** (Fig-18
   backsweep; slip's Z; the camberline length; Galvas's K_BL; and E-R3's Jansen skin-friction fix,
   the seventh). *That is the signature of a compensating error being removed.*
3. **A regression guard that duplicates the configuration it guards cannot fail for the reason it
   exists.** Found passing at `rel=1e-12` on a machine that no longer existed.
4. **A derivation must not be chosen because it reproduces the prediction.** S1 nearly adopted a wrong
   blade length **because it matched a figure in our own plan.** *Agreeing with your own estimate is
   not validation.*
5. **The pre-registration was REFUTED by the implementation** (S3: predicted 0 J/kg, got 248) — because
   an **unverified number in our own research brief** (`Vm1 ≈ 152` vs the real 139.07) propagated into
   a literature review and into a prediction. ***Verify against the source, not against our own
   summary*** — and the summary was ours.
6. **We treated the rig as error-free.** It is not. Only PR is falsified beyond the instrument.
7. **A GEOMETRY NOTHING PLOTS IS A GEOMETRY NOTHING CHECKS.** The HECC meridional passage
   self-intersected — hub outboard of shroud from x = 0.341–0.361 m, exit area **23× too small**,
   `b₂` encoded as 0.115 mm beside a comment claiming 15.47 mm (`docs/PHYSICS-RULES.md` rule 4
   exactly inverted). It survived **340 tests, 63 registered experiments, a root-cause analysis that
   NAMED this very defect (A2), and four audit passes.** A human found it in **two seconds**, by
   looking at the plot — the first defect in this project a human caught rather than a probe.
   (`docs/paper/03-phase-b-findings.md` §9)
8. **A COEFFICIENT LEDGER GUARDS THE NUMBERS YOU THOUGHT TO NAME.** The freeze guard
   (`test_frozen_coefficients.py`, 57 named coefficients, 120 assertions) stayed **GREEN throughout**
   E-R3's two transcription-defect repairs, because **neither defect was a named coefficient** — both
   were **structural literals** (a `2.0 *` inside an expression; a `/2.0` inside an ODE) that between
   them moved HECC's stage PR by **1.0 percentage point**. The guard is not wrong; its scope is
   narrower than "the coefficient set is frozen" has been assumed to mean.
   (`docs/centrifugal/27-r3-result.md` §5)
9. **Getting the physics right is not evidence that the provenance is right.** THREE fabricated
   author attributions were found and corrected on papers this project had opened and read
   correctly, equation numbers and all: **Kovář et al. 2021**, not "Zhang"; **Yang, Liu & Zhao
   2023**, not "Li, Zheng"; **Agromayor, Müller & Nord (2019)**, not "Anand" and "Pini" —
   both of the latter two names were invented outright. (`docs/paper/03-phase-b-findings.md` §3;
   `data/coefficients.md` 2026-07-12 citation-correction note)

---

## 7. ψ's uncertainty — DERIVED, and it retires a target

**No machine in the matrix publishes ψ's uncertainty.** It does not need to: it is derivable from
quantities HECC *does* state. `ψ = cp·ΔT₀/U₂²`, with σ(ΔT₀) = √(1.28² + 1.39²) = 1.89 K (2σ):

```
psi_measured = 0.8100 +- 0.0080   (2 sigma, DERIVED -- docs/paper/01-uncertainty.md)
```

**CURRENT (post-E-R3, `docs/centrifugal/27-r3-result.md`):**

| quantity | error | **error / (2σ)** |
|---|---|---|
| **stage PR_tt** | +0.24806631691480696 | **33.5×** |
| **ψ** | +0.010261476828639093 | **1.28×** |

> **ψ is BARELY falsified — it sits just past the edge of the measurement noise. PR is falsified by
> 33.5×.**
>
> **Independent, quantitative confirmation of the parasitic probe**, by a methodologically unrelated
> route (instrument metrology vs a model sensitivity sweep): **ψ and PR do not share a cause.**
>
> **And it retires a target.** Every ψ gate this project has passed and failed against (±0.03 —
> *engineering judgement*) was arguing about a quantity whose true 2σ band is **±0.008** and whose
> residual is **1.28× that band**. **The paper's central claim rests on PR alone, and it must say so.**

### ⚠️ SCALED uncertainties — the policy

CC3 and SRV2 publish **none**. Their bands are **SCALED from the nearest rig with a stated one**
(`docs/paper/01-uncertainty.md` §3), under four rules: a scaled band may only **widen**, never narrow;
it can **never** be used to claim a machine *passed* — only to judge whether a **miss** is significant;
every scaled number is tagged **`# SCALED — UNVERIFIED`** with its donor rig named; and **any
conclusion resting on a scaled band is SUSPENDED** until the real number is found.

CC3 scales from HECC — **same rig, same hardware, same instrumentation** — which is nearly a transfer.
SRV2 scales from Eckardt (same lab, decades apart, different rig) and is **thin; say so.**

---

## 8. Still to do before the paper

- [ ] Fable review of S0–S6 → fix findings
- [ ] **Freeze coefficients; commit predictions** (`18-multi-machine-campaign.md` §6)
- [ ] **Run LSCC** (low Mach, **no splitters**, stated uncertainty) — the decisive experiment
- [ ] LUT (vaneless ⇒ impeller in isolation), Eckardt O/A, CC3
- [ ] **Resolve Eckardt's rpm conflict** — Kovář et al.: 14 000 rpm / PR 2.1; **Eckardt's own dissertation:
      18 000 rpm / PR 2.68.** Validating the wrong operating point is the S3 error again.
- [ ] Propagate ψ's uncertainty from ΔT₀ (§7)
- [ ] Regenerate the speedline figure (post-S6)
- [ ] Strip AI-attribution trailers from commit messages before any upstream PR

## 9. Key sources (in `research/papers/`, gitignored)

Braunscheidel et al. 2014 (HECC test + **the only uncertainty analysis**) · Medic et al.
NASA/CR-2014-218114/REV1 (HECC geometry, Appendix C, Fig 18) · **Harrison 2020 Purdue dissertation**
(*five modern impellers; **Wiesner captures only 52 % of data within ±0.05***) · Galvas NASA TN D-7487
(1973) · Kovář et al. 2021 *Energies* 14(24):8545 · Qiu et al. 2011 *J. Turbomach.* 133:041018 ·
Eckardt NASA TM-75232 · **NASA LSCC TM-103710 / TM-4481 / TM-106421** · LUT ETC2023-109 · Meroni et al.
2018 *Applied Energy* 232:139–156 · Yang, Liu & Zhao 2023 *Machines* 11(1):118
