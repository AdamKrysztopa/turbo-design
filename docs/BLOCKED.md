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

## 0. ✅ RETIRED — **ACQUIRED, OPENED, AND SCORED (Phase E)**

> ## 🛑 THIS SECTION EXISTS BECAUSE THIS FILE WAS **LYING**.
> It listed as *"PAYWALLED"* and *"NOT HELD"* **eleven papers that were sitting in
> `research/papers/`.** A blocker register that is stale is **worse than none**: it tells the next
> person not to look. **Check `research/papers/` BEFORE trusting any row below.**

| source | status | what it UNBLOCKED |
|---|---|---|
| ⭐ **Aungier (1995)**, *ASME J. Turbomach.* **117**(3):360–366 | ✅ **HELD & SCORED** | **E-R10** (`40-aungier-primary-result.md`). Discharged `28-prereg` **Q1/Q2/Q4**. **Eq. (26) prints a BARE `W_u` — no station subscript.** Kovář's `W_u1ξ` is **an ADDITION, not a transcription.** Settled `29-prereg` §1b: the form is **RELATIVE**, not meridional — **the 3–2 secondary head-count was BACKWARDS.** Gave us **`f_c`** (Eqs. 31–33) and the **leakage factor `×U₂`** (Eq. 10). **Its φ = 0.009–0.15 / PR ≤ 3.5 is the ONLY published numeric range in the entire frozen set.** |
| ⭐ **Oh, Yoon & Chung (1997)**, *Proc. IMechE Part A* **211**(4):331–338 | ✅ **HELD & MINED** | **E2** (`43-oh-primary-result.md`). Validation base = **4 impellers (3 Eckardt + KIMM), PR ≤ ~2.5, vaneless, NO Mach number printed anywhere.** His set has **NO choke and NO entrance-diffusion loss** ⇒ **ours is a HYBRID no paper ever validated.** He states **NO BOUND ON α₂** ⇒ our 70° guard is **OURS**, confirmed. **Rule 6 is now PRIMARY-SOURCED** (his Eq. 1 = internal only). ⭐ **And his Table 6 carried the leakage `×U₂` all along.** |
| **Coppage et al. (1956)**, WADC TR 55-257 | ✅ **HELD** — ⚠️ **BUT THE FILE ON DISK IS TRUNCATED** | The **diffusion-and-blade-loading** loss — ⭐ **now the LARGEST internal loss on ALL THREE machines (58.2 / 61.4 / 66.8 %)**. **VERIFIED from the page image, p.11:** *"experimental results were **too meager to be of much assistance**. The expressions for these losses **can only be regarded as hypotheses**."* Coefficient **Eq. (2.34), p.16: `Δq_DBL = 0.050·Δ²`, *"based on AiResearch experience"*** — **no data, no figure, no range, no uncertainty.** 🛑 **DATA-INTEGRITY DEFECT: the PDF declares `/L 30328628` but is 28,127,948 bytes — ~2.2 MB MISSING. Its page tree is destroyed; `pdftotext`/`pdftoppm`/PyMuPDF all report ZERO pages.** 276 of 283 page-scans were recovered by inflating image XObjects out of the raw byte stream. **pp. 11–17 (the loss models) are fully covered**, but **7 pages are unrecoverable and a validation figure for Eq. (2.34) cannot be ruled out in them.** ⇒ **RE-DOWNLOAD IT (free, DTIC).** |
| **Wiesner (1967)** | ✅ **HELD** | The default slip factor. Confirmed: **a fit to Busemann's 1928 INVISCID, 2-D, NO-SPLITTER theory** ⇒ **`Z` is UNDEFINED on a splittered impeller** (out-of-range register **C3**). |
| **Daily & Nece (1960)** | ✅ **HELD** | Disc friction. **Enclosed rotating disks** — applied here to an open impeller back-face. |
| **Lieblein**, NACA **RM E53D01** *and* **RM E57A28** | ✅ **BOTH HELD** | The `D_eq = 2` threshold. **His own word is "TAKEN".** ⇒ **`D_eq = 2` DOWNGRADED from "VERIFIED" to a CALCULATION CHOICE** (`data/coefficients.md`). *(This also un-retracts the `ln(1−D_f)` question — RM E53D01 is no longer unheld.)* |
| **Carter (1950)**, ARC CP-29 | ✅ **HELD** | The `m = 0.26` deviation rule. Confirmed **a low-speed AXIAL cascade** — setting the exit angle of **both radial stationary rows**. |
| **Kosuge, Ito & Nakanishi (1982)** | ✅ **HELD** | The `1.75` stall constant. **Aungier Eq. (18) cites the same paper for the same parameter.** |
| **Pampreen (1981)** | ✅ **HELD** | Blockage. |
| **Rodgers (1964)** | ✅ **HELD** | ⚠️ **VERIFY IT IS THE SAME PAPER** Galvas TN D-7487 cites as his Ref. 9 before using it. |
| **Meroni et al. (2018)** | ✅ **HELD** | **R8's fabricated equation numbers can now be checked against the primary.** *(Until they are, the `# UNVERIFIED` marks STAY.)* |
| **Harrison (2020)**, Purdue PhD | ✅ **HELD** | Blockage models; his Table 2.10 mixing loss. |
| **Galvas**, TN D-6729 / D-7487 | ✅ **HELD** | ⭐ **The GALVAS/SHOCK argument is REJECTED on the record** (F8, commit `917460a`) — his caveat is conditioned on relative Mach *"appreciably in excess of unity"*; **ours are 0.65 / 0.84 / 0.83, ALL SUBSONIC.** |

