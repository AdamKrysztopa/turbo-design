# Figure credits — test-rig imagery

Rig cross-sections, facility schematics and hardware photographs extracted from the NASA
reports held in `research/papers/`. Each entry gives the file, the source report, the figure
number **as printed in that report**, and the page of the PDF the figure was lifted from
(PDF page index, which for the scanned reports differs from the printed page number).

**Rights.** NASA technical reports (TM, TN, CR, SP series) are works of the U.S. Government
and are not subject to copyright protection in the United States (17 U.S.C. § 105). They are
in the public domain and may be reproduced with credit. Credit lines below are formatted for
direct use in a figure caption.

Extraction method: `pdftoppm -r 300 -png` on the page, then cropped to the figure bounding box
with PIL. Scanned originals (LSCC TM-103710, Osborne CR-134782) additionally had a contrast
stretch and unsharp mask applied for legibility in print; no content was altered. On the Osborne
figure the archival "ORIGINAL PAGE IS OF POOR QUALITY" stamp, which overlapped the drawing
margin, was painted out.

---

## NASA HECC — High-Efficiency Centrifugal Compressor

### `rig_hecc_rig_cross_section.png`
- **Shows:** cutaway CAD cross-section of the HECC compressor rig — inlet case, impeller,
  impeller shroud, diffuser assembly, EGV assembly, exit case, forward bearing compartment,
  tie-bolt, stub shaft. Parts shaded blue are carried over from the CC3 rig.
- **Figure:** Figure 56 — "Cross-section of the HECC compressor rig showing the new as well as
  existing parts."
- **Source:** Medic, G., Sharma, O.P., Jongwook, J., Hardin, L.W., McCormick, D.C., Cousins, W.T.,
  Lurie, E.A., Shabbir, A., Holley, B.M., and Van Slooten, P.R., *High Efficiency Centrifugal
  Compressor for Rotorcraft Applications*, NASA/CR—2014-218114/REV1, United Technologies
  Research Center / NASA Glenn Research Center, October 2017.
- **Page:** PDF p. 67 (printed p. 49).
- **Rights:** NASA Contractor Report — U.S. Government work, public domain.

### `rig_hecc_facility_ce18_alt.png`  *(recommended facility figure)*
- **Shows:** annotated photograph of the NASA Glenn Small Engine Components Test Facility
  (cell CE-18) with the HECC test article installed — inlet and exhaust ducting, ASME mass-flow
  orifice, inlet coarse and fine control valves, plenum, plus an inset close-up of the
  instrumented test article. Bulleted facility envelope: 6000 hp / 60,000 rpm / 30:1 PR /
  max 20 in. diameter, inlet 2–45 psia, inlet flow 60 lbm/s.
- **Figure:** Figure 101 — "NASA Small Engine Component Test Facility."
- **Source:** Medic et al., NASA/CR—2014-218114/REV1 (full citation above).
- **Page:** PDF p. 98 (printed p. 80).
- **Rights:** NASA Contractor Report — U.S. Government work, public domain.

### `rig_hecc_facility_ce18.png`  *(alternative view of the same facility)*
- **Shows:** annotated photograph of CE-18 from the opposite end of the cell — atmospheric inlet
  and exhaust, mass-flow orifice, inlet control valves, plenum tank (Station 0), the compressor
  itself, the collector/throttle valve and the gearbox. Labels every station in the flow circuit,
  so it is the clearer figure if you want the reader to trace the air path.
- **Figure:** Figure 2 — "Small Engine Components Test Facility (NASA GRC CE-18)."
- **Source:** Braunscheidel, E.P., Welch, G.E., Skoch, G.J., Medic, G., and Sharma, O.P.,
  *Aerodynamic Performance of a Compact, High Work-Factor Centrifugal Compressor at the Stage
  and Subcomponent Level*, AIAA conference paper, NASA Glenn Research Center / U.S. Army Research
  Laboratory / United Technologies Research Center, 2014.
- **Page:** PDF p. 4.
- **Rights:** ⚠ **Check before publishing.** This is an AIAA conference paper, not a NASA report
  series document. No copyright notice is printed on the copy held in this repo, and the NASA and
  Army co-authors are U.S. Government employees, which normally puts the work in the public
  domain — but UTRC co-authors are not, and AIAA's paper number is not printed on this copy, so
  the licence cannot be confirmed from the document itself. **`rig_hecc_facility_ce18_alt.png`
  above shows the same facility and is unambiguously public domain — prefer it, and treat this
  file as a fallback only if the alternative view is confirmed cleared.**

