# BLOCKED — everything we CANNOT do, and what it would take

**One file. If a thing is blocked by money, access, or data that does not exist, IT GOES HERE.**

This register exists because these constraints were scattered across a dozen documents, which is
exactly how they get violated — someone cites an equation number to a paper nobody has opened, or
"fills a gap" with a number nobody published.

**Three kinds of blocker, and they are NOT the same:**

| kind | meaning | can money fix it? |
|---|---|---|
| 💳 **PAYWALLED** | it exists, it is published, we have not bought it | **YES** |
| 📕 **NOT HELD** | it exists, but we have no copy (out of print, mirrors 403, ILL only) | maybe |
| 🕳️ **DOES NOT EXIST** | **nobody ever measured or published it.** | **NO. NEVER FIT IT.** |

> ## 🛑 THE RULE FOR CATEGORY 3
> **A number that does not exist is REPORTED AS A GAP. IT IS NEVER INVENTED, NEVER FITTED, AND NEVER
> BACKED OUT OF THE MEASUREMENT IT IS SUPPOSED TO PREDICT.** That is tuning wearing an experiment's
> clothes, and this project's entire contribution is that it did not do it.

---

## 1. 💳 PAYWALLED — buyable. This is the cheapest list in the project.

| source | cost / route | what it BLOCKS |
|---|---|---|
| **Aungier, R.H. (1995)**, *ASME J. Turbomach.* **117**(3):360–366, doi:`10.1115/1.2835669` | **~$25, ASME** | ⭐ **THE BIGGEST ONE.** Discharges `28-prereg-aungier.md` **Q1–Q5 (still OPEN, NOT DISCHARGED)**. Settles the **algebraic-form split** (`29-prereg` §1b): three secondary sources give a **meridional** difference, two give a **relative** one — **they are not algebraically equal, and a head-count does not decide it.** Every Aungier equation in this codebase is currently **SECONDARY** — cite *"Aungier via Güllü/Harrison"*, **never a bare "Aungier"**. |
| **Eckardt (1979/1980)**, ASME — Rotor **A** data | paywalled | **The backsweep axis of the entire validation matrix.** Rotor A (β₂b = 30°) has **no measured PR, η, or map in any held source**. Without it, backsweep is unmeasurable and **Eckardt A stays CANCELLED**. |
| **Gambini & Vellini**, Springer (2021), Ch. 6 | paywalled | The `_camberline_length` closure's lineage (**debt D4**). Its equation number is **`# UNVERIFIED`** and must stay so until the chapter is opened. |
| **Kosuge** (via Meroni) | paywalled | The 0.5 / 1.75 stall constants in `throat_relative_velocity` — **CITED-ONLY**, never verified against a primary. |

> **⚠️ PROCEDURE, BINDING:** **READ `28-prereg-aungier.md` AND `29-prereg-aungier-secondary.md`
> BEFORE OPENING THE AUNGIER PDF. If you open it first, BOTH EXPERIMENTS ARE VOID.**

---

## 2. 📕 NOT HELD — no copy. Every one of these is currently cited *through* someone else.