---

## 1. 💳 PAYWALLED — buyable. **Now a SHORT list.**

| source | cost / route | what it BLOCKS |
|---|---|---|
| **Eckardt (1979/1980)**, ASME — Rotor **A** data | paywalled | **The backsweep axis of the validation matrix.** Rotor A (β₂b = 30°) has **no measured PR, η, or map in any held source.** **Eckardt A stays CANCELLED.** |
| **Gambini & Vellini**, Springer (2021), Ch. 6 | paywalled | The `_camberline_length` closure's lineage (**debt D4**). Its equation number is **`# UNVERIFIED`** and **must stay so until the chapter is opened.** Feeds skin friction, mixing **and** leakage. |

---

## 2. 📕 NOT HELD — no copy.

| source | status | what it BLOCKS / what it taints |
|---|---|---|
| ⭐ **Aungier (2000)**, book, ISBN 0-7918-0093-8 | **mirrors 403; not on archive.org.** ILL only | **ONE open question, and it is real:** **Güllü (2015) cites THE BOOK and prints the MERIDIONAL mixing form — which the 1995 PAPER CONTRADICTS.** Either Güllü mis-transcribed, **or Aungier CHANGED the mixing loss between 1995 and 2000.** ⚠️ **WE HOLD 1995. WE DO NOT KNOW WHICH, AND WE DO NOT GUESS.** |
| **Jansen (1967)** | **NOT HELD** | Skin-friction **and** clearance losses — **two of the three surviving internal terms.** 🛑 **AND THE CITATION WAS WRONG: it is NOT in NASA SP-304.** It is **IMechE, *Internal Aerodynamics*, 1970, pp. 133–146 (LCCN 72180515, no DOI).** SP-304's only Jansen paper is a **blade-design** method. |
| **Osborne, NASA CR-134782** | the throat-blockage chart lives in *its* "Reference 1", **not reproduced** | The only published **throat blockage** correlation anyone points at — and it is for the **vaned diffuser**, not the inducer. |
| 🛑 **"Aungier and Cassin (2003)"** | ✅ **RESOLVED — THE ERROR IS HARRISON'S, AND WE PROPAGATED IT** | **Harrison (2020) prints it 10 times, including in his bibliography, VERBATIM:** *"Aungier, R. H., & Cassin, I. (2003). Centrifugal Compressors: A Strategy for Aerodynamic Design and Analysis. New York: ASME Press."* **TWO independent errors in one entry:** a co-author **"Cassin, I." who does not exist on this work**, and the year **2003** where the monograph is **2000** *(Crossref-verified, commit `1243468`)*. **The real work is Aungier (2000), sole author.** ⇒ **CITE IT AS AUNGIER (2000). Attribute the "Cassin" string to a DEFECT IN HARRISON'S BIBLIOGRAPHY — never as a source.** *(Harrison also cites Aungier **1995** for blockage elsewhere — he is internally inconsistent about which Aungier work it is.)* |
| 🛑 **AND WE WERE OVERSTATING HARRISON** | **our paraphrase was STRONGER than his text** | We wrote: *"Per Harrison (2020), **'the only'** blockage models in the open literature."* **HE DOES NOT SAY THAT.** VERBATIM: *"Pampreen's (1981) and Aungier and Cassin's (2003) blockage models are **the only approaches known to the author**, and both have received minimal attention and validation since publication."* **TWO silent promotions:** (1) *"known to the author"* is an **epistemic hedge**, not a claim about the literature; (2) his scope is **"blockage correlations to calculate the effect of blockage on velocity triangles"** — NOT blockage models in general, and he explicitly acknowledges *other* loss models that *"incorporate a blockage factor."* ⇒ **QUOTE THE HEDGE. DO NOT PROMOTE IT.** |

