# HECC geometry: design-intent vs as-manufactured

Session: 2026-07-17, branch `feat/nasa-hecc`. READ-ONLY analysis.
All numbers below come from files parsed or computations run this session.

> ## ⚠️ THE RESIDUAL THIS DOCUMENT SCORES CANDIDATES AGAINST IS PRE-F1.
> Every *geometry* measurement below is unaffected. But the yardstick — **"+1.94 % PR residual,
> 12.3× the band"** — is **SUPERSEDED**: W3c F1 (`f0c8618`) corrected the vaned-diffuser chord
> from the meridional extent to the true camberline arc, and the anchor moved to **+2.59 %,
> 16.4×** (`docs/paper/CURRENT-NUMBERS.md` §2, generated). The §10 anchor quote HAS been
> re-quoted; the "vs residual" ratios elsewhere have **not** been recomputed. Every candidate
> here was exonerated as ≤1/10 of the residual, so a *larger* residual cannot flip an
> exoneration — but the ratios themselves are pre-F1. **Do not copy 1.94 / 12.3 forward.**

## 1. Coordinate file formats (decoded)

Three impeller definitions, all in the same coordinate system:

| set | dir | fmt | sections | pts/section |
|---|---|---|---|---|
| Design-Intent, Hot, No Fillets | `HECC Design-Intent Stage Coordinates (Hot, No Fillets)/` | whitespace `.txt`, header `X R*THETA R` | 11 | 200-201 |
| As-Manufactured Impeller, Hot, With Fillets | `HECC As-Manufactured Impeller Coordinates (Hot, With Fillets)/` | comma `.csv`, header `X,R*THETA,R` | 15 | 400 |
| As-Manufactured Stage, Cold, With Fillets | `HECC As-Manufactured Stage Coordinates (Cold, With Fillets)/` | comma `.csv`, header `X,R*THETA,R` | 15 | 400 |

- **Columns**: `X` (axial), `R*THETA` (arc length, i.e. tangential), `R` (radius). Cylindrical,
  with the tangential coordinate pre-multiplied by R so all three columns are lengths.
- **Units: INCHES — confirmed, not assumed.** Max R = 8.5000 in (hot) / 8.4800 in (cold) across
  every impeller section, matching the archive's stated impeller exit radius scale. No column is
  plausibly mm (hub inducer R = 1.5839 in = 40 mm would make an 8-inch impeller 216 mm-tall).
- **Section index runs HUB -> SHROUD.** Evidence: min-R over a section (= the LE radius of that
  streamline) rises monotonically 1.5839 in (section01) -> 4.2378 in (section15) for AM-main,
  and 1.5939 in (section_01) -> 4.2512 in (section_11) for DI-main. Section 01 is hub.
- **Main vs splitter** are separate file families in all three sets
  (`impeller_main_blade` / `impeller_splitter_blade`; `impellerMainBlade*` / `impellerSplitterBlade*`).
- The DI set is a **stage** set (impeller + diffuser main/splitter vanes + EGV + hub/shroud flowpath).
  The AM-Hot set is **impeller-only** (no diffuser, no flowpath). The AM-Cold set is a full stage
  (impeller + vaned diffuser main/splitter + EGV + `vanedFlowpathHubCold.csv` / `...ShroudCold.csv`).
- `HECC Vaneless Configuration/Coordinates/notes.txt` reads, in full:
  *"See vaned configuration for impeller coordinates."* — the vaneless set ships hub/shroud only.

**Immediate consequence — the DI/AM section counts differ (11 vs 15), so no section is directly
comparable by index.** Every DI-vs-AM comparison below is done at matched **span fraction**, not
matched section number.

**Thermal growth is visible directly in the files**: max R = 8.5000 in (AM Hot) vs 8.4800 in
(AM Cold) on section01 — a radial growth of 0.0200 in, i.e. +0.236% on radius, which is the
hot/cold difference at 21789 rpm (centrifugal + thermal). Hot and Cold are the SAME manufactured
part; they are not two geometries.

### 1a. Point ordering: SURFACE points, closed loop — not camber

Each section file is a **closed loop of surface points** wrapping the blade (pressure + suction
surface), NOT a camber line. Verified:
- DI main section_01: 201 pts, first->last gap = 0.024420 in (the open/rounded TE); loop starts
  at the TE, reaches min-R (LE) at index 96, returns.
- AM main section01: 400 pts, first->last gap = 0.007095 in (the LE); loop starts at the LE,
  reaches max-R (TE) at index 205, returns.
- R is monotone along each surface, so `argmin R` = LE and `argmax R` = TE; splitting the loop at
  those two indices recovers the two surfaces. Camber = mean of the two surfaces resampled on
  normalized meridional distance.

### 1b. TRAP: theta datum differs DI vs AM, and `d(rθ)/dm` is NOT the blade angle

- DI theta INCREASES along the blade (theta_LE = 0.029 rad -> theta_TE = 0.986 rad, wrap +0.96 rad).
- AM theta DECREASES (theta_LE = 6.028 rad -> theta_TE = 5.108 rad, wrap -0.92 rad).
  **Same wrap magnitude, opposite sign, and AM carries a ~6 rad datum offset.** The two sets are
  mirrored in theta and use different theta origins. Any DI-vs-AM comparison must normalize sign.
- Because `rθ` is the stored column, the naive derivative `d(rθ)/dm` carries a spurious
  `θ·dR/dm` term. With AM's ~6 rad datum that term is enormous. Computed naively this session it
  returned β₂b = **+77.9° (AM)** vs **+55.4° (DI)** — a fake 22° "difference" that is pure datum
  offset. The correct form is `tan β = R·dθ/dm`.
  This independently reproduces `docs/centrifugal/11-blade-angle-discrepancy.md` §3, whose table
  lists `tan β = d(rθ)/dm` (naive column derivative) at 54.0 / 55.3 / 57.1° — matching my buggy
  run to ~1°. **The extraction machinery here agrees with the existing record.**
