# P1 task B — splitter LE metal angles + backsweep conflict

Status: IN PROGRESS. Read-only investigation; all numbers computed this session.
Archive: data/NASA-HECC-Data-Archive (inches; converted only for reporting).

## Log
- Created file; next: read docs (05-phase0 verdict §4/§5.1, 11-blade-angle-discrepancy, STATUS backsweep, 37-vaneless), extract_hecc_blade_angles.py, then archive layout.
- Docs read (via ctx). Key established facts:
  - `my_scripts/extract_hecc_blade_angles.py` method for the main blade (source of 45.46):
    Appendix C (x, r·theta, r) sections from pdftotext of Medic NASA/CR-2014-218114/REV1;
    camber = split surface loop at min-r point, arc-length (meridional m = hypot(dx,dr))
    pairing of the two surfaces at equal m, theta_camber = mean; tan(beta) = r·dtheta/dm
    (NOT d(r·theta)/dm); beta(m) fitted over FIT_LO..FIT_HI = 0.05–0.15 of meridional chord,
    linearly extrapolated to m = 0 (LE) / m = L (TE). Magnitudes (abs). Degrees at output.
    RMS streamline = 60.8 % span, interpolated between sections 7 (60 %) and 8 (70 %).
    45.46 deg = beta1b at that interpolated span (blade_angles.csv, main blade, 11 sections 0–100 %).
  - Doc 11 (11-blade-angle-discrepancy.md) VERDICT: convention tan(beta)=r·dtheta/dm CONFIRMED
    against NASA Fig 18 (NASA/CR-2014-218114/REV1, PDF p36); LE angles correct to ~1 deg;
    TE extraction LOW by 2.7–4.8 deg — rounded-TE artefact in last ~10 % chord. Fig 18 TE band
    31.3–42.5 deg (NASA prose "32 to 42"). Fig 18 caption: "final 30 deg backsweep impeller".
  - STATUS.md: `backsweep = −36.0°` "(NASA Fig 18 — the killed, unsourced −37.5° alternative is
    tracked in §4 item 3)". −37.5 was the arithmetic midpoint of the prose band, killed.
  - Doc 37: vaneless config table row: "same 15+15 blades, same 30° backsweep" — a NOMINAL label.
  - Working hypothesis for task 4: "30°" is NASA's nominal design-family LABEL (Fig 18's own
    caption calls it the 30° backsweep impeller while plotting TE beta 31.3–42.5 across span);
    −36.0 is the Fig-18 TE value at ~RMS span. To verify from coordinates.
- Next: archive CSV recon (columns, sections, spans) for DI-hot stage vs AM-hot impeller splitter sets.

## Archive recon (all from the archive itself + HECC Data Read-Me.pdf, NASA/TM-20240003692/REV1, rev 2025-03-04)
- DI-hot: `HECC Design-Intent Stage Coordinates (Hot, No Fillets)/HECCvanedCoordinates_impeller_splitter_blade_section_01..11.txt`
  (space-delimited, header `X  R*THETA  R`, 201 pts/loop). Main blade same, 11 sections.
- AM-hot: `HECC As-Manufactured Impeller Coordinates (Hot, With Fillets)/HECCcoordinates_impellerSplitterBladeHotWithFillets_section01..15.csv`
  (comma, header `X,R*THETA,R`, 400 pts/loop). Main blade same, 15 sections.
- Read-Me §6.1.1 (verbatim): "the coordinates are space delimited with three columns ... X, R*THETA, and R
  ... the R*THETA column is the radial coordinate multiplied by the azimuthal coordinate in radians. The blade
  sections are specified in single complete loops for each file, with the lowest increment in the filename
  corresponding to the hub location and increasing increment moving towards the shroud." Units: inches (§4.1).
  NO per-section span fractions are published → span coordinate must be DERIVED (we use LE-radius
  normalisation; marked DERIVED below).
- Read-Me §6.1.3: AM-hot obtained by Siemens FSI (cold→hot) at 100% Nc; "same convention as ... 6.1.1".
- ⭐ Read-Me geometry table (DI column, AM column) VERBATIM:
  "Backsweep 30 30 deg" · "LE Lean Angle -2 -2* deg" · "TE Lean Angle -29 -29*"
  "Splitter LE Hub Radius 2.658 2.630 in." · "Splitter LE Tip Radius 4.737 4.737 in."
  "LE Hub Radius 1.595 1.592 in." · "LE Tip Radius 4.240 4.238 in." · "Hub TE Radius 8.494 8.480 in."
  (No angle convention is attached to "Backsweep" in the table; the "see Section 6" note applies to
  instrumentation THETA/Z. The 30 is a single nominal number, no span given.)
- Read-Me §4.6 (verbatim): DI "presented by Medic et al. [1] with significant differences in the splitter
  leading edge metal angle, impeller exit radius, and blade thickness. These differences are too great to be
  attributed to errors in the hot-to-cold transformation process."
- Next: port the extract script's camber/beta method; compute splitter LE beta per span DI-hot vs AM-hot,
  window sensitivity, RMS values; and main-blade TE beta2b (backsweep) from DI-hot.

