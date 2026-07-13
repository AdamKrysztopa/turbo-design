# HECC Rig — Measurement Uncertainty

Purpose: give validation tolerances a traceable floor. A 1D meanline code cannot be
meaningfully validated tighter than the rig itself can resolve. This document extracts every
uncertainty/repeatability/accuracy figure stated in the primary sources — no engineering
judgement, no inferred or "typical" values. Where a quantity's uncertainty is not stated in
any source, that is recorded explicitly as a gap.

Sources consulted (full text search for "uncertainty", "accuracy", "repeatability", "error
band", "bias", "precision", "instrumentation", "±", "rake", "kiel", "thermocouple", "probe",
"confidence"):

- **[BR]** Braunscheidel et al. (2014), AIAA — `research/papers/braunscheidel_2014_AIAA_hecc-stage-performance.pdf`.
  This is the TEST paper and is the *only* source of the two sources below that contains a
  measurement-uncertainty analysis.
- **[MD]** Medic et al. (2017), NASA/CR-2014-218114/REV1 — `research/papers/medic_2017_NASA-CR-2014-218114-REV1_hecc-rotorcraft.pdf`
  (`research/notes/_medic_raw.txt`). Contains extensive discussion of **CFD model uncertainty**
  (turbulence-model spread, steady-vs-unsteady deltas, book-keeping from rig to engine scale —
  §9.6, Fig. 161, p.125) but **no instrumentation/measurement uncertainty** for the rig itself.
  Do not conflate the two — CFD uncertainty answers "how much do turbulence models disagree,"
  not "what can the rig resolve."
- **[UG]** Harrison et al., NASA/TM-20240003692/REV1 Data Archive User's Guide —
  `research/papers/harrison_2024_NASA-TM-20240003692-REV1_hecc-data-archive-guide.pdf`. No measurement-uncertainty content found;
  only a bibliography entry for an unrelated paper titled "...Including Uncertainty" (ref [10],
  Lou/Fabian/Key 2014) that is not reproduced in the guide itself.

All uncertainty figures below come from **[BR]**, Sections III–IV (pp. 4–11).

## 1. Quantity-by-quantity table