- The same doc's §2 rounded-TE artefact reproduces too: my β₂b span-mean drifts −25.4° -> −31.3°
  as the fit window opens from [0.99,1.00] to [0.85,1.00] of meridional chord, i.e. the last
  ~10 %M is corrupted by the TE fillet. **Absolute β₂b from these files is unreliable; the
  DI-vs-AM DIFFERENCE at a matched window is still meaningful, because the artefact is common.**

### 1c. TRAP 2: AM section index is NOT proportional to span

`r_LE` per section, normalized (hub=0, shroud=1):
- DI (11 sec): 0.000 0.111 0.222 0.331 0.439 0.542 0.638 0.732 0.823 0.912 1.000
  -> max deviation from `idx/(n-1)` = **0.042 span**. DI index ~= span. Fine.
- AM (15 sec): 0.000 0.006 0.053 0.100 0.123 0.147 0.241 0.336 0.431 0.531 0.626 0.721 0.820 0.915 1.000
  -> max deviation from `idx/(n-1)` = **0.210 span**. **AM's first 6 sections sit inside the
  bottom 15 % of span** — they are clustered to resolve the hub FILLET.

Matching DI and AM by section index (or by `idx/(n-1)`) therefore compares different streamlines.
I did this first and it manufactured a **fake +6 to +8° splitter-LE difference**; β₁b varies
~26°/span, so a 0.16-span mismatch alone fabricates ~4°. **All tables below match on normalized
`r_LE`**, a physical streamline label present in both sets.

---

## 2. DESIGN-INTENT vs AS-MANUFACTURED — the quantitative diff

Both sets Hot, so thermal state is common; the only differences are manufacture + fillets.
Span matched on normalized `r_LE`. β from `tan β = R·dθ/dm`. β₂b on the clean [65 %, 88 %]M
window prescribed by `11-blade-angle-discrepancy.md` §2; β₁b given both raw [0,6 %]M and on a
[5 %,15 %]M window clear of the LE cap.

### MAIN blade — AM minus DI

| span | 0.00 | 0.25 | 0.50 | 0.75 | 1.00 | span-mean |
|---|---|---|---|---|---|---|
| **β₂b (backsweep), deg** | +0.166 | −0.148 | −1.005 | −0.541 | −0.203 | **−0.35** |
| **β₁b raw, deg** | +3.767 | +1.631 | +2.716 | +2.403 | +0.236 | +2.15 |
| **β₁b clear-window, deg** | −0.000 | +1.320 | +1.511 | +1.259 | +0.195 | **+0.86** |
| **R_TE (exit radius), in** | +0.006 | −0.001 | −0.002 | −0.002 | −0.002 | −0.000 |
| **t_max, in** | +0.171 | +0.014 | +0.055 | +0.066 | +0.005 | — |

### SPLITTER blade — AM minus DI

| span | 0.00 | 0.25 | 0.50 | 0.75 | 1.00 | span-mean |
|---|---|---|---|---|---|---|
| **β₂b (backsweep), deg** | −0.690 | −1.611 | −2.407 | −2.774 | −0.336 | **−1.56** |
| **β₁b raw, deg** | +2.422 | +4.650 | +7.952 | +8.572 | +0.631 | +4.85 |
| **β₁b clear-window, deg** | +0.109 | +3.802 | +5.867 | +6.182 | +0.555 | **+3.30** |
| **R_TE (exit radius), in** | +0.007 | −0.001 | −0.002 | −0.002 | −0.002 | −0.000 |
| **t_max, in** | +0.200 | +0.024 | +0.024 | +0.026 | +0.005 | — |

### Item-by-item verdict against the email's own list

1. **Impeller EXIT RADIUS — the email's concern is NOT reproduced in the coordinates.**
   |AM − DI| ≤ **0.007 in** at every span (0.08 % of r₂ = 8.5 in). DI R_TE spans
   8.4938 -> 8.4997 in (hub->shroud); AM spans 8.5000 -> 8.4976 in. The two definitions put the
   impeller exit at the same radius to <0.1 %. Since Δh_Euler ~ U₂² ~ r₂², 0.08 % on r₂ is
   **0.16 % on work** — i.e. exactly at the ±0.16 % band, and **12.3× too small** to explain the
   +1.94 % PR residual. **Exit radius is exonerated.**

2. **Splitter LE metal angle — REAL, LARGE, and the email was right to flag it.**
   AM is **up to +6.2° less wrapped** than DI at 50–75 % span (clear-window), span-mean +3.30°.
   It survives every fit window clear of the LE cap, so it is not a rounding artefact. Note it
   **vanishes at hub (+0.1°) and shroud (+0.6°) and peaks at mid-span** — a bowed splitter LE.
   The main-blade LE moves only +0.86° span-mean, so this is a **splitter-specific** change.

3. **Blade thickness — two distinct effects, do not conflate them.**
   - At the **shroud** (fillet-free, so a true thickness comparison): AM − DI = **+0.005 in** on
     both main and splitter, on a DI t_max of 0.128 in (main) / 0.102 in (shroud) —
     i.e. **+4 % (main) / +5 % (splitter)** thicker as-manufactured.
   - At the **hub**: AM − DI = **+0.171 in (main) / +0.200 in (splitter)** on a DI t_max of
     ~0.33 in — a **+52 % / +60 %** apparent fattening. **This is the FILLET, not the blade.**
     It is real metal and real blockage, but it is not a "thickness tolerance".

