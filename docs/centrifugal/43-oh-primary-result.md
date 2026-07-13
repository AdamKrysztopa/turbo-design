# E2 — OH, YOON & CHUNG (1997), THE PRIMARY BEHIND `OhLossSet`, MINED

**Source, HELD:** Oh, H.W.; Yoon, E.S.; Chung, M.K. (1997), *"An optimum set of loss models for
performance prediction of centrifugal compressors,"* **Proc. IMechE Part A: J. Power and Energy
211(4):331–338**, doi:10.1243/0957650971537231. `research/papers/oh_1997_ImechE-A211_loss-model-set.pdf`.

**Method:** text layer for navigation; **every equation, coefficient and table value below was
re-read off a 300–400 dpi rendered page image.** The OCR is *actively misleading* here — see §6.

---

## 1. THE VALIDATION BASE — **FOUR impellers. THREE are Eckardt's. CONFIRMED.**

> *"Experimental data to be compared are **three Eckardt impellers (18, 19) and the KIMM
> impeller**."* — p.333, verbatim

- **Eckardt O, A, B: CITED, not measured by Oh** — refs (18) Eckardt 1980, (19) Japikse 1987.
- **KIMM: the authors' own** (*"the authors' own experimental one"*; Yoon is at the Korea Institute
  of Machinery and Materials).
- ⭐ **The PARASITIC set — which is where Oh's OWN recirculation term lives — was selected against
  the EFFICIENCY data of the ECKARDT rotors ONLY.** *"all of eight possible combinations from Table 3
  have been tested against the stage isentropic efficiency data of **Eckardt impellers**."* (p.337).
  **There is NO KIMM efficiency figure in the paper.** So the term we run at α₂ ≈ 76–78° was tuned on
  **three subsonic rotors, one geometry family, PR ≤ 2.5.**

### The KIMM impeller (Table 1, p.332, image-verified)

| quantity | value |
|---|---|
| inlet tip / hub dia. | 95.3 / 45 mm |
| **discharge dia.** | **207.4 mm** |
| discharge width | 7.5 mm |
| **number of blades** | **12** |
| blade angle at discharge | **30°** (from meridional) |
| design point | **0.3 kg/s at 15 000 r/min** |
| **pressure ratio** | **NOT TABULATED.** From Fig. 5: **≈ 1.09–1.22.** |

- **SPLITTERS: NOT STATED.** Table 1 gives one row — *"Number of blades 12"*. **The word "splitter"
  does not appear anywhere in the paper.** We may **not** claim KIMM has none; we may say **Oh
  discloses none, and his loss set contains no splitter term at all.**
- **Tip / inlet relative Mach: NOT STATED. No Mach number of any kind appears in the paper.**
- **Eckardt O/A/B blade counts and backsweep: NOT STATED by Oh.** Only Fig. 1's meridional
  dimensions. Any Eckardt blade count in our code must cite **Eckardt (1980)**, never Oh.
- **Max PR anywhere in Oh's validation base: ≈ 2.5** (Eckardt O at 16 000 rpm).

> ## ⭐ **THE ENTIRE VALIDATION BASE OF `OhLossSet` IS: FOUR IMPELLERS, PR ≤ ~2.5, VANELESS DIFFUSERS, NO SPLITTER MENTIONED, NO MACH NUMBER PRINTED.**
> **HECC and CC3 are splittered, PR 4.17–4.68, with vaned diffusers.**

---

## 2. ⭐ THE α₂ BOUND — **OH STATES NONE. ANYWHERE.**

The recirculation term (Table 5 footnote, and Table 6, both image-verified — α₂ is **CUBED**):

> **Δh_rc = 8 × 10⁻⁵ · sinh(3.5 α₂³) · D_f² · U₂²**

**All eight journal pages read. There is NO upper bound, NO validity range, NO stall guard, NO
caveat on α₂.** The *entire* published justification is two sentences (p.336, verbatim):

