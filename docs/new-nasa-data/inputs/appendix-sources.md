# NASA HECC Data Archive — source review (READ-ONLY)

Session date: 2026-07-17. Branch: feat/nasa-hecc.
Rule: every number below was read this session, with page/section cited.

> ## ⚠️ THE MODEL-SIDE ANCHOR IN THIS DOCUMENT IS PRE-F1. THE SOURCE-SIDE NUMBERS ARE NOT.
> Everything read out of a NASA report here is unaffected. But **every occurrence of our own
> `+1.94 %` / `12.3×` / `4.775810` below is SUPERSEDED**: W3c F1 (`f0c8618`) corrected the
> vaned-diffuser chord from the meridional extent to the true camberline arc, and the HECC stage
> PR moved to **4.806220575239092, +2.59 %, 16.4×** (`docs/paper/CURRENT-NUMBERS.md` §2 —
> generated; **regenerate, never retype**). They are left in place because every comparison
> below is *against a source figure fixed on 2026-07-17*, and rewriting one side of a paired
> comparison is how this project has gone stale before. **No conclusion here has been re-derived
> at +2.59 %, and the direction of the change is NOT uniform** — the inlet-pressure and
> design-intent-geometry arguments (§ACTION 1, §5b) get larger residuals to explain, while the
> "NASA's own RANS misses by +1.90 %, we miss by +1.94 %" coincidence (§5) is weakened.
> **Re-derive before relying on any individual line, and cite the generator, not this file.**

---

# ⚡ ACTION LIST — ordered by consequence

| # | finding | severity | action |
|---|---|---|---|
| **1** | **NASA's own 3D RANS over-predicts HECC stage PR by +1.90%; we over-predict by +1.94%.** Same sign, same order. NASA states post-test CFD *"tended to overestimate"* the **vaned** config too. (§5a) | 🛑 **REFRAMES THE PAPER** | **The word "FALSIFIED" cannot stand unqualified.** A 1D method matching NASA's 3D error is not a falsified model. **Put Part 1 Table 3 in the paper.** |
| **2** | **We model DESIGN-INTENT geometry; NASA measured AS-MANUFACTURED. NASA says DI inflates stage PR by ≈0.1 (≈2.2%) — the size of our whole error.** (§5b, §6-II) | 🛑 **INVALIDATES THE RESIDUAL** | **Rebuild HECC on the As-Manufactured Hot coordinates (now held, §6.1.3).** Pre-register first. |
| **3** | **Our model runs at 14.696 Pa-equivalent standard day; the rig ran at 10.3–10.9 psia (archive `P00`, measured).** NASA's design deck puts −1.03% of PR on it. CC3 is handled correctly; HECC is not. (§2b, §2f) | 🛑 **~HALF THE ERROR** | **Re-run at per-reading `P00`.** Pre-register. |
| **4** | **`4.6847` matches NEITHER Braunscheidel Table 5 (`4.68`) NOR any archive CSV row (nearest: `4.662645`).** Provenance string is wrong. (§2f, §3b) | 🛑 **UNTRACEABLE NUMBER** | **Trace it or mark `# UNVERIFIED`.** Fix `test_paper_numbers.py:120`. |
| **5** | **Anchor IS MEASURED** — 4 independent sources. Doc 37 §2 says design intent; **doc 37 is WRONG**. (§3b) | ✅ **PAPER SAFE** | **Correct doc 37 §2.** |
| **6** | **Licensing: data declared OPEN ×4, US-Gov-work statement in GT2023-103128.** Papers are ASME ©. (§1-FINAL) | ✅ **CLEARED** | Publish derived numbers. **Redraw figures; don't reproduce ASME ones.** |
| **7** | **Backsweep 30° (Read-Me Table 3 + GT2023 Table 1) vs 32–42° (Braunscheidel) vs our 36.0°.** At 0.0066 ψ/deg this is large. (§6-III) | ⚠️ **2-vs-1 AGAINST US** | Resolve from AM coordinates. **Do not pick a number.** |
| **8** | **ETA30 absent from vaneless BLM (rakes failed, ×3 sources). No band on any impeller channel. Station 2.4 probe used beyond its Mach calibration.** (§2e, §4d) | 🛑 | **TPR30/ETA30 NOT scoreable. Diagnosis only.** |
| **9** | **`docs/DO-NOT-FIT.md` NOW EXISTS** (commit `2d268d7`). (§6a) | ✅ | **Delete CLAUDE.md's warning block.** |
| **10** | Clearance: "12 mil" = circumferential **max** (Read-Me §6.2.1 + Braunscheidel §3.1); spread ~0.005 in. **NASA's own CFD uses uniform 12 mil.** (§4a, §5h) | ✅ **NOT A DEFECT** | Inventory's worry resolved. |
| **11** | **BLM ran 0.3–0.4% below intended corrected speed** (humidity). Read-Me blames heat transfer; GT2023 blames humidity. (§5i) | ⚠️ | **Doc 37's heat-transfer attribution is incomplete. η stays unscoreable.** |
| **12** | **Archive is humidity-corrected; Braunscheidel is NOT.** (§2d) | ⚠️ | State which reduction each number came from. |
| **13** | **Choke was never measured** — throttle-limited, NASA says a choke comparison *"cannot be made"*. (§5f) | 🛑 | **Our +10.7% choke error is scored against a number that does not exist.** |
| **14** | GT2023 pp.1–2: NASA says meanline **and** 3-D CFD are *"unreliable"* for this class; meanline fails *"beyond the bounds of the experimental correlations"*. (§5h) | ⭐ | **Cite it — it corroborates our Aungier-range thesis.** |

## 0. Identity of the Read-Me — IT IS A DOCUMENT WE ALREADY HELD

`HECC Data Read-Me.pdf` footer, every page: **"NASA/TM-20240003692/REV1 ... Revision Date:
March 4, 2025"**. Title p.1: *"User's Guide for the Nasa High Efficiency Centrifugal Compressor
Data Archive"*, Herbert Monroe Harrison III, NASA GRC.

**This is the same TM doc 37 records as ALREADY HELD** (`research/papers/harrison_2024_NASA-TM-
20240003692-REV1_hecc-data-archive-guide.pdf`). The archive's Read-Me adds no new licensing or
uncertainty text beyond the TM we had. What is NEW is the CSV data + Publications + Inspection
Reports, not the guide.

Revision History (p.3) — the March 2025 revision (the one we hold) added only: *"Documented
differences between the As-Manufactured and Design-Intent vaned diffuser and EGV geometry in
section 4.6"*.

---

## 3. ⭐ THE ANCHOR — 4.68 IS **DESIGN INTENT**, NOT MEASURED. VERBATIM.

**Read-Me §5.2 "Design Point Aerodynamic Conditions", p.11**, verbatim:

> *"At standard day conditions, defined as 59 °F, 14.7 psia, and 0 percent relative humidity, the
> design speed of the HECC impeller is 21,789 rpm with an exit tip clearance of 0.012 in. **Medic
> et al. [1] SPECIFY the design point for the vaned diffuser stage** in terms of exit corrected mass
> flow rate as 3 lbm/s. At design speed, an exit corrected mass flow rate of 3 lbm/s corresponds to
> an inlet corrected mass flow rate of 10.85 lbm/s, **at which the stage DELIVERS a total pressure
> ratio of 4.68 at an isentropic efficiency of 82.1 percent.** For the vaneless diffuser stage, the
> design inlet mass flow rate is considered to be the peak efficiency point on the 100 percent
> characteristic. **Peak efficiency for the vaneless diffuser stage was MEASURED at an inlet mass
> flow rate of 11 lbm/s and total pressure ratio 4.55.** The measured isentropic efficiency of the
> vaneless stage was 83.8 percent with the baseline metal inlet and 82.6 percent with the baseline
> plastic inlet, which implies a notable effect from heat transfer."*

### The verb contrast is the whole finding, and it is in ONE PARAGRAPH:
- vaned 10.85 / 4.68 / 82.1% → **"Medic et al. SPECIFY the design point"**. Attributed to the
  DESIGN report, in the language of specification.
- vaneless 11 / 4.55 → **"was MEASURED"**. Explicitly an instrument reading.

**Doc 37 §2 is CONFIRMED, from the archive's own guide.** The vaned 4.68 is Medic's design
intent. NASA never calls it a measurement anywhere in §5.2.

⚠️ **This does NOT yet settle where `4.6847` (our 4-dp anchor) came from** — §5.2 gives only
"4.68" to 2 dp, and attributes it to Medic. The paper cites Braunscheidel 2014 for 4.6847. Whether
Braunscheidel's 4.6847 is a rig reading or a restatement of Medic's intent is resolved below (§3b).

---

## 3b. ✅✅ **THE ANCHOR IS MEASURED. THE PAPER IS SAFE. DOC 37 IS WRONG.**

**Braunscheidel et al., NASA/TM—2015-218455 (Corrected Copy) / AIAA–2014–3632, TABLE 5, p.13.**
Read verbatim this session. Table title:

> **"TABLE 5.—MEASURED DESIGN POINT PERFORMANCE COMPARED TO DESIGN-INTENT PERFORMANCE**
> *[Nc = 100 percent, 0.012 in. tip clearance, suppressed inlet p0,0 = 11 psia.]"*

| Metric | Design Goal | Rig scale design intent **p₀,₀=14.7 psia** | Rig scale design intent **p₀,₀=11 psia** | ⭐ **Measured p₀,₀=11 psia (±uncertainty)** |
|---|---|---|---|---|
| **Pressure ratio, p₀,₃/p₀,₀** | | **4.85** | **4.80** | ⭐ **4.68 ± 0.0074** |
| Inlet flow rate, ṁc,in, lbm/s | | 11.2 | 11.1 | **10.85 ± 0.1** |
| Exit flow rate, ṁc,ex, lbm/s | 2.1 < ṁc,ex < 3.1 | 2.98 | 2.98 | 2.98 |
| Adiabatic efficiency, η_tt | | 0.862 | 0.8495 | **0.822 ± 0.011** |
| Polytropic efficiency, η_p,tt | ≥ 0.88 | 0.888 | 0.879 | **0.855** |
| Adiabatic total-to-static, η_ts | | 0.852 | 0.8396 | **0.805** |
| Exit Mach number, M_ex | 0.15 | 0.15 | 0.15 | **0.18** |
| Exit flow angle, α_ex, deg | 15° | 14° | 14° | **34.3°** |
| Stability Margin, SM, % | 13 | 12 | 12 | **7.5** |
| Work factor | 0.60 < ΔH₀/U₂² < 0.75 | 0.7905 | 0.793 | **0.81** |
| Diameter ratio | D_max/D₂ ≤ 1.45 | 1.45 | 1.45 | 1.45 |

> ### ⭐ **`4.68 ± 0.0074` SITS IN A COLUMN HEADED "MEASURED", IN A TABLE HEADED "MEASURED ... COMPARED TO DESIGN-INTENT".**
> **The design intent is 4.85 (standard day) / 4.80 (suppressed inlet). The MEASURED value is 4.68.**
> **They are DIFFERENT COLUMNS and DIFFERENT NUMBERS. The anchor is an INSTRUMENT READING.**
>
> ✅ **The paper's falsification is scored against a measurement, not a target. The review's worst
> case does NOT obtain.**

And **`±0.0074` is BRAUNSCHEIDEL'S OWN STATED UNCERTAINTY**, printed in the table cell, under a
column header that literally reads *"(±uncertainty)"*. **±0.0074/4.68 = ±0.158% ≈ the ±0.16% the
paper claims. Our band is STATED, not derived, and the citation is CORRECT.**

Braunscheidel's supporting text, **§5.2 p.11**, verbatim: *"At the design condition—that is,
ṁc,ex = 3.0 lbm/s, tip speed of U₂ = 1615 ft/s, and a tip clearance of 0.012 in.—**the total-to-total
pressure ratio was p₀,₃/p₀,₀ = 4.68, with a total-to-total adiabatic efficiency of 82.2 percent,
polytropic efficiency of 85.5 percent, and SM = 7.5 percent.**"* — *"was"*, indicative, reporting a
result. And: *"the compressor adiabatic efficiency (η_tt) is low by 2.75 points, the inlet corrected
flow is low by 2.25 percent"* — **a measurement being compared AGAINST intent and found short.**

### 🛑 DOC 37 §2 CONTAINS AN ERROR THAT MUST BE CORRECTED

Doc 37 states: *"it contrasts this in the same paragraph with the VANED stage's 10.85 lbm/s / PR
4.68 / η 82.1 %, **which ARE Medic's design intent**."* **This is FALSE, and Braunscheidel Table 5
refutes it directly.** Medic's design intent is **4.85 / 4.80**; **4.68 is the measurement.**