4. **Backsweep at TE — small, and SMALLER than the model's own β₂b uncertainty.**
   Main span-mean AM − DI = **−0.35°**; splitter **−1.56°**. `11-blade-angle-discrepancy.md` §4
   states the model's β₂b carries **±0.5° reading + ~1° span-weighting ⇒ ~1.5° residual
   uncertainty ⇒ ≲2 % work**. The DI/AM backsweep difference is **inside that existing
   uncertainty**. Switching geometry would not resolve backsweep; it would relabel it.

5. **b₂ and blade count — see §3 and §4 below.**

---

## 3. b₂ AT THE IMPELLER EXIT (CLAUDE.md rule 4) — our model is CORRECT

### The archive's stated value, sourced
`B2` is **not a constant in a prose file** — it is a **CALC data channel**. From
`HECC Vaned Configuration/Data/HECCvaned_metaData.csv` row 424:
`B2,Impeller exit blade height,IN,CALC`. Parsing all 147 readings of
`HECC Vaned Configuration/Data/HECCvanedData_12MilExitClearance.csv`:
**B2 = 0.609000 in on every reading (min = max = mean, 1 unique value)** = 15.469 mm.

### Working — the flowpath is a RADIAL station, so b is along x (rule 4)
From `HECCvanedCoordinates_flowpathCoordinates_hub.txt` (350 pts) and
`...shroud.txt` (310 pts), both `X R` in inches:

- Hub and shroud **share the radius and are separated in x**, exactly as rule 4 says.
  At r = 8.4938 in: **x_hub = 5.2651 in, x_shroud = 4.6537 in.**
- Wall inclination from axial at the exit: **hub φ = 88.82°, shroud φ = 83.75°.**
  **The station is nearly radial but NOT exactly** — the shroud is 6.25° off radial.

Three candidate measures of b₂ at the TE:

| measure | b₂ (in) | b₂ (mm) | vs archive B2 |
|---|---|---|---|
| **along-x at constant r = 8.4938** | 0.61207 | 15.547 | **+3.07 mil (+0.505 %)** |
| **normal distance, hub-TE point -> shroud wall** | 0.60952 | 15.482 | **+0.52 mil (+0.085 %)** |
| **our model** (`my_scripts/nasa-hecc.py:103`, "b2 = 15.475 mm measured along x") | 0.60925 | 15.475 | **+0.25 mil (+0.041 %)** |
| **archive B2** (data CSV, 147 rdgs) | 0.60900 | 15.469 | — |

**Interpretation: NASA's B2 = 0.6090 in is the wall-to-wall NORMAL distance at the impeller TE,
not the along-x difference at constant r.** Because the shroud sits 6.25° off radial, the two
differ by 0.5 %. Our model's 15.475 mm reproduces the archive to **0.041 %** — better than the
along-x measure does.

### Exit area (rule 4's one formula, `A = 2πr·b·(1−blockage)`, no branching)
At r₂ = 0.21574 m (= 8.4938 in):

| b₂ source | A₂ (m²) |
|---|---|
| archive B2 = 15.469 mm | 0.020968 |
| our model 15.475 mm | 0.020977 |
| normal-distance 15.482 mm | 0.020986 |
| along-x 15.547 mm | 0.021074 |

**Our A₂ is within 0.04 % of the archive's.** Rule 4's failure mode (b₂ taken along r, giving
b₂ -> 0 and a 129× area error) is **not present**. `nasa-hecc.py:82-104` documents that it was
found and fixed earlier; the archive independently confirms the fix.

**b₂ is NOT a candidate explanation for the +1.94 % PR residual — it is 51× too small.**

---

## 4. WHICH GEOMETRY SHOULD A MEANLINE MODEL USE — PRE-REGISTERED

> ### ⏰ TIMESTAMP / ORDERING DECLARATION
> **This section is written BEFORE any agreement check.** At the time of writing I have run
> **no solve**, made **no change to any model input**, and do **not** know what any of these
> geometries does to the HECC PR residual. The argument below is from physics only. Written
> 2026-07-17, after §1-3 (pure geometry extraction) and before §5 onward.
>
> **Why this ordering is enforced here:** the model is **+1.94 % HIGH** on stage PR
> (`docs/paper/CURRENT-NUMBERS.md` §1-2, quoted verbatim in §6 below). As-manufactured geometry
> adds fillets, adds blockage and adds real clearance — **every one of which pushes PR DOWN**.
> The physically-correct change therefore points **straight at the zero crossing**. When the sign
> of a change is predictable in advance, "I had a physical justification" is worth nothing after
> the fact. So the recommendation is fixed here, in writing, first.

### The physics

**a) Hot vs Cold is not a choice. It is a state, and the model runs hot.**
The rig runs at 21789 rpm. A meanline solve computes U₂ = ω·r₂ and A₂ = 2πr₂·b₂ at the
**running** condition. Cold coordinates describe the part on an inspection bench at rest — a
geometry the working fluid never sees. Using cold coordinates in a hot solve is a **frame error
of the same family as CLAUDE.md rule 2**: it mixes two states and the error is silent because
cold coordinates are perfectly plausible numbers. Measured this session, the growth is
**+0.0200 in on r₂ (8.4800 -> 8.5000 in, +0.236 %)**. Since Δh_Euler ∝ U₂² ∝ r₂², that is
**+0.47 % on work** — i.e. **~3× the ±0.16 % measurement band**. Not negligible; not optional.
⇒ **HOT. Unconditionally. The Cold set is for inspection provenance, never for a solve.**