### `rig_hecc_impeller.png`
- **Shows:** photograph of the finished HECC titanium impeller (15 main + 15 splitter blades,
  backswept) mounted on its shaft after final machining.
- **Figure:** Figure 79 — "HECC impeller after the final machining."
- **Source:** Medic et al., NASA/CR—2014-218114/REV1 (full citation above).
- **Page:** PDF p. 82 (printed p. 64).
- **Rights:** NASA Contractor Report — U.S. Government work, public domain.

---

## NASA CC3

### `rig_cc3_rig_cross_section.png`
- **Shows:** meridional cross-sectional drawing of the CC3 rig in its **vaneless diffuser**
  configuration, with the lettered stations used in the source paper: A = exit rating station
  (R/R_TE = 1.18), B = impeller main-blade leading edge, C = splitter leading edge, D = leading
  edge of the row of support struts, E = impeller trailing edge.
- **Figure:** Figure 3 — "Cross-sectional drawing of the CC3 rig in the vaneless diffuser
  configuration."
- **Source:** Kulkarni, S., Beach, T.A., and Skoch, G.J., *Computational Study of the CC3 Impeller
  and Vaneless Diffuser Experiment*, AIAA conference paper, NASA Glenn Research Center / Coyote
  Hollow Consulting / U.S. Army Research Laboratory, 2014.
- **Page:** PDF p. 3.
- **Rights:** 🛑 **DO NOT PUBLISH. SUPERSEDED by `rig_cc3_meridional_redrawn.png` (below).**
  An earlier version of this entry said the source paper "attributes this figure to its own Ref. 7
  (the McKain & Holbrook CC3 coordinate report, NASA CR-204134), so the underlying drawing is
  NASA-originated." **That was wrong, and it pointed the rights inference the wrong way.**
  Kulkarni's Fig. 3 caption carries a superscript **7**, and his ref. 7 is **Skoch, Prahst, Wernet,
  Wood & Strazisar, ASME 97-GT-342 (1997)** — *not* McKain, who is his ref. 6. The drawing therefore
  traces to an **ASME** paper: third-party copyright, and it cannot be assumed public domain.
  (Verified 2026-07-13 against `kulkarni_2014_AIAA_cc3-vaneless-cfd.pdf`, PDF p. 3, where the
  caption reads "...vaneless diffuser configuration.⁷".) **Retained for reference only; used in no
  document.** C2 uses the redraw instead.

