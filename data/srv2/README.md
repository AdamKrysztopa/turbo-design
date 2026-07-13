> **UPDATE 2026-07-11:** the `speedline.csv.MISSING` placeholder referenced below has been REPLACED by `speedline_digitized.csv` (vector-digitized from the published figures; see `data/DIGITIZED_README.md` for method, calibration and uncertainty). Digitized data is NOT tabulated data -- every row carries a `method` column.

---

# Krain/SRV2 (SRV2-AB) — DLR Cologne, 6.2:1 Transonic Centrifugal Compressor

Transonic stress-test case (`docs/centrifugal/02-tdd-plan.md`, Slice 0.5;
`research/notes/03-validation-cases.md`, "4th: Krain/SRV2"). Best open geometry table of
any case in this batch — the only one that hands over the inducer tip blade angle directly,
so no derivation or OCR was needed. High relative Mach number at the inducer tip (M_rel > 1)
means this case needs a working shock/choke loss model to mean anything; not a first target.

## Files

- `geometry.yaml` — impeller + diffuser meanline geometry, SI units.
- `design_point.yaml` — 100% speed design point (50,000 rpm).
- `speedline.csv.MISSING` — no tabulated speedline located; plots only.

## Provenance

Verified directly against local PDF text (`pdftotext -layout`) on 2026-07-11.

**Zangeneh, M., Amarel, N., Daneshkhah, K., Krain, H. (2011)**, *Optimization of 6.2:1
Pressure Ratio Centrifugal Compressor Impeller by 3D Inverse Design*, ASME GT2011-46505.
`research/papers/zangeneh_2011_GT2011-46505_srv2-inverse-design.pdf`
— SOLE source used. Table 1 ("Rotor Design Parameters") supplies every geometry and
design-point number in this directory except efficiency and inlet stagnation conditions
(not given anywhere in this paper — see below). This is a design/CFD paper built around the
original SRV2AB experimental campaign (L2F-measured at DLR by Krain and co-workers); the
underlying test-data papers (Krain & Hofmann 1998; Eisenlohr et al. 2002; Krain et al. 2007)
are paywalled and were not retrieved into `research/papers/` — flagged in
`research/notes/03-validation-cases.md`.

## Units

SI throughout (meters, degrees, kg/s, m/s, rpm). Table 1's "26,5 deg." uses a European
decimal comma in the source PDF — transcribed as `26.5` in `geometry.yaml`, noted inline.

## MISSING — must be sourced or derived (do not fabricate)

- **Efficiency (`eta`)** at the design point. GT2011-46505 gives only a RELATIVE efficiency
  gain of the inverse-designed impeller over the original SRV2AB baseline ("higher by 2.5
  points at 100% speed"), never an absolute baseline efficiency number. The comparison maps
  (Figs. 14-15) are plots, not tables. Left `null` in `design_point.yaml`.
- **Inlet stagnation conditions (P0, T0)**. Not stated anywhere in GT2011-46505. Would need
  one of the paywalled DLR source papers. Left `null` in `design_point.yaml`.
- **Speedline (tabulated mdot/PR at 50k/40k/30k rpm)**. Fig. 4 (PR vs mdot) and Figs. 14-15
  (efficiency, PR vs mdot) are plot-only. See `speedline.csv.MISSING`.
- **Vaned diffuser (SRV2ABD1) geometry**. Not covered by this paper, which analyzes only the
  vaneless configuration ("unb"). `research/notes/03-validation-cases.md` names the vaned
  config but does not supply its geometry either.

No number in `geometry.yaml` or `design_point.yaml` was invented, interpolated, or
digitized from a plot. Every non-null value has an inline source citation.
