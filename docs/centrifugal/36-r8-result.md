# E-R8 — result. Scored against `35-prereg-r8.md`, committed `9a717b9` **before** any counterfactual.

**Nothing adopted. Nothing tuned.** `turbodesign/` unchanged; ledger blob `47a5a94f…` unchanged.

---

## 1. The scorecard

| # | pre-registered | measured | verdict |
|---|---|---|---|
| **P1** | The model is **configuration-blind**, totally | Deleting the **entire** downstream path leaves HECC's impeller **bit-identical** (PR 5.374055600800714, ψ 0.8202614768286391) | ✅ **CONFIRMED** |
| **P2** | ⭐ Eckardt's and CC3's measuring stations are **NOT** at the same r/r₂ | **Eckardt r/r₂ = 1.017. CC3 r/r₂ = 1.18.** Both now sourced. | ✅ **CONFIRMED — the paper's "same-measurand pair" claim is FALSE AS WRITTEN. See §3.** |
| **P3** | ⭐⭐ A station/BC difference **CANNOT flip a sign** | Re-scoring CC3 at **Eckardt's** station moves it **+19.24 → +22.84 %**. Still **strongly positive**. Eckardt stays **−4.51 %**. | ✅ **CONFIRMED. H_doctrine SURVIVES. The opposite signs are NOT a measurand artefact.** |
| **P4** | At least one machine's **magnitude** moves **> 1 pp** | **CC3 moves 3.60 pp** | ✅ **CONFIRMED — the confound is REAL and NOT negligible.** |
| **P5** | Nothing adopted; no exit BC added | none | ✅ **HONOURED** |

---

## 2. What the sources actually say (all three, from held primaries)

| | discharged into | measuring station | how ṁ was set | configs tested |
|---|---|---|---|---|
| **Eckardt O** | **vaneless** diffuser → **throttle ring** (R/R₂ = 1.91) → collector | **R/R₂ = 1.017** — Table 6.1's column is headed *"Impeller outlet, (R/R₂ = 1.017)"* | downstream motorised throttle slide; open atmospheric circuit | **vaneless only** |
| **CC3** | **vaneless** diffuser → 16 structural pins (R/R₂ = 1.45) → S-bend → axial | **R/R₂ = 1.18** — *"exit rakes … at radius ratio R/R_TE = 1.18"* | ⚠️ **NOT IN ANY HELD SOURCE** | **TWO** — vaned **and** vaneless. **Our Fig. 8 target is the VANELESS one** ✅ |
| **HECC** | vaneless → **vaned diffuser** → 90° bend → **EGV** → facility **collector + throttle valve** | **STAGE: p₀,₃/p₀,₀ — inlet PLENUM to EGV-exit rating plane** (r/r₂ ≈ 1.40–1.45) | **downstream facility throttle valve** (rotating sleeve), suppressed inlet | vaned **and** vaneless *(see §5)* |

**The drivers each model their machine at its own correct station** — `eckardt_stage.py` `R3 = 1.017·R2`,
`cc3_stage.py` `R3 = 1.18·R2`. **There is no scoring bug.** But the errors are **not the same
quantity**.

---

## 3. ⭐ P2 CONFIRMED — the "same-measurand pair" claim is FALSE. And it does NOT save the model.

The paper's defence against the HECC stage-confound reads: *"the clean **same-measurand**
opposite-sign pair is Eckardt(−) vs CC3(+)."* **They are not the same measurand.**

**Eckardt is measured essentially at the impeller lip (1.017 — 1.7 % of radius).
CC3 is measured after 18 % of radius of vaneless diffusion.**

**How much is that worth? Measured, in the model's own vaneless space:**

