# HECC Meridional Flow-Path Coordinates (Hub / Shroud)

## Source

- Report: NASA/CR—2014-218114/REV1, "Numerical Simulations of the NASA Hybrid
  Wing Body Aircraft Environmental Control System Air Compression Device"
  (informally "HECC"), Medic et al., October 2017 revision.
- File: `research/papers/hecc_medic_2017_CR-2014-218114-REV1.pdf`
- Text used for extraction: `research/notes/_medic_raw.txt`
  (`pdftotext -layout` dump of the whole report), lines 10537-10838.
- Tables:
  - **Table C.1 — Flow Path, Hub** (report pages 213-216, i.e. the numbered
    footer pages in the PDF; Appendix C).
  - **Table C.2 — Flow Path, Shroud** (report pages 216-219).
- Appendix C intro text (line 10537-10546 of `_medic_raw.txt`):
  > "Appendix C.—Hot Coordinates ... The flowpath is defined by the curves of
  > the hub and the shroud parts of the flow passage from the inlet to the
  > outlet after EGV."

  This means Tables C.1/C.2 tabulate the **entire meridional path**: impeller
  inducer → impeller exducer → vaneless space → vaned diffuser → EGV exit —
  not just the impeller. This matters for anyone trying to locate the
  impeller trailing edge in these files (see Verification below).

## Units and conversion

The report tabulates `X` and `R` in **inches** (cylindrical coordinates,
x = rotation axis, origin x=0 at the main-blade leading edge of the
impeller). Values were converted to **metres** by multiplying by
**0.0254** (`x_m = x_in * 0.0254`, `r_m = r_in * 0.0254`). No rounding was
applied; the CSVs carry full IEEE-754 double precision from the conversion.

## Geometry variant: Hot, Design-Intent (only variant present in-document)

The appendix is explicitly titled **"Hot Coordinates"**. Elsewhere in the
report (Section 5.4, "Exit Guide Vane Mechanical Design", line ~3102 of
`_medic_raw.txt`):

> "The hot-to-cold transformation was done using 2D structural analysis.
> Axial loads due to thermals are accounted for..."

This confirms "hot" = the predicted **running/operating shape** (design
intent geometry deflected to operating temperature/speed via structural
analysis), used to build the CFD grids described in the appendix intro. The
"cold" (as-machined) shape is only mentioned conceptually as the starting
point of that hot-to-cold structural transform — **no cold or
as-manufactured coordinate table is tabulated anywhere in the report text**.
Appendix E.4 lists a "Hot Coordinates" file on a supplemental DVD not
included in the PDF; no analogous cold/as-built coordinate appendix exists.

**We could not find an As-Manufactured variant in this source.** The data in
this directory is therefore **Design-Intent, Hot** — the only variant NASA
tabulates in the report body. If an as-manufactured (post-build inspection)
flow path is needed, it is not in `hecc_medic_2017_CR-2014-218114-REV1.pdf`
and would have to come from a different source (e.g. the supplemental DVDs
referenced in Appendix E, which are not part of this repo's downloaded PDF).

## Extraction method

Each table is printed across several report pages, with each page laying
out the data in up to **3 side-by-side column pairs** (X, R) to save space.
The columns are a single continuous curve split column-major: column 1
(top-to-bottom) is immediately followed by column 2 (top-to-bottom), then
column 3, and this continues onto the next page. This was confirmed
programmatically: reconstructing the sequence this way gives a globally
increasing/continuous `x` (aside from a real near-vertical wall segment at
the impeller exit, see below), and the last point of one page-block always
connects smoothly to the first point of the next block/column.

No point was interpolated, smoothed, or invented. Every (x, r) pair in the
CSVs is a direct transcription (unit-converted) of a tabulated pair in the
PDF text layer. The parser raised on any malformed row; none occurred, so
**no rows were omitted**.

- `flowpath_hub.csv`: 350 points, transcribed from 4 page-blocks of Table C.1
  (3+3+3+1 columns).
- `flowpath_shroud.csv`: 310 points, transcribed from 3 page-blocks of
  Table C.2 (3+3+3 columns, last block partially filled).

## Files

- `flowpath_hub.csv` — columns `x_m,r_m`, hub wall, Design-Intent Hot, SI metres.
- `flowpath_shroud.csv` — columns `x_m,r_m`, shroud wall, Design-Intent Hot, SI metres.

## Verification (stop-gate)

Script: ad hoc, run via `uv run python`. First/last points:

- HUB:    first = (-0.127000, 0.062992) m, last = (0.297158, 0.301462) m
- SHROUD: first = (-0.127000, 0.128905) m, last = (0.297157, 0.312547) m

**Literal check as specified ("point of maximum radius on each wall = impeller
exit"): FAIL.**

- `r_hub_TE` (max-r) = 0.301464 m at `x_hub_TE` = 0.201778 m
- `r_shroud_TE` (max-r) = 0.312547 m at `x_shroud_TE` = 0.204601 m
- `dr` = 0.011083 m, `dx` = 0.002823 m
- Expected (NASA Table 2): r2 ≈ 0.2158 m on both walls, dx ≈ b2 ≈ 0.01547 m.
- **This does not match.** Root cause: as noted above, Tables C.1/C.2 cover
  the full path through the EGV exit, not just the impeller, so the global
  maximum radius is the **EGV/diffuser exit**, not the impeller trailing
  edge. The "max radius = impeller exit" heuristic is invalid for this
  particular pair of tables.

**Cross-check (diagnostic, not a substitute for the above): is the impeller
exit actually in the data, and is it self-consistent?** Yes. Table C.3
("Impeller Main Blade—Section 1", hub) gives the blade's tabulated
edge at x=5.265840 in, r=8.491524 in = (0.133752 m, 0.215685 m) — matching
NASA's stated r2 ≈ 0.2158 m almost exactly. In the hub/shroud flow-path
tables, this radius falls inside a genuine sharp step in the tabulation
(not a parsing artifact — the surrounding rows are contiguous and
column-consistent):

- hub bracket:    (0.133724, 0.214248) m → (0.133763, 0.221541) m
- shroud bracket: (0.117895, 0.213108) m → (0.118249, 0.216321) m

Taking the hub x at that bracket and the shroud x at its bracket:
`dx ≈ 0.01548 m`, essentially exactly the expected b2 ≈ 0.01547 m
(difference < 0.01 mm), and both walls' r at that location agree to
~0.1 mm. This confirms the CSV data itself is correctly extracted,
correctly ordered, and correctly unit-converted — the FAIL above is a
failure of the "max radius" locator heuristic against this particular
table's scope (impeller + diffuser + EGV combined), not a defect in the
extracted data.

**No rows were omitted or invented.**