| source | status | what it BLOCKS / what it taints |
|---|---|---|
| **Aungier (2000)**, book, ISBN 0-7918-0093-8 | **every online mirror 403s; not on archive.org.** Interlibrary loan only | Same as Aungier 1995. The **only** secondary source that claims to cite *the book* is Güllü (2015). |
| **Oh, Yoon & Chung (1997)** | NOT HELD | ⚠️ **`ImpellerRecirculationOh` — debt D7, THE MODEL'S LARGEST SINGLE RISK.** `sinh(3.5·α₂³)` at α₂ ≈ 76°, deep in the exponential region: **a 1° error in α₂ moves this loss ~32 %**, and α₂ is a *computed output*, not a measurement. Oh states **no validity range**; our 70° warning threshold is **UNVERIFIED engineering judgement**. |
| **Coppage (1956)** | NOT HELD | The blade-loading loss and its `k = 0.02`. Transcribed identically in two held sources — but the primary is unseen. |
| **Jansen (1967)** | NOT HELD | Skin-friction and clearance losses. |
| **Wiesner (1967)** | NOT HELD | The **default slip factor**. |
| **Rodgers**, *Typical Performance Characteristics of Gas Turbine Radial Compressors* | NOT HELD (Galvas TN D-7487's Ref. 9) | Galvas's **inducer choking-incidence** correlation — the one route to a sourced inducer choke that isn't ours. It is fitted to p/c = 0.5, t/c = 0.05, **which HECC's transonic splittered inducer does not match** anyway. |
| **Meroni et al. (2018)**, *Applied Energy* **232**:139–156 | NOT HELD (**R8**) | `throat_relative_velocity` once cited **specific equation numbers** to this paper. **It was never opened.** Citation now marked `# UNVERIFIED`; the physics was independently re-verified. **Do not re-cite equation numbers to it.** |
| **Osborne, NASA CR-134782** | the throat-blockage chart lives in *its* "Reference 1", **not reproduced** | The only published **throat blockage** correlation anyone has pointed at — and it is for the **vaned diffuser**, not the inducer. |
| **Pampreen (1981)**; **Aungier & Cassin (2003)** | NOT HELD | Per **Harrison (2020)**, *"the only"* blockage models in the open literature. Both are **exit** blockage, not inducer-throat. |
| **NACA RM E53D01** | NOT HELD | The `ln(1−Df)` claim — **RETRACTED as UNVERIFIED** because of this. |

---

## 3. 🕳️ DOES NOT EXIST — nobody measured it. **MONEY CANNOT FIX THESE. DO NOT FIT THEM.**

### 3a. The one that cost us an experiment

| missing quantity | the search that established it | consequence |
|---|---|---|
| ⭐ **HECC inducer THROAT BLOCKAGE** (or discharge coefficient, or effective throat area) | **Systematically searched, E-R6 (`31-prereg-choke.md` §1).** The NASA CR says **"inducer" ZERO times**; "throat" appears **only** in diffuser contexts; no "discharge coefficient", no "effective area". Its **only** numeric blockage (**0.95**) is an **impeller-EXIT data-reduction constant, given with no source**. Braunscheidel: no number. **Harrison (2020)** — an expert on these very machines — states the correlations *are not available in the open literature* and simply **assumes a constant**. | **E-R6 P5.** A `Cd = 0.9066` (9.3 % blockage) would close the choke gap **exactly**. **IT IS NOT ADOPTED. Cd = 1 throughout.** Fitting it would have **hidden an 11.9 % pressure error behind a plausible number.** The gap is **REPORTED** (`32-r6-result.md`). |

> ### 🛑 AND ONE OF OUR OWN NUMBERS TURNED OUT TO BE FOLKLORE.
> **"Real inducers run 2–8 % blockage"** appears in `02-experiment-register.md`, `STATUS.md` and
> `11-blade-angle-discrepancy.md` — and **carries NO CITATION ANYWHERE.** It was found **while
> searching for a source for it.** **It must never be used as one, and the paper must not repeat it.**
> *(Open debt: strike it from all three files.)*

### 3b. Eckardt Rotor O — what was never published

| missing | consequence |
|---|---|
| **throat area** | `ImpellerChokeAungier` **and** `ImpellerEntranceDiffusionAungier` are **STRUCTURALLY ZERO** on this machine. **A term that cannot fire cannot be caught being wrong.** |
| **exit metal blockage** | `blockage = 0.0`. **Not invented.** |
| **the internal flowpath arc** between published stations | Reconstructed. The reconstruction gate is **VACUOUS — spread exactly 0.000 pp — because the meanline solver never reads the arc.** *(G5. A gate that cannot fail is not a gate.)* |

### 3c. NASA CC3 — three untraceable inputs

| missing | consequence |
|---|---|
| **measured blade lengths** | Skin friction, mixing and leakage fall back to the **`# UNVERIFIED` Gambini closure (debt D4)**. |
| **throat area** | Both Aungier throat terms **structurally zero**, as on Eckardt. |
| **a measured PR at all** | The "4.0 / 0.60 / **≥86**" numbers are from a table captioned verbatim **"DESIGN REQUIREMENTS"**. **You cannot measure "≥86 %."** The target actually used is **digitized from Kulkarni Fig. 8 (±1–2 %)**. |

> ### 🛑 THEREFORE: **CC3 CAN ONLY FAIL OR BE INCONCLUSIVE. IT CAN NEVER PASS.**
> Its band is **SCALED**, and `01-uncertainty.md` **rule 2 forbids a SCALED band from ever buying a
> pass.** Its **sign is robust**; its **magnitude is explicitly CONTAMINATED**. Never cite CC3 as a pass.

### 3d. NASA HECC

| missing | consequence |
|---|---|
| **η_poly's uncertainty** | `01-uncertainty.md` §1's cell reads verbatim **"BLANK. NOT STATED."** The ±1.1 pt quoted anywhere is **η_tt's band — a DIFFERENT QUANTITY**, given for scale only. **It must never be presented as η_poly's.** |

### 3e. Found by E-R8 (`36-r8-result.md`) — rig facts that are NOT in any held source

| missing | consequence |
|---|---|
| ⭐ **HECC VANELESS — LARGELY UNBLOCKED. See `36-r8-result.md` §5 → `37-hecc-vaneless-acquisition.md`.** | **ACQUIRED:** the **measured** design point (**11 lbm/s, PR_tt 4.55, η 83.8/82.6 %**) was **ALREADY IN A HELD PAPER** — `hecc_users_guide_harrison.pdf` (NASA/TM-20240003692/REV1) §5.2. **Nobody had read it.** And the **GT2023-103128 FULL PAPER is FREE on NTRS** (20230003292) and is now downloaded — it carries a **STATED uncertainty (PR < 0.55 %, ṁ < 0.78 %)** that the slide deck does not. **The impeller is IDENTICAL to the vaned build; only the diffuser is swapped.** ⚠️ Still missing: the **tabulated speedline** (plots only), and the rating station is a **third radius, r₃/r₂ = 1.072** — between Eckardt's 1.017 and CC3's 1.18, so *"same measurand"* is still not exactly true. |
| **`NASA-HECC-Data-Archive.zip`** — the tabulated vaneless CSVs | ❌ **HTTP 403** (verified twice). Being **migrated to data.nasa.gov, "summer of 2026"** — not live yet. **ROUTES: (1) email the data owner — the TM explicitly invites it: `herbert.harrison@nasa.gov` (Trey Harrison, archive author + GT2023 first author); (2) wait for data.nasa.gov; (3) digitize the free GT2023 plots.** ⚠️ **This is the ONLY route to a tabulated vaneless speedline.** |
| **How CC3's mass flow was set** (throttle? valve? collector?) | **NOT IN ANY HELD SOURCE.** Kulkarni describes only how the *CFD* was throttled. **This blocks E-R9** (the exit-BC lead): we cannot say whether CC3's impeller was isolated from downstream, as Eckardt's demonstrably was. |
| **CC3's facility identity ("NASA GRC CE-18")** | ⚠️ **`cc3_stage.py` scales CC3's uncertainty band from HECC on the warrant *"same rig, CE-18; shared hardware/instrumentation."* "CE-18" appears in ZERO held CC3 sources.** The scaling may still be defensible — **its stated warrant is not sourced.** This matters: **that band is the reason CC3 can never pass.** |

### 3f. Machines we CANNOT run — cancelled, with cause

| machine | why it is impossible |
|---|---|
| **LSCC** | TM-103710's PR/η are labelled **"Estimated"** — 1991 **design-code predictions, not measurements**. Its ±0.042 % band attaches to a *nominal* PR that is never printed as measured. **No measured value exists to score against.** *(Would need TM-105339 or Wood/Adam/Buggele 1983.)* |
| **LUT** | ETC2023-109's headline is **total-to-STATIC, past a volute** — **and this codebase has no volute model.** The true total-to-total measurement **is physically taken and NEVER PRINTED.** Six geometry inputs would also have to be invented. |
| **Eckardt Rotor A** | **No measured PR, η or map in any held source** (see §1 — the data is in the paywalled 1979/80 ASME paper). |
| **SRV2** | No stated uncertainty; **no inlet P₀/T₀ in any held source**; transonic inducer with **no validated shock/choke path in this codebase**. *"Would confound, not discriminate."* |

---

## 4. Capability we do not have (not a sourcing problem — a code problem)

| gap | blocks |
|---|---|
| **No volute model** | LUT, and any total-to-static stage measurand. |
| **No throat continuity constraint anywhere in the solver** | Both throat areas (inducer 0.020525 m², vaned diffuser 0.005983 m²) sit **populated and unused** beside a continuity solve that reads **neither**. **Structurally real (E-R6) — but wiring it in moves the choke only 5.80 → 5.78 kg/s, so it is NOT the mechanism.** |
| **No validated transonic shock/choke path** | SRV2, and the measured speedline's **vertical collapse into choke**, which the model does not reproduce. |

---

## 5. What we are FORBIDDEN to do (self-imposed, and the whole point)

1. **NEVER fit a coefficient to close a gap.** The frozen set is a **CONTROL**. *(`data/coefficients.md`, blob `e31ef67e…` — **re-pinned 2026-07-12 by E-R11's PI-approved adoption of three PRIMARY-SOURCED corrections, each adding ZERO free parameters, two of which make the model WORSE. Nothing was fitted. The **pre-adoption CONTROL** is reproducible at commit `af7088c` (blob `47a5a94f…`). `OhLossSet(apply_head_loss_correction=False)` reproduces **C1+C2 only** — it does NOT restore the pre-adoption mixing station or the broken leakage term.**)*
2. **NEVER cite an equation number to a paper that has not been opened.** *(R8 — it happened.)*
3. **NEVER cite a bare "Aungier"/"Oh"/"Coppage"/"Jansen"/"Wiesner".** Cite **"X via Y"**. All five are §1/§2.
4. **NEVER let a SCALED uncertainty band buy a PASS.** *(rule 2 → CC3 can never pass.)*
5. **NEVER invent a number for a §3 gap.** **REPORT IT.** *(PI ruling, E-R6.)*
6. **NEVER edit a locked pre-registration.** Supersede it; never revise it.
7. **A correlation outside its fitted range is an ERROR, not an extrapolation.** *(HECC's vaned diffuser runs at Df = 1.14, outside every fitted range. This is a STATED CONFOUND, not a hidden one.)*

---

## 6. If you can only buy ONE thing

> ## **Aungier (1995), doi:10.1115/1.2835669 — ~$25 from ASME.**
> It discharges `28-prereg`'s Q1–Q5 (**open since Phase B**), settles the mixing-loss algebraic-form
> split, and promotes **every Aungier citation in the codebase from SECONDARY to PRIMARY** in one
> purchase. **Nothing else on this page has that leverage per dollar.**
>
> *(It is **moot for PR** — E-R5 showed both readings collapse to zero — but **the paper must state
> which one Aungier actually wrote**, and right now we cannot.)*