**Where doc 37 went wrong:** the Read-Me §5.2 p.11 is loosely worded — *"Medic et al. specify the
design point ... at which the stage **delivers** a total pressure ratio of 4.68 at an isentropic
efficiency of 82.1 percent."* What Medic **specifies** is the **operating condition** (exit corrected
flow = 3 lbm/s); what the stage **"delivers"** there is the **measured** 4.68 / ~82%. The verb
*"delivers"* carries the measurement. Doc 37 read *"specify"* as governing the whole sentence.

**The tell doc 37 missed:** the Read-Me's own *"82.1 percent"* is ≈ Braunscheidel's **measured**
0.822, and nowhere near the **design-intent** 0.8495 / 0.862. **The Read-Me's numbers were the
measured ones all along.** Doc 37's vaned/vaneless table ("vaned = design intent, vaneless =
measured") is wrong on the vaned column — **BOTH are measured.**

### ⚠️ BUT: the 4-decimal `4.6847` is NOT in Table 5 — the citation is imprecise

**Table 5 prints `4.68`, to two decimals.** Our `tests/validation/test_paper_numbers.py:120` says:
`4.6847: "Braunscheidel et al. 2014, Table 5 -- HECC measured stage PR_tt"`. **Table 5 cannot be the
source of four decimal places.** The value is *consistent* with Table 5 and certainly measured, but
the extra precision comes from somewhere else — plausibly the archive CSVs or Medic's Appendix A
(`test_paper_numbers.py:332` separately cites *"Medic et al. 2014, Table A.4(a)"* for 4.687).
**The `4.6847` provenance string is WRONG as written and should be corrected to name whatever
actually carries 4 dp.** This is a citation defect, **not** a validity defect — the anchor is
measured either way.

⚠️ Note also the paper cites **"Braunscheidel et al. 2014"**; the document in the archive is
**NASA/TM—2015-218455, September 2015, Corrected Copy issued September 2016**, presenting
**AIAA–2014–3632** (50th Joint Propulsion Conference, July 2014). All three years are defensible,
but **the Corrected Copy matters**: p.4 states *"Figures 12, 20(b), 21, and 22(b) have been
changed."* Table 5 is not among them.

---

## 2b. 🛑🛑 **THE MEASUREMENT IS AT 11 psia, NOT STANDARD DAY — AND THIS MAY BE WORTH ~1% OF PR**

**Braunscheidel §5.0 p.11**, verbatim:

> *"**Facility thrust load limitations required testing at a SUPPRESSED INLET PRESSURE. All data were
> acquired with the plenum total-pressure (Station 0) set to approximately p₀,₀ = 11 psia.**"*

**Table 5's own two design-intent columns quantify what that costs:**

| | design-intent PR |
|---|---|
| Rig scale design intent, **p₀,₀ = 14.7 psia** (standard day) | **4.85** |
| Rig scale design intent, **p₀,₀ = 11 psia** (as tested) | **4.80** |
| **difference** | **−0.05, i.e. −1.03%** |

> ### ⚠️ **THIS IS AN OPEN QUESTION AGAINST OUR OWN MODEL, AND IT IS FIRST-ORDER.**
> **NASA's own design deck says the same machine at the same speed loses ~1.03% of PR when the inlet
> is suppressed from 14.7 to 11 psia** — a Reynolds-number effect (Braunscheidel's Nomenclature p.1
> defines `Re = ρ_in·U₂·D₂/μ_in` and `n`, *"exponent of Reynolds number correlation"*, so they
> correlated it explicitly).
>
> **Our model's stage PR is compared against `4.6847`. As written on 2026-07-17 that was
> `4.775810`, i.e. **+1.94%**; since W3c F1 (`f0c8618`) it is **`4.806220575239092`, i.e. +2.59%**
> (`docs/paper/CURRENT-NUMBERS.md` §2 — generated). The argument below is unchanged and gets
> *stronger*, since ~1.03% of an even larger residual would still be inlet-pressure bookkeeping.
> If our model is being run at
> 14.7 psia while the anchor was measured at 11 psia, roughly HALF of our +1.94% discrepancy could
> be an inlet-pressure bookkeeping error rather than physics.**
>
> 🛑 **I did NOT verify which inlet pressure our HECC case uses. THIS MUST BE CHECKED BEFORE THE
> PAPER SHIPS.** It is exactly the class of silent, plausible-number error CLAUDE.md warns about, and
> it bears directly on the headline falsification. **If our case runs at 14.7 psia, the +1.94% and
> its 12.3× k-factor are both compromised.**
>
> *(Corroborating: Braunscheidel Table 5's measured inlet flow 10.85 lbm/s vs 11.1 design-intent at
> 11 psia — the Read-Me §5.2's "10.85" is likewise the measured column, not intent.)*

### 🛑🛑🛑 **CHECKED. CONFIRMED. OUR HECC CASE RUNS AT STANDARD DAY. THE ANCHOR DOES NOT.**

`my_scripts/hecc_stage.py:45`, verbatim:

```python
P01, T01 = 101325.0, 288.15  # standard day; mdot is the CORRECTED flow
```

**101325 Pa = 14.696 psia.** Braunscheidel §5.0 p.11: *"All data were acquired with the plenum
total-pressure (Station 0) set to approximately p₀,₀ = 11 psia."*

> ## THE MODEL IS RUN AT 14.7 psia. THE MEASUREMENT IT IS FALSIFIED AGAINST WAS TAKEN AT 11 psia.
> **NASA's own design deck says that difference is worth −1.03% of PR (4.85 → 4.80, Table 5).**
> **Our reported error is +1.94%. The sign is the SAME DIRECTION as the mismatch** — a standard-day
> model sees a higher Reynolds number, less friction loss, and therefore MORE pressure ratio.
>
> **Roughly half of the headline +1.94% may be an inlet-condition bookkeeping error, not physics.**
> If so, `k` falls from **12.3×** toward **~6×**. **The falsification would SURVIVE but its
> headline magnitude would not.**

### ⚠️ AND THE PROJECT ALREADY KNOWS THIS — IT DID IT CORRECTLY FOR CC3 AND NOT FOR HECC

`my_scripts/cc3_stage.py:269–273`, verbatim:

```python
# ---- inlet condition -- data/cc3/design_point.yaml: Kulkarni's AS-TESTED suppressed inlet,
# ... "normalized by the plenum pressure of 85 360 Pa"). NOT McKain's 101 325 Pa design-basis condition.
P0_INLET = 85360.0  # Pa
T0_INLET = 288.15  # K (standard-day temperature; only pressure is suppressed here)
```

and `my_scripts/correlation_audit.py:96`: *"CC3 ran a SUPPRESSED inlet (P0 = 85 360 Pa, Kulkarni
Sec. IV) -- NOT standard day."*

**CC3 is run at its as-tested suppressed inlet, deliberately, with a comment explaining exactly why
"NOT ... the design-basis condition". HECC — whose rig was ALSO suppressed, to 11 psia — is run at
standard day.** The two machines in the same "one coefficient set, all machines" comparison are
**not being treated consistently**, and `turbodesign/centrifugal/state.py:88` even notes a
suppressed inlet shifts *"exit Reynolds number by ~1.26x -- the SAME ORDER as the entire
suppressed-inlet"* effect.

### What is and is NOT claimed here
- ✅ **CLAIMED, verified:** our HECC case uses 101325 Pa; the HECC rig ran at ~11 psia; NASA's design
  deck puts −1.03% of PR on that difference; CC3 is handled the opposite way in the same repo.
- ⚠️ **NOT claimed:** that correcting it removes exactly 1.03%. The −1.03% is NASA's **design-intent**
  delta, not a measured Re sensitivity, and our model's Re-sensitivity is its own and unmeasured.
  **The `mdot` handling is self-consistent** (MDOT_DESIGN is corrected flow, and at P0 = Pref
  corrected = physical), so this is a **Reynolds-number / loss-level** mismatch, not a flow error.
- 🛑 **REQUIRED:** re-run HECC at P0 = 11 psia (≈75 842 Pa) with the correctly converted physical
  mass flow and report the delta. **Until that is run, the +1.94% / 12.3× headline is NOT SAFE.**
  This is a pre-registerable experiment, and it must be pre-registered — it will move the headline
  number, and the rule against tuning-toward-a-target applies with full force.

---

## 1-FINAL. ✅⭐ **LICENSING — RESOLVED. THE ANSWER IS YES, AND IT IS IN PRINT.**

*(The Read-Me is silent — see §1-ORIG below. But GT2023-103128 is NOT.)*

### ⭐ THE US-GOVERNMENT-WORK STATEMENT — Harrison, McNichols & Blaha, **GT2023-103128, footnote, p.1**, verbatim:

> *"This manuscript is a joint work of employees of the National Aeronautics and Space Administration
> and employees of HX5 Sierra under Contract/Grant No. NAX3-00000 with the National Aeronautics and
> Space Administration. **The United States Government may prepare derivative works, publish, or
> reproduce this manuscript and allow others to do so.** Any publisher accepting this manuscript for
> publication acknowledges that **the United States Government retains a non-exclusive, irrevocable,
> worldwide license to prepare derivative works, publish, or reproduce the published form of this
> manuscript, or allow others to do so**, for United States government purposes."*

**No ASME copyright line appears on GT2023-103128.** This is a **US-Government work statement**, not
an ASME © assignment.

### ⭐ THE EXPLICIT PUBLIC-RELEASE DECLARATION — **GT2023-103128, §7 "PUBLIC ACCESS", p.11**, verbatim:

> *"**All currently available diffuser and inlet configurations of the HECC are OPEN, and the
> geometry, performance, and detailed aerodynamic data have been MADE AVAILABLE FOR DOWNLOAD** at the
> NASA High Efficiency Centrifugal Compressor Data Archive which is accessible via this public link…
> A detailed read-me file is included to simplify usage of the data, and **interested parties are
> encouraged to reach out to the authors as needed.**"*

**Corroborated twice more:**
- **Harrison Part 3 (GT2024-121641), abstract p.1:** *"**The data presented have been made available to
  the public** at the HECC Data Archive located at https://storage.googleapis.com/hecc-data/…"*
- **Part 3, §1 p.2:** *"The experimental data presented in this paper, as well as the compressor
  geometry and operating conditions needed to replicate the numerical simulations, is
  **non-normalized and has been made publicly available for further investigation.**"*
- **Robles Vega Part 1, p.3:** *"**All experimental aerodynamic data contained herein have been made
  available** on the HECC Data Archive at …"*

> ## ✅ **ANSWER: YES. WE MAY PUBLISH FIGURES AND NUMBERS DERIVED FROM THIS DATA.**
> **Four NASA-affiliated, peer-reviewed publications state in print that the HECC data is OPEN,
> PUBLIC, NON-NORMALIZED, and released for exactly this purpose ("for further investigation",
> "Additional simulations by the community are recommended"). GT2023-103128 carries an explicit
> US-Government-work statement. There is NO distribution limitation, NO export control, NO ITAR/EAR
> marking, and NO citation format prescribed, in ANY document reviewed this session.**
>
> **Our paper's use — publishing derived numbers and our own figures from the CSVs — is squarely
> within the declared intent, and the authors "encourage interested parties to reach out".**

### ⚠️ THREE REAL CAVEATS — separate the DATA from the PAPERS

| item | status | what we may do |
|---|---|---|
| **The DATA** (CSVs, coordinates, solid models) | **OPEN. Declared publicly available ×4.** US-Gov work. | ✅ **Publish derived numbers and OUR OWN figures freely.** |
| **Robles Vega Part 1 (GT2024-125128)** | 🛑 **"© 2024 by ASME" on EVERY page.** 4 of 6 authors are **AeroDynamic Solutions Inc** (private) — **NOT a US-Gov work.** | ⚠️ Quote under fair use. **Reproducing its figures needs ASME permission — redraw from CSVs instead.** |
| **Robles Vega Part 2 (GT2024-125360)** | ⚠️ **NO rights line on any of 14 pages.** Almost certainly a typesetting omission, **not** a waiver. Same private-majority authorship. | ⚠️ **Treat as ASME copyright.** Do not assume US-Gov work. |
| **Harrison Part 3 (GT2024-121641)** | ⚠️ **NO copyright AND NO US-Gov statement anywhere.** Authors: NASA GRC + Ohio State. | ⚠️ **Its US-Gov-work status is NOT documented on its face.** CLAUDE.md's *"US Government sources only"* premise is **not evidenced** for Part 3. Flagging per branch provenance discipline. |
| **GT2023-103128** | ✅ **US-Gov work statement, p.1. No ASME ©.** | ✅ Safest publication to lean on. |

### 🛑 THE CITATION RECOMMENDATION
**No source prescribes a format.** Cite: (1) **NASA/TM-20240003692/REV1** (the archive users guide)
for the archive itself; (2) the **specific publication** each number came from — Braunscheidel
NASA/TM—2015-218455 for the vaned anchor, GT2023-103128 for vaneless uncertainty, Robles Vega
Part 1/2 for CFD and geometry; (3) the **archive URL**.