## RESULTS 1 — splitter LE metal angle (all computed this session from archive coordinates, HOT vs HOT)
Method (same as the 45.46 pipeline): closed surface loop rotated to start at TE (max r; needed because
AM loops start AT the LE — min-r split otherwise yields a zero-length surface); split at min r (LE);
camber = mean of the two surfaces paired at equal meridional arc m = Σhypot(dx,dr); tan β = r·dθ/dm on
the camber (θ = (r·θ)/r); β(m) least-squares over window 0.05–0.15 of meridional chord, extrapolated to
m = 0. Angles are MAGNITUDES from meridional (the AM set is θ-MIRRORED vs DI — signed β comes out
negative in AM, positive in DI; a handedness/datum difference between file sets, confirmed by
appendix-geometry.md §1b — magnitudes are the physical quantity). Span coordinate DERIVED: normalized
LE radius s=(r_le−r_hub)/(r_tip−r_hub) per set (NASA publishes no per-section span fractions).

COMMENSURABILITY CHECK (must-pass): DI-hot MAIN blade, this method, @ s_rms=0.6083
(r_rms=3.2104 in = sqrt((r_h²+r_t²)/2), r_h=1.5939, r_t=4.2512 in) → beta1b = 45.45 deg
vs `inducer_blade_angle_deg = 45.46`. PASS (0.01 deg = csv rounding). Methods ARE commensurable.

Splitter LE radii (MEASURED, inches, hot): DI hub 2.6574, tip 4.7481; AM hub 2.6314, tip 4.7340.
DI hub/AM hub reproduce P0's 2.6574/2.6314 exactly; Read-Me table rounds to 2.658/2.630.
(Read-Me "Splitter LE Tip Radius 4.737/4.737" vs my DI 4.748 — 0.011 in unexplained on the DI tip; noted.)

Splitter LE beta1b (deg, magnitudes) on common span grid, window .05–.15, extrapolated:
  s    DI     AM     AM−DI
  0.0   8.93   8.39  −0.54
  0.1  11.97   9.31  −2.67
  0.2  14.95  10.15  −4.81
  0.3  17.81  11.12  −6.69
  0.4  20.59  12.53  −8.05
  0.5  23.26  14.10  −9.16
  0.6  25.81  15.88  −9.93
  0.7  28.29  18.43  −9.86
  0.8  30.71  21.79  −8.92
  0.9  33.16  26.96  −6.21
  1.0  35.64  34.56  −1.08