| # | Quantity | Uncertainty | Type | Confidence | Source (doc, section, page) |
|---|----------|-------------|------|------------|------------------------------|
| 1 | Total pressure ratio, PR_tt (p0,3/p0,0) | **± 0.0074** on 4.68 (design point, suppressed inlet p0,0 = 11 psia) → **± 0.16 % relative** | Combined (propagated from pressure-transducer + temperature-reference uncertainty below) | Not restated next to the table; underlying instrument uncertainties are stated as 2‑sigma / 95 % (see row 6) — reasonable to assume the same convention carries through, but the paper does not say so explicitly for this propagated number. **Treat "2σ/95%" for this row as inferred, not stated.** | [BR] Table 5, p. 11 |
| 2 | Adiabatic (total-to-total) efficiency, η_tt | **± 0.011 (fraction) = ± 1.1 percentage points** on η_tt = 0.822 (82.2 %) | Combined, propagated | Same caveat as row 1 | [BR] Table 5, p. 11 |
| 3 | Polytropic efficiency, η_p,tt | **NOT STATED.** Table 5 gives only the point value 0.855 (85.5 %); the uncertainty column is populated for PR, inlet flow, and η_tt but is blank for η_p,tt (and for η_ts, exit Mach, exit angle, stability margin, work factor). | — | — | [BR] Table 5, p. 11 (absence confirmed by inspection of the table) |
| 4 | Inlet corrected mass flow, ṁc,in | **± 0.1 lbm/s** on 10.85 lbm/s (design point) → **± 0.92 % relative** | Combined, propagated | Same caveat as row 1 | [BR] Table 5, p. 11 |
| 4b | Physical mass flow (orifice, pre-correction) | **± 0.1 lbm/s** (uncertainty, ASME-standard-based); **± 0.05 lbm/s day-to-day REPEATABILITY** (separately reported) | Uncertainty + separately-quoted repeatability | Not stated for this pair | [BR] §IV.A, pp. 5–6 |
| 5 | Rotational speed, N | Drive motor held to **± 1 rpm**; amplified through drivetrain gear ratio to **± 17 rpm** compressor-speed uncertainty on N_design = 21,789 rpm → **± 0.078 % relative** | Not classified (control-system tolerance, not statistical) | Not stated | [BR] §III, p. 4 |
| 6 | Total temperature, T0 | Isothermal-reference-block uncertainty: **± 2.3 R (≈1.28 K) inlet**, **± 2.5 R (≈1.39 K) stage exit** | Combined | **Explicitly stated: 2‑sigma, 95 % confidence level** | [BR] §IV.B, p. 6 |
| 7a | Flow angle / swirl — Station 2.2 (impeller-exit vaneless survey, 3-port cobra probe) | Manually nulled to **± 2°** of actual flow angle; probe calibration accuracy **± 1.0°** in laminar free jet; probe pressure accuracy **± 0.1 %** of measured jet total pressure. Note: this station's data were explicitly judged too uncertain for quantitative use — "used only for qualitative assessments," not in detailed component performance analysis. | Calibration accuracy (bias-type) | Not stated | [BR] §IV.B.2, pp. 6–7 |
| 7b | Flow angle — Station 2.4 (diffuser leading-edge Kiel-head vanes) | Calibrated over flow angles ± 20°; within an incidence range of **± 10°**, effect on measured total pressure ≈ **± 0.25 %** | Bias (calibration-derived sensitivity) | Not stated | [BR] §IV.B.3, p. 7 |
| 7c | Flow/yaw angle — Station 2.7 (diffuser exit, 6-probe technique) | Yaw angle estimated **± 3°**; probe immersion **± 0.02 in**, i.e. **± 3 % of span** | Estimated (paper's own word: "estimated to be") | Not stated | [BR] §IV.B.4, pp. 7–8 |
| 7d | Flow angle — Station 3.0 (12 exit rating rakes) | Kiel-head acceptance angle **> ± 20°**; rakes explicitly insensitive to yaw within that band, so **no yaw correction applied** | — | Not stated | [BR] §IV.B.6, p. 8 |
| 8 | Tip clearance | Capacitance (rub) probe measurement uncertainty **± 0.001 in** on a nominal design clearance of 0.012 in → **± 8.3 % relative** | Not classified ("estimated to be within") | Not stated | [BR] §III.A, p. 5 |
| — | Pressure instrumentation (general, scanning system) | **± 0.07 %** of transducer full scale → **± 0.011 psi** at inlet, **± 0.06 psi** at exit rakes | Combined | **2‑sigma, 95 % (same sentence as row 6)** | [BR] §IV.B, p. 6 |
| — | Work factor, ψ (ΔH0/U2²) | **NOT STATED anywhere** in [BR], [MD], or [UG]. | — | — | absence confirmed across all three sources |

## 2. Instrumentation description

- **Mass flow**: ASME-standard orifice plate, physical (uncorrected) flow.
- **Speed**: once-per-rev shaft pickup near the aft face of the impeller; corrected to standard
  day using plenum (Station 0) temperature. Drive is a 6,000 hp variable-frequency motor through
  a dual gearbox (outputs to 60,000 rpm).
- **Pressures**: scanning pressure measurement system common to all flow-path (rake and wall
  static) taps.
- **Temperatures**: referenced to an isothermal reference block. Inlet T0,0 is the average of
  redundant plenum thermocouples (Station 0); four circumferentially spaced pressure ports are
  averaged for p0,0.
- **Station 2.2** (impeller-exit vaneless survey, r2.2/r2 = 1.047): single 3-port cobra probe,
  traversed shroud-to-hub, manually nulled; calibrated in a steady laminar free jet, Mach 0.3–0.84,
  ± 20°.
- **Station 2.4** (main diffuser vane leading edge): 2 instrumented vanes, each with 7 Kiel-head
  total-pressure ports on equally spaced area centroids spanning passage height; calibrated Mach
  0.3–0.75 (test Mach numbers at this station actually exceed 0.75, i.e. outside the calibrated
  range), ± 20° flow angle.
- **Station 2.7** (diffuser exit, r/r2 = 1.368): two methods — (i) the same single cobra probe,
  one port at a time, at choke/design/near-stall; (ii) six simultaneous miniature cobra probes
  (50 % smaller heads) fixed at 15/25/50/75/85 % span, manually angle-aligned. Calibrated at
  Mach 0.4, ± 20° yaw.
- **Station 2.8** (EGV leading edge): Kiel-head total-pressure ports on 3 adjacent EGVs at
  25/50/75 % span; consistent port design with other stations but **no EGV-specific calibration
  performed**.
- **Station 3.0 (machine exit rating plane)**, ~0.13 EGV chords downstream of EGV trailing edge:
  **12 exit rakes**, each with **3 Kiel-head total-pressure elements** (10/50/92 % of passage
  height) and **2 Kiel-head total-temperature elements** (30/70 % of passage height); rakes
  yawed 15° from axial to match design-intent swirl; calibrated for Mach and acceptance-angle
  sensitivity.
- **Tip clearance**: capacitance probes at inlet (main-blade LE), knee (splitter LE), and exit
  (blade TE) locations, normal to local blade-tip geometry.
- **Data system**: 1 Hz scan rate; reported data are averages of 20 consecutive scans. Thermal
  equilibrium is verified by requiring tip clearance to be constant over a 15-minute window before
  data collection; minimum 2-minute dwell after any operating-point change.

## 3. Bias vs. precision, and confidence level

- The only place the paper explicitly states a confidence convention is for the base
  pressure-scanner and temperature-reference-block uncertainties: **"Uncertainties were based on
  2-sigma, 95% confidence level"** [BR, p. 6]. This is stated once, for the instrument-level
  numbers (± 0.07 % FS pressure, ± 2.3/2.5 R temperature). It is not explicitly repeated for the
  propagated design-point numbers in Table 5 (PR, ṁc,in, η_tt), though those are presumably built
  from the same measurement chain — this repo should **not** claim "2σ/95%" for the Table 5 row
  without flagging it as an inference (done above).
- The paper does **not** decompose any of its uncertainty figures into separate bias and
  precision components. Most figures are presented as single combined "± X" or "estimated to
  be" numbers.
- The **one and only explicit test-to-test repeatability figure** in the report is for physical
  (orifice) mass flow: **± 0.05 lbm/s day-to-day repeatability**, smaller than and reported
  separately from its ± 0.1 lbm/s uncertainty [BR, p. 5–6]. No repeatability figure is given for
  PR, efficiency, or temperature.

## 4. Implied floor on validation

Comparing the rig's own design-point uncertainty (Table 5, [BR] p.11) to the current bands:

| Quantity | Rig uncertainty (2σ, design pt.) | Current band | Ratio (band / rig unc.) |
|---|---|---|---|
| PR_tt | ± 0.0074 abs (± 0.16 %) | ± 0.15 abs (per task) / ± 0.2 abs (in `nasa-hecc.py` `VALIDATION_TOL`) | ~20–27× |
| η_tt | ± 1.1 points | ± 2 points (per task) | ~1.8× |
| η_p,tt | **not stated** | ± 3.0 points (`VALIDATION_TOL["eta_poly_percent_abs"]`) | cannot be checked — no rig figure exists |
| ψ (work factor) | **not stated** | ± 0.03 | cannot be checked — no rig figure exists |

**The rig-resolvable floor is:**
- **PR_tt**: ≥ ± 0.0074 (≈ ± 0.16 %) — anything tighter than this is unverifiable by the rig itself.
- **η_tt**: ≥ ± 1.1 percentage points (2σ) — this is the tightest defensible band; going below
  it would claim resolution the instrumentation doesn't have.
- **η_p,tt** and **ψ**: **no floor can be stated** — the source documents do not report an
  uncertainty for either quantity at any confidence level. Any tolerance chosen for these two is,
  by definition, still engineering judgement, not instrument-traceable. This is an explicit,
  confirmed gap, not an oversight in this search.

## 5. Bottom line

- PR band: current ± 0.15–0.2 is **~20–27× looser** than what the rig can resolve (± 0.0074).
  The rig does not force this band open — whatever is driving the ± 0.15/0.2 choice, it isn't
  instrument resolution. There is large room to tighten from a pure-metrology standpoint, though
  1D-meanline model fidelity may still justify keeping it loose for other (non-instrument)
  reasons.
- η_tt band: current ± 2 points is only ~1.8× the rig's own ± 1.1-point (2σ) uncertainty — this
  band is reasonably well matched to what the rig can actually prove. It could be tightened
  modestly (toward ~± 1.5 pts) but should not go below ~± 1.1 pts, and arguably not below
  something a bit larger than that once model uncertainty is added in quadrature (model
  uncertainty itself is not quantified anywhere in these sources either).
- η_p,tt and ψ bands: **not traceable to any stated rig uncertainty** — the report simply never
  quantifies measurement uncertainty for polytropic efficiency or work factor. Current ± 3.0 pts
  (η_poly) and ± 0.03 (ψ) bands remain, by necessity, engineering judgement until/unless a source
  states otherwise. This should be flagged as a known gap rather than backfilled with an assumed
  or "typical" number.
