# HECC Meridional Flow-Path Coordinates (Hub / Shroud)

## Source

- Report: NASA/CR—2014-218114/REV1, "Numerical Simulations of the NASA Hybrid
  Wing Body Aircraft Environmental Control System Air Compression Device"
  (informally "HECC"), Medic et al., October 2017 revision.
- File: `research/papers/medic_2017_NASA-CR-2014-218114-REV1_hecc-rotorcraft.pdf`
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
flow path is needed, it is not in `medic_2017_NASA-CR-2014-218114-REV1_hecc-rotorcraft.pdf`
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

---

# Throat areas (`throat_areas.csv`)

Generated by `my_scripts/extract_hecc_throat_areas.py` from the **Appendix C surface
coordinates** (Tables C.3–C.13 impeller main, C.14–C.24 impeller splitter, C.25–C.26
diffuser main vane, C.27–C.28 diffuser splitter vane). Same parser as
`extract_hecc_blade_angles.py`, same provenance level as the flow-path CSVs. No correlation,
no tuning: a throat is a **minimum-distance problem**, and NASA published the surfaces.

## Why

Debt **D5**: the meanline model approximates `A_th ≈ A1` (the inducer annulus) and therefore
**cannot choke**. NASA's measured 100 % speedline (`map_vaned.csv`) pins at
**mdot = 5.230–5.239 kg/s** while PR collapses 4.10 → 3.41 — a hard choke plateau. The model
runs past 5.5 kg/s with PR barely falling. Without a real throat there is no map.

## Method

`theta = (r*theta)/r`; map to Cartesian; the adjacent blade is the **same loop rigidly
rotated by one pitch about the axis** (not a shift of the `r*theta` column — that would shear
the blade differently at every radius). The throat `o` is the minimum distance between the
two loops. The minimising segment is normal to both surfaces by construction, which *is* the
definition of the throat — and **blade thickness needs no model**, because the tabulated loop
bounds solid metal and is already in the answer.

- **Inducer**: `o` per span section, then `A_th = Z · ∫ o ds` (trapezoid along the actual
  throat-line stacking), *not* `o · b · Z` with a guessed span.
- **Diffuser**: vanes are prismatic (sections 1 and 2 identical), so `A_th = Z · o · b`,
  `b = 0.559 in` (Table 2).

## Splitters block NEITHER throat — verified, not assumed

The reflex "15 + 15 blades = 30 passages", "20 + 20 vanes = 40 passages" is **wrong for both
rows here**, and each error would halve the area — a factor-of-2 in choke flow, in the
direction that looks like plausible "blockage" and gets tuned around.

- **Impeller**: the splitter LE is a *spanwise curve* (r = 0.0675 m hub → 0.1206 m shroud),
  not one radius. The throat cut clears the splitter surface by **1.4–2.6 in** at every span.
  **Z = 15.**
- **Diffuser**: the main-vane throat sits at r = 0.2417 m, *upstream* of the splitter LE
  (r = 0.2488 m). The single main→main cut makes **zero crossings** of the splitter body
  (0.54 in clearance), so it is a valid flow cut; the two-piece cut through the splitter
  channels is **longer** (0.579 + 0.350 = 0.928 in vs 0.829 in) and so is not the throat.
  The HECC diffuser splitters begin **downstream of the throat**. **Z = 20, not 40.**

## Results

| | inducer | vaned diffuser |
|---|---|---|
| passages | 15 | 20 |
| throat `o` | 0.795 in (span-avg) / 20.18 mm | **0.829 in / 21.07 mm** |
| `A_th` | **0.020525 m²** (31.81 in²) | **0.005983 m²** (9.27 in²) |
| throat radius | 0.042 → 0.109 m (at the LE) | 0.2417 m |
| choke flow, ideal (Cd = 1) | **5.92 kg/s** | 5.91 kg/s @ design P0₂ → **5.18 kg/s @ choke P0₂** |
| vs measured 5.24 kg/s | **+13 %** | **−1 %** |

**`A_th,inducer / A1,annulus = 0.652`** — so the model's current `A_th = A1` **overstates the
inducer throat by 53 %**.

### Cross-checks

1. **Independent formula.** The textbook `o = pitch·cos(β₁b) − t_LE`, using the metal angles
   from `blade_angles.csv` and the blade thickness measured across the loop, reproduces the
   min-distance throat to **1–6 %** at every span. Two unrelated routes, one answer.
2. **Throat/annulus ratio** of 0.65 is exactly what `cos(β₁b)` plus thickness blockage predict.
3. The two throats are **matched to 0.05 %** in ideal capacity at the design point (5.91 vs
   5.92 kg/s) — what a competently designed machine looks like.

## Choke conditions — the part that is easy to get wrong

`mdot = A·P₀/√T₀·√(γ/R)·(2/(γ+1))^((γ+1)/(2(γ−1)))`, γ = 1.4 (cp 1005 / R 287), **Cd = 1**.

- **Inducer — RELATIVE frame.** The throat *rotates*. Rothalpy with an axial inlet gives,
  exactly, `T0rel = T01 + (ω·r_th)²/2cp`, `P0rel = P01·(T0rel/T01)^(γ/(γ−1))`, integrated over
  span. The absolute-frame number (4.95 kg/s) is **not physical** and is carried in the CSV as
  a reference only — U reaches 249 m/s at the shroud throat, so ignoring the frame is a 20 %
  error. **The inducer's choke flow is independent of back pressure: a hard ceiling at
  5.92 kg/s.**
- **Diffuser — IMPELLER EXIT total,** P0₂ = 542 kPa / T0₂ = 491 K at design. But its capacity
  is **not a fixed number**: it scales with P0₂/√T0₂, and **P0₂ collapses as the machine is
  throttled open.** Quoting the design-point 5.91 kg/s as "the diffuser choke flow" is the
  trap. Evaluated self-consistently at the P0₂ that exists *at choke* (measured stage PR 4.10,
  design-point diffusion-system P0 recovery 0.876 → P0₂ = 474 kPa), it chokes at
  **5.18 kg/s**.

## Verdict: the VANED DIFFUSER limits

| | choke flow | vs measured 5.24 |
|---|---|---|
| inducer (back-pressure independent) | 5.92 kg/s | +13 % |
| **vaned diffuser (at choke-point P0₂)** | **5.18 kg/s** | **−1 %** |

The inducer **cannot** be the choking element: nothing downstream can move its 5.92 kg/s
ceiling, yet the machine demonstrably chokes at 5.24. The diffuser's capacity, falling with
P0₂, crosses the operating flow right where the measured choke line is.

### Do not over-claim the 1 %

- The implied diffuser throat **Cd = 1.012 — greater than 1, which is impossible.** The ideal
  throat is passing *less* than the real machine does, i.e. this geometry chokes ~1 % **early**,
  and any realistic blockage would make it choke earlier still.
- **P0₂ at choke is not measured**; it is inferred from the measured stage PR plus *one*
  assumption (recovery at choke = its design-point value, 0.876). If the true P0₂ is ~485 kPa
  rather than 474, the prediction lands on 5.29 kg/s and Cd drops below 1 as it must.

**The defensible claim is the ordering and the scale, not the third digit:** the diffuser
throat is within a few percent of the measured choke, the inducer is 13 % away and immovable.
That is enough to close D5.