RMS (splitter's own RMS streamline, r_rms: DI 3.8475 in = 0.097726 m, s=0.569; AM 3.8298 in, s=0.570):
  DI = 25.03 deg (0.4369 rad), AM = 15.31 deg (0.2671 rad), AM−DI = −9.72 deg (−0.1697 rad).
At the MAIN blade's s_rms = 0.608: DI 26.03, AM 16.05, AM−DI = −9.97 deg.
Direction: AM metal angle LOWER (less wrapped) ⇒ +9.7 deg MORE POSITIVE splitter incidence in AM —
NASA's Part 2 §5.5 mechanism, corroborated. Read-Me §4.6 (verbatim above) names "splitter leading
edge metal angle" as a significant DI/AM difference "too great to be attributed to ... hot-to-cold".

SENSITIVITY (deliverable 2):
- Fit WINDOW (extrapolating estimator, 6 windows .02–.08 → .10–.25): AM−DI at s=0.608 spans
  −8.76 … −9.97; at s=0.5 spans −7.85 … −9.16. Sign and ~9-deg scale survive every window. ±0.6 deg.
- Camber CONSTRUCTION: equal-absolute-m vs equal-normalized-m pairing — identical to 0.01 deg. Inert.
- Construction-free cross-check (per SURFACE, no camber at all): side 1 deltas −5.8/−13.5/−11.1/−9.3/−6.1,
  side 2 −6.1/−5.0/−9.0/−9.8/−6.2 at s=0.25/.5/.608/.75/.9 — noisier, same sign everywhere, camber mean stable.
- ⭐ ESTIMATOR (the one that MATTERS): extrapolate-to-edge vs window-MEAN changes AM−DI at mid-span
  from −9.1 to −5.9 (raw 0–6% mean: −8.0). THIS reconciles the prior review: appendix-geometry.md §2
  reports +5.87 (s=.5) / +6.18 (s=.75), sign flipped by its "less wrapped = +" convention, magnitude
  matching the window-mean estimator. Its claim "survives every fit window" is TRUE for sign/order but
  the MAGNITUDE depends on the estimator by ~3.3 deg: a FITTABLE CHOICE, must be marked DERIVED.
  For commensurability with 45.46 (extrapolating estimator) the adopted delta is −9.7 deg at RMS.
- DI β(m) falls ~3 deg across 0–15%M at the splitter LE while AM is flat there (mid-span: DI 22.4→19.5,
  AM 14.5→15.1) — that slope difference is why the estimator matters. The difference is LE-LOCAL:
  |AM|−|DI| ≈ −7.3 deg at r=3.9 in, −0.8 by r=5.0 in (35%M), then +1.5…+4.0 aft — a genuine
  re-cambering of the splitter's front ~third, peaking mid-span, vanishing at hub/tip.
- AM main-blade LE at s_rms: 42.43, AM−DI = −3.03 deg (same estimator) — smaller than the splitter's
  −9.97 but not nil; prior review's +0.86 span-mean is again the window-mean estimator + sign flip.

## RESULTS 2 — ⭐ the backsweep conflict: SETTLED, no genuine source conflict
Primary sources, verbatim:
1. Read-Me (NASA/TM-20240003692/REV1) geometry table: "Backsweep 30 30 deg" (DI col, AM col).
   NO span, NO convention attached to that row. A single nominal number.
2. Users guide §5.2/doc-37 vaneless table: impeller "same 15+15 blades, same 30° backsweep" — a label
   asserting the impeller is IDENTICAL between configs, not a new measurement.
3. NASA CR-2014-218114/REV1 Fig 18 (PDF p.36), per doc 11: caption is the "final 30° BACKSWEEP
   impeller" — yet the SAME FIGURE plots TE blade angle 31.3/32.9/35.2/38.2/42.5 deg at
   0/25/50/75/100 % span (hecc_stage.py:145–160: digitized 400 dpi, ±0.5 deg). Span-average = 36.0;
   at a radial TE dA = 2πr·dx with r constant, so area-average = span-average. That IS the −36.0.
My independent coordinate extraction (DI-hot main blade, this session):
- TE window 0.05–0.15 from TE (default): beta2b hub 28.6 → shroud 37.6, span-mean 32.9 — biased LOW,
  reproducing doc 11's rounded-TE artefact: β(m) at mid-span rises to a max 31.9 deg at 92%M then
  FALLS to 27.2 at 99%M (camber corrupted in last ~8–10 %M).
- Fillet-clear window 65–88 %M extrapolated to TE: hub 32.8 → shroud 46.5, span-mean 38.7 — overshoots
  (β(m) flattens after 88%M), RMS 39.1. Other windows: RMS 33.4–39.7.
- The two estimates BRACKET 36 and EXCLUDE 30 as a span-mean/RMS TE metal angle. Hub-region values
  (28.6–34.7 depending on window) are consistent with Fig 18's hub 31.3 ≈ the "30" nominal.
VERDICT: "30°" = NASA's nominal design-family label (≈ hub TE angle; Fig 18's own caption uses it
while plotting 31.3–42.5 across span). "−36.0°" = the span/area-averaged MEASURED TE metal angle
from NASA's own Fig 18. Both are NASA numbers describing the same blade at different levels of
abstraction. NOT a sign/frame convention issue (doc 11 §3 tested from-tangential, d(rθ)/dm, r–rθ-plane,
surface-vs-camber — all refuted; my extraction independently lands in Fig 18's frame). NOT a span
conflict between sources. STATUS.md's backsweep = −36.0 STANDS; doc 11 is CONFIRMED, not contradicted
(its TE artefact, its band, and its convention verdict all reproduce). Caveat to carry: β2b from
coordinates alone is window-dependent by ±3 deg (33–40 at RMS) — the coordinates SUPPORT 36 but only
Fig 18 pins it; the ±0.5 read + ~1 deg span-weighting uncertainty already recorded in hecc_stage.py
is honest. Prior review's AM−DI backsweep −0.35 deg (main) is a DIFFERENT quantity (DI vs AM at
matched window) and coexists with all of this — backsweep is the same in both geometries.

## RESULTS 3 — proposed data file (DESCRIBED ONLY, not written)
`data/hecc/splitter_blade_angles.csv` alongside `blade_angles.csv`, long format, one row per
(geometry, section):
  geometry        ∈ {design_intent_hot, as_manufactured_hot}   — which archive set
  section         1–11 (DI) / 1–15 (AM)                        — archive file index (hub→shroud)
  r_le_m          MEASURED — LE radius, SI (converted at I/O boundary from archive inches)
  span_frac       DERIVED — normalized LE radius (r−r_hub)/(r_tip−r_hub); NASA publishes no spans
  beta1b_deg      DERIVED — camber tan β = r·dθ/dm, window 0.05–0.15 M, extrapolated to m=0,
                  MAGNITUDE from meridional (AM set is θ-mirrored; sign normalized, noted in header)
  n_points        MEASURED — loop point count (201 DI / 400 AM)
Provenance header (comment lines): archive dirs + exact file names for both sets; NASA/TM-20240003692/REV1
Read-Me §6.1.1/6.1.3 for format & units (inches, R*THETA = r×θ[rad]); generator script name; the
estimator/window marked as fit choices with the sensitivity band (window ±0.6 deg; estimator
extrapolate-vs-window-mean ±3.3 deg on AM−DI — both DERIVED, neither MEASURED); note that hub sections
of AM include fillet metal. RMS-interpolated scalars (DI 25.03 / AM 15.31 deg) belong in the consuming
config (hecc_stage), not the CSV — same division of labor as blade_angles.csv → inducer_blade_angle_deg.
# UNVERIFIED: none — every number above traces to archive files opened this session or to
hecc_stage.py/doc-11's recorded Fig-18 digitization.
