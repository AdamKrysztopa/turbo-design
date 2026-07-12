# PAPERS TO GET — acquisition list

**Drop new files into `research/extra_papers/`.** Companion to `docs/BLOCKED.md` (what each unblocks).
All DOIs below were **seen in an actual Crossref record** — none is reconstructed from memory.
*(This project has had three fabricated citations. That is why.)*

---

## ✅ ACQUIRED — now in `research/papers/`

| paper | file | what it settled |
|---|---|---|
| 🛑 **Aungier (1995)** `10.1115/1.2835669` | `AUNGIER_1995_DO-NOT-OPEN-BEFORE-READING-28-AND-29-PREREG.pdf` | **UNOPENED, DELIBERATELY.** `28-prereg-aungier.md` + `29-prereg-aungier-secondary.md` lock Q1–Q5 **against acquiring the primary**. **Opening it before re-reading both VOIDS BOTH EXPERIMENTS.** The filename is the guard. |
| ⭐ **Oh, Yoon & Chung (1997)** `10.1243/0957650971537231` | `oh_yoon_chung_1997_loss_model_set.pdf` | ⭐⭐ **THE BIGGEST ACQUISITION OF THE PROJECT.** See §"What Oh 1997 just told us" below. |
| ⭐ **Wiesner (1967)** `10.1115/1.3616734` | `wiesner_1967_slip_factor_review.pdf` | The **default slip model**. Now checkable: the `8.16` + cubic limiting-radius constants (both `# UNVERIFIED`), and whether his >60 impellers include splitters. |
| **Daily & Nece (1960)** `10.1115/1.3662532` | `daily_nece_1960_rotating_disks.pdf` | Disc friction. Fitted to a **plain smooth disk, not a compressor**; tested **Re ≤ 10⁷** — HECC runs at **3×10⁷**. Also settles the disputed transition Re (Kovář 3e4 vs radcomp 3e5). |
| **Eckardt (1976)** `10.1115/1.3448334` | `eckardt_1976_JFE_detailed_flow.pdf` | Rotor O detail. *(TM-75232 already held in full text — this is corroboration.)* |
| **Lieblein, Schwenk & Broderick (1953)**, NACA RM E53D01 | `lieblein_1953_NACA-RM-E53D01_diffusion_factor.pdf` | Defines **Df** and the **0.6** loss-rise point. Our vaned diffuser runs at **Df ≈ 1.14 — ~2× it.** |
| **Lieblein (1957)**, NACA RM E57A28 *(free, NTRS)* | `lieblein_1957_NACA-RM-E57A28_Deq.pdf` | ⭐ **THE REAL `D_eq` SOURCE — nobody in this project had ever read it.** See §"What Lieblein actually said". |
| **Coppage et al. (1956)**, WADC TR 55-257 *(free, DTIC)* | `coppage_1956_WADC-TR-55-257.pdf` | ⭐ **The "hypotheses" quote.** Image-only — **NEEDS OCR.** |
| **Carter (1950)**, ARC CP 29 *(free, Cranfield)* | `carter_1950_ARC-CP-29.pdf` | Sets the diffuser/EGV **exit flow angle** (`m = 0.26`). Scan — **needs OCR.** |
| **NASA SP-36 (1965)** *(free, NTRS)* | *(superseded by RM E57A28 — not retained)* | — |

### ⚠️ Not one of ours
`research/extra_papers/32_711.pdf` — **Misaki, N. & Kurokawa, J.**, *"Trend of 3D Blade Stacking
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

## 💳 STILL MISSING — the paid/hard list

| # | DOI | citation | why |
|---|---|---|---|
| **1** | *(NO DOI — book chapter)* | **Eckardt, D. (1980)**, *"Flow Field Analysis of Radial and Backswept Centrifugal Compressor Impellers, Part 1: Flow Measurements Using a Laser Velocimeter"*, in ***Performance Prediction of Centrifugal Pumps and Compressors*** (eds. Gopalakrishnan & Japikse), **ASME, New Orleans, March 1980, pp. 77–86** | ⭐ **ROTOR A's MEASURED PR/η/map** — the **backsweep axis of the entire validation matrix**, and **Oh fitted to it**. ⚠️ **NOT an 80-GT-xx paper.** Out of print → **ILL / university library**. Possibly in **AGARD CP-282** (free, DTIC **ADA094912** — TOC unverified). |
| **2** | *(NO DOI — confirmed)* | **Jansen, W. (1970)**, *"A Method for Calculating the Flow in a Centrifugal Impeller When Entropy Gradients Are Present"*, **IMechE, *Internal Aerodynamics (Turbomachinery)*, pp. 133–146** (conf. Cambridge **1967**). **LCCN 72180515** | Skin friction + clearance. 🛑 **OUR CITATION SAYS "NASA SP-304" — THAT IS THE WRONG PAPER.** Route: **British Library / IMechE Library, or ILL quoting LCCN 72180515.** |
| **3** | **10.1115/1.3230792** | **Pampreen, R.C. (1981)**, *"A Blockage Model for Centrifugal Compressor Impellers"*, ASME **JEP 103(4):698–707** | Would close **E-R6's P5** — the throat-blockage gap we currently **report and refuse to fit**. |
| **4** | **10.1115/1.3677568** | **Rodgers, C. (1964)**, *"Typical Performance Characteristics of Gas Turbine Radial Compressors"*, ASME **JEP 86(2):161–170** | The only published route to a **sourced inducer-choke criterion** (Galvas's Ref. 9). |
| **5** | **10.1115/1.3227344** | **Kosuge, H.; Ito, T.; Nakanishi, K. (1982)**, *"A Consideration Concerning Stall and Surge Limitations Within Centrifugal Compressors"*, ASME **JEP 104(4):782–787** | The **0.5 / 1.75** stall constants — currently **CITED-ONLY**. |
| **6** | **10.1016/j.apenergy.2018.09.210** | **Meroni, A.; Zühlsdorf, B.; Elmegaard, B.; Haglind, F. (2018)**, *"Design of centrifugal compressors for heat pump systems"*, **Applied Energy 232:139–156** | 🟢 **FREE via DTU Orbit (green OA)** — search `orbit.dtu.dk`. Fixes defect **R8**. |
| **7** | *(DOI NOT YET LOOKED UP)* | **Conrad, O. et al. (1979)** — the **incidence-loss** model behind `f_inc = 0.6` | Currently **SECONDARY-ONLY via Kovář**. *(Needs a Crossref lookup.)* |
| 8 | **10.1115/1.800938** | **Aungier (2000)**, *Centrifugal Compressors*, ASME Press, ISBN 0-7918-0093-8 | **$105.** ⚠️ **Probably UNNECESSARY now** that the 1995 paper is in hand. |
| 9 | *(no DOI)* | **Japikse (1996)**, *Centrifugal Compressor Design and Performance*, ISBN 0-933283-03-2 | The vaneless `Cf = 0.005`. **Out of print** → ILL, OCLC 35073887. Low priority. |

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
