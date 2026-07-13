# HECC measured performance map — provenance

Source: NASA/CR—2014-218114/REV1, Medic et al., "Aerodynamic Design and Analysis of a
High-Efficiency Centrifugal Compressor" (`research/papers/medic_2017_NASA-CR-2014-218114-REV1_hecc-rotorcraft.pdf`).
Secondary source used only to pin down the suppressed-inlet plenum pressure:
Braunscheidel et al. 2014, `research/papers/braunscheidel_2014_AIAA_hecc-stage-performance.pdf`.

## What Appendix A actually contains (read this first)

Appendix A ("Tabulated Data for Key Figures", report p.163, `_medic_raw.txt` lines ~7622-8395)
does tabulate numbers, not just plots — but **only one table holds real measured data with a
pressure ratio / efficiency map**, and it covers a single speed:

- **Table A.4** ("Data for Figure 118, Figure 119 and Figure 120"), part **(a) Data** — the
  actual measured 100% Nc speedline (20 points, inlet corrected flow rate, PR_tt, adiabatic
  eta_tt, polytropic eta_tt). Part (b) of the same table is "Pre-test CFD LEO" — not used here.
- No other table in Appendix A tabulates *measured* PR/efficiency vs. flow at 70/75/85/90/95/105%
  Nc, even though the report body plots exactly that multi-speed map in **Figure 107** (PR) and
  **Figure 108** (temperature ratio) — those figures are described in the List of Figures but are
  **not among the figures Appendix A tabulates** (the appendix's table index only covers Figures
  48-50, 118-130, 140-151, 154-157, 162-164, 186-189, 195, 204).
- Tables **A.3** (Fig. 50 & 162), **A.16** (Fig. 163), and **A.17** (Fig. 164) *do* span
  85/90/95/100/105% Nc with PR_tt/eta_tt columns, but every one of them is explicitly a **CFD**
  curve ("ambient inlet PT", "suppressed inlet PT ... steady", "... unsteady" — post-test UTCFD
  runs used to compare against the data in those figures, not the data itself). This is confirmed
  numerically: at 100% Nc, Table A.16(d) gives PR=4.83/eta_tt=86.3% and Table A.3(d) gives a
  similar CFD-high value, both well above the report's own stated *measured* design point
  (PR=4.68, eta_tt≈82.2%, Table A.4a / Table 5 / Executive Summary), consistent with the report's
  text noting CFD over-predicts efficiency by several points versus data.
- **Result: the full multi-speed measured compressor map (70/75/85/90/95/100/105% Nc) is only
  available in this report as plotted figures (107, 108, 109, 110), not as tabulated numbers.**
  Digitizing those plots would violate the "no digitizing from plots" instruction, so
  `map_vaned.csv` below contains only the one speed (100% Nc) that Appendix A tabulates as real
  data. This is a real limitation of the source, not an extraction gap — flagged loudly per task
  instructions.

## Vaneless configuration — not in `data/hecc/`. NOT TESTED *IN THE 2017 PROGRAM* — but tested LATER.

> ## 🛑 THE HEADING HERE USED TO READ *"Vaneless configuration — NOT tested"*, UNQUALIFIED.
> **The body sentence below was always correctly scoped (*"in this program"*) and is still true of
> Medic 2017. The HEADING was not, and nothing in this repo recorded that the test WAS SUBSEQUENTLY
> DONE.** (E-R8, `docs/centrifugal/36-r8-result.md` §5.)
>
> **`research/papers/harrison_2023_GT2023-103128-slides_hecc-vaneless.pdf` — Harrison, McNichols &
> Blaha, GT2023-103128 (ASME Turbo Expo 2023), *"…High Efficiency Centrifugal Compressor VANELESS
> DIFFUSER and Transition Duct Configurations"* — IS HELD IN THIS REPO AND REPORTS THAT TEST.**
> Its own parameter table lists *"Diffuser Vane Count: n/a"*.
>
> ### ⭐ WHY THIS MATTERS MORE THAN ANY OTHER OPEN ITEM
> HECC is currently the project's **STAGE** measurand, and that is the **confound the paper has to
> argue around** (Eckardt and CC3 are impeller-only). **A HECC VANELESS map would remove the stage
> confound entirely and give all three machines in ONE impeller-only measurand — the clean
> three-machine comparison this project has never had.**
>
> **The DATA is not digitized here and its availability is UNVERIFIED.** → `docs/BLOCKED.md` §3e.
> **Do not treat the vaneless map as unobtainable. Treat it as UNTRIED.**

