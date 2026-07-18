# DO-NOT-FIT — the numbers that do not exist, and what we are forbidden to do about it

**Hand-written. Never stale.** (Unlike `docs/SOURCES.md`, which is generated from the filesystem,
this file cannot be derived from anything — it is asserted, on purpose, and it never goes out of
date because nothing here is a fact about a directory.)

This file was extracted from `docs/BLOCKED.md`, which used to carry both the acquisition-status
tracker (which papers are held / paywalled / not held) and the normative register below in one
document. The two are different kinds of thing — one is derived state that a script can check,
the other is a set of rules nobody may ever be talked out of — and mixing them let the acquisition
tracker's staleness (see `docs/SOURCES.md`) cast doubt on the rules that were never stale at all.
`docs/BLOCKED.md` keeps the acquisition tracker; this file keeps the rules.

---

## 🛑 THE RULE

> **A number that does not exist is REPORTED AS A GAP. IT IS NEVER INVENTED, NEVER FITTED, AND NEVER
> BACKED OUT OF THE MEASUREMENT IT IS SUPPOSED TO PREDICT.** That is tuning wearing an experiment's
> clothes, and this project's entire contribution is that it did not do it.

*(`docs/BLOCKED.md`'s three-way blocker taxonomy — 💳 PAYWALLED, 📕 NOT HELD, 🕳️ DOES NOT EXIST —
lives there, alongside the papers it tracks. This file is exclusively the 🕳️ category: **nobody
ever measured or published it. NO. NEVER FIT IT.**)*

---

## 1. 🕳️ DOES NOT EXIST — nobody measured it. **MONEY CANNOT FIX THESE. DO NOT FIT THEM.**

### 1a. The one that cost us an experiment

| missing quantity | the search that established it | consequence |
|---|---|---|
| ⭐ **HECC inducer THROAT BLOCKAGE** (or discharge coefficient, or effective throat area) | **Systematically searched, E-R6 (`31-prereg-choke.md` §1).** The NASA CR says **"inducer" ZERO times**; "throat" appears **only** in diffuser contexts; no "discharge coefficient", no "effective area". Its **only** numeric blockage (**0.95**) is an **impeller-EXIT data-reduction constant, given with no source**. Braunscheidel: no number. **Harrison (2020)** — an expert on these very machines — states the correlations *are not available in the open literature* and simply **assumes a constant**. | **E-R6 P5.** A `Cd = 0.9066` (9.3 % blockage) would close the choke gap **exactly**. **IT IS NOT ADOPTED. Cd = 1 throughout.** Fitting it would have **hidden an 11.9 % pressure error behind a plausible number.** The gap is **REPORTED** (`32-r6-result.md`). |

> ### 🛑 AND ONE OF OUR OWN NUMBERS TURNED OUT TO BE FOLKLORE — **NOW STRUCK (E5).**
> **"Real inducers run 2–8 % blockage"** carried **NO CITATION ANYWHERE.** It was found **while
> searching for a source for it.**
>
> ✅ **STRUCK from `02-experiment-register.md`, `STATUS.md` and `11-blade-angle-discrepancy.md`.**
> **NOTHING SOURCED REPLACES IT.** The incidence anomaly now stands on the bare fact that **24.1 %**
> inlet blockage would be required — **with no comparator at all.**
>
> *That is a WEAKER statement than the one it replaces. It is also the only honest one. **The paper
> must not repeat the 2–8 %, and must not reach for a substitute.***

### 1b. Eckardt Rotor O — what was never published

| missing | consequence |
|---|---|
| **throat area** | `ImpellerChokeAungier` **and** `ImpellerEntranceDiffusionAungier` are **STRUCTURALLY ZERO** on this machine. **A term that cannot fire cannot be caught being wrong.** |
| **exit metal blockage** | `blockage = 0.0`. **Not invented.** |
| **the internal flowpath arc** between published stations | Reconstructed. The reconstruction gate is **VACUOUS — spread exactly 0.000 pp — because the meanline solver never reads the arc.** *(G5. A gate that cannot fail is not a gate.)* |

### 1c. NASA CC3 — three untraceable inputs

| missing | consequence |
|---|---|
| **measured blade lengths** | Skin friction, mixing and leakage fall back to the **`# UNVERIFIED` Gambini closure (debt D4)**. |
| **throat area** | Both Aungier throat terms **structurally zero**, as on Eckardt. |
| **a measured PR at all** | The "4.0 / 0.60 / **≥86**" numbers are from a table captioned verbatim **"DESIGN REQUIREMENTS"**. **You cannot measure "≥86 %."** The target actually used is **digitized from Kulkarni Fig. 8 (±1–2 %)**. |