### `rig_cc3_meridional_redrawn.png`  *(OUR ORIGINAL ARTWORK — this is the one C2 uses)*
- **Shows:** meridional section of CC3 in the vaneless-diffuser configuration — hub and shroud
  contours, impeller passage, vaneless diffuser — carrying the source figure's lettered stations:
  **A** = exit rating station (R/R_TE = 1.18), **B** = impeller main-blade LE, **C** = splitter LE
  (placed at 30 % meridional distance, where McKain's splitter table begins), **E** = impeller TE.
  **D (support-strut LE) is deliberately NOT drawn** — its axial location is not in the coordinates
  we hold, and it is not invented.
- **Source:** drawn by us from `data/cc3/flowpath_hub.csv` and `flowpath_shroud.csv`, which are
  transcribed from **McKain & Holbrook, NASA CR-204134** (held). Generator:
  `my_scripts/make_cc3_meridional_fig.py` (re-runnable).
- **Rights:** original artwork by the authors; the underlying coordinates are a NASA Contractor
  Report, U.S. Government work, public domain. **No third-party figure is reproduced.** This exists
  precisely because `rig_cc3_rig_cross_section.png` above could not be cleared.

### `rig_cc3_impeller.png`
- **Shows:** photograph of the NASA CC3 reference compressor hardware — the 15 main / 15 splitter
  blade impeller sitting inside its 24-vane wedge diffuser ring, with a NASA Lewis Research Center
  scale rule beside it for size.
- **Figure:** Figure 1 — "Photograph of NASA CC3 Reference Compressor."
- **Source:** Medic et al., NASA/CR—2014-218114/REV1 (full citation above).
- **Page:** PDF p. 23 (printed p. 5).
- **Rights:** NASA Contractor Report — U.S. Government work, public domain.

---

## NASA LSCC — Large/Low-Speed Centrifugal Compressor

### `rig_lscc_facility.png`
- **Shows:** full facility cross-section of the NASA Low-Speed Centrifugal Compressor rig, from
  the plenum and bellmouth inlet through the compressor assembly, volute collector, throttle
  valve and altitude exhaust, to the torque sensor, gearbox, slip-ring assemblies and the 1 MW
  variable-speed drive motor. A 2.4 m dimension gives the scale.
- **Figure:** Figure 1 — "Low speed centrifugal compressor facility."
- **Source:** Hathaway, M.D., Wood, J.R., and Wasserbauer, C.A., *NASA Low-Speed Centrifugal
  Compressor for 3-D Viscous Code Assessment and Fundamental Flow Physics Research*,
  NASA Technical Memorandum 103710 / AVSCOM Technical Report 91-C-003, NASA Lewis Research Center,
  1991. (Prepared for the 36th International Gas Turbine and Aeroengine Congress and Exposition,
  ASME, Orlando, Florida, June 3–6, 1991.)
- **Page:** PDF p. 3 (printed p. 2).
- **Rights:** NASA Technical Memorandum — U.S. Government work, public domain.

### `rig_lscc_flowpath.png`
- **Shows:** meridional schematic of the LSCC flow path with the measurement stations marked —
  Sta. 1 (inlet), Sta. 2a and 2b (impeller knee / exit), Sta. 3 (diffuser exit), the traversing
  probes, the transducer tower under the impeller nose cone, and the rotating feedthrough.
- **Figure:** Figure 3 — "Schematic of LSCC flowpath."
- **Source:** Hathaway, Wood, and Wasserbauer, NASA TM-103710 (full citation above).
- **Page:** PDF p. 6 (printed p. 5).
- **Rights:** NASA Technical Memorandum — U.S. Government work, public domain.

---

## Osborne 8:1 rig (Creare)

### `rig_osborne_meridional.png`
- **Shows:** meridional assembly drawing of the 8:1 pressure-ratio centrifugal compressor stage —
  inlet centre body and bellmouth, impeller and high-speed shaft, the vane-island diffuser
  (front plate / vane island / back plate) on its breadboard plate, the bearing stack, and the
  LDV inducer and diffuser optical access windows that made the rig a laser-velocimetry test
  article. Part and drawing numbers are called out throughout.
- **Figure:** Figure 44 — "Compressor Stage — Meridional View."
- **Source:** Osborne, C., Runstadler, P.W., Jr., and Stacy, W.D., *Aerodynamic and Mechanical
  Design of an 8:1 Pressure Ratio Centrifugal Compressor*, NASA CR-134782, Creare Incorporated,
  prepared for NASA Lewis Research Center under Contract NAS 3-17848, 1975.
- **Page:** PDF p. 115 (printed p. 107).
- **Rights:** NASA Contractor Report — U.S. Government work, public domain. Source scan is the
  NASA archival microfiche copy (stamped "ORIGINAL PAGE IS OF POOR QUALITY"); legible at column
  width but visibly a 1975 scan.

---

## ORIGINAL ARTWORK — drawn by us, from published dimensions

The two figures below are **not extractions**. They are **ORIGINAL ARTWORK**: vector figures
generated by matplotlib from numbers we hold, in sources we hold. **No pixels of any source
figure are reproduced, and nothing is traced or digitised from a source drawing.** They exist
precisely because the underlying rig figures are third-party copyright (ASME / DLR) and may not
be reproduced — see "Deliberately NOT extracted" below.

Both are regenerable: `uv run python my_scripts/figures/<script>`. Every scalar is *read* from
the repo's own data / driver modules, not retyped into the figure script, so the figure cannot
drift from the model.

### `rig_eckardt_redrawn.png`
- **Status:** ⭐ **ORIGINAL ARTWORK. Redrawn from published dimensions in NASA TM-75232 and
  Kovář et al. (2021). No pixels reproduced.**
- **Generator:** `my_scripts/figures/fig_c2_eckardt_rig.py`
- **Shows:** (a) meridional section of Eckardt Rotor O — hub and shroud contours, inducer,
  impeller exit, vaneless diffuser; dimensioned with r₁ₕ = 45 mm, r₁ₛ = 140 mm, r₂ = 200 mm,
  b₂ = 26 mm (drawn **along x**, PHYSICS-RULES rule 4) and L_z = 130 mm; Eckardt's five L2F laser
  measuring planes (7, 10, 11, 13, 14 at x/sₘ = 0.08, 0.43, 0.59, 0.87, 1.01 along the shroud
  contour, each perpendicular to it) and his four diffuser measuring surfaces I–IV
  (R/R₂ = 1.017, 1.039, 1.089, 1.151), with the R/R₂ = 1.017 **rating station** — the station of
  the measured Π_t,30 we are scored against — in red. (b) The test stand as a block schematic:
  the open-loop air path (atmosphere → NW 800 intake with >1 µm dust filter → NW 500 Venturi →
  NW 500/NW 281 intake working planes = station 0 → compressor → NW 300 annular throttle slide →
  NW 800 hot-air line with cooler and noise damper → atmosphere, plus the pneumatic membrane
  valve / pump by-pass surge relief) and the drive train (2 × 750 kW DC motors, torque scale,
  1:9 planetary gearing). The circled indices ①–⑩ are **Eckardt's own legend numbers**.
- **Sources for the numbers (not for pixels):**
  - Eckardt, D., *Investigation of the Jet-Wake Flow of a Highly-Loaded Centrifugal Compressor
    Impeller*, NASA TM-75232, 1978 (the NASA-sponsored English translation of his 1977 RWTH
    Aachen dissertation) — held as OCR text in
    `research/papers/eckardt_1978_NASA-TM-75232_jet-wake-dissertation.txt`. Sec. 4.1–4.2, the Fig. 4.1
    / 4.2 / 4.3 captions and legend, the nomenclature list, Table 6.1 and Table 6.2 supply every
    station, every measuring plane and every rig block. *NASA TM — U.S. Government work, public
    domain — but nothing was reproduced from it in any case: the figure is drawn from its text.*
  - Kovář, P., Tater, A., Mačák, P., Vampola, T. (2021), *Energies* 14(24) 8545, Table 1, Rotor O
    column (open access, MDPI) — geometry scalars, imported via `my_scripts/eckardt_stage.py`.
  - Hub/shroud **contours are our reconstruction** (`my_scripts/flowpath_builder.py`, superellipse
    turn, shape = 2) from those scalars, read from `data/eckardt/flowpath_{hub,shroud}_O.csv` —
    the same CSVs the solver reads. They are *not* a digitisation of Eckardt's Fig. 4.2.
- **Known open item, stated in the figure caption:** TM-75232's Fig. 4.2 caption gives
  b₂ = 26.7 mm; Kovář et al. give 26 mm, which we use unmodified. The 2.6 % gap is unresolved.
- **Rights:** ours. Publishable without permission from ASME or DLR.

### `rig_srv2_meridional.png`
- **Status:** ⭐ **ORIGINAL ARTWORK. Our reconstruction from the published coordinates in ASME
  GT2011-46505 Table 1. No pixels reproduced; nothing digitised from a plot.**
- **Generator:** `my_scripts/figures/fig_c2_srv2_meridional.py`
- **Shows:** the Krain/SRV2 impeller meridional contour, dimensioned with the published scalars
  r₁ₕ = 30 mm, r₁ₛ = 78 mm, r₂ = 112 mm, b₂ = 8.7 mm (along x), z = 13 + 13, β₁,tip = 26.5°,
  β₂b = 52°. **The axial length is published in no source we hold, so it is not dimensioned:**
  the drawing shows the one-parameter *family* of contours over L_z/r₂ = 0.45 … 0.75 (dashed) with
  the mid-family member solid. The band is the missing datum, drawn.
- **Source for the numbers:** Zangeneh, M., Amarel, N., Daneshkhah, K., Krain, H. (2011),
  *Optimization of 6.2:1 Pressure Ratio Centrifugal Compressor Impeller by 3D Inverse Design*,
  ASME GT2011-46505, Table 1 — read from `data/srv2/geometry.yaml`.
- **Why it is a reconstruction and not a rig figure:** **no rig figure for SRV2 exists in any
  source this repo holds.** GT2011-46505 is a CFD / inverse-design paper and publishes no rig
  cross-section. The papers that carry the rig and the L2F campaign — Krain & Hofmann (1998),
  Eisenlohr et al. (2002) — are paywalled and **NOT HELD**. The figure is labelled as our
  reconstruction on its face, in its title.
- **Rights:** ours. Publishable without permission from ASME.

---

## Deliberately NOT extracted

Per instruction, no imagery was taken from `eckardt_*.pdf` (ASME / DLR) or `srv2_*.pdf`
(ASME GT2011-46505). Those are third-party copyright and must be redrawn rather than reproduced.
`rig_eckardt_redrawn.png` and `rig_srv2_meridional.png` above are exactly that redraw.