> *"A new recirculation model is developed by adopting **higher power to the flow angle
> contribution**. In order to connect the loss distributions smoothly between low and high flow
> regions, a **hyperbolic functional form** is employed."*

and the motivation:

> *"…the present test calculations showed that the recirculation loss must **be in between those of
> Coppage et al. (11) and Aungier (5) in the low flow region**."*

**The coefficients `8e-5` and `3.5` are presented with NO derivation, NO fit statistics, NO range.
They are curve-fit constants chosen to sit BETWEEN two other correlations on three Eckardt
efficiency plots.**

> ### 🛑 OUR 70° GUARD IS CONFIRMED AS **OURS**.
> The ledger's *"A TRIPWIRE, NOT PHYSICS… Do not cite it as Oh's"* is **exactly right, and now
> primary-verified. Oh imposes no bound — he is SILENT. And silence is not a licence.**
>
> **Sensitivity:** going from 70° (1.222 rad) to **78.2° (1.365 rad)** raises `3.5·α₂³` from **6.39 to
> 8.90** — the sinh, and hence the loss, by roughly **12×**. **We run an unbounded exponential ~12×
> beyond the last angle any published data point supports.**

**But rule 6 still binds:** recirculation is **PARASITIC**. It **cannot** move pressure. It corrupts
**ψ and η**. **It is NOT the pressure mechanism, and this finding does not re-open it as one.**

---

## 3. OH'S SET — **NO CHOKE LOSS. NO ENTRANCE-DIFFUSION LOSS. CONFIRMED.**

Oh's own combinatorics prove the list is closed: he states **144 internal combinations**
(= 3×2×2×3×2×2 over **six** mechanisms) and **8 parasitic** (= 1×4×2 over **three**).

**Table 6, "An optimum set" — NINE terms, the whole of `OhLossSet`:**

| | mechanism | attributed to |
|---|---|---|
| **internal** | incidence (`f_inc = 0.5–0.7`) | Conrad |
| | blade loading `0.05·D_f²·U₂²` | **Coppage** |
| | skin friction | Jansen |
| | clearance | Jansen |
| | mixing | **Johnston & Dean** |
| | vaneless diffuser | Stanitz |
| **parasitic** | disc friction | Daily & Nece |
| | **recirculation `8e-5·sinh(3.5α₂³)·D_f²·U₂²`** | **Oh's OWN** |
| | **leakage `ṁ_cl·U_cl·U₂/(2ṁ)`** | **Aungier** |

- ⭐ **NO choke loss. NO entrance-diffusion loss. NO shock loss. NO supercritical-Mach term.** The
  words *"choke"* and *"entrance diffusion"* **do not occur in the paper.**
- **⇒ OUR FROZEN SET IS A HYBRID THAT NO PUBLISHED PAPER EVER VALIDATED AS A SET.** We took Oh's
  nine, swapped his **mixing** (Johnston & Dean) for **Aungier's**, and **added Aungier's choke and
  entrance-diffusion**. **Neither the union nor the substitution was ever validated by anyone.**
- **Slip:** Oh adopts **Wiesner (1967) *"without any modification"*** — same as us.

### Two structural confirmations of rule 6, from the primary

- **Eq. (1):** `PR = [(Δh_Euler − ΣΔh_int)/(c_p T₀₁) + 1]^(γ/(γ−1))` — **internal only.**
- **Eq. (2):** `η_s = (Δh_Euler − ΣΔh_int)/Δh_act`, *"where the denominator represents the actual
  input enthalpy change **including the parasitic works**."*

**Parasitic losses appear in Eq. (2) ONLY, never in Eq. (1). THEY CANNOT TOUCH PRESSURE RATIO.**
**CLAUDE.md rule 6 is now PRIMARY-SOURCED.** ⚠️ **But note:** Oh **never writes Δh_act explicitly.**
Our `η = (Δh_Euler − Δh_int)/(Δh_Euler + Δh_par)` is a **faithful reconstruction, not Oh's printed
equation.** **Do not cite an explicit Δh_act formula to Oh.**