> ### 🛑 THEREFORE: **CC3 CAN ONLY FAIL OR BE INCONCLUSIVE. IT CAN NEVER PASS.**
> Its band is **SCALED**, and `01-uncertainty.md` **rule 2 forbids a SCALED band from ever buying a
> pass.** Its **sign is robust**; its **magnitude is explicitly CONTAMINATED**. Never cite CC3 as a pass.

### 1d. NASA HECC

| missing | consequence |
|---|---|
| **η_poly's uncertainty** | `01-uncertainty.md` §1's cell reads verbatim **"BLANK. NOT STATED."** The ±1.1 pt quoted anywhere is **η_tt's band — a DIFFERENT QUANTITY**, given for scale only. **It must never be presented as η_poly's.** |

### 1e. Found by E-R8 (`36-r8-result.md`) — rig facts that are NOT in any held source

| missing | consequence |
|---|---|
| ⭐ **HECC VANELESS — LARGELY UNBLOCKED. See `36-r8-result.md` §5 → `37-hecc-vaneless-acquisition.md`.** | **ACQUIRED:** the **measured** design point (**11 lbm/s, PR_tt 4.55, η 83.8/82.6 %**) was **ALREADY IN A HELD PAPER** — `harrison_2024_NASA-TM-20240003692-REV1_hecc-data-archive-guide.pdf` (NASA/TM-20240003692/REV1) §5.2. **Nobody had read it.** And the **GT2023-103128 FULL PAPER is FREE on NTRS** (20230003292) and is now downloaded — it carries a **STATED uncertainty (PR < 0.55 %, ṁ < 0.78 %)** that the slide deck does not. **The impeller is IDENTICAL to the vaned build; only the diffuser is swapped.** ⚠️ Still missing: the **tabulated speedline** (plots only), and the rating station is a **third radius, r₃/r₂ = 1.072** — between Eckardt's 1.017 and CC3's 1.18, so *"same measurand"* is still not exactly true. |
| **`NASA-HECC-Data-Archive.zip`** — the tabulated vaneless CSVs | ❌ **HTTP 403** (verified twice). Being **migrated to data.nasa.gov, "summer of 2026"** — not live yet. **ROUTES: (1) email the data owner — the TM explicitly invites it: `herbert.harrison@nasa.gov` (Trey Harrison, archive author + GT2023 first author); (2) wait for data.nasa.gov; (3) digitize the free GT2023 plots.** ⚠️ **This is the ONLY route to a tabulated vaneless speedline.** |
| **How CC3's mass flow was set** (throttle? valve? collector?) | **NOT IN ANY HELD SOURCE.** Kulkarni describes only how the *CFD* was throttled. **This blocks E-R9** (the exit-BC lead): we cannot say whether CC3's impeller was isolated from downstream, as Eckardt's demonstrably was. |
| **CC3's facility identity ("NASA GRC CE-18")** | ⚠️ **`cc3_stage.py` scales CC3's uncertainty band from HECC on the warrant *"same rig, CE-18; shared hardware/instrumentation."* "CE-18" appears in ZERO held CC3 sources.** The scaling may still be defensible — **its stated warrant is not sourced.** This matters: **that band is the reason CC3 can never pass.** |

### 1f. Machines we CANNOT run — cancelled, with cause

| machine | why it is impossible |
|---|---|
| **LSCC** | TM-103710 Table 1 is a **design table**. Its two **efficiency** rows are printed as **"Estimated efficiency"** (0.90 stage, 0.934 rotor); its **pressure-ratio** rows (1.166 stage, 1.173 rotor) are printed as plain "Total pressure ratio" — **the word "Estimated" is on the efficiencies ONLY.** *(An earlier version of this row said "PR/η are labelled Estimated". That was wrong. Corrected 2026-07-13; the conclusion is unchanged.)* Nothing in the table is labelled as measured and no measured integral value appears anywhere in the report. Its ±0.042 % band attaches to a *nominal* PR of 1.13 — not even Table 1's 1.166, and never printed as measured. **No measured value exists to score against.** *(Would need TM-105339 or Wood/Adam/Buggele 1983.)* |
| **LUT** | ETC2023-109's headline is **total-to-STATIC, past a volute** — **and this codebase has no volute model.** The true total-to-total measurement **is physically taken and NEVER PRINTED.** Six geometry inputs would also have to be invented. |
| **Eckardt Rotor A** | **No measured PR, η or map in any held source** (see `docs/BLOCKED.md` §1 — the data is in the paywalled 1979/80 ASME paper). |
| **SRV2** | No stated uncertainty; **no inlet P₀/T₀ in any held source**; transonic inducer with **no validated shock/choke path in this codebase**. *"Would confound, not discriminate."* |