---

## 3. 🕳️ DOES NOT EXIST — nobody measured it. **MONEY CANNOT FIX THESE. DO NOT FIT THEM.**

### 3a. The one that cost us an experiment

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
| ⭐ **HECC VANELESS — LARGELY UNBLOCKED. See `36-r8-result.md` §5 → `37-hecc-vaneless-acquisition.md`.** | **ACQUIRED:** the **measured** design point (**11 lbm/s, PR_tt 4.55, η 83.8/82.6 %**) was **ALREADY IN A HELD PAPER** — `harrison_2024_NASA-TM-20240003692-REV1_hecc-data-archive-guide.pdf` (NASA/TM-20240003692/REV1) §5.2. **Nobody had read it.** And the **GT2023-103128 FULL PAPER is FREE on NTRS** (20230003292) and is now downloaded — it carries a **STATED uncertainty (PR < 0.55 %, ṁ < 0.78 %)** that the slide deck does not. **The impeller is IDENTICAL to the vaned build; only the diffuser is swapped.** ⚠️ Still missing: the **tabulated speedline** (plots only), and the rating station is a **third radius, r₃/r₂ = 1.072** — between Eckardt's 1.017 and CC3's 1.18, so *"same measurand"* is still not exactly true. |
| **`NASA-HECC-Data-Archive.zip`** — the tabulated vaneless CSVs | ❌ **HTTP 403** (verified twice). Being **migrated to data.nasa.gov, "summer of 2026"** — not live yet. **ROUTES: (1) email the data owner — the TM explicitly invites it: `herbert.harrison@nasa.gov` (Trey Harrison, archive author + GT2023 first author); (2) wait for data.nasa.gov; (3) digitize the free GT2023 plots.** ⚠️ **This is the ONLY route to a tabulated vaneless speedline.** |
| **How CC3's mass flow was set** (throttle? valve? collector?) | **NOT IN ANY HELD SOURCE.** Kulkarni describes only how the *CFD* was throttled. **This blocks E-R9** (the exit-BC lead): we cannot say whether CC3's impeller was isolated from downstream, as Eckardt's demonstrably was. |
| **CC3's facility identity ("NASA GRC CE-18")** | ⚠️ **`cc3_stage.py` scales CC3's uncertainty band from HECC on the warrant *"same rig, CE-18; shared hardware/instrumentation."* "CE-18" appears in ZERO held CC3 sources.** The scaling may still be defensible — **its stated warrant is not sourced.** This matters: **that band is the reason CC3 can never pass.** |

### 3f. Machines we CANNOT run — cancelled, with cause

| machine | why it is impossible |
|---|---|
| **LSCC** | TM-103710 Table 1 is a **design table**. Its two **efficiency** rows are printed as **"Estimated efficiency"** (0.90 stage, 0.934 rotor); its **pressure-ratio** rows (1.166 stage, 1.173 rotor) are printed as plain "Total pressure ratio" — **the word "Estimated" is on the efficiencies ONLY.** *(An earlier version of this row said "PR/η are labelled Estimated". That was wrong. Corrected 2026-07-13; the conclusion is unchanged.)* Nothing in the table is labelled as measured and no measured integral value appears anywhere in the report. Its ±0.042 % band attaches to a *nominal* PR of 1.13 — not even Table 1's 1.166, and never printed as measured. **No measured value exists to score against.** *(Would need TM-105339 or Wood/Adam/Buggele 1983.)* |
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

1. **NEVER fit a coefficient to close a gap.** The frozen set is a **CONTROL**. *(`data/coefficients.md`, blob `71c3521a…` — **re-pinned 2026-07-12 by E-R11's PI-approved adoption of three PRIMARY-SOURCED corrections, each adding ZERO free parameters, two of which make the model WORSE. Nothing was fitted. The **pre-adoption CONTROL** is reproducible at commit `af7088c` (blob `47a5a94f…`). `OhLossSet(apply_head_loss_correction=False)` reproduces **C1+C2 only** — it does NOT restore the pre-adoption mixing station or the broken leakage term.**)*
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