**b) With-fillets vs no-fillets: the fillet is real metal and real blockage — but a meanline
model consumes BLOCKAGE, not a surface.**
A fillet does not change r₂, does not change b₂, and (as measured in §2) does not change β₂b by
more than the model's existing ±1.5° β₂b uncertainty. What a fillet does is **occupy passage
area near the hub**. A meanline code has exactly one channel for that: the blockage factor in
`A = 2πr·b·(1−blockage)`. So the fillet's entire first-order effect is **a number I should
compute from the AM coordinates and feed to the existing blockage term** — not a reason to swap
the whole geometry definition.

**c) The decisive asymmetry — what each set is evidence OF.**
- **Design-Intent (Hot, No Fillets)** is a *specification*. It is complete: impeller + diffuser
  + EGV + hub/shroud flowpath, one self-consistent stage, 11 evenly-spanned sections.
- **As-Manufactured Impeller (Hot, With Fillets)** is a *measurement of one part*. It is
  **impeller-only** — no diffuser, no EGV, no flowpath (verified this session by listing the
  directory). **The HECC residual we are chasing is a STAGE PR residual.** An impeller-only
  geometry cannot close a stage model. To use it I would have to **mix** AM impeller coordinates
  with DI diffuser and DI flowpath — i.e. build a **fourth machine that was never manufactured
  and never tested**, and whose components come from two different definitions with, as §1b
  shows, **mirrored theta and different theta datums**. That is strictly worse evidence than
  either set alone.

**d) The email's own standard cuts both ways.**
`docs/centrifugal/08-email-nasa-hecc-archive-sent.md` argues *"Validating measured performance
against Design-Intent geometry means comparing two different machines."* That is right. But the
remedy it implies — splice the AM impeller into a DI stage — **also** compares two different
machines, and adds a splice. The email's standard is satisfied only by a **complete
as-manufactured HOT stage**, and the archive **does not contain one**: the only complete AM stage
is **Cold**, and per (a) a cold stage cannot be solved hot without undoing the very
as-manufactured fidelity that motivated the switch.

### 📌 RECOMMENDATION (committed, pre-check)

1. **Keep DESIGN-INTENT (Hot, No Fillets) as the geometry of record for the HECC stage case.**
   It is the only complete, self-consistent, hot stage in the archive. Do not swap it.
2. **Do NOT splice the AM impeller into the DI stage.** It manufactures a machine that never
   existed and imports a coordinate-datum mismatch (§1b).
3. **Use the AM set as a MEASUREMENT, not a geometry**: extract from it exactly two scalars —
   (i) the **fillet blockage** at the impeller exit and (ii) the **as-built β angles' scatter** —
   and carry them as an **uncertainty band on the existing DI inputs**, not as new nominal values.
4. **NEVER use the Cold set in a solve.** Its only legitimate use is deriving the hot/cold growth
   factor (which the Hot set already gives directly).
5. **Predicted sign, stated in advance so it cannot be claimed after the fact:** every effect in
   (3) — fillet blockage, thicker blades, real clearance — reduces effective exit area and adds
   loss, so each pushes **model PR DOWN**, i.e. toward the measurement. **This prediction is not
   evidence for the change.** If applying (3) shrinks the +1.94 % residual, that is the
   *expected* direction and must NOT be reported as corroboration; it may only be reported as a
   **band**. Per CLAUDE.md, a coefficient or input moved because it improves agreement is a fit.
6. **What would actually change my answer:** NASA supplying an **as-manufactured HOT STAGE**
   (impeller + diffuser + flowpath). That is the object the email should ask for, and per §2 the
   item worth citing as justification is the **splitter LE metal angle (up to +6.2° at mid-span,
   real, survives every fit window)** — **not** the impeller exit radius, which this session
   shows agrees to **0.007 in (0.08 %)** and should be **struck from the request**.

---

## 5. 🚨 THE HEADLINE: NASA's OWN DI-vs-AM TABLE COMPARES **HOT** AGAINST **COLD**

`HECC Data Read-Me.pdf` **page 12, Table 3** ("KEY HECC IMPELLER DESIGN-INTENT AND
AS-MANUFACTURED GEOMETRIC PARAMETERS") is NASA's own side-by-side. As printed:

| Parameter | Design-Intent | As-Manufactured | Unit |
|---|---|---|---|
| LE Hub Radius | 1.595 | 1.592 | in |
| LE Tip Radius | 4.240 | 4.238 | in |
| Splitter LE Hub Radius | 2.658 | 2.630 | in |
| Splitter LE Tip Radius | 4.737 | 4.737 | in |
| Hub TE Radius | 8.494 | 8.480 | in |
| Shroud TE Radius | 8.499 | 8.482 | in |
| Average Exit Radius | 8.497 | 8.481 | in |
| Exit Blade Height | 0.609 | 0.600 | in |
| Tip Clearance | 0.012 | 0.012 | in |
| **Blade Number (Main/Splitter)** | **15/15** | **15/15** | — |
| Backsweep | 30 | 30 | deg |
| LE Lean Angle | −2 | −2* | deg |
| TE Lean Angle | −29 | −29* | deg |

Re-measured from the coordinate files this session [in]:

| quantity | DI (Hot) | AM (**Hot**) | AM (**Cold**) | NASA "AM" col | matches |
|---|---|---|---|---|---|
| LE Tip Radius | 4.2512 | **4.2378** | 4.2372 | 4.238 | either (hot≈cold here) |
| Hub TE Radius | 8.4938 | 8.5000 | **8.4800** | **8.480** | **COLD, exactly** |
| Shroud TE Radius | 8.4997 | 8.4976 | **8.4815** | **8.482** | **COLD, exactly** |
| Average Exit Radius | 8.4967 | 8.4988 | **8.4807** | **8.481** | **COLD, exactly** |

**Proof.** Hot−cold growth is ~0.0006 in at the LE (r ≈ 4.24) but **0.0200 in at the TE**
(r ≈ 8.5) — the TE is the only place with discriminating power. There, NASA's As-Manufactured
column (8.480 / 8.482 / 8.481) reproduces my **AM COLD** measurements (8.4800 / 8.4815 / 8.4807)
to **≤0.1 mil**, and sits **20 mil** away from AM Hot. Its Design-Intent column
(8.494 / 8.499 / 8.497) reproduces my **DI HOT** measurements (8.4938 / 8.4997 / 8.4967) to
≤0.4 mil.

### ⇒ Consequence — the email's central premise is an ARTEFACT

`docs/centrifugal/08-email-nasa-hecc-archive-sent.md` requested the As-Manufactured coordinates
because *"the reported differences (splitter LE metal angle, **impeller exit radius**, blade
thickness) are too large to ignore"*. The **reported** exit-radius difference is
**8.497 − 8.481 = −0.016 in (−0.19 %)**. But that is a **HOT design-intent minus a COLD
as-manufactured** — it is **thermal + centrifugal growth**, not manufacture.

