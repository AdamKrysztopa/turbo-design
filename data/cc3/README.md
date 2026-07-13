> **UPDATE 2026-07-11:** the `speedline.csv.MISSING` placeholder referenced below has been REPLACED by `speedline_digitized.csv` (vector-digitized from the published figures; see `data/DIGITIZED_README.md` for method, calibration and uncertainty). Digitized data is NOT tabulated data -- every row carries a `method` column.

---

# NASA CC3 — 4:1 Pressure Ratio Centrifugal Compressor

Primary first validation case (`docs/centrifugal/02-tdd-plan.md`, Slice 0.3;
`research/notes/03-validation-cases.md`, "RECOMMENDED FIRST").

Designed by Allison (DDA) as an exact geometric scale-up of a 1.658 kg/s (3.655 lbm/s)
engine compressor to a 4.54 kg/s (10 lbm/s) rig. Tested at NASA GRC. Conventional 50°
constant backsweep, no exotic lean, moderate PR ~4, work factor 0.60 — the field's reference
meanline-code validation case, and NASA's own explicit baseline for the HECC program.

## Files

- `geometry.yaml` — impeller + diffuser meanline geometry, SI units.
- `design_point.yaml` — design speed, mass flow, PR, efficiency, inlet conditions.
- `speedline.csv.MISSING` — no tabulated speedline data located; see that file for what
  was searched and what would be needed.

## Provenance

All numbers transcribed and cross-checked directly against local PDF text
(`pdftotext -layout`) on 2026-07-11, not copied blind from the survey note.

1. **Kulkarni, S., Beach, T.A., Skoch, G.J. (2014)**, *Computational Study of the CC3
   Impeller and Vaneless Diffuser Experiment*, NASA/AIAA.
   `research/papers/kulkarni_2014_AIAA_cc3-vaneless-cfd.pdf`
   — PRIMARY source. Table 1 ("CC3 impeller design parameters") = blade counts, radii,
   blade heights, backsweep, corrected speed/flow, tip speed. Section II text = measured
   tip clearance schedule, hub/diffuser axial offset. Section III/IV text = inlet P0/T0
   test conditions, plenum pressure. Figs. 2/8/9/10 = performance plots (not tabulated).

2. **Medic, G., Sharma, O.P., et al. (2017)**, *High Efficiency Centrifugal Compressor for
   Rotorcraft Applications*, NASA/CR-2014-218114/REV1.
   `research/papers/medic_2017_NASA-CR-2014-218114-REV1_hecc-rotorcraft.pdf`
   — SECONDARY, used only for the values Kulkarni doesn't give: Table 1's "CC3 (Existing
   rig)" column supplies Dmax/D2, R1H/R1S, R1S/R2, exit swirl angle, exit Mach, exit
   temperature, work factor, tip clearance (nominal/design, distinct from Kulkarni's
   measured-minimum schedule), fillets, and polytropic efficiency floor. Cross-checked:
   every value this table shares with Kulkarni (blade counts n/a, PR~4, work factor 0.60)
   is consistent between the two sources.

3. **McKain, T.F., Holbrook, G.J. (1997)**, *Coordinates for a High Performance 4:1
   Pressure Ratio Centrifugal Compressor*, NASA CR-204134.
   `research/papers/mckain_1997_NASA-CR-204134_cc3-coordinates.pdf`
   — NOT transcribed. This is an 82-page SCANNED PDF with no embedded text layer
   (confirmed: `pdftotext` on this file yields no extractable body text, only whatever
   OCR layer may or may not exist — not checked further in this pass). It is the only
   source that would give hub/shroud full flow-path coordinates and true blade-angle
   distributions (including the inducer tip angle, see below). OCR or manual
   transcription was out of scope for this transcription pass.

## Units

SI throughout the YAML files (meters, degrees, Pa, K, kg/s, m/s, rpm). Original units
(inches, °F, psia, lbm/s, mil) are preserved in inline comments alongside every converted
value, with the conversion shown.

## MISSING — must be sourced or derived (do not fabricate)

- **Inducer tip blade angle** (β1,shroud). Explicitly flagged in
  `research/notes/03-validation-cases.md`: "not in the Kulkarni table — see McKain &
  Holbrook coordinates." Confirmed absent from Kulkarni Table 1 and body text in this
  pass. **Only recoverable from the scanned McKain & Holbrook coordinates** (OCR/manual
  transcription of blade section geometry), or from a different CC3-specific source not
  yet located. This is the single most important missing geometric input for a meanline
  code and is called out per the task instructions.
- **`r_le_hub_m`** — impeller LE hub radius. Not directly tabulated. Kulkarni Table 1
  gives LE shroud radius (105 mm) and inlet blade height (64 mm); a naive
  `105 - 64 = 41 mm` is geometrically only valid for a purely axial/radial inducer cross
  section and was NOT written into `geometry.yaml` as `r_le_hub_m` — left `null` there,
  with the derivation noted as unverified. Needs confirmation from CR-204134 coordinates
  or an explicit hub-radius figure.
- **Vaned diffuser (config B) geometry** — vane count, wedge angle, LE/TE radii. Kulkarni
  2014 covers only the vaneless configuration in geometric detail; the vaned "4:1 stage"
  config is mentioned in `research/notes/03-validation-cases.md` (Fig. 2 uses it) but no
  table of its geometry was located in the reviewed PDFs. Left `null` in `geometry.yaml`.
- **Speedline (tabulated mdot/PR/eta)** — no numeric table exists in the reviewed sources;
  everything is plot-only (Kulkarni Figs. 2, 8). See `speedline.csv.MISSING`.
- **`eta_adiabatic_tt` at the design point** — Kulkarni's text gives only relative CFD-vs-
  data deltas at the "near-peak-efficiency" point (e.g. "8.3 points lower... than the
  data"), never the data point's absolute value. Left `null` in `design_point.yaml`.
- **Exit corrected flow rate: minor cross-source discrepancy.** Kulkarni Table 1 says
  1.36 kg/s (3.0 lbm/s); Medic Table 1's CC3 column says 3.1 lbm/s (1.406 kg/s). Both
  recorded verbatim in `design_point.yaml` with a note; Kulkarni is treated as
  authoritative for CC3 (it is the CC3-specific paper) but this is NOT independently
  resolved — flagging rather than picking silently.
- **`Dmax_over_D2`, `R1H_over_R1S`, `R1S_over_R2`** — sourced from the Medic (HECC) paper's
  comparison table rather than a CC3-specific paper, since no CC3-specific source with
  these ratios was located. Values are for CC3 specifically (the table's "CC3 (Existing
  rig)" column), not derived or approximated.

No number in `geometry.yaml` or `design_point.yaml` was invented, interpolated, or
digitized from a plot. Every non-null value has an inline source citation.