---

## 4. ⭐⭐ THE LEAKAGE FORMULA — **IT WAS ON OUR SHELF ALL ALONG**

**Oh's Table 6 prints:**

> **Δh_lk = ṁ_cl · U_cl · U₂ / (2 ṁ)** ,  `U_cl = 0.816√(2ΔP_cl/ρ₂)` ,
> `ΔP_cl = ṁ{r₂V_u2 − (r₁V_u1)}/(Z·r̄·b̄·L_θ)` ,  `ṁ_cl = ρ₂·Z·ε·L_θ·U_cl`

**This is EXACTLY the `× U₂` independently derived from Aungier (1995) Eq. (10) in `40-...md` §3.**
**TWO PRIMARIES AGREE.** The factor is settled.

**And `losses.py:1481` said, for months:** *"Source status: UNVERIFIED / NOT FOUND. **Aungier (2000)'s
own leakage section must be obtained before this formula is repaired.**"*

> # 🛑 IT DID NOT NEED TO BE OBTAINED.
> **The correct formula was printed in Table 6 of the paper the loss set is NAMED AFTER — a PDF we
> already held, and were already citing as the authority for EIGHT OTHER TERMS IN THE SAME FILE.**
>
> **We searched for an Aungier term in an Aungier paper, and never looked in the Oh paper that
> transcribes it.** *A shelf is not a search. **Holding a source is not reading it.***

---

## 5. RANGES OH PUBLISHES — **NONE**

**Searched and confirmed ABSENT for Oh's own method:** pressure-ratio range, flow-coefficient range,
Mach range, specific-speed range, blade-count / backsweep / clearance range.

⚠️ **The "PR up to about 3.5" in Oh's introduction is AUNGIER'S claim, quoted by Oh about Aungier's
method. IT IS NOT OH'S RANGE. Do not attribute it to him.** *(And Oh's very next sentence is:
"Unfortunately, however, the test results revealed that their claims on the merits of their
procedures were not objectively proved.")*

**`f_inc = 0.5–0.7` is the only coefficient interval in the paper — and Oh never says which value he
used.** An undisclosed free parameter in his own results.

**No quantitative error metric appears anywhere.** *"Optimum"* and *"best"* are **eyeball judgements
on line plots.** No RMS, no percentage, no residual table. **The claim that this is "an optimum set"
rests entirely on visual fit to four machines.**

---

## 6. OCR TRAPS — three, all load-bearing

The text layer is **wrong in ways that are dimensionally plausible**:

1. `sinh(3.5 a32)` → truly **sinh(3.5 α₂³)**. The OCR loses the **cube**.
2. Clearance loss: OCR gives `(1 + r₂/r₁)`, a **radius** ratio. The image shows **(1 + ρ₂/ρ₁)**, a
   **density** ratio. **The wrong one is physically plausible and would never have been caught by
   inspection.**
3. Leakage: OCR gives `Lv`; the true symbol is **L_θ** — *and the Notation's OCR mis-renders it the
   same way*, so **cross-checking OCR against OCR would have confirmed the error.**

> **This is why every number in `40-` and `43-` was read off a rendered image, not the text layer.**
> **"Byte-faithful to a published typo" has a sibling: byte-faithful to the OCR of one.**

---

## 7. WHAT OH DOES **NOT** SETTLE

1. **Whether KIMM has splitters — genuinely NOT STATED.**
2. **Eckardt O/A/B blade counts and backsweep — NOT STATED by Oh** (cite Eckardt 1980 directly).
3. **No Mach number of any kind is printed** — so Oh's transonic exposure cannot be assessed from
   this source at all.
4. **The `f_inc` value actually used (0.5–0.7) is undisclosed** — a reproducibility gap worth naming.
5. **Δh_act is never written out** — our η formula is a reconstruction.