### ⚠️ AND STATE THE ACCESS ANOMALY HONESTLY
**Every one of these four papers points readers at
`https://storage.googleapis.com/hecc-data/NASA-HECC-Data-Archive.zip`. Doc 37 records that URL as
HTTP 403, verified twice; doc 08's email was sent because of it.** Our copy came by private
correspondence. **The published access route does not currently work, so a reader cannot verify our
numbers.** The Read-Me §5.2-adjacent note and doc 37 both record migration to `data.nasa.gov`
*"summer of 2026"* — **it is now July 2026.** **The paper should state where the data came from and
that the published link was dead at time of use.** ⚠️ **And ask Harrison for a citable, live URL —
he is already an engaged correspondent.**

---

## 1-ORIG. The Read-Me itself — **NO licence statement** *(superseded by §1-FINAL)*

I read **all 23 pages** of `HECC Data Read-Me.pdf`. **There is no distribution statement, no
licence, no export-control marking, no citation requirement, and no "Distribution: Unclassified —
Unlimited" cover block.** The PDF has no NTRS cover sheet — it begins directly at the title.

The **only** access/contact language, Summary p.1, verbatim:

> *"The data sets contained in this archive are associated with the High Efficiency Centrifugal
> Compressor (HECC) in the Small Engine Components Compressor Test Facility, colloquially referred
> to as CE-18, at the NASA Glenn Research Center. **The archive is accessible at
> https://storage.googleapis.com/hecc-data/NASA-HECC-Data-Archive.zip.** The documentation contained
> herein provides context for the data hosted on the archive. The data sets and accompanying content
> in this document will be updated periodically as additional data is acquired and analyzed. The
> revision date of this document is indicated in the footer, and the revision updates are noted in
> the Revision History. **Contact Trey Harrison (herbert.harrison@nasa.gov) for inquiries related to
> the data set and documentation** or to be added to an email list to be notified of updates and
> additions to the archive."*

And §4.6 p.11: *"If further discrepancies are observed, please contact Trey Harrison at
herbert.harrison@nasa.gov to notify NASA of the issue."*

### Assessment — and its limits
- The Read-Me **asserts the archive is PUBLICLY accessible at an anonymous HTTPS URL** with no
  credential, click-through, or terms. It is a **US Government work** (NASA GRC authors, NASA TM),
  and US Government works are not subject to copyright in the US (17 U.S.C. §105).
- **No citation format is prescribed.** No "please cite as". The natural citation is the TM itself
  (NASA/TM-20240003692/REV1) plus the specific publication a number came from.
- ⚠️ **NOTHING here grants permission and nothing withholds it — the document is SILENT.** Publishing
  derived numbers is consistent with everything the document says, and consistent with the CLAUDE.md
  rule that our data is "from US Government sources only". But **silence is not a licence grant**,
  and I will not represent it as one.
- ⚠️ **The archive did NOT arrive from this URL.** Doc 37 records the URL as **HTTP 403, verified
  twice**; the email in doc 08 was sent precisely because it was dead. This copy came from NASA by
  private correspondence. **The Read-Me's claim of public accessibility is, as of doc 37, FALSE in
  fact.** That does not change the *intent* it documents (public release), but it does mean a reader
  cannot currently verify our numbers against the source. **The paper must say so.**

> **RECOMMENDATION:** the archive states an intent to be public and imposes no terms, so publishing
> derived numbers is defensible. But the one person who can confirm it has already replied to us
> once. **Ask Harrison directly, in one line, and get it in writing.** That converts a defensible
> inference into a fact, and costs one email to a correspondent who is already engaged.

---

## 2. ⭐ MEASUREMENT UNCERTAINTY

### 2a. The Read-Me states NO uncertainty for the archive's tabulated data — NONE, ANYWHERE

I read all 23 pages. **`HECC Data Read-Me.pdf` contains no uncertainty section, no error bars, and
no uncertainty statement for any tabulated channel.** It defers to the publications: §4.5 p.10
*"Further details on the tip clearance measurements are provided in Reference [7]"*; §6.2.1 p.14
*"Further details on the tip clearance variation in the vaned diffuser testing documented herein are
given by Braunscheidel et al. [4]"*; §7 p.17 *"A review of the vaneless diffuser performance is
provided by Harrison, McNichols and Blaha [3]."*

> **CONSEQUENCE:** the archive's CSVs inherit whatever band their source publication states. **There
> is no separate, larger "archive band" that would shrink our k-factor.** The feared
> finding-against-ourselves **does not materialise from the Read-Me.** ✅

### 2b. Braunscheidel's instrument chain — the ±0.16% is CORROBORATED and is the SOURCE's own

**Braunscheidel §4.2 p.6**, verbatim:

> *"Flow path (rakes and wall static) pressures are collected using a scanning pressure measurement
> system with an uncertainty of **± 0.07 percent of the transducers full scale**. This results in
> uncertainties for the **inlet pressure measurements of ± 0.011 psi**, and for **exit rakes
> ± 0.06 psi**. Temperature measurements are referenced to an isothermal reference block with an
> estimated uncertainty of **± 2.3 R for inlet conditions, and ± 2.5 R for stage exit measurements.**
> **Uncertainties were based on 2-sigma, 95 percent confidence level.**"*

> ⭐ **"2-sigma, 95 percent confidence level" is STATED VERBATIM.** So `4.6847 ± 0.0074` is
> unambiguously a **2σ** band, and `CURRENT-NUMBERS.md`'s *"measurement band (2σ)"* column is
> **correct for HECC**. **This is the ONLY machine in our set whose coverage factor the source
> actually states** — contrast `CURRENT-NUMBERS.md`'s own warning on Eckardt: *"the source NEVER
> STATES THE COVERAGE FACTOR. If it is 1-sigma, this machine is INSIDE its instrument and the sign
> split DIES."* **HECC's band has no such hole.** ✅

**And ±0.0074 is internally consistent with that chain** (arithmetic performed this session, shown
because it is a *check*, not a new claimed number): inlet 0.011/11 psia = 0.100%; exit
0.06/(4.68×11) = 0.117%; **linear sum ≈ 0.217%**, RSS ≈ 0.154%. **RSS × 4.68 = 0.0072 ≈ the stated
0.0074.** The stated band is consistent with an RSS of the stated transducer uncertainties at the
**11 psia** plenum. *(Note this only closes at 11 psia — further evidence the band belongs to the
suppressed-inlet test, §2b above.)*

### 2c. Mass flow: Braunscheidel is LOOSER than GT2023 — a real conflict

| source | config | ṁ band |
|---|---|---|
| **Braunscheidel Table 5 / §4.1 p.6** | **vaned** | **± 0.1 lbm/s** on 10.85 → **± 0.92%** |
| **GT2023-103128** (doc 37 §3) | **vaneless** | **± 0.78%** |

**Braunscheidel §4.1 p.6**, verbatim: *"Uncertainty for the orifice based mass flow measurement
system is estimated to be **± 0.1 lbm/s**, and day to day repeatability was observed to be
**± 0.05 lbm/s**. **No corrections for humidity were applied to any of the reported data.** The
relative humidity ranged from 40 to 75 percent."*

**These do not contradict** — different configs, different campaigns, and ±0.92% vs ±0.78% is a
modest tightening consistent with a later campaign. **Doc 37's ±0.55% PR / ±0.78% ṁ figures are
REFINED, not contradicted:** GT2023's ±0.55% PR (vaneless) is **3.5× looser** than Braunscheidel's
±0.158% (vaned). **Use ±0.16% for the VANED anchor and ±0.55% for any VANELESS comparison — they are
different instruments on different builds and must not be interchanged.**

### 2d. 🛑 THE ARCHIVE'S DATA IS **HUMIDITY-CORRECTED**; BRAUNSCHEIDEL'S IS **NOT**. THEY ARE NOT THE SAME NUMBERS.

- **Braunscheidel §4.1 p.6:** *"**No corrections for humidity were applied to any of the reported
  data.** The relative humidity ranged from 40 to 75 percent."* And §5.1 p.11: *"As noted, **the
  performance metrics were not humidity-corrected.**"*
- **Read-Me §4.4 p.9:** *"**Real gas properties with accounting for humidity were used** for
  calculation of any given performance metrics or corrected parameters. The calculations were
  conducted in REFPROP [8] according to the procedures given by Berdanier et al. [9] and Lou et al.
  [10]. In Fall 2024, ambiguities were identified in the measurement of water content via relative
  humidity for the HECC Vaned Diffuser Data Set (Section 6), which resulted in undesirable variations
  in corrected speed... weather data from the Cleveland Hopkins Airport... was used to determine the
  mass fraction of water in the atmospheric air at the time of each recording."*

> ### ⚠️ **OUR ANCHOR (Braunscheidel, un-humidity-corrected) AND THE ARCHIVE'S CSVs
> (humidity-corrected, REFPROP, airport weather) ARE DIFFERENT REDUCTIONS OF THE SAME RIG.**
> The Read-Me §4.4 p.10 hedges the impact: *"Ultimately, for users of the HECC Data Archive, **the
> performance metrics of the stage are unchanged, but the variation in performance along a speedline
> has been reduced**"* — and notes the correction *"primarily impacts the corrected speed
> calculations... Corrected mass flow rate and efficiency calculations are also impacted, though to a
> lesser degree."*
>
> **So NASA asserts stage metrics are "unchanged" — but the archive still supersedes Braunscheidel
> as the reduction of record.** ⚠️ **Do NOT mix a Braunscheidel-sourced anchor with archive-sourced
> map points in one figure without stating which reduction each came from.** And **if `4.6847` was
> taken from an archive CSV rather than Table 5 (§3b), then it is a HUMIDITY-CORRECTED number
> carrying a band (±0.0074) quoted from an UN-corrected reduction.** That needs resolving.

### 2e. TPR30 / ETA30 — **NO BAND IS STATED FOR EITHER. THEY ARE NOT SCOREABLE.**

- The Read-Me states no uncertainty at all (§2a).
- **Braunscheidel states bands ONLY for the Table 5 stage metrics** (PR ± 0.0074, η_tt ± 0.011,
  ṁ ± 0.1). **Table 5 has no impeller row. No band is given for any impeller-level quantity.**
- Worse, Braunscheidel **disowns the impeller-exit probe data for quantitative use**, §5.3.1 p.13,
  verbatim: *"**Due to the uncertainties in the cobra probe results, the probe measurements at
  Station 2.2 were only used for qualitative assessments; that is, their values were not used in
  detailed component performance analyses.**"*
- And §5.3.1 p.13: *"the probe pressures are **lower than expected** ... the pressure indicated by
  the probe center port provided an integrated (average) value that is **lower than the local p₀**,
  potentially due to the flow angle fluctuations and other unsteady effects."*