---

## 2. What we are FORBIDDEN to do (self-imposed, and the whole point)

1. **NEVER fit a coefficient to close a gap.** The frozen set is a **CONTROL**. *(`data/coefficients.md`, blob `71c3521a…` — **re-pinned 2026-07-12 by E-R11's PI-approved adoption of three PRIMARY-SOURCED corrections, each adding ZERO free parameters, two of which make the model WORSE. Nothing was fitted. The **pre-adoption CONTROL** is reproducible at commit `af7088c` (blob `47a5a94f…`). `OhLossSet(apply_head_loss_correction=False)` reproduces **C1+C2 only** — it does NOT restore the pre-adoption mixing station or the broken leakage term.**)*
2. **NEVER cite an equation number to a paper that has not been opened.** *(R8 — it happened.)*
3. **NEVER cite a bare "Aungier"/"Oh"/"Coppage"/"Jansen"/"Wiesner".** Cite **"X via Y"**. All five are in `docs/BLOCKED.md` §1/§2.
4. **NEVER let a SCALED uncertainty band buy a PASS.** *(rule 2 → CC3 can never pass.)*
5. **NEVER invent a number for a §1 gap.** **REPORT IT.** *(PI ruling, E-R6.)*
6. **NEVER edit a locked pre-registration.** Supersede it; never revise it.
7. **A correlation outside its fitted range is an ERROR, not an extrapolation.** *(HECC's vaned diffuser runs at Df = 1.14, outside every fitted range. This is a STATED CONFOUND, not a hidden one.)*
8. **NEVER invent the 90° bend's curvature/secondary-flow loss to close the E-R13c delta.** *(P4.)* The bend (`RadialToAxialBend`) is **friction-only** — Agromayor 2019 Eq. 21, C_f shared with the vaneless space; the dedicated curvature law is in the **un-held Aungier 1993** and is **omitted**, so the bend is a *lower bound* on the loss. E-R13c over-predicts the vaned-vaneless delta (~1.4×); a **shorter bend arc or an added curvature term would close it** — that is the forbidden move. The bend arc is derived from the flowpath and C_f is frozen; the delta is reported with its **bend-length sensitivity as a limit, not tuned away** (`docs/new-nasa-data/findings/13-p4-er13c-result.md`).

---

## 3. Two more rules, folded in from elsewhere (moved here so this file is the single register)

### 3a. `Z_eff` is a convention, NEVER a blade count

From `data/coefficients.md:491`:

> | `Impeller.Z_eff = 25.4048` (`state.Z`) | Aungier's fractional, **wetted-length** splitter-weighted count (`Z_eff = Z_FB + Z_SB·(L_SB/L_FB)`, §6 below) | `ImpellerSkinFrictionJansen`'s hydraulic diameter `d_h` (genuinely a wetted-perimeter quantity); the slip model's `Z` (§5, knob #6, retained — touching it moves Wiesner's σ 0.906559→0.916825, a SEPARATE deferred question, `8c76c63`) | Wetted-area / hydraulic-diameter quantities only. **Never** a blade count. |

From `docs/centrifugal/24-the-map.md:173`:

> (HECC, CC3), where `Z_eff` IS a convention** (25.4048 vs 30 — a live dispute in R6/R9 and slice
> S2), **a stalled point would carry a ~2 pp `Z`-convention uncertainty that `01-uncertainty.md` has
> no line for.**

From `docs/centrifugal/24-the-map.md:217`:

> ⚠️ **On a SPLITTERED machine it would be a real hole**, because there `Z_eff` **is** a convention
> (Wiesner is a fit to Busemann's 1928 inviscid, 2-D, **no-splitter** theory — `Z` is simply undefined).

### 3b. The FROZEN coefficient set doctrine

From `turbodesign/centrifugal/coefficients.py:1-6`:

> """THE FROZEN COEFFICIENT SET — the single place every empirical constant lives.
>
> **One coefficient set. All machines. No per-machine retuning.** (``docs/PHYSICS-RULES.md``,
> validation doctrine.) A meanline code with ~10 loss correlations plus a slip model has enough
> free parameters to hit *any single design point* by tuning. The freeze — not the fit — is what
> makes a multi-machine result mean anything.

From `turbodesign/centrifugal/coefficients.py:37-39`:

> **After the freeze commit, changing any value below is a CI failure by construction, and it
> invalidates the pre-registration in ``docs/centrifugal/21-prereg.md``.** Failures are REPORTED,
> never tuned away. A coefficient changed to rescue a case has *hidden* something, not fixed it.
