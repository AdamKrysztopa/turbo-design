# Digitized (plot-extracted) performance maps — provenance, method, uncertainty

Everything in this file describes data recovered from published **figures**, not from
tabulated source data. Every row in every `*_digitized.csv` carries a `method` column
(`vector` or `raster`) so downstream code can weight/flag it accordingly. **None of this
is measured tabulated data in the sense that `data/hecc/map_vaned.csv`'s 20 points are** —
it is a numerical reconstruction of what the original figure's curve/markers show, subject
to the uncertainty stated per rig below. Do not present it as directly-measured data in
any report or plot legend; label it "digitized" wherever it is used.

## Method summary

Two extraction methods were used, in order of preference:

1. **Vector extraction** (`method=vector`, all rigs where it was possible): the source PDF's
   figure is drawn with genuine vector graphics (PyMuPDF/`fitz` `page.get_drawings()` returns
   real line/curve/fill path objects, not an embedded raster image — confirmed per-page via
   `page.get_images()` returning zero images). In this case the plotted data-point *markers*
   are themselves discrete small filled path objects (~3-8 pt bounding box) at exact PDF
   coordinates — reading their centers is reading the actual plotted coordinate, not a pixel
   guess. Axis calibration is a linear regression (`numpy.linalg.lstsq`) of tick-label text
   bounding-box centers (`page.get_text("words")`) against their known tick values, fit
   independently per axis per sub-plot. Series (speed lines / Data vs. CFD curves) are
   identified either by distinct marker fill color (clustered by rounding RGB to 2 decimals)
   matched to the nearest on-plot text label, or — when every series shares one marker color
   (HECC/Medic Fig. 107-108 does this) — by spatial connected-components clustering in
   calibrated data-space (points on the same speedline are close together; adjacent
   speedlines are well separated) with clusters assigned to speed labels by ordinal rank
   along corrected flow (verified monotonic).
2. **Raster digitizing** (`method=raster`): the figure is an embedded bitmap. The page/image
   is rendered or extracted at native/high resolution, viewed directly (multimodal read) to
   identify legend colors and tick positions, then curve pixels are isolated by color
   segmentation and mapped pixel→data via the same tick-based linear calibration.

Uncertainty guidance used throughout: **vector ≈ ±2-3%** in the worst case (in practice much
better — see the HECC cross-check below, which came in at <0.1% RMS), **raster ≈ ±3-5%**,
worse if markers overlap or the scan is low-resolution (stated per-figure where applicable).

---

## HECC (`data/hecc/map_vaned_digitized.csv`)

**121 points, 7 speedlines (70/75/85/90/95/100/105% Nc), method = vector, PR_tt + eta_tt.**