**Like-for-like (Hot vs Hot), measured this session:**
**DI 8.4967 in vs AM 8.4988 in ⇒ AM is +0.0021 in LARGER (+0.025 %)** — an order of magnitude
smaller than reported, **and the opposite sign**.

Per-span |ΔR_TE| ≤ **0.007 in (0.08 %)** (§2). Since Δh_Euler ∝ U₂² ∝ r₂², that is **≤0.16 % on
work — exactly the ±0.16 % band, and 12.3× too small to touch the +1.94 % residual.**

> **The impeller exit radius is exonerated, and the reason it ever looked guilty is that NASA's
> own summary table mixes two thermal states in one comparison.** Anyone reading Table 3 without
> re-measuring the coordinates would conclude the impeller shrank 16 mil in manufacture. It did
> not.

### Blade count — 15/15, and our model is right (I nearly reported a false error)

Table 3: **Blade Number (Main/Splitter) = 15/15 for BOTH** DI and AM.
`my_scripts/nasa-hecc.py:394,496` uses `num_blades=15`. **Correct.**

⚠️ The read-me's **Table 4** gives **Blade Number (Main/Splitter) = 20/20 for the VANED
DIFFUSER**, and **Table 5** gives **60 for the EGV**. Grepping "Blade Number" across the read-me
returns the 20/20 line first; I initially misread it as the impeller's and nearly reported
`num_blades=15` as a defect. **The impeller is 15/15; the diffuser is 20/20; the EGV is 60.**