Per the
Executive Summary (p.iii) and Section 12.1 ("Test Impeller With a Vaneless Diffuser", p.161-162,
`_medic_raw.txt` line 7593): "An experimental program with a vaneless diffuser is recommended..."
— it is listed as future work/recommendation, not something performed. Table A.21 (Fig. 204) does
tabulate an impeller-only adiabatic efficiency vs. flow curve labeled "Vaneless Steady CFD UTCFD",
but this is (a) CFD-only, no measured "data" series exists for it, and (b) impeller efficiency
only — no PR/eta_tt stage map. **`data/hecc/map_vaneless.csv` was NOT created** — there is no
measured vaneless map in this source to transcribe. (Note: the peak-eta reference value given in
the task, PR≈4.55/eta≈83.8%/~11 lbm/s, does not match anything found in this report; it likely
originates from a different source such as the CC3 legacy vaneless data referenced in Fig. 3, not
from HECC's own — nonexistent — vaneless test.)

## Files

- `map_vaned.csv` — 20 points, 100% Nc only, vaned (final) configuration. Columns:
  `speed_pct,rpm,mdot_corr_kgs,PR_tt,eta_tt,eta_poly`. Transcribed verbatim from Table A.4(a),
  converted to SI (see below). `eta_tt`/`eta_poly` are fractions (0-1); the source table reports
  them as percent (e.g. 82.1689 → 0.821689).
- `design_point.csv` — single measured design-point row, combining Table A.4(a)'s closest point
  (10.862 lbm/s inlet corrected) with Table 5 ("Comparison of Measured Data to Target Design
  Requirements", Nc=100%, 12 mil constant clearance, p.86) for work factor, exit Mach, exit swirl
  angle, and stall margin, which are not columns in Table A.4.
- No `map_vaneless.csv` (see above).

## Units and conversion

- Source uses **lbm/s** (inlet corrected flow rate) and **psia** (pressures). CSVs here use
  **kg/s**. Conversion: `kg/s = lbm/s * 0.45359237`.
- Design-point inlet corrected flow: 10.862 lbm/s → **4.9269 kg/s** (task's reference cited
  ≈4.92 kg/s — matches).
- Table 5's exit corrected flow (3.0 lbm/s) converts to 1.3608 kg/s; included in
  `design_point.csv` as `mdot_corr_exit_kgs` for reference — do not confuse with the inlet-corrected
  column used in `map_vaned.csv`.
- No pressures are stored numerically in these CSVs (PR is a ratio, dimensionless); psia values
  below are for provenance only.

## Tip clearance

All performance data (Table A.4, Table 5, and the multi-speed speedlines in Fig. 107-110) was run
with **maximum 0.012 in. (12 mil) clearance at the impeller trailing edge / exit** (inlet clearance
≈0.010 in., knee clearance ≈0.0125 in.; circumferential min-to-max variation ≈0.003 in. at TE).
Source: `_medic_raw.txt` lines 4091-4099, and Table 5 caption ("12 mils constant clearance").

## Inlet condition — suppressed inlet, easy to miss

The rig was tested with a **suppressed inlet**, not standard-day ambient, because of rig axial
thrust-balance limits (`_medic_raw.txt` line 4093). Per Braunscheidel 2014 (secondary source,
since the exact psia figure did not OCR out of a plot in the primary PDF text extraction):
plenum total pressure **p0,0 ≈ 11 psia** (vs. 14.7 psia standard day / the 14.7 psia figure quoted
in the HECC *mechanical design* target table, which is NOT the actual test condition). All PR_tt
and efficiency values in `map_vaned.csv` / `design_point.csv` are suppressed-inlet measured values;
they are corrected-flow/corrected-speed quantities but the absolute inlet total pressure was ~11
psia, not 14.7 psia. This matters for any dimensional (non-corrected) reconstruction.

## Measurement station for PR (previously unresolved — resolved here)

Per the report's nomenclature (`_medic_raw.txt` lines 994-1002) and Section 8.2.2 text
("Total pressure ratio ... for the compressor from impeller inlet to EGV exit is shown in
Figure 107", line 4374):

- Station 1 = impeller inlet (the reference/inlet station for corrected flow and for PR).
- Station 4 = **EGV (exit guide vane) exit** — the full stage exit, downstream of both the vaned
  diffuser (Station 2a) and the EGVs (Station 3→4).

So **`PR_tt` in `map_vaned.csv` / `design_point.csv` is the full-stage total pressure ratio,
impeller-inlet to EGV-exit — not diffuser-exit-only and not impeller-exit-only.** Table A.4 is
explicitly the data behind Figures 118-120, which are stage-level (impeller-inlet-to-EGV-exit)
comparisons of data vs. CFD (separate tables, e.g. A.5, tabulate impeller-only PR/efficiency using
a different downstream station — not used here).

> ### ⚠️ THE TWO PRIMARY SOURCES USE DIFFERENT STATION SCHEMES, AND DIFFERENT INLET REFERENCES.
> *(E-R8, `docs/centrifugal/36-r8-result.md` §5. Recorded because two sources disagreeing is exactly
> the thing this project keeps getting bitten by — even when, as here, it turns out not to matter.)*
>
> - **Medic (CR-2014-218114/REV1)** §8.2.2, quoted above: *"from **impeller inlet** to EGV exit."*
> - **Braunscheidel (2014)**, Nomenclature + §V.B: stations are **`0, in` = inlet PLENUM** … `3, ex`
>   = EGV-exit rating plane, and the reported stage value is **`p₀,₃/p₀,₀` = 4.68** — **plenum**, not
>   impeller inlet.
>
> **CONSEQUENCE: NONE, and that is itself the evidence.** Both sources report **4.68**, and
> `design_point.csv`'s 4.6847 reproduces Braunscheidel to 4 decimals. Since total pressure is
> conserved through an ideal inlet duct, the two definitions can only differ by the **inlet-duct
> total-pressure loss** — and the fact that both land on the same number means that loss is
> **negligible or ignored by both reports**. **No number moves. The definition quoted above is
> Medic's, not Braunscheidel's, and it is not the one our value came from.**

## Design-point cross-check vs. reference values

Extracted from Table A.4(a), row at 10.862 lbm/s inlet corrected flow (100% Nc, rpm = 21,789 per
Figure 57 mechanical design spec, `_medic_raw.txt` line 2911):

| Quantity | Extracted | Reference | Match |
|---|---|---|---|
| rpm | 21,789 | 21,789 | PASS |
| PR_tt | 4.6847 | 4.68 | PASS |
| eta_tt | 82.17% | 82.2% | PASS |
| eta_poly | 85.53% | 85.5% | PASS |
| mdot_corr (inlet) | 4.9269 kg/s (10.862 lbm/s) | ≈4.92 kg/s (~10.85 lbm/s) | PASS |

**VERIFY: PASS.** All four reference values match the extracted Table A.4(a) design-point row to
within rounding, and independently match Table 5 ("Comparison of Measured Data to Target Design
Requirements") and the Executive Summary's stated measured values (PR=4.68, eta_poly=85.5%).