- The impeller is rated from **Station 2.4 total pressures + Station 3 total temperatures**
  (§5.3.1 p.13: *"The impeller performance is estimated using the Station 2.4 total pressure
  measurements and Station 3 total temperature measurements"*) — note **"estimated"**, and note the
  **temperature comes from the STAGE EXIT, not the impeller exit**.
- Station 2.4 carries its own uncorrected bias, §4.2.3 p.8: *"within a range of ± 10° the effect of
  incidence on the measured vane total pressure relative to the jet pressure is approximately
  **± 0.25 percent**. **No corrections to the vane pressure measurements were applied for this
  report.**"* — and *"the expected Mach numbers at the diffuser leading edge are > 0.75"*, i.e.
  **beyond the 0.75 calibration limit** (*"calibrated for Mach numbers from 0.3 to the calibration
  facility limit of 0.75"*). **The Station 2.4 instrument is being used outside its calibrated
  range — by our own rule, an error, not an extrapolation.**

> ## 🛑 VERDICT ON TPR30 / ETA30: **NOT SCOREABLE AS A FALSIFICATION TARGET.**
> - **No stated band** in the Read-Me or Braunscheidel → by `01-uncertainty.md` rule 2 logic (a
>   band we derive can never buy a pass), a channel with **no** band can neither pass nor fail.
> - **ETA30 does not exist in the vaneless BLM data at all** (rakes failed, §4d).
> - **TPR30's own instrument is uncalibrated at its operating Mach and uncorrected for incidence.**
> - **TPR30 is rated at r₃/r₂ = 1.072**, a third station — doc 37 §5.1's objection stands.
>
> **They are usable for DIAGNOSIS and for the vaned-vs-vaneless DIFFERENTIAL (E-R9's actual prize),
> which is what doc 37 §6 proposes. They are NOT usable to falsify.** Doc 37's rule — *"PR: STATED.
> USABLE. η: STATED but ±5–10%. DO NOT VALIDATE EFFICIENCY AGAINST IT"* — extends here: **impeller
> channels have NO stated band and must not be scored at all.**

---

## 5. ⭐⭐⭐ WHAT THE 2024 REVIEW REPORTS — **NASA'S OWN 3D RANS MISSES THIS MACHINE BY +1.90%. WE MISS BY +1.94%.**

*(Robles Vega et al. Parts 1 & 2, GT2024-125128 / GT2024-125360, read in full this session.)*

### 5a. 🛑 THE NUMBER THAT REFRAMES THE PAPER

**Part 1, TABLE 3, p.6** — *"1-D PERFORMANCE PARAMETER AT THE DESIGN POINT FOR BOTH EXPERIMENTAL
DATA AND AS-MANUFACTURED SIMULATIONS"* (vaneless config):

| Parameter | Experiment | CFD | Percent Error, % |
|---|---|---|---|
| Inlet Corrected Flow Rate, lbm/sec | 11.05 | 10.99 | **−0.55** |
| Impeller Exit TPR | 5.091 | 5.115 | **+0.46** |
| **Stage TPR** | **4.544** | **4.631** | ⭐ **+1.90** |
| Stage TTR | 1.637 | 1.648 | **+0.69** |
| Stage Efficiency, % | 83.81 | 84.09 | **+0.33** |

**Part 1, p.6**, verbatim: *"the stage total pressure ratio from the simulations is **higher by 1.90
percent difference** which indicates **higher losses occurred in the experiment vaneless diffuser than
were predicted by the simulation.**"*

> ## ⭐ NASA'S CONVERGED 3D RANS, ON THE AS-BUILT GEOMETRY, OVER-PREDICTS STAGE PR BY **+1.90%**.
> ## OUR 1D MEANLINE OVER-PREDICTS BY **+1.94%** (`CURRENT-NUMBERS.md` §1).
> ## **SAME SIGN. SAME ORDER. ~0.15 pp APART.**
>
> ⚠️ **NOT LIKE-FOR-LIKE and must not be sold as such:** NASA's +1.90% is the **VANELESS** stage vs
> its own CFD; our +1.94% is the **VANED** stage vs Braunscheidel. Different builds, different
> measurands, different reductions. **But the comparison cannot be waved away either.**
>
> **This is a serious problem for the word "FALSIFIED."** The paper's headline is that a 1D meanline
> model is falsified at 12.3× the instrument band. **NASA's own state-of-the-art 3D RANS, run by the
> people who own the rig, on the geometry they actually built, lands at essentially the same error
> with the same sign.** A 1D method performing at the level of the best available 3D tool is not
> obviously a falsified model — it is a model that has hit **the machine's shared, unexplained
> residual**. **This must be in the paper. It is the most important context we have acquired.**

**Their own self-assessment, Part 1, p.11, Conclusions**, verbatim: *"The prediction of the stage
efficiency was less accurate, **as is typical for numerical models of turbomachinery**, but considered
well within the bounds of acceptable for the uses of the numerical model in the present work."*

### 5b. 🛑🛑 **NASA STATES THE DESIGN-INTENT GEOMETRY INFLATES STAGE PR BY ~0.1 (≈2.2%). OUR ERROR IS +1.94%.**

**Part 2, §3.2, p.4**, verbatim:

> *"It can be immediately observed that **the Design-Intent simulations are substantially greater in
> stage TPR, stage TTR, and stage efficiency relative to the As-Manufactured results.** At the design
> point (11 lbm/sec) **the Design-Intent stage pressure ratio and stage efficiency are approximately
> 0.1 and 1% higher than the As-Manufactured**, respectively."*

**0.1 on a stage PR of ≈4.54 is ≈ +2.2%.** *(Arithmetic on their stated numbers.)*

> ## 🛑 **WE MODEL THE DESIGN-INTENT GEOMETRY (§6-II). NASA SAYS THAT ALONE IS WORTH ≈ +2.2% OF STAGE PR.**
> ## **OUR ENTIRE HECC ERROR IS +1.94%.**
>
> **The paper's headline discrepancy is the same size as a geometry error NASA has already
> quantified, in print, in the direction that explains it.** Combined with the 11 psia Reynolds
> mismatch (§2b, ≈ −1.03%), **the two known bookkeeping errors together are LARGER than the residual
> being reported as a falsification.**
>
> ⚠️ **These are NASA's CFD deltas on the VANELESS build, not measured deltas on our VANED case, and
> they do not simply add.** **Nothing is concluded here.** What IS established: **the +1.94% cannot be
> attributed to loss-model physics until the geometry and inlet-pressure errors are removed.** Until
> then the falsification is **not safe**, and `02-experiment-register.md`'s *"the falsification anchor
> for everything else"* rests on it.

**Part 2, §6 Conclusion, p.13**, verbatim — the sentence to quote in the paper:

> *"**The ultimate finding from this work is that the Design-Intent HECC impeller geometry is not the
> same as the physical hardware that was built and tested at the NASA Glenn Research Center. The
> differences between the published geometry and the physical hardware are likely major contributors
> to the consistent differences in performance and aerodynamics observed between numerical models of
> the HECC and those measured in the experiment.** Additional simulations by the community are
> recommended to verify the findings of the present work..."*

**And Part 1, p.2**, on the long-standing record — verbatim, and it names OUR §2b finding independently:

> *"A primary cause of the observed differences between the numerically calculated and measured
> performance of HECC has remained difficult to pinpoint. While predictive numerical simulations often
> fall short of the desired accuracy for capturing the performance of centrifugal compressors,
> **post-test CFD conducted with the advantage of hindsight also tended to OVERESTIMATE the total
> pressure ratio and efficiency of the HECC vaned-diffuser configuration.** Unexpected
> impeller-diffuser interactions..., **Reynolds number effects from running the experiment at
> less-than-atmospheric inlet total pressure**, and possible misalignment of the diffuser splitter vane
> have all been proposed as contributors..., but **each only accounts for a portion** of the observed
> differences."*

> ⭐ **"Post-test CFD ... tended to OVERESTIMATE the total pressure ratio ... of the HECC VANED-diffuser
> configuration."** That is **our** configuration and **our** sign. **Everyone who models this machine
> over-predicts its pressure ratio.** Our +1.94% is not a discovery about our loss set — it is the
> HECC family resemblance.
>
> ⭐ **And NASA names "Reynolds number effects from running the experiment at less-than-atmospheric
> inlet total pressure" as a KNOWN contributor** — independently confirming §2b, which I found from
> Braunscheidel before reading this paper. **Two independent sources, same conclusion.**

**NASA's CFD makes the SAME inlet mistake we do:** Part 1 §4.3 p.4 / Part 2 §3.1.2 p.3 — the
simulations used **14.7 psi and 518.7 °R** inlet total conditions, i.e. **standard day, not the rig's
suppressed inlet.** *(Which is why their +1.90% and our +1.94% may share a cause.)*

### 5c. Part 2's decomposition of the geometry deficit (all at 11 lbm/s)

| geometric difference | ΔTPR | % of the DI-vs-AM TPR deficit | cite |
|---|---|---|---|
| Fillets (absent in Design-Intent) | 0.0196 | **7.96%** | Part 2 §5.1 p.9, Fig. 15 |
| Reduced TE radius | 0.0245 | **18.34%** | Part 2 §5.2 p.10, Fig. 17 |
| **Splitter differences** | **0.0614** | ⭐ **45.96%** | Part 2 §5.3 p.10, Fig. 19 |
| Main blade differences | 0.033 | **24.70%** | Part 2 §5.4 p.11, Fig. 21 |
| **Coupling — UNACCOUNTED** | — | 🛑 **29.34%** | Part 2 p.12, Fig. 24 |

**Part 2, p.12**, verbatim: *"Even though these were included and as a sum of both simulations they do
not add up to the drop observed in the As-Manufactured geometry (Figure 24). Rather, **29% of the
pressurization loss is still unaccounted for.**"* And: *"**None of the geometric differences by
themselves account for the full drop** ... Rather it's the **cumulative impact of one geometric
difference interacting with another** that result in the drop."*

**Quantified geometry deltas** *(these SUPERSEDE Read-Me Table 3's summary — Part 2 measured them)*:
- **TE radius**, Part 2 §4.2 p.7: *"on average, the TE Radius of the Design-Intent main-blade is
  approximately **0.014"** greater than the As-Manufactured, and **0.016"** greater in the splitter."*
- **Splitter LE**, Part 2 §4.3 p.7: *"The Design-Intent splitter geometry has a **significant bow** in
  its leading edge, while the As-Manufactured splitter geometry has a **straight** leading edge... the
  largest difference in the splitter leading edge location was found to be approximately **0.075-in.
  For context, the thickness of the splitter leading edge is also approximately 0.075-in.**"*
  ⚠️ **They state the LE metal angle changes but NEVER give the delta in degrees.** No number exists.
- **Main blade thickness**, Part 2 §4.4 p.8: *"The As-Manufactured impeller main blade is
  **significantly thicker**... the thickness difference **mainly occurs on the pressure side**."*
  ⚠️ **No thickness delta in inches is stated anywhere.**
- **Mechanism**, Part 2 §5.5 p.11: *"**a positive incidence on the splitter in the As-Manufactured
  geometry is the most notable driver of performance deficit**"* and *"The reduction of the trailing
  edge radius reduces the total amount of work done by the machine and the pressure rise across the
  impeller, **but it does not impact the efficiency**."*

> ⚠️ **DIRECT HIT ON `data/coefficients.md:407–408`.** Our TE blockage uses **Design-Intent** blade
> thicknesses from Medic Appendix C. Part 2 says the As-Manufactured main blade is *"significantly
> thicker"* — **so our blockage is biased LOW**, and the *"blade thickness"* lever
> `coefficients.md:408` documents as a *">5× lever"* is being pulled on the wrong geometry.
> **Blockage, splitter LE metal angle (our slip/incidence input), and r₂ are ALL Design-Intent.**

**The asymmetry that licenses NASA's conclusion — Part 1, p.2**, verbatim: *"The greatest documented
deviation of the **fabricated impeller from the solid model** occurred at the trailing edge of a main
blade and splitter blade pair with differences of **0.0021-in and 0.0033-in**... At all other directly
compared points, the fabricated impeller was within the **0.002-in single sided tolerance**."*
**CAD↔hardware agree to ~0.002–0.003 in; Design-Intent↔CAD disagree by 0.014–0.075 in — an order of
magnitude larger. The Design-Intent geometry, not the manufacturing, is the outlier.**

### 5d. Vaneless design point — corroborates doc 37, refines the numbers

**Part 1 §3 p.3 / Part 2 §2 p.2**, verbatim: *"The design rotational speed of the impeller is
**21,789-rpm** at standard day conditions. At 100% corrected speed and the design mass flow rate of
**11-lbm/s**, the vaneless stage and impeller provide total pressure ratios of **4.54 and 5.11**,
respectively. Additionally, at the design point the **flow coefficient (φ) is 0.044** and the
**loading coefficient (ψ) is 0.79**. The machine Mach number ... is approximately **1.45** at design
speed, and the **tip relative Mach Number is between 0.8 and 0.9** at all recorded points on the 100%
characteristic. The design intent tip clearance is **0.012-in** at the impeller trailing edge, or
**2.0% of the trailing edge blade height**."*

⭐ **The impeller-only vaneless TPR is 5.11 — PUBLISHED IN TEXT.** Doc 37 §5.2 said *"The
impeller-only vaneless PR (≈ 5.1) is currently only readable **from a PLOT**."* **It is now a
published number, and the archive CSV carries it per-reading as `TPR30`.** Doc 37's obstacle #2 is
**removed**.

⚠️ **But note the CONFLICTS with doc 37 / Read-Me §5.2:** vaneless stage PR is **4.54** here and
**4.544** in Part 1 Table 3, vs **4.55** in Read-Me §5.2. And **ψ = 0.79** here vs **0.81** measured
on the vaned build (Braunscheidel Table 5). **φ = 0.044** here vs `CURRENT-NUMBERS`-adjacent
**0.0558** in `docs/ASSUMPTIONS-AND-CORRELATIONS.md`'s Aungier range check — **different φ
definitions; do NOT interchange.**

**Part 1, Table 1, p.2** — *"DESIGN TARGET AND MEASURED DATA FOR HECC VANED DIFFUSER STAGE [1]"* —
independently republishes our anchor **as MEASURED**, third corroboration of §3b:

| Parameter | Target | **Measured** | Difference |
|---|---|---|---|
| **Stage Pressure Ratio** | 4.0–5.0 | ⭐ **4.68** | – |
| Polytropic Efficiency, % | >88% | **85.5** | −2.5 |
| Exit Mass Flow Rate, lbm/sec | 2.6–3.1 | 3.0 | – |
| Loading Coefficient, ΔH0/U₂² | 0.6–0.7 | **0.81** | +0.11 |
| Exit Swirl Angle, deg | 15° | 34.3° | 19.3° |
| Surge Margin, % | 13% | 7.5% | −5.5% |

**The column is headed "Measured". 4.68 sits in it. That is now THREE independent NASA documents
(Braunscheidel Table 5; Read-Me §5.2 "delivers"; Robles Vega Part 1 Table 1) placing 4.68 on the
measured side.** ✅

### 5e. More on uncertainty — the 2024 Review states NO band on PR or η

**Part 1, §3, p.3** — the **entire** uncertainty content of both papers, verbatim:

> *"Steady pressure measurements within the primary flow path were recorded with Netscanner 9816
> 15-psid or 50-psid modules with **uncertainties of 0.15%**. The mass flow rate was calculated with an
> ASME standard orifice plate to within **1% uncertainty** at all operating conditions. The orifice
> plate pressures were measured with Druck UNIK 5000 pressure transducers which have an uncertainty of
> **0.04%**. Temperatures are quantified to within **4 °F** using K-type thermocouples connected
> Scanivalve DTS 4050 units. Rotational speed was maintained within **0.013%** of the desired setpoint."*

> ### **NO COVERAGE FACTOR IS STATED. NO BAND ON PR, η, OR TIP CLEARANCE. NO ERROR BARS ON ANY FIGURE.**
> **These are instrument-level primitives, not derived-quantity bands.**
>
> ✅ **THE FEARED FINDING-AGAINST-OURSELVES DOES NOT MATERIALISE.** The 2024 Review states **no** band
> on PR — so it **cannot** state a LARGER one, and our k-factor is **not** shrunk by it. **Braunscheidel
> Table 5's ±0.0074 (2σ, stated) remains the only PR band any source gives for HECC, and it stands.**
>
> ⚠️ **But the 2024 numbers are LOOSER than Braunscheidel's where they overlap** — ṁ **1%** (2024) vs
> **±0.1 lbm/s ≈ 0.92%** (Braunscheidel); pressure modules **0.15%** (2024) vs **0.07% of FS**
> (Braunscheidel). **Different campaigns/hardware. Do not mix.** And the **4 °F** thermocouple band is
> **not propagated by anyone** — on a stage TTR of 1.637 (Part 1 Table 3) it is material to efficiency,
> which is further reason η stays unscoreable (doc 37 §3).

### 5f. Documented issues and caveats — Part 1/2

1. ⭐ **Impeller-exit TT rakes FAILED** — Part 1 §5.1 p.5, verbatim: *"**The total temperature rakes at
   the impeller exit failed early in the experimental test campaign**, so the comparisons at Station 3
   in the present work are limited to total pressure."* **Third independent confirmation of §4d.**
   *(Note: Part 1 says "failed early in the campaign"; Read-Me §7.2.2 says "failed before reaching high
   speeds". Compatible, slightly different emphasis.)*
2. **Seal leakage — deliberately EXCLUDED, with test-based justification.** Part 1 p.4, verbatim: *"the
   experimental results in [3] showed **minimal changes to the Stage TPR** across the five speedlines...
   when the lab seal differential pressure was set to 0.5psid and compared to 0.0psid. Thus, the
   incurred cost in model complexity from either meshing the leakage path or running a 1D leakage model
   were **deemed unnecessary**."* ✅ **This licenses us to ignore backface leakage on HECC too — a NASA
   test-backed justification, and it corroborates Read-Me §7.3.2 p.20 ("From 0.0 psid to 0.5 psid, the
   labyrinth seal bleed has a negligible impact on... total pressure ratio... and efficiency").**
3. **Tip clearance in CFD is the NOMINAL value, uniform** — Part 1 §4.3 p.4: *"The impeller tip
   clearance was specified as a **uniform value of 12mils**."* Part 2 p.3: *"A **constant** tip clearance
   of 0.012-in was used."* **NASA's own CFD uses uniform 12 mil despite owning the eccentricity data
   (§4a). So our uniform-12-mil model is doing exactly what NASA's does — defensible, but both inherit
   the same max-vs-mean bias.**
4. **Choke not reached experimentally** — Part 2 §3.2 p.4, verbatim: *"**A comparison of the choke flow
   rate against the experiment cannot be made.** Harrison et. al. [9] notes that the maximum mass flow
   rate in the experiment was **limited by the throttle rather than inducer choke.** As such, the
   experiment was able to **approach** the choke mass flow rate at 100% corrected speed but **did not
   reach it**."* ⭐ **INDEPENDENTLY CONFIRMS doc 37 §4 / E-R6, and confirms doc 37's own caution that a
   quantitative choke comparison must NOT be made. Our +10.7% choke error is scored against a number
   that does not exist.**
5. **Adiabatic walls in CFD** (Part 1 §4.2 p.4); **humidity never mentioned** in either paper.
6. **Spanwise profile shape DISAGREES even when magnitude agrees** — Part 1 §5.2 p.7: *"the shape of the
   experimental profile is **biased towards the hub** while the model shows a bias **towards the tip**.
   Thus, the 2-D profile predictions... agree well in terms of magnitude but have an **opposite trend**
   in regard to the bias of the shape."*
7. Mass- vs area-averaging: *"minimal differences in TPR"* (Part 1 pp.5–6, Fig. 6); mass averaging used.

### 5g. ⭐ LICENSING — the papers are ASME-COPYRIGHT, but they RE-STATE that the DATA is open

- **Part 1 (GT2024-125128):** *"**© 2024 by ASME**"* in the footer of **every page**, pp.1–12.
- **Part 2 (GT2024-125360):** ⚠️ **NO copyright line on any of its 14 pages** — almost certainly a
  typesetting omission, **not** a rights waiver. Treat as ASME-copyright.
- **Neither is a pure US-Government work** — **four of six authors are AeroDynamic Solutions Inc**
  (San Ramon, CA), a private company; only Harrison and Nguyen-Huynh are NASA GRC.
- ⭐ **BUT — Part 1, p.3**, verbatim: *"**All experimental aerodynamic data contained herein have been
  made available on the HECC Data Archive at
  https://storage.googleapis.com/hecc-data/NASA-HECC-Data-Archive.zip [3].**"*

> ### THIS IS THE BEST LICENSING EVIDENCE WE HAVE, AND IT IS BETTER THAN THE READ-ME'S.
> **An ASME-published, peer-reviewed paper states in print that the experimental data has "been made
> available" at a public anonymous URL.** That is a **published declaration of open release of the
> DATA**, independent of the Read-Me, from NASA-affiliated authors.
>
> **Distinguish sharply:**
> - **The DATA** (what our paper publishes derived numbers from) — **declared publicly available, in
>   print, twice (Read-Me Summary + Part 1 p.3). No terms, no restrictions, no export control.**
> - **The PAPERS' text/figures** — **ASME copyright.** Quoting is normal scholarly fair use;
>   **reproducing their figures requires ASME permission.**
>
> ✅ **Publishing numbers DERIVED FROM THE DATA is well supported. Reproducing Part 1/Part 2 FIGURES is
> NOT — get ASME permission or redraw from the CSVs.**

---

## 5h. HARRISON PART 3 (GT2024-121641) + GT2023-103128 — tip clearance, and doc 37's uncertainty CONFIRMED IN SITU

**⭐ GT2023-103128 IS in the archive** (as `Harrison et al. - 2023 - NASA Small Engine Components
Compressor Test Facil.pdf`). **Doc 37's uncertainty quotes are now READ IN PLACE, not second-hand.**

**GT2023-103128, §5, p.8**, verbatim: *"At all rotational speeds, the characteristics for each
configuration overlay almost exactly and are within the uncertainty of the measurements. **The
uncertainty in total pressure ratio and mass flow rate are less than 0.55% and 0.78%, respectively,
at all points.**"*

**p.9**, verbatim: *"At 100% corrected speed, the relative uncertainty in efficiency is between
**5.3% and 6.2%**, though at off-design the uncertainty values approach nearly **10%**. The large
values of uncertainty for efficiency are typical when using real gas properties using the approach
given by Lou et al. [33]... Despite the relatively large values of relative uncertainty, the
repeatability of the pressure and temperature measurements... gives confidence that the reported
values are representative of the flow field."*

**p.9 on TTR:** *"although the **maximum uncertainty in TTR is less than 1%**..."*

> ✅ **DOC 37 §3 IS VERBATIM-ACCURATE.** Every figure it quotes is confirmed in the source.
> 🛑 **BUT — NO COVERAGE FACTOR IS STATED IN GT2023-103128 OR PART 3.** Method cited by reference
> only (Lou, Fabian & Key 2014 + REFPROP). **So the vaneless ±0.55% band has the SAME hole
> `CURRENT-NUMBERS.md` already flags on Eckardt** — *"the source NEVER STATES THE COVERAGE FACTOR."*
> **Doc 37 §3's claim that a HECC-vaneless case "CAN legitimately PASS OR FAIL" needs qualifying: the
> band is STATED, but its coverage factor is NOT — unlike Braunscheidel's explicit "2-sigma, 95
> percent confidence level."** ⚠️ **Only the VANED anchor has a fully-specified band. E-R9 must
> account for this.**
>
> ⚠️ **And ṁ: Part 3's "1%" is the ORIFICE INSTRUMENT uncertainty; GT2023's "0.78%" is the PROPAGATED
> band on CORRECTED mass flow. Different quantities — quote 0.78% as *corrected* ṁ.**

### Tip clearance — Part 3 is the definitive source, and it CONFIRMS the four clearances

**Part 3, §2, p.4**, verbatim: *"the impeller exit tip clearance is controlled to a precision of
**0.0005"** at all recorded operating conditions... Four different tip clearance conditions were
tested: **0.012-in (design tip clearance), 0.018-in, 0.024-in, and 0.030-in**. These values
correspond to clearance ratios of **2.0%, 3.0%, 3.9%, and 4.9%**, respectively, based on the impeller
exit blade height."* ✅ **Matches Read-Me §7.4 p.20 exactly.**

**Sensitivity — Part 3 §3 p.5**, verbatim: *"At the design operating point of 11-lbm/s, a **1.5-point
drop in efficiency** was observed from the design tip clearance to the largest tip clearance condition
of 4.9%."* And **p.4**: *"nearly a **3% decrement in total pressure ratio** throughout most of the 100%
characteristic"* (2.0% → 3.0% TCR). And **p.6**: *"The penalty to the total pressure ratio increases
**linearly** with increasing tip clearance ratio... the lowest value for the coefficient of
determination is **0.95**."* / *"The impeller efficiency drop is **nearly exactly linear**... lowest
coefficient of determination... is **0.999**."*
⚠️ **The sensitivity `k` (Part 3 Eq. 4, `−ΔB = k·ΔCR`) is reported GRAPHICALLY ONLY — no numeric k is
printed. Getting it requires digitizing Figs. 6/7 or the archive. DO NOT quote a k.**

⭐ **External calibration, Part 3 p.6:** *"Figure 7 also includes lines indicating typical high and low
values for the sensitivity of centrifugal compressor stage efficiency to the tip clearance ratio as
determined by Lou et al. [16]. The high and low slopes were determined by analyzing **10 centrifugal
compressors in the open literature**, and **results from the present analysis fit well within the
range given by Lou et al.**"* — **a ready-made, published sanity check for OUR clearance loss model.**

### 🛑🛑 **PART 3 CONTRADICTS MY §4a READING OF THE ECCENTRICITY CONVENTION — FLAG LOUDLY**

**Part 3, §2, p.3**, verbatim: *"It should be noted that by their nature **rub probes inherently record
the SMALLEST tip clearance gap at a given location**, whereas the capacitance probes record a gap
measurement for each individual blade."* And: *"**The provided values for eccentricity are relative to
the value recorded by the capacitance probe** at each meridional location. While the eccentricity is
not negligible (**nearly 0.005-in**), the authors would consider it small... The impeller trailing edge
radius is **8.5-in**, and thus the change in tip clearance around the circumference of the stage is less
than **0.03%** of the stage diameter. Furthermore, **the circumferential variation in tip clearance is
less than 0.9% of the 0.609-in impeller exit blade height**..."*

> ### ⚠️ **TWO ARCHIVE DOCUMENTS DESCRIBE THE CLEARANCE CONVENTION DIFFERENTLY.**
> - **Read-Me §6.2.1 p.14 (verbatim, §4a):** `TCEX1` is *"0.003 in. LESS than the MAXIMUM clearance"*;
>   `TCEXSET` = the **maximum** around the circumference. **The CSV confirms the +3.000 mil offset
>   exactly (§2f).** ✅ **This is unambiguous and it governs the ARCHIVE CHANNELS.**
> - **Part 3 p.3:** eccentricity is **signed both ways** (Fig. 2 rub-probe values ≈ **−2.9 to +2.1
>   thousandths**), **relative to the capacitance probe**, total spread *"nearly 0.005-in"*.
> - **Braunscheidel §3.1 p.5 (I read this):** *"**The tip clearance value used to establish test
>   conditions, and for tabulating results, was the MAXIMUM value at the impeller trailing edge.**"*
>   ✅ **Braunscheidel AGREES with the Read-Me: the tabulated value is the MAXIMUM.**
>
> **2 of 3 sources (Read-Me §6.2.1 + Braunscheidel §3.1) say the reported clearance is the
> CIRCUMFERENTIAL MAXIMUM. That is the reading I keep.** But **Part 3's framing is different and its
> sign convention does not obviously reconcile.**
>
> 🛑 **RETRACTING my §4a overreach:** I wrote that the mean *"lies somewhere below 12 mil"* and that
> our clearance loss is *"plausibly biased HIGH"*. **Part 3 says the circumferential variation is
> "less than 0.9% of the 0.609-in blade height" ≈ 0.0055 in TOTAL SPREAD, and calls it "small
> relative to... the scope of the investigation."** **The bias is real but SMALL, and NASA's own CFD
> uses uniform 12 mil anyway** (Robles Vega Part 1 §4.3 p.4). **Our uniform-12-mil model does exactly
> what NASA's does. This is DEFENSIBLE and is NOT a priority defect.** ✅
> **Answer to the inventory's worry: a "12 mil" vaned line is NOT "really ~9 mil". It is 12 mil max,
> ~0.005 in spread. Clearance-sensitive comparisons are NOT materially off.**

### 🛑 A CONFOUND BAKED INTO THE ENTIRE CLEARANCE SWEEP — Part 3, §2, p.3–4, verbatim:

> *"The tip clearance gap is manipulated and actively controlled with a precision stepper motor that
> **axially traverses the impeller**... **Axial translation of the impeller results in a VARIABLE
> FORWARD FACING STEP between the vaneless diffuser hub surface and the impeller hub at the trailing
> edge.** As is typical of centrifugal compressor tip clearance studies, **the presence of the step is
> noted but the impact of the step is NOT CONSIDERED.**"*

**Every clearance point also changes a hub step, and nobody separated the two.** *(Braunscheidel §3.2
p.5 independently: *"an aft facing step of approximately 0.003 in. exists for 50 percent of the
impeller exit circumference at the design point"*.)* **If we ever validate a clearance sensitivity,
this confound is in the data and must be stated.**

### Part 3 / GT2023 CFD-vs-test — over-prediction again, direction consistent

**Part 3, §5, p.8**, verbatim: *"The numerical model accurately captured the shift in the design speed
characteristic due to the increasing tip clearance... **The model tended to OVERPREDICT the impeller
TPR for each case**, though the magnitude of the over prediction decreased at the high flow side...
Most importantly, the decrement in total pressure ratio as a result of increasing tip clearance was
accurately captured."* ⚠️ **No error magnitude is printed — no %, no RMS, no table. Do not quote one.**

> ⭐ **THIRD independent statement that NASA's own CFD OVER-PREDICTS this machine's pressure ratio**
> (with Robles Vega Part 1 Table 3's +1.90% and Part 1 p.2's *"post-test CFD... tended to
> overestimate"*). **Our +1.94% has the same sign as every 3D model NASA has run.**

### ⭐⭐ THE QUOTE THAT SHOULD OPEN OUR PAPER'S DISCUSSION — GT2023-103128, pp.1–2, verbatim:

> *"**Traditional design techniques based on meanline or two-dimensional methods rely heavily on
> empirical models** and are closely guarded by the organizations that own them. **Moreover, these
> traditional models are often UNRELIABLE when extended beyond the bounds of the experimental
> correlations on which they are based.** Modern 3D numerical simulations are commonly developed with
> publicly available turbulence models and enable a much greater level of insight into the centrifugal
> compressor flow field. **However, extensive research in the public domain has shown that performance
> prediction of centrifugal compressors with these advanced techniques IS UNRELIABLE, as well.** In
> fact, **existing experimental data as well as extreme care are necessary** to accurately capture the
> centrifugal compressor flow field, and these prerequisites **usually render true prediction and
> design with 3-D simulations unrealistic** [1,2]."*

> **NASA, in print, says BOTH meanline AND 3-D CFD are unreliable for this class of machine — and
> names "extended beyond the bounds of the experimental correlations on which they are based" as the
> meanline failure mode. That is EXACTLY our Aungier `PR ≤ 3.5` finding (`docs/ASSUMPTIONS-AND-
> CORRELATIONS.md` C1), stated independently by the machine's owners.** ⭐ **This is powerful
> third-party corroboration of the paper's central thesis — and it should be cited.**

### 5i. Corroborations and conflicts from GT2023-103128 / Part 3

✅ **DESIGN INTENT = 4.85, CONFIRMED INDEPENDENTLY.** GT2023-103128, §4, p.6, verbatim: *"**The final
design intent performance included a stage pressure ratio of 4.85, inlet corrected mass flow rate of
11.2-lbm/s, loading coefficient of 0.79, and polytropic stage efficiency of 88.8%.** Because **the
vaned diffuser configuration did not meet the aggressive performance benchmarks** targeted in the
design effort, the vaneless diffuser configuration was developed..."*
> ⭐ **This matches Braunscheidel Table 5's design-intent column EXACTLY (4.85 / 11.2 / 0.7905 /
> 0.888). FOURTH confirmation that 4.85 = intent and 4.68 = measurement. §3b is airtight.**

✅ **Vaneless design point, Part 3 §2 p.3:** *"The design point of the vaneless diffuser configuration
is **21,789-rpm and 11-lbm/s** at standard day conditions. At design point, the machine provides a
stage total pressure ratio (**TPR) of 4.55**, inlet flow coefficient of **0.044**, and loading
coefficient of **0.78**."* **Doc 37's 11 lbm/s / 4.55 CONFIRMED.**
⚠️ **But ψ: 0.78 (Part 3) vs 0.79 (Robles Vega Part 1) vs 0.79 (GT2023 design intent) vs 0.81
(Braunscheidel, measured vaned). And stage TPR: 4.55 (Part 3, Read-Me) vs 4.54 (Robles Vega Part 1)
vs 4.544 (Part 1 Table 3). Small, but they are DIFFERENT NUMBERS in DIFFERENT PAPERS. Quote the
source with the number.**

🛑 **83.8% / 82.6% NOT FOUND in GT2023-103128 or Part 3.** Those come **only** from **Read-Me §5.2**
(which I read verbatim, §3b). GT2023 reports stage efficiency **graphically only** (Fig. 11).
**Doc 37 attributes them to the users guide — correct. Do not attribute them to GT2023.**

🛑 **BLM RAN 0.3–0.4% BELOW INTENDED CORRECTED SPEED.** GT2023-103128, §5, p.9, verbatim: *"The
difference in the measured TTR is partially due to the incorporation of real time humidity corrections
between the BLM and BLP tests. **Post-test humidity corrections for the BLM configurations resulted in
a consistent undershoot of the intended corrected speed by 0.3-0.4%.** As such, slightly lower
corrected speeds resulting in less work input account for a portion of the reduction in TTR..."*
> ### ⚠️ **THIS PARTLY EXPLAINS THE 1.2-POINT BLM/BLP SPREAD — AND IT IS *NOT* PURELY HEAT TRANSFER.**
> **Doc 37 §3 says the 1.2-point spread is *"attributed to HEAT TRANSFER"*** — true, that IS what
> **Read-Me §5.2** says (*"implies a notable effect from heat transfer"*). **But GT2023-103128 §5 p.9
> attributes "a portion" of it to a 0.3–0.4% CORRECTED-SPEED UNDERSHOOT from humidity correction.**
> **Two archive documents give two different causes for the same spread.** ⭐ **Doc 37's heat-transfer
> attribution is INCOMPLETE — it should record both.** The Read-Me is the later document (March 2025)
> and says *"heat transfer"*; GT2023 (2023) says *"partially... humidity"*. **Neither is wrong; the
> spread is confounded. This REINFORCES doc 37's conclusion — DO NOT VALIDATE EFFICIENCY.**

✅ **Backsweep — GT2023-103128, Table 1, p.6 says 30°.** With **Read-Me Table 3 (30°)** that is **TWO
archive sources at 30°**, against **Braunscheidel §2.2 (32–42°)** and **our 36.0°**. **§6-III's
conflict is now 2-vs-1 against us. It must be resolved from the As-Manufactured coordinates.**
⚠️ **Robles Vega Parts 1 & 2 state NO backsweep angle at all** — only *"high loading/low backsweep"*.

✅ **Impeller vs stage, GT2023 p.10:** *"the impeller total pressure is approximately **10% greater**
than that of the impeller and vaneless diffuser together at the same corrected speeds and mass flow
rates."* *(Consistent with 5.11 vs 4.54.)*

🛑 **PLENUM PRESSURE IS NOT STATED in GT2023-103128 or Part 3** (all 24 pages searched by the
reviewing agent). **The VANELESS campaign's inlet pressure is UNKNOWN from the publications.**
**This does NOT weaken §2b/§2f — those concern the VANED build, where Braunscheidel states 11 psia
AND the archive `P00` channel measures 10.3–10.9 psia.** ⚠️ **But for any future vaneless work, take
`P00` from the archive per reading. Do NOT infer 14.7 psia from "standard day conditions" — that
phrase defines the DESIGN POINT, not the running condition.**

🛑 **GT2023, §7 p.11**, verbatim: *"It should be noted, however, that **the blade sections from the
design report do not include the fillets on the impeller, diffuser, or exit guide vanes.** Work is
ongoing to provide updated blade sections including fillets on all components."*
> **Our geometry comes from Medic's design report → NO FILLETS. Robles Vega Part 2 §5.1 puts fillets
> at 7.96% of the DI-vs-AM TPR deficit. Another Design-Intent artefact in our inputs (§6-II).**

🛑 **Survey points use DIFFERENT instrumentation than the map** — Part 3, §4, p.6, verbatim: *"the
differences in efficiency between the survey points and the standard speedline points is due to the
**removal of two of the impeller total pressure rakes to install the survey probes in their place**.
The calculation of total pressure ratio, and thereby efficiency, **slightly differs** because of the
change in instrumentation when the survey probes are installed."* **Survey rows and speedline rows in
the archive are NOT the same measurand. Do not mix them.**

⚠️ **Seal leakage — an OPEN HOLE.** GT2023 p.4: *"the auxiliary air supply is used in conjunction with
a labyrinth seal to maintain the desired flowrate through the leakage path at the backface of the
impeller."* **No leakage flow rate, no bookkeeping of it in ṁ or η, no uncertainty on it, in either
paper.** The orifice plate is upstream. **How backface leakage enters/exits the reported ṁ is NOT
STATED.** ✅ *Mitigating:* Robles Vega Part 1 p.4 and Read-Me §7.3.2 p.20 both report the 0.0-vs-0.5
psid seal setting has **negligible** effect on stage TPR and efficiency — **so ignoring it is
test-backed**, even though the bookkeeping is undocumented.

⚠️ **Heat transfer — NO correction, NO adiabatic claim, by anyone.** GT2023 p.7 notes metal
temperatures are *"recorded but not explicitly shown"*; Robles Vega Part 1 §4.2 p.4 uses *"adiabatic
walls"* in CFD. **Given η derives from a 4 °F-uncertain temperature rise, this is an unquantified
systematic — a third reason η is unscoreable.**

---

## 6. ⭐ RECONCILIATION WITH `docs/SOURCES.md` AND `data/coefficients.md`

### 6-I. ✅ `docs/SOURCES.md` line 65 is **CORRECT** — fully corroborated

> *"| **Braunscheidel et al. (2014) -- NASA HECC** | ✅ | **HECC's measured stage PR_tt and its
> STATED uncertainty band** | **The ONLY machine in the set with a stated band on the exact quantity
> we score.** |"*

**Every clause verified against Table 5 and §4.2 p.6:** it is *measured* (§3b); the band is *stated*
(printed in the table cell under a *"(±uncertainty)"* header); and it is the only one of our three
machines whose source **also states the coverage factor** (*"2-sigma, 95 percent confidence level"*).
**No conflict. SOURCES.md is right.**

⚠️ **One provenance nit:** SOURCES.md names the file `braunscheidel_2014_AIAA_hecc-stage-performance.pdf`.
The archive's copy is **NASA/TM—2015-218455 (Corrected Copy)**, issued **September 2016**, presenting
AIAA–2014–3632. Its p.4 states: *"Figures 12, 20(b), 21, and 22(b) have been changed."* **If the repo
holds the original 2014 AIAA paper rather than the Corrected Copy, any figure among 12 / 20(b) / 21 /
22(b) we have used is superseded.** Table 5 is **not** among the corrected figures, so **the anchor is
unaffected**. Worth a one-line check.

### 6-II. 🛑🛑 **WE MODEL THE DESIGN-INTENT MACHINE. NASA MEASURED THE AS-MANUFACTURED ONE. THE ARCHIVE SAYS SO IN BOLD.**

**Read-Me §4.6 p.11**, verbatim — *"Guidelines for use of the HECC geometry are as follows"*:

> *"1) **The Design-Intent Geometry was used for the pretest performance predictions of HECC. It is
> the intended shape of the impeller at hot, loaded conditions. IT IS NOT REPRESENTATIVE OF THE
> PHYSICAL, TESTED HARDWARE.**
> 2) **The As-Manufactured Geometry is the actual, fabricated impeller geometry that has been
> experimentally tested. ALL EXPERIMENTAL RESULTS ARE FOR THE AS-MANUFACTURED GEOMETRY.**"*

**And §4.6 p.10:** *"The physical, manufactured HECC impeller is different from the intended design
geometry ... with significant differences in the **splitter leading edge metal angle, impeller exit
radius, and blade thickness. These differences are too great to be attributed to errors in the
hot-to-cold transformation process.**"*
**And, decisively — §4.6 p.10:** *"**Numerical simulations show that the Design-Intent Geometry
achieves IMPROVED PERFORMANCE relative to the As-Manufactured Geometry.**"*

**Read-Me TABLE 3, p.12 — "KEY HECC IMPELLER DESIGN-INTENT AND AS-MANUFACTURED GEOMETRIC PARAMETERS"**
*(asterisked values "were limited to approximation by CAD tools due to the complex curvature")*:

| Parameter | Design-Intent | **As-Manufactured** | Unit |
|---|---|---|---|
| LE Hub Radius | 1.595 | 1.592 | in. |
| LE Tip Radius | 4.240 | 4.238 | in. |
| Splitter LE Hub Radius | 2.658 | **2.630** | in. |
| Splitter LE Tip Radius | 4.737 | 4.737 | in. |
| Hub TE Radius | 8.494 | 8.480 | in. |
| Shroud TE Radius | 8.499 | 8.482 | in. |
| ⭐ **Average Exit Radius** | **8.497** | **8.481** | in. |
| ⭐ **Exit Blade Height** | **0.609** | **0.600** | in. |
| Tip Clearance | 0.012 | 0.012 | in. |
| Blade Number (Main/Splitter) | 15/15 | 15/15 | — |
| Backsweep | 30 | 30 | deg |
| LE Lean Angle | −2 | −2* | deg |
| TE Lean Angle | −29 | −29* | deg |

**OUR MODEL USES THE DESIGN-INTENT NUMBERS.** `data/coefficients.md:407` derives HECC's TE blockage
as `(15·0.032200 + 15·0.024164) / (2π·8.4965)` — **`8.4965 in` is the DESIGN-INTENT average exit
radius (8.497)**, and the thicknesses come from *"NASA/CR-2014-218114/REV1 Appendix C"*, i.e. **Medic's
Design-Intent coordinate tables**. Likewise `coefficients.md:241` derives `beta2b = −36.0°` from
*"Figure 18 of NASA/CR-2014-218114/REV1"* — again the **Design-Intent** report.

> ## 🛑 THE PAPER SCORES A DESIGN-INTENT MODEL AGAINST AN AS-MANUFACTURED MEASUREMENT.
> **This is EXACTLY the defect doc 08's email to NASA identified in advance** — *"All of the
> experimental data is for the as-manufactured geometry ... Validating measured performance against
> Design-Intent geometry means comparing two different machines."* **The archive was requested to fix
> precisely this, it has now arrived, and the fix has NOT been applied.**
>
> **And the direction is against us.** NASA states *"the Design-Intent Geometry achieves IMPROVED
> PERFORMANCE relative to the As-Manufactured Geometry."* We model the better machine and score it
> against the worse one. **Our HECC error is +1.94% HIGH. The bias points the same way.**
>
> **Deltas (both DI → AM, from Table 3):** `r₂` **8.497 → 8.481 in (−0.19%)**; `b₂` **0.609 → 0.600 in
> (−1.48%)**; splitter LE hub radius **2.658 → 2.630 in (−1.05%)**. Since work ∝ U₂² ∝ r₂², the radius
> change alone is ~**−0.38% on work**. ⚠️ **These are arithmetic on Table 3, NOT a solve. I did not run
> the model. The true PR effect is unknown and must be measured, not estimated.**
>
> ⭐ **The remedy is IN HAND:** the archive ships `HECC As-Manufactured Impeller Coordinates (Hot,
> With Fillets)` (Read-Me §6.1.3 p.13) — the exact deliverable doc 08 asked for. Read-Me §6.1.3 p.13:
> *"**The As-Manufactured Hot impeller coordinates are recommended for use in numerical simulations at
> 100 percent corrected speed.**"* The cold-to-hot transformation *"was conducted by Qingyuan Zhuang at
> Siemens"* and *"the procedures and analyses ... will be published in a forthcoming paper"* — **so the
> hot AM coordinates themselves rest on an as-yet-unpublished method. Cite that limitation.**

### 6-III. 🛑 **BACKSWEEP CONFLICT — three sources, three numbers**

| source | backsweep | verbatim |
|---|---|---|
| **Read-Me Table 3, p.12** | **30°** — *for BOTH Design-Intent AND As-Manufactured* | table cell |
| **Braunscheidel §2.2, p.3** | **32°–42°** | *"a spanwise varying backsweep between 32° and 42° from radial"* |
| **`data/coefficients.md:241`** (ours) | **−36.0°** | span-average of 31.3/32.9/35.2/38.2/42.5° digitized from Medic Fig. 18 |
| **doc 37 §2** | 30° | *"same 30° backsweep"* |

**`coefficients.md:241` claims its digitization "confirms NASA's prose band (31.3–42.5 ≈ '32 to 42')"
— and against BRAUNSCHEIDEL that is TRUE.** But **the archive's own key-parameter table says 30°,
flat, for both geometries.** 30° is **outside** Braunscheidel's stated 32–42° band entirely.

⚠️ **Unresolved. Do not "fix" this by picking a number.** Plausibly different definitions (a single
nominal/design backsweep vs a spanwise distribution; or a different reference direction). **But
`coefficients.md:241` calls backsweep *"the single most leveraged number in the model"* at
**≈0.0066 ψ/degree** — a 36° → 30° change is **6° ≈ 0.040 in ψ**, which is LARGE.** This must be
resolved from the As-Manufactured coordinates (now held), not from prose. **Flagging loudly, per
instruction.**

---

## 2f. ✅✅ **THE ARCHIVE CSV ITSELF CONFIRMS THE SUPPRESSED INLET. MEASURED, PER-READING.**

Computed this session from `HECC Vaned Configuration/Data/HECCvanedData_12MilExitClearance.csv`
(147 readings). Channel **`P00`** — the Station 0 inlet plenum total pressure, **psia**, the very
quantity §2b turns on. Rows nearest the 10.85 lbm/s design point at ~100% Nc:

| MDOTC (lbm/s) | TPR70 | ETA70 | TPR30 | **P00 (psia)** | TCEXSET | TCEX1 | NC |
|---|---|---|---|---|---|---|---|
| 10.8311 | **4.662645** | 0.820535 | 5.157768 | **10.8276** | 11.9715 | 8.9715 | 99.884 |
| 10.8869 | 4.638740 | 0.818141 | 5.143755 | **10.3217** | 12.03571 | 9.03571 | 99.830 |
| 10.7486 | 4.715351 | 0.823691 | 5.192454 | **10.875** | 11.73792 | 8.73792 | 99.968 |
| 10.9730 | 4.609239 | 0.815636 | 5.141424 | **10.7558** | 12.07123 | 9.07123 | 99.911 |
| 10.6761 | 4.707946 | 0.823348 | 5.182103 | **10.4351** | 11.78543 | 8.78543 | 99.807 |

**`P00` across all 147 readings ranges 9.707 → 13.788 psia. NOT ONE READING IS AT 14.7 psia.**

> ## ✅ **§2b IS NOW PROVEN FROM THE INSTRUMENT, NOT INFERRED FROM PROSE.**
> **The HECC vaned rig ran at ~10.3–10.9 psia at the design point. Our model runs at 14.696 psia.**
> Three independent confirmations now agree: **Braunscheidel §5.0 p.11 ("≈11 psia"), Robles Vega
> Part 1 p.2 ("Reynolds number effects from running the experiment at less-than-atmospheric inlet
> total pressure"), and the archive's own `P00` channel.** **This is not arguable.**

**Also visible in the same rows, and it settles three things:**
1. ✅ **The `TCEXSET − TCEX1 = +3.000 mil` offset is EXACT in the data** (11.9715 − 8.9715;
   12.03571 − 9.03571; …). **Read-Me §6.2.1 is confirmed by the file, to five decimals.** And
   `TCEXSET ≈ 12.0` ± ~0.15 confirms *"usually within 0.0005 in. of the target"* is optimistic —
   the spread here is larger.
2. ⭐ **`TPR30 ≈ 5.14–5.19` at the vaned design point** — the impeller rated at r₃/r₂ = 1.072.
3. 🛑 **NO READING EQUALS `4.6847`.** The nearest 100%-Nc design-point reading is **`4.662645`** at
   10.8311 lbm/s. **I searched all 100%-Nc rows for |TPR70 − 4.6847| < 0.002 and found NONE.**

> ### 🛑 **THE `4.6847` PROVENANCE IS NOW A REAL PROBLEM — IT MATCHES NEITHER SOURCE.**
> - **Braunscheidel Table 5 prints `4.68`** (2 dp) — cannot yield 4 dp (§3b).
> - **The archive CSV's nearest design-point reading is `4.662645`** — **0.022 below 4.6847, i.e.
>   ~3× the ±0.0074 band.** No CSV row carries 4.6847.
> - The paper's citation string (`test_paper_numbers.py:120`) says *"Braunscheidel et al. 2014,
>   Table 5"*. **That is not where four decimals came from.**
>
> **This does NOT overturn §3b — the anchor is unambiguously MEASURED, on three independent
> sources.** But **the exact value 4.6847 is currently untraceable**, and CLAUDE.md's rule is
> explicit: *"Every empirical coefficient cites its source... Anything not traceable to a primary
> source is marked `# UNVERIFIED`."* **A hand-typed number has gone stale ten times in this project.
> `4.6847` must be traced to a generator or a printed page, or marked UNVERIFIED.**
> ⚠️ **I did not find its origin. I did not search exhaustively (Medic Appendix A is 332 pages and
> unread this session). This is a REQUIRED follow-up, not a conclusion.**

## 2g. ⚠️ THE ARCHIVE'S PLENUM PRESSURE VARIES POINT-TO-POINT — a corrected-flow subtlety

`P00` is **not a constant** (9.707–13.788 psia across the file). Braunscheidel says the plenum was
*"set to approximately p₀,₀ = 11 psia"*; the archive shows it drifting. **So "the HECC design point"
is not a single Reynolds number.** Any re-run at a fixed 11 psia is itself an approximation — the
honest approach is to take `P00` **per reading** from the CSV. **This strengthens the case for
scoring against archive CSV rows rather than a single hand-carried anchor.**

---

## 6a. ✅ THE `DO-NOT-FIT.md` DEBT IS **PAID** — CLAUDE.md IS NOW STALE ON THIS POINT

CLAUDE.md says: *"`docs/SOURCES.md` cites `docs/DO-NOT-FIT.md` twice — and that file has NEVER
EXISTED, on any branch."*

**That is NO LONGER TRUE on `feat/nasa-hecc`.** Verified this session:
- `docs/DO-NOT-FIT.md` **exists**, 11 903 bytes.
- Committed in **`2d268d7`** — *"docs: pay the three debts -- the register that never existed, the
  status that lied, the PDFs that lagged"*.
- `docs/SOURCES.md` still cites it exactly twice — **lines 27 and 97** — and both citations now
  **resolve**.
- The generator still hardcodes both (`my_scripts/sources_manifest.py`, the `w(...)` calls emitting
  *"| `docs/DO-NOT-FIT.md` | **the things that DO NOT EXIST.** *Hand-written. Never stale.* |"* and
  *"5. **For what must NEVER be fitted, see `docs/DO-NOT-FIT.md`.**"*). **That hardcoding is now
  correct rather than a dangling reference.**

> **ACTION: CLAUDE.md's ⚠️ block about DO-NOT-FIT.md should be DELETED.** It was written on a branch
> where the file was absent, the debt has since been paid, and leaving the warning in place will keep
> sending sessions to fix a thing that is already fixed. *(A hand-typed warning about hand-typed
> staleness, gone stale — precisely the failure mode CLAUDE.md names.)*

---

## 4. ⭐ THE DECODER — and the `TCEXSET − TCEX1 = +3.000 mil` puzzle is **FULLY EXPLAINED**

### 4a. ⭐ The +3 mil is DELIBERATE, DOCUMENTED, AND NOT AN ERROR — but it changes what "12 mil" means

**Read-Me §6.2.1 "Tip Clearance", p.14**, verbatim:

> *"Due to the eccentricity of the impeller relative to the shroud, the tip clearance at the impeller
> trailing edge varies around the circumference of the exducer, and **the tip clearance value
> recorded in channel `TCEX1` is 0.003 in. LESS than the MAXIMUM clearance around the
> circumference.** During all vaned diffuser testing discussed in Section 6, `TCEX1` was set such
> that **the MAXIMUM clearance value around the circumference was equivalent to the intended value
> for clearance.** The intended value for clearance is saved in the channel `TCEXSET`. `TCEXSET` is
> obtained by adding the difference between `TCEX1` and the maximum clearance around the
> circumference (in this section, 0.003 in.).
>
> **As an example, if the intended value for a reading is 0.012 in., the impeller would be
> translated axially until the value for `TCEX1` was equal to 0.009 in.** Because the difference
> between `TCEXSET` and the maximum clearance value is 0.003 in., the maximum clearance would be
> 0.012 in., and the value of 0.012 in. would be recorded in the channel `TCEXSET`. In practice, the
> recorded values in these channels are usually within 0.0005 in. of the target value."*

**And the tduct 0.000 is explained too — §7.3.1 p.19–20**, verbatim:

> *"The eccentricity of the impeller relative to the shroud discussed in Section 6.2.1 Tip Clearance
> **was IMPROVED in the transition duct testing. As such, the parameters `TCEX1` and `TCEXSET` are
> identical.**"*

> ### ⚠️ THE INVENTORY'S FINDING IS CONFIRMED AND ITS WORRY IS **HALF** RIGHT.
> The `+3.000 mil exactly` is **not a data defect** — it is an eccentricity bookkeeping offset,
> stated by NASA, exact by construction (it is *added*, not measured, per reading).
>
> **But the substantive concern stands, inverted:** a "12 mil" vaned line is **NOT ~9 mil**. It is
> **12 mil MAXIMUM** clearance around the circumference, with the **probe** reading 9 mil and the
> clearance **varying continuously between** those around the annulus (Figure 10, p.10, shows the
> measured exducer eccentricity from rub probes, e.g. values labelled 0.9 / 1.3 / 1.6 / 1.7 / 1.8 /
> 1.9 / 2.0 / 2.1 / 2.9 thousandths at stations around the circumference).
>
> **So a meanline model that sets a UNIFORM clearance of 0.012 in. is using the MAXIMUM, not the
> mean.** The circumferential mean lies somewhere below 12 mil. Our clearance loss is therefore
> plausibly biased HIGH on the vaned case — and, critically, the **vaned and tduct data sets do NOT
> share a clearance convention** (vaned: TCEXSET = max, TCEX1 = max − 3 mil; tduct: TCEX1 = TCEXSET).
> **Any vaned-vs-tduct clearance comparison must use `TCEXSET`, which is the intended/max value in
> both, and must NOT use `TCEX1`.**
>
> ⚠️ I did **not** compute a circumferential mean clearance this session and do not assert one.

### 4b. Authoritative meanings from the Read-Me

| token | meaning | source |
|---|---|---|
| `TCEXSET` | **Intended / MAXIMUM** exducer exit tip clearance around circumference. The channel to use. | §4.5 p.10, §6.2.1 p.14 |
| `TCEX1` | Single capacitance-probe exducer reading. Vaned: = TCEXSET − 0.003 in. tduct: = TCEXSET. | §6.2.1 p.14, §7.3.1 p.19 |
| `12MilExitClearance` | Filename token: data at the **design** exit tip clearance, `TCEXSET` = 0.012 in. | §6.2.2 p.14, §7.2.2 p.18 |
| `allClearance` | Steady-state data at **all four** acquired clearances: **0.012, 0.018, 0.024, 0.030 in.** (`HECCtductData_TD00_allClearance.csv`) | §7.4 p.20 |
| `TD00` / `TD01` | `TDFLAG`, transition-duct inlet config. **0 = Baseline inlet, additively manufactured ASA. 1 = Modified-hub inlet, additively manufactured ASA.** (ASA = Stratasys acrylonitrile styrene acrylate) | Table 8, p.19 |
| `CLSDP` | Labyrinth-seal **differential pressure** at the impeller backface, **psid**. **Positive = flow OUT of the main flow path across the seal.** Typically held at **0.5 psid**; *"In some cases, the value is set to 0.0 psid with the goal of reducing the assumptions in numerical simulations, which do not account for bleed flow."* | §4.3 p.8 |
| `labSeal` | Filename token carrying the `CLSDP` value. | §6.3 p.15, §7.5 p.21 |
| `exitTC` | Filename token: exducer exit clearance in **thousandths of an inch**. | §6.3 p.15 |
| `Nc` | **Corrected speed** (percent, three digits in filenames; leading 0 below 100%). Design speed **21,789 rpm**. | §2.1 p.4, §5.2 p.11, §6.3 p.15 |
| `BLM` / `BLP` / `MH` | **Baseline metal inlet / baseline plastic inlet / modified-hub inlet.** BLM and BLP are **exactly the same geometry**, metal vs plastic. MH shares the baseline shroud contour but **hub curvature is more aggressive** (aggressive S-duct study). | §2.2 p.4, §3 p.5 |
| `RDG` | **Reading number** — the unique identifier of each data entry/row. | §6.2 p.14 |
| `MEAN` row | *"The `MEAN` row is the average of the steady performance parameters recorded for each unique reading within the survey to give the average operating conditions over the entire survey acquisition process."* ⚠️ *"The `MEAN` values are NOT applicable for the survey channels themselves, as the probe location changes throughout the survey."* | §6.3 p.15, §7.5 p.22 |
| `DFLAG` | Data flag. Vaned (Table 3, p.14): **1 = steady-state speedline recording, 8 = stage inlet survey.** tduct (Table 9, p.19): **1 = steady-state speedline, 5 = impeller exit survey.** ⚠️ **The integer meanings DIFFER between data sets — do not share a decoder.** | Tables 3, 6, 9 |
| `CLFAG` | Configuration flag — **also differs per data set** (Tables 4, 7, 10). Vaned: 1 = modular vane PT rakes at MODVN1/2; 6 = cobra 3-hole probe in inlet duct. tduct: 0 = PT rakes at impeller exit rating station; 1 = 3-hole cobra probes there; 2 = TT probes there. | Tables 4, 7, 10 |
| `TPR` | **Total pressure ratio** (nomenclature §2.2 p.4). | §2.2 p.4 |

### 4c. ✅ `TPR30` vs `TPR70` — **RESOLVED from the metadata CSVs (authoritative), verbatim**

Read this session from the `DESCRIPTION` fields of all three metadata files:

| channel | `DESCRIPTION` (verbatim) | present in |
|---|---|---|
| `TPR70` | **"Stage total pressure ratio (P07/P00)"** | vaned, vaneless BLM, tduct |
| `TPR30` | **"Impeller total pressure ratio (measured from vaned diffuser LE)"** | vaned, vaneless BLM, tduct |
| `ETA70` | **"Stage isentropic efficiency"** | vaned, vaneless BLM, tduct |
| `ETA30` | **"Impeller isentropic efficiency (measured from vaned diffuser LE)"** | vaned, tduct — **ABSENT from vaneless BLM** |
| `TTR70` | **"Stage total temperature rise ratio ((T07-T00)/T00)"** | vaned, vaneless BLM, tduct |
| `TTR30` | **"Impeller total temperature rise ratio (measured from vaned diffuser LE)"** | vaned, tduct — **ABSENT from vaneless BLM** |

**So:** `70` = stage exit (station 7) ÷ inlet plenum (station 0). `30` = **impeller, rated at the
vaned-diffuser LE plane** — i.e. **r = 9.108 in.**, the radius Table 4 p.12 gives as the vaned
diffuser Inlet Radius and Table 6 p.12 gives as the vaneless "Impeller Exit Rating Plane — Radius".
**Figure 4's key is right (3 = Diffuser LE); the §4.2 p.7 text calling station 4 "the diffuser vane
leading edge" is an ERROR in the Read-Me.** The metadata is authoritative and unambiguous.

> ⭐ **`r₃/r₂ = 9.108 / 8.497 = 1.072` — the archive's `TPR30`/`ETA30` are rated at EXACTLY the
> station doc 37 §5 flagged as "a THIRD, DIFFERENT radius", between Eckardt (1.017) and CC3 (1.18).
> Doc 37's warning applies verbatim to these channels: E-R8 measured a station shift worth 3.60 pp
> on CC3. `TPR30` is NOT a drop-in impeller-only measurand.**

> ### ✅ AND THE METADATA INDEPENDENTLY CONFIRMS §7.2.2's RAKE FAILURE
> **`ETA30` and `TTR30` are ABSENT from the vaneless BLM metadata and PRESENT in the vaned and tduct
> metadata.** That is exactly what §7.2.2 p.18 says would happen — the impeller-exit TT rakes failed
> in the vaneless campaign, so no impeller temperature rise and hence no impeller efficiency can
> exist there. Two independent parts of the archive agree. **`TPR30` (pressure only) SURVIVES in the
> vaneless BLM set; `ETA30` does not exist there.**

### 4c-bis. The Read-Me's own station text is self-inconsistent (recorded for completeness)

The channel convention (§4.2 p.7–8) is: letter series + **two-digit measurement GROUP** (Table 2),
e.g. *"`P70XX` is a total pressure measured at the stage exit."* Table 2 lists group **`70, 71` =
"Stage exit stagnation measurements"** and **`00` = "Inlet plenum stagnation measurements"**. So
`TPR70` = stage-exit-to-plenum total pressure ratio — **the STAGE PR**. That part is solid.

**But `30` is NOT IN TABLE 2.** Table 2 jumps `27` (impeller backplate statics, group 2) → `31`
(vaneless space shroud statics). **There is no group 30.**

And the station nomenclature is **internally inconsistent between figure and text**:
- **Figure 4 key (p.7)** lists: 0 Stage Inlet, 1 Impeller LE, **2 Impeller TE, 3 Diffuser LE**,
  4 Diffuser Throat, 5 Diffuser TE, 6 EGV LE, 7 Stage Exit.
- **§4.2 text (p.7)** says: *"Station 0, **Station 4 (the diffuser vane leading edge)** and Station 7
  (the stage exit), are the primary locations for characterization of the stage and component
  performance with total pressure and total temperature rakes."*

**Figure 4 says station 3 is the diffuser LE; the §4.2 text says station 4 is. They cannot both be
right.** I am not guessing which.

> **UNRESOLVED — must be closed from `HECCvaned_metaData.csv` / `HECCvaneless_*_metaData.csv`
> `DESCRIPTION` fields, which are the authoritative per-channel decoder (§6.2 p.13).** I did not read
> the metadata CSVs this session. **`TPR30`/`ETA30` must NOT be called "impeller-only" until that
> DESCRIPTION string is read verbatim.** Given Table 6 p.12 names the **"Impeller Exit Rating Plane
> — Radius 9.108 in."** and Table 4 p.12 gives the vaned diffuser **"Inlet Radius 9.108 in."**, a
> "30" series at the impeller exit rating plane / diffuser LE is *plausible* — but plausible is not
> read, and this is exactly the kind of inference CLAUDE.md forbids.

### 4d. 🛑 ETA30 MAY NOT BE SCOREABLE AT ALL — the impeller-exit TT rakes FAILED

**Read-Me §7.2.2 p.18**, verbatim:

> *"Finally, as noted by Harrison [3], **the total temperature rakes at the impeller exit FAILED
> BEFORE REACHING HIGH SPEEDS in the vaneless diffuser test campaign. As such, there are NO total
> temperature measurements available at the impeller trailing edge.** However, the stage total
> temperature rakes were functional through the entire test campaign. Additionally, **the impeller
> exit total temperature rakes were REDESIGNED for the transition duct test, and that data was
> successfully acquired and recorded. The impeller exit total temperature data is available in the
> transition duct data files.**"*

> ### CONSEQUENCE — this is a hard constraint on the decomposition experiment (E-R9):
> - **Vaneless BLM data set: NO impeller-exit total temperature → NO impeller work → NO impeller
>   efficiency.** An `ETA30` in the BLM files cannot be an honest measurement of impeller efficiency;
>   if such a channel exists there it must be derived, and its derivation must be found before use.
> - **Impeller-exit TT exists ONLY in the TRANSITION DUCT (`tduct`) files.**
> - **The tduct files are BLP / MH inlets (Table 8: TD00 = baseline, TD01 = modified hub), and §7.4
>   p.20 states the tip-clearance data set "were acquired with the BLP additively manufactured inlet
>   configuration".** So the only impeller-efficiency-capable data carries the **BLP** inlet — the
>   one the Read-Me §5.2 says reads **1.2 points LOWER** on stage efficiency **"which implies a
>   notable effect from heat transfer."**
>
> **An impeller efficiency scored from tduct data inherits the heat-transfer bias that the Read-Me
> itself flags. This compounds, rather than escapes, the efficiency problem doc 37 §3 identified.**