> 🔎 **OPEN ITEM (flagged, not resolved — outside this task's scope):** at the impeller TE there
> are **15 main + 15 splitter = 30 blades**. `num_blades=15` is the right *main*-blade count, but
> any **slip correlation** keyed on blade number must see the blade count *at the exit*, which is
> **30**. If `num_blades=15` feeds slip, σ is underestimated and work with it. **This wants a
> check against `turbodesign/centrifugal/slip.py`** — noting R12 (2026-07-13) already **refuted
> slip** as the cause of the residual, so this is a correctness question, not a residual
> explanation.

### NASA's own words confirm the hot/cold mix (Read-Me §5.1 p.11, §4.6 p.11)

> *"The Design-Intent parameters are taken directly from Medic et al. [1]; the **As-Manufactured
> parameters were extracted from a three-dimensional scan of the HECC impeller**."*
> *"The impeller solid model contained in the data archive is an accurate representation of the
> As-Manufactured Impeller at **cold, unloaded conditions**."*
> *"[The Design-Intent Geometry] is the intended shape of the impeller at **hot, loaded
> conditions**."*

**The scan is of the cold part ⇒ Table 3's AM column is COLD; its DI column is HOT. Confirmed
from NASA's prose AND independently from the coordinates.**

NASA further asserts (§4.6 p.10) the DI/AM differences *"are too great to be attributed to errors
in the hot-to-cold transformation process."* **For the exit radius specifically, that assertion
does not survive measurement.** The read-me itself states (§6.1.3 p.13) that the cold->hot
deformation *"is most notable near the trailing edge, where the total displacement is
approximately **0.040 in**."* The DI−AM exit-radius gap is **0.016 in — comfortably inside a
0.040 in deformation.** The claim stands for the splitter LE metal angle (§2 measures it as real);
**it does not stand for the exit radius.**

---

## 6. ⚠️ AMENDMENT TO §4 — on new FACTS, still before any agreement check

> **Still true at this line: I have run NO solve and changed NO model input.** What follows
> revises §4 because the read-me supplied **facts I did not have when I wrote it** — not because
> of any agreement result. Revising on facts is legitimate; revising on agreement is not. §4 is
> left standing, unedited, so the change is auditable.

Two facts overturn part of §4's argument (c):

1. **Read-Me §6.1 p.13:** *"The differences between the As-Manufactured and Design-Intent
   geometries are **isolated to the impeller**, and there is **good agreement** between
   Design-Intent and As-Manufactured geometries for the diffuser vanes and the EGVs."*
   ⇒ My §4(c) objection — that splicing an AM impeller into a DI stage builds "a fourth machine
   that was never manufactured" — **is too strong.** NASA states the diffuser/EGV are common.
   The splice is **legitimate**, and reduces to swapping the impeller alone.
2. **Read-Me §6.1.3 p.13:** *"The As-Manufactured **Hot** impeller coordinates are **recommended
   for use** in numerical simulations of the HECC at 100 percent corrected speed."* The AM Hot
   set was produced by a **coupled FEA+CFD fluid-structure-interaction** cold->hot transformation
   (by Q. Zhuang, Siemens). ⇒ NASA's own recommendation is **AM Hot**, and it is a genuinely hot,
   loaded geometry — not a bench part.

### 📌 AMENDED RECOMMENDATION

- **§4 items 1 and 2 are WITHDRAWN.** The physically-correct geometry for the HECC **impeller**
  is the **As-Manufactured (Hot, With Fillets)** set, spliced onto the DI diffuser/EGV/flowpath —
  which NASA states are common. It is the only set that is simultaneously (i) the tested hardware,
  (ii) at the running state, and (iii) NASA-recommended.
- **§4 items 3, 4, 5, 6 STAND unchanged**, and item 5 now matters more, not less:
  Read-Me §4.6 p.10 states *"**Numerical simulations show that the Design-Intent Geometry
  achieves improved performance relative to the As-Manufactured Geometry.**"*
  ⇒ **NASA confirms, independently and in advance, that DI -> AM moves performance DOWN.** The
  model is +1.94 % HIGH. **The switch is predicted to move the residual toward zero before it is
  run.** That is precisely the configuration in which a favourable result is worthless as
  evidence.
- **Therefore: make the switch because it is right, and pre-commit to reporting it as a BAND, not
  a validation.** If the residual shrinks, that is the *expected* direction and must be reported
  as "geometry-definition uncertainty of size X", never as corroboration. If it *grows* or
  *changes sign*, that is genuinely informative — it would mean the geometry error and the model
  error have opposite signs, and the residual is *worse* than +1.94 % once geometry is corrected.
- **§4(a) is unaffected and absolute: NEVER solve on the Cold set.**
- The email's request should be **re-scoped**: the archive already contains the AM Hot impeller.
  What is still missing is an **as-manufactured hot FLOWPATH** (hub/shroud). The AM Hot directory
  ships blades only, so an AM-impeller solve still borrows the **DI hot flowpath** — and b₂ and
  r₂ both come from that flowpath. **That is the real remaining gap, and §5 shows the exit-radius
  justification originally given for the request should be struck.**

---

## 7. THE INSPECTION REPORTS — as-built scatter

`Inspection Reports/HECCimpeller_AG0000050_BLADE_INSPECTION.pdf`, 51 pp. Header, verbatim:
*"Part name: UTRC IMPELLER — Part number: AG0000050 — Subject: PRELIM INSPECTION —
Linear units: Inches — Angular units: Degrees (360) — Description: PRELIM INSPECTION: UTRC
AG0000040. **3 EQUALLY SPACED BLADES. 7 STREAMLINES PER BLADE.** — Number of points: 17305"*
(CMM, TURBOCAM Aerospace, measurement date 11-15-2010).
⚠️ Note the part-number mismatch **in NASA's own header**: file/part = **AG0000050**, description
= **AG0000040**. Unresolved; flagged only.

It is a **profile-of-surface** inspection: tolerance **±0.0020 in** on every feature.
All 24 feature-control frames, parsed (`lo/hi actual` = the as-built deviation envelope):

| feature | n pts | tol (in) | actual (in) | % of tol | result |
|---|---|---|---|---|---|
| **SBLADE_TE1** | 140 | ±0.0020 | **±0.0033** | **165.7** | **FAILED** |
| **MBLADE_TE1** | 120 | ±0.0020 | **±0.0021** | **103.5** | **FAILED** |
| MBLADE_TE2 / TE3 | 120 | ±0.0020 | ±0.0017 | 87.3 / 84.4 | Passed |
| SBLADE_TE2 / TE3 | 70 | ±0.0020 | ±0.0011 / ±0.0007 | 56.3 / 37.4 | Passed |
| MBLADE_SS (×4) | ~1610 | ±0.0020 | ≤±0.0012 | ≤59.5 | Passed |
| MBLADE_PS (×2) | ~1627 | ±0.0020 | ≤±0.0011 | ≤57.3 | Passed |
| MBLADE_LE (×3) | 120 | ±0.0020 | ≤±0.0007 | ≤34.9 | Passed |
| SBLADE_PS (×3) | 1085 | ±0.0020 | ≤±0.0009 | ≤47.1 | Passed |
| SBLADE_SS (×3) | ~1043 | ±0.0020 | ≤±0.0006 | ≤31.9 | Passed |
| SBLADE_LE (×3) | 70 | ±0.0020 | ≤±0.0005 | ≤24.8 | Passed |

**22 Passed, 2 Failed. Both failures are TRAILING EDGES** — the splitter TE1 at 166 % of
tolerance is the worst feature on the part.

### Is the scatter large enough to matter at the 1.94 % / 0.16 % scale? **NO.**

- **On blade angle:** the worst deviation is **0.0033 in**, and β is a *derivative*. Over the
  clean [65 %, 88 %]M fit window the meridional lever arm is ~1.1 in, so a full 0.0033 in
  tangential displacement of the TE maps to **Δβ₂b ≈ atan(0.0033/1.1) ≈ 0.17°**. Even against a
  short 0.75 in lever arm it is **≈0.25°**. The model's existing β₂b uncertainty is **~1.5°**
  (`11-blade-angle-discrepancy.md` §4) ⇒ **manufacturing scatter is ~6–9× smaller than the
  uncertainty already carried.** It is invisible at the 1.94 % scale.
- **On thickness:** PS and SS each within ±0.0012 in ⇒ thickness envelope **±0.0024 in** on a
  shroud t_max of 0.128 in = **±1.9 %**. Blockage scales with thickness, so this is a
  sub-0.2 % area effect — **at or below the ±0.16 % band.**
- **Blade-to-blade (3 blades measured):** MBLADE_SS = 0.0006 / 0.0008 / 0.0012 in — a factor ~2
  spread, but all ≤0.0012 in. **No blade is an outlier at a scale that matters.**

### As-built TIP CLEARANCE — a real finding, from the data not the prose

Parsed from `HECCvanedData_12MilExitClearance.csv` (147 readings, units **MIL = 0.001 in**):

| channel | meaning | min | max | mean | sd |
|---|---|---|---|---|---|
| `TCIN1` | inducer tip clearance | 8.733 | 10.291 | **9.356** | 0.389 |
| `TCKN1` | knee tip clearance | 7.122 | 11.333 | **9.379** | 1.068 |
| `TCEX1` | **TE tip clearance (measured)** | 8.505 | 9.489 | **9.052** | 0.206 |
| `TCEXSET` | TE clearance (**set/intended**) | 11.505 | 12.489 | **12.052** | 0.206 |

**`TCEXSET − TCEX1` = 3.000000 mil on every one of the 147 readings** (min = max = 3.000000).

The read-me (§6.2.1) explains exactly why:
> *"Due to the eccentricity of the impeller relative to the shroud, the tip clearance at the
> impeller trailing edge ... **TCEX1 was set such that the maximum clearance value around the
> circumference was equivalent to the intended value for clearance.** ... the value for TCEX1 was
> equal to 0.009 in. Because the difference between TCEX1 and the maximum clearance value is
> 0.003 in., the maximum clearance would be 0.012 in."*

⇒ **The "12 mil" configuration is 12 mil at its MAXIMUM, not everywhere.** The single probe reads
**~9 mil**; the gap runs **9 -> 12 mil around the circumference** (eccentricity 3 mil), so the
**circumferential mean is ~10.5 mil, not 12.**

`data/hecc/MAP_README.md:97-99` already records this ("maximum 0.012 in. (12 mil) clearance at the
impeller trailing edge ... circumferential min-to-max variation ≈0.003 in. at TE") — **the archive
confirms it, and the ledger is not stale.**

> 🔎 **OPEN ITEM (flagged, not resolved):** if the model feeds **12 mil** to a clearance-loss
> correlation, it is using the **circumferential maximum** where the correlation wants a
> representative (≈ mean) gap of **~10.5 mil** — a **~14 % overestimate of the clearance gap**.
> **Sign check: that makes the model LOSE MORE and PR LOWER.** The model is already **+1.94 %
> HIGH**, so this error is pushing the residual *toward* zero — i.e. **fixing it would make the
> disagreement WORSE.** That is the direction that cannot be dismissed as motivated reasoning,
> and it is worth a look. (Note `TCKN1` sd = 1.068 mil, 5× `TCEX1`'s — the knee gap is the least
> repeatable of the three.)

---

## 8. THE VANELESS FLOWPATH — complete; one part is NOT shared

`HECC Vaneless Configuration/Coordinates/` contains **only** `notes.txt` and
`Vaneless Hub and Shroud - Baseline Metal Inlet (Hot)/` with exactly two files:
`HECCvanelessCoordinates_flowpathCoordinates_hub.txt` (350 pts) and `...shroud.txt` (350 pts),
both `x r` in **inches**, hot.

**Verdict: COMPLETE ENOUGH to build a vaneless meanline case.** Evidence:

| check | measured | archive/Table 6 | Δ |
|---|---|---|---|
| Impeller Exit Rating Plane radius reached? | r = 9.108 in lies inside both walls | 9.108 in | — |
| **Rating-plane span** (r = 9.108, **RADIAL** station ⇒ along **x**) | x_hub = 5.2662, x_shr = 4.7862 ⇒ **0.480 in** | **0.481 in** | 1 mil |
| **Stage-exit span** (**AXIAL** station ⇒ along **r**) | hub r = 11.8686, shr r = 12.1818 ⇒ **0.3132 in** | **0.313 in** | 0.2 mil |
| Stage Exit hub radius | 11.8686 in | 11.869 in | 0.4 mil |
| Stage Exit shroud radius | 12.1818 in | 12.182 in | 0.2 mil |

> 📎 **This single flowpath is a live worked example of CLAUDE.md rule 4 and of why "never branch
> on *does this station look axial*" is the right rule.** The **same file** contains a **radial**
> station (impeller exit rating plane, span along **x** = 0.480 in) and an **axial** station
> (stage exit, span along **r** = 0.3132 in). Both reproduce Table 6 to ≤1 mil **only when each is
> measured on the correct axis**. `A = 2πr·b·(1−blockage)` covers both without a branch.

**What is missing / what to watch:**
1. **No impeller coordinates** in the vaneless directory. Not a gap — `notes.txt` reads, in full:
   *"See vaned configuration for impeller coordinates."*, and Read-Me §7.1 confirms
   *"The impeller is unchanged throughout the configurations."*
2. **⚠️ The vaneless SHROUD is a DIFFERENT PART from the vaned shroud — do not reuse it.**
   Vaneless shroud max r = **12.1818 in**; vaned shroud max r = **12.3050 in** (Δ = 0.123 in).
   The **hub is shared** (vaneless vs vaned hub: max|diff| = **5e-6 in**, i.e. identical to
   rounding). A case built by swapping only the diffuser model, while keeping the vaned shroud,
   would be **0.123 in wrong at the stage exit** and would fail silently.
3. **No vaned-diffuser/EGV geometry applies** (by construction) — the vaneless stage exits at
   r = 12.182 in vs the vaned/EGV 12.305 in.
4. Data is present: `HECCvanelessData_baselineMetalInlet_12MilExitClearance.csv` +
   `HECCvaneless_baselineMetalInlet_metaData.csv`, plus a separate transition-duct set
   (`HECCtductData_TD00_allClearance.csv` has **multiple clearances**, not just 12 mil).
5. **Provenance is clean here** — Read-Me §4.6 p.11: *"**No discrepancies have been found between
   the vaneless diffuser hardware, solid model, and coordinates.**"* This is the one component
   with no DI/AM ambiguity at all.
6. Read-Me §5.2: vaneless peak efficiency measured at **11 lbm/s inlet, PR = 4.55, η_isen =
   83.8 %** (baseline metal inlet) vs **82.6 %** (plastic inlet) — *"which implies a notable
   effect from heat transfer."* **A vaneless case must state which inlet it models; the two
   differ by 1.2 pts of efficiency, which is ~7.5× the vaned stage's ±0.16 % PR band.**

---

## 9. Errata found in the archive itself (flagged, low-stakes)

1. **Read-Me §6.1.1 p.13**: *"The column headers x and r are the axial and radial coordinates,
   respectively, given in **inches and radians**."* — **wrong for `r`.** Measured: vaned shroud
   max r = **12.3050 in** = Table 5's *"Exit Shroud Radius 12.305 in"*; vaned hub max r =
   **11.8687 in** = Table 5's *"Exit Hub Radius 11.868 in"*. **Both flowpath columns are inches.**
   ("radians" is correct only for the *blade* files' `R*THETA`, where θ is in radians.)
2. **Blade inspection PDF header**: part number **AG0000050**, description *"PRELIM INSPECTION:
   UTRC **AG0000040**"*. Mismatch unresolved.
3. **Read-Me §4.6 p.10** claims the DI/AM differences are *"too great to be attributed to errors
   in the hot-to-cold transformation"* — **not true of the exit radius** (§5): the 0.016 in gap is
   inside the read-me's own 0.040 in TE deformation.

---

## 10. Summary — every candidate vs the thing we are trying to explain

Anchor, quoted from `docs/paper/CURRENT-NUMBERS.md` §1 and §2 (generated; **not** retyped from
memory):

> | machine | measurand | model PR_tt | measured PR_tt | **signed error** | measurement band (2σ) | k = err / band |
> | **NASA HECC** (design point) | **STAGE**, MEASURED (Braunscheidel 2014) | 4.806221 | 4.6847 | **+2.59 %** | ±0.16 % *(STATED)* | **16.4×** |

> | quantity | model | measured | error | error / (2σ) | verdict |
> | **stage PR_tt** | **4.806220575239092** | 4.6847 ± 0.0074 *(STATED)* | +0.121521 | **16.4×** | **FALSIFIED beyond the instrument** |

> ⚠️ **RE-QUOTED FROM THE GENERATOR AFTER W3c F1.** The anchor read **4.77581004112902
> (+1.94 %, 12.3×)** when this section was written on 2026-07-17; F1 (`f0c8618`) corrected the
> vaned-diffuser chord and moved it. The **exoneration table below was computed against the
> +1.94 % residual** and its "vs residual" column has not been recomputed — the candidates are
> all ≤1/10 of either residual, so no verdict flips, but the ratios are pre-F1.

| candidate | measured size | effect on work/PR | vs +1.94 % residual | verdict |
|---|---|---|---|---|
| **Impeller exit radius** (Hot vs Hot) | +0.0021 in (+0.025 %); ≤0.007 in (0.08 %) per span | ≤0.16 % (∝ r₂²) | **≤1/12.3** | **EXONERATED** — the "−0.016 in" is hot-vs-cold |
| **b₂** | our 0.60925 in vs archive 0.60900 in (+0.041 %) | +0.04 % on A₂ | **1/51** | **CORRECT** |
| **Blade count** | 15/15, both DI and AM | — | — | **CORRECT** (diffuser is 20/20; EGV 60) |
| **Backsweep at TE** | AM−DI = −0.35° main / −1.56° splitter | ≲2 % (at 1.5° existing unc.) | inside existing uncertainty | **not a new lever** |
| **Blade thickness** (shroud, fillet-free) | +0.005 in (+4 %) | <0.2 % via blockage | ~1/10 | **too small** |
| **Hub fillet** | +0.171 / +0.200 in on t_max at hub | blockage only — needs quantifying | plausibly ~0.5 % | **worth computing as a band** |
| **As-built profile scatter** | ≤0.0033 in (2 TE features out of tol) | Δβ₂b ≈ 0.17–0.25° | ~6–9× below existing β unc. | **immaterial** |
| **Splitter LE metal angle** | **up to +6.2° at mid-span** (real, survives every window) | incidence/loss, **not Euler work** | **the one real geometry difference** | **REAL — but a LOSS-side lever** |
| **Tip clearance** | model 12 mil = circumferential **max**; mean ≈10.5 mil | ~14 % gap overestimate ⇒ PR **too low** | pushes residual **toward** zero | **would make disagreement WORSE — investigate** |

**No geometry candidate found this session is large enough to explain a +1.94 % PR residual at
12.3× the instrument band.** The largest real geometric difference — the splitter LE metal angle —
acts on **incidence and loss**, not on Euler work, and `11-blade-angle-discrepancy.md` §5 already
identifies **~6–7° of one-signed unexplained positive incidence** as *"the last open item, and it
is a loss-model question, not a geometry question."* **This session's measurements are consistent
with that verdict and do not overturn it.** The falsification stands.

