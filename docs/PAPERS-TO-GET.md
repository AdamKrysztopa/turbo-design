# PAPERS TO GET — acquisition list

**Drop new files into `research/extra_papers/`.** Companion to `docs/BLOCKED.md` (what each unblocks).
All DOIs below were **seen in an actual Crossref record** — none is reconstructed from memory.
*(This project has had three fabricated citations. That is why.)*

---

## ✅ ACQUIRED — now in `research/papers/`

| paper | file | what it settled |
|---|---|---|
| 🛑 **Aungier (1995)** `10.1115/1.2835669` | `aungier_1995_ASME-JTurbo-117_centrifugal-performance.pdf` | **UNOPENED, DELIBERATELY.** `28-prereg-aungier.md` + `29-prereg-aungier-secondary.md` lock Q1–Q5 **against acquiring the primary**. **Opening it before re-reading both VOIDS BOTH EXPERIMENTS.** The filename is the guard. |
| ⭐ **Oh, Yoon & Chung (1997)** `10.1243/0957650971537231` | `oh_1997_ImechE-A211_loss-model-set.pdf` | ⭐⭐ **THE BIGGEST ACQUISITION OF THE PROJECT.** See §"What Oh 1997 just told us" below. |
| ⭐ **Wiesner (1967)** `10.1115/1.3616734` | `wiesner_1967_ASME-JEngPower-89_slip-factor-review.pdf` | The **default slip model**. Now checkable: the `8.16` + cubic limiting-radius constants (both `# UNVERIFIED`), and whether his >60 impellers include splitters. |
| **Daily & Nece (1960)** `10.1115/1.3662532` | `daily_1960_ASME-JBasicEng-82_enclosed-rotating-disks.pdf` | Disc friction. Fitted to a **plain smooth disk, not a compressor**; tested **Re ≤ 10⁷** — HECC runs at **3×10⁷**. Also settles the disputed transition Re (Kovář 3e4 vs radcomp 3e5). |
| **Eckardt (1976)** `10.1115/1.3448334` | `eckardt_1976_ASME-JFE-98_impeller-flow-l2f.pdf` | Rotor O detail. *(TM-75232 already held in full text — this is corroboration.)* |
| **Lieblein, Schwenk & Broderick (1953)**, NACA RM E53D01 | `lieblein_1953_NACA-RM-E53D01_diffusion-factor.pdf` | Defines **Df** and the **0.6** loss-rise point. Our vaned diffuser runs at **Df ≈ 1.14 — ~2× it.** |
| **Lieblein (1957)**, NACA RM E57A28 *(free, NTRS)* | `lieblein_1957_NACA-RM-E57A28_cascade-loss-stall.pdf` | ⭐ **THE REAL `D_eq` SOURCE — nobody in this project had ever read it.** See §"What Lieblein actually said". |
| **Coppage et al. (1956)**, WADC TR 55-257 *(free, DTIC)* | `coppage_1956_WADC-TR-55-257.pdf` | ⭐ **The "hypotheses" quote — see §"What Coppage actually said" below.** Image-only; OCR'd and page-verified. |
| **Carter (1950)**, ARC CP 29 *(free, Cranfield)* | `carter_1950_ARC-CP-29_cascade-low-speed-performance.pdf` | Sets the diffuser/EGV **exit flow angle** (`m = 0.26`). Scan — **needs OCR.** |
| **NASA SP-36 (1965)** *(free, NTRS)* | *(superseded by RM E57A28 — not retained)* | — |

### ⚠️ Not one of ours
`research/extra_papers/misaki_2004_turbomachinery-32-711_3d-blade-stacking.pdf` — **Misaki, N. & Kurokawa, J.**, *"Trend of 3D Blade Stacking
Technology: Effect of Sweep and Dihedral (Part 2)"*, ターボ機械 **32**(12) — **in Japanese**, a review of
3-D blade sweep/lean. **Unrelated to loss correlations. Mis-grab. No action.**

---

## ⭐ WHAT OH 1997 JUST TOLD US — and it may be the paper's headline

**`OhLossSet` is the model's frozen loss set. Its source paper states its own validation base, verbatim:**

> *"Experimental data to be compared are **three Eckardt impellers** (O, A and B) **and the KIMM
> impeller**"* (the authors' own).

> # THE LOSS SET WAS FITTED TO FOUR IMPELLERS — AND THREE OF THEM ARE ECKARDT'S.

**Eckardt's impellers are subsonic (M_w1s ≈ 0.65), PR ≈ 2.2, and have NO SPLITTERS.**
**We apply this set to HECC (15+15 splittered, PR 4.68) and CC3 (15+15 splittered, PR ≈ 4).**

