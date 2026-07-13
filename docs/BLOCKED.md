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
> **The normative content that used to live under Category 3 here — the register of numbers that
> DO NOT EXIST, and the rules for what we are forbidden to do about it — now lives in
> `docs/DO-NOT-FIT.md`. This file (`BLOCKED.md`) is the acquisition-status tracker only: which
> papers are held, paywalled, or not held.**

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

> **MOVED to `docs/DO-NOT-FIT.md` §1.** This section (the HECC throat-blockage gap, the struck
> "2–8 % blockage" folklore, Eckardt Rotor O's unpublished throat area, CC3's three untraceable
> inputs and its "can only FAIL or be INCONCLUSIVE" rule, HECC's unstated η_poly band, the E-R8
> rig facts, and the cancelled machines) is normative, not acquisition status, and does not go
> stale the way this file's tables do. It now lives with the rest of the normative register.

---

## 4. Capability we do not have (not a sourcing problem — a code problem)

| gap | blocks |
|---|---|
| **No volute model** | LUT, and any total-to-static stage measurand. |
| **No throat continuity constraint anywhere in the solver** | Both throat areas (inducer 0.020525 m², vaned diffuser 0.005983 m²) sit **populated and unused** beside a continuity solve that reads **neither**. **Structurally real (E-R6) — but wiring it in moves the choke only 5.80 → 5.78 kg/s, so it is NOT the mechanism.** |
| **No validated transonic shock/choke path** | SRV2, and the measured speedline's **vertical collapse into choke**, which the model does not reproduce. |

---

## 5. What we are FORBIDDEN to do (self-imposed, and the whole point)

> **MOVED to `docs/DO-NOT-FIT.md` §2.** The seven forbidden-actions rules (never fit a coefficient
> to close a gap, never cite an unopened equation number, never cite a bare secondary, never let a
> SCALED band buy a pass, never invent a number for a gap, never edit a locked pre-registration,
> never treat an out-of-range correlation as a mere extrapolation) are normative, not acquisition
> status. They now live with the rest of the normative register, alongside two more rules folded
> in from `data/coefficients.md` / `docs/centrifugal/24-the-map.md` (the `Z_eff` convention rule)
> and `turbodesign/centrifugal/coefficients.py` (the frozen-coefficient-set doctrine).

---

## 6. If you can only buy ONE thing

> ## **Aungier (1995), doi:10.1115/1.2835669 — ~$25 from ASME.**
> It discharges `28-prereg`'s Q1–Q5 (**open since Phase B**), settles the mixing-loss algebraic-form
> split, and promotes **every Aungier citation in the codebase from SECONDARY to PRIMARY** in one
> purchase. **Nothing else on this page has that leverage per dollar.**
>
> *(It is **moot for PR** — E-R5 showed both readings collapse to zero — but **the paper must state
> which one Aungier actually wrote**, and right now we cannot.)*