| CC3 model PR, scored at | PR | vs measured |
|---|---|---|
| **r/r₂ = 1.017** *(Eckardt's station)* | 5.1184 | +22.84 % |
| r/r₂ = 1.10 | 5.0373 | +20.89 % |
| **r/r₂ = 1.18** *(CC3's own, as shipped)* | **4.9685** | **+19.24 %** |

**The measurand difference is worth 3.60 pp.** *(This is a model-internal span, not an error — CC3 has
no measurement at 1.017 to score against.)*

> ## THE CONFOUND IS REAL, AND IT IS 6.6× TOO SMALL TO MATTER.
> Eckardt **−4.51 %** and CC3 **+19.24 %** are **23.75 pp apart**. The station difference between them
> is worth **3.60 pp**. **It cannot close the gap and it cannot flip a sign.**
>
> **H_doctrine SURVIVES.** The opposite-sign result is **NOT** an artefact of comparing different
> measurands — **and this is now MEASURED, where before it was ASSUMED.**

**But the claim must be REWRITTEN, not defended.** The honest form:

> *"Eckardt and CC3 are NEAR-same-measurand — 1.017 vs 1.18 r/r₂ — differing by a vaneless span worth
> 3.60 pp in the model, which is **6.6× too small** to explain their 23.75 pp opposite-signed spread."*

**That is a stronger sentence than the one it replaces, because it is quantified rather than asserted.**

---

## 4. ⚠️ THE LEAD — AND IT IS THE FIRST ONE THAT ALIGNS WITH THE SIGN MAP. **IT IS NOT A MECHANISM YET.**

**Eckardt's rig was DELIBERATELY BUILT so that downstream cannot influence the impeller.** TM-75232,
on the throttle ring:

> *"in its narrowest cross-section a **critical state** appears and thus **downstream disturbances
> cannot react on the bladeless diffuser**"*

and the diffuser is unbladed *"[which] permits **unfalsified analysis of the impeller outlet flow**."*
**Eckardt choked his own throttle ring on purpose, to isolate the impeller.**

**That is EXACTLY the model's assumption** — no exit boundary condition, mass flow specified, impeller
blind to downstream (P1).

| machine | is the impeller isolated from downstream *in the rig*? | is the model's no-exit-BC assumption VALID? | sign |
|---|---|---|---|
| **Eckardt O** | **YES — choked throttle ring, by design** | ✅ **VALID** | **−** |
| **CC3** | no — pins, S-bend, no isolation described | ❌ invalid | **+** |
| **HECC** | no — vaned diffuser + facility throttle valve | ❌ invalid | **+** |

> ### 🛑 THE MODEL'S BLINDNESS IS PHYSICALLY CORRECT ON EXACTLY THE ONE MACHINE THAT CARRIES THE
> ### NEGATIVE SIGN, AND INVALID ON BOTH MACHINES THAT CARRY THE POSITIVE SIGN.
>
> **THIS IS A LEAD. IT IS NOT A MECHANISM, AND IT IS NOT CLAIMED AS ONE.**
> **FIVE mechanisms have been invented and refuted in this project, two of them by the documents
> written to catch the first.** An alignment between a structural assumption and a sign map is
> **exactly** what F4 and F5 looked like **before they were killed by their own probes.**
>
> **It requires its own pre-registration and its own falsifier. It gets one (E-R9). It is written down
> here as a LEAD, in the result document, so that it cannot later be presented as a prediction.**

---

## 5. 🛑 A REPO ASSERTION IS FLATLY CONTRADICTED BY A PAPER WE ALREADY HOLD — AND IT OPENS A DOOR

**`data/hecc/MAP_README.md` says the HECC vaneless configuration was *"NEVER PHYSICALLY TESTED."***

**IT WAS.** `research/papers/hecc_2023_vaneless_diffuser_followup_presentation.pdf` — **Harrison,
McNichols & Blaha, GT2023-103128** (Turbo Expo 2023), *"…High Efficiency Centrifugal Compressor
**Vaneless Diffuser** and Transition Duct Configurations"* — **is held in this repo and reports
exactly that test.** The README's claim was true of the *2017 Medic program* (which only
**recommends** the test) and was never updated.

> ### ⭐ THIS IS THE MOST VALUABLE THING E-R8 FOUND.
> **A HECC VANELESS configuration removes the STAGE confound entirely** — the confound the paper
> currently has to *argue around* (D6 §4). It would give **HECC and Eckardt and CC3 all in a
> vaneless, impeller-only measurand**, which is the clean three-machine comparison this project has
> never had.
>
> **The data is not digitized here and its availability is unverified.** → `docs/BLOCKED.md`.

**Two further assertions corrected** (see the commits):
- `MAP_README.md` states PR_tt is *"impeller-inlet (Station 1) to EGV-exit (Station 4)"*. **Braunscheidel
  — whose numbers `design_point.csv` reproduces to 4 decimals — says `p₀,₃/p₀,₀`: inlet PLENUM to
  Station 3.** The two documents use **different station-numbering schemes**; the value is unaffected,
  the stated definition is wrong.
- `data/eckardt/README.md` still says *"⚠ UNVERIFIED. SECONDARY LITERATURE ONLY … both Eckardt
  originals are paywalled."* **STALE** — TM-75232's full text **is held** and gives D₂, b₂, Z and β₂b
  directly. Eckardt's geometry is **no longer secondary-only**.

### ⚠️ And one warrant is UNSOURCED

`cc3_stage.py` justifies **scaling CC3's uncertainty band from HECC** on the grounds of *"same rig,
NASA GRC **CE-18**; shared hardware/instrumentation."* **"CE-18" appears in NO held CC3 source** — zero
hits in Kulkarni. It appears only in the HECC documents. **The scaling may still be defensible; its
stated warrant is not sourced.** → `docs/BLOCKED.md`. *(This matters: CC3's band is the thing that makes
CC3 unable to pass — and its premise is unverified.)*

---

## 6. What is NOT claimed

- **No exit BC was added.** `turbodesign/` is untouched. Fixing this touches **upstream defect A8**,
  which lives in the **axial** paths — the library's primary use case — and needs regression baselines.
- **§4 is a LEAD, not a mechanism.** It is not counted among the refuted five, and it is not counted as
  a discovery. **It is a hypothesis with a sign-alignment and no probe yet.**
- **CC3's 22.84 % at r/r₂ = 1.017 is NOT an error.** There is no CC3 measurement at that station. It is
  a **model-internal span**, quoted only to size the confound.
- **This does not rescue or damage CC3's admissibility.** Its band is still SCALED; **it can still only
  fail or be inconclusive, never pass.**