**This is not a coefficient problem. The correlations were never shown a machine of this class.**
*(To be verified from the primary next: the KIMM impeller's own specs — splitters? PR? Mach? — and
whether Oh states any α₂ bound for the `sinh(3.5·α₂³)` recirculation term. Our 70° guard is currently
**our own invention**; the ledger says so.)*

**Oh also independently corroborates Aungier's ceiling** (a second, now-held source for it):
*"about one hundred different stages with a wide range of flow coefficients and **pressure ratios up to
about 3.5**."*

| machine | PR | inside Aungier's stated range? | sign of our error |
|---|---|---|---|
| **Eckardt O** | 2.22 | ✅ **yes** | **−4.51 %** |
| **CC3** | ~4.0 | ❌ **no** | **+19.24 %** |
| **HECC** | **4.68** | ❌ **no** (above even the caveated 4.2) | **+5.30 %** |

---

## ⭐ WHAT COPPAGE ACTUALLY SAID — quotes VERBATIM, pages VERIFIED

**These sentences are destined for the abstract. They are page-checked against the OCR's own footers.**
⚠️ **An earlier draft of this file said p.15 for the second quote. IT IS p.16.** *(Caught before
publication — the fourth near-miss of this class in this project.)*

**§2.4, p. 11 — on the blade-loading, diffusion and recirculation losses:**
> *"In the cases of the diffusion and blade loading loss, and the recirculation loss, experimental
> results were **too meager to be of much assistance**. **The expressions for these losses can only be
> regarded as HYPOTHESES.**"*

**§2.4, p. 16, Eq. (2.34) — the coefficient itself:**
> *"The expression for Δq_DBL which is proposed, **based on AiResearch experience**, is
> Δq_DBL = **0.050** Δ²"*

> # THE LARGEST INTERNAL LOSS TERM IN THE HECC MODEL (3397.7 J/kg) IS A NUMBER ITS OWN AUTHOR
> # CALLED A HYPOTHESIS, JUSTIFIED BY "EXPERIENCE".
> **It cannot be "outside its fitted range." IT HAS NO FITTED RANGE.**

### And the two terms Coppage called "well-established" are BORROWED, not fitted either

- **Disc friction (p. 16):** a **Baljé** correlation, re-anchored to a **Moody friction factor** at
  Re = 10⁶ and relative roughness 0.0002.
- **Skin friction (p. 13):** a **pipe-friction analogy**, with *"K = an **empirical constant**"* whose
  value the text never gives.

**NOTHING in Coppage is fitted to Coppage's own machine, and NOTHING in it carries a validity range.**

### ⭐ AND THE RECIRCULATION SHAPE WAS *REASONED*, NOT FITTED — this is the sharpest finding

**Coppage, §2.4.5, p. 16**, deriving the `tan α₂` dependence:
> *"since this work will exist even for **zero through-flow**, then the loss per pound of flowing fluid
> is **infinite**, and it appears that **a reasonable expression** for the functional dependence on λ₂
> is tan λ₂."*

**An asymptotic hand-argument. Not a fit.**

> ## OH (1997) THEN REPLACED `tan α₂` WITH `sinh(3.5·α₂³)` —
> ## SWAPPING ONE UNFITTED α₂ SHAPE FOR A FAR MORE AGGRESSIVE UNFITTED α₂ SHAPE.
>
> **And we evaluate it at α₂ = 76.4° (HECC) / 78.2° (CC3)** — deep in the exponential, where **±1°
> moves the term ~32 %**, on an α₂ that is a **computed output, not a measurement**.
> **`ImpellerRecirculationOh` is 90.3 % of ALL parasitic work on HECC (debt D7).**
>
> *(⚠️ **BUT SEE RULE 6:** recirculation is **PARASITIC** — it **adds work, not pressure**. D2/G7
> measured it: deleting the entire term moves PR **−0.20 %** against a **+5.30 %** error. **It corrupts
> ψ and η, and it CANNOT be the pressure mechanism.** Do not re-propose it as one.)*

---

## ⭐ WHAT LIEBLEIN ACTUALLY SAID — the `D_eq = 2` threshold, settled for free

`data/coefficients.md` calls `D_eq = 2.0` *"the Lieblein stall threshold (VERIFIED)"*.
**The attribution is correct. The characterisation is NOT.** RM E57A28, in his own words:

> *"In the present calculations, **blade stall was TAKEN to occur at a diffusion ratio of 2.0**, since
> it represented the region of possible large rise in loss. **In many cases … however, considerably
> larger values of diffusion ratio** [occur]."*

**It is a CALCULATION CHOICE, not a measured stall limit — and its author says larger values occur
without stall.** His data is also *"restricted to Reynolds numbers between 2.0×10⁵ and 4.45×10⁵"*, and
it is a **low-speed 2-D AXIAL cascade**, applied here to a **radial impeller's mixing loss**.