- **Figure used**: Braunscheidel et al. 2014 (AIAA 2014-3213), `research/papers/braunscheidel_2014_AIAA_hecc-stage-performance.pdf`,
  **Figure 9** (total pressure ratio p0,3/p0,0 vs. inlet corrected flow, all 7 speeds) and
  **Figure 10** (total-to-total adiabatic efficiency, closed symbols, vs. inlet corrected
  flow) — both on PDF page index 9 (printed page 10). This is the **same HECC rig, same
  test campaign, same 0.012 in. design tip clearance, same suppressed-inlet p0,0≈11 psia
  condition** documented in `data/hecc/MAP_README.md` for the tabulated `map_vaned.csv` —
  Braunscheidel 2014 is the AIAA conference paper covering the identical data later
  published in full in the NASA/CR Medic et al. report.
  - Corrected flow axis is in lbm/s; converted to kg/s via `×0.45359237`.
  - Each of the 7 speedlines is drawn in a distinct marker color, directly labeled on the
    plot ("70%" ... "105%" text tokens next to each curve's near-stall end); marker fill
    color was clustered (excluding the black outline stroke every marker also carries) and
    matched to the nearest same-colored text label. Efficiency points (Fig. 10, closed
    "adiabatic" symbols only — the open "polytropic" symbols were intentionally NOT
    extracted, since the target schema only asks for `eta_tt`/adiabatic) were paired to
    PR points of the same speed by nearest-neighbor in corrected flow.
  - Axis calibration: linear regression of 9-10 tick-label positions per axis;
    max residual after fit was <0.02 pt (~0.0002 in the 4-13 lbm/s / 1.5-5.5 PR scale) —
    i.e. the tick labels themselves sit essentially exactly on a straight line, confirming a
    clean linear PDF-coordinate → data-value mapping with no distortion.

- **CROSS-CHECK (this is the accuracy proof)**: the digitized 100% Nc line was compared
  point-by-point (2D nearest-neighbor match in normalized mdot/PR space, to avoid
  mismatches in the near-vertical choke region) against the already-tabulated *measured*
  `data/hecc/map_vaned.csv` (20 points, Table A.4a from the NASA/CR report). Result over
  20 matched points:
  - **PR_tt residual: mean 0.0006, max |residual| 0.0014, RMS 0.0007** — 0.019% of the
    chart's full PR scale (1.5-5.5).
  - Range match: digitized mdot 4.685-5.238 kg/s vs. tabulated 4.687-5.239 kg/s; digitized
    PR 3.4115-4.8332 vs. tabulated 3.4105-4.8323.
  - Design-point check: nearest digitized point to the design corrected flow
    (4.9269 kg/s) is at mdot=4.9258 kg/s, PR_tt=4.6855, eta_tt=0.8218 — vs. the reference
    measured design point PR=4.68, eta_tt=0.822 (both PASS to within ~0.1%).
  - **This confirms the vector-extraction calibration is essentially exact for this
    figure — the residual is far smaller than any raster-digitizing method could achieve,
    consistent with reading genuine embedded PDF coordinates rather than pixel-picking.**

- **Secondary independent cross-check** (not shipped as a file, informational only): the
  *primary NASA source figures named in the task* — Medic et al. 2017
  (NASA/CR-2014-218114/REV1), **Figure 107** (PR) and **Figure 108** (temperature ratio),
  report p.88, PDF page index 105 — were *also* found to be genuine vector graphics
  (424 drawing objects, 0 images) and were independently vector-extracted using the same
  method (with spatial connected-components clustering instead of color clustering, since
  all 7 speedlines share one marker color in this figure). Result: 109 points across the
  same 7 speeds, and the same 100%-Nc cross-check against `map_vaned.csv` gave **RMS PR_tt
  residual 0.0045 (0.089% of full scale)** — an independent confirmation, from a completely
  different PDF and a different clustering method, of the same map shape and the same
  design point. This figure was **not** used as the shipped CSV only because it plots
  temperature ratio, not efficiency, and the task schema calls for `eta_tt`; Braunscheidel
  Fig. 9/10 supplies both PR and efficiency from one coherent figure pair.

- **CFD check (PASS)**: Braunscheidel Fig. 9/10 plot **only measured data** — a full-text
  scan of that page finds no "CFD"/"predicted"/"computed" series on either figure. The only
  non-measured mark is a single "Design Intent" reference point on Fig. 10, which was
  excluded automatically (it is a 1-point cluster; only clusters of >=5 points were accepted
  as speedlines). **No CFD curve entered this file.** This matters because HECC's Appendix A
  CFD tables (A.3/A.16/A.17) over-predict badly (PR 4.83 / eta 86.3% vs. measured 4.68 /
  82.2%) — see `data/hecc/MAP_README.md`. None of that CFD is present here.
- **Adiabatic-vs-polytropic check (PASS)**: Fig. 10 overlays adiabatic efficiency (closed
  symbols) and polytropic efficiency (open symbols). The extractor keeps only *filled* marker
  faces, i.e. the closed/adiabatic series. Confirmed numerically: digitized peak
  eta at 100% Nc = 0.8283, which matches the tabulated **adiabatic** eta_tt peak (0.8283),
  not the polytropic peak (0.8612). So `eta_tt` in this file is genuinely total-to-total
  **adiabatic** efficiency, as the column name claims.

- **Estimated uncertainty**: given the <0.1% RMS cross-check above, actual uncertainty is
  much better than the generic "±2-3% vector" guidance — call it **±0.5% or better** for
  this specific figure/extraction, stated conservatively as ±1% to allow for the fact the
  cross-check only covers one of the 7 speeds (100%); the other 6 speeds use the identical
  calibration and marker-reading method so are expected to carry similar accuracy, but
  are unverified against independent tabulated truth.

- **What was NOT recovered**: nothing — both target figures for HECC were fully vector and
  fully recovered. No raster fallback was needed for this rig.

---

## CC3 (`data/cc3/speedline_digitized.csv`)

**29 points, design speed only (100% Nc), method = vector.** Two different figures, two
different diffuser configurations, and — importantly — **two different pressure-ratio
definitions**, which is why this file carries a `PR_type` column instead of a bare `PR_tt`:

| Rows | Figure | Config | PR column value | eta |
|---|---|---|---|---|
| 16 | Skoch/Kulkarni 2014 **Fig. 8** (PDF page idx 5, printed p.6) | **vaneless** diffuser | `PR_type=PR_tt` (total-to-total) | `eta_tt` filled |
| 13 | Skoch/Kulkarni 2014 **Fig. 2** (PDF page idx 1, printed p.2) | **vaned** diffuser | `PR_type=PR_ts` (**total-to-STATIC** — the figure caption says so explicitly) | blank (Fig. 2 plots no efficiency) |

- Source: `research/papers/kulkarni_2014_AIAA_cc3-vaneless-cfd.pdf` (Kulkarni, Beach, Skoch 2014).
- **Do not average or concatenate the `PR_ts` and `PR_tt` rows.** They are different
  quantities from different rig configurations. Filter on `PR_type` (and note the config)
  before using.
- Both figures were found to be **genuine vector graphics** (the task brief had guessed
  Fig. 2 was raster — it is not; the single embedded JPEG on that page is Fig. 1, the
  impeller hardware photo, not the chart). So both are `method=vector`.
- Original units: **inlet corrected flow in lbm/s** on both figures; converted to kg/s
  via `×0.45359237`.
- Axis calibration (linear regression on tick-label positions, as above):
  - Fig. 8: shared x-axis 7-12 lbm/s (max residual 0.0007 lbm/s); PR sub-plot y 2.5-4.5
    (max residual 0.0002); efficiency sub-plot y 70-88% (max residual 0.004%).
  - Fig. 2: x 9-11 lbm/s, y 2.5-4.5; residuals ~0.0003-0.0005 units.
  - All residuals near machine precision, confirming clean vector coordinates.
- **CFD EXCLUSION (critical — this paper is a CFD-vs-data paper and most curves on these
  figures are CFD):** only the "Data" (measured) series was extracted. Excluded, by
  legend-matched marker color:
  - Fig. 8: Baseline k-epsilon `(0.31,0.51,0.74)`, Refined k-epsilon `(0.75,0.31,0.30)`,
    Refined k-omega `(0.61,0.73,0.35)`. Verified none leaked into the black "Data" cluster.
  - Fig. 2: the single "TURBO" CFD curve (Fig. 2 has only 2 series, not 4).
  - The paper's own text confirms these CFD curves would badly corrupt the data if mixed in:
    the refined k-epsilon result is **"8.3 points lower in efficiency and 8% lower in total
    pressure ratio than the data"**.
- **Internal consistency check** (no tabulated CC3 truth exists to cross-check against, so
  these are the best available):
  - Fig. 8's *filled* "Data" marker — which the paper explicitly identifies as the
    "near-peak-efficiency data point" — digitizes to mdot=4.563 kg/s, PR_tt=4.167,
    eta_tt=0.8664. Peak efficiency of the digitized curve does indeed land on/next to this
    point, as the paper says it should.
  - Fig. 2's *filled* design-point marker digitizes to mdot≈4.55 kg/s, which matches the
    independently-known design inlet corrected flow from the paper's Table 1 (**4.54 kg/s**)
    to within 0.2% — a direct calibration validation on an absolute, externally-known value.
- **Speed label**: both figures say only "design speed"; neither prints "100% Nc". Since no
  other speed is plotted anywhere in the source, `speed_pct=100` is an inference, not a
  quoted label. Flagged here for honesty.
- **Estimated uncertainty**: ±1-2% (vector, clean calibration, but no tabulated truth to
  cross-check against, so held looser than HECC's verified ±1%).
- **What was NOT recovered**: **there is no multi-speed CC3 map in this source at all** —
  both figures are single-speedline (design speed). CC3's 70-105% speedlines were never
  published in this paper. Fig. 8's total-temperature-ratio sub-plot is digitizable but was
  not written to the CSV (outside the requested schema).

---

## SRV2 / Krain (`data/srv2/speedline_digitized.csv`)

**31 points, 3 speeds (60/80/100% Nc = 30,000/40,000/50,000 rpm), method = raster, PR_tt only
(no efficiency — see below).**

- **Figure used**: Zangeneh, Amaral, Daneshkhah & Krain 2011 (ASME GT2011-46505),
  `research/papers/zangeneh_2011_GT2011-46505_srv2-inverse-design.pdf`, **Figure 4**, PDF page index 2
  (printed p.3). Caption: *"Comparison of predicted **and measured** total/total stage
  pressure ratio versus corrected mass flow."* This is the original SRV2AB impeller with its
  vaneless diffuser — i.e. the baseline rig, not the inverse-designed impeller.
- **Method = raster (genuinely, unlike the other two rigs).** Fig. 4 is an embedded
  **1000x1000 px JPEG-2000** bitmap (image xref 27), displayed at 235 pt => ~306 effective
  DPI. It is *not* vector. (Note: that page also carries ~4441 vector drawing objects, but
  those belong to **Fig. 2**, the "mesh independency study" Coarse/Medium/Fine CFD plot —
  a trap, and explicitly NOT digitized.)
- **CFD EXCLUSION (verified visually against the rendered figure):** Fig. 4's legend has
  exactly two entries:
  - **"Num"** — black open **triangles** = numerical / CFD prediction. **EXCLUDED.**
  - **"Exp"** — red open **circles** = experimental measurement. **THIS is what was
    extracted.**
  The two series are separated by both color (red vs. black) and marker shape (circle vs.
  triangle), so the separation is unambiguous. Only the red "Exp" circles are in the CSV.
- **Axis calibration** (on the native 1000x1000 bitmap, least-squares on gridline pixel
  positions): x = "Mass [kg/s]", gridline columns {186, 297, 409, 520, 632, 744, 855} px ->
  {0.8, 1.2, 1.6, 2.0, 2.4, 2.8, 3.2} kg/s, residuals <0.0016 kg/s. y = "PR", gridline rows
  {119.5, 269, 418, 567, 716, 864.5} px -> {6, 5, 4, 3, 2, 1}, residuals <0.003 PR.
  (Gotcha handled: the left plot border is padding, *not* the 0.8 gridline — using it would
  have skewed the whole x-axis.) The x-axis is already **SI — no unit conversion needed or
  applied** for this rig, unlike HECC/CC3 which were lbm/s.
- **Marker extraction detail**: the "Exp" markers are *hollow* red circles crossed by the
  connecting polyline, so each ring is usually split into two half-moon holes; centroids
  were recovered by ring-interior hole detection (size filter 45-200 px, deliberately
  widened so that the near-complete rings at each curve's endpoints are not silently
  dropped). The legend's red swatch was excluded.
- **Speed labels**: annotated directly on the plot as "30K rpm" / "40K rpm" / "50K rpm";
  the body text maps these to 60% / 80% / 100% of design speed. Stored as `speed_pct`
  60/80/100.
- **Sanity checks against independently-known values (all PASS):**
  - The 100% (50K rpm) Exp line peaks at PR_tt≈5.70. Table 1 gives a **rotor** pressure ratio
    of 6.2:1 — the *stage* (rotor + vaneless diffuser) PR being somewhat lower is exactly
    what's expected, so these are consistent, not contradictory. **Do not confuse the two:
    this file is STAGE PR, the 6.2 in `design_point.yaml` is ROTOR PR.**
  - Design flow is 2.55 kg/s @ 50,000 rpm; the digitized 100% line spans 2.25-2.87 kg/s,
    bracketing it correctly.
  - The 100% line's **near-vertical choke leg** (4 points stacked at ~2.87 kg/s, PR falling
    from ~5.0 to ~3.0) was flagged as a possible segmentation artifact and then **confirmed
    genuine** by direct visual inspection of the rendered figure — the red Exp circles really
    do drop vertically at the choke limit. It is real data, not a gridline.
- **Estimated uncertainty: ±2%** (raster, ~306 DPI). Note this is *better* than the generic
  "±3-5% raster" guidance because the bitmap is a clean, high-resolution rendering of a
  computer-drawn chart — not a degraded page scan — so the gridlines and marker rings are
  crisp and the calibration residuals above are tiny. It is still the **least** trustworthy
  of the three files (it is the only true pixel-picked one, and there is no tabulated SRV2
  truth anywhere in the local corpus to cross-check it against) — weight it accordingly.
- **What was NOT recovered — read this before looking for SRV2 efficiency data:**
  - **`eta_tt` is empty for every row, and this is correct, not an extraction failure.**
    **No measured efficiency curve exists anywhere in this paper.**
  - **Figs. 14 and 15 were deliberately NOT digitized: they are CFD-vs-CFD.** Both captions
    say *"predicted"*, and the body text confirms they compare the **inverse-designed
    impeller's prediction against the original SRV2AB's prediction** ("The resulting
    performance map comparison with the original SRV2AB stage is shown in Figs. 14 and 15,
    where the stage efficiency and stage pressure ratio are compared at 100%, 80% and 60%
    of design speed"). **There is no measured curve on either figure.** Digitizing Fig. 14
    would have produced a plausible-looking "measured efficiency map" that is in fact pure
    CFD — the exact failure mode this whole exercise is meant to avoid. It was rejected.
  - Consequently SRV2 contributes **pressure ratio only**. Any SRV2 efficiency validation
    requires the original DLR test papers (Krain & Hofmann 1998; Eisenlohr et al. 2002;
    Krain et al. 2007), which are paywalled and not in `research/papers/`.

---

## Summary table

| File | Rig | Points | Speeds | Method | Uncertainty | Has eta? | Cross-checked against tabulated truth? |
|---|---|---|---|---|---|---|---|
| `hecc/map_vaned_digitized.csv` | HECC (vaned) | 121 | 70/75/85/90/95/100/105% | vector | ±1% | yes (adiabatic tt) | **YES — RMS PR error 0.0007 (0.019% FS) vs. `map_vaned.csv`** |
| `cc3/speedline_digitized.csv` | CC3 (16 vaneless + 13 vaned) | 29 | design speed only | vector | ±1-2% | vaneless rows only | no tabulated truth exists; validated on design-flow anchor (4.55 vs 4.54 kg/s) |
| `srv2/speedline_digitized.csv` | SRV2AB (vaneless) | 31 | 60/80/100% | raster | ±2% | **no** (none published) | no tabulated truth exists; validated on design-flow + rotor-PR anchors |

All three files contain **measured** series only. Every CFD/predicted curve encountered
(HECC Appendix-A CFD tables; CC3's Baseline/Refined k-epsilon and Refined k-omega and TURBO
curves; SRV2's "Num" series and the entirety of Figs. 14/15) was identified and **excluded**.