⚠️ **This is the exact branch E-R7 turns on, and Eckardt sits 0.07 % from it.**
**Action: downgrade the ledger's "stall threshold (VERIFIED)" wording.**

---

## ✅ ALSO ACQUIRED — second drop

| paper | file | what it unblocks |
|---|---|---|
| **Pampreen, R.C. (1981)** `10.1115/1.3230792`, *A Blockage Model for Centrifugal Compressor Impellers*, ASME JEP 103(4):698–707 | `pampreen_1981_ASME-JEngPower-103_impeller-blockage-model.pdf` | ⭐ **A SOURCED BLOCKAGE CORRELATION.** ⚠️ **This does NOT retroactively change E-R6** — that experiment was scored honestly against what was held at the time, and it STANDS AS SCORED. **It opens a NEW, pre-registerable experiment (E-R10)** with a genuinely independent blockage. *(Must first check: does it give an **INDUCER THROAT** blockage, or only impeller-passage/exit accumulation?)* |
| **Rodgers, C. (1964)** `10.1115/1.3677568` | `rodgers_1964_ASME-JEngPower-86_radial-compressor-performance.pdf` | Galvas's **Ref. 9** — the inducer choking-incidence base. The only published route to a **sourced inducer-choke criterion**. |
| **Kosuge, Ito & Nakanishi (1982)** `10.1115/1.3227344` | `kosuge_1982_ASME-JEngPower-104_stall-surge-limits.pdf` | The **0.5 / 1.75** stall constants, previously **CITED-ONLY**. |
| **Meroni et al. (2018)** `10.1016/j.apenergy.2018.09.210` | `meroni_2018_ApplEnergy-232_heat-pump-compressor-design.pdf` | Fixes defect **R8** — equation numbers were once cited to this paper **unread**. |

---

## 🅿️ PARKED — not worth chasing now

**Nothing below blocks the paper.** Revisit only if a specific claim needs it.

| paper | why parked |
|---|---|
| **Aungier (2000) book** — `10.1115/1.800938` **(DOI VERIFIED CORRECT**: *Centrifugal Compressors: A Strategy for Aerodynamic Design and Analysis*, ASME Press, 2000, ISBN 978-0-7918-0093-5**)** | 💰 **$105 — DO NOT BUY YET.** **Aungier 1995 is already in hand** and is the primary for the loss models. Read it first; if it settles Q1–Q5 (which is what it exists to do), the book buys **nothing**. |
| **Eckardt (1980)** — Rotor A, *Performance Prediction of Centrifugal Pumps and Compressors*, ASME, pp. 77–86 | ⚠️ **THE ONE GENUINE LOSS.** No DOI, out of print, **ILL only** — so it cannot simply be bought. It holds **Rotor A's measured map** (the backsweep axis, and one of the four impellers **Oh fitted to**). **Parked, not forgotten:** without it, Eckardt A stays CANCELLED and backsweep stays unmeasurable. |
| **Jansen (1970)** — IMechE, LCCN **72180515** | No DOI, **ILL only** (British Library / IMechE Library). 🛑 **Fix the citation regardless — it is NOT in NASA SP-304.** |
| **Conrad et al. (1979)** — incidence loss, `f_inc = 0.6` | Stays **SECONDARY-ONLY via Kovář** (which is held). `f_inc = 0.6` is the mid-point of a published 0.5–0.7 spread; low leverage. |
| **Japikse (1996)** — ISBN 0-933283-03-2, OCLC 35073887 | Out of print. Only backs the vaneless `Cf = 0.005`. Low leverage. |
| **Busemann (1928)** | Wiesner (1967) is now **held**, and Wiesner *is* the fit to Busemann. The original is charts-only, in German. Not needed. |

### 🛑 DO NOT BUY — this citation is CORRUPT
**"Aungier and Cassin (2003)"** — cited by **Harrison (2020)** as a blockage model. **NO SUCH WORK
EXISTS.** Crossref has **zero** authors named *Cassin* on any compressor work; the only 2003 Aungier
item is ***Axial*-Flow Compressors** (sole author). **Harrison 2020 IS HELD — read what he actually
printed** before chasing a ghost. Likely an OCR corruption (possibly *"Casey"*).

---

## Housekeeping that follows regardless

1. **OCR Coppage** — the *"can only be regarded as **hypotheses**"* sentence must be quoted exactly.
   It concerns the **0.05 blade-loading coefficient = the LARGEST internal loss in the HECC model.**
2. **OCR Carter** — extract the stagger/camber chart behind `m = 0.26`.
3. **`data/coefficients.md`:** downgrade the `D_eq = 2` *"stall threshold (VERIFIED)"* wording (see above).
4. **Fix the Jansen citation** — it is **not** in NASA SP-304.
